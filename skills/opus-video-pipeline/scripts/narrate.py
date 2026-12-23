#!/usr/bin/env python3
"""Explainer mode, Stage N — turn an approved SCRIPT.md into the narration master clock.

For educational videos the VOICE is the timeline: narration is generated and measured before any
visual exists, and every scene is built to the duration the voice actually took.

Outputs (in --work):
  vo/<scene>.wav        one clip per scene (48 kHz mono)
  narration.wav         lead-in + scenes separated by gaps + tail (the audio of record for voice)
  scenes.json           per scene: audio_start/audio_end (speech) and span_start/span_end
                        (tiles 0 → total; build each visual scene to exactly its span)
  captions.srt/.json    sentence-level captions estimated inside each scene's speech
  narration_text.txt    sentences tagged [S01]… — feed to align_lyrics.py for word-level timing

Voice backends (demo tier is free; a paid final voice goes through cmd — references/audio.md):
  free       no key needed: edge-tts, else the best offline voice here (free_voice.py), with word times where the
             service gives them. The default on a computer without macOS `say`
  say        macOS built-in, offline. zh-TW: Meijia; en: Samantha (install Enhanced voices in
             System Settings → Accessibility → Spoken Content for better quality)
  edge-tts   pip install edge-tts. Free, online (Microsoft Edge read-aloud). Best zh-TW voices:
             zh-TW-HsiaoChenNeural, zh-TW-HsiaoYuNeural, zh-TW-YunJheNeural. Unofficial service.
  cmd        any local model or explicitly chosen API via a shell template, e.g. BreezyVoice /
             VoxCPM / mlx-audio / sherpa-onnx, or ElevenLabs for an approved final. Placeholders: {text_file} {text} {out} {voice}
             --cmd-template 'my-tts --in {text_file} --voice {voice} --out {out}'

SCRIPT.md format — one "## <id> | <title>" heading per scene; the narration is the text after a
"NARRATION:" line (until VISUAL:/ON-SCREEN:/NOTES: or the next heading). Without a NARRATION:
marker, all non-empty lines that are not blockquotes (> notes) are narration.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import free_voice  # noqa: E402

CJK = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]")
SENT_END = re.compile(r"(?<=[。！？!?；;])\s*|(?<=[.])\s+(?=[A-Z0-9\"“(])")
DEFAULT_VOICE = {
    "say": {"zh": "Meijia", "en": "Samantha", "ja": "Kyoko"},
    "edge-tts": {"zh": "zh-TW-HsiaoChenNeural", "en": "en-US-AriaNeural", "ja": "ja-JP-NanamiNeural"},
}


# ---------------------------------------------------------------- script parsing
def parse_script(path: Path) -> list[dict]:
    scenes, cur = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"^\s*##\s+([^\s|—–-]+)\s*(?:[|—–-]\s*(.*))?$", raw)
        if h:
            cur = {"id": h.group(1).strip(), "title": (h.group(2) or "").strip(), "lines": [], "mode": None}
            scenes.append(cur)
            continue
        if cur is None:
            continue
        tag = re.match(r"^\s*(NARRATION|VISUAL|ON-SCREEN|NOTES)\s*:\s*(.*)$", raw, re.I)
        if tag:
            cur["mode"] = tag.group(1).upper()
            rest = tag.group(2).strip()
            if cur["mode"] == "NARRATION" and rest:
                cur["lines"].append(rest)
            cur["explicit"] = True
            continue
        line = raw.strip()
        if not line or line.startswith(">"):
            continue
        if cur.get("explicit"):
            if cur["mode"] == "NARRATION":
                cur["lines"].append(line)
        else:
            cur["lines"].append(line)
    out = []
    for s in scenes:
        text = " ".join(s["lines"]).strip()
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"(?<=[\u4e00-\u9fff，。！？、；：」』）])\s+(?=[\u4e00-\u9fff「『（])", "", text)  # no spaces inside CJK prose
        if text:
            out.append({"id": s["id"], "title": s["title"], "text": text})
    if not out:
        sys.exit(f"[narrate] no scenes with narration found in {path}")
    return out


def lang_of(text: str, forced: str | None) -> str:
    if forced:
        return forced.split("-")[0].lower()
    return "zh" if len(CJK.findall(text)) > 0.3 * max(1, len(text.replace(" ", ""))) else "en"


def weight(s: str) -> float:
    """Speech-time weight: CJK characters ≈ 1, Latin ≈ 0.38 per letter, pauses for punctuation."""
    w = len(CJK.findall(s)) + 0.38 * len(re.findall(r"[A-Za-z0-9]", s))
    w += 0.6 * len(re.findall(r"[，,、：:]", s)) + 0.9 * len(re.findall(r"[。.!?！？；;]", s))
    return max(w, 1.0)


def estimate_sec(text: str, lang: str) -> float:
    return weight(text) / (4.6 if lang == "zh" else 13.5)  # ≈ 4.6 CJK chars/s, ≈ 2.6 words/s


# ---------------------------------------------------------------- synthesis
def ffprobe_dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         text=True, capture_output=True, check=True).stdout.strip()
    return float(out)


def to_wav(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst)],
                   check=True)


def free_choice(lang: str, voice: str | None) -> tuple[str, str]:
    """(engine, voice) for --engine free; one voice for every scene."""
    try:
        return free_voice.choose(lang, voice if voice and ":" in voice else f"edge-tts:{voice}" if voice else None)
    except free_voice.VoiceError as exc:
        sys.exit(f"[narrate] {exc}")


def synth(engine: str, text: str, voice: str, rate: str | None, out_wav: Path, tmp: Path, cmd_template: str | None) -> None:
    tf = tmp / "text.txt"
    tf.write_text(text, encoding="utf-8")
    if engine == "say":
        if shutil.which("say") is None:
            sys.exit("[narrate] `say` is macOS-only — use --engine edge-tts or --engine cmd")
        raw = tmp / "say.aiff"
        cmd = ["say", "-v", voice, "-o", str(raw), "-f", str(tf)]
        if rate:
            cmd[1:1] = ["-r", rate]
        subprocess.run(cmd, check=True)
    elif engine == "edge-tts":
        # venv not activated → its bin/ isn't on PATH; look next to this interpreter too
        exe = shutil.which("edge-tts") or shutil.which("edge-tts", path=str(Path(sys.executable).parent))
        if exe is None:
            sys.exit("[narrate] edge-tts not installed: pip install edge-tts")
        raw = tmp / "edge.mp3"
        cmd = [exe, "--voice", voice, "--file", str(tf), "--write-media", str(raw)]
        if rate:
            cmd.append(f"--rate={rate}")
        subprocess.run(cmd, check=True, capture_output=True)
    else:
        if not cmd_template:
            sys.exit("[narrate] --engine cmd needs --cmd-template")
        raw = tmp / "cmd_out.wav"
        cmd = cmd_template.format(text_file=shlex.quote(str(tf)), text=shlex.quote(text),
                                  out=shlex.quote(str(raw)), voice=shlex.quote(voice or ""))
        subprocess.run(cmd, shell=True, check=True)
        if not raw.exists():
            sys.exit(f"[narrate] command produced no file at {{out}}: {cmd}")
    to_wav(raw, out_wav)


# ---------------------------------------------------------------- captions
def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in SENT_END.split(text) if p and p.strip()]
    merged: list[str] = []
    for p in parts:  # keep captions readable: merge fragments, split very long ones at commas
        if merged and weight(merged[-1]) < 6:
            merged[-1] = (merged[-1] + ("" if CJK.search(p[:1] or "") else " ") + p).strip()
        else:
            merged.append(p)
    out = []
    for p in merged:
        if weight(p) > 28:
            chunks = re.split(r"(?<=[，,、；;])", p)   # zero-width: the space after an ASCII comma stays with the next chunk
            buf = ""
            for c in chunks:
                if buf and weight(buf + c) > 24:
                    out.append(buf.strip()); buf = c
                else:
                    buf += c
            if buf.strip():
                out.append(buf.strip())
        else:
            out.append(p)
    return out


def ts(t: float) -> str:
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


# ---------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True, type=Path, help="approved SCRIPT.md")
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--engine", choices=["say", "edge-tts", "free", "cmd"],
                    default="say" if shutil.which("say") else "free")
    ap.add_argument("--voice", help="voice id (default per engine and language)")
    ap.add_argument("--rate", help="say: words/min (e.g. 185); edge-tts: e.g. +5%%")
    ap.add_argument("--lang", help="force language (zh-TW, en, ja…); default auto-detect per script")
    ap.add_argument("--cmd-template", help="for --engine cmd; placeholders {text_file} {text} {out} {voice}")
    ap.add_argument("--lead-in", type=float, default=0.6, help="silence before the first scene (s)")
    ap.add_argument("--gap", type=float, default=0.45, help="silence between scenes (s)")
    ap.add_argument("--tail", type=float, default=1.2, help="silence after the last scene (s)")
    ap.add_argument("--scene", action="append", help="re-synthesise only these scene ids (repeatable)")
    ap.add_argument("--dry-run", action="store_true", help="estimate durations only")
    args = ap.parse_args()

    scenes = parse_script(args.script)
    for s in scenes:  # per-scene language: mixed-language scripts get the right rate and voice
        s["lang"] = lang_of(s["text"], args.lang)
    lang = max({s["lang"] for s in scenes}, key=lambda L: sum(weight(s["text"]) for s in scenes if s["lang"] == L))
    if args.dry_run:
        tot = args.lead_in + args.tail + args.gap * (len(scenes) - 1)
        for s in scenes:
            e = estimate_sec(s["text"], s["lang"]); tot += e
            print(f"  {s['id']:<6} {s['lang']} ~{e:5.1f}s  {s['text'][:50]}")
        print(f"[narrate] {len(scenes)} scenes, estimated total ≈ {tot:.0f}s ({tot / 60:.1f} min), lang {lang}")
        return

    for b in ("ffmpeg", "ffprobe"):
        if shutil.which(b) is None:
            sys.exit(f"[narrate] missing {b}")
    if args.engine == "say" and not args.voice:   # a Mac may lack the usual voice of a language
        for L, name in DEFAULT_VOICE["say"].items():
            DEFAULT_VOICE["say"][L] = name if free_voice.say_voice(L, name) else free_voice.say_voice(L) or name
    free = None
    if args.engine == "free":
        free = free_choice(args.lang or {"zh": "zh-TW"}.get(lang, lang), args.voice)
        args.voice = args.voice or free[1]
        print(f"[narrate] free voice: {free[0]}:{free[1]}")
    voice = args.voice or DEFAULT_VOICE.get(args.engine, {}).get(lang, "")
    if args.voice is None and len({s["lang"] for s in scenes}) > 1 and args.engine != "cmd":
        print("[narrate] mixed languages: each scene uses its language's default voice (pass --voice to force one)")
    vo = args.work / "vo"
    vo.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for s in scenes:
            wav = vo / f"{s['id']}.wav"
            if args.scene and s["id"] not in args.scene and wav.exists():
                continue
            v = args.voice or DEFAULT_VOICE.get(args.engine, {}).get(s["lang"], voice)
            print(f"[narrate] {s['id']} [{s['lang']}] ({args.engine}:{v or 'custom'}) …")
            times = vo / f"{s['id']}.times.json"
            times.unlink(missing_ok=True)
            if free:
                try:
                    timing, source = free_voice.voice_text(s["text"], *free, args.lang or s["lang"], tmp / "free.mp3", args.rate)
                except free_voice.VoiceError as exc:
                    sys.exit(f"[narrate] {s['id']}: {exc}")
                to_wav(tmp / "free.mp3", wav)
                times.write_text(json.dumps({"timing_source": source, "clean_timing": timing}, ensure_ascii=False), encoding="utf-8")
                continue
            synth(args.engine, s["text"], v, args.rate, wav, tmp, args.cmd_template)

        # assemble narration.wav with exact silences
        t, timing = args.lead_in, []
        sil = lambda d: f"anullsrc=r=48000:cl=mono:d={d:.3f}"
        inputs = ["-f", "lavfi", "-i", sil(max(args.lead_in, 0.001))]
        for k, s in enumerate(scenes):
            d = ffprobe_dur(vo / f"{s['id']}.wav")
            timing.append({"id": s["id"], "title": s["title"], "text": s["text"],
                           "audio_start": round(t, 3), "audio_end": round(t + d, 3), "speech_sec": round(d, 3)})
            inputs += ["-i", str(vo / f"{s['id']}.wav")]
            t += d
            gap = args.gap if k < len(scenes) - 1 else args.tail
            inputs += ["-f", "lavfi", "-i", sil(max(gap, 0.001))]
            t += gap
        n = sum(1 for x in inputs if x == "-i")
        filt = "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[a]",
                        "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(args.work / "narration.wav")], check=True)
    total = ffprobe_dur(args.work / "narration.wav")

    # spans tile the whole timeline: boundaries sit in the middle of each gap
    for k, s in enumerate(timing):
        s["span_start"] = 0.0 if k == 0 else round((timing[k - 1]["audio_end"] + s["audio_start"]) / 2, 3)
    for k, s in enumerate(timing):
        s["span_end"] = round(total, 3) if k == len(timing) - 1 else timing[k + 1]["span_start"]
        s["span_sec"] = round(s["span_end"] - s["span_start"], 3)

    caps, lines = [], []
    for s in timing:
        sents = split_sentences(s["text"])
        ws = [weight(x) for x in sents]
        a, dur, acc = s["audio_start"], s["speech_sec"], 0.0
        lines.append(f"[{s['id']}]")
        measured = args.work / "vo" / f"{s['id']}.times.json"   # --engine free: captions start on the spoken word
        if measured.is_file():
            chars = json.loads(measured.read_text(encoding="utf-8"))["clean_timing"]
            spelled, at = "".join(c["char"] for c in chars), 0
            if spelled == s["text"]:
                for x in sents:
                    at = spelled.index(x, at) if x in spelled[at:] else at
                    span = chars[at:at + len(x)]
                    at += len(x)
                    caps.append({"scene": s["id"], "text": x, "start": round(a + span[0]["start"], 3),
                                 "end": round(min(a + span[-1]["end"], a + dur), 3)})
                    lines.append(x)
                continue
        for x, w in zip(sents, ws):
            st = a + dur * acc / sum(ws); acc += w
            caps.append({"scene": s["id"], "text": x, "start": round(st, 3), "end": round(a + dur * acc / sum(ws), 3)})
            lines.append(x)
    (args.work / "scenes.json").write_text(json.dumps({"schema": "opus-video-pipeline/scenes@1", "lang": lang,
        "engine": args.engine, "voice": voice, "duration_sec": round(total, 3), "scenes": timing},
        indent=1, ensure_ascii=False), encoding="utf-8")
    (args.work / "captions.json").write_text(json.dumps({"lines": caps}, indent=1, ensure_ascii=False), encoding="utf-8")
    (args.work / "captions.srt").write_text("\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n"
                                                      for i, c in enumerate(caps, 1)), encoding="utf-8")
    (args.work / "narration_text.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if free:
        used = sorted({json.loads(p.read_text(encoding="utf-8"))["timing_source"] for p in vo.glob("*.times.json")})
        print(f"[narrate] caption times: {'; '.join(used)}")
    print(f"[narrate] narration.wav {total:.2f}s ({total / 60:.1f} min), {len(timing)} scenes, {len(caps)} captions")
    for s in timing:
        print(f"   {s['id']:<6} span {s['span_start']:7.2f}–{s['span_end']:7.2f}  speech {s['speech_sec']:5.1f}s  {s['title'][:30]}")


if __name__ == "__main__":
    main()
