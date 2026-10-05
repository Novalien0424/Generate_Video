"""Assemble the film from per-shot frame sequences, frame-exact on the song clock.

Every shot Sxx was rendered with HANDLES frames before/after its cut (renders/meta/Sxx.json). The output
frame g (0-based, 24 fps) shows shot s where start_frame(s) <= g < start_frame(next). Transitions from
EDIT below: 'cut' (default), ('dissolve', frames) centred on the cut using the handles, ('fade_in', frames)
from black, ('fade_out', frames) to black, ('dip', frames) through black.

--src restyled reads renders/restyled/<id>/ (written by the render-to-real skill's conform.py promote) and
falls back to the Blender frame in renders/shots/<id>/ wherever no restyled frame exists.

Usage: python assemble.py --src shots|preview|restyled [--out renders/raw.mp4] [--scale 1920] [--from S30 --to S40]
Needs: Pillow, numpy, ffmpeg on PATH.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
FPS = 24
SHOTS = json.load(open(os.path.join(PROJ, "story", "SHOTLIST.json")))["shots"]
TOTAL = int(round(214.76 * FPS))

# Transition INTO the given shot (applied at its cut-in). Kept deliberately sparse: the film cuts on the
# music; soft transitions only where time or world jumps and the music is soft.
EDIT = {
    "S01": ("fade_in", 30),        # from black under the strings
    "S43": ("dissolve", 16),       # Buenos Aires silence -> Taipei morning (the coda breathes in)
    "S48": ("dissolve", 10),       # Taipei apartment -> the underpass in the morning (quiet strings)
    "S50": ("dissolve", 12),       # her bow -> the mother at the window (last accent)
}
END_FADE = 36                      # fade to black over the last 1.5 s

import re as _re
_DEFAULT_N = {"flash": 4, "zoom": 6, "whip_blur": 6, "dissolve": 12, "dip": 12}


def _parse_tr(v):
    """'flash', 'flash 4', 'dissolve (12 frames)', {'type': 'zoom', 'frames': 6} -> (kind, n) or None."""
    if isinstance(v, dict):
        k = str(v.get("type", "cut")).lower(); n = int(v.get("frames", _DEFAULT_N.get(k, 0)))
    else:
        t = str(v).lower()
        k = next((x for x in ("whip_blur", "flash", "zoom", "dissolve", "dip") if x in t), "cut")
        m = _re.search(r"(\d+)", t)
        n = int(m.group(1)) if m else _DEFAULT_N.get(k, 0)
    if k == "cut" or n <= 0:
        return None
    if k == "whip_blur":
        n = min(n, 6)
    return (k, n)


for _s in SHOTS:
    if _s["id"] not in EDIT and _s.get("transition_in"):
        _t = _parse_tr(_s["transition_in"])
        if _t:
            EDIT[_s["id"]] = _t
GOLD = np.array([255.0, 205.0, 140.0], dtype=np.float32)


def _zoom(img, k):
    """Scale an HxWx3 float image about its centre by k (>1 = zoom in) with a cheap radial smear."""
    h, w = img.shape[:2]
    acc = np.zeros_like(img)
    for j, kk in enumerate((k, k * 0.985, k * 0.97)):
        cw, ch = int(w / kk), int(h / kk)
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)
        acc += np.asarray(im, dtype=np.float32)
    return acc / 3


def _hblur(img, r, shift=0):
    if r < 1:
        return img
    r = int(r)
    c = np.cumsum(np.pad(img, ((0, 0), (r, r), (0, 0)), mode="edge"), axis=1)
    out = (c[:, 2 * r:, :] - c[:, :-2 * r, :]) / (2 * r)
    out = out[:, :img.shape[1], :]
    if shift:
        out = np.roll(out, shift, axis=1)
    return out


def gframe(t):
    return int(round(t * FPS))


def load_meta(sid):
    p = os.path.join(PROJ, "renders", "meta", f"{sid}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def frame_path(src, sid, local):
    p = os.path.join(PROJ, "renders", src, sid, f"f_{local:04d}.png")
    if src == "restyled" and not os.path.exists(p):
        return os.path.join(PROJ, "renders", "shots", sid, f"f_{local:04d}.png")
    return p


_cache = {}


def read(src, sid, local, size):
    p = frame_path(src, sid, local)
    key = (p, size)
    if key in _cache:
        return _cache[key]
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        if im.size != size:
            im = im.resize(size, Image.LANCZOS)
        a = np.asarray(im, dtype=np.float32)
    else:
        # placeholder: dark slate with the shot id (so a partial edit still plays in time)
        im = Image.new("RGB", size, (18, 18, 22))
        d = ImageDraw.Draw(im)
        d.text((40, 40), f"{sid}  (not rendered)  local {local}", fill=(200, 200, 200))
        a = np.asarray(im, dtype=np.float32)
    if len(_cache) > 64:
        _cache.clear()
    _cache[key] = a
    return a


def shot_local(sid, g):
    """Local frame number of global frame g inside shot sid (may fall into its handles)."""
    m = load_meta(sid)
    s = next(x for x in SHOTS if x["id"] == sid)
    g0 = gframe(s["start"]) if m is None else m["g0"]
    H = 12 if m is None else m["handles"]
    return g - g0 + 1 + H


def build_timeline():
    starts = [gframe(s["start"]) for s in SHOTS]
    ends = [gframe(s["end"]) for s in SHOTS]
    return starts, ends


def compose_frame(g, src, size, starts, ends):
    i = max(k for k, st in enumerate(starts) if st <= g)
    sid = SHOTS[i]["id"]
    img = read(src, sid, shot_local(sid, g), size)
    # transitions: incoming at this shot's start, or outgoing into the next shot
    for k in (i, i + 1):
        if k >= len(SHOTS):
            continue
        tr = EDIT.get(SHOTS[k]["id"])
        if not tr:
            continue
        kind, n = tr
        cut = starts[k]
        if kind == "dissolve" and cut - n // 2 <= g < cut + (n - n // 2):
            a_sid, b_sid = SHOTS[k - 1]["id"], SHOTS[k]["id"]
            w = (g - (cut - n // 2) + 0.5) / n
            w = w * w * (3 - 2 * w)
            A_ = read(src, a_sid, shot_local(a_sid, g), size)
            B_ = read(src, b_sid, shot_local(b_sid, g), size)
            img = A_ * (1 - w) + B_ * w
        elif kind == "fade_in" and k == i and cut <= g < cut + n:
            w = (g - cut + 0.5) / n
            img = img * (w * w * (3 - 2 * w))
        elif kind == "dip" and cut - n // 2 <= g < cut + n // 2:
            w = abs(g - cut + 0.5) / (n / 2)
            img = img * min(1.0, w)
        elif kind == "flash" and cut - n // 2 <= g < cut + (n - n // 2):
            w = 1.0 - abs(g - cut + 0.5) / (n / 2 + 0.5)
            w = max(0.0, w) ** 0.7
            x = img / 255.0
            img = 255.0 * (1 - (1 - x) * (1 - w * GOLD / 255.0))
        elif kind == "zoom" and cut - n // 2 <= g < cut + (n - n // 2):
            if g < cut:     # outgoing pushes in
                u = (g - (cut - n // 2) + 1) / (n // 2 + 1)
                img = _zoom(img, 1.0 + 0.35 * u * u)
            else:           # incoming settles from a push
                u = 1 - (g - cut + 1) / (n - n // 2 + 1)
                img = _zoom(img, 1.0 + 0.2 * u * u)
        elif kind == "whip_blur" and cut - n // 2 <= g < cut + (n - n // 2):
            d = (g - cut + 0.5)
            r = 60 * (1 - abs(d) / (n / 2 + 0.5))
            img = _hblur(img, max(1, r), shift=int(-d * 25))
    if g >= TOTAL - END_FADE:
        w = (TOTAL - g - 0.5) / END_FADE
        img = img * max(0.0, w * w * (3 - 2 * w))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="shots", choices=["shots", "preview", "restyled"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--crf", type=int, default=12)
    ap.add_argument("--from_s", default=None)
    ap.add_argument("--to_s", default=None)
    a = ap.parse_args()
    size = (a.width, a.width * 9 // 16)
    starts, ends = build_timeline()
    g_from, g_to = 0, TOTAL
    if a.from_s:
        g_from = starts[[s["id"] for s in SHOTS].index(a.from_s)]
    if a.to_s:
        g_to = ends[[s["id"] for s in SHOTS].index(a.to_s)]
    out = a.out or os.path.join(PROJ, "renders", {"shots": "raw.mp4", "preview": "preview_edit.mp4", "restyled": "raw_restyled.mp4"}[a.src])
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(g_from, g_to):
        fr = compose_frame(g, a.src, size, starts, ends)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        if g % 240 == 0:
            print(f"  frame {g}/{g_to}", flush=True)
    p.stdin.close()
    p.wait()
    print("ASSEMBLED", out, g_to - g_from, "frames")


if __name__ == "__main__":
    main()
