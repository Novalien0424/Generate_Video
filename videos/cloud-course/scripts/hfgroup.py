"""Create, refresh, check and render one HyperFrames group project of the cloud course.

Run from anywhere with the repo's venv (it has fontTools):
    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py new    ch01 B   # scaffold ch01/hf/B (pinned init, empty folder)
    $PY videos/cloud-course/scripts/hfgroup.py build  ch01 B   # run ch01/hf/B/build.py, then sync
    $PY videos/cloud-course/scripts/hfgroup.py sync   ch01 B   # shared lib → assets/bobo, audio slice, font subset
    $PY videos/cloud-course/scripts/hfgroup.py check  ch01 B   # pinned check --strict (+ transitions, frame, band)
    $PY videos/cloud-course/scripts/hfgroup.py review ch01 B   # snapshot --review → ch01/hf/B/review/
    $PY videos/cloud-course/scripts/hfgroup.py render ch01 B   # draft render → ch01/renders/B-draft.mp4 (+ frame count)
    $PY videos/cloud-course/scripts/hfgroup.py stills ch01 B 0,120,300   # group frames → ch01/hf/B/stills/ (1280 w)
    $PY videos/cloud-course/scripts/hfgroup.py kit             # the shared kit sheet (shared/kit): build + sync + review

Every engine call uses the pinned CLI with HYPERFRAMES_SKIP_SKILLS=1. Nothing here signs in, updates
skills, renders in the cloud or calls a paid provider.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
REPO = COURSE.parents[1]
PIN = "hyperframes@0.9.41"
FPS = 30
SR = 48000
ENV = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1")
# No burned captions in this course: the band is a thin bottom strip that only catches text hugging the edge.
BAND = "x0=0;y0=.97;x1=1;y1=1;severity=warning"
FONTS_SRC = Path.home() / "Library/Fonts"
WEIGHTS = ("Medium", "Bold", "Black")


def hf(args, cwd, capture=False):
    cmd = ["npx", "-y", PIN] + args
    print("$", " ".join(cmd), f"(in {cwd})", flush=True)
    return subprocess.run(cmd, cwd=cwd, env=ENV, text=True, capture_output=capture)


def proj_of(unit, gid):
    return COURSE / "shared/kit" if unit == "kit" else COURSE / unit / "hf" / gid


# ---------------------------------------------------------------- new
def cmd_new(unit, gid):
    proj = proj_of(unit, gid)
    if proj.exists() and any(proj.iterdir()):
        sys.exit(f"{proj} exists and is not empty")
    proj.parent.mkdir(parents=True, exist_ok=True)
    r = hf(["init", proj.name, "--non-interactive", "--example=blank", "--skip-skills"], cwd=proj.parent)
    if r.returncode:
        sys.exit("init failed")
    for f in (proj / "compositions").glob("*.html") if (proj / "compositions").exists() else []:
        f.unlink()  # the blank example's files; build.py writes ours
    brief = COURSE / "BRIEF.md"
    link = proj / "BRIEF.md"
    if not link.exists():
        link.symlink_to(os.path.relpath(brief, proj))
    tpl = COURSE / "shared/py/build_template.py"
    if unit != "kit" and not (proj / "build.py").exists() and tpl.exists():
        (proj / "build.py").write_text(tpl.read_text(encoding="utf-8").replace("__UNIT__", unit).replace("__GROUP__", gid), encoding="utf-8")
    print("created", proj)


# ---------------------------------------------------------------- sync
def copy_lib(proj):
    dst = proj / "assets/bobo"
    dst.mkdir(parents=True, exist_ok=True)
    for f in (COURSE / "shared/lib").iterdir():
        if f.is_file():
            shutil.copy2(f, dst / f.name)


def cut_audio(proj, unit, gid):
    tl = json.loads((COURSE / unit / "work/timeline.json").read_text(encoding="utf-8"))
    g = next(x for x in tl["groups"] if x["id"] == gid)
    s0, n = g["start_f"] * SR // FPS, g["dur_f"] * SR // FPS
    out = proj / "assets/narration.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(COURSE / unit / "work/narration.wav"),
                    "-af", f"atrim=start_sample={s0}:end_sample={s0 + n},asetpts=PTS-STARTPTS",
                    "-c:a", "pcm_s16le", "-ar", str(SR), str(out)], check=True)
    print(f"audio: {out.relative_to(COURSE)} = film frames {g['start_f']}..{g['start_f'] + g['dur_f']} ({n / SR:.3f} s)")


def subset_fonts(proj):
    chars = set(chr(c) for c in range(32, 127))  # all printable ASCII in every weight (Latin of "Vortex" in Bold + Black)
    files = [proj / "index.html"] + sorted((proj / "compositions").glob("*.html")) + sorted((proj / "assets").rglob("*.js"))  # library + group scripts
    for f in files:
        if f.exists():
            chars |= {ch for ch in f.read_text(encoding="utf-8") if ord(ch) > 127 and ch.isprintable()}
    text = "".join(sorted(chars))
    fdir = proj / "assets/fonts"
    fdir.mkdir(parents=True, exist_ok=True)
    cf = fdir / "chars.txt"
    if cf.exists() and cf.read_text(encoding="utf-8") == text and all((fdir / f"NotoTC-{w}.otf").exists() for w in WEIGHTS):
        print(f"fonts: unchanged ({len(text)} glyphs)")
        return
    cf.write_text(text, encoding="utf-8")
    pyft = Path(sys.executable).parent / "pyftsubset"
    if not pyft.exists():
        pyft = REPO / ".venv-mv/bin/pyftsubset"
    for w in WEIGHTS:
        subprocess.run([str(pyft), str(FONTS_SRC / f"NotoSansCJKtc-{w}.otf"), f"--text-file={cf}",
                        f"--output-file={fdir / f'NotoTC-{w}.otf'}", "--layout-features=*", "--no-hinting", "--name-IDs=*"], check=True)
    print(f"fonts: subset to {len(text)} glyphs → {fdir.relative_to(COURSE)}")


def cmd_sync(unit, gid):
    proj = proj_of(unit, gid)
    copy_lib(proj)
    if unit != "kit":
        cut_audio(proj, unit, gid)
    subset_fonts(proj)


def cmd_build(unit, gid):
    proj = proj_of(unit, gid)
    copy_lib(proj)
    subprocess.run([sys.executable, str(proj / "build.py")], cwd=proj, check=True)
    cmd_sync(unit, gid)


# ---------------------------------------------------------------- check / review / render / stills
def cmd_check(unit, gid, extra=()):
    proj = proj_of(unit, gid)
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
    print(f"exit {r.returncode}; report {out.relative_to(COURSE)}")
    return r.returncode


def summarize(j):
    print("ok:", j.get("ok"))
    for sec in ("lint", "runtime", "layout", "motion", "contrast", "craft", "audio"):
        v = j.get(sec)
        if not v:
            continue
        items = v.get("findings") or v.get("issues") or v.get("errors") or []
        if isinstance(v, dict):
            items = items or [x for k in ("errors", "warnings") for x in v.get(k, []) if isinstance(v.get(k), list)]
        counts = {k: v.get(k) for k in ("errorCount", "warningCount", "infoCount") if k in v}
        print(f"  {sec}: {counts if counts else ''} {len(items) if isinstance(items, list) else ''}")
        if isinstance(items, list):
            for it in items[:40]:
                if isinstance(it, dict) and it.get("severity") in ("error", "warning"):
                    print(f"    [{it.get('severity')}] {it.get('code')}: {str(it.get('message', ''))[:220]} "
                          f"{it.get('selector', '') or ''} t={it.get('time', it.get('sampleTime', ''))}")


def cmd_review(unit, gid):
    proj = proj_of(unit, gid)
    r = hf(["snapshot", ".", "--review", "--json"], cwd=proj, capture=True)
    try:
        j = json.loads(r.stdout)
    except json.JSONDecodeError:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
    out = proj / "review"
    out.mkdir(exist_ok=True)
    src = Path(j["outputDir"])
    for f in src.glob("review-*.jpg"):
        shutil.copy2(f, out / f.name)
    (out / "review-plan.json").write_text(json.dumps(j.get("review", {}), ensure_ascii=False, indent=1), encoding="utf-8")
    print("review sheets:", sorted(p.name for p in out.glob("review-*.jpg")), "from", src)


def frames_of(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames,width,height,r_frame_rate,color_space,color_transfer,color_primaries,color_range",
                        "-of", "json", str(mp4)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"][0]


def cmd_render(unit, gid, quality="draft"):
    proj = proj_of(unit, gid)
    rd = COURSE / unit / "renders"
    rd.mkdir(parents=True, exist_ok=True)
    out = rd / f"{gid}-{quality}.mp4"
    t0 = time.time()
    r = hf(["render", ".", "--quality", quality, "--fps", str(FPS), "-o", os.path.relpath(out, proj)], cwd=proj)
    dt = time.time() - t0
    if r.returncode:
        sys.exit("render failed")
    st = frames_of(out)
    tl = json.loads((COURSE / unit / "work/timeline.json").read_text(encoding="utf-8"))
    want = next(x for x in tl["groups"] if x["id"] == gid)["dur_f"]
    print(f"render: {out.relative_to(COURSE)} {st['nb_read_frames']} frames (want {want}) in {dt:.0f} s; {st}")
    return int(st["nb_read_frames"]) == want


def cmd_stills(unit, gid, frames, quality="draft"):
    proj = proj_of(unit, gid)
    mp4 = COURSE / unit / "renders" / f"{gid}-{quality}.mp4"
    out = proj / "stills"
    out.mkdir(exist_ok=True)
    st = frames_of(mp4)
    matrix = "bt709" if st.get("color_space") in (None, "bt709", "unknown") else st["color_space"]
    rng = "pc" if st.get("color_range") == "pc" else "tv"
    for n in frames:
        dst = out / f"{gid}-f{n:04d}.png"
        # decode at full size with the stream's own matrix and range (BT.709 limited) to RGB, then scale in RGB:
        # a 601 decode shifts tangerine by ~17 in red; scaling inside the YUV→RGB step shifts ink by ~3
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(n - 0.25) / FPS:.4f}", "-i", str(mp4), "-frames:v", "1",
                        "-vf", f"scale=in_color_matrix={matrix}:in_range={rng}:out_range=pc,format=rgb24,scale=1280:-2:flags=lanczos",
                        str(dst)], check=True)
        print("still:", dst.relative_to(COURSE))


def main(argv):
    if not argv:
        sys.exit(__doc__)
    c = argv[0]
    if c == "kit":
        proj = proj_of("kit", "")
        if not proj.exists() or not (proj / "hyperframes.json").exists():
            cmd_new("kit", "")
        cmd_build("kit", "")
        cmd_check("kit", "")
        cmd_review("kit", "")
        return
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
        cmd_stills(unit, gid, [int(x) for x in re.split(r"[ ,]+", argv[3]) if x])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
