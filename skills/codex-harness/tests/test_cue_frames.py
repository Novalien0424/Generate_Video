"""Exercise the cue sheet CLI with generated color frames."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "cue_frames.py"
COLORS = ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (0, 255, 255), (255, 0, 255))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class CueFramesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.sheet = self.root / "cues.png"

    def make_clip(self, name, rate, *args):
        path = self.root / name
        frames = b"".join(bytes(rgb) * (32 * 24) for rgb in COLORS)
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "32x24", "-framerate", rate, "-i", "pipe:0", *args, str(path),
        ], input=frames, check=True, capture_output=True)
        return path

    def cue(self, video, *times):
        command = [sys.executable, str(SCRIPT), "--video", str(video), "--out", str(self.sheet)]
        for at in times:
            command.extend(("--at", at))
        return subprocess.run(command, text=True, capture_output=True)

    def assert_tile(self, sheet, row, column, rgb):
        pixel = sheet.getpixel((336 + column * 650, 249 + row * 485))
        self.assertTrue(all(abs(actual - expected) <= 5 for actual, expected in zip(pixel, rgb)),
                        f"row {row}, column {column}: {pixel} differs from {rgb}")

    def test_fractional_boundaries_and_display_order(self):
        video = self.make_clip("fractional.mp4", "24000/1001", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                               "-x264-params", "bframes=2:b-adapt=0", "-video_track_timescale", "24000")
        original = video.read_bytes()
        result = self.cue(video, "0.041708333333", "1001/24000", "0.2502499")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn("previous: no frame | current: frame 0 at 0 s | next: frame 1", lines[0])
        self.assertIn("previous: frame 0 at 0 s | current: frame 1", lines[1])
        self.assertIn("current: frame 1 at 0.041708333333 s (1001/24000 s)", lines[1])
        self.assertIn("current: frame 5", lines[2])
        self.assertIn("next: no frame", lines[2])
        with Image.open(self.sheet) as sheet:
            for row, expected in enumerate(((None, 0, 1), (0, 1, 2), (4, 5, None))):
                for column, index in enumerate(expected):
                    rgb = (9, 12, 16) if index is None else COLORS[index]
                    self.assert_tile(sheet, row, column, rgb)
        self.assertEqual(video.read_bytes(), original)

    def test_variable_frame_rate_and_nonzero_timestamp_origin(self):
        video = self.make_clip("variable.mkv", "10", "-vf", "setpts=N*N", "-fps_mode", "vfr",
                               "-c:v", "ffv1", "-output_ts_offset", "2")
        result = self.cue(video, "0", "0.399999", "0.4", "0.88")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn("current: frame 0 at 0 s", lines[0])
        self.assertIn("current: frame 1 at 0.1 s | next: frame 2 at 0.4 s", lines[1])
        self.assertIn("current: frame 2 at 0.4 s | next: frame 3 at 0.9 s", lines[2])
        self.assertIn("current: frame 2 at 0.4 s | next: frame 3 at 0.9 s", lines[3])
        with Image.open(self.sheet) as sheet:
            for row, expected in enumerate((0, 1, 2, 2)):
                self.assert_tile(sheet, row, 1, COLORS[expected])

    def test_fractional_start_uses_stream_tick_precision(self):
        video = self.make_clip("shifted.ts", "24000/1001", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                               "-muxdelay", "0", "-output_ts_offset", "0.100011")
        result = self.cue(video, "0", "1877/45000")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn("current: frame 0 at 0 s", lines[0])
        self.assertIn("current: frame 1", lines[1])

    def test_video_start_offset_and_end_are_reported(self):
        video = self.make_clip("delayed.mkv", "10", "-f", "lavfi", "-i", "anullsrc=d=1", "-map", "0:v:0",
                               "-map", "1:a:0", "-vf", "setpts=PTS+2", "-c:v", "ffv1")
        result = self.cue(video, "0.199999")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("precedes the first video frame at 0.2 s", result.stderr)
        self.assertFalse(self.sheet.exists())
        result = self.cue(video, "0.8")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("at or after the video end at 0.8 s", result.stderr)
        self.assertFalse(self.sheet.exists())
        result = self.cue(video, "0.2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("current: frame 0 at 0.2 s | next: frame 1 at 0.3 s", result.stdout)

    def test_refuses_existing_output(self):
        video = self.make_clip("input.mkv", "10", "-c:v", "ffv1")
        self.sheet.write_bytes(b"keep existing data")
        result = self.cue(video, "0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("output already exists", result.stderr)
        self.assertEqual(self.sheet.read_bytes(), b"keep existing data")

    def test_motion_strip_includes_held_frame_and_excludes_end(self):
        video = self.make_clip("vfr.mkv", "10", "-vf", "setpts=N*N", "-fps_mode", "vfr", "-c:v", "ffv1")
        command = [sys.executable, str(SCRIPT), "--video", str(video), "--out", str(self.sheet),
                   "--span", "0.31", "1.6"]
        result = subprocess.run(command, text=True, capture_output=True, check=True)
        self.assertIn("3 tiles from frames 1–3", result.stdout)
        with Image.open(self.sheet) as sheet:
            for i in range(3):
                self.assertEqual(sheet.getpixel((218 + i*428, 110)), COLORS[i+1])

    def test_motion_strip_honors_step_and_validates_endpoints(self):
        video = self.make_clip("colors.mkv", "10", "-c:v", "ffv1")
        command = [sys.executable, str(SCRIPT), "--video", str(video), "--out", str(self.sheet), "--span"]
        for args in (["0.3", "0.2"], ["0", "0.601"], ["0", "0.4", "--step", "0"]):
            self.assertNotEqual(subprocess.run(command + args, capture_output=True).returncode, 0)
            self.assertFalse(self.sheet.exists())
        result = subprocess.run(command + ["0", "3/5", "--step", "4"], check=True, capture_output=True, text=True)
        self.assertIn("3 tiles from frames 0–5", result.stdout)
        with Image.open(self.sheet) as sheet:
            for i, frame in enumerate((0, 4, 5)):
                self.assertEqual(sheet.getpixel((218 + i*428, 110)), COLORS[frame])


if __name__ == "__main__":
    unittest.main()
