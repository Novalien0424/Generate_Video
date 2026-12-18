"""verify.py delivery and review checks on synthetic clips only."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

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


class DeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="video-delivery-test-")
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.silent = cls.root / "silent.mp4"
        cls.master = cls.root / "master.wav"
        cls.mixed = cls.root / "mixed.mp4"
        cls.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=160x90:r=30000/1001:d=2",
                   "-c:v", "libx264", "-preset", "ultrafast", cls.silent)
        cls.ffmpeg("-f", "lavfi", "-i", "sine=frequency=440:duration=2", cls.master)
        cls.ffmpeg("-i", cls.silent, "-i", cls.master, "-c:v", "copy", "-c:a", "aac", cls.mixed)

    @staticmethod
    def ffmpeg(*args):
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", *map(str, args)], check=True)

    def setUp(self):
        self.qa = self.root / self._testMethodName

    def run_verify(self, final, *args):
        result = subprocess.run([sys.executable, str(HERE / "verify.py"), "--final", str(final),
                                 "--qa-dir", str(self.qa), *map(str, args)], text=True, capture_output=True)
        report = json.loads((self.qa / "report.json").read_text())
        checks = {item["check"]: item["status"] for item in report["results"]}
        return result, report, checks

    def test_silent_cut_requires_duration_and_compares_exact_rational_fps(self):
        result = subprocess.run([sys.executable, str(HERE / "verify.py"), "--final", str(self.silent),
                                 "--video-only"], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--expect-duration", result.stderr)
        flags = ("--video-only", "--expect-duration", "2", "--expect-size", "160x90", "--expect-fps")
        result, report, checks = self.run_verify(self.silent, *flags, "30000/1001")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(checks["full decode"], "PASS")
        self.assertEqual(checks["fps vs brief"], "PASS")
        self.assertNotIn("loudness", checks)
        self.assertTrue(Path(report["contact_sheet"]).is_file())
        result, _, checks = self.run_verify(self.silent, *flags, "2997/100")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["fps vs brief"], "FAIL")
        result, _, checks = self.run_verify(self.silent, "--video-only", "--expect-duration", "2.1",
                                           "--expect-fps", "29.97")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["fps vs brief"], "PASS")
        self.assertEqual(checks["duration"], "FAIL")

    def test_wrong_audio_or_extra_picture_and_audio_streams_fail(self):
        extras = []
        for stream in ("v", "a"):
            extra = self.root / f"extra-{stream}.mp4"
            self.ffmpeg("-i", self.mixed, "-map", "0", "-map", f"0:{stream}", "-c", "copy", extra)
            extras.append((extra, "--master", self.master, "--skip-loudness"))
        cases = [(self.silent, "--master", self.master, "--skip-loudness"),
                 (self.mixed, "--video-only", "--expect-duration", "2"),
                 (self.master, "--master", self.master, "--skip-loudness"), *extras]
        for final, *flags in cases:
            with self.subTest(final=final.name):
                result, _, checks = self.run_verify(final, *flags)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(checks["stream layout"], "FAIL")

    def test_optional_sdr_contract_rejects_missing_tags(self):
        flags = ("--video-only", "--expect-duration", "2", "--expect-bt709")
        result, _, checks = self.run_verify(self.silent, *flags)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["SDR color tags"], "FAIL")
        tagged = self.root / "tagged.mp4"
        self.ffmpeg("-i", self.silent, "-vf", "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
                    "-colorspace", "bt709", "-color_trc", "bt709",
                    "-color_primaries", "bt709", "-color_range", "tv", "-c:v", "libx264", tagged)
        result, _, checks = self.run_verify(tagged, *flags)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(checks["SDR color tags"], "PASS")

    def test_edit_master_rejects_wrong_profile_and_lossy_audio(self):
        flags = ("--master", self.master, "--skip-loudness", "--profile", "prores-hq")
        for quality, audio, rate, expected in [
            ("hq", "pcm_s24le", "48000", ("PASS", "PASS")),
            ("lt", "pcm_s24le", "48000", ("FAIL", "PASS")),
            ("hq", "aac", "48000", ("PASS", "FAIL")),
            ("hq", "pcm_s24le", "44100", ("PASS", "FAIL")),
        ]:
            with self.subTest(quality=quality, audio=audio, rate=rate):
                clip = self.root / f"edit-{quality}-{audio}-{rate}.mov"
                self.ffmpeg("-i", self.silent, "-i", self.master, "-c:v", "prores_ks", "-profile:v", quality,
                            "-pix_fmt", "yuv422p10le", "-c:a", audio, "-ar", rate, clip)
                result, _, checks = self.run_verify(clip, *flags)
                self.assertEqual((checks["video format"], checks["edit audio"]), expected)
                self.assertEqual(result.returncode, int("FAIL" in expected), result.stdout + result.stderr)

    def test_edit_master_profile_is_opt_in_and_supports_silent_picture(self):
        clip = self.root / "picture-only.mov"
        self.ffmpeg("-i", self.silent, "-c:v", "prores_ks", "-profile:v", "hq", "-pix_fmt", "yuv422p10le", clip)
        flags = ("--video-only", "--expect-duration", "2")
        for movie, extra, expected in [(clip, (), "FAIL"), (clip, ("--profile", "prores-hq"), "PASS"),
                                        (self.silent, ("--profile", "prores-hq"), "FAIL")]:
            with self.subTest(name=movie.name, extra=extra):
                result, _, checks = self.run_verify(movie, *flags, *extra)
                self.assertEqual(checks["video format"], expected)
                self.assertNotIn("edit audio", checks)
                self.assertEqual(result.returncode, int(expected == "FAIL"), result.stdout + result.stderr)

    def test_silent_audio_cannot_pass_as_a_quiet_mix(self):
        quiet = self.root / "silent-audio.mp4"
        self.ffmpeg("-i", self.silent, "-f", "lavfi", "-i", "anullsrc=r=48000:d=2",
                    "-c:v", "copy", "-c:a", "aac", quiet)
        result, _, checks = self.run_verify(quiet, "--master", self.master)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["loudness"], "FAIL")

    def test_soft_captions_and_chapter_track_are_supported(self):
        sub = self.root / "caption.srt"
        sub.write_text("1\n00:00:00,100 --> 00:00:01,000\nFixture caption\n")
        meta = self.root / "chapter.ffmeta"
        meta.write_text(";FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND=2000\ntitle=Intro\n")
        output = self.root / "chaptered.mp4"
        self.ffmpeg("-i", self.mixed, "-i", sub, "-i", meta, "-map", "0", "-map", "1:s",
                    "-map_chapters", "2", "-c", "copy", "-c:s", "mov_text", output)
        result, report, checks = self.run_verify(output, "--master", self.master, "--skip-loudness",
                                                 "--expect-subtitles", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(checks["stream layout"], "PASS")
        self.assertEqual(checks["soft captions"], "PASS")
        self.assertIn("1 chapter(s)", next(row["detail"] for row in report["results"] if row["check"] == "stream layout"))

    def test_corrupt_video_packet_fails_full_decode(self):
        packets = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_packets",
                                  "-show_entries", "packet=pos", "-of", "json", str(self.silent)],
                                 text=True, capture_output=True, check=True)
        pos = int(json.loads(packets.stdout)["packets"][-5]["pos"])
        data = bytearray(self.silent.read_bytes())
        data[pos:pos + 4] = b"\x00\xff\xff\xff"  # Impossible H.264 NAL length within this packet.
        corrupt = self.root / "corrupt.mp4"
        corrupt.write_bytes(data)
        result, report, checks = self.run_verify(corrupt, "--video-only", "--expect-duration", "2")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["full decode"], "FAIL")
        self.assertIsNone(report["contact_sheet"])

    def test_one_frame_cut_has_review_evidence(self):
        one = self.root / "one.mp4"
        self.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=160x90:r=1:d=1", "-c:v", "libx264", one)
        result, report, _ = self.run_verify(one, "--video-only", "--expect-duration", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(report["frames"]), 1)

    def test_review_evidence_is_fresh_and_unrelated_stills_survive(self):
        flags = ("--video-only", "--expect-duration", "2")
        result, first, _ = self.run_verify(self.silent, *flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sheet = Path(first["contact_sheet"])
        first_sheet = sheet.read_bytes()
        untouched = self.qa / "frames" / "review.jpg"
        untouched.write_bytes(b"independent QA evidence")
        result, current, _ = self.run_verify(self.silent, *flags, "--max-frames", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(current["frames"]), 1)
        self.assertNotEqual(sheet.read_bytes(), first_sheet)
        result, report, checks = self.run_verify(self.silent, *flags, "--timeline", self.root / "missing.json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(checks["contact sheet"], "FAIL")
        self.assertEqual(report["frames"], [])
        self.assertIsNone(report["contact_sheet"])
        self.assertFalse(sheet.exists())
        self.assertEqual(untouched.read_bytes(), b"independent QA evidence")

    def test_missing_analysis_evidence_is_an_error(self):
        with patch.object(verify, "ff_stderr", return_value=""):
            with self.assertRaisesRegex(ValueError, "loudness measurement"):
                verify.loudness(self.mixed)
            with self.assertRaisesRegex(ValueError, "luma measurements"):
                verify.luma_diffs(self.mixed)


if __name__ == "__main__":
    unittest.main()
