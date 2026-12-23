#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["anthropic>=2,<3"]
# ///
"""delegate: hand a heavy, self-contained task to the Claude API and keep the result in a file.

    delegate.py check [--ping]                      is the credential accepted (and are there credits)
    delegate.py run --prompt-file brief.md --file a.log --file b.pdf --out result.md
    delegate.py run ... --count                     exact input tokens and a cost estimate, nothing sent
    delegate.py batch submit spec.json              many tasks at half price, answered within a day
    delegate.py batch collect BATCH_ID --out-dir results [--wait]
    delegate.py ledger [--month 2026-12]            what has been spent, as estimated here

Credential: DELEGATE_API_KEY in ~/.config/delegate/env (owner-only), else whatever the SDK finds
itself (an `ant auth login` sign-in). Every call is written to ~/.config/delegate/ledger.jsonl
with its token counts and an estimated price; prompts and answers are not.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

HOME = Path(os.environ.get("DELEGATE_HOME", "~/.config/delegate")).expanduser()
ENV_FILE, LEDGER, BATCHES = HOME / "env", HOME / "ledger.jsonl", HOME / "batches"
SETTINGS = ("DELEGATE_API_KEY", "DELEGATE_MODEL", "DELEGATE_EFFORT", "DELEGATE_MONTHLY_CAP_USD")

# A family alias means "the newest model of that family this credential can use": it is looked up in the
# Models API on every call, so a new release is picked up without an edit here (a dateless id such as
# claude-opus-5-6 is a pinned snapshot, and the API has no evergreen "latest" id). The ids below are used
# only when the model list cannot be read.
FAMILIES = {"opus": "claude-opus-", "fable": "claude-fable-", "sonnet": "claude-sonnet-", "haiku": "claude-haiku-"}
ALIASES = {"opus": "claude-opus-5-6", "fable": "claude-fable-5-2",
           "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}
DEFAULT_MODEL, DEFAULT_EFFORT = "opus", "high"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
# US$ per million tokens: input, output, cache read, 5-minute cache write.
# Read from platform.claude.com/docs/en/about-claude/pricing on 2026-12-21; the 5.6 models from their overview
# pages on 2026-12-22. A newer model of a listed family is estimated at that family's newest listed price.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0, 0.20, 10.0),
    "claude-opus-5-6": (4.0, 20.0, 0.20, 5.0),
    "claude-sonnet-5-6": (2.0, 10.0, 0.10, 2.5),
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10, 2.5),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}
HAIKU_LONG_PROMPT, HAIKU_LONG_FACTOR = 100_000, 5  # Haiku 5.5 costs 5x past a 100K-token prompt
WEB_SEARCH_USD = 0.01                              # US$10 per 1,000 searches; web fetch is free
BATCH_FACTOR = 0.5
# Models whose safety classifiers can decline a request and that accept a server-side fallback.
FALLBACK_MODELS = {"claude-fable-5-2", "claude-fable-5-1", "claude-opus-5-6", "claude-opus-5-5", "claude-opus-5",
                   "claude-sonnet-5-6", "claude-sonnet-5-5"}
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_RESUMES = 8  # how often a turn paused by a server tool is sent back to continue

IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
          ".gif": "image/gif", ".webp": "image/webp"}
SECRET_NAMES = {"credentials.json", "id_rsa", "id_ed25519", ".netrc", ".npmrc", ".pypirc"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keychain", ".keychain-db"}
BATCH_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")

DEFAULT_SYSTEM = (
    "You are doing a piece of work handed over by another Claude that is partway through a larger "
    "job for a user. Everything you have is in this request: there are no tools for reading other "
    "files, and nobody can answer a question, so where something is unclear choose the most "
    "sensible reading, say which one you chose, and carry on. Your reply is saved to a file and "
    "read by that Claude, not by the user. Give the finished work in the form the brief asks for, "
    "without preamble. Keep what you verified from the material apart from what you inferred, and "
    "say plainly when the material does not settle something."
)


NO_CREDENTIAL = 7   # exit code: nothing was sent because there is no key or sign-in


def die(message, code=2):
    print(f"delegate: {message}", file=sys.stderr)
    sys.exit(code)


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def settings():
    values = {}
    if ENV_FILE.exists():
        mode = ENV_FILE.stat().st_mode & 0o777
        if mode & 0o077:
            print(f"delegate: warning: {ENV_FILE} can be read by other accounts; "
                  f"run: chmod 600 {ENV_FILE}", file=sys.stderr)
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip().removeprefix("export ").strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                values[name.strip()] = value.strip().strip("'\"")
    for name in SETTINGS:
        if os.environ.get(name):
            values[name] = os.environ[name]
    return {name: value for name, value in values.items() if value}


def make_client(cfg):
    """Return (client, where the credential came from). The key itself is never printed."""
    if cfg.get("DELEGATE_API_KEY"):
        where = "DELEGATE_API_KEY from " + ("the environment" if os.environ.get("DELEGATE_API_KEY")
                                            else str(ENV_FILE))
        return anthropic.Anthropic(api_key=cfg["DELEGATE_API_KEY"]), where
    try:
        return anthropic.Anthropic(), "the SDK's own lookup (an `ant auth login` sign-in or ANTHROPIC_API_KEY)"
    except anthropic.AnthropicError as exc:
        die(f"no credential: put the key after DELEGATE_API_KEY= in {ENV_FILE} ({exc})", NO_CREDENTIAL)


def version_of(model_id, prefix):
    """(major, minor) of a dateless id of this family, or None (dated snapshots and other families)."""
    match = re.fullmatch(re.escape(prefix) + r"(\d{1,2})(?:-(\d{1,2}))?", model_id)
    return (int(match.group(1)), int(match.group(2) or 0)) if match else None


def newest(prefix, ids):
    found = [(version_of(model_id, prefix), model_id) for model_id in ids]
    found = [pair for pair in found if pair[0] is not None]
    return max(found)[1] if found else None


def resolve_model(name, cfg, client=None):
    """A model id. A family alias (opus, fable, sonnet, haiku) becomes the newest model of that family the
    credential lists; without a client, or when the list cannot be read, the id in ALIASES."""
    name = name or cfg.get("DELEGATE_MODEL") or DEFAULT_MODEL
    if name not in FAMILIES:
        return name
    if client is not None:
        try:
            model = newest(FAMILIES[name], [model.id for model in client.models.list()])
            if model:
                return model
            print(f"delegate: note: no {name} model in this credential's list; using {ALIASES[name]}", file=sys.stderr)
        except anthropic.AnthropicError as exc:
            print(f"delegate: note: could not list models ({type(exc).__name__}); "
                  f"{name} means {ALIASES[name]} for this call", file=sys.stderr)
    return ALIASES[name]


# ---- cost and ledger -------------------------------------------------------------------------

def usage_dict(usage):
    out = {field: getattr(usage, field, None) or 0 for field in
           ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
    out["web_search_requests"] = getattr(getattr(usage, "server_tool_use", None), "web_search_requests", None) or 0
    return out


def estimate(model, used, batch=False):
    """Estimated US$ for one response, or None for a model without a price here."""
    key = next((name for name in PRICES if model.startswith(name)), None)
    if key is None:  # a model newer than this table: its family's newest listed price
        family = next((prefix for prefix in FAMILIES.values() if model.startswith(prefix)), None)
        key = family and newest(family, PRICES)
    if key is None:
        return None
    p_in, p_out, p_read, p_write = PRICES[key]
    prompt = used["input_tokens"] + used["cache_read_input_tokens"] + used["cache_creation_input_tokens"]
    factor = HAIKU_LONG_FACTOR if key == "claude-haiku-5-5" and prompt > HAIKU_LONG_PROMPT else 1
    tokens = (used["input_tokens"] * p_in + used["cache_read_input_tokens"] * p_read
              + used["cache_creation_input_tokens"] * p_write + used["output_tokens"] * p_out)
    usd = tokens * factor / 1e6 * (BATCH_FACTOR if batch else 1)
    return usd + used["web_search_requests"] * WEB_SEARCH_USD


def add(total, used):
    for field, value in used.items():
        total[field] = total.get(field, 0) + value
    return total


def ledger_entries():
    if not LEDGER.exists():
        return []
    return [json.loads(line) for line in LEDGER.read_text().splitlines() if line.strip()]


def month_spend(month=None):
    month = month or datetime.now().strftime("%Y-%m")
    return sum(entry.get("est_usd") or 0 for entry in ledger_entries() if entry["ts"].startswith(month))


def record(**entry):
    HOME.mkdir(parents=True, exist_ok=True)
    entry = {"ts": now(), "cwd": os.getcwd(), **entry}
    with LEDGER.open("a") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def guard_cap(cfg, over_cap):
    cap = cfg.get("DELEGATE_MONTHLY_CAP_USD")
    if not cap or over_cap:
        return
    spent = month_spend()
    if spent >= float(cap):
        die(f"this month's estimated spend is US${spent:.2f}, at or over DELEGATE_MONTHLY_CAP_USD={cap} "
            f"in {ENV_FILE}. Ask the user before passing --over-cap.", 6)


def money(usd):
    if usd is None:
        return "no price for this model"
    return "under US$0.0001" if 0 < usd < 0.0001 else f"US${usd:.4f}"


# ---- building a request ----------------------------------------------------------------------

def file_block(path):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        die(f"{path}: not a file (pass files, not folders)")
    name = path.name
    if (name == ".env" or name.startswith(".env.") or name in SECRET_NAMES
            or path.suffix.lower() in SECRET_SUFFIXES or HOME.resolve() in path.parents):
        die(f"{path}: looks like a credential file; it is not sent")
    suffix = path.suffix.lower()
    if suffix in IMAGES or suffix == ".pdf":
        data = base64.standard_b64encode(path.read_bytes()).decode()
        kind, media = ("image", IMAGES[suffix]) if suffix in IMAGES else ("document", "application/pdf")
        return {"type": kind, "source": {"type": "base64", "media_type": media, "data": data}}
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        die(f"{path}: not UTF-8 text, an image or a PDF; convert it to one of those first")
    return {"type": "text", "text": f'<document path="{sent_name(path)}">\n{no_home(text)}\n</document>'}


def no_home(text):
    """Text as it is sent: the home folder's path (which carries the account name) written as ~."""
    return text.replace(str(Path.home()), "~")


