"""Check a plain UTF-8 SRT against a final video's duration and optional transcript."""

import argparse
from decimal import Decimal, InvalidOperation
from itertools import groupby, zip_longest
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata


TIMESTAMP = r"[0-9]{2}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"({TIMESTAMP})[ \t]*-->[ \t]*({TIMESTAMP})")


def read_utf8(path, label):
    try:
        if not path.is_file():
            raise ValueError(f"{label} must be a local regular file")
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{label} is not UTF-8") from None
    except OSError:
        raise ValueError(f"could not read {label}") from None
    if re.search(r"[\x00-\x08\x0b-\x1f\x7f]", text):
        raise ValueError(f"{label} contains unexpected control characters")
    return text


def positive_duration(value):
    try:
        duration = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError("duration must be a positive, finite number of seconds") from None
    if not duration.is_finite() or duration <= 0:
        raise ValueError("duration must be a positive, finite number of seconds")
    return duration


def video_duration(path):
    try:
        is_file = path.is_file()
    except OSError:
        is_file = False
    if not is_file:
        raise ValueError("video must be a local regular file")
    command = ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
               "-show_entries", "stream=index:format=duration", "-of", "json", str(path.absolute())]
    try:
        result = subprocess.run(command, check=True, capture_output=True, timeout=30)
        data = json.loads(result.stdout)
    except FileNotFoundError:
        raise ValueError("ffprobe is required with --video") from None
    except (subprocess.SubprocessError, OSError, ValueError):
        raise ValueError("could not probe the video duration") from None
    if result.stderr or not data.get("streams"):
        raise ValueError("ffprobe did not find a readable video stream")
    try:
        return positive_duration(data.get("format", {}).get("duration"))
    except ValueError:
        raise ValueError("ffprobe did not report a finite, positive video duration") from None


def milliseconds(timestamp):
    hours, minutes, seconds, millis = map(int, re.split(r"[:,]", timestamp))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def check_srt(text, duration):
    captions, errors, warnings = [], [], []
    last_start = -1
    latest_end, latest_location = -1, None
    number = 0
    for nonempty, lines in groupby(enumerate(text.split("\n"), 1), key=lambda item: bool(item[1].strip())):
        if not nonempty:
            continue
        block = list(lines)
        number += 1
        line, index = block[0]
        location = f"cue {number} (line {line})"
        if index.strip().lstrip("0") != str(number):
            errors.append(f"{location} expected index {number}")
        if len(block) < 2 or not (match := TIMING.fullmatch(block[1][1].strip())):
            errors.append(f"{location} expected a timing line HH:MM:SS,mmm --> HH:MM:SS,mmm")
            continue
        first, last = match.groups()
        location = f"cue {number} (line {line}, {first} --> {last})"
        body = [part for _, part in block[2:]]
        if not body:
            errors.append(f"{location} has no caption text")
        elif any(TIMING.fullmatch(part.strip()) for part in body):
            errors.append(f"{location} contains a second timing line. Check the blank line between cues")
        captions.append(("\n".join(body), location))
        start, end = milliseconds(first), milliseconds(last)
        if start >= end:
            errors.append(f"{location} must start before it ends")
            continue
        if Decimal(end).scaleb(-3) > duration:
            errors.append(f"{location} ends after the {duration} s duration")
        if start < last_start:
            errors.append(f"{location} starts before the previous cue")
        elif start < latest_end:
            warnings.append(f"{location} overlaps {latest_location}")
        last_start = start
        if end > latest_end:
            latest_end, latest_location = end, location
    if number == 0:
        errors.append("SRT has no cues")
    return captions, errors, warnings


def wraps_without_space(character):
    name = unicodedata.name(character, "")
    return (
        name.startswith(("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-", "HIRAGANA ", "KATAKANA "))
        or (unicodedata.category(character).startswith("P") and unicodedata.east_asian_width(character) in {"F", "W"})
    )


def normalized_text(parts):
    previous = ""
    for text, location in parts:
        for word in unicodedata.normalize("NFC", text).split():
            # Keep meaningful spaces in languages with word breaks while allowing CJK wraps.
            if previous and not (wraps_without_space(previous) or wraps_without_space(word[0])):
                yield " ", location
            for character in word:
                yield character, location
            previous = word[-1]


def transcript_error(captions, transcript):
    if not transcript.strip():
        return "transcript has no text"
    expected = normalized_text([(transcript, None)])
    for position, (actual, reference) in enumerate(zip_longest(normalized_text(captions), expected), 1):
        if actual is None:
            return f"transcript has additional text after {captions[-1][1]} (normalized character {position})"
        character, location = actual
        if reference is None or character != reference[0]:
            return f"transcript differs at {location} (normalized character {position})"
    return None


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Use text from the same caption language, in cue order. Comparison folds whitespace, "
               "allows common Han/kana wraps and normalizes Unicode NFC. Case and punctuation count. "
               "Overlap is a warning. Exit codes are 0 for pass, 1 for failed checks, 2 for input errors.",
    )
    parser.add_argument("srt", type=Path, help="plain UTF-8 SRT with sequential indices starting at 1")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--video", type=Path, help="local final film (requires ffprobe). Check against its presentation duration")
    source.add_argument("--duration", metavar="SECONDS", help="explicit presentation duration in seconds")
    parser.add_argument("--transcript", type=Path, help="optional clean UTF-8 text in caption reading order")
    args = parser.parse_args()
    try:
        duration = video_duration(args.video) if args.video else positive_duration(args.duration)
        captions, errors, warnings = check_srt(read_utf8(args.srt, "SRT"), duration)
        if args.transcript and not errors:
            mismatch = transcript_error(captions, read_utf8(args.transcript, "transcript"))
            if mismatch:
                errors.append(mismatch)
    except ValueError as error:
        parser.exit(2, f"Error: {error}\n")

    for message in warnings:
        print(f"Warning: {message}", file=sys.stderr)
    for message in errors:
        print(f"Error: {message}", file=sys.stderr)
    if errors:
        return 1
    coverage = " and transcript matched" if args.transcript else ""
    print(f"Checked {len(captions)} cue(s) against {duration} s{coverage}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
