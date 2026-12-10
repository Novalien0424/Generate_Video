"""site.py: build, check, strict, stale clean-up, escaping, no local paths, serve gate (offline; needs ffmpeg).

Run: python3 skills/publish-course/tests/test_site.py   (set TMPDIR to keep the scratch elsewhere)
"""
import base64
import importlib.util
import json
import os
import re
import shutil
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


def make_video(path, hue):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"testsrc=duration=4:size=320x180:rate=10,hue=h={hue}", "-c:v", "mpeg4", "-q:v", "5",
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

    # ---------------------------------------------------------------- serve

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