def sent_name(path):
    """The path as the API sees it: relative to the working folder, else to the home folder as ~/…,
    so the account name in /Users/<name>/ does not leave this Mac."""
    for base, prefix in ((Path.cwd().resolve(), ""), (Path.home().resolve(), "~/")):
        try:
            return prefix + path.relative_to(base).as_posix()
        except ValueError:
            pass
    return str(path)


def user_content(files, prompt, shared=()):
    """Material first, the task last. `shared` blocks open the message and end a cached prefix."""
    blocks = [file_block(path) for path in shared]
    if blocks:
        blocks[-1]["cache_control"] = {"type": "ephemeral"}
    blocks += [file_block(path) for path in files]
    return blocks + [{"type": "text", "text": prompt}]


def base_params(model, effort, max_tokens, system, content):
    params = {"model": model, "max_tokens": max_tokens, "thinking": {"type": "adaptive"},
              "output_config": {"effort": effort}, "messages": [{"role": "user", "content": content}]}
    if system:
        params["system"] = system
    return params


def describe(params):
    """A request with its bulky parts replaced by sizes, for --dry-run."""
    def short(block):
        if block["type"] == "text":
            text = block["text"]
            return {"type": "text", "chars": len(text), "starts": text[:100]}
        return {"type": block["type"], "media_type": block["source"]["media_type"],
                "base64_chars": len(block["source"]["data"])}
    shown = dict(params)
    shown["messages"] = [{"role": m["role"], "content": [short(b) for b in m["content"]]}
                         for m in params["messages"]]
    return json.dumps(shown, ensure_ascii=False, indent=2)


