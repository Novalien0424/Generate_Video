#!/usr/bin/env python3
"""deploy.py : put a built course page on the apps host and prove its password gate works.

  deploy.py config                   the settings in use (the password is never shown)
  deploy.py survey                   read-only look at the server (system, proxy, containers, apps folder)
  deploy.py gate SLUG                show the password-gate block for the proxy and whether it is installed
  deploy.py gate SLUG --apply        install or replace it: backup, validate, reload; restores on a failed check
  deploy.py push SLUG DIR            what a release would change (dry run)
  deploy.py push SLUG DIR --yes      copy DIR as a new dated release and switch the site to it
  deploy.py releases SLUG            the releases on the server and which one is live
  deploy.py verify SLUG [--state F]  the public address refuses without the password and serves with it

verify counts the episodes of every track on the page (a course with several tracks, languages or
seasons of one language, also gets the count per track), checks the gate on a poster, a transcript
and a subtitle transcript, and with --state compares the page's ids with all the recorded ones
(leaving out an id recorded for an episode the page lists without a film, "noFilm").

Settings: ~/.config/publish-course/deploy.json, mode 600 (override with $PUBLISH_COURSE_CONFIG).
Every value comes from this file; there are no built-in hosts. Start from
skills/publish-course/assets/deploy.example.json:
  {"host": "my-server", "user": "deploy", "sudo": true,
   "apps_root": "/srv/apps",
   "caddy": {"container": "caddy",
             "file": "/srv/caddy/Caddyfile",
             "file_in_container": "/etc/caddy/Caddyfile",
             "site": "apps.example.com"},
   "sites": {"my-course": {"url": "https://apps.example.com/my-course/",
                           "auth_user": "course", "password": "..."}}}
host: the SSH host (leave it out to run on this machine); user: the SSH login (default root);
sudo: true when that login reaches the apps folder through passwordless sudo.

Layout on the server (the apps folder's own convention): each release is a folder
<apps_root>/.<slug>-releases/<UTC stamp>/ and <apps_root>/<slug> is a symlink to the live one.
The gate covers both /<slug>/ and /.<slug>-releases/, and push refuses to copy before the gate is installed.
Old releases are listed, never deleted, by this tool.
"""
import base64
import json
import os
import re
import shlex
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLE = os.path.join(os.path.dirname(HERE), "assets", "deploy.example.json")
CONFIG = os.environ.get("PUBLISH_COURSE_CONFIG") or os.path.expanduser("~/.config/publish-course/deploy.json")
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
BCRYPT_COST = "10"   # the default (14) costs about a second on every request of a page with 25 pictures

SURVEY = r"""
S=""; [ "$(id -u)" = 0 ] || { sudo -n true 2>/dev/null && S="sudo -n"; }
echo "== login"; id -un; [ -n "$S" ] && echo "sudo: yes, no password" || { [ "$(id -u)" = 0 ] && echo root || echo "sudo: no"; }
echo "== system"; hostname; . /etc/os-release 2>/dev/null; echo "$PRETTY_NAME"; uname -m; nproc; free -m | sed -n 2p; df -h / | tail -1
echo "== services"; for s in caddy nginx apache2 traefik cloudflared docker; do printf '%s: ' $s; systemctl is-active $s 2>/dev/null || true; done
echo "== public web ports (container image ports)"; $S docker ps --format '{{.Names}}  {{.Image}}  {{.Ports}}' 2>/dev/null | grep -E ':(80|443)->'
echo "== containers"; $S docker ps --format '{{.Names}}' 2>/dev/null | sort | tr '\n' ' '; echo
echo "== compose projects"; $S docker compose ls 2>/dev/null | awk 'NR>1{split($3,a,","); print $1, $2, a[1]}'
echo "== proxy mounts"; for c in $($S docker ps --format '{{.Names}} {{.Ports}}' 2>/dev/null | grep -E ':(80|443)->' | cut -d' ' -f1); do $S docker inspect $c --format '{{range .Mounts}}{{.Source}} -> {{.Destination}} rw={{.RW}}{{println}}{{end}}'; done
"""


def die(msg, code=2):
    print("deploy: " + msg, file=sys.stderr)
    sys.exit(code)


def load():
    if not os.path.isfile(CONFIG):
        die(f"no settings file at {CONFIG}; copy {EXAMPLE} there, fill it in and chmod 600 it")
    if os.stat(CONFIG).st_mode & 0o077:
        die(f"{CONFIG} is readable by others; run: chmod 600 {CONFIG}")
    with open(CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)
    root = cfg.get("apps_root", "")
    if not root.startswith("/") or root.rstrip("/") in ("", "/root", "/srv", "/var", "/home", "/opt"):
        die(f"settings: apps_root must be the absolute path of the apps folder on the server (got '{root}')")
    cfg["apps_root"] = root.rstrip("/")
    return cfg


