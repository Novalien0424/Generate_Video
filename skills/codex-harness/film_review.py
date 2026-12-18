#!/usr/bin/env python3
"""Check authored editorial targets against a local encoded MP4 and optional evidence.

Example plan (seconds on the cut clock):
  {
    "profile": "intro",
    "limits": {"duration_tolerance_s": 0.05, "min_stop_s": 0.8,
               "max_footage_fraction": 0.25, "max_footage_run_s": 2},
    "segments": [
      {"label": "Identity", "start_s": 0, "end_s": 3, "footage": false, "hold_s": 2.5},
      {"label": "Product still", "start_s": 3, "end_s": 4, "footage": true, "hold_s": null}
    ],
    "anchors": [{"name": "brand", "pattern": "Acme", "deadline_s": 2}],
    "accents": [{"name": "reveal", "at_s": 3, "tolerance_s": 0.12, "min_rise_db": 6}]
  }

Mark any camera imagery as footage, including stills, thumbnails and composite
overlays. Split segments where its presence changes. Omit hold_s to test the full
segment, set it to null for non-reading material, or supply the settled readable
time. Override the default minimum for a readable stop with min_s.

Anchor patterns search one SRT cue at a time, case-insensitively. The cue must
finish by deadline_s (inclusive) and/or before_footage (true, exclusive). A
before_footage anchor requires an actual footage segment. Accents use a score
stem exported from cut time zero, with any leading silence intact.
"""

import argparse
from array import array
from decimal import Decimal, DecimalException
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

from caption_check import TIMING, check_srt, milliseconds, positive_duration, read_utf8
from cue_frames import frame_timing


WINDOW_MS = 10
RATE = 16000
CHANNELS = 2
BASELINE_WINDOWS = 3
LEVEL_FLOOR_DBFS = -55


def fields(value, location, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError(f"{location} must be an object")
    missing = set(required) - value.keys()
    unknown = value.keys() - (set(required) | set(optional))
    if missing or unknown:
        issues = [f"missing {', '.join(sorted(missing))}"] if missing else []
        if unknown:
            issues.append(f"unknown {', '.join(sorted(unknown))}")
        raise ValueError(f"{location}: {', '.join(issues)}")


def unique_object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("plan contains a duplicate field")
    return value


def number(value, location, minimum=0, maximum=None):
    if type(value) not in (int, Decimal):
        raise ValueError(f"{location} must be a finite number")
    try:
        approximation = float(value)
    except (OverflowError, ValueError):
        approximation = math.inf
    if not math.isfinite(approximation) or (not approximation and value != 0):
        raise ValueError(f"{location} must be a finite number within the supported precision")
    if value < minimum or (maximum is not None and value > maximum):
        bounds = f"between {minimum} and {maximum}" if maximum is not None else f"at least {minimum}"
        raise ValueError(f"{location} must be {bounds}")
    return Fraction(value)


def nonempty_string(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location} must be a nonempty string")
    return value


def items(plan, section):
    entries = plan.get(section, [])
    if not isinstance(entries, list):
        raise ValueError(f"{section} must be an array")
    return [(f"{section}[{index}]", entry) for index, entry in enumerate(entries)]


def load_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal,
                      parse_constant=Decimal, object_pairs_hook=unique_object)
    fields(plan, "plan", ("profile", "limits", "segments"), ("anchors", "accents"))
    nonempty_string(plan["profile"], "profile")
    limit_fields = ("duration_tolerance_s", "min_stop_s", "max_footage_fraction", "max_footage_run_s")
    fields(plan["limits"], "limits", limit_fields)
    limits = {key: number(plan["limits"][key], f"limits.{key}",
                          maximum=1 if key == "max_footage_fraction" else None) for key in limit_fields}

    segments = []
    for location, segment in items(plan, "segments"):
        fields(segment, location, ("start_s", "end_s", "footage"), ("label", "hold_s", "min_s"))
        start = number(segment["start_s"], f"{location}.start_s")
        end = number(segment["end_s"], f"{location}.end_s")
        label = nonempty_string(segment.get("label", location), f"{location}.label")
        if start >= end:
            raise ValueError(f"{location}.end_s must be greater than start_s")
        if type(segment["footage"]) is not bool:
            raise ValueError(f"{location}.footage must be true or false")
        hold = segment.get("hold_s", end - start)
        if "hold_s" in segment and hold is not None:
            hold = number(hold, f"{location}.hold_s", maximum=end - start)
        minimum = limits["min_stop_s"]
        if "min_s" in segment:
            if hold is None:
                raise ValueError(f"{location}.min_s requires a readable stop")
            minimum = number(segment["min_s"], f"{location}.min_s")
        segments.append((label, start, end, segment["footage"], hold, minimum))
    if not segments:
        raise ValueError("segments must contain at least one segment")

    anchors = []
    for location, anchor in items(plan, "anchors"):
        fields(anchor, location, ("name", "pattern"), ("deadline_s", "before_footage"))
        name = nonempty_string(anchor["name"], f"{location}.name")
        pattern = nonempty_string(anchor["pattern"], f"{location}.pattern")
        if "before_footage" in anchor and anchor["before_footage"] is not True:
            raise ValueError(f"{location}.before_footage must be true when supplied")
        deadline = number(anchor["deadline_s"], f"{location}.deadline_s") if "deadline_s" in anchor else None
        before = anchor.get("before_footage", False)
        if deadline is None and not before:
            raise ValueError(f"{location} requires deadline_s or before_footage")
        try:
            regex = re.compile(pattern, re.IGNORECASE)
        except re.error as error:
            raise ValueError(f"{location}.pattern is invalid: {error}") from None
        if regex.search("") is not None:
            raise ValueError(f"{location}.pattern matches empty text")
        anchors.append((name, regex, deadline, before))

    accents = []
    for location, accent in items(plan, "accents"):
        fields(accent, location, ("name", "at_s", "tolerance_s", "min_rise_db"))
        name = nonempty_string(accent["name"], f"{location}.name")
        accents.append((name, *(number(accent[key], f"{location}.{key}")
                                for key in ("at_s", "tolerance_s", "min_rise_db"))))
        if accents[-1][-1] <= 0:
            raise ValueError(f"{location}.min_rise_db must be positive")
    for section, entries in (("anchors", anchors), ("accents", accents)):
        if len({entry[0] for entry in entries}) != len(entries):
            raise ValueError(f"{section} must have distinct names")
    return plan["profile"], limits, segments, anchors, accents


