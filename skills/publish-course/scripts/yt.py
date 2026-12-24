#!/usr/bin/env python3
"""Publish a finished video course to your own YouTube channel (YouTube Data API v3).

Uploads each episode in a course manifest as an unlisted (or private) video with the resumable
upload protocol, adds one playlist per track and the caption tracks (the track's own language and
any extra "subtitles" languages), and records the video ids in
<manifest>.state.json for the page builder. The state is written after every API step, so an
interrupted run resumes where it stopped and a second sync uploads nothing that is already up.
Stdlib only. Run `yt.py -h` for an example per command.

Files: ~/.config/publish-course/client.json (Desktop OAuth client, read), token.json (0600),
quota.json (calls per Pacific day) and hashes.json (sha256 cache by path, size and mtime).
Tokens, the client secret and Authorization headers are never printed, with --verbose included.

Checked against developers.google.com on 2026-12-06: videos.insert uses its own bucket of 100
calls a day; all other calls share 10,000 units (captions.insert 400, playlists.insert 50,
playlistItems.insert 50, list calls 1); quotas reset at midnight Pacific; resumable chunks are
multiples of 256 KiB, intermediate chunks answer 308 with `Range: bytes=0-N`, the last 201.
Checked 2026-12-10: videos.delete and playlistItems.delete cost 50 units each and answer 204;
only `retire` calls them, and only for videos this tool recorded as replaced.
Checked 2026-12-23: captions.update costs 450 units: PUT to the upload URI .../captions with
uploadType=multipart, part=snippet, a Caption body carrying the track's `id` (only
snippet.isDraft is writable) and the new file as the media part; 404 captionNotFound when the
track is gone. Only `recaption` calls it, and it never creates or deletes a track.
"""

from __future__ import annotations

import argparse
import base64
import errno
import hashlib
import http.client
import json
import math
import mimetypes
import os
import random
import re
import secrets
import sys
import time
import traceback
import unicodedata
import urllib.parse
import webbrowser
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

SCOPE = "https://www.googleapis.com/auth/youtube.force-ssl"
AUTH_URI = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URI = "https://oauth2.googleapis.com/token"
API_BASE = "https://youtube.googleapis.com/youtube/v3"
UPLOAD_BASE = "https://youtube.googleapis.com/upload/youtube/v3"
PACIFIC = ZoneInfo("America/Los_Angeles")
# Units per call (determine_quota_cost, read 2026-12-06). videos.insert is counted in its own
# bucket (UPLOADS_PER_DAY); every other kind is drawn from UNITS_PER_DAY.
COST = {"videos.insert": 1, "videos.list": 1, "captions.insert": 400, "captions.list": 50,
        "playlists.insert": 50, "playlistItems.insert": 50, "playlistItems.list": 1,
        "channels.list": 1, "videos.delete": 50, "playlistItems.delete": 50,
        "captions.update": 450}
UPLOADS_PER_DAY = 100
UNITS_PER_DAY = 10_000
CHUNK_KB = 8 * 1024             # 8 MiB, a multiple of the protocol's 256 KiB
PIECE = 8 * 1024 * 1024         # read size when hashing
SEND_PIECE = 1024 * 1024        # a chunk is streamed to the socket in pieces of this size
MAX_RETRIES = 6
RETRY_WAIT = 2.0                # first backoff in seconds, doubled per retry (--retry-wait)
RETRY_STATUS = {500, 502, 503, 504}
RATE_REASONS = {"rateLimitExceeded", "userRateLimitExceeded", "RATE_LIMIT_EXCEEDED"}
QUOTA_REASONS = {"quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded"}
CAPTION_HARD = {"contentRequired", "invalidMetadata", "nameTooLong", "uploadTooLarge"}
CAPTION_MAX = 20 * 1024 * 1024  # captions.insert: files over 20 MiB fail
LANG_RE = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*")   # a BCP-47 tag such as en or zh-TW
EXIT_OK, EXIT_PROBLEM, EXIT_USAGE, EXIT_CANARY, EXIT_QUOTA, EXIT_AUTH = 0, 1, 2, 3, 4, 5
DRIVE_HINT = ("run through skills/opus-video-pipeline/scripts/drive_run.py "
              "or point the manifest at a local copy")
NO_CHANNEL = ("This Google account has no YouTube channel. Create one at "
              "https://www.youtube.com/create_channel, then run `yt.py whoami`.")
# captionSha256 / captionUpdatedAt (also inside each "subtitles" entry) came with `recaption`;
# records written before it lack them and read as "content not known".
RECORD_KEYS = ("videoId", "bytes", "sha256", "mtime", "uploadedAt", "privacy", "captionId",
               "captionSha256", "captionUpdatedAt", "playlistItemId", "adopted", "subtitles")
SESSION_KEYS = ("uploadUrl", "uploadBytes", "uploadSha256", "uploadMtime", "uploadStartedAt")

# ---------------------------------------------------------------- output and errors

_SECRETS: set[str] = set()


def secret(value):
    """Remember a value that must never reach the terminal."""
    if isinstance(value, str) and len(value) >= 6:
        _SECRETS.add(value)
    return value


def redact(text: str) -> str:
    for value in sorted(_SECRETS, key=len, reverse=True):
        text = text.replace(value, "[redacted]")
    text = re.sub(r"(?i)(bearer\s+)\S+", r"\1[redacted]", text)
    return re.sub(r"(upload_id=)[^&\s\"']+", r"\1[redacted]", text)


def say(text: object = "") -> None:
    print(redact(str(text)), flush=True)


def warn(text: object) -> None:
    print(redact(str(text)), file=sys.stderr, flush=True)


