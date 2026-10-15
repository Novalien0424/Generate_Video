"""Stage 7: conform a downloaded take to the guide's frame grid, cut it back into shots, and promote
approved shots into the edit. Free; local only.

conform  takes/<plan>/<seg>/<label>/
    conformed.mp4     project size, project fps, EXACTLY the guide's frame count (CRF 10)
    shots/<id>.mp4    each shot's cut frames;  shots/<id>_handles.mp4 when the take holds roll frames
    conform.json      source probe, fps change, retime ratio, per-shot guide ranges, checksums

promote  copies a conformed take's frames for the chosen shots to
    <project renders>/restyled/<id>/f_####.png   (same frame numbers as the Blender render, roll included)
    <ai_shots>/<id>/<id>_restyled.mp4            (what deliverables/tools/reassemble_ai.py picks up)
and records the choice in restyle/selection.json. The project's assemble.py --src restyled then rebuilds
the film with every transition, falling back to the Blender frame wherever no restyled frame exists.

A take whose length differs from the guide by more than --tolerance frames stops the stage: the model did
not keep timing, and stretching it would move every cut off the music. --retime overrides (reported).
"""
import argparse
import shutil
import tempfile
from pathlib import Path

from r2r_common import Project, Stop, digest, now, probe, read_json, require, run, sha256_file, write_json


def take_dir(project, plan_name, seg_id, label):
    return project.work("takes", plan_name, seg_id, label)


LOW_W, LOW_H = 240, 135


def _low(path, vf_geo, w=LOW_W, h=LOW_H, step=1):
    """Frames of a video as small grey arrays after a geometry filter (every `step`-th frame)."""
    import numpy as np
    import subprocess
    sel = f"select='not(mod(n\\,{step}))'," if step > 1 else ""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"{sel}{vf_geo},format=gray",
                        "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True)
    require(r.returncode == 0, f"decode failed: {path}")
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)


