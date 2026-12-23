"""Stage 6: guarded fal.ai job runner. Python stdlib only.

Only `submit` costs money. Everything else is free: schema, key-check, price, upload, prepare, approve,
status, download, backup. One job folder = one paid request, with this state machine:

  draft --upload--> ready --prepare--> awaiting_approval --approve--> approved
        --submit (claim, ONE POST)--> submitted --download--> downloaded --backup--> complete
  A POST that times out or loses its connection leaves `submission_unknown`: recover it (status/download
  with the saved URLs, then the fal dashboard's request history). Never POST again for the same job.

The key comes from the macOS Keychain (service name in restyle.json, default `fal-api-key`) or FAL_KEY /
FAL_API_KEY in the environment. It is never printed, logged, written, or put on a command line, and it is
only ever sent to fal's own API hosts (ALLOWED_KEY_HOSTS). Output files are downloaded without the key.
"""
import argparse
import http.client
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from r2r_common import Stop, digest, now, read_json, require, sha256_file, write_json

QUEUE = "https://queue.fal.run/"
REST = "https://rest.fal.ai"                       # storage token + legacy upload (fal-client 1.0.3 flows)
CDN_UPLOAD_LIFETIME_S = 30 * 24 * 3600              # uploaded inputs expire after 30 days (fal default is unclear)
API = "https://api.fal.ai/v1/"
SCHEMA = "https://fal.ai/api/openapi/queue/openapi.json?"
ALLOWED_KEY_HOSTS = {"queue.fal.run", "rest.alpha.fal.ai", "rest.fal.ai", "api.fal.ai"}
STORAGE_HOST_SUFFIX = ".fal.media"                  # gets a short-lived storage token, never the API key
_TEST_HOST = os.environ.get("R2R_FAL_TEST_HOST")       # offline tests point every fal URL at a local mock
if _TEST_HOST and _TEST_HOST.split(":")[0] not in ("127.0.0.1", "localhost"):
    raise SystemExit("R2R_FAL_TEST_HOST must be a localhost mock (127.0.0.1:<port>)")


# ---------------------------------------------------------------- credential

def key_from_env_file(path):
    """FAL_KEY / FAL_API_KEY from a .env file: parsed as text (never sourced), owner-only permissions required.
    Returns None when the file holds no key yet (an unfilled placeholder)."""
    p = Path(path).expanduser()
    require(p.is_file(), f"No .env file at {p}")
    require(p.stat().st_mode & 0o077 == 0, f"{p} is readable by other users; run: chmod 600 '{p}'")
    require(p.stat().st_size <= 65536, f"{p} is unexpectedly large")
    values = {}
    for line in p.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, sep, value = line.partition("=")
        name, value = name.strip(), value.strip()
        if not sep or name not in ("FAL_KEY", "FAL_API_KEY"):
            continue
        if value[:1] in ("'", '"'):
            end = value.find(value[0], 1)
            require(end > 0, f"Unclosed quote for {name} in {p}")
            value = value[1:end]
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        if value:
            require(values.get(name, value) == value, f"{name} is set twice with different values in {p}")
            values[name] = value
    require(len(set(values.values())) <= 1, f"FAL_KEY and FAL_API_KEY disagree in {p}")
    return _valid(next(iter(values.values()))) if values else None


def env_file_for(paths):
    """The project's .env (restyle.json -> credential.env_file), found by walking up from any given path."""
    for start in paths or []:
        for d in [Path(start).expanduser().resolve(), *Path(start).expanduser().resolve().parents]:
            cfg = d / "restyle.json"
            if cfg.is_file():
                rel = read_json(cfg).get("credential", {}).get("env_file")
                return (d / rel) if rel else None
    return None


