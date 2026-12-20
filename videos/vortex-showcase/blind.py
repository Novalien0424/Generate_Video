#!/usr/bin/env python3
"""Give films neutral names at random, so nobody judging them knows who built which.

  ../../.venv-mv/bin/python blind.py --out renders/blind-look --labels P Q R S T U -- a.mp4 b.mp4 ...

Each input is re-encoded with the same settings and no metadata to <out>/<label>.mp4. The
assignment goes to <out>/key/KEY.json (mode 600). The main session does not open that file
until the judging it protects is over; `--reveal <out>` prints it.
"""
import argparse, json, os, pathlib, random, subprocess, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--out"); ap.add_argument("--labels", nargs="+")
ap.add_argument("--reveal"); ap.add_argument("files", nargs="*")
a = ap.parse_args()
if a.reveal:
    print((pathlib.Path(a.reveal) / "key/KEY.json").read_text()); sys.exit(0)
if not (a.out and a.labels and len(a.labels) == len(a.files)):
    sys.exit("need --out, and as many --labels as files")
out = pathlib.Path(a.out); (out / "key").mkdir(parents=True, exist_ok=True)
if (out / "key/KEY.json").exists():
    sys.exit(f"{out} already holds a key: choose a new folder")
order = list(a.files); random.SystemRandom().shuffle(order)
key = {}
for label, src in zip(a.labels, order):
    dst = out / f"{label}.mp4"
    has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                "stream=index", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-map_metadata", "-1", "-map_chapters", "-1",
           "-fflags", "+bitexact", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    cmd += ["-c:a", "aac", "-b:a", "320k"] if has_audio else ["-an"]
    subprocess.run(cmd + [str(dst)], check=True)
    key[label] = src
kp = out / "key/KEY.json"; kp.write_text(json.dumps(key, indent=1) + "\n"); os.chmod(kp, 0o600)
now = None
for label in a.labels:  # same modification time on every file, so the order made says nothing
    p = out / f"{label}.mp4"; now = now or p.stat().st_mtime; os.utime(p, (now, now))
print(f"wrote {len(key)} films to {out}; key not shown")