def _edge_scores(g, t, offset, lo=0, hi=None, r=2, samples=24):
    """Mean edge NCC between guide frames [lo, hi) and take frames shifted by offset (take = guide + offset)."""
    import numpy as np
    from qa import edges, ncc
    hi = len(g) if hi is None else hi
    idx = [i for i in range(lo, hi) if 0 <= i + offset < len(t)]
    if len(idx) < max(3, (hi - lo) // 2):
        return -1.0
    idx = idx[:: max(1, len(idx) // samples)]
    eg, et = edges(g[idx], r), edges(t[[i + offset for i in idx]], r)
    return float(np.mean([ncc(a, b) for a, b in zip(eg, et)]))


def best_offset(g, t, search, lo=0, hi=None):
    scores = {o: _edge_scores(g, t, o, lo, hi) for o in range(-search, search + 1)}
    o = max(scores, key=scores.get)
    return o, scores[o], scores


def conform(project, plan_path, seg_id, take, label, tolerance=2, retime=False, crop=False, align=None, fit="auto"):
    """Normalise a take (fps, size), place it on the guide's frame grid, and cut it back into shots.

    fit: auto | stretch | crop. auto measures both against the guide when the aspect differs by <= 3 %
         (H3 768P returns 1344x768 for a 16:9 guide) and keeps the better one; larger differences need --crop.
    align: None = decide from the model profile (models that don't lock length get content alignment);
           True/False to force. Alignment finds one global frame offset by edge matching, then requires every
           shot's core frames to exist in the take and the first and last shots to agree on the offset
           (otherwise the model changed speed, which no offset fixes).
    """
    from r2r_common import load_profile
    plan = read_json(plan_path)
    seg = next((s for s in plan["segments"] if s["id"] == seg_id), None)
    require(seg, f"No segment {seg_id} in {plan_path}")
    profile = load_profile(plan["model"])
    if align is None:
        align = not profile.get("timing_locked", True)
    take = Path(take).resolve()
    require(take.is_file(), f"No take file {take}")
    src = probe(take)
    out = take_dir(project, Path(plan_path).stem, seg_id, label)
    out.mkdir(parents=True, exist_ok=True)
    fps, W, H = project.fps, project.width, project.height
    want = seg["frames"]
    guide = project.work("guides", Path(plan_path).stem, seg_id, "guide.mp4")
    require(guide.is_file(), f"No guide for {seg_id}: build it with guides.py before conforming")
    gmeta = read_json(guide.with_name("guide.json"))
    require(gmeta.get("plan_segment") == seg, f"{seg_id}: the guide was built from a different plan; rebuild guides")
    report = {"created": now(), "segment": seg_id, "take": str(take), "take_sha256": sha256_file(take),
              "plan_segment": seg, "plan_segment_sha256": digest(seg), "timing_locked": profile.get("timing_locked", True),
              "probe": src, "guide_frames": want, "fps_changed": abs(src["fps"] - fps) > 1e-6, "retime_ratio": 1.0}
    # 1. geometry
    a_src, a_dst = src["width"] / src["height"], W / H
    stretch = f"scale={W}:{H}:flags=lanczos"
    fill = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    diff = abs(a_src / a_dst - 1)
    gl = _low(guide, f"scale={LOW_W}:{LOW_H}")
    if diff <= 0.001:
        geo, fit_used = stretch, "none"
    elif diff > 0.03 and not crop:
        raise Stop(f"{seg_id}/{label}: take aspect {src['width']}x{src['height']} is {diff:.1%} off {W}x{H}; "
                   f"use --crop to fill-crop, or fix the request")
    elif fit == "auto" and diff <= 0.03:
        # fine geometry test: 960x540, light blur, every 8th frame (a 1.6 % crop is ~15 px at full width)
        fw, fh = 960, 540
        g8 = _low(guide, f"fps={fps},scale={fw}:{fh}", fw, fh, step=8)
        low_s = _low(take, f"fps={fps},scale={fw}:{fh}", fw, fh, step=8)
        low_c = _low(take, f"fps={fps},scale={fw}:{fh}:force_original_aspect_ratio=increase,crop={fw}:{fh}", fw, fh, step=8)
        sc_s, sc_c = _edge_scores(g8, low_s, 0, r=1, samples=12), _edge_scores(g8, low_c, 0, r=1, samples=12)
        geo, fit_used = (stretch, "stretch") if sc_s >= sc_c else (fill, "crop")
        report["fit_scores"] = {"stretch": round(sc_s, 4), "crop": round(sc_c, 4)}
    else:
        geo, fit_used = (fill, "crop") if (fit == "crop" or crop) else (stretch, "stretch")
    report["geometry"], report["fit"] = geo, fit_used
    # 2. normalise to project fps and size (no time change yet)
    norm = out / "normalized.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", take, "-an", "-vf", f"fps={fps},{geo},setsar=1,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-r", str(fps), norm])
    T = probe(norm)["frames"]
    drift = T - want
    report.update(take_frames_at_project_fps=T, drift_frames=drift)
    # 3. place on the guide grid
    offset, ratio = 0, 1.0
    if align:
        tl = _low(norm, f"scale={LOW_W}:{LOW_H}")
        search = max(12, abs(drift) + 6)
        offset, score, _ = best_offset(gl, tl, search)
        led = seg["ledger"]
        o_first, _, _ = best_offset(gl, tl, search, led[0]["guide_a"], led[0]["guide_b"])
        o_last, _, _ = best_offset(gl, tl, search, led[-1]["guide_a"], led[-1]["guide_b"])
        report["alignment"] = {"offset": offset, "score": round(score, 4), "first_shot_offset": o_first,
                               "last_shot_offset": o_last, "search": search}
        core_a, core_b = led[0]["guide_a"], led[-1]["guide_b"]
        require(0 <= core_a + offset and core_b + offset <= T,
                f"{seg_id}/{label}: after aligning by {offset:+d} frames the take lacks part of the shots' core "
                f"frames (take {T} frames, cores {core_a}-{core_b}); the model dropped picture that is on the music")
        if abs(o_first - o_last) > 1:
            require(retime, f"{seg_id}/{label}: first shot aligns at {o_first:+d}, last at {o_last:+d}: the model "
                            f"changed speed. Failed timing; --retime only as an explicit, reported exception.")
            ratio = want / (want + (o_last - o_first))     # setpts factor: <1 speeds a slow take up
    elif abs(drift) > tolerance:
        require(retime, f"{seg_id}/{label}: take has {T} frames at {fps} fps but the guide has {want}: drift "
                        f"{drift:+d}. The model did not keep timing. Use --retime only if a uniform stretch is "
                        f"acceptable (it moves interior cuts).")
        ratio = want / T                                    # setpts factor: >1 stretches a short take
    report["offset_frames"], report["retime_ratio"] = offset, round(ratio, 6)
    head = f"trim=start_frame={offset}," if offset > 0 else (f"tpad=start_mode=clone:start={-offset}," if offset < 0 else "")
    vf = (f"{head}setpts=PTS-STARTPTS,setpts={ratio:.8f}*PTS,fps={fps},"
          f"tpad=stop_mode=clone:stop={want},trim=end_frame={want},setpts=PTS-STARTPTS,format=yuv420p")
    conformed = out / "conformed.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", norm, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow",
         "-crf", "10", "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", conformed])
    c = probe(conformed)
    require(c["frames"] == want, f"{seg_id}/{label}: conformed to {c['frames']} frames, need {want}")
    norm.unlink(missing_ok=True)
    report["conformed"] = {"file": str(conformed), "sha256": sha256_file(conformed), "probe": c}
    # 4. cut back into shots by the plan's ledger
    shots_dir = out / "shots"
    shots_dir.mkdir(exist_ok=True)
    report["shots"] = []
    last = len(seg["ledger"]) - 1
    for i, e in enumerate(seg["ledger"]):
        a, b = e["guide_a"], e["guide_b"]
        clip = shots_dir / f"{e['id']}.mp4"
        _cut(conformed, a, b, clip, fps)
        item = {"id": e["id"], "guide_a": a, "guide_b": b, "file": str(clip)}
        ha = 0 if i else seg["pre_roll"]                       # roll frames belong to the outer shots only
        hb = seg["post_roll"] if i == last else 0
        if ha or hb:
            hclip = shots_dir / f"{e['id']}_handles.mp4"
            _cut(conformed, a - ha, b + hb, hclip, fps)
            item.update(handles_file=str(hclip), handle_pre=ha, handle_post=hb)
        report["shots"].append(item)
    write_json(out / "conform.json", report)
    return report


