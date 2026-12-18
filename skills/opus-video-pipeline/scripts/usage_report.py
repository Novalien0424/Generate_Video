#!/usr/bin/env python3
"""Where a Claude Code session's tokens went: one line per agent, then the waste that can be acted on.

Reads the session transcript and its sub-agent transcripts (local JSONL under ~/.claude/projects),
never the network. Every turn re-reads the agent's whole context, so the cost of a run is mostly
turns x context size; this report shows which agents ran long at a large context and what their
turns were spent on.

  usage_report.py                       latest session of the project the shell is in
  usage_report.py --session ID|PATH     a named session (id or .jsonl path)
  usage_report.py --since "2026-11-15 08:00"   only turns since then (local time), every agent
  usage_report.py --json out.json       also write the numbers
"""
import argparse
import calendar
import collections
import glob
import json
import os
import re
import sys
import time
from pathlib import Path

# USD per million tokens (input, output, cache read, 5-minute cache write, 1-hour cache write).
# List prices on 2026-11-03; cache writes assumed 1.25x / 2x input where not published.
# They only weight the token classes against each other: on a subscription nothing here is billed.
PRICES = {"claude-opus-5-5": (4, 20, 0.20, 5, 8), "claude-fable-5-2": (8, 40, 0.20, 10, 16),
          "claude-sonnet-5-5": (2, 10, 0.10, 2.5, 4), "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125, 0.2)}
WAIT = re.compile(r"^\s*(\w+=\S+;\s*)*(sleep\b|until |while |tail -f|wait\b)|[;&]\s*sleep \d|^\s*echo\s+\"?(idle|wait|still)", re.I)
IMAGE = re.compile(r"\.(png|jpe?g|webp|gif)$", re.I)


def project_dir(cwd: Path) -> Path:
    root = Path.home() / ".claude" / "projects"
    for d in [cwd, *cwd.parents]:
        cand = root / re.sub(r"[^A-Za-z0-9]", "-", str(d))
        if cand.is_dir():
            return cand
    raise SystemExit(f"no Claude Code project folder for {cwd} under {root}; pass --session PATH")


def find_session(arg, cwd: Path) -> Path:
    if arg and Path(arg).is_file():
        return Path(arg)
    files = sorted(project_dir(cwd).glob("*.jsonl"), key=os.path.getmtime)
    if arg:
        files = [f for f in files if f.stem.startswith(arg)]
    if not files:
        raise SystemExit("no session transcript found")
    return files[-1]


def result_size(content):
    if isinstance(content, str):
        return len(content), 0
    chars = images = 0
    for b in content or []:
        if isinstance(b, dict):
            chars += len(b.get("text", "")) if b.get("type") == "text" else 0
            images += b.get("type") == "image"
    return chars, images


def stamp(d: dict) -> float:
    """A transcript line's UTC timestamp as epoch seconds (0 when it has none)."""
    try:
        return calendar.timegm(time.strptime((d.get("timestamp") or "")[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return 0.0


def transcript_lines(path: Path):
    with path.open(errors="replace") as stream:
        yield from stream


def read_agent(path: Path, name: str, since: float = 0.0) -> dict:
    """One transcript -> totals, per-turn records and the files it read; turns before `since` are left out."""
    turns, uses, reads = {}, {}, collections.Counter()
    a = dict(name=name, label="", model="", images=0, handback=None, renders=0, write_5m=0, write_1h=0)
    for line in transcript_lines(path):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        m = d.get("message") or {}
        content = m.get("content")
        if d.get("type") == "assistant":
            if since and stamp(d) < since:
                continue
            u, mid = m.get("usage") or {}, m.get("id")
            if mid and mid not in turns:
                cc = u.get("cache_creation") or {}
                a["write_5m"] += cc.get("ephemeral_5m_input_tokens", 0)
                a["write_1h"] += cc.get("ephemeral_1h_input_tokens", 0)
                a["model"] = m.get("model") or a["model"]
                turns[mid] = dict(inp=u.get("input_tokens", 0), read=u.get("cache_read_input_tokens", 0),
                                  new=u.get("cache_creation_input_tokens", 0), out=u.get("output_tokens", 0),
                                  tools=0, waits=0)
            t = turns.get(mid)
            for b in content if isinstance(content, list) else []:
                if not (isinstance(b, dict) and b.get("type") == "tool_use") or t is None:
                    continue
                inp = b.get("input") or {}
                uses[b.get("id")] = (b.get("name"), inp)
                t["tools"] += 1
                if b.get("name") == "Bash":
                    cmd = inp.get("command", "")
                    if WAIT.search(cmd):
                        t["waits"] += 1
                    elif re.search(r"\brender\b", cmd):
                        a["renders"] += 1
                elif "Handback" in (b.get("name") or "") and a["handback"] is None:
                    a["handback"] = len(turns)
        elif d.get("type") == "user":
            if isinstance(content, str):
                a["label"] = a["label"] or content
            for b in content if isinstance(content, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "text" and not b.get("text", "").startswith("<system-reminder"):
                    a["label"] = a["label"] or b["text"]
                if b.get("type") == "tool_result":
                    chars, images = result_size(b.get("content"))
                    a["images"] += images
                    tool, inp = uses.get(b.get("tool_use_id"), ("", {}))
                    if tool == "Read" and not IMAGE.search(inp.get("file_path", "")):
                        reads[inp.get("file_path", "?")] += chars
    ts = list(turns.values())
    ctx = [t["inp"] + t["read"] + t["new"] for t in ts]
    waiting = [c for t, c in zip(ts, ctx) if t["tools"] and t["waits"] == t["tools"]]
    cut = a["handback"] if a["handback"] is not None else len(ts)
    a.update(label=re.sub(r"\s+", " ", a["label"])[:70], turns=len(ts), context=sum(ctx), peak=max(ctx, default=0),
             read=sum(t["read"] for t in ts), new=sum(t["new"] for t in ts), inp=sum(t["inp"] for t in ts),
             out=sum(t["out"] for t in ts), wait_turns=len(waiting), wait_context=sum(waiting),
             later_context=sum(ctx[cut:]), parallel=sum(t["tools"] > 1 for t in ts),
             tool_turns=sum(t["tools"] > 0 for t in ts), reads=reads)
    if not (a["write_5m"] or a["write_1h"]):
        a["write_5m"] = a["new"]
    return a


def usd(a: dict):
    for prefix, (pin, pout, pread, w5, w1) in PRICES.items():
        if a["model"].startswith(prefix):
            return (a["inp"] * pin + a["out"] * pout + a["read"] * pread + a["write_5m"] * w5 + a["write_1h"] * w1) / 1e6
    return None


def report(session: Path, since: float = 0.0) -> dict:
    agents = [read_agent(session, "main", since)]
    for f in sorted(glob.glob(str(session.with_suffix("") / "subagents" / "*.jsonl")), key=os.path.getmtime):
        if os.path.getmtime(f) >= since:
            agents.append(read_agent(Path(f), Path(f).stem.replace("agent-", "")[:8], since))
    agents = [a for a in agents if a["turns"]]
    for a in agents:
        a["usd"] = usd(a)
    return dict(session=str(session), agents=agents)


def M(n):
    return f"{n / 1e6:7.1f}M"


def render(rep: dict, top: int) -> str:
    ag = rep["agents"]
    out = [f"session {rep['session']}", "",
           "agent     model     turns  peak ctx  re-read   written   output  waiting  after 1st  2+ tools  renders  est.USD  task",
           "                                                                turns    hand-back per turn"]
    for a in ag:
        pct = lambda n, d: f"{100 * n / d:3.0f}%" if d else "   -"
        out.append(f"{a['name']:9s} {a['model'].replace('claude-', '')[:9]:9s} {a['turns']:5d} {a['peak'] / 1e3:7.0f}k {M(a['read'])} {M(a['new'])} "
                   f"{a['out'] / 1e3:6.0f}k   {pct(a['wait_context'], a['context'])}     {pct(a['later_context'], a['context'])}"
                   f"      {pct(a['parallel'], a['tool_turns'])}   {a['renders'] if a['name'] != 'main' else '-':>5}  {a['usd'] if a['usd'] is not None else 0:7.0f}  {a['label']}")
    tot = {k: sum(a[k] for a in ag) for k in ("turns", "read", "new", "out", "context", "wait_context", "later_context")}
    known = [a["usd"] for a in ag if a["usd"] is not None]
    out += ["", f"total: {tot['turns']} turns, context re-read {M(tot['read']).strip()}, written to cache {M(tot['new']).strip()}, "
                f"output {tot['out'] / 1e6:.1f}M tokens; list-price estimate US${sum(known):.0f} (a weighting, not a bill)"]
    subs = [a for a in ag if a["name"] != "main"]
    if subs:
        c = sum(a["context"] for a in subs) or 1
        out.append(f"sub-agents: {100 * sum(a['wait_context'] for a in subs) / c:.0f}% of their input went to turns that only waited; "
                   f"{100 * sum(a['later_context'] for a in subs) / c:.0f}% came after the first hand-back")
    flags = []
    for a in subs:
        if a["context"] and a["wait_context"] / a["context"] > 0.10:
            flags.append(f"{a['name']}: {a['wait_turns']} turns only waited on a job ({100 * a['wait_context'] / a['context']:.0f}% of its input)")
        if a["peak"] > 400_000:
            flags.append(f"{a['name']}: context reached {a['peak'] / 1e3:.0f}k; every later turn re-read it")
        if a["renders"] > 2:
            flags.append(f"{a['name']}: {a['renders']} render commands inside the agent")
    if flags:
        out += ["", "to act on:"] + ["  " + f for f in flags]
    reads = collections.Counter()
    count = collections.Counter()
    for a in subs:
        for p, n in a["reads"].items():
            short = re.sub(r"^.*?/(videos|skills|\.claude)/", r"\1/", p)
            reads[short] += n
            count[short] += 1
    if reads:
        out += ["", "text files read by sub-agents (characters over all agents, agents that read it):"]
        out += [f"  {n:9d} {count[p]:3d}  {p}" for p, n in reads.most_common(top)]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--session", help="session id (prefix) or path to its .jsonl; default: the project's latest")
    ap.add_argument("--since", help='only turns since "YYYY-MM-DD HH:MM" (local time)')
    ap.add_argument("--top", type=int, default=15, help="how many files to list")
    ap.add_argument("--json", help="write the numbers to this file")
    args = ap.parse_args()
    since = time.mktime(time.strptime(args.since, "%Y-%m-%d %H:%M")) if args.since else 0.0
    rep = report(find_session(args.session, Path.cwd()), since)
    print(render(rep, args.top))
    if args.json:
        for a in rep["agents"]:
            a["reads"] = dict(a["reads"].most_common(args.top))
        Path(args.json).write_text(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
