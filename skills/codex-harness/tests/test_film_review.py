from array import array
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave


SCRIPT = Path(__file__).resolve().parents[1] / "film_review.py"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class FilmReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.video = cls.root / "encoded cut.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=32x32:r=25:d=2",
            "-c:v", "mpeg4", str(cls.video),
        ], check=True, timeout=10)

    def setUp(self):
        self.plan_file = self.root / "plan.json"
        self.plan = {
            "profile": "intro",
            "limits": {"duration_tolerance_s": 0.02, "min_stop_s": 0.6,
                       "max_footage_fraction": 0.5, "max_footage_run_s": 1},
            "segments": [
                {"label": "Identity", "start_s": 0, "end_s": 1, "footage": False, "hold_s": 0.7},
                {"label": "Camera clip", "start_s": 1, "end_s": 1.5, "footage": True, "hold_s": None},
                {"label": "Camera thumbnail", "start_s": 1.5, "end_s": 2, "footage": True, "min_s": 0.5},
            ],
        }
        self.srt = self.root / "timed.srt"
        self.srt.write_text("1\n00:00:00,250 --> 00:00:00,800\nThis is ACME's platform.\n\n"
                            "2\n00:00:00,810 --> 00:00:01,000\nSave\ntime.\n", encoding="utf-8")

    def review(self, *args, video=None, raw_plan=None):
        self.plan_file.write_text(json.dumps(self.plan) if raw_plan is None else raw_plan, encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.plan_file), str(video or self.video), *args],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.stderr, "")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0 if report["pass"] else 1, report)
        return report

    def test_decoded_end_merged_footage_settled_holds_and_anchor_times(self):
        self.plan["anchors"] = [
            {"name": "brand", "pattern": "acme", "deadline_s": 0.8},
            {"name": "category", "pattern": r"\bplatform\b", "before_footage": True},
            {"name": "benefit", "pattern": "save time", "deadline_s": 1},
        ]
        report = self.review("--srt", str(self.srt))
        self.assertTrue(report["pass"], report)
        self.assertEqual(report["sha256"], {name: hashlib.sha256(path.read_bytes()).hexdigest()
                                           for name, path in (("video", self.video), ("plan", self.plan_file),
                                                              ("srt", self.srt))})
        timeline = report["timeline"]
        self.assertEqual(timeline["decoded_video_frames"], 50)
        self.assertEqual(timeline["decoded_video_end_s"], 2)
        self.assertEqual(timeline["footage_fraction"], 0.5)
        self.assertEqual(timeline["longest_footage_run_s"], 1)
        self.assertEqual(timeline["footage_runs"], [{"start_s": 1, "end_s": 2}])
        self.assertEqual([stop["hold_s"] for stop in timeline["readable_stops"]], [0.7, 0.5])
        self.assertEqual(report["anchors"][2]["cue"], {"index": 2, "start_s": 0.81, "end_s": 1})
        self.assertNotIn("ACME", json.dumps(report))

    def test_budget_and_readability_fail_with_actual_and_allowed_values(self):
        self.plan["limits"].update(max_footage_fraction=0.4, max_footage_run_s=0.6)
        self.plan["segments"][0]["hold_s"] = 0.5
        report = self.review()
        self.assertFalse(report["pass"])
        self.assertIn("footage fraction exceeds its budget", report["errors"])
        self.assertIn("longest footage run exceeds its budget", report["errors"])
        self.assertIn("readable hold is too short at Identity", report["errors"])
        self.assertEqual(report["timeline"]["max_footage_fraction"], 0.4)
        self.assertEqual(report["timeline"]["readable_stops"][0]["min_s"], 0.6)

    def test_timeline_rejects_gap_overlap_and_wrong_end(self):
        for start, diagnostic in ((1.001, "gap"), (0.999, "overlap")):
            with self.subTest(start=start):
                self.plan["segments"][1]["start_s"] = start
                self.assertIn(f"timeline {diagnostic}", " ".join(self.review()["errors"]))
        self.plan["segments"][1]["start_s"] = 1
        self.plan["segments"][-1]["end_s"] = 2.1
        self.assertIn("plan end differs from the encoded MP4 duration", self.review()["errors"])

    def test_audio_tail_means_decoded_video_does_not_cover_container(self):
        tail = self.root / "tail.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(self.video), "-f", "lavfi", "-i", "anullsrc=d=3",
            "-c:v", "copy", "-c:a", "aac", str(tail),
        ], check=True, timeout=10)
        report = self.review(video=tail)
        self.assertIn("decoded video does not cover the encoded MP4 duration within tolerance", report["errors"])
        self.assertEqual(report["timeline"]["encoded_duration_s"], 3)
        self.assertEqual(report["timeline"]["decoded_video_end_s"], 2)

    def test_missing_invalid_or_late_anchors(self):
        self.plan["anchors"] = [
            {"name": "category", "pattern": "platform", "deadline_s": 0.7},
            {"name": "benefit", "pattern": "save time", "before_footage": True},
            {"name": "missing", "pattern": "upgrade", "deadline_s": 1},
        ]
        self.assertIn("anchors require --srt", self.review()["errors"])
        report = self.review("--srt", str(self.srt))
        self.assertFalse(report["pass"])
        self.assertEqual(report["errors"], ["anchor category finishes after its deadline",
                                            "anchor benefit does not finish before the first footage",
                                            "anchor missing has no matching timed cue"])
        self.srt.write_text("1\n00:00:00,250 --> 00:00:03,000\nplatform\n", encoding="utf-8")
        self.assertIn("ends after", " ".join(self.review("--srt", str(self.srt))["errors"]))

    def test_invalid_manifest_values_fail_as_json(self):
        clean_plan = self.plan
        cases = [
            ("limits", "max_footage_fraction", 1.1, "between"),
            ("limits", "min_stop_s", float("nan"), "finite number"),
            ("limits", "duration_tolerance_s", True, "finite number"),
            ("segment", "footage", "false", "true or false"),
            ("segment", "hold_s", 1.1, "between"),
            ("segment", "not_in_schema", 5, "unknown"),
        ]
        for section, key, value, diagnostic in cases:
            with self.subTest(key=key):
                self.plan = copy.deepcopy(clean_plan)
                target = self.plan[section] if section == "limits" else self.plan["segments"][0]
                target[key] = value
                self.assertIn(diagnostic, " ".join(self.review()["errors"]))
        self.assertIn("duplicate field", " ".join(self.review(raw_plan='{"profile":1,"profile":2}')["errors"]))
        self.plan = clean_plan
        self.plan["anchors"] = [{"name": "brand", "pattern": "[", "deadline_s": 1}]
        self.assertIn("pattern is invalid", " ".join(self.review()["errors"]))

    def test_score_peak_is_measured_and_missing_short_late_or_weak_evidence_fails(self):
        score = self.root / "score.wav"
        self.plan["accents"] = [{"name": "Reveal", "at_s": 1, "tolerance_s": 0.02, "min_rise_db": 10}]
        self.assertIn("accents require --score", self.review()["errors"])
        self.write_score(score, 2, 1)
        report = self.review("--score", str(score))
        self.assertTrue(report["pass"], report)
        self.assertEqual(report["accents"][0]["detected_s"], 1)
        self.assertEqual(report["accents"][0]["offset_s"], 0)
        self.assertGreater(report["accents"][0]["rise_db"], 10)
        self.assertIn("score", report["sha256"])
        self.plan["accents"][0]["min_rise_db"] = 90
        self.assertFalse(self.review("--score", str(score))["accents"][0]["pass"])
        self.plan["accents"][0]["min_rise_db"] = 10
        self.write_score(score, 2, 1.05)
        self.assertIn("no qualifying score transient", " ".join(self.review("--score", str(score))["errors"]))
        self.write_score(score, 1)
        self.assertIn("extends beyond measurable score audio", " ".join(self.review("--score", str(score))["errors"]))

    @staticmethod
    def write_score(path, duration, impact=None):
        rate = 16000
        samples = array("h", [0]) * (rate * duration)
        if impact is not None:
            start = round(impact * rate)
            samples[start:start + 160] = array("h", [16000, -16000]) * 80
        if sys.byteorder != "little":
            samples.byteswap()
        with wave.open(str(path), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            output.writeframes(samples.tobytes())


if __name__ == "__main__":
    unittest.main()
