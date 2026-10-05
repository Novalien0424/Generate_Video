"""Transition audit: for every cut, the outgoing shot's last frame next to the incoming shot's first frame
(from preview or final frames), labelled with time, transition type and the music cue, so continuity of
screen direction, eyelines, light and position can be checked cut by cut.
python transition_audit.py [--src preview|shots] -> renders/review/transitions_<n>.jpg (10 cuts per sheet)
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
SHOTS = json.load(open(os.path.join(PROJ, "story", "SHOTLIST.json")))["shots"]
import sys
sys.path.insert(0, os.path.dirname(__file__))
from assemble import EDIT  # noqa

FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 18)
W, H = 480, 270


def frame(src, sid, which):
    m = json.load(open(os.path.join(PROJ, "renders", "meta", f"{sid}.json")))
    f = m["cut_last"] if which == "last" else m["cut_first"]
    p = os.path.join(PROJ, "renders", src, sid, f"f_{f:04d}.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (W, H), (40, 0, 0))
        ImageDraw.Draw(im).text((10, 10), f"{sid} missing f{f}", fill=(255, 255, 255), font=FONT)
        return im
    return Image.open(p).convert("RGB").resize((W, H))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="preview")
    a = ap.parse_args()
    pairs = list(zip(SHOTS[:-1], SHOTS[1:]))
    out_dir = os.path.join(PROJ, "renders", "review")
    os.makedirs(out_dir, exist_ok=True)
    for k in range(0, len(pairs), 10):
        chunk = pairs[k:k + 10]
        sheet = Image.new("RGB", (W * 2 + 40, (H + 40) * len(chunk)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for i, (A_, B_) in enumerate(chunk):
            y = i * (H + 40)
            sheet.paste(frame(a.src, A_["id"], "last"), (0, y + 30))
            sheet.paste(frame(a.src, B_["id"], "first"), (W + 40, y + 30))
            tr = EDIT.get(B_["id"], ("cut", 0))
            d.text((6, y + 6), f"{A_['id']} -> {B_['id']} @ {B_['start']:.2f}s  [{tr[0]}{' ' + str(tr[1]) if tr[1] else ''}]  "
                   f"{A_['location']} -> {B_['location']}", fill=(255, 220, 120), font=FONT)
        sheet.save(os.path.join(out_dir, f"transitions_{k // 10 + 1}.jpg"), quality=85)
    print("TRANSITIONS_OK")


if __name__ == "__main__":
    main()
