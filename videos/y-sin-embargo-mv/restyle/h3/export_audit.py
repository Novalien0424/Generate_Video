"""Export every finished H3 run as named MP4s + side-by-side audit videos + an index, into an audit folder
(default: the project's Google Drive folder, synced by Google Drive for desktop).

  ~/ComfyUI-H3/.venv/bin/python restyle/h3/export_audit.py [--dest DIR]

Layout under DEST/H3_local_restyle_tests/:
  clips/       YSE_H3_<shot>_<run>.mp4                     generated frames, 24 fps, no audio
  audit/       YSE_H3_<shot>_<run>__AUDIT_blender-depth-h3.mp4   three panels, frame-aligned, labelled
  segments/    YSE_H3_segment_N04-N08_<run>.mp4            cut-trimmed shots joined, with the song
  refs/        master faces and reference pictures
  AUDIT_INDEX.csv, README.md
Existing files with the same name and size are skipped (re-run after new renders to add them).
"""
import argparse
import csv
import json
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

H3 = Path(__file__).resolve().parent
PROJ = H3.parent.parent
OUT = Path.home() / "ComfyUI-H3/output/h3"
DRIVE = Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video/Y_sin_embargo_MV_動畫音樂影片"

NOTES = {
    "smoke_taomate": "Mechanics smoke test. Blender CG faces as stand-in references (identity meaningless). CN 0.8/end 0.6.",
    "t1_cn1_end1": "Stand-in CG references. CN 1.0 to the end + night wording fix.",
    "t2_wrongctl": "CONTROL TEST: fed N06's depth on purpose. Output must follow N06 framing (it does).",
    "taomate_cn1": "Night 0. Real photoreal references. TaoMate 3-step, CN 1.0 to the end.",
    "taomate_stage": "N05 fix: staging text + back-view picture (two-character identity swap fixed).",
    "taomate_cn13_nohb": "Framing test: CN 1.3, depth without head blur.",
    "base20e_split": "Quality reference: 20 steps euler, CN end 0.6, sampling split 10+10.",
    "base20e_end1": "Quality reference: 20 steps euler, CN 1.0 to the end, split 10+10.",
    "acc8_end1": "Candidate film preset: Ref2VA Acc 8-step LoRA, CN 1.0 to the end, split 4+4.",
    "acc8_1024": "Night 1: Acc 8-step at 1024x576 (Uncle Hai's faces smeared at 864).",
    "acc8_1344": "Night 1: Acc 8-step at 1344x768, H3's native size (face-size test).",
    "anime_1024": "JAPANESE ANIME style (user, 2026-10-07): main character drawn from the user's Mars photos, Hai from "
                  "his master; anime reference pictures; Acc 8-step, CN 1.0 to the end, fixed 1024x576.",
}
PRESET_LABEL = {"taomate": "TaoMate3st", "acc8": "Acc8st", "base20": "Base20st-resms", "base20e": "Base20st-euler"}


def run_label(rec):
    lab = f"{PRESET_LABEL.get(rec['preset'], rec['preset'])}_cn{rec['cn_strength']:.1f}-end{rec['cn_end']:.1f}"
    if rec.get("split_steps"):
        lab += f"_split{rec['split_steps']}"
    ctl = Path(rec.get("control", "")).name
    if rec.get("refs_dir") == "refs_smoke":
        lab += "_CGstandinRefs"
    if rec.get("style", "photo") != "photo":
        lab = f"{rec['style'].upper()}_{lab}"
    if "nohb" in rec.get("tag", "") or ctl == "depth_nohb":
        lab += "_noHeadBlur"
    if rec["tag"] == "t2_wrongctl":
        lab += "_WRONGdepthN06"
    return f"{rec['tag']}__{lab}_seed{rec['seed']}_{rec['size'][0]}x{rec['size'][1]}_{rec['length']}f"


