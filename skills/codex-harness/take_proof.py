#!/usr/bin/env python3
"""Build an offline frame sheet and provenance record from one indexed Vortex capture."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from cue_frames import cue_indices, extract_frames, frame_timing, label_time, parse_time


CAPTURES = Path("shared/vortex/captures")
INDEX = CAPTURES.parent / "captures.jsonl"
TILE_WIDTH, TILE_HEIGHT = 960, 600
MAX_MARKS = 32


def parse_mark(value):
    label, separator, seconds = value.partition("=")
    if not separator or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", label):
        raise argparse.ArgumentTypeError("expected LABEL=SECONDS with a short ASCII label")
    return label, parse_time(seconds)


def capture_entry(project, capture_id):
    if not re.fullmatch(r"V[0-9]{8}-[0-9]{2,}", capture_id):
        raise ValueError("--id requires a full capture ID, e.g. V20261218-100")
    base = (project / CAPTURES).resolve()
    index = (project / INDEX).resolve()
    if base != project / CAPTURES or index != project / INDEX:
        raise ValueError("capture directory and index must be inside the project at their recorded locations")
    if not base.is_dir() or not index.is_file():
        raise ValueError("capture directory or captures.jsonl index is missing")

    matches = []
    with index.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                raise ValueError(f"invalid captures.jsonl record on line {line_number}") from None
            if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
                raise ValueError(f"invalid capture ID on index line {line_number}")
            if entry["id"] == capture_id:
                matches.append(entry)
    if len(matches) != 1:
        raise ValueError(f"capture ID {capture_id} is {'duplicated' if matches else 'missing'} in the index")

    entry = matches[0]
    name, size, sha256 = (entry.get(key) for key in ("file", "bytes", "sha256"))
    if (not isinstance(name, str) or not name or type(size) is not int or size <= 0 or
            not isinstance(sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", sha256)):
        raise ValueError("capture record lacks a valid file, byte count or SHA-256")
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts or relative.parent != CAPTURES:
        raise ValueError("indexed source must be in shared/vortex/captures")
    source = project / relative
    if source.resolve() != source or not source.is_file():
        raise ValueError("indexed source is missing or resolves outside its recorded location")
    return source, {"id": capture_id, "file": relative.as_posix(), "bytes": size, "sha256": sha256.lower()}


def file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verified_snapshot(source, entry, snapshot):
    if source.stat().st_size != entry["bytes"]:
        raise ValueError("source size differs from the capture index")
    # Decode only the verified bytes, even if the original changes during a probe.
    shutil.copyfile(source, snapshot)
    if snapshot.stat().st_size != entry["bytes"]:
        raise ValueError("source size changed while copying")
    if file_digest(snapshot) != entry["sha256"]:
        raise ValueError("source SHA-256 differs from the capture index")


def write_sheet(marked, paths, length, destination, capture_id):
    from PIL import Image, ImageDraw, ImageFont

    margin, gap, header, caption = 16, 12, 36, 62
    cols = min(2, length)
    rows = (length + cols - 1) // cols
    row_height = TILE_HEIGHT + caption + gap
    sheet = Image.new("RGB", (2 * margin + cols * TILE_WIDTH + (cols - 1) * gap,
                               2 * margin + header + rows * row_height - gap), "#141920")
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=22)
    pen.text((margin, margin), f"{capture_id}  |  Source file clock", fill="#f8fafc", font=font)
    boxes = []
    for mark_number, (label, requested, index, actual) in enumerate(marked):
        x = margin + mark_number % cols * (TILE_WIDTH + gap)
        y = margin + header + mark_number // cols * row_height
        pen.rectangle((x, y, x + TILE_WIDTH - 1, y + TILE_HEIGHT - 1), fill="#090c10")
        with Image.open(paths[index]) as frame:
            left = x + (TILE_WIDTH - frame.width) // 2
            top = y + (TILE_HEIGHT - frame.height) // 2
            sheet.paste(frame, (left, top))
            pixel_box = [left, top, left + frame.width, top + frame.height]
        pen.text((x, y + TILE_HEIGHT + 5), f"{label}  |  Mark {label_time(requested)}",
                 font=font, fill="#f8fafc")
        pen.text((x, y + TILE_HEIGHT + 31), f"Frame {index}  |  Displayed at {label_time(actual)}",
                 font=font, fill="#93dbff")
        boxes.append(pixel_box)
    sheet.save(destination, format="PNG")
    return boxes


def make_proof(project, capture_id, marks, out):
    if len(marks) > MAX_MARKS:
        raise ValueError(f"use no more than {MAX_MARKS} marks per sheet")
    labels = [label for label, _ in marks]
    if len(set(labels)) != len(labels):
        raise ValueError("duplicate mark labels")
    if any(current <= previous for (_, previous), (_, current) in zip(marks, marks[1:])):
        raise ValueError("mark times must be strictly increasing (no duplicates)")
    if out.exists() or out.is_symlink():
        raise ValueError("output directory already exists")
    source, entry = capture_entry(project, capture_id)

    with TemporaryDirectory(prefix=".take-proof-", dir=out.parent) as scratch:
        staging = Path(scratch)
        snapshot = staging / "capture.video"
        verified_snapshot(source, entry, snapshot)
        try:
            times, end, ticks, base = frame_timing(snapshot)
        except (ValueError, KeyError, IndexError, ZeroDivisionError):
            raise ValueError("could not establish the capture's decoded video timeline") from None
        marked = [(label, at, cue_indices(at, times, end)[1]) for label, at in marks]
        indices = sorted({index for _, _, index in marked})
        try:
            paths = extract_frames(snapshot, indices, ticks, base, staging, (TILE_WIDTH, TILE_HEIGHT))
        except ValueError:
            raise ValueError("could not extract and verify the marked video frames") from None

        sheet = staging / "sheet.png"
        rows = [(label, at, index, times[index]) for label, at, index in marked]
        boxes = write_sheet(rows, paths, len(rows), sheet, capture_id)
        origin = ticks[0] * base - times[0]
        report = {
            "schema_version": 1,
            "source": entry,
            "source_clock": {
                "origin": "container start time (exact stream start tick when equivalent); first frame if unavailable",
                "origin_pts_s": str(origin),
                "time_base": str(base),
                "first_frame_s": str(times[0]),
                "end_s_exclusive": None if end is None else str(end),
                "selection": "latest presented frame at or before mark, zero-based frame index in presentation order",
                "units": "seconds, exact rational strings except integer PTS in time-base ticks",
            },
            "sheet": {"file": "sheet.png", "sha256": file_digest(sheet), "box_format": "left, top, right, bottom (exclusive)"},
            "marks": [
                {"label": label, "requested_s": str(at), "frame_index": index,
                 "frame_pts": ticks[index], "frame_s": str(times[index]),
                 "sheet_frame_box_px": box}
                for (label, at, index), box in zip(marked, boxes, strict=True)
            ],
        }
        proof = staging / "proof.json"
        proof.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        # Reserve the output directory exclusively, then publish the finished pair.
        out.mkdir()
        linked = []
        try:
            for path in (sheet, proof):
                target = out / path.name
                os.link(path, target)
                linked.append(target)
        except OSError:
            for target in linked:
                target.unlink()
            out.rmdir()
            raise


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Marks use seconds on the source file clock (decimal or fraction), in strictly increasing order. "
               "Each shows the most recent frame displayed at or before that mark. "
               "Writes sheet.png and proof.json to a new directory. Requires FFmpeg, FFprobe and Pillow.",
    )
    parser.add_argument("--project", required=True, type=Path, help="existing project directory")
    parser.add_argument("--id", required=True, help="exact full ID from shared/vortex/captures.jsonl")
    parser.add_argument("--mark", required=True, action="append", type=parse_mark, metavar="LABEL=SECONDS",
                        help=f"repeat up to {MAX_MARKS} times, e.g. before=0.2 --mark settled=1.3")
    parser.add_argument("--out", required=True, type=Path, help="new output directory (parent must exist)")
    args = parser.parse_args()
    try:
        make_proof(args.project.expanduser().resolve(), args.id, args.mark, args.out.expanduser().absolute())
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"take_proof: {error}\n")
    print(f"{args.id} | {len(args.mark)} marks | {args.out / 'sheet.png'} | {args.out / 'proof.json'}")


if __name__ == "__main__":
    main()
