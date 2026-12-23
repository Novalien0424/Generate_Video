#!/usr/bin/env python3
"""OpenAI image generation and editing for Generate_Video (stdlib only).

  oai_image.py gen  --prompt "..." --out pic.png [--size 1536x864] [--quality high] [--model gpt-image-2.6-sunburst]
  oai_image.py edit --image base.png [--image ref2.png] --prompt "..." --out pic.png [--mask m.png] [--complexity low]
  oai_image.py batch spec.json          # a base picture + edits of it, skipping files that exist (see SKILL.md)
  oai_image.py models                   # image models this key can use (free)
  oai_image.py ledger [--since 2026-12-01]

Every paid call appends one line to the ledger (default ~/.local/share/openai-image/ledger.jsonl, or
$OPENAI_IMAGE_LEDGER) with model, size, quality, usage tokens and the US$ estimate from the token prices below.
--dry-run prints the request without sending it. The key is read from $OPENAI_API_KEY, else from the project's
.env (owner-only, parsed as text, never sourced; $VIDEO_ENV, else $VIDEO_HOME/.env, else the
.env of the repository this file is in, else ~/Projects/Generate_Video/.env), else from the
macOS Keychain (service OPENAI_API_KEY). It is never printed.
Without a key, gen, edit and batch write a striped stand-in picture of the asked size and a note beside it
(<name>.placeholder.txt, with the prompt), so the rest of the film can go on. The note holds the stand-in's sha256: a
file that no longer matches it is your own picture, and is never written over, with or without a key.
Draw the picture in code instead, supply a file, or run the same command once a key is there.
"""
import argparse, base64, datetime, hashlib, json, os, pathlib, re, struct, subprocess, sys, time, urllib.error, urllib.request, zlib

API = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-image-2.6-sunburst"
# US$ per token, developers.openai.com/api/docs/pricing, read 2026-12-09 (same for gpt-image-2.6-*, 2.5-*, 2)
PRICE = {"out_image": 30e-6, "in_image": 8e-6, "in_text": 5e-6, "out_text": 30e-6}
LEDGER = pathlib.Path(os.environ.get("OPENAI_IMAGE_LEDGER", pathlib.Path.home() / ".local/share/openai-image/ledger.jsonl"))


