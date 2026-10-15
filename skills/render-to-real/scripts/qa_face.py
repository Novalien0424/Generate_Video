"""Stage 8b (optional, local): face checks on a conformed take. Run with ~/.venvs/restyle-qa/bin/python
(mediapipe + onnxruntime + OpenCV; never the project's torch-pinned venv).

  mouth     per shot with singing: inner-lip opening / face height per frame, take vs guide; Pearson r and best
            lag. r < 0.6 (or a lag) on a readable face = mouth motion did not survive -> repair.py lipsync
  identity  AuraFace (fal/AuraFace-v1 glintr100, Apache-2.0) cosine of the largest face against the look's
            approved photoreal reference: >= 0.45 pass, 0.35-0.45 review, < 0.35 fail; per-shot std <= 0.05

Models (free, cached in ~/.cache/render-to-real/models): mediapipe face_landmarker.task (Google) and
AuraFace glintr100.onnx. Faces are aligned from mediapipe landmarks to the ArcFace 112x112 template.
Writes qa/<plan>_<seg>_<label>_face.json. Thresholds are provisional until calibrated on accepted takes.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r2r_common import Project, Stop, now, read_json, require, write_json  # noqa: E402

MODELS = Path.home() / ".cache" / "render-to-real" / "models"
ARC_TEMPLATE = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655],
                         [70.7299, 92.2041]], np.float32)
THRESH = {"mouth_r": 0.6, "id_pass": 0.45, "id_review": 0.35, "id_std": 0.05, "min_face_frac": 0.12}


def frames_rgb(path, w=960, h=540):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    require(r.returncode == 0, f"decode failed: {path}")
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)


class Faces:
    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        base = BaseOptions(model_asset_path=str(MODELS / "face_landmarker.task"), delegate=BaseOptions.Delegate.CPU)
        opts = vision.FaceLandmarkerOptions(base_options=base, num_faces=3, running_mode=vision.RunningMode.IMAGE,
                                            min_face_detection_confidence=0.3, min_face_presence_confidence=0.3)
        self.det = vision.FaceLandmarker.create_from_options(opts)
        self.arc = None
        onnx = MODELS / "auraface" / "glintr100.onnx"
        if onnx.is_file():
            import onnxruntime as ort
            self.arc = ort.InferenceSession(str(onnx), providers=["CPUExecutionProvider"])

    def largest(self, rgb):
        """Landmarks (pixels) of the largest face, or None."""
        res = self.det.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.array(rgb, dtype=np.uint8, copy=True)))  # mediapipe needs a writable buffer
        if not res.face_landmarks:
            return None
        h, w = rgb.shape[:2]
        faces = [np.array([[p.x * w, p.y * h] for p in lm], np.float32) for lm in res.face_landmarks]
        return max(faces, key=lambda f: np.ptp(f[:, 1]))

    @staticmethod
    def mouth(lm):
        face_h = np.linalg.norm(lm[10] - lm[152])
        return float(np.linalg.norm(lm[13] - lm[14]) / face_h) if face_h > 0 else np.nan, float(face_h)

    def embed(self, rgb, lm):
        if self.arc is None:
            return None
        five = np.array([lm[[33, 133]].mean(0), lm[[362, 263]].mean(0), lm[1], lm[61], lm[291]], np.float32)
        M, _ = cv2.estimateAffinePartial2D(five, ARC_TEMPLATE)
        if M is None:
            return None
        crop = cv2.warpAffine(rgb, M, (112, 112), borderValue=0).astype(np.float32)
        x = ((crop - 127.5) / 127.5).transpose(2, 0, 1)[None]
        e = self.arc.run(None, {self.arc.get_inputs()[0].name: x})[0][0]
        return e / (np.linalg.norm(e) + 1e-9)


def corr(a, b):
    m = ~(np.isnan(a) | np.isnan(b))
    if m.sum() < 5 or np.std(a[m]) == 0 or np.std(b[m]) == 0:
        return None
    return float(np.corrcoef(a[m], b[m])[0, 1])


def check(project, plan_path, seg_id, label, ref_override=None):
    from conform import take_report
    plan_name = Path(plan_path).stem
    seg, _rep = take_report(project, plan_path, seg_id, label)
    tdir = project.work("takes", plan_name, seg_id, label)
    guide = project.work("guides", plan_name, seg_id, "guide.mp4")
    F = Faces()
    G, T = frames_rgb(guide), frames_rgb(tdir / "conformed.mp4")
    shots = {s["id"]: s for s in project.shots()}
    out = []
    for e in seg["ledger"]:
        s = shots[e["id"]]
        a, b = e["guide_a"], e["guide_b"]
        mg, mt, embs, sizes = [], [], [], []
        for i in range(a, b):
            lg, lt = F.largest(G[i]), F.largest(T[i])
            mg.append(F.mouth(lg)[0] if lg is not None else np.nan)
            if lt is not None:
                ap, fh = F.mouth(lt)
                mt.append(ap)
                sizes.append(fh / T.shape[1])
                if (i - a) % 3 == 0:
                    v = F.embed(T[i], lt)
                    if v is not None:
                        embs.append(v)
            else:
                mt.append(np.nan)
        mg, mt = np.array(mg), np.array(mt)
        item = {"id": e["id"], "sing": s["sing"], "face_frames": int(np.sum(~np.isnan(mt))), "frames": b - a,
                "face_height_frac": round(float(np.median(sizes)), 3) if sizes else 0.0}
        readable = item["face_height_frac"] >= THRESH["min_face_frac"]
        if s["sing"] not in ("none", "") and readable:
            r = corr(mg, mt)
            lag = max(range(-3, 4), key=lambda L: corr(np.roll(mg, L), mt) or -2)
            item["mouth"] = {"r": None if r is None else round(r, 3), "best_lag": lag,
                             "needs_lipsync": r is None or r < THRESH["mouth_r"] or lag != 0}
        looks = s["looks"].get("hsiaoyun") or next(iter(s["looks"].values()), None)
        look = looks[-1] if isinstance(looks, list) else looks
        lk = project.bible["looks"].get(look, {}) if look else {}
        ref = ref_override or lk.get("approved", {}).get("face") or (lk.get("approved_refs") or [None])[0]
        if embs and ref:
            rp = Path(ref) if Path(ref).is_absolute() else project.root / ref
            rimg = cv2.cvtColor(cv2.imread(str(rp)), cv2.COLOR_BGR2RGB)
            rl = F.largest(rimg)
            rv = F.embed(rimg, rl) if rl is not None else None
            if rv is not None:
                cos = np.array([float(v @ rv) for v in embs])
                med = float(np.median(cos))
                item["identity"] = {"ref": str(rp.name), "cos_median": round(med, 3), "cos_std": round(float(cos.std()), 3),
                                    "verdict": "pass" if med >= THRESH["id_pass"] else
                                    ("review" if med >= THRESH["id_review"] else "fail")}
        out.append(item)
    res = {"created": now(), "segment": seg_id, "take": label, "thresholds": THRESH, "shots": out}
    path = project.work("qa", f"{plan_name}_{seg_id}_{label}_face.json")
    write_json(path, res)
    return res, path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--seg", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--ref", help="identity reference image (default: the look's first approved ref)")
    a = ap.parse_args(argv)
    res, path = check(Project(a.project), a.plan, a.seg, a.label, a.ref)
    for s in res["shots"]:
        print(f"{s['id']}: face in {s['face_frames']}/{s['frames']} frames, height {s['face_height_frac']:.2f}"
              + (f"; mouth r={s['mouth']['r']} lag {s['mouth']['best_lag']:+d}"
                 f"{' -> LIPSYNC' if s['mouth']['needs_lipsync'] else ''}" if "mouth" in s else "")
              + (f"; identity {s['identity']['cos_median']} ({s['identity']['verdict']})" if "identity" in s else ""))
    print("wrote", path)


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
