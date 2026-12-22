"""List the on-screen strings of a unit's STORYBOARD.md that neither its SCRIPT.md nor the kit gives. Read-only.

Usage: python storyboard_strings.py [--course PATH] <unit> [<unit> ...]     exit 1 if any string is printed

A storyboard may put on screen only what the script's VISUAL gives. Every `code` string of the storyboard, from its
first `## ` section on (the front matter and the title paragraph are skipped), is looked up, with all white space
removed, in:
  - the unit's SCRIPT.md (whole, or piece by piece when it is split by the plate line break, the full-width
    bar U+FF5C, or by a literal \\n);
  - the kit's own documents, references/library.md and references/builder-brief.md (component names, options,
    and the words the library itself draws).
A string written like code (ASCII only, holding a letter, and holding one of . / _ ( { or a lowerCamel join: a
path, a call, an option, a cue id) is skipped. `\\|` inside a table cell is read as |.

Prints one line per string left, `<scene><TAB><string>` (`-` for a section before the first scene), and a count on
stderr. Each one is either removed from the storyboard, or kept as a line-broken or shortened form of a script
string and listed in the writer's notes with the script string it comes from (references/storyboard-writer.md).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

KIT_DOCS = ("references/library.md", "references/builder-brief.md")
SCENE = re.compile(r"^##\s+(?:Scene\s+)?(S\d+[A-Za-z]*)\b")
CODE_LIKE = re.compile(r"[A-Za-z0-9_./:{}\[\]\"', =()+<>#-]+")


def norm(s):
    return re.sub(r"\s+", "", s)


def code_like(s):
    """A path, call, option or id rather than on-screen text."""
    return (CODE_LIKE.fullmatch(s) is not None and re.search(r"[A-Za-z]", s) is not None
            and re.search(r"[./_({]|[a-z][A-Z]", s) is not None)


def missing(storyboard, script, kit):
    """[(scene, string)] of the storyboard's `code` strings found in neither the script nor the kit, first
    occurrence per scene, in file order."""
    script, kit = norm(script), norm(kit)

    def given(piece):
        n = norm(piece)
        return not n or n in script or n in kit

    start = re.search(r"^## ", storyboard, re.M)
    body = storyboard[start.start():] if start else ""
    out, seen, scene = [], set(), "-"
    for line in body.splitlines():
        m = SCENE.match(line)
        if m:
            scene = m.group(1)
        for s in re.findall(r"`([^`]+)`", line.replace("\\|", "|")):
            if given(s) or code_like(s):
                continue
            parts = [p for p in re.split(r"\uff5c|\\n", s) if norm(p)]
            if len(parts) > 1 and all(given(p) for p in parts):
                continue
            if (scene, s) not in seen:
                seen.add((scene, s))
                out.append((scene, s))
    return out


def check(root, unit, out=print):
    """Print the strings left for one unit; return how many."""
    u = root / unit
    for f in ("STORYBOARD.md", "SCRIPT.md"):
        if not (u / f).is_file():
            sys.exit(f"{u / f} not found")
    kit = "".join((coursekit.KIT / d).read_text(encoding="utf-8") for d in KIT_DOCS)
    left = missing((u / "STORYBOARD.md").read_text(encoding="utf-8"), (u / "SCRIPT.md").read_text(encoding="utf-8"),
                   kit)
    for scene, s in left:
        out(f"{scene}\t{s}")
    print(f"-- {unit}: {len(left)} on-screen string(s) given by neither SCRIPT.md nor the kit", file=sys.stderr)
    return len(left)


def main(argv):
    course, units = coursekit.pop_course(argv)
    if not units or units[0].startswith("-"):
        sys.exit(__doc__)
    root = coursekit.find_course(course)
    bad = sum(check(root, u) for u in units)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
