"""Tests for narration_digest.py: the digest of a season's narration and the batch spec beside it. Synthetic course
in a temporary folder; nothing is sent.

    python -m unittest discover -s skills/course-kit/tests -p test_narration_digest.py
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
import narration_digest as N  # noqa: E402

SCRIPT = """# Film {u}

<!-- `## Sxx | title`, NARRATION and VISUAL: the format note is not a scene -->

## S01 | One
EMOTION: warm
NARRATION:
First words of {u}.
Second line.
VISUAL:
A card `on-screen {u}`.

## S01T | Insert
EMOTION: warm
NARRATION:
Inserted words.
VISUAL:
A slip.
"""


class DigestTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "c"
        self.out = self.root / "work/season"
        for u in ("u01", "u02", "u03"):
            (self.root / u / "work/rev-x/before").mkdir(parents=True)
            for f in ("SCRIPT.md", "work/rev-x/before/SCRIPT.md"):
                (self.root / u / f).write_text(SCRIPT.format(u=u), encoding="utf-8")
            for f in ("FACTS.md", "work/rev-x/CHANGES.md"):
                (self.root / u / f).write_text("rows", encoding="utf-8")
        (self.root / "COURSE.md").write_text("facts", encoding="utf-8")
        (self.root / "RULES.md").write_text("rules", encoding="utf-8")
        (self.root / "brief.md").write_text("The brief.", encoding="utf-8")
        self.config()

    def config(self, **fact_check):
        (self.root / "course.json").write_text(
            json.dumps({"fact_check": {"sheets": ["COURSE.md"], "model": "opus", **fact_check}}), encoding="utf-8")

    def run_it(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = N.main(["--course", str(self.root), "--out", str(self.out), *map(str, args)])
        return rc, out.getvalue() + err.getvalue()

    def test_digest_only(self):
        rc, said = self.run_it("u02", "u01")
        self.assertEqual(rc, 0, said)
        text = (self.out / N.DIGEST).read_text(encoding="utf-8")
        self.assertLess(text.index("# u02 | Film u02"), text.index("# u01 | Film u01"))     # the order given
        self.assertIn("## u01 S01 | One\nFirst words of u01. Second line.\n", text)
        self.assertIn("## u01 S01T | Insert\nInserted words.", text)
        self.assertNotIn("on-screen", text)
        self.assertEqual([p.name for p in self.out.iterdir()], [N.DIGEST])

    def test_spec_paths_resolve_from_its_folder(self):
        (self.root / "order.json").write_text('["u01", "u02", "u03"]', encoding="utf-8")
        (self.root / "notes.json").write_text('{"u03": "Is S01 still true?"}', encoding="utf-8")
        rc, said = self.run_it("--order", self.root / "order.json", "--brief", self.root / "brief.md", "--label", "recheck",
                               "--rev", "rev-x", "--only", "u01,u03", "--shared", self.root / "RULES.md",
                               "--notes", self.root / "notes.json")
        self.assertEqual(rc, 0, said)
        spec = json.loads((self.out / "recheck-spec.json").read_text(encoding="utf-8"))
        self.assertEqual((spec["model"], spec["label"], list(spec["tasks"])), ("opus", "recheck", ["u01", "u03"]))
        self.assertEqual([Path(f).name for f in spec["shared_files"]], ["COURSE.md", "RULES.md", N.DIGEST])
        files = spec["tasks"]["u01"]["files"]
        self.assertEqual([(self.out / f).resolve().relative_to(self.root).as_posix() for f in files],
                         ["u01/SCRIPT.md", "u01/FACTS.md", "u01/work/rev-x/before/SCRIPT.md", "u01/work/rev-x/CHANGES.md"])
        for f in spec["shared_files"] + files:
            self.assertFalse(Path(f).is_absolute())
            self.assertTrue((self.out / f).is_file(), f)
        self.assertIn("unit `u01`. Its 4 files", spec["tasks"]["u01"]["prompt"])
        self.assertNotIn("director's note", spec["tasks"]["u01"]["prompt"])
        self.assertIn("Is S01 still true?\n\nThe brief.", spec["tasks"]["u03"]["prompt"])
        self.assertIn("u02", (self.out / N.DIGEST).read_text(encoding="utf-8"))

    def refused(self, words, *args):
        rc, said = self.run_it(*args)
        self.assertEqual(rc, 1, said)
        self.assertIn(words, said)
        self.assertFalse(self.out.exists())

    def test_refusals_write_nothing(self):
        brief = ("--brief", self.root / "brief.md")
        self.refused("no SCRIPT.md in: ['u09']", "u01", "u09")
        self.refused("named twice: ['u01']", "u01", "u01")
        self.refused("not in the order: ['u02']", "u01", *brief, "--only", "u02")
        self.refused("CHANGES.md", "u01", *brief, "--rev", "rev-other")
        self.config(local_only=["u02/*"])
        self.refused("local-only by course.json (u02/*): u02/SCRIPT.md", "u01", "u02", *brief, "--only", "u01")
        script = self.root / "u01/SCRIPT.md"
        script.write_text(script.read_text(encoding="utf-8").replace("Inserted words.\n", ""), encoding="utf-8")
        self.refused("u01 S01T: no narration", "u01")

    def test_the_season_briefs_ship_with_the_kit(self):
        for name in ("season-revise", "season-audit", "season-recheck"):
            self.assertIn("=" * 5 if name != "season-audit" else "__OWNER_REQUEST__",
                          (KIT / f"templates/briefs/{name}.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
