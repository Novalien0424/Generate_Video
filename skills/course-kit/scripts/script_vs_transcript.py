#!/usr/bin/env python3
"""Is every SCRIPT.md what its film says? Compare its narration with TRANSCRIPT.txt, and bundle the transcripts.

    python script_vs_transcript.py COURSE --out BUNDLE.txt u01 u02 u03
    python script_vs_transcript.py COURSE --out BUNDLE.txt --order order.json

COURSE   the course folder: one folder per unit, each with SCRIPT.md and TRANSCRIPT.txt (no course.json needed)
--order  the unit names in course order, instead of naming them: a JSON list, or a text file with one name a line
--out    the bundle to write: every transcript as it stands, in the order given, for the readers of a season audit

Prints one line per unit: SAME, DIFFERS with the scene and a little context of the first differences, or MISSING (no
TRANSCRIPT.txt). Not compared: white space, letters spaced for the voice ("V L M" is "VLM"), the film's title, scene
titles and the length on the last line. A unit that is not SAME is marked in the bundle too.

Exit 0: all the same. 1: a unit differs or has no transcript (the bundle is written). 2: cannot run (nothing written).
SAME says that script and transcript agree, not that the film online is the one they belong to: compare the final file
with the publish record for that (references/revisions.md, section 10). Standard library only.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import despace  # noqa: E402
import narration_digest  # noqa: E402

FOOTER = re.compile(r"片長\s*[\d:.]+")      # the last line timeline.py writes
CONTEXT, NEAR, SHOWN = 8, 6, 5              # characters around a difference; differences this close are one; how many


def squeeze(text):
    return "".join(despace.join(text).split())


def spoken(transcript):
    """The narration in a TRANSCRIPT.txt: without the film's title, the scene titles and the length."""
    lines = transcript.strip().splitlines()
    if lines and FOOTER.fullmatch(lines[-1].strip()):
        lines.pop()
    blocks = [b.splitlines() for b in re.split(r"\n\s*\n", "\n".join(lines[1:]).strip())]
    # title line, then narration; a block of one line has no title and is all narration
    return "".join(squeeze(" ".join(b[1:] if len(b) > 1 else b)) for b in blocks)


def differences(scenes, transcript):
    """["S03 script「…」 transcript「…」", …] for [(scene id, title, narration)] against a transcript's text."""
    said, starts, script = spoken(transcript), [], ""
    for sid, _, words in scenes:
        starts.append((len(script), sid))
        script += squeeze(words)
    if script == said:
        return []
    spans = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, script, said, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if spans and a1 - spans[-1][1] <= NEAR:
            spans[-1][1], spans[-1][3] = a2, b2
        else:
            spans.append([a1, a2, b1, b2])

    def around(text, i, j):
        words = text[i:j] if j - i <= 40 else f"{text[i:i + 18]}……{text[j - 18:j]}"
        return f"「{text[max(0, i - CONTEXT):i]}[{words}]{text[j:j + CONTEXT]}」"

    def where(i, j):
        """The scene of a stretch of the script, or its first and last. A scene left out can be matched one
        character early (every scene ends in 。), so a longer stretch is placed by its second character."""
        first, last = ([sid for at, sid in starts if at <= k][-1] for k in (i + (j - i > 1), max(i, j - 1)))
        return first if first == last else f"{first} to {last}"

    return [f"{where(a1, a2)} script{around(script, a1, a2)} transcript{around(said, b1, b2)}" for a1, a2, b1, b2 in spans]


def read_order(path):
    text = Path(path).read_text(encoding="utf-8")
    if text.lstrip().startswith("["):
        return json.loads(text)
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("course")
    ap.add_argument("units", nargs="*")
    ap.add_argument("--order")
    ap.add_argument("--out", required=True)
    args = ap.parse_intermixed_args(argv)      # units may follow the options, on any Python 3
    if bool(args.units) == bool(args.order):
        ap.error("name the units, or give --order, not both")
    course, out = Path(args.course).expanduser(), Path(args.out).expanduser()
    lines, bundle, bad = [], [], 0
    try:
        units = args.units or read_order(args.order)
        if not units or not all(isinstance(u, str) for u in units):
            raise ValueError("the order must be a list of unit names")
        twice = sorted({u for u in units if units.count(u) > 1})
        if twice:
            raise ValueError(f"named twice: {twice}")
        for u in units:
            title, scenes = narration_digest.scenes(u, (course / u / "SCRIPT.md").read_text(encoding="utf-8"))
            path = course / u / "TRANSCRIPT.txt"
            text = path.read_text(encoding="utf-8").strip() if path.is_file() else None
            found = differences(scenes, text) if text is not None else []
            if text is None:
                state, line = "MISSING", f"{u}: MISSING no TRANSCRIPT.txt"
            elif found:
                more = f" | and {len(found) - SHOWN} more" if len(found) > SHOWN else ""
                state, line = "DIFFERS", f"{u}: DIFFERS ({len(found)}) " + " | ".join(found[:SHOWN]) + more
            else:
                state, line = "SAME", f"{u}: SAME"
            bad += state != "SAME"
            lines.append(line)
            note = {"SAME": "", "DIFFERS": " (its SCRIPT.md differs)", "MISSING": f" {title} (no TRANSCRIPT.txt)"}[state]
            bundle.append(f"===== {u}{note} =====\n{text or ''}".rstrip())
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n\n\n".join(bundle) + "\n", encoding="utf-8")
    except (narration_digest.DigestError, OSError, ValueError) as e:
        print(f"script_vs_transcript.py: nothing written\n{e}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    print(f"{out}: {len(units)} transcripts in order, {len(units) - bad} the same as their scripts, {bad} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
