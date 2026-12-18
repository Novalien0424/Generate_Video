"""Verify shot alignment with synthetic movies."""

import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "match_cut.py"


class MatchCutTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.rng = np.random.default_rng(16)
        self.background = np.full((42, 56, 3), 30, dtype=np.uint8)
        reference_frame = self.background.copy()
        reference_frame[7:16, 5:17] = self.rng.integers(16, 110, (9, 12, 3), dtype=np.uint8)
        self.reference = self.write_movie("reference.mkv", [self.background, reference_frame])
        patch = Image.fromarray(reference_frame[7:16, 5:17]).convert("L")
        self.template = np.asarray(patch.resize((16, 12), Image.Resampling.LANCZOS))

    def write_movie(self, name, frames, *, codec="ffv1"):
        path = self.root / name
        with av.open(str(path), "w") as container:
            stream = container.add_stream(codec, rate=24)
            stream.width, stream.height = frames[0].shape[1::-1]
            if codec == "ffv1":
                stream.pix_fmt = "bgr0"
            else:
                stream.pix_fmt = "bgr24"
                stream.options = {"crf": "2", "x264-params": "bframes=2:b-adapt=0:scenecut=0"}
            for index, pixels in enumerate(frames):
                frame = av.VideoFrame.from_ndarray(pixels, format="rgb24")
                frame.pts = 5 + index**2
                frame.time_base = Fraction(1, 24)
                container.mux(stream.encode(frame))
            container.mux(stream.encode())
        return path

    def place(self, x, y, patch):
        frame = self.background.copy()
        height, width = patch.shape
        frame[y : y + height, x : x + width] = patch[:, :, None]
        return frame

    def run_match(self, search, **overrides):
        flags = {
            "reference": (self.reference,),
            "frame": (1,),
            "box": (5, 7, 12, 9),
            "search": (search,),
            "span": (0, 3),
            "region": (6, 4, 36, 31),
            "widths": (8, 16),
            "step": (4,),
        }
        flags.update(overrides)
        command = [sys.executable, str(SCRIPT)]
        for flag, values in flags.items():
            command.extend((f"--{flag}", *map(str, values)))
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_finds_scaled_match_and_runner_up_at_absolute_indices(self):
        exact = self.place(23, 12, 2 * self.template + 5)
        noisy = np.clip(self.template + self.rng.integers(-12, 13, self.template.shape), 0, 255)
        runner_up = self.place(9, 20, noisy)
        search = self.write_movie(
            "search.mkv", [exact, self.background, self.background, exact, runner_up, exact]
        )

        result = self.run_match(search, span=(1, 5))

        self.assertEqual(result.returncode, 0, result.stderr)
        matches = json.loads(result.stdout)
        self.assertEqual(matches["best"], {"frame": 3, "score": 1.0, "box": [23, 12, 16, 12]})
        self.assertEqual(matches["runner_up"]["frame"], 4)
        self.assertEqual(matches["runner_up"]["box"], [9, 20, 16, 12])
        self.assertTrue(0.8 < matches["runner_up"]["score"] < 1)

    def test_equal_matches_prefer_earlier_frame_and_top_left(self):
        two_matches = self.place(7, 6, self.template)
        two_matches[21:33, 25:41] = self.template[:, :, None]
        search = self.write_movie("search.mkv", [two_matches, self.background, two_matches])

        result = self.run_match(search)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "best": {"frame": 0, "score": 1.0, "box": [7, 6, 16, 12]},
                "runner_up": {"frame": 2, "score": 1.0, "box": [7, 6, 16, 12]},
            },
        )

    @unittest.skipUnless("libx264rgb" in av.codecs_available, "requires the libx264rgb encoder")
    def test_frames_with_reordered_packets_are_counted_in_presentation_order(self):
        frames = [self.background] * 7
        frames[2] = self.place(23, 12, self.template)
        search = self.write_movie("reordered.mkv", frames, codec="libx264rgb")
        with av.open(str(search)) as container:
            decoded = list(container.decode(video=0))
        self.assertEqual(decoded[2].pict_type, av.video.frame.PictureType.B)

        result = self.run_match(search, span=(1, 5))

        self.assertEqual(result.returncode, 0, result.stderr)
        best = json.loads(result.stdout)["best"]
        self.assertEqual(best["frame"], 2)
        self.assertEqual(best["box"], [23, 12, 16, 12])
        self.assertGreater(best["score"], 0.98)

    def test_flat_windows_cannot_beat_a_negative_match(self):
        inverted = self.place(23, 12, 255 - self.template)
        search = self.write_movie("search.mkv", [self.background, inverted, self.background])

        result = self.run_match(search, region=(23, 12, 16, 12), widths=(16, 16))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "best": {"frame": 1, "score": -1.0, "box": [23, 12, 16, 12]},
                "runner_up": None,
            },
        )

    def test_large_region_streams_scales_across_frames(self):
        # At 640x400 and 21 widths the conservative cache bound exceeds 32 MiB.
        pixels = np.full((400, 640, 3), 30, dtype=np.uint8)
        target = pixels.copy()
        target[366:378, 578:594] = self.template[:, :, None]
        file = self.write_movie("broad.mkv", [pixels, target, target])
        result = self.run_match(file, region=(0, 0, 640, 400), widths=(8, 28), step=(1,))
        self.assertEqual(result.returncode, 0, result.stderr)
        matches = json.loads(result.stdout)
        self.assertEqual(matches["best"]["box"], [578, 366, 16, 12])
        self.assertEqual(matches["runner_up"]["frame"], 2)

    def test_invalid_inputs_and_truncated_span_fail_without_results(self):
        search = self.write_movie("short.mkv", [self.place(23, 12, self.template), self.background])
        cases = (
            ({"span": (0, 3)}, "ended before requested frame 2"),
            ({"span": (1, 1)}, "0 <= FIRST < STOP"),
            ({"frame": (2,), "span": (0, 2)}, "--reference ended before requested frame 2"),
            ({"frame": (0,), "span": (0, 2)}, "reference patch is flat"),
            ({"box": (55, 7, 12, 9)}, "--box exceeds"),
            ({"region": (30, 4, 36, 31)}, "--region exceeds"),
            ({"widths": (8, 40)}, "tested patch dimensions exceed"),
            ({"step": (0,)}, "positive --step"),
            ({"span": (1, 2)}, "no non-flat search windows"),
        )
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                result = self.run_match(search, **overrides)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
