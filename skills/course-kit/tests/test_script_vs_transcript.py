"""Tests for script_vs_transcript.py: scripts against transcripts, and the bundle in course order. Synthetic course in
a temporary folder, with unit names of no particular pattern; no course.json, no network.

    python -m unittest discover -s skills/course-kit/tests -p test_script_vs_transcript.py
"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
import script_vs_transcript as V  # noqa: E402

SCRIPT = """# 看懂天氣圖

## S01 | 先猜
EMOTION: warm
NARRATION:
打開一張天氣圖，最先看到的是一圈一圈的線。
VISUAL:
A card `猜猜看`.

## S01T | 補充
EMOTION: warm
NARRATION:
交給 V L M 看，也交給 P O C 的
同事看。
VISUAL:
A slip.

## S02 | 等壓線
EMOTION: warm
NARRATION:
同一條線上，每一個地方的氣壓都一樣，所以叫等壓線。
VISUAL:
A term card.
"""
TRANSCRIPT = """看懂天氣圖

先猜
打開一張天氣圖，最先看到的是一圈一圈的線。

補充
交給 VLM 看，也交給 PoC 的同事看。

等壓線
同一條線上，每一個地方的氣壓都一樣，所以叫等壓線。

片長 1:02.5
"""


class ScriptVsTranscriptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "c"
        self.out = self.root / "work/audit/bundle.txt"
        for u in ("intro", "week-2", "天氣"):
            (self.root / u).mkdir(parents=True)
            self.put(u)

    def put(self, unit, transcript=TRANSCRIPT, script=SCRIPT):
        (self.root / unit / "SCRIPT.md").write_text(script, encoding="utf-8")
        (self.root / unit / "TRANSCRIPT.txt").write_text(transcript, encoding="utf-8")

    def run_it(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = V.main([str(self.root), "--out", str(self.out), *map(str, args)])
        return rc, out.getvalue() + err.getvalue()

    def test_same_and_bundle_in_the_order_given(self):
        order = self.root / "order.json"
        order.write_text(json.dumps(["天氣", "intro", "week-2"]), encoding="utf-8")
        rc, said = self.run_it("--order", order)
        self.assertEqual(rc, 0, said)
        self.assertEqual(said.splitlines()[:3], ["天氣: SAME", "intro: SAME", "week-2: SAME"])
        text = self.out.read_text(encoding="utf-8")
        self.assertEqual([ln for ln in text.splitlines() if ln.startswith("=")],
                         ["===== 天氣 =====", "===== intro =====", "===== week-2 ====="])
        self.assertEqual(text.count(TRANSCRIPT.strip()), 3)
        order.write_text("# the season\nweek-2\n\nintro\n", encoding="utf-8")       # one name a line
        self.assertEqual(self.run_it("--order", order)[1].splitlines()[:2], ["week-2: SAME", "intro: SAME"])

    def test_titles_length_and_line_breaks_do_not_count(self):
        self.put("intro", TRANSCRIPT.replace("看懂天氣圖\n", "舊片名\n").replace("\n先猜\n", "\n舊的標題\n")
                 .replace("1:02.5", "9:59.0").replace("氣壓都一樣，", "氣壓都一樣，\n"))
        self.assertEqual(self.run_it("intro")[0], 0)
        self.put("intro", TRANSCRIPT.replace("\n片長 1:02.5\n", ""))
        self.assertEqual(self.run_it("intro")[0], 0)

    def test_a_changed_word_is_shown_with_its_scene(self):
        self.put("week-2", TRANSCRIPT.replace("的氣壓都一樣", "的溫度都一樣"))
        rc, said = self.run_it("intro", "week-2")
        self.assertEqual(rc, 1)
        first, second = said.splitlines()[:2]
        self.assertEqual(first, "intro: SAME")
        self.assertTrue(second.startswith("week-2: DIFFERS (1) S02 script「"), second)
        self.assertIn("每一個地方的[氣壓]都一樣", second)
        self.assertIn("每一個地方的[溫度]都一樣", second)
        self.assertIn("===== week-2 (its SCRIPT.md differs) =====", self.out.read_text(encoding="utf-8"))

    def test_a_scene_the_film_does_not_have(self):
        self.put("intro", TRANSCRIPT.replace("補充\n交給 VLM 看，也交給 PoC 的同事看。\n\n", ""))
        rc, said = self.run_it("intro")
        self.assertEqual(rc, 1)
        self.assertIn("DIFFERS (1) S01T script「", said)
        self.put("intro", TRANSCRIPT[:TRANSCRIPT.index("補充")])
        self.assertIn("DIFFERS (1) S01T to S02 script「", self.run_it("intro")[1])

    def test_a_missing_transcript_is_reported_and_the_rest_still_checked(self):
        (self.root / "intro/TRANSCRIPT.txt").unlink()
        rc, said = self.run_it("intro", "week-2")
        self.assertEqual(rc, 1)
        self.assertEqual(said.splitlines()[:2], ["intro: MISSING no TRANSCRIPT.txt", "week-2: SAME"])
        self.assertIn("===== intro 看懂天氣圖 (no TRANSCRIPT.txt) =====", self.out.read_text(encoding="utf-8"))

    def test_cannot_run_writes_nothing(self):
        (self.root / "order.json").write_text("[]", encoding="utf-8")
        for words, args in (("SCRIPT.md", ["intro", "nowhere"]), ("named twice: ['intro']", ["intro", "intro"]),
                            ("list of unit names", ["--order", self.root / "order.json"])):
            rc, said = self.run_it(*args)
            self.assertEqual(rc, 2, said)
            self.assertIn(words, said)
            self.assertFalse(self.out.exists())

    def test_the_brief_ships_with_the_kit(self):
        brief = (KIT / "templates/briefs/season-audit-readers.md").read_text(encoding="utf-8")
        for words in ("**MUST**", "**SHOULD**", "**NOTE**", "Already ruled", "`VERIFIED`"):
            self.assertIn(words, brief)


if __name__ == "__main__":
    unittest.main()
