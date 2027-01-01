"""Tests for the finish run: the chapter-name fit test (chapters.py fit and --check, measured against the pipeline's
chapter_timeline.py), finish.sh's stops, parallel group checks and exit status, with a stub interpreter in place of
the group builds, sound.py and deliver.py, and finish_queue.sh's lanes with a stub finish.sh, so no engine, render or
paid service is reached. Synthetic course from the kit's templates.

    python -m unittest discover -s skills/course-kit/tests -p test_finish.py
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "scripts"))
sys.path.insert(0, str(HERE))
import coursekit  # noqa: E402
import synth  # noqa: E402
import timeline  # noqa: E402
import chapters  # noqa: E402

PY = sys.executable
STYLE = chapters.style(coursekit.DEFAULTS)
TOOL, _ = chapters.bar_tool()
try:
    import PIL  # noqa: F401
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False
CAN_MEASURE = TOOL is not None and HAVE_PIL and Path(STYLE["font"]).is_file()
WHY = "needs chapter_timeline.py, Pillow and the course's default chapter font"


def run(*args, env=None):
    e = dict(os.environ)
    e.pop("COURSE_ROOT", None)
    e.pop("HFGROUP_SLOTS", None)
    e.update(env or {})
    return subprocess.run(list(args), env=e, capture_output=True, text=True)


def film(last_title, last_start=280.0):
    return [{"title": "Open", "start": 0.0}, {"title": "Sample", "start": 100.0}, {"title": last_title, "start": last_start}]


class FitTest(unittest.TestCase):
    @unittest.skipUnless(CAN_MEASURE, WHY)
    def test_a_name_that_fits_and_one_that_does_not(self):
        problems, note = chapters.fit(film("End"), STYLE, 300.0)
        self.assertEqual((problems, note), ([], None))
        problems, note = chapters.fit(film("A much longer closing name"), STYLE, 300.0)
        self.assertIsNone(note)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn('"A much longer closing name" needs', problems[0])
        self.assertIn(f"at {STYLE['min_font_size']} px", problems[0])
        self.assertIn("shorten the name", problems[0])
        need, has = map(int, re.search(r"needs (\d+) px at \d+ px, its share of the line has (\d+) px", problems[0]).groups())
        self.assertGreater(need, has)

    @unittest.skipUnless(CAN_MEASURE and HAVE_PIL, WHY)
    def test_the_bar_itself_agrees(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("needs numpy")
        st = {**TOOL.STYLE, **STYLE}
        frames = 300 * 30
        TOOL.Bar(film("End"), st, 1920, 1080, 30, frames)                      # fits: no exit
        with self.assertRaises(SystemExit) as e:
            TOOL.Bar(film("A much longer closing name"), st, 1920, 1080, 30, frames)
        self.assertIn("no room", str(e.exception))
        # the edge: the longest last name that fits by our measure also fits the bar, one more character does not
        name = "E"
        while not chapters.fit(film(name + "E"), STYLE, 300.0)[0]:
            name += "E"
        TOOL.Bar(film(name), st, 1920, 1080, 30, frames)
        with self.assertRaises(SystemExit):
            TOOL.Bar(film(name + "E"), st, 1920, 1080, 30, frames)

    def test_tool_missing_is_a_note_and_a_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            problems, note = chapters.fit(film("A much longer closing name"), STYLE, 300.0,
                                          tool=Path(tmp) / "chapter_timeline.py")
        self.assertEqual(problems, [])
        self.assertIn("not checked", note)

    @unittest.skipUnless(TOOL is not None and HAVE_PIL, "needs chapter_timeline.py and Pillow")
    def test_font_missing_is_a_note_and_a_pass(self):
        problems, note = chapters.fit(film("A much longer closing name"), {**STYLE, "font": "/no/such/font.otf"}, 300.0)
        self.assertEqual(problems, [])
        self.assertIn("font", note)


STUB = r"""#!/bin/bash
# stands in for the interpreter: records group builds, answers checks, fails deliver.py with $STUB_DELIVER_RC
case "$1" in
  */hfgroup.py)
    echo "$4 $6 slots=${HFGROUP_SLOTS-unset}" >> "$STUB_CALLS"
    [ "$4" = check ] || exit 0
    # with $STUB_TOGETHER, a check passes only once that many checks have started
    for _ in $(seq 100); do
      [ "$(grep -c '^check ' "$STUB_CALLS")" -ge "${STUB_TOGETHER:-1}" ] && break
      sleep 0.1
    done
    [ "$(grep -c '^check ' "$STUB_CALLS")" -ge "${STUB_TOGETHER:-1}" ] || { echo "ok: False (alone)"; exit 1; }
    [ "$6" = "${STUB_BAD:-}" ] && { echo "[error] stub"; echo "ok: False"; exit 1; }
    echo "ok: True"
    [ "$6" = "${STUB_SWALLOWED:-}" ] && { echo "[error] swallowed code: 1 line(s)"; exit 1; }
    exit 0 ;;
  */sound.py) exit 0 ;;
  */deliver.py) echo "deliver: stub"; exit "${STUB_DELIVER_RC:-0}" ;;
  *) exec "$REAL_PY" "$@" ;;
