"""Scan the delivery renders of a unit's groups for still spans and flat frames, before the film is joined.

    python render_scan.py [--course PATH] u01              # every group of the timeline
    python render_scan.py [--course PATH] u01 B C          # these groups
    python render_scan.py [--course PATH] u01 B --min 4    # only still spans of 4 s or more (default 2.5)

Reads renders/groups/<G>.mp4 (deliver.py render), work/timeline.json and work/cues.json; writes nothing.
  still  ffmpeg freezedetect at -50 dB: the picture does not change for --min seconds or more. Printed in group time and
         as scene, beat and offset from the beat's cue (`S06 b20+0.0s → S06 b21+1.3s`; `start` before the first cue).
         Title cards and end cards are listed like any other span.
  flat   every frame is read as a 96 x 54 grey thumbnail; a run whose standard deviation stays under 1.5 is one flat
         colour, nothing drawn. ffmpeg's blackdetect misses these: a scene that is not shown leaves the page colour,
         which is not black.

One summary line per group. Exit 1 when a still span or a flat run is found, or a render is missing, unreadable or not
the length the timeline gives its group (its times would name the wrong beats).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402
import deliver  # noqa: E402

MIN_S = 2.5
NOISE = "-50dB"
W, H = 96, 54
FLAT_SD = 1.5


# ---------------------------------------------------------------- pure: no ffmpeg, no files
def still_spans(text, end):
    """[(start, end)] in seconds from freezedetect's log; a span still open at the last frame ends at `end`."""
    out, start = [], None
    for kind, v in re.findall(r"freeze_(start|end): ([0-9.]+)", text):
        if kind == "start":
            start = float(v)
        elif start is not None:
            out.append((start, float(v)))
            start = None
    if start is not None:
        out.append((start, end))
    return out


def group_beats(cues, gid, fps):
    """[(seconds in the group's render, scene, beat)] in order. The group clock of cues.json, not the film clock: a
    group that is split in the film plays its scenes back to back in its render."""
    return sorted((c["frame_group"] / fps, c["scene"], c["beat"]) for c in cues if c["group"] == gid)


def locate(beats, t, fps):
    """`S06 b20+1.3s`: the last beat at or before t. Half a frame of slack, because ffmpeg prints six digits."""
    cur = None
    for b in beats:
        if b[0] <= t + 0.5 / fps:
            cur = b
    return f"{cur[1]} b{cur[2]:02d}+{max(0.0, t - cur[0]):.1f}s" if cur else "start"


def flat_runs(frames, sd=FLAT_SD):
    """(number of frames, [(first, last)] runs of flat frames) of an iterable of grey thumbnails (bytes)."""
    runs, start, n = [], None, 0
    for i, b in enumerate(frames):
        n = i + 1
        flat = np.frombuffer(b, dtype=np.uint8).std() < sd
        if flat and start is None:
            start = i
        elif not flat and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, n - 1))
    return n, runs


def report(name, stills, flats, beats, fps):
    """The lines printed for one group, the summary last."""
    out = [f"  still {a:7.2f}–{b:7.2f} s ({b - a:.1f} s)  {locate(beats, a, fps)} → {locate(beats, b, fps)}"
           for a, b in stills]
    out += [f"  flat  {a / fps:7.2f}–{(b + 1) / fps:7.2f} s (frames {a}–{b})  "
            f"{locate(beats, a / fps, fps)} → {locate(beats, (b + 1) / fps, fps)}" for a, b in flats]
    return out + [f"{name}: {'FAIL' if stills or flats else 'ok'}, {len(stills)} still span(s), {len(flats)} flat run(s)"]


# ---------------------------------------------------------------- ffmpeg
def freeze_log(mp4, min_s):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-vf", f"freezedetect=n={NOISE}:d={min_s}",
                        "-map", "0:v", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise ValueError(f"ffmpeg cannot read it: {r.stderr.strip()[-300:]}")
    return r.stderr


def thumbnails(mp4):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(mp4), "-map", "0:v", "-vf", f"scale={W}:{H},format=gray",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    with p.stdout:
        while len(b := p.stdout.read(W * H)) == W * H:
            yield b
    if p.wait():
        raise ValueError(f"ffmpeg exit {p.returncode} while reading its frames")


def scan(unit, gid, want, cues, fps, min_s):
    """Print one group's lines; True when it is clean."""
    name, mp4 = f"{unit} {gid}", deliver.COURSE / unit / "renders" / "groups" / f"{gid}.mp4"
    if want is None:
        print(f"{name}: FAIL, not a group of the timeline")
        return False
    if not mp4.is_file():
        print(f"{name}: FAIL, no delivery render at {mp4} (deliver.py {unit} render {gid})")
        return False
    try:
        n, flats = flat_runs(thumbnails(mp4))
        if n != want:
            raise ValueError(f"{n} frames, the timeline gives {want}: render it again")
        stills = still_spans(freeze_log(mp4, min_s), want / fps)
    except ValueError as e:
        print(f"{name}: FAIL, {mp4.name}: {e}")
        return False
    print("\n".join(report(name, stills, flats, group_beats(cues, gid, fps), fps)), flush=True)
    return not (stills or flats)


def main(argv):
    course, argv = coursekit.pop_course(argv)
    if not argv:
        sys.exit(__doc__)
    ap = argparse.ArgumentParser(prog="render_scan.py")
    ap.add_argument("unit")
    ap.add_argument("groups", nargs="*", metavar="G")
    ap.add_argument("--min", type=float, default=MIN_S, help="shortest still span reported, seconds (default 2.5)")
    a = ap.parse_intermixed_args(argv)
    deliver.COURSE = coursekit.find_course(course)
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found")
    tl = deliver.timeline(a.unit)
    want = deliver.group_frames(tl)
    cues = json.loads((deliver.COURSE / a.unit / "work/cues.json").read_text(encoding="utf-8"))
    clean = [scan(a.unit, g, want.get(g), cues, tl["fps"], a.min) for g in a.groups or want]
    sys.exit(0 if all(clean) else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