def read_prompt(args):
    if args.prompt is not None:
        return args.prompt
    if args.prompt_file and args.prompt_file != "-":
        return Path(args.prompt_file).expanduser().read_text(encoding="utf-8")
    if args.prompt_file == "-" or not sys.stdin.isatty():
        return sys.stdin.read()
    die("give the brief with --prompt, --prompt-file or on standard input")


def read_system(args):
    if args.system_file:
        return Path(args.system_file).expanduser().read_text(encoding="utf-8")
    return DEFAULT_SYSTEM if args.system is None else args.system


def sources(message):
    """Web pages the answer cites, in order, once each."""
    seen = {}
    for block in message.content:
        for cite in getattr(block, "citations", None) or []:
            url = getattr(cite, "url", None)
            if url and url not in seen:
                seen[url] = getattr(cite, "title", None) or url
    return seen


def safe_write(path, text, force):
    path = Path(path).expanduser()
    if path.exists() and not force:
        die(f"{path} exists; pass --force to replace it or choose another name")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---- commands --------------------------------------------------------------------------------

def cmd_check(args):
    cfg = settings()
    client, where = make_client(cfg)
    print(f"credential: {where}")
    models = [model.id for model in client.models.list()]
    default = resolve_model(None, cfg, client)
    listed = "available" if default in models else "NOT in the model list of this credential"
    print(f"accepted; {len(models)} models visible; default {default}: {listed}")
    print("aliases now: " + ", ".join(f"{name} = {newest(prefix, models) or ALIASES[name] + ' (not listed)'}"
                                      for name, prefix in FAMILIES.items()))
    if args.ping:
        reply = client.messages.create(model="claude-haiku-5-5", max_tokens=64,
                                       output_config={"effort": "low"},
                                       messages=[{"role": "user", "content": "Reply with the word: ready"}])
        used = usage_dict(reply.usage)
        usd = estimate(reply.model, used)
        record(kind="ping", label="check --ping", model=reply.model, usage=used, est_usd=usd)
        print(f"a message call works (credits are available); estimated cost {money(usd)}")
    cap = cfg.get("DELEGATE_MONTHLY_CAP_USD")
    print(f"this month, as estimated here: US${month_spend():.2f}" + (f" of a US${cap} cap" if cap else ""))