def timeline_checks(segments, limits, duration, decoded_end, report):
    stops, runs = [], []
    previous_end = Fraction(0)
    for label, start, end, footage, hold, minimum in segments:
        if start != previous_end:
            kind = "gap" if start > previous_end else "overlap"
            report["errors"].append(f"timeline {kind} before {label}: expected {float(previous_end)} s, got {float(start)} s")
        if footage:
            if runs and start == runs[-1][1]:
                runs[-1] = (runs[-1][0], end)
            else:
                runs.append((start, end))
        if hold is not None:
            stops.append({"label": label, "start_s": start, "end_s": end,
                          "hold_s": hold, "min_s": minimum, "pass": hold >= minimum})
            if hold < minimum:
                report["errors"].append(f"readable hold is too short at {label}")
        previous_end = end
    first_footage = runs[0][0] if runs else None
    total = sum(end - start for start, end in runs)
    longest = max((end - start for start, end in runs), default=0)
    fraction = Fraction(total, duration)
    decoded_difference = previous_end - decoded_end if decoded_end is not None else None
    report["timeline"].update({
        "plan_end_s": previous_end, "duration_difference_s": previous_end - duration,
        "decoded_end_difference_s": decoded_difference,
        "first_footage_s": first_footage, "footage_s": total,
        "footage_fraction": fraction, "max_footage_fraction": limits["max_footage_fraction"],
        "longest_footage_run_s": longest, "max_footage_run_s": limits["max_footage_run_s"],
        "footage_runs": [{"start_s": start, "end_s": end} for start, end in runs],
        "readable_stops": stops,
    })
    if abs(previous_end - duration) > limits["duration_tolerance_s"]:
        report["errors"].append("plan end differs from the encoded MP4 duration")
    elif decoded_difference is not None and abs(decoded_difference) > limits["duration_tolerance_s"]:
        report["errors"].append("plan end differs from the decoded video end")
    if fraction > limits["max_footage_fraction"]:
        report["errors"].append("footage fraction exceeds its budget")
    if longest > limits["max_footage_run_s"]:
        report["errors"].append("longest footage run exceeds its budget")
    return first_footage


