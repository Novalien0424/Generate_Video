"""Offline tests for yt.py against a mock YouTube on 127.0.0.1 (no network, temp HOME).

Run: python3 tests/test_yt.py
"""

from __future__ import annotations

import contextlib
import errno
import hashlib
import io
import json
import os
import random
import signal
import stat
import subprocess
import sys
import tempfile
import unicodedata
import unittest
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from unittest import mock as umock
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
YT = HERE.parent / "scripts" / "yt.py"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(YT.parent))
import mock_youtube as mk  # noqa: E402
import yt  # noqa: E402

CHUNK = 256 * 1024


def sha(path_or_bytes) -> str:
    data = path_or_bytes if isinstance(path_or_bytes, (bytes, bytearray)) else Path(path_or_bytes).read_bytes()
    return hashlib.sha256(data).hexdigest()


def today() -> str:
    return datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()


class Base(unittest.TestCase):
    extra_secrets: tuple[str, ...] = ()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="yt-test-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.media = self.tmp / "media"
        self.media.mkdir()
        self.mock = mk.MockYouTube().start()
        self.addCleanup(self.mock.stop)

    # -- helpers

    def env(self) -> dict:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["HOME"] = str(self.home)
        return env

    def argv(self, *extra) -> list[str]:
        base = self.mock.base
        return [sys.executable, "-u", str(YT), "--api-base", f"{base}/youtube/v3",
                "--upload-base", f"{base}/upload/youtube/v3", "--token-uri", f"{base}/token",
                "--chunk-kb", str(CHUNK // 1024), "--retry-wait", "0.01", *extra]

    def no_secrets(self, text: str) -> None:
        for value in mk.SECRETS + self.extra_secrets:
            self.assertNotIn(value, text)
        self.assertNotIn("Bearer ya29", text)

    def run_yt(self, *extra, code: int | None = 0) -> subprocess.CompletedProcess:
        proc = subprocess.run(self.argv(*extra), capture_output=True, text=True, env=self.env(),
                              timeout=120)
        out = proc.stdout + proc.stderr
        self.no_secrets(out)
        self.assertNotIn("Traceback", out)
        if code is not None:
            self.assertEqual(proc.returncode, code, out)
        return proc

    def write_token(self, expires_in: float = 3600, refresh: str = mk.REFRESH_TOKEN) -> Path:
        folder = self.home / ".config" / "publish-course"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "token.json"
        path.write_text(json.dumps({
            "access_token": mk.ACCESS_TOKEN, "refresh_token": refresh,
            "expiry": __import__("time").time() + expires_in, "client_id": "mock-client.apps",
            "client_secret": mk.CLIENT_SECRET}))
        os.chmod(path, 0o600)
        return path

    def make_file(self, name: str, size: int, seed: int) -> Path:
        path = self.media / name
        path.write_bytes(random.Random(seed).randbytes(size))
        return path

    def make_srt(self, name: str, text: str) -> Path:
        path = self.media / name
        path.write_text(f"1\n00:00:00,000 --> 00:00:02,000\n{text}\n", encoding="utf-8")
        return path

    def track(self, key: str, lang: str, episodes: list[dict], **over) -> dict:
        data = {"key": key, "label": key, "lang": lang,
                "course_title": "雲端產品是怎麼跑起來的" if key == "zh" else "How cloud products run",
                "episode_label": "第{n}集" if key == "zh" else "Episode {n}",
                "yt_title": "{course}｜{label} {title}",
                "description": "{course} {label}: {title} (n={n})",
                "playlist_title": f"Course ({key})", "caption_name": "中文" if key == "zh" else "English",
                "poster_at": 3.0, "episodes": episodes}
        data.update(over)
        return data

    def manifest(self, tracks: list[dict], **over) -> Path:
        data = {"slug": "test-course", "privacy": "unlisted", "category": "27", "tracks": tracks,
                "page_builder_key": "ignored"}
        data.update(over)
        path = self.tmp / "course.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        return path

    def state(self, manifest: Path) -> dict:
        return json.loads(manifest.with_name("course.state.json").read_text(encoding="utf-8"))

    def one_track(self, n: int = 2, size: int = 600_000, captions: bool = True) -> Path:
        eps = []
        for i in range(1, n + 1):
            ep = {"n": i, "title": f"Lesson {i}",
                  "video": str(self.make_file(f"zh{i}.mp4", size + i, seed=i))}
            if captions:
                ep["captions"] = str(self.make_srt(f"zh{i}.srt", f"字幕 {i}"))
            eps.append(ep)
        return self.manifest([self.track("zh", "zh-TW", eps)])


class TestSync(Base):
    def test_two_tracks_upload_once_then_nothing(self):
        files = {
            "zh-01": self.make_file("zh1.mp4", 600_000, 1), "zh-02": self.make_file("zh2.mp4", 530_001, 2),
            "en-01": self.make_file("en1.mp4", 700_000, 3), "en-02": self.make_file("en2.mp4", CHUNK, 4)}
        srts = {k: self.make_srt(f"{k}.srt", f"line {k}") for k in ("zh-01", "zh-02", "en-01")}
        zh = self.track("zh", "zh-TW", [
            {"n": 2, "title": "第二課", "video": str(files["zh-02"]), "captions": str(srts["zh-02"])},
            {"n": 1, "title": "一個雲端產品，實際由什麼組成？", "video": str(files["zh-01"]),
             "captions": str(srts["zh-01"]), "transcript": str(srts["zh-01"])}])
        en = self.track("en", "en", [
            {"n": 1, "title": "What is in a cloud product?", "video": str(files["en-01"]),
             "captions": str(srts["en-01"])},
            {"n": 2, "title": "Requests", "video": str(files["en-02"])}])
        manifest = self.manifest([zh, en])
        token = self.write_token(expires_in=60)     # under 5 minutes left: must refresh first
        self.mock.fail_chunk_once = 2               # one 503 in the middle of the first upload

        plan = self.run_yt("plan", str(manifest))
        self.assertEqual(self.mock.log, [], "plan must not call the API")
        self.assertIn("4 upload(s)", plan.stdout)
        self.assertIn("Fits in today's quota", plan.stdout)

        dry = self.run_yt("sync", str(manifest))
        self.assertIn("Dry run", dry.stdout)
        self.assertEqual(self.mock.log, [])

        first = self.run_yt("--verbose", "sync", str(manifest), "--yes")
        self.assertGreaterEqual(self.mock.refresh_count, 1)
        self.assertIn("-> 308", first.stderr)       # --verbose shows request lines and status
        self.assertIn(("PUT", "chunk", 503), self.mock.log)
        self.assertIn(("PUT", "status", 308), self.mock.log)
        self.assertEqual(len(self.mock.sessions), 4)
        st = self.state(manifest)
        self.assertEqual(st["channel"], {"id": "UCmockchannel", "title": "Mock Channel"})
        for key, path in files.items():
            rec = st["episodes"][key]
            video = self.mock.videos[rec["videoId"]]
            self.assertEqual(video["_sha256"], sha(path), key)
            self.assertEqual(rec["sha256"], sha(path))
            self.assertEqual(rec["bytes"], path.stat().st_size)
            self.assertEqual(rec["privacy"], "unlisted")
            self.assertNotIn("uploadUrl", rec)
            self.assertEqual(rec["previous"], [])
            self.assertIn("playlistItemId", rec)
            self.assertEqual("captionId" in rec, key in srts, key)
            session = video["_session"]
            self.assertEqual(session["params"]["part"], "snippet,status")
            self.assertEqual(session["params"]["notifySubscribers"], "false")
            self.assertEqual(session["mime"], "video/mp4")
            meta = session["meta"]
            self.assertEqual(meta["status"], {"privacyStatus": "unlisted",
                                              "selfDeclaredMadeForKids": False, "embeddable": True})
            lang = "zh-TW" if key.startswith("zh") else "en"
            self.assertEqual(meta["snippet"]["defaultLanguage"], lang)
            self.assertEqual(meta["snippet"]["defaultAudioLanguage"], lang)
            self.assertEqual(meta["snippet"]["categoryId"], "27")
        zh1 = self.mock.videos[st["episodes"]["zh-01"]["videoId"]]
        self.assertEqual(zh1["snippet"]["title"], "雲端產品是怎麼跑起來的｜第1集 一個雲端產品，實際由什麼組成？")
        self.assertEqual(zh1["snippet"]["description"],
                         "雲端產品是怎麼跑起來的 第1集: 一個雲端產品，實際由什麼組成？ (n=1)")
        # upload order follows the manifest; playlists follow episode order
        self.assertLess(st["episodes"]["zh-02"]["videoId"], st["episodes"]["en-01"]["videoId"])
        for tkey in ("zh", "en"):
            pl = self.mock.playlists[st["playlists"][tkey]]
            self.assertEqual(pl["status"], {"privacyStatus": "unlisted"})
            self.assertEqual([v for _, v in pl["items"]],
                             [st["episodes"][f"{tkey}-0{i}"]["videoId"] for i in (1, 2)])
        captions = {c["snippet"]["videoId"]: c for c in self.mock.captions.values()}
        self.assertEqual(len(captions), 3)
        for key, srt in srts.items():
            cap = captions[st["episodes"][key]["videoId"]]
            self.assertEqual(cap["data"], srt.read_bytes())
            self.assertEqual(cap["uploadType"], "multipart")
            self.assertEqual(cap["snippet"]["isDraft"], False)
            self.assertEqual(cap["snippet"]["language"], "zh-TW" if key.startswith("zh") else "en")
            self.assertEqual(cap["snippet"]["name"], "中文" if key.startswith("zh") else "English")
        # token and folder permissions, ledger
        self.assertEqual(stat.S_IMODE(token.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(token.parent.stat().st_mode), 0o700)
        ledger = json.loads((token.parent / "quota.json").read_text())[today()]
        self.assertEqual(ledger["uploads"], 4)
        self.assertEqual(ledger["units"], 1 + 4 + 2 * 50 + 4 * 50 + 3 * 400)
        self.assertEqual(ledger["calls"]["captions.insert"], {"count": 3, "units": 1200})
        self.assertIn('"captions.insert": {"count": 3, "units": 1200}',
                      (token.parent / "quota.json").read_text())

        calls = len(self.mock.log)
        second = self.run_yt("--verbose", "sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.log), calls, "second sync must not call the API")
        self.assertEqual(len(self.mock.sessions), 4)
        self.assertIn("0 uploaded", second.stdout)
        replan = self.run_yt("plan", str(manifest))
        self.assertIn("Nothing to do", replan.stdout)
        self.assertEqual(replan.stdout.count("already up"), 4)

    def test_interrupted_upload_resumes_from_the_right_byte(self):
        manifest = self.one_track(n=1, size=700_000, captions=False)
        video = Path(json.loads(manifest.read_text())["tracks"][0]["episodes"][0]["video"])
        self.write_token()
        self.mock.hang_chunk = 2
        proc = subprocess.Popen(self.argv("sync", str(manifest), "--yes"), env=self.env(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            self.assertTrue(self.mock.hanging.wait(30), "the second chunk never arrived")
            proc.send_signal(signal.SIGKILL)
            out, err = proc.communicate(timeout=30)
        finally:
            self.mock.release.set()
            if proc.poll() is None:
                proc.kill()
        self.no_secrets(out + err)
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertIn("uploadUrl", rec)
        self.assertNotIn("videoId", rec)
        (session,) = self.mock.sessions.values()
        self.assertEqual(len(session["data"]), CHUNK)

        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.sessions), 1, "the saved session must be resumed")
        self.assertEqual(bytes(session["data"]), video.read_bytes())
        self.assertEqual(sha(session["data"]), sha(video))
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertEqual(rec["videoId"], session["video"])
        self.assertNotIn("uploadUrl", rec)
        resumed = self.mock.log[self.mock.log.index(("PUT", "status", 308)):]
        self.assertEqual([k for _, k, _ in resumed[:3]], ["status", "chunk", "chunk"])

    def test_canary_stops_when_youtube_answers_private(self):
        manifest = self.one_track(n=2)
        self.write_token()
        self.mock.forced_privacy = "private"
        proc = self.run_yt("sync", str(manifest), "--yes", code=3)
        st = self.state(manifest)
        vid = st["episodes"]["zh-01"]["videoId"]
        self.assertIn(vid, proc.stderr)
        self.assertIn("restricting this project's uploads", proc.stderr)
        self.assertEqual(len(self.mock.sessions), 1, "nothing else may be uploaded")
        self.assertEqual(st["episodes"]["zh-01"]["privacy"], "private")
        self.assertNotIn("zh-02", st["episodes"])
        self.assertFalse(self.mock.playlists)
        self.assertFalse(self.mock.captions)

    def test_quota_stops_at_low_limits_and_on_api_quota_error(self):
        manifest = self.one_track(n=2)
        self.write_token()
        plan = self.run_yt("--uploads-per-day", "1", "plan", str(manifest))
        self.assertIn("Today's uploads run out before zh-02", plan.stdout)
        proc = self.run_yt("--uploads-per-day", "1", "sync", str(manifest), "--yes", code=4)
        self.assertIn("resume after midnight Pacific", proc.stderr)
        self.assertEqual(len(self.mock.sessions), 1)
        st = self.state(manifest)
        self.assertIn("videoId", st["episodes"]["zh-01"])
        self.assertNotIn("zh-02", st["episodes"])
        # uploads have their own bucket: playlist and caption work still ran for zh-01
        self.assertIn("playlistItemId", st["episodes"]["zh-01"])
        self.assertIn("captionId", st["episodes"]["zh-01"])
        self.assertIn("uploads stopped for today at zh-02", proc.stdout)

        plan = self.run_yt("--units-per-day", "600", "plan", str(manifest))
        self.assertIn("runs out at: caption zh-02", plan.stdout)
        proc = self.run_yt("--units-per-day", "600", "sync", str(manifest), "--yes", code=4)
        self.assertIn("resume after midnight Pacific", proc.stderr)
        st = self.state(manifest)
        self.assertIn("captionId", st["episodes"]["zh-01"])
        self.assertNotIn("captionId", st["episodes"]["zh-02"])
        self.assertEqual(len(self.mock.captions), 1)
        ledger = json.loads((self.home / ".config/publish-course/quota.json").read_text())[today()]
        self.assertLessEqual(ledger["units"], 600)

        self.mock.quota_kinds = {"captions.insert"}
        proc = self.run_yt("sync", str(manifest), "--yes", code=4)
        self.assertIn("quotaExceeded", proc.stderr)
        ledger = json.loads((self.home / ".config/publish-course/quota.json").read_text())[today()]
        self.assertEqual(ledger["unitsExhausted"], "quotaExceeded")
        self.mock.quota_kinds = set()
        before = len(self.mock.log)
        self.run_yt("sync", str(manifest), "--yes", code=4)   # the ledger remembers the refusal
        self.assertEqual(len(self.mock.log), before)

    def test_changed_file_becomes_a_new_video_and_old_is_kept(self):
        manifest = self.one_track(n=1)
        video = Path(json.loads(manifest.read_text())["tracks"][0]["episodes"][0]["video"])
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        old = self.state(manifest)["episodes"]["zh-01"]

        os.utime(video, (1_700_000_000, 1_700_000_000))    # touched, same bytes: still up
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("already up", plan.stdout)
        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.sessions), 1)
        self.assertEqual(self.state(manifest)["episodes"]["zh-01"]["mtime"], 1_700_000_000)

        with open(video, "ab") as fh:
            fh.write(b"new render")
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("file changed", plan.stdout)
        proc = self.run_yt("sync", str(manifest), "--yes")
        self.assertIn(old["videoId"], proc.stdout)
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertNotEqual(rec["videoId"], old["videoId"])
        self.assertEqual(rec["sha256"], sha(video))
        self.assertEqual(self.mock.videos[rec["videoId"]]["_sha256"], sha(video))
        (prev,) = rec["previous"]
        self.assertEqual(prev["videoId"], old["videoId"])
        self.assertEqual(prev["sha256"], old["sha256"])
        self.assertEqual(prev["captionId"], old["captionId"])
        self.assertIn(old["videoId"], self.mock.videos)             # never deleted or changed
        self.assertEqual(self.mock.videos[old["videoId"]]["status"]["privacyStatus"], "unlisted")
        self.assertNotIn("DELETE", {m for m, _, _ in self.mock.log})
        self.assertIn("captionId", rec)
        self.assertNotEqual(rec["captionId"], old["captionId"])
        self.assertIn("still in the playlist", proc.stdout)

    def test_a_returning_episode_goes_back_to_its_place_in_the_playlist(self):
        manifest = self.one_track(n=3)
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        pl = self.mock.playlists[st["playlists"]["zh"]]
        # the old episode 2 was removed from the playlist and the channel by hand, its record moved aside
        old = st["episodes"]["zh-02"]["videoId"]
        pl["items"] = [(i, v) for i, v in pl["items"] if v != old]
        st["episodes"]["zh-02"] = {"previous": [{"videoId": old}]}
        manifest.with_name("course.state.json").write_text(json.dumps(st), encoding="utf-8")
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        self.assertNotEqual(st["episodes"]["zh-02"]["videoId"], old)
        self.assertEqual([v for _, v in pl["items"]],
                         [st["episodes"][f"zh-0{i}"]["videoId"] for i in (1, 2, 3)])

    def test_captions_refused_while_processing_are_retried_later(self):
        manifest = self.one_track(n=2)
        self.write_token()
        self.mock.caption_refuse = {"MockVid0004"}   # ids: upl1, MockVid0002, upl3, MockVid0004
        proc = self.run_yt("sync", str(manifest), "--yes", code=0)
        st = self.state(manifest)
        self.assertEqual(st["episodes"]["zh-02"]["videoId"], "MockVid0004")
        self.assertIn("Retry later", proc.stderr)
        self.assertNotIn("captionId", st["episodes"]["zh-02"])
        self.assertIn("captionError", st["episodes"]["zh-02"])
        self.run_yt("sync", str(manifest), "--yes", code=0)
        st = self.state(manifest)
        self.assertIn("captionId", st["episodes"]["zh-02"])
        self.assertNotIn("captionError", st["episodes"]["zh-02"])
        self.assertEqual(len(self.mock.sessions), 2)


class TestEpisodeDescription(Base):
    def test_an_episode_description_replaces_the_tracks(self):
        chapters = "{title}\n\n0:00 Start\n1:27 Next\n3:06 Last"
        eps = [{"n": 1, "title": "Lesson 1", "video": str(self.make_file("d1.mp4", 600_001, seed=1)),
                "description": chapters},
               {"n": 2, "title": "Lesson 2", "video": str(self.make_file("d2.mp4", 600_002, seed=2))}]
        manifest = self.manifest([self.track("zh", "zh-TW", eps)])
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        first = self.mock.videos[st["episodes"]["zh-01"]["videoId"]]["snippet"]["description"]
        second = self.mock.videos[st["episodes"]["zh-02"]["videoId"]]["snippet"]["description"]
        self.assertEqual(first, "Lesson 1\n\n0:00 Start\n1:27 Next\n3:06 Last")
        self.assertEqual(second, "雲端產品是怎麼跑起來的 第2集: Lesson 2 (n=2)")


class TestSubtitles(Base):
    """One film per episode with caption tracks in more than one language."""

    def dual(self, n: int = 2, en: tuple[int, ...] | None = None) -> Path:
        """A zh-TW track whose episodes (all, or those in `en`) also carry English captions."""
        eps = []
        for i in range(1, n + 1):
            ep = {"n": i, "title": f"第{i}課",
                  "video": str(self.make_file(f"zh{i}.mp4", 600_000 + i, seed=i)),
                  "captions": str(self.make_srt(f"zh{i}.srt", f"字幕 {i}"))}
            if en is None or i in en:
                ep["subtitles"] = {"en": {"title": f"Lesson {i}",
                                          "captions": str(self.make_srt(f"zh{i}.en.srt", f"line {i}")),
                                          "transcript": str(self.make_srt(f"zh{i}.en.txt", f"line {i}"))}}
            eps.append(ep)
        return self.manifest([self.track("zh", "zh-TW", eps, subtitles=[
            {"lang": "en", "label": "English", "caption_name": "English",
             "course_title": "How AI thinks", "tagline": "t", "episode_label": "Episode {n}"}])])

    def tracks_by_video(self) -> dict[str, list[tuple[str, str]]]:
        found: dict[str, list[tuple[str, str]]] = {}
        for cap in self.mock.captions.values():
            snip = cap["snippet"]
            found.setdefault(snip["videoId"], []).append((snip["language"], snip["name"]))
        return found

    def test_extra_captions_inserted_once_and_recorded(self):
        manifest = self.dual(n=2)
        self.write_token()
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("2 caption track(s) (+2 in other languages, 800 units)", plan.stdout)
        self.assertIn("Fits in today's quota", plan.stdout)

        # --only: one episode's films and both of its caption tracks
        self.run_yt("sync", str(manifest), "--yes", "--only", "zh-01", "--no-playlists")
        st = self.state(manifest)
        self.assertNotIn("zh-02", st["episodes"])
        self.assertEqual(st["episodes"]["zh-01"]["subtitles"]["en"]["captionId"][:3], "CAP")
        self.assertEqual(len(self.mock.captions), 2)

        proc = self.run_yt("sync", str(manifest), "--yes")
        self.assertIn("zh-02: en caption track added", proc.stdout)
        st = self.state(manifest)
        for key in ("zh-01", "zh-02"):
            rec = st["episodes"][key]
            self.assertEqual(sorted(self.tracks_by_video()[rec["videoId"]]),
                             [("en", "English"), ("zh-TW", "中文")])
            cid = rec["subtitles"]["en"]["captionId"]
            self.assertEqual(self.mock.captions[cid]["snippet"]["language"], "en")
            self.assertEqual(self.mock.captions[cid]["data"],
                             (self.media / f"zh{key[-1]}.en.srt").read_bytes())
            self.assertEqual(rec["subtitles"], {"en": {
                "captionId": cid, "captionSha256": sha(self.media / f"zh{key[-1]}.en.srt")}})
            self.assertEqual(rec["captionSha256"], sha(self.media / f"zh{key[-1]}.srt"))
            self.assertNotIn(cid, (rec["captionId"],))
        # the main track goes in first, the extra language after it
        langs = [c["snippet"]["language"] for c in self.mock.captions.values()]
        self.assertEqual(langs, ["zh-TW", "en", "zh-TW", "en"])
        ledger = json.loads((self.home / ".config/publish-course/quota.json").read_text())[today()]
        self.assertEqual(ledger["calls"]["captions.insert"], {"count": 4, "units": 1600})

        calls = len(self.mock.log)
        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.log), calls, "a second sync must not call the API")
        replan = self.run_yt("plan", str(manifest))
        self.assertIn("Nothing to do", replan.stdout)
        self.assertNotIn("other languages", replan.stdout)
        status = self.run_yt("status", str(manifest))
        self.assertEqual(status.stdout.count("captions en added"), 2)

    def test_refused_extra_caption_is_retried_and_a_409_is_looked_up(self):
        manifest = self.dual(n=2)
        self.write_token()
        self.mock.caption_refuse = {"MockVid0004:en"}       # zh-02 is MockVid0004
        proc = self.run_yt("sync", str(manifest), "--yes", code=0)
        self.assertIn("Retry later", proc.stderr)
        self.assertIn("zh-02 en: captions.insert failed: HTTP 403", proc.stderr)
        rec = self.state(manifest)["episodes"]["zh-02"]
        self.assertIn("captionId", rec)                      # the main track went in
        self.assertEqual(rec["subtitles"], {"en": {"captionError": "HTTP 403 forbidden"}})
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("en caption to add (last try: HTTP 403 forbidden)", plan.stdout)
        self.assertIn("(+1 in other languages, 400 units)", plan.stdout)
        status = self.run_yt("status", str(manifest))
        self.assertIn("captions en to add (last try: HTTP 403 forbidden)", status.stdout)

        self.run_yt("sync", str(manifest), "--yes", code=0)
        rec = self.state(manifest)["episodes"]["zh-02"]
        self.assertEqual(sorted(rec["subtitles"]["en"]), ["captionId", "captionSha256"])
        self.assertEqual(len(self.mock.captions), 4)
        self.assertEqual(len(self.mock.sessions), 2)

        # the record of a track that is on YouTube was lost: the insert answers 409, the id is found
        st = self.state(manifest)
        cid = st["episodes"]["zh-01"]["subtitles"]["en"]["captionId"]
        del st["episodes"]["zh-01"]["subtitles"]
        manifest.with_name("course.state.json").write_text(json.dumps(st), encoding="utf-8")
        self.run_yt("sync", str(manifest), "--yes", code=0)
        self.assertIn(("POST", "captions.insert", 409), self.mock.log)
        self.assertEqual(self.state(manifest)["episodes"]["zh-01"]["subtitles"]["en"]["captionId"], cid)
        self.assertEqual(len(self.mock.captions), 4)

    def test_extra_captions_stop_at_the_quota(self):
        manifest = self.dual(n=2)
        self.write_token()
        # 1 channel + 2 videos.list + 50 playlist + 100 items + 2 x 400 main + 400 en = 1,353
        plan = self.run_yt("--units-per-day", "1400", "plan", str(manifest))
        self.assertIn("runs out at: caption zh-02 en", plan.stdout)
        proc = self.run_yt("--units-per-day", "1400", "sync", str(manifest), "--yes", code=4)
        self.assertIn("resume after midnight Pacific", proc.stderr)
        st = self.state(manifest)
        self.assertIn("captionId", st["episodes"]["zh-02"])
        self.assertIn("captionId", st["episodes"]["zh-01"]["subtitles"]["en"])
        self.assertNotIn("subtitles", st["episodes"]["zh-02"])

    def test_an_old_state_file_gains_the_extra_tracks(self):
        manifest = self.one_track(n=2)
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        self.assertFalse(any("subtitles" in rec for rec in st["episodes"].values()))
        data = json.loads(manifest.read_text())
        track = data["tracks"][0]
        track["subtitles"] = [{"lang": "en", "label": "English", "caption_name": "English"}]
        track["episodes"][0]["subtitles"] = {"en": {"captions": str(self.make_srt("zh1.en.srt", "x"))}}
        manifest.write_text(json.dumps(data, ensure_ascii=False))
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("0 upload(s)", plan.stdout)
        self.assertIn("(+1 in other languages, 400 units)", plan.stdout)
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        self.assertEqual(len(self.mock.sessions), 2)
        self.assertIn("captionId", st["episodes"]["zh-01"]["subtitles"]["en"])
        self.assertNotIn("subtitles", st["episodes"]["zh-02"])     # this episode has no English
        self.assertEqual(sorted(self.tracks_by_video()[st["episodes"]["zh-01"]["videoId"]]),
                         [("en", "English"), ("zh-TW", "中文")])

    def test_a_replaced_film_clears_and_re_adds_them(self):
        manifest = self.dual(n=1)
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        old = self.state(manifest)["episodes"]["zh-01"]
        with open(self.media / "zh1.mp4", "ab") as fh:
            fh.write(b"new render")
        self.run_yt("sync", str(manifest), "--yes", "--no-captions")
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertNotEqual(rec["videoId"], old["videoId"])
        self.assertNotIn("subtitles", rec)
        self.assertNotIn("captionId", rec)
        self.assertEqual(rec["previous"][0]["subtitles"], old["subtitles"])
        self.run_yt("sync", str(manifest), "--yes")
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertNotEqual(rec["subtitles"]["en"]["captionId"], old["subtitles"]["en"]["captionId"])
        self.assertEqual(sorted(self.tracks_by_video()[rec["videoId"]]), [("en", "English"), ("zh-TW", "中文")])
        self.assertEqual(sorted(self.tracks_by_video()[old["videoId"]]), [("en", "English"), ("zh-TW", "中文")])
        self.assertNotIn("DELETE", {m for m, _, _ in self.mock.log})

    def test_without_subtitles_nothing_changes(self):
        manifest = self.one_track(n=2)
        self.write_token()
        plan = self.run_yt("plan", str(manifest))
        self.assertIn("2 caption track(s).", plan.stdout)
        self.assertNotIn("other languages", plan.stdout)
        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        for rec in st["episodes"].values():
            self.assertEqual(sorted(rec), ["bytes", "captionId", "captionSha256", "mtime",
                                           "playlistItemId", "previous", "privacy", "sha256",
                                           "uploadedAt", "videoId"])
        status = self.run_yt("status", str(manifest))
        self.assertNotIn("captions", status.stdout)

    def test_subtitle_validation_errors(self):
        video = str(self.make_file("a.mp4", 1000, 1))
        big = self.media / "big.en.srt"
        with open(big, "wb") as fh:
            fh.truncate(20 * 1024 * 1024 + 1)
        small = str(self.make_srt("s.srt", "x"))
        track = self.track("zh", "zh-TW", [
            {"n": 1, "title": "一", "video": video, "subtitles": {"en": {"captions": small}}},
            {"n": 2, "title": "二", "video": video, "subtitles": {"ja": {"captions": small},
                                                               "ko": {"captions": str(big)}}}],
            subtitles=[{"lang": "en", "label": "English"},
                       {"lang": "zh-TW", "label": "中文", "caption_name": "中文"},
                       {"lang": "ko", "label": "한국어", "caption_name": "한국어"},
                       {"lang": "en", "label": "again", "caption_name": "x"}])
        manifest = self.manifest([track])
        proc = self.run_yt("plan", str(manifest), code=2)
        self.assertIn("error: zh: subtitles en: \"caption_name\" is needed for caption tracks", proc.stderr)
        self.assertIn("zh-02: subtitles 'ja' is not in track zh's \"subtitles\" (it has: en, ko)", proc.stderr)
        self.assertIn("zh-02 ko: captions file is over 20 MiB", proc.stderr)
        self.assertIn("subtitles[1]: lang zh-TW is the track's own language", proc.stderr)
        self.assertIn("subtitles[3]: lang en appears twice", proc.stderr)
        self.run_yt("sync", str(manifest), "--yes", code=2)
        self.assertEqual(self.mock.log, [])