class Stop(Exception):
    """Ends the command with an exit code and one message; the state is already saved."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


class QuotaStop(Stop):
    def __init__(self, why: str, bucket: str = "units"):
        super().__init__(EXIT_QUOTA, f"{why}. State saved; resume after midnight Pacific "
                                     f"({until_reset()} from now).")
        self.bucket = bucket            # "uploads" (videos.insert) or "units" (everything else)


class ApiError(Stop):
    def __init__(self, kind: str, status: int, reason: str, message: str):
        text = f"{kind} failed: HTTP {status}"
        text += f" {reason}" if reason else ""
        text += f": {message}" if message else ""
        super().__init__(EXIT_PROBLEM, text)
        self.kind, self.status, self.reason, self.detail = kind, status, reason, message

    @classmethod
    def parse(cls, kind: str, status: int, raw: bytes) -> ApiError:
        reason, message = "", ""
        try:
            err = json.loads(raw)["error"]
            errors = err.get("errors") or []
            reason = (errors[0].get("reason") if errors else "") or err.get("status", "")
            message = err.get("message", "")
        except (ValueError, KeyError, TypeError, AttributeError, IndexError):
            message = raw[:200].decode("utf-8", "replace").strip()
        return cls(kind, status, reason, message)


class FileReadError(Exception):
    """A local file could not be read; never retried like a network error."""

    def __init__(self, path: Path, exc: OSError):
        super().__init__(str(exc))
        self.path, self.exc = path, exc


def unreadable(path: Path, exc: OSError) -> str:
    text = f"cannot read {path}: {exc.strerror or exc}"
    if exc.errno == errno.EDEADLK:
        text += f" (Google Drive file not cached locally): {DRIVE_HINT}"
    return text


def read_stop(path: Path, exc: OSError) -> Stop:
    return Stop(EXIT_USAGE, unreadable(path, exc))


# ---------------------------------------------------------------- small helpers

def pacific_day() -> str:
    return datetime.now(PACIFIC).date().isoformat()


def until_reset() -> str:
    now = datetime.now(PACIFIC)
    midnight = datetime.combine(now.date() + timedelta(days=1), datetime.min.time(), PACIFIC)
    left = midnight.astimezone(timezone.utc) - now.astimezone(timezone.utc)
    minutes = max(0, int(left.total_seconds() // 60))
    return f"{minutes // 60}h{minutes % 60:02d}m"


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def human(size: int) -> str:
    return f"{size / 1e6:,.1f} MB"


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def fmt_duration(iso: str | None) -> str:
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", iso or "")
    if not iso or not m:
        return iso or "-"
    days, hours, minutes, seconds = (int(x or 0) for x in m.groups())
    hours += 24 * days
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes}:{seconds:02d}"


def backoff(attempt: int, retry_after: str | None = None) -> None:
    wait = RETRY_WAIT * 2 ** (attempt - 1)
    if retry_after:
        try:
            wait = max(wait, float(retry_after))
        except ValueError:
            pass
    time.sleep(min(wait, 120.0) * (1 + random.random() * 0.1))


def config_dir() -> Path:
    return Path.home() / ".config" / "publish-course"


def private_dir() -> Path:
    path = config_dir()
    path.mkdir(parents=True, exist_ok=True)
    os.chmod(path, 0o700)
    return path


def write_atomic(path: Path, text: str, mode: int = 0o644) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except ValueError as exc:
        raise Stop(EXIT_USAGE, f"{path} is not valid JSON: {exc}") from None
    except OSError as exc:
        raise read_stop(path, exc) from None


def file_stat(path: Path) -> tuple[int, float]:
    """(size, mtime); FileNotFoundError when absent, other OSError when unreadable."""
    st = os.stat(path)
    return st.st_size, st.st_mtime


# ---------------------------------------------------------------- HTTP

@dataclass
class FileSlice:
    path: Path
    offset: int
    length: int


def http_send(method: str, url: str, headers: dict, body: bytes | FileSlice = b"",
              timeout: float = 300.0) -> tuple[int, dict, bytes]:
    """One request on a fresh connection; a FileSlice body is streamed from disk."""
    parts = urllib.parse.urlsplit(url)
    cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    conn = cls(parts.netloc, timeout=timeout)
    target = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    hdrs = {"User-Agent": "publish-course-yt/1", **headers}
    if method != "GET":
        hdrs["Content-Length"] = str(body.length if isinstance(body, FileSlice) else len(body))
    try:
        conn.putrequest(method, target, skip_accept_encoding=True)
        for key, value in hdrs.items():
            conn.putheader(key, value)
        conn.endheaders()
        if isinstance(body, FileSlice):
            _stream(conn, body)
        elif body:
            conn.send(body)
        resp = conn.getresponse()
        data = resp.read()
        return resp.status, {k.lower(): v for k, v in resp.getheaders()}, data
    finally:
        conn.close()


def _stream(conn: http.client.HTTPConnection, piece: FileSlice) -> None:
    try:
        fh = open(piece.path, "rb")
    except OSError as exc:
        raise FileReadError(piece.path, exc) from None
    with fh:
        remaining = piece.length
        try:
            fh.seek(piece.offset)
        except OSError as exc:
            raise FileReadError(piece.path, exc) from None
        while remaining:
            try:
                data = fh.read(min(SEND_PIECE, remaining))
            except OSError as exc:
                raise FileReadError(piece.path, exc) from None
            if not data:
                raise FileReadError(piece.path, OSError(errno.EIO, "file shrank during upload"))
            conn.send(data)
            remaining -= len(data)


def post_form(url: str, form: dict, trace) -> tuple[int, dict]:
    """POST to the token endpoint; retries connection errors and 5xx."""
    body = urllib.parse.urlencode(form).encode()
    for attempt in range(1, 4):
        try:
            status, _, raw = http_send("POST", url, {
                "Content-Type": "application/x-www-form-urlencoded"}, body, timeout=60)
        except (OSError, http.client.HTTPException) as exc:
            trace("POST", url, type(exc).__name__)
            if attempt == 3:
                raise Stop(EXIT_PROBLEM, f"cannot reach {url} ({type(exc).__name__})") from None
            backoff(attempt)
            continue
        trace("POST", url, status)
        if status >= 500 and attempt < 3:
            backoff(attempt)
            continue
        try:
            data = json.loads(raw)
        except ValueError:
            data = {}
        return status, data if isinstance(data, dict) else {}
    raise AssertionError("unreachable")


# ---------------------------------------------------------------- sign-in

class Auth:
    def __init__(self, token_uri: str, trace):
        self.token_uri, self.trace = token_uri, trace
        self.path = config_dir() / "token.json"
        self.tok: dict | None = None

    def load(self) -> dict:
        if self.tok is None:
            try:
                tok = json.loads(self.path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                raise Stop(EXIT_AUTH, "Not signed in: run `yt.py auth` first. (Uploading has no other route here; the finished films are "
                                      "unaffected and can be uploaded by hand in YouTube Studio.)") from None
            except (ValueError, OSError):
                raise Stop(EXIT_AUTH, f"{self.path} is unreadable: run `yt.py auth` again.") from None
            for key in ("access_token", "refresh_token", "client_secret"):
                secret(tok.get(key))
            self.tok = tok
        return self.tok

    def bearer(self) -> str:
        tok = self.load()
        if not tok.get("access_token") or tok.get("expiry", 0) - time.time() < 300:
            self.refresh()
        return "Bearer " + self.tok["access_token"]

    def refresh(self) -> None:
        tok = self.load()
        if not tok.get("refresh_token"):
            raise Stop(EXIT_AUTH, "The saved sign-in has no refresh token: run `yt.py auth` again.")
        form = {"client_id": tok.get("client_id", ""), "grant_type": "refresh_token",
                "refresh_token": tok["refresh_token"]}
        if tok.get("client_secret"):
            form["client_secret"] = tok["client_secret"]
        status, data = post_form(self.token_uri, form, self.trace)
        if status == 200 and data.get("access_token"):
            tok["access_token"] = secret(data["access_token"])
            tok["expiry"] = time.time() + int(data.get("expires_in", 3600))
            if data.get("refresh_token"):
                tok["refresh_token"] = secret(data["refresh_token"])
            self.save()
            return
        if data.get("error") == "invalid_grant":
            raise Stop(EXIT_AUTH, "Google refused the saved sign-in (invalid_grant: the refresh "
                                  "token expired or was revoked; a consent screen in Testing mode "
                                  "expires it after 7 days). Run `yt.py auth` again.")
        raise Stop(EXIT_AUTH, f"Token refresh failed: HTTP {status} {data.get('error', '')} "
                              f"{data.get('error_description', '')}".rstrip()
                   + ". Run `yt.py auth` again if this persists.")

    def save(self) -> None:
        private_dir()
        write_atomic(self.path, json.dumps(self.tok, indent=2) + "\n", 0o600)
        os.chmod(self.path, 0o600)


def load_client(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Stop(EXIT_AUTH, f"No OAuth client file at {path}. In Google Cloud Console enable "
                              "'YouTube Data API v3', create an OAuth client ID of type 'Desktop "
                              f"app', download its JSON to {config_dir() / 'client.json'} (or "
                              "pass --client), and add your Google account as a test user.") from None
    except ValueError:
        raise Stop(EXIT_AUTH, f"{path} is not valid JSON.") from None
    except OSError as exc:
        raise read_stop(path, exc) from None
    if not isinstance(data, dict) or "installed" not in data:
        kind = next(iter(data), "?") if isinstance(data, dict) else "?"
        raise Stop(EXIT_AUTH, f"{path} holds a '{kind}' client; create an OAuth client of type "
                              "'Desktop app' and download that one.")
    inst = data["installed"]
    if not inst.get("client_id"):
        raise Stop(EXIT_AUTH, f"{path} has no client_id.")
    secret(inst.get("client_secret"))
    return inst


# ---------------------------------------------------------------- quota ledger

class Ledger:
    """Calls per Pacific day, kept locally; other users of the same project are not seen."""

    def __init__(self, max_uploads: int, max_units: int):
        self.path = config_dir() / "quota.json"
        self.data = read_json(self.path, {})
        self.max_uploads, self.max_units = max_uploads, max_units

    def today(self) -> dict:
        return self.data.get(pacific_day(), {"uploads": 0, "units": 0, "calls": {}})

    def _day(self) -> dict:
        return self.data.setdefault(pacific_day(), {"uploads": 0, "units": 0, "calls": {}})

    def check(self, kind: str) -> None:
        day = self.today()
        if kind == "videos.insert":
            if day.get("uploadsExhausted"):
                raise QuotaStop(f"YouTube refused uploads today ({day['uploadsExhausted']})",
                                "uploads")
            if day["uploads"] + 1 > self.max_uploads:
                raise QuotaStop(f"Today's uploads are used ({day['uploads']}/{self.max_uploads})",
                                "uploads")
            return
        if day.get("unitsExhausted"):
            raise QuotaStop(f"YouTube reported the day's quota as used ({day['unitsExhausted']})")
        if day["units"] + COST[kind] > self.max_units:
            raise QuotaStop(f"{kind} needs {COST[kind]} units and {day['units']:,} of today's "
                            f"{self.max_units:,} are used")

    def record(self, kind: str) -> None:
        day = self._day()
        calls = day.setdefault("calls", {}).setdefault(kind, {"count": 0, "units": 0})
        calls["count"] += 1
        calls["units"] += COST[kind]
        if kind == "videos.insert":
            day["uploads"] += 1
        else:
            day["units"] += COST[kind]
        self.save()

    def exhausted(self, kind: str, reason: str) -> None:
        self._day()["uploadsExhausted" if kind == "videos.insert" else "unitsExhausted"] = reason
        self.save()

    def save(self) -> None:
        private_dir()
        keep = sorted(self.data)[-40:]
        self.data = {day: self.data[day] for day in keep}
        write_atomic(self.path, dump_ledger(self.data))


def dump_ledger(data: dict) -> str:
    """JSON with one line per call kind."""
    days = []
    for day in sorted(data):
        entry = data[day]
        fields = [f'    {json.dumps(k)}: {json.dumps(v)}' for k, v in entry.items() if k != "calls"]
        calls = entry.get("calls") or {}
        if calls:
            rows = ",\n".join(f"      {json.dumps(kind)}: {json.dumps(calls[kind])}"
                              for kind in sorted(calls))
            fields.append('    "calls": {\n' + rows + "\n    }")
        days.append(f"  {json.dumps(day)}: {{\n" + ",\n".join(fields) + "\n  }")
    return "{\n" + ",\n".join(days) + "\n}\n" if days else "{}\n"


# ---------------------------------------------------------------- sha256 cache

class Hashes:
    def __init__(self):
        self.path = config_dir() / "hashes.json"
        try:
            self.data = read_json(self.path, {})
        except Stop:
            self.data = {}

    def sha256(self, path: Path, size: int, mtime: float, label: str) -> str:
        """Raises FileReadError when the file cannot be read."""
        key = str(path.absolute())
        hit = self.data.get(key)
        if hit and hit.get("size") == size and hit.get("mtime") == mtime:
            return hit["sha256"]
        warn(f"  hashing {label} ({human(size)}) ...")
        digest = hashlib.sha256()
        try:
            with open(path, "rb") as fh:
                while piece := fh.read(PIECE):
                    digest.update(piece)
        except OSError as exc:
            raise FileReadError(path, exc) from None
        value = digest.hexdigest()
        self.data[key] = {"size": size, "mtime": mtime, "sha256": value}
        private_dir()
        write_atomic(self.path, json.dumps(self.data, ensure_ascii=False, indent=1) + "\n")
        return value


# ---------------------------------------------------------------- API client

class YouTube:
    def __init__(self, args, ledger: Ledger):
        self.api_base = args.api_base.rstrip("/")
        self.upload_base = args.upload_base.rstrip("/")
        self.verbose, self.ledger = args.verbose, ledger
        self.chunk = args.chunk_kb * 1024
        self.auth = Auth(args.token_uri, self.trace)

    def trace(self, method: str, url: str, status) -> None:
        if self.verbose:
            warn(f"  {method} {url} -> {status}")

    def call(self, kind: str, method: str, url: str, params: dict | None = None,
             body: dict | bytes | None = None, headers: dict | None = None):
        """One API call with quota check, ledger entry, token refresh and retries."""
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        hdrs = dict(headers or {})
        data = b""
        if isinstance(body, dict):
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json; charset=UTF-8")
        elif body is not None:
            data = body
        failures, refreshed = 0, False
        while True:
            self.ledger.check(kind)
            hdrs["Authorization"] = self.auth.bearer()
            try:
                status, rh, raw = http_send(method, url, hdrs, data)
            except (OSError, http.client.HTTPException) as exc:
                self.trace(method, url, type(exc).__name__)
                failures += 1
                if failures > MAX_RETRIES:
                    raise Stop(EXIT_PROBLEM, f"{kind}: no answer after {MAX_RETRIES} retries "
                                             f"({type(exc).__name__}); state saved, run again") from None
                backoff(failures)
                continue
            self.trace(method, url, status)
            self.ledger.record(kind)
            if 200 <= status < 300:
                return status, rh, (json.loads(raw) if raw.strip() else {})
            err = ApiError.parse(kind, status, raw)
            if status == 401 and not refreshed:
                refreshed = True
                self.auth.refresh()
                continue
            if err.reason in QUOTA_REASONS:
                self.ledger.exhausted(kind, err.reason)
                raise QuotaStop(quota_note(kind, err.reason),
                                "uploads" if kind == "videos.insert" else "units")
            if status in RETRY_STATUS or status == 429 or err.reason in RATE_REASONS:
                failures += 1
                if failures <= MAX_RETRIES:
                    backoff(failures, rh.get("retry-after"))
                    continue
            raise err

    def get(self, kind: str, path: str, params: dict) -> dict:
        return self.call(kind, "GET", f"{self.api_base}/{path}", params)[2]

    def post(self, kind: str, path: str, params: dict, body: dict) -> dict:
        return self.call(kind, "POST", f"{self.api_base}/{path}", params, body)[2]

    def delete(self, kind: str, path: str, item_id: str, gone: str) -> bool:
        """False when YouTube answers that it is already gone (404 with reason `gone`)."""
        try:
            self.call(kind, "DELETE", f"{self.api_base}/{path}", {"id": item_id})
        except ApiError as err:
            if err.status == 404 and err.reason == gone:
                return False
            raise
        return True

    def paged(self, kind: str, path: str, params: dict):
        token = None
        while True:
            page = self.get(kind, path, {**params, "maxResults": 50,
                                         **({"pageToken": token} if token else {})})
            yield from page.get("items", [])
            token = page.get("nextPageToken")
            if not token:
                return

    def channel(self, parts: str) -> dict | None:
        try:
            items = self.get("channels.list", "channels", {"part": parts, "mine": "true"})
        except ApiError as err:
            if err.reason == "youtubeSignupRequired":
                return None
            raise
        return (items.get("items") or [None])[0]

    def videos(self, ids: list[str], parts: str) -> dict[str, dict]:
        found: dict[str, dict] = {}
        for i in range(0, len(ids), 50):
            page = self.get("videos.list", "videos", {"part": parts, "id": ",".join(ids[i:i + 50])})
            for item in page.get("items", []):
                found[item["id"]] = item
        return found

    def caption_media(self, kind: str, method: str, meta: dict, data: bytes) -> dict:
        """captions.insert or captions.update: JSON metadata and the file as one multipart body."""
        boundary = "publish-course-" + secrets.token_hex(12)
        body = b"".join([
            f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode(),
            json.dumps(meta, ensure_ascii=False).encode("utf-8"), b"\r\n",
            f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n".encode(),
            data, b"\r\n", f"--{boundary}--\r\n".encode()])
        return self.call(kind, method, f"{self.upload_base}/captions",
                         {"uploadType": "multipart", "part": "snippet"}, body,
                         {"Content-Type": f"multipart/related; boundary={boundary}"})[2]

    def insert_caption(self, video_id: str, lang: str, name: str, data: bytes) -> dict:
        return self.caption_media("captions.insert", "POST", {"snippet": {
            "videoId": video_id, "language": lang, "name": name, "isDraft": False}}, data)

    def update_caption(self, caption_id: str, data: bytes) -> dict:
        """New content for an existing track; its id, language and name stay. isDraft is the
        only writable field and is sent as sync sets it (published)."""
        return self.caption_media("captions.update", "PUT", {
            "id": caption_id, "snippet": {"isDraft": False}}, data)

    # -- resumable upload

    def _put(self, url: str, path: Path, size: int, piece: tuple[int, int] | None, mime: str):
        hdrs = {"Authorization": self.auth.bearer()}
        if piece is None:
            hdrs["Content-Range"] = f"bytes */{size}"
            body: bytes | FileSlice = b""
        else:
            offset, length = piece
            hdrs["Content-Range"] = f"bytes {offset}-{offset + length - 1}/{size}"
            hdrs["Content-Type"] = mime
            body = FileSlice(path, offset, length)
        result = http_send("PUT", url, hdrs, body)
        self.trace("PUT", f"{url} [{hdrs['Content-Range']}]", result[0])
        return result

    def upload(self, path: Path, size: int, mime: str, meta: dict, session: str | None,
               on_session) -> dict:
        """Resumable upload in self.chunk pieces; on_session(url) persists a new session URL
        before the first byte is sent. Returns the video resource."""
        url, offset = session, (None if session else 0)
        failures = restarts = 0
        while True:
            if url is None:
                params = {"uploadType": "resumable", "part": "snippet,status",
                          "notifySubscribers": "false"}
                _, rh, _ = self.call("videos.insert", "POST", f"{self.upload_base}/videos", params,
                                     meta, {"X-Upload-Content-Length": str(size),
                                            "X-Upload-Content-Type": mime})
                url = rh.get("location")
                if not url:
                    raise Stop(EXIT_PROBLEM, "videos.insert: the session answer had no Location")
                on_session(url)
                offset = 0
            start = offset if offset is not None and offset < size else None
            why = ""
            try:
                piece = None if start is None else (start, min(self.chunk, size - start))
                status, rh, raw = self._put(url, path, size, piece, mime)
            except FileReadError as exc:
                raise read_stop(exc.path, exc.exc) from None
            except (OSError, http.client.HTTPException) as exc:
                self.trace("PUT", url, type(exc).__name__)
                status, rh, raw, why = None, {}, b"", type(exc).__name__
            if status in (200, 201):
                return json.loads(raw)
            if status == 308:
                nxt = next_byte(rh.get("range"))
                if start is None:
                    offset = nxt
                    if nxt < size:
                        continue
                    status, why = None, "all bytes sent but no final answer"
                elif nxt > start:
                    failures, offset = 0, nxt
                    continue
                else:
                    status, why = None, "chunk not accepted"
            if status in (404, 410):
                restarts += 1
                if restarts > 2:
                    raise Stop(EXIT_PROBLEM, f"the upload session for {path.name} keeps "
                                             "disappearing (HTTP 404); run sync again later")
                warn("  the upload session has expired; starting a new one")
                url = None
                continue
            if status == 401 and failures < MAX_RETRIES:
                failures += 1
                self.auth.refresh()
                offset = None
                continue
            if status is None or status in RETRY_STATUS or status == 429:
                failures += 1
                if failures > MAX_RETRIES:
                    raise Stop(EXIT_PROBLEM, f"upload of {path.name} failed {MAX_RETRIES} times "
                                             f"in a row (last: {why or status}); the session is "
                                             "saved, run sync again to resume")
                warn(f"  upload interrupted ({why or status}); retry {failures}/{MAX_RETRIES}")
                backoff(failures, rh.get("retry-after"))
                offset = None
                continue
            err = ApiError.parse("videos.insert", status, raw)
            if err.reason in QUOTA_REASONS:
                self.ledger.exhausted("videos.insert", err.reason)
                raise QuotaStop(quota_note("videos.insert", err.reason), "uploads")
            raise err


def next_byte(value: str | None) -> int:
    m = re.match(r"bytes=(\d+)-(\d+)", value or "")
    return int(m.group(2)) + 1 if m else 0


def quota_note(kind: str, reason: str) -> str:
    if reason == "uploadLimitExceeded":
        return ("YouTube refused the upload: uploadLimitExceeded (the channel's daily upload "
                "limit, separate from the project's API quota)")
    return f"YouTube refused {kind}: {reason}"


# ---------------------------------------------------------------- manifest and state

@dataclass
class Subtitle:
    """One extra caption language of an episode (track "subtitles" + episode "subtitles")."""
    lang: str
    name: str
    captions: Path | None
    transcript: Path | None


@dataclass
class Episode:
    key: str
    track: dict
    n: int
    title: str
    yt_title: str
    description: str
    video: Path | None              # None: listed in the manifest before its film exists
    captions: Path | None
    transcript: Path | None
    subs: list[Subtitle] = field(default_factory=list)

    @property
    def lang(self) -> str:
        return self.track["lang"]


class Course:
    def __init__(self, path: Path, allow_public: bool):
        self.path = path.absolute()
        raw = read_json(self.path, None)
        if raw is None:
            raise Stop(EXIT_USAGE, f"no manifest at {self.path}")
        if not isinstance(raw, dict) or not isinstance(raw.get("tracks"), list) or not raw["tracks"]:
            raise Stop(EXIT_USAGE, f"{self.path}: the manifest needs a non-empty \"tracks\" list")
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.slug = str(raw.get("slug") or self.path.stem)
        self.privacy = raw.get("privacy", "unlisted")
        if self.privacy == "public" and not allow_public:
            self.errors.append('privacy "public" is refused without --allow-public')
        elif self.privacy not in ("unlisted", "private", "public"):
            self.errors.append(f'privacy must be "unlisted" or "private", not {self.privacy!r}')
        category = raw.get("category")
        self.category = None if category is None else str(category)
        if self.category is not None and not self.category.isdigit():
            self.errors.append(f"category must be a YouTube category id such as \"27\", not {category!r}")
        name = self.path.name
        stem = name[:-5] if name.endswith(".json") else name
        self.state_path = self.path.with_name(stem + ".state.json")
        self.tracks: list[dict] = []
        self.episodes: list[Episode] = []
        self.by_track: dict[str, list[Episode]] = {}
        for ti, track in enumerate(raw["tracks"]):
            self._track(ti, track)
        self.by_key = {e.key: e for e in self.episodes}

    def _track(self, ti: int, t) -> None:
        where = f"tracks[{ti}]"
        if not isinstance(t, dict):
            raise Stop(EXIT_USAGE, f"{where} must be an object")
        for field in ("key", "lang", "course_title", "episode_label", "yt_title", "playlist_title"):
            if not isinstance(t.get(field), str) or not t[field].strip():
                raise Stop(EXIT_USAGE, f"{where}: \"{field}\" must be a non-empty string")
        key = t["key"]
        if not re.fullmatch(r"[A-Za-z0-9_]+", key) or key in self.by_track:
            raise Stop(EXIT_USAGE, f"{where}: track key {key!r} must be unique letters/digits")
        episodes = t.get("episodes")
        if not isinstance(episodes, list) or not episodes:
            raise Stop(EXIT_USAGE, f"{where} ({key}): \"episodes\" must be a non-empty list")
        self.tracks.append(t)
        self.by_track[key] = []
        caption_name = t.get("caption_name")
        sub_names = self._subtitles(key, t)
        sub_named: set[str] = set()
        for ei, e in enumerate(episodes):
            spot = f"{where}.episodes[{ei}]"
            if not isinstance(e, dict) or not isinstance(e.get("n"), int) or e["n"] < 1:
                raise Stop(EXIT_USAGE, f"{spot}: \"n\" must be a positive integer")
            if not isinstance(e.get("title"), str) or not isinstance(e.get("video") or "", str):
                raise Stop(EXIT_USAGE, f"{spot}: \"title\" and \"video\" must be strings (leave "
                                       "\"video\" out while there is no film)")
            ekey = f"{key}-{e['n']:02d}"
            if any(x.key == ekey for x in self.by_track[key]):
                raise Stop(EXIT_USAGE, f"{spot}: episode {ekey} appears twice")
            if not e.get("video"):          # nothing to upload; its text is checked when it has a film
                self.by_track[key].append(Episode(ekey, t, e["n"], e["title"], "", "", None, None, None))
                continue
            label = self._fill(t["episode_label"], {"n": e["n"], "course": t["course_title"]},
                               f"{ekey} episode_label")
            fields = {"course": t["course_title"], "label": label, "title": e["title"], "n": e["n"]}
            yt_title = self._fill(t["yt_title"], fields, f"{ekey} yt_title")
            # an episode's own "description" replaces the track's (a chapter list belongs to one film)
            pattern = e.get("description") if isinstance(e.get("description"), str) else t.get("description")
            description = self._fill(pattern or "", fields, f"{ekey} description")
            self._check_text(ekey, yt_title, description)
            ep = Episode(ekey, t, e["n"], e["title"], yt_title, description,
                         self._path(e["video"]), self._path(e.get("captions")),
                         self._path(e.get("transcript")))
            if "subtitles" in e:
                ep.subs = self._episode_subtitles(ekey, key, e["subtitles"], sub_names)
            for sub in ep.subs:
                if sub.captions is not None and not sub.name and sub.lang not in sub_named:
                    sub_named.add(sub.lang)
                    self.errors.append(f"{key}: subtitles {sub.lang}: \"caption_name\" is needed "
                                       "for caption tracks")
            if ep.captions is not None:
                if not isinstance(caption_name, str) or not caption_name.strip():
                    self.errors.append(f"{key}: \"caption_name\" is needed for caption tracks")
                    caption_name = "?"
                elif len(caption_name.encode("utf-8")) > 150:
                    self.errors.append(f"{key}: caption_name is over 150 UTF-8 bytes")
            self.by_track[key].append(ep)
        self.by_track[key].sort(key=lambda x: x.n)
        self.episodes += self.by_track[key]

    def _subtitles(self, key: str, t: dict) -> dict[str, str]:
        """Track "subtitles" as {lang: caption_name or ""}; problems go to self.errors."""
        raw = t.get("subtitles")
        if raw is None:
            return {}
        if not isinstance(raw, list):
            self.errors.append(f"{key}: \"subtitles\" must be a list of objects")
            return {}
        names: dict[str, str] = {}
        for si, sub in enumerate(raw):
            where = f"{key}: subtitles[{si}]"
            lang = sub.get("lang") if isinstance(sub, dict) else None
            if not isinstance(lang, str) or not LANG_RE.fullmatch(lang):
                self.errors.append(f"{where}: \"lang\" must be a language code such as \"en\"")
                continue
            if lang.lower() == t["lang"].lower():
                self.errors.append(f"{where}: lang {lang} is the track's own language; its "
                                   "captions belong in the episode's \"captions\"")
                continue
            if lang in names:
                self.errors.append(f"{where}: lang {lang} appears twice")
                continue
            name = sub.get("caption_name")
            if name is not None and (not isinstance(name, str) or not name.strip()):
                self.errors.append(f"{where}: \"caption_name\" must be a non-empty string")
                name = "?"
            elif isinstance(name, str) and len(name.encode("utf-8")) > 150:
                self.errors.append(f"{where}: caption_name is over 150 UTF-8 bytes")
            names[lang] = name or ""
        return names

    def _episode_subtitles(self, ekey: str, key: str, raw, names: dict[str, str]) -> list[Subtitle]:
        if not isinstance(raw, dict):
            self.errors.append(f"{ekey}: \"subtitles\" must be an object keyed by language")
            return []
        subs = []
        for lang, entry in raw.items():
            if lang not in names:
                self.errors.append(f"{ekey}: subtitles {lang!r} is not in track {key}'s "
                                   f"\"subtitles\" (it has: {', '.join(names) or 'none'})")
                continue
            if not isinstance(entry, dict):
                self.errors.append(f"{ekey}: subtitles {lang} must be an object")
                continue
            paths = {}
            for kind in ("captions", "transcript"):
                value = entry.get(kind)
                if value is not None and not isinstance(value, str):
                    self.errors.append(f"{ekey}: subtitles {lang} {kind} must be a path")
                    value = None
                paths[kind] = self._path(value)
            subs.append(Subtitle(lang, names[lang], paths["captions"], paths["transcript"]))
        return subs

    def _path(self, value) -> Path | None:
        if not value:
            return None
        path = Path(str(value)).expanduser()
        return path if path.is_absolute() else self.path.parent / path

    def _fill(self, template: str, fields: dict, where: str) -> str:
        try:
            return template.format_map(fields)
        except (KeyError, IndexError, ValueError, AttributeError) as exc:
            self.errors.append(f"{where}: cannot fill {template!r} ({type(exc).__name__}: {exc}); "
                               "fields are {course} {label} {title} {n}, write {{ }} for braces")
            return template

    def _check_text(self, key: str, title: str, description: str) -> None:
        if not 1 <= len(title) <= 100:
            self.errors.append(f"{key}: YouTube title is {len(title)} characters (1-100): {title}")
        if "<" in title or ">" in title:
            self.errors.append(f"{key}: YouTube title may not contain < or >: {title}")
        if len(description) > 5000:
            self.errors.append(f"{key}: description is {len(description)} characters (max 5,000)")
        elif len(description.encode("utf-8")) > 5000:
            self.warnings.append(f"{key}: description is {len(description.encode('utf-8'))} UTF-8 "
                                 "bytes; the docs allow 5,000 characters, older docs said bytes")
        if "<" in description or ">" in description:
            self.errors.append(f"{key}: description may not contain < or >")

    def check_files(self) -> None:
        """Warnings for side files; video files are judged per episode by assess()."""
        for e in self.episodes:
            files = [(e.key, "captions", e.captions), (e.key, "transcript", e.transcript)]
            files += [(f"{e.key} {s.lang}", kind, path) for s in e.subs
                      for kind, path in (("captions", s.captions), ("transcript", s.transcript))]
            for where, kind, path in files:
                if path is None:
                    continue
                try:
                    size, _ = file_stat(path)
                except FileNotFoundError:
                    self.warnings.append(f"{where}: {kind} file missing: {path}")
                    continue
                except OSError as exc:
                    self.warnings.append(f"{where}: {unreadable(path, exc)}")
                    continue
                if kind == "captions" and size > CAPTION_MAX:
                    self.errors.append(f"{where}: captions file is over 20 MiB: {path}")

    def select(self, only: str | None) -> list[Episode]:
        if not only:
            return list(self.episodes)
        want = [k.strip() for k in only.split(",") if k.strip()]
        unknown = [k for k in want if k not in self.by_key]
        if unknown:
            raise Stop(EXIT_USAGE, f"--only: no episode {', '.join(unknown)} "
                                   f"(keys look like {self.episodes[0].key})")
        return [e for e in self.episodes if e.key in want]


class State:
    def __init__(self, path: Path):
        self.path = path
        data = read_json(path, {})
        if not isinstance(data, dict):
            raise Stop(EXIT_USAGE, f"{path} is not a state file")
        for key in ("channel", "playlists", "episodes"):
            data.setdefault(key, {})
        self.data = data

    def get(self, key: str) -> dict:
        return self.data["episodes"].get(key, {})

    def rec(self, key: str) -> dict:
        return self.data["episodes"].setdefault(key, {})

    def video_ids(self) -> set[str]:
        ids = set()
        for rec in self.data["episodes"].values():
            ids.add(rec.get("videoId"))
            ids.update(p.get("videoId") for p in rec.get("previous", []))
        ids.discard(None)
        return ids

    def save(self) -> None:
        self.data["episodes"] = {k: v for k, v in self.data["episodes"].items() if v}
        try:
            write_atomic(self.path, json.dumps(self.data, ensure_ascii=False, indent=2) + "\n")
        except OSError as exc:
            raise Stop(EXIT_USAGE, f"cannot write {self.path}: {exc.strerror or exc}") from None


def assess(e: Episode, rec: dict, hashes: Hashes) -> tuple[str, dict]:
    """(action, info): up, upload, resume, changed, missing, unreadable or no film.

    Files already up are only stat'ed (opening a Drive file can download all of it); a file
    that is going to be uploaded is opened once so an unreadable one is caught early."""
    if e.video is None:
        return "no film", {}
    try:
        size, mtime = file_stat(e.video)
    except FileNotFoundError:
        return "missing", {}
    except OSError as exc:
        return "unreadable", {"error": unreadable(e.video, exc)}
    info: dict = {"size": size, "mtime": mtime}
    try:
        action = _decide(e, rec, hashes, info)
        if action != "up":
            with open(e.video, "rb"):   # a Drive file that is not cached fails here (EDEADLK)
                pass
    except FileReadError as exc:
        return "unreadable", {"error": unreadable(exc.path, exc.exc)}
    except FileNotFoundError:
        return "missing", {}
    except OSError as exc:
        return "unreadable", {"error": unreadable(e.video, exc)}
    return action, info


def _decide(e: Episode, rec: dict, hashes: Hashes, info: dict) -> str:
    size, mtime = info["size"], info["mtime"]
    if rec.get("uploadUrl") and rec.get("uploadBytes") == size:
        same = rec.get("uploadMtime") == mtime
        if not same:
            info["sha256"] = hashes.sha256(e.video, size, mtime, e.key)
            same = info["sha256"] == rec.get("uploadSha256")
        if same:
            return "resume"
    if not rec.get("videoId"):
        return "upload"
    if rec.get("bytes") == size and rec.get("mtime") == mtime:
        return "up"
    if rec.get("bytes") is None and rec.get("sha256") is None:
        return "up"                         # adopted without file details
    if rec.get("sha256") and rec.get("bytes") == size:
        info["sha256"] = info.get("sha256") or hashes.sha256(e.video, size, mtime, e.key)
        if info["sha256"] == rec["sha256"]:
            info["touched"] = True          # same bytes, new mtime
            return "up"
    return "changed"


# ---------------------------------------------------------------- plan

ROW_LABEL = {"upload": "upload", "resume": "resume upload", "changed": "file changed"}


def no_film_note(rec: dict) -> str:
    """What the record of an episode without a film holds: an older film's video, left as it is."""
    return f"no film yet; the recorded video {rec['videoId']} stays as it is" if rec.get("videoId") \
        else "no film yet"


