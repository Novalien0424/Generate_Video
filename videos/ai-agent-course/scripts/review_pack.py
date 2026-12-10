"""Stills-only review pack for one unit (pipeline references/review.md §2).

    $PY videos/ai-agent-course/scripts/review_pack.py ep03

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

# videos/ai-agent-course (copied from videos/cloud-course/scripts, 2026-12-08); COURSE_ROOT points at a scratch copy instead
COURSE = Path(os.environ.get("COURSE_ROOT") or os.environ.get("CLOUD_COURSE_ROOT") or Path(__file__).resolve().parents[1])

STRIPS = {  # moments shown as strips in the review pack: name → cue id of <unit>/work/cues.json
    "ep03": {"hook_typing": "S01-b01", "first_is_yu": "S03-b03", "reread_all": "S06-b04", "digits_run": "S06-b08",
             "the_wheel": "S07-b05", "board_bandong": "S09-b03", "made_up_name": "S12-b03", "back_door": "S13-b02",
             "takeaway": "S14-b04", "next_episode": "S14-b10"},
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
    if len(sys.argv) != 2 or sys.argv[1].startswith("-") or not (COURSE / sys.argv[1]).is_dir():
        sys.exit(__doc__)  # a bad argument (e.g. --help) used to create an empty <arg>/renders/qa tree
    main(sys.argv[1])
