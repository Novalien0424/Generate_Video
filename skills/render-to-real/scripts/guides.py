"""Stage 2: build each segment's guide video and anchor stills from the lossless render frames. Free.

<restyle>/guides/<plan>/<seg>/
    guide.mp4        exact frames at the model's guide fps and input size, H.264 CRF 12, no audio
    guide.json       frame map: guide frame -> (shot, render frame | hold), sha256, probe facts
    stills/<shot>_{first,mid,last}.png   cut-frame stills at full size (lookdev / anchor inputs)
    seg_first.png, seg_last.png           the guide's first and last frame (first/last-frame anchors)

The guide is built from the PNG sequence the renderer wrote, never from a re-encoded clip, and is probed
afterwards: its frame count must equal the plan's or the stage stops.
"""
import argparse
import os
import shutil
import tempfile
from pathlib import Path

from r2r_common import Project, Stop, load_profile, now, probe, read_json, require, run, sha256_file, write_json


def frame_list(seg, shots_by_id):
    """[(shot_id, render_frame, kind)] in guide order; kind is roll|cut|hold."""
    out = []
    first = shots_by_id[seg["ledger"][0]["id"]]
    for k in range(seg["pre_roll"], 0, -1):
        out.append((first["id"], first["cut_first"] - k, "roll"))
    for entry in seg["ledger"]:
        s = shots_by_id[entry["id"]]
        for f in range(s["cut_first"], s["cut_first"] + s["n"]):
            out.append((s["id"], f, "cut"))
    last = shots_by_id[seg["ledger"][-1]["id"]]
    end = last["cut_first"] + last["n"] - 1
    for k in range(1, seg["post_roll"] + 1):
        out.append((last["id"], end + k, "roll"))
    for _ in range(seg["hold_pad"]):
        sid, f, _k = out[-1]
        out.append((sid, f, "hold"))
    require(len(out) == seg["frames"], f"{seg['id']}: built {len(out)} frames, plan says {seg['frames']}")
    return out


def build(project, plan, seg, profile, out_dir, size, crf=12, force=False):
    out_dir = Path(out_dir)
    guide = out_dir / "guide.mp4"
    meta_path = out_dir / "guide.json"
    if guide.exists() and meta_path.exists() and not force:
        meta = read_json(meta_path)
        if (meta.get("plan_segment") == seg and meta.get("size") == list(size)
                and sha256_file(guide) == meta.get("sha256")):
            return meta                      # unchanged; reuse (re-uploading the same bytes is wasteful)
    shots_by_id = {s["id"]: s for s in project.shots()}
    frames = frame_list(seg, shots_by_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"guide_{seg['id']}_"))
    try:
        for i, (sid, f, _k) in enumerate(frames):
            src = Path(shots_by_id[sid]["frames_dir"]) / f"f_{f:04d}.png"
            require(src.is_file(), f"Missing render frame {src}")
            os.symlink(src, tmp / f"{i:05d}.png")
        w, h = size
        vf = f"scale={w}:{h}:flags=lanczos,setsar=1,format=yuv420p"
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(profile["guide"]["fps"]),
             "-i", tmp / "%05d.png", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
             "-profile:v", "high", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
             "-r", str(profile["guide"]["fps"]), guide])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    facts = probe(guide)
    require(facts["frames"] == seg["frames"], f"{seg['id']}: guide has {facts['frames']} frames, plan {seg['frames']}")
    max_mb = profile["input"].get("max_mb")
    if max_mb:
        require(facts["bytes"] <= max_mb * 1e6, f"{seg['id']}: guide is {facts['bytes'] / 1e6:.1f} MB, "
                f"over the model's {max_mb} MB; raise --crf")
    stills = out_dir / "stills"
    stills.mkdir(exist_ok=True)
    for entry in seg["ledger"]:
        s = shots_by_id[entry["id"]]
        for tag, f in (("first", s["cut_first"]), ("mid", s["cut_first"] + s["n"] // 2),
                       ("last", s["cut_first"] + s["n"] - 1)):
            shutil.copyfile(Path(s["frames_dir"]) / f"f_{f:04d}.png", stills / f"{s['id']}_{tag}.png")
    for tag, (sid, f, _k) in (("seg_first", frames[0]), ("seg_last", frames[-1])):
        src = Path(shots_by_id[sid]["frames_dir"]) / f"f_{f:04d}.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"scale={w}:{h}:flags=lanczos",
             out_dir / f"{tag}.png"])
    meta = {"created": now(), "plan_segment": seg, "size": [w, h], "fps": profile["guide"]["fps"],
            "file": str(guide), "sha256": sha256_file(guide), "probe": facts,
            "frames": [{"i": i, "shot": sid, "render_frame": f, "kind": k} for i, (sid, f, k) in enumerate(frames)]}
    write_json(meta_path, meta)
    return meta


def guide_size(project, profile, resolution):
    """Guide pixel size: the profile's per-resolution guide size, else the project size."""
    sizes = profile["guide"].get("size", {})
    return tuple(sizes.get(resolution) or sizes.get("*") or (project.width, project.height))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--plan", required=True, help="plans/<name>.json from segment.py")
    ap.add_argument("--resolution", required=True, help="the resolution you will request (sets guide size)")
    ap.add_argument("--only", help="comma-separated segment ids")
    ap.add_argument("--crf", type=int, default=12)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    project = Project(a.project)
    plan = read_json(a.plan)
    profile = load_profile(plan["model"])
    require(a.resolution in profile["resolutions"], f"{a.resolution} not in {profile['resolutions']}")
    size = guide_size(project, profile, a.resolution)
    name = Path(a.plan).stem
    want = set(a.only.split(",")) if a.only else None
    for seg in plan["segments"]:
        if want and seg["id"] not in want:
            continue
        m = build(project, plan, seg, profile, project.work("guides", name, seg["id"]), size, a.crf, a.force)
        p = m["probe"]
        print(f"{seg['id']}: {p['frames']} frames {p['width']}x{p['height']} {p['fps_str']} "
              f"{p['bytes'] / 1e6:.1f} MB  {' '.join(seg['shots'])}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
