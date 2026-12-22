"""Music bed and effects stem for one unit, synthesized in code (numpy/scipy only: no licensed,
downloaded or API-generated audio).

Usage:
    python sound.py [--course PATH] <unit> [--only bed|sfx]
    python sound.py [--course PATH] <unit> --make-basis   # once, before inserts

Reads  <unit>/work/timeline.json        fps, total_f (film = total_f / fps * 48000 samples, exactly),
                                        groups (the events files to look for), scene starts
       <unit>/work/cues.json            cue id -> film seconds (the only source of bed times)
       <unit>/work/bed-map.json         start state + changes (cue id -> state), from the main session
       <unit>/work/sfx-events-<G>.json  one per timeline group: [{t, kind, note, scene}], t in FILM
                                        seconds; whatever exists is merged, missing groups are printed
                                        and reported, never fatal
       <unit>/work/sfx-basis.json       optional: the timeline the existing events files were written on
       <unit>/work/narration.wav        read only: where speech is, to keep effects under it
Writes <unit>/work/bed.wav, sfx.wav     48 kHz stereo 24-bit, both exactly the film length
       <unit>/work/sound-report.json    per-kind counts, unknown kinds, stem peak/RMS, bed states,
                                        thinned runs, step pitches, speech trims, windows with more
                                        than 8 effects in 2 s, missing groups, re-timed events

Re-timing after inserts. An events file holds film seconds on the timeline that existed when its group
was built; an insert scene moves every later scene. `--make-basis` (run once, before any insert)
writes sfx-basis.json: each scene's start_f (and place in its group's render) and the sha256 of every
events file that exists. On every run, an events file whose bytes still match its basis hash is moved
onto the current timeline event by event, through the group's render: basis film time → frame in the
group's render → current film time through the group's current segments. So an event stays on its
picture when inserts split the group or a boundary inside it moves (STORYBOARD `lead_in`). A file
that is new or was rewritten since (a group built or rebuilt on the current timeline) is used as it
is. Nothing is written back to the events files, so a
second run re-times from the same basis and gives the same stems. The report lists, per group, which
way its file was read and how far each scene's events moved, and counts events lying outside their
group's segments (re-timed) or their own scene (as written) by more than one frame, which flags a file
read the wrong way.

Bed: E major, 106 BPM, mallet (marimba-like with an octave shimmer) + soft pluck over a soft bass.
Form of 16 bars: A = I IV ii V | I IV ii Vsus, B = vi iii IV I | ii IV Vsus V. Every 8 bars a seeded
generator picks the arpeggio pattern(s), chord colour (add9 / 7 / 7+9), register, bass and pluck
figures. States: out = silence (0.25 s fade from the cue); sparse = bass + soft pluck; normal =
bass + mallet arpeggio + soft pad (+ low pluck accent); drive = normal + rest fills + light kick,
snap and shaker; resolve = tonic Emaj9 on the next beat, ringing to the film's end with a fade.
Coming back from out re-phases the bar grid so a downbeat lands exactly on the cue; changes between
sparse/normal/drive take effect at the cue with a short crossfade. Stem peak -6 dBFS.

Effects: 3 seeded variants per kind, rotating; fixed per-kind levels (stamp loudest at -9 dBFS peak,
flap/pop/tick quietest). Same-kind runs (closer than 150 ms, 250 ms for write) step down 3 dB per
event to -9 dB and recover after a gap; flaps closer than 80 ms get 3-9 dB by gap if that is more;
a run of pops climbs a semitone per pop. A `step` is pitched only when its note names a numbered step
(circled digit, "step N", "note N", 第N步) or starts with "lens"; any other step is a soft unpitched
footstep. Pitched steps rise one degree of E major per step within a scene (root again on a new scene
or after 12 s; a fast replay of six within 4 s plays shorter notes, rising again from the root,
unthinned); "lens" steps walk down from the sixth degree, 6 dB quieter. Transients sit exactly on the
event time. A sustained effect (whoosh, slide, strike, write, chime, confirm, delay; not the pitched
steps) that sounds over speech is trimmed (at most 9 dB) so its 1-4 kHz level stays 6 dB under the
voice there. Fixed seeds throughout (never Python's salted hash()): two runs give byte-identical
files.
"""
import argparse
import bisect
import hashlib
import json
import math
import re
import sys
import time
import zlib
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

ROOT = None   # the course folder; None: coursekit.find_course() (--course, COURSE_ROOT, or a parent with course.json)
SR = 48000
DEFAULT_GROUPS = ("A", "B", "C")   # only for a timeline.json without a groups list
BASIS = "sfx-basis.json"
STATES = ("out", "sparse", "normal", "drive", "resolve")
SEED = 20261114


class SoundError(Exception):
    pass


# ------------------------------------------------------------------ helpers

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tvec(n):
    return np.arange(n) / SR


def sos_filter(x, sos):
    return signal.sosfilt(sos, x, axis=0)


def lowpass(x, fc, order=2):
    return sos_filter(x, signal.butter(order, fc, "low", fs=SR, output="sos"))


def highpass(x, fc, order=2):
    return sos_filter(x, signal.butter(order, fc, "high", fs=SR, output="sos"))


def bandpass(x, lo, hi, order=2):
    return sos_filter(x, signal.butter(order, [lo, hi], "band", fs=SR, output="sos"))


def fade_tail(x, sec=0.01):
    k = min(len(x), int(sec * SR))
    ramp = np.linspace(1.0, 0.0, k)
    x[len(x) - k:] *= ramp if x.ndim == 1 else ramp[:, None]
    return x


def norm_peak(x):
    p = float(np.max(np.abs(x)))
    return x / p if p > 0 else x


def to_stereo(x, pan):
    th = pan * np.pi / 2
    return np.stack([x * math.cos(th), x * math.sin(th)], 1)


def noise(tag, v, n):
    return np.random.default_rng([SEED, zlib.crc32(tag.encode()), v]).standard_normal(n)


def dbfs(x):
    return round(20 * math.log10(x), 2) if x > 0 else None


def rbj_peak(f0, gain_db, q):
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    alpha = np.sin(w) / (2 * q)
    b = [1 + alpha * a, -2 * np.cos(w), 1 - alpha * a]
    den = [1 + alpha / a, -2 * np.cos(w), 1 - alpha / a]
    return np.array(b + den) / den[0]


def rbj_highshelf(f0, gain_db, s=0.8):
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    c, sn = np.cos(w), np.sin(w)
    alpha = sn / 2 * np.sqrt((a + 1 / a) * (1 / s - 1) + 2)
    r = 2 * np.sqrt(a) * alpha
    b = [a * ((a + 1) + (a - 1) * c + r), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - r)]
    den = [(a + 1) - (a - 1) * c + r, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - r]
    return np.array(b + den) / den[0]


def svf_band(x, fc, q):
    """Chamberlin state-variable band-pass with a per-sample centre frequency (for sweeps)."""
    f = (2 * np.sin(np.pi * np.minimum(fc, SR / 6) / SR)).tolist()
    damp = 1.0 / q
    low = band = 0.0
    out = np.empty(len(x))
    for i, xi in enumerate(x.tolist()):
        low += f[i] * band
        high = xi - low - damp * band
        band += f[i] * high
        out[i] = band
    return out


# ------------------------------------------------------------------ bed: key, form, figures

BPM = 106
BEAT = 60 / BPM
BAR = 4 * BEAT
EIGHTH = BEAT / 2
TONIC = 64                       # E4: bed key and step notes, E major
SCALE = (0, 2, 4, 5, 7, 9, 11)
DEGREE = {"I": 0, "ii": 1, "iii": 2, "IV": 3, "V": 4, "Vsus": 4, "vi": 5}
FORM = {"A": ("I", "IV", "ii", "V", "I", "IV", "ii", "Vsus"),
        "B": ("vi", "iii", "IV", "I", "ii", "IV", "Vsus", "V")}
COLORS = ("add9", "7", "79")
# arpeggio voicings as scale-degree offsets from the chord root (0 root, 2 third, 4 fifth, 6 seventh,
# 7/9/11 octave/third/fifth above, 8 ninth): add9 = 1 3 5 8 9, 7 = 1 3 5 7 3, 79 = 3 5 7 9 3 (rootless)
ARP_VOICE = {"add9": (0, 2, 4, 7, 8), "7": (0, 2, 4, 6, 9), "79": (2, 4, 6, 8, 9)}
PAD_VOICE = {"add9": (2, 4, 8), "7": (2, 4, 6), "79": (2, 6, 8)}
REGISTERS = (64, 66, 67, 69)     # mean pitch of an arpeggio voicing (E4..A4): the top stays under 1 kHz
PAD_CENTER = 60

