"""Narration is the clock: place every ElevenLabs take, size every scene, pin flip pages to 2.000 s.

Outputs (work/): timeline.json, narration.wav (48 kHz mono 24-bit), captions.json, captions.srt.
Durations are whole frames at 30 fps. Audio is never stretched; scenes grow to fit it.
"""
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf

from script_io import ROOT, parse

FPS = 30
SR = 48000
TAKES = ROOT / "work/voice/takes"
WAV = ROOT / "work/voice/wav"
PAGE = 2.0          # seconds per page in every flip (user rule)
FLIP_IN, FLIP_OUT = 0.8, 0.5
TITLE_CARD = 2.6
LEAD, POST = 0.30, 0.45
CHAPTERS = [
    ["S01", "S01B", "S01C"],
    ["S02", "F1", "S03", "S03B", "S03C"],
    ["R1", "S04", "S05", "S06", "F2", "S07", "S08"],
    ["R2", "S09", "S10", "S11", "F3", "S12", "S13"],
    ["R3", "S14", "S15", "S16", "S17", "S18"],
    ["R4", "S19", "S20", "S21", "S22", "F4", "S23", "S24", "S25"],
    ["R5", "S26", "S27", "S28", "F5", "S29"],
    ["R6", "S30", "S31", "F6", "S32", "S33"],
    ["R7", "S34", "S35", "F7", "S36", "S37", "S38"],
    ["S40", "R8", "S41", "S42", "S43"],
]
# extra seconds after the voice where the picture needs it (reading, end card)
HOLD = {"S01C": 0.4, "S02": 1.6, "S06": 1.2, "S11": 1.2, "S13": 0.6, "S14": 1.0, "S15": 1.0,
        "S16": 0.8, "S22": 1.4, "S27": 1.0, "S28": 1.4, "S30": 0.8, "S31": 1.4, "S35": 1.6, "S40": 0.8,
        "S43": 3.6, "S03B": 0.3, "S18": 0.6, "S24": 0.4, "S25": 0.5}
DECK_PAGES = {"V1": 12, "V2": 12, "V3": 12, "V4": 16, "V5": 12, "V6": 12, "V7": 13}


def frames(t):
    return int(round(t * FPS))


def clean(s):
    return re.sub(r"\[[^\]]*\]", "", s)