class TestSeasons(Base):
    """One course, two seasons: two tracks with the same language (zh-TW voice, English subtitles)."""

    def seasons(self, n: int = 2) -> Path:
        tracks = []
        for key, seed in (("s1", 10), ("s2", 20)):
            folder = self.media / key
            folder.mkdir()
            eps = []
            for i in range(1, n + 1):
                video = folder / f"ep{i:02d}.mp4"        # the same file names in both seasons
                video.write_bytes(random.Random(seed + i).randbytes(400_000 + seed + i))
                eps.append({"n": i, "title": f"{key} 第{i}課", "video": str(video),
                            "captions": str(self.make_srt(f"{key}-{i}.srt", f"字幕 {key} {i}")),
                            "subtitles": {"en": {"title": f"{key} lesson {i}",
                                                 "captions": str(self.make_srt(f"{key}-{i}.en.srt",
                                                                               f"line {key} {i}"))}}})
            tracks.append(self.track(key, "zh-TW", eps, label="第一季" if key == "s1" else "第二季",
                                     caption_label="中文", caption_name="中文",
                                     course_title=f"雲端課程 {key}", episode_label="第{n}集",
                                     playlist_title=f"雲端課程 {key}",
                                     subtitles=[{"lang": "en", "label": "English",
                                                 "caption_name": "English"}]))
        return self.manifest(tracks, track_switch={"zh": "季別", "en": "Season"})

    def test_two_seasons_of_one_language(self):
        manifest = self.seasons(n=2)
        self.write_token()
        plan = self.run_yt("plan", str(manifest))
        self.assertEqual(self.mock.log, [])
        self.assertIn("4 upload(s)", plan.stdout)
        self.assertIn("2 playlist(s) to create, 4 playlist item(s), 4 caption track(s) "
                      "(+4 in other languages, 1,600 units)", plan.stdout)

        self.run_yt("sync", str(manifest), "--yes")
        st = self.state(manifest)
        self.assertEqual(sorted(st["episodes"]), ["s1-01", "s1-02", "s2-01", "s2-02"])
        self.assertEqual(sorted(st["playlists"]), ["s1", "s2"])
        self.assertNotEqual(st["playlists"]["s1"], st["playlists"]["s2"])
        ids = {k: rec["videoId"] for k, rec in st["episodes"].items()}
        self.assertEqual(len(set(ids.values())), 4)
        for key in ("s1", "s2"):
            pl = self.mock.playlists[st["playlists"][key]]
            self.assertEqual(pl["snippet"]["title"], f"雲端課程 {key}")
            self.assertEqual(pl["snippet"]["defaultLanguage"], "zh-TW")
            self.assertEqual([v for _, v in pl["items"]], [ids[f"{key}-01"], ids[f"{key}-02"]])
        by_video: dict[str, list] = {}
        for cap in self.mock.captions.values():
            snip = cap["snippet"]
            by_video.setdefault(snip["videoId"], []).append((snip["language"], snip["name"], cap["data"]))
        for key, vid in ids.items():
            season, n = key.split("-")
            self.assertEqual(sorted(by_video[vid]), [
                ("en", "English", (self.media / f"{season}-{int(n)}.en.srt").read_bytes()),
                ("zh-TW", "中文", (self.media / f"{season}-{int(n)}.srt").read_bytes())], key)
            self.assertIn("captionId", st["episodes"][key])
            self.assertIn("captionId", st["episodes"][key]["subtitles"]["en"])
            video = self.mock.videos[vid]
            self.assertEqual(video["_sha256"], sha(Path(self.media / season / f"ep{int(n):02d}.mp4")))
        calls = len(self.mock.log)
        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.log), calls, "a second sync must not call the API")
        self.assertIn("Nothing to do", self.run_yt("plan", str(manifest)).stdout)
        status = self.run_yt("status", str(manifest))
        for key, vid in ids.items():
            self.assertIn(f"{key}", status.stdout)
            self.assertIn(vid, status.stdout)
        self.assertEqual(status.stdout.count("captions en added"), 4)

    def test_adopt_leaves_films_whose_names_two_seasons_share(self):
        manifest = self.seasons(n=1)
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["tracks"][1]["episodes"].append(
            {"n": 2, "title": "s2 第2課", "video": str(self.make_file("unique.mp4", 1000, 5))})
        manifest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.write_token()
        shared = self.mock.add_video("ep01.mp4")
        unique = self.mock.add_video("unique.mp4", size=1000)
        proc = self.run_yt("adopt", str(manifest), "--yes")
        self.assertEqual(proc.stdout.count("2 episodes have a film named ep01.mp4: not adopted"), 2)
        st = self.state(manifest)
        self.assertEqual(sorted(st["episodes"]), ["s2-02"])
        self.assertEqual(st["episodes"]["s2-02"]["videoId"], unique)
        self.assertNotIn(shared, json.dumps(st))


