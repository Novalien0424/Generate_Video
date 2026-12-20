#!/usr/bin/env python3
"""Build a stills-only review pack from a rendered film or part.

  ../../.venv-mv/bin/python pack.py --video renders/blind-look1/P.mp4 --out renders/qa/P \
      --start 13.096 --scenes S02a S02b S02c

--start is the film time of the file's first frame. Writes into --out:
  frames/<cue>.jpg       one frame 0.5 s after every cue of the named scenes (960 px)
  contact_sheet_NN.jpg   those frames in order, labelled, 16 to a sheet
  phone_sheet_NN.jpg     the same at 390 px per frame (what a phone held upright shows)
  strip_<cue>.jpg        12 frames from 0.2 s before to 1.0 s after each cue (6x2, 320 px)
  first_frames.jpg       the first two frames of every scene, side by side
  timing.md              cue, film time, words, and the still stretches freezedetect lists
"""
import argparse, json, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--video", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--scenes", nargs="*")
ap.add_argument("--settle", type=float, default=0.5)
a = ap.parse_args()
cj = json.loads((HERE / "work/cues.json").read_text())
scenes = [s for s in cj["scenes"] if not a.scenes or s["id"] in a.scenes]
cues = [c for c in cj["cues"] if not a.scenes or c["scene"] in a.scenes]
out = pathlib.Path(a.out); (out / "frames").mkdir(parents=True, exist_ok=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video],
                           capture_output=True, text=True).stdout)
ff = lambda *x: subprocess.run(["ffmpeg", "-v", "error", "-y", *x], check=True)


def grab(t, dst, w):
    t = min(max(t - a.start, 0), dur - 0.03)
    ff("-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-vf", f"scale={w}:-2", "-q:v", "3", str(dst))


names = []
for i, c in enumerate(cues):
    nxt = cues[i + 1]["t"] if i + 1 < len(cues) else c["t"] + 9
    t = min(c["t"] + a.settle, (c["t"] + nxt) / 2 if nxt - c["t"] < 2 * a.settle else c["t"] + a.settle)
    f = out / "frames" / f"{c['id']}.jpg"; grab(t, f, 960); names.append((c, t, f))
    grab(t, out / "frames" / f"{c['id']}.phone.jpg", 390)
    s0 = max(c["t"] - 0.2 - a.start, 0)
    ff("-ss", f"{s0:.3f}", "-t", "1.2", "-i", a.video, "-vf", "fps=10,scale=320:-2,tile=6x2", "-frames:v", "1",
       "-q:v", "3", str(out / f"strip_{c['id']}.jpg"))
# the last settled frame of each scene (holds)
for s in scenes:
    f = out / "frames" / f"{s['id']}.end.jpg"; grab(s["span_end"] - 0.1, f, 960)
    grab(s["span_end"] - 0.1, out / "frames" / f"{s['id']}.end.phone.jpg", 390)
    names.append(({"id": s["id"] + ".end", "cue": "last frame of the scene"}, s["span_end"] - 0.1, f))
names.sort(key=lambda x: x[1])


def sheet(suffix, stem, w, cols, per):
    font = str(HERE / "assets/fonts/JetBrainsMono-Regular.ttf")
    for n, i in enumerate(range(0, len(names), per), 1):
        args = []
        for c, t, f in names[i:i + per]:
            src = str(f) if not suffix else str(f).replace(".jpg", suffix + ".jpg")
            args += ["-label", f"{c['id']}  {t:.2f} s", src]
        subprocess.run(["magick", "montage", "-background", "#111", "-fill", "white", "-font", font, "-pointsize", "17",
                        *args, "-tile", f"{cols}x", "-geometry", f"{w}x+6+6", "-quality", "82",
                        str(out / f"{stem}_{n:02d}.jpg")], check=True)


for old in list(out.glob("contact_sheet*.jpg")) + list(out.glob("phone_sheet*.jpg")):
    old.unlink()
sheet("", "contact_sheet", 640, 4, 16); sheet(".phone", "phone_sheet", 390, 4, 24)
pairs = []
for s in scenes:
    for k in (0, 1):
        f = out / "frames" / f"{s['id']}.first{k}.jpg"; grab(s["span_start"] + k / cj["fps"] + 0.001, f, 640); pairs.append(str(f))
subprocess.run(["magick", "montage", "-font", str(HERE / "assets/fonts/JetBrainsMono-Regular.ttf"), *pairs, "-tile", "2x", "-geometry", "+4+4", "-background", "#000", "-quality", "82",
                str(out / "first_frames.jpg")], check=True)
fz = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", "freezedetect=n=-50dB:d=2.5", "-map", "0:v", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
import re
spans = [(float(x), float(y)) for x, y in zip(re.findall(r"freeze_start: ([0-9.]+)", fz), re.findall(r"freeze_duration: ([0-9.]+)", fz))]
md = ["# Timing", "", "Film time = seconds from the start of the whole film. This file starts at film time "
      f"{a.start:.3f} s and runs {dur:.2f} s.", "", "| cue | film time | frame shown | on the words |", "|---|---|---|---|"]
md += [f"| {c['id']} | {c.get('t', t):.2f} | {t:.2f} | {c['cue']} |" for c, t, f in names]
md += ["", "## Stretches a still-picture scan lists (-50 dB, 2.5 s or longer; small-area motion counts as still)", ""]
md += [f"- film time {x + a.start:.2f} to {x + y + a.start:.2f} s ({y:.2f} s)" for x, y in spans] or ["- none"]
(out / "timing.md").write_text("\n".join(md) + "\n")
print(f"{out}: {len(names)} frames, {len(cues)} strips, {len(spans)} still stretches")