def anchor_checks(path, anchors, duration, first_footage, report):
    if not path:
        report["errors"].append("anchors require --srt")
        return
    text = read_utf8(path, "SRT")
    captions, errors, warnings = check_srt(text, duration)
    report["warnings"].extend(warnings)
    if errors:
        report["errors"].extend(errors)
        return
    timings = (match for line in text.split("\n") if (match := TIMING.fullmatch(line.strip())))
    cues = []
    for index, ((body, _), timing) in enumerate(zip(captions, timings, strict=True), 1):
        start, end = (Fraction(milliseconds(timestamp), 1000) for timestamp in timing.groups())
        cues.append((index, start, end, unicodedata.normalize("NFC", " ".join(body.split()))))

    for name, regex, deadline, before in anchors:
        matches = [(index, start, end) for index, start, end, body in cues
                   if any(match.group() for match in regex.finditer(body))]
        # Use the first match by completion time. This is conservative for words
        # whose precise position inside the cue is unavailable.
        match = min(matches, key=lambda cue: cue[2], default=None)
        success = match is not None
        if deadline is not None and deadline > duration:
            success = False
            report["errors"].append(f"anchor {name} deadline falls after the encoded MP4")
        if before and first_footage is None:
            success = False
            report["errors"].append(f"anchor {name} requires a first footage segment")
        if match is None:
            report["errors"].append(f"anchor {name} has no matching timed cue")
        else:
            if deadline is not None and match[2] > deadline:
                success = False
                report["errors"].append(f"anchor {name} finishes after its deadline")
            if before and first_footage is not None and match[2] >= first_footage:
                success = False
                report["errors"].append(f"anchor {name} does not finish before the first footage")
        report["anchors"].append({
            "name": name, "deadline_s": deadline, "before_footage": before,
            "cue": {"index": match[0], "start_s": match[1], "end_s": match[2]} if match else None,
            "pass": success,
        })


def score_windows(path):
    result = subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file", "-i", str(path),
        "-map", "0:a:0", "-ar", str(RATE), "-ac", str(CHANNELS), "-f", "f32le", "pipe:1",
    ], capture_output=True, timeout=120)
    if result.returncode or result.stderr or not result.stdout:
        raise ValueError("could not decode score audio")
    samples = array("f", result.stdout)
    if sys.byteorder != "little":
        samples.byteswap()
    if any(not math.isfinite(sample) for sample in samples):
        raise ValueError("score contains nonfinite samples")
    width = RATE * CHANNELS * WINDOW_MS // 1000
    return [sum(x * x for x in samples[start:start + width]) / width
            for start in range(0, len(samples) - width + 1, width)]


def accent_checks(path, accents, duration, report):
    if not path:
        report["errors"].append("accents require --score")
        return
    windows = score_windows(path)
    step = Fraction(WINDOW_MS, 1000)
    floor = 10 ** (LEVEL_FLOOR_DBFS / 10)
    rises = {i: 10 * math.log10(max(energy, floor) / max(floor, sum(windows[i - BASELINE_WINDOWS:i]) / BASELINE_WINDOWS))
             for i, energy in enumerate(windows) if i >= BASELINE_WINDOWS}
    peaks = [(i * step, rises[i], 10 * math.log10(windows[i])) for i in range(BASELINE_WINDOWS, len(windows) - 1)
             if windows[i] >= floor and rises[i] > max(0, rises.get(i - 1, 0)) and rises[i] >= rises[i + 1]]
    report["score_method"] = {"window_ms": WINDOW_MS, "baseline_ms": BASELINE_WINDOWS * WINDOW_MS,
                              "level_floor_dbfs": LEVEL_FLOOR_DBFS}
    report["score_coverage_s"] = len(windows) * step
    for name, target, tolerance, minimum in accents:
        first, last = max(0, target - tolerance), min(duration, target + tolerance)
        enough_audio = min(duration, last + 2 * step) <= len(windows) * step
        hit = max((peak for peak in peaks if first <= peak[0] <= last and peak[0] < duration),
                  key=lambda peak: (peak[1], -abs(peak[0] - target)), default=None)
        success = target < duration and enough_audio and hit is not None and hit[1] >= minimum
        if target >= duration:
            report["errors"].append(f"accent {name} target is outside the encoded MP4")
        elif not enough_audio:
            report["errors"].append(f"accent {name} search window extends beyond measurable score audio")
        elif not success:
            report["errors"].append(f"accent {name} has no qualifying score transient within tolerance")
        report["accents"].append({
            "name": name, "target_s": target, "tolerance_s": tolerance, "min_rise_db": minimum,
            "detected_s": hit[0] if hit else None, "offset_s": hit[0] - target if hit else None,
            "rise_db": round(hit[1], 2) if hit else None, "level_dbfs": round(hit[2], 2) if hit else None,
            "pass": success,
        })