class TestNoFilm(Base):
    """Episodes listed in the manifest before their film exists (no "video" key)."""

    def listed(self) -> Path:
        """Five episodes; 2, 4 and 5 have no film yet. 2 even names captions that do not exist."""
        manifest = self.one_track(n=3)
        data = json.loads(manifest.read_text(encoding="utf-8"))
        track = data["tracks"][0]
        track["parts"] = [{"from": 1, "title": "Part one"}]
        track["episodes"][1] = {"n": 2, "title": "Film title 2 " + "x" * 120, "summary": "One line.",
                                "captions": "/nowhere/gone.srt", "subtitles": {"en": {"captions": "/nowhere/en.srt"}}}
        track["episodes"] += [{"n": 4, "title": "Film title 4"}, {"n": 5, "title": "Film title 5", "video": ""}]
        manifest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return manifest

    def test_every_command_skips_it(self):
        manifest = self.listed()
        self.write_token()
        plan = self.run_yt("plan", str(manifest))
        self.assertEqual(plan.stderr, "")
        self.assertRegex(plan.stdout, r"zh-02 +skipped +no film yet\n")
        self.assertIn("2 upload(s)", plan.stdout)
        self.assertIn("2 playlist item(s), 2 caption track(s)", plan.stdout)
        self.assertEqual(self.mock.log, [])
        sync = self.run_yt("sync", str(manifest), "--yes")
        self.assertIn("No film yet, skipped: zh-02, zh-04, zh-05", sync.stdout)
        st = self.state(manifest)
        self.assertEqual(sorted(st["episodes"]), ["zh-01", "zh-03"])
        (playlist,) = self.mock.playlists.values()               # 3 does not wait for 2
        self.assertEqual([v for _, v in playlist["items"]], [st["episodes"][k]["videoId"] for k in ("zh-01", "zh-03")])
        self.assertIn("Nothing to do.", self.run_yt("plan", str(manifest)).stdout)
        calls = len(self.mock.log)
        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(len(self.mock.log), calls)
        self.assertRegex(self.run_yt("status", str(manifest)).stdout, r"zh-04 +no film yet\n")
        self.assertRegex(self.run_yt("adopt", str(manifest)).stdout, r"zh-05 +no film yet\n")
        self.run_yt("recaption", str(manifest))
        self.assertEqual(self.state(manifest), st)

    def test_a_course_with_no_film_at_all_calls_nothing(self):
        manifest = self.manifest([self.track("zh", "zh-TW", [{"n": 1, "title": "Film title 1"}])])
        self.assertIn("Nothing to do.", self.run_yt("plan", str(manifest)).stdout)
        self.run_yt("sync", str(manifest), "--yes")              # not even signed in
        self.assertIn("Nothing uploaded yet.", self.run_yt("status", str(manifest)).stdout)
        self.assertEqual(self.mock.log, [])

    def test_the_record_of_an_older_film_stays_until_the_new_film_comes(self):
        manifest = self.one_track(n=3)
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes", "--no-captions", "--no-playlists")
        full = manifest.read_text(encoding="utf-8")
        before = self.state(manifest)
        old = before["episodes"]["zh-02"]
        data = json.loads(full)
        del data["tracks"][0]["episodes"][1]["video"]
        manifest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        plan = self.run_yt("plan", str(manifest)).stdout
        self.assertIn(f"no film yet; the recorded video {old['videoId']} stays as it is", plan)
        self.assertIn("2 playlist item(s), 2 caption track(s)", plan)
        self.run_yt("sync", str(manifest), "--yes")
        self.assertEqual(self.state(manifest)["episodes"]["zh-02"], old)
        (playlist,) = self.mock.playlists.values()
        self.assertNotIn(old["videoId"], [v for _, v in playlist["items"]])
        self.assertNotIn(old["videoId"], [c["snippet"]["videoId"] for c in self.mock.captions.values()])
        self.assertIn(f"no film yet; the recorded video {old['videoId']}", self.run_yt("status", str(manifest)).stdout)
        self.run_yt("recaption", str(manifest), "--only", "zh-02", "--yes")
        self.assertIn("nothing to remove", self.run_yt("retire", str(manifest)).stdout)
        self.assertEqual(self.state(manifest)["episodes"]["zh-02"], old)
        # its film comes: a new version, and the old video is the one retire lists
        data = json.loads(full)
        data["tracks"][0]["episodes"][1]["video"] = str(self.make_file("new.mp4", 500_000, 77))
        manifest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.run_yt("sync", str(manifest), "--yes")
        rec = self.state(manifest)["episodes"]["zh-02"]
        self.assertEqual([p["videoId"] for p in rec["previous"]], [old["videoId"]])
        self.assertEqual([v for _, v in playlist["items"]][1], rec["videoId"])
        # and retire still works on it if the film is taken out of the manifest again
        data = json.loads(full)
        del data["tracks"][0]["episodes"][1]["video"]
        manifest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.assertIn(old["videoId"], self.run_yt("retire", str(manifest)).stdout)


