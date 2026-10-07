"""Reference image preparation (local, free): tight figure crops and aspect padding.

Character renders often show a small figure in a large studio. Models read that as "a small person in a
grey room", and image-edit models "match the MAJORITY aspect of their inputs", so:
  figure  crop to the subject (background = per-row median colour of a studio render), with a margin
  pad     letterbox to a target aspect with the image's own border colour (16:9 for edit inputs)
Prepared copies are cached in <restyle>/refs_prepped/ by source checksum; sources are never modified.
"""
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image


def figure_bbox(img, thresh=40, margin=0.06):
    """Subject box in a studio render. Width is measured where the backdrop is plain (rows whose own
    spread is small); height is measured only inside those columns, so floor light pools don't count."""
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    row_bg = np.median(a, axis=1, keepdims=True)                 # walls/floors are horizontal bands
    diff = np.abs(a - row_bg).sum(axis=2)
    fg = diff > thresh
    fg[:, :3] = fg[:, -3:] = False
    plain = np.percentile(diff, 75, axis=1) < 12                 # rows where most pixels are backdrop
    colcount = fg[plain].sum(axis=0) if plain.any() else fg.sum(axis=0)
    cols = np.where(colcount > max(2, 0.01 * plain.sum()))[0]
    if len(cols) == 0:
        return (0, 0, img.width, img.height)
    x0, x1 = cols.min(), cols.max()
    sub = fg[:, x0:x1 + 1]
    rows = np.where(sub.sum(axis=1) > max(2, 0.04 * (x1 - x0 + 1)))[0]
    if len(rows) == 0:
        return (0, 0, img.width, img.height)
    y0, y1 = rows.min(), rows.max()
    mx, my = int((x1 - x0) * margin) + 8, int((y1 - y0) * margin) + 8
    return (max(0, x0 - mx), max(0, y0 - my), min(img.width, x1 + mx), min(img.height, y1 + my))


def pad_to_aspect(img, aspect):
    w, h = img.size
    if abs(w / h - aspect) < 0.01:
        return img
    a = np.asarray(img.convert("RGB"))
    border = tuple(int(x) for x in np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0))
    nw, nh = (w, round(w / aspect)) if w / h > aspect else (round(h * aspect), h)
    out = Image.new("RGB", (nw, nh), border)
    out.paste(img.convert("RGB"), ((nw - w) // 2, (nh - h) // 2))
    return out


def prepare(src, out_dir, figure=False, aspect=None):
    """Return the path of a prepared copy (cached by source checksum and options)."""
    src = Path(src)
    h = hashlib.sha256(src.read_bytes()).hexdigest()[:12]
    tag = f"{'fig' if figure else 'full'}_{'%.3f' % aspect if aspect else 'native'}"
    dst = Path(out_dir) / f"{src.stem}_{tag}_{h}.png"
    if dst.exists():
        return dst
    img = Image.open(src).convert("RGB")
    if figure:
        img = img.crop(figure_bbox(img))
    if aspect:
        img = pad_to_aspect(img, aspect)
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst)
    return dst
