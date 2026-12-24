"""Compare each group's copy of a part another group owns with the owner's file. Read-only.

Usage: python shared_copies.py [--course PATH] <unit> [<unit> ...]     exit 1 if a copy differs or a check is stale
       (a <unit> may also be the path of a unit folder, one that holds `hf/`; no course is looked for then)

When one group of a film owns a part (`<unit>/hf/A/tags.js`) and the others copy it into their `assets/` at build
time, a change by the owner after a user's last build leaves that user with the old part: its check still says ok
and the film changes look at the group boundary. Run this before a unit goes to the render queue.

For every `<unit>/hf/<G>/assets/<name>` whose name is also a file `<unit>/hf/<O>/<name>` of another group, the two
are compared byte for byte. One line per copy that differs: `<unit> <G>/assets/<name> differs from <O>/<name>`:
rebuild and check group <G>. A group whose `review/check.json` is older than one of its own sources (`*.py`,
`*.js` in the group folder) or is not ok is listed too: build and check it again.
"""
import filecmp
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

SOURCES = (".py", ".js")


def problems(hf):
    """(lines, copies compared) for one unit's hf folder."""
    groups = sorted(p for p in hf.iterdir() if p.is_dir() and (p / "build.py").is_file())
    out, n = [], 0
    for g in groups:
        assets = g / "assets"
        for copy in sorted(assets.iterdir()) if assets.is_dir() else ():
            if not copy.is_file():
                continue
            for owner in groups:
                src = owner / copy.name
                if owner == g or not src.is_file():
                    continue
                n += 1
                if not filecmp.cmp(src, copy, shallow=False):
                    out.append(f"{g.name}/assets/{copy.name} differs from {owner.name}/{copy.name}: "
                               f"rebuild and check group {g.name}")
        check = g / "review/check.json"
        newest = max((p.stat().st_mtime for p in g.iterdir() if p.suffix in SOURCES), default=0)
        if not check.is_file():
            out.append(f"{g.name}: no review/check.json: build and check it")
        elif check.stat().st_mtime < newest:
            out.append(f"{g.name}: check is older than a source of the group: build and check it again")
        else:
            try:
                ok = json.loads(check.read_text(encoding="utf-8")).get("ok")
            except ValueError:
                ok = None
            if ok is not True:
                out.append(f"{g.name}: check does not say ok: True")
    return out, n


def main(argv):
    course, argv = coursekit.pop_course(argv)
    if not argv:
        sys.exit(__doc__.split("\n\n")[1])
    root, bad = None, 0
    for unit in argv:
        hf = Path(unit).expanduser() / "hf"
        if hf.is_dir():
            unit = hf.parent.resolve().name
        else:
            root = root or coursekit.find_course(course)
            hf = root / unit / "hf"
            if not hf.is_dir():
                sys.exit(f"{hf} not found")
        lines, n = problems(hf)
        for line in lines:
            print(f"{unit} {line}")
        print(f"-- {unit}: {n} shared cop{'y' if n == 1 else 'ies'} compared, {len(lines)} problem(s)", file=sys.stderr)
        bad += len(lines)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