def find_key():
    """The key, or "" when there is none."""
    k = os.environ.get("OPENAI_API_KEY")
    if k:
        return k
    here = pathlib.Path(__file__).resolve().parents[3]   # the repository, unless this is an installed copy
    home = os.environ.get("VIDEO_HOME") or (
        here if (here / ".env").is_file() and (here / "skills").is_dir() else pathlib.Path.home() / "Projects/Generate_Video")
    env = pathlib.Path(os.environ.get("VIDEO_ENV") or pathlib.Path(home) / ".env").expanduser()
    if env.is_file():
        if env.stat().st_mode & 0o077:
            sys.exit(f"{env} must be owner-only (chmod 600)")
        for line in env.read_text().splitlines():
            m = re.match(r"^(?:export\s+)?OPENAI_API_KEY=(.*)$", line.strip())
            if m:
                return m.group(1).strip().strip("'\"")
    r = subprocess.run(["security", "find-generic-password", "-s", "OPENAI_API_KEY", "-w"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    return ""


def key():
    return find_key() or sys.exit("OPENAI_API_KEY not found (environment, .env, Keychain)")


def note_of(out):
    out = pathlib.Path(out)
    return out.with_name(out.name + ".placeholder.txt")


def is_stand_in(p):
    """True while the file is still the stand-in its note describes."""
    p = pathlib.Path(p)
    m = note_of(p).exists() and re.search(r"^sha256: ([0-9a-f]{64})$", note_of(p).read_text(encoding="utf-8"), re.M)
    return bool(m and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == m.group(1))


def targets(a, out):
    out = pathlib.Path(out)
    return [out] if a.n == 1 else [out.with_name(f"{out.stem}-{k + 1}{out.suffix}") for k in range(a.n)]


def placeholder(a, prompt, out):
    """A striped picture of the asked size, with a note: no key, nothing sent, nothing paid."""
    out = pathlib.Path(out)
    size = re.fullmatch(r"(\d+)x(\d+)", a.size)
    w, h = (int(x) for x in size.groups()) if size else (1024, 1024)
    out.parent.mkdir(parents=True, exist_ok=True)
    for p in targets(a, out):
        if p.exists() and not is_stand_in(p):
            print(f"{p}: kept, it is a real picture (no OPENAI_API_KEY; nothing sent)"); continue
        band = [b"".join(b"\x5a\x62\x6e" if ((x + y) // 48) % 2 else b"\x46\x4d\x58" for x in range(w)) for y in range(96)]
        rows = zlib.compress(b"".join(b"\0" + band[y % 96] for y in range(h)), 6)
        chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", rows) + chunk(b"IEND", b""))
        if p.suffix.lower() in (".jpg", ".jpeg", ".webp"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "png_pipe", "-i", "-", str(p)], input=png, check=True)
        else:
            p.write_bytes(png)
        note_of(p).write_text(f"Stand-in picture: there was no OPENAI_API_KEY. The picture asked for:\n\n{prompt}\n\n"
                              f"sha256: {hashlib.sha256(p.read_bytes()).hexdigest()}\n", encoding="utf-8")
        print(f"{p}: STAND-IN picture, not the real one (no OPENAI_API_KEY; nothing sent). Draw it in code or supply a file; "
              "for the paid picture put the key in .env and run this again")


def request(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read()[:1200].decode(errors="replace")
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(20 * (attempt + 1)); continue
            sys.exit(f"HTTP {e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 2:
                time.sleep(10); continue
            sys.exit(f"network: {e}")


def cost(u):
    i, o = u.get("input_tokens_details", {}), u.get("output_tokens_details", {})
    out_img = o.get("image_tokens", u.get("output_tokens", 0) - o.get("text_tokens", 0))
    return round(out_img * PRICE["out_image"] + o.get("text_tokens", 0) * PRICE["out_text"]
                 + i.get("image_tokens", 0) * PRICE["in_image"] + i.get("text_tokens", 0) * PRICE["in_text"], 4)


def data_url(p):
    p = pathlib.Path(p)
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}[p.suffix.lower().lstrip(".")]
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def body_for(a, prompt):
    b = {"model": a.model, "prompt": prompt, "size": a.size, "quality": a.quality, "n": a.n,
         "output_format": a.format}
    if a.complexity:
        b["complexity"] = a.complexity
    if a.background:
        b["background"] = a.background
    return b


def save(res, out, n):
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for k, d in enumerate(res["data"]):
        p = out if n == 1 else out.with_name(f"{out.stem}-{k + 1}{out.suffix}")
        p.write_bytes(base64.b64decode(d["b64_json"]))
        paths.append(str(p))
    return paths


def log(kind, a, prompt, res, paths, seconds, images=()):
    u = res.get("usage", {})
    row = {"time": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "kind": kind,
           "model": res.get("model", a.model), "size": res.get("size", a.size), "quality": res.get("quality", a.quality),
           "complexity": a.complexity, "n": a.n, "inputs": [str(i) for i in images], "outputs": paths,
           "prompt": prompt, "usage": u, "usd_estimate": cost(u), "seconds": seconds, "project": a.project}
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def run(kind, a, prompt, out, images=(), mask=None):
    b = body_for(a, prompt)
    if kind == "edit":
        b["images"] = [{"image_url": data_url(i)} for i in images]
        if mask:
            b["mask"] = {"image_url": data_url(mask)}
    if a.dry_run:
        show = {k: (v if k not in ("images", "mask") else f"<{len(images)} image(s)>") for k, v in b.items()}
        print(json.dumps(show, ensure_ascii=False, indent=1)); return None
    if not find_key():
        return placeholder(a, prompt, out)
    own = [p for p in targets(a, out) if p.exists() and note_of(p).exists() and not is_stand_in(p)]
    if own:   # somebody replaced the stand-in with a picture of their own: do not pay for one over it
        print(f"{own[0]}: kept, it took the place of a stand-in; nothing sent. To have it made here, delete {note_of(own[0])} first")
        return None
    t = time.time()
    res = request("POST", "/images/generations" if kind == "gen" else "/images/edits", b)
    paths = save(res, out, a.n)
    for p in paths:
        note_of(p).unlink(missing_ok=True)
    row = log(kind, a, prompt, res, paths, round(time.time() - t, 1), images)
    print(f"{', '.join(paths)}  {row['seconds']} s  US${row['usd_estimate']}  tokens out {row['usage'].get('output_tokens')}")
    return row


def prompt_of(a):
    if a.prompt_file:
        return pathlib.Path(a.prompt_file).read_text().strip()
    if not a.prompt:
        sys.exit("--prompt or --prompt-file is required")
    return a.prompt


def batch(a):
    spec_p = pathlib.Path(a.spec)
    spec = json.loads(spec_p.read_text())
    folder = spec_p.parent / spec.get("out_dir", "out")
    for k in ("model", "size", "quality", "complexity"):
        if k in spec and getattr(a, k) == PARSER_DEFAULTS[k]:
            setattr(a, k, spec[k])
    base_id = spec["base_id"]
    total = 0.0
    for sid, text in spec["scenes"].items():
        if a.only and sid not in a.only:
            continue
        out = folder / f"{sid}.png"
        if out.exists() and not is_stand_in(out):
            print(f"{sid}: exists, kept"); continue
        if sid == base_id:
            row = run("gen", a, spec["base_prompt"], out)
        else:
            base = folder / f"{base_id}.png"
            if not base.exists() and not a.dry_run:
                sys.exit(f"make the base first: {base}")
            if is_stand_in(base) and find_key():
                sys.exit(f"{base} is a stand-in: run the batch for {base_id} first")
            row = run("edit", a, spec["edit_prefix"] + " " + text, out, images=[base] + [spec_p.parent / r for r in spec.get("extra_refs", [])])
        total += row["usd_estimate"] if row else 0
    print(f"batch US$ {round(total, 3)}")


def models(_a):
    d = request("GET", "/models")
    print("\n".join(sorted(m["id"] for m in d["data"] if "image" in m["id"] or "dall" in m["id"])))


def ledger(a):
    if not LEDGER.exists():
        print("no ledger yet"); return
    rows = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]
    rows = [r for r in rows if r["time"] >= (a.since or "")]
    by = {}
    for r in rows:
        k = r.get("project") or "-"
        by[k] = by.get(k, 0) + r["usd_estimate"]
    for k, v in sorted(by.items()):
        print(f"{k:<30} US$ {v:.3f}")
    print(f"{'total':<30} US$ {sum(by.values()):.3f}  ({len(rows)} calls)")


PARSER_DEFAULTS = {"model": DEFAULT_MODEL, "size": "1536x864", "quality": "high", "complexity": None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--model", default=PARSER_DEFAULTS["model"])
        p.add_argument("--size", default=PARSER_DEFAULTS["size"], help="WxH, edges multiples of 16 (2.5/2.6), or 1024x1024 / 1536x1024 / 1024x1536 / auto")
        p.add_argument("--quality", default=PARSER_DEFAULTS["quality"], choices=["low", "medium", "high", "xhigh", "max", "auto"])
        p.add_argument("--complexity", default=PARSER_DEFAULTS["complexity"], choices=["low", "medium", "high"])
        p.add_argument("--background", choices=["auto", "opaque", "transparent"])
        p.add_argument("--format", default="png", choices=["png", "jpeg", "webp"])
        p.add_argument("-n", type=int, default=1)
        p.add_argument("--project", default=os.path.basename(os.getcwd()), help="label for the ledger")
        p.add_argument("--dry-run", action="store_true")

    g = sub.add_parser("gen"); common(g)
    g.add_argument("--prompt"); g.add_argument("--prompt-file"); g.add_argument("--out", required=True)
    e = sub.add_parser("edit"); common(e)
    e.add_argument("--image", action="append", required=True, help="first = the picture to change; more = references")
    e.add_argument("--mask"); e.add_argument("--prompt"); e.add_argument("--prompt-file"); e.add_argument("--out", required=True)
    b = sub.add_parser("batch"); common(b)
    b.add_argument("spec"); b.add_argument("only", nargs="*")
    sub.add_parser("models")
    l = sub.add_parser("ledger"); l.add_argument("--since")
    a = ap.parse_args()

    if a.cmd == "gen":
        run("gen", a, prompt_of(a), a.out)
    elif a.cmd == "edit":
        run("edit", a, prompt_of(a), a.out, images=a.image, mask=a.mask)
    elif a.cmd == "batch":
        batch(a)
    elif a.cmd == "models":
        models(a)
    else:
        ledger(a)


if __name__ == "__main__":
    main()
