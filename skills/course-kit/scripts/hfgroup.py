"""Create, build, check, review and render one HyperFrames group project of a course film.

Run with a Python that has fontTools, Pillow and numpy (the course's "python" in course.json, or the one you use):
    python hfgroup.py [--course PATH] new    u01 B   # scaffold u01/hf/B (pinned init, local GSAP, build.py)
    python hfgroup.py [--course PATH] build  u01 B   # run u01/hf/B/build.py, then sync
    python hfgroup.py [--course PATH] sync   u01 B   # the kit's lib → assets/desk, narration slice, fonts + metrics
    python hfgroup.py [--course PATH] check  u01 B   # pinned check --strict --at-transitions --frame-check --caption-zone,
                                                     # and the scan for code behind a mid-line `//` (swallowed_code)
    python hfgroup.py [--course PATH] review u01 B   # snapshot --review + every cue frame → u01/hf/B/review/
    python hfgroup.py [--course PATH] stills u01 B 0,120,300   # group frames → u01/hf/B/stills/ (1280 w, no render needed)
    python hfgroup.py [--course PATH] stills u01 B 0,120 --render   # the same frames from the draft render
    python hfgroup.py [--course PATH] render u01 B   # draft render → u01/renders/B-draft.mp4 (+ frame count)
    python hfgroup.py [--course PATH] plate  u01 T1  # film frames around an insert group → u01/hf/T1/assets/plates/
    python hfgroup.py [--course PATH] kit [DIR]      # the kit sheet (default DIR: <course>/work/kit): build + sync +
                                                     # check + review + stills; without a course, give DIR

The caption zone (soft subtitles) is the bottom of the frame from y = 900 (0.833): check reports text there as a
warning. A group may be split in the film (timeline.json `segments`): its project still plays all its scenes back to
back and its narration (sync) is its own takes placed as its render plays them; for a contiguous group that equals
its slice of <unit>/work/narration.wav, which sync verifies.

Every engine call uses the pinned CLI (course.json "engine", default hyperframes@0.10.21) with
HYPERFRAMES_SKIP_SKILLS=1. Nothing here signs in, updates skills, renders in the cloud or calls a paid provider.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

KIT = coursekit.KIT
COURSE = None     # the course folder (main() sets it; None only for `kit DIR` outside a course)
CFG = coursekit.DEFAULTS
KIT_DIR = None    # where the kit sheet project lives (`kit [DIR]`)
PIN = CFG["engine"]
FPS = 30
SR = 48000
ENV = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1")
# soft subtitles sit in the bottom 180 px (TREATMENT.md: nothing a viewer must read below y = 900)
BAND = "x0=0;y0=.833;x1=1;y1=1;severity=warning"
# fonts (course.json "fonts"): Noto Sans CJK TC Bold, Black and Medium, JetBrains Mono Bold. Medium (class dk-medium /
# face "medium", opt-in for builders) is always subset, because the engine fetches every declared @font-face (a
# missing one is a 404 error in check); about 190 KB a project, unused faces draw nothing
LIBDIR = "assets/desk"
LIB_SRC = KIT / "lib"


def font(face):
    return coursekit.font_path(CFG, face)


def rel(p):
    """A path for messages: relative to the course when it is inside it."""
    try:
        return Path(p).relative_to(COURSE) if COURSE else p
    except ValueError:
        return p


def scratch(proj):
    """A fresh folder for snapshot frames inside the project (.hyperframes/), emptied and removed by name after use."""
    d = proj / ".hyperframes"
    d.mkdir(exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="hfgroup-", dir=d))


def engine_slot():
    """Hold one of HFGROUP_SLOTS (default 4) engine slots for as long as the returned file stays open.

    Every engine call starts a headless browser. Many builders working at once on one Mac push it into swap, and
    then a check dies with `check_runtime_failure` / "Browser process did not exit" although the build is fine.
    The slots are advisory locks shared by every course on the Mac (HFGROUP_SLOT_DIR); 0 turns the limit off.
    """
    n = int(os.environ.get("HFGROUP_SLOTS", "4") or 0)
    if n <= 0:
        return None
    import fcntl
    d = Path(os.environ.get("HFGROUP_SLOT_DIR", Path.home() / ".cache" / "course-kit" / "hf-slots"))
    d.mkdir(parents=True, exist_ok=True)
    waited = 0
    while True:
        for i in range(n):
            fh = open(d / f"slot{i}.lock", "w")
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except OSError:
                fh.close()
        if waited % 60 == 0:
            print(f"hfgroup: all {n} engine slots are busy, waiting (HFGROUP_SLOTS)", file=sys.stderr, flush=True)
        time.sleep(2)
        waited += 2


def hf(args, cwd, capture=False):
    cmd = ["npx", "-y", PIN] + args
    slot = engine_slot()
    try:
        print("$", " ".join(cmd), f"(in {cwd})", flush=True)
        return subprocess.run(cmd, cwd=cwd, env=ENV, text=True, capture_output=capture)
    finally:
        if slot:
            slot.close()


def proj_of(unit, gid):
    return KIT_DIR if unit == "kit" else COURSE / unit / "hf" / gid


AGENT_NOTE = """# Group project of a course film

