"""Stills-only review pack from renders/final.mp4 (pipeline review.md §2): scene-midpoint stills
(captions burned), 12-frame strips for the key motion moments, timing table, design records."""
import json
import shutil
import subprocess
from pathlib import Path
from script_io import ROOT

PACK = ROOT / "renders/qa/pack"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def main():
    if PACK.exists():
        shutil.rmtree(PACK)
    (PACK / "stills").mkdir(parents=True)
    final = ROOT / "renders/final.mp4"
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    picks = [s for s in tl["sections"] if not s["id"].startswith("R")]
    for s in picks:
        t = s["start"] + s["dur"] * (0.62 if s["type"] != "flip" else 0.3)
        ff("-ss", f"{t:.2f}", "-i", str(final), "-frames:v", "1", "-vf", "scale=960:-2",
           str(PACK / f"stills/{s['start']:07.2f}_{s['id']}.jpg"))
    stills = sorted((PACK / "stills").glob("*.jpg"))
    for k in range(0, len(stills), 12):
        lst = PACK / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in stills[k:k + 12]))
        ff("-f", "concat", "-safe", "0", "-i", str(lst), "-vf", "scale=480:-2,tile=4x3:padding=4", "-frames:v", "1",
           str(PACK / f"contact_{k // 12 + 1}.jpg"))
    sec = {s["id"]: s for s in tl["sections"]}
    moments = {"hook_0s": 0.0, "chat_to_flip_V1": sec["F1"]["start"] - 0.3,
               "flip_page_V2": sec["F2"]["start"] + 0.8 + 2 * 2.0 - 0.3, "round_card_R3": sec["R3"]["start"] - 0.2,
               "stamps_S13": sec["S13"]["start"] + 3.0, "ending": sec["S43"]["start"] + sec["S43"]["dur"] - 4.0}
    for name, t in moments.items():
        ff("-ss", f"{max(0, t):.2f}", "-t", "1.2", "-i", str(final), "-vf", "fps=10,scale=320:-2,tile=6x2", "-frames:v", "1",
           str(PACK / f"strip_{name}.jpg"))
    rows = ["| section | start | spoken anchor → first visual beat |", "|---|---|---|"]
    for s in tl["sections"]:
        rows.append(f"| {s['id']} {s['title']} | {s['start']:.2f}s | {s['dur']:.2f}s |")
    (PACK / "timing.md").write_text("\n".join(rows) + "\n")
    for f in ("BRIEF.md", "TREATMENT.md", "FACTS.md", "SCRIPT.md"):
        shutil.copy2(ROOT / f, PACK / f)
    print(len(stills), "stills,", len(moments), "strips ->", PACK)


if __name__ == "__main__":
    main()