def _cut(src, a, b, dst, fps):
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf",
         f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS", "-an", "-c:v", "libx264", "-preset", "slow",
         "-crf", "10", "-pix_fmt", "yuv420p", "-r", str(fps), dst])
    n = probe(dst)["frames"]
    require(n == b - a, f"cut {dst.name}: {n} frames, expected {b - a}")


def take_report(project, plan_path, seg_id, label):
    """conform.json of a take, verified against the plan as it is now (re-planning renumbers segments)."""
    plan = read_json(plan_path)
    seg = next((s for s in plan["segments"] if s["id"] == seg_id), None)
    rep = read_json(take_dir(project, Path(plan_path).stem, seg_id, label) / "conform.json")
    require(seg is not None and digest(seg) == rep.get("plan_segment_sha256"),
            f"{seg_id}/{label} was conformed against a different version of {Path(plan_path).name} (the plan was "
            f"re-made since). Use the take's own plan_segment, or restore that plan; never cut it by the new ledger.")
    return seg, rep


def promote(project, plan_path, seg_id, label, shot_ids=None, note=""):
    """Make a conformed take the selected look for some or all of its shots."""
    plan_name = Path(plan_path).stem
    seg, rep = take_report(project, plan_path, seg_id, label)
    conformed = Path(rep["conformed"]["file"])
    require(sha256_file(conformed) == rep["conformed"]["sha256"], "conformed.mp4 changed since conform")
    shots = {s["id"]: s for s in project.shots()}
    pick = set(shot_ids) if shot_ids else {e["id"] for e in seg["ledger"]}
    sel_path = project.work("selection.json")
    sel = read_json(sel_path) if sel_path.exists() else {"shots": {}}
    restyled_root = project.path("frames", id="X").parent.parent / "restyled"
    last = len(seg["ledger"]) - 1
    for i, e in enumerate(seg["ledger"]):
        if e["id"] not in pick:
            continue
        s = shots[e["id"]]
        ha = 0 if i else seg["pre_roll"]
        hb = seg["post_roll"] if i == last else 0
        dst = restyled_root / e["id"]
        if dst.exists():
            stale = restyled_root.parent / "stale_frames" / "restyled" / f"{e['id']}_{now().replace(':', '')}"
            stale.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(stale))               # never delete a previous selection
        dst.mkdir(parents=True)
        tmp = Path(tempfile.mkdtemp(prefix="promote_"))
        try:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", conformed, "-vf",
                 f"trim=start_frame={e['guide_a'] - ha}:end_frame={e['guide_b'] + hb},setpts=PTS-STARTPTS",
                 "-start_number", "0", tmp / "%05d.png"])
            files = sorted(tmp.glob("*.png"))
            require(len(files) == e["guide_b"] - e["guide_a"] + ha + hb, f"{e['id']}: frame extraction count")
            for k, f in enumerate(files):
                shutil.move(str(f), dst / f"f_{s['cut_first'] - ha + k:04d}.png")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        ai = project.path("ai_shots") / e["id"]
        ai.mkdir(parents=True, exist_ok=True)
        clip = take_dir(project, plan_name, seg_id, label) / "shots" / f"{e['id']}.mp4"
        shutil.copyfile(clip, ai / f"{e['id']}_restyled.mp4")
        sel["shots"][e["id"]] = {"plan": plan_name, "segment": seg_id, "take": label, "at": now(),
                                 "frames": e["guide_b"] - e["guide_a"], "handles": [ha, hb], "note": note}
        print(f"{e['id']}: promoted {seg_id}/{label} ({e['guide_b'] - e['guide_a']} frames, handles {ha}/{hb})")
    write_json(sel_path, sel)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("conform")
    c.add_argument("--project", required=True)
    c.add_argument("--plan", required=True)
    c.add_argument("--seg", required=True)
    c.add_argument("--take", required=True, help="downloaded model output (jobs/<job>/outputs/...)")
    c.add_argument("--label", required=True, help="take label, e.g. a1")
    c.add_argument("--tolerance", type=int, default=2)
    c.add_argument("--retime", action="store_true")
    c.add_argument("--crop", action="store_true", help="allow a fill-crop for aspect differences over 3 %%")
    c.add_argument("--fit", choices=["auto", "stretch", "crop"], default="auto")
    c.add_argument("--align", choices=["auto", "yes", "no"], default="auto",
                   help="content alignment; auto = on for models that don't lock length")
    p = sub.add_parser("promote")
    p.add_argument("--project", required=True)
    p.add_argument("--plan", required=True)
    p.add_argument("--seg", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--shots", help="comma-separated subset (default: every shot in the segment)")
    p.add_argument("--note", default="")
    a = ap.parse_args(argv)
    project = Project(a.project)
    if a.cmd == "conform":
        r = conform(project, a.plan, a.seg, a.take, a.label, a.tolerance, a.retime, a.crop,
                    {"auto": None, "yes": True, "no": False}[a.align], a.fit)
        print(f"{a.seg}/{a.label}: {r['probe']['width']}x{r['probe']['height']} {r['probe']['fps_str']} "
              f"{r['probe']['frames']} frames -> {r['guide_frames']} (drift {r['drift_frames']:+d}, offset "
              f"{r['offset_frames']:+d}, fit {r['fit']}, retime x{r['retime_ratio']}); "
              f"shots: {' '.join(s['id'] for s in r['shots'])}")
    else:
        promote(project, a.plan, a.seg, a.label, a.shots.split(",") if a.shots else None, a.note)


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
