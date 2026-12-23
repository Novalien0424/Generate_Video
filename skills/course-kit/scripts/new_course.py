#!/usr/bin/env python3
"""Start a course folder from the kit's templates.

    python new_course.py PATH [--title "課程名稱"]

Writes PATH/course.json, BRIEF.md, TREATMENT.md, COURSE.md and AGENTS.md (templates/course/), with the title filled
in. With no ElevenLabs key on this computer the new course is set to a free voice (voice.provider "free") and says so;
with a key course.json is the template as it is. Refuses a folder that already holds a course.json. Then fill in course.json (the narrator's voice id, the
caption vocabulary, the media folders) and the three documents, and add films with new_unit.py.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

KIT = Path(__file__).resolve().parents[1]
TEMPLATES = KIT / "templates" / "course"


def fill(text, values):
    for k, v in values.items():
        text = text.replace(k, v)
    return text


def new_course(path, title):
    path = Path(path).expanduser().resolve()
    if (path / "course.json").exists():
        raise SystemExit(f"{path} already holds a course.json")
    path.mkdir(parents=True, exist_ok=True)
    values = {"__TITLE__": title, "__SLUG__": path.name}
    made = []
    for src in sorted(TEMPLATES.iterdir()):
        if not src.is_file():
            continue
        dst = path / src.name
        if dst.exists():
            print(f"kept (already there): {dst.name}")
            continue
        if src.suffix in (".md", ".json", ".txt"):
            dst.write_text(fill(src.read_text(encoding="utf-8"), values), encoding="utf-8")
        else:
            shutil.copy2(src, dst)
        made.append(dst.name)
    json.loads((path / "course.json").read_text(encoding="utf-8"))   # the template must stay valid JSON
    free = "course.json" in made and not coursekit.has_elevenlabs_key()
    if free:
        coursekit.set_voice(path, provider="free")
    for d in ("work", "media/photos", "media/footage"):
        (path / d).mkdir(parents=True, exist_ok=True)
    print(f"course {title!r} at {path}: {', '.join(made)}")
    if free:
        print("voice: free (no ElevenLabs key found). To use ElevenLabs: ELEVENLABS_API_KEY in .env, a voice_id in "
              "course.json, then coursekit.py set-voice elevenlabs")
    return path


def main(argv):
    args = list(argv)
    title = "新課程"
    if "--title" in args:
        i = args.index("--title")
        title = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    new_course(args[0], title)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
