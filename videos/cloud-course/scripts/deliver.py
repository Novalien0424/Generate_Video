"""Delivery pipeline for one unit of the cloud course: render groups, join, compose, verify.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/deliver.py ch01 render [A B C]   # delivery renders (skips up-to-date groups)
    $PY videos/cloud-course/scripts/deliver.py ch01 join             # frame-exact concat → renders/raw.mp4
    $PY videos/cloud-course/scripts/deliver.py ch01 compose          # voice + bed + sfx + soft subs → renders/<unit>-final.mp4
    $PY videos/cloud-course/scripts/deliver.py ch01 verify           # verify.py (size, fps, sync, loudness, contact sheet)
    $PY videos/cloud-course/scripts/deliver.py ch01 all

Pinned engine only (hyperframes@0.9.41), fast capture off (macOS bug #5415 not re-tested on 0.9.x),
segmented capture with one resume attempt. Nothing here calls a paid service.
A group is re-rendered only when its index.html or compositions are newer than its render.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
REPO = COURSE.parents[1]
PIPE = REPO / "skills" / "opus-video-pipeline" / "scripts"
PIN = "hyperframes@0.9.41"
FPS = 30
ENV = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1", HYPERFRAMES_NO_TELEMETRY="1", HF_SEGMENTED_CAPTURE="true")


def frames_of(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True)
    return int(r.stdout.strip() or -1)


def timeline(unit):
    return json.loads((COURSE / unit / "work" / "timeline.json").read_text())


def group_frames(tl):
    out = {}
    for s in tl["scenes"]:
        out[s["group"]] = out.get(s["group"], 0) + s["dur_f"]
    return out


def newest_source(proj):
    files = [proj / "index.html", *sorted((proj / "compositions").glob("*.html")), *sorted((proj / "assets").rglob("*"))]
    return max(f.stat().st_mtime for f in files if f.is_file())


def render(unit, groups):
    tl = timeline(unit)
    want = group_frames(tl)
    rd = COURSE / unit / "renders" / "groups"
    logs = COURSE / unit / "work" / "render-logs"
    rd.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    ok = True
    for g in groups or sorted(want):
        proj = COURSE / unit / "hf" / g
        out = rd / f"{g}.mp4"
        if out.exists() and out.stat().st_mtime > newest_source(proj) and frames_of(out) == want[g]:
            print(f"{unit} {g}: up to date ({want[g]} frames)")
            continue
        base = ["caffeinate", "-i", "npx", "-y", PIN, "render", ".", "--quality", "delivery", "--fps", str(FPS),
                "--experimental-fast-capture=false", "--workers", "auto", "-o", os.path.relpath(out, proj)]
        t0 = time.time()
        with open(logs / f"{g}.log", "w") as log:
            r = subprocess.run(base, cwd=proj, env=ENV, stdout=log, stderr=subprocess.STDOUT)
        if r.returncode != 0:
            with open(logs / f"{g}.log", "a") as log:
                r = subprocess.run(base + ["--resume"], cwd=proj, env=ENV, stdout=log, stderr=subprocess.STDOUT)
        got = frames_of(out) if out.exists() else -1
        good = r.returncode == 0 and got == want[g]
        ok &= good
        print(f"{unit} {g}: {'OK' if good else 'FAIL'} exit {r.returncode}, {got} frames (want {want[g]}), "
              f"{time.time() - t0:.0f} s, log {logs / (g + '.log')}")
    return ok


def join(unit):
    tl = timeline(unit)
    rd = COURSE / unit / "renders"
    lst = COURSE / unit / "work" / "groups.txt"
    parts = [rd / "groups" / f"{g}.mp4" for g in sorted(group_frames(tl))]
    missing = [str(p) for p in parts if not p.exists()]
    if missing:
        print("join: missing", missing)
        return False
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    raw = rd / "raw.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-an", "-c:v", "copy",
                        str(raw)])
    got = frames_of(raw)
    print(f"join: {raw} {got} frames (timeline {tl['total_f']})")
    return r.returncode == 0 and got == tl["total_f"]


def compose(unit):
    w = COURSE / unit / "work"
    rd = COURSE / unit / "renders"
    out = rd / f"{unit}-final.mp4"
    cmd = [sys.executable, str(PIPE / "compose.py"), "--video", str(rd / "raw.mp4"), "--voice", str(w / "narration.wav"),
           "--subs", str(w / "captions.srt"), "--subs-mode", "soft", "--out", str(out)]
    # Levels: the voice measures -17.6 LUFS and the code-made bed -21.3 LUFS, so -5 dB puts the bed about
    # 9 LU under the voice before ducking (the previous, accepted course sat 7.6 LU under with a denser bed).
    # The effects stem is already trimmed under speech by sound.py; +2 dB keeps its stamp just under voice peaks.
    if (w / "bed.wav").exists():
        cmd += ["--music", str(w / "bed.wav"), "--music-db", "-5"]
    if (w / "sfx.wav").exists():
        cmd += ["--sfx", str(w / "sfx.wav"), "--sfx-db", "2"]
    cmd += sys.argv[3:] if len(sys.argv) > 3 and sys.argv[2] == "compose" else []
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode == 0


def verify(unit):
    w = COURSE / unit / "work"
    out = COURSE / unit / "renders" / f"{unit}-final.mp4"
    # one contact-sheet still per beat: the picture 0.2 s after each cue (verify adds the 0.2 s)
    cues = json.loads((w / "cues.json").read_text())
    moments = w / "verify-moments.json"
    moments.write_text(json.dumps({"key_moments": [{"t": c["t"], "type": c["id"]} for c in cues]}, ensure_ascii=False))
    cmd = [sys.executable, str(PIPE / "verify.py"), "--final", str(out), "--timeline", str(moments),
           "--expect-size", "1920x1080", "--expect-fps", "30", "--max-frames", "200",
           "--qa-dir", str(COURSE / unit / "renders" / "qa")]
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode == 0


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    unit, c = argv[1], argv[2]
    if c == "render":
        ok = render(unit, argv[3:])
    elif c == "join":
        ok = join(unit)
    elif c == "compose":
        ok = compose(unit)
    elif c == "verify":
        ok = verify(unit)
    elif c == "all":
        ok = render(unit, []) and join(unit) and compose(unit) and verify(unit)
    else:
        sys.exit(__doc__)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv)