def site(cfg, slug):
    if not SLUG.match(slug):
        die("the slug must be lower-case letters, digits and hyphens")
    s = cfg.get("sites", {}).get(slug)
    if not s:
        die(f"settings: no sites.{slug} in {CONFIG}; add it with url, auth_user and password (see {EXAMPLE})")
    return s


def target(cfg):
    return f"{cfg.get('user') or 'root'}@{cfg['host']}" if cfg.get("host") else ""


def sudo(cfg):
    return "sudo -n " if cfg.get("sudo") and cfg.get("host") else ""


def remote(cfg, script, data=None, capture=True):
    """Run a shell script on the server (or here when no host is set). Returns (code, stdout)."""
    if cfg.get("host"):
        cmd = SSH + [target(cfg), sudo(cfg) + "sh -c " + shlex.quote(script)]
    else:
        cmd = ["sh", "-c", script]
    r = subprocess.run(cmd, input=data, stdout=subprocess.PIPE if capture else None,
                       stderr=subprocess.PIPE if capture else None)
    out = (r.stdout or b"").decode("utf-8", "replace")
    if r.returncode and capture and r.stderr:
        out += r.stderr.decode("utf-8", "replace")
    return r.returncode, out


# ---------------------------------------------------------------- config, survey
def cmd_config(_):
    cfg = load()
    print("host:", cfg.get("host") or "(this machine)", " user:", cfg.get("user") or "root",
          " sudo:", bool(cfg.get("sudo")), " apps_root:", cfg["apps_root"])
    c = cfg.get("caddy") or {}
    print("proxy:", c.get("container"), c.get("file"), "site block:", c.get("site"))
    for slug, s in cfg.get("sites", {}).items():
        print(f"{slug}: url={s.get('url')} auth_user={s.get('auth_user')} "
              f"password={'set' if s.get('password') else 'MISSING'}")
    return 0


def cmd_survey(_):
    cfg = load()
    if not cfg.get("host"):
        die("settings: survey needs host (the server's SSH host name)")
    r = subprocess.run(SSH + [target(cfg), "sh -s"], input=SURVEY, text=True)
    code, out = remote(cfg, f"ls -la {shlex.quote(cfg['apps_root'])}")
    print("== apps folder\n" + out.rstrip())
    return r.returncode or code


# ---------------------------------------------------------------- the password gate
def markers(slug):
    tag = slug.upper()
    return f"# BEGIN {tag} password gate (publish-course)", f"# END {tag} password gate (publish-course)"


def gate_block(slug, user, pw_hash):
    name = "@" + slug.replace("-", "_") + "_gate"
    begin, end = markers(slug)
    return "\n".join([
        "\t" + begin,
        f"\t{name} path /{slug} /{slug}/* /.{slug}-releases /.{slug}-releases/*",
        f"\tbasic_auth {name} {{",
        f"\t\t{user} {pw_hash}",
        "\t}",
        f'\theader {name} Cache-Control "private, no-cache"',
        "\t" + end,
    ]) + "\n"


def caddy(cfg):
    c = cfg.get("caddy") or {}
    for k in ("container", "file", "file_in_container", "site"):
        if not c.get(k):
            die(f"settings: caddy.{k} is missing (see {EXAMPLE})")
    return c


def read_caddyfile(cfg):
    code, text = remote(cfg, "cat " + shlex.quote(caddy(cfg)["file"]))
    if code:
        die("cannot read the proxy configuration", 1)
    return text


def gate_installed(cfg, slug, text=None):
    text = read_caddyfile(cfg) if text is None else text
    begin, end = markers(slug)
    return begin in text and end in text