ARPS = (                          # chord-tone index per 8th note, None = rest (filled in drive)
    (0, 2, 1, 3, 2, 4, 3, 2),
    (0, None, 2, 3, None, 2, 4, None),
    (0, 1, 2, 4, 3, 2, 1, 2),
    (2, 0, 3, 1, 4, 2, 3, 1),
    (0, None, 3, 2, 4, None, 2, None),
    (1, 3, 2, 4, None, 3, 2, 0),
    (0, 2, 4, None, 3, 1, None, 2),
)
SPARSE_PLUCK = (((0, 0), (3, 2), (4, 1)), ((0, 1), (4, 2), (6, 0)),
                ((0, 0), (2, 2), (5, 1)), ((0, 2), (3, 1), (6, 3)))
# (beat, tone, length in beats); tone R root, 5 fifth, O octave, A approach to the next bar's root
BASS_SPARSE = (((0, "R", 1.7), (2, "R", 1.5)), ((0, "R", 1.7), (2, "5", 1.5)), ((0, "R", 3.4),))
BASS_NORMAL = (((0, "R", 0.9), (2, "R", 0.9)),
               ((0, "R", 1.4), (1.5, "5", 0.4), (2, "R", 0.9), (3.5, "A", 0.4)),
               ((0, "R", 0.9), (2, "R", 0.45), (2.5, "R", 0.4), (3, "5", 0.9)))
BASS_DRIVE = ((0, "R", 0.45), (1, "R", 0.4), (1.5, "O", 0.3), (2, "R", 0.45), (3, "R", 0.4), (3.5, "A", 0.3))

# layer gains per state (0 / missing = layer silent); "chord" is the resolve chord
G = {"out": {},
     "sparse": {"bass": 0.85, "pluck": 1.0},
     "normal": {"bass": 1.0, "pluck": 1.0, "mar": 1.0, "pad": 1.0},
     "drive": {"bass": 1.1, "pluck": 1.0, "mar": 1.1, "mar_fill": 1.0, "pad": 0.85,
               "kick": 1.0, "snap": 1.0, "shaker": 1.0},
     "resolve": {"chord": 1.0}}
LAYERS = sorted({name for gains in G.values() for name in gains})
LEVEL = {"mar": 0.30, "mar_fill": 0.30, "pad": 0.12, "pluck": 0.26, "bass": 0.42,
         "kick": 0.34, "snap": 0.07, "shaker": 0.05, "chord": 1.0}
SEND = {"mar": 0.35, "mar_fill": 0.35, "pluck": 0.30, "pad": 0.30, "chord": 0.40, "snap": 0.12, "shaker": 0.10}

FADE_OUT = 0.25        # going out: fade length from the cue
XFADE = 0.15           # sparse/normal/drive crossfade from the cue
XFADE_RESOLVE = 0.30   # regular layers release under the resolve chord
END_FADE = 2.0         # a run that simply reaches the film's end
BED_PEAK_DB = -6.0
# master EQ: rumble out, a gentle dip where speech is most intelligible, soft highs
BED_EQ = np.vstack([signal.butter(2, 30, "high", fs=SR, output="sos"),
                    rbj_peak(2600, -3.5, 0.8), rbj_highshelf(5000, -5.0)])


def scale_midi(deg):
    octave, d = divmod(deg, 7)
    return TONIC + 12 * octave + SCALE[d]


MINOR = ("ii", "iii", "vi")


def chord_offsets(name, template):
    """Template offsets adapted to the chord: sus4 replaces the third; on minor chords the ninth is
    not followed by the minor third a semitone above; iii (whose ninth would be flat) gets none."""
    out = list(template)
    if name == "Vsus":
        out = [off + 1 if off % 7 == 2 else off for off in out]
    if name in MINOR and 8 in out and 9 in out:
        out[out.index(9)] = 11
    if name == "iii" and 8 in out:
        out[out.index(8)] = next(o for o in (7, 9, 11) if o not in out)
    return sorted(out)


def chord_notes(name, template, center):
    """Diatonic chord tones in the octave whose mean pitch is nearest `center`."""
    d = DEGREE[name]
    notes = [scale_midi(d + off) for off in chord_offsets(name, template)]
    shift = 12 * round((center - sum(notes) / len(notes)) / 12)
    return [m + shift for m in notes]


def voicing(name, color, center):
    return chord_notes(name, ARP_VOICE[color], center)


def pad_notes(name, color):
    return tuple(chord_notes(name, PAD_VOICE[color], PAD_CENTER))


def bass_root(name):
    return 36 + scale_midi(DEGREE[name]) % 12          # C#2 .. B2


def fifth(root):
    return root + 7 if root + 7 <= 50 else root - 5


def approach(next_name):
    d = DEGREE[next_name]
    return bass_root(next_name) - (scale_midi(d) - scale_midi(d - 1))


def chord_at_bar(k):
    """Chord of bar k of a run (each run starts the form at A, bar 1: the tonic)."""
    phrase = "A" if (k // 8) % 2 == 0 else "B"
    return FORM[phrase][k % 8]


# ------------------------------------------------------------------ bed: instruments

def mallet(m, length=1.0):
    f = hz(m)
    n = int(length * SR)
    t = tvec(n)
    x = (np.sin(2 * np.pi * f * t)
         + 0.22 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
         + 0.07 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 60))
    x *= np.exp(-t * (4.0 + f / 240)) * np.minimum(1, t / 0.003)
    x = norm_peak(lowpass(x, 3200, 1))
    # mallet contact: a few ms of air above the speech band, for a gentle top
    k = int(0.012 * SR)
    x[:k] += 0.05 * highpass(noise("mallet", m, k), 6000) * np.exp(-t[:k] * 600)
    return fade_tail(norm_peak(x), 0.03)


def pluck(m, length=1.4):
    """Additive plucked string: higher harmonics die faster; nothing above ~2.6 kHz."""
    f = hz(m)
    n = int(length * SR)
    t = tvec(n)
    x = np.zeros(n)
    for h in range(1, 13):
        fh = f * h * (1 + 0.0004 * (h - 1) ** 2)
        if fh > 2600:
            break
        amp = abs(np.sin(np.pi * h * 0.22)) / h ** 1.1
        rate = (2.6 + f / 350) * (1 + 0.55 * (h - 1) ** 1.3)
        x += amp * np.sin(2 * np.pi * fh * t + 0.3 * h) * np.exp(-rate * t)
    x *= np.minimum(1, t / 0.004)
    return fade_tail(norm_peak(lowpass(x, 1800, 1)), 0.03)


def bass_note(m, dur):
    f = hz(m)
    n = int((dur + 0.12) * SR)
    t = tvec(n)
    x = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t) + 0.05 * np.sin(6 * np.pi * f * t)
    knee = min(0.25, 0.6 * dur)
    env = np.interp(t, [0, 0.012, knee, dur, dur + 0.1], [0, 1, 0.62, 0.55, 0])
    return norm_peak(lowpass(x * env, 520))


def bass_long(m, dur):
    f = hz(m)
    n = int(dur * SR)
    t = tvec(n)
    x = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    x *= np.minimum(1, t / 0.012) * (0.35 + 0.65 * np.exp(-t * 3)) * np.exp(-t * 0.3)
    return fade_tail(norm_peak(lowpass(x, 480)), 0.2)


def _pad_voices(notes, n):
    t = tvec(n)
    left, right = np.zeros(n), np.zeros(n)
    for m in notes:
        for cents, pan in ((-5, 0.3), (5, 0.7)):
            f = hz(m) * 2 ** (cents / 1200)
            ph = (m * 0.37 + cents) % (2 * np.pi)
            v = (np.sin(2 * np.pi * f * t + ph) + 0.12 * np.sin(6 * np.pi * f * t + ph)
                 + 0.03 * np.sin(10 * np.pi * f * t + ph))
            left += v * math.cos(pan * np.pi / 2)
            right += v * math.sin(pan * np.pi / 2)
    return np.stack([left, right], 1), t


def pad(notes, length):
    x, t = _pad_voices(notes, int((length + 1.0) * SR))
    env = np.interp(t, [0, 0.5, length, length + 1.0], [0, 1, 0.9, 0])
    return norm_peak(lowpass(x * env[:, None], 1100))


def pad_long(notes, length):
    x, t = _pad_voices(notes, int(length * SR))
    env = np.minimum(1, t / 0.06) * np.exp(-t * 0.12)
    return fade_tail(norm_peak(lowpass(x * env[:, None], 1100)), 0.3)


