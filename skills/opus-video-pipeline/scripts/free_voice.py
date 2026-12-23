#!/usr/bin/env python3
"""Free narration, with times for every character: no key, no account, nothing to pay.

    free_voice.py choose [--lang zh-TW] [--voice ENGINE[:VOICE]]      print the voice that would be used
    free_voice.py speak --file text.txt --out take.mp3 [--lang …] [--voice …]
    free_voice.py takes --batch batch.json --out-dir takes [--only id,id] [--lang …] [--voice …]

`takes` reads the batch elevenlabs-v4 uses ({"segments": [{"id", "text"}]}, its [emotion tags] left out) and writes the
files its `tts` writes: <id>.mp3 and <id>.json with clean_text and clean_timing. It never replaces a paid take.

Voices, in this order unless --voice names one:
  edge-tts   Microsoft's free online voices (unofficial service): zh-TW-HsiaoChenNeural, en-US-AriaNeural …
  offline    Chinese: macOS `say` (Meijia), then Kokoro. Other languages: Kokoro, then `say`.
             Kokoro counts only when its model is already on disk (./setup.sh --with kokoro).
One voice is chosen for the whole run: a film does not change voice between scenes.

Times: edge-tts reports when each word starts. The offline voices do not, so each sentence is voiced and measured on
its own; the words inside it are aligned with WhisperX when that extra and its model are here (./setup.sh --with
speech), else spread over the sentence by length. The run says which, and so does "timing_source" in the .json.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

SR = 48000
ENGINES = ("edge-tts", "say", "kokoro")
VOICES = {
    "edge-tts": {"zh": "zh-TW-HsiaoChenNeural", "zh-cn": "zh-CN-XiaoxiaoNeural", "en": "en-US-AriaNeural",
                 "ja": "ja-JP-NanamiNeural"},
    "say": {"zh": "Meijia", "zh-cn": "Tingting", "en": "Samantha", "ja": "Kyoko"},
    "kokoro": {"zh": "zf_xiaobei", "en": "af_heart", "ja": "jf_alpha"},
}
KOKORO_MODEL = Path.home() / ".cache/hyperframes/tts/models/kokoro-v1.0.onnx"
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]")
SENTENCE = re.compile(r"(?<=[。！？!?；;])(?![。！？!?；;」』）”’\"')])|(?<=[.])(?=\s+\S)")
WORD_TIMES, ALIGNED, MEASURED = ("word times from the voice service", "words aligned with WhisperX",
                                 "sentence times measured, words spread by length")


class VoiceError(Exception):
    pass


def lang_key(lang):
    lang = (lang or "en").lower()
    if lang.startswith("zh"):
        return "zh-cn" if any(x in lang for x in ("cn", "hans")) else "zh"
    return lang.split("-")[0]


def default_voice(engine, lang):
    if engine == "say":
        return say_voice(lang)
    key = lang_key(lang)
    return VOICES[engine].get(key) or (VOICES[engine].get("zh") if key == "zh-cn" else None)


def clean(text):
    """The words without the emotion tags of an ElevenLabs batch, and without the spaces the tags leave in Chinese."""
    text = re.sub(r"[ \t]+", " ", re.sub(r"\[[^\]]*\]", "", text))
    return re.sub(r"(?<=[\u3000-\u9fff\uff00-\uffef]) (?=[\u3000-\u9fff\uff00-\uffef])", "", text).strip()


def spoken(ch):
    return ch.isalnum()


# ---------------------------------------------------------------- engines
def edge(text, voice, rate=None):
    """(mp3 bytes, [(start, end, word)]) from edge-tts."""
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None   # it does not look by itself

    async def run():
        audio, words = b"", []
        talk = edge_tts.Communicate(text, voice, rate=rate or "+0%", boundary="WordBoundary", proxy=proxy)
        async for part in talk.stream():
            if part["type"] == "audio":
                audio += part["data"]
            elif part["type"] == "WordBoundary":
                words.append((part["offset"] / 1e7, (part["offset"] + part["duration"]) / 1e7, part["text"]))
        return audio, words
    try:
        audio, words = asyncio.run(run())
    except Exception as exc:   # the service, the network and the voice name all fail here
        raise VoiceError(f"edge-tts: {type(exc).__name__}: {exc}") from exc
    if not audio:
        raise VoiceError("edge-tts returned no sound")
    return audio, words


def say_voice(lang, wanted=None):
    """The name of an installed macOS voice: `wanted`, else the best one for the language, else None."""
    if not shutil.which("say"):
        return None
    listed = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
    have = re.findall(r"^(.+?)\s+([a-z]{2,3}[_-]\w+)\s+#", listed, re.M)
    names = [n.split(" (")[0] for n, _ in have]

    def short(name):   # "Daniel (English (UK))" is Daniel; "Eddy (English (US))" is one of many Eddys and keeps it all
        first = name.split(" (")[0]
        return first if len({place for (n, place), s in zip(have, names) if s == first}) == 1 else name
    if wanted:
        return next((short(n) for n, _ in have if n == wanted or n.startswith(wanted + " (")), None)
    key = lang_key(lang)
    places = {"zh": ("zh_TW", "zh-TW"), "zh-cn": ("zh_CN", "zh-CN")}.get(key, (key + "_", key + "-"))
    fit = [n for n, place in have if place.startswith(places)]
    for good in (VOICES["say"].get(key), "Ava", "Allison", "Alex", "Daniel", "Karen", "Moira", "Tessa", "Rishi"):
        for n in fit:
            if good and (n == good or n.startswith(good + " (")):
                return short(n)
    return short(fit[0]) if fit else None


def offline_wav(engine, text, voice, out, rate=None):
    """One sentence from `say` or Kokoro as 48 kHz mono WAV."""
    with tempfile.TemporaryDirectory() as td:
        if engine == "say":
            raw = Path(td) / "say.aiff"
            (Path(td) / "t.txt").write_text(text, encoding="utf-8")
            cmd = ["say", "-v", voice, "-o", str(raw), "-f", str(Path(td) / "t.txt")] + (["-r", rate] if rate else [])
        else:
            raw = Path(td) / "kokoro.wav"
            cmd = ["npx", "-y", os.environ.get("VIDEO_ENGINE") or "hyperframes@0.10.21", "tts", text, "-v", voice, "-o", str(raw)]
        done = subprocess.run(cmd, capture_output=True, text=True, env=dict(
            os.environ, HYPERFRAMES_SKIP_SKILLS="1", HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_PYTHON=sys.executable))
        if done.returncode or not raw.exists():
            raise VoiceError(f"{engine}: {(done.stderr or done.stdout).strip()[-300:]}")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le",
                        str(out)], check=True)


def available(engine, voice, lang):
    """None when this voice can speak now, else why not."""
    if engine == "edge-tts":
        try:
            edge("你好" if lang_key(lang).startswith("zh") else "Hello", voice)
        except ImportError:
            return "edge-tts is not installed (./setup.sh)"
        except VoiceError as exc:
            return str(exc)
        return None
    if engine == "say":
        if not shutil.which("say"):
            return "`say` is macOS only"
        return None if say_voice(lang, voice) else f"this Mac has no voice {voice}"
    if not KOKORO_MODEL.is_file():
        return "Kokoro's model is not on disk"
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        return "kokoro-onnx is not installed (./setup.sh --with kokoro)"
    return None


def choose(lang, wanted=None):
    """(engine, voice) for this run; raises VoiceError with the reasons when nothing free can speak."""
    if wanted:
        engine, _, voice = wanted.partition(":")
        if engine not in ENGINES:
            raise VoiceError(f"unknown free voice {wanted!r}: use one of {', '.join(ENGINES)}, optionally :VOICE")
        if engine == "say" and voice:
            voice = say_voice(lang, voice) or voice
        order = [(engine, voice or default_voice(engine, lang))]
    else:
        offline = ("say", "kokoro") if lang_key(lang).startswith("zh") else ("kokoro", "say")
        order = [(e, default_voice(e, lang)) for e in ("edge-tts", *offline)]
    why = []
    for engine, voice in order:
        problem = available(engine, voice, lang) if voice else f"no voice for {lang} here (name one with --voice {engine}:VOICE)"
        if problem is None:
            return engine, voice
        why.append(f"{engine}: {problem}" if not problem.startswith(engine) else problem)
    raise VoiceError("no free voice can speak now: " + "; ".join(why))


# ---------------------------------------------------------------- times
def char_weight(ch):
    if CJK.match(ch):
        return 1.0
    if ch.isalnum():
        return 0.38
    return 0.6 if ch in "，,、：:" else 0.0


def spread(chars, start, end):
    """Times for `chars` over [start, end], by how long each takes to say."""
    weights = [char_weight(c) for c in chars]
    total, t, out = sum(weights) or 1.0, start, []
    for ch, w in zip(chars, weights):
        t2 = t + (end - start) * w / total
        out.append([ch, t, t2])
        t = t2
    return out


def from_words(text, words, begin=0.0):
    """Character times from word times: a word's span over its characters, marks and spaces between words at the join."""
    times, pos, last = [], 0, begin
    for start, end, word in words:
        at = text.find(word, pos)
        if at < 0:   # the service says some words in another spelling: the next word that matches closes the gap
            continue
        start = max(start, last)
        gap = text[pos:at]
        times += spread(gap, last, start) if any(map(spoken, gap)) else [[c, last, last] for c in gap]
        times += spread(word, start, max(end, start))
        pos, last = at + len(word), max(end, start)
    if any(map(spoken, text[pos:])) and words:   # nothing matched the end: up to the last word the service timed
        end = max(last, words[-1][1])
        return times + spread(text[pos:], last, end)
    return times + [[c, last, last] for c in text[pos:]]