esac
"""


class FinishTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.root = synth.make_course(t / "c")
        synth.takes_for(self.root, "u01", step=0.25)
        old = (timeline.ROOT, timeline.VOCAB)
        timeline.ROOT, timeline.VOCAB = self.root, list(coursekit.load(self.root)["captions"]["vocab"])
        try:
            timeline.build("u01")
        finally:
            timeline.ROOT, timeline.VOCAB = old
        self.stub = t / "py"
        self.stub.write_text(STUB)
        self.stub.chmod(self.stub.stat().st_mode | stat.S_IXUSR)
        bin_ = t / "bin"                      # a caffeinate that only runs its command, for machines without one
        bin_.mkdir()
        (bin_ / "caffeinate").write_text('#!/bin/bash\n[ "$1" = -i ] && shift\nexec "$@"\n')
        (bin_ / "caffeinate").chmod(0o755)
        self.calls = t / "calls.txt"
        self.env = {"PY": str(self.stub), "REAL_PY": PY, "STUB_CALLS": str(self.calls),
                    "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}"}

    def tearDown(self):
        self.tmp.cleanup()

    def finish(self, **env):
        return run("bash", str(KIT / "scripts/finish.sh"), "u01", "--course", str(self.root), env={**self.env, **env})

    def test_exit_status_is_deliver_py_s(self):
        r = self.finish(STUB_DELIVER_RC="0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("deliver: stub", r.stdout)
        self.assertNotIn("STOP", r.stdout)
        r = self.finish(STUB_DELIVER_RC="3")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"STOP: deliver.py failed \(exit 3; see \S*/u01/work/finish.log\)\n$")
        self.assertIn("STOP: deliver.py failed (exit 3", (self.root / "u01/work/finish.log").read_text())

    def test_an_open_fact_check_is_named_at_the_end(self):
        self.assertNotIn("NOT FACT-CHECKED", self.finish().stdout)
        d = self.root / "work/checks"
        d.mkdir(parents=True, exist_ok=True)
        (d / "c.todo.md").write_text("# Fact check of u01: still to do\n")
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NOT FACT-CHECKED: u01", r.stdout.splitlines()[-1])
        self.assertEqual(self.finish(STUB_DELIVER_RC="3").returncode, 3)

    def three_groups(self):
        p = self.root / "u01/work/timeline.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["groups"] = [{**d["groups"][0], "id": g} for g in "ABC"]
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")

    def test_groups_build_in_turn_then_check_together(self):
        self.three_groups()
        r = self.finish(STUB_TOGETHER="3")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        calls = self.calls.read_text().splitlines()
        self.assertEqual(calls[:3], [f"build {g} slots=6" for g in "ABC"])
        self.assertEqual(sorted(calls[3:]), [f"check {g} slots=6" for g in "ABC"])
        lines = [x for x in r.stdout.splitlines() if re.match(r"[ABC]: ", x)]
        self.assertEqual(lines, [f"{g}: ok: True errors=0 warnings=0" for g in "ABC"])

    def test_one_failed_check_stops_before_the_render(self):
        self.three_groups()
        r = self.finish(STUB_BAD="B", HFGROUP_SLOTS="2")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("B: ok: False errors=1 warnings=0", r.stdout)
        self.assertIn("C: ok: True", r.stdout)
        self.assertIn("STOP: a group failed its build or check; nothing rendered", r.stdout)
        self.assertNotIn("deliver: stub", r.stdout)
        self.assertIn("check A slots=2", self.calls.read_text())      # a caller's own number stays

    def test_swallowed_code_stops_a_check_the_engine_passes(self):
        self.three_groups()
        r = self.finish(STUB_SWALLOWED="B")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("B: ok: True errors=1 warnings=0\n[error] swallowed code", r.stdout)
        self.assertNotIn("deliver: stub", r.stdout)

    def test_chapter_check_runs_first(self):
        r = self.finish()
        self.assertIn("chapters: ok", r.stdout)
        self.assertLess(r.stdout.index("chapters: ok"), r.stdout.index("groups:"))
        self.assertFalse((self.root / "u01/work/chapters.json").exists())     # --check writes nothing

    @unittest.skipUnless(CAN_MEASURE, WHY)
    def test_a_name_that_does_not_fit_stops_before_any_build(self):
        sb = self.root / "u01/STORYBOARD.md"
        sb.write_text(sb.read_text(encoding="utf-8").replace("等壓線 S02 b1", "這是一個長到放不進章節線的章節名稱，" * 6 + " S02 b1"),
                      encoding="utf-8")
        r = run(PY, str(KIT / "scripts/chapters.py"), "--course", str(self.root), "u01")   # refuses to write too
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("nothing written", r.stdout)
        self.assertFalse((self.root / "u01/work/chapters.json").exists())
        r = self.finish()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        last = r.stdout.strip().splitlines()[-1]
        self.assertTrue(last.startswith("STOP: chapter test failed, nothing built: u01: chapter \""), last)
        self.assertIn("shorten the name", last)
        self.assertFalse(self.calls.exists(), "a group was built after the chapter test failed")

    @unittest.skipUnless(CAN_MEASURE, WHY)
    def test_check_reads_an_existing_chapters_json(self):
        r = run(PY, str(KIT / "scripts/chapters.py"), "--course", str(self.root), "u01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = self.root / "u01/work/chapters.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["chapters"][-1]["title"] = "這是一個長到放不進章節線的章節名稱，" * 6
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = run(PY, str(KIT / "scripts/chapters.py"), "--course", str(self.root), "u01", "--check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("work/chapters.json is not what the storyboard gives now", r.stdout)
        self.assertIn("shorten the name", r.stdout.strip().splitlines()[-1])


STUB_FINISH = r"""#!/bin/bash
# stands in for finish.sh <unit> --course PATH: u02 fails without a new final file
echo "$1" >> "$STUB_CALLS"
[ "$1" = u01 ] && [ -n "${STUB_APPEND:-}" ] && echo "$STUB_APPEND" >> "$STUB_LIST"
sleep 0.3
mkdir -p "$3/$1/work" "$3/$1/renders"
printf '[verify] PASS a\n[verify] PASS b\n[verify] WARN c\n' > "$3/$1/work/finish.log"
[ "$1" = u02 ] && { echo '[verify] FAIL d' >> "$3/$1/work/finish.log"; exit 1; }
touch "$3/$1/renders/$1-final.mp4"
"""


class QueueTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        scripts = t / "kit/scripts"           # the queue calls the finish.sh beside it: here a stub
        scripts.mkdir(parents=True)
        for name in ("finish_queue.sh", "coursekit.py"):
            shutil.copy(KIT / "scripts" / name, scripts / name)
        (scripts / "finish.sh").write_text(STUB_FINISH)
        self.queue = scripts / "finish_queue.sh"
        self.root = t / "c"
        for u in ("u01", "u02", "u03", "u04"):
            (self.root / u / "renders").mkdir(parents=True)
        (self.root / "course.json").write_text("{}")
        old = self.root / "u02/renders/u02-final.mp4"          # an earlier film is not a new one
        old.touch()
        os.utime(old, (1, 1))
        self.list = t / "list.txt"
        self.list.write_text("# a note\nu01\n\nu02\nu03")     # no newline at the end
        self.calls = t / "calls.txt"
        self.status = self.root / "work/finish-status.txt"

    def tearDown(self):
        self.tmp.cleanup()

    def lane(self, **env):
        e = {**os.environ, "STUB_CALLS": str(self.calls), "STUB_LIST": str(self.list), "FINISH_MIN_FREE_GB": "0", **env}
        e.pop("COURSE_ROOT", None)
        return subprocess.Popen(["bash", str(self.queue), str(self.list), "--course", str(self.root)], env=e,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def test_two_lanes_run_each_unit_once(self):
        lanes = [self.lane(), self.lane()]
        outs = [p.communicate(timeout=60)[0] for p in lanes]
        self.assertEqual([p.returncode for p in lanes], [0, 0], outs)
        self.assertEqual(sorted(self.calls.read_text().split()), ["u01", "u02", "u03"])
        t = r"\d\d:\d\d-\d\d:\d\d"
        lines = sorted(self.status.read_text().splitlines())
        self.assertEqual(len(lines), 3, lines)
        self.assertRegex(lines[0], rf"^u01 final exit=0 {t} pass=2 warn=1 fail=0$")
        self.assertRegex(lines[1], rf"^u02 NO-NEW-FINAL exit=1 {t} pass=2 warn=1 fail=1$")
        self.assertRegex(lines[2], rf"^u03 final exit=0 {t} pass=2 warn=1 fail=0$")

    def test_appended_line_and_released_claim(self):
        self.list.write_text("u01\n")
        out = self.lane(STUB_APPEND="u04").communicate(timeout=60)[0]
        self.assertEqual(self.calls.read_text().split(), ["u01", "u04"], out)
        (self.root / "work/finish-claims/u04").rmdir()
        self.lane().communicate(timeout=60)
        self.assertEqual(self.calls.read_text().split(), ["u01", "u04", "u04"])

    def test_low_disk_stops_before_a_claim(self):
        p = self.lane(FINISH_MIN_FREE_GB="99999999")
        out = p.communicate(timeout=60)[0]
        self.assertEqual(p.returncode, 3, out)
        self.assertIn("STOP: only", out)
        self.assertFalse(self.calls.exists())
        self.assertEqual(list((self.root / "work/finish-claims").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
