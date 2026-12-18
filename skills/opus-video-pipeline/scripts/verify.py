#!/usr/bin/env python3
"""Stage 8 — verify a viewing copy or edit master. Exit code 1 if any check FAILS.

Checks
  streams     one H.264 yuv420p picture and one audio stream, or video-only
  edit master --profile prores-hq requires ProRes 422 HQ, plus 48 kHz 24-bit PCM if voiced
  decode      decode picture and sound through the end, failing on errors
  duration    compare against the audio master, or the approved video-only duration
  sync        final audio cross-correlated against the master: lag within one frame
  loudness    integrated LUFS vs target, true peak ≤ ceiling + 0.3 dB
  format      --expect-size WxH / --expect-fps N or N/D from the brief
  black/freeze black frames > 1 s or frozen picture > 3 s away from the ends (WARN)
  flashes     one-frame flashes/pops: luma jumps away and straight back (WARN; --skip-flashes)
  contact     one still (≤ --frame-width px) per important moment → <qa>/frames/, tiled into
              <qa>/contact_sheet.jpg (review pack input, references/review.md)

Moments come from timeline.json (this skill), HyperFrames' audiomap.json, or lyrics.json —
whatever is passed — else every 10 s.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compose import detect_offset, probe  # noqa: E402


NUMBER = r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"
CHECK_ERRORS = (OSError, ValueError, KeyError, TypeError)


def ff_stderr(args: list[str]) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-xerror", *args],
                          text=True, capture_output=True, check=True).stderr


def full_decode(path: Path) -> str:
    err = ff_stderr(["-v", "error", "-abort_on", "empty_output_stream", "-err_detect", "explode",
                     "-i", str(path), "-map", "0:v?", "-map", "0:a?", "-f", "null", "-"])
    if err.strip():
        raise ValueError(err.strip().splitlines()[0])
    return "picture and any audio decoded through the end"


def final_probe(path: Path) -> dict:
    proc = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters",
                           "-of", "json", str(path)], text=True, capture_output=True, check=True)
    if proc.stderr.strip():
        raise ValueError(proc.stderr.strip().splitlines()[0])
    return json.loads(proc.stdout)


def loudness(path: Path) -> dict:
    err = ff_stderr(["-i", str(path), "-map", "0:a:0", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        raise ValueError("FFmpeg did not report a loudness measurement")
    d = json.loads(m.group(0))
    values = {"lufs": float(d["input_i"]), "tp": float(d["input_tp"])}
    if not all(math.isfinite(v) for v in values.values()):
        raise ValueError("no finite loudness measurement; check for silence or a very short mix")
    return values


def spans(path: Path, filt: str, start_key: str, end_key: str) -> list[tuple[float, float | None]]:
    err = ff_stderr(["-i", str(path), "-map", "0:V:0", "-vf", filt, "-f", "null", "-"])
    starts = [float(x) for x in re.findall(rf"{start_key}:\s*({NUMBER})", err)]
    ends = [float(x) for x in re.findall(rf"{end_key}:\s*({NUMBER})", err)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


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
    err = ff_stderr(["-i", str(path), "-map", "0:V:0", "-vf",
                     "signalstats,metadata=mode=print:key=lavfi.signalstats.YDIF", "-f", "null", "-"])
    times = [float(x) for x in re.findall(rf"pts_time:({NUMBER})", err)]
    ydif = [float(x) for x in re.findall(rf"lavfi\.signalstats\.YDIF=({NUMBER})", err)]
    if not times or len(times) != len(ydif):
        raise ValueError("FFmpeg did not report complete per-frame luma measurements")
    return times, ydif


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


def contact_sheet(args, duration: float, fps: Fraction, stage: Path) -> list[dict]:
    points = moments(args, duration)
    if not points:
        raise ValueError("no review moments selected")
    frames = stage / "frames"
    frames.mkdir()
    index = []
    # Input seeking selects the next frame. Stay inside the last frame's start even for a one-frame cut.
    last_seek = max(0.0, duration - 1.0 / float(fps) - 0.000002)
    for n, (t, label) in enumerate(points):
        jpg = frames / f"{n:03d}.jpg"
        ff_stderr(["-v", "error", "-ss", f"{min(t, last_seek):.6f}", "-i", str(args.final), "-map", "0:V:0",
                   "-frames:v", "1", "-vf", f"scale='min({args.frame_width},iw)':-2",
                   "-q:v", "2", "-update", "1", str(jpg)])
        if not jpg.is_file() or not jpg.stat().st_size:
            raise ValueError(f"no frame extracted at {t:g}s")
        index.append({"frame": jpg.name, "t": t, "label": label})
    cols = 4
    rows = (len(index) + cols - 1) // cols
    sheet = stage / "contact_sheet.jpg"
    ff_stderr(["-v", "error", "-framerate", "1", "-start_number", "0", "-i", str(frames / "%03d.jpg"),
               "-vf", f"scale={args.sheet_width}:-2,tile={cols}x{rows}:padding=6:margin=6", "-frames:v", "1",
               "-update", "1", str(sheet)])
    if not sheet.is_file() or not sheet.stat().st_size:
        raise ValueError("FFmpeg did not write a contact sheet")
    return index


def publish(qa: Path, stage: Path, report: dict) -> None:
    pending = stage / "report.json"
    pending.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    # Serialize publication when multiple verifications share the legacy QA paths.
    directory = os.open(qa, os.O_RDONLY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        sheet = qa / "contact_sheet.jpg"
        if report["frames"]:
            (qa / "frames").mkdir(exist_ok=True)
            for entry in report["frames"]:
                name = entry["frame"]
                (stage / "frames" / name).replace(qa / "frames" / name)
            (stage / sheet.name).replace(sheet)
        else:
            sheet.unlink(missing_ok=True)
        pending.replace(qa / pending.name)
    finally:
        os.close(directory)


def positive_fraction(value: str) -> Fraction:
    try:
        parsed = Fraction(value)
        if parsed > 0 and math.isfinite(float(parsed)):
            return parsed
    except (ValueError, ZeroDivisionError, OverflowError):
        pass
    raise argparse.ArgumentTypeError("must be a positive number or fraction")


def frame_rate(video: dict) -> Fraction:
    for key in ("avg_frame_rate", "r_frame_rate"):
        rate = video.get(key)
        if rate and rate not in ("0/0", "0/1"):
            try:
                return positive_fraction(rate)
            except argparse.ArgumentTypeError:
                continue
    raise ValueError("FFprobe did not report a frame rate")


def stream_duration(stream: dict, media: dict) -> float:
    duration = float(stream.get("duration") or media["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("FFprobe did not report a positive duration")
    return duration


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--final", required=True, type=Path)
    ap.add_argument("--profile", choices=("h264", "prores-hq"), default="h264",
                    help="H.264 yuv420p or ProRes 422 HQ with 48 kHz 24-bit PCM when audio is present")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--master", type=Path, help="audio of record (default: read from <final>.compose.json)")
    mode.add_argument("--video-only", action="store_true", help="verify an intentional silent export")
    ap.add_argument("--expect-duration", type=positive_fraction,
                    help="approved duration in seconds, required with --video-only")
    ap.add_argument("--qa-dir", type=Path, help="default: <final dir>/qa")
    ap.add_argument("--timeline", type=Path)
    ap.add_argument("--audiomap", type=Path)
    ap.add_argument("--lyrics", type=Path)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--skip-loudness", action="store_true", help="when compose ran with --no-normalize")
    ap.add_argument("--max-frames", type=int, default=24)
    ap.add_argument("--expect-size", help="WxH from the brief, e.g. 1920x1080")
    ap.add_argument("--expect-fps", help="fps from the brief, e.g. 30, 29.97 or 30000/1001")
    ap.add_argument("--expect-subtitles", type=int, help="expected number of soft caption streams")
    ap.add_argument("--expect-bt709", action="store_true", help="require limited-range SDR BT.709 tags")
    ap.add_argument("--frame-width", type=int, default=960, help="max width of qa/frames/*.jpg (readable type, bounded review cost)")
    ap.add_argument("--sheet-width", type=int, default=640, help="tile width in contact_sheet.jpg")
    ap.add_argument("--skip-flashes", action="store_true", help="skip the one-frame flash scan")
    args = ap.parse_args()
    if args.video_only != (args.expect_duration is not None):
        ap.error("--video-only and --expect-duration must be used together")
    if args.expect_subtitles is not None and args.expect_subtitles < 0:
        ap.error("--expect-subtitles must be zero or greater")
    try:
        expected_fps = positive_fraction(args.expect_fps) if args.expect_fps else None
    except argparse.ArgumentTypeError as exc:
        ap.error(f"--expect-fps {exc}")

    results: list[dict] = []

    def check(name: str, ok: bool, detail: str, warn_only: bool = False) -> None:
        status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
        results.append({"check": name, "status": status, "detail": detail})

    def attempt(name, action):
        try:
            return action()
        except subprocess.CalledProcessError as exc:
            err = exc.stderr or ""
            if isinstance(err, bytes):
                err = err.decode(errors="replace")
            detail = " ".join(err.strip().splitlines()[-2:]) or f"command exited {exc.returncode}"
        except CHECK_ERRORS as exc:
            detail = str(exc)
        check(name, False, detail)
        return None

    qa = args.qa_dir or args.final.parent / "qa"
    qa.mkdir(parents=True, exist_ok=True)
    vd = None
    fps = None
    decoded = attempt("full decode", lambda: full_decode(args.final))
    if decoded is not None:
        check("full decode", True, decoded)
    media = attempt("stream probe", lambda: final_probe(args.final))
    if media is not None:
        streams = media["streams"]
        counts = Counter(s["codec_type"] for s in streams)
        videos = [s for s in streams if s["codec_type"] == "video" and
                  not any(s.get("disposition", {}).get(key) for key in ("attached_pic", "timed_thumbnails", "still_image"))]
        audio = next((s for s in streams if s["codec_type"] == "audio"), None)
        chapters = len(media.get("chapters", []))
        # FFmpeg exposes the QuickTime chapter track as a separate data stream.
        chapter_track = chapters > 0 and counts["data"] == 1 and any(
            s["codec_type"] == "data" and s.get("codec_tag_string") == "text" for s in streams)
        counts_ok = (counts["video"] == len(videos) == 1 and counts["audio"] == (0 if args.video_only else 1)
                     and sum(counts[t] for t in ("video", "audio", "subtitle")) + chapter_track == len(streams))
        check("stream layout", counts_ok,
              f"{dict(counts)}, {chapters} chapter(s); expected one picture stream and "
              f"{'no audio' if args.video_only else 'one audio stream'}")
        if args.expect_subtitles is not None:
            check("soft captions", counts["subtitle"] == args.expect_subtitles,
                  f"{counts['subtitle']} stream(s), expected {args.expect_subtitles}")
        if videos:
            video = videos[0]
            fps = attempt("frame rate", lambda: frame_rate(video))
            size = f"{video.get('width')}x{video.get('height')}"
            codec, pix_fmt = video.get("codec_name"), video.get("pix_fmt")
            if args.profile == "prores-hq":
                profile, tag = video.get("profile"), video.get("codec_tag_string")
                check("video format", (codec, profile, tag, pix_fmt) == ("prores", "HQ", "apch", "yuv422p10le"),
                      f"{codec} {profile} {tag} {pix_fmt} {size} @ {fps}, expected ProRes 422 HQ")
                if audio is not None:
                    ac, sr, bits = (audio.get(k) for k in ("codec_name", "sample_rate", "bits_per_sample"))
                    check("edit audio", ac in ("pcm_s24le", "pcm_s24be") and str(sr) == "48000" and bits == 24,
                          f"{ac} {sr} Hz {bits} bits, expected 48 kHz 24-bit PCM")
            else:
                check("video format", codec == "h264" and pix_fmt == "yuv420p", f"{codec} {pix_fmt} {size} @ {fps}")
            if args.expect_bt709:
                tags = [video.get(k, "unset") for k in ("color_space", "color_primaries", "color_transfer", "color_range")]
                check("SDR color tags", tags == ["bt709", "bt709", "bt709", "tv"],
                      f"matrix, primaries, transfer, range: {', '.join(tags)}")
            if args.expect_size:
                check("size vs brief", size == args.expect_size.lower(), f"{size}, brief {args.expect_size}")
            if expected_fps is not None and fps is not None:
                fps_matches = fps == expected_fps
                if "." in args.expect_fps and "/" not in args.expect_fps:
                    fps_matches = abs(fps - expected_fps) < Fraction(1, 100)
                check("fps vs brief", fps_matches, f"{fps}, brief {args.expect_fps}")
            vd = attempt("duration", lambda: stream_duration(video, media))
            if vd is not None and fps is not None and args.video_only:
                frame = 1.0 / float(fps)
                expected = float(args.expect_duration)
                check("duration", abs(vd - expected) <= frame + 0.000001,
                      f"video {vd:.3f}s, expected {expected:.3f}s (one frame = {frame:.3f}s)")
            elif decoded is not None and vd is not None and fps is not None and audio is not None:
                check_audio(args, media, audio, vd, float(fps), check, attempt)

    if decoded is not None and vd is not None:
        scans = [("black frames", "blackdetect=d=1.0:pix_th=0.10", "black"),
                 ("frozen picture", "freezedetect=n=0.003:d=3", "freeze")]
        for label, filt, key in scans:
            detected = attempt(label, lambda: spans(args.final, filt, f"{key}_start", f"{key}_end"))
            if detected is not None:
                interior = [(start, end) for start, end in detected if start > 1.5 and end is not None and end < vd - 1.5]
                check(label, not interior, f"{len(interior)} mid-video span(s): {interior[:5]}", warn_only=True)
        if not args.skip_flashes:
            measurements = attempt("one-frame flashes", lambda: luma_diffs(args.final))
            if measurements is not None:
                times, ydif = measurements
                flashes = [round(times[i], 3) for i in one_frame_flashes(ydif)]
                check("one-frame flashes", not flashes, f"{len(flashes)} at {flashes[:8]} s" if flashes else "none", warn_only=True)

    with tempfile.TemporaryDirectory(prefix=".verify-", dir=qa) as temp:
        stage = Path(temp)
        index = []
        if decoded is not None and vd is not None and fps is not None:
            index = attempt("contact sheet", lambda: contact_sheet(args, vd, fps, stage)) or []
            if index:
                total = args.moments_total
                note = f"{len(index)} frames" if total == len(index) else f"{len(index)} of {total} moments"
                check("contact sheet", True, f"{qa / 'contact_sheet.jpg'} ({note})")
        report = {"final": str(args.final), "results": results,
                  "contact_sheet": str(qa / "contact_sheet.jpg") if index else None, "frames": index}
        publish(qa, stage, report)

    for r in results:
        print(f"[verify] {r['status']:<4} {r['check']:<20} {r['detail']}")
    sys.exit(1 if any(r["status"] == "FAIL" for r in results) else 0)


def audio_reference(args) -> tuple[Path, float, float]:
    comp = args.final.with_suffix(".compose.json")
    metadata = json.loads(comp.read_text()) if comp.exists() else {}
    if args.master is None and "audio_of_record" not in metadata:
        raise ValueError("pass --master (no audio of record next to the final)")
    master = args.master or Path(metadata["audio_of_record"])
    info = probe(master)
    if not info["has_audio"]:
        raise ValueError(f"no audio stream in {master}")
    lag = float(metadata.get("applied_offset_sec", 0.0))
    return master, info["duration"] + lag, lag


def check_audio(args, media, audio, vd, fps, check, attempt) -> None:
    reference = attempt("audio of record", lambda: audio_reference(args))
    if reference is not None:
        master, md, lag = reference
        ad = attempt("duration", lambda: stream_duration(audio, media))
        tol = 1.0 / fps + 0.05
        if ad is not None:
            check("duration", md > 0 and abs(vd - md) <= tol and abs(ad - md) <= tol,
                  f"video {vd:.3f}s, audio {ad:.3f}s, expected {md:.3f}s (master{lag:+.3f}s; tolerance {tol:.3f}s)")
        det = attempt("A/V sync vs master", lambda: detect_offset(args.final, master))
        if det is not None:
            detail = det.get("note") or (f"lag {det['lag_sec'] * 1000:+.0f} ms, expected {lag * 1000:+.0f} ms "
                                         f"(peak/median {det.get('peak_to_median')})")
            check("A/V sync vs master", det["confident"] and abs(det["lag_sec"] - lag) <= 1.0 / fps,
                  detail, warn_only=not det["confident"])
    if not args.skip_loudness:
        lo = attempt("loudness", lambda: loudness(args.final))
        if lo is not None:
            check("true peak", lo["tp"] <= args.tp + 0.3, f"TP {lo['tp']:.1f} dBTP (ceiling {args.tp})")
            too_loud = lo["lufs"] > args.lufs + 1.0
            too_quiet = lo["lufs"] < args.lufs - 1.0
            check("loudness", not (too_loud or too_quiet),
                  f"{lo['lufs']:.1f} LUFS (target {args.lufs})", warn_only=too_quiet and not too_loud)


if __name__ == "__main__":
    main()
