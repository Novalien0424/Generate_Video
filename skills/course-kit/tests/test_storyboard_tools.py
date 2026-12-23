"""Tests for the storyboard-to-builders tools: the on-screen strings check (storyboard_strings.py), the tail fades
from a voice report (fix_tails.py, with a fake ffmpeg so no audio tool is needed) and scaffold.sh (the bed map
it drafts, with group folders made beforehand, so the engine is never reached). Synthetic courses from the kit's
templates; offline.

    python -m unittest discover -s skills/course-kit/tests -p test_storyboard_tools.py
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "scripts"))
sys.path.insert(0, str(HERE))
import synth  # noqa: E402
import storyboard_strings  # noqa: E402
import fix_tails  # noqa: E402

PY = sys.executable
BAR = "\uff5c"   # the plate line break of the formats


def run(*args, cwd=None, env=None):
    e = dict(os.environ)
    e.pop("COURSE_ROOT", None)
    e.update(env or {})
    return subprocess.run(list(args), cwd=cwd, env=e, capture_output=True, text=True)


SCRIPT = """# Sample

## S01 | One
NARRATION:
Spoken words.
VISUAL:
A card `Pressure lines` and a slip `Close lines, strong wind`.

## S02 | Two
NARRATION:
More words.
VISUAL:
A board `Wind speed`.
"""

STORYBOARD = """---
fps: 30
source_tag: `Front matter only`
---

# Sample - storyboard

How to read this: `Title paragraph only`.

## Recurring elements

- **Card**: `Pressure lines`

## Scene S01 - One

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | q | card | `Pressure lines` lands, S.termCard | in | - |
| 2 | q | slip | `Close lines{BAR}strong wind` prints, `R.drop`, `work/bed-map.json`, `pickAt` | prints | - |
| 3 | q | tag | `Wind warning`, then `Wind warning` again | in | - |

