"""Check known transitions in an encoded video, including an incorrect in-between frame."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "state_change.py"


class ChangeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for i, color in enumerate(["red", "blue", "lime"]):
            Image.new("RGB", (160, 90), color).save(cls.root / f"{i}.png")
        cls.red, cls.blue = [cls.root / f"{i}.png" for i in range(2)]
        for source, seq in [("cut", "0000011111"), ("glitch", "0000011211")]:
            for i, image in enumerate(seq):
                (cls.root / f"{source}{i}.png").symlink_to(cls.root / f"{image}.png")
            subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-framerate",
                    "10",
                    "-i",
                    str(cls.root / f"{source}%d.png"),
                    "-c:v",
                    "mpeg4",
                    "-pix_fmt",
                    "yuv420p",
                    str(cls.root / f"{source}.mp4"),
                ],
                check=True,
            )

    def review(
        self, cue=".5", name="cut", reverse=False, tie=False, box=("0", "0", "1", "1"),
        detail=False,
    ):
        a, b = (self.blue, self.red) if reverse else (self.red, self.blue)
        output = self.root / f"{self._testMethodName}.png"
        p = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                self.root / f"{name}.mp4",
                a,
                a if tie else b,
                output,
                "--span",
                "0",
                "1",
                "--at",
                cue,
                "--box",
                *box,
                *(["--detail"] if detail else []),
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertIn(p.returncode, [0, 1, 2], p.stderr)
        row = json.loads(p.stdout)
        self.assertEqual(output.is_file(), p.returncode != 2, row)
        return p.returncode, row

    def test_exact(self):
        code, result = self.review()
        self.assertEqual(code, 0, result)
        self.assertEqual(result["cue_frame"], 5)
        self.assertEqual([f["frame"] for f in result["frames"]], list(range(10)))
        self.assertEqual(set(result["sha256"]), {"video", "before", "after", "sheet"})
        self.assertEqual(result["sample_size"], [640, 360])

    def test_detailed_crop_retains_a_stray_frame(self):
        code, row = self.review(name="glitch", box=("0.25", "0.25", "0.30", "0.30"), detail=True)
        self.assertEqual(code, 1, row)
        self.assertEqual(row["sample_size"], [96, 54])
        self.assertEqual([f["frame"] for f in row["frames"] if not f["match"]], [7])

    def test_late(self):
        code, result = self.review(".6")
        self.assertEqual(code, 1, result)
        self.assertEqual([f["frame"] for f in result["frames"] if not f["match"]], [5])

    def test_wrong_frame_inside_second_hold(self):
        code, result = self.review(name="glitch")
        self.assertEqual(code, 1, result)
        self.assertEqual([f["frame"] for f in result["frames"] if not f["match"]], [7])

    def test_reverse(self):
        code, result = self.review(reverse=True)
        self.assertEqual(code, 1, result)
        self.assertTrue(all(not f["match"] for f in result["frames"]))

    def test_inconclusive(self):
        for args in ({"tie": True}, {"box": ("0", "0", "0", "1")}, {"cue": "0"}):
            with self.subTest(args=args):
                code, result = self.review(**args)
                self.assertEqual(code, 2, result)
                self.assertIn("error", result)