def kick():
    n = int(0.32 * SR)
    t = tvec(n)
    f = 50 + 75 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) * np.minimum(1, t / 0.0015)
    return fade_tail(norm_peak(x), 0.02)


def snap(v):
    n = int(0.08 * SR)
    t = tvec(n)
    x = highpass(noise("snap", v, n), 3500) * np.exp(-t * (60 + 8 * v)) * np.minimum(1, t / 0.001)
    return fade_tail(norm_peak(x), 0.01)


def shaker(v):
    n = int(0.09 * SR)
    t = tvec(n)
    x = highpass(noise("shaker", v, n), 6000) * np.minimum(1, t / 0.008) * np.exp(-t * (45 + 5 * v))
    return fade_tail(norm_peak(x), 0.01)


INSTRUMENTS = {"mallet": mallet, "pluck": pluck, "bass": bass_note, "bass_long": bass_long, "pad": pad,
               "pad_long": pad_long, "kick": kick, "snap": snap, "shaker": shaker}


def reverb_ir(seconds=1.5, decay=4.5):
    n = int(seconds * SR)
    t = tvec(n)
    ir = np.stack([noise("ir", 0, n), noise("ir", 1, n)], 1) * np.exp(-t * decay)[:, None]
    ir = lowpass(ir, 4500)
    ir[: int(0.018 * SR)] = 0
    return (ir / np.sqrt(np.sum(ir ** 2, 0, keepdims=True))).astype(np.float32)


# ------------------------------------------------------------------ bed: plan

def plan_bed(bed_map, cue_t, total):
    """Resolve bed-map cue ids to times. Returns (runs, states, ignored).

    A run is a stretch of music between outs: {start, origin (bar-grid downbeat), changes [(t, state)],
    resolve_at (beat of the tonic chord or None), end (out cue or film end), ends: out|resolve|end}.
    """
    start = bed_map.get("start", "out")
    if start not in STATES:
        raise SoundError(f"bed-map start state {start!r} is not one of {STATES}")
    changes = []
    for ch in bed_map.get("changes", []):
        cid, st = ch.get("cue"), ch.get("state")
        if cid not in cue_t:
            raise SoundError(f"bed-map cue {cid!r} is not in cues.json")
        if st not in STATES:
            raise SoundError(f"bed-map state {st!r} (cue {cid}) is not one of {STATES}")
        changes.append((cue_t[cid], st, cid))
    changes.sort(key=lambda c: c[0])

    runs, ignored = [], []
    states = [{"t": 0.0, "state": start, "cue": None}]
    cur, state, resolved = None, start, False

    def open_run(t, s):
        run = {"start": t, "origin": t, "changes": [(t, s)], "resolve_at": t if s == "resolve" else None}
        return run

    if start != "out":
        cur = open_run(0.0, start)
        resolved = start == "resolve"
    for t, s, cid in changes:
        if t >= total or resolved:
            ignored.append(cid)
            continue
        if s == state:
            continue
        entry = {"t": round(t, 3), "state": s, "cue": cid}
        if s == "out":
            cur.update(end=t, ends="out")
            runs.append(cur)
            cur = None
        elif state == "out":
            cur = open_run(t, s)
            entry["downbeat"] = round(t, 3)
            resolved = s == "resolve"
            if resolved:
                entry["chord_at"] = round(t, 3)
        elif s == "resolve":
            k = math.ceil((t - cur["origin"]) / BEAT - 1e-9)
            tr = cur["origin"] + k * BEAT
            cur["changes"].append((tr, "resolve"))
            cur["resolve_at"] = tr
            entry["chord_at"] = round(tr, 3)
            resolved = True
        else:
            cur["changes"].append((t, s))
        states.append(entry)
        state = s
    if cur is not None:
        cur.update(end=total, ends="resolve" if resolved else "end")
        runs.append(cur)
    return runs, states, ignored


class Blocks:
    """Seeded choices per 8-bar block, drawn in order so every block differs from the one before."""

    def __init__(self, seed):
        self.seed = seed
        self.items = []

    def __getitem__(self, b):
        while len(self.items) <= b:
            k = len(self.items)
            r = np.random.default_rng([*self.seed, 11, k])
            prev = self.items[-1] if self.items else None
            pool = [i for i in range(len(ARPS)) if prev is None or i not in prev["arp"]]
            a0 = int(r.choice(pool))
            a1 = a0 if r.random() < 0.5 else int(r.choice([i for i in range(len(ARPS)) if i != a0]))
            colors = [c for c in COLORS if prev is None or c != prev["color"]]
            self.items.append({
                "arp": (a0, a1),
                "color": str(r.choice(colors)),
                "center": int(r.choice(REGISTERS)),
                "nbass": int(r.integers(len(BASS_NORMAL))),
                "sbass": int(r.integers(len(BASS_SPARSE))),
                "spluck": int(r.integers(len(SPARSE_PLUCK))),
                "npluck": bool(r.random() < 0.6),
                "spread": float(r.uniform(0.12, 0.25)),
            })
        return self.items[b]


def bar_events(k, t_bar, p, rv):
    """Every layer's notes for bar k of a run; the state at each onset decides what sounds."""
    name, nxt = chord_at_bar(k), chord_at_bar(k + 1)
    vo = voicing(name, p["color"], p["center"])
    root = bass_root(name)
    tone = {"R": root, "5": fifth(root), "O": root + 12, "A": approach(nxt)}
    ev = []
    pat = ARPS[p["arp"][0] if k % 8 < 4 else p["arp"][1]]
    last = 0
    for slot, idx in enumerate(pat):
        t = t_bar + slot * EIGHTH
        jit = 1.0 + rv.uniform(-0.06, 0.06)
        side = p["spread"] if slot % 2 else -p["spread"]
        if idx is None:
            ev.append((t, "mar_fill", None, ("mallet", vo[(last + 2) % len(vo)]), 0.5 * jit, 0.5 - side))
        else:
            vel = 1.0 if slot == 0 else 0.86 if slot == 4 else 0.76 if slot % 2 == 0 else 0.64
            ev.append((t, "mar", None, ("mallet", vo[idx]), vel * jit, 0.5 + side))
            last = idx
    ev.append((t_bar, "pad", None, ("pad", pad_notes(name, p["color"]), round(BAR, 4)), 1.0, 0.5))
    for slot, idx in SPARSE_PLUCK[p["spluck"]]:
        vel = (1.0 if slot == 0 else 0.8) * (1.0 + rv.uniform(-0.05, 0.05))
        ev.append((t_bar + slot * EIGHTH, "pluck", ("sparse",), ("pluck", vo[idx]), vel, 0.42 + 0.16 * (slot % 2)))
    if p["npluck"]:
        m = vo[0] - 12 if vo[0] - 12 >= 50 else vo[0]
        ev.append((t_bar, "pluck", ("normal", "drive"), ("pluck", m), 0.7, 0.45))
    for need, pattern in ((("sparse",), BASS_SPARSE[p["sbass"]]), (("normal",), BASS_NORMAL[p["nbass"]]),
                          (("drive",), BASS_DRIVE)):
        for beat, tn, dur in pattern:
            ev.append((t_bar + beat * BEAT, "bass", need, ("bass", tone[tn], round(dur * BEAT, 3)),
                       1.0 if beat == 0 else 0.82, 0.5))
    for slot in range(8):
        t = t_bar + slot * EIGHTH
        if slot in (0, 4):
            ev.append((t, "kick", None, ("kick",), 1.0 if slot == 0 else 0.85, 0.5))
        if slot in (2, 6):
            ev.append((t, "snap", None, ("snap", (k + slot // 4) % 3), 1.0, 0.42))
        ev.append((t, "shaker", None, ("shaker", (k * 8 + slot) % 3), 1.0 if slot % 2 else 0.55, 0.62))
    return ev


def resolve_events(tr, total):
    """Tonic Emaj9 on the beat: low E, a pad, a rolled mallet chord and two plucks, ringing out."""
    length = round(total - tr + 0.3, 3)
    ev = [(tr, "chord", None, ("bass_long", 40, length), 0.48, 0.5),
          (tr, "chord", None, ("pad_long", (56, 59, 63, 66), length), 0.16, 0.5),
          (tr, "chord", None, ("pluck", 52), 0.22, 0.42),
          (tr, "chord", None, ("pluck", 59), 0.18, 0.58)]
    for i, m in enumerate((64, 68, 71, 75, 78)):
        ev.append((tr + 0.045 * i, "chord", None, ("mallet", m), 0.30 - 0.025 * i, 0.32 + 0.09 * i))
    return ev


def layer_envelopes(seq):
    """Per-layer gain breakpoints for a run: ramps start at each change (cue, or the resolve beat)."""
    env = {}
    for layer in LAYERS:
        xp, fp = [seq[0][0]], [G[seq[0][1]].get(layer, 0.0)]
        for i in range(1, len(seq)):
            c, s = seq[i]
            xf = XFADE_RESOLVE if s == "resolve" else XFADE
            nxt = seq[i + 1][0] if i + 1 < len(seq) else math.inf
            at_c = float(np.interp(c, xp, fp))
            if c > xp[-1]:
                xp.append(c)
                fp.append(at_c)
            xp.append(max(min(c + xf, nxt), xp[-1] + 1e-6))
            fp.append(G[s].get(layer, 0.0))
        env[layer] = (np.array(xp), np.array(fp))
    return env


def release_mult(env, ctimes, t0, n, g0):
    """Gain multiplier for a note that is still ringing when its layer is turned down (None = 1)."""
    k = bisect.bisect_right(ctimes, t0 + 1e-9)
    if k >= len(ctimes) or ctimes[k] >= t0 + n / SR:
        return None
    tt = t0 + tvec(n)
    mult = np.clip(np.interp(tt, *env) / g0, 0.0, 1.0)
    mult[tt < ctimes[k]] = 1.0
    return np.minimum.accumulate(mult)      # a released note never swells back


def run_gate(run, m, total):
    g = np.ones(m)
    ramp = int((0.01 if run["start"] <= 0 else 0.002) * SR)
    g[:ramp] = np.linspace(0.0, 1.0, ramp, endpoint=False)
    if run["ends"] == "out":
        a = int(round((run["end"] - run["start"]) * SR))
        fl = int(FADE_OUT * SR)
        seg = g[a:a + fl]
        seg *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, fl)[: len(seg)]))
        g[a + fl:] = 0.0
    else:
        span = END_FADE if run["ends"] == "end" else min(4.0, 0.8 * (total - run["resolve_at"]))
        k = min(m, max(1, int(span * SR)))
        g[m - k:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, k)))
    return g