def lookup_client(cfg):
    """A client for resolving an alias before anything is sent, or None when no key is configured."""
    return make_client(cfg)[0] if cfg.get("DELEGATE_API_KEY") else None


def cmd_run(args):
    cfg = settings()
    model = resolve_model(args.model, cfg, lookup_client(cfg))
    effort = args.effort or cfg.get("DELEGATE_EFFORT") or DEFAULT_EFFORT
    params = base_params(model, effort, args.max_tokens, read_system(args),
                         user_content(args.file, read_prompt(args)))
    if args.web:
        params["tools"] = [
            {"type": "web_search_20260318", "name": "web_search", "max_uses": args.web_max},
            {"type": "web_fetch_20260318", "name": "web_fetch", "max_uses": args.web_max},
        ]
    if model in FALLBACK_MODELS and not args.no_fallback:
        params["betas"], params["fallbacks"] = [FALLBACK_BETA], "default"
    if args.dry_run:
        print(describe(params))
        return 0
    client, _ = make_client(cfg)
    if args.count:
        counted = {name: params[name] for name in ("model", "messages", "system", "tools") if name in params}
        tokens = client.messages.count_tokens(**counted).input_tokens
        used = {"input_tokens": tokens, "output_tokens": 0, "cache_read_input_tokens": 0,
                "cache_creation_input_tokens": 0, "web_search_requests": 0}
        ceiling = estimate(model, {**used, "output_tokens": args.max_tokens})
        print(f"{tokens} input tokens on {model}: input {money(estimate(model, used))}; "
              f"at most {money(ceiling)} if the reply used all {args.max_tokens} output tokens "
              f"(thinking is billed as output). Nothing was sent.")
        return 0
    if args.out and Path(args.out).expanduser().exists() and not args.force:
        die(f"{args.out} exists; pass --force to replace it or choose another name")
    guard_cap(cfg, args.over_cap)

    api = client.beta.messages if "betas" in params else client.messages
    messages, total, usd, parts, cited = list(params["messages"]), {}, 0.0, [], {}
    for _ in range(MAX_RESUMES + 1):
        with api.stream(**{**params, "messages": messages}) as stream:
            for chunk in stream.text_stream:
                if not args.out:
                    sys.stdout.write(chunk)
                    sys.stdout.flush()
            message = stream.get_final_message()
        used = usage_dict(message.usage)
        cost = estimate(message.model, used)
        usd = None if cost is None or usd is None else usd + cost
        add(total, used)
        parts.append("".join(block.text for block in message.content if block.type == "text"))
        cited.update(sources(message))
        if message.stop_reason != "pause_turn":
            break
        messages.append({"role": "assistant", "content": message.content})  # a server tool paused the turn

    text = "".join(parts)
    if cited:
        listing = "\n\nSources:\n" + "\n".join(f"- {title}: {url}" for url, title in cited.items())
        text += listing
        if not args.out:
            sys.stdout.write(listing)
    if not args.out:
        sys.stdout.write("\n")
        sys.stdout.flush()
    out = str(safe_write(args.out, text, args.force)) if args.out else None
    label = args.label or (Path(args.out).name if args.out else "run")
    record(kind="run", label=label, model=message.model, asked_model=model, effort=effort, usage=total,
           est_usd=usd, stop_reason=message.stop_reason, request_id=getattr(message, "_request_id", None))
    summary = {"out": out, "chars": len(text), "model": message.model, "stop_reason": message.stop_reason,
               "usage": total, "est_usd": usd and round(usd, 4), "month_est_usd": round(month_spend(), 2)}
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr if not args.out else sys.stdout)
    if "fallbacks" in params and not message.model.startswith(model):
        print(f"delegate: note: asked for {model}, answered by {message.model} "
              "(the fallback after a declined request)", file=sys.stderr)
    if message.stop_reason == "refusal":
        details = getattr(message, "stop_details", None)
        die(f"the request was declined ({getattr(details, 'category', None)}): "
            f"{getattr(details, 'explanation', None)}. Reword the brief; do not resend it as it is.", 3)
    if message.stop_reason == "max_tokens":
        die(f"the reply was cut off at --max-tokens {args.max_tokens}; what arrived was kept. "
            "Raise --max-tokens (up to 128000) or split the task.", 4)
    return 0


