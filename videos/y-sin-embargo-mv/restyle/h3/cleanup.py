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
  * control variants used only by finished experiments (listed in RETIRED_CONTROLS)
  * refs_work/ (unchosen picture seeds; scores live in refs/REFS.json), refs_smoke/ (CG stand-ins)
  * master/*_seed_*.png except the chosen ones, master/*.log; master_anime/*_anime_seed_*.png once that person's
    *_ANIME_MASTER.png exists (the candidates sheet stays); refs_anime_work/
KEEP also: source_mars/ (the user's reference photos), master_anime/*_ANIME_MASTER.png + prompts + sheet.
  * ComfyUI input/h3/ (copied pictures, re-staged per run), reports/*/tmp/, download logs
"""
import argparse
import json
import shutil
from pathlib import Path

H3 = Path(__file__).resolve().parent
COMFY = Path.home() / "ComfyUI-H3"
DRIVE_TESTS = (Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video"
               / "Y_sin_embargo_MV_動畫音樂影片/H3_local_restyle_tests")
RETIRED_CONTROLS = ["passes/N08/depth_nohb"]
CHOSEN_MASTERS = {"hy_master_seed_66.png", "hai_master_seed_27.png"}
CHOSEN_ANIME = {"hsiaoyun_anime_seed_3.png", "hai_anime_seed_22.png"}        # anime master seeds to keep beside <person>_ANIME_MASTER.png (filled when chosen)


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
    doomed += [(H3 / c, "control of a finished experiment") for c in RETIRED_CONTROLS if (H3 / c).exists()]
    for d, why in ((H3 / "refs_work", "unchosen picture seeds"), (H3 / "refs_smoke", "CG stand-in pictures"),
                   (H3 / "refs_anime_work", "unchosen anime picture seeds"),
                   (COMFY / "input/h3", "pictures copied into ComfyUI (re-staged per run)")):
        if d.exists():
            doomed.append((d, why))
    doomed += [(f, "unchosen master candidate") for f in (H3 / "master").glob("*_seed_*.png")
               if f.name not in CHOSEN_MASTERS]
    doomed += [(f, "generation log") for f in (H3 / "master").glob("*.log")]
    if any((H3 / "master_anime").glob("*_ANIME_MASTER.png")):   # only once a master is chosen
        doomed += [(f, "unchosen anime master candidate") for f in (H3 / "master_anime").glob("*_anime_seed_*.png")
                   if not (H3 / "master_anime" / f"{f.name.split('_anime_seed_')[0]}_ANIME_MASTER.png").exists()
                   or f.name not in CHOSEN_ANIME]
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
