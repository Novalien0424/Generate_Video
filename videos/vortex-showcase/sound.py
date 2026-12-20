#!/usr/bin/env python3
"""The film's shared sound, made in code: work/bed.wav (a quiet pad) and work/sfx.wav (clicks).

  ../../.venv-mv/bin/python sound.py

Both films of the comparison get the same two files, mixed by compose.py under the same voice.
Effect times come from work/cues.json, so a storyboard change moves them. Nothing is random
without a seed.
"""
import json, pathlib
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = pathlib.Path(__file__).parent
SR = 48000
cj = json.loads((HERE / "work/cues.json").read_text())
DUR = cj["duration"]
N = int(round(DUR * SR))
T = {c["id"]: c["t"] for c in cj["cues"]}
SPAN = {s["id"]: s for s in cj["scenes"]}
rng = np.random.default_rng(20261220)


def hz(note):  # "D3" -> frequency
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = names[note[0]] + (1 if "#" in note else -1 if "b" in note[1:] else 0)
    return 440.0 * 2 ** ((n - 9) / 12 + int(note[-1]) - 4)


# ---------------------------------------------------------------- bed
# Four slow chords, 9 s each, cross-faded; soft partials; no rhythm, so it never fights a cut.
CHORDS = [["D2", "A2", "E3", "A3", "F#4"], ["B1", "F#2", "D3", "A3", "E4"],
          ["G1", "D2", "B2", "A3", "D4"], ["A1", "E2", "C#3", "A3", "E4"]]
STEP, XF = 9.0, 3.0


def pad(notes, n):
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for i, note in enumerate(notes):
        f = hz(note)
        for det, pan in ((-0.0025, 0.3), (0.0025, 0.7)):
            ph = rng.uniform(0, 2 * np.pi)
            lfo = 0.75 + 0.25 * np.sin(2 * np.pi * (0.05 + 0.013 * i) * t + ph)
            w = (np.sin(2 * np.pi * f * (1 + det) * t + ph)
                 + 0.22 * np.sin(2 * np.pi * 2 * f * (1 + det) * t)
                 + 0.07 * np.sin(2 * np.pi * 3 * f * (1 + det) * t)) * lfo / (1 + 0.35 * i)
            out[:, 0] += w * (1 - pan)
            out[:, 1] += w * pan
    return out


bed = np.zeros((N, 2))
k = 0
while k * STEP < DUR:
    a = int(k * STEP * SR)
    n = min(int((STEP + XF) * SR), N - a)
    seg = pad(CHORDS[k % len(CHORDS)], n)
    env = np.ones(n)
    f = int(XF * SR)
    env[:min(f, n)] = np.sin(np.linspace(0, np.pi / 2, f))[:min(f, n)] ** 2
    tail = min(f, n)
    env[n - tail:] *= np.cos(np.linspace(0, np.pi / 2, tail)) ** 2
    bed[a:a + n] += seg * env[:, None]
    k += 1
sos = signal.butter(2, 1400, "low", fs=SR, output="sos")
bed = signal.sosfilt(sos, bed, axis=0)
# shape over the film: thin under the opening question, full from the first result,
# out for the customer's number (S06b), back for the close, then a long fade.
t = np.arange(N) / SR
shape = np.interp(t, [0, 1.5, SPAN["S02a"]["span_end"] - 1, SPAN["S02a"]["span_end"] + 1.5,
                      SPAN["S06b"]["span_start"] - 1.0, SPAN["S06b"]["span_start"] + 0.5,
                      SPAN["S07"]["span_start"] - 0.3, SPAN["S07"]["span_start"] + 1.2,
                      DUR - 3.0, DUR],
                  [0, 0.45, 0.45, 1.0, 1.0, 0.3, 0.3, 1.0, 1.0, 0])
bed *= shape[:, None]
bed *= 0.5 / np.max(np.abs(bed))
wavfile.write(HERE / "work/bed.wav", SR, (bed * 32767).astype(np.int16))

# ---------------------------------------------------------------- effects
sfx = np.zeros((N, 2))


def put(sound, at, gain=1.0):
    a = int(round(at * SR))
    n = min(len(sound), N - a)
    if n > 0:
        sfx[a:a + n] += (sound[:n] * gain)[:, None]


def click(dur=0.035, f=1900.0):
    tt = np.arange(int(dur * SR)) / SR
    body = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006)
    noise = signal.sosfilt(signal.butter(2, [1500, 6000], "band", fs=SR, output="sos"),
                           rng.standard_normal(len(tt))) * np.exp(-tt / 0.003)
    return 0.6 * body + 0.25 * noise


def tone(dur=1.4):
    tt = np.arange(int(dur * SR)) / SR
    w = sum(a * np.sin(2 * np.pi * hz(nn) * tt) * np.exp(-tt / d)
            for nn, a, d in (("A4", 0.6, 0.45), ("E5", 0.35, 0.3), ("A5", 0.12, 0.2)))
    return w * np.minimum(1, tt / 0.004)


def paper(dur=0.28):
    tt = np.arange(int(dur * SR)) / SR
    n = signal.sosfilt(signal.butter(2, [900, 5000], "band", fs=SR, output="sos"),
                       rng.standard_normal(len(tt)))
    return n * np.sin(np.pi * tt / dur) ** 2 * 0.35


CLICKS = ["S01.5", "S02a.3", "S02c.2", "S04b.1", "S04b.3", "S04b.5", "S04c.3",
          "S04d.1", "S04d.2", "S05a.1", "S05a.3", "S05b.3", "S05c.1"]
TICKS = ["S02d.1", "S02d.2", "S02d.3", "S07.1", "S07.2", "S07.3"]
for c in CLICKS:
    put(click(), T[c], 0.8)
for c in TICKS:
    put(click(0.03, 1200.0), T[c], 0.4)
put(tone(), T["S04a.3"] + 0.45, 0.5)          # the line lands on the second camera
for i in range(3):                             # three pages land
    put(paper(), T["S05c.2"] + 0.05 + 0.22 * i, 0.6)
sfx *= 0.5 / np.max(np.abs(sfx))
wavfile.write(HERE / "work/sfx.wav", SR, (sfx * 32767).astype(np.int16))
print(f"bed {DUR:.2f} s, {k} chords; sfx: {len(CLICKS)} clicks, {len(TICKS)} ticks, 1 tone, 3 pages")
