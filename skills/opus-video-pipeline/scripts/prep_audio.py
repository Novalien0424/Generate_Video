#!/usr/bin/env python3
"""Stage 1 — prepare the song for analysis and final mux.

Inputs : the Suno export (wav/mp3/m4a/flac), optional stems folder.
Outputs: <work>/master.wav      48 kHz / 24-bit stereo, untouched loudness (the audio of record)
         <work>/vocals.wav      lead vocal stem (copied from Suno stems, or separated) — optional
         <work>/drums.wav       drum stem if one was supplied — optional, improves beat tracking
         <work>/audio_info.json duration, sample rate, channels, integrated loudness, sources

Only ffmpeg/ffprobe are required. Stem separation (--separate) needs `audio-separator`
(pip install "audio-separator[cpu]" or "[gpu]"). Prefer Suno's own stems when you have them:
they are cleaner than any separation model.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AUDIO_EXT = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg", ".aiff", ".aif"}


def run(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def need(binary: str) -> None:
    if shutil.which(binary) is None:
        sys.exit(f"[prep_audio] missing dependency: {binary} is not on PATH")


def probe(path: Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout
    data = json.loads(out)
    audio = next((s for s in data["streams"] if s.get("codec_type") == "audio"), None)
    if audio is None:
        sys.exit(f"[prep_audio] no audio stream in {path}")
    return {
        "duration_sec": float(data["format"]["duration"]),
        "sample_rate": int(audio.get("sample_rate", 0)),
        "channels": int(audio.get("channels", 0)),
        "codec": audio.get("codec_name"),
    }


def measure_loudness(path: Path) -> dict:
    """Integrated loudness / true peak via ffmpeg's loudnorm analysis pass."""
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
        text=True, capture_output=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.S)
    if not m:
        return {}
    d = json.loads(m.group(0))
    return {"integrated_lufs": float(d["input_i"]), "true_peak_dbtp": float(d["input_tp"]),
            "lra": float(d["input_lra"])}


def to_master(src: Path, dst: Path, sr: int) -> None:
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
         "-vn", "-ac", "2", "-ar", str(sr), "-c:a", "pcm_s24le", str(dst)])


def pick_stem(stems_dir: Path, kind: str) -> Path | None:
    """Find a stem by name. Suno names stems like 'Vocals', 'Backing Vocals', 'Drums'."""
    files = [p for p in stems_dir.iterdir() if p.suffix.lower() in AUDIO_EXT]
    if kind == "vocals":
        lead = [p for p in files if "vocal" in p.stem.lower() and not re.search(r"back|bgv|harmon|instrumental", p.stem.lower())]
        anyv = [p for p in files if "vocal" in p.stem.lower() and "instrumental" not in p.stem.lower()]
        return (lead or anyv or [None])[0]
    if kind == "drums":
        hit = [p for p in files if re.search(r"drum|percussion|beat", p.stem.lower())]
        return (hit or [None])[0]
    return None


def separate_vocals(master: Path, work: Path, model: str | None) -> Path | None:
    # venv not activated → its bin/ isn't on PATH; look next to this interpreter too
    exe = shutil.which("audio-separator") or shutil.which("audio-separator", path=str(Path(sys.executable).parent))
    if exe is None:
        print("[prep_audio] --separate requested but `audio-separator` is not installed; skipping.\n"
              "             pip install \"audio-separator[cpu]\"  (or [gpu])", file=sys.stderr)
        return None
    out_dir = work / "separation"
    out_dir.mkdir(exist_ok=True)
    cmd = [exe, str(master), "--output_dir", str(out_dir), "--output_format", "WAV"]
    if model:
        cmd += ["--model_filename", model]
    print("[prep_audio] separating vocals (first run downloads a model)…")
    subprocess.run(cmd, check=True)
    cands = sorted(p for p in out_dir.glob("*.wav") if "vocal" in p.stem.lower() and "instrumental" not in p.stem.lower())
    return cands[0] if cands else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, type=Path, help="Suno song export (wav preferred)")
    ap.add_argument("--work", required=True, type=Path, help="project work/ directory")
    ap.add_argument("--stems", type=Path, help="folder with Suno stems (optional)")
    ap.add_argument("--separate", action="store_true", help="separate vocals if no vocal stem was supplied")
    ap.add_argument("--separator-model", help="audio-separator --model_filename (default: tool default)")
    ap.add_argument("--sr", type=int, default=48000, help="master sample rate (default 48000, video standard)")
    args = ap.parse_args()

    need("ffmpeg"); need("ffprobe")
    if not args.input.exists():
        sys.exit(f"[prep_audio] input not found: {args.input}")
    args.work.mkdir(parents=True, exist_ok=True)

    src_info = probe(args.input)
    if src_info["codec"] in {"mp3", "aac", "vorbis", "opus"}:
        print(f"[prep_audio] note: source is lossy ({src_info['codec']}). Download the WAV from Suno if your plan allows it.")

    master = args.work / "master.wav"
    to_master(args.input, master, args.sr)
    info = {"source": str(args.input), "source_info": src_info, "master": str(master), **probe(master)}
    info["loudness"] = measure_loudness(master)

    vocals = drums = None
    if args.stems and args.stems.is_dir():
        v, d = pick_stem(args.stems, "vocals"), pick_stem(args.stems, "drums")
        if v:
            vocals = args.work / "vocals.wav"; to_master(v, vocals, args.sr)
            info["vocals_source"] = f"suno-stem:{v.name}"
        if d:
            drums = args.work / "drums.wav"; to_master(d, drums, args.sr)
            info["drums_source"] = f"suno-stem:{d.name}"
    if vocals is None and args.separate:
        sep = separate_vocals(master, args.work, args.separator_model)
        if sep:
            vocals = args.work / "vocals.wav"; to_master(sep, vocals, args.sr)
            info["vocals_source"] = f"audio-separator:{sep.name}"

    info["vocals"] = str(vocals) if vocals else None
    info["drums"] = str(drums) if drums else None

    # Stems must line up with the mix; a length mismatch usually means a wrong file.
    for key in ("vocals", "drums"):
        if info[key]:
            dur = probe(Path(info[key]))["duration_sec"]
            if abs(dur - info["duration_sec"]) > 0.25:
                print(f"[prep_audio] WARNING: {key} stem is {dur:.2f}s but master is {info['duration_sec']:.2f}s — check it is from the same take.")

    (args.work / "audio_info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
    lo = info["loudness"]
    print(f"[prep_audio] master.wav {info['duration_sec']:.2f}s @ {info['sample_rate']} Hz"
          + (f", {lo['integrated_lufs']:.1f} LUFS, TP {lo['true_peak_dbtp']:.1f} dBTP" if lo else ""))
    print(f"[prep_audio] vocals: {info['vocals_source'] if vocals else 'none'} | drums: {info.get('drums_source', 'none')}")


if __name__ == "__main__":
    main()
