"""deploy.py verify against a page served on 127.0.0.1 with site.py's password gate (offline: no
server, no ssh). Covers a course whose two tracks are seasons of one language.

Run: python3 skills/publish-course/tests/test_deploy.py
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
_spec = importlib.util.spec_from_file_location("publish_site", SCRIPTS / "site.py")
psite = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(psite)

PASSWORD = "seasons-pässword"


def episode(key, n, vid):
    return {"key": key, "n": n, "title": f"{key} title", "seconds": 60.0, "videoId": vid,
            "poster": f"posters/{key}.jpg", "transcript": f"text/{key}.txt", "captions": None,
            "subtitles": {"en": {"title": f"{key} en", "transcript": f"text/{key}.en.txt", "captions": None}}}


class VerifyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="deploy-test-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.site = self.root / "site"
        (self.site / "posters").mkdir(parents=True)
        (self.site / "text").mkdir()
        self.srv = psite.make_server(self.site, 0, PASSWORD)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.config = self.root / "deploy.json"
        self.config.write_text(json.dumps({"apps_root": "/nonexistent/apps", "sites": {"seasons": {
            "url": f"http://127.0.0.1:{self.srv.server_address[1]}/", "auth_user": "viewer",
            "password": PASSWORD}}}), encoding="utf-8")
        os.chmod(self.config, 0o600)

    def page(self, ids, no_film=()):
        tracks = []
        for key, label in (("s1", "第一季"), ("s2", "第二季")):
            eps = [episode(f"{key}-0{n}", n, ids.get(f"{key}-0{n}")) for n in (1, 2)]
            tracks.append({"key": key, "label": label, "lang": "zh-TW", "course_title": f"課程 {key}",
                           "tagline": None, "episode_label": "第{n}集", "caption_label": "中文",
                           "subtitles": [{"lang": "en", "label": "English", "course_title": None,
                                          "tagline": None, "episode_label": "Episode {n}"}],
                           "episodes": eps})
            for e in eps:
                if e["key"] in no_film:
                    e.update(noFilm=True, seconds=None, poster=None, transcript=None, subtitles={})
                    continue
                (self.site / e["poster"]).write_bytes(b"\xff\xd8poster")
                (self.site / e["transcript"]).write_text("逐字稿", encoding="utf-8")
                (self.site / e["subtitles"]["en"]["transcript"]).write_text("text", encoding="utf-8")
        data = {"slug": "seasons", "track_switch": {"zh": "季別", "en": "Season"}, "tracks": tracks}
        (self.site / "index.html").write_text(
            '<!DOCTYPE html><script id="course-data" type="application/json">' + psite.payload(data)
            + "</script>", encoding="utf-8")

    def verify(self, *extra):
        env = {**os.environ, "PUBLISH_COURSE_CONFIG": str(self.config)}
        return subprocess.run([sys.executable, str(SCRIPTS / "deploy.py"), "verify", "seasons", *extra],
                              capture_output=True, text=True, env=env, timeout=60)

    def test_two_seasons_of_one_language(self):
        ids = {"s1-01": "s1aaaaaaa01", "s1-02": "s1aaaaaaa02", "s2-01": "s2bbbbbbb01", "s2-02": "s2bbbbbbb02"}
        self.page(ids)
        state = self.root / "course.state.json"
        state.write_text(json.dumps({"episodes": {k: {"videoId": v} for k, v in ids.items()}}), encoding="utf-8")
        r = self.verify("--state", state)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok    every episode has a video id (4 of 4)  (s1 2 of 2; s2 2 of 2)", r.stdout)
        self.assertIn("ok    page ids equal the upload record  (4 on page, 4 recorded)", r.stdout)
        for kind in ("poster", "transcript", "subtitle transcript"):
            self.assertIn(f"ok    {kind} file: 401 without, 200 with the password  (401/200)", r.stdout)
        self.assertIn("verify: all passed", r.stdout)
        self.assertNotIn(PASSWORD, r.stdout + r.stderr)

    def test_an_episode_without_a_film_may_keep_an_older_id_in_the_state(self):
        ids = {"s1-01": "s1aaaaaaa01", "s1-02": "s1aaaaaaa02", "s2-01": "s2bbbbbbb01"}
        self.page(ids, no_film=("s2-02",))
        state = self.root / "course.state.json"
        state.write_text(json.dumps({"episodes": {k: {"videoId": v} for k, v in
                                                  {**ids, "s2-02": "OLDfilm_002"}.items()}}), encoding="utf-8")
        r = self.verify("--state", state)
        self.assertIn("ok    page ids equal the upload record  (3 on page, 3 recorded; "
                      "1 more recorded for episodes listed without a film)", r.stdout)
        # still reported as having no video, with the reason
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL  every episode has a video id (3 of 4)  (s1 2 of 2; s2 1 of 2; 1 listed without a film)", r.stdout)
        self.assertIn("verify: 1 failed", r.stdout)
        # an id missing for any other reason is still a mismatch
        self.page({k: v for k, v in ids.items() if k != "s1-02"}, no_film=("s2-02",))
        self.assertIn("FAIL  page ids equal the upload record  (2 on page, 3 recorded", self.verify("--state", state).stdout)

    def test_a_season_with_a_missing_id_fails(self):
        self.page({"s1-01": "s1aaaaaaa01", "s1-02": "s1aaaaaaa02", "s2-01": "s2bbbbbbb01"})
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL  every episode has a video id (3 of 4)  (s1 2 of 2; s2 1 of 2)", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
