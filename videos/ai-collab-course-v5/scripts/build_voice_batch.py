"""SCRIPT.md -> ElevenLabs v4 batch with an emotion map (baseline warm; few marked peaks).

Each segment opens with its section tag (v4 carries a tag forward until the next one, and
stitched requests are conditioned on earlier audio). Inline peaks put a tag before a key phrase
and a return tag right after it. Flip remarks become ONE request per deck, separated by [pause],
later cut at the alignment gaps so prosody stays continuous across a deck.
"""
import json, sys
from pathlib import Path
from script_io import parse, ROOT

OPEN = {"baseline": "[warm]", "warm": "[warm]", "curious": "[curious]", "playful": "[playful]",
        "thoughtful": "[thoughtful]", "serious": "[thoughtful, serious]", "confident": "[confident]",
        "pleased": "[optimistic]", "emphatic": "[warm]"}
# (section, phrase, tag before phrase, tag after phrase or None)
PEAKS = [
    ("S01", "你也用AI了嗎？", "[playful]", None),
    ("S03", "這些方向，都來自 AI 自己補進去的假設。", "[thoughtful, serious]", None),
    ("S03C", "我推薦跟AI協作思考", "[confident]", None),
    ("S07", "我給的條件，直接變成了頁面上的安排。", "[optimistic]", None),
    ("S13", "幾乎每一頁都在說「請支持」", "[playful]", "[thoughtful]"),
    ("S16", "最後一項最重要：", "[excited]", "[warm]"),
    ("S17", "對了，我把 HVAC 打成了 HEVC。", "[playful]", "[warm]"),
    ("S25", "「不影響效率與滿意度」，終於有了具體做法。", "[optimistic]", None),
    ("S27", "你看，這推翻了我自己前面說的「目標先講」。", "[playful]", "[warm]"),
    ("S31", "「內容保持這個內容。」", "[excited]", "[warm]"),
    ("S40", "這是一份可以進入討論的提案", "[confident]", None),
    ("S43", "還是要由你來判斷。", "[confident]", None),
]


def tagged(sec):
    text = sec["narration"]
    for sid, phrase, before, after in PEAKS:
        if sid != sec["id"]:
            continue
        assert text.count(phrase) == 1, (sid, phrase)
        text = text.replace(phrase, f"{before} {phrase}" + (f" {after} " if after else ""))
    return f"{OPEN[sec['emotion']]} {text}".strip()


def main(out):
    segs = []
    for sec in parse():
        if sec["type"] == "flip":
            parts = [f"{OPEN[r['emotion']]} {r['text']}" for r in sec["remarks"]]
            segs.append({"id": sec["id"], "text": " [pause] ".join(parts), "kind": "flip",
                         "remarks": sec["remarks"]})
        elif sec["narration"]:
            segs.append({"id": sec["id"], "text": tagged(sec), "kind": sec["type"]})
    batch = {"voice_id": "fQj4gJSexpu8RDE2Ii5m", "model_id": "eleven_v4", "language_code": "zh",
             "output_format": "mp3_44100_128", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
             "stitch": True, "segments": [{"id": s["id"], "text": s["text"]} for s in segs]}
    Path(out).write_text(json.dumps(batch, ensure_ascii=False, indent=1))
    meta = {s["id"]: {k: v for k, v in s.items() if k != "text"} for s in segs}
    Path(out).with_name("segments-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(len(segs), "segments")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work/voice/batch-main.json")