def run_stop(run):
    """Regular bars play until the resolve beat or the run's end."""
    return run["resolve_at"] if run["resolve_at"] is not None else run["end"]


def run_bars(run):
    k = 0
    while run["origin"] + k * BAR < run_stop(run) - 1e-9:
        k += 1
    return k


def render_run(bed, run, ri, total, seed, blocks, block_base, cache, ir):
    """Render one run into the film-length bed buffer; returns the next free block index."""
    start, origin = run["start"], run["origin"]
    stop = run_stop(run)
    buf_end = min(total, run["end"] + FADE_OUT) if run["ends"] == "out" else total
    i0 = int(round(start * SR))
    i1 = min(len(bed), int(round(buf_end * SR)))
    m = i1 - i0
    seq = run["changes"]
    ctimes = [c[0] for c in seq]
    env = layer_envelopes(seq)

    def state_at(t):
        return seq[bisect.bisect_right(ctimes, t + 1e-9) - 1][1]

    events = []
    nbars = run_bars(run)
    for k in range(nbars):
        rv = np.random.default_rng([*seed, 17, ri, k])
        events += bar_events(k, origin + k * BAR, blocks[block_base + k // 8], rv)
    # a pad that becomes active mid-bar swells in at the cue instead of waiting for the next bar
    for (c, s_new), (_, s_old) in zip(seq[1:], seq[:-1]):
        kb = int((c - origin + 1e-9) // BAR)
        tb = origin + kb * BAR
        if (G[s_old].get("pad", 0) == 0 < G[s_new].get("pad", 0) and c - tb > 0.01 and c < stop):
            p = blocks[block_base + kb // 8]
            events.append((c, "pad", None, ("pad", pad_notes(chord_at_bar(kb), p["color"]),
                                            round(tb + BAR - c, 4)), 1.0, 0.5))
    if run["resolve_at"] is not None:
        events += resolve_events(run["resolve_at"], total)

    dry = np.zeros((m, 2), np.float32)
    send = np.zeros((m, 2), np.float32)
    for t, layer, need, key, gain, pan in events:
        if t < start - 1e-9 or (layer != "chord" and t >= stop - 1e-9):
            continue
        s = state_at(t)
        if need is not None and s not in need:
            continue
        g0 = G[s].get(layer, 0.0)
        if g0 <= 0:
            continue
        j = int(round(t * SR)) - i0
        if j >= m:
            continue
        if key not in cache:
            cache[key] = INSTRUMENTS[key[0]](*key[1:])
        x = cache[key][: m - j]
        amp = LEVEL[layer] * g0 * gain
        mult = release_mult(env[layer], ctimes, t, len(x), g0)
        if x.ndim == 1:
            x = to_stereo(x * (amp if mult is None else amp * mult), pan)
        else:
            x = x * (amp if mult is None else amp * mult[:, None])
        dry[j:j + len(x)] += x
        if layer in SEND:
            send[j:j + len(x)] += x * SEND[layer]
    wet = signal.oaconvolve(send, ir, axes=0)[:m]
    mix = sos_filter(dry + wet, BED_EQ) * run_gate(run, m, total)[:, None]
    bed[i0:i1] += mix.astype(np.float32)
    return block_base + math.ceil(nbars / 8)


def make_bed(runs, n, seed):
    total = n / SR
    bed = np.zeros((n, 2), np.float32)
    blocks, cache, ir = Blocks(seed), {}, reverb_ir()
    base = 0
    for ri, run in enumerate(runs):
        base = render_run(bed, run, ri, total, seed, blocks, base, cache, ir)
    peak = float(np.max(np.abs(bed)))
    if peak > 0:
        bed *= np.float32(10 ** (BED_PEAK_DB / 20) / peak)
    return bed


# ------------------------------------------------------------------ effects

# peak level (dBFS) of each kind's variants before per-event jitter and flap thinning. Set against the
# narration (speech RMS about -20 dBFS): sustained or speech-band kinds keep their 50 ms RMS about
# 10 dB under the voice; the stamp is the loudest (mostly low end), flap / tick / pop the quietest.
KIND_DB = {"stamp": -9.0, "confirm": -17.0, "strike": -17.0, "step": -18.0, "chime": -18.0,
           "delay": -19.0, "tap": -19.0, "whoosh": -21.0, "slide": -21.5, "write": -21.0,
           "flap": -21.0, "tick": -22.0, "click": -22.0, "pop": -24.0, "footstep": -27.0}
# kinds the builders write; "click" stands in for unknown kinds and "footstep" plays the `step`
# events that are not numbered step markers
KINDS = tuple(k for k in KIND_DB if k not in ("click", "footstep"))
# a `step` is a pitched marker only when its note names a numbered step (circled digit, "step N",
# "note N", 第N步) or starts with "lens"; every other step (小單 setting off, a slip arriving) is a
# soft unpitched footstep
NUMBERED_STEP = re.compile(r"[①-⑨]|\bstep\s*\d|\bnote\s*\d|第\s*[0-9０-９一二三四五六七八九十]+\s*步",
                           re.IGNORECASE)
# same-kind runs: an event closer than THIN_GAP to the previous event of its kind is turned down
# THIN_STEP_DB per consecutive event (floor THIN_FLOOR_DB); a gap ends the run and the level recovers
THIN_GAP, THIN_GAP_KIND = 0.15, {"write": 0.25}
THIN_STEP_DB, THIN_FLOOR_DB = 3.0, 9.0
FLAP_GAP = 0.08        # flaps closer than this also get 3-9 dB by gap (the stricter rule wins)
POP_CLIMB, POP_CLIMB_MAX = 1.0, 8.0   # semitones per consecutive pop in a run: a flourish
STEP_RESET = 12.0      # a step this long after the previous one starts again from the root
FAST_STEPS, FAST_SPAN = 6, 4.0
LENS_DEGREE, LENS_DB = 5, 6.0   # "lens..." steps walk back from the sixth degree, 6 dB quieter
SFX_PEAK_CAP_DB = -8.0  # only if overlaps push the stem past this, pull it down to -9 dBFS
SFX_PEAK_DB = -9.0
SPEECH_BAND = (1000, 4000)   # where the consonants are
SPEECH_MARGIN_DB = 6.0       # an effect over speech stays this far under the voice in that band
SPEECH_MAX_TRIM_DB = 9.0
SPEECH_FLOOR_DBFS = -55.0    # quieter voice under an effect counts as a pause (no trim)
SPEECH_SPAN = 0.4            # seconds of each effect compared with the voice under it
# kinds long enough to cover a syllable; short transients (flap, tick, tap, pop, click) cannot mask a
# word and are meant to land on theirs, the stamp is the designed loud hit (mostly low end), and step
# notes are pitched cues on their numbered word whose rising / falling line uneven trims would break
SPEECH_TRIM_KINDS = ("whoosh", "slide", "strike", "write", "chime", "confirm", "delay")


def _mallet_note(f, t, partial2, decay):
    x = np.sin(2 * np.pi * f * t) + partial2 * np.sin(4 * np.pi * f * t) * np.exp(-t * decay * 2)
    return x * np.exp(-t * decay) * np.minimum(1, t / 0.003)


def _bell(f, t):
    x = (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)
         + 0.08 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9) + 0.04 * np.sin(2 * np.pi * 4.16 * f * t) * np.exp(-t * 25))
    return x * np.exp(-t * 3.0) * np.minimum(1, t / 0.004)


@lru_cache(maxsize=None)
def pop_tone(v, semis):
    """Small element pops in: a short rising plip, `semis` semitones up (pop runs climb)."""
    n = int(0.09 * SR)
    t = tvec(n)
    f = (380, 440, 500)[v] * 2 ** (semis / 12) * (2 - np.exp(-t * 60))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * np.minimum(1, t / 0.002)
    return fade_tail(norm_peak(x), 0.005)


@lru_cache(maxsize=None)
def sfx_variant(kind, v):
    """One-shot for (kind, variant 0..2), peak 1. Mono, or stereo (n, 2) for moving sounds."""
    r = np.random.default_rng([SEED, 31, zlib.crc32(kind.encode()), v])
    if kind == "flap":       # split-flap tile: release + land, a few ms apart, light plastic
        n = int(0.045 * SR)
        t = tvec(n)
        x = np.zeros(n)
        for at, a in ((0.0, 1.0), ((0.006, 0.008, 0.0095)[v], 0.55)):
            i = int(at * SR)
            x[i:] += a * r.standard_normal(n - i) * np.exp(-tvec(n - i) * (700 - 100 * v))
        x = bandpass(x, 1800 + 300 * v, 7000) + 0.25 * np.sin(2 * np.pi * (2300 + 250 * v) * t) * np.exp(-t * 260)
    elif kind == "tick":     # counter / clock tick: a short dry click
        n = int(0.03 * SR)
        t = tvec(n)
        x = (np.sin(2 * np.pi * (2800, 3200, 2500)[v] * t) * np.exp(-t * 350)
             + 0.5 * highpass(r.standard_normal(n), 2500) * np.exp(-t * 600))
    elif kind == "tap":      # finger on glass: a soft low thud and a tiny contact click
        n = int(0.07 * SR)
        t = tvec(n)
        f = (190, 215, 170)[v] * (1 + 0.6 * np.exp(-t * 90))
        x = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 55) * np.minimum(1, t / 0.001)
             + 0.35 * highpass(r.standard_normal(n), 2200) * np.exp(-t * 900))
    elif kind == "pop":
        return pop_tone(v, 0.0)
    elif kind == "whoosh":   # camera move: a band of noise sweeping, panning across
        dur = (0.42, 0.5, 0.58)[v]
        n = int(dur * SR)
        t = tvec(n)
        lo, hi = (300, 1300) if v != 1 else (1400, 320)
        fc = np.exp(np.linspace(np.log(lo), np.log(hi), n))
        hump = np.sin(np.pi * np.clip(t / dur, 0, 1) ** 0.8) ** 2
        chans = [lowpass(svf_band(r.standard_normal(n), fc, 1.2), 2500) * hump for _ in range(2)]
        pan = np.linspace(0.25, 0.75, n) if v != 2 else np.linspace(0.75, 0.25, n)
        return norm_peak(np.stack([chans[0] * np.cos(pan * np.pi / 2), chans[1] * np.sin(pan * np.pi / 2)], 1))
    elif kind == "slide":    # something slides into place: a short swish and a soft landing
        dur = (0.26, 0.3, 0.23)[v]
        n = int((dur + 0.1) * SR)
        t = tvec(n)
        fc = np.linspace((650, 550, 700)[v], (1050, 900, 1150)[v], n)
        swish = np.clip(t / dur, 0, 1) ** 1.2 * np.exp(-np.clip(t - dur, 0, None) * 60)
        x = svf_band(r.standard_normal(n), fc, 1.5) * swish
        land = int(dur * SR)
        tl = tvec(n - land)
        x[land:] += 0.8 * np.sin(2 * np.pi * (150 + 15 * v) * tl) * np.exp(-tl * 50) * np.minimum(1, tl / 0.002)
        x = lowpass(x, 3000)
    elif kind == "strike":   # red strike-through: a quick downward scratch
        dur = (0.2, 0.18, 0.22)[v]
        n = int(dur * SR)
        t = tvec(n)
        fc = np.exp(np.linspace(np.log(2800), np.log(700), n))
        grain = 0.55 + 0.45 * np.abs(np.sin(np.pi * (55 + 7 * v) * t)) ** 2
        x = svf_band(r.standard_normal(n), fc, 2.0) * grain * np.exp(-t * 9) * np.minimum(1, t / 0.005)
    elif kind == "write":    # pen scratch, ~0.4 s, a few strokes
        n = int(0.42 * SR)
        t = tvec(n)
        env = np.zeros(n)
        at = 0.0
        while at < 0.38:
            d = r.uniform(0.04, 0.08)
            i, j = int(at * SR), min(n, int((at + d) * SR))
            env[i:j] = np.sin(np.linspace(0, np.pi, j - i)) * r.uniform(0.6, 1.0)
            at += d + r.uniform(0.01, 0.03)
        texture = 0.6 + 0.4 * lowpass(r.standard_normal(n), 200) / 0.1
        x = bandpass(r.standard_normal(n), 2200, 6500) * env * np.clip(texture, 0, 2)
    elif kind == "chime":    # soft station arrival: two bell notes, descending
        n = int(1.3 * SR)
        t = tvec(n)
        a, b = ((68, 64), (71, 64), (76, 71))[v]
        x = _bell(hz(a), t)
        k = int(0.22 * SR)
        x[k:] += 0.9 * _bell(hz(b), tvec(n - k))
        x = lowpass(x, 3000, 1)
    elif kind == "confirm":  # bright two-note confirmation, ascending
        n = int(0.5 * SR)
        t = tvec(n)
        a, b = ((71, 76), (76, 80), (64, 71))[v]
        x = _mallet_note(hz(a), t, 0.25, 7)
        k = int(0.085 * SR)
        x[k:] += 1.1 * _mallet_note(hz(b), tvec(n - k), 0.25, 6)
        x = lowpass(x, 4000, 1)
    elif kind == "delay":    # service delay: low, soft, a semitone sag with a little beating
        n = int(0.8 * SR)
        t = tvec(n)
        a, b = ((56, 55), (59, 58), (52, 51))[v]
        x = np.zeros(n)
        for m, at, ln in ((a, 0.0, 0.3), (b - 0.15, 0.26, 0.5)):
            i, k = int(at * SR), int(ln * SR)
            tt = tvec(k)
            env = np.interp(tt, [0, 0.03, ln - 0.12, ln], [0, 1, 0.8, 0])
            for c in (-7, 7):
                f = hz(m) * 2 ** (c / 1200)
                x[i:i + k] += (np.sin(2 * np.pi * f * tt) + 0.11 * np.sin(6 * np.pi * f * tt)) * env
        x = lowpass(x, 900)
    elif kind == "footstep":  # soft unpitched footstep / hop: padded noise thud, heel-toe or one hop
        n = int(0.09 * SR)
        x = np.zeros(n)
        for at, a in ((0.0, 1.0), ((0.028, 0.036, 0.0)[v], (0.55, 0.45, 0.0)[v])):
            if a:
                i = int(at * SR)
                tt = tvec(n - i)
                x[i:] += a * r.standard_normal(n - i) * np.exp(-tt * (70 + 10 * v)) * np.minimum(1, tt / 0.002)
        x = lowpass(bandpass(x, 90 + 20 * v, 520 + 60 * v), 700)
    elif kind == "stamp":    # rubber stamp: weighty thump, paper slap, a small clack
        n = int(0.4 * SR)
        t = tvec(n)
        f = 46 + (60 + 8 * v) * np.exp(-t * 38)
        x = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13) * np.minimum(1, t / 0.001)
             + 0.4 * np.sin(2 * np.pi * (170 + 10 * v) * t) * np.exp(-t * 30) * np.minimum(1, t / 0.001)
             + 0.55 * bandpass(r.standard_normal(n), 220, 1200) * np.exp(-t * 60)
             + 0.15 * highpass(r.standard_normal(n), 2500) * np.exp(-t * 300))
    elif kind == "click":    # neutral soft click for kinds this script does not know
        n = int(0.02 * SR)
        t = tvec(n)
        x = (bandpass(r.standard_normal(n), 1200, 5000) * np.exp(-t * 350)
             + 0.3 * np.sin(2 * np.pi * (1000 + 80 * v) * t) * np.exp(-t * 300))
    else:
        raise KeyError(kind)
    return fade_tail(norm_peak(x), 0.005)


