from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "caption_check.py"


class CaptionCheck(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def check(self, srt, *clock, transcript=None):
        caption_file = self.root / "sample.srt"
        if isinstance(srt, str):
            srt = srt.encode("utf-8")
        caption_file.write_bytes(srt)
        command = [sys.executable, str(SCRIPT), str(caption_file), *(clock or ("--duration", "2"))]
        if transcript is not None:
            transcript_file = self.root / "sample.txt"
            transcript_file.write_text(transcript, encoding="utf-8")
            command.extend(["--transcript", str(transcript_file)])
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        self.assertEqual(caption_file.read_bytes(), srt)
        if transcript is not None:
            self.assertEqual(transcript_file.read_text(encoding="utf-8"), transcript)
        return result

    def test_unicode_bilingual_wraps_and_exact_end(self):
        srt = ("\ufeff1\r\n00:00:00,000 --> 00:00:01,000\r\n參考\r\nCafe\u0301 moka\r\n\r\n"
               "2\r\n00:00:01,000 --> 00:00:02,000\r\n資料。\r\n你好")
        result = self.check(srt, transcript="\ufeff參考Café  moka資料。你好\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Checked 2 cue(s) against 2 s and transcript matched", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_changed_missing_reordered_or_extra_text_does_not_leak_payload(self):
        srt = ("1\n00:00:00,000 --> 00:00:01,000\nprivate alpha\n\n"
               "2\n00:00:01,000 --> 00:00:02,000\nsecret beta\n")
        cases = {
            "private alpha secret gamma": "differs at cue 2",
            "private alpha secret beta delta": "additional text after cue 2",
            "private alpha": "differs at cue 2",
            "secret beta private alpha": "differs at cue 1",
            "privatealpha secret beta": "differs at cue 1",
            "Private alpha secret beta": "differs at cue 1",
            "private alpha, secret beta": "differs at cue 2",
            " \n": "transcript has no text",
        }
        for transcript, diagnostic in cases.items():
            with self.subTest(transcript=transcript):
                result = self.check(srt, transcript=transcript)
                self.assertEqual(result.returncode, 1)
                self.assertIn(diagnostic, result.stderr)
                self.assertNotRegex(result.stdout + result.stderr, r"private|alpha|secret|beta|gamma")

    def test_structure_and_range_errors(self):
        cases = {
            "": "SRT has no cues",
            "2\n00:00:00,000 --> 00:00:01,000\ntext": "expected index 1",
            "1\n00:60:00,000 --> 00:00:01,000\ntext": "expected a timing line",
            "1\n00:00:00.000 --> 00:00:01.000\ntext": "expected a timing line",
            "1\n00:00:00,000 --> 00:00:01,000\n": "has no caption text",
            "1\n00:00:01,000 --> 00:00:01,000\ntext": "must start before it ends",
            "1\n00:00:01,500 --> 00:00:01,000\ntext": "must start before it ends",
            "1\n00:00:00,000 --> 00:00:02,001\ntext": "ends after the 2 s duration",
            "1\n00:00:00,000 --> 00:00:01,000\ntext\n2\n00:00:01,000 --> 00:00:02,000\ntext":
                "Check the blank line between cues",
            "1\n00:00:01,000 --> 00:00:02,000\ntext\n\n2\n00:00:00,000 --> 00:00:00,500\ntext":
                "cue 2 (line 5, 00:00:00,000 --> 00:00:00,500) starts before the previous cue",
        }
        for srt, diagnostic in cases.items():
            with self.subTest(srt=srt):
                result = self.check(srt)
                self.assertEqual(result.returncode, 1)
                self.assertIn(diagnostic, result.stderr)

    def test_overlap_warns_even_when_previous_cue_ends_earlier(self):
        result = self.check("1\n00:00:00,000 --> 00:00:02,000\nfirst\n\n"
                            "2\n00:00:00,250 --> 00:00:00,500\nsecond\n\n"
                            "3\n00:00:01,000 --> 00:00:01,500\nthird\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Warning: cue 3 (line 9, 00:00:01,000 --> 00:00:01,500) overlaps cue 1", result.stderr)

    def test_bad_input_returns_usage_error(self):
        result = self.check(b"\xff")
        self.assertEqual(result.returncode, 2)
        self.assertIn("SRT is not UTF-8", result.stderr)
        result = self.check("1\n00:00:00,000 --> 00:00:00,001\n\x00")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unexpected control characters", result.stderr)
        for duration in ("NaN", "Infinity", "0", "-1", "abc"):
            with self.subTest(duration=duration):
                result = self.check("", "--duration", duration)
                self.assertEqual(result.returncode, 2)
                self.assertIn("positive, finite number", result.stderr)

    def test_fractional_duration_is_not_rounded_up(self):
        srt = "1\n00:00:00,000 --> 00:00:01,001\ntext"
        result = self.check(srt, "--duration", "1.0009")
        self.assertEqual(result.returncode, 1)
        self.assertIn("00:00:01,001) ends after the 1.0009 s duration", result.stderr)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_probes_fractional_rate_mp4_and_rejects_audio_only(self):
        video = self.root / "film sample.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=32x32:r=30000/1001",
                        "-frames:v", "30", "-c:v", "mpeg4", str(video)], check=True, timeout=10)
        srt = "1\n00:00:00,001 --> 00:00:01,001\ntext"
        inside = self.check(srt, "--video", str(video))
        self.assertEqual(inside.returncode, 0, inside.stderr)
        outside = self.check(srt.replace("01,001", "01,002"), "--video", str(video))
        self.assertEqual(outside.returncode, 1, outside.stderr)
        self.assertIn("ends after", outside.stderr)

        audio = self.root / "audio only.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc", "-t", "1",
                        str(audio)], check=True, timeout=10)
        result = self.check(srt, "--video", str(audio))
        self.assertEqual(result.returncode, 2)
        self.assertIn("did not find a readable video stream", result.stderr)


if __name__ == "__main__":
    unittest.main()
