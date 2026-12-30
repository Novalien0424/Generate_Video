"""Tests for render_scan.py: the parsing and the mapping on canned text and synthetic cues, and the exit status on two
drawn clips (skipped without ffmpeg).

    python -m unittest discover -s skills/course-kit/tests -p test_render_scan.py
"""
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
import render_scan as R  # noqa: E402

LOG = """Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'A.mp4':
[freezedetect @ 0x600] lavfi.freezedetect.freeze_start: 3.23333
[freezedetect @ 0x600] lavfi.freezedetect.freeze_duration: 2.76667
[freezedetect @ 0x600] lavfi.freezedetect.freeze_end: 6
[freezedetect @ 0x600] lavfi.freezedetect.freeze_start: 17.5
"""


def cue(scene, beat, group, frame, film):
    return {"id": f"{scene}-b{beat:02d}", "scene": scene, "beat": beat, "group": group, "frame_group": frame, "frame": film}


# group A = S01 and S03, split in the film by group B = S02
CUES = [cue("S01", 1, "A", 12, 12), cue("S01", 2, "A", 97, 97), cue("S02", 1, "B", 5, 305),
        cue("S03", 1, "A", 310, 910), cue("S03", 12, "A", 500, 1100)]


class PureTest(unittest.TestCase):
    def test_still_spans(self):
        self.assertEqual(R.still_spans(LOG, 20.0), [(3.23333, 6.0), (17.5, 20.0)])   # the open one ends with the group
        self.assertEqual(R.still_spans("frame= 600 fps=0.0", 20.0), [])

    def test_beats_are_on_the_group_clock(self):
        beats = R.group_beats(CUES, "A", 30)
        self.assertEqual([b[1:] for b in beats], [("S01", 1), ("S01", 2), ("S03", 1), ("S03", 12)])
        self.assertAlmostEqual(beats[2][0], 310 / 30)

    def test_locate(self):
        beats = R.group_beats(CUES, "A", 30)
        self.assertEqual(R.locate(beats, 0.1, 30), "start")
        self.assertEqual(R.locate(beats, 3.23333, 30), "S01 b02+0.0s")    # frame 97, rounded down by ffmpeg
        self.assertEqual(R.locate(beats, 6.0, 30), "S01 b02+2.8s")
        self.assertEqual(R.locate(beats, 17.5, 30), "S03 b12+0.8s")

    def test_flat_runs(self):
        flat, drawn = bytes([90]) * (R.W * R.H), bytes([90, 140]) * (R.W * R.H // 2)
        noisy = bytes([90, 91]) * (R.W * R.H // 2)                        # encoder noise is still flat
        self.assertEqual(R.flat_runs([flat, noisy, drawn, drawn, flat]), (5, [(0, 1), (4, 4)]))
        self.assertEqual(R.flat_runs([drawn]), (1, []))
        self.assertEqual(R.flat_runs([]), (0, []))

    def test_report(self):
        beats = R.group_beats(CUES, "A", 30)
        lines = R.report("u01 A", [(3.23333, 6.0)], [(310, 312)], beats, 30)
        self.assertIn("(2.8 s)  S01 b02+0.0s → S01 b02+2.8s", lines[0])
        self.assertIn("(frames 310–312)  S03 b01+0.0s → S03 b01+0.1s", lines[1])
        self.assertEqual(lines[2], "u01 A: FAIL, 1 still span(s), 1 flat run(s)")
        self.assertEqual(R.report("u01 A", [], [], beats, 30), ["u01 A: ok, 0 still span(s), 0 flat run(s)"])


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class RenderTest(unittest.TestCase):
    """Four-second groups: M moves, F is one flat colour, X has no render, L has a render of another length."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        renders, work = self.root / "u01/renders/groups", self.root / "u01/work"
        renders.mkdir(parents=True)
        work.mkdir()
        (self.root / "course.json").write_text("{}")
        for gid, src in (("M", "testsrc=s=320x180:r=30:d=4"), ("F", "color=c=0x1F4E4A:s=320x180:r=30:d=4"),
                         ("L", "testsrc=s=320x180:r=30:d=1")):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", src, "-pix_fmt", "yuv420p",
                            str(renders / f"{gid}.mp4")], check=True)
        (work / "timeline.json").write_text(json.dumps({"fps": 30, "groups": [{"id": g, "dur_f": 120} for g in "MFXL"]}))
        (work / "cues.json").write_text(json.dumps([cue("S01", 1, "F", 0, 0)]))

    def scan(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as e:
            R.main(["--course", str(self.root), "u01", *args])
        return e.exception.code, buf.getvalue()

    def test_a_moving_group_passes(self):
        # testsrc changes its counter once a second, so nothing stands still for the default 2.5 s
        self.assertEqual(self.scan("M"), (0, "u01 M: ok, 0 still span(s), 0 flat run(s)\n"))

    def test_a_flat_still_group_fails_on_both(self):
        code, out = self.scan("F")
        self.assertEqual(code, 1)
        self.assertIn("(frames 0–119)  S01 b01+0.0s → S01 b01+4.0s", out)
        self.assertIn("u01 F: FAIL, 1 still span(s), 1 flat run(s)", out)
        self.assertIn("0 still span(s), 1 flat run(s)", self.scan("--min", "10", "F")[1])

    def test_missing_and_stale_renders_fail_and_the_rest_is_scanned(self):
        code, out = self.scan()
        self.assertEqual(code, 1)
        self.assertIn("u01 M: ok", out)
        self.assertIn("u01 X: FAIL, no delivery render at", out)
        self.assertIn("u01 L: FAIL, L.mp4: 30 frames, the timeline gives 120", out)
        self.assertEqual(self.scan("Z"), (1, "u01 Z: FAIL, not a group of the timeline\n"))


if __name__ == "__main__":
    unittest.main()