def sentences(text):
    """The text cut after each sentence end; the parts join back to exactly the text and each holds something to say."""
    parts, out = [p for p in SENTENCE.split(text) if p], []
    for p in parts:
        if out and not (any(map(spoken, p)) and any(map(spoken, out[-1]))):
            out[-1] += p
        else:
            out.append(p)
    return out


def edges(path):
    """(first, last) second of a WAV that is louder than silence, and its samples."""
    import numpy as np
    with wave.open(str(path)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    loud = np.flatnonzero(np.abs(x.astype(np.int32)) > 330)   # -40 dBFS
    return (0.0, len(x) / SR, x) if not len(loud) else (loud[0] / SR, (loud[-1] + 1) / SR, x)


def align(wav, spans, lang):
    """Character times inside measured sentences, by WhisperX; None unless it and its model are already here."""
    try:
        import logging
        logging.disable(logging.WARNING)
        import whisperx
        code = lang_key(lang)[:2]
        model, meta = whisperx.load_align_model(code, "cpu", model_cache_only=True)
        audio = whisperx.load_audio(str(wav))
        out = []
        for text, start, end in spans:
            got = whisperx.align([{"text": text, "start": start, "end": end}], model, meta, audio, "cpu",
                                 return_char_alignments=True)["segments"]
            known = [(c["char"], c["start"], c["end"]) for s in got for c in s.get("chars", [])
                     if c.get("start") is not None and spoken(c["char"])]
            if len(known) < 0.6 * sum(map(spoken, text)):
                return None
            out += from_words(text, [(s, e, c) for c, s, e in known], start)
        return out
    except Exception:
        return None


def voice_text(text, engine, voice, lang, out_mp3, rate=None):
    """Write out_mp3; return (clean_timing, timing_source)."""
    out_mp3 = Path(out_mp3)
    if engine == "edge-tts":
        audio, words = edge(text, voice, rate)
        out_mp3.write_bytes(audio)
        if words:
            return record_times(from_words(text, words)), WORD_TIMES
        raise VoiceError("edge-tts returned no word times")
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        track, spans, now = [], [], 0.0
        parts = sentences(text)
        for k, part in enumerate(parts):
            wav = Path(td) / f"{k}.wav"
            offline_wav(engine, part.strip(), voice, wav, rate)
            lead, tail, x = edges(wav)
            x = x[int(max(0, lead - 0.05) * SR): int((tail + 0.05) * SR)]
            pad = 0.15 if k == 0 else 0.0
            track += [np.zeros(int(pad * SR), "<i2"), x, np.zeros(int((0.35 if k < len(parts) - 1 else 0.25) * SR), "<i2")]
            begin = now + pad + min(lead, 0.05)
            spans.append((part, begin, begin + tail - lead))
            now += sum(len(t) for t in track[-3:]) / SR
        whole = Path(td) / "whole.wav"
        with wave.open(str(whole), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(np.concatenate(track).tobytes())
        times, source = align(whole, spans, lang), ALIGNED
        if times is None:
            times, source = [t for part, a, b in spans for t in spread(part, a, b)], MEASURED
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(whole), "-ar", "44100", "-b:a", "128k", str(out_mp3)], check=True)
    return record_times(times), source