def mp4_duration(path):
    if path.suffix.lower() != ".mp4":
        raise ValueError("video must be an .mp4 file")
    result = subprocess.run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
        "-show_entries", "stream=index:format=format_name,duration", "-of", "json", str(path),
    ], capture_output=True, timeout=30)
    if result.returncode or result.stderr:
        raise ValueError("could not probe the encoded MP4")
    data = json.loads(result.stdout)
    media = data.get("format", {})
    if "mp4" not in media.get("format_name", "").split(",") or not data.get("streams"):
        raise ValueError("MP4 container with a video stream is required")
    return positive_duration(media.get("duration"))


def review(plan, video, srt, score, report):
    for label, path in (("plan", plan), ("video", video), ("srt", srt), ("score", score)):
        if path is None:
            continue
        if not path.is_file():
            report["errors"].append(f"{label} must be a local regular file: {path}")
            continue
        with path.open("rb") as source:
            report["sha256"][label] = hashlib.file_digest(source, "sha256").hexdigest()
    if report["errors"]:
        return
    profile, limits, segments, anchors, accents = load_plan(plan)
    report["profile"] = profile
    duration = mp4_duration(video)
    frames, decoded_end, _, _ = frame_timing(video)
    tolerance = limits["duration_tolerance_s"]
    report["timeline"] = {"encoded_duration_s": duration, "first_decoded_frame_s": frames[0],
                          "decoded_video_end_s": decoded_end, "duration_tolerance_s": tolerance,
                          "decoded_video_frames": len(frames)}
    if abs(frames[0]) > tolerance or decoded_end is None or abs(decoded_end - Fraction(duration)) > tolerance:
        report["errors"].append("decoded video does not cover the encoded MP4 duration within tolerance")
    first_footage = timeline_checks(segments, limits, Fraction(duration), decoded_end, report)
    if anchors or srt:
        anchor_checks(srt, anchors, duration, first_footage, report)
    if accents or score:
        accent_checks(score, accents, Fraction(duration), report)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0],
                                     epilog="Prints JSON. Exit code 0 passes and 1 fails the review.")
    parser.add_argument("plan", type=Path, help="authored JSON plan, with times in seconds")
    parser.add_argument("video", type=Path, help="encoded local MP4")
    parser.add_argument("--srt", type=Path, help="cut-aligned UTF-8 SRT for transcript anchors")
    parser.add_argument("--score", type=Path, help="cut-aligned music stem for measured accents")
    args = parser.parse_args()
    report = {"pass": False, "sha256": {}, "errors": [], "warnings": [], "anchors": [], "accents": [],
              "scope": ["Footage classification and readable hold times come from the plan.",
                        "Anchor evidence comes from SRT cue timings.",
                        "Score measurements use the supplied stem. Review the final mix and picture by ear and eye."]}
    try:
        review(args.plan.resolve(), args.video.resolve(), args.srt.resolve() if args.srt else None,
               args.score.resolve() if args.score else None, report)
    except (OSError, ValueError, OverflowError, DecimalException, subprocess.SubprocessError) as error:
        report["errors"].append(str(error))
    report["pass"] = not report["errors"]
    try:
        output = json.dumps(report, indent=2, default=float, allow_nan=False)
    except OverflowError:
        report = {"pass": False, "sha256": report["sha256"],
                  "errors": [*report["errors"], "measured values exceed JSON reporting precision"]}
        output = json.dumps(report, indent=2)
    print(output)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
