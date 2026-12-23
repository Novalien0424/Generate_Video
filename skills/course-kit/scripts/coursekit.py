"""Shared helpers of the course kit: find the course, read course.json, find the repository's own scripts.

Standard library only (the shell tools call it with any python3).

    python3 coursekit.py root [--course PATH]           print the course folder
    python3 coursekit.py get voice.model_id [--course PATH]   print one setting (JSON for lists and objects)
    python3 coursekit.py skill elevenlabs-v4 scripts/el.py   print the path of another skill's file
    python3 coursekit.py voice-route         paid, free or no-key: how voice.sh will record this course (below)
    python3 coursekit.py set-voice free|elevenlabs [ENGINE:VOICE]   write that choice into course.json
    python3 coursekit.py open-checks UNIT    the unit's fact checks that were set up but not done (one path a line)
    python3 coursekit.py fact-files <unit> [extra …] [--course PATH]
                                                        the files a fact check attaches, one per line; refuses a
                                                        file that course.json marks as local-only

The course is found in one way only: `--course PATH`, else the environment variable COURSE_ROOT, else the
nearest parent of the current folder that holds a course.json.

Voice route: a course that names ElevenLabs (voice.voice_id, or voice.provider "elevenlabs") is recorded with it, and
is no-key when the key is missing: a series never changes its voice by itself. voice.provider "free" is the free route
(opus-video-pipeline free_voice.py). A course that names nothing is free only when there is no key.
"""
import copy
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]          # skills/course-kit (or an installed copy of it)
MARKER = "course.json"

# Everything a course may set. course.json overrides any key; nested objects are merged key by key.
DEFAULTS = {
    "title": "",
    "language": "zh-Hant-TW",
    "voice": {
        "provider": "",                 # "elevenlabs" or "free"; empty: ElevenLabs when a voice_id or a key is there
        "free_voice": "",               # the free narrator, ENGINE:VOICE (voice.sh writes the one it first used)
        "voice_id": "",                 # the course's narrator (ElevenLabs voice id); voice_batch.py refuses an empty one
        "model_id": "eleven_v4",
        "language_code": "zh",
        "output_format": "mp3_44100_128",
        "stability": 0.5,
        "similarity_boost": 0.75,
    },
    "open_mark": "待實測",              # a script that still holds this string is not recorded (voice.sh)
    "lint": {
        "hanzi_range": {},              # {"glob on the unit name": [low, high]}: first match in file order; a WARN outside
    },
    "captions": {
        "vocab": [],                    # words jieba must keep whole when a long caption line is split
        "tracks": [{"lang": "zho", "title": "中文"}, {"lang": "eng", "title": "English"}],
    },
    "media": {
        "footage_dir": "media/footage",  # recordings the films may show (already blurred where needed)
        "photos_dir": "media/photos",    # still pictures for S.print, S.contactSheet, S.tabletPhoto
        "detections": "",                # a detector run's JSON for hfkit.detections (course-relative), optional
        "top_crop": 0,                   # px always cropped from the top of a recording (56 for browser recordings
                                         # whose automation labels sit there)
        "pixelate": {},                  # {"recording file name": [[x, y, w, h], …]} extra pixelation, source px
        "pix_block": 16,
    },
    "fonts": {
        "dirs": ["~/Library/Fonts", "/Library/Fonts"],
        "bold": "NotoSansCJKtc-Bold.otf",
        "black": "NotoSansCJKtc-Black.otf",
        "medium": "NotoSansCJKtc-Medium.otf",
        "mono": "JetBrainsMono-Bold.ttf",
    },
    "python": "",                       # interpreter whose folder holds pyftsubset (default: the one running)
    "engine": "hyperframes@0.10.21",    # the pinned HyperFrames CLI, used by hfgroup.py and deliver.py
    "chapters": {
        "style": {"bg": "#12322F", "track": "#3F6F68", "fill": "#FFB000", "text": "#FFF6E0", "text_dim": "#9DBBB4",
                  "font_size": 28, "min_font_size": 22},
        "font": "bold",                 # a fonts key or a path
    },
    "delivery": {"size": "1920x1080", "fps": 30, "music_db": -5, "sfx_db": 2},
    "fact_check": {
        "model": "fable",
        "effort": "high",
        "max_tokens": 100000,
        "brief": "",                    # course-relative prompt file; default: the kit's templates/briefs/fact-check.md
        "sheets": [],                   # course-relative files every check attaches (the course's fact sheets)
        "local_only": [],               # course-relative globs never sent to an API
        "out_dir": "work/checks",
    },
}


def merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def find_course(explicit=None, start=None):
    """The course folder: `explicit`, else $COURSE_ROOT, else the nearest parent of `start` (default: the current
    folder) holding course.json. Exits with a message when none is found."""
    for given in (explicit, os.environ.get("COURSE_ROOT")):
        if given:
            p = Path(given).expanduser().resolve()
            if not (p / MARKER).is_file():
                sys.exit(f"{p} has no {MARKER}: not a course folder")
            return p
    here = Path(start or Path.cwd()).resolve()
    for p in (here, *here.parents):
        if (p / MARKER).is_file():
            return p
    sys.exit(f"no course found: pass --course PATH, set COURSE_ROOT, or run inside a folder that holds {MARKER}")


def load(course):
    """course.json merged over DEFAULTS."""
    raw = json.loads((Path(course) / MARKER).read_text(encoding="utf-8"))
    return merge(DEFAULTS, raw)


def pop_course(argv):
    """(--course value or None, argv without it)."""
    out, course, i = [], None, 0
    while i < len(argv):
        a = argv[i]
        if a == "--course" and i + 1 < len(argv):
            course, i = argv[i + 1], i + 2
            continue
        if a.startswith("--course="):
            course = a.split("=", 1)[1]
        else:
            out.append(a)
        i += 1
    return course, out


def skill_file(skill, rel):
    """A file of another skill: beside this kit (skills/<skill>/<rel>), else in ~/.claude/skills/<skill>/<rel>."""
    for base in (KIT.parent / skill, Path.home() / ".claude/skills" / skill):
        p = base / rel
        if p.exists():
            return p
    return KIT.parent / skill / rel   # the caller reports it missing