def fal_key(service="fal-api-key", env_file=None):
    """Exported FAL_KEY/FAL_API_KEY first, then the project's .env file, then the macOS Keychain."""
    for name in ("FAL_KEY", "FAL_API_KEY"):
        if os.environ.get(name):
            return _valid(os.environ[name])
    if env_file and Path(env_file).expanduser().is_file():
        k = key_from_env_file(env_file)
        if k:
            return k
    require(not _TEST_HOST, "Test mode (R2R_FAL_TEST_HOST) never reads the Keychain")
    if shutil.which("security"):
        r = subprocess.run(["security", "find-generic-password", "-s", service, "-w"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return _valid(r.stdout.strip())
    where = f"paste it after FAL_KEY= in {Path(env_file).expanduser()}, " if env_file else ""
    raise Stop(f"No fal key: {where}store it in the Keychain (service '{service}') or export FAL_KEY; "
               f"see references/credentials.md. (No free tool here does this step; the render you started from is unaffected "
               "and the film can be finished with it.)")


def _valid(key):
    require(key and not any(c.isspace() for c in key) and all(32 < ord(c) < 127 for c in key),
            "The stored fal key has an invalid format")
    return key


def redact(value, key):
    if isinstance(value, str):
        return value.replace(key, "[REDACTED]") if key else value
    if isinstance(value, list):
        return [redact(v, key) for v in value]
    if isinstance(value, dict):
        return {k: redact(v, key) for k, v in value.items()}
    return value


# ---------------------------------------------------------------- HTTP

class HTTPStatus(Stop):
    """fal answered with an HTTP error. `uncertain` = the request may still have been accepted (gateway errors,
    timeouts, rate limits): a submit with this outcome is unknown, never rejected."""
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code
        self.uncertain = code in (408, 409, 429) or code >= 500


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def _route(url):
    if _TEST_HOST:
        p = urllib.parse.urlsplit(url)
        return urllib.parse.urlunsplit(("http", _TEST_HOST, "/" + p.hostname + p.path, p.query, ""))
    return url


def _check_host(url):
    p = urllib.parse.urlsplit(url)
    require(p.scheme == "https" and p.hostname in ALLOWED_KEY_HOSTS and p.port in (None, 443)
            and not p.username and not p.password, f"Refusing to send the fal key to {p.hostname}")


def api(url, key, payload=None, method=None, timeout=60):
    """One authenticated request, no retries and no redirects (a redirect could carry the key elsewhere)."""
    _check_host(url)
    headers = {"Authorization": "Key " + key, "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(_route(url), data=data, headers=headers, method=method)
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = redact(e.read().decode("utf-8", "replace"), key)[:600]
        except Exception:
            pass
        raise HTTPStatus(e.code, f"fal HTTP {e.code} for {urllib.parse.urlsplit(url).path}: {detail}") from None
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException):
        raise ConnectionError(f"connection to {urllib.parse.urlsplit(url).hostname} failed or timed out") from None
    try:
        return redact(json.loads(body) if body else {}, key)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ConnectionError("fal returned a 2xx response that is not JSON") from None


def public_json(url, timeout=60):
    req = urllib.request.Request(_route(url), headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def endpoint_id(v):
    require(re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_.-]+)+", v or "") and ".." not in v,
            f"Not an endpoint id: {v!r}")
    return v


# ---------------------------------------------------------------- free reads

def schema(endpoint, out_dir=None):
    data = public_json(SCHEMA + urllib.parse.urlencode({"endpoint_id": endpoint_id(endpoint)}))
    if out_dir:
        write_json(Path(out_dir) / (endpoint.replace("/", "__") + ".json"), data)
    return data


def input_schema(openapi):
    """The POST body schema of the endpoint's queue submit operation."""
    comps = openapi.get("components", {}).get("schemas", {})
    for path, ops in openapi.get("paths", {}).items():
        post = ops.get("post")
        if not post or "requestBody" not in post:
            continue
        ref = post["requestBody"]["content"]["application/json"]["schema"].get("$ref", "")
        if ref:
            return comps[ref.split("/")[-1]], comps
    raise Stop("No POST input schema in the OpenAPI document")


def validate_input(payload, openapi):
    """Check required fields, unknown fields, enums, array limits and simple types against the schema."""
    sch, comps = input_schema(openapi)
    props, problems = sch.get("properties", {}), []
    for r in sch.get("required", []):
        if r not in payload:
            problems.append(f"missing required field {r}")
    for k, v in payload.items():
        spec = props.get(k)
        if spec is None:                     # fields never transfer between endpoints: unknown = mistake
            problems.append(f"unknown field {k}")
            continue
        alts = spec.get("anyOf") or [spec]
        alts = [comps[a["$ref"].split("/")[-1]] if "$ref" in a else a for a in alts]
        if not any(_fits(v, a) for a in alts):
            problems.append(f"{k}={str(v)[:60]!r} does not fit the schema {json.dumps(spec)[:200]}")
    return problems


def _fits(v, a):
    t = a.get("type")
    if "enum" in a and v not in a["enum"]:
        return False
    if t == "null":
        return v is None
    if t == "string":
        if not isinstance(v, str):
            return False
        return len(v) <= a.get("maxLength", 10 ** 9)
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool) and a.get("minimum", -1e18) <= v <= a.get("maximum", 1e18)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool) and a.get("minimum", -1e18) <= v <= a.get("maximum", 1e18)
    if t == "boolean":
        return isinstance(v, bool)
    if t == "array":
        return isinstance(v, list) and a.get("minItems", 0) <= len(v) <= a.get("maxItems", 10 ** 9)
    if t == "object":
        return isinstance(v, dict)
    return True


