"""Replace one group of a finished film with a new render of that group, touching nothing else.

    python splice_tail.py [--course PATH] u08                  # the last group
    python splice_tail.py [--course PATH] u13 E --raw          # group E; write only renders/raw.mp4 (picture), for
                                                               # deliver.py compose when the sound changed too
    options: --current         start from the film as it is now (a second fix on top), not the kept original
             --keep NAME       the kept original is <unit>-final.NAME.mp4 (default: before-splice)

For a picture-only fix in one group of a film whose picture was joined by stream copy (no burned chapter line:
for those use patch_groups.py), when the other group renders were tidied away. The film's picture up to the
group's first frame is stream-copied from the finished file, the new group render follows (and the rest of the
film after it), and the finished file's sound and both caption tracks are copied as they are. The old film is kept
beside the new one. Needs renders/groups/<G>.mp4 (deliver.py <unit> render <G>). Stops without replacing anything
when a check fails.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import coursekit  # noqa: E402
import deliver as D  # noqa: E402  (vprobe, nb_frames, frames_of, cut_part, timeline, COURSE)


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], **kw)


def stream_md5(mp4, sel):
    r = run(["ffmpeg", "-v", "error", "-i", mp4, "-map", sel, "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True)
    return r.stdout.strip()


def frame_md5(mp4, start, n):
    """md5 of the decoded frames [start, start + n), computed by ffmpeg. setpts and passthrough matter: without
    them ffmpeg pads the output from time 0 with thousands of copies of the first frame (gigabytes when piped)."""
    r = run(["ffmpeg", "-v", "error", "-i", mp4, "-map", "0:v:0", "-vf",
             f"trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS", "-fps_mode", "passthrough",
             "-pix_fmt", "yuv420p", "-f", "md5", "-"], capture_output=True, text=True)
    return r.stdout.strip()


def keyframe_at(mp4, frame):
    t = frame / D.FPS
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey", "-show_entries", "frame=pts_time",
             "-of", "csv=p=0", "-read_intervals", f"{max(0, t - 1):.3f}%{t + 1:.3f}", mp4], capture_output=True, text=True)
    keys = [float(x.split(",")[0]) for x in r.stdout.split() if x.strip()]
    return any(abs(k - t) < 0.001 for k in keys), keys


def even_pts(mp4, total, zero=True):
    """Every frame one frame-time after the one before (a join must not shift or double a timestamp), from 0 when
    zero is set. The joined picture itself starts 328 ticks late: the finished film's sound starts 21 ms before 0
    (AAC priming) and the concat demuxer counts from the file's earliest stream. Reading it as an input takes that
    offset off again, so the final file and the remuxed raw.mp4 are checked from 0."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", mp4],
            capture_output=True, text=True)
    pts = sorted(int(x.strip(",")) for x in r.stdout.split() if x.strip(","))
    step = pts[1] - pts[0]
    return len(pts) == total and (pts[0] == 0 or not zero) and all(b - a == step for a, b in zip(pts, pts[1:]))


