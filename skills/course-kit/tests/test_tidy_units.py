"""Tests for tidy_units.py on fake units in a temp folder: what it lists, removes and keeps, and when it refuses.
Offline, standard library only.

    python -m unittest discover -s skills/course-kit/tests -p test_tidy_units.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "scripts/tidy_units.py"
GOES = ["work/bed.wav", "work/sfx.wav", "renders/{u}-final.mix.wav", "renders/raw.mp4", "renders/raw.tl.mp4",
        "renders/groups/A.mp4", "renders/groups/B.mp4", "renders/groups/parts/A-1.mp4", "renders/groups/parts/parts.json"]
STAYS = ["SCRIPT.md", "STORYBOARD.md", "work/narration.wav", "work/bed-map.json", "work/cues.json", "work/chapters.json",
         "work/captions.srt", "work/captions.en.srt", "work/sfx-events-A.json", "work/voice/takes/{u}-S01.mp3",
         "renders/{u}-final.mp4", "renders/qa/contact_sheet.jpg", "hf/A/build.py", "hf/B/build.py", "hf/A/index.html",
         "hf/A/review/review-cues.jpg", "hf/A/stills/A-f0000.png", "hf/A/.hyperframes/history-id"]


class TidyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve() / "c"
        self.root.mkdir()
        (self.root / "course.json").write_text("{}")
        for u in ("u01", "u02"):
            self.unit(u)

    def tearDown(self):
        self.tmp.cleanup()

    def unit(self, u):
        for rel in GOES + STAYS:
            p = self.root / u / rel.format(u=u)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"x" * 1000)
        (self.root / u / "work/timeline.json").write_text(json.dumps({"groups": [{"id": "A"}, {"id": "B"}]}))

    def files(self, u):
        return {str(p.relative_to(self.root / u)) for p in (self.root / u).rglob("*") if p.is_file()}

    def tidy(self, *args, course=None):
        return subprocess.run([sys.executable, str(TOOL), str(course or self.root), *args], capture_output=True, text=True)

    def refused(self, *args, why):
        before = {u: self.files(u) for u in ("u01", "u02")}
        r = self.tidy(*args, "--apply")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("REFUSED, nothing removed", r.stderr)
        self.assertIn(why, r.stderr)
        self.assertEqual({u: self.files(u) for u in ("u01", "u02")}, before)

    def test_dry_run_lists_and_apply_removes_only_the_intermediates(self):
        before = self.files("u01")
        r = self.tidy("u01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.files("u01"), before)
        self.assertIn("u01/renders/groups/parts/ (2 files)", r.stdout)
        self.assertIn(f"before {len(before)} files", r.stdout)
        self.assertIn(f"after {len(before) - len(GOES)} files", r.stdout)
        self.assertIn("dry run, --apply would free 9 KB", r.stdout)
        a = self.tidy("u01", "--apply")
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(self.files("u01"), {s.format(u="u01") for s in STAYS} | {"work/timeline.json"})
        self.assertFalse((self.root / "u01/renders/groups").exists())
        self.assertIn("freed 9 KB", a.stdout)
        self.assertEqual(r.stdout.splitlines()[:-1], a.stdout.splitlines()[:-1])       # the list was the truth
        self.assertIn("renders/raw.mp4", self.files("u02"))                             # not named, not touched
        self.assertIn("freed 0 bytes", self.tidy("u01", "--apply").stdout)

    def test_files_no_finish_run_makes_again_stay(self):
        extra = ["renders/groups/OLD.mp4", "renders/u01-final.before.mix.wav"]
        for rel in extra:
            (self.root / "u01" / rel).write_bytes(b"x")
        self.assertEqual(self.tidy("u01", "--apply").returncode, 0)
        self.assertLessEqual(set(extra), self.files("u01"))

    def test_all_finished_leaves_a_unit_without_a_final_alone(self):
        (self.root / "u02/renders/u02-final.mp4").unlink()
        before = self.files("u02")
        r = self.tidy("--all-finished", "--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("u02", r.stdout)
        self.assertNotIn("renders/raw.mp4", self.files("u01"))
        self.assertIn("u02: skipped, no renders/u02-final.mp4", self.tidy("u02", "--apply").stdout)
        self.assertEqual(self.files("u02"), before)

    def test_a_unit_that_cannot_be_rebuilt_is_skipped(self):
        (self.root / "u01/hf/B/build.py").unlink()
        before = self.files("u01")
        r = self.tidy("u01", "--apply")
        self.assertIn("u01: skipped, a finish run could not rebuild it: no hf/B/build.py", r.stdout)
        self.assertEqual(self.files("u01"), before)

    def test_an_open_claim_refuses_until_its_own_line_is_written(self):
        claim = self.root / "work/finish-claims/u02"
        claim.mkdir(parents=True)
        self.refused("u01", why="u02 is claimed")
        at = time.time() - 7200
        os.utime(claim, (at, at))
        status = self.root / "work/finish-status.txt"
        line = "u02 final exit=0 {}-23:59 pass=2 warn=0 fail=0\n"
        status.write_text(line.format(time.strftime("%H:%M", time.localtime(at - 3600))))   # the run before
        self.refused("u01", why="u02 is claimed")
        with status.open("a") as f:
            f.write(line.format(time.strftime("%H:%M", time.localtime(at))))
        r = self.tidy("u01", "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_running_delivery_of_this_course_refuses(self):
        stub = Path(self.tmp.name) / "deliver.py"
        stub.write_text("import time\nprint('up', flush=True)\ntime.sleep(60)\n")
        for course, busy in ((self.root, True), (str(self.root) + "-other", False)):
            p = subprocess.Popen([sys.executable, str(stub), "--course", str(course), "u02", "all"], stdout=subprocess.PIPE)
            try:
                p.stdout.readline()
                if busy:
                    self.refused("u01", why=f"process {p.pid} is running")
                else:
                    self.assertEqual(self.tidy("u01").returncode, 0)
            finally:
                p.kill()
                p.communicate()

    def test_a_shell_line_that_ran_the_finish_first_does_not_refuse_itself(self):
        line = f"true finish.sh u01 --course '{self.root}' && '{sys.executable}' '{TOOL}' '{self.root}' u01; true"
        r = subprocess.run(["bash", "-c", line], capture_output=True, text=True)
        self.assertIn("dry run", r.stdout, r.stderr)

    def test_symlinks_and_paths_out_of_the_course_refuse(self):
        away = Path(self.tmp.name) / "away"
        away.mkdir()
        (away / "keep.mp4").write_bytes(b"x")
        self.refused("u01", "../away", why="is not a unit name")
        (self.root / "u03").symlink_to(self.root / "u02")
        self.refused("u01", "u03", why="u03 is a symlink")
        raw = self.root / "u02/renders/raw.mp4"
        raw.unlink()
        raw.symlink_to(away / "keep.mp4")
        self.refused("u01", "u02", why="raw.mp4 is a symlink")                          # u01 is safe and still waits
        raw.unlink()
        parts = self.root / "u02/renders/groups/parts"
        for f in parts.iterdir():
            f.unlink()
        parts.rmdir()
        parts.symlink_to(away)
        self.refused("u02", why="parts is a symlink")
        self.assertTrue((away / "keep.mp4").exists())

    def test_usage(self):
        self.assertEqual(self.tidy().returncode, 2)
        self.assertEqual(self.tidy("u01", "--all-finished").returncode, 2)
        self.assertNotEqual(self.tidy("u01", course=self.root / "u01").returncode, 0)     # not a course folder


if __name__ == "__main__":
    unittest.main()