def price(endpoint, key):
    url = API + "models/pricing?" + urllib.parse.urlencode({"endpoint_id": endpoint_id(endpoint)})
    return {"checked_at": now(), "source": url, "data": api(url, key)}


# ---------------------------------------------------------------- upload

_TOKEN = {}


def _storage_token(key):
    """Short-lived CDN upload token (cached until it expires)."""
    import time
    if _TOKEN.get("expires", 0) > time.time() + 60:
        return _TOKEN
    t = api(REST + "/storage/auth/token?storage_type=fal-cdn-v3", key, {})
    require(t.get("token") and t.get("base_url"), "Storage token response is incomplete")
    base = urllib.parse.urlsplit(t["base_url"])
    require(base.scheme == "https" and (base.hostname or "").endswith(STORAGE_HOST_SUFFIX),
            f"Unexpected storage host {base.hostname}")
    exp = t.get("expires_at")
    try:
        import datetime as _d
        expires = _d.datetime.fromisoformat(str(exp).replace("Z", "+00:00")).timestamp() if exp else time.time() + 600
    except ValueError:
        expires = time.time() + 600
    _TOKEN.clear()
    _TOKEN.update(token=t["token"], token_type=t.get("token_type", "Bearer"), base_url=t["base_url"].rstrip("/"),
                  expires=expires)
    return _TOKEN


def upload(path, key):
    """fal storage upload as fal-client 1.0.3 does it: CDN token flow (files up to 100 MB), else the legacy
    initiate + PUT flow. The API key goes only to rest.fal.ai; the CDN sees a short-lived storage token."""
    path = Path(path)
    require(path.is_file() and path.stat().st_size > 0, f"Nothing to upload at {path}")
    require(path.stat().st_size <= 100 * 1024 * 1024, f"{path.name} is over 100 MB; multipart upload not implemented")
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    data = path.read_bytes()
    file_url, flow = None, None
    try:
        tok = _storage_token(key)
        req = urllib.request.Request(_route(tok["base_url"] + "/files/upload"), data=data, method="POST", headers={
            "Authorization": f"{tok['token_type']} {tok['token']}", "Content-Type": ctype,
            "X-Fal-File-Name": path.name, "Accept": "application/json",
            "X-Fal-Object-Lifecycle": json.dumps({"expiration_duration_seconds": CDN_UPLOAD_LIFETIME_S})})
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=600) as r:
            file_url, flow = json.loads(r.read()).get("access_url"), "cdn-token"
    except (urllib.error.URLError, OSError, ValueError, Stop, KeyError):
        file_url = None
    if not file_url:
        init = api(REST + "/storage/upload/initiate?storage_type=gcs", key, {"content_type": ctype, "file_name": path.name})
        up, file_url, flow = init.get("upload_url"), init.get("file_url"), "initiate-put"
        require(up and file_url, "Upload initiate gave no URLs")
        req = urllib.request.Request(_route(up) if _TEST_HOST else up, data=data, method="PUT",
                                     headers={"Content-Type": ctype})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                require(200 <= r.status < 300, f"Upload PUT returned {r.status}")
        except urllib.error.HTTPError as e:
            raise Stop(f"Upload PUT failed with HTTP {e.code}") from None
    require(str(file_url).startswith("https://"), "Upload returned no HTTPS URL")
    return {"file": str(path), "sha256": sha256_file(path), "bytes": path.stat().st_size,
            "content_type": ctype, "url": file_url, "flow": flow, "uploaded_at": now()}


