"""Assemble the ElevenLabs Music acts into one bed (work/bed-el.wav) on the film clock.

act1 0 → R3, act2 R3 → R6, act3 R6 → end; 1.5 s equal-power crossfades centred on the round-card
wipes; talk spans 7 dB under the page-flip and round-card spans (the voice ducks the bed elsewhere anyway);
3 s fade at the end. Reports tempo, loudness and whether speech-like content (vocals) is detected.
"""
import json
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

from script_io import ROOT

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def main():
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    sec = {s["id"]: s for s in tl["sections"]}
    total = tl["total_f"] / 30
    cuts = [0.0, sec["R3"]["start"], sec["R6"]["start"], total]
    # extend_act.py writes act<k>-ext.wav (bars repeated) when an act must cover a longer span
    src = [ROOT / f"work/music/act{k}-ext.wav" if (ROOT / f"work/music/act{k}-ext.wav").exists()
           else ROOT / f"work/music/act{k}.mp3" for k in (1, 2, 3)]
    acts = [load(p) for p in src]
    # if the film grew after the music was composed, slow an act slightly (pitch kept) to cover its span
    for k in range(3):
        need = (cuts[k + 1] - cuts[k]) + (0.75 if k else 0) + (0.75 if k < 2 else 0) + 0.05
        have = len(acts[k]) / SR
        if have < need:
            ratio = have / need
            assert ratio > 0.97, f"act{k + 1} too short ({have:.1f}s for {need:.1f}s); compose a longer act"
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src[k]), "-af", f"atempo={ratio:.5f}",
                                  "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            acts[k] = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
            print(f"act{k + 1}: stretched {have:.2f}s -> {len(acts[k]) / SR:.2f}s (atempo {ratio:.4f})")
    n = int(round(total * SR))
    bed = np.zeros((n, 2))
    xf = int(1.5 * SR)
    for k, act in enumerate(acts):
        a = int(cuts[k] * SR) - (xf // 2 if k else 0)
        b = int(cuts[k + 1] * SR) + (xf // 2 if k < 2 else 0)
        seg = act[: b - a]
        if len(seg) < b - a:
            seg = np.pad(seg, ((0, b - a - len(seg)), (0, 0)))
        g = np.ones(len(seg))
        if k:
            g[:xf] = np.sin(np.linspace(0, np.pi / 2, xf)) ** 1
        if k < 2:
            g[-xf:] = np.cos(np.linspace(0, np.pi / 2, xf))
        bed[a:b] += seg * g[:, None]
    # level automation: lift during flips and round cards
    lvl = np.full(n, 10 ** (-7 / 20))
    for s in tl["sections"]:
        if s["type"] == "flip" or s["id"].startswith("R"):
            lvl[int(s["start"] * SR):int((s["start"] + s["dur"]) * SR)] = 1.0
    lvl = signal.lfilter([1 - 0.99995], [1, -0.99995], lvl)
    bed *= lvl[:, None]
    fade = int(3 * SR)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    bed = bed / np.max(np.abs(bed)) * 0.7
    sf.write(ROOT / "work/bed-el.wav", bed, SR, subtype="PCM_24")
    report = {}
    import sys
    if "--no-analysis" in sys.argv:
        print("bed-el.wav written"); return
    import librosa
    for k, act in enumerate(acts, 1):
        y = librosa.resample(act.mean(1).astype(np.float32), orig_sr=SR, target_sr=22050)
        tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=22050)[0])[0])
        rms = librosa.feature.rms(y=y)[0]
        report[f"act{k}"] = {"seconds": round(len(act) / SR, 1), "tempo_bpm": round(tempo, 1),
                             "rms_db_p10_p90": [round(float(20 * np.log10(np.percentile(rms, q) + 1e-9)), 1) for q in (10, 90)]}
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    for k, act in enumerate(acts, 1):
        y16 = librosa.resample(act.mean(1).astype(np.float32), orig_sr=SR, target_sr=16000)
        segs, info = model.transcribe(y16, vad_filter=True)
        words = [s for s in segs if s.no_speech_prob < 0.5 and len(s.text.strip()) > 2]
        report[f"act{k}"]["speechlike_segments"] = [s.text.strip()[:40] for s in words][:5]
    (ROOT / "work/music/bed-el-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
