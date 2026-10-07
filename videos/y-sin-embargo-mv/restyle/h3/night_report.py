"""Night report for H3 runs: contact sheets, frame/identity/flicker QA, resource table, segment preview with song.

  ~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag taomate_cn1 N04 N05 N06 N07 N08 [--extra N05:base20_cn08]
Writes restyle/h3/reports/<tag>/: <ID>_sheet.jpg, segment_preview.mp4, REPORT.md, report.json
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

H3 = Path(__file__).resolve().parent
PROJ = H3.parent.parent
OUT = Path.home() / "ComfyUI-H3/output/h3"
sys.path.insert(0, str(H3 / "tools"))
import faceid  # noqa: E402


DRIVE_CLIPS = (Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video"
               / "Y_sin_embargo_MV_動畫音樂影片/H3_local_restyle_tests/clips")


def frames(sid, tag):
    return sorted((OUT / f"{sid}_{tag}").glob("f_*.png"))


def exported_clip(sid, tag):
    """The Drive copy of a run whose frames were already cleaned up (holds every grid frame)."""
    c = sorted(DRIVE_CLIPS.glob(f"YSE_H3_{sid}_{tag}__*.mp4"))
    return c[0] if c else None


def sheet(sid, tag, fs, refset, dst):
    w = refset["window"]
    n = len(fs)
    idx = sorted({0, n // 4, n // 2, (3 * n) // 4, n - 1})
    ctl = sorted((H3 / "passes" / sid / "depth").glob("c_*.png"))
    rows = []
    for name in ("blender", "depth", "h3"):
        tiles = []
        for i in idx:
            if name == "blender":
                have = sorted((PROJ / f"renders/shots/{sid}").glob("f_*.png"))
                want = w["blend_first"] + i
                near = min(have, key=lambda f: abs(int(f.stem[2:]) - want)) if have else None
                im = cv2.imread(str(near)) if near else None
            elif name == "depth":
                im = cv2.imread(str(ctl[min(i, len(ctl) - 1)]))
            else:
                im = cv2.imread(str(fs[i]))
            im = np.zeros((480, 864, 3), np.uint8) if im is None else im
            im = cv2.resize(im, (432, 240))
            cv2.putText(im, f"{sid} {name} {i}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1)
            tiles.append(im)
        rows.append(np.hstack(tiles))
    cv2.imwrite(str(dst), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


def flicker(fs):
    a = [cv2.imread(str(f), cv2.IMREAD_GRAYSCALE).astype(np.float32) for f in fs]
    d = np.array([np.abs(a[i + 1] - a[i]).mean() for i in range(len(a) - 1)])
    # 17-frame latent boundaries: H3 latent steps 1,4,4,4,4 -> boundaries every 17 frames after frame 5
    b = [i for i in range(len(d)) if i >= 4 and (i - 4) % 17 == 0]
    other = [d[i] for i in range(len(d)) if i not in b]
    ratio = float(np.median(d[b]) / np.median(other)) if b and other else None
    return {"mean_frame_diff": round(float(d.mean()), 2), "max_frame_diff": round(float(d.max()), 2),
            "boundary_jump_ratio": round(ratio, 2) if ratio else None}


def identity(sid, tag, refset, refs_dir="refs"):
    looks = refset["looks"]
    res = {}
    refs = {lk: [str(H3 / refs_dir / f"{lk}_{k}.png") for k in ("face_front", "face_34")] for ch in looks.values()
            for lk in ch}
    refs = {lk: [p for p in v if Path(p).exists()] for lk, v in refs.items()}
    staging = json.loads((H3 / "staging.json").read_text()) if (H3 / "staging.json").exists() else {}
    for ch, lks in looks.items():
        lk = lks[0]
        if "back" in staging.get(sid, {}).get("extra_kinds", {}).get(ch, []):
            res[ch] = {"verdict": "n/a (seen from behind)"}
            continue
        if not refs.get(lk):
            continue
        others = [p for o, v in refs.items() if o != lk for p in v]
        r = faceid.cmd_video(str(OUT / f"{sid}_{tag}"), refs[lk], others or None)
        res[ch] = r
    return res


def preview(shots, tag, dst):
    """Shots cut to the edit, each with its own stretch of the song (shots need not be contiguous)."""
    parts, trims = [], []
    tmp = dst.parent / "tmp"
    tmp.mkdir(exist_ok=True)
    for sid in shots:
        refset = json.loads((H3 / "refsets" / f"{sid}.json").read_text())
        w = refset["window"]
        meta = json.loads((PROJ / f"renders/meta/{sid}.json").read_text())
        clip = tmp / f"{sid}.mp4"
        src = (["-framerate", "24", "-start_number", "1", "-i", str(OUT / f"{sid}_{tag}" / "f_%05d_.png")]
               if frames(sid, tag) else ["-i", str(exported_clip(sid, tag))])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-vf",
                        f"select='between(n\\,{w['pre']}\\,{w['pre'] + w['n'] - 1})',setpts=N/24/TB",
                        "-frames:v", str(w["n"]), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(clip)],
                       check=True)
        parts.append(clip)
        trims.append((meta["g0"] / 24, w["n"] / 24))
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    k = len(trims)
    af = "".join(f"[1:a]atrim=start={t0:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS[a{i}];" for i, (t0, d) in enumerate(trims))
    af += "".join(f"[a{i}]" for i in range(k)) + f"concat=n={k}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(PROJ / "work/master.wav"), "-filter_complex", af, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)   # cleanup rule


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots", nargs="+")
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()
    rdir = H3 / "reports" / args.tag
    rdir.mkdir(parents=True, exist_ok=True)
    old = json.loads((rdir / "report.json").read_text()).get("shots", {}) if (rdir / "report.json").exists() else {}
    rep = {"tag": args.tag, "shots": {}}
    md = [f"# H3 night report: {args.tag}\n",
          "| Shot | frames | total min | enc s | ctl s | samp s | dec s | peak mem GB | peak swap GB | GPU mean % | "
          "CPU mean % | her id median/p10 | Hai id median/p10 | flicker | 17f jump |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for sid in args.shots:
        refset = json.loads((H3 / "refsets" / f"{sid}.json").read_text())
        fs = frames(sid, args.tag)
        if not fs and sid in old:   # frames cleaned up after export: keep the earlier measurements
            rep["shots"][sid] = old[sid]
        elif not fs:
            md.append(f"| {sid} | 0/{refset['length']} | run failed: see runs/{sid}_{args.tag}.json |")
            continue
        else:
            run = json.loads((H3 / "runs" / f"{sid}_{args.tag}.json").read_text())
            sheet(sid, args.tag, fs, refset, rdir / f"{sid}_sheet.jpg")
            rep["shots"][sid] = {"frames": len(fs), "expected": refset["length"], "run": run, "flicker": flicker(fs),
                                 "identity": identity(sid, args.tag, refset, run.get("refs_dir") or "refs")}
        e = rep["shots"][sid]
        run, fl, idr = e["run"], e["flicker"], e["identity"]
        st = {s["stage"]: s for s in run["stages"]}
        if "samp1" in st:   # split sampling: report the two halves as one stage
            a, b = st.get("samp1", {}), st.get("samp2", {})
            st["samp"] = {"seconds": round((a.get("seconds") or 0) + (b.get("seconds") or 0), 1),
                          "gpu_mean_pct": b.get("gpu_mean_pct") or a.get("gpu_mean_pct"),
                          "cpu_mean_pct": b.get("cpu_mean_pct") or a.get("cpu_mean_pct")}

        def g(stage, key):
            return st.get(stage, {}).get(key, "")
        her, hai = idr.get("hsiaoyun", {}), idr.get("hai", {})
        md.append(f"| {sid} | {e['frames']}/{e['expected']} | {run['seconds_total'] / 60:.1f} | {g('enc', 'seconds')} | "
                  f"{g('ctl', 'seconds')} | {g('samp', 'seconds')} | {g('dec', 'seconds')} | "
                  f"{max((s.get('peak_footprint_gb') or 0) for s in run['stages'])} | "
                  f"{max((s.get('peak_swap_gb') or 0) for s in run['stages'])} | {g('samp', 'gpu_mean_pct')} | "
                  f"{g('samp', 'cpu_mean_pct')} | {her.get('median', '-')}/{her.get('p10', '-')} | "
                  f"{hai.get('median', '-')}/{hai.get('p10', '-')} | {fl['mean_frame_diff']} | {fl['boundary_jump_ratio']} |")
    try:
        preview([x for x in args.shots if x in rep["shots"]], args.tag, rdir / "segment_preview.mp4")
        md.append(f"\nSegment preview with the song: `{rdir / 'segment_preview.mp4'}`")
    except Exception as e:  # noqa: BLE001
        md.append(f"\nSegment preview failed: {e}")
    (rdir / "report.json").write_text(json.dumps(rep, indent=1, default=str))
    (rdir / "REPORT.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
