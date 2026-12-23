"""Build the ElevenLabs batch for one unit from its SCRIPT.md (EMOTION baseline + PEAK lines).

Usage: python voice_batch.py [--course PATH] [--free] [--unchecked] <unit> [stability]
       -> <unit>/work/voice/batch.json, segments-meta.json
Voice, model, language code, output format and voice settings come from course.json "voice"; a stability given
on the command line overrides the course's. Tags follow skills/elevenlabs-v4: every segment opens with its
baseline; a PEAK phrase gets its tag before it and the return tag right after it.
Stops while the unit's fact check is still a checklist without its report (fact_check.sh without an API credential);
--unchecked goes on all the same and writes that into <unit>/work/voice/voice.log.
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402


def segments(unit, src):
    """[{id, text}], {id: {title, clean}} from a SCRIPT.md's text."""
    segs, meta = [], {}
    for b in re.split(r"\n(?=## S\d+ \|)", src)[1:]:
        sid, title = re.match(r"## (S\d+) \| (.+)\n", b).groups()
        emo = re.search(r"^EMOTION: (.+)$", b, re.M).group(1).strip()
        nar = re.search(r"NARRATION:\n(.*?)\nVISUAL:\n", b, re.S).group(1).strip()
        text = nar
        for tag, phrase, ret in re.findall(r"^PEAK: (.+?) \| (.+?) \| (.+)$", b, re.M):
            assert nar.count(phrase) == 1, (sid, phrase, nar.count(phrase))
            i = text.index(phrase)
            after = text[i + len(phrase):]
            lead = re.match(r"[，。；：！？、」』）]*", after).group(0)   # keep closing punctuation with the phrase
            after = after[len(lead):]
            text = text[:i] + f"[{tag}] " + phrase + lead + (f" [{ret.strip()}] " + after if after.strip() else after)
        segs.append({"id": f"{unit}-{sid}", "text": f"[{emo}] {text}"})
        meta[f"{unit}-{sid}"] = {"title": title, "clean": nar}
    return segs, meta


def batch_for(cfg, segs, stability=None):
    v = cfg["voice"]
    if not v["voice_id"]:
        raise SystemExit("course.json has no voice.voice_id: choose the narrator first (skills/elevenlabs-v4)")
    return {"voice_id": v["voice_id"], "model_id": v["model_id"], "language_code": v["language_code"],
            "output_format": v["output_format"],
            "voice_settings": {"stability": float(v["stability"] if stability is None else stability),
                               "similarity_boost": v["similarity_boost"]},
            "stitch": True, "segments": segs}


def main(argv):
    course, args = coursekit.pop_course(argv)
    free = "--free" in args   # the batch of a free voice: no voice id, and the words without their tags
    unchecked = "--unchecked" in args
    args = [a for a in args if a not in ("--free", "--unchecked")]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    root = coursekit.find_course(course)
    cfg = coursekit.load(root)
    unit = args[0]
    todo = coursekit.open_checks(root, cfg, unit)
    if todo and not unchecked:
        sys.exit(f"STOP: {unit} is not fact-checked: {todo[0]} is a checklist without its report. Work through it and write "
                 "the report it names, or record unchecked on purpose with --unchecked")
    segs, meta = segments(unit, (root / unit / "SCRIPT.md").read_text(encoding="utf-8"))
    if free:
        batch = {"provider": "free", "segments": [{**s, "clean_text": meta[s["id"]]["clean"]} for s in segs]}
    else:
        batch = batch_for(cfg, segs, args[1] if len(args) > 1 else None)
    out = root / unit / "work" / "voice"
    out.mkdir(parents=True, exist_ok=True)
    if todo:
        with (out / "voice.log").open("a", encoding="utf-8") as log:
            log.write(f"{time.strftime('%Y-%m-%d %H:%M')} --unchecked: batch made with the fact check still open: "
                      + ", ".join(map(str, todo)) + "\n")
    (out / "batch.json").write_text(json.dumps(batch, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "segments-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in segs:
        print(s["id"], len(s["text"]), s["text"][:60].replace("\n", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
