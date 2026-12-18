#!/usr/bin/env python3
"""Sample an encoded text hold at delivery size. Write actual crops, optionally run local OCR.

Plan is a JSON list. Each object has 'text', 'start_s', 'end_s' and a 'box' of
[left,top,right,bottom] fractions in display space. End is exclusive. Samples are
the first displayed frame, midpoint and last displayed frame of the interval.
With --slot, boxes still refer to the original display picture. Centred cover
or contain maps them into the slot, and any clipped read fails the check.
The sheet is the evidence. OCR flags possible misses for inspection, it cannot
establish continuous visibility, correct interpretation or audience preference.
"""
import argparse
from bisect import bisect_left
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata

from PIL import Image, ImageDraw, ImageOps, ImageStat

from cue_frames import cue_indices, extract_frames, frame_timing, label_time, run


def parse(path, times, end):
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(plan, list) or not plan:
        raise ValueError("Expected a nonempty list of read intervals")
    for i, row in enumerate(plan):
        if not isinstance(row, dict) or set(row) != {"text", "start_s", "end_s", "box"}:
            raise ValueError(f"Invalid fields in read {i}")
        box = row["box"]
        if not isinstance(row["text"], str) or not row["text"].strip():
            raise ValueError(f"Missing text in read {i}")
        if (not isinstance(box, list) or len(box) != 4 or
                any(type(v) not in (float, int) for v in box) or
                not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1)):
            raise ValueError(f"Read {i} needs a normalized [left, top, right, bottom] box")
        a, b = (Fraction(str(row[key])) for key in ("start_s", "end_s"))
        if a < 0 or a >= b or b > (times[-1] if end is None else end):
            raise ValueError(f"Invalid interval for read {i}")
        yield row, (cue_indices(a, times, end)[1], cue_indices((a + b) / 2, times, end)[1],
                    bisect_left(times, b) - 1)


def normalize(s):
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


def read_line(gray, language):
    # Enlargement comes after display-size sampling, solely for Tesseract's line recognizer.
    pad = ImageOps.expand(gray.resize((gray.width * 4, gray.height * 4), Image.Resampling.LANCZOS),
                          border=16, fill="white")
    data = io.BytesIO()
    pad.save(data, format="PNG")
    cmd = ["tesseract", "stdin", "stdout", "-l", language, "--psm", "7"]
    p = subprocess.run(cmd, input=data.getvalue(), capture_output=True, timeout=25)
    if p.returncode:
        raise ValueError(p.stderr.decode(errors="replace").strip())
    return p.stdout.decode().strip()


def recognize(pic, language):
    gray = pic.convert("L")
    dark = gray.resize((1, 1)).getpixel((0, 0)) < 122
    got = read_line(ImageOps.invert(gray) if dark else gray, language)
    if got:
        return got, False
    # A saturated button can be almost middle gray. Only after an empty
    # result, map its likely fill to white and contrasting strokes to black.
    # Never consult the expected string or change the review picture.
    fill = ImageStat.Stat(gray).median[0]
    ink = max(gray.getextrema(), key=lambda x: abs(x - fill))
    if abs(fill - ink) < 45:
        return "", False
    enhanced = gray.point(lambda x: round(255 * (x - ink) / (fill - ink)))
    return read_line(enhanced, language), True


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def parse_slot(value):
    match = re.fullmatch(r"([0-9]+)[xX]([0-9]+)", value)
    if match:
        width, height = map(int, match.groups())
        if 64 <= min(width, height) <= max(width, height) <= 1920 and max(width, height) >= 120:
            return width, height
    raise argparse.ArgumentTypeError("slot needs WIDTHxHEIGHT, both edges 64–1920 px, longer edge at least 120 px")


