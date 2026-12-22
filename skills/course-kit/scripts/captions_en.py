#!/usr/bin/env python3
"""English caption track from <unit>/captions.en.txt and the Chinese cue times.

    python3 captions_en.py [--course PATH] <unit>

Reads <unit>/work/captions.json (times) and <unit>/captions.en.txt (text: "FIRST[-LAST]<tab>text",
" | " splits a span into captions timed in proportion to their length). Writes
<unit>/work/captions.en.srt and <unit>/TRANSCRIPT.en.txt. Fails on a cue left out or used twice, a
line over 42 characters after wrapping to two lines, or a caption faster than 20 characters a second.
"""
import json
import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

MAX_LINE, MAX_CPS = 42, 20.0


def ts(t):
    ms = round(t * 1000)
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def wrap(text):
    if len(text) <= MAX_LINE:
        return [text]
    best = None
    words = text.split(" ")
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if len(a) <= MAX_LINE and len(b) <= MAX_LINE:
            score = abs(len(a) - len(b))
            if best is None or score < best[0]:
                best = (score, [a, b])
    return best[1] if best else textwrap.wrap(text, MAX_LINE)


def build(root, unit):
    cues = json.loads((root / unit / "work/captions.json").read_text(encoding="utf-8"))
    used, out, problems = [], [], []
    for raw in (root / unit / "captions.en.txt").read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        span, text = raw.split("\t", 1)
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", span.strip())
        first, last = int(m.group(1)), int(m.group(2) or m.group(1))
        used += range(first, last + 1)
        start, end = cues[first - 1]["start"], cues[last - 1]["end"]
        parts = [p.strip() for p in text.split(" | ")]
        total = sum(len(p) for p in parts)
        t = start
        for p in parts:
            d = (end - start) * len(p) / total
            out.append((t, t + d - (0.04 if p is not parts[-1] else 0), p, cues[first - 1]["scene"]))
            t += d
    if used != list(range(1, len(cues) + 1)):
        missing = sorted(set(range(1, len(cues) + 1)) - set(used))
        problems.append(f"cues not covered exactly once: missing {missing}, order/duplicates in {len(used)} entries")
    srt, transcript, scene = [], [], None
    for i, (a, b, text, sc) in enumerate(out, 1):
        lines = wrap(text)
        if len(lines) > 2 or any(len(l) > MAX_LINE for l in lines):
            problems.append(f"{i}: does not fit two lines of {MAX_LINE}: {text}")
        cps = len(text) / (b - a)
        if cps > MAX_CPS:
            problems.append(f"{i}: {cps:.1f} chars/s over {b - a:.2f} s: {text}")
        srt.append(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(lines) + "\n")
        if sc != scene:
            transcript.append("" if scene is None else "\n")
            scene = sc
        transcript.append(text + " ")
    (root / unit / "work/captions.en.srt").write_text("\n".join(srt), encoding="utf-8")
    body = "".join(transcript).replace(" \n", "\n\n").strip() + "\n"
    (root / unit / "TRANSCRIPT.en.txt").write_text(body, encoding="utf-8")
    worst = max(len(t) / (b - a) for a, b, t, _ in out)
    print(f"{unit}: {len(out)} English captions from {len(cues)} cues; fastest {worst:.1f} chars/s; "
          f"longest line {max(len(l) for _, _, t, _ in out for l in wrap(t))}")
    for p in problems:
        print("FAIL", p)
    return 1 if problems else 0


def main(argv):
    course, args = coursekit.pop_course(argv)
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    return build(coursekit.find_course(course), args[0])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