Generated by the course kit's `scripts/hfgroup.py` (skill `course-kit`): edit `build.py`, never the generated HTML.
Conventions, components and commands: the kit's `references/library.md`; standing rules for builders:
`references/builder-brief.md`. Look: the course's `TREATMENT.md` (linked here as BRIEF.md's neighbour).
Use `hfgroup.py build|check|review|stills|render`; do not run `npm run` scripts, `skills update` or `upgrade` here.
"""


# ---------------------------------------------------------------- new
def cmd_new(unit, gid):
    proj = proj_of(unit, gid)
    keep = {"build.py", "stills.json"}  # a folder holding only its build script may be scaffolded around it
    if proj.exists() and any(p.name not in keep for p in proj.iterdir()):
        sys.exit(f"{proj} exists and holds more than {sorted(keep)}")
    proj.parent.mkdir(parents=True, exist_ok=True)
    tmpname = f".init-{proj.name}"
    if (proj.parent / tmpname).exists():
        sys.exit(f"{proj.parent / tmpname} is left from an earlier init: look at it and remove it by name")
    r = hf(["init", tmpname, "--non-interactive", "--example=blank", "--skip-skills"], cwd=proj.parent)
    if r.returncode:
        sys.exit("init failed")
    proj.mkdir(exist_ok=True)
    for p in (proj.parent / tmpname).iterdir():  # move the scaffold in; files already there win
        if not (proj / p.name).exists():
            p.rename(proj / p.name)
    for p in (proj.parent / tmpname).iterdir():
        p.unlink()
    (proj.parent / tmpname).rmdir()
    for f in (proj / "compositions").glob("*.html") if (proj / "compositions").exists() else []:
        f.unlink()  # the blank example's files; build.py writes ours
    idx = proj / "index.html"
    if idx.exists():  # the scaffold loads GSAP from a CDN: point it at the local copy until build.py writes its own
        idx.write_text(re.sub(r'<script src="https://[^"]*gsap[^"]*"></script>', f'<script src="{LIBDIR}/gsap.min.js"></script>',
                              idx.read_text(encoding="utf-8")), encoding="utf-8")
    copy_lib(proj)
    link = proj / "BRIEF.md"
    if COURSE and not link.exists() and not link.is_symlink() and (COURSE / "BRIEF.md").exists():
        link.symlink_to(os.path.relpath(COURSE / "BRIEF.md", proj))
    for name in ("CLAUDE.md", "AGENTS.md"):
        (proj / name).write_text(AGENT_NOTE, encoding="utf-8")  # replaces the scaffold's generic notes
    tpl = KIT / "py/build_template.py"
    if unit != "kit" and not (proj / "build.py").exists() and tpl.exists():
        (proj / "build.py").write_text(tpl.read_text(encoding="utf-8").replace("__UNIT__", unit).replace("__GROUP__", gid)
                                       .replace("__KIT_PY__", str(KIT / "py")), encoding="utf-8")
    print("created", proj)


# ---------------------------------------------------------------- sync
def copy_lib(proj):
    dst = proj / LIBDIR
    dst.mkdir(parents=True, exist_ok=True)
    for f in LIB_SRC.iterdir():
        if f.is_file() and f.suffix in (".js", ".css"):
            shutil.copy2(f, dst / f.name)


def group_of(unit, gid):
    tl = json.loads((COURSE / unit / "work/timeline.json").read_text(encoding="utf-8"))
    g = next((x for x in tl["groups"] if x["id"] == gid), None)
    if g is None:
        sys.exit(f"{unit}: no group {gid} in work/timeline.json (groups {[x['id'] for x in tl['groups']]})")
    return tl, g


def segments_of(g):
    return g.get("segments") or [{"film_start_f": g["start_f"], "src_start_f": 0, "dur_f": g["dur_f"], "scenes": g["scenes"]}]


def group_narration(unit, gid, out):
    """The group's own narration as its render plays it: each of its scenes' takes at the scene's place in the render
    plus its take offset (take_at_local), unstretched and untrimmed, quantized as timeline.py writes narration.wav."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import numpy as np
    import timeline
    tl, g = group_of(unit, gid)
    n = g["dur_f"] * SR // FPS
    mix = np.zeros(n)
    scenes = {s["id"]: s for s in tl["scenes"]}
    for sid in g["scenes"]:
        s = scenes[sid]
        pcm = timeline.decode(COURSE / s["take"])  # take paths are relative to the course folder
        i0 = timeline.take_in_render(s, FPS)
        mix[i0:i0 + len(pcm)] += pcm[:max(0, n - i0)]
    out.parent.mkdir(parents=True, exist_ok=True)
    timeline.write_wav(out, mix)
    return g, n