def slot_geometry(video, slot, fit):
    # FFmpeg autorotates and resets SAR when extracting the actual frames. Use
    # the corresponding display aspect to calculate the centred CSS picture.
    result = run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
        "-show_entries", "stream=width,height,sample_aspect_ratio:stream_side_data=rotation",
        "-of", "json", str(video),
    ])
    streams = json.loads(result.stdout).get("streams", [])
    if not streams:
        raise ValueError("No video display geometry")
    stream = streams[0]
    sar = stream.get("sample_aspect_ratio") or "N/A"
    try:
        pixel_aspect = Fraction(sar.replace(":", "/")) if sar not in ("N/A", "0:1") else Fraction(1)
    except (ValueError, ZeroDivisionError):
        raise ValueError("Invalid video sample aspect ratio") from None
    width, height = stream.get("width", 0) * pixel_aspect, Fraction(stream.get("height", 0))
    rotation = next((side["rotation"] for side in stream.get("side_data_list", []) if "rotation" in side), 0)
    if rotation % 90 or min(width, height) <= 0:
        raise ValueError("Slot sampling requires a valid video aspect and orthogonal rotation")
    if rotation % 180:
        width, height = height, width
    scale = (max if fit == "cover" else min)(slot[0] / width, slot[1] / height)
    fitted = width * scale, height * scale
    origin = tuple((edge - size) / 2 for edge, size in zip(slot, fitted, strict=True))
    raster_size = tuple(round(size) for size in fitted)
    if min(raster_size) < 1 or max(raster_size) > 7680:
        raise ValueError("Fitted picture must be 1–7680 pixels per edge; choose a smaller or less extreme slot")
    raster_origin = tuple(round(Fraction(edge - size, 2)) for edge, size in zip(slot, raster_size, strict=True))
    return origin, fitted, raster_origin, raster_size


def slot_region(box, slot, geometry):
    origin, fitted, raster_origin, raster_size = geometry
    planned = tuple(offset + Fraction(str(r)) * d for r, offset, d in
                    zip(box, origin * 2, fitted * 2, strict=True))
    l, t, r, b = planned
    if max(l, 0) >= min(r, slot[0]) or max(t, 0) >= min(b, slot[1]):
        return planned, None, "outside"
    visibility = "full" if l >= 0 and t >= 0 and r <= slot[0] and b <= slot[1] else "partial"
    l, t, r, b = (offset + round(Fraction(str(n)) * size) for n, offset, size in
                  zip(box, raster_origin * 2, raster_size * 2, strict=True))
    visible = max(l, 0), max(t, 0), min(r, slot[0]), min(b, slot[1])
    if visible[0] >= visible[2] or visible[1] >= visible[3]:
        if visibility == "full":
            raise ValueError("Screen region measures less than one pixel")
        visible = None
    return planned, visible, visibility


def missing_view():
    picture = Image.new("RGB", (150, 42), "#35383e")
    ImageDraw.Draw(picture).text((75, 21), "No visible pixels", anchor="mm", fill="white")
    return picture


