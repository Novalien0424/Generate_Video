"""verify.py flash detection and contact-sheet sampling; synthetic clips only."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("verify", HERE / "verify.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class ThinTests(unittest.TestCase):
    def test_under_the_cap_is_unchanged(self):
        self.assertEqual(verify.thin([1, 2, 3], 24), [1, 2, 3])

    def test_over_the_cap_keeps_both_ends(self):
        got = verify.thin(list(range(500)), 200)
        self.assertEqual(len(got), 200)
        self.assertEqual((got[0], got[-1]), (0, 499))
        self.assertLessEqual(max(b - a for a, b in zip(got, got[1:])), 3)

    def test_moments_reach_the_end_of_a_long_film(self):
        import argparse
        args = argparse.Namespace(timeline=None, audiomap=None, lyrics=None, max_frames=24)
        pts = verify.moments(args, 600.0)
        self.assertEqual(len(pts), 24)
        self.assertGreater(pts[-1][0], 599.0)
        self.assertEqual(args.moments_total, 61)


class FlashTests(unittest.TestCase):
    def test_cut_is_not_a_flash(self):
        ydif = [0.5] * 30 + [80.0] + [0.5] * 30
        self.assertEqual(verify.one_frame_flashes(ydif), [])

    def test_one_frame_flash_is_found(self):
        ydif = [0.5] * 30 + [90.0, 90.0] + [0.5] * 30
        self.assertEqual(verify.one_frame_flashes(ydif), [30])

    def test_busy_motion_is_not_a_flash(self):
        ydif = [20.0, 22.0, 25.0, 21.0, 24.0, 23.0] * 10
        self.assertEqual(verify.one_frame_flashes(ydif), [])

    def test_rendered_clip(self):
        with tempfile.TemporaryDirectory(prefix="video-verify-test-") as d:
            clip = Path(d) / "clip.mp4"
            src = ("color=c=black:s=160x90:r=30:d=3,"
                   "drawbox=c=white:t=fill:enable='eq(n,30)',"
                   "drawbox=c=gray:t=fill:enable='gte(n,60)'")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-c:v", "libx264",
                            "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(clip)], check=True)
            times, ydif = verify.luma_diffs(clip)
            self.assertEqual(len(times), 90)
            found = [round(times[i], 2) for i in verify.one_frame_flashes(ydif)]
            self.assertEqual(found, [1.0])  # the white frame at n=30, not the cut to grey at n=60


if __name__ == "__main__":
    unittest.main()
