"""Stage 7b: mouth repair on singing shots with sync lip-sync (paid, per shot, only after a failed mouth check).

  repair.py lipsync-draft --project P --plan PLAN --seg G24 --label a1 --shot N16 --batch lips_a1
      job input: the shot's conformed clip (exact cut frames) + the isolated vocal stem sliced to the shot's
      song range (same length), sync_mode cut_off. Then fal_jobs upload -> quote.py finalize -> approve -> submit.
  repair.py lipsync-apply --project P --plan PLAN --seg G24 --label a1 --job <job folder>
      conforms the result to the shot's exact frame count and writes a NEW take label <label>-ls<N> whose
      conformed.mp4 is the original with that shot's frames replaced; run qa.py and promote on that label.

Use the vocal stem, never the mix (the model listens for the singer). Skip wides where the mouth is tiny.
"""
import argparse
import shutil
from pathlib import Path

import fal_jobs
from r2r_common import Project, Stop, load_profile, now, probe, read_json, require, run, sha256_file, write_json


def lipsync_draft(project, plan_path, seg_id, label, shot_id, batch, model="sync-lipsync-v3"):
    profile = load_profile(model)
    plan_name = Path(plan_path).stem
    from conform import take_report
    _seg, rep = take_report(project, plan_path, seg_id, label)
    item = next((s for s in rep["shots"] if s["id"] == shot_id), None)
    require(item, f"{shot_id} is not in {seg_id}/{label}")
    shot = next(s for s in project.shots() if s["id"] == shot_id)
    vocals = project.path("vocals")
    require(vocals.is_file(), f"No vocal stem at {vocals}")
    job = project.work("jobs", batch, f"{seg_id}_{label}_{shot_id}")
    audio = job.parent / "_audio" / f"{shot_id}_vocals.wav"
    audio.parent.mkdir(parents=True, exist_ok=True)
    a, b = shot["song_a"] / project.fps, shot["song_b"] / project.fps
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.6f}", "-to", f"{b:.6f}", "-i", vocals,
         "-ac", "2", "-ar", "48000", audio])
    vals = {"$video": {"$file": item["file"]}, "$audio": {"$file": str(audio)}}
    inp = {k: (vals[v] if isinstance(v, str) and v.startswith("$") else v) for k, v in profile["payload"].items()}
    fal_jobs.draft(job, {"endpoint": profile["endpoint"], "input": inp})
    write_json(job / "context.json", {"model": profile["id"], "resolution": "*", "frames": shot["n"], "n_refs": 0,
                                      "kind": "lipsync", "segment": seg_id, "label": label, "shot": shot_id,
                                      "plan": str(Path(plan_path).resolve()), "shots": [shot_id],
                                      "song_range_s": [a, b], "source_clip_sha256": sha256_file(item["file"])})
    return job


def lipsync_apply(project, plan_path, seg_id, label, job):
    job = Path(job)
    ctx = read_json(job / "context.json")
    outs = read_json(job / "outputs.json")
    vid = next(Path(o["file"]) for o in outs if Path(o["file"]).suffix.lower() in (".mp4", ".mov", ".webm"))
    from conform import take_report
    plan_name = Path(plan_path).stem
    _seg, rep = take_report(project, plan_path, seg_id, label)
    item = next(s for s in rep["shots"] if s["id"] == ctx["shot"])
    require(sha256_file(item["file"]) == ctx.get("source_clip_sha256"),
            f"This lip-sync job was made from a different clip than {seg_id}/{label}'s {ctx['shot']}; apply it to the "
            f"take it was drafted from")
    n = item["guide_b"] - item["guide_a"]
    p = probe(vid)
    got = round(p["frames"] / p["fps"] * project.fps)
    require(abs(got - n) <= 1, f"lip-sync result is {got} frames at {project.fps} fps, shot has {n}: not spliced")
    k = 1
    while project.work("takes", plan_name, seg_id, f"{label}-ls{k}").exists():
        k += 1
    new_label = f"{label}-ls{k}"
    dst = project.work("takes", plan_name, seg_id, new_label)
    dst.mkdir(parents=True)
    fixed = dst / f"{ctx['shot']}_lipsync.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-an", "-vf",
         f"fps={project.fps},scale={project.width}:{project.height}:flags=lanczos,setsar=1,"
         f"tpad=stop_mode=clone:stop=2,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p",
         "-c:v", "libx264", "-crf", "10", "-r", str(project.fps), fixed])
    conformed = Path(rep["conformed"]["file"])
    a, b = item["guide_a"], item["guide_b"]
    out = dst / "conformed.mp4"
    total = rep["guide_frames"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", conformed, "-i", fixed, "-filter_complex",
         f"[0:v]trim=end_frame={a},setpts=PTS-STARTPTS[h];[0:v]trim=start_frame={b},setpts=PTS-STARTPTS[t];"
         f"[h][1:v][t]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "10",
         "-r", str(project.fps), out])
    require(probe(out)["frames"] == total, "spliced take has the wrong frame count")
    new = dict(rep, created=now(), lipsync={"from_label": label, "job": str(job), "shot": ctx["shot"]},
               conformed={"file": str(out), "sha256": sha256_file(out), "probe": probe(out)})
    # re-cut every shot from the spliced take so promote/qa read consistent files
    shots_dir = dst / "shots"
    shots_dir.mkdir()
    for s in new["shots"]:
        src = Path(s["file"])
        shutil.copyfile(src, shots_dir / src.name)
        s["file"] = str(shots_dir / src.name)
        if s.get("handles_file"):
            hs = Path(s["handles_file"])
            shutil.copyfile(hs, shots_dir / hs.name)
            s["handles_file"] = str(shots_dir / hs.name)
    shutil.copyfile(fixed, shots_dir / f"{ctx['shot']}.mp4")
    write_json(dst / "conform.json", new)
    return new_label


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("lipsync-draft")
    a_ = sub.add_parser("lipsync-apply")
    for x in (d, a_):
        x.add_argument("--project", required=True)
        x.add_argument("--plan", required=True)
        x.add_argument("--seg", required=True)
        x.add_argument("--label", required=True)
    d.add_argument("--shot", required=True)
    d.add_argument("--batch", required=True)
    a_.add_argument("--job", required=True)
    a = ap.parse_args(argv)
    project = Project(a.project)
    if a.cmd == "lipsync-draft":
        job = lipsync_draft(project, a.plan, a.seg, a.label, a.shot, a.batch)
        print(f"drafted {job}; next: fal_jobs.py upload, quote.py finalize, approve, submit")
    else:
        print("new take label:", lipsync_apply(project, a.plan, a.seg, a.label, a.job))


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
