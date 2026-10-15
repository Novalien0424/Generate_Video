"""Face close-up grid: one person's face cropped from several runs of the same shots, with size and match score.

  ~/ComfyUI-H3/.venv/bin/python restyle/h3/tools/face_compare.py --look hai --out faces.jpg \
      N04:acc8_end1,acc8_1024,acc8_1344 N05:acc8_end1,acc8_1024 N07:acc8_end1,acc8_1024,acc8_1344
Reads the exported Drive clips (works after cleanup). Two frames per shot (1/4 and 3/4 of the cut).
The face kept per frame is the one closest to refs/<look>_face_front|face_34.png (insightface buffalo_l).
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

H3 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(H3 / "tools"))
import faceid  # noqa: E402
from ab_video import clip  # noqa: E402

T = 300


def grab(path, n, tmp):
    out = tmp / f"{path.stem[:40]}_{n}.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path), "-vf", f"select=eq(n\\,{n})",
                    "-frames:v", "1", str(out)], check=True)
    return cv2.imread(str(out))


def tile(im, refs, title):
    t = np.zeros((T, T, 3), np.uint8)
    lab = "not rendered"
    if im is not None:
        fs = faceid.app().get(im)
        best = max(fs, key=lambda f: max(float(f.normed_embedding @ e) for e in refs), default=None)
        lab = "face not found"
        if best is not None:
            x0, y0, x1, y1 = best.bbox
            c, s = ((x0 + x1) / 2, (y0 + y1) / 2), max(x1 - x0, y1 - y0) * 1.8
            h, w = im.shape[:2]
            crop = im[int(max(0, c[1] - s / 2)):int(min(h, c[1] + s / 2)), int(max(0, c[0] - s / 2)):int(min(w, c[0] + s / 2))]
            t = cv2.resize(crop, (T, T), interpolation=cv2.INTER_LANCZOS4)
            lab = f"face {int(y1 - y0)} px   match {max(float(best.normed_embedding @ e) for e in refs):.2f}"
    cv2.rectangle(t, (0, 0), (T, 46), (0, 0, 0), -1)
    cv2.putText(t, title, (8, 19), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(t, lab, (8, 39), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1, cv2.LINE_AA)
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="+", help="SHOT:tag1,tag2,...")
    ap.add_argument("--look", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    refs = [faceid.app().get(cv2.imread(str(H3 / f"refs/{args.look}_{k}.png")))[0].normed_embedding
            for k in ("face_front", "face_34")]
    specs = [(s.split(":")[0], s.split(":")[1].split(",")) for s in args.specs]
    cols = max(len(t) for _, t in specs)
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for sid, tags in specs:
            w = json.loads((H3 / "refsets" / f"{sid}.json").read_text())["window"]
            for n in (w["pre"] + w["n"] // 4, w["pre"] + (3 * w["n"]) // 4):
                tiles = []
                for tag in tags:
                    c = clip(sid, tag)
                    size = re.search(r"_(\d+x\d+)_\d+f\.mp4$", c.name).group(1)
                    tiles.append(tile(grab(c, n, Path(td)), refs, f"{sid}  {size}  frame {n}"))
                tiles += [tile(None, refs, "")] * (cols - len(tiles))
                rows.append(np.hstack(tiles))
    cv2.imwrite(args.out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(args.out)


if __name__ == "__main__":
    main()