def check(args):
    slot = getattr(args, "slot", None)
    size = args.size if args.size is not None else 384
    if not slot and not 120 <= size <= 1920:
        raise ValueError("Set the longer edge between 120 and 1920 pixels")
    if args.sheet.exists():
        raise ValueError("Choose a fresh sheet path")
    times, end, ticks, base = frame_timing(args.video)
    jobs = list(parse(args.plan, times, end))
    indices = sorted({k for _, picks in jobs for k in picks})
    evidence = {"sha256": {"plan": digest(args.plan), "video": digest(args.video)},
                "long_edge": max(slot) if slot else size, "ocr": args.ocr, "reads": []}
    bounds = (size, size)
    if slot:
        fit = args.fit or "cover"
        geometry = slot_geometry(args.video, slot, fit)
        origin, fitted, raster_origin, bounds = geometry
        evidence["slot"] = {
            "width_px": slot[0], "height_px": slot[1], "fit": fit,
            "picture_box_px": [float(origin[0]), float(origin[1]),
                               float(origin[0] + fitted[0]), float(origin[1] + fitted[1])],
            "raster_picture_box_px": [*raster_origin, raster_origin[0] + bounds[0], raster_origin[1] + bounds[1]],
        }
    pictures = []
    with TemporaryDirectory() as tmp:
        paths = extract_frames(args.video, indices, ticks, base, Path(tmp), bounds=bounds)
        for job, picks in jobs:
            samples = []
            if slot:
                planned, visible, visibility = slot_region(job["box"], slot, geometry)
            for k in picks:
                with Image.open(paths[k]) as frame:
                    if slot:
                        crop = None
                        if visible is not None:
                            display = frame.convert("RGB")
                            if display.size != bounds:
                                display = display.resize(bounds, Image.Resampling.LANCZOS)
                            crop = display.crop(tuple(n - offset for n, offset in zip(visible, raster_origin * 2, strict=True)))
                        box = visible
                    else:
                        box = tuple(round(r * d) for r, d in zip(job["box"], frame.size * 2, strict=True))
                        crop = frame.crop(box).convert("RGB")
                if crop is not None and min(crop.size) < 1:
                    raise ValueError("Screen region measures less than one pixel")
                probe = {"frame": k, "pts_s": float(times[k]), "box_px": box}
                if args.ocr:
                    if crop is None:
                        probe.update(observed=None, match=False, ocr_skipped="no visible pixels")
                    else:
                        got, retried = recognize(crop, args.ocr)
                        if retried:
                            probe["contrast_retry"] = True
                        probe.update(observed=got, match=normalize(got) == normalize(job["text"]))
                samples.append(probe)
                title = label_time(times[k])
                if slot and visibility != "full":
                    title += " | clipped" if visibility == "partial" else " | outside slot"
                pictures.append((title, crop if crop is not None else missing_view()))
            read = {**job, "samples": samples}
            if slot:
                read.update(visibility=visibility, planned_slot_box_px=[float(n) for n in planned],
                            visible_slot_box_px=visible)
            evidence["reads"].append(read)
    rows = [pictures[i:i + 3] for i in range(0, len(pictures), 3)]
    tile_width = max(p.width for _, p in pictures)
    if slot:
        tile_width = max(tile_width, 150)
    board = Image.new("RGB", (3 * (tile_width + 10),
                               sum(row[0][1].height + 28 for row in rows)), "#181B21")
    pen = ImageDraw.Draw(board)
    y = 3
    for row in rows:
        for j, (title, crop) in enumerate(row):
            x = 5 + j * (board.width // 3)
            pen.text((x, y), title, fill="white")
            board.paste(crop, (x, y + 17))
        y += row[0][1].height + 28
    with args.sheet.open("xb") as fp:
        board.save(fp, format="PNG")
    evidence["sha256"]["sheet"] = digest(args.sheet)
    if args.ocr:
        evidence["all_samples_match"] = all(x["match"] for r in evidence["reads"] for x in r["samples"])
    if slot:
        evidence["all_reads_visible"] = all(r["visibility"] == "full" for r in evidence["reads"])
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("sheet", type=Path, help="Fresh PNG path")
    sizing = parser.add_mutually_exclusive_group()
    sizing.add_argument("--size", type=int, help="Long edge of the player in pixels (default: 384)")
    sizing.add_argument("--slot", type=parse_slot,
                        help="CSS video slot WIDTHxHEIGHT (64–1920 px per edge, long edge at least 120 px)")
    parser.add_argument("--fit", choices=("cover", "contain"), help="Centred object-fit with --slot (default: cover)")
    parser.add_argument("--ocr", help="Optional Tesseract language, e.g. eng, for single lines")
    try:
        args = parser.parse_args()
        if args.fit and not args.slot:
            parser.error("--fit requires --slot")
        data = check(args)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("all_samples_match", True) and data.get("all_reads_visible", True) else 1


if __name__ == "__main__":
    sys.exit(main())
