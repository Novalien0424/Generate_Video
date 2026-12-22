"""Write work/voice/peaks.json and hints.txt for a unit, from its SCRIPT.md and voice batch.

    python voice_qa_inputs.py [--course PATH] <unit>

peaks.json: {segment id: [PEAK phrase, …]} from each scene's `PEAK: tags | phrase | after` lines.
hints.txt: the Latin-script terms the narration says (two letters or more), comma-separated, for voice_qa.py --hint.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402


def main(argv):
    course, args = coursekit.pop_course(argv)
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    unit = args[0]
    root = coursekit.find_course(course) / unit
    batch = json.loads((root / "work/voice/batch.json").read_text(encoding="utf-8"))
    segs = batch["segments"] if "segments" in batch else batch["items"]
    ids = [s["id"] for s in segs]
    text = " ".join(re.sub(r"\[[^\]]*\]", " ", s["text"]) for s in segs)
    terms = sorted({m.group(0).strip() for m in re.finditer(r"[A-Za-z][A-Za-z0-9.+\-]*(?: [A-Za-z][A-Za-z0-9.+\-]*)*", text)
                    if len(m.group(0).strip()) > 1}, key=str.lower)
    peaks, sid = {}, None
    for line in (root / "SCRIPT.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,3} (S\d\d)\b", line)
        if m:
            sid = f"{unit}-{m.group(1)}"
        m = re.match(r"^PEAK:\s*[^|]*\|\s*(.*?)\s*\|", line)
        if m and sid in ids:
            peaks.setdefault(sid, []).append(m.group(1))
    (root / "work/voice/peaks.json").write_text(json.dumps(peaks, ensure_ascii=False, indent=1), encoding="utf-8")
    (root / "work/voice/hints.txt").write_text(", ".join(terms), encoding="utf-8")
    print(unit, "segments", len(ids), "scenes with peaks", len(peaks), "peaks", sum(map(len, peaks.values())),
          "| hints:", ", ".join(terms)[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
