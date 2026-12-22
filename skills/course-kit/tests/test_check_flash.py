"""Tests for check_flash.sh: a clip with one white frame reads `flash`, a steady pan reads `move`, a time without a
frame on each side is skipped. Synthetic clips made with ffmpeg's lavfi sources; skipped without ffmpeg or magick.

    python -m unittest discover -s skills/course-kit/tests -p test_check_flash.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_flash.sh"
TOOLS = all(shutil.which(t) for t in ("ffmpeg", "ffprobe", "magick"))


def clip(path, source, vf):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", source, "-vf", vf,
                    "-pix_fmt", "yuv420p", str(path)], check=True)


@unittest.skipUnless(TOOLS, "needs ffmpeg, ffprobe and magick on PATH")
class CheckFlashTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        cls.flash, cls.pan = d / "flash.mp4", d / "pan.mp4"
        clip(cls.flash, "color=c=gray:s=320x180:r=30:d=2",
             "drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='eq(n\\,30)'")
        clip(cls.pan, "testsrc=s=640x360:r=30:d=2", "crop=320:180:x='n*8':y=60")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_check(self, film, *times):
        out = Path(self.tmp.name) / f"out-{film.stem}"
        r = subprocess.run(["bash", str(SCRIPT), str(film), *times], capture_output=True, text=True,
                           env={"PATH": os.environ["PATH"], "CHECK_FLASH_DIR": str(out)})
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_one_white_frame_is_a_flash(self):
        lines = self.run_check(self.flash, "1.0")
        self.assertTrue(lines[0].startswith("1.0 s (frame 30): pairs"), lines)
        self.assertTrue(lines[0].endswith("| flash"), lines)
        self.assertIn("| across 29-31 0 |", lines[0])

    def test_a_steady_pan_is_a_move(self):
        line = self.run_check(self.pan, "1.0")[0]
        self.assertTrue(line.endswith("| move"), line)
        nb = [float(x) for x in line.split("pairs ")[1].split(" | ")[0].split()[1::2]]
        across = float(line.split("| across 29-31 ")[1].split(" |")[0])
        self.assertGreaterEqual(across, max(nb))

    def test_nothing_changing_is_still_and_the_first_frame_is_skipped(self):
        lines = self.run_check(self.flash, "0.5", "0")
        self.assertTrue(lines[0].endswith("| still"), lines)
        self.assertIn("skipped", lines[1])

    def test_usage(self):
        r = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
