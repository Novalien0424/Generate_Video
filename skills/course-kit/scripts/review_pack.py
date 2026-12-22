"""Stills-only review pack for one unit (opus-video-pipeline references/review.md §2).

    python review_pack.py [--course PATH] u01

Reads <unit>/renders/<unit>-final.mp4 and writes <unit>/renders/qa/pack/:
  stills/NN_<cue>.jpg   24 stills at 960 px, spread over every scene (0.6 s after the cue, beat complete)
  contact_1.jpg, _2.jpg the 24 stills tiled 4x3 at 480 px per tile
  phone_1.jpg, _2.jpg   the same at 360 px per tile (phone check)
  strip_<name>.jpg      12 frames over 1.2 s at key motion moments: the ones <unit>/work/review-strips.json names
                        ({"name": "S03-b05", …}: a cue id per strip), else six cues spread evenly over the film
  timing.md             every cue: id, time, spoken words
  BRIEF.md, TREATMENT.md, STORYBOARD.md, FACTS.md, report.json
Existing files are overwritten in place; nothing is deleted.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

COURSE = None   # the course folder (set by the command line)


def strips_for(unit, cues):
    """name → cue id: <unit>/work/review-strips.json, else six cues spread evenly over the film."""
    f = COURSE / unit / "work" / "review-strips.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    n = min(6, len(cues))
    picks = [cues[round((i + 0.5) * len(cues) / n - 0.5)] for i in range(n)]
    return {c["id"]: c["id"] for c in picks}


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
    STRIPS = {unit: strips_for(unit, cues)}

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
    course, args = coursekit.pop_course(sys.argv[1:])
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    COURSE = coursekit.find_course(course)
    if not (COURSE / args[0]).is_dir():
        sys.exit(__doc__)  # a bad argument (e.g. --help) used to create an empty <arg>/renders/qa tree
    main(args[0])
