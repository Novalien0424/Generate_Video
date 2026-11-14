"""Stills-only review pack for one unit (pipeline references/review.md §2).

    $PY videos/cloud-course/scripts/review_pack.py ch01

Reads chNN/renders/chNN-final.mp4 and writes chNN/renders/qa/pack/:
  stills/NN_<cue>.jpg   24 stills at 960 px, spread over every scene (0.6 s after the cue, beat complete)
  contact_1.jpg, _2.jpg the 24 stills tiled 4x3 at 480 px per tile
  phone_1.jpg, _2.jpg   the same at 360 px per tile (phone check)
  strip_<name>.jpg      12 frames over 1.2 s at six key motion moments
  timing.md             every cue: id, time, spoken words
  BRIEF.md, TREATMENT.md, STORYBOARD.md, FACTS.md, report.json
Existing files are overwritten in place; nothing is deleted.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# videos/cloud-course; CLOUD_COURSE_ROOT points every script at a scratch copy of the course instead
COURSE = Path(os.environ.get("CLOUD_COURSE_ROOT") or Path(__file__).resolve().parents[1])

STRIPS = {
    "ch01": {"hook_tap": "S01-b02", "order_confirmed": "S01-b04", "recalc_stamp": "S04-b07", "cloud_lid": "S07-b02",
             "replay": "S08-b14", "end_card": "S10-b10"},
    "ch02": {"hook_noon": "S01-b01", "menu_freezes": "S01-b05", "the_split": "S03-b01", "queue_note": "S05-b07",
             "timeout": "S06-b10", "laptop_vs_server": "S09-b10"},
    "ch03": {"hook_fail": "S01-b05", "the_quote": "S01-b07", "seal_the_crate": "S03-b02", "break_a_file": "S05-b10",
             "replace_in_seconds": "S05-b14", "card_takes_ecr": "S08-b13"},
    "ch04": {"order_fails": "S01-b06", "empty_lot": "S02-b07", "dns_answers": "S02-b10", "key_copied": "S04-b05",
             "still_there": "S08-b12", "battery_dies": "S08-b15"},
}


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def main(unit):
    w = COURSE / unit / "work"
    final = COURSE / unit / "renders" / f"{unit}-final.mp4"
    pack = COURSE / unit / "renders" / "qa" / "pack"
    (pack / "stills").mkdir(parents=True, exist_ok=True)
    tl = json.loads((w / "timeline.json").read_text())
    cues = json.loads((w / "cues.json").read_text())
    by_id = {c["id"]: c for c in cues}
    total = tl["total"]

    # 24 picks: frame 0, then cues spread evenly over the film, at least two per scene
    picks = []
    per_scene = {}
    for c in cues:
        per_scene.setdefault(c["scene"], []).append(c)
    want = 23
    share = {s: max(2, round(want * len(v) / len(cues))) for s, v in per_scene.items()}
    while sum(share.values()) > want:
        s = max(share, key=lambda k: share[k])
        share[s] -= 1
    for s, v in per_scene.items():
        n = share[s]
        idx = sorted({round((i + 0.5) * len(v) / n - 0.5) for i in range(n)})
        picks += [v[i] for i in idx]
    stills = []
    out0 = pack / "stills" / "00_frame0.jpg"
    ff("-ss", "0", "-i", str(final), "-frames:v", "1", "-vf", "scale=960:-2", str(out0))
    stills.append(out0)
    for k, c in enumerate(sorted(picks, key=lambda c: c["t"]), 1):
        t = min(total - 0.1, c["t"] + 0.6)
        out = pack / "stills" / f"{k:02d}_{c['id']}.jpg"
        ff("-ss", f"{t:.3f}", "-i", str(final), "-frames:v", "1", "-vf", "scale=960:-2", str(out))
        stills.append(out)
    for name, px in (("contact", 480), ("phone", 360)):
        for k in range(0, len(stills), 12):
            lst = pack / "list.txt"
            lst.write_text("".join(f"file '{p}'\n" for p in stills[k:k + 12]))
            ff("-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"scale={px}:-2,tile=4x3:padding=4", "-frames:v", "1",
               str(pack / f"{name}_{k // 12 + 1}.jpg"))
    for name, cid in STRIPS[unit].items():
        t = max(0.0, by_id[cid]["t"] - 0.2)
        ff("-ss", f"{t:.3f}", "-t", "1.2", "-i", str(final), "-vf", "fps=10,scale=320:-2,tile=6x2", "-frames:v", "1",
           str(pack / f"strip_{name}.jpg"))
    rows = ["| cue | time | spoken words (the move for this beat finishes as these words begin) |", "|---|---|---|"]
    rows += [f"| {c['id']} | {c['t']:.2f} s | {c['cue']} |" for c in cues]
    rows += ["", "Still file names carry the cue id; each still is taken 0.6 s after its cue.",
             "Strips: 12 frames over 1.2 s starting 0.2 s before the cue: " +
             ", ".join(f"strip_{n}.jpg = {c}" for n, c in STRIPS[unit].items()) + "."]
    (pack / "timing.md").write_text("\n".join(rows) + "\n")
    for src, dst in ((COURSE / "BRIEF.md", "BRIEF.md"), (COURSE / "TREATMENT.md", "TREATMENT.md"),
                     (COURSE / unit / "STORYBOARD.md", "STORYBOARD.md"), (COURSE / unit / "FACTS.md", "FACTS.md"),
                     (COURSE / unit / "renders" / "qa" / "report.json", "report.json")):
        shutil.copy2(src, pack / dst)
    print(len(stills), "stills,", len(STRIPS[unit]), "strips ->", pack)


if __name__ == "__main__":
    main(sys.argv[1])