def row(key: str, what: str, size: str = "", detail: str = "") -> str:
    return f"  {key:<8} {what:<14} {size:>10}  {detail}".rstrip()


def load_course(args, allow_public: bool) -> Course:
    course = Course(Path(args.manifest), allow_public)
    course.check_files()
    for text in course.warnings:
        warn(f"warning: {text}")
    return course


def cmd_plan(args) -> int:
    course = load_course(args, args.allow_public)
    if course.errors:
        for text in course.errors:
            warn(f"error: {text}")
        return EXIT_USAGE
    selected = course.select(args.only)
    state, hashes = State(course.state_path), Hashes()
    ledger = Ledger(args.uploads_per_day, args.units_per_day)
    say(f"{course.slug}: {len(selected)} episode(s), privacy {course.privacy}; "
        f"state {course.state_path}")
    has_video = {e.key: bool(e.video and state.get(e.key).get("videoId")) for e in course.episodes}
    fresh: set[str] = set()
    steps: list[tuple[str, int, int]] = []
    missing, unreadable_keys, next_day, upload_bytes = [], [], [], 0
    day = ledger.today()
    uploads_left = 0 if day.get("uploadsExhausted") else max(0, ledger.max_uploads - day["uploads"])
    if not state.data["channel"].get("id") and any(e.video for e in selected):
        steps.append(("channel lookup", 0, 1))
    for e in selected:
        rec = state.get(e.key)
        action, info = assess(e, rec, hashes)
        size = human(info["size"]) if "size" in info else ""
        if action == "missing":
            missing.append(e.key)
            say(row(e.key, "file missing", "", str(e.video)))
        elif action == "unreadable":
            unreadable_keys.append(e.key)
            say(row(e.key, "cannot read", "", info["error"]))
        elif action == "no film":
            say(row(e.key, "skipped", "", no_film_note(rec)))
        elif action == "up":
            say(row(e.key, "already up", "", rec["videoId"] + pending(e, rec, args)))
        elif args.limit is not None and len(fresh) >= args.limit:
            say(row(e.key, "after --limit", size, "waits for a later run"))
        elif len(fresh) >= uploads_left:
            next_day.append(e.key)
            say(row(e.key, "next day", size, "today's uploads are used"))
        else:
            fresh.add(e.key)
            has_video[e.key] = True
            upload_bytes += info["size"]
            steps.append((f"upload {e.key}", 1, 1))
            detail = {"upload": e.yt_title,
                      "resume": f"session from {rec.get('uploadStartedAt', '?')}",
                      "changed": f"new video; {rec.get('videoId')} stays as it is"}[action]
            say(row(e.key, ROW_LABEL[action], size, detail))
    keys = {e.key for e in selected}
    n_lists = n_items = n_captions = n_extra = 0
    if not args.no_playlists:
        for t in course.tracks:
            todo = []
            for e in course.by_track[t["key"]]:
                if e.video is None:         # does not hold up the episodes after it
                    continue
                if not has_video[e.key]:
                    break
                if e.key in keys and (e.key in fresh or not state.get(e.key).get("playlistItemId")):
                    todo.append(e.key)
            if not todo:
                continue
            if not state.data["playlists"].get(t["key"]):
                n_lists += 1
                steps.append((f"playlist {t['key']}", 0, 50))
            else:
                listed = sum(1 for e in course.by_track[t["key"]]
                             if state.get(e.key).get("playlistItemId"))
                steps.append((f"read playlist {t['key']}", 0, max(1, math.ceil(listed / 50))))
            n_items += len(todo)
            steps += [(f"playlist item {k}", 0, 50) for k in todo]
    if not args.no_captions:
        for e in selected:
            rec = state.get(e.key)
            if (e.captions and has_video[e.key] and caption_readable(e)
                    and (e.key in fresh or not rec.get("captionId"))):
                n_captions += 1
                steps.append((f"caption {e.key}", 0, COST["captions.insert"]))
        for e in selected:                  # sync adds these after every main caption track
            rec = state.get(e.key)
            for sub in e.subs:
                if (sub.captions and has_video[e.key] and readable(sub.captions)
                        and (e.key in fresh or not sub_record(rec, sub.lang).get("captionId"))):
                    n_extra += 1
                    steps.append((f"caption {e.key} {sub.lang}", 0, COST["captions.insert"]))
    need_up, need_units = sum(s[1] for s in steps), sum(s[2] for s in steps)
    extra = (f" (+{n_extra} in other languages, {n_extra * COST['captions.insert']:,} units)"
             if n_extra else "")
    say(f"Work: {len(fresh)} upload(s) ({human(upload_bytes)}), {n_lists} playlist(s) to create, "
        f"{n_items} playlist item(s), {n_captions} caption track(s){extra}.")
    say(f"Quota: this run needs {need_up} upload(s) and about {need_units:,} units; today "
        f"(Pacific {pacific_day()}) {day['uploads']}/{ledger.max_uploads} uploads and "
        f"{day['units']:,}/{ledger.max_units:,} units are used.")
    used_units, stop_at = day["units"], None
    for label, _, cn in steps:
        if day.get("unitsExhausted") or used_units + cn > ledger.max_units:
            stop_at = label
            break
        used_units += cn
    if next_day:
        say(f"Today's uploads run out before {next_day[0]}: sync uploads what fits, adds its "
            "playlist items and captions, then stops (exit 4).")
    if stop_at:
        say(f"Today's quota runs out at: {stop_at}. Sync stops there (exit 4).")
    if next_day or stop_at:
        say(f"Run it again after midnight Pacific ({until_reset()} from now).")
    elif steps:
        say("Fits in today's quota.")
    else:
        say("Nothing to do.")
    if unreadable_keys:
        warn(f"cannot read: {', '.join(unreadable_keys)}")
        return EXIT_USAGE
    return EXIT_PROBLEM if missing else EXIT_OK


