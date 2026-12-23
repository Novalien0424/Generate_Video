"""Synthetic material for the kit's tests and smoke runs: fake takes (a quiet tone, one character every `step`
seconds) and a course made from the kit's templates. Offline; nothing here calls a service.

    python synth.py takes <course> <unit> [step]     # a take for every scene of <unit>/SCRIPT.md
"""
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
SCRIPTS = KIT / "scripts"
SR = 48000


def write_take(takes, unit, sid, text, dur=None, step=0.1, start=0.2):
    """A fake take: a quiet tone as WAV bytes under the .mp3 name (ffmpeg sniffs the content), one character per
    `step` s from `start` s, so with step 0.1 every character starts exactly on a frame edge."""
    takes = Path(takes)
    takes.mkdir(parents=True, exist_ok=True)
    dur = dur or round(start + step * len(text) + 0.4, 3)
    n = int(dur * SR)
    pcm = (0.1 * np.sin(2 * np.pi * 220 * np.arange(n) / SR) * 32767).astype("<i2")
    with wave.open(str(takes / f"{unit}-{sid}.mp3"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    timing = [{"char": ch, "start": round(start + step * i, 3), "end": round(start + step * (i + 1), 3), "coverage": 1.0}
              for i, ch in enumerate(text)]
    (takes / f"{unit}-{sid}.json").write_text(json.dumps({"clean_text": text, "clean_timing": timing}, ensure_ascii=False),
                                             encoding="utf-8")


def narrations(script_text):
    """{sid: narration} from a SCRIPT.md."""
    out = {}
    for b in re.split(r"\n(?=## S\d+\w* \|)", script_text)[1:]:
        sid = re.match(r"## (S\d+\w*) \|", b).group(1)
        out[sid] = re.search(r"NARRATION:\n(.*?)\nVISUAL:\n", b, re.S).group(1).strip()
    return out


def takes_for(course, unit, step=0.25):
    course = Path(course)
    for sid, text in narrations((course / unit / "SCRIPT.md").read_text(encoding="utf-8")).items():
        write_take(course / unit / "work/voice/takes", unit, sid, text, step=step)


def make_course(folder, unit="u01", title="測試課程"):
    """A course from the kit's templates with one unit, through the kit's own scripts."""
    py = sys.executable
    subprocess.run([py, str(SCRIPTS / "new_course.py"), str(folder), "--title", title], check=True, capture_output=True,
                   env={**os.environ, "ELEVENLABS_API_KEY": "test-key-never-sent"})   # course.json as the template, on any computer
    subprocess.run([py, str(SCRIPTS / "new_unit.py"), "--course", str(folder), unit], check=True, capture_output=True)
    return Path(folder)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "takes":
        takes_for(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.25)
        print("takes written")
    else:
        sys.exit(__doc__)
