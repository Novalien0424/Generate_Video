"""Handwritten English slip on a torn notebook page: python make_slip.py "NEVER GIVE UP" [out.png]"""
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np, random
text = sys.argv[1] if len(sys.argv) > 1 else "NEVER GIVE UP"
out = sys.argv[2] if len(sys.argv) > 2 else "note_slip.png"
random.seed(7)
W, H = 1400, 700
pg = Image.new("RGB", (W, H), (234, 228, 208)); d = ImageDraw.Draw(pg)
for y in range(100, H, 62): d.line([(0, y), (W, y)], fill=(168, 188, 204), width=3)
d.line([(130, 0), (130, H)], fill=(205, 122, 122), width=3)
font = ImageFont.truetype("/System/Library/AssetsV2/com_apple_MobileAsset_Font8/00bfc46ccb002b730e29def5116e0a571fb617d8.asset/AssetData/Hannotate.ttc", 190, index=3)
txt = Image.new("L", (W, H), 0)
words = text.split(" ")
lines = [words[0], " ".join(words[1:])] if len(words) > 2 else [text]
y = 110 if len(lines) == 2 else 240
for k, line in enumerate(lines):
    x = 220 + k * 120
    for ch in line:
        g = Image.new("L", (200, 240), 0); ImageDraw.Draw(g).text((10, 10), ch, font=font, fill=255)
        g = g.rotate(random.uniform(-4, 4), resample=Image.BICUBIC)
        txt.paste(g, (x, y + random.randint(-6, 6)), g)
        x += int(font.getlength(ch) * 0.98) + 6
    y += 250
t = np.array(txt).astype(float) / 255
noise = np.random.default_rng(3).random(t.shape)
t = np.clip(t * (0.6 + 0.4 * noise) * 1.1, 0, 1)
base = np.array(pg).astype(float); graphite = np.array([46, 46, 54.0])
pg = Image.fromarray((base * (1 - t[..., None] * 0.94) + graphite * t[..., None] * 0.94).astype(np.uint8))
a = Image.new("L", (W, H), 255); ad = ImageDraw.Draw(a)
pts = [(0, 0)] + [(x, int(16 + 12 * np.sin(x / 33) + random.randint(0, 14))) for x in range(0, W + 1, 14)] + [(W, 0)]
ad.polygon(pts, fill=0); pg.putalpha(a); pg.save(out)
print("saved", out)