def load_spec(path):
    path = Path(path).expanduser().resolve()
    spec = json.loads(path.read_text(encoding="utf-8"))
    tasks = spec.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        die('the spec needs "tasks": {"id": "prompt" or {"prompt": ..., "prompt_file": ..., "files": [...]}}')
    here = path.parent

    def local(name):
        return str((here / Path(name).expanduser()).resolve())

    shared = [local(name) for name in spec.get("shared_files", [])]
    built = {}
    for task_id, task in tasks.items():
        if not BATCH_ID.fullmatch(task_id):
            die(f"task id {task_id!r}: use 1 to 64 letters, digits, hyphens or underscores")
        task = {"prompt": task} if isinstance(task, str) else task
        prompt = task.get("prompt") or Path(local(task["prompt_file"])).read_text(encoding="utf-8")
        files = [local(name) for name in task.get("files", [])]
        # Shared material is a cached prefix only when more than one task can reuse it.
        built[task_id] = (user_content(files, prompt, shared) if len(tasks) > 1
                          else user_content(shared + files, prompt))
    return spec, built


def cmd_batch_submit(args):
    cfg = settings()
    spec, built = load_spec(args.spec)
    model = resolve_model(spec.get("model"), cfg, lookup_client(cfg))
    effort = spec.get("effort") or cfg.get("DELEGATE_EFFORT") or DEFAULT_EFFORT
    system = spec.get("system", DEFAULT_SYSTEM)
    max_tokens = spec.get("max_tokens", 16000)
    requests = [Request(custom_id=task_id,
                        params=MessageCreateParamsNonStreaming(**base_params(model, effort, max_tokens, system, content)))
                for task_id, content in built.items()]
    if args.dry_run:
        for request in requests:
            print(f"--- {request['custom_id']}\n{describe(request['params'])}")
        print(f"{len(requests)} requests on {model}; nothing was sent")
        return 0
    guard_cap(cfg, args.over_cap)
    client, _ = make_client(cfg)
    batch = client.messages.batches.create(requests=requests)
    BATCHES.mkdir(parents=True, exist_ok=True)
    state = {"id": batch.id, "submitted": now(), "spec": str(Path(args.spec).expanduser().resolve()),
             "label": spec.get("label") or Path(args.spec).stem, "model": model, "effort": effort,
             "tasks": len(requests), "collected": False}
    (BATCHES / f"{batch.id}.json").write_text(json.dumps(state, indent=2))
    print(json.dumps({"batch_id": batch.id, "tasks": len(requests), "model": model,
                      "status": batch.processing_status}))
    return 0


