"""A small in-process stand-in for Google's token endpoint and the YouTube Data API v3.

Implements only what yt.py uses: the token endpoint (authorization_code with PKCE check,
refresh_token), the resumable upload protocol (session start with Location, chunk PUTs answered
308 with Range, the `bytes */total` status query, final 201), videos.list, captions.insert
(multipart; several tracks per video, 409 captionExists for a second track with the same
language and name), captions.update (multipart PUT; 404 captionNotFound for an unknown id) and
captions.list, playlists.insert, playlistItems.insert/list and channels.list.
Knobs on the MockYouTube object inject failures for the tests.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ACCESS_TOKEN = "ya29.MOCK-ACCESS-SECRET-0001"
REFRESHED_TOKEN = "ya29.MOCK-ACCESS-SECRET-REFRESHED"
REFRESH_TOKEN = "1//MOCK-REFRESH-SECRET-0001"
CLIENT_SECRET = "GOCSPX-MOCK-CLIENT-SECRET"
AUTH_CODE = "4/MOCK-AUTH-CODE-SECRET"
SECRETS = (ACCESS_TOKEN, REFRESHED_TOKEN, REFRESH_TOKEN, CLIENT_SECRET, AUTH_CODE)


def error_body(code: int, reason: str, message: str) -> dict:
    return {"error": {"code": code, "message": message,
                      "errors": [{"message": message, "domain": "youtube", "reason": reason}]}}


class MockYouTube:
    def __init__(self):
        self.lock = threading.Lock()
        self.access_tokens = {ACCESS_TOKEN}
        self.refresh_tokens = {REFRESH_TOKEN}
        self.refresh_count = 0
        self.expected_challenge: str | None = None
        self.expected_redirect: str | None = None
        self.sessions: dict[str, dict] = {}
        self.videos: dict[str, dict] = {}
        self.order: list[str] = []          # channel uploads, oldest first
        self.playlists: dict[str, dict] = {}
        self.captions: dict[str, dict] = {}
        self.log: list[tuple[str, str, int]] = []
        self.chunk_puts = 0
        self.counter = 0
        self.has_channel = True
        self.page_size = 2
        # knobs
        self.forced_privacy: str | None = None
        self.fail_chunk_once: int | None = None   # nth chunk PUT (1-based, overall) answers 503
        self.hang_chunk: int | None = None        # nth chunk PUT hangs until release
        self.hanging = threading.Event()
        self.release = threading.Event()
        # "videoId" (any language) or "videoId:lang": that caption insert gets 403 once
        self.caption_refuse: set[str] = set()
        self.quota_kinds: set[str] = set()        # kinds answered 403 quotaExceeded
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.server.daemon_threads = True
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def start(self) -> MockYouTube:
        self.thread.start()
        return self

    def stop(self) -> None:
        self.release.set()
        self.server.shutdown()
        self.server.server_close()

    def next_id(self, prefix: str, width: int = 0) -> str:
        with self.lock:
            self.counter += 1
            return f"{prefix}{self.counter:0{width}d}" if width else f"{prefix}{self.counter}"

    def add_video(self, file_name: str, privacy: str = "unlisted", size: int = 0,
                  title: str = "hand upload") -> str:
        vid = self.next_id("HandVid", 4).ljust(11, "x")
        self.videos[vid] = self._video(vid, {"title": title}, privacy, file_name, size, "")
        self.order.append(vid)
        return vid

    def _video(self, vid, snippet, privacy, file_name, size, sha) -> dict:
        return {"id": vid, "snippet": {**snippet, "publishedAt": "2026-12-06T00:00:00Z"},
                "status": {"privacyStatus": privacy, "uploadStatus": "processed",
                           "embeddable": True},
                "processingDetails": {"processingStatus": "succeeded"},
                "contentDetails": {"duration": "PT1M5S"},
                "fileDetails": {"fileName": file_name, "fileSize": str(size)},
                "_sha256": sha, "_bytes": size}

    @staticmethod
    def public(video: dict) -> dict:
        return {k: v for k, v in video.items() if not k.startswith("_")}

    def kinds(self) -> list[str]:
        return [kind for _, kind, _ in self.log]

    # ------------------------------------------------------------ HTTP handler

    def _handler(self):
        mock = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def reply(self, code: int, body=None, headers: dict | None = None, kind: str = ""):
                data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode()
                self.send_response(code)
                for key, value in (headers or {}).items():
                    self.send_header(key, value)
                if body is not None:
                    self.send_header("Content-Type", "application/json; charset=UTF-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                mock.log.append((self.command, kind or self.path.split("?")[0], code))

            def body(self) -> bytes:
                return self.rfile.read(int(self.headers.get("Content-Length") or 0))

            def authorised(self) -> bool:
                auth = self.headers.get("Authorization", "")
                if auth.startswith("Bearer ") and auth[7:] in mock.access_tokens:
                    return True
                self.body()
                self.reply(401, error_body(401, "authError", "Invalid Credentials"))
                return False

            def query(self) -> dict:
                q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                return {k: v[0] for k, v in q.items()}

            def route(self) -> str:
                return urllib.parse.urlsplit(self.path).path

            def quota(self, kind: str) -> bool:
                if kind in mock.quota_kinds:
                    self.body()
                    self.reply(403, error_body(403, "quotaExceeded", "quota"), kind=kind)
                    return True
                return False

            # -------------------------------------------------- GET

            def do_GET(self):
                path, q = self.route(), self.query()
                if not self.authorised():
                    return
                if path == "/youtube/v3/channels":
                    items = []
                    if mock.has_channel:
                        items = [{"id": "UCmockchannel", "snippet": {"title": "Mock Channel"},
                                  "status": {"longUploadsStatus": "allowed"},
                                  "contentDetails": {"relatedPlaylists": {"uploads": "UUmock"}}}]
                    return self.reply(200, {"items": items}, kind="channels.list")
                if path == "/youtube/v3/videos":
                    ids = [i for i in q.get("id", "").split(",") if i]
                    assert len(ids) <= 50
                    items = [mock.public(mock.videos[i]) for i in ids if i in mock.videos]
                    return self.reply(200, {"items": items}, kind="videos.list")
                if path == "/youtube/v3/playlistItems":
                    pid = q.get("playlistId")
                    if pid == "UUmock":
                        entries = [(f"UUitem{v}", v) for v in reversed(mock.order)]
                    elif pid in mock.playlists:
                        entries = mock.playlists[pid]["items"]
                    else:
                        return self.reply(404, error_body(404, "playlistNotFound", "no playlist"),
                                          kind="playlistItems.list")
                    start = int(q.get("pageToken") or 0)
                    page = entries[start:start + mock.page_size]
                    body = {"items": [{"id": iid, "snippet": {"playlistId": pid, "resourceId": {
                        "kind": "youtube#video", "videoId": vid}}, "contentDetails": {
                        "videoId": vid}} for iid, vid in page]}
                    if start + mock.page_size < len(entries):
                        body["nextPageToken"] = str(start + mock.page_size)
                    return self.reply(200, body, kind="playlistItems.list")
                if path == "/youtube/v3/captions":
                    vid = q.get("videoId")
                    items = [{"id": cid, "snippet": c["snippet"]}
                             for cid, c in mock.captions.items() if c["snippet"]["videoId"] == vid]
                    return self.reply(200, {"items": items}, kind="captions.list")
                self.reply(404, error_body(404, "notFound", path))

            # -------------------------------------------------- DELETE

            def do_DELETE(self):
                path, q = self.route(), self.query()
                if not self.authorised():
                    return
                if path == "/youtube/v3/playlistItems":
                    if self.quota("playlistItems.delete"):
                        return
                    for pl in mock.playlists.values():
                        hit = [entry for entry in pl["items"] if entry[0] == q.get("id")]
                        if hit:
                            pl["items"].remove(hit[0])
                            return self.reply(204, kind="playlistItems.delete")
                    return self.reply(404, error_body(404, "playlistItemNotFound", "x"),
                                      kind="playlistItems.delete")
                if path == "/youtube/v3/videos":
                    if self.quota("videos.delete"):
                        return
                    vid = q.get("id")
                    if vid not in mock.videos:
                        return self.reply(404, error_body(404, "videoNotFound", "x"),
                                          kind="videos.delete")
                    del mock.videos[vid]        # its playlist entries stay, as on YouTube
                    if vid in mock.order:
                        mock.order.remove(vid)
                    return self.reply(204, kind="videos.delete")
                self.reply(404, error_body(404, "notFound", path))

            # -------------------------------------------------- POST

            def do_POST(self):
                path, q = self.route(), self.query()
                if path == "/token":
                    return self.token()
                if not self.authorised():
                    return
                if path == "/upload/youtube/v3/videos":
                    return self.start_session(q)
                if path == "/upload/youtube/v3/captions":
                    return self.insert_caption(q)
                if path == "/youtube/v3/playlists":
                    if self.quota("playlists.insert"):
                        return
                    meta = json.loads(self.body())
                    pid = mock.next_id("PLmock")
                    mock.playlists[pid] = {"snippet": meta["snippet"], "status": meta["status"],
                                           "items": [], "part": q.get("part")}
                    return self.reply(200, {"id": pid, **meta}, kind="playlists.insert")
                if path == "/youtube/v3/playlistItems":
                    if self.quota("playlistItems.insert"):
                        return
                    meta = json.loads(self.body())["snippet"]
                    pl = mock.playlists.get(meta["playlistId"])
                    vid = meta["resourceId"]["videoId"]
                    if pl is None:
                        return self.reply(404, error_body(404, "playlistNotFound", "x"),
                                          kind="playlistItems.insert")
                    if vid not in mock.videos:
                        return self.reply(404, error_body(404, "videoNotFound", "x"),
                                          kind="playlistItems.insert")
                    iid = mock.next_id("PLI")
                    pl["items"].insert(meta.get("position", len(pl["items"])), (iid, vid))
                    return self.reply(200, {"id": iid, "snippet": meta},
                                      kind="playlistItems.insert")
                self.body()
                self.reply(404, error_body(404, "notFound", path))

            def token(self):
                form = {k: v[0] for k, v in urllib.parse.parse_qs(self.body().decode()).items()}
                if form.get("client_secret") not in (None, CLIENT_SECRET):
                    return self.reply(401, {"error": "invalid_client"}, kind="token")
                if form.get("grant_type") == "authorization_code":
                    digest = hashlib.sha256(form.get("code_verifier", "").encode()).digest()
                    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
                    if (form.get("code") != AUTH_CODE or challenge != mock.expected_challenge
                            or form.get("redirect_uri") != mock.expected_redirect):
                        return self.reply(400, {"error": "invalid_grant",
                                                "error_description": "Bad Request"}, kind="token")
                    return self.reply(200, {
                        "access_token": ACCESS_TOKEN, "expires_in": 3599,
                        "refresh_token": REFRESH_TOKEN, "token_type": "Bearer",
                        "scope": "https://www.googleapis.com/auth/youtube.force-ssl"}, kind="token")
                if form.get("grant_type") == "refresh_token":
                    if form.get("refresh_token") not in mock.refresh_tokens:
                        return self.reply(400, {"error": "invalid_grant", "error_description":
                                                "Token has been expired or revoked."}, kind="token")
                    mock.refresh_count += 1
                    mock.access_tokens.add(REFRESHED_TOKEN)
                    return self.reply(200, {"access_token": REFRESHED_TOKEN, "expires_in": 3599,
                                            "token_type": "Bearer"}, kind="token")
                self.reply(400, {"error": "unsupported_grant_type"}, kind="token")

            def start_session(self, q):
                if self.quota("videos.insert"):
                    return
                meta = json.loads(self.body())
                assert q.get("uploadType") == "resumable", q
                uid = mock.next_id("upl")
                mock.sessions[uid] = {"meta": meta, "params": q, "data": bytearray(),
                                      "total": int(self.headers["X-Upload-Content-Length"]),
                                      "mime": self.headers.get("X-Upload-Content-Type"),
                                      "video": None}
                location = (f"{mock.base}/upload/youtube/v3/videos?uploadType=resumable"
                            f"&upload_id={uid}")
                self.reply(200, None, {"Location": location}, kind="videos.insert")

            def multipart(self) -> tuple[dict, bytes]:
                ctype = self.headers.get("Content-Type", "")
                boundary = re.search(r"boundary=(\S+)", ctype).group(1).encode()
                parts = self.body().split(b"--" + boundary)
                meta_part, media_part = parts[1], parts[2]
                meta = json.loads(meta_part.split(b"\r\n\r\n", 1)[1].rstrip(b"\r\n"))
                return meta, media_part.split(b"\r\n\r\n", 1)[1][:-2]

            def update_caption(self, q):
                if self.quota("captions.update"):
                    return
                meta, media = self.multipart()
                cap = mock.captions.get(meta.get("id"))
                if cap is None:
                    return self.reply(404, error_body(404, "captionNotFound", "no such track"),
                                      kind="captions.update")
                cap["data"] = media
                cap.setdefault("updates", []).append({"params": q, "meta": meta})
                self.reply(200, {"id": meta["id"], "snippet": cap["snippet"]},
                           kind="captions.update")

            def insert_caption(self, q):
                if self.quota("captions.insert"):
                    return
                meta, media = self.multipart()
                snip = meta["snippet"]
                if snip["videoId"] not in mock.videos:
                    return self.reply(404, error_body(404, "videoNotFound", "x"),
                                      kind="captions.insert")
                for key in (snip["videoId"], f"{snip['videoId']}:{snip['language']}"):
                    if key in mock.caption_refuse:
                        break
                else:
                    key = None
                if key:
                    mock.caption_refuse.discard(key)
                    return self.reply(403, error_body(403, "forbidden", "video is processing"),
                                      kind="captions.insert")
                if any(c["snippet"]["videoId"] == snip["videoId"]
                       and c["snippet"]["language"] == snip["language"]
                       and c["snippet"]["name"] == snip["name"] for c in mock.captions.values()):
                    return self.reply(409, error_body(409, "captionExists", "track exists"),
                                      kind="captions.insert")
                cid = mock.next_id("CAP")
                mock.captions[cid] = {"snippet": snip, "data": media, "part": q.get("part"),
                                      "uploadType": q.get("uploadType")}
                self.reply(200, {"id": cid, "snippet": snip}, kind="captions.insert")

            # -------------------------------------------------- PUT (upload chunks)

            def do_PUT(self):
                q = self.query()
                if not self.authorised():
                    return
                if self.route() == "/upload/youtube/v3/captions":
                    return self.update_caption(q)
                session = mock.sessions.get(q.get("upload_id", ""))
                if session is None:
                    self.body()
                    return self.reply(404, error_body(404, "notFound", "no session"), kind="chunk")
                crange = self.headers.get("Content-Range", "")
                if crange.startswith("bytes */"):
                    self.body()
                    if session["video"]:
                        return self.reply(201, mock.public(mock.videos[session["video"]]),
                                          kind="status")
                    got = len(session["data"])
                    headers = {"Range": f"bytes=0-{got - 1}"} if got else {}
                    return self.reply(308, None, headers, kind="status")
                with mock.lock:
                    mock.chunk_puts += 1
                    nth = mock.chunk_puts
                if mock.hang_chunk == nth:
                    mock.hanging.set()
                    mock.release.wait(20)
                    self.close_connection = True
                    return
                data = self.body()
                if mock.fail_chunk_once == nth:
                    mock.fail_chunk_once = None
                    return self.reply(503, error_body(503, "backendError", "try again"),
                                      kind="chunk")
                m = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", crange)
                first, last, total = (int(x) for x in m.groups())
                if (first != len(session["data"]) or last - first + 1 != len(data)
                        or total != session["total"]):
                    return self.reply(400, error_body(400, "badRequest", "bad range"),
                                      kind="chunk")
                session["data"] += data
                got = len(session["data"])
                if got < total:
                    return self.reply(308, None, {"Range": f"bytes=0-{got - 1}"}, kind="chunk")
                vid = mock.next_id("MockVid", 4)
                requested = session["meta"]["status"]["privacyStatus"]
                video = mock._video(vid, session["meta"]["snippet"],
                                    mock.forced_privacy or requested, "", got,
                                    hashlib.sha256(session["data"]).hexdigest())
                video["_session"] = session
                mock.videos[vid] = video
                mock.order.append(vid)
                session["video"] = vid
                self.reply(201, mock.public(video), kind="chunk")

        return Handler
