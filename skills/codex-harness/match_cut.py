"""Find candidate shot alignments using grayscale normalized cross-correlation."""

import argparse
import json
from pathlib import Path

import av
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve


def read_frames(video, first, stop, label):
    video = video.expanduser().resolve()
    if not video.is_file():
        raise ValueError(f"{label} is not a local file: {video}")
    try:
        with av.open(
            str(video), options={"protocol_whitelist": "file", "err_detect": "explode"}
        ) as container:
            if not container.streams.video:
                raise ValueError(f"{label} has no video stream: {video}")
            for index, frame in enumerate(container.decode(video=0)):
                if frame.is_corrupt:
                    raise ValueError(f"{label} frame {index} is corrupt")
                if index >= first:
                    yield index, frame
                if index + 1 == stop:
                    return
    except av.FFmpegError as error:
        raise ValueError(f"could not decode {label}: {error}") from error
    raise ValueError(f"{label} ended before requested frame {stop - 1}")


def grayscale_crop(frame, box, label):
    x, y, width, height = box
    if x < 0 or y < 0 or width < 1 or height < 1:
        raise ValueError(f"{label} needs nonnegative coordinates and positive dimensions")
    if x + width > frame.width or y + height > frame.height:
        raise ValueError(f"{label} exceeds {frame.width} × {frame.height} frame bounds")
    return frame.to_image().crop((x, y, x + width, y + height)).convert("L")


def templates(patch, widths, step, region):
    darkest, brightest = patch.getextrema()
    if darkest == brightest:
        raise ValueError("reference patch is flat")
    smallest, largest = widths
    last_width = smallest + (largest - smallest) // step * step
    if last_width > region[2] or round(last_width * patch.height / patch.width) > region[3]:
        raise ValueError("tested patch dimensions exceed --region bounds")

    for width in range(smallest, largest + 1, step):
        height = round(width * patch.height / patch.width)
        if height < 1:
            raise ValueError(f"reference patch at width {width} rounds to zero height")
        template = np.asarray(patch.resize((width, height), Image.Resampling.LANCZOS), dtype=np.float64)
        template -= template.mean()
        norm = np.linalg.norm(template)
        if norm == 0:
            raise ValueError(f"reference patch is flat at tested width {width}")
        yield template / norm


def integral_image(pixels):
    return np.pad(pixels.cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))


def window_sums(integral, height, width):
    return (
        integral[height:, width:]
        - integral[:-height, width:]
        - integral[height:, :-width]
        + integral[:-height, :-width]
    )


def best_in_frame(pixels, scaled_templates, region, index):
    sums = integral_image(pixels)
    squared_sums = integral_image(pixels**2)
    best = None
    for template in scaled_templates:
        height, width = template.shape
        local_sums = window_sums(sums, height, width)
        local_energy = window_sums(squared_sums, height, width) - local_sums**2 / template.size
        # Non-flat integer luminance has energy at least 0.5. Exclude tiny
        # floating-point residues from subtracting the squared window mean.
        valid = local_energy > 0.25
        if not valid.any():
            continue

        numerator = fftconvolve(pixels, template[::-1, ::-1], mode="valid")
        scores = np.zeros_like(numerator)
        np.divide(numerator, np.sqrt(np.maximum(local_energy, 0)), out=scores, where=valid)
        # Ignore FFT roundoff when ranking equal matches.
        scores = np.round(np.clip(scores, -1, 1), 12)
        scores[~valid] = -np.inf
        y, x = np.unravel_index(scores.argmax(), scores.shape)
        score = float(scores[y, x])
        if best is None or score > best["score"]:
            best = {
                "frame": index,
                "score": score,
                "box": [int(x) + region[0], int(y) + region[1], width, height],
            }
    return best


def match_cut(reference, frame, box, search, span, region, widths, step=1):
    first, stop = span
    if frame < 0 or first < 0 or first >= stop:
        raise ValueError("expected --frame >= 0 and 0 <= FIRST < STOP")
    if not 0 < widths[0] <= widths[1] or step < 1:
        raise ValueError("expected 0 < MIN <= MAX and a positive --step")

    ((_, ref_frame),) = read_frames(reference, frame, frame + 1, "--reference")
    patch = grayscale_crop(ref_frame, box, "--box")
    # Cache small scales only. A broad 4K search would otherwise allocate
    # the sum of every candidate patch area before examining its first frame.
    count = 1 + (widths[1] - widths[0]) // step
    cache = None

    matches = []
    for index, candidate in read_frames(search, first, stop, "--search"):
        crop = grayscale_crop(candidate, region, "--region")
        scales = cache if cache is not None else templates(patch, widths, step, region)
        if cache is None and 8 * count * crop.width * crop.height <= 32 * 1024**2:
            cache = list(scales)
            scales = cache
        match = best_in_frame(np.asarray(crop, dtype=np.float64), scales, region, index)
        if match is not None:
            matches.append(match)
            matches.sort(key=lambda hit: (-hit["score"], hit["frame"]))
            del matches[2:]
    if not matches:
        raise ValueError("no non-flat search windows in the requested span")
    return {"best": matches[0], "runner_up": matches[1] if len(matches) > 1 else None}


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Frame indices are zero-based in presentation order. STOP is exclusive. "
        "Width sampling starts at MIN and stops at or before MAX. "
        "Ties favor earlier frames, then narrower matches, then the top-left position. "
        "The runner-up is null when only one frame has a defined match.",
    )
    parser.add_argument(
        "--reference", required=True, type=Path, help="local video containing the reference patch"
    )
    parser.add_argument("--frame", required=True, type=int, help="reference frame index")
    parser.add_argument(
        "--box",
        required=True,
        nargs=4,
        type=int,
        metavar=("X", "Y", "W", "H"),
        help="reference patch bounds in pixels",
    )
    parser.add_argument("--search", required=True, type=Path, help="local video to search")
    parser.add_argument(
        "--span",
        required=True,
        nargs=2,
        type=int,
        metavar=("FIRST", "STOP"),
        help="range of search frame indices",
    )
    parser.add_argument(
        "--region",
        required=True,
        nargs=4,
        type=int,
        metavar=("X", "Y", "W", "H"),
        help="search region in pixels",
    )
    parser.add_argument(
        "--widths",
        required=True,
        nargs=2,
        type=int,
        metavar=("MIN", "MAX"),
        help="inclusive width limits for the scaled patch",
    )
    parser.add_argument("--step", default=1, type=int, help="width sampling step in pixels (default 1)")
    args = parser.parse_args()
    try:
        matches = match_cut(**vars(args))
    except (OSError, ValueError, av.FFmpegError) as error:
        parser.exit(1, f"match_cut: {error}\n")
    print(json.dumps(matches, separators=(",", ":")))


if __name__ == "__main__":
    main()