def cmd_batch_collect(args):
    cfg = settings()
    client, _ = make_client(cfg)
    while True:
        batch = client.messages.batches.retrieve(args.batch_id)
        if batch.processing_status == "ended":
            break
        counts = batch.request_counts
        status = f"{batch.processing_status}: {counts.processing} processing, {counts.succeeded} done"
        if not args.wait:
            die(f"{args.batch_id} is {status}. Come back later or pass --wait.", 5)
        print(f"delegate: {status}", file=sys.stderr)
        time.sleep(args.every)

    state_file = BATCHES / f"{args.batch_id}.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    out_dir = Path(args.out_dir).expanduser()
    total, usd, outcome, notes = {}, 0.0, {}, []
    for item in client.messages.batches.results(args.batch_id):
        kind = item.result.type
        outcome[kind] = outcome.get(kind, 0) + 1
        if kind == "succeeded":
            message = item.result.message
            used = usage_dict(message.usage)
            cost = estimate(message.model, used, batch=True)
            usd = None if cost is None or usd is None else usd + cost
            add(total, used)
            text = "".join(block.text for block in message.content if block.type == "text")
            safe_write(out_dir / f"{item.custom_id}.md", text, args.force)
            if message.stop_reason != "end_turn":
                notes.append(f"{item.custom_id}: stopped with {message.stop_reason}")
        else:
            error = item.result.error.to_dict() if kind == "errored" else {"type": kind}
            safe_write(out_dir / f"{item.custom_id}.error.json", json.dumps(error, indent=2), args.force)
            notes.append(f"{item.custom_id}: {kind}")
    if not state.get("collected"):
        record(kind="batch", label=state.get("label", args.batch_id), batch_id=args.batch_id,
               model=state.get("model"), effort=state.get("effort"), usage=total, est_usd=usd, results=outcome)
        if state:
            state_file.write_text(json.dumps({**state, "collected": True}, indent=2))
    print(json.dumps({"out_dir": str(out_dir), "results": outcome, "notes": notes, "usage": total,
                      "est_usd": usd and round(usd, 4), "month_est_usd": round(month_spend(), 2)},
                     ensure_ascii=False))
    return 0 if set(outcome) <= {"succeeded"} and not notes else 4