def caption_readable(e: Episode) -> bool:
    return readable(e.captions)


def readable(path: Path) -> bool:
    try:
        file_stat(path)
        return True
    except OSError:
        return False


def sub_record(rec: dict, lang: str) -> dict:
    """The state of one extra caption language: rec["subtitles"][lang], {} when absent."""
    subs = rec.get("subtitles")
    entry = subs.get(lang) if isinstance(subs, dict) else None
    return entry if isinstance(entry, dict) else {}


def pending(e: Episode, rec: dict, args) -> str:
    parts = []
    if not args.no_playlists and not rec.get("playlistItemId"):
        parts.append("playlist item to add")
    if not args.no_captions and e.captions and not rec.get("captionId"):
        parts.append("caption to add" + (f" (last try: {rec['captionError']})"
                                         if rec.get("captionError") else ""))
    if not args.no_captions:
        for sub in e.subs:
            got = sub_record(rec, sub.lang)
            if sub.captions and not got.get("captionId"):
                parts.append(f"{sub.lang} caption to add" + (f" (last try: {got['captionError']})"
                                                             if got.get("captionError") else ""))
    return f"  ({'; '.join(parts)})" if parts else ""


# ---------------------------------------------------------------- sync

class Sync:
    def __init__(self, args, course: Course, selected: list[Episode]):
        self.args, self.course, self.selected = args, course, selected
        self.state, self.hashes = State(course.state_path), Hashes()
        self.yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
        self.uploaded: list[str] = []
        self.items = self.captions_added = 0
        self.missing: list[str] = []
        self.limited: list[str] = []
        self.no_film: list[str] = []
        self.retry_later: list[str] = []
        self.failed: list[str] = []
        self.notes: list[str] = []
        self.upload_stop: QuotaStop | None = None

    def save(self) -> None:
        self.state.save()

    def probe(self) -> None:
        """Fail before any API call when a video that needs uploading cannot be read."""
        for e in self.selected:
            action, info = assess(e, self.state.get(e.key), self.hashes)
            if action == "unreadable":
                raise Stop(EXIT_USAGE, info["error"])

    def run(self) -> int:
        self.probe()
        try:
            self.ensure_channel()
            self.upload_all()
            if not self.args.no_playlists:
                self.playlists()
            if not self.args.no_captions:
                self.captions()
            if self.upload_stop:            # uploads have their own bucket: the rest ran first
                raise self.upload_stop
        except Stop:
            self.save()
            self.report()
            raise
        self.save()
        return self.report()

    def ensure_channel(self) -> None:
        if self.state.data["channel"].get("id") or not any(e.video for e in self.selected):
            return
        item = self.yt.channel("snippet,status")
        if item is None:
            raise Stop(EXIT_PROBLEM, NO_CHANNEL)
        self.state.data["channel"] = {"id": item["id"], "title": item["snippet"]["title"]}
        self.save()
        status = item.get("status", {}).get("longUploadsStatus")
        if status and status != "allowed":
            warn(f"note: longUploadsStatus is {status}: videos over 15 minutes are refused until "
                 "the channel is verified (https://www.youtube.com/verify)")

    def upload_all(self) -> None:
        for e in self.selected:
            rec = self.state.get(e.key)
            action, info = assess(e, rec, self.hashes)
            if action == "missing":
                self.missing.append(e.key)
                warn(f"{e.key}: file missing, skipped: {e.video}")
            elif action == "unreadable":
                raise Stop(EXIT_USAGE, info["error"])
            elif action == "no film":
                self.no_film.append(e.key)
            elif action == "up":
                if info.get("touched"):
                    self.state.rec(e.key)["mtime"] = info["mtime"]
                    self.save()
            elif self.args.limit is not None and len(self.uploaded) >= self.args.limit:
                self.limited.append(e.key)
            else:
                try:
                    self.upload_one(e, action, info)
                except QuotaStop as stop:
                    if stop.bucket != "uploads":
                        raise
                    self.upload_stop = stop
                    self.notes.append(f"uploads stopped for today at {e.key}; playlists and "
                                      "captions continue for the videos already up")
                    return

    def upload_one(self, e: Episode, action: str, info: dict) -> None:
        rec = self.state.rec(e.key)
        size, mtime = info["size"], info["mtime"]
        try:
            sha = info.get("sha256") or self.hashes.sha256(e.video, size, mtime, e.key)
        except FileReadError as exc:
            raise read_stop(exc.path, exc.exc) from None
        session = rec.get("uploadUrl") if action == "resume" else None
        if not session:
            for key in SESSION_KEYS:
                rec.pop(key, None)
        mime = mimetypes.guess_type(e.video.name)[0] or ""
        mime = mime if mime.startswith("video/") else "application/octet-stream"
        snippet = {"title": e.yt_title, "description": e.description,
                   "defaultLanguage": e.lang, "defaultAudioLanguage": e.lang}
        if self.course.category:
            snippet["categoryId"] = self.course.category
        meta = {"snippet": snippet, "status": {"privacyStatus": self.course.privacy,
                                               "selfDeclaredMadeForKids": False,
                                               "embeddable": True}}

        def on_session(url: str) -> None:
            rec.update(uploadUrl=url, uploadBytes=size, uploadSha256=sha, uploadMtime=mtime,
                       uploadStartedAt=now_iso())
            self.save()

        verb = {"resume": "resuming", "changed": "uploading a new version of"}.get(action, "uploading")
        say(f"{e.key}: {verb} {e.video.name} ({human(size)})")
        try:
            video = self.yt.upload(e.video, size, mime, meta, session, on_session)
        except ApiError:
            for key in SESSION_KEYS:
                rec.pop(key, None)
            self.save()
            raise
        vid = video["id"]
        got = (video.get("status") or {}).get("privacyStatus")
        old = rec.get("videoId")
        previous = list(rec.get("previous", []))
        if old:
            prev = {k: rec[k] for k in RECORD_KEYS if k in rec}
            prev["replacedAt"] = now_iso()
            previous.append(prev)
        for key in RECORD_KEYS + SESSION_KEYS + ("captionError",):
            rec.pop(key, None)
        rec.update(videoId=vid, bytes=size, sha256=sha, mtime=mtime, uploadedAt=now_iso(),
                   privacy=got or self.course.privacy, previous=previous)
        self.save()
        self.uploaded.append(e.key)
        if old:
            say(f"{e.key}: new version uploaded as {vid}; the old video {old} is kept unchanged "
                "(listed under \"previous\" in the state file)")
            if previous[-1].get("playlistItemId"):
                self.notes.append(f"{e.key}: the old video {old} is still in the playlist; "
                                  "`yt.py retire` removes it once the owner says so")
        else:
            say(f"{e.key}: uploaded as {vid}")
        listed = self.yt.videos([vid], "status,snippet").get(vid)
        got_list = (listed or {}).get("status", {}).get("privacyStatus")
        if got_list:
            rec["privacy"] = got_list
            self.save()
        asked = self.course.privacy
        for value in (got, got_list):
            if value and value != asked:
                first = "the first upload of this run" if len(self.uploaded) == 1 else "an upload"
                raise Stop(EXIT_CANARY, f"Canary stop: video {vid} ({e.key}, {first}) was sent as "
                                        f"'{asked}' but YouTube reports '{value}'. YouTube is "
                                        "restricting this project's uploads (unverified API "
                                        "projects can be locked to private). Nothing else was "
                                        "uploaded; the video and the state are kept.")

    def playlists(self) -> None:
        keys = {e.key for e in self.selected}
        for t in self.course.tracks:
            eps = self.course.by_track[t["key"]]
            todo, waiting = [], None
            for i, e in enumerate(eps):
                if e.video is None:         # does not hold up the episodes after it
                    continue
                rec = self.state.get(e.key)
                if not rec.get("videoId"):
                    waiting = e.key
                    later = [x.key for x in eps[i + 1:] if x.key in keys and x.video
                             and self.state.get(x.key).get("videoId")
                             and not self.state.get(x.key).get("playlistItemId")]
                    if later:
                        self.notes.append(f"playlist {t['key']}: {', '.join(later)} wait until "
                                          f"{waiting} is uploaded (episode order)")
                    break
                if e.key in keys and not rec.get("playlistItemId"):
                    todo.append(e)
            if not todo:
                continue
            playlist = self.state.data["playlists"].get(t["key"])
            present: dict[str, str] = {}
            if not playlist:
                body = {"snippet": {"title": t["playlist_title"], "defaultLanguage": t["lang"]},
                        "status": {"privacyStatus": self.course.privacy}}
                playlist = self.yt.post("playlists.insert", "playlists",
                                        {"part": "snippet,status"}, body)["id"]
                self.state.data["playlists"][t["key"]] = playlist
                self.save()
                say(f"playlist {t['key']}: created {playlist}")
            else:
                try:
                    for item in self.yt.paged("playlistItems.list", "playlistItems",
                                              {"part": "snippet", "playlistId": playlist}):
                        vid = item["snippet"]["resourceId"].get("videoId")
                        present.setdefault(vid, item["id"])
                except ApiError as err:
                    if err.reason != "playlistNotFound":
                        raise
                    raise Stop(EXIT_PROBLEM, f"playlist {playlist} ({t['key']}) no longer exists; "
                                             f"remove \"playlists\".\"{t['key']}\" and the "
                                             f"{t['key']} episodes' playlistItemId from "
                                             f"{self.state.path} to create a new one") from None
            for e in todo:
                rec = self.state.rec(e.key)
                if rec["videoId"] in present:
                    rec["playlistItemId"] = present[rec["videoId"]]
                else:
                    # at the episode's place, not the end: a replaced or late episode keeps its order
                    pos = sum(1 for x in eps[:eps.index(e)] if self.state.get(x.key).get("playlistItemId"))
                    body = {"snippet": {"playlistId": playlist, "position": pos, "resourceId": {
                        "kind": "youtube#video", "videoId": rec["videoId"]}}}
                    rec["playlistItemId"] = self.yt.post("playlistItems.insert", "playlistItems",
                                                         {"part": "snippet"}, body)["id"]
                    self.items += 1
                    say(f"{e.key}: added to playlist {t['key']}")
                self.save()

    def captions(self) -> None:
        for e in self.selected:
            rec = self.state.get(e.key)
            if not e.captions or not rec.get("videoId") or rec.get("captionId"):
                continue
            self.add_caption(e, e.lang, e.track["caption_name"], e.captions, None)
        # extra caption languages ("subtitles"), after every main track
        for e in self.selected:
            for sub in e.subs:
                rec = self.state.get(e.key)
                if not sub.captions or not rec.get("videoId") \
                        or sub_record(rec, sub.lang).get("captionId"):
                    continue
                self.add_caption(e, sub.lang, sub.name, sub.captions, sub.lang)

    def add_caption(self, e: Episode, lang: str, name: str, path: Path, sub: str | None) -> None:
        """One captions.insert; the result goes to the episode's record (sub None) or to
        rec["subtitles"][sub]. A 409 means it is already there: look it up instead."""
        who = e.key if sub is None else f"{e.key} {sub}"
        try:
            data = path.read_bytes()
        except FileNotFoundError:
            self.failed.append(f"{who}: captions file missing: {path}")
            return
        except OSError as exc:
            raise read_stop(path, exc) from None
        rec = self.state.rec(e.key)

        def record(**values) -> None:
            slot = rec
            if sub is not None:             # created only when there is something to keep
                if not isinstance(rec.get("subtitles"), dict):
                    rec["subtitles"] = {}
                if not isinstance(rec["subtitles"].get(sub), dict):
                    rec["subtitles"][sub] = {}
                slot = rec["subtitles"][sub]
            if "captionId" in values:
                for key in ("captionError", "captionSha256", "captionUpdatedAt"):
                    slot.pop(key, None)     # a hash left from an earlier track is not this one's
            slot.update(values)
            self.save()

        try:
            caption = self.yt.insert_caption(rec["videoId"], lang, name, data)
        except ApiError as err:
            if err.status == 409 or err.reason == "captionExists":
                found = self.find_caption(rec["videoId"], lang, name)
                if found:                   # its content is not known: no captionSha256
                    record(captionId=found)
                    return
            record(captionError=f"HTTP {err.status} {err.reason}".strip())
            line = f"{who}: {err}"
            (self.failed if err.reason in CAPTION_HARD else self.retry_later).append(line)
            warn(line)
            return
        record(captionId=caption["id"], captionSha256=hashlib.sha256(data).hexdigest())
        self.captions_added += 1
        say(f"{e.key}: caption track added ({caption['id']})" if sub is None
            else f"{e.key}: {sub} caption track added ({caption['id']})")

    def find_caption(self, video_id: str, lang: str, name: str) -> str | None:
        page = self.yt.get("captions.list", "captions", {"part": "snippet", "videoId": video_id})
        for item in page.get("items", []):
            snip = item.get("snippet", {})
            if snip.get("language") == lang and snip.get("name") == name:
                return item["id"]
        return None

    def report(self) -> int:
        say(f"Done: {len(self.uploaded)} uploaded, {self.items} playlist item(s) added, "
            f"{self.captions_added} caption track(s) added. State: {self.state.path}")
        if not (self.uploaded or self.items or self.captions_added or self.missing
                or self.failed or self.retry_later or self.limited):
            say("Nothing new was needed.")
        if self.limited:
            say(f"--limit reached; for a later run: {', '.join(self.limited)}")
        if self.no_film:
            say(f"No film yet, skipped: {', '.join(self.no_film)}")
        for note in self.notes:
            say(f"note: {note}")
        if self.retry_later:
            warn("Retry later (YouTube refused these captions; the video may still be "
                 "processing). Run sync again later; it only redoes what is missing:")
            for line in self.retry_later:
                warn(f"  {line}")
        if self.missing:
            warn(f"Skipped, file missing: {', '.join(self.missing)}")
        if self.failed:
            warn("Failed:")
            for line in self.failed:
                warn(f"  {line}")
        return EXIT_PROBLEM if self.missing or self.failed else EXIT_OK


