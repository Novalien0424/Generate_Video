"""Stage 8: automatic checks on a conformed take against its guide, plus a review sheet. Local only.

Needs numpy and Pillow (run with the project venv). Per shot it reports:
  timing     drift and fps change from conform.json (0 drift expected for timing-locked models)
  cuts       each planned cut must be the sharpest change within +-2 frames, and no extra cuts
  structure  edge correlation (Sobel magnitude NCC at 480x270) take vs guide, mean and worst frame
  motion     correlation of per-frame motion energy take vs guide, and the best lag (0 expected)
  flicker    std of frame-to-frame luma change beyond what the guide has
  text       OCR of text-flagged shots (tesseract) must contain the expected words
and writes qa/<seg>_<label>.json plus a guide|take sheet (first/mid/last of every shot) to look at.
Thresholds live in THRESH; they gate a PASS/WARN/FAIL label, never an automatic paid retry.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from r2r_common import Project, Stop, now, read_json, require, write_json

W, H = 480, 270
THRESH = {"edge_ncc_mean": 0.55, "edge_ncc_min": 0.35, "motion_corr": 0.6, "flicker_excess": 2.0,
          "cut_window": 2, "extra_cut_ratio": 0.6, "moving_std": 0.3, "lag_gain": 0.1,
          "cut_min_strength": 3.0, "cut_keep_ratio": 0.25}


def frames_gray(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    require(r.returncode == 0, f"decode failed: {path}")
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(-1, H, W).astype(np.float32)


def _box(m, r=2):
    """(2r+1)^2 box blur over the last two axes of a frame stack, vectorised with shifted sums."""
    p = np.pad(m, ((0, 0), (r, r), (r, r)), mode="edge")
    acc = np.zeros_like(m)
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            acc += p[:, dy:dy + m.shape[1], dx:dx + m.shape[2]]
    return acc / (2 * r + 1) ** 2


def edges(fr, r=2):
    """Gradient magnitude of a frame stack, box-blurred so edges a pixel or two apart still agree
    (a restyle changes texture and light, not structure). r=1 for fine geometry tests."""
    gx = np.zeros_like(fr)
    gy = np.zeros_like(fr)
    gx[:, :, 1:-1] = fr[:, :, 2:] - fr[:, :, :-2]
    gy[:, 1:-1, :] = fr[:, 2:, :] - fr[:, :-2, :]
    return _box(np.hypot(gx, gy), r)


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def change(fr):
    """Mean absolute frame-to-frame difference; d[i] is the change INTO frame i (d[0] = 0)."""
    d = np.zeros(len(fr), np.float32)
    d[1:] = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    return d


def corr(a, b):
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return 1.0 if np.allclose(a, b) else 0.0
    return float(np.corrcoef(a, b)[0, 1])


def best_lag(a, b, max_lag=6):
    """(lag, corr at that lag) maximising correlation of guide motion a against take motion b."""
    best = (0, -2.0)
    for lag in range(-max_lag, max_lag + 1):
        x, y = (a[lag:], b[:len(b) - lag]) if lag >= 0 else (a[:lag], b[-lag:])
        if len(x) > 5:
            c = corr(x, y)
            if c > best[1]:
                best = (lag, c)
    return best


def ocr_text(png):
    if not shutil.which("tesseract"):
        return None
    r = subprocess.run(["tesseract", str(png), "-", "--psm", "6"], capture_output=True, text=True)
    return r.stdout


def check(project, plan_path, seg_id, label):
    from conform import take_report
    plan_name = Path(plan_path).stem
    seg, rep = take_report(project, plan_path, seg_id, label)
    tdir = project.work("takes", plan_name, seg_id, label)
    guide = project.work("guides", plan_name, seg_id, "guide.mp4")
    require(guide.is_file(), f"No guide for {seg_id}; run guides.py with the same plan")
    g, t = frames_gray(guide), frames_gray(tdir / "conformed.mp4")
    require(len(g) == len(t) == seg["frames"], f"frame counts guide {len(g)} take {len(t)} plan {seg['frames']}")
    nccs = np.empty(len(g))
    for i in range(0, len(g), 48):                      # chunks keep memory flat on long segments
        eg, et = edges(g[i:i + 48]), edges(t[i:i + 48])
        nccs[i:i + 48] = [ncc(a, b) for a, b in zip(eg, et)]
    dg, dt = change(g), change(t)
    luma_g, luma_t = g.mean(axis=(1, 2)), t.mean(axis=(1, 2))
    # cuts: planned ones vs detected peaks in the take
    planned = [e["guide_a"] for e in seg["ledger"][1:]]
    base = np.median(dt[1:]) + 1e-6
    cuts = []
    for c in planned:
        lo, hi = max(1, c - THRESH["cut_window"]), min(len(dt), c + THRESH["cut_window"] + 1)
        peak = lo + int(np.argmax(dt[lo:hi]))
        strength = float(dt[peak] / base)
        g_strength = float(dg[c] / (np.median(dg[1:]) + 1e-6))
        cuts.append({"at": c, "peak": peak, "offset": peak - c, "strength": round(strength, 1),
                     "guide_strength": round(g_strength, 1),
                     "soft": strength < max(THRESH["cut_min_strength"], THRESH["cut_keep_ratio"] * g_strength)})
    # extra cuts: take peaks far above typical change where the guide shows no comparable change
    extra = []
    for i in range(1, len(dt)):
        if any(abs(i - c) <= THRESH["cut_window"] for c in planned):
            continue
        if dt[i] > 6 * base and dg[i] < THRESH["extra_cut_ratio"] * dt[i]:
            extra.append({"frame": i, "strength": round(float(dt[i] / base), 1)})
    shots = []
    sid_flags = {sid: project.bible.get("shots", {}).get(sid, {}) for sid in seg["shots"]}
    for e in seg["ledger"]:
        a, b = e["guide_a"], e["guide_b"]
        n = nccs[a:b]
        mg, mt = dg[a + 1:b], dt[a + 1:b]
        flick = float(np.std(np.diff(luma_t[a:b])) - np.std(np.diff(luma_g[a:b]))) if b - a > 2 else 0.0
        lag, lag_c = best_lag(mg, mt)
        moving = float(mg.std()) > THRESH["moving_std"]    # near-static shots: motion energy is just grain
        s = {"id": e["id"], "frames": b - a, "edge_ncc_mean": round(float(n.mean()), 3),
             "edge_ncc_min": round(float(n.min()), 3), "edge_ncc_worst_frame": int(a + np.argmin(n)),
             "moving": moving, "motion_corr": round(corr(mg, mt), 3), "motion_lag": lag,
             "motion_lag_gain": round(lag_c - corr(mg, mt), 3), "flicker_excess": round(flick, 2)}
        why = []
        if s["edge_ncc_mean"] < THRESH["edge_ncc_mean"] or s["edge_ncc_min"] < THRESH["edge_ncc_min"]:
            why.append("structure drift vs guide")
        if moving and (s["motion_corr"] < THRESH["motion_corr"] or
                       (lag != 0 and s["motion_lag_gain"] > THRESH["lag_gain"])):
            why.append("motion timing differs")
        if s["flicker_excess"] > THRESH["flicker_excess"]:
            why.append("flicker")
        text = sid_flags[e["id"]].get("text")
        if text:
            mid = tdir / "shots" / f"{e['id']}_ocr_mid.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tdir / "conformed.mp4"), "-vf",
                            f"select=eq(n\\,{(a + b) // 2})", "-frames:v", "1", str(mid)], check=True)
            got = ocr_text(mid)
            words = [w for w in text.upper().split() if w.isalpha()]
            ok = got is not None and all(w in got.upper() for w in words)
            s["text_ocr"] = {"expected": text, "read": (got or "").strip()[:120], "ok": ok}
            if not ok:
                why.append("text unreadable (composite the slip from the source)")
        s["status"] = "PASS" if not why else ("FAIL" if "structure drift vs guide" in why and
                                              s["edge_ncc_mean"] < THRESH["edge_ncc_min"] else "WARN")
        s["why"] = why
        shots.append(s)
    cut_bad = [c for c in cuts if c["offset"] != 0]
    cut_soft = [c for c in cuts if c["soft"] and c["offset"] == 0]       # a cut the model turned into a morph
    result = {"created": now(), "segment": seg_id, "take": label, "thresholds": THRESH,
              "timing": {"drift_frames": rep["drift_frames"], "retime_ratio": rep["retime_ratio"],
                         "fps_changed": rep["fps_changed"], "source": f"{rep['probe']['width']}x{rep['probe']['height']} "
                                                                     f"{rep['probe']['fps_str']} audio={rep['probe']['audio']}"},
              "cuts": cuts, "cuts_misplaced": len(cut_bad), "cuts_soft": len(cut_soft), "extra_cuts": extra,
              "shots": shots,
              # conform already enforced timing (exact count, or content alignment); a tail clone/trim within
              # tolerance or an alignment offset is not a failure, a moved or blurred cut is
              "verdict": "FAIL" if (cut_bad or any(s["status"] == "FAIL" for s in shots) or rep["retime_ratio"] != 1)
              else ("WARN" if (extra or cut_soft or rep["drift_frames"] and rep.get("timing_locked", True)
                               or any(s["status"] == "WARN" for s in shots)) else "PASS")}
    out = project.work("qa", f"{plan_name}_{seg_id}_{label}.json")
    write_json(out, result)
    sheet(project, guide, tdir / "conformed.mp4", seg, out.with_suffix(".jpg"))
    return result, out


def grab(path, wanted):
    """{frame index: 480x270 RGB image} for the wanted indices, decoding the video once."""
    sel = "+".join(f"eq(n\\,{i})" for i in sorted(wanted))
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"select='{sel}',scale=480:270",
                        "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    size = 480 * 270 * 3
    imgs = [Image.frombytes("RGB", (480, 270), r.stdout[k:k + size]) for k in range(0, len(r.stdout), size)]
    return dict(zip(sorted(wanted), imgs))


def sheet(project, guide, take, seg, out):
    picks = []
    for e in seg["ledger"]:
        a, b = e["guide_a"], e["guide_b"]
        picks += [(e["id"], tag, i) for tag, i in (("first", a), ("mid", (a + b) // 2), ("last", b - 1))]
    idx = {i for _s, _t, i in picks}
    G, T = grab(guide, idx), grab(take, idx)
    blank = Image.new("RGB", (480, 270))
    rows = [(f"{sid} {tag} f{i}", G.get(i, blank), T.get(i, blank)) for sid, tag, i in picks]
    img = Image.new("RGB", (960, 290 * len(rows)), (16, 16, 16))
    d = ImageDraw.Draw(img)
    for k, (label, gi, ti) in enumerate(rows):
        img.paste(gi, (0, 290 * k + 20))
        img.paste(ti, (480, 290 * k + 20))
        d.text((6, 290 * k + 3), f"{label}   guide | take", fill=(230, 230, 230))
    img.save(out, quality=85)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--seg", required=True)
    ap.add_argument("--label", required=True)
    a = ap.parse_args(argv)
    res, out = check(Project(a.project), a.plan, a.seg, a.label)
    print(f"{a.seg}/{a.label}: {res['verdict']}  cuts misplaced {res['cuts_misplaced']}, soft {res['cuts_soft']}, "
          f"extra cuts {len(res['extra_cuts'])}, "
          f"drift {res['timing']['drift_frames']:+d}")
    for s in res["shots"]:
        print(f"  {s['id']}: {s['status']:4}  edge {s['edge_ncc_mean']:.2f} (min {s['edge_ncc_min']:.2f})  "
              f"motion r={s['motion_corr']:.2f} lag {s['motion_lag']:+d}  flicker {s['flicker_excess']:+.2f}  "
              f"{'; '.join(s['why'])}")
    print(f"wrote {out} and {out.with_suffix('.jpg')}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
