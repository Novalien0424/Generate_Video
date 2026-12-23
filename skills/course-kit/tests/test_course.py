"""Tests for the course side of the kit: finding the course, settings, new_course / new_unit, lint, the voice batch,
English captions, chapters, apply_revision, and the refusals of voice.sh and fact_check.sh. Synthetic courses made
from the kit's templates in temporary folders; offline; nothing paid is ever reached.

    python -m unittest discover -s skills/course-kit/tests -p test_course.py
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "scripts"))
sys.path.insert(0, str(HERE))
import coursekit  # noqa: E402
import synth  # noqa: E402
import lint_script  # noqa: E402
import voice_batch  # noqa: E402
import timeline  # noqa: E402
import captions_en  # noqa: E402
import chapters  # noqa: E402
import apply_revision  # noqa: E402

PY = sys.executable
FAKE_EDGE = '''
import re, subprocess
class Communicate:
    def __init__(self, text, voice, **kw):
        self.words = re.findall(r"[A-Za-z0-9]+|[\\u4e00-\\u9fff]{1,2}", text)
    async def stream(self):
        n = len(self.words)
        yield {"type": "audio", "data": subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
               f"sine=duration={0.5 * n + 0.5}", "-f", "mp3", "-"], capture_output=True, check=True).stdout}
        for k, w in enumerate(self.words):
            yield {"type": "WordBoundary", "offset": int((0.1 + 0.5 * k) * 1e7), "duration": int(0.45e7), "text": w}
'''


def run(*args, cwd=None, env=None):
    e = dict(os.environ)
    e.pop("COURSE_ROOT", None)
    e.update(env or {})
    return subprocess.run(list(args), cwd=cwd, env=e, capture_output=True, text=True)


class CourseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = synth.make_course(Path(self.tmp.name) / "weather")
        self.cfg = coursekit.load(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, old, new):
        p = self.root / rel
        t = p.read_text(encoding="utf-8")
        self.assertIn(old, t)
        p.write_text(t.replace(old, new, 1), encoding="utf-8")

    def lint(self, unit="u01"):
        lines = []
        bad = lint_script.lint(self.root, self.cfg, unit, out=lines.append)
        return bad, lines

    # ------------------------------------------------------------ course discovery and settings
    def test_find_course_explicit_env_and_parents(self):
        deep = self.root / "u01" / "work"
        self.assertEqual(coursekit.find_course(str(self.root)), self.root.resolve())
        self.assertEqual(coursekit.find_course(None, start=deep), self.root.resolve())
        old = os.environ.get("COURSE_ROOT")
        os.environ["COURSE_ROOT"] = str(self.root)
        try:
            self.assertEqual(coursekit.find_course(None, start=Path(self.tmp.name)), self.root.resolve())
        finally:
            os.environ.pop("COURSE_ROOT") if old is None else os.environ.__setitem__("COURSE_ROOT", old)
        with self.assertRaises(SystemExit):
            coursekit.find_course(str(Path(self.tmp.name)))          # a folder without course.json
        if "COURSE_ROOT" not in os.environ:
            with self.assertRaises(SystemExit):
                coursekit.find_course(None, start=Path(self.tmp.name))

    def test_pop_course_and_cli(self):
        self.assertEqual(coursekit.pop_course(["--course", "X", "u01", "--print"]), ("X", ["u01", "--print"]))
        self.assertEqual(coursekit.pop_course(["u01", "--course=Y"]), ("Y", ["u01"]))
        r = run(PY, str(KIT / "scripts/coursekit.py"), "get", "engine", cwd=self.root / "u01")
        self.assertEqual(r.stdout.strip(), "hyperframes@0.10.21", r.stderr)
        r = run(PY, str(KIT / "scripts/coursekit.py"), "root", cwd=Path(self.tmp.name))
        self.assertNotEqual(r.returncode, 0)

    def test_settings_merge_over_defaults(self):
        (self.root / "course.json").write_text(json.dumps({"voice": {"stability": 0.3}, "lint": {"hanzi_range": {"u0*": [10, 20], "*": [1, 2]}}}))
        cfg = coursekit.load(self.root)
        self.assertEqual(cfg["voice"]["stability"], 0.3)
        self.assertEqual(cfg["voice"]["model_id"], coursekit.DEFAULTS["voice"]["model_id"])
        self.assertEqual(coursekit.hanzi_range(cfg, "u01"), [10, 20])
        self.assertEqual(coursekit.hanzi_range(cfg, "intro"), [1, 2])
        self.assertIsNone(coursekit.hanzi_range(coursekit.DEFAULTS, "u01"))

    def test_skill_file_prefers_the_repository(self):
        p = coursekit.skill_file("course-kit", "SKILL.md")
        self.assertEqual(p, KIT / "SKILL.md")

    def test_fact_files_attach_and_refuse_local_only(self):
        brief, files = coursekit.fact_files(self.root, self.cfg, "u01")
        self.assertEqual(brief, KIT / "templates/briefs/fact-check.md")
        self.assertEqual([f.name for f in files], ["COURSE.md", "SCRIPT.md", "FACTS.md"])
        (self.root / "media/photos/secret.env").write_text("x")
        with self.assertRaises(ValueError) as e:
            coursekit.fact_files(self.root, self.cfg, "u01", [str(self.root / "media/photos/secret.env")])
        self.assertIn("local-only", str(e.exception))
        with self.assertRaises(ValueError) as e:
            coursekit.fact_files(self.root, self.cfg, "u01", [str(self.root / "nope.json")])
        self.assertIn("missing", str(e.exception))

    def test_fact_check_dry_lists_attachments_and_sends_nothing(self):
        r = run("bash", str(KIT / "scripts/fact_check.sh"), "u01", "--dry", "--course", str(self.root))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("attaching: u01/SCRIPT.md", r.stdout)
        self.assertIn("attaching: COURSE.md", r.stdout)
        self.assertIn("would run:", r.stdout)
        self.assertIn("--model fable --effort high", r.stdout)
        (self.root / "work/key.env").write_text("x")
        r = run("bash", str(KIT / "scripts/fact_check.sh"), "u01", "--dry", "--course", str(self.root),
                str(self.root / "work/key.env"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("local-only", r.stdout + r.stderr)

    # ------------------------------------------------------------ new_course / new_unit
    def test_new_course_and_unit(self):
        for f in ("course.json", "BRIEF.md", "TREATMENT.md", "COURSE.md", "AGENTS.md"):
            self.assertTrue((self.root / f).is_file(), f)
        self.assertEqual(json.loads((self.root / "course.json").read_text())["title"], "測試課程")
        for f in ("SCRIPT.md", "STORYBOARD.md", "FACTS.md", "captions.en.txt", "work/bed-map.json"):
            self.assertTrue((self.root / "u01" / f).is_file(), f)
        self.assertNotIn("__UNIT__", (self.root / "u01/SCRIPT.md").read_text(encoding="utf-8"))
        r = run(PY, str(KIT / "scripts/new_course.py"), str(self.root))
        self.assertNotEqual(r.returncode, 0)                          # refuses an existing course
        r = run(PY, str(KIT / "scripts/new_unit.py"), "--course", str(self.root), "u01")
        self.assertNotEqual(r.returncode, 0)                          # refuses an existing unit
        r = run(PY, str(KIT / "scripts/new_unit.py"), "--course", str(self.root), "../bad")
        self.assertNotEqual(r.returncode, 0)                          # refuses a bad unit name
        r = run(PY, str(KIT / "scripts/new_unit.py"), "u02", "--title", "鋒面", cwd=self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.root / "u02/SCRIPT.md").read_text(encoding="utf-8").startswith("# 鋒面"))

    # ------------------------------------------------------------ lint
    def test_lint_passes_the_template(self):
        bad, lines = self.lint()
        self.assertEqual(bad, 0, lines)
        self.assertFalse([l for l in lines if l.startswith("ERROR")])

    def test_lint_peak_not_in_narration(self):
        self.edit("u01/SCRIPT.md", "PEAK: thoughtful, serious | 線越密，風越大。", "PEAK: thoughtful, serious | 線越疏，風越小。")
        bad, lines = self.lint()
        self.assertEqual(bad, 1)
        self.assertTrue(any("PEAK phrase found 0 times" in l for l in lines), lines)

    def test_lint_missing_visual(self):
        self.edit("u01/SCRIPT.md", "VISUAL:\nThe card leaves", "THE PICTURE:\nThe card leaves")
        bad, lines = self.lint()
        self.assertGreaterEqual(bad, 1)
        self.assertTrue(any("missing EMOTION or NARRATION/VISUAL" in l for l in lines), lines)

    def test_lint_storyboard_cue_not_in_narration(self):
        self.edit("u01/STORYBOARD.md", "「所以叫等壓線」", "「所以叫等溫線」")
        bad, lines = self.lint()
        self.assertEqual(bad, 1)
        self.assertTrue(any("storyboard cue not in narration" in l for l in lines), lines)

    def test_lint_warnings(self):
        self.edit("u01/SCRIPT.md", "有的拉得很長。", "有的拉得很長,大約3塊。")
        (self.root / "course.json").write_text(json.dumps({"lint": {"hanzi_range": {"u*": [300, 400]}}}))
        self.cfg = coursekit.load(self.root)
        bad, lines = self.lint()
        self.assertEqual(bad, 0)
        text = "\n".join(lines)
        for w in ("heard as money", "half-width punctuation", "digits in narration", "outside this unit's range 300–400"):
            self.assertIn(w, text)

    # ------------------------------------------------------------ voice batch and voice.sh refusals
    def test_voice_batch(self):
        src = (self.root / "u01/SCRIPT.md").read_text(encoding="utf-8")
        segs, meta = voice_batch.segments("u01", src)
        self.assertEqual([s["id"] for s in segs], ["u01-S01", "u01-S02"])
        self.assertTrue(segs[0]["text"].startswith("[warm] "))
        self.assertIn("[thoughtful, serious] 線越密，風越大。 [thoughtful] ", segs[1]["text"])
        self.assertTrue(segs[0]["text"].endswith("[curious] 那條線是什麼？"))   # nothing after the phrase: no return tag
        with self.assertRaises(SystemExit):
            voice_batch.batch_for(self.cfg, segs)                    # no voice id in the template
        cfg = coursekit.merge(self.cfg, {"voice": {"voice_id": "VOICE"}})
        b = voice_batch.batch_for(cfg, segs, "0.4")
        self.assertEqual((b["voice_id"], b["voice_settings"]["stability"], len(b["segments"])), ("VOICE", 0.4, 2))
        self.assertEqual(meta["u01-S02"]["title"], "等壓線")

    KEY = {"PY": PY, "ELEVENLABS_API_KEY": "test-key-never-sent"}

    def no_key(self, **more):
        """An environment without any key: an empty .env, and no Keychain on the PATH."""
        bin_ = self.root / "work/bin"
        bin_.mkdir(parents=True, exist_ok=True)
        (bin_ / "security").write_text("#!/bin/sh\nexit 44\n")
        (bin_ / "security").chmod(0o755)
        (self.root / "work/empty.env").write_text("")
        (self.root / "work/empty.env").chmod(0o600)
        return {"PY": PY, "ELEVENLABS_API_KEY": "", "VIDEO_ENV": str(self.root / "work/empty.env"),
                "PATH": f"{bin_}:{os.environ['PATH']}", **more}

    def repo_env(self):   # the kit's own repository may hold a real .env, which el.py would find
        return next((d / ".env" for d in KIT.parents if (d / ".env").is_file()), None)

    def fake_edge(self):
        """A stand-in edge_tts module: half a second of tone a word, with its word times; no network."""
        d = self.root / "work/fake"
        d.mkdir(parents=True, exist_ok=True)
        (d / "edge_tts.py").write_text(FAKE_EDGE, encoding="utf-8")
        return str(d)

    def set_voice(self, **values):
        coursekit.set_voice(self.root, **values)
        return json.loads((self.root / "course.json").read_text(encoding="utf-8"))["voice"]

    def test_voice_route(self):
        real, state = coursekit.has_elevenlabs_key, {}
        coursekit.has_elevenlabs_key = lambda: state["key"]
        try:
            for key, voice, want in ((True, {}, "paid"), (True, {"voice_id": "V"}, "paid"), (True, {"provider": "free"}, "free"),
                                     (False, {}, "free"), (False, {"voice_id": "V"}, "no-key"),
                                     (False, {"provider": "elevenlabs"}, "no-key"),
                                     (False, {"provider": "free", "voice_id": "V"}, "free")):
                state["key"] = key
                self.assertEqual(coursekit.voice_route(coursekit.merge(coursekit.DEFAULTS, {"voice": voice})), want, (key, voice))
        finally:
            coursekit.has_elevenlabs_key = real

    def test_set_voice_keeps_the_rest_of_the_file(self):
        before = (self.root / "course.json").read_text(encoding="utf-8")
        self.set_voice(provider="free")
        v = self.set_voice(provider="free", free_voice="edge-tts:zh-TW-HsiaoChenNeural")
        self.assertEqual((v["provider"], v["free_voice"]), ("free", "edge-tts:zh-TW-HsiaoChenNeural"))
        after = (self.root / "course.json").read_text(encoding="utf-8")
        self.assertEqual(sum(a != b for a, b in zip(before.splitlines(), after.splitlines())), 1)
        for text in ('{"title": "x"}', '{"voice": {}}', '{}'):
            (self.root / "course.json").write_text(text)
            self.assertEqual(self.set_voice(provider="free"), {"provider": "free"})

    def test_new_course_asks_for_the_free_voice_only_without_a_key(self):
        if self.repo_env():
            self.skipTest("this repository has an .env of its own")
        for env, provider in ((self.KEY, None), (self.no_key(), "free")):
            root = self.root / f"work/new-{provider}"
            r = run(PY, str(KIT / "scripts/new_course.py"), str(root), env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(json.loads((root / "course.json").read_text())["voice"].get("provider"), provider)
            self.assertEqual("ELEVENLABS_API_KEY" in r.stdout, provider == "free")

    def test_voice_sh_stops_when_the_named_paid_voice_has_no_key(self):
        if self.repo_env():
            self.skipTest("this repository has an .env of its own")
        self.set_voice(voice_id="VOICE")
        r = run("bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root), "--max-usd", "1",
                "--authorized-by", "test", env=self.no_key(PYTHONPATH=self.fake_edge()))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ELEVENLABS_API_KEY is missing", r.stdout)
        self.assertIn("--free-voice", r.stdout)
        self.assertFalse((self.root / "u01/work/voice/takes").exists())

    def test_voice_sh_free_voice_reaches_the_timeline(self):
        self.set_voice(voice_id="VOICE")
        cmd = ["bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root)]
        env = self.no_key(PYTHONPATH=self.fake_edge())
        r = run(*cmd, "--free-voice", env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("edge-tts:zh-TW-HsiaoChenNeural, free", r.stdout)
        v = json.loads((self.root / "course.json").read_text(encoding="utf-8"))["voice"]
        self.assertEqual((v["provider"], v["free_voice"]), ("free", "edge-tts:zh-TW-HsiaoChenNeural"))
        self.assertTrue((self.root / "u01/work/captions.json").is_file())
        take = json.loads((self.root / "u01/work/voice/takes/u01-S01.json").read_text(encoding="utf-8"))
        self.assertEqual("".join(c["char"] for c in take["clean_timing"]), take["clean_text"])
        r = run(*cmd, env=env)                                         # the course is on the free voice now; same text
        self.assertEqual((r.returncode, r.stdout.count("kept, its text")), (0, 2), r.stdout + r.stderr)
        (self.root / "u01/work/voice/takes/u01-S01.json").write_text("{}")   # a take of the paid service
        r = run(*cmd, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not from a free voice", r.stdout)

    def test_free_voice_leaves_paid_takes_and_their_batch_alone(self):
        self.set_voice(voice_id="VOICE")
        v = self.root / "u01/work/voice"
        synth.takes_for(self.root, "u01", step=0.25)
        (v / "takes/ledger.json").write_text("{}")
        (v / "batch.json").write_text("the paid batch")
        before = {p: p.read_bytes() for p in sorted(self.root.rglob("*")) if p.is_file() and "work/bin" not in str(p)}
        cmd = ["bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root), "--free-voice"]
        env = self.no_key(PYTHONPATH=self.fake_edge())
        r = run(*cmd, env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("--set-paid-takes-aside", r.stdout)
        self.assertEqual({p: p.read_bytes() for p in before}, before)
        r = run(*cmd, "--set-paid-takes-aside", env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        kept, = v.glob("paid-*")
        for name in ("takes/u01-S01.mp3", "takes/u01-S01.json", "takes/ledger.json", "batch.json"):
            self.assertEqual((kept / name).read_bytes(), before[v / name], name)
        self.assertFalse((v / "takes/ledger.json").exists())
        self.assertEqual(json.loads((v / "takes/u01-S01.json").read_text(encoding="utf-8"))["provider"], "free")

    def open_check(self, unit="u01"):
        d = self.root / "work/checks"
        d.mkdir(parents=True, exist_ok=True)
        todo = d / f"{unit}-check-x.todo.md"
        todo.write_text(f"# Fact check of {unit}: still to do\n", encoding="utf-8")
        return todo

    def test_nothing_is_recorded_while_the_fact_check_is_open(self):
        self.open_check("u011")                                         # another unit's: no matter
        self.assertEqual(coursekit.open_checks(self.root, self.cfg, "u01"), [])
        todo = self.open_check()
        voice = ["bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root)]
        batch = [PY, str(KIT / "scripts/voice_batch.py"), "--course", str(self.root), "--free", "u01"]
        free = self.no_key(PYTHONPATH=self.fake_edge())
        for cmd, env in ((voice + ["--free-voice"], free), (voice + ["--max-usd", "0", "--authorized-by", "test"], self.KEY), (batch, free)):
            r = run(*cmd, env=env)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("--unchecked", r.stdout + r.stderr)
            self.assertIn(todo.name, r.stdout + r.stderr)
            self.assertFalse((self.root / "u01/work/voice").exists())
        r = run(*voice, "--free-voice", "--unchecked", env=free)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(todo.name, (self.root / "u01/work/voice/voice.log").read_text(encoding="utf-8"))
        report = todo.with_name("u01-check-x.md")
        report.write_text("all found\n", encoding="utf-8")
        self.assertEqual(run(*batch, env=free).returncode, 0)
        os.utime(report, (1, 1))                                       # the report of an earlier check
        self.assertEqual(coursekit.open_checks(self.root, self.cfg, "u01"), [todo])

    def test_fact_check_without_a_credential_leaves_a_checklist(self):
        old = self.open_check()
        for code, want in ((1, 1), (7, 7), (0, 0)):
            stub = self.root / "work/delegate.py"
            stub.write_text(f"#!/bin/sh\nexit {code}\n")
            stub.chmod(0o755)
            kit = self.root / f"work/kits{code}/course-kit"
            shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "tests"))
            (kit.parent / "delegate/scripts").mkdir(parents=True)
            shutil.copy(stub, kit.parent / "delegate/scripts/delegate.py")
            r = run("bash", str(kit / "scripts/fact_check.sh"), "u01", "--out", f"c{code}", "--course", str(self.root))
            self.assertEqual(r.returncode, want, r.stdout + r.stderr)
            self.assertEqual("NOT CHECKED YET" in r.stdout, code == 7)
            self.assertEqual(old.exists(), code == 1)                   # answered or replaced by the later run
            self.assertEqual([p.name for p in coursekit.open_checks(self.root, self.cfg, "u01")],
                             {1: [old.name], 7: ["c7.todo.md"], 0: []}[code])

    def test_voice_sh_refuses_without_ceiling_and_authorization(self):
        for extra in ([], ["--max-usd", "1"], ["--authorized-by", "yes"]):
            r = run("bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root), *extra, env=self.KEY)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("required", r.stdout)

    def test_voice_sh_refuses_an_open_mark(self):
        self.edit("u01/SCRIPT.md", "線越密，風越大。下次", "線越密，風越大。【待實測：風速】下次")
        r = run("bash", str(KIT / "scripts/voice.sh"), "u01", "--course", str(self.root), "--max-usd", "0",
                "--authorized-by", "test: must refuse", env=self.KEY)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("open-figure mark", r.stdout)
        self.assertFalse((self.root / "u01/work/voice/plan.json").exists())

    # ------------------------------------------------------------ timeline on the template, captions, chapters
    def timeline(self):
        synth.takes_for(self.root, "u01", step=0.25)
        old = (timeline.ROOT, timeline.VOCAB)
        timeline.ROOT, timeline.VOCAB = self.root, list(self.cfg["captions"]["vocab"])
        try:
            res = timeline.build("u01")
            self.assertEqual(timeline.verify(res), [])
        finally:
            timeline.ROOT, timeline.VOCAB = old
        return json.loads((self.root / "u01/work/captions.json").read_text(encoding="utf-8"))

    def test_captions_en(self):
        caps = self.timeline()
        lines = [f"1-{len(caps) - 1}\tOpen a weather map, and the first thing you see is lines. | What are they?",
                 f"{len(caps)}\tThe closer the lines, the stronger the wind."]
        (self.root / "u01/captions.en.txt").write_text("# test\n" + "\n".join(lines) + "\n", encoding="utf-8")
        rc, out = self.captions()
        self.assertEqual(rc, 0, out)
        srt = (self.root / "u01/work/captions.en.srt").read_text(encoding="utf-8")
        self.assertEqual(srt.count("-->"), 3)
        self.assertTrue((self.root / "u01/TRANSCRIPT.en.txt").is_file())
        # a caption left out, and lines that do not fit
        (self.root / "u01/captions.en.txt").write_text("1\tOpen a weather map.\n", encoding="utf-8")
        rc, out = self.captions()
        self.assertEqual(rc, 1)
        self.assertIn("not covered exactly once", out)
        (self.root / "u01/captions.en.txt").write_text(
            f"1-{len(caps)}\t" + "The closer the lines the stronger the wind " * 3 + "\n", encoding="utf-8")
        rc, out = self.captions()
        self.assertEqual(rc, 1)
        self.assertIn("two lines", out)

    def captions(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = captions_en.build(self.root, "u01")
        return rc, buf.getvalue()

    def test_chapters(self):
        self.timeline()
        ch = chapters.chapters(self.root, "u01")
        self.assertEqual([c["title"] for c in ch], ["開場", "等壓線"])
        self.assertEqual(ch[0]["start"], 0)
        cues = {c["id"]: c for c in json.loads((self.root / "u01/work/cues.json").read_text(encoding="utf-8"))}
        self.assertAlmostEqual(ch[1]["start"], cues["S02-b01"]["frame"] / 30, places=3)
        st = chapters.style(self.cfg)
        self.assertEqual(st["fill"], "#FFB000")
        self.assertTrue(st["font"].endswith("NotoSansCJKtc-Bold.otf"), st["font"])
        self.edit("u01/STORYBOARD.md", "等壓線 S02 b1", "等壓線 S01 b2")    # a chapter under 10 s
        with self.assertRaises(SystemExit):
            chapters.chapters(self.root, "u01")

    # ------------------------------------------------------------ apply_revision
    def test_apply_revision(self):
        rev = self.root / "u01/work/rev-2026-12-22-test"
        rev.mkdir(parents=True)
        new_s02 = ("## S02 | 等壓線\nEMOTION: thoughtful\nPEAK: thoughtful, serious | 線越密，風越大。 | thoughtful\n"
                   "NARRATION:\n答案是氣壓。同一條線上，氣壓都一樣，所以叫等壓線。線越密，風越大。\nVISUAL:\nAs before.\n")
        table = ("| # | cue | element | does | arrives / leaves | camera |\n|---|---|---|---|---|---|\n"
                 "| 1 | 「答案是氣壓」 | card | leaves | left | — |\n| 2 | 「所以叫等壓線」 | term | lands | oversize | — |\n"
                 "| 3 | 「線越密，風越大。」 | slip | PEAK. prints | prints | — |\n")
        (rev / "REVISION.md").write_text(
            "# Revision\n\n## 1. Decisions\n\n- shorter S02\n\n## 2. Scenes to re-voice\n\n```\n" + new_s02 + "```\n\n"
            "## 3. Storyboard\n\n### S02 等壓線\n\n" + table + "\n## 4. On-screen strings\n\nnone\n", encoding="utf-8")
        r = run(PY, str(KIT / "scripts/apply_revision.py"), "--course", str(self.root), "u01", "check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        before = (self.root / "u01/SCRIPT.md").read_text(encoding="utf-8")
        r = run(PY, str(KIT / "scripts/apply_revision.py"), "--course", str(self.root), "u01", "apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        after = (self.root / "u01/SCRIPT.md").read_text(encoding="utf-8")
        self.assertIn("氣壓都一樣，所以叫等壓線。線越密", after)
        self.assertNotIn("下次看到颱風", after)
        self.assertIn("## S01 | 先猜", after)
        self.assertEqual((rev / "before/SCRIPT.md").read_text(encoding="utf-8"), before)
        self.assertNotIn("(pad)", (self.root / "u01/STORYBOARD.md").read_text(encoding="utf-8").split("## Scene S02")[1])
        bad, lines = self.lint()
        self.assertEqual(bad, 0, lines)
        # a cue that the new narration does not hold is refused
        (rev / "REVISION.md").write_text((rev / "REVISION.md").read_text(encoding="utf-8").replace("「答案是氣壓」", "「答案是溫度」"),
                                         encoding="utf-8")
        r = run(PY, str(KIT / "scripts/apply_revision.py"), "--course", str(self.root), "u01", "check", "--rev",
                "rev-2026-12-22-test")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not in narration", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