def cut_audio(proj, unit, gid):
    out = proj / "assets/narration.wav"
    g, n = group_narration(unit, gid, out)
    with wave.open(str(out)) as w:
        got = w.getnframes()
    span = " + ".join(f"{s['film_start_f']}..{s['film_start_f'] + s['dur_f']}" for s in segments_of(g))
    msg = ""
    film = COURSE / unit / "work/narration.wav"
    if len(segments_of(g)) == 1 and film.exists():  # compare with the film's own narration slice
        import numpy as np
        with wave.open(str(film)) as fw, wave.open(str(out)) as gw:
            sw, ch = fw.getsampwidth(), fw.getnchannels()
            same = (sw, ch, fw.getframerate()) == (gw.getsampwidth(), gw.getnchannels(), gw.getframerate())
            fw.setpos(g["start_f"] * fw.getframerate() // FPS)
            a = np.frombuffer(fw.readframes(n), dtype="<i2").astype(np.int32)
            b = np.frombuffer(gw.readframes(n), dtype="<i2").astype(np.int32)
        if sw == 2 and same and len(a) == len(b):
            d = int(np.abs(a - b).max()) if len(a) else 0
            msg = f"; equals work/narration.wav film frames {span}" if d <= 1 else f"; WARNING: differs from work/narration.wav slice by up to {d}"
    print(f"audio: {rel(out)} = {gid}'s takes as its render plays them (film frames {span}, "
          f"{n / SR:.3f} s)" + ("" if got == n else f"  WARNING: {got} samples, expected {n}") + msg)


def screen_chars(proj):
    """Every character the project can draw: index, compositions, the library and group scripts."""
    chars = set(chr(c) for c in range(32, 127))
    files = [proj / "index.html"] + sorted((proj / "compositions").glob("*.html")) + sorted((proj / "assets").rglob("*.js"))
    for f in files:
        if f.exists() and f.name not in ("gsap.min.js", "metrics.js"):
            chars |= {ch for ch in f.read_text(encoding="utf-8") if ord(ch) > 127 and ch.isprintable()}
    return "".join(sorted(chars))


def subset_fonts(proj):
    """Noto Sans CJK TC Bold + Black + Medium and JetBrains Mono Bold, cut to the characters on screen, and metrics.js (the advance width of each of those characters per face, in em) so the
    library lays text out exactly."""
    from fontTools.ttLib import TTFont
    text = screen_chars(proj)
    fdir = proj / "assets/fonts"
    fdir.mkdir(parents=True, exist_ok=True)
    cf = fdir / "chars.txt"
    mfile = fdir / "NotoTC-Medium.otf"
    outs = [fdir / "NotoTC-Bold.otf", fdir / "NotoTC-Black.otf"] + [mfile, fdir / "JBMono-Bold.ttf", fdir / "metrics.js"]
    met_med = (fdir / "metrics.js").exists() and '"medium":' in (fdir / "metrics.js").read_text(encoding="utf-8")
    if cf.exists() and cf.read_text(encoding="utf-8") == text and all(p.exists() for p in outs) and met_med:
        print(f"fonts: unchanged ({len(text)} glyphs)")
        return
    cf.write_text(text, encoding="utf-8")
    py = Path(CFG["python"]).expanduser() if CFG["python"] else Path(sys.executable)
    pyft = py.parent / "pyftsubset"
    if not pyft.exists():
        pyft = Path(sys.executable).parent / "pyftsubset"
    if not pyft.exists():
        sys.exit("pyftsubset not found beside the course's python (course.json \"python\") or this one: "
                 "install fonttools in that environment")
    srcs = {face: font(face) for face in ("bold", "black", "mono", "medium")}
    missing = [str(p) for p in srcs.values() if not p.exists()]
    if missing:
        sys.exit(f"fonts missing: {missing} (course.json \"fonts\": dirs and file names)")
    faces = [("bold", fdir / "NotoTC-Bold.otf"), ("black", fdir / "NotoTC-Black.otf"), ("mono", fdir / "JBMono-Bold.ttf"), ("medium", mfile)]
    for face, dst in faces:
        subprocess.run([str(pyft), str(srcs[face]), f"--text-file={cf}", f"--output-file={dst}",
                        "--layout-features=*", "--no-hinting", "--name-IDs=*"], check=True)
    metrics = {}
    for face, src in srcs.items():
        f = TTFont(str(src), lazy=True)
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        metrics[face] = {ch: round(hmtx[cmap[ord(ch)]][0] / upm, 4) for ch in text if ord(ch) in cmap}
        f.close()
    (fdir / "metrics.js").write_text("window.DeskMetrics = " + json.dumps(metrics, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"fonts: subset to {len(text)} glyphs + metrics.js → {rel(fdir)}")


def cmd_sync(unit, gid):
    proj = proj_of(unit, gid)
    copy_lib(proj)
    if unit != "kit":
        cut_audio(proj, unit, gid)
    subset_fonts(proj)


def build_env():
    """The environment a build.py runs in: the course and the kit's Python side, found without path guessing."""
    env = dict(os.environ, COURSE_KIT_PY=str(KIT / "py"))
    if COURSE:
        env["COURSE_ROOT"] = str(COURSE)
    return env


def cmd_build(unit, gid):
    proj = proj_of(unit, gid)
    copy_lib(proj)
    script = (KIT / "kit/build.py") if unit == "kit" else (proj / "build.py")
    subprocess.run([sys.executable, str(script)], cwd=proj, check=True, env=dict(build_env(), COURSE_KIT_PROJECT=str(proj)))
    cmd_sync(unit, gid)


# ---------------------------------------------------------------- check / review / stills / render
# a `//` with something before it on the line; not the `//` of a URL, of a quoted '//', of an escape or of `///`
MID_LINE_COMMENT = re.compile(r"\S.*?(?<![:\"'\\/])//(?!/)(.*)$")
CALL = re.compile(r"[A-Za-z_$][\w$.]*\([^()]*(\([^()]*\)[^()]*)*\)\s*;")


def swallows(line):
    """True when a `//` comment in the middle of the line has a call ending in `;` behind it: that call never runs."""
    m = MID_LINE_COMMENT.search(line)
    return bool(m and CALL.search(m.group(1)))


def swallowed_code(folder):
    """[(file, line number, line)] in a group's hand-written sources: every *.py of the folder (build.py and the scene
    files a builder splits off, such as s07.py), the *.js beside them and src/*.js (not the generated compositions,
    not the copies in assets/)."""
    folder = Path(folder)
    files = [*sorted(folder.glob("*.py")), *sorted(folder.glob("*.js")), *sorted((folder / "src").glob("*.js"))]
    return [(f, n, line.strip()) for f in files if f.is_file()
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if swallows(line)]


def cmd_check(unit, gid, extra=()):
    """The engine's check plus the swallowed-code scan, which the engine cannot do: the code is valid without the call.
    Returns the engine's status, or 1 when only the scan found something."""
    proj = proj_of(unit, gid)
    hits = swallowed_code(KIT / "kit" if unit == "kit" else proj)
    for f, n, line in hits:   # before the engine runs, so that they show also when its report cannot be read
        print(f"{rel(f)}:{n}: {line[:200]}", flush=True)
    (proj / "review").mkdir(exist_ok=True)
    r = hf(["check", ".", "--strict", "--at-transitions", "--frame-check", "--caption-zone", BAND, "--json"] + list(extra), cwd=proj, capture=True)
    out = proj / "review/check.json"
    out.write_text(r.stdout, encoding="utf-8")
    try:
        j = json.loads(r.stdout)
    except json.JSONDecodeError:
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit(r.returncode or 1)
    summarize(j)
    print(f"exit {r.returncode}; report {rel(out)}")
    if hits:   # finish.sh looks for this line
        print(f"[error] swallowed code: {len(hits)} line(s) listed above the report; put the comment on its own line")
    return r.returncode or (1 if hits else 0)


def findings(o):
    """Every {severity, code, message} object anywhere in the check report."""
    if isinstance(o, dict):
        if "code" in o and "severity" in o:
            yield o
        for v in o.values():
            yield from findings(v)
    elif isinstance(o, list):
        for v in o:
            yield from findings(v)


def summarize(j):
    print("ok:", j.get("ok"))
    seen = set()
    for it in findings(j):
        key = (it.get("severity"), it.get("code"), str(it.get("message"))[:160], str(it.get("selector") or ""))
        if key in seen:
            continue
        seen.add(key)
        t = it.get("time", it.get("sampleTime", it.get("at", "")))
        print(f"  [{it.get('severity')}] {it.get('code')}: {str(it.get('message', ''))[:260]} {it.get('selector') or ''} {'t=' + str(t) if t != '' else ''}")


def at_arg(t):
    """A frame time for --at with 4 decimals, rounded UP: index.html gives each scene part's start with 10 decimals
    (s05h at 75.9333333333 = frame 2278), and a time rounded to nearest (75.9333) fell before it, so the first frame
    of a part showed the part before (found 2026-12-10). Rounding up stays within 0.0001 s of the frame (0.003 frame;
    every S.set lands 0.02 frame before its frame), so no other frame changes."""
    return f"{math.ceil(round(t * 10000, 6)) / 10000:.4f}"


def snapshot_at(proj, times, out_dir):
    """PNG frames at the given root-timeline seconds → list of paths (in order)."""
    r = hf(["snapshot", ".", "--at", ",".join(at_arg(t) for t in times), "--no-end", "--json", "-o", str(out_dir)], cwd=proj, capture=True)
    try:
        j = json.loads(r.stdout)
    except json.JSONDecodeError:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
    # the engine returns the frames by time; hand them back in the order they were asked for, or a caller that
    # names them by position gives an out-of-order request the wrong pictures (found 2026-12-08)
    by_time = [Path(fr["path"]) for fr in sorted(j["frames"], key=lambda x: x["time"])]
    rank = sorted(range(len(times)), key=lambda i: times[i])
    if len(by_time) != len(times):
        return by_time
    out = [None] * len(times)
    for pos, i in enumerate(rank):
        out[i] = by_time[pos]
    return out


def sheet(paths, labels, out, tile_w, cols):
    """A contact sheet of frames with a label under each (JetBrains Mono)."""
    from PIL import Image, ImageDraw, ImageFont
    th = round(tile_w * 9 / 16)
    lab_h = 34 if tile_w >= 400 else 28
    rows = (len(paths) + cols - 1) // cols
    img = Image.new("RGB", (cols * (tile_w + 8) + 8, rows * (th + lab_h + 8) + 8), (16, 16, 16))
    font = ImageFont.truetype(str(font_path_mono()), 22 if tile_w >= 400 else 18)
    d = ImageDraw.Draw(img)
    for k, (p, lab) in enumerate(zip(paths, labels)):
        x, y = 8 + (k % cols) * (tile_w + 8), 8 + (k // cols) * (th + lab_h + 8)
        img.paste(Image.open(p).convert("RGB").resize((tile_w, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), lab, fill=(255, 246, 224), font=font)
    img.save(out, quality=88)
    return out


def font_path_mono():
    return font("mono")


def review_moments(unit, gid):
    """(label, group frame) for every moment the cue sheet shows: every cue of the group, or the kit's list."""
    if unit == "kit":
        j = json.loads((proj_of("kit", "") / "stills.json").read_text(encoding="utf-8"))
        return [(k, v) for k, v in j["review"].items()]
    tl, g = group_of(unit, gid)
    cues = json.loads((COURSE / unit / "work/cues.json").read_text(encoding="utf-8"))
    return [(c["id"], c["frame_group"]) for c in cues if c["group"] == gid]


def cmd_review(unit, gid):
    """snapshot --review (scene starts and middles, seams, phone sheet) + review-cues.jpg (every cue frame, 480 px
    tiles) and review-cues-420.jpg (the same at 420 px wide: the treatment's legibility test)."""
    proj = proj_of(unit, gid)
    out = proj / "review"
    out.mkdir(exist_ok=True)
    r = hf(["snapshot", ".", "--review", "--json"], cwd=proj, capture=True)
    try:
        j = json.loads(r.stdout)
        src = Path(j["outputDir"])
        for f in src.glob("review-*.jpg"):
            shutil.copy2(f, out / f.name)
        (out / "review-plan.json").write_text(json.dumps(j.get("review", {}), ensure_ascii=False, indent=1), encoding="utf-8")
    except (json.JSONDecodeError, KeyError):
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
    moments = review_moments(unit, gid)
    tmp = scratch(proj)
    try:
        paths = snapshot_at(proj, [f / FPS for _, f in moments], tmp)
        labels = [f"{lab} f{f}" for lab, f in moments]
        for k in range(0, len(paths), 24):  # one sheet per 24 moments
            sfx = "" if len(paths) <= 24 else f"-{k // 24 + 1}"
            sheet(paths[k:k + 24], labels[k:k + 24], out / f"review-cues{sfx}.jpg", 480, 4)
            sheet(paths[k:k + 24], labels[k:k + 24], out / f"review-cues{sfx}-420.jpg", 420, 4)
    finally:
        for p in tmp.glob("*"):
            p.unlink()
        tmp.rmdir()
    print("review sheets:", sorted(p.name for p in out.glob("review-*.jpg")))
    try:  # advice only: which stretches leave the lower frame bare (frame_use.py)
        import frame_use
        frame_use.report(unit, gid, hf=sys.modules[__name__])
    except (Exception, SystemExit) as e:
        print(f"frame use: not measured, {type(e).__name__}: {e}")


def frames_of(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames,width,height,r_frame_rate,color_space,color_transfer,color_primaries,color_range",
                        "-of", "json", str(mp4)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"][0]


def cmd_render(unit, gid, quality="draft"):
    proj = proj_of(unit, gid)
    rd = (KIT_DIR / "renders") if unit == "kit" else (COURSE / unit / "renders")
    rd.mkdir(parents=True, exist_ok=True)
    out = rd / f"{gid or 'kit'}-{quality}.mp4"
    t0 = time.time()
    r = hf(["render", ".", "--quality", quality, "--fps", str(FPS), "-o", os.path.relpath(out, proj)], cwd=proj)
    dt = time.time() - t0
    if r.returncode:
        sys.exit("render failed")
    st = frames_of(out)
    print(f"render: {rel(out)} {st['nb_read_frames']} frames in {dt:.0f} s; {st}")
    if unit == "kit":
        return True
    want = group_of(unit, gid)[1]["dur_f"]
    print(f"want {want} frames")
    return int(st["nb_read_frames"]) == want


def cmd_stills(unit, gid, frames, names=None, from_render=False, quality="draft"):
    """Group frames → stills/<G>-fNNNN.png (or <name>.png) at 1280 px wide. By default straight from the composition
    (snapshot, no render needed); --render takes them from the draft render, decoded BT.709 like the delivery."""
    from PIL import Image
    proj = proj_of(unit, gid)
    out = proj / "stills"
    out.mkdir(exist_ok=True)
    names = names or [f"{gid or 'kit'}-f{n:04d}" for n in frames]
    if from_render:
        mp4 = COURSE / unit / "renders" / f"{gid}-{quality}.mp4"
        st = frames_of(mp4)
        matrix = "bt709" if st.get("color_space") in (None, "bt709", "unknown") else st["color_space"]
        rng = "pc" if st.get("color_range") == "pc" else "tv"
        for n, name in zip(frames, names):
            dst = out / f"{name}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(n - 0.25) / FPS:.4f}", "-i", str(mp4), "-frames:v", "1",
                            "-vf", f"scale=in_color_matrix={matrix}:in_range={rng}:out_range=pc,format=rgb24,scale=1280:-2:flags=lanczos",
                            str(dst)], check=True)
            print("still:", rel(dst))
        return
    tmp = scratch(proj)
    try:
        paths = snapshot_at(proj, [n / FPS for n in frames], tmp)
        for p, name in zip(paths, names):
            dst = out / f"{name}.png"
            Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS).save(dst)
            print("still:", rel(dst))
    finally:
        for p in tmp.glob("*"):
            p.unlink()
        tmp.rmdir()


def film_source(tl, f):
    """(group id, frame in that group's render) showing film frame f, or None outside the film."""
    for g in tl["groups"]:
        for s in segments_of(g):
            if s["film_start_f"] <= f < s["film_start_f"] + s["dur_f"]:
                return g["id"], s["src_start_f"] + f - s["film_start_f"]
    return None


def grab(mp4, n, dst, want):
    """Frame n of mp4 → dst PNG at full size, decoded BT.709 to full-range RGB. want = the render's expected frames."""
    st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=nb_frames,color_space,color_range", "-of", "json", str(mp4)],
                                   capture_output=True, text=True, check=True).stdout)["streams"][0]
    if str(st.get("nb_frames")) != str(want):
        sys.exit(f"{mp4} has {st.get('nb_frames')} frames, the timeline gives its group {want}: render it first")
    matrix = "bt709" if st.get("color_space") in (None, "bt709", "unknown") else st["color_space"]
    rng = "pc" if st.get("color_range") == "pc" else "tv"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-map", "0:v:0", "-fps_mode", "passthrough",
                    "-vf", f"trim=start_frame={n}:end_frame={n + 1},scale=in_color_matrix={matrix}:in_range={rng}:"
                           "out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24",
                    "-frames:v", "1", str(dst)], check=True)


