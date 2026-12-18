#!/usr/bin/env python3
"""Test a single visible UI change in a steady shot against two real reference crops.

Use a tight crop around the changing control and a short span containing both states.
Every displayed frame must match the expected side of the cue. A cut that dissolves,
moves, swaps pages or crosses a loading state needs a different comparison.
"""

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from compare_source import difference
from cue_frames import (
    cue_indices,
    extract_frames,
    frame_timing,
    label_time,
    span_indices,
)
from PIL import Image, ImageDraw, ImageFilter
from screen_reads import digest


def crop(image, region):
    box = tuple(round(v * n) for v, n in zip(region, image.size * 2, strict=True))
    if min(box[2] - box[0], box[3] - box[1]) < 4:
        raise ValueError("Use a readable region of at least four pixels on both axes")
    return image.crop(box).convert("RGB").filter(ImageFilter.GaussianBlur(0.72))


def reference(path, size):
    with Image.open(path) as im:
        return (
            im.convert("RGB")
            .resize(size, Image.Resampling.LANCZOS)
            .filter(ImageFilter.GaussianBlur(0.72))
        )


def check(a):
    l, t, r, b = a.box
    if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
        raise ValueError("box must be normalized left top right bottom")
    times, end, ticks, base = frame_timing(a.video)
    indices = span_indices(*a.span, times, end, 1)
    cue = cue_indices(a.at, times, end)[1]
    if not indices[0] < cue <= indices[-1]:
        raise ValueError("Need both states in the requested span")
    bounds = (1920, 1200) if getattr(a, "detail", False) else (640, 400)
    with TemporaryDirectory() as tmp:
        images = extract_frames(a.video, indices, ticks, base, Path(tmp), bounds)
        observed = {}
        for k, path in images.items():
            with Image.open(path) as im:
                observed[k] = crop(im, a.box)
    w, h = observed[cue].size
    refs = [reference(p, (w, h)) for p in (a.before, a.after)]
    separation = difference(*refs)
    if separation < 4:
        raise ValueError("Inconclusive reference crops. Isolate the changing pixels.")
    rows = []
    for k, im in observed.items():
        dist = [difference(im, ref) / separation for ref in refs]
        expected = int(k >= cue)
        # Less than half a reference separation rules out both a tie and a
        # wrong picture that only happens to look closer to the expected state.
        rows.append(
            {
                "frame": k,
                "pts_s": float(times[k]),
                "expected": ("before", "after")[expected],
                "relative_errors": [round(v, 4) for v in dist],
                "match": dist[expected] < 0.5,
            }
        )
    picks = [("Reference A", refs[0]), ("Reference B", refs[1])]
    picks += [
        (label_time(times[k]), observed[k])
        for k in (indices[0], cue - 1, cue, indices[-1])
    ]
    d = max(128, w + 12)
    board = Image.new("RGB", (2 * d, 3 * (h + 30)), "#111923")
    pen = ImageDraw.Draw(board)
    for i, (label, picture) in enumerate(picks):
        x, y = 5 + (i % 2) * d, 3 + (i // 2) * (h + 30)
        pen.text((x, y), label, fill="white")
        board.paste(picture, (x, y + 19))
    hashes = {name: digest(getattr(a, name)) for name in ("before", "after", "video")}
    with a.sheet.open("xb") as fp:
        board.save(fp, format="PNG")
    hashes["sheet"] = digest(a.sheet)
    return {
        "pass": all(row["match"] for row in rows),
        "cue_frame": cue,
        "box": a.box,
        "sample_size": [w, h],
        "sha256": hashes,
        "reference_mae": round(separation, 3),
        "frames": rows,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("before", type=Path, help="Native crop of the first state")
    p.add_argument("after", type=Path, help="Matching crop of the second state")
    p.add_argument("sheet", type=Path, help="New comparison PNG")
    p.add_argument(
        "--span",
        type=Fraction,
        nargs=2,
        required=True,
        metavar=("START", "END"),
        help="Seconds, end exclusive, up to 96 displayed frames",
    )
    p.add_argument(
        "--at",
        type=Fraction,
        required=True,
        help="Time of first displayed changed frame",
    )
    p.add_argument(
        "--detail",
        action="store_true",
        help="Sample inside a 1920 × 1200 preview for small controls (default 640 × 400)",
    )
    p.add_argument(
        "--box",
        type=float,
        nargs=4,
        required=True,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
        help="Normalized crop of the output picture",
    )
    try:
        report = check(p.parse_args())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