def step_tone(m, v, fast):
    """Numbered step marker: one mallet note at a scale degree; shorter in a fast replay."""
    length = 0.2 if fast else 0.55
    n = int(length * SR)
    t = tvec(n)
    f = hz(m)
    x = _mallet_note(f, t, (0.3, 0.22, 0.26)[v], 14 if fast else 5.5)
    if v == 1:
        x += 0.06 * np.sin(6 * np.pi * f * t) * np.exp(-t * 20)
    return fade_tail(norm_peak(lowpass(x, 3500, 1)), 0.015)


def timeline_groups(tl):
    """Group ids in timeline order (DEFAULT_GROUPS when the timeline has no groups list)."""
    return tuple(g["id"] for g in tl.get("groups") or []) or DEFAULT_GROUPS


def load_events(work, groups=DEFAULT_GROUPS, digests=None):
    """Merge sfx-events-<G>.json that exist, for G in groups. Returns (events, found, missing, problems):
    a file that does not parse counts as missing; rows without a numeric t or a kind are skipped and
    counted. digests (a dict), when given, gets the sha256 of each file read."""
    events, found, missing, problems = [], [], [], []
    for grp in groups:
        path = work / f"sfx-events-{grp}.json"
        if not path.exists():
            missing.append(grp)
            continue
        try:
            raw = path.read_bytes()
            if digests is not None:
                digests[grp] = hashlib.sha256(raw).hexdigest()
            data = json.loads(raw.decode("utf-8"))
            if isinstance(data, dict):
                data = data.get("events", [])
            if not isinstance(data, list):
                raise TypeError("expected a list of events")
        except (json.JSONDecodeError, TypeError, UnicodeDecodeError) as exc:
            problems.append({"group": grp, "problem": f"unreadable, treated as missing: {str(exc)[:160]}"})
            missing.append(grp)
            if digests is not None:
                digests.pop(grp, None)
            continue
        rows, bad = [], 0
        for e in data:
            try:
                rows.append(dict(e, t=float(e["t"]), kind=str(e["kind"]), group=grp))
            except (KeyError, TypeError, ValueError):
                bad += 1
        if bad:
            problems.append({"group": grp, "problem": f"{bad} event(s) without a numeric t or a kind, skipped"})
        found.append(grp)
        events += rows
    return events, found, missing, problems


