#!/usr/bin/env python3
"""The chapter line's chapters.json for one film, from its storyboard and its recorded cues.

    python chapters.py [--course PATH] <unit>            # writes <unit>/work/chapters.json
    python chapters.py [--course PATH] <unit> --print    # only prints the list

The storyboard's front matter carries one line, for example
    chapters: … : 開場 film 0:00 · 看懂圖例 S04 b1 · 等壓線 S08 b4 · 回到今天 S12 b1
Each chapter starts on the frame of that beat's cue in work/cues.json (the film's clock), the first at 0.
deliver.py compose burns the line when work/chapters.json exists (chapter_timeline.py burn), and marks the
final file with the same chapters. The line is thin (4 px) and the names show for four seconds as a
chapter begins; nothing a viewer must read sits in its band (keep film text above y 900).
The style (colours, font size) and the font come from course.json "chapters".
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402


def chapters(root, unit):
    U = root / unit
    line = next((l for l in (U / "STORYBOARD.md").read_text(encoding="utf-8").splitlines() if l.startswith("chapters:")), None)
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
    if any(b["start"] - a["start"] < 10 for a, b in zip(out, out[1:])):
        sys.exit(f"{unit}: a chapter is shorter than 10 s: {out}")
    return out


def style(cfg):
    st = dict(cfg["chapters"]["style"])
    st["font"] = str(coursekit.font_path(cfg, cfg["chapters"]["font"]))
    return st


def main(argv):
    course, args = coursekit.pop_course(argv)
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    root = coursekit.find_course(course)
    unit = args[0]
    ch = chapters(root, unit)
    for c in ch:
        s = int(c["start"])
        print(f"{s // 60}:{s % 60:02d}  {c['title']}  ({c['start']} s)")
    if "--print" not in args:
        p = root / unit / "work/chapters.json"
        p.write_text(json.dumps({"chapters": ch, "style": style(coursekit.load(root))}, ensure_ascii=False, indent=1) + "\n",
                     encoding="utf-8")
        print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
