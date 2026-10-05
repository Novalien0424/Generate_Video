"""Face identity scoring with insightface buffalo_l (ArcFace w600k_r50, CPU for reproducible numbers).

  ~/ComfyUI-H3/.venv/bin/python restyle/h3/tools/faceid.py pairs  a.png b.png ...       # cosine matrix
  ~/ComfyUI-H3/.venv/bin/python restyle/h3/tools/faceid.py video  <frames_dir> <ref.png> [<ref2.png> ...] [--other ref_other.png]

video: every 3rd frame, faces >= 48 px tall; each face scored against the averaged reference template;
reports usable frames, median, p10, worst, and margin vs --other (another character's template).
Thresholds (research/local/h3/CHARACTER_CONSISTENCY.md, calibrate on our own faces first):
pass median >= 0.50 and p10 >= 0.35 (and margin >= 0.10); fail median < 0.40.
"""
import glob
import json
import sys

import cv2
import numpy as np
from insightface.app import FaceAnalysis

_app = None


def app(det=(640, 640)):
    global _app
    if _app is None:
        _app = FaceAnalysis(name="buffalo_l", allowed_modules=["detection", "recognition"],
                            providers=["CPUExecutionProvider"])
        _app.prepare(ctx_id=-1, det_thresh=0.5, det_size=det)
    return _app


def faces(img):
    return sorted(app().get(img), key=lambda f: -(f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))


def embed(path):
    img = cv2.imread(path)
    fs = faces(img)
    if not fs:
        return None
    e = fs[0].normed_embedding
    return e / np.linalg.norm(e)


def template(paths):
    es = [e for e in (embed(p) for p in paths) if e is not None]
    if not es:
        raise SystemExit(f"no face found in {paths}")
    t = np.mean(es, axis=0)
    return t / np.linalg.norm(t)


def cmd_pairs(paths):
    es = {p: embed(p) for p in paths}
    names = [p.split("/")[-1] for p in paths]
    print("cosine similarity (buffalo_l)")
    print(" " * 28 + " ".join(f"{n[:10]:>10}" for n in names))
    for p, n in zip(paths, names):
        row = []
        for q in paths:
            a, b = es[p], es[q]
            row.append("   no-face" if a is None or b is None else f"{float(a @ b):10.3f}")
        print(f"{n[:28]:28}" + " ".join(row))


def cmd_video(frames_dir, refs, other=None):
    t = template(refs)
    to = template(other) if other else None
    files = sorted(glob.glob(f"{frames_dir}/*.png"))[::3]
    sc, marg = [], []
    for f in files:
        fs = [x for x in faces(cv2.imread(f)) if (x.bbox[3] - x.bbox[1]) >= 48]
        if not fs:
            continue
        best = max(fs, key=lambda x: float(x.normed_embedding @ t))
        s = float(best.normed_embedding @ t)
        sc.append(s)
        if to is not None:
            marg.append(s - float(best.normed_embedding @ to))
    res = {"frames_sampled": len(files), "usable": len(sc)}
    if sc:
        a = np.array(sc)
        res.update({"median": round(float(np.median(a)), 3), "p10": round(float(np.percentile(a, 10)), 3),
                    "worst": round(float(a.min()), 3), "std": round(float(a.std()), 3)})
        if marg:
            res["margin_median"] = round(float(np.median(marg)), 3)
        res["verdict"] = ("pass" if res["median"] >= 0.50 and res["p10"] >= 0.35 else
                          "fail" if res["median"] < 0.40 else "review") if len(sc) >= 8 else "review (few frames)"
    print(json.dumps(res))
    return res


if __name__ == "__main__":
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "pairs":
        cmd_pairs(args)
    elif mode == "video":
        other = None
        if "--other" in args:
            i = args.index("--other")
            other, args = args[i + 1:], args[:i]
        cmd_video(args[0], args[1:], other)