def cmd_gate(args):
    apply = "--apply" in args
    args = [a for a in args if a != "--apply"]
    if len(args) != 1:
        die("usage: deploy.py gate SLUG [--apply]")
    slug = args[0]
    cfg = load()
    s = site(cfg, slug)
    c = caddy(cfg)
    user, pw = s.get("auth_user"), s.get("password")
    if not user or not pw or not re.match(r"^[A-Za-z0-9._-]+$", user):
        die(f"settings: sites.{slug} needs auth_user (letters, digits, . _ -) and password")
    text = read_caddyfile(cfg)
    begin, end = markers(slug)
    present = gate_installed(cfg, slug, text)
    print(f"gate for /{slug}/: " + ("installed" if present else "NOT installed") + f" in {c['file']}")
    if not apply:
        print("\nThe block (the hash stands in as <hash>), placed first inside the "
              f"`{c['site']} {{` block:\n\n" + gate_block(slug, user, "<hash>"))
        print("Install or replace it with: deploy.py gate " + slug + " --apply")
        return 0
    code, out = remote(cfg, f"docker exec -i {shlex.quote(c['container'])} caddy hash-password "
                            f"--algorithm bcrypt --bcrypt-cost {BCRYPT_COST}", data=(pw + "\n").encode())
    pw_hash = out.strip().splitlines()[-1] if out.strip() else ""
    if code or not pw_hash.startswith("$2"):
        die("the proxy could not hash the password", 1)
    block = gate_block(slug, user, pw_hash)
    if present:
        a = text.index(begin)
        a = text.rfind("\n", 0, a) + 1
        b = text.index(end) + len(end)
        b = text.find("\n", b) + 1 or len(text)
        new = text[:a] + block + text[b:]
    else:
        m = re.search(r"^" + re.escape(c["site"]) + r"[ \t]*\{[ \t]*\n", text, re.M)
        if not m:
            die(f"no `{c['site']} {{` block in the proxy configuration; nothing changed", 1)
        new = text[:m.end()] + block + text[m.end():]
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    f = c["file"]
    fq, newq, bak = shlex.quote(f), shlex.quote(f + ".new"), shlex.quote(f"{f}.bak-{slug}-{stamp}")
    inside_new = shlex.quote(c["file_in_container"] + ".new")
    inside = shlex.quote(c["file_in_container"])
    cq = shlex.quote(c["container"])
    code, out = remote(cfg, f"umask 022; cat > {newq}", data=new.encode())
    if code:
        die("cannot write beside the proxy configuration; nothing changed", 1)
    code, out = remote(cfg, f"docker exec {cq} caddy validate --adapter caddyfile --config {inside_new} 2>&1")
    out = "\n".join(out.strip().splitlines()[-3:])
    if code or "Valid configuration" not in out:
        remote(cfg, f"rm -f {newq}")
        print(re.sub(r"\$2[aby]\$\S+", "<hash>", out).rstrip())
        die("the new configuration did not pass `caddy validate`; nothing changed", 1)
    code, out = remote(cfg, f"cp -p {fq} {bak} && chmod 600 {bak} && mv {newq} {fq}")
    if code:
        remote(cfg, f"rm -f {newq}")
        die("could not put the new configuration in place; the proxy still runs the previous one", 1)
    code, out = remote(cfg, f"docker exec {cq} caddy reload --adapter caddyfile --config {inside} 2>&1")
    out = "\n".join(out.strip().splitlines()[-2:])
    if code:
        remote(cfg, f"cp -p {bak} {fq} && docker exec {cq} caddy reload --adapter caddyfile --config {inside}")
        print(re.sub(r"\$2[aby]\$\S+", "<hash>", out).rstrip())
        die("the reload failed; the previous configuration was put back and reloaded", 1)
    print(("replaced" if present else "installed") + f" the gate; previous file kept as {f}.bak-{slug}-{stamp}")
    return 0


# ---------------------------------------------------------------- push, releases
def live_release(cfg, slug):
    code, out = remote(cfg, f"readlink {shlex.quote(cfg['apps_root'] + '/' + slug)} 2>/dev/null")
    return out.strip() if not code else ""


def cmd_releases(args):
    if len(args) != 1:
        die("usage: deploy.py releases SLUG")
    cfg = load()
    slug = args[0]
    site(cfg, slug)
    live = os.path.basename(live_release(cfg, slug))
    d = shlex.quote(f"{cfg['apps_root']}/.{slug}-releases")
    code, out = remote(cfg, f"cd {d} 2>/dev/null && for r in *; do [ -d \"$r\" ] && echo \"$r $(du -sk \"$r\" | cut -f1)\"; done")
    if code or not out.strip():
        print("no releases yet")
        return 0
    for line in out.strip().splitlines():
        name, kb = line.rsplit(" ", 1)
        print(f"{'LIVE ' if name == live else '     '}{name}  {int(kb) / 1024:.1f} MB")
    return 0


