#!/usr/bin/env python3
"""Viewer text must not carry the voice's letter-by-letter spellings.

SCRIPT.md spells an abbreviation with spaces so the voice reads its letters ("P P E", "V L M"). The captions and
the transcript are cut from that text, so without this they show the spaces, and a caption can break inside a
spelling ("Edge V L" / "M 就…"). join() writes the letters together again; mend() moves a spelling's tail back to
the cue it began in (never across a scene, and only where the scene's narration spells the two parts as one).
timeline.py applies both when it writes the files, and no longer breaks a line inside a spelling; the English
captions are written separately and are not touched.

Usage:
    python despace.py [--course PATH] <unit> [<unit> …]           rewrite each unit's work/captions.json,
                                            work/captions.srt and TRANSCRIPT.txt in place: text only, cue count and
                                            times unchanged, each file keeps its modification time (a film made
                                            before timeline.py joined spellings; the narration is read from
                                            work/timeline.json when it exists)
    python despace.py [--course PATH] --check <unit> [<unit> …]   exit 1 when any of the three files still holds a
                                            spaced spelling, 0 when clean

The film file's embedded caption track changes only when the film is composed again (deliver.py compose); a track
already published elsewhere is replaced there.
"""
import json
import os
import re
import sys
from pathlib import Path

SPELLED = re.compile(r"(?<![A-Za-z0-9])[A-Z](?: [A-Z])+(?![A-Za-z0-9])")   # "P P E": two or more single capitals
WRITTEN = {"POC": "PoC", "POE": "PoE"}          # joined spellings whose usual written form is not all capitals
TAIL = re.compile(r"(?:^|[^A-Za-z0-9])([A-Z](?: [A-Z])*)$")    # a cue that ends inside a spelling
HEAD = re.compile(r"^([A-Z](?: [A-Z])*)(?![A-Za-z0-9])\s*")    # … and the next cue that starts with its tail


def join(text: str) -> str:
    """Every spaced spelling in text written together ("V L M" -> "VLM")."""
    def one(m):
        w = m.group(0).replace(" ", "")
        return WRITTEN.get(w, w)
    return SPELLED.sub(one, text)


def mend(texts: list, scenes: list = None, spoken: dict = None) -> list:
    """Cue texts with spellings joined; a spelling cut across two cues of one scene goes whole to the first.
    spoken ({scene: narration}, optional): a cut is mended only where the narration spells the two parts as one
    ("P O C" / "A 和 B" stay apart unless the scene says "P O C A")."""
    out = list(texts)
    for i in range(len(out) - 1):
        if scenes and scenes[i] != scenes[i + 1]:
            continue
        m, t = HEAD.match(out[i + 1]), TAIL.search(out[i])
        if not (m and t and out[i + 1][m.end():]):
            continue
        if spoken and scenes and f"{t.group(1)} {m.group(1)}" not in spoken.get(scenes[i], ""):
            continue
        out[i] = out[i] + " " + m.group(1)
        out[i + 1] = out[i + 1][m.end():]
    return [join(t) for t in out]


def keep_mtime(path: Path, text: str):
    st = path.stat()
    path.write_text(text, encoding="utf-8")
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))


def files(udir: Path):
    return udir / "work/captions.json", udir / "work/captions.srt", udir / "TRANSCRIPT.txt"


def check_unit(udir: Path) -> int:
    """The number of spaced spellings left in the unit's viewer text (printed per file)."""
    left = 0
    for p in files(udir):
        if p.exists():
            n = len(SPELLED.findall(p.read_text(encoding="utf-8")))
            if n:
                print(f"{udir.name}: {p.name} has {n} spaced spelling(s)")
                left += n
    return left


def fix_unit(udir: Path) -> int:
    """Rewrite the unit's captions and transcript; -> the number of cues changed."""
    cj, cs, tr = files(udir)
    if not cj.exists() or not cs.exists():
        sys.exit(f"{udir.name}: no work/captions.json or captions.srt: run timeline.py")
    caps = json.loads(cj.read_text(encoding="utf-8"))
    body = [b for b in cs.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    if len(body) != len(caps):
        sys.exit(f"{udir.name}: captions.srt has {len(body)} cues, captions.json {len(caps)}: run timeline.py")
    tl = udir / "work/timeline.json"
    spoken = ({s["id"]: s["clean_text"] for s in json.loads(tl.read_text(encoding="utf-8"))["scenes"]}
              if tl.exists() else None)
    new = mend([c["text"] for c in caps], [c["scene"] for c in caps], spoken)
    changed = sum(a["text"] != b for a, b in zip(caps, new))
    for c, t in zip(caps, new):
        c["text"] = t
    keep_mtime(cj, json.dumps(caps, ensure_ascii=False, indent=1) + "\n")
    out = ["\n".join(b.strip("\n").split("\n")[:2] + [t]) + "\n" for b, t in zip(body, new)]
    keep_mtime(cs, "\n".join(out))
    if tr.exists():
        keep_mtime(tr, join(tr.read_text(encoding="utf-8")))
    print(f"{udir.name}: {changed} cue(s) rewritten")
    return changed


def main(argv):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import coursekit
    course, args = coursekit.pop_course(argv[1:])
    check = "--check" in args
    units = [a for a in args if not a.startswith("--")]
    if not units:
        print(__doc__, file=sys.stderr)
        return 2
    root = coursekit.find_course(course)
    for u in units:
        if not (root / u).is_dir():
            sys.exit(f"{u}: no such unit under {root}")
    if check:
        return 1 if sum(check_unit(root / u) for u in units) else 0
    for u in units:
        fix_unit(root / u)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
