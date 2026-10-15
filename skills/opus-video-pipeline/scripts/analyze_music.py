#!/usr/bin/env python3
"""Stage 2 (Remotion / custom engines) — analyze master.wav into timeline.json.

Do NOT run this for the HyperFrames engine: its music-to-video skill ships its own analyzer
(analyze-beatgrid.py → audiomap.json) and expects to be the only source of beat timing.

What it measures (all times are float seconds; convert to frames only inside the renderer):
  tempo      librosa beat tracking + least-squares grid fit (true BPM + phase + residual).
             Half/double-tempo is NOT auto-corrected — candidates are reported, ambiguity is
             flagged, and --bpm-hint picks the right octave (Suno style prompts often state BPM).
  beats      fitted grid when the track is steady, raw tracker beats when tempo drifts.
  downbeats  4/4 phase chosen by kick + harmonic-change strength (confidence reported).
  sections   agglomerative segmentation of beat-synchronous chroma+MFCC, snapped to downbeats,
             each with an energy level (low/mid/high) relative to the song.
  key_moments surges / breakdowns (≥3 dB section-to-section jumps), silences (hard stops), peak.
  onsets     kick / snare / hihat hits from band-limited onset envelopes, with strength 0..1.
  energy     0..1 loudness curve at 10 Hz.
  vocals     sung regions from the vocal stem (if --vocals is given).

Method credits: least-squares grid fit, band-split drum classes and "float seconds until the
last step" follow the beat-sync methodology in Vincentwei1021/video-shotcraft (Apache-2.0).
Optional --tracker beat_this uses CPJKU/beat_this (MIT) when installed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

try:
    import librosa
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
except ImportError as e:  # pragma: no cover
    sys.exit(f"[analyze] missing python deps ({e}). pip install librosa numpy scipy soundfile")

SR = 22050
HOP = 512
FRAME_SEC = HOP / SR


# ---------------------------------------------------------------- helpers
def band_env(y: np.ndarray, lo: float, hi: float) -> np.ndarray:
    hi = min(hi, SR / 2 * 0.95)
    sos = butter(4, [lo, hi], btype="band", fs=SR, output="sos")
    env = librosa.onset.onset_strength(y=sosfiltfilt(sos, y), sr=SR, hop_length=HOP)
    return env / (env.max() + 1e-9)


def sample(env: np.ndarray, times: np.ndarray) -> np.ndarray:
    idx = np.clip(np.round(np.asarray(times) / FRAME_SEC).astype(int), 0, len(env) - 1)
    return env[idx]


def fit_grid(beats: np.ndarray) -> tuple[float, float, np.ndarray, float]:
    """Least-squares fit t = t0 + n*T where n is the *integer beat number*, not the array index,
    so gaps (drumless intro/breakdown) don't bend the line. Two passes drop tracker outliers.
    Returns period, phase, residuals of inliers, inlier fraction."""
    T = float(np.median(np.diff(beats)))
    keep = np.ones(len(beats), bool)
    t0 = float(beats[0])
    for _ in range(3):
        n = np.round((beats - beats[0]) / T).astype(int)
        A = np.vstack([n[keep], np.ones(keep.sum())]).T
        (T, t0), *_ = np.linalg.lstsq(A, beats[keep], rcond=None)
        resid_all = beats - (t0 + n * T)
        keep = np.abs(resid_all) <= 0.06
        if keep.sum() < 8:
            keep = np.ones(len(beats), bool)
            break
    n = np.round((beats - beats[0]) / T).astype(int)
    resid = (beats - (t0 + n * T))[keep]
    return float(T), float(t0), resid, float(keep.mean())


def foote_novelty(feats: np.ndarray, half: int) -> np.ndarray:
    """Checkerboard-kernel novelty on a cosine self-similarity matrix (Foote 2000)."""
    X = feats / (np.linalg.norm(feats, axis=0, keepdims=True) + 1e-9)
    S = X.T @ X
    w = np.hanning(2 * half + 2)[1:-1]
    K = np.outer(w, w) * np.block([[np.ones((half, half)), -np.ones((half, half))],
                                   [-np.ones((half, half)), np.ones((half, half))]])
    P = np.pad(S, half, mode="edge")
    nov = np.array([np.sum(P[i:i + 2 * half, i:i + 2 * half] * K) for i in range(S.shape[0])])
    nov = np.maximum(nov, 0)
    return nov / (nov.max() + 1e-9)


def refine_phase(perc: np.ndarray, period: float, phase: float, duration: float) -> float:
    """Shift the grid (±50 ms, 2 ms steps) to maximise onset energy on grid points, using a
    5.8 ms-hop envelope. Removes the ~1-frame bias of the 23 ms analysis hop."""
    hop = 128
    env = librosa.onset.onset_strength(y=perc, sr=SR, hop_length=hop, n_fft=512)
    best, best_s = 0.0, -1.0
    for d in np.arange(-0.05, 0.0501, 0.002):
        g = make_grid(period, phase + d, duration)
        g = g[(g >= 0) & (g < duration)]
        s = float(env[np.clip(np.round(g / (hop / SR)).astype(int), 0, len(env) - 1)].sum())
        if s > best_s:
            best, best_s = float(d), s
    return phase + best


def make_grid(period: float, phase: float, duration: float) -> np.ndarray:
    k0 = int(np.ceil(-phase / period))
    k1 = int(np.floor((duration - phase) / period))
    return phase + np.arange(k0, k1 + 1) * period


def peaks(env: np.ndarray, delta: float = 0.08, wait_sec: float = 0.09) -> list[list[float]]:
    idx = librosa.util.peak_pick(env, pre_max=3, post_max=3, pre_avg=10, post_avg=10,
                                 delta=delta, wait=max(1, int(wait_sec / FRAME_SEC)))
    return [[round(float(i * FRAME_SEC), 3), round(float(env[i]), 3)] for i in idx]


def r3(xs) -> list[float]:
    return [round(float(x), 3) for x in xs]


# ---------------------------------------------------------------- trackers
def track_librosa(perc: np.ndarray, bpm_hint: float | None) -> np.ndarray:
    onset = librosa.onset.onset_strength(y=perc, sr=SR, hop_length=HOP)
    kw = {"start_bpm": bpm_hint} if bpm_hint else {}
    _, beats = librosa.beat.beat_track(onset_envelope=onset, sr=SR, hop_length=HOP,
                                       tightness=400, units="time", **kw)
    return np.asarray(beats, dtype=float)


def track_beat_this(path: Path) -> tuple[np.ndarray, np.ndarray] | None:
    try:
        from beat_this.inference import File2Beats  # type: ignore
        import torch  # type: ignore
    except ImportError:
        print("[analyze] beat_this not installed — falling back to librosa", file=sys.stderr)
        return None
    try:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        f2b = File2Beats(checkpoint_path="final0", device=device, dbn=False)
        beats, downbeats = f2b(str(path))
        return np.asarray(beats, float), np.asarray(downbeats, float)
    except Exception as e:  # network / checkpoint issues
        print(f"[analyze] beat_this failed ({e}) — falling back to librosa", file=sys.stderr)
        return None


# ---------------------------------------------------------------- main analysis
def analyze(master: Path, drums: Path | None, vocals: Path | None, fps: int,
            bpm_hint: float | None, tracker: str, n_sections: int | None) -> dict:
    duration = float(sf.info(str(master)).duration)
    y, _ = librosa.load(str(master), sr=SR, mono=True)
    harm, perc = librosa.effects.hpss(y)
    if drums:
        perc, _ = librosa.load(str(drums), sr=SR, mono=True)
        perc_src = "drum stem"
    else:
        perc_src = "hpss percussive"

    kick = band_env(perc, 40, 160)
    snare = np.maximum(band_env(perc, 150, 500), band_env(perc, 1000, 3000))
    hihat = band_env(perc, 6000, 14000)
    full = librosa.onset.onset_strength(y=perc, sr=SR, hop_length=HOP)
    full = full / (full.max() + 1e-9)

    # ---- beats
    bt_down = None
    used = "librosa"
    if tracker == "beat_this":
        res = track_beat_this(master)
        if res:
            raw_beats, bt_down = res
            used = "beat_this"
    if used == "librosa":
        raw_beats = track_librosa(perc, bpm_hint)
    if len(raw_beats) < 8:
        sys.exit("[analyze] too few beats detected — is this a rhythmic track? (try --tracker beat_this)")

    # Only beats that sit on a real percussive onset constrain the grid; in drumless passages the
    # tracker free-runs with a frame-quantized period and would bend the fit.
    support = np.array([full[max(0, i - 2):i + 3].max() for i in
                        np.clip(np.round(raw_beats / FRAME_SEC).astype(int), 0, len(full) - 1)])
    supported = raw_beats[support >= 0.15]
    fit_src = supported if len(supported) >= 8 else raw_beats
    T, t0, resid, inliers = fit_grid(fit_src)
    resid_ms = float(np.percentile(np.abs(resid), 95) * 1000)
    steady = resid_ms <= 25.0 and inliers >= 0.8
    if steady:
        t0 = refine_phase(perc, T, t0, duration)
    bpm = 60.0 / T

    # octave candidates — reported, chosen only by hint
    cands = [{"bpm": round(bpm * f, 2), "factor": f} for f in (0.5, 1.0, 2.0)]
    chosen_factor = 1.0
    if bpm_hint:
        chosen_factor = min(cands, key=lambda c: abs(c["bpm"] - bpm_hint))["factor"]
    period = T / chosen_factor
    bpm_final = 60.0 / period
    ambiguous = not (75 <= bpm_final <= 165) and bpm_hint is None

    if steady:
        beats = make_grid(period, t0, duration)
        beats = beats[(beats >= 0) & (beats < duration)]
    else:
        beats = raw_beats if chosen_factor == 1.0 else (
            raw_beats[::2] if chosen_factor == 0.5 else np.sort(np.concatenate([raw_beats, (raw_beats[:-1] + raw_beats[1:]) / 2])))

    # ---- downbeats (4/4)
    chroma = librosa.feature.chroma_cqt(y=harm, sr=SR, hop_length=HOP)
    chroma_nov = np.concatenate([[0], np.linalg.norm(np.diff(chroma, axis=1), axis=0)])
    chroma_nov = chroma_nov / (chroma_nov.max() + 1e-9)
    if bt_down is not None and len(bt_down) >= 2:
        downbeats = bt_down
        db_conf = 1.0
        db_src = "beat_this"
    else:
        scores = []
        for p in range(4):
            sel = beats[p::4]
            scores.append(float(sample(kick, sel).mean() + sample(chroma_nov, sel).mean()))
        order = np.argsort(scores)[::-1]
        best = int(order[0])
        downbeats = beats[best::4]
        db_conf = float((scores[order[0]] - scores[order[1]]) / (scores[order[0]] + 1e-9))
        db_src = "kick+harmonic heuristic"

    # ---- sections: beat-synchronous timbre/harmony/loudness features
    beat_frames = librosa.time_to_frames(beats, sr=SR, hop_length=HOP)
    mfcc = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=13, hop_length=HOP)
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=HOP)[0]
    rms_db = librosa.amplitude_to_db(rms, ref=np.max)
    n_fr = min(chroma.shape[1], mfcc.shape[1], len(rms_db))
    feats = np.vstack([chroma[:, :n_fr], mfcc[:, :n_fr], 3 * rms_db[None, :n_fr] / 10.0])
    feats = (feats - feats.mean(axis=1, keepdims=True)) / (feats.std(axis=1, keepdims=True) + 1e-9)
    sync = librosa.util.sync(feats, beat_frames, aggregate=np.median)
    # sync column 0 = [0, first beat), column i = [beat i-1, beat i)
    edge_times = np.concatenate([[0.0], beats])

    def snap(t: float) -> float:
        if len(downbeats) == 0:
            return t
        j = int(np.argmin(np.abs(downbeats - t)))
        return float(downbeats[j]) if abs(downbeats[j] - t) <= 2.1 * period else t

    def col_time(i: int) -> float:
        return float(edge_times[min(int(i), len(edge_times) - 1)])

    cands: list[tuple[float, float]] = []  # (time, score)
    if n_sections:  # forced count → agglomerative clustering
        k = max(2, min(n_sections, sync.shape[1] - 1))
        cands = [(col_time(i), 1.0) for i in librosa.segment.agglomerative(sync, k) if i > 0]
    else:
        from scipy.signal import find_peaks
        # (a) timbre/harmony change: Foote novelty with a 4-bar half-kernel (ignores chord cycles)
        nov = foote_novelty(sync, 16)
        pk, _ = find_peaks(nov, height=float(np.median(nov) + nov.std()), distance=8)
        cands += [(col_time(i), float(nov[i])) for i in pk]
        # (b) loudness change between consecutive bars (drums entering, chorus lift, drops)
        bar_db = []
        for i in range(0, len(beat_frames) - 4, 4):
            a, b = int(beat_frames[i]), int(beat_frames[i + 4])
            bar_db.append(float(np.mean(rms_db[a:max(b, a + 1)])))
        for j in range(1, len(bar_db)):
            jump = abs(bar_db[j] - bar_db[j - 1])
            if jump >= 3.0:
                cands.append((col_time(4 * j + 1), 1.0 + jump / 10.0))  # col 4j+1 starts at beats[4j]

    # strongest boundary wins inside a 2-bar neighbourhood; sections ≥ 2 bars
    min_gap = max(4.0, 8 * period)
    accepted: list[float] = []
    for t, _score in sorted(((snap(t), s) for t, s in cands), key=lambda c: -c[1]):
        if min_gap <= t <= duration - min_gap and all(abs(t - a) >= min_gap for a in accepted):
            accepted.append(t)
    edges = [0.0] + sorted(round(t, 3) for t in accepted) + [round(duration, 3)]

    sections = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        fa, fb = int(a / FRAME_SEC), max(int(a / FRAME_SEC) + 1, int(b / FRAME_SEC))
        sections.append({"id": f"S{i + 1}", "start": round(a, 3), "end": round(b, 3),
                         "energy_db": round(float(np.mean(rms_db[fa:fb])), 2),
                         "beats": int(((beats >= a) & (beats < b)).sum())})
    e = np.array([s["energy_db"] for s in sections])
    lo_q, hi_q = np.quantile(e, [1 / 3, 2 / 3]) if len(e) >= 3 else (e.min(), e.max())
    for s in sections:
        s["level"] = "high" if s["energy_db"] >= hi_q else ("low" if s["energy_db"] <= lo_q else "mid")

    # ---- key moments
    moments = []
    for prev, cur in zip(sections, sections[1:]):
        jump = cur["energy_db"] - prev["energy_db"]
        if jump >= 3.0:
            moments.append({"t": cur["start"], "type": "surge", "db": round(jump, 2)})
        elif jump <= -3.0:
            moments.append({"t": cur["start"], "type": "breakdown", "db": round(jump, 2)})
    peak = max(sections, key=lambda s: s["energy_db"])
    moments.append({"t": peak["start"], "type": "peak_section", "section": peak["id"]})
    quiet = rms_db < -45.0
    t_q, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * FRAME_SEC >= 0.4:
                t_q.append([round(start * FRAME_SEC, 3), round(i * FRAME_SEC, 3)])
            start = None
    for a, b in t_q:
        if 0.5 < a < duration - 1.0:
            moments.append({"t": a, "type": "silence", "until": b})
    moments.sort(key=lambda m: m["t"])

    # ---- energy curve @10 Hz
    hop10 = int(SR / 10)
    rms10 = librosa.feature.rms(y=y, frame_length=hop10 * 2, hop_length=hop10)[0]
    db10 = librosa.amplitude_to_db(rms10, ref=np.max)
    energy = np.clip((db10 + 50) / 50, 0, 1)

    # ---- vocal activity
    vocal_regions = None
    if vocals:
        yv, _ = librosa.load(str(vocals), sr=SR, mono=True)
        vdb = librosa.amplitude_to_db(librosa.feature.rms(y=yv, frame_length=2048, hop_length=HOP)[0], ref=np.max)
        active = vdb > -35.0
        vocal_regions, s0 = [], None
        for i, a in enumerate(np.append(active, False)):
            if a and s0 is None:
                s0 = i
            elif not a and s0 is not None:
                if (i - s0) * FRAME_SEC >= 0.3:
                    vocal_regions.append([round(s0 * FRAME_SEC, 3), round(i * FRAME_SEC, 3)])
                s0 = None
        merged_v = []
        for a, b in vocal_regions:  # bridge breaths shorter than 0.6 s
            if merged_v and a - merged_v[-1][1] < 0.6:
                merged_v[-1][1] = b
            else:
                merged_v.append([a, b])
        vocal_regions = merged_v

    notes = []
    if not steady:
        notes.append(f"Tempo drifts (grid residual {resid_ms:.0f} ms): beats are raw tracker output, not a fixed grid. Cut on beats_sec, not on a computed period.")
    if ambiguous:
        notes.append(f"Tempo {bpm_final:.1f} BPM is outside 75–165: possible half/double-time. Confirm with the user or re-run with --bpm-hint.")
    if db_conf < 0.1:
        notes.append("Downbeat phase is uncertain (low confidence). Verify bar 1 by ear or in the preview before locking cuts to bars.")

    return {
        "schema": "opus-video-pipeline/timeline@1",
        "source": str(master),
        "duration_sec": round(duration, 3),
        "fps": fps,
        "duration_frames": int(round(duration * fps)),
        "tempo": {
            "bpm": round(bpm_final, 2), "period_sec": round(period, 5), "phase_sec": round(t0, 4),
            "grid_residual_ms": round(resid_ms, 1), "steady": steady, "octave_ambiguous": ambiguous,
            "candidates": cands, "tracker": used, "percussion_source": perc_src,
        },
        "beats_sec": r3(beats),
        "downbeats_sec": r3(downbeats),
        "downbeat_confidence": round(db_conf, 3),
        "downbeat_source": db_src,
        "sections": sections,
        "key_moments": moments,
        "onsets": {"kick": peaks(kick), "snare": peaks(snare), "hihat": peaks(hihat, delta=0.12),
                   "accents": [p for p in peaks(full) if p[1] >= 0.6]},
        "energy": {"hz": 10, "values": r3(energy)},
        "vocal_regions": vocal_regions,
        "notes": notes,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--master", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path, help="timeline.json path")
    ap.add_argument("--drums", type=Path, help="drum stem (improves beats/onsets)")
    ap.add_argument("--vocals", type=Path, help="vocal stem (adds vocal_regions)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--bpm-hint", type=float, help="known BPM (e.g. from the Suno style prompt) to resolve half/double time")
    ap.add_argument("--tracker", choices=["librosa", "beat_this"], default="librosa")
    ap.add_argument("--sections", type=int, help="force number of sections (default: ~1 per 18 s)")
    args = ap.parse_args()

    tl = analyze(args.master, args.drums if args.drums and args.drums.exists() else None,
                 args.vocals if args.vocals and args.vocals.exists() else None,
                 args.fps, args.bpm_hint, args.tracker, args.sections)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(tl, indent=1, ensure_ascii=False))

    t = tl["tempo"]
    print(f"[analyze] {tl['duration_sec']:.2f}s | {t['bpm']} BPM ({'steady' if t['steady'] else 'drifting'}, residual {t['grid_residual_ms']} ms, {t['tracker']})")
    print(f"[analyze] {len(tl['beats_sec'])} beats, {len(tl['downbeats_sec'])} bars, downbeat conf {tl['downbeat_confidence']}")
    for s in tl["sections"]:
        print(f"           {s['id']:>3} {s['start']:7.2f}–{s['end']:7.2f}s  {s['level']:<4} {s['energy_db']:6.1f} dB")
    for n in tl["notes"]:
        print(f"[analyze] NOTE: {n}")


if __name__ == "__main__":
    main()