def write_mp4(frames_bgr, path, fps=24):
    h, w = frames_bgr[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                          "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
    for f in frames_bgr:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    p.wait()


def audit_frames(sid, rec, h3_files):
    refset = json.loads((H3 / "refsets" / f"{sid}.json").read_text())
    w = refset["window"]
    blender = sorted((PROJ / f"renders/shots/{sid}").glob("f_*.png"))
    ctl_dir = Path(rec.get("control") or (H3 / "passes" / sid / "depth"))
    ctl = sorted(ctl_dir.glob("c_*.png"))
    cut0, cut1 = w["pre"], w["pre"] + w["n"] - 1
    out = []
    for i, f in enumerate(h3_files):
        want = w["blend_first"] + i
        b = min(blender, key=lambda x: abs(int(x.stem[2:]) - want)) if blender else None
        tiles = []
        for name, im in (("BLENDER", cv2.imread(str(b)) if b else None),
                         ("DEPTH CONTROL", cv2.imread(str(ctl[min(i, len(ctl) - 1)])) if ctl else None),
                         ("H3 OUTPUT", cv2.imread(str(f)))):
            im = np.zeros((480, 864, 3), np.uint8) if im is None else im
            im = cv2.resize(im, (576, 320))
            cv2.rectangle(im, (0, 0), (576, 22), (0, 0, 0), -1)
            inside = "in cut" if cut0 <= i <= cut1 else "handle"
            cv2.putText(im, f"{name}  {sid}  frame {i:03d}  ({inside})", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                        (0, 255, 255), 1)
            tiles.append(im)
        out.append(np.hstack(tiles))
    return out


def same(src, dst):
    return dst.exists() and dst.stat().st_size == src.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(DRIVE))
    args = ap.parse_args()
    root = Path(args.dest) / "H3_local_restyle_tests"
    for sub in ("clips", "audit", "segments", "refs"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    rows = []
    legacy_ctl = {"t2_wrongctl": H3 / "passes/N06/depth", "taomate_cn13_nohb": H3 / "passes/N08/depth_nohb"}
    for rp in sorted((H3 / "runs").glob("*.json")):
        rec = json.loads(rp.read_text())
        if "stages" not in rec:
            continue
        rec.setdefault("control", str(legacy_ctl.get(rec["tag"], H3 / "passes" / rec["sid"] / "depth")))
        sid, tag = rec["sid"], rec["tag"]
        frames = sorted((OUT / f"{sid}_{tag}").glob("f_*.png"))
        ok = all(s["status"] == "success" for s in rec["stages"]) and len(frames) == rec["length"]
        lab = run_label(rec)
        base = f"YSE_H3_{sid}_{lab}"
        clip, aud = root / "clips" / f"{base}.mp4", root / "audit" / f"{base}__AUDIT_blender-depth-h3.mp4"
        if ok:
            if not clip.exists():
                write_mp4([cv2.imread(str(f)) for f in frames], clip)
            if not aud.exists():
                write_mp4(audit_frames(sid, rec, frames), aud)
        idr = {}
        rep = H3 / "reports" / tag / "report.json"
        if rep.exists():
            idr = json.loads(rep.read_text()).get("shots", {}).get(sid, {}).get("identity", {})
        st = {s["stage"]: s for s in rec["stages"]}
        samp = sum(s["seconds"] for s in rec["stages"] if s["stage"].startswith("samp"))
        her, hai = idr.get("hsiaoyun", {}), idr.get("hai", {})
        rows.append({
            "clip_file": f"clips/{clip.name}" if ok else "(run failed, no video)",
            "audit_file": f"audit/{aud.name}" if ok else "",
            "shot": sid, "run_tag": tag, "status": "ok" if ok else "FAILED",
            "preset": rec["preset"], "steps": rec.get("steps"), "lora": rec.get("lora") or "",
            "cn_strength": rec["cn_strength"], "cn_end": rec["cn_end"], "split_steps": rec.get("split_steps", 0),
            "refs": ("CG stand-ins" if rec.get("refs_dir") == "refs_smoke" else
                     "anime (her: user's Mars photos; Hai: s27, drawn)" if rec.get("style") == "anime" else
                     "photoreal (master #6 / Hai s27)"),
            "control": Path(rec.get("control", "")).parent.name + "/" + Path(rec.get("control", "")).name,
            "seed": rec["seed"], "size": f"{rec['size'][0]}x{rec['size'][1]}", "frames": rec["length"],
            "total_min": round(rec.get("seconds_total", 0) / 60, 1),
            "enc_s": st.get("enc", {}).get("seconds"), "ctl_s": st.get("ctl", {}).get("seconds"),
            "samp_s": round(samp, 1), "dec_s": st.get("dec", {}).get("seconds"),
            "s_per_frame": round(rec.get("seconds_total", 0) / rec["length"], 1) if ok else "",
            "peak_mem_gb": max((s.get("peak_footprint_gb") or 0) for s in rec["stages"]),
            "peak_swap_gb": max((s.get("peak_swap_gb") or 0) for s in rec["stages"]),
            "gpu_mean_samp_pct": next((s.get("gpu_mean_pct") for s in rec["stages"] if s["stage"].startswith("samp")), ""),
            "cpu_mean_samp_pct": next((s.get("cpu_mean_pct") for s in rec["stages"] if s["stage"].startswith("samp")), ""),
            "her_id_median": her.get("median", her.get("verdict", "")), "her_id_p10": her.get("p10", ""),
            "hai_id_median": hai.get("median", hai.get("verdict", "")), "hai_id_p10": hai.get("p10", ""),
            "error": ("; ".join(m[1].get("exception_message", "")[:120] for s in rec["stages"] for m in s.get("error", [])))
                     if not ok else "",
            "notes": NOTES.get(tag, ""),
        })
        print(("ok    " if ok else "FAIL  ") + base, flush=True)
    for old in [*(root / "segments").glob("YSE_H3_segment_*"), *(root / "segments").glob("YSE_H3_shot_*")]:
        old.unlink()                      # earlier exports named single-shot previews as segments
    for seg in sorted((H3 / "reports").glob("*/segment_preview.mp4")):
        rj = seg.parent / "report.json"
        shots = list(json.loads(rj.read_text()).get("shots", {})) if rj.exists() else []
        span = f"{shots[0]}-{shots[-1]}" if len(shots) > 1 else (shots[0] if shots else "unknown")
        kind = "segment" if len(shots) > 1 else "shot"
        dst = root / "segments" / f"YSE_H3_{kind}_{span}_{seg.parent.name}_cut-to-edit_with-song.mp4"
        if not same(seg, dst):
            shutil.copy2(seg, dst)
    for src in [*(H3 / "master").glob("*MASTER.png"), H3 / "master/candidates_sheet.jpg", *(H3 / "refs").glob("*.png")]:
        dst = root / "refs" / src.name
        if not same(src, dst):
            shutil.copy2(src, dst)
    (root / "refs" / "anime").mkdir(exist_ok=True)
    for src in [*(H3 / "master_anime").glob("*MASTER.png"), *(H3 / "master_anime").glob("*sheet.jpg"),
                *(H3 / "refs_anime").glob("*.png")]:
        dst = root / "refs" / "anime" / src.name
        if not same(src, dst):
            shutil.copy2(src, dst)
    for rep in sorted((H3 / "reports").glob("*.md")) + sorted((H3 / "reports").glob("*/REPORT.md")):
        name = rep.name if rep.parent.name == "reports" else f"REPORT_{rep.parent.name}.md"
        shutil.copy2(rep, root / name)
    with open(root / "AUDIT_INDEX.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (root / "README.md").write_text(
        "# Y sin embargo: H3 local restyle tests (Mac mini M6 32 GB, ComfyUI on MPS)\n\n"
        "- `clips/`: every generated clip exactly as rendered (all frames incl. handles, 24 fps, no audio).\n"
        "  Name = shot, run tag, preset, steps, ControlNet strength/end, split, special flags, seed, size, frames.\n"
        "- `audit/`: the same clip next to the Blender render and the depth control, frame-aligned and labelled\n"
        "  ('in cut' vs 'handle' frames). Use these to judge structure, drift and identity.\n"
        "- `segments/`: shots N04-N08 trimmed to the edit and joined with the song.\n"
        "- `refs/`: master faces (Hsiao-yun = candidate #6, Uncle Hai = s27) and every reference picture.\n"
        "  `refs/anime/`: the anime masters (her from the user's Mars photos) and the anime reference pictures.\n"
        "- Clip names starting with `ANIME_` after the run tag are the Japanese anime version (2026-10-07).\n"
        "- `AUDIT_INDEX.csv`: one row per run: settings, time per stage, peak memory/swap, GPU/CPU, identity\n"
        "  scores (buffalo_l cosine vs the look's pictures; wides have faces too small to score), notes.\n"
        "- `PRESET_DECISION_*.md`, `REVIEW_FABLE_PRESET.md`, `REPORT_<run>.md`: decision drafts and reviews.\n")
    print(f"{len(rows)} runs indexed -> {root}")


if __name__ == "__main__":
    main()
