#!/usr/bin/env python3
"""Add one film (a unit) to a course from the kit's templates.

    python new_unit.py [--course PATH] u01 [--title "第一集的標題"]

Writes <course>/u01/SCRIPT.md, STORYBOARD.md, FACTS.md, captions.en.txt and work/bed-map.json (templates/unit/),
with the unit name and title filled in. The two sample scenes pass lint_script.py as they stand; replace them.
Refuses a unit folder that already holds a SCRIPT.md. A unit name is letters, digits and hyphens (it names files:
<unit>-S01.mp3, <unit>-final.mp4).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

TEMPLATES = coursekit.KIT / "templates" / "unit"
PLACES = {"bed-map.json": "work/bed-map.json"}   # template name → place in the unit (default: the unit folder)


def new_unit(course, unit, title):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", unit):
        raise SystemExit(f"{unit!r}: a unit name is letters, digits and hyphens")
    u = Path(course) / unit
    if (u / "SCRIPT.md").exists():
        raise SystemExit(f"{u} already holds a SCRIPT.md")
    (u / "work").mkdir(parents=True, exist_ok=True)
    made = []
    for src in sorted(TEMPLATES.iterdir()):
        if not src.is_file():
            continue
        dst = u / PLACES.get(src.name, src.name)
        if dst.exists():
            print(f"kept (already there): {dst.relative_to(u)}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        text = src.read_text(encoding="utf-8").replace("__UNIT__", unit).replace("__TITLE__", title)
        dst.write_text(text, encoding="utf-8")
        made.append(str(dst.relative_to(u)))
    print(f"unit {unit} in {course}: {', '.join(made)}")
    return u


def main(argv):
    course, args = coursekit.pop_course(argv)
    title = "看懂天氣圖"
    if "--title" in args:
        i = args.index("--title")
        title = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    new_unit(coursekit.find_course(course), args[0], title)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
