"""Remove generation leftovers; keep only videos, prompts, essential records and final outputs.

  python3 restyle/h3/cleanup.py            # dry run: list what would go and how much
  python3 restyle/h3/cleanup.py --apply    # delete

KEEP (never touched): exported videos on Drive (H3_local_restyle_tests), prompts/ identity.json staging.json
refsets/, runs/*.json + *_usage.csv (settings, timings, memory), reports/*.md|json|jpg|mp4, refs/ (chosen
pictures) + REFS.json, master/*MASTER.png + prompts + candidates_sheet.jpg, the code, control frames that a
queued or running job still needs.
DELETE:
  * ComfyUI stage files output/h3_stages/<run>*.pt of FINISHED runs (runs/<run>.json exists)
  * ComfyUI frame folders output/h3/<run>/ once that run's clip is exported to Drive AND no run of the same tag
    is still in progress (its report/preview would need the frames)
  * passes/*/depth_raw* (16-bit Blender depth; control frames already made; re-render in ~1 min)
  * control variants of retired sizes/experiments (RETIRED_CONTROLS: 864 depth, 1344, no-head-blur)
  * restyle/h3/*.log batch logs once no batch is running (timings/memory are in runs/)
  * refs_work/ (unchosen picture seeds; scores live in refs/REFS.json), refs_smoke/ (CG stand-ins)
  * master/*_seed_*.png except the chosen ones, master/*.log; master_anime/*_anime_seed_*.png once that person's
    *_ANIME_MASTER.png exists (the candidates sheet stays); refs_anime_work/
KEEP also: source_mars/ (the user's reference photos), master_anime/*_ANIME_MASTER.png + prompts + sheet.
  * ComfyUI input/h3/ (copied pictures, re-staged per run), reports/*/tmp/, download logs
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

H3 = Path(__file__).resolve().parent
COMFY = Path.home() / "ComfyUI-H3"
DRIVE_TESTS = (Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video"
               / "Y_sin_embargo_MV_動畫音樂影片/H3_local_restyle_tests")
# control variants of retired experiments; the film is fixed at 1024x576 (user, 2026-10-06), so only depth_1024 stays
RETIRED_CONTROLS = ["passes/*/depth_nohb", "passes/*/depth", "passes/*/depth_1344"]
CHOSEN_MASTERS = {"hy_master_seed_66.png", "hai_master_seed_27.png"}


def run_of(stage_file):
    n = stage_file.name.removesuffix(".pt")
    for suf in ("_control", "_mid", "_out"):
        n = n.removesuffix(suf)
    return n


def size(p):
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    finished = {p.stem for p in (H3 / "runs").glob("*.json")}
    # runs in progress: stage files without a finished record
    active = {run_of(f) for f in (COMFY / "output/h3_stages").glob("*.pt")}
    active = {a for a in active if a not in finished}
    active_tags = {a.split("_", 1)[1] for a in active}
    exported = {f.name.split("__")[0].removeprefix("YSE_H3_") for f in (DRIVE_TESTS / "clips").glob("YSE_H3_*.mp4")}
    doomed = []
    for f in (COMFY / "output/h3_stages").glob("*.pt"):
        if run_of(f) in finished:
            doomed.append((f, "stage file of a finished run"))
    for d in (COMFY / "output/h3").iterdir() if (COMFY / "output/h3").exists() else []:
        tag = d.name.split("_", 1)[1] if "_" in d.name else ""
        if d.is_dir() and d.name in exported and tag not in active_tags:
            doomed.append((d, "frames; clip exported to Drive"))
    doomed += [(d, "raw Blender depth (control already made)") for d in H3.glob("passes/*/depth_raw*")]
    doomed += [(d, "control of a retired size/experiment") for c in RETIRED_CONTROLS for d in H3.glob(c)
               if d.is_dir() and not any(d.name in a for a in active)]
    for d, why in ((H3 / "refs_work", "unchosen picture seeds"), (H3 / "refs_smoke", "CG stand-in pictures"),
                   (H3 / "refs_anime_work", "unchosen anime picture seeds"),
                   (COMFY / "input/h3", "pictures copied into ComfyUI (re-staged per run)")):
        if d.exists():
            doomed.append((d, why))
    doomed += [(f, "unchosen master candidate") for f in (H3 / "master").glob("*_seed_*.png")
               if f.name not in CHOSEN_MASTERS]
    doomed += [(f, "generation log") for f in (H3 / "master").glob("*.log")]
    # anime candidates of a person whose <person>_ANIME_MASTER.png exists (the chosen seed is copied into it;
    # candidates_sheet*.jpg keeps the record of all of them)
    doomed += [(f, "anime master candidate (chosen one is <person>_ANIME_MASTER.png)")
               for f in (H3 / "master_anime").glob("*_anime_seed_*.png")
               if (H3 / "master_anime" / f"{f.name.split('_anime_seed_')[0]}_ANIME_MASTER.png").exists()]
    # batch logs: timings/memory live in runs/*.json + *_usage.csv; keep them while any batch is still running
    busy = subprocess.run(["pgrep", "-f", "restyle/h3/batches/|restyle/h3/runs_|comfy_staged.py"], capture_output=True).returncode == 0
    if not busy:
        doomed += [(f, "batch log (records are in runs/)") for f in H3.glob("*.log")]
    doomed += [(d, "segment pieces") for d in (H3 / "reports").glob("*/tmp")]
    doomed += [(f, "download log") for f in COMFY.glob("download*.log")]
    total = 0
    for p, why in doomed:
        s = size(p)
        total += s
        print(f"{'DELETE' if args.apply else 'would delete'}  {s / 1e6:9.1f} MB  {p}  ({why})")
        if args.apply:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    print(f"{'freed' if args.apply else 'would free'} {total / 1e9:.2f} GB in {len(doomed)} items; "
          f"protected in-progress runs: {sorted(active) or 'none'}")


if __name__ == "__main__":
    main()
