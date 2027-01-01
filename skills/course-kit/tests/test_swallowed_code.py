"""Tests for the swallowed-code scan of hfgroup.py check: which lines it reports, which files it reads, and the exit
status. The engine is replaced by a canned report.

    python -m unittest discover -s skills/course-kit/tests -p test_swallowed_code.py
"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from subprocess import CompletedProcess
from unittest import mock

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
import hfgroup as H  # noqa: E402

BAD = "S.show(a, 40); // 45 frames open  S.cam.move(1.2, 90);"


class LineTest(unittest.TestCase):
    def test_a_call_behind_a_comment(self):
        for line in (BAD,
                     "  const a = 3; // the tape S.tape({ text: f(1), x: g(2) });",
                     "x(); // see http://example.com S.cam.move(a);",
                     "link('http://example.com'); // then S.pulse(b) ;"):
            self.assertTrue(H.swallows(line), line)

    def test_lines_that_lose_nothing(self):
        for line in ("S.show(a, 40); S.cam.move(1.2, 90);   // 45 frames open",
                     "// S.cam.move(1.2, 90);",
                     "    // S.cam.move(1.2, 90);",
                     "S.show(a); // moved by S.cam.move(b) later",
                     "S.link('http://example.com/a'); S.show(b);",
                     "S.link(\"https://example.com\"); S.show(b);",
                     "S.text('//'); S.show(b);",
                     "s.split(\"//\"); S.show(b);",
                     "/// S.show(b);",
                     "S.show(a); /// S.show(b);",
                     "half = n // 2"):
            self.assertFalse(H.swallows(line), line)


class CheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.proj = self.root / "u01/hf/A"
        for d in ("src", "assets", "compositions"):
            (self.proj / d).mkdir(parents=True)
        (self.proj / "build.py").write_text('JS = """\nS.show(a, 40);\n"""\n', encoding="utf-8")

    def check(self, code=0, out='{"ok": true}'):
        buf = io.StringIO()
        with mock.patch.object(H, "COURSE", self.root), redirect_stdout(buf), \
                mock.patch.object(H, "hf", return_value=CompletedProcess([], code, out, "")):
            try:
                rc = H.cmd_check("u01", "A")
            except SystemExit as e:
                rc = e.code
        return rc, buf.getvalue()

    def test_hand_written_sources_only(self):
        for name in ("build.py", "s07.py", "tags.js", "src/scene.js", "assets/tags.js", "compositions/s01.js"):
            (self.proj / name).write_text(f"\n  {BAD}\n", encoding="utf-8")
        self.assertEqual([(f.relative_to(self.proj).as_posix(), n, s) for f, n, s in H.swallowed_code(self.proj)],
                         [(f, 2, BAD) for f in ("build.py", "s07.py", "tags.js", "src/scene.js")])   # s07.py: a scene file split off build.py

    def test_clean_sources_keep_the_engine_status(self):
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.check(code=3)[0], 3)
        self.assertNotIn("swallowed", self.check()[1])

    def test_a_hit_fails_a_check_the_engine_passes(self):
        (self.proj / "build.py").write_text(f'JS = """\n{BAD}\n"""\n', encoding="utf-8")
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertIn(f"u01/hf/A/build.py:2: {BAD}\n", out)
        self.assertIn("ok: True", out)
        self.assertIn("exit 0; report", out)
        self.assertRegex(out, r"(?m)^\[error\] swallowed code: 1 line")
        self.assertEqual(self.check(code=3)[0], 3)

    def test_a_hit_shows_when_the_engine_report_is_unreadable(self):
        (self.proj / "build.py").write_text(BAD, encoding="utf-8")
        rc, out = self.check(code=2, out="no report")
        self.assertEqual(rc, 2)
        self.assertIn("build.py:1:", out)
        self.assertIn("no report", out)


if __name__ == "__main__":
    unittest.main()
