"""Tests for despace.py and its use in timeline.py: spellings written for the voice ("V L M") are joined in the
captions and the transcript, a spelling cut across two cues goes whole to the first (never across a scene), ordinary
capitals are left alone, --check, and the in-place rewrite of an existing unit (cue count, times and modification
times kept). Synthetic data only.

    python -m unittest discover -s skills/course-kit/tests -p test_despace.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "scripts"))
sys.path.insert(0, str(HERE))
import despace  # noqa: E402
import timeline as T  # noqa: E402
import test_timeline as TT  # noqa: E402

PY = sys.executable
OLD = 1_600_000_000     # a modification time well in the past


class JoinTest(unittest.TestCase):
    def test_join(self):
        self.assertEqual(despace.join("用 Edge V L M 判斷，再看 P P E。"), "用 Edge VLM 判斷，再看 PPE。")
        self.assertEqual(despace.join("A P I 和 U R L"), "API 和 URL")

    def test_written_forms(self):
        self.assertEqual(despace.join("先做 P O C，再接 P O E 供電"), "先做 PoC，再接 PoE 供電")

    def test_ordinary_capitals_are_untouched(self):
        for s in ("A 和 B 比一比", "一件 T 恤", "Edge VLM 判斷", "USB-C 接頭", "選 A，不選 B", "第 3 號 X 光"):
            self.assertEqual(despace.join(s), s)
            self.assertEqual(despace.mend([s]), [s])


class MendTest(unittest.TestCase):
    def test_a_spelling_cut_across_two_cues_goes_whole_to_the_first(self):
        self.assertEqual(despace.mend(["它交給 Edge V L", "M 就能判斷"], ["S01", "S01"]),
                         ["它交給 Edge VLM", "就能判斷"])
        self.assertEqual(despace.mend(["先看 P", "P E 有沒有戴好"], ["S01", "S01"]), ["先看 PPE", "有沒有戴好"])

    def test_a_scene_boundary_is_not_crossed(self):
        self.assertEqual(despace.mend(["它交給 Edge V L", "M 就能判斷"], ["S01", "S02"]),
                         ["它交給 Edge VL", "M 就能判斷"])

    def test_the_narration_decides_when_it_is_given(self):
        texts, scenes = ["再看 P O C", "A 和 B 不變"], ["S01", "S01"]
        self.assertEqual(despace.mend(texts, scenes, {"S01": "再看 P O C，A 和 B 不變。"}), ["再看 PoC", "A 和 B 不變"])
        self.assertEqual(despace.mend(["它交給 Edge V L", "M 就能判斷"], scenes, {"S01": "它交給 Edge V L M 就能判斷。"}),
                         ["它交給 Edge VLM", "就能判斷"])

    def test_a_whole_next_cue_is_not_emptied(self):
        self.assertEqual(despace.mend(["選 A", "B"], ["S01", "S01"]), ["選 A", "B"])


class TimelineTest(unittest.TestCase):
    """timeline.py writes joined captions and transcript, never breaks a line inside a spelling, and its own
    verification (caption width, overlap) passes."""
    TEXT = "我們把畫面交給邊緣端的 Edge V L M 判斷姿勢，再看有沒有戴好 P P E，結果送回雲端做第二次確認和完整紀錄。"

    def test_no_break_inside_a_spelling(self):
        i = self.TEXT.index("V L M")
        self.assertFalse({i + 1, i + 2, i + 3, i + 4} & set(T.break_positions(self.TEXT)))

    def test_build_writes_joined_viewer_text_and_verifies(self):
        scenes = [("S01", "A", self.TEXT, 0.5, 7.0), ("S02", "A", "子丑寅卯辰巳午未申酉。", 0.5, 3.0)]
        old_root, old_vocab = T.ROOT, T.VOCAB
        with tempfile.TemporaryDirectory() as tmp:
            T.ROOT, T.VOCAB = Path(tmp), []
            try:
                res, fails = TT.build_unit(T.ROOT, scenes, "A = S01–S02")
                self.assertEqual(fails, [])
                work = T.ROOT / "chX/work"
                caps = json.loads((work / "captions.json").read_text(encoding="utf-8"))
                self.assertGreater(len([c for c in caps if c["scene"] == "S01"]), 1)
                for p in (work / "captions.json", work / "captions.srt", T.ROOT / "chX/TRANSCRIPT.txt"):
                    text = p.read_text(encoding="utf-8")
                    self.assertFalse(despace.SPELLED.search(text), p.name)
                    self.assertIn("VLM", text, p.name)
                self.assertIn("Edge VLM 判斷姿勢", (T.ROOT / "chX/TRANSCRIPT.txt").read_text(encoding="utf-8"))
                tl = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
                self.assertIn("V L M", tl["scenes"][0]["clean_text"])       # the timing layer keeps the voice's text
            finally:
                T.ROOT, T.VOCAB = old_root, old_vocab


class CliTest(unittest.TestCase):
    """An existing unit made before the join: rewrite in place, then --check."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "course.json").write_text("{}\n", encoding="utf-8")
        self.udir = self.root / "u01"
        (self.udir / "work").mkdir(parents=True)
        self.caps = [
            {"scene": "S01", "start": 0.42, "end": 2.1, "text": "它交給 Edge V L"},
            {"scene": "S01", "start": 2.12, "end": 3.9, "text": "M 就能判斷"},
            {"scene": "S02", "start": 4.5, "end": 6.0, "text": "再看 P P E 和 P O C"},
            {"scene": "S02", "start": 6.02, "end": 7.5, "text": "A 和 B 不變"},
        ]
        (self.udir / "work/captions.json").write_text(json.dumps(self.caps, ensure_ascii=False, indent=1) + "\n",
                                                      encoding="utf-8")
        (self.udir / "work/captions.srt").write_text(T.srt(self.caps), encoding="utf-8")
        spoken = [{"id": "S01", "clean_text": "它交給 Edge V L M 就能判斷。"},
                  {"id": "S02", "clean_text": "再看 P P E 和 P O C，A 和 B 不變。"}]
        (self.udir / "work/timeline.json").write_text(json.dumps({"scenes": spoken}, ensure_ascii=False),
                                                      encoding="utf-8")
        (self.udir / "TRANSCRIPT.txt").write_text("測試\n\n開場\n它交給 Edge V L M 就能判斷。\n\n片長 0:07.5\n",
                                                  encoding="utf-8")
        for p in self.files():
            os.utime(p, (OLD, OLD))

    def tearDown(self):
        self.tmp.cleanup()

    def files(self):
        return despace.files(self.udir)

    def run_cli(self, *args):
        env = dict(os.environ)
        env.pop("COURSE_ROOT", None)
        return subprocess.run([PY, str(KIT / "scripts/despace.py"), "--course", str(self.root), *args],
                              capture_output=True, text=True, env=env)

    def test_check_then_rewrite_then_check(self):
        r = self.run_cli("--check", "u01")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("captions.srt has", r.stdout)
        r = self.run_cli("u01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("u01: 3 cue(s) rewritten", r.stdout)
        r = self.run_cli("--check", "u01")
        self.assertEqual((r.returncode, r.stdout), (0, ""), r.stderr)

    def test_rewrite_keeps_cues_times_and_mtimes(self):
        self.assertEqual(self.run_cli("u01").returncode, 0)
        caps = json.loads((self.udir / "work/captions.json").read_text(encoding="utf-8"))
        self.assertEqual([(c["scene"], c["start"], c["end"]) for c in caps],
                         [(c["scene"], c["start"], c["end"]) for c in self.caps])
        self.assertEqual([c["text"] for c in caps], ["它交給 Edge VLM", "就能判斷", "再看 PPE 和 PoC", "A 和 B 不變"])
        new_srt = (self.udir / "work/captions.srt").read_text(encoding="utf-8")
        self.assertEqual(new_srt, T.srt(caps))        # same blocks, same times, new text
        self.assertIn("它交給 Edge VLM 就能判斷。", (self.udir / "TRANSCRIPT.txt").read_text(encoding="utf-8"))
        for p in self.files():
            self.assertEqual(int(p.stat().st_mtime), OLD, p.name)

    def test_a_clean_unit_is_left_as_it_is(self):
        self.assertEqual(self.run_cli("u01").returncode, 0)
        before = [p.read_bytes() for p in self.files()]
        r = self.run_cli("u01")
        self.assertIn("u01: 0 cue(s) rewritten", r.stdout)
        self.assertEqual([p.read_bytes() for p in self.files()], before)

    def test_mismatched_srt_stops(self):
        (self.udir / "work/captions.srt").write_text(T.srt(self.caps[:3]), encoding="utf-8")
        r = self.run_cli("u01")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("run timeline.py", r.stderr)

    def test_usage_and_unknown_unit(self):
        self.assertEqual(self.run_cli().returncode, 2)
        r = self.run_cli("u99")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no such unit", r.stderr)


if __name__ == "__main__":
    unittest.main()