class TestRetire(Base):
    """`retire` deletes only what the state file lists as replaced, and only with --yes."""

    def replaced(self, n: int = 2) -> tuple[Path, dict]:
        manifest = self.one_track(n=n)
        video = Path(json.loads(manifest.read_text())["tracks"][0]["episodes"][0]["video"])
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        old = self.state(manifest)["episodes"]["zh-01"]
        with open(video, "ab") as fh:
            fh.write(b"new render")
        self.run_yt("sync", str(manifest), "--yes")
        return manifest, old

    def deletes(self) -> list[str]:
        return [kind for method, kind, _ in self.mock.log if method == "DELETE"]

    def playlist_videos(self) -> list[str]:
        (playlist,) = self.mock.playlists.values()
        return [vid for _, vid in playlist["items"]]

    def test_lists_first_then_removes_only_the_replaced_video(self):
        manifest, old = self.replaced()
        now = self.state(manifest)["episodes"]
        keep = [now["zh-01"]["videoId"], now["zh-02"]["videoId"]]
        self.assertEqual(self.playlist_videos(), [keep[0], old["videoId"], keep[1]])

        proc = self.run_yt("retire", str(manifest))
        self.assertIn(old["videoId"], proc.stdout)
        self.assertIn("Dry run: nothing was removed", proc.stdout)
        self.assertIn("cannot be brought back", proc.stdout)
        self.assertEqual(self.deletes(), [])
        self.assertIn(old["videoId"], self.mock.videos)
        self.assertEqual(self.state(manifest)["episodes"], now)

        proc = self.run_yt("retire", str(manifest), "--yes")
        self.assertIn(f"zh-01: {old['videoId']} deleted; taken out of the playlist", proc.stdout)
        self.assertEqual(self.deletes(), ["playlistItems.delete", "videos.delete"])
        self.assertEqual(sorted(self.mock.videos), sorted(keep))
        self.assertEqual(self.playlist_videos(), keep)
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertNotIn("previous", rec)
        (gone,) = rec["removed"]
        self.assertEqual((gone["videoId"], gone["sha256"]), (old["videoId"], old["sha256"]))
        self.assertIn("removedAt", gone)
        self.assertNotIn("captionId", gone)
        self.assertEqual(rec["videoId"], keep[0])
        self.assertEqual(self.state(manifest)["episodes"]["zh-02"], now["zh-02"])

        proc = self.run_yt("retire", str(manifest), "--yes")
        self.assertIn("nothing to remove", proc.stdout)
        self.assertEqual(len(self.deletes()), 2)
        self.run_yt("sync", str(manifest), "--yes")          # the page's videos are untouched
        self.assertEqual(len(self.mock.sessions), 3)
        self.assertEqual(self.state(manifest)["episodes"]["zh-01"]["removed"], [gone])

    def test_resumes_after_the_quota_and_accepts_a_video_deleted_by_hand(self):
        manifest, old = self.replaced()
        self.mock.quota_kinds = {"videos.delete"}
        proc = self.run_yt("retire", str(manifest), "--yes", code=4)
        self.assertIn("resume after midnight Pacific", proc.stderr)
        self.assertIn(old["videoId"], self.mock.videos)
        self.assertNotIn(old["videoId"], self.playlist_videos())
        (prev,) = self.state(manifest)["episodes"]["zh-01"]["previous"]
        self.assertNotIn("playlistItemId", prev)

        quota = self.home / ".config" / "publish-course" / "quota.json"
        day = json.loads(quota.read_text())
        day[today()].pop("unitsExhausted")
        quota.write_text(json.dumps(day))
        self.mock.quota_kinds = set()
        del self.mock.videos[old["videoId"]]                 # the owner removed it in Studio
        proc = self.run_yt("retire", str(manifest), "--yes")
        self.assertIn(f"{old['videoId']} was already gone", proc.stdout)
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertNotIn("previous", rec)
        self.assertEqual(rec["removed"][0]["videoId"], old["videoId"])

    def test_never_touches_a_current_video_and_follows_only(self):
        manifest, old = self.replaced(n=3)
        path = manifest.with_name("course.state.json")
        data = self.state(manifest)
        live = data["episodes"]["zh-03"]["videoId"]
        data["episodes"]["zh-02"]["previous"] = [{"videoId": live, "replacedAt": "2026-12-10T00:00:00Z"}]
        path.write_text(json.dumps(data))

        proc = self.run_yt("retire", str(manifest), "--only", "zh-02", "--yes", code=1)
        self.assertIn("is the current video of zh-03: it stays", proc.stdout)
        self.assertEqual(self.deletes(), [])
        self.assertIn(live, self.mock.videos)

        self.run_yt("retire", str(manifest), "--only", "zh-01", "--yes")
        self.assertNotIn(old["videoId"], self.mock.videos)
        self.assertIn(live, self.mock.videos)
        self.assertIn(live, self.playlist_videos())
        self.assertEqual(len(self.state(manifest)["episodes"]["zh-02"]["previous"]), 1)


