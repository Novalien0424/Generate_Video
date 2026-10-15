"""Raw Blender depth (16-bit PNG, metres / 200, Raw view transform) -> H3 Fun ControlNet depth control frames.

  ~/ComfyUI-H3/.venv/bin/python restyle/h3/tools/depth_to_control.py passes/N05/depth_raw passes/N05/depth

* inverse depth, normalized ONCE per clip (1st..99.5th percentile over all frames): near = white, far/sky = black,
  the convention of depth estimators the ControlNet was trained on;
* heads blurred (research: the depth of an inconsistent CG face would compete with the identity pictures):
  inside each head circle from heads.json the depth is replaced by a strong Gaussian blur, feathered, so the
  control keeps head position, size and turn but not the CG face shape. --no-head-blur to disable;
* writes 8-bit RGB PNGs c_0000.png ... and a contact strip contact.jpg.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

SCALE = 200.0


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    blur_heads = "--no-head-blur" not in sys.argv
    files = sorted(src.glob("d_*.png"))
    heads = json.loads((src / "heads.json").read_text()) if (src / "heads.json").exists() else {}
    raw = [cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0 * SCALE for f in files]
    inv = []
    for d in raw:
        v = np.zeros_like(d)
        ok = (d > 0.05) & (d < SCALE * 0.95)   # background renders at SCALE metres (far)
        v[ok] = 1.0 / np.maximum(d[ok], 0.05)
        inv.append(v)
    allv = np.concatenate([v[v > 0] for v in inv])
    lo, hi = np.percentile(allv, 1.0), np.percentile(allv, 99.5)
    dst.mkdir(parents=True, exist_ok=True)
    strip = []
    for i, (f, v) in enumerate(zip(files, inv)):
        n = np.clip((v - lo) / (hi - lo), 0, 1)
        n[v <= 0] = 0.0
        frame = int(f.stem.split("_")[1])
        if blur_heads:
            h, w = n.shape
            for hd in heads.get(str(frame), []):
                x, y, r = hd["x"], hd["y"], hd["r"]
                if x < -r or y < -r or x > w + r or y > h + r:
                    continue
                k = int(max(3, r * 0.6)) | 1
                blurred = cv2.GaussianBlur(n, (0, 0), sigmaX=r / 3.0)
                mask = np.zeros_like(n)
                cv2.circle(mask, (int(round(x)), int(round(y))), int(round(r)), 1.0, -1)
                mask = cv2.GaussianBlur(mask, (k, k), r / 6.0)
                n = n * (1 - mask) + blurred * mask
        out = (n * 255 + 0.5).astype(np.uint8)
        cv2.imwrite(str(dst / f"c_{i:04d}.png"), cv2.cvtColor(out, cv2.COLOR_GRAY2BGR))
        if i % max(1, len(files) // 6) == 0:
            strip.append(cv2.resize(out, (out.shape[1] // 2, out.shape[0] // 2)))
    cv2.imwrite(str(dst / "contact.jpg"), np.hstack(strip[:6]))
    meta = {"frames": len(files), "first_blender_frame": int(files[0].stem.split("_")[1]),
            "inv_depth_lo": float(lo), "inv_depth_hi": float(hi), "head_blur": blur_heads}
    (dst / "meta.json").write_text(json.dumps(meta))
    print(json.dumps(meta))
    if "--keep-raw" not in sys.argv:
        import shutil
        shutil.copy2(src / "heads.json", dst / "heads.json") if (src / "heads.json").exists() else None
        shutil.rmtree(src)      # cleanup rule: raw 16-bit depth is re-renderable in ~1 min


if __name__ == "__main__":
    main()