def cmd_push(args):
    yes = "--yes" in args
    args = [a for a in args if a != "--yes"]
    if len(args) != 2:
        die("usage: deploy.py push SLUG DIR [--yes]")
    slug, src = args[0], os.path.abspath(args[1])
    cfg = load()
    s = site(cfg, slug)
    if not os.path.isfile(os.path.join(src, "index.html")):
        die(f"{src} has no index.html")
    if subprocess.run([sys.executable, os.path.join(HERE, "site.py"), "check", src]).returncode:
        die("the page failed site.py check; nothing was copied", 1)
    if cfg.get("host") and s.get("password") and not gate_installed(cfg, slug):
        die(f"the password gate for /{slug}/ is not in the proxy configuration; "
            f"run `deploy.py gate {slug} --apply` first. Nothing was copied.", 1)
    root = cfg["apps_root"]
    t = target(cfg)
    live = live_release(cfg, slug)
    # no --chmod here: macOS ships openrsync, which rejects the D/F form; modes are set on the server after the copy
    rs = ["rsync", "-rlt", "--exclude", ".DS_Store", "--itemize-changes"]
    if t:
        rs += ["-e", " ".join(SSH)] + (["--rsync-path", "sudo -n rsync"] if cfg.get("sudo") else [])
    pre = f"{t}:" if t else ""
    if not yes:
        if not live:
            n = sum(len(fs) for _, _, fs in os.walk(src))
            print(f"DRY RUN: first release of {slug}: {n} files. Add --yes to copy.")
            return 0
        r = subprocess.run(rs + ["--dry-run", "--delete", src + "/", f"{pre}{root}/{slug}/"])
        print(f"DRY RUN against the live release {os.path.basename(live)}. Add --yes to make a new release.")
        return 1 if r.returncode else 0
    stamp = time.strftime("%Y-%m-%d-%H%M%S", time.gmtime())
    rel_dir = f"{root}/.{slug}-releases/{stamp}"
    code, out = remote(cfg, f"command -v rsync >/dev/null && mkdir -p {shlex.quote(rel_dir)}")
    if code:
        die("cannot make the release folder on the server (or rsync is missing there)", 1)
    link = ["--link-dest", f"{root}/{live}/"] if live else []
    rq = shlex.quote(rel_dir)
    if subprocess.run(rs + link + [src + "/", f"{pre}{rel_dir}/"]).returncode:
        remote(cfg, f"rmdir {rq} 2>/dev/null")   # only goes when nothing was copied
        die(f"rsync failed; the site still points at {live or 'nothing'}", 1)
    code, out = remote(cfg, f"find {rq} -type d -exec chmod 755 {{}} + && find {rq} -type f -exec chmod 644 {{}} + && "
                            f"test -f {rq}/index.html")
    if code:
        die(f"could not set file modes in {rel_dir}; the site still points at {live or 'nothing'}", 1)
    lq, tq = shlex.quote(f"{root}/{slug}"), shlex.quote(f"{root}/{slug}.new")
    code, out = remote(cfg, f"if [ -e {lq} ] && [ ! -L {lq} ]; then echo not-a-link; exit 9; fi; "
                            f"ln -sfn {shlex.quote(f'.{slug}-releases/{stamp}')} {tq} && "
                            f"{{ mv -T {tq} {lq} 2>/dev/null || mv -h {tq} {lq}; }}")   # GNU, then BSD
    if code:
        die(f"could not switch the site to the new release ({out.strip()}); the release is at {rel_dir}", 1)
    print(f"released {stamp}; /{slug} now points at it" + (f" (was {os.path.basename(live)})" if live else ""))
    return 0