def cmd_plate(unit, gid):
    """assets/plates/before.png and after.png: the film frames just before and just after an insert group,
    from the neighbouring groups' delivery renders (renders/groups/<G>.mp4)."""
    proj = proj_of(unit, gid)
    if not (proj / "hyperframes.json").exists():
        sys.exit(f"{proj} is not a project yet: run `new {unit} {gid}` first")
    tl, g = group_of(unit, gid)
    segs = segments_of(g)
    first, last = segs[0]["film_start_f"], segs[-1]["film_start_f"] + segs[-1]["dur_f"] - 1
    out = proj / "assets/plates"
    out.mkdir(parents=True, exist_ok=True)
    for name, f in (("before", first - 1), ("after", last + 1)):
        src = film_source(tl, f)
        if src is None:
            print(f"plate {name}: none (group {gid} {'opens' if name == 'before' else 'closes'} the film)")
            continue
        sg, n = src
        mp4 = COURSE / unit / "renders/groups" / f"{sg}.mp4"
        if not mp4.exists():
            sys.exit(f"plate {name}: film frame {f} is group {sg} frame {n}, but {mp4} does not exist")
        dst = out / f"{name}.png"
        grab(mp4, n, dst, next(x for x in tl["groups"] if x["id"] == sg)["dur_f"])
        print(f"plate {name}: {rel(dst)} = film frame {f} = {sg}.mp4 frame {n}")


