"""Music bed and SFX stem, synthesized in code (no licensed or generated audio).

bed:  104 BPM, D major (I–V–vi–IV with a Em–G bridge). Pad + marimba arpeggio + bass everywhere;
      kick/clap/hats only in "drive" bars (page flips, round cards, opening, finale).
sfx:  one-shots placed at the visual cue times from build_film (work/sfx-events.json); each kind
      has 3 seeded variants that rotate, so no cue repeats the identical sound twice in a row.
Outputs work/bed.wav and work/sfx.wav (48 kHz stereo, 24-bit), both exactly the film length.
"""
import json

import numpy as np
import soundfile as sf
from scipy import signal

from script_io import ROOT

SR = 48000
BPM = 104
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(20261023)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env_adsr(n, a, d, s, r, sus_len):
    out = np.zeros(n)
    ia, idd, isus, ir = int(a * SR), int(d * SR), int(sus_len * SR), int(r * SR)
    k = 0
    seg = min(ia, n); out[k:k + seg] = np.linspace(0, 1, seg, endpoint=False); k += seg
    seg = min(idd, n - k); out[k:k + seg] = np.linspace(1, s, seg, endpoint=False); k += seg
    seg = min(isus, n - k); out[k:k + seg] = s; k += seg
    seg = min(ir, n - k); out[k:k + seg] = np.linspace(s, 0, seg); k += seg
    return out


def lowpass(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def bandpass(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], "band")
    return signal.lfilter(b, a, x)


def highpass(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x)


# ------------------------------------------------------------------ instruments (rendered once, reused)

def saw(freq, n, harmonics=14):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h in range(1, harmonics + 1):
        if freq * h > 9000:
            break
        out += np.sin(2 * np.pi * freq * h * t + h * 0.7) / h
    return out


def pad_chord(notes, length):
    n = int(length * SR)
    left, right = np.zeros(n), np.zeros(n)
    for note in notes:
        f = midi(note)
        for cents, pan in ((-7, 0.25), (0, 0.5), (7, 0.75)):
            v = saw(f * 2 ** (cents / 1200), n, 10)
            left += v * (1 - pan)
            right += v * pan
    e = env_adsr(n, 0.35, 0.4, 0.75, 0.9, length - 1.65)
    left, right = lowpass(left * e, 1400), lowpass(right * e, 1400)
    return np.stack([left, right], 1) / (len(notes) * 3)


def marimba(freq, length=1.1):
    n = int(length * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 30)
    click = np.sin(2 * np.pi * freq * 10 * t) * np.exp(-t * 120) * 0.15
    return (body + click) * np.exp(-t * 5.5)


def bass_note(freq, length):
    n = int(length * SR)
    t = np.arange(n) / SR
    v = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    return lowpass(v * env_adsr(n, 0.01, 0.15, 0.6, 0.08, max(0.0, length - 0.24)), 600)


def kick():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 45 + 90 * np.exp(-t * 35)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) + 0.2 * np.exp(-t * 200) * rng.standard_normal(n)


def clap():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    noise = bandpass(rng.standard_normal(n), 900, 5000)
    bursts = sum(np.exp(-np.clip(t - d, 0, None) * 60) * (t >= d) for d in (0, 0.012, 0.024))
    return noise * bursts * np.exp(-t * 14) * 0.6


