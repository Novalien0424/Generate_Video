#!/usr/bin/env python3
"""ElevenLabs v4 CLI: quota, voices, cost plans, stitched TTS with timestamps, captions, recovery.

Stdlib only, so it runs from any project. Paid commands (tts, sfx, music, forced-align) need an
explicit --max-usd ceiling and --authorized-by text quoting the user's instruction; the key alone
is never permission. A paid request refused with HTTP 429 (too many at once) is sent again after a backoff,
for up to --wait-429 seconds; no other error is retried. Free commands: check, voices, add-voice,
previews, plan, captions, history.
The API key is read from $ELEVENLABS_API_KEY, an owner-only .env (--env-file, else the nearest one
above the working directory, else the one above this script, else $VIDEO_ENV or $VIDEO_HOME/.env) or the
macOS Keychain item
ELEVENLABS_API_KEY. It is never printed.
Run `el.py <command> --help` for arguments.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import difflib
import email.utils
import fcntl
import hashlib
import json
import os
import random
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal
from pathlib import Path

API = "https://api.elevenlabs.io"
KEY_NAME = "ELEVENLABS_API_KEY"
# USD per 1,000 billed characters, API pay-as-you-go, checked 2026-11-29 (elevenlabs.io/pricing/api).
RATES = {"eleven_v4": "0.08", "eleven_v4_turbo": "0.04", "eleven_v3": "0.08",
         "eleven_multilingual_v2": "0.08", "eleven_flash_v2_5": "0.04"}
RATE_DATE = "2026-11-29"
# Characters per request (references/api-tts.md §1.1): v4 and v4 Turbo 100,000 since 2026-11-23 (was 10,000).
# A ceiling, not a target: segments of 150-600 characters stay the working practice (api-tts.md §3).
MAX_CHARS = {"eleven_v4": 100_000, "eleven_v4_turbo": 100_000, "eleven_v3": 5_000,
             "eleven_multilingual_v2": 10_000, "eleven_flash_v2_5": 40_000}
V4_SETTINGS = {"stability", "similarity_boost", "clone_strength"}
TAG = re.compile(r"\[[^\[\]]{1,80}\]")
SPLIT_HARD = "。！？；!?;"
SPLIT_SOFT = "，、：,:"


# ---------------------------------------------------------------- utilities

def digest(value: object) -> str:
    blob = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def dump(path: Path, value: object) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def say(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def placeholder(value: str) -> bool:
    return not value.strip() or bool(re.search(r"^(replace|your[_ -]|<|changeme|todo$|x+$)", value, re.I))


def find_env(start: Path) -> Path | None:
    for folder in [start, *start.parents]:
        if (folder / ".env").is_file():
            return folder / ".env"
    return None


def read_env_file(path: Path) -> str | None:
    if path.stat().st_mode & 0o077:
        raise SystemExit(f"{path} is readable by others; chmod 600 it before use")
    for line in path.read_text().splitlines():
        match = re.match(r"\s*(?:export\s+)?" + KEY_NAME + r"\s*=(.*)$", line)
        if match:
            value = " ".join(shlex.split(match[1], comments=True))
            return None if placeholder(value) else value
    return None


def load_key(env_file: str | None) -> str:
    value = os.environ.get(KEY_NAME, "")
    if value and not placeholder(value):
        return value
    # without --env-file: the nearest .env above the working directory, then the one above this script
    # (the repository that keeps the skill), so the CLI also works when called from another project;
    # an installed copy under ~/.claude/skills finds the repository through $VIDEO_ENV or $VIDEO_HOME
    video_env = os.environ.get("VIDEO_ENV") or (os.environ.get("VIDEO_HOME") and str(Path(os.environ["VIDEO_HOME"]) / ".env"))
    paths = [Path(env_file).expanduser()] if env_file else [
        find_env(Path.cwd()), find_env(Path(__file__).resolve().parent),
        Path(video_env).expanduser() if video_env else None]
    for path in dict.fromkeys(paths):
        if path and path.is_file():
            value = read_env_file(path) or ""
            if value:
                return value
    if sys.platform == "darwin":
        found = subprocess.run(["security", "find-generic-password", "-s", KEY_NAME, "-w"],
                               capture_output=True, text=True, check=False)
        if found.returncode == 0 and not placeholder(found.stdout):
            return found.stdout.strip()
    raise SystemExit(f"No {KEY_NAME}: export it, add it to an owner-only .env, or store it in the Keychain. "
                     "Without one, opus-video-pipeline's free_voice.py makes the same files with a free voice "
                     "(`free_voice.py takes --batch …`)")


def cmd_has_key(args) -> None:
    try:
        load_key(args.env_file)
    except SystemExit as exc:
        if str(exc).startswith(f"No {KEY_NAME}"):
            raise SystemExit(1) from None
        print(exc, file=sys.stderr)   # e.g. an .env that is not owner-only: not the same as no key
        raise SystemExit(2) from None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):  # never forward the key to another host
        raise urllib.error.HTTPError(args[0].full_url, 310, "redirect refused", args[3], None)


WAIT_429_FIRST, WAIT_429_MAX = 5.0, 60.0  # seconds: first backoff step, longest single wait
sleep = time.sleep  # tests replace these two
jitter = random.uniform


def retry_after(value: str | None) -> float | None:
    """Seconds asked for by a Retry-After header (delta-seconds or an HTTP date), else None."""
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return max(0.0, (when - datetime.datetime.now(datetime.timezone.utc)).total_seconds())


def call(key: str, method: str, path: str, *, query: dict | None = None, body: dict | None = None,
         raw: bytes | None = None, content_type: str | None = None, timeout: int = 300, wait_429: float = 0):
    """One API request. With `wait_429` > 0, a request refused with HTTP 429 (concurrency or rate limit)
    is sent again after a backoff, for at most `wait_429` seconds of waiting in all.

    Only 429 is retried: the server refused the request before generating anything. A 5xx, a timeout or a
    broken connection is never retried here, because the request may have been processed and a second
    send could be billed twice; those surface as before and `tts` leaves the segment "submitted"."""
    url = API + path + ("?" + urllib.parse.urlencode(query, doseq=True) if query else "")
    headers = {"xi-api-key": key}
    data = None
    if body is not None:
        data, headers["Content-Type"] = json.dumps(body, ensure_ascii=False).encode(), "application/json"
    elif raw is not None:
        data, headers["Content-Type"] = raw, content_type or "application/octet-stream"
    waited, attempt = 0.0, 1
    while True:
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            response = urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout)
        except urllib.error.HTTPError as error:
            detail = error.read()[:600].decode("utf-8", "replace") if error.fp else ""
            if error.code == 429 and wait_429 > 0:
                left = wait_429 - waited
                asked = retry_after(error.headers.get("Retry-After") if error.headers else None)
                step = min(WAIT_429_MAX, WAIT_429_FIRST * 2 ** (attempt - 1))
                delay = min(jitter(0.8 * step, step), left)  # jitter keeps parallel runs from retrying in step
                if asked is not None:  # the server's Retry-After is a minimum, even past WAIT_429_MAX
                    delay = max(asked, delay)
                if 0 < left and delay <= left:
                    reason = re.search(r'"code"\s*:\s*"([^"]+)"', detail)
                    print(f"HTTP 429 on {method} {path}{f' ({reason[1]})' if reason else ''}: attempt {attempt} "
                          f"refused, waiting {delay:.1f} s{' as Retry-After asks' if asked is not None else ''} "
                          f"before attempt {attempt + 1} ({waited + delay:.0f} of {wait_429:g} s used)",
                          file=sys.stderr, flush=True)
                    sleep(delay)
                    waited += delay
                    attempt += 1
                    continue
                raise SystemExit(f"HTTP 429 on {method} {path}: still refused after {attempt} attempts and "
                                 f"{waited:.0f} s of waiting (--wait-429 {wait_429:g}"
                                 f"{f'; Retry-After asks {asked:.0f} s more' if asked is not None else ''}): "
                                 f"{detail}") from None
            raise SystemExit(f"HTTP {error.code} on {method} {path}: {detail}") from None
        return response.read(), dict(response.headers)


# ---------------------------------------------------------------- text layers

def clean_text(text: str) -> str:
    """Display/caption text: tags removed; spaces dropped between CJK, kept between CJK and Latin."""
    han, punct = "㐀-䶿一-鿿", "　-〿＀-￯"
    out = TAG.sub("", text)
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r"\s*\n\s*", "", out)
    out = re.sub(f"(?<=[{han}{punct}]) (?=[{han}{punct}])", "", out)
    out = re.sub(f"(?<=[{punct}]) | (?=[{punct}])", "", out)
    # a tag right before ASCII punctuation (`go [warm]?`) leaves `go ?`; `.NET` and `3.0` stay
    out = re.sub(r"(?<=\S) (?=[,.!?;:]+(?:[\s\"”’)\]]|$))", "", out)
    return out.strip()


def billed_chars(text: str) -> int:
    return len(text)  # tags and spaces are billed; confirm with the character-cost header


def map_alignment(alignment: dict, display: str) -> list[dict]:
    """Return per-character timings for `display` (clean text) from an alignment block.

    Tag handling inside alignment arrays is undocumented, so match by sequence alignment and
    interpolate anything unmatched; report coverage so callers can refuse weak mappings."""
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    spoken = "".join(chars)
    # drop tag spans from the spoken side before matching
    keep = [True] * len(chars)
    for match in TAG.finditer(spoken):
        for i in range(match.start(), match.end()):
            keep[i] = False
    idx = [i for i, k in enumerate(keep) if k and not chars[i].isspace()]
    target = [(j, c) for j, c in enumerate(display) if not c.isspace()]
    a = "".join(chars[i] for i in idx)
    b = "".join(c for _, c in target)
    times: list[tuple[float, float] | None] = [None] * len(display)
    matched = 0
    for block in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(block.size):
            i, (j, _) = idx[block.a + k], target[block.b + k]
            times[j] = (starts[i], ends[i])
            matched += 1
    # interpolate gaps (punctuation the model dropped, normalisation differences)
    known = [j for j, t in enumerate(times) if t]
    if not known:
        raise ValueError("alignment does not match the display text at all")
    for j in range(len(display)):
        if times[j]:
            continue
        before = max((k for k in known if k < j), default=None)
        after = min((k for k in known if k > j), default=None)
        if before is None:
            times[j] = (times[after][0], times[after][0])
        elif after is None:
            times[j] = (times[before][1], times[before][1])
        else:
            t0, t1 = times[before][1], times[after][0]
            frac = (j - before) / (after - before)
            times[j] = (t0 + (t1 - t0) * frac, t0 + (t1 - t0) * frac)
    coverage = matched / max(1, len(target))
    return [{"char": c, "start": round(times[j][0], 4), "end": round(times[j][1], 4),
             "coverage": round(coverage, 4)} for j, c in enumerate(display)]


def caption_cues(timed: list[dict], offset: float = 0.0, max_chars: int = 18,
                 lead: float = 0.08, tail: float = 0.12) -> list[dict]:
    """Split timed clean text into caption cues at sentence punctuation, then at commas."""
    cues, buf = [], []

    def flush():
        text = "".join(x["char"] for x in buf).strip()
        body = [x for x in buf if not re.match(r"[\s，。、；：！？「」『』（）,.!?;:\"'…—]", x["char"])]
        if text and body:
            cues.append({"text": text.rstrip("，、；：,;:"), "start": round(offset + body[0]["start"] - lead, 3),
                         "end": round(offset + body[-1]["end"] + tail, 3)})
        buf.clear()

    for i, item in enumerate(timed):
        buf.append(item)
        visible = len([x for x in buf if not x["char"].isspace()])
        if item["char"] in SPLIT_HARD:
            flush()
        elif item["char"] in SPLIT_SOFT and visible >= max_chars * 0.55:
            flush()
        elif visible >= max_chars + 4:
            flush()
    flush()
    for a, b in zip(cues, cues[1:]):  # no overlaps
        if a["end"] > b["start"]:
            a["end"] = round(b["start"] - 0.01, 3)
    return cues


def srt(cues: list[dict]) -> str:
    def ts(t: float) -> str:
        ms = max(0, round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1))


# ---------------------------------------------------------------- free commands

def cmd_check(args) -> None:
    key = load_key(args.env_file)
    body, _ = call(key, "GET", "/v1/user/subscription")
    sub = json.loads(body)
    fields = ["tier", "status", "character_count", "character_limit", "next_character_count_reset_unix",
              "currency", "can_extend_character_limit", "max_credit_limit_extension", "current_overage"]
    report = {"key": "present (not shown)", "subscription": {k: sub.get(k) for k in fields if k in sub}}
    body, _ = call(key, "GET", "/v1/models")
    models = {m["model_id"]: m for m in json.loads(body)}
    report["eleven_v4_available"] = "eleven_v4" in models
    if "eleven_v4" in models:
        m = models["eleven_v4"]
        report["eleven_v4"] = {k: m.get(k) for k in ("name", "can_do_text_to_speech",
                                                     "maximum_text_length_per_request")}
    say(report)


def cmd_voices(args) -> None:
    key = load_key(args.env_file)
    if args.mine:
        query = {"page_size": 100}
        if args.search:
            query["search"] = args.search
        body, _ = call(key, "GET", "/v2/voices", query=query)
        voices = json.loads(body).get("voices", [])
        rows = [{"voice_id": v["voice_id"], "name": v.get("name"), "category": v.get("category"),
                 "labels": v.get("labels"), "preview_url": v.get("preview_url")} for v in voices]
    else:
        query = {"page_size": args.limit, "language": args.language}
        for name in ("accent", "gender", "age", "search", "category", "sort"):
            if getattr(args, name):
                query[name] = getattr(args, name)
        if args.use_case:
            query["use_cases"] = args.use_case
        body, _ = call(key, "GET", "/v1/shared-voices", query=query)
        voices = json.loads(body).get("voices", [])
        rows = []
        for v in voices:
            langs = [x for x in v.get("verified_languages") or [] if x.get("language") == args.language]
            rows.append({"voice_id": v.get("voice_id"), "public_owner_id": v.get("public_owner_id"),
                         "name": v.get("name"), "accent": v.get("accent"), "gender": v.get("gender"),
                         "age": v.get("age"), "use_case": v.get("use_case"),
                         "descriptive": v.get("descriptive"), "rate": v.get("rate"),
                         "notice_period": v.get("notice_period"), "cloned_by": v.get("cloned_by_count"),
                         "usage_1y": v.get("usage_character_count_1y"),
                         "description": (v.get("description") or "")[:160],
                         "preview_url": (langs[0].get("preview_url") if langs else None) or v.get("preview_url")})
    if args.out:
        dump(Path(args.out), rows)
    say(rows)


def cmd_add_voice(args) -> None:
    key = load_key(args.env_file)
    body, _ = call(key, "POST", f"/v1/voices/add/{args.public_owner_id}/{args.voice_id}",
                   body={"new_name": args.name})
    say(json.loads(body))


def cmd_previews(args) -> None:
    rows = json.loads(Path(args.voices_json).read_text())
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for row in rows[: args.limit]:
        url = row.get("preview_url")
        if not url or not url.startswith("https://"):
            continue
        name = re.sub(r"[^\w.-]+", "_", f"{row.get('name')}_{row.get('voice_id')}")[:80] + ".mp3"
        with urllib.request.urlopen(url, timeout=60) as response:  # static files: no key sent
            (out / name).write_bytes(response.read())
        print(out / name)


def cmd_plan(args) -> None:
    batch = json.loads(Path(args.batch).read_text())
    model = batch.get("model_id")
    if model not in RATES:
        raise SystemExit("batch.model_id must be pinned explicitly (e.g. eleven_v4)")
    settings = batch.get("voice_settings", {})
    if model.startswith("eleven_v4") and set(settings) - V4_SETTINGS:
        raise SystemExit(f"v4 accepts only {sorted(V4_SETTINGS)}; drop {sorted(set(settings) - V4_SETTINGS)}")
    rate = Decimal(args.rate or RATES[model])
    segs, total = [], 0
    for seg in batch["segments"]:
        text = seg["text"].strip()
        if not text or len(text) > MAX_CHARS[model]:
            raise SystemExit(f"segment {seg['id']}: empty or over the {MAX_CHARS[model]:,}-character "
                             f"request limit of {model}")
        n = billed_chars(text)
        total += n
        segs.append({"id": seg["id"], "text": text, "clean_text": clean_text(text), "chars": n,
                     "estimated_usd": str((rate * n / 1000).quantize(Decimal("0.000001")))})
    plan = {k: batch[k] for k in ("voice_id", "model_id") }
    plan.update({"language_code": batch.get("language_code"), "voice_settings": settings,
                 "output_format": batch.get("output_format", "mp3_44100_128"),
                 "stitch": batch.get("stitch", True), "seed": batch.get("seed"),
                 "rate_usd_per_1k": str(rate), "rate_date": args.rate_date or RATE_DATE,
                 "segments": segs, "total_chars": total,
                 "estimated_usd": str((rate * total / 1000).quantize(Decimal("0.0001")))})
    plan["plan_sha256"] = digest({k: v for k, v in plan.items()})
    dump(Path(args.out), plan)
    say({"segments": len(segs), "total_chars": total, "estimated_usd": plan["estimated_usd"],
         "plan_sha256": plan["plan_sha256"][:16]})


# ---------------------------------------------------------------- paid: TTS

def neighbours(ledger: dict, segs: list[dict], n: int, text_only: bool):
    """Stitching context: ids of up to 3 completed neighbours younger than ~110 min, else text."""
    def ids(chunk):
        found = []
        for s in chunk:
            e = ledger["entries"].get(s["id"], {})
            if e.get("status") != "complete" or not e.get("request_id") or time.time() - e.get("time", 0) > 6600:
                return []
            found.append(e["request_id"])
        return found
    before, after = segs[max(0, n - 3):n], segs[n + 1:n + 4]
    prev_ids = [] if text_only else ids(before)
    next_ids = [] if text_only else ids(after)
    prev_text = clean_text(segs[n - 1]["text"]) if n else None
    next_text = clean_text(segs[n + 1]["text"]) if n + 1 < len(segs) else None
    return prev_ids, next_ids, prev_text, next_text


def tts_payload(plan: dict, seg: dict, prev_ids: list[str], next_ids: list[str], prev_text: str | None,
                next_text: str | None) -> dict:
    payload = {"text": seg["text"], "model_id": plan["model_id"]}
    if plan.get("language_code"):
        payload["language_code"] = plan["language_code"]
    if plan.get("voice_settings"):
        payload["voice_settings"] = plan["voice_settings"]
    if plan.get("seed") is not None:
        payload["seed"] = plan["seed"]
    if plan.get("stitch"):
        if prev_ids or next_ids:  # ids win over text when both are sent
            if prev_ids:
                payload["previous_request_ids"] = prev_ids[-3:]
            if next_ids:
                payload["next_request_ids"] = next_ids[:3]
        else:
            if prev_text:
                payload["previous_text"] = prev_text[-300:]
            if next_text:
                payload["next_text"] = next_text[:300]
    return payload


def keep_old_take(out: Path, seg_id: str, take: int) -> list[Path]:
    """Before a retake, rename `<id>.<ext>` to `<id>.take<N>.<ext>`. Exact names only: a glob on
    `<id>.*` also moved `<id>.take1.*` onto `.take2` and lost the first kept take."""
    moves = [(out / f"{seg_id}{ext}", out / f"{seg_id}.take{take}{ext}") for ext in (".mp3", ".wav", ".pcm", ".json")]
    moves = [(old, new) for old, new in moves if old.exists()]
    taken = [new.name for _, new in moves if new.exists()]
    if taken:
        raise SystemExit(f"stop before spending: {', '.join(taken)} already exist; move them aside first")
    for old, new in moves:
        old.rename(new)
    return [new for _, new in moves]


def cmd_tts(args) -> None:
    plan = json.loads(Path(args.plan).read_text())
    if digest({k: v for k, v in plan.items() if k != "plan_sha256"}) != plan["plan_sha256"]:
        raise SystemExit("plan was edited after planning; re-run `plan`")
    cap = Decimal(args.max_usd)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    with (out / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger_path = out / "ledger.json"
        ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {
            "entries": {}, "spent_estimate_usd": "0", "authorizations": []}
        ledger["authorizations"].append({"time": int(time.time()), "plan_sha256": plan["plan_sha256"],
                                         "max_usd": str(cap), "authorized_by": args.authorized_by})
        dump(ledger_path, ledger)
        key = None
        run_spent = Decimal(0)  # --max-usd caps this run; the ledger keeps the project total
        segs = plan["segments"]
        for n, seg in enumerate(segs):
            entry = ledger["entries"].get(seg["id"])
            seg_digest = digest({"text": seg["text"], "voice": plan["voice_id"], "model": plan["model_id"],
                                 "settings": plan.get("voice_settings"), "fmt": plan["output_format"]})
            if only and seg["id"] not in only:
                continue
            if entry and entry.get("status") == "complete" and entry.get("digest") == seg_digest \
                    and not (args.retake and only):
                continue
            if entry and entry.get("status") == "submitted":
                raise SystemExit(f"{seg['id']} has an uncertain request {entry.get('request_id')}; "
                                 "look for it with `history`, then close it with `resolve` before any retry")
            spent = Decimal(ledger["spent_estimate_usd"])
            cost = Decimal(seg["estimated_usd"])
            if run_spent + cost > cap:
                raise SystemExit(f"stop: {seg['id']} would take this run's estimate to {run_spent + cost} > cap {cap}")
            run_spent += cost
            key = key or load_key(args.env_file)
            payload = tts_payload(plan, seg, *neighbours(ledger, segs, n, args.no_stitch_ids))
            if entry and entry.get("status") == "complete":  # --retake: keep the old take
                keep_old_take(out, seg["id"], entry.get("take", 1))
            take = (entry or {}).get("take", 0) + 1
            ledger["entries"][seg["id"]] = {"status": "submitted", "digest": seg_digest, "time": int(time.time()),
                                            "estimated_usd": seg["estimated_usd"], "take": take}
            ledger["spent_estimate_usd"] = str(spent + cost)
            dump(ledger_path, ledger)
            body, headers = call(key, "POST", f"/v1/text-to-speech/{plan['voice_id']}/with-timestamps",
                                 query={"output_format": plan["output_format"]}, body=payload,
                                 wait_429=args.wait_429)
            response = json.loads(body)
            low = {k.lower(): v for k, v in headers.items()}
            audio = base64.b64decode(response["audio_base64"])
            ext = "mp3" if plan["output_format"].startswith("mp3") else plan["output_format"].split("_")[0]
            (out / f"{seg['id']}.{ext}").write_bytes(audio)
            record = {"id": seg["id"], "synthesis_text": seg["text"], "clean_text": seg["clean_text"],
                      "request_id": low.get("request-id"), "character_cost": low.get("character-cost"),
                      "payload": {k: v for k, v in payload.items() if k != "text"},
                      "alignment": response.get("alignment"),
                      "normalized_alignment": response.get("normalized_alignment")}
            if record["alignment"]:
                timed = map_alignment(record["alignment"], seg["clean_text"])
                record["clean_timing"] = timed
                record["clean_coverage"] = timed[0]["coverage"] if timed else 0
            dump(out / f"{seg['id']}.json", record)
            ledger["entries"][seg["id"]].update({"status": "complete", "request_id": record["request_id"],
                                                 "character_cost": record["character_cost"],
                                                 "audio_sha256": hashlib.sha256(audio).hexdigest()})
            dump(ledger_path, ledger)
            print(f"{seg['id']}: ok chars={seg['chars']} cost_header={record['character_cost']} "
                  f"coverage={record.get('clean_coverage')}", flush=True)
        say({"spent_estimate_usd": ledger["spent_estimate_usd"], "cap": str(cap),
             "complete": sum(e.get("status") == "complete" for e in ledger["entries"].values())})


# ---------------------------------------------------------------- captions & recovery

def cmd_captions(args) -> None:
    """Build one caption track from segment JSONs placed on a timeline (seconds)."""
    timeline = json.loads(Path(args.timeline).read_text())  # [{"id":..,"json":path,"start":sec}]
    cues = []
    for item in timeline:
        record = json.loads(Path(item["json"]).read_text())
        timed = record.get("clean_timing") or map_alignment(record["alignment"], record["clean_text"])
        if timed and timed[0]["coverage"] < args.min_coverage:
            raise SystemExit(f"{item['id']}: alignment coverage {timed[0]['coverage']} < {args.min_coverage}")
        cues += caption_cues(timed, offset=item["start"], max_chars=args.max_chars)
    Path(args.out_json).write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    if args.out_srt:
        Path(args.out_srt).write_text(srt(cues))
    say({"cues": len(cues)})


def cmd_history(args) -> None:
    key = load_key(args.env_file)
    query = {"page_size": 100, "source": "TTS"}
    if args.voice_id:
        query["voice_id"] = args.voice_id
    body, _ = call(key, "GET", "/v1/history", query=query)
    items = json.loads(body).get("history", [])
    if args.request_id:
        items = [i for i in items if i.get("request_id") == args.request_id]
    rows = [{k: i.get(k) for k in ("history_item_id", "request_id", "date_unix", "model_id",
                                    "character_count_change_from", "character_count_change_to")}
            | {"text": (i.get("text") or "")[:60]} for i in items[: args.limit]]
    if args.download and len(items) == 1:
        audio, _ = call(key, "GET", f"/v1/history/{items[0]['history_item_id']}/audio")
        Path(args.download).write_bytes(audio)
        detail, _ = call(key, "GET", f"/v1/history/{items[0]['history_item_id']}")
        Path(args.download).with_suffix(".history.json").write_bytes(detail)
    say(rows)


def cmd_resolve(args) -> None:
    """Close an entry that a broken request left "submitted", once `history` has shown whether it was generated."""
    out = Path(args.out_dir)
    with (out / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger_path = out / "ledger.json"
        ledger = json.loads(ledger_path.read_text())
        entry = ledger["entries"].get(args.id)
        if not entry or entry.get("status") != "submitted":
            raise SystemExit(f"{args.id} has no uncertain request (status: {(entry or {}).get('status')})")
        if args.not_billed:  # history has no such item: give the estimate back
            ledger["spent_estimate_usd"] = str(Decimal(ledger["spent_estimate_usd"]) - Decimal(entry["estimated_usd"]))
        entry.update({"status": "lost", "billed": args.billed, "resolved": int(time.time()), "note": args.note})
        dump(ledger_path, ledger)
    say({"id": args.id, "status": "lost", "billed": args.billed, "spent_estimate_usd": ledger["spent_estimate_usd"]})


# ---------------------------------------------------------------- paid: SFX, music, alignment

def guard_paid(args, estimate: Decimal) -> None:
    if estimate > Decimal(args.max_usd):
        raise SystemExit(f"estimate {estimate} exceeds --max-usd {args.max_usd}")


def cmd_sfx(args) -> None:
    seconds = Decimal(str(args.duration or 5))
    guard_paid(args, Decimal("0.12") * seconds / 60)
    key = load_key(args.env_file)
    body = {"text": args.prompt, "prompt_influence": args.influence, "loop": args.loop,
            "model_id": args.model}
    if args.duration:
        body["duration_seconds"] = args.duration
    audio, headers = call(key, "POST", "/v1/sound-generation", query={"output_format": args.format}, body=body,
                          wait_429=args.wait_429)
    Path(args.out).write_bytes(audio)  # not kept in history: save now
    Path(args.out).with_suffix(".json").write_text(json.dumps(
        {"request": body, "authorized_by": args.authorized_by, "headers": {
            k: v for k, v in headers.items() if k.lower() in ("request-id", "character-cost")}},
        ensure_ascii=False, indent=1))
    print(args.out)


def cmd_music(args) -> None:
    if not args.license_ok:
        raise SystemExit("Music terms (Exhibit A, 2026-10-09): Starter–Pro are individual use only; Scale <10 "
                         "employees; Business <50; film/TV excluded. Confirm the account's plan covers this "
                         "use with the user, then pass --license-ok.")
    guard_paid(args, Decimal("0.15") * Decimal(args.length_ms) / 60000)
    key = load_key(args.env_file)
    body = {"prompt": args.prompt, "music_length_ms": args.length_ms, "force_instrumental": True,
            "model_id": args.model}
    audio, _ = call(key, "POST", "/v1/music", body=body, timeout=900, wait_429=args.wait_429)
    Path(args.out).write_bytes(audio)
    print(args.out)


def cmd_forced_align(args) -> None:
    # $0.22/h is a deliberate over-estimate: STT batch is $0.20/h since 2026-11-17 (realtime $0.22/h), and the
    # pricing page does not list forced alignment, documented only as "same rate as STT" (references/api-timing.md §2.4)
    guard_paid(args, Decimal("0.22") * Decimal(args.minutes or 60) / 60)
    key = load_key(args.env_file)
    boundary = "----el" + hashlib.md5(str(time.time()).encode()).hexdigest()
    audio = Path(args.audio).read_bytes()
    text = Path(args.text).read_text()
    parts = [f"--{boundary}\r\nContent-Disposition: form-data; name=\"text\"\r\n\r\n{text}\r\n".encode(),
             f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{Path(args.audio).name}\"\r\n"
             f"Content-Type: application/octet-stream\r\n\r\n".encode(), audio, f"\r\n--{boundary}--\r\n".encode()]
    body, _ = call(key, "POST", "/v1/forced-alignment", raw=b"".join(parts),
                   content_type=f"multipart/form-data; boundary={boundary}", timeout=900,
                   wait_429=args.wait_429)
    Path(args.out).write_bytes(body)
    print(args.out)


# ---------------------------------------------------------------- CLI

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--env-file", help="owner-only .env holding ELEVENLABS_API_KEY")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("has-key", help="free, offline: exit 0 when a key is configured, 1 when none is, 2 when it cannot be read")
    sub.add_parser("check", help="free: key present, subscription quota, eleven_v4 availability")

    v = sub.add_parser("voices", help="free: search the Voice Library (or --mine)")
    v.add_argument("--mine", action="store_true")
    v.add_argument("--language", default="zh")
    v.add_argument("--accent", help="e.g. 'taiwan mandarin' (GET /v1/voices/accents lists values)")
    v.add_argument("--gender"); v.add_argument("--age"); v.add_argument("--search")
    v.add_argument("--category"); v.add_argument("--sort", default="usage_character_count_1y")
    v.add_argument("--use-case", action="append")
    v.add_argument("--limit", type=int, default=30)
    v.add_argument("--out")

    a = sub.add_parser("add-voice", help="free: save a library voice to the account")
    a.add_argument("public_owner_id"); a.add_argument("voice_id"); a.add_argument("--name", required=True)

    pv = sub.add_parser("previews", help="free: download library preview mp3s (no key sent)")
    pv.add_argument("voices_json"); pv.add_argument("out_dir"); pv.add_argument("--limit", type=int, default=10)

    pl = sub.add_parser("plan", help="free: validate a batch and estimate cost")
    pl.add_argument("--batch", required=True); pl.add_argument("--out", required=True)
    pl.add_argument("--rate", help="USD per 1k chars; default from the built-in table")
    pl.add_argument("--rate-date")

    t = sub.add_parser("tts", help="PAID: generate a plan with timestamps and request stitching")
    t.add_argument("--plan", required=True); t.add_argument("--out-dir", required=True)
    t.add_argument("--only", help="comma-separated segment ids (retakes); others are kept")
    t.add_argument("--no-stitch-ids", action="store_true", help="use previous_text/next_text only")
    t.add_argument("--retake", action="store_true", help="with --only: regenerate even if complete")

    c = sub.add_parser("captions", help="free: caption cues from segment JSONs on a timeline")
    c.add_argument("--timeline", required=True); c.add_argument("--out-json", required=True)
    c.add_argument("--out-srt"); c.add_argument("--max-chars", type=int, default=18)
    c.add_argument("--min-coverage", type=float, default=0.97)

    h = sub.add_parser("history", help="free: find a TTS generation (recover uncertain requests)")
    h.add_argument("--request-id"); h.add_argument("--voice-id"); h.add_argument("--limit", type=int, default=20)
    h.add_argument("--download", help="write the audio of the single match here")

    r = sub.add_parser("resolve", help="free: close an uncertain request in the ledger so `tts` may take it again")
    r.add_argument("--out-dir", required=True); r.add_argument("--id", required=True, help="segment id")
    billed = r.add_mutually_exclusive_group(required=True)
    billed.add_argument("--billed", action="store_true", help="history shows the generation: keep its estimate")
    billed.add_argument("--not-billed", action="store_true", help="history has no such item: subtract its estimate")
    r.add_argument("--note", required=True, help="what `history` showed")

    s = sub.add_parser("sfx", help="PAID: sound effect (saved immediately; not in history)")
    s.add_argument("--prompt", required=True); s.add_argument("--out", required=True)
    s.add_argument("--duration", type=float); s.add_argument("--influence", type=float, default=0.3)
    s.add_argument("--loop", action="store_true"); s.add_argument("--model", default="eleven_text_to_sound_v3")
    s.add_argument("--format", default="mp3_44100_128")

    m = sub.add_parser("music", help="PAID: instrumental music (check licensing first)")
    m.add_argument("--prompt", required=True); m.add_argument("--out", required=True)
    m.add_argument("--length-ms", type=int, default=60000); m.add_argument("--model", default="music_v2_5")
    m.add_argument("--license-ok", action="store_true")

    f = sub.add_parser("forced-align", help="PAID: align a clean transcript to final audio")
    f.add_argument("--audio", required=True); f.add_argument("--text", required=True)
    f.add_argument("--out", required=True); f.add_argument("--minutes", type=float)

    for paid in (t, s, m, f):
        paid.add_argument("--max-usd", required=True, help="hard ceiling for this run's estimate")
        paid.add_argument("--authorized-by", required=True,
                          help="the user's own words authorizing this spend (recorded, never inferred)")
        paid.add_argument("--wait-429", type=float, default=600, metavar="SECONDS",
                          help="when the API refuses a request with HTTP 429 (too many at once), back off "
                               "and send it again for up to this many seconds of waiting in all (default "
                               "600; 0 = fail at once). Other errors are never retried")

    args = p.parse_args()
    {"has-key": cmd_has_key, "check": cmd_check, "voices": cmd_voices, "add-voice": cmd_add_voice, "previews": cmd_previews,
     "plan": cmd_plan, "tts": cmd_tts, "captions": cmd_captions, "history": cmd_history, "resolve": cmd_resolve,
     "sfx": cmd_sfx,
     "music": cmd_music, "forced-align": cmd_forced_align}[args.cmd](args)


if __name__ == "__main__":
    main()