def cmd_kit():
    proj = proj_of("kit", "")
    if not (proj / "hyperframes.json").exists():
        cmd_new("kit", "")
    cmd_build("kit", "")
    rc = cmd_check("kit", "")
    cmd_review("kit", "")
    j = json.loads((proj / "stills.json").read_text(encoding="utf-8"))
    cmd_stills("kit", "", list(j["stills"].values()), names=list(j["stills"].keys()))
    return rc


def main(argv):
    global COURSE, CFG, PIN, KIT_DIR
    course, argv = coursekit.pop_course(argv)
    if not argv:
        sys.exit(__doc__)
    c = argv[0]
    if c == "kit" and len(argv) > 1 and not course and not os.environ.get("COURSE_ROOT"):
        KIT_DIR = Path(argv[1]).expanduser().resolve()   # a kit sheet outside any course: the kit's defaults
    else:
        COURSE = coursekit.find_course(course)
        CFG = coursekit.load(COURSE)
        PIN = CFG["engine"]
        KIT_DIR = Path(argv[1]).expanduser().resolve() if c == "kit" and len(argv) > 1 else (COURSE / "work/kit" if COURSE else None)
    if c == "kit":
        KIT_DIR.mkdir(parents=True, exist_ok=True)
        sys.exit(cmd_kit())
    if len(argv) < 3:
        sys.exit(__doc__)
    unit, gid = argv[1], argv[2]
    if c == "new":
        cmd_new(unit, gid)
    elif c == "sync":
        cmd_sync(unit, gid)
    elif c == "build":
        cmd_build(unit, gid)
    elif c == "check":
        sys.exit(cmd_check(unit, gid, argv[3:]))
    elif c == "review":
        cmd_review(unit, gid)
    elif c == "render":
        ok = cmd_render(unit, gid, argv[3] if len(argv) > 3 else "draft")
        sys.exit(0 if ok else 2)
    elif c == "stills":
        cmd_stills(unit, gid, [int(x) for x in re.split(r"[ ,]+", argv[3]) if x], from_render="--render" in argv[4:])
    elif c == "plate":
        cmd_plate(unit, gid)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
