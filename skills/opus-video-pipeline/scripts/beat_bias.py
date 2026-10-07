#!/usr/bin/env python3
"""Optional (HyperFrames path) — measure the constant timing bias of HyperFrames' beat grid.

HyperFrames' music-to-video must stay the single source of beat timing for its storyboard, so we
never rewrite audiomap.json. But if its beats sit consistently late/early versus this skill's
sub-frame-refined grid, every cut in the render shares that bias — and one global audio offset at
compose time removes it. Measured on a synthetic 124 BPM test: +27 ms (picture late).

  python beat_bias.py --audiomap audiomap.json --timeline work/timeline.json [--fps 30]
  → prints the median bias and the matching `compose.py --offset` value (only if ≥ ½ frame
    and the two analyses agree closely enough to trust).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--audiomap", required=True, type=Path); ap.add_argument("--timeline", required=True, type=Path)
ap.add_argument("--fps", type=float, default=30.0)
a = ap.parse_args()
hf = json.loads(a.audiomap.read_text()); tl = json.loads(a.timeline.read_text())
hb = np.array((hf.get("grid") or {}).get("beats_sec") or hf.get("beats_sec") or [], float)
ob = np.array(tl["beats_sec"], float)
if len(hb) < 16 or not tl["tempo"]["steady"]:
    sys.exit("[beat_bias] not enough beats or tempo not steady — no correction (use --offset auto/0)")
period = tl["tempo"]["period_sec"]
d = np.array([x - ob[np.argmin(np.abs(ob - x))] for x in hb])
d = d[np.abs(d) < 0.25 * period]  # pairs that clearly refer to the same beat
agree = len(d) / len(hb)
bias, spread = float(np.median(d)), float(np.percentile(np.abs(d - np.median(d)), 90))
half = 0.5 / a.fps
print(f"[beat_bias] {len(d)}/{len(hb)} beats paired ({agree:.0%}); median bias {bias*1000:+.1f} ms, 90% spread ±{spread*1000:.1f} ms")
if agree < 0.8 or spread > 0.03:
    print("[beat_bias] analyses disagree too much to trust a global correction — keep --offset auto")
elif abs(bias) < half:
    print(f"[beat_bias] bias under half a frame at {a.fps:g} fps — no correction needed")
else:
    print(f"[beat_bias] HyperFrames cuts land {'late' if bias > 0 else 'early'}: compose with  --offset {bias:.3f}")
