"""Lengthen an ElevenLabs Music act without re-generating it: repeat a whole number of bars (beat-tracked)
once, with short equal-power seams, until the act covers its span on the film clock. Writes
work/music/act<k>-ext.wav, which bed_el.py prefers over act<k>.mp3. Usage: extend_act.py 3"""
import json, subprocess, sys
import numpy as np, librosa, soundfile as sf
from script_io import ROOT

SR = 48000


def main(k):
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    sec = {s["id"]: s for s in tl["sections"]}
    total = tl["total_f"] / 30
    cuts = [0.0, sec["R3"]["start"], sec["R6"]["start"], total]
    need = (cuts[k] - cuts[k - 1]) + (0.75 if k > 1 else 0) + (0.75 if k < 3 else 0) + 1.0
    src = ROOT / f"work/music/act{k}.mp3"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    have = len(y) / SR
    if have >= need:
        print(f"act{k}: {have:.1f}s already covers {need:.1f}s"); return
    mono = librosa.resample(y.mean(1).astype(np.float32), orig_sr=SR, target_sr=22050)
    tempo, beats = librosa.beat.beat_track(y=mono, sr=22050, units="time")
    tempo = float(np.atleast_1d(tempo)[0])
    bar = 4 * 60 / tempo
    bars = 4 * int(np.ceil((need - have) / bar / 4))  # whole 4-bar phrases
    # loop starts on a beat ~16 bars in (past the intro), spans whole bars of tracked beats
    i0 = int(np.searchsorted(beats, 16 * bar))
    i1 = i0 + 4 * bars
    assert i1 < len(beats) - 8, "act too short to loop that many bars"
    a, b = int(beats[i0] * SR), int(beats[i1] * SR)
    seam = int(0.06 * SR)
    fade = np.sqrt(np.linspace(0, 1, seam))[:, None]
    head, loop, tail = y[:b], y[a:b].copy(), y[b:]
    # one equal-power seam where the loop starts (the original would have continued at b);
    # the loop ends at sample b and the tail starts at b, so that join is already continuous
    loop[:seam] = loop[:seam] * fade + y[b:b + seam] * fade[::-1]
    out = np.concatenate([head, loop, tail])
    dst = ROOT / f"work/music/act{k}-ext.wav"
    sf.write(dst, out.astype(np.float32), SR, subtype="FLOAT")
    print(f"act{k}: tempo {tempo:.1f} BPM, repeated {bars} bars ({(b - a) / SR:.2f}s) at {a / SR:.2f}s -> "
          f"{len(out) / SR:.2f}s (needs {need:.2f}s)")


if __name__ == "__main__":
    main(int(sys.argv[1]))