# ---------------------------------------------------------------- job state

def _state(job):
    return read_json(Path(job) / "state.json")


def _save(job, state, event, **extra):
    state.setdefault("log", []).append({"at": now(), "event": event, **extra})
    write_json(Path(job) / "state.json", state)
    return state


def draft(job, spec):
    """Create a job folder from a draft spec (quote.py writes these). Local files are uploaded later."""
    job = Path(job)
    require(not (job / "state.json").exists(), f"{job} already exists; one folder per paid request")
    job.mkdir(parents=True, exist_ok=True)
    write_json(job / "draft.json", spec)
    return _save(job, {"status": "draft", "endpoint": spec["endpoint"]}, "draft")


def _age_days(iso):
    import datetime as _d
    return (_d.datetime.now(_d.timezone.utc) - _d.datetime.fromisoformat(iso)).total_seconds() / 86400


def do_upload(job, key):
    """Replace every {"$file": path} in the draft input with a fal CDN URL. Re-uses identical uploads."""
    job = Path(job)
    st = _state(job)
    require(st["status"] in ("draft", "ready"), f"{job.name}: uploads happen before approval")
    spec = read_json(job / "draft.json")
    cache_p = job.parent / "_uploads.json"                   # shared per batch: same bytes, same URL
    cache = read_json(cache_p) if cache_p.exists() else {}
    log = []

    def walk(v):
        if isinstance(v, dict) and set(v) == {"$file"}:
            p = Path(v["$file"]).expanduser().resolve()
            h = sha256_file(p)
            if h in cache and _age_days(cache[h]["uploaded_at"]) > 25:
                del cache[h]                                # uploads expire after 30 days
            if h not in cache:
                cache[h] = upload(p, key)
                write_json(cache_p, cache)
            log.append(cache[h])
            return cache[h]["url"]
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        return v

    spec["input"] = walk(spec["input"])
    write_json(job / "uploads.json", log)
    write_json(job / "ready.json", spec)
    st["status"] = "ready"
    return _save(job, st, "uploaded", files=len(log))


def prepare(job, quote):
    """Freeze the exact request + price lines; from here the input can't change without a new job.
    The quote must come from quote.py finalize (live price checked), match the uploaded request, and its estimate
    must equal what pricing.py computes from the job's own context. Dry-run or lint-failing jobs never pass."""
    import pricing
    from r2r_common import load_profile
    job = Path(job)
    st = _state(job)
    require(st["status"] == "ready", f"{job.name}: upload inputs first (status {st['status']})")
    spec = read_json(job / "ready.json")
    ctx = read_json(job / "context.json")
    require(not ctx.get("dry_run") and not ctx.get("lint_errors"),
            f"{job.name} was drafted with --dry-run or with prompt-lint errors; it can never be approved")
    require(quote["endpoint"] == spec["endpoint"] and quote["input"] == spec["input"],
            "Quote does not match the uploaded request")
    require(not _has_local(quote["input"]), "Quote still contains local file references")
    require(quote.get("offline") is False and quote.get("live_price"), "Quote has no live price check (offline quote)")
    profile = load_profile(ctx["model"])
    pricing.check_live(profile, quote["live_price"])         # same check as finalize: never trust the quote file
    seg_like = dict(ctx.get("segment_layout") or {"frames": ctx["frames"]}, images=ctx.get("images", 1))
    expect = round(pricing.segment_usd(seg_like, profile, ctx["resolution"], n_images=ctx.get("n_refs", 0)), 4)
    require(abs(float(quote.get("estimate_usd", -1)) - expect) < 0.005,
            f"Quote estimate ${quote.get('estimate_usd')} differs from the pricing model's ${expect:.4f}")
    write_json(job / "quote.json", quote)
    st.update(status="awaiting_approval", quote_sha256=digest(quote))
    return _save(job, st, "quoted", estimate_usd=quote["estimate_usd"])


def _has_local(v):
    if isinstance(v, dict):
        return "$file" in v or any(_has_local(x) for x in v.values())
    if isinstance(v, list):
        return any(_has_local(x) for x in v)
    return isinstance(v, str) and (v.startswith("/") or v.startswith("~") or v.startswith("file:"))


