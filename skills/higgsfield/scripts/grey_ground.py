#!/usr/bin/env python3
"""Repaint the white ground of a character sheet dark grey, without leaking into white clothes or hair.

    uv run --with numpy --with opencv-python-headless python grey_ground.py SHEET.png [MORE.png ...] [--suffix -ref]

Writes SHEET-ref.png beside each input and prints the share of the picture repainted. A character
reference on pure white caused white flicker in video for one producer; dark grey did not.
Method: the coarse background is whatever touches the border in a map of the drawing closed with a
large kernel, so a gap in the line work cannot leak; it is then grown back to the drawn lines,
limited to near-white pixels and to the kernel's radius.
"""
import argparse, os, sys
try:
    import cv2, numpy as np
except ImportError:
    sys.exit('needs numpy and opencv: run with  uv run --with numpy --with opencv-python-headless python grey_ground.py ...')

R = 22                      # closing radius in px: wider than any gap in sheet line work at 2K
WHITE_MIN, GREY_SPREAD = 238, 14   # a ground pixel is brighter than 238 and nearly colourless
GROUND = (0x42, 0x3d, 0x3a)        # BGR of #3a3d42, a dark neutral that no costume here uses

ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('sheets', nargs='+'); ap.add_argument('--suffix', default='-ref')
a = ap.parse_args()
for path in a.sheets:
    im = cv2.imread(path)
    if im is None:
        print(f'skipped {path}: not a readable image'); continue
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    white = (g > WHITE_MIN) & (im.max(2).astype(int) - im.min(2) < GREY_SPREAD)
    barrier = cv2.dilate((~white).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * R + 1, 2 * R + 1)))
    free = (barrier == 0).astype(np.uint8)
    _, lab = cv2.connectedComponents(free, connectivity=4)
    border = (set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])) - {0}
    m = (np.isin(lab, list(border)) & (free == 1)).astype(np.uint8)
    if not m.any():
        print(f'skipped {path}: no white ground touches the border'); continue
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    for _ in range(R + 3):
        m = cv2.dilate(m, k) & white.astype(np.uint8)
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
    out = im * (1 - soft) + np.array(GROUND, np.float32) * soft
    stem, ext = os.path.splitext(path)
    dst = stem + a.suffix + ext
    cv2.imwrite(dst, out.astype(np.uint8))
    print(f'{dst}: {m.mean():.0%} repainted; Read it and check white hair and clothes are intact')
