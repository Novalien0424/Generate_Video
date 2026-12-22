#!/usr/bin/env python3
"""unpack: install the files an API answer returned between markers, after backing up the old ones.

    unpack.py ANSWER.md --into DIR --expect SCRIPT.md --expect FACTS.md        # dry run: what would change
    unpack.py ANSWER.md --into DIR --expect SCRIPT.md --expect FACTS.md --apply

The brief asks for this shape, and nothing outside it:

    =====REPORT=====
    (the reviser's notes; never installed)
    =====SCRIPT.md=====
    (the complete file)
    =====FACTS.md=====
    (the complete file)
    =====END=====

Refuses the whole answer, writing nothing, when: =====END===== is missing (the answer was cut off),
a part is empty or starts with a code fence (the model wrapped the file), a name leaves DIR, or the
names differ from --expect. With --apply, each file it replaces is first copied to
DIR/before-unpack-<time>/. Standard library only; it never calls the API.
"""
import argparse
import difflib
import re
import shutil
import sys
import time
from pathlib import Path

MARKER = re.compile(r"^=====([^=\s][^=]*?)=====\s*$")


def parts(text):
    """[(name, body)] in order, the text before the first marker, and whether END was seen."""
    found, name, lines, before, ended = [], None, [], [], False
    for line in text.splitlines(keepends=True):
        match = MARKER.match(line)
        if match:
            if name is not None:
                found.append((name, "".join(lines)))
            name, lines = match.group(1).strip(), []
            if name == "END":
                ended = True
                break
            continue
        (lines if name is not None else before).append(line)
    return found, "".join(before), ended


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("answer", help="the answer file delegate.py wrote (--out)")
    ap.add_argument("--into", required=True, help="the folder the files belong in")
    ap.add_argument("--expect", action="append", default=[], metavar="NAME",
                    help="a file name the answer must hold (repeat); other names are refused")
    ap.add_argument("--report-name", default="REPORT", help="the part that is notes, not a file (default REPORT)")
    ap.add_argument("--apply", action="store_true", help="back up and write; without it nothing is written")
    args = ap.parse_args()

    into = Path(args.into).expanduser().resolve()
    found, before, ended = parts(Path(args.answer).expanduser().read_text())
    problems = []
    if not ended:
        problems.append("no =====END===== marker: the answer was cut off or did not follow the shape")
    if before.strip():
        print(f"note: {len(before.strip())} characters before the first marker are ignored", file=sys.stderr)
    files = [(n, b) for n, b in found if n != args.report_name]
    names = [n for n, _ in files]
    if len(set(names)) != len(names):
        problems.append(f"a name occurs twice: {names}")
    if args.expect and sorted(names) != sorted(args.expect):
        problems.append(f"names {names} differ from --expect {args.expect}")
    for name, body in files:
        target = (into / name).resolve()
        if into not in target.parents:
            problems.append(f"{name}: leaves {into}")
        if not body.strip():
            problems.append(f"{name}: empty")
        elif body.lstrip().startswith("```"):
            problems.append(f"{name}: starts with a code fence")
    if problems:
        for problem in problems:
            print(f"unpack: refused: {problem}", file=sys.stderr)
        return 1

    backup = into / time.strftime("before-unpack-%Y%m%d-%H%M%S")
    for name, body in files:
        target = into / name
        if not body.endswith("\n"):
            body += "\n"
        old = target.read_text() if target.exists() else ""
        diff = list(difflib.unified_diff(old.splitlines(), body.splitlines(), lineterm="", n=0))
        changed = sum(1 for line in diff if line[:1] in "+-" and line[:3] not in ("+++", "---"))
        state = "new" if not target.exists() else ("unchanged" if old == body else f"{changed} lines differ")
        print(f"{name}: {len(body.splitlines())} lines ({state})")
        if args.apply and old != body:
            if target.exists():
                (backup / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup / name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body)
    if args.apply:
        print(f"written; old copies in {backup}" if backup.exists() else "written; nothing replaced")
    else:
        print("dry run: nothing written (--apply to install)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
