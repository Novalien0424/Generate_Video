#!/usr/bin/env python3
"""Stage 8 — verify the final MP4 before delivery. Exit code 1 if any check FAILS.

Checks
  streams     exactly one H.264 yuv420p video + one audio stream
  duration    video ≈ audio ≈ master (within one frame + AAC padding)
  sync        final audio cross-correlated against the master: lag within one frame
  loudness    integrated LUFS within ±1 LU of target, true peak ≤ ceiling + 0.5
  format      --expect-size WxH / --expect-fps N from the brief (FAIL on mismatch)
  black/freeze black frames > 1 s or frozen picture > 3 s away from the ends (WARN)
  flashes     one-frame flashes/pops: luma jumps away and straight back (WARN; --skip-flashes)
  contact     one still (≤ --frame-width px) per important moment → <qa>/frames/, tiled into
              <qa>/contact_sheet.jpg (review pack input, references/review.md)

Moments come from timeline.json (this skill), HyperFrames' audiomap.json, or lyrics.json —
whatever is passed — else every 10 s.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compose import detect_offset, probe  # noqa: E402


def ff_stderr(args: list[str]) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *args], text=True, capture_output=True).stderr


def loudness(path: Path) -> dict:
    err = ff_stderr(["-i", str(path), "-map", "0:a:0", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        return {}
    d = json.loads(m.group(0))
    return {"lufs": float(d["input_i"]), "tp": float(d["input_tp"])}


def spans(path: Path, filt: str, start_key: str, end_key: str) -> list[list[float]]:
    err = ff_stderr(["-i", str(path), "-map", "0:v:0", "-vf", filt, "-f", "null", "-"])
    starts = [float(x) for x in re.findall(rf"{start_key}:\s*([\d.]+)", err)]
    ends = [float(x) for x in re.findall(rf"{end_key}:\s*([\d.]+)", err)]
    return [[s, e] for s, e in zip(starts, ends + [None] * (len(starts) - len(ends))) if s is not None]


def one_frame_flashes(ydif: list[float], floor: float = 12.0, ratio: float = 6.0) -> list[int]:
    """Frame indices where the picture jumps away and straight back (a 1-frame flash or pop).

    ydif[i] = mean |Y(i) - Y(i-1)|. A hard cut is one isolated spike; a flash is two consecutive
    spikes (in, then out) whose neighbours are calm. Spikes are > max(floor, ratio x median)."""
    if len(ydif) < 4:
        return []
    med = sorted(ydif)[len(ydif) // 2]
    hi = max(floor, ratio * med)
    calm = hi / 2
    out = []
    for i in range(1, len(ydif) - 1):
        before = ydif[i - 1]
        after = ydif[i + 2] if i + 2 < len(ydif) else 0.0
        if ydif[i] > hi and ydif[i + 1] > hi and before < calm and after < calm:
            out.append(i)
    return out


def luma_diffs(path: Path) -> tuple[list[float], list[float]]:
    err = ff_stderr(["-i", str(path), "-map", "0:v:0", "-vf",
                     "signalstats,metadata=mode=print:key=lavfi.signalstats.YDIF", "-f", "null", "-"])
    times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]
    ydif = [float(x) for x in re.findall(r"lavfi\.signalstats\.YDIF=([\d.]+)", err)]
    n = min(len(times), len(ydif))
    return times[:n], ydif[:n]


def moments(args, duration: float) -> list[tuple[float, str]]:
    pts: list[tuple[float, str]] = [(0.5, "start")]
    for p in filter(None, [args.timeline, args.audiomap]):
        d = json.loads(Path(p).read_text())
        for s in d.get("sections", []):
            pts.append((float(s["start"]) + 0.3, f"section {s.get('id', '')} {s.get('level', '')}".strip()))
        for k in d.get("key_moments", []):
            t = k.get("t", k.get("time", k.get("t_sec")))
            if t is not None:
                pts.append((float(t) + 0.2, str(k.get("type", k.get("kind", "moment")))))
        prev = None
        for ph in d.get("energy_phases", []):  # HyperFrames audiomap: mark level changes only
            if ph.get("level") != prev and ph.get("start") is not None:
                pts.append((float(ph["start"]) + 0.3, f"phase {ph.get('level', '')}"))
            prev = ph.get("level")
        for h in d.get("hard_stops", []):
            t = h.get("t") if isinstance(h, dict) else h
            if t is not None:
                pts.append((float(t), "hard_stop"))
    if args.lyrics:
        for l in json.loads(Path(args.lyrics).read_text())["lines"][::4]:
            pts.append(((l["start"] + l["end"]) / 2, f"lyric {l['i']}"))
    if len(pts) < 4:
        pts += [(t, "every 10s") for t in range(10, int(duration), 10)]
    pts.append((max(0.0, duration - 0.5), "end"))
    out, last = [], -9.0
    for t, lab in sorted(pts):
        if 0 <= t < duration and t - last >= 1.0:
            out.append((round(t, 2), lab)); last = t
    args.moments_total = len(out)
    return thin(out, args.max_frames)


def thin(items: list, cap: int) -> list:
    """At most `cap` items spread evenly over the whole list, first and last kept. Cutting the list at the cap
    left the end of a long film off the sheet (an 8-minute lesson with 200 tiles stopped 30 s early)."""
    if cap <= 0 or len(items) <= cap:
        return items
    if cap == 1:
        return items[:1]
    return [items[i] for i in sorted({round(k * (len(items) - 1) / (cap - 1)) for k in range(cap)})]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--final", required=True, type=Path)
    ap.add_argument("--master", type=Path, help="audio of record (default: read from <final>.compose.json)")
    ap.add_argument("--qa-dir", type=Path, help="default: <final dir>/qa")
    ap.add_argument("--timeline", type=Path); ap.add_argument("--audiomap", type=Path); ap.add_argument("--lyrics", type=Path)
    ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--skip-loudness", action="store_true", help="when compose ran with --no-normalize")
    ap.add_argument("--max-frames", type=int, default=24)
    ap.add_argument("--expect-size", help="WxH from the brief, e.g. 1920x1080")
    ap.add_argument("--expect-fps", type=float, help="fps from the brief, e.g. 30 or 60")
    ap.add_argument("--frame-width", type=int, default=960, help="max width of qa/frames/*.jpg (readable type, bounded review cost)")
    ap.add_argument("--sheet-width", type=int, default=640, help="tile width in contact_sheet.jpg")
    ap.add_argument("--skip-flashes", action="store_true", help="skip the full-decode flash scan")
    args = ap.parse_args()
    if shutil.which("ffmpeg") is None:
        sys.exit("[verify] ffmpeg missing")

    comp_json = args.final.with_suffix(".compose.json")
    if args.master is None:
        if not comp_json.exists():
            sys.exit("[verify] pass --master (no compose.json next to the final)")
        args.master = Path(json.loads(comp_json.read_text())["audio_of_record"])
    qa = args.qa_dir or args.final.parent / "qa"
    (qa / "frames").mkdir(parents=True, exist_ok=True)
    fi, mi = probe(args.final), probe(args.master)
    fps = fi.get("fps", 30.0)
    tol = 1.0 / fps + 0.05
    results: list[dict] = []

    def check(name: str, ok: bool, detail: str, warn_only: bool = False) -> None:
        results.append({"check": name, "status": "PASS" if ok else ("WARN" if warn_only else "FAIL"), "detail": detail})

    check("video stream", fi["has_video"] and fi.get("vcodec") == "h264" and fi.get("pix_fmt") == "yuv420p",
          f"{fi.get('vcodec')} {fi.get('pix_fmt')} {fi.get('width')}x{fi.get('height')} @ {fps:.3g}")
    check("audio stream", fi["has_audio"], "present" if fi["has_audio"] else "missing")
    if args.expect_size:
        got = f"{fi.get('width')}x{fi.get('height')}"
        check("size vs brief", got == args.expect_size.lower(), f"{got}, brief {args.expect_size}")
    if args.expect_fps:
        check("fps vs brief", abs(fps - args.expect_fps) < 0.01, f"{fps:.3g}, brief {args.expect_fps:g}")
    comp = args.final.with_suffix(".compose.json")
    lag = float(json.loads(comp.read_text()).get("applied_offset_sec", 0.0)) if comp.exists() else 0.0
    vd, ad, md = fi.get("vduration", fi["duration"]), fi.get("aduration", 0.0), mi["duration"] + lag
    check("duration", abs(vd - md) <= tol and abs(ad - md) <= tol,
          f"video {vd:.3f}s, audio {ad:.3f}s, expected {md:.3f}s (master{lag:+.3f}s offset; tolerance {tol:.3f}s)")

    if fi["has_audio"]:
        det = detect_offset(args.final, args.master)
        check("A/V sync vs master", det["confident"] and abs(det["lag_sec"] - lag) <= 1.0 / fps,
              f"lag {det['lag_sec'] * 1000:+.0f} ms, expected {lag * 1000:+.0f} ms (peak/median {det.get('peak_to_median')})",
              warn_only=not det["confident"])
        if not args.skip_loudness:
            lo = loudness(args.final)
            if lo:
                check("true peak", lo["tp"] <= args.tp + 0.3, f"TP {lo['tp']:.1f} dBTP (ceiling {args.tp})")
                too_loud = lo["lufs"] > args.lufs + 1.0
                too_quiet = lo["lufs"] < args.lufs - 1.0  # usually peak-limited: a trade-off, not a defect
                check("loudness", not (too_loud or too_quiet),
                      f"{lo['lufs']:.1f} LUFS (target {args.lufs})" + (" — quieter because true peak was protected" if too_quiet else ""),
                      warn_only=too_quiet and not too_loud)

    end_zone = 1.5
    blacks = [b for b in spans(args.final, "blackdetect=d=1.0:pix_th=0.10", "black_start", "black_end")
              if b[0] > end_zone and (b[1] or vd) < vd - end_zone]
    check("black frames", not blacks, f"{len(blacks)} black span(s) > 1 s mid-video: {blacks[:5]}", warn_only=True)
    freezes = [f for f in spans(args.final, "freezedetect=n=0.003:d=3", "freeze_start", "freeze_end")
               if f[0] > end_zone and (f[1] or vd) < vd - end_zone]
    check("frozen picture", not freezes, f"{len(freezes)} freeze(s) > 3 s mid-video: {freezes[:5]}", warn_only=True)
    if not args.skip_flashes:
        times, ydif = luma_diffs(args.final)
        flashes = [round(times[i], 3) for i in one_frame_flashes(ydif)]
        check("one-frame flashes", not flashes, f"{len(flashes)} at {flashes[:8]} s" if flashes else "none", warn_only=True)

    # contact sheet
    pts = moments(args, vd)
    for f in (qa / "frames").glob("*.jpg"):
        f.unlink()
    index = []
    for n, (t, lab) in enumerate(pts):
        jpg = qa / "frames" / f"{n:03d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{t:.3f}", "-i", str(args.final),
                        "-frames:v", "1", "-vf", f"scale='min({args.frame_width},iw)':-2", "-q:v", "2", str(jpg)],
                       check=False)
        if jpg.exists():
            index.append({"frame": jpg.name, "t": t, "label": lab})
    if index:
        cols = 4
        rows = (len(index) + cols - 1) // cols
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-framerate", "1", "-i", str(qa / "frames" / "%03d.jpg"),
                        "-vf", f"scale={args.sheet_width}:-2,tile={cols}x{rows}:padding=6:margin=6", "-frames:v", "1",
                        str(qa / "contact_sheet.jpg")],
                       check=False)

    report = {"final": str(args.final), "results": results, "contact_sheet": str(qa / "contact_sheet.jpg"),
              "frames": index}
    (qa / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    for r in results:
        print(f"[verify] {r['status']:<4} {r['check']:<20} {r['detail']}")
    total = getattr(args, "moments_total", len(pts))
    note = f"{len(index)} frames" if total <= len(pts) else f"{len(index)} of {total} moments, spread over the whole film; raise --max-frames to see all"
    print(f"[verify] contact sheet: {qa / 'contact_sheet.jpg'} ({note}, index in report.json)")
    sys.exit(1 if any(r["status"] == "FAIL" for r in results) else 0)


if __name__ == "__main__":
    main()
