"""Build the ElevenLabs batch for one episode from its SCRIPT.md (EMOTION baseline + PEAK lines).

Usage: python scripts/voice_batch.py ep03   -> ep03/work/voice/batch.json, segments-meta.json
Tags follow skills/elevenlabs-v4: every segment opens with its baseline; a PEAK phrase gets its tag
before it and the return tag right after it."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
unit = sys.argv[1]
src = (ROOT / unit / "SCRIPT.md").read_text()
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
batch = {"voice_id": "fQj4gJSexpu8RDE2Ii5m", "model_id": "eleven_v4", "language_code": "zh",
         "output_format": "mp3_44100_128", "voice_settings": {"stability": float(sys.argv[2]) if len(sys.argv) > 2 else 0.5, "similarity_boost": 0.75},
         "stitch": True, "segments": segs}
out = ROOT / unit / "work" / "voice"
out.mkdir(parents=True, exist_ok=True)
(out / "batch.json").write_text(json.dumps(batch, ensure_ascii=False, indent=1))
(out / "segments-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
for s in segs: print(s["id"], len(s["text"]), s["text"][:60].replace("\n", " "))