def main(unit, gid=None, raw_only=False, current=False, keep_name="before-splice"):
    tl = D.timeline(unit)
    g = next(x for x in tl["groups"] if x["id"] == gid) if gid else tl["groups"][-1]
    start, dur, total = g["start_f"], g["dur_f"], tl["total_f"]
    if len(g["segments"]) != 1:
        sys.exit(f"{unit}: group {g['id']} is split in the film")
    after = start + dur          # first frame of what follows the group (== total for the last group)
    rd = D.COURSE / unit / "renders"
    final, keep = rd / f"{unit}-final.mp4", rd / f"{unit}-final.{keep_name}.mp4"
    # a second run starts from the kept original; --current starts from the film as it is now (a second fix on top)
    old = final if current else (keep if keep.exists() else final)
    grp = rd / "groups" / f"{g['id']}.mp4"
    if D.frames_of(grp) != dur:
        sys.exit(f"{unit}: {grp} has {D.frames_of(grp)} frames, the timeline {dur}")
    if D.nb_frames(old) != total:
        sys.exit(f"{unit}: {old.name} has {D.nb_frames(old)} frames, the timeline {total}")

    # the group's first frame must be a keyframe of the finished film, or the head cannot be stream-copied
    t0 = start / D.FPS
    for f in [start] + ([after] if after < total else []):
        ok, keys = keyframe_at(old, f)
        if not ok:
            sys.exit(f"{unit}: no keyframe at frame {f} of {old.name}; keyframes near it: {keys}")

    tail, vo, vg = grp, D.vprobe(old), D.vprobe(grp)
    differ = sorted(k for k in D.SAME if vo[k] != vg[k])
    if differ:
        # a render made with other encoder settings: re-encode the group once with the delivery renders' settings
        tail = rd / "groups" / "parts" / f"{g['id']}-match.mp4"
        tail.parent.mkdir(parents=True, exist_ok=True)
        print(f"{unit}: the new {grp.name} differs from the film in {differ}; re-encoding it to match")
        if not D.cut_part(grp, tail, 0, dur) or D.frames_of(tail) != dur:
            sys.exit(f"{unit}: re-encoding {grp.name} failed")
        vt = D.vprobe(tail)
        differ = sorted(k for k in D.SAME if vo[k] != vt[k])
        if differ:
            sys.exit(f"{unit}: still differs in {differ} after re-encoding: {vo} vs {vt}")

    lst, raw = rd / "splice.txt", rd / "raw.spliced.mp4"
    # outpoint a few microseconds under the frame's time: rounded to the microsecond it can land on or above the
    # frame's own timestamp, and the head then keeps that frame too (three films came out one frame long)
    cut = (int(start * 1_000_000 / D.FPS) - 3) / 1_000_000
    lst.write_text((f"file '{old}'\noutpoint {cut:.6f}\n" if start else "") + f"file '{tail}'\n"
                   + (f"file '{old}'\ninpoint {after / D.FPS:.6f}\n" if after < total else ""))
    if run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-map", "0:v:0", "-an", "-sn",
            "-c:v", "copy", raw]).returncode or D.frames_of(raw) != total:
        sys.exit(f"{unit}: join failed or {raw.name} has {D.frames_of(raw)} frames (want {total})")

    if raw_only:
        if not even_pts(raw, total, zero=False):
            sys.exit(f"{unit}: frame times in {raw.name} are not evenly spaced")
        z = rd / "raw.zero.mp4"        # the same packets, counted from 0
        if run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-map", "0:v:0", "-c", "copy", z]).returncode or not even_pts(z, total):
            sys.exit(f"{unit}: could not bring {raw.name} to start at 0")
        z.replace(raw)
    if raw_only:
        checks = {"decode": run(["ffmpeg", "-v", "error", "-i", raw, "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True).stderr.strip() == "",
                  "head_same": start == 0 or frame_md5(raw, max(0, start - 60), 60) == frame_md5(old, max(0, start - 60), 60),
                  "after_same": after >= total or frame_md5(raw, after, 60) == frame_md5(old, after, 60),
                  "last_same": after >= total or frame_md5(raw, total - 30, 30) == frame_md5(old, total - 30, 30)}
        print(unit, json.dumps(checks))
        if not all(checks.values()):
            sys.exit(f"{unit}: a check failed; {raw.name} left for inspection")
        raw.replace(rd / "raw.mp4"); lst.unlink()
        print(f"{unit}: renders/raw.mp4 = the film's picture with the new {g['id']} (frames {start}..{after - 1}); now sound.py and deliver.py compose")
        return
    if not even_pts(raw, total, zero=False):
        sys.exit(f"{unit}: frame times in {raw.name} are not evenly spaced")
    new = rd / f"{unit}-final.new.mp4"
    T0, T1 = D.CFG["captions"]["tracks"][:2]
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", old, "-map", "0:v:0", "-map", "1:a:0", "-map", "1:s?",
           "-c", "copy", "-map_metadata", "1", "-map_chapters", "1",
           "-metadata:s:s:0", f"language={T0['lang']}", "-metadata:s:s:0", f"title={T0['title']}",
           "-metadata:s:s:1", f"language={T1['lang']}", "-metadata:s:s:1", f"title={T1['title']}",
           "-disposition:s:0", "default", "-disposition:s:1", "0", "-movflags", "+faststart", new]
    if run(cmd).returncode:
        sys.exit(f"{unit}: mux failed")

    # checks: frame count, a clean decode, the head and the sound untouched, captions kept
    checks = {
        "frames": D.frames_of(new) == total,
        "even_times": even_pts(new, total),
        "decode": run(["ffmpeg", "-v", "error", "-i", new, "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True).stderr.strip() == "",
        "audio_same": stream_md5(new, "0:a:0") == stream_md5(old, "0:a:0"),
        "subs_same": all(stream_md5(new, f"0:s:{i}") == stream_md5(old, f"0:s:{i}") for i in (0, 1)),
        "head_same": frame_md5(new, max(0, start - 60), 60) == frame_md5(old, max(0, start - 60), 60),
        "first_frames_same": frame_md5(new, 0, 30) == frame_md5(old, 0, 30),
    }
    print(unit, json.dumps(checks))
    if not all(checks.values()):
        sys.exit(f"{unit}: a check failed; {new.name} left for inspection, the film is unchanged")
    if not keep.exists():
        final.rename(keep)
    new.replace(final)
    raw.unlink()
    lst.unlink()
    print(f"{unit}: {final.name} now ends with the new {g['id']} ({dur} frames from frame {start}); the old film is {keep.name}")


if __name__ == "__main__":
    course, argv = coursekit.pop_course(sys.argv[1:])
    keep_name = next((argv[i + 1] for i, x in enumerate(argv[:-1]) if x == "--keep"), "before-splice")
    a = [x for x in argv if not x.startswith("--") and x != keep_name]
    if not a:
        sys.exit(__doc__)
    D.COURSE = coursekit.find_course(course)
    D.CFG = coursekit.load(D.COURSE)
    main(a[0], a[1] if len(a) > 1 else None, "--raw" in argv, "--current" in argv, keep_name)
