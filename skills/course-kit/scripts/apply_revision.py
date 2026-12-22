#!/usr/bin/env python3
"""Apply an accepted revision proposal (<unit>/work/<rev>/REVISION.md) to the unit's SCRIPT.md and STORYBOARD.md.

    apply_revision.py [--course PATH] <unit> check [--rev NAME]   # parse, validate, change nothing
    apply_revision.py [--course PATH] <unit> apply [--rev NAME]   # write; copies of both files go to
                                                                  # <unit>/work/<rev>/before/
    options: --rev NAME        the revision folder under <unit>/work/ (default: the newest rev-* folder that holds a
                               REVISION.md; name folders rev-YYYY-MM-DD[-topic])
             --with-optional   also take scene blocks under a "Ready if wanted" section
             --skip S04,S10    leave these scenes as they are

What it takes from the proposal:
- every fenced block whose first line is `## Sxx | title` (section 2): replaces that scene block of SCRIPT.md;
- every storyboard table under a heading `### Sxx …` or `### Scene Sxx …` (section 3): replaces the beat table of
  that scene in STORYBOARD.md (a seventh "state" column is dropped).
Scene-header notes (purpose, reads) and on-screen strings are for the picture builder and are not applied here.

Checks: each PEAK phrase occurs exactly once in its narration; every cue quote 「…」 of a re-voiced scene's table
is in the new narration, in beat order.
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

HEAD = re.compile(r"^## (S\d+\w*) \|")


def parse(rev: str, with_optional: bool):
    cut = len(rev)
    if not with_optional:
        m = re.search(r"^## \d+\. Ready if wanted", rev, re.M)
        if m:
            cut = m.start()
    scenes = {}
    for m in re.finditer(r"^```[a-z]*\n(## (S\d+\w*) \|.*?)^```", rev, re.S | re.M):
        if m.start() < cut:
            scenes[m.group(2)] = m.group(1).rstrip("\n") + "\n"
    tables = {}
    a = re.search(r"^## 3\. Storyboard", rev, re.M)
    b = re.search(r"^## 4\. ", rev, re.M)
    sec = rev[a.end():b.start()] if a and b else ""
    for m in re.finditer(r"^### (?:Scene )?(S\d+\w*)\b[^\n]*\n(.*?)(?=^### |\Z)", sec, re.S | re.M):
        rows = []
        started = False
        for line in m.group(2).splitlines():
            if line.startswith("|"):
                started = True
                rows.append(line)
            elif started:
                break
        if rows and re.match(r"\|\s*#\s*\|", rows[0]):
            tables[m.group(1)] = rows
    return scenes, tables


def cells(row):
    return [c.strip() for c in re.split(r"(?<!\\)\|", row.strip().strip("|"))]


def norm_table(rows):
    """Drop a 7th column when the header has one."""
    if len(cells(rows[0])) <= 6:
        return rows
    out = []
    for r in rows:
        c = re.split(r"(?<!\\)\|", r.strip().strip("|"))
        out.append("|" + "|".join(c[:6]) + "|")
    return out


def narration(block):
    m = re.search(r"^NARRATION:\n(.*?)\n(?:VISUAL:|[A-Z][A-Za-z ()]*:)", block, re.S | re.M)
    if not m:
        m = re.search(r"^NARRATION:\n(.*?)\n", block, re.S | re.M)
    return m.group(1).strip() if m else ""


def validate(sid, block, rows, problems):
    nar = narration(block)
    if not nar:
        problems.append(f"{sid}: no NARRATION found")
        return
    for m in re.finditer(r"^PEAK:\s*[^|]*\|\s*(.*?)\s*\|", block, re.M):
        n = nar.count(m.group(1))
        if n != 1:
            problems.append(f"{sid}: PEAK phrase {m.group(1)!r} occurs {n} times")
    if rows:
        pos = 0
        for r in rows[2:]:
            c = cells(r)
            q = re.match(r"^「(.*)」", c[1])
            if not q:
                continue
            cue = q.group(1)
            # a cue cell may hold a quote that itself contains quotes: take up to the last 」 of the first quoted run
            i = nar.find(cue, pos)
            if i < 0:
                j = nar.find(cue)
                problems.append(f"{sid} b{c[0]}: cue {cue!r} " + ("out of order" if j >= 0 else "not in narration"))
            else:
                pos = i


def replace_scene(script, sid, block):
    lines = script.splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if HEAD.match(l) and HEAD.match(l).group(1) == sid), None)
    if start is None:
        raise SystemExit(f"{sid}: not in SCRIPT.md")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "".join(lines[:start]) + block + "\n" + "".join(lines[end:])


def existing_table(board, sid):
    lines = board.splitlines()
    start = next(i for i, l in enumerate(lines) if re.match(rf"^## Scene {sid}\b", l))
    t0 = next(i for i in range(start, len(lines)) if re.match(r"\|\s*#\s*\|", lines[i]))
    t1 = t0
    while t1 < len(lines) and lines[t1].startswith("|"):
        t1 += 1
    return lines[t0:t1]


def replace_table(board, sid, rows):
    lines = board.splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if re.match(rf"^## Scene {sid}\b", l)), None)
    if start is None:
        raise SystemExit(f"{sid}: not in STORYBOARD.md")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    t0 = next((i for i in range(start, end) if re.match(r"\|\s*#\s*\|", lines[i])), None)
    if t0 is None:
        raise SystemExit(f"{sid}: no beat table in STORYBOARD.md")
    t1 = t0
    while t1 < end and lines[t1].startswith("|"):
        t1 += 1
    old_n = t1 - t0 - 2
    return "".join(lines[:t0]) + "\n".join(rows) + "\n" + "".join(lines[t1:]), old_n


def option(argv, name):
    """The value after `name` in argv, or None."""
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return None


def rev_folder(u, name=None):
    """<unit>/work/<name>, or the newest work/rev-* folder holding a REVISION.md (by name, then time)."""
    if name:
        return u / "work" / name
    found = sorted((p for p in (u / "work").glob("rev-*") if (p / "REVISION.md").is_file()),
                   key=lambda p: (p.name, p.stat().st_mtime))
    if not found:
        raise SystemExit(f"{u.name}: no work/rev-*/REVISION.md; pass --rev NAME")
    return found[-1]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    course, argv = coursekit.pop_course(argv)
    values = {option(argv, k) for k in ("--skip", "--rev")}
    args = [a for a in argv if not a.startswith("--") and a not in values]
    if len(args) < 2 or args[1] not in ("check", "apply"):
        raise SystemExit(__doc__)
    unit, mode = args[0], args[1]
    with_optional = "--with-optional" in argv
    skip = set((option(argv, "--skip") or "").split(",")) - {""}
    u = coursekit.find_course(course) / unit
    revdir = rev_folder(u, option(argv, "--rev"))
    print(f"{unit}: proposal {revdir.name}/REVISION.md")
    rev = (revdir / "REVISION.md").read_text(encoding="utf-8")
    if "<<TABLE:" in rev:
        raise SystemExit(f"{unit}: the proposal still holds unfilled <<TABLE:…>> placeholders")
    scenes, tables = parse(rev, with_optional)
    scenes = {k: v for k, v in scenes.items() if k not in skip}
    tables = {k: norm_table(v) for k, v in tables.items() if k not in skip}
    script = (u / "SCRIPT.md").read_text(encoding="utf-8")
    board = (u / "STORYBOARD.md").read_text(encoding="utf-8")
    problems = []
    for sid, block in scenes.items():
        rows = tables.get(sid)
        if rows is None:  # the proposal keeps the scene's beats: check the new voice against the table as built
            rows = existing_table(board, sid)
            print(f"  {sid}: no new table; checked against the {len(rows) - 2} beats in STORYBOARD.md")
        validate(sid, block, rows, problems)
    new_script, new_board = script, board
    for sid, block in scenes.items():
        new_script = replace_scene(new_script, sid, block)
    for sid, rows in tables.items():
        new_board, old_n = replace_table(new_board, sid, rows)
        print(f"  {sid}: beats {old_n} -> {len(rows) - 2}" + ("" if sid in scenes else "  (picture only)"))
    print(f"{unit}: scenes re-voiced {sorted(scenes)}; tables {sorted(tables)}")
    for p in problems:
        print("  PROBLEM", p)
    if mode == "apply":
        if problems:
            raise SystemExit("not applied: fix the problems first")
        before = revdir / "before"
        before.mkdir(exist_ok=True)
        for name in ("SCRIPT.md", "STORYBOARD.md"):
            if not (before / name).exists():
                shutil.copy2(u / name, before / name)
        (u / "SCRIPT.md").write_text(new_script, encoding="utf-8")
        (u / "STORYBOARD.md").write_text(new_board, encoding="utf-8")
        print("applied; before-copies in", before)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
