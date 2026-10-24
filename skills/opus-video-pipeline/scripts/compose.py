#!/usr/bin/env python3
"""Stage 7 — compose the deliverable with FFmpeg.

The render engine produces the picture. Its audio track is only a sync reference.
Pass effects separately with repeatable --sfx: full-timeline stems, starting at master t=0,
containing no duplicate narration/music. Effects are padded/trimmed, never looped. The
master plus effects becomes <out>.mix.wav; the same offset moves the entire final mix.

  1. probe        video (fps, size, duration, has audio) and master
  2. offset       if the render carries audio, cross-correlate it with the master to catch an
                  engine lead-in / drift (applied only when ≥ ½ frame and clearly detected)
  3. loudness     two-pass EBU R128 loudnorm of the master (default -14 LUFS / -1 dBTP)
  4. duration     master length is the truth: trim a long render, clone-pad a short one
  5. subtitles    burn (ASS/SRT via libass), soft (mov_text), or none
  6. encode       stream-copy video when nothing touches pixels, else x264 CRF; AAC 320k
  7. variant      optional 9:16 blur-pad cut from a 16:9 master (re-rendering is better)

Explainer mode: pass --voice narration.wav [--music bed.wav] instead of --audio. The voice is the
audio of record; the music bed (e.g. a Suno instrumental) is looped/trimmed to the voice length,
set --music-db below it, side-chain ducked under speech and faded; the mix is saved as
<out>.mix.wav and then goes through the same offset / loudness / encode steps.

Writes <out>.compose.json with every measurement and decision.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import os
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path


def need(b: str) -> None:
    if shutil.which(b) is None:
        sys.exit(f"[compose] missing dependency: {b}")


FFMPEG = os.environ.get("VIDEO_FFMPEG", "ffmpeg")


def has_libass(binary: str) -> bool:
    out = subprocess.run([binary, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return any(line.split()[1:2] == ["subtitles"] for line in out.splitlines() if len(line.split()) > 1)


def pick_ffmpeg_for_burn() -> str:
    """Homebrew's default ffmpeg 9 ships without libass; burning needs the `subtitles` filter
    (verified 2026-10-23). Fall back to ffmpeg-full when the default lacks it."""
    for cand in (FFMPEG, "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg", "/usr/local/opt/ffmpeg-full/bin/ffmpeg"):
        if shutil.which(cand) and has_libass(cand):
            return cand
    sys.exit("[compose] no ffmpeg with libass (subtitles filter) found: brew install ffmpeg-full, or set VIDEO_FFMPEG")


def ff(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", *args]
    p = subprocess.run(cmd, text=True, capture_output=True, cwd=cwd)
    if p.returncode != 0:
        sys.exit(f"[compose] ffmpeg failed:\n  {' '.join(cmd)}\n{p.stderr[-2500:]}")
    return p


def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         text=True, capture_output=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    info = {"duration": float(d["format"]["duration"]), "has_video": v is not None, "has_audio": a is not None}
    if v:
        fr = Fraction(v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1")
        info.update(width=int(v["width"]), height=int(v["height"]), fps=float(fr) if fr else 30.0,
                    vcodec=v.get("codec_name"), pix_fmt=v.get("pix_fmt"),
                    vduration=float(v.get("duration", d["format"]["duration"])))
    if a:
        info["aduration"] = float(a.get("duration", d["format"]["duration"]))
    return info


# ---------------------------------------------------------------- offset detection
def envelope(path: Path, seconds: float, rate: int = 8000, hop: int = 40):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-t", str(seconds), "-map", "0:a:0",
                          "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n = len(x) // hop
    if n == 0:
        return np.empty(0, dtype=np.float32), rate / hop
    env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    env = np.log(env)
    onset = np.maximum(np.diff(env, prepend=env[0]), 0)  # rising edges are what align
    return (onset - onset.mean()) / (onset.std() + 1e-9), rate / hop


def detect_offset(render: Path, master: Path, max_lag: float = 2.0, seconds: float = 60.0) -> dict:
    """lag > 0 → the render's audio starts LATER than the master (engine lead-in)."""
    try:
        import numpy as np
    except ImportError:
        return {"lag_sec": 0.0, "confident": False, "note": "numpy missing; offset check skipped"}
    a, hz = envelope(render, seconds)
    v, _ = envelope(master, seconds)
    n = min(len(a), len(v))
    if n < 4:
        return {"lag_sec": 0.0, "confident": False, "note": "audio too short for offset detection"}
    L = min(int(max_lag * hz), n // 2)
    a, v = a[:n], v[:n]
    scores = []
    for k in range(-L, L + 1):
        if k >= 0:
            s = float(np.dot(a[k:], v[: n - k])) / max(1, n - k)
        else:
            s = float(np.dot(a[: n + k], v[-k:])) / max(1, n + k)
        scores.append(s)
    scores = np.array(scores)
    best = int(np.argmax(scores))
    peak, med = scores[best], float(np.median(np.abs(scores)))
    return {"lag_sec": round((best - L) / hz, 4), "peak": round(float(peak), 4),
            "peak_to_median": round(float(peak / (med + 1e-9)), 2), "confident": bool(peak > 0.2 and peak > 4 * med)}


# ---------------------------------------------------------------- loudness
def loudnorm(master: Path, dst: Path, lufs: float, tp: float, lra: float = 11.0) -> dict:
    p1 = ff(["-i", str(master), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        sys.exit("[compose] could not parse loudnorm measurement")
    meas = json.loads(m.group(0))
    af = (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
          f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}"
          f":linear=true:print_format=json,aresample=48000")
    p2 = ff(["-i", str(master), "-af", af, "-c:a", "pcm_s24le", str(dst)])
    m2 = re.search(r"\{[^{}]*\"output_i\"[^{}]*\}", p2.stderr, re.S)
    res = json.loads(m2.group(0)) if m2 else {}
    return {"before_lufs": float(meas["input_i"]), "before_tp": float(meas["input_tp"]),
            "after_lufs": float(res.get("output_i", "nan")), "after_tp": float(res.get("output_tp", "nan")),
            "mode": res.get("normalization_type", "?")}


def measure_tp(path: Path) -> float:
    p = ff(["-i", str(path), "-map", "0:a:0", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\"input_tp\"\s*:\s*\"([-\d.inf]+)\"", p.stderr)
    return float(m.group(1)) if m else float("-inf")


def encode_aac(src: Path, dst: Path, filters: list[str], tp_ceiling: float | None, bitrate: str = "320k") -> dict:
    """Encode the delivery AAC with an oversampled pre-limiter, then (fallback) re-encode with less gain until
    its TRUE peak (after the codec's inter-sample overshoot, typically +0.3…2 dB) sits under the ceiling."""
    gain = 0.0
    if tp_ceiling is not None:
        # catch the rare sharp transients (page-flip SFX, plosives) with a 4x-oversampled limiter 1.5 dB under
        # the ceiling, so codec overshoot doesn't force a whole-mix trim (2026-10-24: -2.9 dB, -17.1 LUFS);
        # after dynamic loudnorm (TP <= ceiling) it acts on few blocks by at most 1.5 dB
        lim = 10 ** ((tp_ceiling - 1.5) / 20)
        filters = filters + [f"aresample=192000,alimiter=limit={lim:.4f}:attack=0.5:release=20:level=0,aresample=48000"]
    for _ in range(4):
        chain = filters + ([f"volume={gain:.2f}dB"] if gain else [])
        ff(["-i", str(src), "-af", ",".join(chain) if chain else "anull", "-c:a", "aac", "-b:a", bitrate,
            "-ar", "48000", str(dst)])
        tp = measure_tp(dst)
        if tp_ceiling is None or tp <= tp_ceiling + 0.05:
            return {"post_encode_gain_db": round(gain, 2), "encoded_tp": round(tp, 2)}
        gain -= (tp - tp_ceiling) + 0.1
    return {"post_encode_gain_db": round(gain, 2), "encoded_tp": round(tp, 2), "note": "TP loop did not converge"}


def mix_voice_bed(voice: Path, music: Path | None, dst: Path, music_db: float, duck: bool) -> None:
    vd = probe(voice)["duration"]
    if music is None:
        ff(["-i", str(voice), "-ac", "2", "-ar", "48000", "-c:a", "pcm_s24le", str(dst)])
        return
    fade = min(3.0, vd / 4)
    m = (f"[1:a]atrim=0:{vd:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
         f"volume={music_db}dB,afade=t=in:st=0:d=1.5,afade=t=out:st={max(0.0, vd - fade):.3f}:d={fade:.3f}[m]")
    v = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][sc]"
    if duck:  # bed dips ~6–10 dB while the narrator speaks, recovers in pauses
        mix = "[m][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[md];[v][md]amix=inputs=2:normalize=0:duration=first[o]"
    else:
        mix = "[sc]anullsink;[v][m]amix=inputs=2:normalize=0:duration=first[o]"
    ff(["-i", str(voice), "-stream_loop", "-1", "-i", str(music), "-filter_complex", f"{v};{m};{mix}",
        "-map", "[o]", "-t", f"{vd:.3f}", "-c:a", "pcm_s24le", str(dst)])


def mix_effects(master: Path, effects: list[Path], dst: Path, gain_db: float) -> None:
    """Add master-clock stems without changing the master duration or gain."""
    duration = probe(master)["duration"]
    inputs = ["-i", str(master)]
    chains = ["[0:a:0]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a0]"]
    for i, effect in enumerate(effects, 1):
        inputs += ["-i", str(effect)]
        chains.append(f"[{i}:a:0]asetpts=PTS-STARTPTS,"
                      f"aformat=sample_rates=48000:channel_layouts=stereo,volume={gain_db}dB,"
                      f"apad,atrim=duration={duration:.9f}[a{i}]")
    labels = "".join(f"[a{i}]" for i in range(len(effects) + 1))
    chains.append(f"{labels}amix=inputs={len(effects) + 1}:normalize=0:duration=first[o]")
    # Float PCM retains headroom until the complete mix is loudness/peak normalized.
    ff([*inputs, "-filter_complex", ";".join(chains), "-map", "[o]", "-t", f"{duration:.9f}",
        "-c:a", "pcm_f32le", str(dst)])


# ---------------------------------------------------------------- main
# SDR web delivery: tag re-encodes so players and YouTube do not guess the colour space. A filter,
# because FFmpeg 9 lets the frames' (unknown) colour properties override the -color_* output options.
BT709 = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True, type=Path, help="engine render (picture source)")
    ap.add_argument("--audio", type=Path, help="MV mode: work/master.wav (audio of record)")
    ap.add_argument("--voice", type=Path, help="explainer mode: work/narration.wav (audio of record)")
    ap.add_argument("--music", type=Path, help="explainer mode: music bed under the voice (looped/trimmed)")
    ap.add_argument("--music-db", type=float, default=-20.0, help="bed level relative to full scale before ducking")
    ap.add_argument("--no-duck", action="store_true", help="explainer mode: don't side-chain duck the bed")
    ap.add_argument("--sfx", type=Path, action="append", default=[],
                    help="repeatable effects-only stem aligned to master t=0; no narration/music")
    ap.add_argument("--sfx-db", type=float, default=0.0, help="gain applied to each SFX stem before final normalization")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--subs", type=Path, help="lyrics.ass or lyrics.srt")
    ap.add_argument("--subs-mode", choices=["burn", "soft", "none"], default="none")
    ap.add_argument("--fonts-dir", type=Path, help="extra font folder for libass (burn mode)")
    ap.add_argument("--lufs", type=float, default=-14.0, help="integrated loudness target (YouTube/Spotify ≈ -14)")
    ap.add_argument("--tp", type=float, default=-1.0, help="true-peak ceiling dBTP")
    ap.add_argument("--no-normalize", action="store_true", help="keep Suno's loudness untouched")
    ap.add_argument("--offset", default="auto", help="'auto', '0', or seconds the render's picture lags the master")
    ap.add_argument("--crf", type=int, default=16, help="x264 CRF when the picture must be re-encoded (subs burn/vertical)")
    ap.add_argument("--preset", default="slow")
    ap.add_argument("--vertical", type=Path, help="also write a 1080x1920 blur-pad variant here")
    args = ap.parse_args()

    need("ffmpeg"); need("ffprobe")
    if bool(args.audio) == bool(args.voice):
        sys.exit("[compose] pass exactly one of --audio (MV mode) or --voice (explainer mode)")
    if not math.isfinite(args.sfx_db):
        ap.error("--sfx-db must be finite")
    if args.music and not args.voice:
        ap.error("--music requires --voice")
    video, out = args.video.resolve(), args.out.resolve()
    effects = [p.resolve() for p in args.sfx]
    # Reject destructive aliases before creating any output or intermediate file.
    sources = [video, (args.voice or args.audio).resolve(), *effects]
    if args.music:
        sources.append(args.music.resolve())
    destinations = [out, out.with_suffix(".compose.json")]
    if args.voice or effects:
        destinations.append(out.with_suffix(".mix.wav"))
    if args.vertical:
        destinations.append(args.vertical.resolve())
    if len(set(destinations)) != len(destinations) or set(sources) & set(destinations):
        ap.error("output paths must be distinct from each other and all inputs")
    for effect in effects:
        if not effect.is_file() or not probe(effect)["has_audio"]:
            ap.error(f"SFX input has no readable audio: {effect}")
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.voice:
        audio = out.with_suffix(".mix.wav")
        mix_voice_bed(args.voice.resolve(), args.music.resolve() if args.music else None, audio,
                      args.music_db, not args.no_duck)
    else:
        audio = args.audio.resolve()
    vi, ai = probe(video), probe(audio)
    if not vi["has_video"]:
        sys.exit("[compose] --video has no video stream")
    fps = vi["fps"]
    frame = 1.0 / fps
    report: dict = {"video": str(video), "audio_of_record": str(audio), "mode": "explainer" if args.voice else "mv",
                    "video_info": vi, "audio_info": ai, "actions": []}
    if args.voice:
        report["actions"].append(f"mixed voice + {'ducked ' if not args.no_duck else ''}music bed at {args.music_db} dB → {audio.name}"
                                 if args.music else "voice only (no music bed)")

    # 2. offset
    lag = 0.0
    if args.offset == "auto":
        if vi["has_audio"]:
            det = detect_offset(video, audio)
            report["offset_detection"] = det
            if det["confident"] and abs(det["lag_sec"]) >= 0.5 * frame:
                lag = det["lag_sec"]
                report["actions"].append(f"render audio is offset {lag:+.3f}s vs master; shifting master to match picture")
            elif not det["confident"]:
                report["actions"].append("offset check inconclusive; assuming render starts at master t=0")
        else:
            report["actions"].append("render has no audio; assuming it starts at master t=0")
    else:
        lag = float(args.offset)
        if lag:
            report["actions"].append(f"manual offset {lag:+.3f}s")

    report["applied_offset_sec"] = lag
    if not math.isfinite(lag) or ai["duration"] + lag <= 0:
        ap.error("offset must be finite and leave a positive output duration")
    report["timing_source"] = str((args.voice or args.audio).resolve())
    report["sfx"] = [{"path": str(p), "gain_db": args.sfx_db, "clock": "master"} for p in effects]

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        if effects:
            mixed = out.with_suffix(".mix.wav")
            # Voice mode already owns .mix.wav; read a temporary copy while replacing it.
            base = audio
            if audio == mixed:
                base = tdir / "voice_bed.wav"
                shutil.copyfile(audio, base)
            mix_effects(base, effects, mixed, args.sfx_db)
            audio = mixed
            report["audio_of_record"] = str(audio)
            report["audio_info"] = probe(audio)
            report["actions"].append(f"mixed {len(effects)} effects-only stem(s) at {args.sfx_db} dB")
        if vi["has_audio"]:
            report["actions"].append("engine audio used only for sync; export desired effects separately with --sfx")
        # 3. loudness
        a_src = audio
        if not args.no_normalize:
            a_src = tdir / "master_norm.wav"
            report["loudness"] = loudnorm(audio, a_src, args.lufs, args.tp)
            report["actions"].append(f"loudnorm {report['loudness']['before_lufs']:.1f} → {report['loudness']['after_lufs']:.1f} LUFS ({report['loudness']['mode']})")

        # audio filter for offset: picture lags master by `lag` → delay audio by lag (or trim if negative)
        a_filters = []
        if lag > 0:
            ms = int(round(lag * 1000))
            a_filters.append(f"adelay={ms}|{ms}")
        elif lag < 0:
            a_filters.append(f"atrim=start={-lag},asetpts=PTS-STARTPTS")
        target = ai["duration"] + lag  # picture timeline length that holds the whole song

        # 4. duration
        v_dur = vi.get("vduration", vi["duration"])
        diff = target - v_dur
        v_filters = []
        if abs(diff) > 1.0:
            print(f"[compose] WARNING: render is {v_dur:.2f}s but the song needs {target:.2f}s ({diff:+.2f}s). "
                  "Re-render at the right duration if this is more than an end-card.")
        if diff > 0.5 * frame:
            v_filters.append(f"tpad=stop_mode=clone:stop_duration={diff:.4f}")
            report["actions"].append(f"render short by {diff:.3f}s → cloned last frame")
        elif diff < -0.5 * frame:
            report["actions"].append(f"render long by {-diff:.3f}s → trimmed")

        # 5. subtitles
        sub_input: list[str] = []
        sub_maps: list[str] = []
        if args.subs and args.subs_mode != "none":
            if not args.subs.exists():
                sys.exit(f"[compose] subtitles not found: {args.subs}")
            if args.subs_mode == "burn":
                global FFMPEG
                FFMPEG = pick_ffmpeg_for_burn()
                report["actions"].append(f"burn uses {FFMPEG}")
                local = tdir / ("subs" + args.subs.suffix.lower())
                shutil.copy(args.subs, local)  # run in tdir so the filter path needs no escaping
                fd = ""
                if args.fonts_dir:
                    shutil.copytree(args.fonts_dir, tdir / "fonts", dirs_exist_ok=True)
                    fd = ":fontsdir=fonts"
                v_filters.append(f"subtitles={local.name}{fd}")
                report["actions"].append(f"burned subtitles from {args.subs.name}")
            else:
                sub_input = ["-i", str(args.subs.resolve())]
                sub_maps = ["-map", "2:s:0", "-c:s", "mov_text", "-metadata:s:s:0", "title=Lyrics"]
                report["actions"].append(f"soft subtitles (mov_text) from {args.subs.name}")

        # 6. encode — audio first (true-peak safe), then mux with the video
        m4a = tdir / "audio.m4a"
        enc = encode_aac(a_src, m4a, a_filters, None if args.no_normalize else args.tp)
        report["audio_encode"] = enc
        if enc["post_encode_gain_db"]:
            report["actions"].append(f"AAC overshoot: trimmed {enc['post_encode_gain_db']} dB to keep TP ≤ {args.tp} dBTP")
        cmd = ["-i", str(video), "-i", str(m4a), *sub_input, "-map", "0:v:0", "-map", "1:a:0", *sub_maps]
        if v_filters:
            cmd += ["-vf", ",".join([*v_filters, BT709]), "-c:v", "libx264", "-crf", str(args.crf), "-preset", args.preset,
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", f"{fps:.6g}"]
        else:
            cmd += ["-c:v", "copy"]
            report["actions"].append("video stream-copied (no re-encode)")
        cmd += ["-c:a", "copy", "-t", f"{target:.4f}", "-movflags", "+faststart", str(out)]
        ff(cmd, cwd=tdir)

    # 7. vertical variant
    if args.vertical:
        if vi["width"] <= vi["height"]:
            print("[compose] --vertical skipped: render is already portrait/square")
        else:
            vf = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:2[bg];"
                  f"[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{BT709}")
            ff(["-i", str(out), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
                "-crf", str(args.crf), "-preset", args.preset, "-pix_fmt", "yuv420p", "-c:a", "copy",
                "-movflags", "+faststart", str(args.vertical.resolve())])
            report["actions"].append(f"vertical blur-pad variant → {args.vertical}")

    fo = probe(out)
    report["output"] = {"path": str(out), **fo}
    rep_path = out.with_suffix(".compose.json")
    rep_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"[compose] → {out}  ({fo['duration']:.2f}s, {fo.get('width')}x{fo.get('height')} @ {fo.get('fps', 0):.3g} fps)")
    for a in report["actions"]:
        print(f"           · {a}")


if __name__ == "__main__":
    main()
