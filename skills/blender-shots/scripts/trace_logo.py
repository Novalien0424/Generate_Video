"""Trace a logo (or one part of it) from its own PNG into contours for Blender: the logo is never
redrawn and never mirrored.

    uv run --with numpy --with opencv-python-headless python trace_logo.py LOGO.png OUT.json \
        [--x0 0 --x1 640] [--alpha 64] [--core 250] [--check CHECK.png]

Reads the alpha channel (columns x0..x1: e.g. the mark without the wordmark) and writes layers, each a
list of closed loops {"hole": bool, "pts": [[x, y], ...]}:
  solid        the silhouette with its holes (alpha > --alpha; lower it when a shaded part of the
               logo has partial alpha and a 50% threshold would cut notches into it)
  core         the fully opaque part (alpha >= --core), pulled in from the edge: in light it is the
               near-white core while the rest stays the glow colour
  halo1, halo2 the silhouette grown outward (stepped glow bands to draw behind it)
Units: the solid's bounding box is centred on the origin and 1.0 wide; x right, y up.
Read CHECK.png (the loops drawn back over the source) before building anything from the JSON.
toon_kit.logo_curve() turns a layer into a filled, extrudable curve.
"""
import argparse, json
import cv2
import numpy as np

UP = 4          # trace at 4x so smoothing and resampling are sub-pixel accurate
SPACING = 8.0   # resample spacing in source px



def loops(mask, min_area):
    """Closed contours of a 0/255 mask at UP scale -> list of (points[N,2] in source px, is_hole)."""
    cs, h = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c, hh in zip(cs, h[0]):
        if cv2.contourArea(c) < min_area * UP * UP:
            continue
        out.append((c[:, 0, :].astype(float) / UP, hh[3] >= 0))
    return out


def resample(p, spacing):
    """Uniform arc-length resampling of a closed loop, then a light circular smoothing pass."""
    q = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(24, int(round(s[-1] / spacing)))
    t = np.linspace(0, s[-1], n, endpoint=False)
    r = np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1)
    k = np.array([1, 2, 1], float) / 4
    r = sum(np.roll(r, i - 1, axis=0) * k[i] for i in range(3))
    return r


def smooth_mask(m, sigma):
    """Blur a binary mask and re-threshold: rounds pixel jaggies without moving straight edges."""
    b = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sigma)
    return (b > 127.5).astype(np.uint8) * 255


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--x0", type=int, default=0); ap.add_argument("--x1", type=int, default=0)
    ap.add_argument("--alpha", type=int, default=64); ap.add_argument("--core", type=int, default=250)
    ap.add_argument("--check", default="")
    a_ = ap.parse_args()
    im = cv2.imread(a_.src, cv2.IMREAD_UNCHANGED)
    assert im is not None and im.shape[2] == 4, "need a PNG with an alpha channel"
    a = im[:, a_.x0:(a_.x1 or im.shape[1]), 3]
    a = cv2.copyMakeBorder(a, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=0)  # room for the halos
    big = cv2.resize(a, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    solid = smooth_mask((big > a_.alpha).astype(np.uint8) * 255, 1.2 * UP)
    opaque = smooth_mask((big >= a_.core).astype(np.uint8) * 255, 7.0 * UP)
    core = cv2.erode(solid, disk(int(9 * UP))) & opaque
    core = smooth_mask(cv2.morphologyEx(core, cv2.MORPH_OPEN, disk(int(6 * UP))), 2.0 * UP)
    halo1 = smooth_mask(cv2.dilate(solid, disk(int(7 * UP))), 2 * UP)
    halo2 = smooth_mask(cv2.dilate(solid, disk(int(16 * UP))), 3 * UP)
    sl = loops(solid, 50)
    allp = np.vstack([p for p, _ in sl])
    x0, x1, y0, y1 = allp[:, 0].min(), allp[:, 0].max(), allp[:, 1].min(), allp[:, 1].max()
    cx, cy, w = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0)

    def norm(p):  # image y flipped, x kept: not mirrored
        return [[round((x - cx) / w, 5), round(-(y - cy) / w, 5)] for x, y in p]

    data = {"source": f"{a_.src} columns {a_.x0}..{a_.x1 or im.shape[1]}", "px": float(w),
            "size": [1.0, round(float((y1 - y0) / w), 5)], "layers": {}}
    for name, m, minarea in (("solid", solid, 50), ("core", core, 200), ("halo1", halo1, 50), ("halo2", halo2, 50)):
        ls = sl if name == "solid" else loops(m, minarea)
        data["layers"][name] = [{"hole": bool(hole), "pts": norm(resample(p, SPACING))} for p, hole in ls]
        print(name, [(len(l["pts"]), l["hole"]) for l in data["layers"][name]])
    json.dump(data, open(a_.out, "w"))
    print("wrote", a_.out, "size", data["size"])
    if a_.check:
        vis = cv2.cvtColor(a, cv2.COLOR_GRAY2BGR) // 3
        for name, col in (("halo2", (90, 40, 0)), ("halo1", (160, 90, 0)), ("solid", (255, 200, 40)), ("core", (255, 255, 255))):
            for l in data["layers"][name]:
                p = np.array([[x * w + cx, -y * w + cy] for x, y in l["pts"]], np.int32)
                cv2.polylines(vis, [p], True, col, 1, cv2.LINE_AA)
        cv2.imwrite(a_.check, cv2.resize(vis, None, fx=2, fy=2))


if __name__ == "__main__":
    main()
