"""Tests for shared_copies.py: a copy that differs from its owner's file, a stale check, a clean unit.
Plain files only; no engine, no course.

    python -m unittest discover -s skills/course-kit/tests -p test_shared_copies.py
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
import shared_copies as S  # noqa: E402


def group(hf, name, own=(), copies=(), ok=True):
    g = hf / name
    (g / "assets").mkdir(parents=True)
    (g / "review").mkdir()
    (g / "build.py").write_text("# build\n")
    for fname, text in own:
        (g / fname).write_text(text)
    for fname, text in copies:
        (g / "assets" / fname).write_text(text)
    check = g / "review/check.json"
    check.write_text(json.dumps({"ok": ok}))
    later = max(p.stat().st_mtime for p in g.iterdir() if p.is_file()) + 5
    os.utime(check, (later, later))
    return g


class SharedCopies(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.hf = Path(self.tmp.name) / "u01" / "hf"
        self.hf.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_unit(self):
        group(self.hf, "A", own=[("tags.js", "v2")])
        group(self.hf, "B", copies=[("tags.js", "v2"), ("narration.wav", "x")])
        lines, n = S.problems(self.hf)
        self.assertEqual((lines, n), ([], 1))

    def test_copy_older_than_owner(self):
        group(self.hf, "A", own=[("tags.js", "v2")])
        group(self.hf, "B", copies=[("tags.js", "v1")])
        lines, n = S.problems(self.hf)
        self.assertEqual(n, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("B/assets/tags.js differs from A/tags.js", lines[0])

    def test_stale_and_failed_checks(self):
        a = group(self.hf, "A", own=[("tags.js", "v2")])
        group(self.hf, "B", copies=[("tags.js", "v2")], ok=False)
        now = (a / "review/check.json").stat().st_mtime + 60
        os.utime(a / "tags.js", (now, now))
        lines, _ = S.problems(self.hf)
        self.assertEqual(len(lines), 2)
        self.assertTrue(any(l.startswith("A: check is older") for l in lines))
        self.assertTrue(any(l.startswith("B: check does not say ok") for l in lines))


if __name__ == "__main__":
    unittest.main()