def make_basis(unit, root=None):
    """Write <unit>/work/sfx-basis.json from the current timeline and events files (once: refuses to
    overwrite). Run it before any insert scene exists, while every events file matches the timeline."""
    work = Path(root or ROOT or coursekit.find_course()) / unit / "work"
    out = work / BASIS
    if out.exists():
        raise SoundError(f"{out} exists; it is written once, before any insert (remove it by hand only to "
                         "declare every events file current again)")
    tl = load_json(work / "timeline.json")
    fps = int(tl["fps"])
    scenes = {s["id"]: {"start_f": s["start_f"], "dur_f": s["dur_f"], "group": s["group"]} for s in tl["scenes"]}
    derived = render_starts(scenes)
    for s in tl["scenes"]:
        scenes[s["id"]]["start_f_in_group"] = s.get("start_f_in_group", derived[s["id"]])
    files, outside = {}, {}
    for grp in timeline_groups(tl):
        path = work / f"sfx-events-{grp}.json"
        if not path.exists():
            continue
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        data = data.get("events", []) if isinstance(data, dict) else data
        files[grp] = {"sha256": hashlib.sha256(raw).hexdigest(), "events": len(data)}
        far = [e for e in data if not in_scene(e, scenes, fps)]
        if far:
            outside[grp] = len(far)
    basis = {"unit": unit, "fps": fps, "total_f": tl["total_f"], "made": time.strftime("%Y-%m-%d %H:%M:%S"),
             "note": "Scene starts of the timeline these sfx-events files were written on (sound.py re-times "
                     "a file whose sha256 still matches). Written once; never edit.",
             "scenes": scenes, "files": files}
    out.write_text(json.dumps(basis, ensure_ascii=False, indent=1) + "\n")
    return basis, outside


def in_scene(e, scenes, fps):
    """True when the event lies inside its own scene's film span, give or take one frame."""
    s = scenes.get(e.get("scene"))
    if s is None:
        return False
    f = float(e["t"]) * fps
    return s["start_f"] - 1 <= f <= s["start_f"] + s["dur_f"] + 1


def render_starts(scenes):
    """{sid: start_f_in_group} of a basis' scenes: stored, or (older basis files) the sum of the earlier
    scenes of the same group in film order."""
    out, pos = {}, Counter()
    for sid, s in sorted(scenes.items(), key=lambda kv: kv[1]["start_f"]):
        out[sid] = s.get("start_f_in_group", pos[s["group"]])
        pos[s["group"]] += s["dur_f"]
    return out


def film_shift(segments, r):
    """Film frame minus render frame for render frame r of a group: from the segment holding r (the first
    or last segment for a frame before or after the render)."""
    seg = segments[0] if r < segments[0]["src_start_f"] else segments[-1]
    for s in segments:
        if s["src_start_f"] <= r < s["src_start_f"] + s["dur_f"]:
            seg = s
    return seg["film_start_f"] - seg["src_start_f"]


def retime_events(events, digests, basis, tl):
    """Move the events of every file still matching its basis hash onto the current timeline, in place.
    Each event goes through its group's render: basis film time → frame in the render (from its scene's
    basis start) → current film time via the group's current segments. So it stays on the picture it was
    made for when inserts split the group or a boundary inside it moves (lead_in). Returns the report
    section."""
    fps = int(tl["fps"])
    cur = {s["id"]: {"start_f": s["start_f"], "dur_f": s["dur_f"]} for s in tl["scenes"]}
    segs = {g["id"]: g.get("segments") or [{"film_start_f": g["start_f"], "src_start_f": 0, "dur_f": g["dur_f"]}]
            for g in tl.get("groups") or [] if "segments" in g or "start_f" in g}
    info = {"basis": BASIS if basis else None, "groups": {}, "problems": [], "outside_own_scene": {}}
    if basis and int(basis.get("fps", fps)) != fps:
        info["problems"].append(f"{BASIS} is at {basis['fps']} fps, the timeline at {fps}: nothing re-timed")
        basis = None
    known = (basis or {}).get("files", {})
    old_pos = render_starts(basis["scenes"]) if basis else {}
    for grp, digest in digests.items():
        status = ("no basis" if basis is None else "new" if grp not in known
                  else "basis" if known[grp]["sha256"] == digest else "rewritten")
        info["groups"][grp] = {"status": status, "events": 0, "shifted": 0, "scenes": {}}
    retimed = set()
    for k, e in enumerate(events):
        g = info["groups"].get(e["group"])
        if g is None:
            continue
        g["events"] += 1
        if g["status"] != "basis":
            continue
        sid, grp = e.get("scene"), e["group"]
        b = basis["scenes"].get(sid)
        if b is None or b["group"] != grp or grp not in segs:
            info["problems"].append(f"group {grp}: event at {e['t']} s has scene {sid!r}, not a basis scene of this group "
                                    "in a group of the timeline; left where it was")
            continue
        base = b["start_f"] - old_pos[sid]               # basis film frame minus render frame for this scene
        r = round(e["t"] * fps) - base                   # the render frame the event was made for
        d = film_shift(segs[grp], r) - base
        row = g["scenes"].setdefault(sid, {"events": 0, "delta_f": {}})
        row["events"] += 1
        row["delta_f"][str(d)] = row["delta_f"].get(str(d), 0) + 1
        if d:
            e["t"] = round(e["t"] + d / fps, 6)
            g["shifted"] += 1
        retimed.add(k)
    for k, e in enumerate(events):
        # a re-timed event must land in its group's film segments; any other event in its own scene
        ok = in_segments(e, segs.get(e["group"], []), fps) if k in retimed else in_scene(e, cur, fps)
        if not ok:
            far = info["outside_own_scene"].setdefault(e["group"], {"count": 0, "first": []})
            far["count"] += 1
            if len(far["first"]) < 10:
                far["first"].append({"t": round(e["t"], 3), "scene": e.get("scene"), "kind": e["kind"]})
    return info


