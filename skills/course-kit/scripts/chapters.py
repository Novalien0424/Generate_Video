#!/usr/bin/env python3
"""The chapter line's chapters.json for one film, from its storyboard and its recorded cues.

    python chapters.py [--course PATH] <unit>            # tests, then writes <unit>/work/chapters.json
    python chapters.py [--course PATH] <unit> --check    # only tests and prints (--print is the same); writes nothing

The storyboard's front matter carries one line, for example
    chapters: … : 開場 film 0:00 · 看懂圖例 S04 b1 · 等壓線 S08 b4 · 回到今天 S12 b1
Each chapter starts on the frame of that beat's cue in work/cues.json (the film's clock), the first at 0.
deliver.py compose burns the line when work/chapters.json exists (chapter_timeline.py burn), and marks the
final file with the same chapters. The line is thin (4 px) and the names show for four seconds as a
chapter begins; nothing a viewer must read sits in its band (keep film text above y 900).
The style (colours, font size) and the font come from course.json "chapters".

Tests, before anything is written: every chapter lasts at least 10 s, and every name (with its number) fits its
share of the line at the smallest font size (the film's length from work/timeline.json, the picture size from
course.json delivery.size), measured with chapter_timeline.py's own STYLE and segments(), found where deliver.py
finds it. A short chapter takes a short name. Without that tool, Pillow or the font the fit is not checked (one
note). --check tests the storyboard's line and an existing work/chapters.json (what compose would burn); exit 1
when a test fails, with the reason on the last line.
"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402


def chapter_line(root, unit):
    sb = root / unit / "STORYBOARD.md"
    if not sb.is_file():
        return None
    return next((l for l in sb.read_text(encoding="utf-8").splitlines() if l.startswith("chapters:")), None)


def too_short(ch):
    return any(b["start"] - a["start"] < 10 for a, b in zip(ch, ch[1:]))


def chapters(root, unit):
    U = root / unit
    line = chapter_line(root, unit)
    if line is None:
        sys.exit(f"{unit}: STORYBOARD.md has no 'chapters:' line")
    body = line.rsplit("): ", 1)[-1] if "): " in line else line.split(":", 1)[1]
    cues = {c["id"]: c for c in json.loads((U / "work/cues.json").read_text(encoding="utf-8"))}
    fps = json.loads((U / "work/timeline.json").read_text(encoding="utf-8"))["fps"]
    out = []
    for part in [p.strip() for p in body.split("·") if p.strip()]:
        m = re.fullmatch(r"(.+?)\s+(?:film 0:00|(S\d+)\s+b(\d+))", part)
        if not m:
            sys.exit(f"{unit}: cannot read the chapter {part!r}")
        if m.group(2) is None:
            start = 0.0
        else:
            cid = f"{m.group(2)}-b{int(m.group(3)):02d}"
            if cid not in cues:
                sys.exit(f"{unit}: chapter {m.group(1)!r} names {cid}, which work/cues.json does not have")
            start = round(cues[cid]["frame"] / fps, 4)
        out.append({"title": m.group(1).strip(), "start": start})
    if not out or out[0]["start"] != 0:
        sys.exit(f"{unit}: the first chapter must start at 0")
    if too_short(out):
        sys.exit(f"{unit}: a chapter is shorter than 10 s: {out}")
    return out


def style(cfg):
    st = dict(cfg["chapters"]["style"])
    st["font"] = str(coursekit.font_path(cfg, cfg["chapters"]["font"]))
    return st


def bar_tool(path=None):
    """chapter_timeline.py as a module, from where deliver.py finds it (or `path`): (module, None) or (None, why)."""
    p = Path(path) if path else coursekit.skill_file("opus-video-pipeline", "scripts/chapter_timeline.py")
    if not p.is_file():
        return None, f"{p} not found"
    try:
        spec = importlib.util.spec_from_file_location("chapter_timeline", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as e:  # noqa: BLE001
        return None, f"{p.name} did not load ({e})"
    if not (hasattr(mod, "STYLE") and hasattr(mod, "segments")):
        return None, f"{p.name} has no STYLE or segments()"
    return mod, None


def fit(ch, st, duration, size="1920x1080", tool=None):
    """(problems, note): the names that will not fit their share of the line at the smallest size the bar tries.
    Measured as chapter_timeline.Bar does: the tool's STYLE under `st`, its segments(), the same font calls and the
    same 10 px (at 1080 lines) of air. note is set, and nothing tested, when the tool, Pillow or the font is missing."""
    ct, why = bar_tool(tool)
    if ct is None:
        return [], f"chapter fit not checked: {why}"
    s = {**ct.STYLE, **st}
    if s["labels"] == "none":
        return [], None
    try:
        from PIL import ImageFont
    except ImportError:
        return [], "chapter fit not checked: Pillow is not installed"
    width, height = (int(v) for v in str(size).lower().split("x"))
    k = height / 1080
    first, low = s["font_size"] * k, s["min_font_size"] * k
    px = int(round(first - max(0, math.floor(first - low + 1e-9))))     # the last size Bar tries before it gives up
    font_file = Path(s["font"]).expanduser()
    try:
        font = ImageFont.truetype(str(font_file), px)
    except OSError:
        return [], f"chapter fit not checked: font {font_file} not found"
    sp = font.getlength("  ") if s["number"] else 0
    out = []
    for i, (c, (x0, x1)) in enumerate(zip(ch, ct.segments(ch, duration, width, s["margin"] * k, s["gap"] * k))):
        need = (font.getlength(str(i + 1)) + sp if s["number"] else 0) + font.getlength(c["title"])
        room = x1 - x0 - 10 * k
        if need > room:
            out.append(f"chapter \"{c['title']}\" needs {math.ceil(need)} px at {px} px, its share of the line has "
                       f"{max(0, math.floor(room))} px: shorten the name")
    return out, None


def film_length(root, unit):
    t = json.loads((root / unit / "work/timeline.json").read_text(encoding="utf-8"))
    return t["total_f"] / t["fps"]


def test(root, cfg, unit, ch, st):
    """Problem lines for one chapter list (empty when it passes), printing a note when the fit was not checked."""
    if not ch or ch[0]["start"] != 0:
        return [f"{unit}: the first chapter must start at 0"]
    if too_short(ch):
        return [f"{unit}: a chapter is shorter than 10 s: {ch}"]
    problems, note = fit(ch, st, film_length(root, unit), cfg["delivery"]["size"])
    if note:
        print(f"note: {note}")
    return [f"{unit}: {p}" for p in problems]


def show(ch):
    for c in ch:
        s = int(c["start"])
        print(f"{s // 60}:{s % 60:02d}  {c['title']}  ({c['start']} s)")


def main(argv):
    course, args = coursekit.pop_course(argv)
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    sys.stdout.reconfigure(line_buffering=True)       # the reason stays the last line under 2>&1
    root = coursekit.find_course(course)
    cfg = coursekit.load(root)
    unit = args[0]
    check_only = "--check" in args or "--print" in args
    lists = []
    if chapter_line(root, unit) is not None or not check_only:
        lists.append(("storyboard", chapters(root, unit), style(cfg)))
    made = root / unit / "work/chapters.json"
    if check_only and made.is_file():
        d = json.loads(made.read_text(encoding="utf-8"))
        cur = ("work/chapters.json", d["chapters"], d.get("style", {}))
        if lists and (cur[1], cur[2]) != (lists[0][1], lists[0][2]):
            print(f"note: work/chapters.json is not what the storyboard gives now; run chapters.py {unit} to make it again")
            lists.append(cur)
        elif not lists:
            lists.append(cur)
    elif check_only and lists:
        print(f"note: no work/chapters.json yet, so the film gets no chapter line; run chapters.py {unit} to make it")
    if not lists:
        print(f"{unit}: no 'chapters:' line and no work/chapters.json: nothing to check")
        return 0
    problems = []
    for name, ch, st in lists:
        print(f"{name}:")
        show(ch)
        problems += test(root, cfg, unit, ch, st)
    if problems:
        print("; ".join(problems) + ("" if check_only else " (nothing written)"))
        return 1
    if check_only:
        print("chapters: ok")
        return 0
    p = made
    p.write_text(json.dumps({"chapters": lists[0][1], "style": lists[0][2]}, ensure_ascii=False, indent=1) + "\n",
                 encoding="utf-8")
    print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
