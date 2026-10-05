"""Transcribe the user's real recordings (no script bias) for the audit, with word timings.

Writes <name>.asr.json: {"text", "segments":[{start,end,text}], "words":[{word,start,end}]}.
"""
import json
import sys

import whisperx

device = "cpu"
model = whisperx.load_model("large-v3", device, compute_type="int8", language="zh")
align_model, meta = whisperx.load_align_model(language_code="zh", device=device)

for path in sys.argv[1:]:
    audio = whisperx.load_audio(path)
    res = model.transcribe(audio, batch_size=8, language="zh")
    segs = res["segments"]
    aligned = whisperx.align(segs, align_model, meta, audio, device, return_char_alignments=False)
    words = []
    for s in aligned["segments"]:
        for w in s.get("words", []):
            if "start" in w:
                words.append({"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)})
    out = {
        "text": "".join(s["text"] for s in segs),
        "segments": [{"start": round(s["start"], 3), "end": round(s["end"], 3), "text": s["text"]} for s in segs],
        "words": words,
    }
    dst = path.rsplit(".", 1)[0] + ".asr.json"
    json.dump(out, open(dst, "w"), ensure_ascii=False, indent=1)
    print(f"== {path}: {len(segs)} segments, {len(words)} words -> {dst}")
    for s in out["segments"]:
        print(f"  {s['start']:7.2f}-{s['end']:7.2f}  {s['text']}")