def in_segments(e, segments, fps):
    """True when the event lies inside one of its group's film segments, give or take one frame."""
    f = float(e["t"]) * fps
    return any(s["film_start_f"] - 1 <= f <= s["film_start_f"] + s["dur_f"] + 1 for s in segments)


def plan_sfx(events, total):
    """Order events, pick rotating variants, levels, pans and step pitches. Returns (placed, info)."""
    evs = sorted(events, key=lambda e: float(e["t"]))          # stable: group order breaks ties
    counts, unknown, rot = Counter(), Counter(), Counter()
    placed, skipped = [], []
    last_t, run_n, run_v = {}, Counter(), {}
    for i, e in enumerate(evs):
        t, kind = float(e["t"]), str(e["kind"])
        counts[kind] += 1
        if not 0 <= t < total:
            skipped.append({"t": t, "kind": kind, "group": e.get("group")})
            continue
        k = kind if kind in KINDS else "click"
        if k == "click":
            unknown[kind] += 1
        note = str(e.get("note") or "").strip()
        lens = k == "step" and note.lower().startswith("lens")
        if k == "step" and not lens and not NUMBERED_STEP.search(note):
            k = "footstep"
        v = rot[k] % 3
        rot[k] += 1
        r = np.random.default_rng([SEED, 5, i])
        p = {"t": t, "kind": k, "src": kind, "v": v, "gain_db": KIND_DB[k] + r.uniform(-1.0, 1.0),
             "pan": 0.5 + r.uniform(-0.08, 0.08), "scene": e.get("scene"), "note": note, "thin_db": 0.0,
             "semis": 0.0, "lens": lens}
        # same-kind run: progressive cut, recovering after a gap
        gap = t - last_t[k] if k in last_t else math.inf
        last_t[k] = t
        if gap < THIN_GAP_KIND.get(k, THIN_GAP):
            run_n[k] += 1
        else:
            run_n[k], run_v[k] = 0, v
        if run_n[k]:
            p["thin_db"] = min(THIN_STEP_DB * run_n[k], THIN_FLOOR_DB)
            if k == "pop":    # a run of pops keeps the leader's sound and climbs: a flourish
                p["v"], p["semis"] = run_v[k], min(POP_CLIMB * run_n[k], POP_CLIMB_MAX)
        if k == "flap" and gap < FLAP_GAP:
            p["thin_db"] = max(p["thin_db"], 3.0 + 6.0 * (1 - gap / FLAP_GAP))
            p["pan"] = 0.5 + (0.14 if run_n[k] % 2 else -0.14) + r.uniform(-0.05, 0.05)
        placed.append(p)

    # steps: one scale degree up per step within a scene; back to the root on a new scene or after a
    # long gap. A fast replay (six within 4 s) is shorter and replays the run from the root, so it
    # plays "the six notes again, fast" (ch01 STORYBOARD S08) while still rising; its notes are not
    # thinned, the replay is meant to be busy. Steps whose note starts with "lens" (the lens walking
    # back from 6 toward 1, ch01 S09) are their own run: down from the sixth degree, 6 dB quieter.
    steps = [p for p in placed if p["kind"] == "step"]
    rising = [p for p in steps if not p["lens"]]
    for p in steps:
        p["fast"] = False
    for j in range(len(rising) - FAST_STEPS + 1):
        if rising[j + FAST_STEPS - 1]["t"] - rising[j]["t"] <= FAST_SPAN:
            for p in rising[j:j + FAST_STEPS]:
                p["fast"] = True
                p["thin_db"] = 0.0
    for run, first, step in ((rising, 0, 1), ([p for p in steps if p["lens"]], LENS_DEGREE, -1)):
        prev = None
        for p in run:
            fresh = (prev is None or p["scene"] != prev["scene"] or p["t"] - prev["t"] > STEP_RESET
                     or (p["fast"] and not prev["fast"]))
            p["degree"] = first if fresh else prev["degree"] + step
            p["midi"] = scale_midi(p["degree"])
            if p["lens"]:
                p["gain_db"] -= LENS_DB
            prev = p

    thinned = Counter(label(p) for p in placed if p["thin_db"] > 0)
    footsteps = sum(p["kind"] == "footstep" for p in placed)
    info = {"counts": dict(sorted(counts.items())), "unknown_kinds": dict(sorted(unknown.items())),
            "out_of_range": skipped, "thinned": dict(sorted(thinned.items())),
            "step_classes": {"pitched": len(steps), "of_which_lens": sum(p["lens"] for p in steps),
                             "unpitched_footstep": footsteps},
            "steps": [{"t": round(p["t"], 3), "scene": p["scene"], "note": p["note"], "degree": p["degree"],
                       "midi": p["midi"], "fast": p["fast"], "lens": p["lens"]} for p in steps],
            "busy_windows": busy_windows(placed)}
    return placed, info


def label(p):
    """Report name of a placed event: its kind as written, or "footstep" for an unpitched step."""
    return "footstep" if p["kind"] == "footstep" else p["src"]


def busy_windows(placed, span=2.0, limit=8):
    """Stretches where more than `limit` effects fall within `span` seconds (listed in the report)."""
    ts = [p["t"] for p in placed]
    out, j = [], 0
    for i, t in enumerate(ts):
        while j < len(ts) and ts[j] < t + span:
            j += 1
        if j - i <= limit:
            continue
        if out and i <= out[-1]["_last"]:          # overlaps the previous busy stretch: extend it
            w = out[-1]
            w["_last"], w["max_in_window"] = j - 1, max(w["max_in_window"], j - i)
        else:
            out.append({"_first": i, "_last": j - 1, "max_in_window": j - i})
    windows = []
    for w in out:
        evs = placed[w["_first"]:w["_last"] + 1]
        windows.append({"start": round(evs[0]["t"], 3), "end": round(evs[-1]["t"], 3), "events": len(evs),
                        "max_in_window": w["max_in_window"],
                        "kinds": dict(sorted(Counter(label(p) for p in evs).items()))})
    return windows


def event_wave(p):
    """The placed event as stereo samples, at its level (gain, jitter, thinning, speech trim)."""
    if p["kind"] == "step":
        x = step_tone(p["midi"], p["v"], p["fast"])
    elif p["kind"] == "pop":
        x = pop_tone(p["v"], p["semis"])
    else:
        x = sfx_variant(p["kind"], p["v"])
    amp = 10 ** ((p["gain_db"] - p["thin_db"] - p.get("trim_db", 0.0)) / 20)
    if x.ndim == 2:
        return x * amp
    # mono: balance pan (the nearer channel at unity, the other turned down), so no channel ever
    # exceeds the event's level and KIND_DB (+ jitter) is its peak
    pan = p["pan"]
    return np.stack([x * (amp * min(1.0, 2 * (1 - pan))), x * (amp * min(1.0, 2 * pan))], 1)


def band_power(x):
    """Per-sample power in the speech band, averaged over channels."""
    return np.mean(bandpass(x, *SPEECH_BAND) ** 2, axis=1)


def max_window_db(pw, w):
    if len(pw) <= w:
        return 10 * math.log10(float(np.mean(pw)) + 1e-30)
    c = np.concatenate([[0.0], np.cumsum(pw)])
    return 10 * math.log10(float(np.max(c[w:] - c[:-w])) / w + 1e-30)


def load_voice_band(work):
    """Speech-band power of the narration (read only), or None when there is no narration."""
    path = work / "narration.wav"
    if not path.exists():
        return None
    voice, sr = sf.read(str(path), dtype="float64", always_2d=True)
    if sr != SR:
        raise SoundError(f"{path.name} is {sr} Hz, expected {SR}")
    return band_power(voice).astype(np.float32)


def trim_for_speech(placed, voice_pw):
    """Trim each sustained effect that sounds over speech so its 1-4 kHz level (max 50 ms RMS over its
    first 0.4 s) stays SPEECH_MARGIN_DB under the voice's mean level there, by at most
    SPEECH_MAX_TRIM_DB."""
    trims = []
    for p in placed:
        p["trim_db"] = 0.0
        if voice_pw is None or p["kind"] not in SPEECH_TRIM_KINDS:
            continue
        x = event_wave(p)
        i = int(round(p["t"] * SR))
        k = min(len(x), int(SPEECH_SPAN * SR))
        seg = voice_pw[i:i + k]
        if not len(seg):
            continue
        voice_db = 10 * math.log10(float(np.mean(seg)) + 1e-30)
        if voice_db < SPEECH_FLOOR_DBFS:
            continue
        excess = max_window_db(band_power(x[:k]), int(0.05 * SR)) - (voice_db - SPEECH_MARGIN_DB)
        if excess > 0:
            p["trim_db"] = round(min(excess, SPEECH_MAX_TRIM_DB), 2)
            trims.append({"t": round(p["t"], 3), "kind": p["src"], "trim_db": p["trim_db"]})
    return {"narration": voice_pw is not None, "count": len(trims),
            "max_db": max((tr["trim_db"] for tr in trims), default=0.0), "events": trims}