# ---------------------------------------------------------------- verify
def fetch(url, auth=None, redirect=True):
    req = urllib.request.Request(url, headers={"User-Agent": "publish-course-verify"})
    if auth:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode())

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    handlers = [urllib.request.HTTPSHandler(context=ssl.create_default_context())]
    if not redirect:
        handlers.append(NoRedirect())
    try:
        with urllib.request.build_opener(*handlers).open(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def header(hdr, name):
    return next((v for k, v in hdr.items() if k.lower() == name), "")


def cmd_verify(args):
    if len(args) < 1:
        die("usage: deploy.py verify SLUG [--state FILE]")
    slug = args[0]
    cfg = load()
    s = site(cfg, slug)
    url = s.get("url", "")
    local = bool(re.match(r"http://(127\.0\.0\.1|localhost)[:/]", url))
    if not url.endswith("/") or not (url.startswith("https://") or local):
        die(f"settings: sites.{slug}.url must be https and end with /")
    user, pw = s.get("auth_user") or "course", s.get("password")
    if not pw:
        die(f"settings: sites.{slug}.password is missing")
    bad = []

    def want(label, ok, detail=""):
        print(("ok    " if ok else "FAIL  ") + label + (f"  ({detail})" if detail else ""))
        if not ok:
            bad.append(label)

    code, hdr, _ = fetch(url)
    want("no password: refused with 401", code == 401, f"got {code}")
    www = header(hdr, "www-authenticate")
    want("no password: asks for Basic sign-in", www.lower().startswith("basic"), www[:40])
    code, _, _ = fetch(url, (user, "wrong-" + pw[::-1]))
    want("wrong password: refused with 401", code == 401, f"got {code}")
    t0 = time.time()
    code, hdr, body = fetch(url, (user, pw))
    dt = time.time() - t0
    want("right password: page served", code == 200, f"got {code}, {dt:.2f} s")
    html = body.decode("utf-8", "replace")
    m = re.search(r'<script[^>]*id="course-data"[^>]*>(.*?)</script>', html, re.S)
    data = None
    if m:
        try:
            data = json.loads(m.group(1))
        except ValueError:
            pass
    want("page carries its episode data", data is not None)
    if data:
        tracks = data.get("tracks", [])
        eps = [e for t in tracks for e in t.get("episodes", [])]
        ids = [e.get("videoId") for e in eps if e.get("videoId")]
        # several tracks (languages or seasons, which may share a language): the count per track
        per = "; ".join(f"{t.get('key')} {sum(1 for e in t.get('episodes', []) if e.get('videoId'))} of "
                        f"{len(t.get('episodes', []))}" for t in tracks) if len(tracks) > 1 else ""
        bare = sum(1 for e in eps if e.get("noFilm"))
        if bare:
            per += ("; " if per else "") + f"{bare} listed without a film"
        want(f"every episode has a video id ({len(ids)} of {len(eps)})", bool(eps) and len(ids) == len(eps), per)
        # a subtitle language's transcript (text/<key>.<lang>.txt), when the page has one
        sub = next((s.get("transcript") for e in eps for s in (e.get("subtitles") or {}).values()
                    if isinstance(s, dict) and s.get("transcript")), None)
        for kind in ("poster", "transcript") + (("subtitle transcript",) if sub else ()):
            rel = sub if kind == "subtitle transcript" else next((e.get(kind) for e in eps if e.get(kind)), None)
            if rel:
                c1, _, _ = fetch(url + rel)
                c2, _, _ = fetch(url + rel, (user, pw))
                want(f"{kind} file: 401 without, 200 with the password", c1 == 401 and c2 == 200, f"{c1}/{c2}")
        if "--state" in args:
            with open(args[args.index("--state") + 1], encoding="utf-8") as f:
                st = json.load(f)
            # an episode listed without a film keeps an older film's id in the state, never on the page
            no_film = {e.get("key") for e in eps if e.get("noFilm")}
            rec = {k: v["videoId"] for k, v in st.get("episodes", {}).items() if v.get("videoId")}
            exp = sorted(v for k, v in rec.items() if k not in no_film)
            old = len(rec) - len(exp)
            want("page ids equal the upload record", sorted(ids) == exp, f"{len(ids)} on page, {len(exp)} recorded"
                 + (f"; {old} more recorded for episodes listed without a film" if old else ""))
    if not local:
        base = url[:-len(slug) - 1] if url.endswith(f"/{slug}/") else None
        live = os.path.basename(live_release(cfg, slug)) if cfg.get("host") else ""
        if base and live:
            c1, _, _ = fetch(f"{base}.{slug}-releases/{live}/index.html")
            c2, _, _ = fetch(f"{base}.{slug}-releases/{live}/index.html", (user, pw))
            want("the release folder's own address is gated too", c1 == 401 and c2 == 200, f"{c1}/{c2}")
        else:
            want("the release folder's own address could be checked", False, "url does not end with /<slug>/ or no live release")
        code, hdr, _ = fetch("http://" + url[len("https://"):], redirect=False)
        loc = header(hdr, "location")
        want("plain http is sent to https or refused",
             (code in (301, 302, 307, 308) and loc.startswith("https://")) or code in (401, 403, 404), f"got {code}")
        want("a signed-in page loads in under 1.5 s", dt < 1.5, f"{dt:.2f} s")
    print("verify: " + ("all passed" if not bad else f"{len(bad)} failed"))
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    cmds = {"config": cmd_config, "survey": cmd_survey, "gate": cmd_gate, "push": cmd_push,
            "releases": cmd_releases, "verify": cmd_verify}
    if not a or a[0] not in cmds:
        print(__doc__)
        return 2
    return cmds[a[0]](a[1:])


if __name__ == "__main__":
    sys.exit(main())
