"""site.py: build, check, strict, stale clean-up, escaping, no local paths, serve gate (offline; needs ffmpeg).

Run: python3 skills/publish-course/tests/test_site.py   (set TMPDIR to keep the scratch elsewhere)
"""
import base64
import hashlib
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "site.py"
# loaded under another name: "site" is the standard library's start-up module
_spec = importlib.util.spec_from_file_location("publish_site", SCRIPT)
psite = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(psite)

DATA_TAG = re.compile(r'<script id="course-data" type="application/json">(.*?)</script>', re.S)
TRICKY = '雲端 </script><script>alert("x")</script> \'引號\' & "quotes"'


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def make_video(path, hue, seconds=4):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"testsrc=duration={seconds}:size=320x180:rate=10,hue=h={hue}", "-c:v", "mpeg4", "-q:v", "5",
                    "-pix_fmt", "yuv420p", str(path)], check=True)


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="site-test-")
        cls.root = Path(cls._tmp.name)
        src = cls.root / "source machine files"
        src.mkdir()
        cls.films = [src / "源檔_第1集_secret-name.mp4", src / "EN_raw_take_secret.mp4"]
        make_video(cls.films[0], 0)
        make_video(cls.films[1], 120)
        (src / "逐字稿_原始.txt").write_text("第一行逐字稿\n第二行。\n", encoding="utf-8")
        (src / "字幕_原始.srt").write_bytes(b"\xef\xbb\xbf1\r\n00:00:00,000 --> 00:00:01,000\r\n\xe4\xbd\xa0\xe5\xa5\xbd\r\n")
        (src / "en_transcript_raw.txt").write_text("Hello there.\n", encoding="utf-8")
        cls.src = src
        cls.manifest = cls.root / "course.json"
        cls.write_manifest(cls.full_manifest())
        cls.state = cls.root / "course.state.json"
        cls.state.write_text(json.dumps({"episodes": {
            "zh-01": {"videoId": "abc123XYZ_-"}, "zh-02": {"videoId": "def456uvw-_"},
            "en-01": {"videoId": "ghi789RST__"}}}), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    @classmethod
    def full_manifest(cls):
        s = cls.src
        return {"slug": "test-course", "extra": "ignored", "tracks": [
            {"key": "zh", "label": "中文", "lang": "zh-TW", "course_title": TRICKY, "tagline": "一句話。",
             "episode_label": "第{n}集", "poster_at": 3.0, "episodes": [
                 {"n": 1, "title": TRICKY, "video": str(cls.films[0]), "captions": str(s / "字幕_原始.srt"),
                  "transcript": str(s / "逐字稿_原始.txt"), "poster_at": 2.0},
                 {"n": 2, "title": "第二集標題", "video": str(cls.films[0])}]},
            {"key": "en", "label": "English", "lang": "en", "course_title": "Test course",
             "episode_label": "Episode {n}", "episodes": [
                 {"n": 1, "title": "What is a cloud product made of?", "video": str(cls.films[1]),
                  "transcript": str(s / "en_transcript_raw.txt")},
                 {"n": 2, "title": "Not uploaded yet", "video": str(cls.films[1]), "poster_at": 9.0}]}]}

    @classmethod
    def write_manifest(cls, m, path=None):
        (path or cls.manifest).write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")

    def out(self, name):
        d = self.root / name
        shutil.rmtree(d, ignore_errors=True)
        return d

    def build_ok(self, out, *extra):
        r = run("build", self.manifest, "--out", out, *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def page(self, out):
        return (out / "index.html").read_text(encoding="utf-8")

    def data(self, out):
        m = DATA_TAG.search(self.page(out))
        self.assertIsNotNone(m)
        return json.loads(m.group(1))

    # ---------------------------------------------------------------- build

    def test_build_output(self):
        out = self.out("site-a")
        r = self.build_ok(out)
        self.assertIn("zh (中文): 2 episodes", r.stdout)
        self.assertIn("en (English): 2 episodes, 0 min, 1 without a video id (en-02)", r.stdout)
        self.assertRegex(r.stdout, r"folder .*: [\d.]+ KB in \d+ files")
        for key in ("zh-01", "zh-02", "en-01", "en-02"):
            jpg = out / "posters" / f"{key}.jpg"
            self.assertTrue(jpg.read_bytes().startswith(b"\xff\xd8"), key)
            w = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0",
                                str(jpg)], capture_output=True, text=True).stdout.strip()
            self.assertEqual(w, "1280")
        txt = (out / "text" / "zh-01.txt").read_bytes()
        self.assertTrue(txt.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(txt[3:].decode("utf-8"), "第一行逐字稿\n第二行。\n")
        srt = (out / "text" / "zh-01.srt").read_bytes()
        self.assertFalse(srt.startswith(b"\xef\xbb\xbf"))
        self.assertIn("你好", srt.decode("utf-8"))
        self.assertEqual(sorted(p.name for p in (out / "text").iterdir()), ["en-01.txt", "zh-01.srt", "zh-01.txt"])

    def test_data_contract_and_escaping(self):
        out = self.out("site-b")
        self.build_ok(out)
        page = self.page(out)
        # the deploy tool's reading: a regex for the tag, then json.loads
        data = json.loads(DATA_TAG.search(page).group(1))
        self.assertEqual(data["slug"], "test-course")
        zh, en = data["tracks"]
        self.assertEqual(set(zh), {"key", "label", "lang", "course_title", "tagline", "episode_label", "episodes"})
        self.assertEqual(zh["course_title"], TRICKY)
        self.assertIsNone(en["tagline"])
        e = zh["episodes"][0]
        self.assertEqual(set(e), {"key", "n", "title", "seconds", "videoId", "poster", "transcript", "captions"})
        self.assertEqual(e["title"], TRICKY)
        self.assertEqual((e["key"], e["n"], e["videoId"]), ("zh-01", 1, "abc123XYZ_-"))
        self.assertAlmostEqual(e["seconds"], 4.0, delta=0.2)
        self.assertEqual((e["poster"], e["transcript"], e["captions"]),
                         ("posters/zh-01.jpg", "text/zh-01.txt", "text/zh-01.srt"))
        self.assertIsNone(zh["episodes"][1]["transcript"])
        self.assertIsNone(en["episodes"][1]["videoId"])
        # the title cannot end the script: only the two real script tags close
        self.assertEqual(page.count("</script>"), 2)
        self.assertNotIn("<", DATA_TAG.search(page).group(1))
        self.assertIn("\\u003c/script\\u003e", page)
        # <title> is the first track's title, escaped
        self.assertIn("<title>雲端 &lt;/script&gt;&lt;script&gt;alert(&quot;x&quot;)", page)
        self.assertIn('<html lang="zh-TW">', page)

    def test_no_local_paths_or_file_names(self):
        out = self.out("site-c")
        self.build_ok(out)
        page = self.page(out)
        for needle in [str(self.root), str(self.src), str(Path.home()), "/Users/", "/private/", "file:",
                       "secret", "源檔", "原始", ".mp4", "course.json", "state.json"]:
            self.assertNotIn(needle, page, needle)

    def test_check_passes_and_catches_damage(self):
        out = self.out("site-d")
        self.build_ok(out)
        r = run("check", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("check passed", r.stdout)
        page = self.page(out)
        # the player comes from www.youtube.com, where a signed-in viewer passes YouTube's bot check
        self.assertIn("'https://www.youtube.com/embed/'", page)
        self.assertIn("frame-src https://www.youtube.com;", page)
        self.assertNotIn("nocookie", page)
        (out / "index.html").write_text(page.replace(
            "</body>", '<a href="https://www.youtube.com/@someone">c</a></body>'), encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("another host: https://www.youtube.com/@someone", r.stderr)
        (out / "posters" / "en-01.jpg").unlink()
        (out / "index.html").write_text(page.replace(
            "</body>", '<img src="https://evil.example/p.png"><a href="http://x.example/">x</a></body>'), encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("en-01: poster posters/en-01.jpg does not exist", r.stderr)
        self.assertIn("evil.example", r.stderr)
        self.assertIn("http://", r.stderr)
        # wrong shape: a missing field
        data = json.loads(DATA_TAG.search(page).group(1))
        del data["tracks"][0]["episodes"][0]["seconds"]
        bad = DATA_TAG.sub(lambda m: m.group(0).replace(m.group(1), psite.payload(data)), page)
        (out / "index.html").write_text(bad, encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("zh-01: seconds missing", r.stderr)

    def test_strict_fails_on_missing_id_and_writes_nothing(self):
        out = self.out("site-e")
        r = run("build", self.manifest, "--out", out, "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no video id yet (--strict): en-02", r.stderr)
        self.assertFalse(out.exists())

    def test_stale_files_removed_and_nothing_else(self):
        out = self.out("site-f")
        self.build_ok(out)
        (out / "notes.txt").write_text("keep me", encoding="utf-8")
        (out / "other").mkdir()
        (out / "other" / "x.jpg").write_bytes(b"keep")
        (out / "posters" / "zh-09.jpg").write_bytes(b"old")
        m = self.full_manifest()
        m["tracks"][1]["episodes"] = m["tracks"][1]["episodes"][1:]  # en-01 leaves the course
        man = self.root / "smaller.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", out, "--state", self.state)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("removed 3 stale files", r.stdout)
        self.assertFalse((out / "posters" / "en-01.jpg").exists())
        self.assertFalse((out / "posters" / "zh-09.jpg").exists())
        self.assertFalse((out / "text" / "en-01.txt").exists())
        self.assertTrue((out / "posters" / "en-02.jpg").exists())
        self.assertEqual((out / "notes.txt").read_text(encoding="utf-8"), "keep me")
        self.assertTrue((out / "other" / "x.jpg").exists())
        record = json.loads((out / "posters" / "posters.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(record), ["en-02", "zh-01", "zh-02"])
        self.assertEqual(run("check", out).returncode, 0)

    def test_poster_remade_only_when_its_source_changes(self):
        out = self.out("site-g")
        self.build_ok(out)
        jpg = out / "posters" / "zh-02.jpg"
        record = json.loads((out / "posters" / "posters.json").read_text(encoding="utf-8"))
        self.assertEqual(record["zh-02"]["poster_at"], 3.0)
        self.assertEqual(record["zh-02"]["width"], 1280)
        self.assertNotIn(str(self.src), json.dumps(record, ensure_ascii=False))
        first = jpg.read_bytes()
        # a new poster_at remakes that poster, even though the film is older than the poster
        m = self.full_manifest()
        m["tracks"][0]["episodes"][1]["poster_at"] = 1.0
        man = self.root / "moved-poster.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", out, "--state", self.state)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("posters made: 1", r.stdout)
        self.assertNotEqual(jpg.read_bytes(), first)
        # the same inputs again: nothing is rewritten
        before = jpg.stat().st_mtime_ns
        time.sleep(0.05)
        r = run("build", man, "--out", out, "--state", self.state)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("posters made: 0", r.stdout)
        self.assertEqual(jpg.stat().st_mtime_ns, before)
        # a re-rendered film (new mtime) remakes the posters taken from it
        future = time.time() + 5
        os.utime(self.films[1], (future, future))
        try:
            r = run("build", man, "--out", out, "--state", self.state)
            self.assertIn("posters made: 2", r.stdout)  # en-01 and en-02 come from the touched film
        finally:
            os.utime(self.films[1], (time.time() - 5, time.time() - 5))
        self.assertEqual(run("check", out).returncode, 0)

    def test_no_posters(self):
        out = self.out("site-h")
        self.build_ok(out, "--no-posters")
        self.assertEqual([p.name for p in (out / "posters").iterdir()], ["posters.json"])
        self.assertTrue(all(e["poster"] is None for t in self.data(out)["tracks"] for e in t["episodes"]))
        self.assertEqual(run("check", out).returncode, 0)

    def test_bad_inputs(self):
        m = self.full_manifest()
        m["tracks"][0]["episodes"][1]["video"] = str(self.src / "missing.mp4")
        man = self.root / "broken.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", self.out("site-i"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("zh-02: video not found", r.stderr)
        state = self.root / "bad.state.json"
        state.write_text(json.dumps({"episodes": {"zh-01": {"videoId": "short"}}}), encoding="utf-8")
        r = run("build", self.manifest, "--out", self.out("site-i"), "--state", state)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not an 11-character YouTube id", r.stderr)

    def test_deadlock_message(self):
        err = psite.deadlock(Path("/x/film.mp4"))
        self.assertIn("/x/film.mp4", str(err))
        self.assertIn("drive_run.py", str(err))
        self.assertNotIn("\n", str(err))

    # ---------------------------------------------------------------- subtitles (one film, more caption languages)

    def subs_manifest(self):
        s = self.src
        (s / "en_sub_secret.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nHello\n", encoding="utf-8")
        (s / "en_transcript_secret.txt").write_text("English transcript.\n", encoding="utf-8")
        m = self.full_manifest()
        zh = m["tracks"][0]
        zh["subtitles"] = [{"lang": "en", "label": "English", "caption_name": "English",
                            "course_title": "How clouds run"}]
        zh["episodes"][0]["subtitles"] = {"en": {"title": "One alert", "captions": str(s / "en_sub_secret.srt"),
                                                 "transcript": str(s / "en_transcript_secret.txt")}}
        zh["episodes"][1]["subtitles"] = {"en": {"title": "Second"}}
        return m

    def build_subs(self, out):
        man = self.root / "subs.json"
        self.write_manifest(self.subs_manifest(), man)
        r = run("build", man, "--out", out, "--state", self.state)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def test_subtitles_data_shape_and_text_files(self):
        out = self.out("site-s1")
        r = self.build_subs(out)
        self.assertIn("  subtitles en (English): 2 of 2 episodes", r.stdout)
        data = self.data(out)
        zh, en = data["tracks"]
        self.assertEqual(zh["subtitles"], [{"lang": "en", "label": "English", "course_title": "How clouds run",
                                            "tagline": None, "episode_label": "Episode {n}"}])
        self.assertEqual(zh["episodes"][0]["subtitles"], {"en": {
            "title": "One alert", "transcript": "text/zh-01.en.txt", "captions": "text/zh-01.en.srt"}})
        self.assertEqual(zh["episodes"][1]["subtitles"], {"en": {"title": "Second", "transcript": None, "captions": None}})
        self.assertNotIn("subtitles", en)                       # a track without subtitles keeps its old shape
        self.assertTrue(all("subtitles" not in e for e in en["episodes"]))
        self.assertEqual((zh["episodes"][0]["transcript"], zh["episodes"][0]["title"]), ("text/zh-01.txt", TRICKY))
        txt = (out / "text" / "zh-01.en.txt").read_bytes()
        self.assertEqual(txt, b"\xef\xbb\xbf" + "English transcript.\n".encode())
        srt = (out / "text" / "zh-01.en.srt").read_bytes()
        self.assertTrue(srt.startswith(b"1\n"))
        self.assertEqual(sorted(p.name for p in (out / "text").iterdir()),
                         ["en-01.txt", "zh-01.en.srt", "zh-01.en.txt", "zh-01.srt", "zh-01.txt"])
        page = self.page(out)
        self.assertIn('id="cc"', page)
        self.assertIn("cc_load_policy=1&cc_lang_pref=", page)
        # both player addresses (plain and captions on) are www.youtube.com: see EMBED_HOST in site.py
        self.assertEqual(page.count("'https://www.youtube.com/embed/'"), 2)
        self.assertNotIn("nocookie", page)
        self.assertNotIn("%%", page)
        for needle in ["secret", str(self.src), "/private/", "/Users/"]:
            self.assertNotIn(needle, page, needle)
        r = run("check", out)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_subtitle_files_cleaned_and_page_back_to_plain(self):
        out = self.out("site-s2")
        self.build_subs(out)
        self.assertTrue((out / "text" / "zh-01.en.txt").exists())
        self.build_ok(out)                                      # the manifest without subtitles
        self.assertFalse((out / "text" / "zh-01.en.txt").exists())
        self.assertFalse((out / "text" / "zh-01.en.srt").exists())
        page = self.page(out)
        self.assertNotIn('id="cc"', page)
        self.assertNotIn("cc_load_policy", page)
        self.assertNotIn('"subtitles"', page)
        self.assertEqual(run("check", out).returncode, 0)

    def test_without_subtitles_the_template_sections_go(self):
        template = psite.TEMPLATE.read_text(encoding="utf-8")
        plain, subs = psite.sections(template, False), psite.sections(template, True)
        for marker in ("%%SUBS%%", "%%ELSE%%", "%%END%%"):
            self.assertNotIn(marker, plain)
            self.assertNotIn(marker, subs)
        self.assertNotIn("cc_load_policy", plain)
        self.assertNotIn("renderCc", plain)
        self.assertIn('<div class="switch" id="switch" role="group" aria-label="語言 Language"></div>', plain)
        self.assertIn("for (const b of $('switch').children)", plain)
        self.assertNotIn("for (const b of $('switch').children)", subs)
        out = self.out("site-s3")
        self.build_ok(out)
        self.assertEqual(self.page(out), psite.render(self.data(out), template))

    def test_check_fails_when_a_subtitle_file_is_missing_or_the_shape_is_wrong(self):
        out = self.out("site-s4")
        self.build_subs(out)
        (out / "text" / "zh-01.en.txt").unlink()
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("zh-01 en: transcript text/zh-01.en.txt does not exist or is empty", r.stderr)
        page = self.page(out)
        data = json.loads(DATA_TAG.search(page).group(1))
        data["tracks"][0]["episodes"][1]["subtitles"] = {"fr": {"title": None, "transcript": None, "captions": None}}
        del data["tracks"][0]["subtitles"][0]["label"]
        data["tracks"][0]["episodes"][0]["subtitles"]["en"]["captions"] = "../secret.srt"
        bad = DATA_TAG.sub(lambda m: m.group(0).replace(m.group(1), psite.payload(data)), page)
        (out / "index.html").write_text(bad, encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("zh-02: subtitles 'fr' is not one of the track's subtitles", r.stderr)
        self.assertIn("track zh: subtitles en: label missing or wrong type", r.stderr)
        self.assertIn("zh-01 en: captions '../secret.srt' is not a posters/ or text/ file name", r.stderr)

    def test_subtitle_manifest_errors(self):
        m = self.subs_manifest()
        zh = m["tracks"][0]
        zh["subtitles"] += [{"lang": "zh-TW", "label": "again"}, {"lang": "ja"}]
        zh["episodes"][1]["subtitles"]["ko"] = {"title": "x"}
        zh["episodes"][0]["subtitles"]["en"]["transcript"] = str(self.src / "gone.txt")
        m["tracks"][1]["episodes"][0]["subtitles"] = {"en": {"title": "no track subtitles"}}
        man = self.root / "bad-subs.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", self.out("site-s5"))
        self.assertEqual(r.returncode, 1)
        for text in ("track zh: subtitles[1]: lang zh-TW is the track's own language",
                     "track zh: subtitles[2] (ja): label is required",
                     "zh-02: subtitles 'ko' is not in track zh's subtitles (en, ja)",
                     "zh-01 en: transcript not found:",
                     "en-01: subtitles 'en' is not in track en's subtitles (none)"):
            self.assertIn(text, r.stderr)

    # ---------------------------------------------------------------- seasons (tracks that share a language)

    def test_pages_without_the_new_keys_are_byte_identical(self):
        """golden/*.html are the pages of these same manifests, which use none of the optional keys
        (track_switch, caption_label, blurb): a new optional key must leave them as they are.
        First built by the code before track_switch existed (commit fb8a709); rebuilt 2026-12-17
        for a style-only template change (hover effects only for a pointer that hovers, full-width
        buttons on a phone, the player fitted to a phone held sideways): body and script unchanged."""
        out = self.out("site-g1")
        self.build_ok(out)
        self.assertEqual(self.page(out), (HERE / "golden" / "plain.html").read_text(encoding="utf-8"))
        out = self.out("site-g2")
        self.build_subs(out)
        self.assertEqual(self.page(out), (HERE / "golden" / "subtitles.html").read_text(encoding="utf-8"))
        template = psite.TEMPLATE.read_text(encoding="utf-8")
        for subs in (False, True):
            plain = psite.sections(template, subs)
            self.assertNotIn("%%", plain.replace("%%LANG%%", "").replace("%%TITLE%%", "")
                             .replace("%%DATA%%", "").replace("%%CSP%%", ""))
            self.assertNotIn("track_switch", plain)
            self.assertNotIn("caption_label", plain)

    def test_flag_sections_inside_subtitle_sections(self):
        t = ("a\n%%SUBS%%\nb\n%%IF:NAMED%%\nc\n%%ELSE:NAMED%%\nd\n%%END:NAMED%%\ne\n%%ELSE%%\nf\n%%END%%\n"
             "%%IF:NAMED%%\ng\n%%END:NAMED%%\nh\n")
        self.assertEqual(psite.sections(t, False), "a\nf\nh\n")
        self.assertEqual(psite.sections(t, True), "a\nb\nd\ne\nh\n")
        self.assertEqual(psite.sections(t, True, ("NAMED",)), "a\nb\nc\ne\ng\nh\n")
        self.assertEqual(psite.sections(t, False, ("NAMED",)), "a\nf\ng\nh\n")

    def seasons_manifest(self, named=True, subtitles=True, empty_s2=False):
        """One course, two seasons: both zh-TW voice with English subtitles."""
        s = self.src
        (s / "s_en_secret.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nHello\n", encoding="utf-8")
        (s / "s_en_secret.txt").write_text("English.\n", encoding="utf-8")
        (s / "s_zh_secret.txt").write_text("中文。\n", encoding="utf-8")

        def season(key, label, title, n):
            t = {"key": key, "label": label, "lang": "zh-TW", "course_title": title, "episode_label": "第{n}集",
                 "caption_name": "中文", "episodes": []}
            if subtitles:
                t["subtitles"] = [{"lang": "en", "label": "English", "caption_name": "English",
                                   "course_title": title.replace("課程", "Course")}]
            for i in range(1, n + 1):
                ep = {"n": i, "title": f"{label} 第{i}課", "video": str(self.films[0]),
                      "transcript": str(s / "s_zh_secret.txt")}
                if subtitles:
                    ep["subtitles"] = {"en": {"title": f"{key} lesson {i}", "captions": str(s / "s_en_secret.srt"),
                                              "transcript": str(s / "s_en_secret.txt")}}
                t["episodes"].append(ep)
            return t
        s1, s2 = season("s1", "第一季", "課程 一", 2), season("s2", "第二季", "課程 二", 0 if empty_s2 else 2)
        m = {"slug": "seasons", "tracks": [s1, s2]}
        if named:
            m["track_switch"] = {"zh": "季別", "en": "Season"}
            s1["caption_label"] = "中文"          # s2 keeps the default (its label) on purpose
        return m

    def build_seasons(self, name, **kw):
        out = self.out(name)
        man = self.root / f"{name}.json"
        self.write_manifest(self.seasons_manifest(**kw), man)
        state = self.root / "seasons.state.json"
        state.write_text(json.dumps({"episodes": {
            "s1-01": {"videoId": "s1aaaaaaa01"}, "s1-02": {"videoId": "s1aaaaaaa02"},
            "s2-01": {"videoId": "s2bbbbbbb01"}, "s2-02": {"videoId": "s2bbbbbbb02"}}}), encoding="utf-8")
        r = run("build", man, "--out", out, "--state", state)
        self.assertEqual(r.returncode, 0, r.stderr)
        return out, r

    def visit(self, out, **scenario):
        r = subprocess.run(["node", str(HERE / "page_harness.js"), str(out / "index.html"),
                            json.dumps(scenario, ensure_ascii=False)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_seasons_data_and_check(self):
        out, r = self.build_seasons("site-n1")
        self.assertNotIn("share a language", r.stdout)
        data = self.data(out)
        self.assertEqual(data["track_switch"], {"zh": "季別", "en": "Season"})
        s1, s2 = data["tracks"]
        self.assertEqual((s1["lang"], s2["lang"]), ("zh-TW", "zh-TW"))
        self.assertEqual(s1["caption_label"], "中文")
        self.assertNotIn("caption_label", s2)
        self.assertEqual([e["key"] for e in s2["episodes"]], ["s2-01", "s2-02"])
        self.assertEqual(s2["episodes"][1]["subtitles"]["en"]["transcript"], "text/s2-02.en.txt")
        page = self.page(out)
        self.assertNotIn("%%", page)
        self.assertIn("UI.zh.empty = '這裡還沒有影片。'", page)
        r = run("check", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        # without the new keys: the same tracks build, with a note that the switch says 語言
        out, r = self.build_seasons("site-n2", named=False)
        self.assertIn("note: tracks s1, s2 share a language, and the track switch is still named 語言 / Language",
                      r.stdout)
        self.assertNotIn("track_switch", self.page(out))
        # check: a damaged track_switch or caption_label in the data
        page = self.page(self.build_seasons("site-n3")[0])
        data = json.loads(DATA_TAG.search(page).group(1))
        data["track_switch"] = {"ja": "シーズン"}
        data["tracks"][0]["caption_label"] = 3
        bad = DATA_TAG.sub(lambda m: m.group(0).replace(m.group(1), psite.payload(data)), page)
        (self.root / "site-n3" / "index.html").write_text(bad, encoding="utf-8")
        r = run("check", self.root / "site-n3")
        self.assertEqual(r.returncode, 1)
        self.assertIn('data: track_switch is not {"zh"?: str, "en"?: str}', r.stderr)
        self.assertIn("data: track s1: caption_label is not text", r.stderr)

    def test_season_manifest_errors(self):
        for switch, text in (("Season", 'track_switch must be an object such as {"zh": "季別", "en": "Season"}'),
                             ({"ja": "シーズン"}, "track_switch: 'ja' is not a page language (zh or en)"),
                             ({"zh": " "}, "track_switch zh: must be text")):
            m = self.seasons_manifest()
            m["track_switch"] = switch
            m["tracks"][1]["caption_label"] = ["中文"]
            man = self.root / "bad-seasons.json"
            self.write_manifest(m, man)
            r = run("build", man, "--out", self.out("site-n4"))
            self.assertEqual(r.returncode, 1)
            self.assertIn(text, r.stderr)
            self.assertIn("track s2: caption_label must be text (the caption switch shows it)", r.stderr)
        m = self.seasons_manifest(subtitles=False)
        man = self.root / "label-alone.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", self.out("site-n5"), "--no-posters")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("note: track s1: caption_label is shown only beside subtitles; it has none", r.stdout)

    @unittest.skipUnless(shutil.which("node"), "node runs the page script")
    def test_seasons_page_in_a_browser_stand_in(self):
        out, _ = self.build_seasons("site-n6")
        # first visit, a Chinese browser: season 1, the switches named for seasons and captions
        v = self.visit(out, languages=["zh-TW", "en"])
        self.assertEqual((v["track"], v["current"], v["switchName"]), ("s1", "s1-01", "季別"))
        self.assertEqual(v["switchButtons"], ["第一季", "第二季"])
        self.assertEqual(v["cc"], {"hidden": False, "name": "字幕", "labels": ["中文", "English"], "pressed": ""})
        # an English browser: the first season of the course's one language, with English captions
        v = self.visit(out, languages=["en-US"])
        self.assertEqual((v["track"], v["cc"]["pressed"], v["switchName"], v["title"]), ("s1", "en", "Season", "Course 一"))
        # ?lang= a language: the first track of it, unless a track of that language was chosen before
        self.assertEqual(self.visit(out, search="?lang=zh-TW")["track"], "s1")
        v = self.visit(out, search="?lang=zh-TW", storage={"lang": "s2", "cc:s2": "en"})
        self.assertEqual((v["track"], v["cc"]["pressed"]), ("s2", ""))
        self.assertEqual(self.visit(out, search="?lang=s2")["track"], "s2")
        self.assertEqual(self.visit(out, search="?lang=s1", storage={"lang": "s2"})["track"], "s1")
        v = self.visit(out, search="?lang=en", storage={"lang": "s2"})
        self.assertEqual((v["track"], v["cc"]["pressed"]), ("s2", "en"))
        # a saved choice; an episode link beats it, also on a hash change
        self.assertEqual(self.visit(out, storage={"lang": "s2"})["track"], "s2")
        v = self.visit(out, hash="#s2-02", storage={"lang": "s1"})
        self.assertEqual((v["track"], v["current"]), ("s2", "s2-02"))
        v = self.visit(out, actions=[{"hash": "s2-02"}])
        self.assertEqual((v["track"], v["current"], v["nowTitle"]), ("s2", "s2-02", "第二季 第2課"))
        # changing season opens the other season at its first unwatched episode, not the same number
        v = self.visit(out, hash="#s1-02", actions=[{"track": "s2"}])
        self.assertEqual((v["track"], v["current"], v["hash"], v["storage"]["lang"]), ("s2", "s2-01", "#s2-01", "s2"))
        v = self.visit(out, hash="#s1-01", storage={"started:s2-01": "1"}, actions=[{"track": "s2"}])
        self.assertEqual(v["current"], "s2-02")
        # captions are chosen per season; the second season's own button is its label (the default)
        v = self.visit(out, actions=[{"cc": "en"}, {"track": "s2"}])
        self.assertEqual((v["track"], v["cc"]["labels"], v["cc"]["pressed"]), ("s2", ["第二季", "English"], ""))
        self.assertEqual(v["storage"]["cc:s1"], "en")
        v = self.visit(out, actions=[{"cc": "en"}, {"track": "s2"}, {"track": "s1"}, {"play": True}])
        self.assertEqual((v["track"], v["cc"]["pressed"], v["title"]), ("s1", "en", "Course 一"))
        self.assertIn("cc_load_policy=1&cc_lang_pref=en", v["iframe"])
        v = self.visit(out, hash="#s2-01", actions=[{"cc": "en"}, {"play": True}])
        self.assertEqual((v["current"], v["nowTitle"]), ("s2-01", "s2 lesson 1"))
        self.assertIn("/embed/s2bbbbbbb01?", v["iframe"])
        # the same seasons without the new keys: the page behaves as it always did
        old, _ = self.build_seasons("site-n7", named=False)
        v = self.visit(old)
        self.assertEqual((v["switchName"], v["cc"]["labels"]), ("語言", ["第一季", "English"]))
        self.assertEqual(self.visit(old, search="?lang=zh-TW", storage={"lang": "s2"})["track"], "s1")
        self.assertEqual(self.visit(old, hash="#s1-02", actions=[{"track": "s2"}])["current"], "s2-02")

    # ---------------------------------------------------------------- a short line under each track's name

    def blurb_manifest(self):
        m = self.seasons_manifest()
        s1, s2 = m["tracks"]
        s1.update(label="基礎課程", blurb=" 第一季・入門 ", tagline="第一季的一句話。")
        s2.update(label="進階課程", blurb="第二季・工程師")
        s1["subtitles"][0].update(track_label="Basics", blurb="Season 1 · start here", tagline="Season one in a line.")
        return m

    def build_blurbs(self, name, m=None):
        out, man = self.out(name), self.root / f"{name}.json"
        self.write_manifest(m or self.blurb_manifest(), man)
        return out, run("build", man, "--out", out, "--no-posters")

    def test_blurb_data_check_and_errors(self):
        out, r = self.build_blurbs("site-b1")
        self.assertEqual(r.returncode, 0, r.stderr)
        s1, s2 = self.data(out)["tracks"]
        self.assertEqual((s1["blurb"], s2["blurb"]), ("第一季・入門", "第二季・工程師"))
        self.assertEqual((s1["subtitles"][0]["track_label"], s1["subtitles"][0]["blurb"]), ("Basics", "Season 1 · start here"))
        self.assertNotIn("track_label", s2["subtitles"][0])
        page = self.page(out)
        self.assertNotIn("%%", page)
        self.assertIn("function labelSwitch()", page)
        self.assertIn(".switch.has-sub", page)
        self.assertEqual(run("check", out).returncode, 0)
        # a course without these keys gets none of it
        plain = self.page(self.build_seasons("site-b2")[0])
        for word in ("labelSwitch", "has-sub", "sw-sub", "blurb"):
            self.assertNotIn(word, plain)
        # check: damaged values in the data
        data = json.loads(DATA_TAG.search(page).group(1))
        data["tracks"][0]["blurb"] = 7
        data["tracks"][0]["subtitles"][0]["track_label"] = ""
        (out / "index.html").write_text(DATA_TAG.sub(lambda mo: mo.group(0).replace(mo.group(1), psite.payload(data)), page),
                                        encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        self.assertIn("data: track s1: blurb is not text", r.stderr)
        self.assertIn("data: track s1: subtitles en: track_label is not text", r.stderr)
        # manifest errors
        m = self.blurb_manifest()
        m["tracks"][0]["blurb"] = ["x"]
        m["tracks"][1]["subtitles"][0]["track_label"] = " "
        r = self.build_blurbs("site-b3", m)[1]
        self.assertEqual(r.returncode, 1)
        self.assertIn("track s1: blurb must be text (the track switch shows it under the label)", r.stderr)
        self.assertIn("track s2: subtitles[0] (en): track_label must be text (the track switch shows it)", r.stderr)

    @unittest.skipUnless(shutil.which("node"), "node runs the page script")
    def test_blurb_page_in_a_browser_stand_in(self):
        out, r = self.build_blurbs("site-b4")
        self.assertEqual(r.returncode, 0, r.stderr)
        v = self.visit(out, languages=["zh-TW"])
        self.assertEqual(v["switchMain"], ["基礎課程", "進階課程"])
        self.assertEqual(v["switchNotes"], ["第一季・入門", "第二季・工程師"])
        self.assertEqual(v["switchTips"], ["第一季的一句話。", None])          # the tagline; season 2 has none
        self.assertEqual((v["track"], v["switchName"]), ("s1", "季別"))
        # English captions: a track that gives its switch words in English shows them, the other keeps its own
        v = self.visit(out, actions=[{"cc": "en"}])
        self.assertEqual(v["switchMain"], ["Basics", "進階課程"])
        self.assertEqual(v["switchNotes"], ["Season 1 · start here", "第二季・工程師"])
        self.assertEqual(v["switchTips"][0], "Season one in a line.")
        # the buttons still change season, and captions stay per season
        v = self.visit(out, actions=[{"cc": "en"}, {"track": "s2"}])
        self.assertEqual((v["track"], v["current"], v["switchMain"]), ("s2", "s2-01", ["基礎課程", "進階課程"]))

    @unittest.skipUnless(shutil.which("node"), "node runs the page script")
    def test_an_empty_season_without_subtitles(self):
        out, r = self.build_seasons("site-n8", subtitles=False, empty_s2=True)
        self.assertIn("s2 (第二季): 0 episodes", r.stdout)
        self.assertNotIn('id="cc"', self.page(out))
        v = self.visit(out, actions=[{"track": "s2"}])
        self.assertEqual((v["track"], v["switchLabel"], v["cards"]), ("s2", "季別 Season", []))
        self.assertEqual(v["empty"], "這裡還沒有影片。")
        self.assertEqual(run("check", out).returncode, 0)
        # only an English name: both languages use it
        m = self.seasons_manifest(subtitles=False, empty_s2=True)
        m["track_switch"] = {"en": "Season"}
        del m["tracks"][0]["caption_label"]
        man = self.root / "en-name.json"
        self.write_manifest(m, man)
        out = self.out("site-n9")
        self.assertEqual(run("build", man, "--out", out, "--no-posters").returncode, 0)
        v = self.visit(out, actions=[{"track": "s2"}])
        self.assertEqual((v["switchLabel"], v["empty"]), ("Season", "這裡還沒有影片。"))
        # without track_switch the words stay as they were
        old, _ = self.build_seasons("site-n10", named=False, subtitles=False, empty_s2=True)
        v = self.visit(old, actions=[{"track": "s2"}])
        self.assertEqual((v["switchLabel"], v["empty"]), ("語言 Language", "這個語言還沒有影片。"))

    @unittest.skipUnless(shutil.which("node"), "node runs the page script")
    def test_language_pages_still_behave(self):
        out = self.out("site-n11")
        self.build_subs(out)
        v = self.visit(out, languages=["en-US"])
        self.assertEqual((v["track"], v["switchName"]), ("en", "Language"))
        v = self.visit(out, languages=["en-US"], storage={"lang": "zh"})
        # an English track exists, so English is the language switch's job, not the captions'
        self.assertEqual((v["track"], v["cc"]["pressed"], v["switchName"]), ("zh", "", "語言"))
        v = self.visit(out, search="?lang=zh-TW", storage={"lang": "en"})
        self.assertEqual(v["track"], "zh")               # a language asked for by address wins
        self.assertEqual(self.visit(out, hash="#en-01")["track"], "en")

    # ---------------------------------------------------------------- a season listed before all its films exist

    def listed_manifest(self):
        """Season 2 of the seasons course: five films in two parts; 2, 4 and 5 have no film yet, and the
        state still records an older film for 2. Season 1 uses none of the new keys."""
        m = self.seasons_manifest()
        s2 = m["tracks"][1]
        film = s2["episodes"][0]
        s2["episodes"] = [
            {**film, "summary": " 第一支的一句話。 ",
             "subtitles": {"en": {**film["subtitles"]["en"], "summary": "Film one in a line."}}},
            {"n": 2, "title": "影片標題 2", "summary": "第二支的一句話。", "transcript": "/nowhere/gone_secret.txt",
             "subtitles": {"en": {"title": "Film title 2", "captions": "/nowhere/gone_secret.srt"}}},
            {**film, "n": 3, "title": "影片標題 3"},
            {"n": 4, "title": "影片標題 4"}, {"n": 5, "title": "影片標題 5"}]
        s2["parts"] = [{"from": 1, "title": "甲部", "subtitles": {"en": {"title": "Part one"}}},
                       {"from": 4, "title": "乙部"}]
        return m

    def build_listed(self, name, *extra, m=None, code=0):
        out, man = self.out(name), self.root / f"{name}.json"
        self.write_manifest(m or self.listed_manifest(), man)
        state = self.root / "listed.state.json"
        state.write_text(json.dumps({"episodes": {
            "s1-01": {"videoId": "s1aaaaaaa01"}, "s1-02": {"videoId": "s1aaaaaaa02"},
            "s2-01": {"videoId": "s2bbbbbbb01"}, "s2-02": {"videoId": "OLDfilm_002"},
            "s2-03": {"videoId": "s2bbbbbbb03"}}}), encoding="utf-8")
        r = run("build", man, "--out", out, "--state", state, *extra)
        self.assertEqual(r.returncode, code, r.stderr)
        return out, r

    def test_an_episode_without_a_film(self):
        out = self.out("site-l1")
        (out / "posters").mkdir(parents=True)                    # its older film's poster, from an earlier build
        (out / "posters" / "s2-02.jpg").write_bytes(b"old")
        man = self.root / "site-l1.json"
        self.write_manifest(self.listed_manifest(), man)
        built, r = self.build_listed("site-l0")
        r = run("build", man, "--out", out, "--state", self.root / "listed.state.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("removed 1 stale file: posters/s2-02.jpg", r.stdout)
        self.assertIn("listed without a film: s2-02, s2-04, s2-05", r.stdout)
        note = ("note: no film in the manifest, so shown as coming soon and the video id the state records "
                "is left off the page: s2-02")
        self.assertIn(note, r.stdout.splitlines())
        eps = {e["key"]: e for e in self.data(out)["tracks"][1]["episodes"]}
        self.assertEqual(eps["s2-02"], {
            "key": "s2-02", "n": 2, "title": "影片標題 2", "seconds": None, "videoId": None, "poster": None,
            "transcript": None, "captions": None, "noFilm": True, "summary": "第二支的一句話。",
            "subtitles": {"en": {"title": "Film title 2", "transcript": None, "captions": None}}})
        self.assertNotIn("noFilm", eps["s2-01"])
        self.assertEqual(run("check", out).returncode, 0)
        # the recorded id stays off the page in every mode; the state file is not written
        before = (self.root / "listed.state.json").read_bytes()
        shas = json.loads(before)
        shas["episodes"]["s2-02"]["sha256"] = "0" * 64
        only = self.root / "listed-sha.state.json"
        only.write_text(json.dumps(shas), encoding="utf-8")
        out2 = self.out("site-l2")
        r = run("build", man, "--out", out2, "--state", only, "--only-current")
        self.assertIn(note, r.stdout.splitlines())
        self.assertNotIn("--only-current: s2-02", r.stdout)
        for page in (self.page(out), self.page(out2), self.page(built)):
            self.assertNotIn("OLDfilm_002", page)
        self.assertEqual((self.root / "listed.state.json").read_bytes(), before)
        # --keep and --strict refuse it
        r = self.build_listed("site-l3", "--keep-from", built, "--keep", "s2-01,s2-02", code=1)[1]
        self.assertIn('--keep s2-02: the manifest lists it without a film (no "video")', r.stderr)
        self.assertNotIn("--keep s2-01", r.stderr)
        r = self.build_listed("site-l3", "--strict", code=1)[1]
        self.assertIn("(--strict): s2-02, s2-04, s2-05", r.stderr)
        # a kept episode with a film keeps the manifest's summary
        out = self.build_listed("site-l4", "--keep-from", built, "--keep", "s2-01")[0]
        e = self.data(out)["tracks"][1]["episodes"][0]
        self.assertEqual((e["summary"], e["subtitles"]["en"]["summary"]), ("第一支的一句話。", "Film one in a line."))

    @unittest.skipUnless(shutil.which("node"), "node runs the page script")
    def test_listed_page_in_a_browser_stand_in(self):
        out, _ = self.build_listed("site-l5")
        self.assertNotIn("%%", self.page(out))
        v = self.visit(out, hash="#s2-02")
        self.assertEqual(v["meta"], "5 集 · 已上線 2 集，共 0 分鐘")
        self.assertEqual(v["rows"], [["第 1 部分 · 3 集", "甲部"], "s2-01", "s2-02", "s2-03",
                                     ["第 2 部分 · 2 集", "乙部"], "s2-04", "s2-05"])
        self.assertEqual((v["current"], v["slate"], v["summary"], v["links"]),
                         ("s2-02", "第2集：影片標題 2，即將上線", "第二支的一句話。", []))
        self.assertEqual(v["tiles"][1], {"tag": "BUTTON", "soon": True, "name": "第2集：影片標題 2，即將上線",
                                         "slate": "02影片標題 2", "img": False, "chip": "即將上線", "sum": "第二支的一句話。"})
        self.assertEqual((v["tiles"][0]["slate"], v["tiles"][0]["img"], v["tiles"][0]["chip"]), (None, True, "0:04"))
        # next and previous go from one playable film to the next, over the headings and the others
        self.assertEqual(self.visit(out, hash="#s2-02", actions=[{"press": "next"}])["current"], "s2-03")
        self.assertEqual(self.visit(out, hash="#s2-02", actions=[{"press": "prev"}])["current"], "s2-01")
        self.assertEqual(self.visit(out, hash="#s2-03", actions=[{"press": "next"}])["current"], "s2-03")
        self.assertEqual(self.visit(out, hash="#s2-05", actions=[{"press": "prev"}])["current"], "s2-03")
        # opening a coming-soon tile while a film plays shows its card and no player
        v = self.visit(out, hash="#s2-01", actions=[{"play": True}, {"card": "s2-04"}])
        self.assertEqual((v["current"], v["iframe"], v["slate"], v["summary"]), ("s2-04", None, "第4集：影片標題 4，即將上線", None))
        # the subtitle language: its titles, summaries and part names, the track's own where it has none
        v = self.visit(out, hash="#s2-01", actions=[{"cc": "en"}])
        self.assertEqual((v["meta"], v["summary"]), ("5 episodes · 2 online, 0 min", "Film one in a line."))
        self.assertEqual([r for r in v["rows"] if isinstance(r, list)],
                         [["Part 1 · 3 episodes", "Part one"], ["Part 2 · 2 episodes", "乙部"]])
        v = self.visit(out, hash="#s2-02", actions=[{"cc": "en"}])
        self.assertEqual((v["slate"], v["summary"]), ("Episode 2: Film title 2, Coming soon", "第二支的一句話。"))
        # season 1, on the same page, has none of it
        v = self.visit(out)
        self.assertEqual((v["track"], v["meta"], v["rows"], v["summary"]), ("s1", "2 集 · 共 0 分鐘", ["s1-01", "s1-02"], None))
        # nothing online yet, and one film only
        m = self.listed_manifest()
        for e in m["tracks"][1]["episodes"]:
            e.pop("video", None)
        v = self.visit(self.build_listed("site-l6", m=m)[0], hash="#s2-01")
        self.assertEqual((v["meta"], v["current"]), ("5 集 · 即將上線", "s2-01"))
        m["tracks"][1].update(episodes=m["tracks"][1]["episodes"][:1], parts=[{"from": 1, "title": "甲部"}])
        v = self.visit(self.build_listed("site-l7", m=m)[0], hash="#s2-01", actions=[{"cc": "en"}])
        self.assertEqual((v["meta"], v["rows"][0]), ("1 episode · coming soon", ["Part 1 · 1 episode", "甲部"]))

    def test_parts_and_summaries_errors_and_check(self):
        m = self.listed_manifest()
        s2 = m["tracks"][1]
        s2["parts"] = [{"from": 3, "title": "丙"}, {"from": 1, "title": "甲"}, {"from": 9, "title": "壬"},
                       {"from": 4, "title": " "}, {"from": 5, "title": "戊", "subtitles": {"ja": {"title": "x"}, "en": {}}}, "x"]
        s2["episodes"][0]["summary"] = 3
        s2["episodes"][1]["subtitles"]["en"]["summary"] = ""
        m["tracks"][0]["parts"] = {"from": 1}
        r = self.build_listed("site-l8", m=m, code=1)[1]
        for text in ('track s1: parts must be a list such as [{"from": 1, "title": "…"}]',
                     "track s2: parts[1]: from 1 must come after the part before it",
                     "track s2: parts[2]: from must be the number of one of the track's episodes (got 9)",
                     "track s2: parts[3]: title must be text",
                     "track s2: parts[4]: subtitles 'ja' is not in track s2's subtitles (en)",
                     "track s2: parts[4]: subtitles en title must be text", "track s2: parts[5]: not an object",
                     "s2-01: summary must be text", "s2-02: subtitles en summary must be text"):
            self.assertIn("error: " + text, r.stderr.splitlines())
        out, _ = self.build_listed("site-l9")
        page = self.page(out)
        data = json.loads(DATA_TAG.search(page).group(1))
        eps = data["tracks"][1]["episodes"]
        eps[1]["videoId"] = "OLDfilm_002"
        eps[3]["noFilm"] = 1
        eps[0]["summary"] = ""
        eps[0]["subtitles"]["en"]["summary"] = 1
        data["tracks"][1]["parts"] = [{"from": 4, "title": "乙"}, {"from": 1, "title": "甲"}, {"from": 5}]
        (out / "index.html").write_text(DATA_TAG.sub(lambda mo: mo.group(0).replace(mo.group(1), psite.payload(data)), page),
                                        encoding="utf-8")
        r = run("check", out)
        self.assertEqual(r.returncode, 1)
        for text in ("s2-02: listed without a film but has videoId", "s2-04: noFilm is not true", "s2-01: summary is not text",
                     "s2-01: subtitles en: summary is not text", "track s2: a part has no title",
                     "track s2: part '甲' does not start at an episode after the part before it"):
            self.assertIn("  - data: " + text, r.stderr.splitlines())

    # ---------------------------------------------------------------- --keep-from: an old video stays on the page

    def remade_manifest(self):
        """The subtitles course after zh-01 and zh-02 were remade locally: a longer film, new text, and
        zh-01's captions gone. Only zh-02's remake is published."""
        s = self.src
        remake = s / "remake_secret.mp4"
        if not remake.exists():
            make_video(remake, 240, seconds=8)
        (s / "remake_transcript_secret.txt").write_text("新的逐字稿。\n", encoding="utf-8")
        (s / "remake_en_secret.txt").write_text("A new English transcript.\n", encoding="utf-8")
        m = self.subs_manifest()
        zh1, zh2 = m["tracks"][0]["episodes"]
        zh1.update(title="重做的第一集", video=str(remake), transcript=str(s / "remake_transcript_secret.txt"),
                   captions=str(s / "gone_secret.srt"))
        zh1["subtitles"]["en"].update(title="Remade one", transcript=str(s / "remake_en_secret.txt"))
        zh2["video"] = str(remake)
        return m

    def keep_build(self, out, old, *keep, manifest=None, extra=()):
        man = self.root / f"{out.name}.json"
        self.write_manifest(manifest or self.remade_manifest(), man)
        args = ["--keep-from", old] if old is not None else []
        for k in keep:
            args += ["--keep", k]
        return run("build", man, "--out", out, "--state", self.state, *args, *extra)

    def snapshot(self, d):
        return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}

    def test_keep_from_freezes_the_kept_episode(self):
        old = self.out("site-k1-old")
        self.build_subs(old)
        before = self.snapshot(old)
        new = self.out("site-k1-new")
        r = self.keep_build(new, old, "zh-01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"kept as built in {old.resolve()}: zh-01 (length, poster and text from there; "
                      "local files not read)", r.stdout)
        self.assertEqual(self.snapshot(old), before)             # the earlier build is only read
        o, n = self.data(old)["tracks"][0]["episodes"], self.data(new)["tracks"][0]["episodes"]
        # zh-01: the old video's length, poster and text, the manifest's titles, the state's id
        for f in ("seconds", "poster", "transcript", "captions", "videoId"):
            self.assertEqual(n[0][f], o[0][f], f)
        self.assertAlmostEqual(n[0]["seconds"], 4.0, delta=0.2)
        self.assertEqual(n[0]["title"], "重做的第一集")
        self.assertEqual(n[0]["subtitles"], {"en": {"title": "Remade one", "transcript": "text/zh-01.en.txt",
                                                    "captions": "text/zh-01.en.srt"}})
        for rel in ("posters/zh-01.jpg", "text/zh-01.txt", "text/zh-01.srt", "text/zh-01.en.txt", "text/zh-01.en.srt"):
            self.assertEqual((new / rel).read_bytes(), before[rel], rel)
        rec_old = json.loads(before["posters/posters.json"])
        rec_new = json.loads((new / "posters" / "posters.json").read_text(encoding="utf-8"))
        self.assertEqual(rec_new["zh-01"], rec_old["zh-01"])
        # zh-02 in the same run: built from its remade (8 s) film as usual, with a new poster
        self.assertAlmostEqual(n[1]["seconds"], 8.0, delta=0.2)
        self.assertNotEqual((new / "posters" / "zh-02.jpg").read_bytes(), before["posters/zh-02.jpg"])
        self.assertNotEqual(rec_new["zh-02"], rec_old["zh-02"])
        self.assertIn("posters made: 3", r.stdout)               # zh-02, en-01, en-02; not zh-01
        for needle in ("secret", str(self.src)):
            self.assertNotIn(needle, self.page(new))
        r = run("check", new)
        self.assertEqual(r.returncode, 0, r.stderr)
        # the same build without --keep shows the remake (and stops on its missing captions)
        r = run("build", self.root / "site-k1-new.json", "--out", self.out("site-k1-plain"), "--state", self.state)
        self.assertEqual(r.returncode, 1)
        self.assertIn("zh-01: captions not found", r.stderr)

    def test_keep_a_missing_film_under_strict(self):
        old = self.out("site-k2-old")
        self.build_ok(old)
        m = self.remade_manifest()
        en1 = m["tracks"][1]["episodes"][0]
        en1.update(video=str(self.src / "gone_secret.mp4"), transcript=str(self.src / "gone_secret.txt"))
        state = self.root / "all-ids.state.json"
        state.write_text(json.dumps({"episodes": {
            "zh-01": {"videoId": "abc123XYZ_-"}, "zh-02": {"videoId": "def456uvw-_"},
            "en-01": {"videoId": "ghi789RST__"}, "en-02": {"videoId": "jkl012MNO__"}}}), encoding="utf-8")
        new = self.out("site-k2-new")
        man = self.root / "site-k2.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", new, "--state", state, "--strict",
                "--keep-from", old, "--keep", "en-01,zh-01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(": en-01, zh-01 (length", r.stdout)
        e = self.data(new)["tracks"][1]["episodes"][0]
        self.assertEqual((e["transcript"], e["poster"], e["videoId"]), ("text/en-01.txt", "posters/en-01.jpg", "ghi789RST__"))
        self.assertEqual((new / "text" / "en-01.txt").read_bytes(), (old / "text" / "en-01.txt").read_bytes())
        # the old page had no subtitles; the track has them now: the kept episode lists none
        self.assertEqual(self.data(new)["tracks"][0]["episodes"][0]["subtitles"], {})
        self.assertFalse((new / "text" / "zh-01.en.txt").exists())
        self.assertEqual(run("check", new).returncode, 0)

    def test_keep_in_place_keeps_the_files(self):
        site = self.out("site-k3")
        self.build_subs(site)
        before = self.snapshot(site)
        for _ in range(2):                                       # a second run changes nothing more
            r = self.keep_build(site, site, "zh-01")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("removed", r.stdout)
            for rel in ("posters/zh-01.jpg", "text/zh-01.txt", "text/zh-01.srt", "text/zh-01.en.txt", "text/zh-01.en.srt"):
                self.assertEqual((site / rel).read_bytes(), before[rel], rel)
            rec = json.loads((site / "posters" / "posters.json").read_text(encoding="utf-8"))
            self.assertEqual(rec["zh-01"], json.loads(before["posters/posters.json"])["zh-01"])
            e = self.data(site)["tracks"][0]["episodes"][0]
            self.assertAlmostEqual(e["seconds"], 4.0, delta=0.2)
            self.assertEqual(e["title"], "重做的第一集")
            self.assertEqual(run("check", site).returncode, 0)
        # a later normal build (the remake published) takes it from the local film again
        m = self.remade_manifest()
        del m["tracks"][0]["episodes"][0]["captions"]
        man = self.root / "site-k3-after.json"
        self.write_manifest(m, man)
        r = run("build", man, "--out", site, "--state", self.state)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("removed 1 stale file: text/zh-01.srt", r.stdout)
        self.assertAlmostEqual(self.data(site)["tracks"][0]["episodes"][0]["seconds"], 8.0, delta=0.2)
        self.assertNotEqual((site / "posters" / "zh-01.jpg").read_bytes(), before["posters/zh-01.jpg"])

    def test_keep_refusals_write_nothing(self):
        old = self.out("site-k4-old")
        self.build_subs(old)
        small = self.subs_manifest()
        small["tracks"][1]["episodes"] = small["tracks"][1]["episodes"][:1]   # no en-02 on this page
        man = self.root / "site-k4-small.json"
        self.write_manifest(small, man)
        self.assertEqual(run("build", man, "--out", old, "--state", self.state).returncode, 0)
        empty = self.out("site-k4-empty")
        empty.mkdir()
        nodata = self.out("site-k4-nodata")
        nodata.mkdir()
        (nodata / "index.html").write_text("<html><body>old page</body></html>", encoding="utf-8")
        broken = self.out("site-k4-broken")
        shutil.copytree(old, broken)
        (broken / "text" / "zh-01.en.txt").unlink()
        renamed = self.out("site-k4-renamed")
        shutil.copytree(old, renamed)
        page = self.page(renamed)
        data = json.loads(DATA_TAG.search(page).group(1))
        data["tracks"][0]["episodes"][0]["poster"] = "posters/zh-02.jpg"
        (renamed / "index.html").write_text(
            DATA_TAG.sub(lambda mo: mo.group(0).replace(mo.group(1), psite.payload(data)), page), encoding="utf-8")
        cases = [
            (None, ["zh-01"], "error: --keep needs --keep-from (the earlier build whose episodes it keeps)"),
            (old, [], "error: --keep-from needs --keep (the episode keys to take from it)"),
            (old, [" , "], "error: --keep names no episode key"),
            (old, ["zh-01,zh-09"], "error: --keep zh-09: not an episode of the manifest"),
            (old, ["en-02"], f"error: --keep en-02: {old.resolve()}/index.html has no episode en-02"),
            (empty, ["zh-01"], f"error: --keep-from {empty.resolve()}: cannot read index.html (No such file or directory)"),
            (nodata, ["zh-01"], f'error: --keep-from {nodata.resolve()}: index.html has no <script id="course-data"> data'),
            (broken, ["zh-01"], f"error: --keep zh-01: text/zh-01.en.txt is missing or empty in {broken.resolve()}"),
            (renamed, ["zh-01"], f"error: --keep zh-01: poster in {renamed.resolve()}/index.html is "
                                 "'posters/zh-02.jpg', not 'posters/zh-01.jpg'"),
        ]
        for src, keep, message in cases:
            with self.subTest(message=message):
                new = self.out("site-k4-new")
                if src is None:
                    r = self.keep_build(new, None, *keep)
                elif keep:
                    r = self.keep_build(new, src, *keep)
                else:
                    r = run("build", self.manifest, "--out", new, "--state", self.state, "--keep-from", src)
                self.assertEqual(r.returncode, 1)
                self.assertIn(message, r.stderr.splitlines())
                self.assertFalse(new.exists())
        # an in-place rebuild that is refused leaves the folder as it was
        before = self.snapshot(broken)
        r = self.keep_build(broken, broken, "zh-01")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.snapshot(broken), before)
        # without --keep the build is the one it always was
        out = self.out("site-k4-golden")
        self.build_ok(out)
        self.assertEqual(self.page(out), (HERE / "golden" / "plain.html").read_text(encoding="utf-8"))

    # ---------------------------------------------------------------- --only-current

    def test_only_current_hides_uploads_of_an_older_film(self):
        sha = [hashlib.sha256(f.read_bytes()).hexdigest() for f in self.films]
        state = self.root / "days.state.json"
        state.write_text(json.dumps({"episodes": {
            "zh-01": {"videoId": "abc123XYZ_-", "sha256": sha[0]},
            "zh-02": {"videoId": "def456uvw-_", "sha256": "0" * 64},      # the film moved on
            "en-01": {"videoId": "ghi789RST__"}}}), encoding="utf-8")     # no checksum; en-02 has no upload
        before = state.read_bytes()
        out = self.out("site-current")
        r = self.build_ok(out, "--state", state, "--only-current")
        ids = {e["key"]: e["videoId"] for t in self.data(out)["tracks"] for e in t["episodes"]}
        self.assertEqual(ids, {"zh-01": "abc123XYZ_-", "zh-02": None, "en-01": None, "en-02": None})
        self.assertIn("zh-02 is shown as coming soon, the film has changed since its upload", r.stdout)
        self.assertIn("en-01 is shown as coming soon, its upload has no recorded checksum", r.stdout)
        self.assertNotIn("def456uvw-_", self.page(out))
        self.assertEqual(state.read_bytes(), before)
        self.assertEqual(run("check", out).returncode, 0)
        r = run("build", self.manifest, "--out", self.out("site-current-2"), "--state", state, "--only-current", "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no video id yet (--strict): zh-02, en-01, en-02", r.stderr)
        # an episode kept from an earlier build shows its old video on purpose
        plain, kept = self.out("site-current-3"), self.out("site-current-4")
        self.build_ok(plain, "--state", state)
        self.build_ok(kept, "--state", state, "--only-current", "--keep-from", plain, "--keep", "zh-02")
        self.assertEqual(self.data(kept)["tracks"][0]["episodes"][1]["videoId"], "def456uvw-_")

    # ---------------------------------------------------------------- serve

    def test_serve_refuses_a_port_that_answers(self):
        out = self.out("site-port")
        self.build_ok(out, "--no-posters")
        tried = 0
        for family, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET, ""), (socket.AF_INET6, "::1")):
            with self.subTest(host=host), socket.socket(family) as other:
                try:
                    other.bind((host, 0))
                except OSError:
                    continue                                             # no IPv6 here
                other.listen()
                tried += 1
                port = other.getsockname()[1]
                r = subprocess.run([sys.executable, str(SCRIPT), "serve", str(out), "--port", str(port)],
                                   capture_output=True, text=True, timeout=20)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(f"port {port} ", r.stderr)
                self.assertIn("pick another with --port", r.stderr)
        self.assertGreaterEqual(tried, 2)
        self.assertIsNone(psite.port_in_use(port))                       # free again

    def test_serve_password_gate(self):
        out = self.out("site-j")
        self.build_ok(out, "--no-posters")
        srv = psite.make_server(out, 0, "pässword")
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{port}/"
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(base, timeout=5)
            cm.exception.close()
            self.assertEqual(cm.exception.code, 401)
            self.assertTrue(cm.exception.headers["WWW-Authenticate"].startswith("Basic"))

            def get(path, pw):
                req = urllib.request.Request(base + path)
                req.add_header("Authorization", "Basic " + base64.b64encode(f"anyone:{pw}".encode()).decode())
                return urllib.request.urlopen(req, timeout=5)
            with self.assertRaises(urllib.error.HTTPError) as cm:
                get("", "wrong")
            cm.exception.close()
            self.assertEqual(cm.exception.code, 401)
            with get("", "pässword") as r:
                self.assertEqual(r.status, 200)
                self.assertIn("course-data", r.read().decode("utf-8"))
            with get("text/zh-01.txt", "pässword") as r:
                self.assertEqual(r.headers["Content-Type"], "text/plain; charset=utf-8")
            with self.assertRaises(urllib.error.HTTPError) as cm:
                get("text/", "pässword")
            cm.exception.close()
            self.assertEqual(cm.exception.code, 404)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