def _budgets_path(job):
    return Path(job).resolve().parent.parent / "_budgets.json"        # <restyle>/jobs/_budgets.json


def approve(jobs, message, cap_usd, budget=None):
    """Record the user's own words for a batch. With `budget`, the cap covers every batch approved under that
    name (e.g. a plate batch and a video batch inside one "$5 for the climax"); without it, the batch alone."""
    require(message and message.strip(), "Approval needs the user's actual words")
    quotes = []
    for job in jobs:
        st = _state(job)
        require(st["status"] == "awaiting_approval", f"{Path(job).name} is {st['status']}, not awaiting approval")
        q = read_json(Path(job) / "quote.json")
        require(digest(q) == st["quote_sha256"], f"{Path(job).name}: quote changed after pricing")
        ctx_p = Path(job) / "context.json"
        ctx = read_json(ctx_p) if ctx_p.exists() else {}
        require(not ctx.get("dry_run") and not q.get("context", {}).get("dry_run"),
                f"{Path(job).name} is a dry-run job; it can't be approved")
        quotes.append(q["estimate_usd"])
    total = round(sum(quotes), 4)
    committed = 0.0
    if budget:
        bp = _budgets_path(jobs[0])
        books = read_json(bp) if bp.exists() else {}
        b = books.get(budget)
        if b:
            require(abs(b["cap_usd"] - cap_usd) < 1e-9, f"Budget '{budget}' was approved with a ${b['cap_usd']:.2f} cap; "
                                                       f"a different cap needs a new budget name and the user's words")
        committed = round(sum(e["usd"] for e in (b or {}).get("entries", []) if e["state"] == "approved"), 4)
    require(committed + total <= cap_usd + 1e-9,
            f"Batch estimate ${total:.2f}" + (f" + ${committed:.2f} already approved under '{budget}'" if budget else "")
            + f" exceeds the approved cap ${cap_usd:.2f}")
    for job in jobs:
        st = _state(job)
        st.update(status="approved", approval={"message": message.strip(), "cap_usd": cap_usd, "budget": budget,
                                              "batch_total_usd": total, "batch": [Path(j).name for j in jobs],
                                              "quote_sha256": st["quote_sha256"], "at": now()})
        _save(job, st, "approved")
    if budget:
        b = books.setdefault(budget, {"cap_usd": cap_usd, "message": message.strip(), "created": now(), "entries": []})
        for job, usd in zip(jobs, quotes):
            b["entries"].append({"job": str(Path(job).resolve()), "usd": usd, "state": "approved", "at": now()})
        write_json(bp, books)
    return total


def abandon(job, reason, user_confirmation=None):
    """Close a submission_unknown job as never received. Only after a history search found no match, or the
    user confirmed from the fal dashboard that no such request exists. Its budget reservation is released."""
    job = Path(job)
    st = _state(job)
    claimed_not_sent = st["status"] == "approved" and (job / "claim.lock").exists()   # crash after the lock, before
    require(st["status"] in ("submission_unknown", "submit_rejected", "submission_started") or claimed_not_sent,
            f"{job.name} is {st['status']}; only an unknown, rejected, started-but-unrecorded or claimed-but-unsent "
            f"submission can be abandoned")
    if not claimed_not_sent:                                  # the POST may have happened: prove it didn't
        hs = job / "history-search.json"
        searched_clean = hs.exists() and read_json(hs).get("matches") == []
        require(searched_clean or user_confirmation, "Run `recover --search` first (it must find no match), or record "
                                                     "the user's confirmation from the dashboard with --confirmed")
    st.update(status="abandoned", abandoned={"reason": reason, "user_confirmation": user_confirmation, "at": now()})
    _save(job, st, "abandoned", reason=reason)
    bp = _budgets_path(job)
    if bp.exists() and st.get("approval", {}).get("budget"):
        books = read_json(bp)
        for e in books.get(st["approval"]["budget"], {}).get("entries", []):
            if e["job"] == str(job.resolve()) and e["state"] == "approved":
                e.update(state="released", released_at=now())
        write_json(bp, books)
    return st