def cmd_sync(args) -> int:
    if not args.yes:
        code = cmd_plan(args)
        say("Dry run: nothing was uploaded. Add --yes to do it.")
        return code
    course = load_course(args, args.allow_public)
    if course.errors:
        for text in course.errors:
            warn(f"error: {text}")
        return EXIT_USAGE
    return Sync(args, course, course.select(args.only)).run()


# ---------------------------------------------------------------- status, adopt, whoami, auth

def cmd_status(args) -> int:
    course = load_course(args, allow_public=True)
    state = State(course.state_path)
    ids = {e.key: state.get(e.key).get("videoId") for e in course.episodes if e.video}
    wanted = [v for v in ids.values() if v]
    if not wanted:
        say("Nothing uploaded yet.")
        return EXIT_OK
    yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
    found = yt.videos(wanted, "status,processingDetails,contentDetails,snippet")
    bad = 0
    for e in course.episodes:
        if e.video is None:
            say(f"  {e.key:<8} {no_film_note(state.get(e.key))}")
            continue
        vid = ids[e.key]
        if not vid:
            say(f"  {e.key:<8} not uploaded")
            continue
        item = found.get(vid)
        if not item:
            bad += 1
            say(f"  {e.key:<8} {vid}  not found on YouTube (deleted, or another account)  <- check")
            continue
        st, proc = item.get("status", {}), item.get("processingDetails", {})
        privacy, upload = st.get("privacyStatus", "?"), st.get("uploadStatus", "?")
        processing = proc.get("processingStatus", "?")
        problems = []
        if privacy != course.privacy:
            problems.append(f"privacy is {privacy}, the manifest says {course.privacy}")
        if upload in ("failed", "rejected", "deleted"):
            problems.append(f"{upload} {st.get('failureReason') or st.get('rejectionReason') or ''}".strip())
        if processing in ("failed", "terminated"):
            problems.append(f"processing {processing} {proc.get('processingFailureReason', '')}".strip())
        bad += bool(problems)
        duration = fmt_duration(item.get("contentDetails", {}).get("duration"))
        say(f"  {e.key:<8} {vid}  https://www.youtube.com/watch?v={vid}  {privacy:<8} "
            f"upload {upload}, processing {processing}  {duration}"
            + subs_note(e, state.get(e.key))
            + (f"  <- {'; '.join(problems)}" if problems else ""))
    return EXIT_PROBLEM if bad else EXIT_OK