class TestRecaption(Base):
    """`recaption` replaces the content of caption tracks already on YouTube, keeping their ids."""

    def dual(self, n: int = 2) -> Path:
        eps = [{"n": i, "title": f"第{i}課",
                "video": str(self.make_file(f"zh{i}.mp4", 600_000 + i, seed=i)),
                "captions": str(self.make_srt(f"zh{i}.srt", f"字幕 {i}")),
                "subtitles": {"en": {"captions": str(self.make_srt(f"zh{i}.en.srt", f"line {i}"))}}}
               for i in range(1, n + 1)]
        manifest = self.manifest([self.track("zh", "zh-TW", eps, subtitles=[
            {"lang": "en", "label": "English", "caption_name": "English"}])])
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes")
        return manifest

    def fix(self, name: str, text: str = "A I 已修正") -> Path:
        return self.make_srt(name, text)

    def updates(self) -> list[tuple[str, dict]]:
        return [(cid, u) for cid, cap in self.mock.captions.items() for u in cap.get("updates", [])]

    def ledger(self) -> dict:
        return json.loads((self.home / ".config/publish-course/quota.json").read_text())[today()]

    def forget_hashes(self, manifest: Path) -> None:
        """The state as sync wrote it before captionSha256 existed."""
        st = self.state(manifest)
        for rec in st["episodes"].values():
            rec.pop("captionSha256", None)
            for sub in rec.get("subtitles", {}).values():
                sub.pop("captionSha256", None)
        manifest.with_name("course.state.json").write_text(json.dumps(st), encoding="utf-8")

    def test_dry_run_then_replace_only_the_changed_track(self):
        manifest = self.dual(n=2)
        before = self.state(manifest)
        cid = before["episodes"]["zh-01"]["captionId"]
        fixed = self.fix("zh1.srt")
        calls, n_tracks = len(self.mock.log), len(self.mock.captions)

        dry = self.run_yt("recaption", str(manifest))
        self.assertEqual(len(self.mock.log), calls, "a dry run must not call the API")
        self.assertEqual(self.state(manifest), before)
        vid = before["episodes"]["zh-01"]["videoId"]
        self.assertRegex(dry.stdout, rf"zh-01 +zh-TW +{vid} +replace +{fixed}")
        self.assertEqual(dry.stdout.count("unchanged"), 4)       # three rows and the Work line
        self.assertIn("1 caption track(s) to replace", dry.stdout)
        self.assertIn("this run needs about 450 units (450 a track)", dry.stdout)
        self.assertIn("Dry run", dry.stdout)

        proc = self.run_yt("recaption", str(manifest), "--yes")
        self.assertIn(f"zh-01: caption track {cid} replaced", proc.stdout)
        self.assertEqual(self.mock.kinds()[calls:], ["captions.update"])
        ((got, update),) = self.updates()
        self.assertEqual(got, cid)
        self.assertEqual(update["meta"], {"id": cid, "snippet": {"isDraft": False}})
        self.assertEqual((update["params"]["uploadType"], update["params"]["part"]),
                         ("multipart", "snippet"))
        self.assertEqual(self.mock.captions[cid]["data"], fixed.read_bytes())
        self.assertEqual(len(self.mock.captions), n_tracks, "no track created or deleted")
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertEqual((rec["captionId"], rec["captionSha256"]), (cid, sha(fixed)))
        self.assertIn("captionUpdatedAt", rec)
        self.assertEqual(self.state(manifest)["episodes"]["zh-02"], before["episodes"]["zh-02"])
        self.assertEqual(self.ledger()["calls"]["captions.update"], {"count": 1, "units": 450})

        calls = len(self.mock.log)
        again = self.run_yt("recaption", str(manifest), "--yes")
        self.assertEqual(len(self.mock.log), calls, "an unchanged track is skipped")
        self.assertIn("0 caption track(s) replaced", again.stdout)

    def test_no_recorded_hash_needs_only_and_lang_filters(self):
        manifest = self.dual(n=2)
        self.forget_hashes(manifest)
        st = self.state(manifest)
        # an old state file still serves plan and status
        self.assertIn("Nothing to do", self.run_yt("plan", str(manifest)).stdout)
        self.assertEqual(self.run_yt("status", str(manifest)).stdout.count("captions en added"), 2)

        calls = len(self.mock.log)
        proc = self.run_yt("recaption", str(manifest), "--yes")
        self.assertEqual(proc.stdout.count("unknown: name it with --only to replace"), 4)
        self.assertEqual(len(self.mock.log), calls)
        self.assertEqual(self.state(manifest), st)

        en = self.fix("zh1.en.srt", "corrected")
        dry = self.run_yt("recaption", str(manifest), "--only", "zh-01", "--lang", "en")
        self.assertIn("no recorded hash; named with --only", dry.stdout)
        self.assertNotIn("zh-TW", dry.stdout.split("Work:")[0])
        self.assertNotIn("zh-02", dry.stdout)
        self.run_yt("recaption", str(manifest), "--only", "zh-01", "--lang", "en", "--yes")
        ((cid, _),) = self.updates()
        rec = self.state(manifest)["episodes"]["zh-01"]
        self.assertEqual(cid, rec["subtitles"]["en"]["captionId"])
        self.assertEqual(self.mock.captions[cid]["data"], en.read_bytes())
        self.assertEqual(rec["subtitles"]["en"]["captionSha256"], sha(en))
        self.assertNotIn("captionSha256", rec)                   # the zh-TW track was filtered out

        self.run_yt("recaption", str(manifest), "--only", "zh-01", "--yes")   # now the main track
        self.assertEqual([c for c, _ in self.updates()].count(rec["captionId"]), 1)
        self.assertEqual(len(self.updates()), 2)
        proc = self.run_yt("recaption", str(manifest), "--lang", "fr", code=2)
        self.assertIn("no caption language fr", proc.stderr)

    def test_quota_stops_and_a_later_run_finishes(self):
        manifest = self.dual(n=2)
        for name in ("zh1.srt", "zh1.en.srt", "zh2.srt", "zh2.en.srt"):
            self.fix(name)
        limit = str(self.ledger()["units"] + 450 + 100)          # room for one update today
        dry = self.run_yt("--units-per-day", limit, "recaption", str(manifest))
        self.assertIn("runs out at: zh-01 en", dry.stdout)
        proc = self.run_yt("--units-per-day", limit, "recaption", str(manifest), "--yes", code=4)
        self.assertIn("resume after midnight Pacific", proc.stderr)
        self.assertIn("1 caption track(s) replaced", proc.stdout)
        st = self.state(manifest)["episodes"]
        self.assertEqual(st["zh-01"]["captionSha256"], sha(self.media / "zh1.srt"))
        self.assertNotEqual(st["zh-01"]["subtitles"]["en"]["captionSha256"],
                            sha(self.media / "zh1.en.srt"))
        self.assertEqual(len(self.updates()), 1)

        self.run_yt("recaption", str(manifest), "--yes")
        ids = [c for c, _ in self.updates()]
        self.assertEqual(len(ids), 4)
        self.assertEqual(len(set(ids)), 4, "a track replaced before the stop is not sent again")

    def test_a_missing_track_is_reported_and_the_others_still_go(self):
        manifest = self.dual(n=2)
        st = self.state(manifest)["episodes"]
        gone = st["zh-01"]["captionId"]
        del self.mock.captions[gone]                             # removed in Studio
        self.fix("zh1.srt")
        fixed = self.fix("zh2.srt")
        proc = self.run_yt("recaption", str(manifest), "--yes", code=1)
        self.assertIn("HTTP 404 captionNotFound", proc.stderr)
        self.assertIn(f"The track {gone} is no longer on YouTube", proc.stderr)
        self.assertIn('remove "captionId" and "captionSha256" from episodes."zh-01"', proc.stderr)
        self.assertIn("--only zh-01 --yes", proc.stderr)
        now = self.state(manifest)["episodes"]
        self.assertEqual(now["zh-01"], st["zh-01"], "the record is not changed silently")
        self.assertEqual(now["zh-02"]["captionSha256"], sha(fixed))
        self.assertEqual(self.mock.captions[now["zh-02"]["captionId"]]["data"], fixed.read_bytes())