## Scene S03T - Insert

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | q | board | `Wind speed` and `Gust \\| 3` | in | - |
""".replace("{BAR}", BAR)


class StoryboardStringsTest(unittest.TestCase):
    def test_missing_strings(self):
        left = storyboard_strings.missing(STORYBOARD, SCRIPT, kit="")
        self.assertEqual(left, [("S01", "Wind warning"), ("S03T", "Gust | 3")])

    def test_kit_documents_give_strings(self):
        left = storyboard_strings.missing(STORYBOARD, SCRIPT, kit="the library draws `Wind warning` itself")
        self.assertEqual(left, [("S03T", "Gust | 3")])

    def test_code_like(self):
        for s in ("R.drop", "work/bed-map.json", "pickAt", "S.termCard(...)", "{until}", "pad_after"):
            self.assertTrue(storyboard_strings.code_like(s), s)
        for s in ("Wind warning", "3.5", "Close lines, strong wind", "PEAK", "v2"):
            self.assertFalse(storyboard_strings.code_like(s), s)

    def test_cli_on_the_template_and_a_new_string(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = synth.make_course(Path(tmp) / "c")
            r = run(PY, str(KIT / "scripts/storyboard_strings.py"), "--course", str(root), "u01")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("0 on-screen string(s)", r.stderr)
            sb = root / "u01/STORYBOARD.md"
            sb.write_text(sb.read_text(encoding="utf-8") + "| 5 | (pad) | tag | `Extra label` | in | - |\n",
                          encoding="utf-8")
            r = run(PY, str(KIT / "scripts/storyboard_strings.py"), "--course", str(root), "u01")
            self.assertEqual(r.returncode, 1)
            self.assertEqual(r.stdout.strip(), "S02\tExtra label")
            r = run(PY, str(KIT / "scripts/storyboard_strings.py"), "-h")
            self.assertIn("Usage:", r.stderr)


FAKE_FFMPEG = """#!{py}
import sys
a = sys.argv
src, out = a[a.index("-i") + 1], a[-1]
open(out, "wb").write(b"FADED:" + open(src, "rb").read())
"""


class FixTailsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = synth.make_course(Path(self.tmp.name) / "c").resolve()
        self.v = self.root / "u01/work/voice"
        self.takes = self.v / "takes"
        self.takes.mkdir(parents=True)
        self.past = time.time() - 1000
        for s in ("S01", "S02"):
            (self.takes / f"u01-{s}.mp3").write_bytes(b"take " + s.encode())
            (self.takes / f"u01-{s}.json").write_text("{}", encoding="utf-8")
            for f in (f"u01-{s}.mp3", f"u01-{s}.json"):
                os.utime(self.takes / f, (self.past, self.past))
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        (self.bin / "ffmpeg").write_text(FAKE_FFMPEG.replace("{py}", PY), encoding="utf-8")
        (self.bin / "ffmpeg").chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def fix(self, scene, af="afade=t=out:st=4.20:d=0.10", path=None):
        p = path or self.takes / f"u01-{scene}.mp3"
        return (f"TAIL   STRAY SOUND after 4.10 s (dBFS): [(4.4, -38.0)]\n"
                f"       fix: ffmpeg -i '{p}' -af \"{af}\" -c:a libmp3lame -b:a 96k '{p.with_suffix('.faded.mp3')}'\n")

    def report(self, name, text, age=500):
        p = self.v / name
        p.write_text("== take\n" + text, encoding="utf-8")
        t = time.time() - age
        os.utime(p, (t, t))
        return p

    def tails(self, *args):
        env = {"PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}
        return run(PY, str(KIT / "scripts/fix_tails.py"), "--course", str(self.root), "u01", *args, env=env)

    def test_parse_fix(self):
        line = self.fix("S01").splitlines()[1]
        self.assertEqual(fix_tails.parse_fix(line),
                         (str(self.takes / "u01-S01.mp3"), "afade=t=out:st=4.20:d=0.10", "96k"))
        self.assertIsNone(fix_tails.parse_fix("TAIL   STRAY SOUND after 4.10 s"))
        self.assertIsNone(fix_tails.parse_fix("fix: ffmpeg -af 'afade=t=out:st=1:d=1'"))   # no input

    def test_dry_run_changes_nothing(self):
        self.report("qa-report.txt", self.fix("S01") + self.fix("S01"))
        r = self.tails("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("would fade u01-S01.mp3"), 1)       # a repeated line counts once
        self.assertIn("1 take(s) would be faded", r.stdout)
        self.assertEqual((self.takes / "u01-S01.mp3").read_bytes(), b"take S01")
        self.assertFalse((self.takes / "u01-S01.pre-fade.mp3").exists())

    def test_rev_reads_only_the_revision_report(self):
        self.report("qa-report.txt", self.fix("S01"))
        self.report("qa-rev-x-report.txt", self.fix("S02"))
        r = self.tails("--dry-run")
        self.assertIn("would fade u01-S01.mp3", r.stdout)
        self.assertIn("would fade u01-S02.mp3", r.stdout)
        r = self.tails("--rev", "rev-x", "--dry-run")
        self.assertNotIn("u01-S01", r.stdout)
        self.assertIn("would fade u01-S02.mp3", r.stdout)
        r = self.tails("--rev", "rev-y", "--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("report not found", r.stdout)

    def test_skips(self):
        outside = Path(self.tmp.name) / "other.mp3"
        outside.write_bytes(b"x")
        self.report("qa-report.txt", self.fix("S01", af="volume=2") + self.fix("S02", path=outside))
        r = self.tails("--dry-run")
        self.assertIn("not a single tail fade", r.stdout)
        self.assertIn("not a take of u01", r.stdout)
        self.assertIn("0 take(s) would be faded, 2 skipped", r.stdout)
        os.utime(self.takes / "u01-S01.mp3")                                 # re-recorded after the report
        self.report("qa-report.txt", self.fix("S01"))
        r = self.tails("--dry-run")
        self.assertIn("re-recorded after qa-report.txt", r.stdout)
        (self.takes / "u01-S01.mp3").unlink()
        r = self.tails("--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("u01-S01.mp3: missing", r.stdout)

    def test_apply_twice(self):
        self.report("qa-report.txt", self.fix("S01"))
        r = self.tails()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("faded u01-S01.mp3", r.stdout)
        self.assertEqual((self.takes / "u01-S01.mp3").read_bytes(), b"FADED:take S01")
        self.assertEqual((self.takes / "u01-S01.pre-fade.mp3").read_bytes(), b"take S01")
        self.assertFalse((self.takes / "u01-S01.faded.mp3").exists())
        r = self.tails()                                                     # a second run changes nothing
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("already faded after this report", r.stdout)
        self.assertEqual((self.takes / "u01-S01.mp3").read_bytes(), b"FADED:take S01")
        # A later report on the faded take fades again from the kept recording, not from the faded take.
        self.report("qa-report.txt", self.fix("S01", af="afade=t=out:st=4.10:d=0.20"), age=-5)
        r = self.tails()
        self.assertIn("faded u01-S01.mp3 (afade=t=out:st=4.10:d=0.20)", r.stdout)
        self.assertEqual((self.takes / "u01-S01.mp3").read_bytes(), b"FADED:take S01")
        self.assertEqual((self.takes / "u01-S01.pre-fade.mp3").read_bytes(), b"take S01")

    def test_failed_fade_leaves_the_take(self):
        (self.bin / "ffmpeg").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        self.report("qa-report.txt", self.fix("S01"))
        r = self.tails()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FADE FAILED u01-S01.mp3", r.stdout)
        self.assertEqual((self.takes / "u01-S01.mp3").read_bytes(), b"take S01")
        self.assertFalse((self.takes / "u01-S01.pre-fade.mp3").exists())


class ScaffoldTest(unittest.TestCase):
    def test_usage_and_groups(self):
        r = run("bash", str(KIT / "scripts/scaffold.sh"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("scaffold.sh <unit>", r.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            root = synth.make_course(Path(tmp) / "c")
            synth.takes_for(root, "u01")
            bed = root / "u01/work/bed-map.json"
            bed.write_text("{not json", encoding="utf-8")     # neither template nor map: never overwritten
            r = run("bash", str(KIT / "scripts/scaffold.sh"), "u01", "--course", str(root), env={"PY": PY})
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("STOP: no music map", r.stdout)
            self.assertEqual(bed.read_text(encoding="utf-8"), "{not json")
            self.assertFalse((root / "u01/hf").exists())
            (root / "u01/hf/A").mkdir(parents=True)          # exists: hfgroup.py new (the engine) is not run
            for before in ("missing", "template"):
                bed.unlink()
                if before == "template":
                    bed.write_text((KIT / "templates/unit/bed-map.json").read_text(encoding="utf-8"), encoding="utf-8")
                r = run("bash", str(KIT / "scripts/scaffold.sh"), "u01", "--course", str(root), env={"PY": PY})
                self.assertEqual(r.returncode, 0, before + r.stdout + r.stderr)
                self.assertIn("wrote u01/work/bed-map.json", r.stdout)
            own = bed.read_text(encoding="utf-8").replace('"note": "', '"note": "read. ')
            bed.write_text(own, encoding="utf-8")
            r = run("bash", str(KIT / "scripts/scaffold.sh"), "u01", "--course", str(root), env={"PY": PY})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("wrote u01/work/bed-map.json", r.stdout)   # a map of its own is left alone
            self.assertEqual(bed.read_text(encoding="utf-8"), own)
            last = r.stdout.strip().splitlines()[-1].split()
            self.assertEqual(last[:3], ["u01", "A", "S01,S02"])
            self.assertTrue(last[3].isdigit() and int(last[3]) > 0, last)
            (root / "u01/STORYBOARD.md").unlink()
            r = run("bash", str(KIT / "scripts/scaffold.sh"), "u01", "--course", str(root), env={"PY": PY})
            self.assertEqual(r.returncode, 1)
            self.assertIn("STOP", r.stdout)


if __name__ == "__main__":
    unittest.main()