def subs_note(e: Episode, rec: dict) -> str:
    """'  captions en added, ja to add (last try: ...)' for an episode with extra languages."""
    parts = []
    for sub in e.subs:
        got = sub_record(rec, sub.lang)
        if got.get("captionId"):
            parts.append(f"{sub.lang} added")
        elif sub.captions:
            parts.append(f"{sub.lang} to add" + (f" (last try: {got['captionError']})"
                                                 if got.get("captionError") else ""))
        else:
            parts.append(f"{sub.lang} no captions file")
    return f"  captions {', '.join(parts)}" if parts else ""


REMOVED_KEYS = ("videoId", "bytes", "sha256", "uploadedAt", "replacedAt")


def cmd_retire(args) -> int:
    """Delete the videos recorded under "previous": the ones a newer upload replaced."""
    course = load_course(args, allow_public=True)
    state = State(course.state_path)
    current = {rec.get("videoId"): key for key, rec in state.data["episodes"].items()}
    jobs = [(e, entry) for e in course.select(args.only)
            for entry in state.get(e.key).get("previous", []) if entry.get("videoId")]
    if not jobs:
        say("No replaced video is recorded: nothing to remove.")
        return EXIT_OK
    yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
    found = yt.videos([entry["videoId"] for _, entry in jobs], "snippet,status")
    refused = set()
    for e, entry in jobs:
        vid = entry["videoId"]
        item = found.get(vid)
        if vid in current:
            refused.add(vid)
            what = f"is the current video of {current[vid]}: it stays  <- check the state file"
        elif item:
            what = (f"{item.get('status', {}).get('privacyStatus', '?'):<8} "
                    f"\"{item.get('snippet', {}).get('title', '')}\"")
        else:
            what = "no longer on YouTube"
        say(f"  {e.key:<8} {vid}  replaced {entry.get('replacedAt', '?')} by "
            f"{state.get(e.key).get('videoId')}  {what}")
    if not args.yes:
        say(f"Dry run: nothing was removed. --yes deletes these {len(jobs) - len(refused)} "
            "video(s) from the channel and the playlist; a deleted video cannot be brought back.")
        return EXIT_PROBLEM if refused else EXIT_OK

    in_playlist: dict[str, dict[str, list[str]]] = {}       # track key -> video id -> item ids
    for e, entry in jobs:
        key = e.track["key"]
        playlist = state.data["playlists"].get(key)
        if key in in_playlist or not playlist:
            in_playlist.setdefault(key, {})
            continue
        items = in_playlist[key] = {}
        try:
            for it in yt.paged("playlistItems.list", "playlistItems",
                               {"part": "snippet", "playlistId": playlist}):
                items.setdefault(it["snippet"]["resourceId"].get("videoId"), []).append(it["id"])
        except ApiError as err:
            if err.reason != "playlistNotFound":
                raise
    for e, entry in jobs:
        vid = entry["videoId"]
        if vid in refused:
            continue
        rec = state.rec(e.key)
        # every entry of this video, not only the recorded one: a deleted video stays listed
        entries = list(in_playlist[e.track["key"]].get(vid, []))
        if entry.get("playlistItemId") and entry["playlistItemId"] not in entries:
            entries.append(entry["playlistItemId"])
        for item_id in entries:
            yt.delete("playlistItems.delete", "playlistItems", item_id, "playlistItemNotFound")
        if entries:
            entry.pop("playlistItemId", None)
            state.save()
        deleted = yt.delete("videos.delete", "videos", vid, "videoNotFound")
        rec["previous"] = [p for p in rec["previous"] if p is not entry]
        if not rec["previous"]:
            del rec["previous"]
        rec.setdefault("removed", []).append(
            {**{k: entry[k] for k in REMOVED_KEYS if k in entry}, "removedAt": now_iso()})
        state.save()
        say(f"{e.key}: {vid} " + ("deleted" if deleted else "was already gone")
            + ("; taken out of the playlist" if entries else ""))
    return EXIT_PROBLEM if refused else EXIT_OK


@dataclass
class Retrack:
    """One existing caption track that `recaption` looks at."""
    e: Episode
    lang: str
    path: Path
    sub: str | None                 # None: the episode's main track; else the "subtitles" language
    action: str = ""                # replace, unchanged, unknown, not uploaded, no track, ...
    data: bytes = b""
    sha: str = ""
    error: str = ""

    @property
    def who(self) -> str:
        return self.e.key if self.sub is None else f"{self.e.key} {self.sub}"

    def slot(self, state: State) -> dict:
        rec = state.get(self.e.key)
        return rec if self.sub is None else sub_record(rec, self.sub)

    def where(self, state: State) -> str:
        return (f'episodes."{self.e.key}"' if self.sub is None
                else f'episodes."{self.e.key}".subtitles."{self.sub}"')


RECAPTION_PROBLEMS = ("file missing", "cannot read", "too large")