def main():
    sections = {s["id"]: s for s in parse()}
    order = [sid for ch in CHAPTERS for sid in ch]
    assert set(order) == set(sections), set(sections) ^ set(order)
    cursor = 0  # frames
    out, placements, cues = [], [], []
    for ci, chapter in enumerate(CHAPTERS):
        for sid in chapter:
            sec = sections[sid]
            item = {"id": sid, "chapter": ci + 1, "type": sec["type"], "title": sec["title"],
                    "emotion": sec["emotion"], "start_f": cursor}
            if sec["type"] == "title" and not sec["narration"]:
                item["dur_f"] = frames(TITLE_CARD)
            elif sec["type"] == "flip":
                rec = json.loads((TAKES / f"{sid}.json").read_text())
                timed = rec["clean_timing"]
                pages = DECK_PAGES[sec["deck"]]
                item.update(deck=sec["deck"], pages=pages, page_s=PAGE, flip_in=FLIP_IN)
                item["dur_f"] = frames(FLIP_IN + pages * PAGE + FLIP_OUT)
                audio, _ = sf.read(WAV / f"{sid}.wav")
                # split the single deck take into its remarks at the silent gaps
                pos, spans = 0, []
                for r in sec["remarks"]:
                    n = len(clean(r["text"]).strip())
                    chars = timed[pos:pos + n]
                    assert "".join(c["char"] for c in chars) == r["text"].strip(), (sid, r["text"])
                    spans.append((chars[0]["start"], chars[-1]["end"]))
                    pos += n
                cuts = [0.0] + [(spans[i][1] + spans[i + 1][0]) / 2 for i in range(len(spans) - 1)] + [len(audio) / SR]
                remarks, busy_until = [], 0.0
                for i, r in enumerate(sec["remarks"]):
                    page_t = FLIP_IN + (r["page"] - 1) * PAGE
                    onset = spans[i][0] - cuts[i]
                    want = max(page_t + 0.15, busy_until + 0.12)
                    assert want < page_t + PAGE - 0.3, (sid, r, want, page_t)
                    place = cursor / FPS + want - onset
                    seg = audio[int(cuts[i] * SR):int(cuts[i + 1] * SR)]
                    placements.append((place, seg))
                    busy_until = want + (spans[i][1] - spans[i][0])
                    remarks.append({"page": r["page"], "text": r["text"], "speech_start": round(cursor / FPS + want, 3),
                                    "speech_end": round(cursor / FPS + busy_until, 3)})
                    # caption cue for the remark
                    cues.append({"text": re.sub(r"[，、：；。]$", "", r["text"]), "start": round(cursor / FPS + want - 0.08, 3),
                                 "end": round(cursor / FPS + busy_until + 0.25, 3)})
                item["remarks"] = remarks
                item["char_times"] = []
            else:
                rec = json.loads((TAKES / f"{sid}.json").read_text())
                timed = rec["clean_timing"]
                first, last = timed[0]["start"], timed[-1]["end"]
                audio, _ = sf.read(WAV / f"{sid}.wav")
                place = cursor / FPS + LEAD - first
                placements.append((place, audio))
                speech = last - first
                item["dur_f"] = frames(LEAD + speech + POST + HOLD.get(sid, 0.0))
                item["voice"] = {"place": round(place, 4), "speech_start": round(cursor / FPS + LEAD, 3),
                                 "speech_end": round(place + last, 3)}
                item["clean_text"] = rec["clean_text"]
                item["char_times"] = [round(place + c["start"], 3) for c in timed]
                cues.extend(caption_cues(timed, place))
            item["start"] = round(item["start_f"] / FPS, 4)
            item["dur"] = round(item["dur_f"] / FPS, 4)
            cursor += item["dur_f"]
            out.append(item)
    total = cursor / FPS
    mix = np.zeros(int(round(total * SR)) + SR, dtype=np.float64)
    for place, seg in placements:
        i = int(round(place * SR))
        assert i >= 0, place
        mix[i:i + len(seg)] += seg
    mix = mix[:int(round(total * SR))]
    peak = float(np.max(np.abs(mix)))
    assert peak < 1.0, peak
    sf.write(ROOT / "work/narration.wav", mix, SR, subtype="PCM_24")
    chapters = []
    for ci, ch in enumerate(CHAPTERS):
        items = [x for x in out if x["chapter"] == ci + 1]
        chapters.append({"n": ci + 1, "start_f": items[0]["start_f"],
                         "dur_f": items[-1]["start_f"] + items[-1]["dur_f"] - items[0]["start_f"],
                         "sections": [x["id"] for x in items]})
    (ROOT / "work/timeline.json").write_text(json.dumps(
        {"fps": FPS, "total_f": cursor, "total": round(total, 3), "chapters": chapters, "sections": out},
        ensure_ascii=False, indent=1))
    cues.sort(key=lambda c: c["start"])
    for a, b in zip(cues, cues[1:]):
        if a["end"] > b["start"] - 0.02:
            a["end"] = round(b["start"] - 0.02, 3)
    (ROOT / "work/captions.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    (ROOT / "work/captions.srt").write_text(srt(cues))
    print(f"total {total:.2f}s ({int(total // 60)}:{total % 60:05.2f}), {len(out)} sections, "
          f"{len(cues)} captions, peak {peak:.3f}")
    for c in chapters:
        print(f"  ch{c['n']:02d} {c['start_f'] / FPS:7.2f}s +{c['dur_f'] / FPS:6.2f}s  {' '.join(c['sections'])}")


HARD, SOFT = "。！？；", "，、："


PUNCT = r"[\s，。、；：！？「」『』（）…—,.!?;:]"


def word_bounds(text):
    """Character offsets where a line may break: jieba word edges, never inside ASCII words or 「」."""
    import jieba
    jieba.setLogLevel(60)
    bounds, pos = set(), 0
    for w in jieba.cut(text, HMM=True):
        pos += len(w)
        bounds.add(pos)
    depth, bad = 0, set()
    for i, ch in enumerate(text):
        if ch in "「『（":
            depth += 1
        elif ch in "」』）":
            depth -= 1
        if depth > 0:
            bad.add(i + 1)
        if i + 1 < len(text) and re.match(r"[A-Za-z0-9]", ch) and re.match(r"[A-Za-z0-9]", text[i + 1]):
            bad.add(i + 1)
    return sorted(bounds - bad)


def split_long(text, lo, hi, max_chars):
    """Recursively split [lo, hi) of text at the word boundary nearest its middle."""
    span = text[lo:hi]
    if len(re.sub(PUNCT, "", span)) <= max_chars:
        return [(lo, hi)]
    mid = (lo + hi) / 2
    options = [b for b in word_bounds(text) if lo + 4 <= b <= hi - 4]
    if not options:
        return [(lo, hi)]
    # prefer a break right after a comma; otherwise the word edge nearest the middle
    cut = min(options, key=lambda b: abs(b - mid) - (5 if text[b - 1] in SOFT else 0))
    return split_long(text, lo, cut, max_chars) + split_long(text, cut, hi, max_chars)


def caption_cues(timed, offset, max_chars=20):
    """One-line cues: clauses at sentence ends and at commas once a line has ~8 chars; long clauses
    split at the jieba word boundary nearest the middle. Times come from the character alignment."""
    text = "".join(c["char"] for c in timed)
    clauses, start, visible = [], 0, 0
    depth = 0
    for i, ch in enumerate(text):
        if not re.match(PUNCT, ch):
            visible += 1
        depth += (ch in "「『（") - (ch in "」』）")
        closes_sentence = ch in "」』）" and depth <= 0 and i > 0 and text[i - 1] in HARD
        if closes_sentence or (ch in HARD and depth <= 0) or (ch in SOFT and visible >= 8 and depth <= 0) \
                or (ch in HARD and visible >= 22):
            end = i + 1
            while end < len(text) and text[end] in "」』）":  # closing quotes stay with their sentence
                end += 1
            if end <= start:
                continue
            clauses.append((start, end))
            start, visible = end, 0
    if start < len(text):
        clauses.append((start, len(text)))
    pieces = [p for lo, hi in clauses for p in split_long(text, lo, hi, max_chars)]
    cues = []
    for lo, hi in pieces:
        body = [c for c in timed[lo:hi] if not re.match(PUNCT, c["char"])]
        if not body:
            continue
        line = re.sub(r"^[，。、；：！？」』）\s]+|[，、；：。\s]+$", "", text[lo:hi])
        line = re.sub(r"。(?=[」』）]$)", "", line)
        cues.append({"text": line, "start": round(offset + body[0]["start"] - 0.08, 3),
                     "end": round(offset + body[-1]["end"] + 0.25, 3)})
    return cues


def srt(cues):
    def ts(t):
        ms = max(0, round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1))


if __name__ == "__main__":
    main()
