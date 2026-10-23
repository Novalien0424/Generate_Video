"""Generate one HyperFrames project per chapter (hf/chNN/) from work/timeline.json + the storyboard.

Each chapter is a standalone composition (root id chNN) whose duration is a whole number of frames,
so the rendered chapters concatenate into one film with no drift. Run after timeline.py.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from film_lib import Ctx, FPS, slide_src
from scenes_b import BUILDERS
from script_io import ROOT

HF = ROOT / "hf"
SHARED = HF / "shared"
PIN = "0.8.186"
SLIDES = ROOT / "input/slides-hd"
LOGO = ROOT / "input/delta-work-skill/assets/brand/delta-logo-blue.png"


def link(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    try:
        os.link(src.resolve(), dst)
    except OSError:
        shutil.copy2(src, dst)


def page(ctx, body, code):
    dur = ctx.dur
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<title>AI 協作投影片 · {ctx.cid}</title>
<script src="assets/gsap.min.js"></script>
<link rel="stylesheet" href="film.css" />
<script src="film.js"></script>
</head>
<body>
<div id="root" data-composition-id="{ctx.cid}" data-start="0" data-duration="{dur:.4f}" data-width="1920" data-height="1080">
<div class="rail"><i></i><i></i><i></i></div>
{body}
<div class="capfloor"></div>
<audio id="{ctx.cid}-vo" src="assets/vo.wav" data-start="0" data-duration="{dur:.4f}" data-track-index="9"></audio>
</div>
<script>
document.fonts.ready.then(() => {{
const tl = gsap.timeline({{ paused: true }});
{code}
window.__timelines["{ctx.cid}"] = tl;
}});
</script>
</body>
</html>
"""


def main(only=None):
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    sections = {s["id"]: s for s in tl["sections"]}
    all_sfx, used_text = [], []
    for ch in tl["chapters"]:
        ctx = Ctx(ch, sections)
        if only and ctx.cid not in only:
            continue
        ids = ch["sections"]
        for sid in ids:
            fn = BUILDERS[sid]
            last = sid == ids[-1]
            if sid.startswith("R"):
                fn(ctx, last, sid=sid)
            else:
                fn(ctx, last)
        out = HF / ctx.cid
        (out / "assets/slides").mkdir(parents=True, exist_ok=True)
        html = page(ctx, "\n".join(ctx.html), "\n".join(ctx.code))
        (out / "index.html").write_text(html)
        used_text.append(html)
        for key in sorted(ctx.slides):
            link(SLIDES / Path(slide_src(key)).name, out / slide_src(key))
        for name in ("film.css", "film.js"):
            shutil.copy2(SHARED / name, out / name)
        link(SHARED / "assets/gsap.min.js", out / "assets/gsap.min.js")
        for f in (SHARED / "assets/fonts").glob("*.otf"):
            link(f, out / "assets/fonts" / f.name)
        link(LOGO, out / "assets/delta-logo-blue.png")
        link(LOGO.with_name("delta-logo-white.png"), out / "assets/delta-logo-white.png")
        # chapter slice of the narration master (preview + film_silent check; delivery audio comes from compose)
        t0, d = ch["start_f"] / FPS, ch["dur_f"] / FPS
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.4f}", "-t", f"{d:.4f}", "-i", str(ROOT / "work/narration.wav"),
                        "-ac", "1", "-ar", "48000", str(out / "assets/vo.wav")], check=True)
        (out / "package.json").write_text(json.dumps({"name": ctx.cid, "private": True, "type": "module", "scripts": {
            "dev": f"npx --yes hyperframes@{PIN} preview", "check": f"npx --yes hyperframes@{PIN} check",
            "render": f"npx --yes hyperframes@{PIN} render"}}, indent=2))
        (out / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                                          "paths": {"assets": "assets"}, "media": {"autoProxy": False}}, indent=2))
        (out / "meta.json").write_text(json.dumps({"id": ctx.cid, "name": f"AI collab course v5 {ctx.cid}"}, indent=2))
        all_sfx += ctx.sfx
        print(f"{ctx.cid}: {len(ids)} sections, {len(ctx.code)} tweens, {len(ctx.slides)} slides, {len(ctx.sfx)} sfx, {ctx.dur:.2f}s")
    if not only:
        all_sfx.sort(key=lambda e: e["t"])
        (ROOT / "work/sfx-events.json").write_text(json.dumps(all_sfx, ensure_ascii=False, indent=0))
        (ROOT / "work/used-text.txt").write_text("".join(used_text))


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
