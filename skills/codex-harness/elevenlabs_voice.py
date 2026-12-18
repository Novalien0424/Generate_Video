#!/usr/bin/env python3
"""Offline V4 planning and explicitly approved, non-retrying TTS execution."""

from __future__ import annotations

import argparse
import base64
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_UP
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[2]
KEY_NAME = "ELEVENLABS_API_KEY"
API = "https://api.elevenlabs.io/v1/text-to-speech/"
FORMATS = {"mp3_44100_128", "mp3_44100_192"}
# ElevenLabs v4 request limit documented in skills/elevenlabs-v4/references/api-tts.md.
MAX_CHARACTERS = 100_000


def digest(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def money(value: object) -> Decimal:
    amount = Decimal(str(value))
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amounts must be finite and positive")
    return amount


def placeholder(value: str) -> bool:
    return not value.strip() or bool(re.search(
        r"^(?:replace|your[_ -]|<|changeme|placeholder|todo$|x+$)", value, re.I
    ))


def check_env(root: Path = ROOT) -> dict:
    result = {"environment": "missing", "files": {}, "authentication": "not attempted"}
    if KEY_NAME in os.environ:
        result["environment"] = "placeholder" if placeholder(os.environ[KEY_NAME]) else "value present"
    for name in (".env", ".env.example"):
        path = root / name
        state = {"exists": path.is_file(), "field": "missing"}
        if path.is_file():
            state["owner_only"] = path.stat().st_mode & 0o077 == 0
            for line in path.read_text().splitlines():
                match = re.match(r"\s*(?:export\s+)?" + KEY_NAME + r"\s*=(.*)$", line)
                if match:
                    try:
                        value = " ".join(shlex.split(match[1], comments=True))
                        state["field"] = "placeholder" if placeholder(value) else "value present"
                    except ValueError:
                        state["field"] = "unparsable; value withheld"
        result["files"][name] = state
    return result


def fields(value: dict, allowed: set[str]) -> None:
    if not isinstance(value, dict) or set(value) - allowed:
        raise ValueError("Unexpected manifest fields; consult the batch example")


def build_plan(batch: dict, rate: str, rate_date: str, rate_source: str) -> dict:
    fields(batch, {"voice_id", "model_id", "language_code", "output_format", "voice_settings", "items"})
    if batch.get("model_id") != "eleven_v4":
        raise ValueError("This helper requires explicitly pinned eleven_v4")
    voice = batch.get("voice_id", "")
    if not isinstance(voice, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", voice):
        raise ValueError("A voice ID is required")
    language = batch.get("language_code", "zh")
    if not isinstance(language, str) or not re.fullmatch(r"[a-z]{2}", language):
        raise ValueError("Use an ISO 639-1 language code, such as zh, not zh-TW")
    output_format = batch.get("output_format", "mp3_44100_128")
    if output_format not in FORMATS:
        raise ValueError("Unsupported output format; MP3 192 requires an eligible plan")
    settings = batch.get("voice_settings", {"stability": 0.5, "similarity_boost": 0.75})
    fields(settings, {"stability", "similarity_boost"})
    for value in settings.values():
        if type(value) not in (float, int) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("V4 Stability and Similarity must be finite values in [0, 1]")
    parsed_date = date.fromisoformat(rate_date)
    if parsed_date > date.today():
        raise ValueError("A pricing check cannot be dated in the future")
    source_url = urllib.parse.urlparse(rate_source)
    if source_url.scheme != "https" or not source_url.hostname or source_url.username or source_url.password:
        raise ValueError("Provide the HTTPS pricing/account reference used for this quote")
    price = money(rate)
    items = batch.get("items")
    if not isinstance(items, list) or not items or len(items) > 500:
        raise ValueError("A batch needs 1–500 explicit takes")
    requests = []
    seen = set()
    for item in items:
        fields(item, {"id", "text", "tags"})
        name = item.get("id", "")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", name) or name in seen:
            raise ValueError("Take IDs must be unique, path-safe names")
        seen.add(name)
        text = item.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Each take requires clean transcript text")
        if re.search(r"<\s*/?\s*(?:break|speak|phoneme)\b", text, re.I):
            raise ValueError("SSML is unsupported by V4; keep synthesis text plain")
        tags = item.get("tags", [])
        if not isinstance(tags, list) or len(tags) > 3:
            raise ValueError("Use at most three short vocal directions per take")
        for tag in tags:
            if not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ,.'-]{0,99}", tag):
                raise ValueError("Tags must be short bracket-free vocal directions")
        synthesis = "".join(f"[{tag}] " for tag in tags) + text
        if len(synthesis) > MAX_CHARACTERS:
            raise ValueError(f"Split at a semantic boundary: V4 limit is {MAX_CHARACTERS:,} tagged characters")
        cost = (Decimal(len(synthesis)) * price / 1000).quantize(Decimal("0.000001"), rounding=ROUND_UP)
        requests.append({
            "id": name,
            "clean_text": text,
            "characters": len(synthesis),
            "estimated_usd": str(cost),
            "payload": {"model_id": "eleven_v4", "text": synthesis, "language_code": language,
                        "voice_settings": settings},
        })
    plan = {
        "schema": 1, "batch": batch, "voice_id": voice, "output_format": output_format,
        "rate_usd_per_1k": str(price), "rate_date": rate_date, "rate_source": rate_source,
        "requests": requests, "characters": sum(item["characters"] for item in requests),
        "estimated_usd": str(sum((Decimal(item["estimated_usd"]) for item in requests), Decimal(0))),
        "budget_basis": "Tagged Unicode characters, every take; excludes unquoted taxes/surcharges. Not a provider-side hard cap.",
    }
    return {**plan, "plan_sha256": digest(plan)}


def validate_plan(plan: dict) -> None:
    expected = build_plan(plan["batch"], plan["rate_usd_per_1k"], plan["rate_date"], plan["rate_source"])
    if plan != expected:
        raise ValueError("Plan changed or is invalid; rebuild and obtain approval for its new digest")


def validate_approval(plan: dict, approval: dict) -> Decimal:
    validate_plan(plan)
    accepted = approval.get("demo_approved") is True
    # An explicit instruction to proceed with paid production supersedes the demo
    # checkpoint. Record that authorization honestly instead of inventing demo acceptance.
    production = (approval.get("production_authorized") is True
                  and isinstance(approval.get("authorization_basis"), str)
                  and bool(approval["authorization_basis"].strip()))
    if approval.get("plan_sha256") != plan["plan_sha256"] or not (accepted or production):
        raise ValueError("Exact-plan binding and actual user authorization are required")
    confirmation = approval.get("user_confirmation")
    if not isinstance(confirmation, str) or not confirmation.strip():
        raise ValueError("Record the actual user confirmation; never infer it from credentials")
    cap = money(approval.get("max_usd"))
    if Decimal(plan["estimated_usd"]) > cap:
        raise ValueError("Quoted batch exceeds the approved USD estimate ceiling")
    if placeholder(plan["voice_id"]):
        raise ValueError("Replace the example voice ID with a verified, authorized voice")
    if (date.today() - date.fromisoformat(plan["rate_date"])).days > 7:
        raise ValueError("Quote is over seven days old; refresh pricing and approval")
    return cap


def load_key() -> str:
    environment = dict(os.environ)
    environment["VIDEO_ENV"] = str(ROOT / ".env")
    result = subprocess.run(
        ["bash", str(ROOT / "skills/opus-video-pipeline/scripts/secret.sh"), KEY_NAME],
        env=environment, capture_output=True, text=True, check=False,
    )
    value = result.stdout.strip()
    if result.returncode or placeholder(value) or not re.fullmatch(r"[A-Za-z0-9_.-]{8,256}", value):
        raise ValueError("No usable ElevenLabs credential; check the environment, owner-only .env or Keychain")
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        raise urllib.error.HTTPError(request.full_url, code, "Redirect refused", headers, response)


def request_audio(plan: dict, item: dict, key: str) -> tuple[dict, str | None]:
    url = API + urllib.parse.quote(plan["voice_id"], safe="") + "/with-timestamps?" + urllib.parse.urlencode({
        "output_format": plan["output_format"]
    })
    request = urllib.request.Request(url, data=json.dumps(item["payload"]).encode(), method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json",
    })
    opener = urllib.request.build_opener(NoRedirect())
    with opener.open(request, timeout=180) as response:
        return json.load(response), response.headers.get("request-id")


def save_json(path: Path, value: object, exclusive: bool = False) -> None:
    if path.is_symlink():
        raise ValueError("Refusing a symlink output")
    if exclusive:
        with path.open("x") as destination:
            json.dump(value, destination, ensure_ascii=False, indent=2)
            destination.write("\n")
        return
    temporary = path.with_suffix(path.suffix + ".pending")
    with temporary.open("x") as destination:
        json.dump(value, destination, ensure_ascii=False, indent=2)
        destination.write("\n")
        destination.flush()
        os.fsync(destination.fileno())
    temporary.replace(path)


def generate(plan: dict, approval: dict, out: Path) -> dict:
    cap = validate_approval(plan, approval)
    if out.is_symlink() or any(parent.is_symlink() for parent in out.parents):
        raise ValueError("Refusing a symlink output directory")
    out.mkdir(parents=True, exist_ok=True)
    lock_path = out / ".lock"
    if lock_path.is_symlink():
        raise ValueError("Refusing a symlink lock")
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger_path = out / "ledger.json"
        if ledger_path.is_symlink():
            raise ValueError("Refusing a symlink ledger")
        ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {
            "plan_sha256": plan["plan_sha256"], "entries": {}, "reserved_usd": "0"
        }
        if ledger["plan_sha256"] != plan["plan_sha256"]:
            raise ValueError("This output directory belongs to another batch")
        known = {item["id"] for item in plan["requests"]}
        if set(ledger["entries"]) - known:
            raise ValueError("Unexpected ledger entries; inspect without submitting")
        costs = {item["id"]: item["estimated_usd"] for item in plan["requests"]}
        reserved = Decimal(0)
        for name, entry in ledger["entries"].items():
            if entry.get("estimated_usd") != costs[name] or entry.get("status") not in {"complete", "submitted_or_uncertain"}:
                raise ValueError("Ledger does not match its approved requests")
            reserved += Decimal(costs[name])
        if Decimal(ledger["reserved_usd"]) != reserved or reserved > cap:
            raise ValueError("Ledger reservation does not match its request history")
        key = None
        for item in plan["requests"]:
            name = item["id"]
            audio_path = out / (name + ".mp3")
            alignment_path = out / (name + ".alignment.json")
            prior = ledger["entries"].get(name)
            if prior:
                if prior["status"] != "complete":
                    raise ValueError("Uncertain request exists; inspect/recover it, never automatically retry")
                if audio_path.is_symlink() or alignment_path.is_symlink() or not alignment_path.is_file():
                    raise ValueError("Completed output is missing or unsafe; recover without regeneration")
                if not audio_path.is_file() or hashlib.sha256(audio_path.read_bytes()).hexdigest() != prior["audio_sha256"]:
                    raise ValueError("Completed audio changed; recover it instead of regenerating")
                if hashlib.sha256(alignment_path.read_bytes()).hexdigest() != prior["alignment_sha256"]:
                    raise ValueError("Completed alignment changed; recover it instead of regenerating")
                continue
            if audio_path.exists() or audio_path.is_symlink() or alignment_path.exists() or alignment_path.is_symlink():
                raise ValueError("Untracked output exists; refusing overwrite or duplicate generation")
            reserve = Decimal(ledger["reserved_usd"]) + Decimal(item["estimated_usd"])
            if not reserve.is_finite() or reserve > cap:
                raise ValueError("Next request exceeds the approved estimate ceiling")
            if key is None:
                key = load_key()
            ledger["reserved_usd"] = str(reserve)
            ledger["entries"][name] = {"status": "submitted_or_uncertain", "estimated_usd": item["estimated_usd"]}
            save_json(ledger_path, ledger)
            try:
                response, request_id = request_audio(plan, item, key)
                ledger["entries"][name]["request_id"] = request_id
                save_json(ledger_path, ledger)
                audio = base64.b64decode(response["audio_base64"], validate=True)
                if not audio:
                    raise ValueError("Empty audio")
                with audio_path.open("xb") as destination:
                    destination.write(audio)
                alignment = {"clean_text": item["clean_text"], "synthesis_text": item["payload"]["text"],
                             "alignment": response.get("alignment"),
                             "normalized_alignment": response.get("normalized_alignment"),
                             "caption_mapping_verified": False}
                save_json(alignment_path, alignment, exclusive=True)
                ledger["entries"][name].update({
                    "status": "complete", "request_id": request_id,
                    "audio_sha256": hashlib.sha256(audio).hexdigest(),
                    "alignment_sha256": hashlib.sha256(alignment_path.read_bytes()).hexdigest(),
                    "audio_qa": "pending measured QA and user listening",
                })
                save_json(ledger_path, ledger)
            except Exception as error:
                detail = f"HTTP {error.code}" if isinstance(error, urllib.error.HTTPError) else type(error).__name__
                raise ValueError(f"Generation stopped ({detail}); request remains reserved. Recover before retrying") from None
        return ledger


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check-env", help="Report credential field status without showing or authenticating it")
    planner = commands.add_parser("plan", help="Offline payload/count/quote; no API or key access")
    planner.add_argument("--batch", type=Path, required=True)
    planner.add_argument("--usd-per-1k", required=True)
    planner.add_argument("--rate-date", required=True)
    planner.add_argument("--rate-source", required=True)
    planner.add_argument("--out", type=Path, required=True)
    runner = commands.add_parser("generate", help="Paid: exact approval required, no retry or provider fallback")
    runner.add_argument("--plan", type=Path, required=True)
    runner.add_argument("--approval", type=Path, required=True)
    runner.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "check-env":
            result = check_env()
        elif args.command == "plan":
            result = build_plan(json.loads(args.batch.read_text()), args.usd_per_1k, args.rate_date, args.rate_source)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            save_json(args.out, result, exclusive=True)
            result = {name: result[name] for name in ("plan_sha256", "characters", "estimated_usd", "budget_basis")}
        else:
            result = generate(json.loads(args.plan.read_text()), json.loads(args.approval.read_text()), args.out_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError, InvalidOperation):
        print("Operation refused or incomplete. Check schema, approval, permissions and ledger; no automatic retry.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
