#!/usr/bin/env python3
"""Inspect adjacent frames at a cue or the motion through a time interval."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{command[0]} failed: {result.stderr.strip()}")
    return result


def frame_timing(video):
    result = run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
        "-show_frames", "-show_streams", "-show_format", "-show_entries",
        "frame=best_effort_timestamp,duration,pkt_duration:"
        "stream=time_base,start_pts,duration_ts:format=start_time",
        "-of", "json", str(video),
    ])
    if result.stderr:
        raise ValueError(f"ffprobe reported a decoding error: {result.stderr.strip()}")
    probe = json.loads(result.stdout)
    frames = probe.get("frames", [])
    if not frames:
        raise ValueError("no decodable video frames")
    if any("best_effort_timestamp" not in frame for frame in frames):
        raise ValueError("some video frames lack presentation timestamps")
    stream = probe["streams"][0]
    time_base = Fraction(stream["time_base"])
    ticks = [int(frame["best_effort_timestamp"]) for frame in frames]
    if any(current < previous for previous, current in zip(ticks, ticks[1:])):
        raise ValueError("video timestamps are not in presentation order")

    # Use the file clock when audio starts first. When the video starts the file,
    # its start tick retains the precision lost in the microsecond format timestamp.
    start_time = probe.get("format", {}).get("start_time")
    origin = Fraction(start_time) if start_time not in (None, "N/A") else ticks[0] * time_base
    stream_start = int(stream["start_pts"]) if "start_pts" in stream else None
    if stream_start is not None and abs(stream_start * time_base - origin) <= Fraction(1, 2_000_000):
        origin = stream_start * time_base
    times = [tick * time_base - origin for tick in ticks]
    final_frame = frames[-1]
    last_duration = int(final_frame.get("duration") or final_frame.get("pkt_duration") or 0)
    end_ticks = [ticks[-1] + last_duration] if last_duration > 0 else []
    if stream_start is not None and "duration_ts" in stream:
        stream_end = stream_start + int(stream["duration_ts"])
        if stream_end > ticks[-1]:
            end_ticks.append(stream_end)
    end_time = min(end_ticks) * time_base - origin if end_ticks else None
    return times, end_time, ticks, time_base


def seconds(value):
    rounded = f"{value:.12f}".rstrip("0").rstrip(".")
    return f"{rounded} s" if Fraction(rounded) == value else f"{rounded} s ({value} s)"


def label_time(value):
    return f"{value:.6f}".rstrip("0").rstrip(".") + " s"


def cue_indices(at, times, end_time):
    current = bisect_right(times, at) - 1
    if current < 0:
        raise ValueError(f"cue {seconds(at)} precedes the first video frame at {seconds(times[0])}")
    if end_time is not None and at >= end_time:
        raise ValueError(f"cue {seconds(at)} is at or after the video end at {seconds(end_time)}")
    if end_time is None and at > times[-1]:
        raise ValueError(f"cue {seconds(at)} follows the last known timestamp at {seconds(times[-1])}; "
                         "the video end is unknown")
    return (current - 1 if current else None, current,
            current + 1 if current + 1 < len(times) else None)


def span_indices(start, stop, times, end_time, step):
    """Include the frame displayed at start. The stop boundary is exclusive."""
    if start >= stop or step < 1:
        raise ValueError("a span needs START < END and a positive frame step")
    first = cue_indices(start, times, end_time)[1]
    if stop > (end_time if end_time is not None else times[-1]):
        raise ValueError("span extends beyond the known video duration")
    last = bisect_left(times, stop) - 1
    selected = list(range(first, last + 1, step))
    if selected[-1] != last:
        selected.append(last)
    if len(selected) > 96:
        raise ValueError("over 96 tiles: shorten the span or increase --step")
    return selected


def extract_frames(video, indices, ticks, time_base, directory, bounds=(640, 400)):
    selection = "+".join(f"eq(n,{index})" for index in indices)
    result = run([
        "ffmpeg", "-hide_banner", "-loglevel", "info", "-nostats", "-nostdin", "-xerror", "-copyts",
        "-reinit_filter", "0", "-protocol_whitelist", "file", "-i", str(video), "-map", "0:V:0",
        "-vf", f"select='{selection}',showinfo=checksum=0,"
        f"scale={bounds[0]}:{bounds[1]}:force_original_aspect_ratio=decrease:reset_sar=1",
        "-frames:v", str(len(indices)), "-fps_mode", "passthrough", str(directory / "%06d.png"),
    ])
    bases = re.findall(r"showinfo[^\n]+config in time_base: (\d+/\d+)", result.stderr)
    selected_ticks = re.findall(r"showinfo[^\n]+\bn:\s*\d+\s+pts:\s*(-?\d+)", result.stderr)
    if (len(bases) != 1 or
            [int(tick) * Fraction(bases[0]) for tick in selected_ticks] !=
            [ticks[index] * time_base for index in indices]):
        raise ValueError("decoded frame timestamps differ from the probe; cannot label the sheet")
    paths = sorted(directory.glob("*.png"))
    if len(paths) != len(indices):
        raise ValueError(f"extracted {len(paths)} images for {len(indices)} selected frames")
    return dict(zip(indices, paths))


def write_strip(indices, times, paths, destination):
    from PIL import Image, ImageDraw, ImageFont

    with Image.open(paths[indices[0]]) as first:
        w = min(420, first.width)
        h = round(w * first.height / first.width)
    cols = min(4, len(indices))
    rows = (len(indices) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 8) + 8, rows * (h + 36) + 8), "#141920")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=16)
    for n, index in enumerate(indices):
        x, y = 8 + n % cols * (w + 8), 8 + n // cols * (h + 36)
        with Image.open(paths[index]) as frame:
            frame.thumbnail((w, h), Image.Resampling.LANCZOS)
            sheet.paste(frame, (x + (w-frame.width)//2, y + (h-frame.height)//2))
        draw.text((x, y+h+5), f"#{index}   {label_time(times[index])}", font=font, fill="#f8fafc")
    sheet.save(destination, format="PNG")


def write_sheet(rows, times, paths, destination):
    from PIL import Image, ImageDraw, ImageFont

    tile_width, tile_height, row_height = 640, 400, 485
    margin, gap = 16, 10
    width = 2 * margin + 3 * tile_width + 2 * gap
    sheet = Image.new("RGB", (width, 2 * margin + len(rows) * row_height), "#141920")
    draw = ImageDraw.Draw(sheet)
    heading = ImageFont.load_default(size=24)
    caption = ImageFont.load_default(size=19)
    for row_number, (at, indices) in enumerate(rows):
        y = margin + row_number * row_height
        draw.text((margin, y), f"Cue {label_time(at)}", font=heading, fill="#f8fafc")
        for column, (label, index) in enumerate(zip(("Previous", "Current", "Next"), indices)):
            x = margin + column * (tile_width + gap)
            top = y + 33
            draw.rectangle((x, top, x + tile_width - 1, top + tile_height - 1), fill="#090c10")
            if index is None:
                draw.text((x + tile_width // 2, top + tile_height // 2), "No frame",
                          font=caption, fill="#aab6c3", anchor="mm")
                detail = label
            else:
                with Image.open(paths[index]) as frame:
                    sheet.paste(frame, (x + (tile_width - frame.width) // 2,
                                        top + (tile_height - frame.height) // 2))
                detail = f"{label}   |   frame {index}   |   {label_time(times[index])}"
            color = "#93dbff" if label == "Current" else "#c9d2dc"
            draw.text((x, top + tile_height + 9), detail, font=caption, fill=color)
    sheet.save(destination, format="PNG")


def parse_time(value):
    try:
        at = Fraction(value)
        if at >= 0:
            return at
    except (ValueError, ZeroDivisionError):
        pass
    raise argparse.ArgumentTypeError("expected nonnegative seconds as a decimal or fraction")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Current is the latest frame at or before the cue. Frame numbers start at zero. "
               "Cues must fall within the video stream. Requires FFmpeg, FFprobe and Pillow.",
    )
    parser.add_argument("--video", required=True, type=Path, help="local video file")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--at", action="append", type=parse_time,
                      help="seconds on the file clock, e.g. 2.375 or 1001/24000; repeat for each cue")
    mode.add_argument("--span", nargs=2, type=parse_time, metavar=("START", "END"),
                      help="frames displayed during [START, END) in seconds, up to 96 tiles")
    parser.add_argument("--step", type=int, help="sample every Nth frame within a span, always including the last")
    parser.add_argument("--out", required=True, type=Path, help="new PNG sheet in an existing directory")
    args = parser.parse_args()
    video = args.video.expanduser().resolve()
    out = args.out.expanduser().absolute()
    try:
        if not video.is_file():
            raise ValueError(f"video is not a local file: {video}")
        if out.suffix.lower() != ".png":
            raise ValueError("--out must name a .png file")
        if out.exists() or out.is_symlink():
            raise ValueError(f"output already exists: {out}")
        times, end_time, ticks, time_base = frame_timing(video)
        if args.span:
            step = 1 if args.step is None else args.step
            indices = span_indices(*args.span, times, end_time, step)
        else:
            if args.step is not None:
                parser.error("--step requires --span")
            rows = [(at, cue_indices(at, times, end_time)) for at in args.at]
            indices = sorted({index for _, row in rows for index in row if index is not None})
        with tempfile.TemporaryDirectory(prefix=".cue-frames-", dir=out.parent) as scratch:
            directory = Path(scratch)
            paths = extract_frames(video, indices, ticks, time_base, directory)
            staged = directory / "sheet.png"
            if args.span:
                write_strip(indices, times, paths, staged)
            else:
                write_sheet(rows, times, paths, staged)
            os.link(staged, out)
    except (ImportError, OSError, ValueError) as error:
        parser.exit(1, f"cue_frames: {error}\n")

    if args.span:
        print(f"{len(indices)} tiles from frames {indices[0]}–{indices[-1]} (step {step}, last included)")
        print(f"Sheet: {out}")
        return
    for at, indices in rows:
        details = [f"frame {index} at {seconds(times[index])}" if index is not None else "no frame"
                   for index in indices]
        print(f"Cue {seconds(at)} | previous: {details[0]} | current: {details[1]} | next: {details[2]}")
    print(f"Sheet: {out}")


if __name__ == "__main__":
    main()