class TestOtherCommands(Base):
    def test_adopt_matches_file_names_after_nfc(self):
        nfc = "雲端課程 第1集 Yúnduān.mp4"
        nfd = unicodedata.normalize("NFD", nfc)
        self.assertNotEqual(nfc, nfd)
        first = self.make_file(nfc, 300_000, 7)
        other_nfc = "第2集 Lǚxíng.mp4"
        second = self.make_file(unicodedata.normalize("NFD", other_nfc), 310_000, 8)
        manifest = self.manifest([self.track("zh", "zh-TW", [
            {"n": 1, "title": "一", "video": str(first)},
            {"n": 2, "title": "二", "video": str(second)},
            {"n": 3, "title": "三", "video": str(self.make_file("none.mp4", 1000, 9))}])])
        self.write_token()
        self.mock.page_size = 1
        hand1 = self.mock.add_video(nfd, size=first.stat().st_size)          # YouTube has NFD
        hand2 = self.mock.add_video(other_nfc, size=second.stat().st_size)   # manifest has NFD
        self.mock.add_video("unrelated.mp4")
        proc = self.run_yt("adopt", str(manifest))
        self.assertIn(hand1, proc.stdout)
        self.assertIn(hand2, proc.stdout)
        self.assertIn("no upload named none.mp4", proc.stdout)
        self.assertFalse(manifest.with_name("course.state.json").exists())
        self.run_yt("adopt", str(manifest), "--yes")
        st = self.state(manifest)
        self.assertEqual(st["episodes"]["zh-01"]["videoId"], hand1)
        self.assertEqual(st["episodes"]["zh-02"]["videoId"], hand2)
        self.assertTrue(st["episodes"]["zh-01"]["adopted"])
        self.assertEqual(st["episodes"]["zh-01"]["sha256"], sha(first))
        self.assertNotIn("zh-03", st["episodes"])
        self.run_yt("sync", str(manifest), "--yes", "--only", "zh-01,zh-02", "--no-playlists")
        self.assertEqual(len(self.mock.sessions), 0)

    def test_status_reports_privacy_and_problems(self):
        manifest = self.one_track(n=2, captions=False)
        self.write_token()
        self.run_yt("sync", str(manifest), "--yes", "--no-playlists")
        proc = self.run_yt("status", str(manifest))
        vid = self.state(manifest)["episodes"]["zh-01"]["videoId"]
        self.assertIn(f"https://www.youtube.com/watch?v={vid}", proc.stdout)
        self.assertIn("1:05", proc.stdout)
        self.assertIn("processing succeeded", proc.stdout)
        self.mock.videos[vid]["status"]["privacyStatus"] = "private"
        proc = self.run_yt("status", str(manifest), code=1)
        self.assertIn("privacy is private", proc.stdout)

    def test_invalid_grant_asks_to_sign_in_again(self):
        self.extra_secrets = ("1//REVOKED-REFRESH-TOKEN",)
        self.write_token(expires_in=-10, refresh="1//REVOKED-REFRESH-TOKEN")
        proc = self.run_yt("--verbose", "whoami", code=5)
        self.assertIn("run `yt.py auth` again", proc.stderr.lower())
        self.assertIn("invalid_grant", proc.stderr)

    def test_not_signed_in_and_no_channel(self):
        proc = self.run_yt("whoami", code=5)
        self.assertIn("yt.py auth", proc.stderr)
        self.write_token()
        proc = self.run_yt("whoami", code=0)
        self.assertIn("longUploadsStatus: allowed", proc.stdout)
        self.mock.has_channel = False
        proc = self.run_yt("whoami", code=1)
        self.assertIn("no YouTube channel", proc.stdout)

    def test_auth_loopback_with_pkce(self):
        client = self.home / ".config" / "publish-course" / "client.json"
        client.parent.mkdir(parents=True)
        client.write_text(json.dumps({"installed": {
            "client_id": "mock-client.apps.googleusercontent.com", "client_secret": mk.CLIENT_SECRET,
            "redirect_uris": ["http://localhost"]}}))
        proc = subprocess.Popen(self.argv("--verbose", "auth", "--no-browser"), env=self.env(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        lines = []
        try:
            while True:
                line = proc.stdout.readline()
                self.assertTrue(line, "auth ended before printing the URL")
                lines.append(line)
                if line.startswith("https://accounts.google.com/"):
                    break
            q = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(line.strip()).query).items()}
            self.assertEqual(q["scope"], "https://www.googleapis.com/auth/youtube.force-ssl")
            self.assertEqual(q["code_challenge_method"], "S256")
            self.assertEqual(q["access_type"], "offline")
            self.assertEqual(q["prompt"], "consent")
            self.assertEqual(q["response_type"], "code")
            self.assertRegex(q["redirect_uri"], r"^http://127\.0\.0\.1:\d+$")
            self.mock.expected_challenge = q["code_challenge"]
            self.mock.expected_redirect = q["redirect_uri"]
            back = f"{q['redirect_uri']}/?" + urllib.parse.urlencode({"code": mk.AUTH_CODE, "state": q["state"],
                                                                      "scope": q["scope"]})
            with urllib.request.urlopen(back, timeout=10) as resp:
                self.assertIn("Signed in", resp.read().decode())
            out, err = proc.communicate(timeout=30)
        finally:
            if proc.poll() is None:
                proc.kill()
        out = "".join(lines) + out
        self.no_secrets(out + err)
        self.assertEqual(proc.returncode, 0, out + err)
        self.assertIn("Mock Channel", out)
        self.assertIn("UCmockchannel", out)
        token = self.home / ".config" / "publish-course" / "token.json"
        self.assertEqual(stat.S_IMODE(token.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(token.parent.stat().st_mode), 0o700)
        self.assertEqual(json.loads(token.read_text())["refresh_token"], mk.REFRESH_TOKEN)


class TestManifestChecks(Base):
    def test_validation_errors_and_public_guard(self):
        video = str(self.make_file("a.mp4", 1000, 1))
        bad = self.track("zh", "zh-TW", [{"n": 1, "title": "x" * 120, "video": video},
                                         {"n": 2, "title": "a <b>", "video": video}],
                         description="{course} {oops}")
        manifest = self.manifest([bad], privacy="public")
        proc = self.run_yt("plan", str(manifest), code=2)
        self.assertIn("refused without --allow-public", proc.stderr)
        self.assertIn("zh-01: YouTube title is", proc.stderr)
        self.assertIn("may not contain < or >", proc.stderr)
        self.assertIn("{oops}", proc.stderr)
        proc = self.run_yt("plan", str(manifest), "--allow-public", code=2)
        self.assertNotIn("--allow-public", proc.stderr)
        self.run_yt("sync", str(manifest), "--yes", code=2)
        self.assertEqual(self.mock.log, [])

    def test_missing_and_unreadable_files(self):
        manifest = self.one_track(n=2, captions=False)
        data = json.loads(manifest.read_text())
        data["tracks"][0]["episodes"][1]["video"] = str(self.media / "gone.mp4")
        manifest.write_text(json.dumps(data))
        proc = self.run_yt("plan", str(manifest), code=1)
        self.assertIn("file missing", proc.stdout)
        first = self.media / "zh1.mp4"
        os.chmod(first, 0)
        self.addCleanup(os.chmod, first, 0o644)
        proc = self.run_yt("plan", str(manifest), code=2)
        self.assertIn("cannot read", proc.stdout)
        self.write_token()
        proc = self.run_yt("sync", str(manifest), "--yes", code=2)
        self.assertIn(f"cannot read {first}", proc.stderr)
        os.chmod(manifest, 0)
        self.addCleanup(os.chmod, manifest, 0o644)
        proc = self.run_yt("plan", str(manifest), code=2)
        self.assertIn(f"cannot read {manifest}", proc.stderr)

    def test_drive_deadlock_hint(self):
        manifest = self.one_track(n=1, captions=False)
        real_stat = yt.file_stat

        def fake_stat(path):
            if str(path).endswith(".mp4"):
                raise OSError(errno.EDEADLK, "Resource deadlock avoided", str(path))
            return real_stat(path)

        self.write_token()
        out, err = io.StringIO(), io.StringIO()
        with umock.patch.dict(os.environ, {"HOME": str(self.home)}), \
                umock.patch.object(yt, "file_stat", fake_stat), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = yt.main(["plan", str(manifest)])
            sync_code = yt.main(self.argv("sync", str(manifest), "--yes")[3:])
        self.assertEqual(code, 2)
        self.assertEqual(sync_code, 2)
        self.assertEqual(self.mock.log, [], "no API call before the files are readable")
        self.assertIn("cannot read", out.getvalue())
        self.assertIn("drive_run.py", out.getvalue())
        self.assertIn("Resource deadlock avoided", err.getvalue())
        self.assertIn("drive_run.py or point the manifest at a local copy", err.getvalue())
        self.assertNotIn("Traceback", out.getvalue() + err.getvalue())

    def test_help_has_examples(self):
        proc = self.run_yt("-h")
        self.assertIn("yt.py sync course.json --yes", proc.stdout)
        self.assertIn("yt.py recaption course.json --only zh-01 --yes", proc.stdout)
        for command in ("auth", "whoami", "plan", "sync", "status", "adopt", "retire", "recaption"):
            self.assertIn("example:", self.run_yt(command, "-h").stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