def record_times(times):
    return [{"char": c, "start": round(a, 3), "end": round(b, 3), "coverage": 1.0} for c, a, b in times]


# ---------------------------------------------------------------- commands
def announce(engine, voice, source=None):
    print(f"free voice: {engine}:{voice}" + (f" ({source})" if source else ""), flush=True)


def cmd_takes(a):
    segs = json.loads(Path(a.batch).read_text(encoding="utf-8"))["segments"]
    only = set(a.only.split(",")) if a.only else None
    segs = [s for s in segs if not only or s["id"] in only]
    if not segs:
        raise VoiceError("no segment to voice")
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    old = {}
    for s in segs:
        p = out / f"{s['id']}.json"
        old[s["id"]] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
        if (old[s["id"]] or (out / f"{s['id']}.mp3").exists()) and (old[s["id"]] or {}).get("provider") != "free":
            raise VoiceError(f"{s['id']} already has a take that is not a free one; no take was changed. "
                             f"Move {out} away first to voice this film again for free")
    engine, voice = choose(a.lang, a.voice)
    announce(engine, voice)
    used = set()
    for s in segs:
        text = s.get("clean_text") or clean(s["text"])
        mark = hashlib.sha256(json.dumps([text, engine, voice]).encode()).hexdigest()
        if (old[s["id"]] or {}).get("digest") == mark and (out / f"{s['id']}.mp3").exists() and not only:
            print(f"{s['id']}: kept, its text has not changed")
            used.add(old[s["id"]]["timing_source"])
            continue
        tmp = out / f".{s['id']}.part.mp3"
        timing, source = voice_text(text, engine, voice, a.lang, tmp)
        tmp.replace(out / f"{s['id']}.mp3")
        (out / f"{s['id']}.json").write_text(json.dumps({
            "id": s["id"], "provider": "free", "engine": engine, "voice": voice, "clean_text": text, "clean_timing": timing,
            "clean_coverage": 1.0, "timing_source": source, "digest": mark}, ensure_ascii=False, indent=1), encoding="utf-8")
        used.add(source)
        print(f"{s['id']}: ok {len(text)} characters, {timing[-1]['end']:.1f} s", flush=True)
    print("timing: " + "; ".join(sorted(used)))


