#!/usr/bin/env python3
"""Draft a unit's music-bed map (work/bed-map.json) from its storyboard, script and cues.

    python draft_bed_map.py [--course PATH] u01            print the draft
    python draft_bed_map.py [--course PATH] u01 --write    print it and write work/bed-map.json
    python draft_bed_map.py [--course PATH] u01 --check    exit 1 (one line) when the map is missing or still the
                                                           template; scaffold.sh runs this before any group

The draft is a first pass, not a decision: the director reads it (each change's cue, time and why, against the
storyboard) before sound.py uses it, and edits it by hand where the film asks for more (drive, an out span). Rules:
- the bed starts `out` and enters `normal` on the title card's beat: the first beat row in the first three scenes
  whose element column says "title card", else the first row anywhere that mentions one;
- a scene whose SCRIPT.md block has a GUESS: line goes `sparse` on the beat whose row says "guess card" (else on
  the scene's last cue) and back to `normal` on the next scene's first cue;
- `resolve` on the last cue that is at least 7 s before the end of the film and more than 4 s after the previous
  change (none when no cue qualifies: the draft says so);
- a beat with no cue of its own (a pad, or a row the timeline has not resolved) maps to its scene's last cue.
Every cue id written comes from work/cues.json. Reads STORYBOARD.md, SCRIPT.md, work/cues.json and
work/timeline.json (run timeline.py first). --write replaces only a missing map or the untouched template that
new_unit.py copies; a map with changes of its own is refused (move it away to draft again).
Standard library only, so the shell tools may call it with any python3.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

TEMPLATE = coursekit.KIT / "templates" / "unit" / "bed-map.json"
MAP = "work/bed-map.json"
TITLE_SCENES = 3            # the title card is looked for in the film's first three scenes
RESOLVE_BEFORE_END = 7.0    # s: the resolve cue leaves at least this much film
RESOLVE_AFTER_CHANGE = 4.0  # s: and comes more than this long after the previous change
NOTE = ("Music-bed states, drafted by draft_bed_map.py: a first pass the director reads before sound.py. Times come "
        "from work/cues.json at build time, never typed here. States: out, sparse, normal, drive, resolve. sound.py "
        "treats resolve as final (every later change is ignored).")

SCENE_RE = re.compile(r"^## Scene (S\w+)\s+[—–-]+")     # as timeline.py reads STORYBOARD.md
SCRIPT_SCENE_RE = re.compile(r"^## (S\w+)\s*\|")         # as timeline.py reads SCRIPT.md


class DraftError(Exception):
    pass


# ---------------------------------------------------------------- reading the unit

def read_unit(course, unit):
    """-> (storyboard text, script text, cues list, film length in s). Raises DraftError naming every missing file."""
    u = Path(course) / unit
    if not u.is_dir():
        raise DraftError(f"{u}: no such unit folder")
    need = {"STORYBOARD.md": "write the storyboard first", "SCRIPT.md": "the unit has no script",
            "work/cues.json": f"run timeline.py {unit} first", "work/timeline.json": f"run timeline.py {unit} first"}
    missing = [f"{unit}/{rel} not found: {why}" for rel, why in need.items() if not (u / rel).is_file()]
    if missing:
        raise DraftError("\n".join(missing))
    cues = json.loads((u / "work/cues.json").read_text(encoding="utf-8"))
    total = json.loads((u / "work/timeline.json").read_text(encoding="utf-8"))["total"]
    return ((u / "STORYBOARD.md").read_text(encoding="utf-8"), (u / "SCRIPT.md").read_text(encoding="utf-8"),
            cues, float(total))


def storyboard_rows(text):
    """Beat rows in film order: [(scene, beat number, element cell, whole row)]."""
    rows, scene = [], None
    for line in text.splitlines():
        m = SCENE_RE.match(line)
        if m:
            scene = m.group(1)
            continue
        if line.startswith("## ") or line.startswith("# "):
            scene = None
            continue
        if scene and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and cells[0].isdigit():
                rows.append((scene, int(cells[0]), cells[2], line))
    return rows


def guess_scenes(text):
    """Scene ids whose SCRIPT.md block holds a GUESS: line, in file order."""
    out, scene = [], None
    for line in text.splitlines():
        m = SCRIPT_SCENE_RE.match(line)
        if m:
            scene = m.group(1)
        elif scene and line.startswith("GUESS:") and scene not in out:
            out.append(scene)
    return out


# ---------------------------------------------------------------- the draft

def draft(rows, guesses, cues, total):
    """-> (changes [{cue, state, why}] in film order, notes [str]). Every cue id is one of `cues`."""
    t = {c["id"]: c["t"] for c in cues}
    kind = {c["id"]: c.get("kind") for c in cues}
    order, by_scene = [], {}                        # scenes in film order, their cue ids in order
    for c in sorted(cues, key=lambda c: c["t"]):
        if c["scene"] not in by_scene:
            order.append(c["scene"])
        by_scene.setdefault(c["scene"], []).append(c["id"])
    notes, picked = [], {}                          # cue id -> (state, why); a later rule on the same cue wins

    def beat_cue(scene, n):
        cid = f"{scene}-b{n:02d}"
        if cid in t and kind[cid] != "pad":
            return cid
        return by_scene[scene][-1] if scene in by_scene else None   # a pad: the scene's last cue

    first = order[:TITLE_SCENES]
    title = next(((s, n) for s, n, el, _ in rows if s in first and "title card" in el.lower()), None) \
        or next(((s, n) for s, n, _, row in rows if "title card" in row.lower()), None)
    cid = beat_cue(*title) if title else None
    if cid:
        picked[cid] = ("normal", f"the bed enters under the title card ({title[0]} beat {title[1]})")
    else:
        notes.append("no title card found in the storyboard: the bed stays out until the next change")

    for g in guesses:
        if g not in by_scene:
            notes.append(f"{g} has a GUESS but no cues in cues.json: skipped")
            continue
        gb = next((n for s, n, _, row in rows if s == g and "guess card" in row.lower()), None)
        gid = (beat_cue(g, gb) if gb else None) or by_scene[g][-1]
        picked[gid] = ("sparse", f"the guess ({g}{f' beat {gb}' if gb else ', no guess card row: its last cue'}): "
                                 "room to think")
        i = order.index(g)
        if i + 1 < len(order):
            nxt = order[i + 1]
            picked[by_scene[nxt][0]] = ("normal", f"the answer ({nxt} begins)")

    changes = sorted(picked.items(), key=lambda kv: t[kv[0]])
    last = max((t[c] for c, _ in changes), default=0.0)
    late = [c["id"] for c in sorted(cues, key=lambda c: c["t"]) if c["t"] <= total - RESOLVE_BEFORE_END]
    if late and t[late[-1]] > last + RESOLVE_AFTER_CHANGE:
        r = late[-1]
        changes.append((r, ("resolve", f"the closing beat, {total - t[r]:.1f} s before the end")))
    else:
        notes.append(f"no resolve: no cue at least {RESOLVE_BEFORE_END:g} s before the end comes more than "
                     f"{RESOLVE_AFTER_CHANGE:g} s after the last change")
    out = [{"cue": c, "state": s, "why": w} for c, (s, w) in changes]
    stray = [c["cue"] for c in out if c["cue"] not in t]
    if stray:
        raise DraftError(f"cue ids not in cues.json: {stray}")
    return out, notes


# ---------------------------------------------------------------- the file

def map_status(path):
    """'missing', 'template' (the untouched copy new_unit.py makes), 'invalid' (not readable JSON) or 'own'."""
    path = Path(path)
    if not path.is_file():
        return "missing"
    try:
        have = json.loads(path.read_text(encoding="utf-8"))
        tpl = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "invalid"
    if not isinstance(have, dict):
        return "invalid"
    same = all(have.get(k) == tpl.get(k) for k in ("start", "changes"))
    return "template" if same else "own"


def render(changes):
    """The map as JSON text, one change per line (the template's layout)."""
    body = ",\n".join(f"  {json.dumps(c, ensure_ascii=False)}" for c in changes)
    body = f"[\n{body}\n ]" if changes else "[]"
    return f'{{\n "note": {json.dumps(NOTE, ensure_ascii=False)},\n "start": "out",\n "changes": {body}\n}}\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("unit", help="unit folder name, e.g. u01")
    ap.add_argument("--course", help="course folder (default: COURSE_ROOT, or the nearest parent with course.json)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help=f"write {MAP} (only over a missing map or the template)")
    mode.add_argument("--check", action="store_true", help=f"exit 1 when {MAP} is missing or still the template")
    args = ap.parse_args(argv)
    course = coursekit.find_course(args.course)
    path = course / args.unit / MAP
    status = map_status(path)

    if args.check:
        if status == "own":
            return 0
        why = {"missing": "is missing", "template": "is still the template from new_unit.py",
               "invalid": "is not readable JSON"}[status]
        print(f"STOP: {args.unit}/{MAP} {why}: draft it with draft_bed_map.py {args.unit} --write and read it "
              f"before building the groups")
        return 1

    try:
        sb, script, cues, total = read_unit(course, args.unit)
        changes, notes = draft(storyboard_rows(sb), guess_scenes(script), cues, total)
    except DraftError as exc:
        print(f"draft_bed_map.py: {exc}", file=sys.stderr)
        return 1
    t = {c["id"]: c["t"] for c in cues}
    print(f"{args.unit}: bed map draft, film {total:.1f} s, starts out")
    for c in changes:
        print(f"  {c['cue']:<12} {t[c['cue']]:7.2f} s  {c['state']:<8} {c['why']}")
    for n in notes:
        print(f"  note: {n}")
    if not args.write:
        return 0
    if status in ("own", "invalid"):
        what = "has changes of its own" if status == "own" else "is not readable JSON"
        print(f"draft_bed_map.py: {path} {what}: not overwritten (move it away to draft again)", file=sys.stderr)
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(changes), encoding="utf-8")
    print(f"  wrote {args.unit}/{MAP}{' (over the template)' if status == 'template' else ''}: the director reads it "
          f"before sound.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