def recaption_tracks(course: Course, state: State, only: str | None, lang: str | None):
    selected = course.select(only)
    named = {e.key for e in selected} if only else set()
    tracks = []
    for e in selected:
        found = [Retrack(e, e.lang, e.captions, None)] if e.captions else []
        found += [Retrack(e, s.lang, s.captions, s.lang) for s in e.subs if s.captions]
        tracks += [t for t in found if lang is None or t.lang.lower() == lang.lower()]
    for t in tracks:
        rec, slot = state.get(t.e.key), t.slot(state)
        if not rec.get("videoId"):
            t.action = "not uploaded"
            continue
        if not slot.get("captionId"):
            t.action = "no track"
            continue
        try:
            t.data = t.path.read_bytes()
        except FileNotFoundError:
            t.action = "file missing"
            continue
        except OSError as exc:
            t.action, t.error = "cannot read", unreadable(t.path, exc)
            continue
        if len(t.data) > CAPTION_MAX:
            t.action = "too large"
            continue
        t.sha = hashlib.sha256(t.data).hexdigest()
        if not slot.get("captionSha256"):
            t.action = "replace" if t.e.key in named else "unknown"
        else:
            t.action = "unchanged" if slot["captionSha256"] == t.sha else "replace"
    return tracks


RECAPTION_NOTE = {"unchanged": "same file as the track", "no track": "sync adds it",
                  "not uploaded": "sync uploads the film first",
                  "unknown": "unknown: name it with --only to replace",
                  "too large": "over 20 MiB"}


def cmd_recaption(args) -> int:
    """Replace the content of caption tracks whose files changed, keeping each track's id."""
    course = load_course(args, allow_public=True)
    state = State(course.state_path)
    if args.lang:
        langs = {e.lang for e in course.episodes} | {s.lang for e in course.episodes for s in e.subs}
        if args.lang.lower() not in {x.lower() for x in langs}:
            raise Stop(EXIT_USAGE, f"--lang: no caption language {args.lang} in the manifest "
                                   f"(it has: {', '.join(sorted(langs))})")
    tracks = recaption_tracks(course, state, args.only, args.lang)
    if not tracks:
        say("No caption track matches.")
        return EXIT_OK
    for t in tracks:
        vid = state.get(t.e.key).get("videoId") or "-"
        detail = t.error or str(t.path)
        note = RECAPTION_NOTE.get(t.action)
        if t.action == "replace" and not t.slot(state).get("captionSha256"):
            note = "no recorded hash; named with --only"
        say(f"  {t.e.key:<8} {t.lang:<6} {vid:<12} {t.action:<12} {detail}"
            + (f"  ({note})" if note else ""))
    todo = [t for t in tracks if t.action == "replace"]
    problems = [t for t in tracks if t.action in RECAPTION_PROBLEMS]
    unknown = sum(t.action == "unknown" for t in tracks)
    ledger = Ledger(args.uploads_per_day, args.units_per_day)
    day, cost = ledger.today(), COST["captions.update"]
    say(f"Work: {len(todo)} caption track(s) to replace, "
        f"{sum(t.action == 'unchanged' for t in tracks)} unchanged, {unknown} unknown.")
    say(f"Quota: this run needs about {len(todo) * cost:,} units ({cost} a track); today "
        f"(Pacific {pacific_day()}) {day['units']:,}/{ledger.max_units:,} units are used.")
    room = 0 if day.get("unitsExhausted") else max(0, ledger.max_units - day["units"]) // cost
    if len(todo) > room:
        say(f"Today's quota runs out at: {todo[room].who}. Recaption stops there (exit 4); "
            f"run it again after midnight Pacific ({until_reset()} from now).")
    if not args.yes:
        say("Dry run: no caption track was changed. Add --yes to replace the ones marked replace.")
        return EXIT_PROBLEM if problems else EXIT_OK

    yt = YouTube(args, ledger)
    done, failed = 0, []
    try:
        for t in todo:
            slot_id = t.slot(state)["captionId"]
            try:
                yt.update_caption(slot_id, t.data)
            except ApiError as err:
                line = f"{t.who}: {err}"
                if err.status == 404:
                    line += (f". The track {slot_id} is no longer on YouTube: remove \"captionId\" "
                             f"and \"captionSha256\" from {t.where(state)} in {state.path}, then "
                             f"run `yt.py sync {args.manifest} --only {t.e.key} --yes` to add it "
                             "again")
                failed.append(line)
                warn(line)
                continue
            t.slot(state).update(captionSha256=t.sha, captionUpdatedAt=now_iso())
            state.save()
            done += 1
            say(f"{t.who}: caption track {slot_id} replaced")
    finally:
        say(f"Done: {done} caption track(s) replaced. State: {state.path}")
        if failed:
            warn("Failed:")
            for line in failed:
                warn(f"  {line}")
    for t in problems:
        warn(f"{t.who}: {t.action}: {t.error or t.path}")
    return EXIT_PROBLEM if failed or problems else EXIT_OK


def cmd_adopt(args) -> int:
    course = load_course(args, allow_public=True)
    state, hashes = State(course.state_path), Hashes()
    yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
    channel = yt.channel("snippet,contentDetails")
    if channel is None:
        raise Stop(EXIT_PROBLEM, NO_CHANNEL)
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [item["contentDetails"]["videoId"] for item in
           yt.paged("playlistItems.list", "playlistItems", {"part": "contentDetails",
                                                            "playlistId": uploads})]
    details = yt.videos(ids, "fileDetails,status,snippet")
    known = state.video_ids()
    by_name: dict[str, list[dict]] = {}
    for vid, item in details.items():
        name = (item.get("fileDetails") or {}).get("fileName")
        if name and vid not in known:
            by_name.setdefault(nfc(name), []).append(item)
    say(f"{len(details)} upload(s) on {channel['snippet']['title']}; matching by file name:")
    # two episodes whose films share a name (ep01.mp4 in each season's folder) cannot be told apart
    names: dict[str, int] = {}
    for e in (e for e in course.episodes if e.video):
        names[nfc(e.video.name)] = names.get(nfc(e.video.name), 0) + 1
    matches = []
    for e in course.episodes:
        if e.video is None:
            say(f"  {e.key:<8} {no_film_note(state.get(e.key))}")
            continue
        if state.get(e.key).get("videoId"):
            continue
        found = by_name.get(nfc(e.video.name), [])
        if found and names[nfc(e.video.name)] > 1:
            say(f"  {e.key:<8} {names[nfc(e.video.name)]} episodes have a film named {e.video.name}: "
                "not adopted")
        elif not found:
            say(f"  {e.key:<8} no upload named {e.video.name}")
        elif len(found) > 1:
            say(f"  {e.key:<8} {len(found)} uploads are named {e.video.name} "
                f"({', '.join(v['id'] for v in found)}): not adopted")
        else:
            item = found[0]
            matches.append((e, item))
            say(f"  {e.key:<8} {item['id']}  {item['status'].get('privacyStatus', '?'):<8} "
                f"{item['snippet'].get('title', '')}")
    if not matches:
        say("No matches.")
        return EXIT_OK
    if not args.yes:
        say(f"{len(matches)} match(es). Run again with --yes to record them in {state.path}.")
        return EXIT_OK
    if not state.data["channel"].get("id"):
        state.data["channel"] = {"id": channel["id"], "title": channel["snippet"]["title"]}
    for e, item in matches:
        rec = state.rec(e.key)
        privacy = item["status"].get("privacyStatus")
        rec.update(videoId=item["id"], privacy=privacy, adopted=True,
                   uploadedAt=item["snippet"].get("publishedAt"))
        rec.setdefault("previous", [])
        remote = (item.get("fileDetails") or {}).get("fileSize")
        remote = int(remote) if str(remote or "").isdigit() else None
        try:
            size, mtime = file_stat(e.video)
        except FileNotFoundError:
            size = mtime = None
        except OSError as exc:
            raise read_stop(e.video, exc) from None
        if size is not None and (remote is None or remote == size):
            try:
                rec.update(bytes=size, mtime=mtime,
                           sha256=hashes.sha256(e.video, size, mtime, e.key))
            except FileReadError as exc:
                raise read_stop(exc.path, exc.exc) from None
        elif remote is not None:
            rec["bytes"] = remote
            warn(f"{e.key}: YouTube's file is {remote} bytes, the local one {size}: the next sync "
                 "uploads the local file as a new version")
        if privacy != course.privacy:
            warn(f"{e.key}: {item['id']} is {privacy}, the manifest says {course.privacy}")
        state.save()
    say(f"Recorded {len(matches)} video(s) in {state.path}.")
    return EXIT_OK


def cmd_whoami(args) -> int:
    yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
    return show_channel(yt)


def show_channel(yt: YouTube) -> int:
    item = yt.channel("snippet,status")
    if item is None:
        say(NO_CHANNEL)
        return EXIT_PROBLEM
    status = item.get("status", {}).get("longUploadsStatus", "unknown")
    say(f"Channel: {item['snippet']['title']}")
    say(f"Id: {item['id']}")
    say(f"longUploadsStatus: {status}" + (
        " (videos over 15 minutes can be uploaded)" if status == "allowed" else
        " (videos over 15 minutes need it 'allowed': verify at https://www.youtube.com/verify)"))
    return EXIT_OK


def cmd_auth(args) -> int:
    client = load_client(Path(args.client).expanduser() if args.client
                         else config_dir() / "client.json")
    verifier = secret(secrets.token_urlsafe(64))
    challenge = b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    expected = secrets.token_urlsafe(24)
    answer: dict[str, str] = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
            if "code" not in query and "error" not in query:
                self.send_response(404)
                self.end_headers()
                return
            if query.get("state", [""])[0] != expected:
                code, text = 400, "This answer does not belong to the running sign-in."
            else:
                answer.update({k: v[0] for k, v in query.items()})
                code, text = 200, ("Signed in. You can close this tab." if "code" in query
                                   else "Sign-in was cancelled.")
            page = f"<!doctype html><meta charset=utf-8><title>yt.py</title><p>{text}</p>".encode()
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    redirect = f"http://127.0.0.1:{server.server_address[1]}"
    url = AUTH_URI + "?" + urllib.parse.urlencode({
        "client_id": client["client_id"], "redirect_uri": redirect, "response_type": "code",
        "scope": SCOPE, "code_challenge": challenge, "code_challenge_method": "S256",
        "state": expected, "access_type": "offline", "prompt": "consent"})
    if args.no_browser:
        say("Open this URL in a browser on this computer (over SSH, forward the port first: "
            f"ssh -L {server.server_address[1]}:127.0.0.1:{server.server_address[1]}):")
    else:
        say("Opening the browser to sign in. If it does not open, visit:")
    say(url)
    if not args.no_browser:
        webbrowser.open(url)
    server.timeout = 1
    deadline = time.monotonic() + args.auth_timeout
    try:
        while not answer and time.monotonic() < deadline:
            server.handle_request()
    finally:
        server.server_close()
    if not answer:
        raise Stop(EXIT_AUTH, "No answer from the browser in time: run `yt.py auth` again.")
    if "error" in answer:
        raise Stop(EXIT_AUTH, f"Google did not sign you in ({answer['error']}): run `yt.py auth` "
                              "again; with a consent screen in Testing mode your account must be "
                              "listed as a test user.")
    code = secret(answer.get("code", ""))
    yt = YouTube(args, Ledger(args.uploads_per_day, args.units_per_day))
    form = {"code": code, "client_id": client["client_id"], "redirect_uri": redirect,
            "grant_type": "authorization_code", "code_verifier": verifier}
    if client.get("client_secret"):
        form["client_secret"] = client["client_secret"]
    status, data = post_form(args.token_uri, form, yt.trace)
    if status != 200 or not data.get("access_token"):
        raise Stop(EXIT_AUTH, f"Token exchange failed: HTTP {status} {data.get('error', '')} "
                              f"{data.get('error_description', '')}".rstrip())
    secret(data["access_token"])
    secret(data.get("refresh_token"))
    if SCOPE not in str(data.get("scope", "")).split():
        warn("warning: the grant does not include youtube.force-ssl; allow YouTube access on the "
             "consent screen and run `yt.py auth` again")
    if not data.get("refresh_token"):
        warn("warning: Google sent no refresh token; the sign-in lasts about an hour. Remove the "
             "app at https://myaccount.google.com/permissions and run `yt.py auth` again.")
    yt.auth.tok = {"access_token": data["access_token"],
                   "expiry": time.time() + int(data.get("expires_in", 3600)),
                   "refresh_token": data.get("refresh_token"), "scope": data.get("scope"),
                   "token_type": data.get("token_type"), "client_id": client["client_id"],
                   "client_secret": client.get("client_secret"), "obtainedAt": now_iso()}
    yt.auth.save()
    say(f"Signed in; the token is saved in {yt.auth.path}.")
    return show_channel(yt)


