"""Offline tests for the Studio route: studio_record.py, studio_tracks.py and studio_lib.js.

Run: python3 tests/test_studio_record.py
No network and no browser: studio_lib.js is only loaded, and its refusals and runner tried with a
stand-in page. Its clicks can be checked only in YouTube Studio itself.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import studio_tracks  # noqa: E402
import yt  # noqa: E402

OLD1, NEW1, NEW2, OLDER1 = "old_video01", "new_video01", "new_video02", "older_vid01"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Record(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="studio-test-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        for name in ("1.mp4", "2.mp4", "1.zh.srt", "2.zh.srt", "1.en.srt"):
            (self.tmp / name).write_bytes(name.encode() * 50)
        self.manifest = self.tmp / "demo.json"
        self.manifest.write_text(json.dumps({"slug": "demo", "tracks": [{
            "key": "s1", "lang": "zh-TW", "course_title": "Demo", "episode_label": "{n}",
            "yt_title": "{course} {label} {title}", "playlist_title": "Demo", "caption_name": "中文",
            "subtitles": [{"lang": "en", "caption_name": "English"}],
            "episodes": [
                {"n": 1, "title": "One", "video": "1.mp4", "captions": "1.zh.srt",
                 "subtitles": {"en": {"title": "One", "captions": "1.en.srt"}}},
                {"n": 2, "title": "Two", "video": "2.mp4", "captions": "2.zh.srt"},
                {"n": 3, "title": "Three"}]}]}), encoding="utf-8")
        self.state_path = self.tmp / "demo.state.json"
        self.state_path.write_text(json.dumps({
            "channel": {"id": "c"}, "playlists": {"s1": "p"},
            "episodes": {"s1-01": {
                "videoId": OLD1, "bytes": 1, "sha256": "x", "mtime": 1.0, "privacy": "unlisted",
                "captionId": "api-track", "playlistItemId": "item1", "uploadUrl": "left over",
                "previous": [{"videoId": OLDER1, "replacedAt": "t"}]}}}), encoding="utf-8")

    def run_it(self, *extra, code: int = 0) -> str:
        env = {**os.environ, "HOME": str(self.tmp)}
        r = subprocess.run([sys.executable, str(SCRIPTS / "studio_record.py"), str(self.manifest),
                            *map(str, extra)], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def ids(self, **ids) -> Path:
        path = self.tmp / "ids.json"
        path.write_text(json.dumps({k.replace("_", "-"): v for k, v in ids.items()}))
        return path

    def episodes(self) -> dict:
        return json.loads(self.state_path.read_text(encoding="utf-8"))["episodes"]

    def backups(self) -> list[Path]:
        return sorted(self.tmp.glob("demo.state.before-studio-*.json"))

    def unchanged(self, *args, code: int = 0) -> str:
        before, saved = self.state_path.read_bytes(), self.backups()
        out = self.run_it(*args, code=code)
        self.assertEqual(self.state_path.read_bytes(), before)
        self.assertEqual(self.backups(), saved)
        return out

    def test_record(self):
        first = self.state_path.read_bytes()
        ids = self.ids(s1_01=NEW1, s1_02=NEW2)
        self.run_it(ids)
        one, two = self.episodes()["s1-01"], self.episodes()["s1-02"]
        film = self.tmp / "1.mp4"
        self.assertEqual((one["videoId"], one["bytes"], one["sha256"], one["mtime"], one["privacy"]),
                         (NEW1, film.stat().st_size, sha(film), film.stat().st_mtime, "unlisted"))
        self.assertEqual([p["videoId"] for p in one["previous"]], [OLDER1, OLD1])
        self.assertEqual(one["previous"][1]["playlistItemId"], "item1")
        self.assertTrue(one["previous"][1]["replacedAt"])
        for key in ("captionId", "playlistItemId", "uploadUrl"):
            self.assertNotIn(key, one)
        self.assertEqual((two["videoId"], two["previous"]), (NEW2, []))
        self.assertEqual([b.read_bytes() for b in self.backups()], [first])
        self.assertIn("Nothing to change", self.unchanged(ids))

    def test_captions(self):
        ids = self.ids(s1_01=NEW1, s1_02=NEW2)
        self.run_it(ids)
        self.run_it(ids, "--captions")
        self.assertEqual(len(self.backups()), 2)
        one, two = self.episodes()["s1-01"], self.episodes()["s1-02"]
        self.assertEqual((one["captionId"], one["captionSha256"]),
                         ("studio", sha(self.tmp / "1.zh.srt")))
        self.assertEqual(one["subtitles"], {"en": {"captionId": "studio",
                                                   "captionSha256": sha(self.tmp / "1.en.srt")}})
        self.assertEqual(two["captionId"], "studio")
        self.assertNotIn("subtitles", two)
        self.unchanged(ids, "--captions")

    def test_captions_keep_an_api_track(self):
        self.run_it(self.ids(s1_01=OLD1), "--captions")
        one = self.episodes()["s1-01"]
        self.assertEqual((one["videoId"], one["captionId"]), (OLD1, "api-track"))
        self.assertEqual(one["subtitles"]["en"]["captionId"], "studio")

    def test_removed(self):
        self.run_it(self.ids(s1_01=NEW1))
        self.run_it("--removed", OLD1)
        one = self.episodes()["s1-01"]
        self.assertEqual([p["videoId"] for p in one["previous"]], [OLDER1])
        self.assertEqual([p["videoId"] for p in one["removed"]], [OLD1])
        self.assertEqual(one["removed"][0]["removedVia"], "studio")
        self.assertTrue(one["removed"][0]["removedAt"] and one["removed"][0]["replacedAt"])
        self.unchanged("--removed", OLD1)
        self.run_it("--removed", OLDER1, OLD1)
        self.assertNotIn("previous", self.episodes()["s1-01"])
        self.assertEqual(len(self.episodes()["s1-01"]["removed"]), 2)

    def test_refusals_write_nothing(self):
        for ids, word in (({"s1_01": NEW1, "s1_09": NEW2}, "no such episode"),
                          ({"s1_03": NEW1}, "no film"),
                          ({"s1_01": "short"}, "not a video id"),
                          ({"s1_01": NEW1, "s1_02": NEW1}, "more than one episode"),
                          ({"s1_02": OLD1}, "already recorded"),
                          ({"s1_01": OLDER1}, "already recorded")):
            self.assertIn(word, self.unchanged(self.ids(**ids), code=2))
        self.assertIn("current video", self.unchanged("--removed", OLD1, code=2))
        self.assertIn("not under", self.unchanged("--removed", OLDER1, "unknown_id1", code=2))
        self.unchanged(code=2)
        self.unchanged("--removed", OLDER1, "--captions", code=2)

    def test_sync_takes_the_record_over(self):
        """yt.py has nothing left to do for a recorded film but its playlist entry."""
        self.run_it(self.ids(s1_01=NEW1, s1_02=NEW2), "--captions")
        course = yt.Course(self.manifest, allow_public=False)
        state = yt.State(course.state_path)
        args = type("Args", (), {"no_playlists": False, "no_captions": False})
        for key in ("s1-01", "s1-02"):
            e, rec = course.by_key[key], state.get(key)
            self.assertEqual(yt.assess(e, rec, None)[0], "up")
            self.assertEqual(yt.pending(e, rec, args), "  (playlist item to add)")
        self.assertEqual({t.action for t in yt.recaption_tracks(course, state, "s1-01,s1-02", None)},
                         {"unchanged"})


class Tracks(unittest.TestCase):
    def test_parse(self):
        page = ('x "playabilityStatus":{"status":"OK"} "isUnlisted":true "captionTracks":[{"name":'
                '{"runs":[{"text":"Eng"},{"text":"lish"}]},"languageCode":"en"},{"name":{"simpleText"'
                ':"中文"},"languageCode":"zh-TW","kind":"asr"}],"audioTracks":[]')
        self.assertEqual(studio_tracks.parse(page), ("OK", True, [
            ("en", "manual", "English"), ("zh-TW", "asr", "中文")]))
        self.assertEqual(studio_tracks.parse("nothing"), ("?", False, []))


LIB_CHECK = r"""
const lib = eval(require('fs').readFileSync(process.argv[1], 'utf8'));
const page = {__ai: lib};                       // any call to the browser would throw
(async () => {
  const id = 'old_video01', out = {};
  out.functions = Object.keys(lib).filter(k => typeof lib[k] === 'function');
  out.words = Object.values(lib.T).every(v => typeof v === 'string' && v);
  out.del = [await lib.del(page, id, 'T', [id]), await lib.del(page, id, '', ['x']),
             await lib.del(page, id, 'T', []), await lib.del(page, id, 'T'),
             await lib.del(page, 'x', 'T', ['x'])];
  out.channel = [(await lib.list(page)).stop, (await lib.up(Object.assign(page, {locator: () => ({}),
                 on: () => {}}), {title: 'T'})).stop];
  const seen = [];
  const fn = async (p, n) => { seen.push(n); if (n === 3) throw new Error('boom'); return {n, ok: n < 3}; };
  out.started = [lib.run(page, fn, [1, 2, 3, 4]), lib.run(page, fn, [9]), page.__aiBusy];
  while (page.__aiBusy) await new Promise(r => setTimeout(r, 5));
  Object.assign(out, {seen, res: page.__aiRes, log: page.__aiLog});
  console.log(JSON.stringify(out));
})();
"""


@unittest.skipUnless(shutil.which("node"), "node loads the browser library")
class Library(unittest.TestCase):
    def test_loads_refuses_and_runs(self):
        r = subprocess.run(["node", "-e", LIB_CHECK, str(SCRIPTS / "studio_lib.js")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        for name in ("up", "setLang", "cap", "del", "plTidy", "list", "run"):
            self.assertIn(name, out["functions"])
        self.assertTrue(out["words"])
        for answer in out["del"]:
            self.assertFalse(answer["ok"])
            self.assertIn("refused", answer["stop"])
        for stop in out["channel"]:
            self.assertIn("__aiChannel", stop)
        self.assertEqual(out["started"], ["started", "busy: nothing started", True])
        self.assertEqual(out["seen"], [1, 2, 3], "stops at the first failure")
        self.assertIn("boom", out["res"][-1]["stop"])
        self.assertIn("STOP", out["log"][-1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
