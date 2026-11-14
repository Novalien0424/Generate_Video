"""terms — the Python side of the 研發術語 kit (TREATMENT.md ## 研發術語; shared/README.md ## 研發術語 kit).

    import terms                                   # next to hfkit (shared/py)
    G = hfkit.Group("ch01", "T1")
    terms.use(G)                                   # loads assets/bobo/bobo-terms.js; copies brand/aws/icons → assets/aws/
    terms.plate_from_render("ch01", "A", -1, G.dir / "assets/plates/before.png")   # the story's last frame
    terms.plate_from_render("ch01", "B", 0, G.dir / "assets/plates/after.png")     # the story's next frame

hfgroup.py is not changed by this kit: build.py calls use() itself, so the icons and the script are in place
before hfgroup's sync subsets the fonts (it reads every assets/**/*.js, bobo-terms.js included).
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]  # videos/cloud-course
ICONS = COURSE / "brand/aws/icons"
LIBJS = COURSE / "shared/lib/bobo-terms.js"
SCRIPT = "assets/bobo/bobo-terms.js"


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sync_icons(proj):
    """Copy every official AWS icon (brand/aws/icons/*.svg) byte for byte into <proj>/assets/aws/ and verify it."""
    dst = Path(proj) / "assets/aws"
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(ICONS.glob("*.svg")):
        out = dst / f.name
        if not out.exists() or _sha(out) != _sha(f):
            shutil.copyfile(f, out)
        assert _sha(out) == _sha(f), f"{out} differs from {f}"
        n += 1
    return n


# Characters a card layout draws that bobo-terms.js does not spell out (it writes them as \u escapes, so the font
# subset of every group that syncs shared/lib stays exactly as it was). use(G, layout="course2") puts them in
# assets/terms-<layout>.js, a comment-only file that hfgroup's font subset reads and no page loads.
GLYPHS = {"course2": "映像倉庫 Registry · 設定 Config"}


def use(project, layout=None):
    """Opt a hfkit Project/Group into the kit: the script tag (after the library) and the icons in assets/aws/.
    layout="course2": also make the course-2 card's column names part of this project's font subset."""
    project.add_script(SCRIPT)
    bobo = Path(project.dir) / "assets/bobo"
    bobo.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(LIBJS, bobo / LIBJS.name)  # hfgroup copies shared/lib too; this keeps a build.py run self-sufficient
    if layout:
        (Path(project.dir) / "assets" / f"terms-{layout}.js").write_text(
            f"// glyphs drawn by the {layout} term card (read by the font subset; not loaded): {GLYPHS[layout]}\n", encoding="utf-8")
    return sync_icons(project.dir)


def _frames(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets,color_space,color_range", "-of", "json", str(mp4)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"][0]


def plate_from_video(mp4, frame, out):
    """One frame of a rendered MP4 as a 1920x1080 sRGB PNG (BT.709 matrix stated, no colour chunks, so the browser
    draws it 1:1). frame may be negative: -1 = the last frame."""
    st = _frames(mp4)
    n = int(st["nb_read_packets"])
    if frame < 0:
        frame += n
    assert 0 <= frame < n, f"{mp4} has {n} frames; asked for {frame}"
    matrix = "bt709" if st.get("color_space") in (None, "bt709", "unknown") else st["color_space"]
    rng = "pc" if st.get("color_range") == "pc" else "tv"
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf",
                    f"select=eq(n\\,{frame}),scale=in_color_matrix={matrix}:in_range={rng}:out_range=pc,format=rgb24",
                    "-frames:v", "1", str(tmp)], check=True)
    from PIL import Image  # re-save without gAMA/cHRM so Chrome does not colour-manage the plate
    with Image.open(tmp) as im:
        im.convert("RGB").save(out)
    tmp.unlink()
    return out


def plate_from_render(unit, gid, frame, out):
    """A plate from a group render (<unit>/renders/groups/<gid>.mp4, else <unit>/renders/<gid>-draft.mp4)."""
    for p in (COURSE / unit / "renders/groups" / f"{gid}.mp4", COURSE / unit / "renders" / f"{gid}-draft.mp4"):
        if p.exists():
            return plate_from_video(p, frame, out)
    raise FileNotFoundError(f"no render for {unit} {gid}")


def compare(png_a, png_b):
    """Max and mean absolute RGB difference between two same-size images (0 = pixel-identical)."""
    from PIL import Image, ImageChops, ImageStat
    with Image.open(png_a) as a, Image.open(png_b) as b:
        d = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        return {"max": max(x[1] for x in d.getextrema()), "mean": round(sum(ImageStat.Stat(d).mean) / 3, 4)}