def cmd_speak(a):
    engine, voice = choose(a.lang, a.voice)
    timing, source = voice_text(Path(a.file).read_text(encoding="utf-8").strip(), engine, voice, a.lang, a.out)
    Path(a.out).with_suffix(".json").write_text(json.dumps({"engine": engine, "voice": voice, "timing_source": source,
                                                            "clean_timing": timing}, ensure_ascii=False), encoding="utf-8")
    announce(engine, voice, source)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("choose")
    s = sub.add_parser("speak")
    s.add_argument("--file", required=True); s.add_argument("--out", required=True)
    t = sub.add_parser("takes")
    t.add_argument("--batch", required=True); t.add_argument("--out-dir", required=True)
    t.add_argument("--only", help="comma-separated segment ids: voice these again")
    for p in (c, s, t):
        p.add_argument("--lang", default="zh-TW")
        p.add_argument("--voice", metavar="ENGINE[:VOICE]", help="edge-tts, say or kokoro, e.g. edge-tts:zh-TW-YunJheNeural")
    a = ap.parse_args()
    try:
        if a.cmd == "choose":
            print(":".join(choose(a.lang, a.voice)))
        else:
            (cmd_speak if a.cmd == "speak" else cmd_takes)(a)
    except VoiceError as exc:
        sys.exit(f"free_voice: {exc}")


if __name__ == "__main__":
    main()
