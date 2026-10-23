"""Final QA beyond verify.py, all measured from the rendered files:

1. flip pages: page-change frames found by picture difference inside the deck area; every page must
   hold exactly 60 frames (2.000 s).
2. render vs snapshot: frames from renders/chapters/chNN.mp4 against `hyperframes snapshot` stills at
   the same times (catches silently dropped scenes, hyperframes#5415/#5959).
3. captions: the burned band differs from raw.mp4 when (and only when) a caption cue is active.
4. narration: ASR of the final mix against the clean script, per section (CER).
5. loudness: integrated LUFS and true peak of the final.
Writes work/qa-final.json.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from script_io import ROOT

FPS = 30


def frames(video, t0, n, w=480, h=270, crop=None):
    vf = (f"crop={crop}," if crop else "") + f"scale={w}:{h}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-i", str(video), "-frames:v", str(n),
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def check_flips(raw, tl):
    out = []
    for s in tl["sections"]:
        if s["type"] != "flip":
            continue
        t0 = s["start"] + s["flip_in"] - 1.0
        n = int((s["pages"] * 2.0 + 1.6) * FPS)
        # deck area 240..1680 x 86..896 in the 1920x1080 frame
        fr = frames(raw, t0, n, w=360, h=203, crop="1440:810:240:86")
        diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
        # a page change = a burst of large differences; take the first frame of each burst
        thr = max(6.0, np.percentile(diff, 90) * 0.5)
        idx = [i for i in range(1, len(diff)) if diff[i] > thr and diff[i - 1] <= thr]
        starts = [round(t0 + i / FPS, 3) for i in idx]
        gaps = [round((b - a) * FPS) for a, b in zip(starts, starts[1:])]
        # first change = deck entrance, last = scene exit; page-to-page gaps must be 60 frames
        # (±1 frame: the threshold catches each transition style's onset at slightly different frames)
        inner = gaps[1: s["pages"] - 1]  # p2→p3 … p(n-1)→pn
        out.append({"id": s["id"], "pages": s["pages"], "changes_found": len(starts), "gaps_frames": gaps,
                    "page_gaps": inner, "ok": len(inner) == s["pages"] - 2 and all(abs(g - 60) <= 1 for g in inner)
                    and abs(sum(inner) - 60 * len(inner)) <= 1})
    return out


def check_snapshots(tl):
    res = []
    for ch in tl["chapters"]:
        cid = f"ch{ch['n']:02d}"
        video = ROOT / f"renders/chapters/{cid}.mp4"
        dur = ch["dur_f"] / FPS
        times = [round(dur * k / 6, 2) for k in (1, 2, 3, 4, 5)]
        out = ROOT / f"work/qa/snapcmp/{cid}"
        subprocess.run(["npx", "--yes", "hyperframes@0.8.186", "snapshot", "--no-browser-gpu", "--timeout", "30000",
                        "--describe", "false", "--no-end", "--at", ",".join(map(str, times)), "-o", str(out)],
                       cwd=ROOT / f"hf/{cid}", capture_output=True, env={**__import__("os").environ,
                                                                         "HYPERFRAMES_SKIP_SKILLS": "1",
                                                                         "HYPERFRAMES_NO_TELEMETRY": "1"})
        for k, t in enumerate(times):
            png = sorted(out.glob(f"frame-{k:02d}-*.png"))
            if not png:
                res.append({"chapter": cid, "t": t, "ok": False, "why": "no snapshot"}); continue
            snap = subprocess.run(["ffmpeg", "-v", "error", "-i", str(png[0]), "-vf", "scale=480:270", "-f", "rawvideo",
                                   "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
            snap = np.frombuffer(snap, np.uint8).reshape(270, 480).astype(np.float32)
            ren = frames(video, t, 1)[0]
            mae = float(np.abs(snap - ren).mean())
            res.append({"chapter": cid, "t": t, "mae": round(mae, 2), "ok": mae < 6.0})
    return res


def check_captions(final, raw, cues, total):
    samples = []
    on = [((c["start"] + c["end"]) / 2, True) for c in cues[::8]]
    gaps = [((a["end"] + b["start"]) / 2, False) for a, b in zip(cues, cues[1:]) if b["start"] - a["end"] > 0.8][::3]
    for t, expect in (on + gaps)[:80]:
        if t > total - 0.2:
            continue
        a = frames(final, t, 1, w=960, h=72, crop="1920:144:0:936")[0]
        b = frames(raw, t, 1, w=960, h=72, crop="1920:144:0:936")[0]
        d = float(np.abs(a - b).mean())
        samples.append({"t": round(t, 2), "expect_caption": expect, "band_diff": round(d, 2),
                        "ok": (d > 1.8) if expect else (d < 1.5)})  # short 4-char cues change ~2 grey levels
    return samples


def check_asr(final, tl):
    import librosa
    from faster_whisper import WhisperModel
    import difflib
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    num = str.maketrans("0123456789", "〇一二三四五六七八九")

    def norm(s):
        return re.sub(r"[\W_]+", "", s.lower().translate(num))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(final), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32)
    res = []
    for s in tl["sections"]:
        if not s.get("clean_text"):
            continue
        a, b = int(s["start"] * 16000), int((s["start"] + s["dur"]) * 16000)
        segs, _ = model.transcribe(y[a:b], language="zh", initial_prompt="以下是繁體中文的教學旁白。")
        hyp = "".join(x.text for x in segs)
        sm = difflib.SequenceMatcher(None, norm(s["clean_text"]), norm(hyp), autojunk=False)
        cer = 1 - sum(m.size for m in sm.get_matching_blocks()) / max(1, len(norm(s["clean_text"])))
        res.append({"id": s["id"], "cer": round(cer, 3), "ok": cer < 0.12})
    return res


def loudness(final):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(final), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)[-1])
    return {"integrated_lufs": i, "true_peak_dbtp": tp, "ok": abs(i + 14) < 1.0 and tp <= -0.9}


def main(parts):
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    raw, final = ROOT / "renders/raw.mp4", ROOT / "renders/final.mp4"
    report = json.loads((ROOT / "work/qa-final.json").read_text()) if (ROOT / "work/qa-final.json").exists() else {}
    def save():
        (ROOT / "work/qa-final.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    if "flips" in parts:
        report["flips"] = check_flips(raw, tl)
        save()
    if "snap" in parts:
        report["render_vs_snapshot"] = check_snapshots(tl)
        save()
    if "captions" in parts:
        report["captions"] = check_captions(final, raw, json.loads((ROOT / "work/captions.json").read_text()), tl["total"])
        save()
    if "asr" in parts:
        report["asr"] = check_asr(final, tl)
    if "loud" in parts:
        report["loudness"] = loudness(final)
        save()
    (ROOT / "work/qa-final.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    for k, v in report.items():
        items = v if isinstance(v, list) else [v]
        bad = [x for x in items if not x.get("ok")]
        print(f"{k}: {len(items) - len(bad)}/{len(items)} ok", "" if not bad else f"  FAIL e.g. {bad[:3]}")


if __name__ == "__main__":
    main(set(sys.argv[1:]) or {"flips", "snap", "captions", "asr", "loud"})
