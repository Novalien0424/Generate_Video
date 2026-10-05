"""Back of Uncle Hai's Buenos Aires postcard, with an old message in faded blue ballpoint capitals.
python make_postcard_back.py "NEVER GIVE UP" postcard_back.png   (card 1500x1000 = 15 x 10 cm)"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
text = sys.argv[1] if len(sys.argv) > 1 else "NEVER GIVE UP"
out = sys.argv[2] if len(sys.argv) > 2 else "postcard_back.png"
random.seed(11)
W, H = 1500, 1000
card = Image.new("RGB", (W, H), (226, 214, 188))
d = ImageDraw.Draw(card)
n = np.random.default_rng(5).normal(0, 6, (H, W, 1))
card = Image.fromarray(np.clip(np.array(card).astype(float) + n, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(card)
# printed layout: divider, address lines, stamp box, tiny printed caption blocks (illegible)
d.line([(760, 120), (760, 880)], fill=(150, 120, 100), width=3)
for y in (520, 620, 720, 820): d.line([(820, y), (1400, y)], fill=(160, 135, 115), width=2)
d.rectangle([1230, 80, 1400, 270], outline=(150, 120, 100), width=3)
for k in range(5): d.rectangle([90 + k * 46, 920, 120 + k * 46, 932], fill=(170, 145, 125))
# soft age stains: a blurred low-contrast layer, plus a darker worn edge
st = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(st)
for _ in range(7):
    x, y, r = random.randint(0, W), random.randint(0, H), random.randint(60, 220)
    sd.ellipse([x - r, y - int(r * random.uniform(0.5, 1.0)), x + r, y + r], fill=random.randint(40, 90))
st = np.array(st.filter(ImageFilter.GaussianBlur(45))).astype(float)[..., None] / 255
yy, xx = np.mgrid[0:H, 0:W]
edge = np.clip(1 - np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 90.0, 0, 1)[..., None] * 0.35
c = np.array(card.filter(ImageFilter.GaussianBlur(1.0))).astype(float)
c = c * (1 - 0.18 * st) * (1 - edge * 0.5) + np.array([120, 95, 60.0]) * (0.18 * st)
card = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
# the message: blue ballpoint capitals, faded, on the left half
font = ImageFont.truetype("/System/Library/AssetsV2/com_apple_MobileAsset_Font8/00bfc46ccb002b730e29def5116e0a571fb617d8.asset/AssetData/Hannotate.ttc", 150, index=3)
words = text.split(" ")
lines = [words[0], " ".join(words[1:])] if len(words) > 2 else [text]
ink = Image.new("L", (W, H), 0)
y = 250
for k, line in enumerate(lines):
    x = 110 + k * 40
    for ch in line:
        g = Image.new("L", (190, 230), 0); ImageDraw.Draw(g).text((8, 8), ch, font=font, fill=255)
        g = g.rotate(random.uniform(-5, 5), resample=Image.BICUBIC)
        ink.paste(g, (x, y + random.randint(-8, 8)), g)
        x += int(font.getlength(ch) * 0.95) + 4
    y += 220
t = np.array(ink).astype(float) / 255
t = t * (0.72 + 0.28 * np.random.default_rng(9).random(t.shape))     # aged but clearly legible ballpoint
base = np.array(card).astype(float); blue = np.array([22, 38, 120.0])
img = base * (1 - t[..., None] * 0.85) + blue * t[..., None] * 0.85
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
print("saved", out)