def has_elevenlabs_key():
    """Whether el.py would find a key (environment, .env, Keychain); the key itself is never read here."""
    el = skill_file("elevenlabs-v4", "scripts/el.py")
    if not el.is_file():
        return False
    r = subprocess.run([sys.executable, str(el), "has-key"], capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.exit(f"the ElevenLabs key cannot be read: {r.stderr.strip()[-300:]}")
    return r.returncode == 0


def voice_route(cfg):
    """"paid", "free" or "no-key" (the course names ElevenLabs and there is no key)."""
    v = cfg["voice"]
    if v["provider"] not in ("", "free", "elevenlabs"):
        sys.exit(f"course.json voice.provider is {v['provider']!r}: use \"free\" or \"elevenlabs\"")
    if v["provider"] == "free":
        return "free"
    if has_elevenlabs_key():
        return "paid"
    return "no-key" if v["provider"] or v["voice_id"] else "free"


def set_voice(course, **values):
    """Write string settings into course.json "voice", leaving the rest of the file as it is written."""
    path = Path(course) / MARKER
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        line = f'"{key}": {json.dumps(value, ensure_ascii=False)}'
        block = re.search(r'"voice"\s*:\s*\{[^{}]*\}', text)
        if not block:   # a course.json without a voice object
            comma = "," if json.loads(text) else ""
            text = re.sub(r"\{", lambda m: '{\n "voice": {' + line + "}" + comma, text, count=1)
            continue
        old = re.sub(rf'"{key}"\s*:\s*"[^"]*"', lambda m: line, block.group(0))
        if old == block.group(0) and line not in old:
            empty = re.fullmatch(r'"voice"\s*:\s*\{\s*\}', old)
            old = re.sub(r"\{\s*", lambda m: m.group(0) + line + ("" if empty else ", "), old, count=1)
        text = text[:block.start()] + old + text[block.end():]
    json.loads(text)
    path.write_text(text, encoding="utf-8")


def font_path(cfg, face):
    """The font file for a face key of course.json "fonts" (bold, black, medium, mono), or a path as given."""
    fonts = cfg["fonts"]
    name = fonts.get(face, face)
    p = Path(name).expanduser()
    if p.is_absolute():
        return p
    for d in fonts["dirs"]:
        q = Path(d).expanduser() / name
        if q.exists():
            return q
    return Path(fonts["dirs"][0]).expanduser() / name


def hanzi_range(cfg, unit):
    """[low, high] for this unit from lint.hanzi_range (first glob that matches), or None."""
    for pattern, rng in cfg["lint"]["hanzi_range"].items():
        if fnmatch.fnmatchcase(unit, pattern):
            return rng
    return None


def attach_problems(course, cfg, files):
    """Why any of `files` may not be sent to an API: one line per missing or local-only file (fact_check.local_only)."""
    course = Path(course).resolve()   # a symlinked temp or home folder must not hide a local-only file
    problems = []
    for f in map(Path, files):
        if not f.is_file():
            problems.append(f"missing: {f}")
            continue
        try:
            rel = f.resolve().relative_to(course).as_posix()
        except ValueError:
            continue
        problems += [f"local-only by course.json ({p}): {rel}" for p in cfg["fact_check"]["local_only"]
                     if fnmatch.fnmatchcase(rel, p)]
    return problems


def fact_files(course, cfg, unit, extra=()):
    """(prompt file, [files to attach]) for a fact check of `unit`; raises ValueError on a local-only file or a
    missing one."""
    course = Path(course).resolve()
    fc = cfg["fact_check"]
    brief = (course / fc["brief"]) if fc["brief"] else KIT / "templates/briefs/fact-check.md"
    files = [course / s for s in fc["sheets"]] + [course / unit / "SCRIPT.md", course / unit / "FACTS.md"]
    files += [Path(e) if Path(e).is_absolute() else (Path.cwd() / e) for e in extra]
    problems = attach_problems(course, cfg, [brief] + files)
    if problems:
        raise ValueError("\n".join(problems))
    return brief, files


def open_checks(course, cfg, unit):
    """The checklists fact_check.sh left for `unit` (no API credential) whose report is not there yet: <NAME>.todo.md
    without a non-empty <NAME>.md at least as new. Empty when nothing is owed."""
    out = []
    for todo in sorted((Path(course) / cfg["fact_check"]["out_dir"]).glob("*.todo.md")):
        if todo.read_text(encoding="utf-8").split("\n", 1)[0] != f"# Fact check of {unit}: still to do":
            continue
        report = todo.with_name(todo.name[:-len(".todo.md")] + ".md")
        if not (report.is_file() and report.stat().st_size and report.stat().st_mtime >= todo.stat().st_mtime):
            out.append(todo)
    return out


def stand_in_note(pic):
    """The note of a stand-in picture (openai-image without a key: <file>.placeholder.txt), or None. The note holds the
    stand-in's sha256, so a real picture put in its place is not a stand-in."""
    pic = Path(pic)
    note = pic.with_name(pic.name + ".placeholder.txt")
    if not (pic.is_file() and note.is_file()):
        return None
    m = re.search(r"^sha256: ([0-9a-f]{64})$", note.read_text(encoding="utf-8"), re.M)
    return note if m and m.group(1) == file_sha(pic) else None


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(argv):
    course_arg, args = pop_course(argv)
    if not args:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == "skill" and len(args) == 3:
        print(skill_file(args[1], args[2]))
        return 0
    course = find_course(course_arg)
    if cmd == "root":
        print(course)
    elif cmd == "get" and len(args) == 2:
        v = load(course)
        for k in args[1].split("."):
            v = v[k]
        print(json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)
    elif cmd == "open-checks" and len(args) == 2:
        for p in open_checks(course, load(course), args[1]):
            print(p)
    elif cmd == "voice-route":
        print(voice_route(load(course)))
    elif cmd == "set-voice" and len(args) in (2, 3) and args[1] in ("free", "elevenlabs"):
        set_voice(course, provider=args[1], **({"free_voice": args[2]} if len(args) == 3 else {}))
    elif cmd == "fact-files" and len(args) >= 2:
        try:
            brief, files = fact_files(course, load(course), args[1], args[2:])
        except ValueError as e:
            print(f"fact check refused:\n{e}", file=sys.stderr)
            return 1
        print(brief)
        for f in files:
            print(f)
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