# ---------------------------------------------------------------- command line

EXAMPLES = """\
examples:
  yt.py auth                         sign in once in the browser and save the token
  yt.py whoami                       channel title, id and long-upload status
  yt.py plan course.json             what sync would do and the quota it needs (no API calls)
  yt.py sync course.json --yes       upload missing videos, then playlists, then captions
  yt.py status course.json           privacy and processing of every uploaded episode
  yt.py adopt course.json --yes      record videos uploaded by hand in YouTube Studio
  yt.py retire course.json           list the old videos that a newer upload replaced
  yt.py retire course.json --yes     delete them from the channel and the playlist (cannot be undone)
  yt.py recaption course.json --only zh-01 --lang zh-TW
                                     list caption tracks whose files changed (no API calls)
  yt.py recaption course.json --only zh-01 --yes
                                     replace their text in place (450 units a track)

manifest (JSON; keys not listed here are ignored):
  {"slug": "cloud-course", "privacy": "unlisted", "category": "27",
   "tracks": [{"key": "zh", "lang": "zh-TW", "course_title": "...", "episode_label": "第{n}集",
     "yt_title": "{course}｜{label} {title}", "description": "may use {course} {label} {title} {n}",
     "playlist_title": "...", "caption_name": "中文",
     "episodes": [{"n": 1, "title": "...", "video": "/abs/ep01.mp4",
                   "captions": "/abs/ep01.srt", "transcript": "/abs/ep01.txt"}]}]}
  An episode may carry its own "description" (same {fields}); it replaces the track's for that
  video. Lines such as "0:00 Opening" in it become YouTube chapters (first at 0:00, three or
  more, each 10 s or longer): opus-video-pipeline's chapter_timeline.py list writes them.
  privacy: unlisted or private (public needs --allow-public). captions and transcript are
  optional. Episode keys are <track key>-<n, two digits> (zh-01). The video ids go to
  <manifest without .json>.state.json, written after every API step.

  more caption languages on the same film (optional; one film, several caption tracks):
    track:   "subtitles": [{"lang": "en", "label": "English", "caption_name": "English",
                            "course_title": "...", "tagline": "...", "episode_label": "Episode {n}"}]
    episode: "subtitles": {"en": {"title": "...", "captions": "/abs/ep01.en.srt",
                                  "transcript": "/abs/ep01.en.txt"}}
  sync adds each such captions file as a track in that language after the main caption tracks
  (400 units each) and records it as "subtitles": {"en": {"captionId": "..."}} in the episode's
  state. Any episode may lack a language. Titles and labels are for the page (site.py).

  corrected captions: sync records each inserted file's sha256 as "captionSha256" (main track
  in the episode's record, extra languages in their "subtitles" entry). recaption replaces the
  content of a track whose file no longer matches it, keeping the track's id; a track recorded
  before the hash existed is replaced only when its episode is named with --only.

  tracks that are seasons, not languages (optional): tracks may share a "lang". Each track is
  still its own set of videos, its own playlist (state "playlists": {"s1": ..., "s2": ...}) and
  its own episode keys (s1-01, s2-01); nothing is keyed by language. The page's words for this,
  "track_switch" (manifest) and "caption_label" (track), are read by site.py only:
    {"slug": "...", "track_switch": {"zh": "季別", "en": "Season"},
     "tracks": [{"key": "s1", "label": "第一季", "caption_label": "中文", "lang": "zh-TW", ...},
                {"key": "s2", "label": "第二季", "caption_label": "中文", "lang": "zh-TW", ...}]}
  adopt does not match a film whose file name another episode's film shares.

  an episode listed before its film exists (optional): leave out its "video". plan says "no film
  yet"; sync, status, adopt and recaption skip it, and the episodes after it still go into the
  playlist. A video the state records for it (an older film) is left as it is; when the episode
  gets its film, sync uploads it as the new version and lists the old video as replaced. The keys
  "parts" (track) and "summary" (episode) are for the page: see site.py -h.

exit codes: 0 done; 1 something to look at; 2 bad manifest, arguments or unreadable file;
3 canary stop (YouTube restricted the upload's privacy); 4 daily quota reached, resume after
midnight Pacific; 5 sign-in needed (`yt.py auth`).
"""

GLOBALS = {"verbose": False, "api_base": API_BASE, "upload_base": UPLOAD_BASE,
           "token_uri": TOKEN_URI, "uploads_per_day": UPLOADS_PER_DAY,
           "units_per_day": UNITS_PER_DAY, "chunk_kb": CHUNK_KB, "retry_wait": RETRY_WAIT}


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    g = common.add_argument_group("global options")
    g.add_argument("--verbose", action="store_true", default=argparse.SUPPRESS,
                   help="print each request line and its status (never headers or tokens)")
    g.add_argument("--api-base", default=argparse.SUPPRESS, help=f"default {API_BASE}")
    g.add_argument("--upload-base", default=argparse.SUPPRESS, help=f"default {UPLOAD_BASE}")
    g.add_argument("--token-uri", default=argparse.SUPPRESS, help=f"default {TOKEN_URI}")
    g.add_argument("--uploads-per-day", type=int, default=argparse.SUPPRESS,
                   help=f"videos.insert calls a Pacific day (default {UPLOADS_PER_DAY})")
    g.add_argument("--units-per-day", type=int, default=argparse.SUPPRESS,
                   help=f"quota units a Pacific day for other calls (default {UNITS_PER_DAY:,})")
    g.add_argument("--chunk-kb", type=int, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    g.add_argument("--retry-wait", type=float, default=argparse.SUPPRESS, help=argparse.SUPPRESS)

    fmt = argparse.RawDescriptionHelpFormatter
    parser = argparse.ArgumentParser(
        prog="yt.py", parents=[common], formatter_class=fmt, epilog=EXAMPLES,
        description="Publish a finished course to your own YouTube channel as unlisted videos.")
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, func, help_text: str, example: str):
        p = sub.add_parser(name, parents=[common], help=help_text, description=help_text,
                           formatter_class=fmt, epilog=f"example:\n  {example}")
        p.set_defaults(func=func)
        return p

    p = add("auth", cmd_auth, "sign in with Google (loopback + PKCE) and save the token",
            "yt.py auth --client ~/Downloads/client_secret_123.json")
    p.add_argument("--client", help="Desktop OAuth client JSON (default "
                                    "~/.config/publish-course/client.json)")
    p.add_argument("--no-browser", action="store_true",
                   help="print the sign-in URL instead of opening the browser")
    p.add_argument("--auth-timeout", type=float, default=300, help=argparse.SUPPRESS)
    add("whoami", cmd_whoami, "show the signed-in channel and its long-upload status",
        "yt.py whoami")

    def selection(p, sync: bool):
        p.add_argument("manifest", help="course manifest JSON")
        if sync:
            p.add_argument("--yes", action="store_true", help="do it (without: same as plan)")
        p.add_argument("--allow-public", action="store_true", help='accept privacy "public"')
        p.add_argument("--only", help="comma-separated episode keys, e.g. zh-01,en-02")
        p.add_argument("--limit", type=int, help="upload at most N videos in this run")
        p.add_argument("--no-captions", action="store_true", help="skip caption tracks")
        p.add_argument("--no-playlists", action="store_true", help="skip playlists")

    selection(add("plan", cmd_plan, "show what sync would do and the quota it needs "
                                    "(no API calls)", "yt.py plan videos/<slug>/publish.json"),
              sync=False)
    selection(add("sync", cmd_sync, "upload what is missing, then playlists, then captions",
                  "yt.py sync videos/<slug>/publish.json --yes --only zh-01"), sync=True)
    p = add("status", cmd_status, "privacy, upload and processing state of uploaded episodes",
            "yt.py status videos/<slug>/publish.json")
    p.add_argument("manifest", help="course manifest JSON")
    p = add("adopt", cmd_adopt, "match videos uploaded by hand in Studio by file name",
            "yt.py adopt videos/<slug>/publish.json --yes")
    p.add_argument("manifest", help="course manifest JSON")
    p.add_argument("--yes", action="store_true", help="write the matches to the state file")
    p = add("retire", cmd_retire, "delete the old videos that a newer upload replaced "
                                  "(only on the owner's word)",
            "yt.py retire videos/<slug>/publish.json --only zh-01 --yes")
    p.add_argument("manifest", help="course manifest JSON")
    p.add_argument("--only", help="comma-separated episode keys, e.g. zh-01,zh-02")
    p.add_argument("--yes", action="store_true",
                   help="delete them (without: list only; a deleted video cannot be brought back)")
    p = add("recaption", cmd_recaption,
            "replace the text of existing caption tracks whose files were corrected, keeping "
            "each track's id (450 units a track; no video, playlist or new track is touched)",
            "yt.py recaption videos/<slug>/publish.json --only zh-01,zh-02 --lang zh-TW --yes")
    p.add_argument("manifest", help="course manifest JSON")
    p.add_argument("--only", help="comma-separated episode keys, e.g. zh-01,zh-02; also replaces "
                                  "their tracks that have no recorded hash")
    p.add_argument("--lang", help="only this caption language (the main track's is the track's "
                                  "own \"lang\", e.g. zh-TW; extra ones e.g. en)")
    p.add_argument("--yes", action="store_true",
                   help="replace them (without: list each track and the quota, call nothing)")
    return parser


def main(argv: list[str] | None = None) -> int:
    global RETRY_WAIT
    parser = build_parser()
    args = parser.parse_args(argv)
    for key, value in GLOBALS.items():
        if not hasattr(args, key):
            setattr(args, key, value)
    if args.chunk_kb <= 0 or args.chunk_kb % 256:
        parser.error("--chunk-kb must be a positive multiple of 256")
    if getattr(args, "limit", None) is not None and args.limit < 0:
        parser.error("--limit must be 0 or more")
    RETRY_WAIT = args.retry_wait
    try:
        return args.func(args)
    except Stop as stop:
        warn(str(stop) if stop.code in (EXIT_CANARY, EXIT_QUOTA) else f"error: {stop}")
        return stop.code
    except KeyboardInterrupt:
        warn("Interrupted. The state is saved; run the same command again to resume.")
        return 130
    except Exception:  # noqa: BLE001 - last line of defence: never print a secret
        warn(traceback.format_exc())
        return EXIT_PROBLEM


if __name__ == "__main__":
    sys.exit(main())
