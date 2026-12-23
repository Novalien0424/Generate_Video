"""Tests for frame_use.py: the numbers of one cue tile, the runs it reports, and the cue sheets it reads back.
Drawn tiles only; no engine, no course.

    python -m unittest discover -s skills/course-kit/tests -p test_frame_use.py
"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
import frame_use as F  # noqa: E402
import hfgroup as H  # noqa: E402


def tile(*boxes):
    """A bare mat with paper boxes (x0, y0, x1, y1 in frame pixels)."""
    t = np.full((F.TILE_H, F.TILE_W, 3), F.MAT, dtype=int)
    for x0, y0, x1, y1 in boxes:
        t[y0 // F.S:y1 // F.S, x0 // F.S:x1 // F.S] = (255, 246, 224)
    return t


class MeasureTest(unittest.TestCase):
    def test_bare_mat(self):
        m = F.measure(tile())
        self.assertIsNone(m["bbox"])
        self.assertEqual((m["low_share"], m["small"], m["top_heavy"], m["light_low"]), (0.0, True, False, False))

    def test_top_heavy_and_its_lower_third(self):
        m = F.measure(tile((100, 160, 1800, 560)))
        self.assertEqual(m["bbox"], [100, 160, 1800, 560])
        self.assertTrue(m["top_heavy"])
        self.assertEqual(m["low_share"], 0.0)
        self.assertFalse(m["light_low"])                     # one flag per fault

    def test_a_lone_tag_does_not_fill_the_lower_third(self):
        m = F.measure(tile((100, 200, 1800, 560), (60, 820, 400, 880)))
        self.assertFalse(m["top_heavy"])                     # the box reaches y = 880
        self.assertTrue(m["light_low"])
        self.assertAlmostEqual(m["low_share"], 340 * 60 / (1700 * 360 + 340 * 60), places=2)

    def test_content_spread_over_the_height(self):
        m = F.measure(tile((100, 160, 1800, 880)))
        self.assertFalse(m["top_heavy"] or m["light_low"] or m["small"])
        self.assertAlmostEqual(m["low_share"], (880 - F.THIRD) / 720, places=1)

    def test_tags_and_subtitle_zone_are_not_content(self):
        self.assertIsNone(F.measure(tile((400, 0, 1900, 80), (0, 904, 1900, 1080)))["bbox"])


class ReportTest(unittest.TestCase):
    """Sheets written by hfgroup.sheet(), read back by report()."""

    def setUp(self):
        if not H.font_path_mono().is_file():
            self.skipTest("the label font (course.json fonts.mono) is not installed")
        from PIL import Image
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.addCleanup(setattr, H, "COURSE", H.COURSE)
        H.COURSE = self.root
        self.review = self.root / "u01/hf/A/review"
        self.review.mkdir(parents=True)
        (self.root / "u01/work").mkdir()
        full, tag = (100, 160, 1800, 880), ((100, 200, 1800, 560), (60, 820, 400, 880))
        frames = [(0, tile(full)), (60, tile(*tag)), (150, tile(*tag)), (210, tile(*tag)), (300, tile(full)),
                  (330, tile((100, 160, 1800, 560)))]        # the last one is flagged alone: never reported
        self.cues = [{"id": f"S01-b{i:02d}", "group": "A", "frame_group": f} for i, (f, _) in enumerate(frames, 1)]
        paths = []
        for i, (_, t) in enumerate(frames):
            paths.append(self.root / f"{i}.png")
            Image.fromarray(t.astype("uint8")).resize((1920, 1080), Image.NEAREST).save(paths[-1])
        self.write_cues()
        timeline = {"groups": [{"id": "A", "scenes": ["S01"], "dur_f": 400, "start_f": 0}]}
        (self.root / "u01/work/timeline.json").write_text(json.dumps(timeline), encoding="utf-8")
        H.sheet(paths, [f"{c['id']} f{c['frame_group']}" for c in self.cues], self.review / "review-cues.jpg", 480, 4)

    def write_cues(self):
        (self.root / "u01/work/cues.json").write_text(json.dumps(self.cues), encoding="utf-8")

    def report(self, **kw):
        out = io.StringIO()
        with redirect_stdout(out):
            F.report("u01", "A", hf=H, **kw)
        return out.getvalue()

    def test_flags_a_stretch_and_writes_the_numbers(self):
        out = self.report(write_json=True)
        self.assertIn("frame use: light-low S01-b02..S01-b04 f60–210 (5.0 s, 3 cues)", out)
        self.assertIn("lower third 3%", out)
        self.assertNotIn("top-heavy", out)
        j = json.loads((self.review / "frame-use.json").read_text(encoding="utf-8"))
        self.assertEqual((len(j["flags"]), len(j["frames"])), (1, 6))

    def test_a_sheet_older_than_the_cues_is_refused(self):
        self.cues[1]["frame_group"] = 75
        self.write_cues()
        self.assertIn("not measured, review-cues.jpg does not match", self.report())
        (self.review / "review-cues.jpg").unlink()
        self.assertIn("not measured, no review-cues.jpg", self.report())


if __name__ == "__main__":
    unittest.main()
