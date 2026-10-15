#!/usr/bin/env python3
"""Stage 3 — time the KNOWN lyrics (from Suno) against the sung vocal.

Why two steps: speech recognisers mishear sung lyrics, so we never display the transcript.
We use it only as a clock: WhisperX gives word timestamps, then a diff (difflib) maps those
timestamps onto the exact lyric text you wrote in Suno. Misheard words still borrow the time
of the transcript chunk they replaced; missing words are interpolated and their lines flagged.

  1) transcribe   vocals.wav → transcript.json   (needs `pip install whisperx`; GPU optional)
  2) match        transcript.json + lyrics.txt → lyrics.json, lyrics.srt, lyrics.ass

Run both (default), or pass --transcript to reuse/bring your own transcript. Any ASR works if
you convert it to: {"language": "en", "words": [{"word": "hello", "start": 1.2, "end": 1.5}]}

lyrics.txt: paste Suno's lyrics as-is. [Verse]/[Chorus] tags become section labels; lines
fully in (parentheses) are treated as backing vocals; blank lines are ignored.
CJK (Chinese/Japanese/Korean) is matched per character, Latin scripts per word.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]")
WORD_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]|[^\s\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]+")
TAG_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")


def norm(tok: str) -> str:
    t = unicodedata.normalize("NFKC", tok).lower()
    t = re.sub(r"[^\w\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af']+", "", t)
    return t.replace("'", "")


def tokenize(text: str) -> list[str]:
    """Display tokens: one per CJK character, one per Latin word (punctuation kept on the word)."""
    return [m.group(0) for m in WORD_RE.finditer(text)]


# ---------------------------------------------------------------- lyrics
def parse_lyrics(path: Path) -> list[dict]:
    lines, section = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        m = TAG_RE.match(raw)
        if m:
            section = m.group(1).strip()
            continue
        text = raw.strip()
        backing = text.startswith("(") and text.endswith(")")
        toks, spaces = [], []
        for m in WORD_RE.finditer(text):  # keep the author's own spacing for display
            if norm(m.group(0)):
                toks.append(m.group(0))
                spaces.append(m.end() < len(text) and text[m.end()].isspace())
        if toks:
            lines.append({"text": text, "section": section, "backing": backing, "tokens": toks, "spaces": spaces})
    return lines


# ---------------------------------------------------------------- transcription
def transcribe(vocals: Path, model_name: str, language: str | None, prompt: str | None) -> dict:
    try:
        import torch  # type: ignore
        import whisperx  # type: ignore
    except ImportError:
        sys.exit("[align] whisperx is not installed: pip install whisperx  (or pass --transcript)")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute = "float16" if device == "cuda" else "int8"
    asr_opts = {"initial_prompt": prompt} if prompt else None
    print(f"[align] loading whisperx {model_name} on {device} ({compute}) — first run downloads models…")
    model = whisperx.load_model(model_name, device, compute_type=compute, language=language, asr_options=asr_opts)
    audio = whisperx.load_audio(str(vocals))
    result = model.transcribe(audio, batch_size=16 if device == "cuda" else 4, language=language)
    lang = result.get("language", language or "en")
    align_model, meta = whisperx.load_align_model(language_code=lang, device=device)
    aligned = whisperx.align(result["segments"], align_model, meta, audio, device, return_char_alignments=False)
    words = [{"word": w["word"], "start": float(w["start"]), "end": float(w["end"]), "score": float(w.get("score", 0))}
             for seg in aligned["segments"] for w in seg.get("words", []) if "start" in w and "end" in w]
    return {"language": lang, "model": model_name, "words": words}


def explode_transcript(words: list[dict]) -> list[dict]:
    """Split transcript words into the same unit as lyric tokens (CJK → chars), sharing time evenly."""
    out = []
    for w in words:
        toks = [t for t in tokenize(w["word"]) if norm(t)]
        if not toks:
            continue
        span = (w["end"] - w["start"]) / len(toks)
        for i, t in enumerate(toks):
            out.append({"n": norm(t), "start": w["start"] + i * span, "end": w["start"] + (i + 1) * span})
    return out


# ---------------------------------------------------------------- matching
def match(lines: list[dict], words: list[dict], max_gap_per_tok: float = 0.6) -> list[dict]:
    flat = [(li, ti) for li, l in enumerate(lines) for ti in range(len(l["tokens"]))]
    lyr = [norm(lines[li]["tokens"][ti]) for li, ti in flat]
    # Backing-vocal lines (in parentheses) usually echo the lead and are often not transcribed.
    # Letting them match exactly would steal the lead line's words, so they get sentinel tokens:
    # they only take ASR time through a "replace" (transcript really has a repeat there),
    # otherwise they are interpolated right after the lead line.
    seq = [f"\x00{k}" if lines[flat[k][0]]["backing"] else lyr[k] for k in range(len(flat))]
    tr = explode_transcript(words)
    times: list[tuple[float, float, str] | None] = [None] * len(flat)

    sm = difflib.SequenceMatcher(None, seq, [t["n"] for t in tr], autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            for k in range(a1 - a0):
                times[a0 + k] = (tr[b0 + k]["start"], tr[b0 + k]["end"], "exact")
        elif op == "replace":  # misheard: spread the transcript chunk's time over the lyric tokens
            s, e = tr[b0]["start"], tr[b1 - 1]["end"]
            n = a1 - a0
            for k in range(n):
                times[a0 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n, "approx")
        # "delete" (lyric not heard) → interpolated below; "insert" (extra ASR words) → ignored

    # interpolate gaps between timed neighbours, by token length
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        prev_end = times[i - 1][1] if i > 0 else (times[j][0] - 0.4 * (j - i) if j < len(times) else 0.0)
        next_start = times[j][0] if j < len(times) else prev_end + 0.4 * (j - i)
        n = j - i
        if next_start - prev_end > max_gap_per_tok * n + 1.0:  # gap spans an instrumental: don't stretch
            next_start = prev_end + 0.35 * n
        lens = [max(1, len(lyr[k])) for k in range(i, j)]
        tot, acc = sum(lens), 0.0
        for k, L in zip(range(i, j), lens):
            s = prev_end + (next_start - prev_end) * acc / tot
            acc += L
            times[k] = (max(0.0, s), max(0.0, prev_end + (next_start - prev_end) * acc / tot), "interp")
        i = j

    out = []
    for li, l in enumerate(lines):
        idx = [k for k, (a, _) in enumerate(flat) if a == li]
        toks = [{"text": l["tokens"][flat[k][1]], "start": round(times[k][0], 3), "end": round(times[k][1], 3),
                 "how": times[k][2], "space_after": l["spaces"][flat[k][1]]} for k in idx]
        exact = sum(t["how"] == "exact" for t in toks) / len(toks)
        heard = sum(t["how"] != "interp" for t in toks) / len(toks)
        out.append({"i": li, "section": l["section"], "backing": l["backing"], "text": l["text"],
                    "start": toks[0]["start"], "end": toks[-1]["end"], "words": toks,
                    "confidence": round(0.5 * exact + 0.5 * heard, 2)})
    # tidy line boundaries: monotonic, small tail, no overlap, min 0.8 s on screen
    for a, b in zip(out, out[1:] + [None]):
        a["end"] = round(a["end"] + 0.15, 3)
        if b and not b["backing"] and a["end"] > b["start"] - 0.05:
            a["end"] = round(max(a["start"] + 0.3, b["start"] - 0.05), 3)
        if a["end"] - a["start"] < 0.8 and (b is None or b["start"] - a["start"] >= 0.85):
            a["end"] = round(a["start"] + 0.8, 3)
    return out


# ---------------------------------------------------------------- writers
def ts_srt(t: float) -> str:
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def ts_ass(t: float) -> str:
    cs = int(round(t * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def write_srt(lines: list[dict], path: Path) -> None:
    blocks = [f"{n}\n{ts_srt(l['start'])} --> {ts_srt(l['end'])}\n{l['text']}\n" for n, l in enumerate(lines, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")


def write_ass(lines: list[dict], path: Path, w: int, h: int, font: str, karaoke: bool) -> None:
    size = round(h * 0.06)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lyric,{font},{size},&H00FFFFFF,&H0080FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,1,0,1,{max(2, size // 16)},1,2,{w // 20},{w // 20},{round(h * 0.07)},1
Style: Backing,{font},{round(size * 0.75)},&H00C8C8C8,&H0080FFFF,&H00000000,&H64000000,0,-1,0,0,100,100,1,0,1,{max(2, size // 20)},1,8,{w // 20},{w // 20},{round(h * 0.07)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for l in lines:
        style = "Backing" if l["backing"] else "Lyric"
        if karaoke:
            parts, cursor = [], l["start"]
            for k, wd in enumerate(l["words"]):
                lead = max(0.0, wd["start"] - cursor)
                if lead > 0.01:
                    parts.append(f"{{\\k{round(lead * 100)}}}")
                dur = max(1, round((wd["end"] - wd["start"]) * 100))
                sep = " " if wd.get("space_after") else ""
                parts.append(f"{{\\kf{dur}}}{wd['text'].replace('{', '(').replace('}', ')')}{sep}")
                cursor = wd["end"]
            text = "".join(parts)
        else:
            text = l["text"].replace("{", "(").replace("}", ")")
        ev.append(f"Dialogue: 0,{ts_ass(l['start'])},{ts_ass(l['end'])},{style},,0,0,0,,{text}")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lyrics", required=True, type=Path, help="lyrics.txt copied from Suno")
    ap.add_argument("--work", required=True, type=Path, help="project work/ dir (outputs land here)")
    ap.add_argument("--vocals", type=Path, help="vocal stem (default: <work>/vocals.wav, else master.wav)")
    ap.add_argument("--transcript", type=Path, help="reuse an existing transcript.json (skips ASR)")
    ap.add_argument("--model", default="large-v3", help="whisper model for whisperx (default large-v3)")
    ap.add_argument("--language", help="force language code, e.g. en / zh / ja (recommended)")
    ap.add_argument("--prompt-lyrics", action="store_true", help="bias ASR with the first lyrics as initial_prompt")
    ap.add_argument("--width", type=int, default=1920); ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--font", default="Noto Sans CJK TC", help="ASS font (must be installed for burn-in)")
    ap.add_argument("--karaoke", action="store_true", help="per-word \\kf karaoke fill in the .ass")
    args = ap.parse_args()

    args.work.mkdir(parents=True, exist_ok=True)
    lines = parse_lyrics(args.lyrics)
    if not lines:
        sys.exit("[align] no lyric lines found")

    if args.transcript:
        tr = json.loads(args.transcript.read_text(encoding="utf-8"))
    else:
        voc = args.vocals or (args.work / "vocals.wav" if (args.work / "vocals.wav").exists() else args.work / "master.wav")
        if voc.name == "master.wav":
            print("[align] no vocal stem — transcribing the full mix (less accurate). Export stems from Suno if you can.")
        prompt = " ".join(l["text"] for l in lines)[:400] if args.prompt_lyrics else None
        tr = transcribe(voc, args.model, args.language, prompt)
        (args.work / "transcript.json").write_text(json.dumps(tr, indent=1, ensure_ascii=False), encoding="utf-8")

    timed = match(lines, tr["words"])
    stats = {"lines": len(timed), "low_confidence_lines": [l["i"] for l in timed if l["confidence"] < 0.5],
             "mean_confidence": round(sum(l["confidence"] for l in timed) / len(timed), 3)}
    (args.work / "lyrics.json").write_text(json.dumps({"schema": "opus-video-pipeline/lyrics@1", "stats": stats,
                                                       "lines": timed}, indent=1, ensure_ascii=False), encoding="utf-8")
    write_srt(timed, args.work / "lyrics.srt")
    write_ass(timed, args.work / "lyrics.ass", args.width, args.height, args.font, args.karaoke)

    print(f"[align] {stats['lines']} lines timed, mean confidence {stats['mean_confidence']}")
    for l in timed:
        flag = "  <-- check" if l["confidence"] < 0.5 else ""
        print(f"   {l['start']:7.2f}–{l['end']:7.2f}  {l['confidence']:.2f}  {l['text'][:60]}{flag}")


if __name__ == "__main__":
    main()