def submit(job, key):
    """The only paid call. Claims the job first, POSTs once, saves whatever comes back before parsing it."""
    job = Path(job)
    st = _state(job)
    require(st["status"] == "approved", f"{job.name}: status {st['status']}; submit needs an approved job "
                                        f"and never repeats (recover instead)")
    q = read_json(job / "quote.json")
    require(digest(q) == st["quote_sha256"] == st["approval"]["quote_sha256"], "Quote changed after approval")
    try:                                                     # atomic claim: a second process can never POST
        os.close(os.open(job / "claim.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        raise Stop(f"{job.name}: already claimed by another submit; recover instead") from None
    st["status"] = "submission_started"
    _save(job, st, "claimed")                                # a crash after this point can never re-POST
    try:
        receipt = api(QUEUE + endpoint_id(q["endpoint"]), key, q["input"], timeout=120)
    except ConnectionError as e:
        st["status"] = "submission_unknown"
        _save(job, st, "post_outcome_unknown", error=str(e))
        raise Stop(f"{job.name}: {e}. The request may exist and be billed. Run `recover --search`; do NOT submit again.")
    except HTTPStatus as e:
        st["status"] = "submission_unknown" if e.uncertain else "submit_rejected"
        _save(job, st, "post_outcome_unknown" if e.uncertain else "post_rejected", error=str(e), http=e.code)
        if e.uncertain:
            raise Stop(f"{job.name}: {e}. A gateway/rate-limit error does not prove the request was refused; it may be "
                       f"queued and billed. Run `recover --search`; do NOT submit again.") from None
        raise
    write_json(job / "submission.json", receipt)
    rid = receipt.get("request_id")
    if not rid:
        st["status"] = "submission_unknown"
        _save(job, st, "no_request_id")
        raise Stop(f"{job.name}: no request_id in the response (saved to submission.json). Recover; do not resubmit.")
    st.update(status="submitted", request_id=rid)
    return _save(job, st, "submitted", request_id=rid)


def _urls(job, q, rid):
    sub = job / "submission.json"
    r = read_json(sub) if sub.exists() else {}
    base = QUEUE + endpoint_id(q["endpoint"]).split("/")[0] + "/" + endpoint_id(q["endpoint"]).split("/")[1]
    return (r.get("status_url") or f"{base}/requests/{rid}/status",
            r.get("response_url") or f"{base}/requests/{rid}")


def status(job, key):
    job = Path(job)
    st = _state(job)
    rid = st.get("request_id")
    require(rid, f"{job.name}: no request_id saved. If status is submission_unknown, look the request up in the "
                 f"fal dashboard (Requests) for {st['endpoint']} around {st['log'][-1]['at']} and record it with "
                 f"`recover --request-id`.")
    q = read_json(job / "quote.json")
    s_url, _ = _urls(job, q, rid)
    res = api(s_url + ("&" if "?" in s_url else "?") + "logs=1", key)
    write_json(job / "fal-status.json", res)
    return res


def find_request(job, key):
    """Look the job up in fal's request history (last 24 h, API-scope key) by its exact input."""
    q = read_json(Path(job) / "quote.json")
    url = API + "models/requests/by-endpoint?" + urllib.parse.urlencode(
        {"endpoint_id": q["endpoint"], "expand": "payloads", "limit": 100})
    res = api(url, key)
    items = res.get("items") or res.get("requests") or []
    hits = [i for i in items if i.get("json_input") == q["input"]]
    write_json(Path(job) / "history-search.json", {"at": now(), "searched": len(items),
                                                    "matches": [h.get("request_id") for h in hits]})
    return hits


def recover(job, key, request_id=None, search=False):
    """For submission_unknown: adopt a request id seen in the dashboard, or search fal's request history
    for this job's exact input (exactly one match is adopted; none or several are reported)."""
    job = Path(job)
    st = _state(job)
    require(st["status"] in ("submission_unknown", "submitted", "submission_started", "submit_rejected"),
            f"{job.name} is {st['status']}")
    if search and not request_id:
        hits = find_request(job, key)
        require(len(hits) == 1, f"{job.name}: request history has {len(hits)} match(es) for this exact input in the "
                                f"last 24 h; check the dashboard. Do not resubmit while a match may exist.")
        request_id = hits[0]["request_id"]
    if request_id:
        require(re.fullmatch(r"[A-Za-z0-9-]{8,80}", request_id), "Odd request id")
        st.update(status="submitted", request_id=request_id)
        _save(job, st, "recovered", request_id=request_id)
    return status(job, key)


def cancel(job, key):
    """Ask fal to cancel a queued request (a running one may still finish and bill)."""
    job = Path(job)
    sub = read_json(job / "submission.json")
    require(sub.get("cancel_url"), "No cancel_url saved for this job")
    res = api(sub["cancel_url"], key, method="PUT")
    st = _state(job)
    _save(job, st, "cancel_requested", response=res)
    return res


def media_urls(value, found=None):
    found = [] if found is None else found
    if isinstance(value, dict):
        u = value.get("url")
        if isinstance(u, str) and u.startswith("https://") and u not in found:
            found.append(u)
        for v in value.values():
            media_urls(v, found)
    elif isinstance(value, list):
        for v in value:
            media_urls(v, found)
    return found


def download(job, key):
    """Fetch the result JSON and every media URL in it (CDN downloads carry no key)."""
    job = Path(job)
    st = _state(job)
    require(st["status"] in ("submitted", "downloaded"), f"{job.name} is {st['status']}")
    s = status(job, key)
    if str(s.get("status", "")).upper() != "COMPLETED":
        return {"status": s.get("status"), "queue_position": s.get("queue_position")}
    q = read_json(job / "quote.json")
    _, r_url = _urls(job, q, st["request_id"])
    try:
        result = api(r_url, key)
    except HTTPStatus as e:
        if e.uncertain:                       # gateway trouble fetching a finished result: just try again later
            raise Stop(f"{job.name}: result fetch failed ({e}); the job stays submitted, retry `download`") from None
        st["status"] = "generation_failed"    # fal finished but reports the generation failed
        _save(job, st, "generation_failed", error=str(e))
        raise Stop(f"{job.name}: fal reports the generation failed ({e}). Not retried: fix the input and quote "
                   f"a new job; check the fal dashboard for whether this request was billed.") from None
    write_json(job / "result.json", result)
    out = job / "outputs"
    out.mkdir(exist_ok=True)
    files = []
    for i, url in enumerate(media_urls(result)):
        ext = Path(urllib.parse.urlsplit(url).path).suffix or ".bin"
        dst = out / f"{st['request_id']}_{i}{ext}"
        if not dst.exists():
            p = urllib.parse.urlsplit(url)
            require(p.scheme == "https" and not p.username, "Unsafe media URL")
            tmp = dst.with_name(dst.name + ".partial")
            with urllib.request.urlopen(urllib.request.Request(_route(url) if _TEST_HOST else url), timeout=600) as r, \
                    open(tmp, "wb") as fh:
                shutil.copyfileobj(r, fh)
            require(tmp.stat().st_size > 0, f"Empty download from {p.hostname}")
            os.replace(tmp, dst)
        files.append({"file": str(dst), "url": url, "sha256": sha256_file(dst), "bytes": dst.stat().st_size})
    require(files, "Completed result has no media URLs; inspect result.json (no resubmission)")
    write_json(job / "outputs.json", files)
    st["status"] = "downloaded"
    _save(job, st, "downloaded", files=len(files))
    return {"status": "COMPLETED", "files": files}


def backup(job, backup_root):
    """Copy every output (and the job's receipts) to the backup folder, verified by checksum."""
    job = Path(job)
    st = _state(job)
    require(st["status"] == "downloaded", f"{job.name} is {st['status']}")
    dst = Path(backup_root).expanduser() / job.parent.name / job.name
    dst.mkdir(parents=True, exist_ok=True)
    copied = []
    for item in read_json(job / "outputs.json"):
        src = Path(item["file"])
        shutil.copyfile(src, dst / src.name)
        require(sha256_file(dst / src.name) == item["sha256"], f"Backup checksum mismatch for {src.name}")
        copied.append(str(dst / src.name))
    for name in ("quote.json", "state.json", "submission.json", "result.json", "outputs.json"):
        if (job / name).exists():
            shutil.copyfile(job / name, dst / name)
    st["status"] = "complete"
    st["backup"] = {"dir": str(dst), "files": copied, "verified": "local sha256; Drive sync confirmed separately"}
    return _save(job, st, "backed_up", files=len(copied))


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["schema", "key-check", "price", "upload", "prepare", "approve", "submit",
                                        "status", "recover", "cancel", "abandon", "download", "backup", "show"])
    ap.add_argument("--job", action="append", help="job folder (repeat for approve)")
    ap.add_argument("--endpoint")
    ap.add_argument("--out", help="schema: folder to save the OpenAPI JSON")
    ap.add_argument("--quote", help="prepare: quote.json written by quote.py")
    ap.add_argument("--message-file", help="approve: a file with the user's exact approval words")
    ap.add_argument("--cap", type=float, help="approve: the USD cap the user approved (for this batch, or the budget)")
    ap.add_argument("--budget", help="approve: name a budget shared by several batches under one cap")
    ap.add_argument("--reason", help="abandon: why the job is closed")
    ap.add_argument("--confirmed", help="abandon: the user's words confirming no such request in the dashboard")
    ap.add_argument("--request-id", help="recover: a request id seen in the fal dashboard")
    ap.add_argument("--search", action="store_true", help="recover: search fal request history for this exact input")
    ap.add_argument("--backup-dir")
    ap.add_argument("--keychain-service", default="fal-api-key")
    ap.add_argument("--env-file", help=".env with FAL_KEY (default: the project's, found from --job)")
    a = ap.parse_args(argv)
    key = None
    try:
        if a.command == "schema":
            d = schema(a.endpoint, a.out)
            sch, _ = input_schema(d)
            print(json.dumps({"endpoint": a.endpoint, "required": sch.get("required", []),
                              "fields": sorted(sch.get("properties", {}))}, indent=2))
            return
        if a.command == "show":
            for j in a.job or []:
                st = _state(j)
                print(f"{Path(j).name}: {st['status']} {st.get('request_id', '')}")
            return
        if a.command == "prepare":
            prepare(a.job[0], read_json(a.quote))
            print(f"{Path(a.job[0]).name}: awaiting_approval")
            return
        if a.command == "approve":
            require(a.message_file and a.cap is not None, "approve needs --message-file and --cap")
            total = approve(a.job, Path(a.message_file).read_text(encoding="utf-8"), a.cap, a.budget)
            print(f"approved {len(a.job)} job(s), batch estimate ${total:.2f}"
                  + (f" under budget '{a.budget}'" if a.budget else "") + f" (cap ${a.cap:.2f})")
            return
        if a.command == "abandon":
            require(a.reason, "abandon needs --reason")
            abandon(a.job[0], a.reason, a.confirmed)
            print(f"{Path(a.job[0]).name}: abandoned")
            return
        if a.command == "backup":
            for j in a.job:
                print(json.dumps(backup(j, a.backup_dir)["backup"], indent=2))
            return
        key = fal_key(a.keychain_service, a.env_file or env_file_for(a.job))
        if a.command == "key-check":
            p = price(a.endpoint or "fal-ai/flux/dev", key)
            print(json.dumps({"authenticated": True, "generation_submitted": False, "pricing": p}, indent=2))
        elif a.command == "price":
            print(json.dumps(price(a.endpoint, key), indent=2))
        elif a.command == "upload":
            for j in a.job:
                print(f"{Path(j).name}: {do_upload(j, key)['status']}")
        elif a.command == "submit":
            for j in a.job:
                st = submit(j, key)
                print(f"{Path(j).name}: submitted {st['request_id']}")
        elif a.command == "status":
            for j in a.job:
                s = status(j, key)
                print(f"{Path(j).name}: {s.get('status')} {s.get('queue_position', '')}")
        elif a.command == "recover":
            print(json.dumps(recover(a.job[0], key, a.request_id, a.search), indent=2)[:2000])
        elif a.command == "cancel":
            print(json.dumps(cancel(a.job[0], key), indent=2))
        elif a.command == "download":
            for j in a.job:
                r = download(j, key)
                print(f"{Path(j).name}: {r['status']} " + " ".join(Path(f['file']).name for f in r.get("files", [])))
    except Stop as e:
        sys.exit("Stopped: " + (redact(str(e), key) if key else str(e)))


if __name__ == "__main__":
    main()