def cmd_ledger(args):
    entries = ledger_entries()
    if args.month:
        for entry in entries:
            if entry["ts"].startswith(args.month):
                used = entry.get("usage", {})
                print(f"{entry['ts']}  {money(entry.get('est_usd')):>24}  {entry.get('model') or '-':<20} "
                      f"in {used.get('input_tokens', 0):>8} out {used.get('output_tokens', 0):>7}  "
                      f"{entry.get('label')}  ({Path(entry['cwd']).name})")
    months = {}
    for entry in entries:
        calls, usd = months.get(entry["ts"][:7], (0, 0.0))
        months[entry["ts"][:7]] = (calls + 1, usd + (entry.get("est_usd") or 0))
    for month, (calls, usd) in sorted(months.items()):
        print(f"{month}: {calls} calls, about US${usd:.2f}")
    if not entries:
        print("nothing recorded yet")
    print("Estimates from token counts; the Console's Cost page has what was charged.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="is the credential accepted")
    check.add_argument("--ping", action="store_true", help="also send one tiny Haiku message, which proves credits exist")
    check.set_defaults(run=cmd_check)

    run = commands.add_parser("run", help="one task, answered now")
    run.add_argument("--prompt", help="the brief, as text")
    run.add_argument("--prompt-file", help="the brief, from a file ('-' for standard input)")
    run.add_argument("--file", action="append", default=[], metavar="PATH",
                     help="material to send whole: UTF-8 text, PDF or image (repeatable)")
    run.add_argument("--system", help="replace the built-in system prompt ('' for none)")
    run.add_argument("--system-file", help="replace the built-in system prompt from a file")
    run.add_argument("--model", help=f"model id, or a family ({', '.join(FAMILIES)}) for its newest model "
                                     f"(default {DEFAULT_MODEL})")
    run.add_argument("--effort", choices=EFFORTS, help=f"default {DEFAULT_EFFORT}")
    run.add_argument("--max-tokens", type=int, default=64000, help="ceiling for thinking plus the reply (default 64000)")
    run.add_argument("--out", help="write the answer here and print only a one-line summary")
    run.add_argument("--force", action="store_true", help="replace --out if it exists")
    run.add_argument("--web", action="store_true", help="let the model search and fetch the web (US$0.01 a search)")
    run.add_argument("--web-max", type=int, default=10, help="most searches and most fetches (default 10 each)")
    run.add_argument("--no-fallback", action="store_true", help="do not let another model answer a declined request")
    run.add_argument("--label", help="name for the ledger line (default: the --out file name)")
    run.add_argument("--count", action="store_true", help="count the input tokens and estimate the cost; send nothing")
    run.add_argument("--dry-run", action="store_true", help="print the request with sizes; no network")
    run.add_argument("--over-cap", action="store_true", help="send although the monthly cap is reached")
    run.set_defaults(run=cmd_run)

    batch = commands.add_parser("batch", help="many tasks at half price").add_subparsers(dest="batch_command", required=True)
    submit = batch.add_parser("submit", help="send a spec file")
    submit.add_argument("spec")
    submit.add_argument("--dry-run", action="store_true")
    submit.add_argument("--over-cap", action="store_true")
    submit.set_defaults(run=cmd_batch_submit)
    collect = batch.add_parser("collect", help="write each answer to OUT_DIR/<task id>.md")
    collect.add_argument("batch_id")
    collect.add_argument("--out-dir", required=True)
    collect.add_argument("--wait", action="store_true", help="poll until the batch has ended")
    collect.add_argument("--every", type=int, default=60, help="seconds between polls (default 60)")
    collect.add_argument("--force", action="store_true", help="replace answer files that exist")
    collect.set_defaults(run=cmd_batch_collect)

    ledger = commands.add_parser("ledger", help="estimated spend by month")
    ledger.add_argument("--month", help="list this month's calls, e.g. 2026-12")
    ledger.set_defaults(run=cmd_ledger)

    args = parser.parse_args()
    try:
        sys.exit(args.run(args) or 0)
    except anthropic.AuthenticationError as exc:
        die(f"the API refused the credential: {exc.message}. Replace the key in {ENV_FILE}.", 1)
    except anthropic.PermissionDeniedError as exc:
        die(f"the credential may not do this: {exc.message}", 1)
    except anthropic.NotFoundError as exc:
        die(f"not found, usually a model id this key cannot use: {exc.message}", 1)
    except anthropic.RateLimitError as exc:
        die(f"still rate-limited after the SDK's retries: {exc.message}. Wait, then run it again.", 1)
    except anthropic.BadRequestError as exc:
        hint = (" The organization this key belongs to has no credits left: stop and tell the user "
                "(a retry or another key of the same organization fails the same way)."
                if "credit balance" in str(exc.message).lower() else "")
        die(f"the API rejected the request: {exc.message}.{hint}", 1)
    except anthropic.APIStatusError as exc:
        die(f"API error {exc.status_code}: {exc.message}", 1)
    except anthropic.APIConnectionError as exc:
        die(f"could not reach the API: {exc}", 1)
    except anthropic.AnthropicError as exc:
        die(f"{exc} If this is about a missing credential, put the key after DELEGATE_API_KEY= in {ENV_FILE}.", 1)
    except TypeError as exc:  # how the SDK reports that it found no credential at all
        if "authentication method" not in str(exc):
            raise
        die(f"no credential found: put the key after DELEGATE_API_KEY= in {ENV_FILE} "
            f"(open -e {ENV_FILE}), then run `delegate.py check --ping`.", NO_CREDENTIAL)


if __name__ == "__main__":
    main()
