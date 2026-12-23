#!/usr/bin/env python3
"""One file with the narration of every film of a season, and a batch spec that sends one brief about each film.

    python narration_digest.py [--course PATH] --out DIR u01 u02 u03
        → DIR/NARRATIONS.md: per film its title and every scene's narration, in the order given (no picture text)
    python narration_digest.py [--course PATH] --out DIR --order order.json --brief FILE --label NAME
            [--rev rev-YYYY-MM-DD] [--only u01,u03] [--shared FILE …] [--notes notes.json]
        → also DIR/<NAME>-spec.json for the delegate skill (`delegate.py batch submit`)

--order   a JSON list of unit names, instead of naming them; the season's order, with new films in their place
--brief   the prompt every task gets, after a line naming its film (templates/briefs/season-revise.md, season-recheck.md)
--rev     attach work/<rev>/before/SCRIPT.md and work/<rev>/CHANGES.md of each film as well (the check after a revision)
--only    make tasks for these units only (default: every unit); the digest always holds the whole order
--shared  files every task reads (rules, rulings, new scripts), after course.json fact_check.sheets; NARRATIONS.md is last
--notes   JSON {unit: "the director's question about this film"}, added to that film's prompt

Model, effort and output length: course.json fact_check. Nothing is sent and nothing is written when a file is missing,
a scene has no narration, or course.json (fact_check.local_only) keeps a file from the API. Standard library only.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

DIGEST = "NARRATIONS.md"
SCENE_RE = re.compile(r"^## (S\d+\w*) \|(.*)$", re.M)


class DigestError(Exception):
    pass


def scenes(unit, text):
    """(film title, [(scene id, scene title, narration on one line)]) of a SCRIPT.md's text."""
    parts = SCENE_RE.split(text)        # [head, id, title, body, id, title, body, …]
    if len(parts) < 4:
        raise DigestError(f"{unit}/SCRIPT.md has no scene (`## S01 | title`)")
    title = next((ln[2:].strip() for ln in parts[0].splitlines() if ln.startswith("# ")), unit)
    out = []
    for sid, name, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        m = re.search(r"^NARRATION:[ \t]*\n?(.*?)(?=^VISUAL:|\Z)", body, re.S | re.M)
        words = " ".join(m.group(1).split()) if m else ""
        if not words:
            raise DigestError(f"{unit} {sid}: no narration")
        out.append((sid, name.strip(), words))
    return title, out


def film(unit, text):
    """One film's part of the digest."""
    title, found = scenes(unit, text)
    return "\n\n".join([f"# {unit} | {title}"] + [f"## {unit} {sid} | {name}\n{words}" for sid, name, words in found])


def digest(course, units):
    head = "# The narration of every film of the season, in order (picture text left out)"
    texts = {u: (Path(course) / u / "SCRIPT.md").read_text(encoding="utf-8") for u in units}
    return "\n\n\n".join([head] + [film(u, t) for u, t in texts.items()]) + "\n"


def spec(cfg, course, out, tasks_for, brief, label, shared, rev=None, notes=None):
    """-> (the delegate batch spec, every file it attaches). Paths are written relative to `out`, the spec's folder."""
    files = {}
    for u in tasks_for:
        d = course / u
        files[u] = [d / "SCRIPT.md", d / "FACTS.md"]
        if rev:
            files[u] += [d / "work" / rev / "before" / "SCRIPT.md", d / "work" / rev / "CHANGES.md"]

    def local(p):
        return Path(os.path.relpath(p, out)).as_posix()

    tasks = {}
    for u in tasks_for:
        note = f"\n\nThe director's note on this film: {notes[u]}" if notes and u in notes else ""
        tasks[u] = {"prompt": f"The film of this task is unit `{u}`. Its {len(files[u])} files are the last ones attached."
                              f"{note}\n\n{brief}",
                    "files": [local(p) for p in files[u]]}
    fc = cfg["fact_check"]
    s = {"model": fc["model"], "effort": fc["effort"], "max_tokens": fc["max_tokens"], "label": label,
         "shared_files": [local(p) for p in shared] + [DIGEST], "tasks": tasks}
    return s, [*shared, *(p for ps in files.values() for p in ps)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("units", nargs="*")
    ap.add_argument("--course")
    ap.add_argument("--out", required=True)
    ap.add_argument("--order")
    ap.add_argument("--brief")
    ap.add_argument("--label", default="season")
    ap.add_argument("--rev")
    ap.add_argument("--only", default="")
    ap.add_argument("--shared", nargs="+", default=[])
    ap.add_argument("--notes")
    args = ap.parse_args(argv)
    if bool(args.units) == bool(args.order):
        ap.error("name the units, or give --order, not both")
    if not args.brief and (args.rev or args.only or args.shared or args.notes):
        ap.error("--rev, --only, --shared and --notes belong to a batch spec: give --brief")
    course = coursekit.find_course(args.course)
    cfg = coursekit.load(course)
    out = Path(args.out).expanduser().resolve()
    try:
        units = args.units or json.loads(Path(args.order).read_text(encoding="utf-8"))
        twice = sorted({u for u in units if units.count(u) > 1})
        only = [u for u in args.only.split(",") if u] or units
        notes = json.loads(Path(args.notes).read_text(encoding="utf-8")) if args.notes else {}
        stray = [u for u in [*only, *notes] if u not in units]
        if twice or stray:
            raise DigestError(f"named twice: {twice}" if twice else f"not in the order: {stray}")
        missing = [u for u in units if not (course / u / "SCRIPT.md").is_file()]
        if missing:
            raise DigestError(f"no SCRIPT.md in: {missing}")
        text, batch = digest(course, units), None
        if args.brief:
            shared = [course / s for s in cfg["fact_check"]["sheets"]] + [Path(s).expanduser().resolve() for s in args.shared]
            brief = Path(args.brief).expanduser()
            batch, sent = spec(cfg, course, out, only, brief.read_text(encoding="utf-8"), args.label, shared, args.rev, notes)
            # the digest carries the words of every film, so each script counts as sent
            problems = coursekit.attach_problems(course, cfg, dict.fromkeys(
                [brief, *(course / u / "SCRIPT.md" for u in units), *sent]))
            if problems:
                raise DigestError("\n".join(problems))
    except (DigestError, OSError, ValueError) as e:
        print(f"narration_digest.py: nothing written\n{e}", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    (out / DIGEST).write_text(text, encoding="utf-8")
    print(f"{out / DIGEST}: {len(units)} films, {len(text)} characters")
    if batch:
        path = out / f"{args.label}-spec.json"
        path.write_text(json.dumps(batch, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{path}: {len(batch['tasks'])} tasks on {batch['model']}, {len(batch['shared_files'])} shared files; nothing sent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
