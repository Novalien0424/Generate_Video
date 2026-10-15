"""Offline tests for segment.py, guides.py and conform.py on a synthetic project. Needs ffmpeg, numpy, Pillow.

Every render frame is a flat grey whose level encodes (shot, frame), so frame order and exact cuts can be
checked by decoding pixels instead of trusting the code that produced them.
Run: <project venv python> -m unittest discover -s ~/.claude/skills/render-to-real/scripts/tests -v
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import os  # noqa: E402
_MODELS_TMP = tempfile.mkdtemp(prefix="r2r_models_")   # test profiles never touch the skill's models/ folder

import conform  # noqa: E402
import guides  # noqa: E402
import segment  # noqa: E402
from r2r_common import Project, Stop  # noqa: E402

FPS = 24
# id, start, end, location, characters, transition, handles
SHOTS = [("A1", 0.0, 1.0, "flat", ["her"], "cut", 6),
         ("A2", 1.0, 2.5, "flat", ["her"], "cut", 6),
         ("A3", 2.5, 3.0, "flat", ["her"], "cut", 12),       # short: needs roll / hold
         ("B1", 3.0, 5.0, "street", ["her"], "cut", 12),     # location break
         ("B2", 5.0, 6.0, "street", ["her"], "dissolve (12f)", 12),   # dissolve break
         ("B3", 6.0, 7.5, "street", ["her"], "cut", 6)]      # look break (bible override)


def _dump(value, path):
    Path(path).write_text(json.dumps(value))


def level(shot_index, frame):
    return (shot_index * 40 + frame) % 250 + 3


def make_project(root):
    root = Path(root)
    (root / "story").mkdir(parents=True)
    (root / "renders" / "meta").mkdir(parents=True)
    shots = []
    for si, (sid, a, b, loc, ch, tr, h) in enumerate(SHOTS):
        n = round(b * FPS) - round(a * FPS)
        d = root / "renders" / "shots" / sid
        d.mkdir(parents=True)
        for f in range(1, n + 2 * h + 1):
            im = Image.new("L", (64, 36), level(si, f))
            x = (si * 13 + f * 3) % 56
            im.paste(255, (x, 0, x + 8, 6))                      # moving marker gives alignment real edges
            im.paste(0, ((x * 7) % 56, 30, (x * 7) % 56 + 8, 36))
            im.save(d / f"f_{f:04d}.png")
        _dump({"sid": sid, "n": n, "handles": h, "first": 1, "last": n + 2 * h,
                   "cut_first": h + 1, "cut_last": h + n}, root / "renders" / "meta" / f"{sid}.json")
        shots.append({"id": sid, "start": a, "end": b, "location": loc, "characters": ch, "transition_in": tr,
                      "sing": "none"})
    _dump({"shots": shots}, root / "story" / "SHOTLIST.json")
    rs = root / "restyle"
    rs.mkdir()
    _dump({"fps": FPS, "width": 64, "height": 36, "paths": {
        "shotlist": "../story/SHOTLIST.json", "meta": "../renders/meta/{id}.json", "frames": "../renders/shots/{id}",
        "bible": "bible.json", "ai_shots": "../ai_shots"}}, rs / "restyle.json")
    _dump({"style": {}, "characters": {"her": {"look": "young"}}, "looks": {},
               "shots": {"B3": {"looks": {"her": "older"}}}}, rs / "bible.json")
    return rs / "restyle.json"


def profile(**kw):
    p = {"id": "t", "endpoint": "x/y", "multi_shot": True, "input": {"min_s": 1.0, "max_s": 3.0, "max_cuts": 5},
         "guide": {"fps": FPS, "frame_grid": None, "roll_s": 0.25}, "resolutions": ["r"], "plan_resolution": "r",
         "pricing": {"kind": "per_output_second", "usd_per_s": {"r": 0.1}, "min_billed_s": 0}}
    for k, v in kw.items():
        p[k] = v
    return p


def decode(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, 36, 64)
    return [int(round(float(x[8:28, 16:48].mean()))) for x in a]


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self._prev_env = {v: os.environ.get(v) for v in ("R2R_MODELS_DIR", "R2R_FAL_TEST_HOST")}
        os.environ["R2R_MODELS_DIR"] = _MODELS_TMP
        os.environ.setdefault("R2R_FAL_TEST_HOST", "127.0.0.1:9")    # test mode: the models override is honoured
        self.tmp = Path(tempfile.mkdtemp())
        self.cfg = make_project(self.tmp)
        self.project = Project(self.cfg)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        for v, old in self._prev_env.items():
            if old is None:
                os.environ.pop(v, None)
            else:
                os.environ[v] = old

    def test_breaks_and_ledger(self):
        plan = segment.plan(self.project, profile())
        groups = [s["shots"] for s in plan["segments"]]
        self.assertEqual(sum(groups, []), ["A1", "A2", "A3", "B1", "B2", "B3"])     # every shot once, in order
        for g in groups:
            self.assertFalse({"A3", "B1"} <= set(g))      # location break
            self.assertFalse({"A3", "B2"} <= set(g))
            self.assertFalse({"B1", "B2"} <= set(g))      # dissolve into B2
            self.assertFalse({"B2", "B3"} <= set(g))      # look change
        for s in plan["segments"]:
            self.assertLessEqual(s["frames"], 3.0 * FPS)
            self.assertGreaterEqual(s["frames"], 1.0 * FPS)

    def test_short_shot_uses_handles_before_holding(self):
        p = profile(multi_shot=False, input={"min_s": 2.0, "max_s": 3.0, "max_cuts": 0})
        plan = segment.plan(self.project, p)
        a3 = next(s for s in plan["segments"] if s["shots"] == ["A3"])   # 12 frames + 12/12 handles = 36 < 48
        self.assertEqual((a3["pre_roll"], a3["post_roll"], a3["hold_pad"]), (12, 12, 12))
        self.assertEqual(a3["frames"], 48)

    def test_frame_grid(self):
        p = profile(guide={"fps": FPS, "frame_grid": {"mult": 17, "add": 5}, "roll_s": 0.0})
        for s in segment.plan(self.project, p)["segments"]:
            self.assertEqual((s["frames"] - 5) % 17, 0)

    def test_shot_longer_than_model_max_stops(self):
        with self.assertRaises(Stop):
            segment.plan(self.project, profile(input={"min_s": 0.5, "max_s": 1.2, "max_cuts": 3}))

    def test_guide_frames_exact_and_conform_split(self):
        p = profile()
        plan = segment.plan(self.project, p)
        plan_path = self.tmp / "restyle" / "plans" / "t.json"
        plan_path.parent.mkdir(parents=True)
        _dump(plan, plan_path)
        seg = next(s for s in plan["segments"] if "A2" in s["shots"])
        prof_path = Path(_MODELS_TMP) / "t.json"
        _dump(p, prof_path)
        try:
            m = guides.build(self.project, plan, seg, p, self.tmp / "restyle" / "guides" / "t" / seg["id"], (64, 36))
            got = decode(m["file"])
            idx = {sid: i for i, (sid, *_r) in enumerate(SHOTS)}
            want = [level(idx[f["shot"]], f["render_frame"]) for f in m["frames"]]
            self.assertEqual(len(got), seg["frames"])
            self.assertTrue(all(abs(g - w) <= 2 for g, w in zip(got, want)), "guide frame order is wrong")
            # a fake model output at 2x size and 30 fps, same duration -> conform -> cut A2 exactly
            take = self.tmp / "take.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m["file"], "-vf", "scale=128:72,fps=30",
                            "-c:v", "libx264", "-crf", "1", str(take)], check=True)
            rep = conform.conform(self.project, plan_path, seg["id"], take, "a1")
            self.assertEqual(rep["drift_frames"], 0)
            a2 = next(s for s in rep["shots"] if s["id"] == "A2")
            vals = decode(a2["file"])
            exp = [level(idx["A2"], f) for f in range(7, 7 + 36)]   # cut_first = 6 + 1, 36 frames
            self.assertEqual(len(vals), 36)
            self.assertTrue(all(abs(v - e) <= 3 for v, e in zip(vals, exp)), f"A2 cut wrong: {vals[:5]} vs {exp[:5]}")
        finally:
            prof_path.unlink(missing_ok=True)

    def _plan_with_profile(self, p):
        plan = segment.plan(self.project, p)
        plan_path = self.tmp / "restyle" / "plans" / f"{p['id']}.json"
        plan_path.parent.mkdir(parents=True, exist_ok=True)
        _dump(plan, plan_path)
        prof_path = Path(_MODELS_TMP) / f"{p['id']}.json"
        _dump(p, prof_path)
        self.addCleanup(prof_path.unlink, missing_ok=True)
        return plan, plan_path

    def _guide(self, plan, seg, p):
        return guides.build(self.project, plan, seg, p,
                            self.tmp / "restyle" / "guides" / p["id"] / seg["id"], (64, 36))

    def test_conform_refuses_drift(self):
        p = profile(id="tdrift")
        plan, plan_path = self._plan_with_profile(p)
        seg = plan["segments"][0]
        m = self._guide(plan, seg, p)
        short = self.tmp / "short.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m["file"], "-vf",
                        f"trim=end_frame={seg['frames'] - 4}", "-c:v", "libx264", str(short)], check=True)
        with self.assertRaisesRegex(Stop, "did not keep timing"):
            conform.conform(self.project, plan_path, seg["id"], short, "a1")

    def test_alignment_recovers_offset_for_unlocked_models(self):
        p = profile(id="tsd", timing_locked=False, out_shortfall_s=0.4,
                    guide={"fps": FPS, "frame_grid": None, "roll_s": 0.25, "min_tail_frames": 10},
                    input={"min_s": 1.0, "max_s": 3.0, "max_cuts": 5})
        plan, plan_path = self._plan_with_profile(p)
        seg = next(s for s in plan["segments"] if "A2" in s["shots"])
        m = self._guide(plan, seg, p)
        take = self.tmp / "early_short.mp4"                     # starts 3 frames late, ends 6 frames early
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m["file"], "-vf",
                        f"trim=start_frame=3:end_frame={seg['frames'] - 6},setpts=PTS-STARTPTS,scale=128:72",
                        "-c:v", "libx264", "-crf", "1", str(take)], check=True)
        rep = conform.conform(self.project, plan_path, seg["id"], take, "a1")
        self.assertEqual(rep["offset_frames"], -3)
        idx = {sid: i for i, (sid, *_r) in enumerate(SHOTS)}
        a2 = next(s for s in rep["shots"] if s["id"] == "A2")
        vals = decode(a2["file"])
        exp = [level(idx["A2"], f) for f in range(7, 7 + 36)]
        self.assertTrue(all(abs(v - e) <= 3 for v, e in zip(vals, exp)), "aligned cut-back is off")
        lost = self.tmp / "lost.mp4"                            # 12 frames missing at the head: core lost
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", m["file"], "-vf",
                        "trim=start_frame=12,setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "1", str(lost)], check=True)
        with self.assertRaisesRegex(Stop, "lacks part of the shots' core"):
            conform.conform(self.project, plan_path, seg["id"], lost, "a2")


if __name__ == "__main__":
    unittest.main()