def hat(open_=False):
    n = int((0.25 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    return highpass(rng.standard_normal(n), 7000) * np.exp(-t * (18 if open_ else 70)) * 0.35


CHORDS = {"D": ([50, 57, 62, 66, 69], 38), "A": ([45, 52, 57, 61, 64], 33), "Bm": ([47, 54, 59, 62, 66], 35),
          "G": ([43, 50, 55, 59, 62], 31), "Em": ([52, 55, 59, 64, 67], 40)}
FORM = ["D", "A", "Bm", "G", "D", "A", "Bm", "G", "Em", "G", "D", "A", "Em", "G", "A", "A"]
ARP = [2, 3, 4, 3, 1, 3, 4, 3]  # chord-tone index per 8th note


def add(buf, x, at, gain=1.0, pan=0.5):
    i = int(round(at * SR))
    if i >= len(buf):
        return
    if x.ndim == 1:
        x = np.stack([x * np.sqrt(1 - pan), x * np.sqrt(pan)], 1)
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * gain


def reverb_ir(seconds=2.2, decay=3.2):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t * decay)[:, None]
    ir = np.stack([lowpass(ir[:, 0], 6000), lowpass(ir[:, 1], 6000)], 1)
    ir[: int(0.012 * SR)] = 0
    return ir / np.sqrt(np.sum(ir ** 2, 0, keepdims=True))


def drive_mask(timeline, total):
    """Seconds where the bed should drive (flips, round cards, opening and closing titles)."""
    spans = []
    for s in timeline["sections"]:
        if s["type"] == "flip" or s["id"].startswith("R") or s["id"] in ("S01", "S01C"):
            spans.append((s["start"], s["start"] + s["dur"]))
    end = timeline["sections"][-1]
    spans.append((end["start"] + end["dur"] - 6.0, total))
    return spans


def make_bed(timeline):
    total = timeline["total"]
    n = int(round(total * SR))
    bars = int(np.ceil(total / BAR)) + 1
    spans = drive_mask(timeline, total)

    def driving(t0, t1):
        return any(min(t1, b) - max(t0, a) > 0.5 * (t1 - t0) for a, b in spans)

    pads = {k: pad_chord(v[0], BAR + 1.2) for k, v in CHORDS.items()}
    mar = {}
    music = np.zeros((n + 4 * SR, 2))
    drums = np.zeros_like(music)
    kk, cl, hc, ho = kick(), clap(), hat(), hat(True)
    for b in range(bars):
        t0 = b * BAR
        name = FORM[b % len(FORM)]
        notes, root = CHORDS[name]
        add(music, pads[name], t0, 0.55)
        d = driving(t0, t0 + BAR)
        for k8 in range(8):
            note = notes[ARP[k8]] + 12
            if note not in mar:
                mar[note] = marimba(midi(note))
            vel = (0.32 if k8 % 2 == 0 else 0.22) * (1.0 if d else 0.7)
            add(music, mar[note], t0 + k8 * BEAT / 2, vel, pan=0.3 + 0.4 * (k8 % 2))
        for q in range(4):
            length = BEAT * (0.9 if q % 2 == 0 else 0.45)
            add(music, bass_note(midi(root + (12 if q == 3 and d else 0)), length), t0 + q * BEAT, 0.42 if d else 0.3)
        if d:
            for q in range(4):
                add(drums, kk, t0 + q * BEAT, 0.8 if q in (0, 2) else 0.0)
                if q in (1, 3):
                    add(drums, cl, t0 + q * BEAT, 0.5, pan=0.55)
            for e in range(8):
                add(drums, ho if e == 7 else hc, t0 + e * BEAT / 2, 0.55 if e % 2 else 0.35, pan=0.62)
    wet = signal.oaconvolve(music, reverb_ir(), axes=0)[: len(music)]
    bed = music * 0.8 + wet * 0.35 + drums * 0.9
    # smooth level automation: drive sections a little louder than talk sections
    lvl = np.full(len(bed), 0.62)
    for a, b in spans:
        lvl[int(a * SR):int(b * SR)] = 1.0
    lvl = signal.lfilter([1 - 0.99995], [1, -0.99995], lvl)  # ~0.4 s glide
    bed = bed * lvl[:, None]
    bed = bed[:n]
    fade = int(3.0 * SR)
    bed[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return bed / np.max(np.abs(bed)) * 0.7


# ------------------------------------------------------------------ SFX one-shots

def sfx_variant(kind, v):
    r = np.random.default_rng(hash((kind, v)) % 2**32)
    if kind in ("whoosh", "bars", "send"):
        dur = {"whoosh": 0.45, "bars": 0.75, "send": 0.28}[kind] * (0.9 + 0.1 * v)
        n = int(dur * SR)
        t = np.arange(n) / SR
        noise = r.standard_normal(n)
        lo, hi = (500, 4000) if kind != "send" else (1200, 7000)
        sweep = np.exp(np.linspace(np.log(lo), np.log(hi), n)) if v % 2 == 0 else np.exp(np.linspace(np.log(hi), np.log(lo), n))
        out = np.zeros(n)
        hop = 480
        for i in range(0, n - hop, hop):
            f = sweep[i]
            seg = bandpass(noise[i:i + hop * 3] if i + hop * 3 <= n else noise[i:], max(80, f * 0.6), min(20000, f * 1.6))
            out[i:i + hop] = seg[:hop]
        e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
        x = out * e * 0.5
        if kind == "bars":
            k = kick()[:n]
            x[: len(k)] += k * 0.4
        pan = np.linspace(0.2, 0.8, n) if v != 1 else np.linspace(0.8, 0.2, n)
        return np.stack([x * np.sqrt(1 - pan), x * np.sqrt(pan)], 1)
    if kind == "page":
        n = int(0.16 * SR)
        t = np.arange(n) / SR
        x = highpass(r.standard_normal(n), 1800 + 500 * v) * np.exp(-t * 28) * 0.5
        x[: int(0.004 * SR)] *= 1.6
        return x
    if kind == "fan":
        out = np.zeros(int(0.6 * SR))
        for k in range(6):
            p = sfx_variant("page", (v + k) % 3)
            i = int(k * 0.045 * SR)
            out[i:i + len(p)] += p * (0.6 + 0.1 * k)
        return out
    if kind in ("pop", "tick"):
        n = int((0.12 if kind == "pop" else 0.05) * SR)
        t = np.arange(n) / SR
        f0 = (620 + 90 * v) if kind == "pop" else (1900 + 250 * v)
        f = f0 * (1 - 0.45 * t / t[-1]) if kind == "pop" else np.full(n, f0)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (30 if kind == "pop" else 90))
        return x * (0.5 if kind == "pop" else 0.3)
    if kind == "marker":
        n = int(0.38 * SR)
        t = np.arange(n) / SR
        x = bandpass(r.standard_normal(n), 2500 + 600 * v, 6500) * (0.6 + 0.4 * np.sin(2 * np.pi * (14 + 3 * v) * t)) ** 2
        return x * np.sin(np.pi * t / t[-1]) * 0.18
    if kind == "stamp":
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        f = 50 + 70 * np.exp(-t * 40)
        thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
        slap = bandpass(r.standard_normal(n), 300, 3000) * np.exp(-t * 45) * 0.5
        return (thump + slap) * 0.7
    if kind == "ding":
        n = int(1.0 * SR)
        t = np.arange(n) / SR
        fc = [1320, 1568, 1760][v % 3]
        x = np.sin(2 * np.pi * fc * t + 2.2 * np.exp(-t * 6) * np.sin(2 * np.pi * fc * 1.4 * t)) * np.exp(-t * 4.5)
        return x * 0.3
    if kind == "hit":
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        k = np.zeros(n); kk = kick(); k[: len(kk)] = kk
        sh = highpass(r.standard_normal(n), 5000) * np.exp(-t * 9) * 0.25
        return (k * 0.9 + sh) * 0.8
    if kind == "key":
        n = int(0.03 * SR)
        t = np.arange(n) / SR
        return bandpass(r.standard_normal(n), 1800 + 400 * v, 5200) * np.exp(-t * 160) * 0.35
    if kind == "stream":
        n = int(0.6 * SR)
        t = np.arange(n) / SR
        x = bandpass(r.standard_normal(n), 5000, 11000) * np.sin(np.pi * t / t[-1]) * 0.05
        return x
    raise KeyError(kind)


# per-kind trims from the measured mix (2026-10-23): flips/whooshes were 5–13 dB under the drive bed
KIND_GAIN = {"page": 8, "whoosh": 12, "ding": 4, "bars": 3, "hit": -3, "stamp": -3, "pop": 2, "marker": 6,
             "key": 10, "tick": 6, "send": 0, "fan": 2, "stream": 0}


def make_sfx(events, total):
    n = int(round(total * SR))
    buf = np.zeros((n + SR, 2))
    count = {}
    for e in events:
        k = e["kind"]
        v = count.get(k, 0) % 3
        count[k] = count.get(k, 0) + 1
        x = sfx_variant(k, v)
        gain = 10 ** ((e.get("gain", 0) + KIND_GAIN.get(k, 0)) / 20)
        # place the transient one frame after its picture cue
        add(buf, x, e["t"] + 1 / 30, gain, pan=0.5 if x.ndim == 1 else 0.5)
    buf = buf[:n]
    peak = np.max(np.abs(buf))
    if peak > 0.95:  # fixed gain stem: only pull down if it would clip, keep the designed balance
        buf *= 0.95 / peak
    return buf, count


def main(only_sfx=False):
    timeline = json.loads((ROOT / "work/timeline.json").read_text())
    total = timeline["total_f"] / 30
    timeline["total"] = total
    if not only_sfx:
        bed = make_bed(timeline)
        sf.write(ROOT / "work/bed.wav", bed, SR, subtype="PCM_24")
    events = json.loads((ROOT / "work/sfx-events.json").read_text())
    sfx, count = make_sfx(events, total)
    sf.write(ROOT / "work/sfx.wav", sfx, SR, subtype="PCM_24")
    print(f"sfx {len(sfx) / SR:.2f}s, events {len(events)}: {count}")


if __name__ == "__main__":
    import sys
    main(only_sfx="--sfx-only" in sys.argv)