def make_sfx(placed, n):
    buf = np.zeros((n + 2 * SR, 2), np.float32)
    for p in placed:
        x = event_wave(p)
        i = int(round(p["t"] * SR))
        buf[i:i + len(x)] += x
    buf = fade_tail(buf[:n].copy(), 0.005)
    peak = float(np.max(np.abs(buf)))
    if peak > 10 ** (SFX_PEAK_CAP_DB / 20):
        buf *= np.float32(10 ** (SFX_PEAK_DB / 20) / peak)
    return buf


# ------------------------------------------------------------------ build

def write_wav(path, x):
    sf.write(str(path), np.clip(x, -1.0, 1.0 - 2 ** -23).astype(np.float64), SR, subtype="PCM_24")


def stem_stats(path):
    if not path.exists():
        return {"built": False}
    x, _ = sf.read(str(path), dtype="float64", always_2d=True)
    active = np.any(x != 0, axis=1)
    return {"built": True, "seconds": round(len(x) / SR, 4), "samples": len(x),
            "peak_dbfs": dbfs(float(np.max(np.abs(x)))),
            "rms_dbfs": dbfs(float(np.sqrt(np.mean(x ** 2)))),
            "rms_where_sounding_dbfs": dbfs(float(np.sqrt(np.mean(x[active] ** 2)))) if active.any() else None}


def load_json(path):
    if not path.exists():
        raise SoundError(f"missing {path}")
    return json.loads(path.read_text())


def build(unit, only=None, root=None, quiet=False):
    work = Path(root or ROOT or coursekit.find_course()) / unit / "work"
    tl = load_json(work / "timeline.json")
    fps, total_f = int(tl["fps"]), int(tl["total_f"])
    if SR % fps:
        raise SoundError(f"fps {fps} does not divide {SR}")
    n = total_f * (SR // fps)
    total = n / SR
    cue_t = {c["id"]: float(c["t"]) for c in load_json(work / "cues.json")}
    seed = (SEED, zlib.crc32(unit.encode()))

    runs, states, ignored = plan_bed(load_json(work / "bed-map.json"), cue_t, total)
    groups, digests = timeline_groups(tl), {}
    events, found, missing, problems = load_events(work, groups, digests)
    stray = sorted(p.name for p in work.glob("sfx-events-*.json") if p.stem[len("sfx-events-"):] not in groups)
    basis = load_json(work / BASIS) if (work / BASIS).exists() else None
    retime = retime_events(events, digests, basis, tl)
    placed, sinfo = plan_sfx(events, total)
    sinfo["speech_trims"] = trim_for_speech(placed, load_voice_band(work))

    if only in (None, "bed"):
        write_wav(work / "bed.wav", make_bed(runs, n, seed))
    if only in (None, "sfx"):
        write_wav(work / "sfx.wav", make_sfx(placed, n))

    report = {
        "unit": unit,
        "film": {"fps": fps, "total_f": total_f, "seconds": round(total, 4), "samples": n},
        "bed": {
            "key": "E major", "bpm": BPM,
            "form": {"A": " ".join(FORM["A"]), "B": " ".join(FORM["B"])},
            "states": states,
            "runs": [{"start": round(r["start"], 3), "end": round(r["end"], 3), "ends": r["ends"],
                      "downbeat_grid_from": round(r["origin"], 3), "bars": run_bars(r),
                      "resolve_chord_at": None if r["resolve_at"] is None else round(r["resolve_at"], 3)}
                     for r in runs],
            "ignored_changes": ignored,
            **stem_stats(work / "bed.wav"),
        },
        "sfx": {"groups_found": found, "missing_groups": missing, "event_file_problems": problems,
                "ignored_event_files": stray, "retime": retime,
                "events": len(events), **sinfo, **stem_stats(work / "sfx.wav")},
        "missing_groups": missing,
    }
    (work / "sound-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    if not quiet:
        print_summary(report)
    return report


def print_summary(rep):
    bed, sfx = rep["bed"], rep["sfx"]
    print(f"{rep['unit']}: film {rep['film']['seconds']} s = {rep['film']['samples']} samples")
    print("  bed states: " + ", ".join(
        f"{s['state']}@{s['t']:.3f}" + (f" (chord {s['chord_at']:.3f})" if "chord_at" in s else "")
        for s in bed["states"]))
    if bed["ignored_changes"]:
        print(f"  bed: ignored changes after resolve / past the end: {bed['ignored_changes']}")
    if bed.get("built"):
        print(f"  bed.wav peak {bed['peak_dbfs']} dBFS, RMS {bed['rms_dbfs']} dBFS "
              f"({bed['rms_where_sounding_dbfs']} where sounding)")
    print(f"  sfx groups found {sfx['groups_found'] or 'none'}; missing {sfx['missing_groups'] or 'none'}")
    for u in sfx["event_file_problems"]:
        print(f"  sfx group {u['group']}: {u['problem']}")
    if sfx["ignored_event_files"]:
        print(f"  sfx files for groups not in the timeline, ignored: {sfx['ignored_event_files']}")
    rt = sfx["retime"]
    for grp, g in rt["groups"].items():
        moved = ", ".join(f"{sid} " + " / ".join(f"{int(d):+d} f" + (f" ×{n}" if len(r["delta_f"]) > 1 else "")
                                                 for d, n in r["delta_f"].items())
                          for sid, r in g["scenes"].items() if set(r["delta_f"]) != {"0"})
        print(f"  sfx {grp}: {g['status']}" + (f", {g['shifted']} of {g['events']} events re-timed ({moved or 'no scene moved'})"
                                              if g["status"] == "basis" else f", {g['events']} events as written"))
    for p in rt["problems"]:
        print(f"  sfx re-time: {p}")
    for grp, far in rt["outside_own_scene"].items():
        print(f"  sfx {grp}: {far['count']} events outside their own scene (first {far['first'][:3]})")
    print(f"  sfx events {sfx['events']}: {sfx['counts']}")
    if sfx["unknown_kinds"]:
        print(f"  sfx unknown kinds (soft click): {sfx['unknown_kinds']}")
    if sfx["out_of_range"]:
        print(f"  sfx events outside the film, skipped: {len(sfx['out_of_range'])}")
    sc = sfx["step_classes"]
    print(f"  steps: {sc['pitched']} pitched ({sc['of_which_lens']} lens), {sc['unpitched_footstep']} unpitched"
          + "".join(f"\n    {s['t']:8.3f} {s['scene']} {'lens' if s['lens'] else 'fast' if s['fast'] else '    '}"
                    f" degree {s['degree']:2d}  {s['note']}" for s in sfx["steps"]))
    if sfx["thinned"]:
        print(f"  sfx thinned in same-kind runs: {sfx['thinned']}")
    for w in sfx["busy_windows"]:
        print(f"  sfx busy: {w['start']:.3f}-{w['end']:.3f} s, up to {w['max_in_window']} in 2 s: {w['kinds']}")
    tr = sfx["speech_trims"]
    if tr["count"]:
        print(f"  sfx trimmed under speech: {tr['count']} events, up to {tr['max_db']} dB")
    if sfx.get("built"):
        print(f"  sfx.wav peak {sfx['peak_dbfs']} dBFS, RMS {sfx['rms_dbfs']} dBFS" if sfx["peak_dbfs"] is not None
              else "  sfx.wav silent (no events yet)")


def main(argv=None):
    global ROOT
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("unit", help="unit folder name, e.g. u01")
    ap.add_argument("--course", help="course folder (default: COURSE_ROOT, or the nearest parent with course.json)")
    ap.add_argument("--only", choices=("bed", "sfx"), help="rebuild one stem (the report is always rewritten)")
    ap.add_argument("--make-basis", action="store_true",
                    help=f"write work/{BASIS} from the current timeline and events files (once, before any insert)")
    args = ap.parse_args(argv)
    ROOT = coursekit.find_course(args.course)
    try:
        if args.make_basis:
            basis, outside = make_basis(args.unit)
            print(f"{args.unit}: wrote work/{BASIS}: {len(basis['scenes'])} scene starts, events files "
                  + ", ".join(f"{g} ({f['events']})" for g, f in basis["files"].items())
                  + (f"; events outside their own scene: {outside}" if outside else "; every event inside its scene"))
            return 0
        build(args.unit, args.only)
    except SoundError as exc:
        print(f"sound.py: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
