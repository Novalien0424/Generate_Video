"""Contact sheet of a shot, for reading before and after a render.

    uv run --with pillow python sheet.py FRAMES_DIR|CLIP.mp4 OUT.jpg [--n 9] [--cols 3] [--rows Y0 Y1] [--fps 30] [--from A --to B]

Takes n evenly spaced frames (of a folder of f####.png, or of a clip through ffmpeg), crops them to
image rows Y0..Y1 (what the edit will show), labels each with its frame number and time, and tiles
them. `--from/--to` (seconds) limits the span: use the 13 frames the cut will use, not the whole shot.
"""
import argparse, glob, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--n", type=int, default=9); ap.add_argument("--cols", type=int, default=3)
ap.add_argument("--rows", type=int, nargs=2); ap.add_argument("--fps", type=float, default=30)
ap.add_argument("--from", dest="a", type=float, default=0.0); ap.add_argument("--to", dest="b", type=float, default=1e9)
ap.add_argument("--width", type=int, default=640)
a = ap.parse_args()
if os.path.isdir(a.src):
    files = sorted(glob.glob(os.path.join(a.src, "f[0-9]*.png")))
    items = [(int(os.path.basename(f)[1:-4]), f) for f in files]
else:
    tmp = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-start_number", "0", os.path.join(tmp, "f%04d.png")], check=True)
    items = [(int(os.path.basename(f)[1:-4]), f) for f in sorted(glob.glob(os.path.join(tmp, "f*.png")))]
items = [(i, f) for i, f in items if a.a - 1e-6 <= i / a.fps <= a.b + 1e-6]
assert items, "no frames in that span"
pick = [items[round(k * (len(items) - 1) / max(1, a.n - 1))] for k in range(min(a.n, len(items)))]
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
except OSError:
    font = ImageFont.load_default()
tiles = []
for i, f in pick:
    im = Image.open(f).convert("RGB")
    if a.rows:
        im = im.crop((0, a.rows[0], im.width, a.rows[1]))
    im = im.resize((a.width, round(im.height * a.width / im.width)), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), f"f{i}  {i / a.fps:.2f}s", font=font, fill=(255, 235, 60), stroke_width=2, stroke_fill=(0, 0, 0))
    tiles.append(im)
tw, th = tiles[0].size
rows = -(-len(tiles) // a.cols)
sheet = Image.new("RGB", (a.cols * tw + (a.cols - 1) * 4, rows * th + (rows - 1) * 4), (20, 20, 20))
for k, im in enumerate(tiles):
    sheet.paste(im, ((k % a.cols) * (tw + 4), (k // a.cols) * (th + 4)))
sheet.save(a.out, quality=88)
print(a.out, sheet.size, [i for i, _ in pick])
