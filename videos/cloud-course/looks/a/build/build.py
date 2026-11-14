#!/usr/bin/env python3
"""Look A (茶舖剖面): generate index.html for the 20 s isometric-cutaway look test.

Everything is computed here (isometric geometry, camera states, rail route, cue times) and written
as static markup, so every tween target exists before the timeline is built and frames are a pure
function of time. Run:  python build/build.py && python build/fonts.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# ---------------------------------------------------------------- palette (TREATMENT: Look A)
CANVAS, INK, TANG = "#EAF4F1", "#18322F", "#FF6B3D"
MILK, MATCHA, COBALT = "#C9A27E", "#7FB77E", "#2F5BEA"
GRID = "#D3E7E0"
RAIL = "#56716C"
# three flat tones per material: (top, +y face, +x face)
MAT = {
    "plaster": ("#FFF9F1", "#F1E1CE", "#DEC7AC"),
    "milk": ("#E4CAAE", "#C9A27E", "#A8835F"),
    "milkdk": ("#B58E69", "#9A7553", "#7E5E42"),
    "matcha": ("#A9D4A6", "#7FB77E", "#5F9861"),
    "slate": ("#E2ECE8", "#BCD0C9", "#98B0A8"),
    "inkm": ("#4E6A65", "#2B4743", "#18322F"),
    "floordb": ("#C9DCD5", "#A2BDB4", "#83A097"),
    "concrete": ("#E9E3D9", "#CEC5B7", "#B2A898"),
    "paper": ("#FFFFFF", "#F0EEE8", "#DCD8CF"),
    "tang": ("#FF8B64", TANG, "#DA532A"),
}

# ---------------------------------------------------------------- isometric projection
C, S = math.cos(math.radians(30)), 0.5
RZ = 170  # ticket-rail height (world units)
ROOM = 300


def P(x, y, z=0.0):
    return ((x - y) * C, (x + y) * S - z)


def f(v):
    return f"{v:.1f}"


def poly(ps, fill, extra=""):
    return f'<polygon points="{" ".join(f"{f(a)},{f(b)}" for a, b in ps)}" fill="{fill}"{extra}/>'


def box(x, y, z, w, d, h, mat, faces="lrt"):
    t, l, r = MAT[mat] if isinstance(mat, str) else mat
    out = []
    if "l" in faces:
        out.append(poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], l))
    if "r" in faces:
        out.append(poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], r))
    if "t" in faces:
        out.append(poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], t))
    return "".join(out)


def fx(X, y0, y1, z0, z1, fill):  # quad on the plane x = X (faces +x)
    return poly([P(X, y0, z0), P(X, y1, z0), P(X, y1, z1), P(X, y0, z1)], fill)


def fy(Y, x0, x1, z0, z1, fill):  # quad on the plane y = Y (faces +y)
    return poly([P(x0, Y, z0), P(x1, Y, z0), P(x1, Y, z1), P(x0, Y, z1)], fill)


def fz(Z, x0, x1, y0, y1, fill):  # quad on the plane z = Z (faces up)
    return poly([P(x0, y0, Z), P(x1, y0, Z), P(x1, y1, Z), P(x0, y1, Z)], fill)


def cyl(cx, cy, z0, r, h, mat):
    t, l, rr = MAT[mat] if isinstance(mat, str) else mat
    a, b = r * math.sqrt(2) * C, r * math.sqrt(2) * S
    X, Yb = P(cx, cy, z0)
    _, Yt = P(cx, cy, z0 + h)
    return (
        f'<path d="M{f(X-a)},{f(Yt)} L{f(X-a)},{f(Yb)} A{f(a)},{f(b)} 0 0 0 {f(X+a)},{f(Yb)} L{f(X+a)},{f(Yt)} Z" fill="{l}"/>'
        f'<path d="M{f(X)},{f(Yt+b)} L{f(X)},{f(Yb+b)} A{f(a)},{f(b)} 0 0 0 {f(X+a)},{f(Yb)} L{f(X+a)},{f(Yt)} Z" fill="{rr}"/>'
        f'<ellipse cx="{f(X)}" cy="{f(Yt)}" rx="{f(a)}" ry="{f(b)}" fill="{t}"/>'
    )


def disc(cx, cy, z, r, fill):  # flat circle lying on a horizontal plane
    a, b = r * math.sqrt(2) * C, r * math.sqrt(2) * S
    X, Y = P(cx, cy, z)
    return f'<ellipse cx="{f(X)}" cy="{f(Y)}" rx="{f(a)}" ry="{f(b)}" fill="{fill}"/>'


class LCG:  # seeded, deterministic texture variation (book spines)
    def __init__(self, seed):
        self.s = seed

    def __call__(self):
        self.s = (1103515245 * self.s + 12345) % 2**31
        return self.s / 2**31


BOOKS = ["#C9A27E", "#7FB77E", "#F6EBDD", "#2E4A46", "#E4CAAE", "#5F9861", "#FFF9F1", "#A8835F"]


# ---------------------------------------------------------------- rooms (world iso coords)
ORIG = {"front": (0, 340), "back": (0, 0), "db": (340, 0), "store": (340, 340)}


def walls(X, Y):
    return box(X, Y, 0, ROOM, 12, 110, "plaster") + box(X, Y + 12, 0, 12, ROOM - 12, 110, "plaster")


def room_front():
    X, Y = ORIG["front"]
    pieces = []
    floor = box(X, Y, -18, ROOM, ROOM, 18, "milk")
    for k in range(1, 8):  # plank seams
        yy = Y + k * 37.5
        floor += fz(0, X, X + ROOM, yy - 1.2, yy + 1.2, "#D6B898")
    pieces.append(("f-floor", floor))
    pieces.append(("f-wallr", box(X, Y, 0, ROOM, 12, 110, "plaster")))
    menu = box(X, Y + 12, 0, 12, ROOM - 12, 110, "plaster")
    pieces.append(("f-walll", menu))
    # menu board on the left-back wall (decal on x = X+12)
    mb = fx(X + 12.5, Y + 70, Y + 230, 58, 100, INK)
    for i, (y0, y1) in enumerate([(Y + 84, Y + 134), (Y + 140, Y + 186), (Y + 192, Y + 218)]):
        mb += fx(X + 13, y0, y1, 86, 90, "#FFF9F1")
        mb += fx(X + 13, y0, y1 - 14, 74, 78, "#8FA8A1")
    mb += fx(X + 13, Y + 84, Y + 96, 62, 70, MATCHA)
    pieces.append(("f-menu", mb))
    shelf = box(X + 70, Y + 12, 70, 170, 18, 6, "milk")
    for i, cx in enumerate([92, 122, 152, 182, 212]):
        shelf += cyl(X + cx, Y + 21, 76, 8, 20, "paper" if i % 2 else "milk")
    pieces.append(("f-shelf", shelf))
    counter = box(X + 40, Y + 222, 0, 212, 42, 60, "matcha")
    counter += fy(Y + 264.5, X + 40, X + 252, 34, 40, "#FFF9F1")
    counter += box(X + 34, Y + 216, 60, 224, 54, 7, "plaster")
    pieces.append(("f-counter", counter))
    items = box(X + 66, Y + 228, 67, 40, 30, 16, "inkm") + box(X + 70, Y + 230, 83, 22, 20, 12, "slate")
    items += cyl(X + 206, Y + 242, 67, 10, 28, "milk") + disc(X + 206, Y + 242, 95, 10, "#FFFFFF")
    items += cyl(X + 228, Y + 244, 67, 9, 22, "paper")
    pieces.append(("f-items", items))
    stools = cyl(X + 92, Y + 288, 0, 13, 36, "milkdk") + cyl(X + 212, Y + 288, 0, 13, 36, "milkdk")
    pieces.append(("f-stools", stools))
    return pieces


def room_back():
    X, Y = ORIG["back"]
    floor = box(X, Y, -18, ROOM, ROOM, 18, "matcha")
    for i in range(6):
        for j in range(6):
            if (i + j) % 2 == 0:
                floor += fz(0, X + i * 50, X + i * 50 + 50, Y + j * 50, Y + j * 50 + 50, "#9DCC9A")
    inner = walls(X, Y)
    inner += fy(Y + 12.5, X + 40, X + 120, 66, 100, "#E7D4BD")  # recessed niche on the back wall
    inner += box(X + 12, Y + 40, 0, 52, 232, 64, "milk")
    inner += box(X + 10, Y + 36, 64, 58, 240, 6, "plaster")
    for cy_ in (78, 146, 214):
        inner += cyl(X + 38, Y + cy_, 70, 17, 50, "slate") + cyl(X + 38, Y + cy_, 120, 11, 7, "inkm")
    inner += box(X + 128, Y + 12, 0, 68, 50, 84, "slate") + box(X + 140, Y + 26, 84, 44, 30, 18, "inkm")
    inner += box(X + 212, Y + 12, 0, 78, 56, 112, "plaster") + fy(Y + 68.5, X + 250, X + 252, 10, 104, "#DEC7AC")
    inner += cyl(X + 92, Y + 252, 0, 22, 40, "slate") + disc(X + 92, Y + 252, 40.5, 17, INK)
    inner += box(X + 150, Y + 200, 0, 112, 62, 58, "milk") + box(X + 146, Y + 196, 58, 120, 70, 6, "plaster")
    for cx in (176, 204, 232):
        inner += cyl(X + cx, Y + 222, 64, 10, 26, "milk") + disc(X + cx, Y + 222, 90.5, 10, "#FFFFFF")
    inner += cyl(X + 246, Y + 248, 64, 8, 32, "slate")
    lid = box(X - 4, Y - 4, 0, 308, 308, 208, "plaster")
    lid += fy(Y + 304.5, X + 36, X + 176, 62, 150, "#4E6A65")  # shop window
    lid += fy(Y + 305, X + 104, X + 108, 62, 150, "#FFF9F1")
    lid += fy(Y + 305, X + 36, X + 176, 104, 108, "#FFF9F1")
    for k in range(7):  # striped awning
        x0 = X + 30 + k * 22
        lid += fy(Y + 305.5, x0, x0 + 22, 152, 178, MATCHA if k % 2 == 0 else "#FFF9F1")
    lid += fx(X + 304.5, Y + 150, Y + 224, 0, 132, "#A8835F")  # door
    lid += fx(X + 305, Y + 160, Y + 166, 60, 72, INK)
    lid += box(X - 12, Y - 12, 208, 324, 324, 14, "matcha")
    return [("b-floor", floor), ("b-inner", inner), ("b-lid", lid)]


def room_db():
    X, Y = ORIG["db"]
    rnd = LCG(7)
    pieces = [("d-floor", box(X, Y, -18, ROOM, ROOM, 18, "floordb")), ("d-wallr", box(X, Y, 0, ROOM, 12, 110, "plaster")),
              ("d-walll", box(X, Y + 12, 0, 12, ROOM - 12, 110, "plaster"))]
    # shelf along the back-right wall (books on its +y face), then along the left-back wall (+x face)
    sr = box(X + 12, Y + 12, 0, 274, 38, 104, "milkdk")
    for z0 in (6, 40, 74):
        xx = X + 22
        while xx < X + 278:
            w = 8 + rnd() * 9
            h = 18 + rnd() * 9
            sr += fy(Y + 50.5, xx, min(xx + w, X + 280), z0, z0 + h, BOOKS[int(rnd() * len(BOOKS))])
            xx += w + 1.5
    pieces.append(("d-shelfr", sr))
    sl = box(X + 12, Y + 50, 0, 38, 236, 104, "milkdk")
    for z0 in (6, 40, 74):
        yy = Y + 56
        while yy < Y + 280:
            w = 8 + rnd() * 9
            h = 18 + rnd() * 9
            sl += fx(X + 50.5, yy, min(yy + w, Y + 282), z0, z0 + h, BOOKS[int(rnd() * len(BOOKS))])
            yy += w + 1.5
    pieces.append(("d-shelfl", sl))
    desk = box(X + 130, Y + 200, 0, 116, 64, 46, "milk") + box(X + 126, Y + 196, 46, 124, 72, 6, "milkdk")
    pieces.append(("d-desk", desk))
    led = fz(52.5, X + 150, X + 186, Y + 212, Y + 254, "#FFFFFF") + fz(52.5, X + 188, X + 224, Y + 212, Y + 254, "#F4F1EA")
    for k in range(5):
        yy = Y + 218 + k * 7
        led += fz(53, X + 155, X + 181, yy, yy + 2, "#8FA8A1") + fz(53, X + 193, X + 219, yy, yy + 2, "#8FA8A1")
    led += fz(52.8, X + 186, X + 188, Y + 212, Y + 254, INK)
    led += box(X + 230, Y + 214, 52, 4, 30, 3, "inkm")
    pieces.append(("d-ledger", led))
    cab = box(X + 236, Y + 70, 0, 50, 70, 74, "slate")
    for z0 in (10, 34, 58):
        cab += fx(X + 286.5, Y + 92, Y + 118, z0 + 8, z0 + 12, INK)
    pieces.append(("d-cab", cab))
    return pieces


def room_store():
    X, Y = ORIG["store"]
    floor = box(X, Y, -18, ROOM, ROOM, 18, "concrete")
    for k in (100, 200):
        floor += fz(0, X, X + ROOM, Y + k - 1, Y + k + 1, "#D9D2C6") + fz(0, X + k - 1, X + k + 1, Y, Y + ROOM, "#D9D2C6")
    def carton(x, y, z, w, d, h):
        s = box(X + x, Y + y, z, w, d, h, "milk")
        return s + fz(z + h + 0.4, X + x, X + x + w, Y + y + d / 2 - 4, Y + y + d / 2 + 4, "#F1E1CE")

    crate = box(X + 196, Y + 168, 0, 76, 76, 38, "milkdk") + fz(38.4, X + 202, X + 266, Y + 174, Y + 238, "#6E5139")
    for i in range(6):
        for j in range(6):
            crate += disc(X + 208 + i * 10.4, Y + 180 + j * 10.4, 38.8, 4.2, INK)
    # a stockroom is built by stacking: every carton is its own piece and drops in
    return [
        ("s-floor", floor),
        ("s-wallr", box(X, Y, 0, ROOM, 12, 110, "plaster")),
        ("s-walll", box(X, Y + 12, 0, 12, ROOM - 12, 110, "plaster")),
        ("s-c1", carton(16, 20, 0, 64, 64, 58)),
        ("s-c2", carton(20, 24, 58, 56, 56, 46)),
        ("s-c4", carton(96, 16, 0, 70, 56, 62)),
        ("s-c5", carton(176, 16, 0, 60, 56, 48)),
        ("s-c6", carton(182, 22, 48, 48, 44, 40)),
        ("s-c3", carton(16, 96, 0, 64, 60, 52)),
        ("s-sacks", cyl(X + 52, Y + 200, 0, 20, 42, "paper") + disc(X + 52, Y + 200, 42.5, 8, MILK)
         + cyl(X + 82, Y + 246, 0, 18, 36, "paper") + disc(X + 82, Y + 246, 36.5, 7, MILK)),
        ("s-crate", crate),
    ]


# ---------------------------------------------------------------- rail route
def rp(x, y):
    return P(x, y, RZ)


A0, A1, A2, A3, A4 = (150, 1050), (150, 150), (490, 150), (490, 490), (900, 490)
# title stretch: horizontal on screen = iso diagonal (+1, -1); length set from the title camera below


def seg_len(a, b):
    pa, pb = rp(*a), rp(*b)
    return math.hypot(pb[0] - pa[0], pb[1] - pa[1])


# ---------------------------------------------------------------- camera
def cam(k, wx, wy, sx, sy):
    return {"x": round(sx - k * wx, 2), "y": round(sy - k * wy, 2), "scale": k}


PHONE = {"x": -1240, "y": -60, "w": 460, "h": 920}
PCX = PHONE["x"] + PHONE["w"] / 2
CAMS = {
    "phone": cam(1.0, PCX, PHONE["y"], 720, 60),
    "front": cam(1.32, -300, 262, 1190, 590),
    "back": cam(0.98, -80, -60, 1100, 545),
    "db": cam(1.0, 294, 270, 1100, 560),
    "store": cam(1.0, 0, 274, 960, 520),
}
# act-1 push-ins: scale about a fixed screen point (the button, then the printed ticket)


def push(c, k2, sx, sy):
    k1 = c["scale"]
    wx, wy = (sx - c["x"]) / k1, (sy - c["y"]) / k1
    return cam(k2, wx, wy, sx, sy)


CAMS["phone2"] = push(CAMS["phone"], 1.03, 760, 830)
CAMS["phone3"] = push(CAMS["phone2"], 1.075, 740, 640)

# title framing: model on the left, title on the right; the rail's horizontal run is the rule
KT = 0.6
CAMS["title"] = cam(KT, 0, 274, 478, 548)
YR = CAMS["title"]["y"] + KT * rp(*A4)[1]  # screen y of the title rail
TITLE_X = 892
RAIL_END_SX = 1800
END_WX = (RAIL_END_SX - CAMS["title"]["x"]) / KT
tlen = (END_WX - rp(*A4)[0]) / (2 * C)
A5 = (A4[0] + tlen, A4[1] - tlen)
ROUTE = [A0, A1, A2, A3, A4, A5]
CUM = [0.0]
for a, b in zip(ROUTE, ROUTE[1:]):
    CUM.append(CUM[-1] + seg_len(a, b))
D = {"S0": 0.0, "S1": A0[1] - 470, "S2": CUM[1], "S3": CUM[2], "S4": CUM[3], "A4": CUM[4]}
XD_END_SX = 1736
D["S5"] = D["A4"] + (XD_END_SX - CAMS["title"]["x"]) / KT - rp(*A4)[0]

# ---------------------------------------------------------------- timing (seconds)
T = {
    "tap": 1.5,
    "iris": 4.35,
    "hop": 6.3,
    "b1": 6.45, "b2": 7.95, "b3": 9.55, "b4": 10.8,
    "pull": 12.55, "ride5": 13.3, "ride5_end": 15.2,
    "hold": 18.8,
}


def ride_time(d):
    """Inverse of the sine.inOut title ride: time 小單 reaches route distance d."""
    d0, d1 = D["S4"], D["S5"]
    e = min(max((d - d0) / (d1 - d0), 0.0), 1.0)
    u = math.acos(1 - 2 * e) / math.pi
    return T["ride5"] + u * (T["ride5_end"] - T["ride5"])


def d_at_screen_x(sx):
    return D["A4"] + (sx - CAMS["title"]["x"]) / KT - rp(*A4)[0]


# ---------------------------------------------------------------- labels (world space)
LBL_FS = 60
LABELS = {
    # id: text, text top-left (world), anchor on the room (world iso point)
    "front": ("前端", (-740, 108), (0, 490, 110)),
    "back": ("後端", (-430, -160), (20, 150, 110)),
    "db": ("資料庫", (560, 10), (560, 6, 110)),
    "store": ("儲存空間", (330, 560), (600, 520, 0)),
}


def label_svg(key, text, tl_, anchor):
    w = LBL_FS * len(text)
    x0, y0 = tl_
    uy = y0 + LBL_FS + 14
    ax, ay = P(*anchor)
    # leader runs from the anchor dot to the underline end nearer it; the underline then draws away
    near_right = abs(ax - (x0 + w)) < abs(ax - x0)
    ex, fx_ = (x0 + w + 6, x0 - 6) if near_right else (x0 - 6, x0 + w + 6)
    dash = 'pathLength="100" style="stroke-dasharray:100 130;stroke-dashoffset:115"'
    return (
        f'<g id="lg-{key}" style="opacity:0">'
        f'<line id="lu-{key}" x1="{f(ex)}" y1="{f(uy)}" x2="{f(fx_)}" y2="{f(uy)}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round" {dash}/>'
        f'<line id="ll-{key}" x1="{f(ax)}" y1="{f(ay)}" x2="{f(ex)}" y2="{f(uy)}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round" {dash}/>'
        f'<circle id="lc-{key}" cx="{f(ax)}" cy="{f(ay)}" r="8" fill="{INK}" stroke="#FFFFFF" stroke-width="3"/>'
        "</g>"
    )


def label_html(key, text, tl_):
    x0, y0 = tl_
    chars = "".join(f'<span class="lch">{ch}</span>' for ch in text)
    return f'<div class="lbl" id="lt-{key}" data-layout-allow-overflow style="left:{x0}px;top:{y0}px;">{chars}</div>'


# ---------------------------------------------------------------- 小單 (the order-ticket character)
def xiaodan_svg():
    teeth, w, top, bot = 6, 68, 16, 106
    zig = []
    for i in range(teeth + 1):
        xx = w / 2 - i * (w / teeth)
        zig.append(f"L{f(xx)},{f(bot if i % 2 == 0 else bot - 8)}")
    body = (f'M{-w/2+7},{top} L{w/2-7},{top} Q{w/2},{top} {w/2},{top+7} L{w/2},{bot} '
            + " ".join(zig) + f" L{-w/2},{top+7} Q{-w/2},{top} {-w/2+7},{top} Z")
    return f"""<svg id="xd-svg" width="120" height="130" viewBox="-60 -14 120 130" style="position:absolute;left:-60px;top:-14px;overflow:visible">
  <g id="xd-hg" style="opacity:0"><line x1="0" y1="0" x2="0" y2="{top+1}" stroke="{INK}" stroke-width="4.5"/>
    <circle cx="0" cy="0" r="8.5" fill="{INK}"/><circle cx="0" cy="0" r="3.4" fill="#FFF9F1"/></g>
  <path d="{body}" fill="{TANG}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>
  <rect x="{-w/2+1.8}" y="{top+1.8}" width="{w-3.6}" height="11" fill="#E8592E"/>
  <g id="xd-eyes"><ellipse id="xd-el" cx="-12" cy="52" rx="4.8" ry="7" fill="{INK}"/>
    <ellipse id="xd-er" cx="12" cy="52" rx="4.8" ry="7" fill="{INK}"/></g>
  <rect x="-20" y="72" width="40" height="5" rx="2.5" fill="#FFF3EC"/>
  <rect x="-20" y="83" width="26" height="5" rx="2.5" fill="#FFF3EC"/>
</svg>"""


# ---------------------------------------------------------------- counter cubes (screen space)
def counter_cubes():
    out = []
    for i in range(3):
        cx = 60 + i * 150
        # ground slot: a flat diamond, then the cube that drops into it
        sl = [(cx + dx, 120 + dy) for dx, dy in ((0, -30), (52, 0), (0, 30), (-52, 0))]
        out.append(poly(sl, "#D5E8E1"))
    for i in range(3):
        cx = 60 + i * 150

        def q(x, y, z, cx=cx):
            px, py = P(x, y, z)
            return (cx + px, 120 + py)

        t, l, r = MAT["milk"]
        h = 60
        g = (poly([q(-30, 30, 0), q(30, 30, 0), q(30, 30, h), q(-30, 30, h)], l)
             + poly([q(30, -30, 0), q(30, 30, 0), q(30, 30, h), q(30, -30, h)], r)
             + poly([q(-30, -30, h), q(30, -30, h), q(30, 30, h), q(-30, 30, h)], t))
        out.append(f'<g id="cube{i+1}" style="opacity:0">{g}</g>')
    return "".join(out)


# ---------------------------------------------------------------- phone UI (world space, HTML)
CUP_SVG = f"""<svg viewBox="0 0 200 290" width="190" height="276">
  <rect x="110" y="2" width="17" height="86" rx="4" transform="rotate(12 118 88)" fill="{MATCHA}" stroke="{INK}" stroke-width="3.5"/>
  <path d="M42 96 Q100 26 158 96 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M40 108 L160 108 L146 268 Q145 278 135 278 L65 278 Q55 278 54 268 Z" fill="#EBD6BE" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M42.6 132 L157.4 132 L146 268 Q145 276 135 276 L65 276 Q55 276 54 268 Z" fill="#DDBD98"/>
  <path d="M46 170 L154 170 L151 206 L49 206 Z" fill="{MATCHA}"/>
  <circle cx="100" cy="188" r="11" fill="#FFFFFF"/>
  <g fill="{INK}"><circle cx="72" cy="258" r="9.5"/><circle cx="93" cy="261" r="9.5"/><circle cx="114" cy="259" r="9.5"/><circle cx="134" cy="256" r="9.5"/>
    <circle cx="82" cy="241" r="9.5"/><circle cx="104" cy="243" r="9.5"/><circle cx="125" cy="240" r="9.5"/><circle cx="92" cy="225" r="9.5"/></g>
  <path d="M40 108 L160 108 L146 268 Q145 278 135 278 L65 278 Q55 278 54 268 Z" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
  <rect x="30" y="94" width="140" height="16" rx="8" fill="#FFFFFF" stroke="{INK}" stroke-width="3.5"/>
</svg>"""

LOGO_SVG = f"""<svg viewBox="0 0 52 52" width="52" height="52">
  <rect x="8" y="8" width="36" height="36" rx="12" fill="{TANG}"/>
  <path d="M17 22 Q26 13 35 22 Z" fill="#FFFFFF"/><rect x="15" y="22" width="22" height="4" rx="2" fill="#FFFFFF"/>
  <path d="M17 27 L35 27 L33 39 L19 39 Z" fill="#FFFFFF"/>
  <circle cx="23" cy="35" r="1.8" fill="{TANG}"/><circle cx="28" cy="35.5" r="1.8" fill="{TANG}"/>
</svg>"""


def phone_html():
    p = PHONE
    return f"""<div id="phone" data-layout-allow-overflow style="left:{p['x']}px;top:{p['y']}px;width:{p['w']}px;height:{p['h']}px;">
  <div id="ph-in">
  <div class="ph-body"></div>
  <div class="ph-screen">
    <svg class="ui" style="left:30px;top:24px" width="60" height="20" viewBox="0 0 60 20"><rect x="0" y="12" width="6" height="8" rx="2" fill="{INK}"/><rect x="10" y="8" width="6" height="12" rx="2" fill="{INK}"/><rect x="20" y="4" width="6" height="16" rx="2" fill="{INK}"/></svg>
    <svg class="ui" style="left:352px;top:24px" width="44" height="20" viewBox="0 0 44 20"><rect x="1.5" y="2" width="34" height="16" rx="5" fill="none" stroke="{INK}" stroke-width="2.5"/><rect x="5" y="5.5" width="22" height="9" rx="2.5" fill="{INK}"/><rect x="38" y="7" width="4" height="6" rx="2" fill="{INK}"/></svg>
    <div id="cart" class="ui" style="left:0;top:0;width:424px;height:884px;">
    <div class="ui" style="left:24px;top:76px">{LOGO_SVG}</div>
    <div class="ui brand" style="left:88px;top:72px">波波茶舖</div>
    <svg class="ui" style="left:350px;top:76px" width="52" height="56" viewBox="0 0 52 56"><path d="M8 18 L40 18 L37 50 L11 50 Z" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/><path d="M17 18 Q17 6 24 6 Q31 6 31 18" fill="none" stroke="{INK}" stroke-width="3.5"/><circle cx="40" cy="14" r="12" fill="{INK}"/></svg>
    <div class="ui badge" data-layout-ignore style="left:378px;top:78px">1</div>
    <div class="ui hero" style="left:24px;top:168px;"><div class="hero-cup">{CUP_SVG}</div></div>
    <div class="ui item" style="left:28px;top:576px">珍珠奶茶</div>
    <div class="ui qty" data-layout-ignore style="left:31px;top:646px">×1</div>
    <div class="ui price" style="right:28px;top:584px">$55</div>
    <div class="ui btn" id="btn" style="left:24px;top:716px"><span>送出訂單</span><i id="btn-pg"></i></div>
    <div id="tap" style="left:322px;top:736px"></div>
    </div>
    <div id="cf" data-layout-allow-occlusion>
      <svg id="cf-badge" class="ui" style="left:137px;top:150px" width="150" height="150" viewBox="0 0 150 150">
        <circle cx="75" cy="75" r="72" fill="{COBALT}"/>
        <path id="cf-check" d="M44 78 L66 100 L108 54" fill="none" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" pathLength="100" style="stroke-dasharray:100 130;stroke-dashoffset:115"/>
      </svg>
      <div id="cf-txt" class="ui">訂單成立</div>
      <div id="cf-slot" class="ui"></div>
    </div>
    <div class="ui notch"></div>
    <div class="ui home"></div>
  </div>
  </div>
</div>"""


# ---------------------------------------------------------------- title (screen space)
TITLE_START = 12.9
TT = {"tag_y": YR - 420, "l1_y": YR - 345, "l2_y": YR - 212, "sub_y": YR + 30, "fs": 96}
LINE1, LINE2 = "一個雲端產品，", "實際由什麼組成？"


def title_html():
    def line(idx, text, y):
        chars = "".join(f'<span class="tch" id="t{idx}-{i}">{ch}</span>' for i, ch in enumerate(text))
        return f'<div class="tline" id="tl{idx}" data-layout-allow-overflow style="left:{TITLE_X}px;top:{f(y)}px;">{chars}</div>'

    return (
        f'<div id="t-tag" style="left:{TITLE_X}px;top:{f(TT["tag_y"])}px;"><span>第 1 集</span></div>'
        + line(1, LINE1, TT["l1_y"]) + line(2, LINE2, TT["l2_y"])
        + f'<div id="t-sub" style="left:{TITLE_X + 3}px;top:{f(TT["sub_y"])}px;">雲端產品是怎麼跑起來的</div>'
    )


def title_char_times():
    out = []
    for idx, text in ((1, LINE1), (2, LINE2)):
        for i, _ in enumerate(text):
            cx = TITLE_X + (i + 0.5) * TT["fs"]
            out.append([f"#t{idx}-{i}", round(ride_time(d_at_screen_x(cx + 24)), 3)])
    tag_t = round(ride_time(d_at_screen_x(TITLE_X + 70)), 3)
    return out, tag_t


# ---------------------------------------------------------------- assemble
def rails_svg():
    def line(a, b, cls_id, extra=""):
        pa, pb = rp(*a), rp(*b)
        return (f'<line id="{cls_id}" x1="{f(pa[0])}" y1="{f(pa[1])}" x2="{f(pb[0])}" y2="{f(pb[1])}" '
                f'stroke="{RAIL}" stroke-width="9" stroke-linecap="round"{extra}/>')

    def strut(x, y, z0):
        a, b = P(x, y, z0), P(x, y, RZ)
        return (f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{RAIL}" stroke-width="5"/>'
                f'<circle cx="{f(a[0])}" cy="{f(a[1])}" r="5" fill="{RAIL}"/>')

    def pl(points):
        return " ".join(f"{f(rp(*p)[0])},{f(rp(*p)[1])}" for p in points)

    g = []
    pa0, pa1 = rp(*A0), rp(150, 640)
    l0 = math.hypot(pa1[0] - pa0[0], pa1[1] - pa0[1])
    g.append(f'<line id="rl-0" x1="{f(pa0[0])}" y1="{f(pa0[1])}" x2="{f(pa1[0])}" y2="{f(pa1[1])}" stroke="{RAIL}" '
             f'stroke-width="9" stroke-linecap="round" style="stroke-dasharray:{f(l0)} {f(l0+40)};stroke-dashoffset:{f(l0+12)}"/>')
    g.append(f'<g id="rl-1" style="opacity:0">{strut(150, 346, 110)}{line((150, 640), (150, 340), "rl-1l")}</g>')
    g.append(f'<g id="rl-2" style="opacity:0">{strut(292, 150, 0)}'
             f'<polyline points="{pl([(150, 340), (150, 150), (340, 150)])}" fill="none" stroke="{RAIL}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>')
    pbuf = rp(612, 150)
    g.append(f'<g id="rl-3" style="opacity:0">{strut(346, 150, 110)}'
             f'<polyline points="{pl([(340, 150), (612, 150)])}" fill="none" stroke="{RAIL}" stroke-width="9" stroke-linecap="round"/>'
             f'<polyline points="{pl([(490, 150), (490, 296)])}" fill="none" stroke="{RAIL}" stroke-width="9" stroke-linecap="round"/>'
             f'<rect x="{f(pbuf[0]-9)}" y="{f(pbuf[1]-13)}" width="18" height="26" rx="5" fill="{INK}"/></g>')
    g.append(f'<g id="rl-4" style="opacity:0">{strut(490, 346, 110)}'
             f'<polyline points="{pl([(490, 296), (490, 490), (640, 490)])}" fill="none" stroke="{RAIL}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>')
    pts5 = [(640, 490), A4, A5]
    l5 = seg_len(pts5[0], pts5[1]) + seg_len(pts5[1], pts5[2])
    pe = rp(*A5)
    g.append(f'<polyline id="rl-5" points="{pl(pts5)}" fill="none" stroke="{RAIL}" stroke-width="9" stroke-linecap="round" '
             f'stroke-linejoin="round" style="stroke-dasharray:{f(l5)} {f(l5+40)};stroke-dashoffset:{f(l5+12)}"/>')
    g.append(f'<circle id="rl-cap" cx="{f(pe[0])}" cy="{f(pe[1])}" r="11" fill="{INK}" style="opacity:0"/>')
    # the lit route (tangerine): revealed behind 小單 by dash offset
    g.append(f'<polyline id="lit" points="{pl(ROUTE)}" fill="none" stroke="{TANG}" stroke-width="10" '
             f'stroke-linecap="butt" stroke-linejoin="round" style="opacity:0"/>')
    # where the rail meets the phone
    g.append(f'<circle id="rl-dock" cx="{f(pa0[0])}" cy="{f(pa0[1])}" r="10" fill="{INK}" style="opacity:0"/>')
    return "".join(g), l0, l5


def build():
    rooms = room_back() + room_front() + room_db() + room_store()
    room_g = "".join(f'<g id="{pid}" style="opacity:0">{svg}</g>' for pid, svg in rooms)
    rails, l0, l5 = rails_svg()
    lbl_svg = "".join(label_svg(k, *v) for k, v in LABELS.items())
    lbl_html = "".join(label_html(k, v[0], v[1]) for k, v in LABELS.items())
    tchars, tag_t = title_char_times()

    slot_world = (PHONE["x"] + 18 + 212, PHONE["y"] + 18 + 604)
    data = {
        "route": [[round(v, 2) for v in rp(*p)] for p in ROUTE],
        "D": {k: round(v, 2) for k, v in D.items()},
        "cams": CAMS,
        "T": T,
        "l0": round(l0 + 12, 2), "l5": round(l5 + 12, 2),
        "slot": [round(v, 2) for v in slot_world],
        "tchars": tchars, "tagT": tag_t,
        "phoneExit": PHONE["h"] + 600,
    }

    wx0, wy0, ww, wh = -2000, -1300, 4900, 3000
    grid = (f'<defs><pattern id="iso" width="{f(2*60*C)}" height="60" patternUnits="userSpaceOnUse">'
            f'<circle cx="0" cy="0" r="2.6" fill="{GRID}"/><circle cx="{f(2*60*C)}" cy="0" r="2.6" fill="{GRID}"/>'
            f'<circle cx="{f(60*C)}" cy="30" r="2.6" fill="{GRID}"/><circle cx="0" cy="60" r="2.6" fill="{GRID}"/>'
            f'<circle cx="{f(2*60*C)}" cy="60" r="2.6" fill="{GRID}"/></pattern></defs>'
            f'<rect x="{wx0}" y="{wy0}" width="{ww}" height="{wh}" fill="url(#iso)"/>')

    t0, t_end = TITLE_START, 20.0
    tdata = {"tchars": [[sel, round(t - t0, 3)] for sel, t in tchars], "tagT": round(tag_t - t0, 3),
             "subT": round(T["ride5_end"] - 0.1 - t0, 3)}
    beats = [("tap", 1.3, 0.6), ("confirm", 4.9, 0.6), ("frontend", 7.2, 0.6), ("backend", 9.2, 0.6),
             ("database", 10.6, 0.6), ("storage", 11.7, 0.6), ("title", 15.2, 0.6), ("end-hold", 18.8, 1.2)]
    beat_html = "".join(
        f'      <div id="beat-{n}" class="clip beat" data-start="{a}" data-duration="{d}" data-beat="{n}"'
        f'{" data-hold" if n == "end-hold" else ""} data-track-index="{5 + i // 3}"></div>\n'
        for i, (n, a, d) in enumerate(beats))
    rep = {
        "%%WX%%": str(wx0), "%%WY%%": str(wy0), "%%WW%%": str(ww), "%%WH%%": str(wh),
        "%%GRID%%": grid, "%%ROOMS%%": room_g, "%%RAILS%%": rails,
        "%%LBLSVG%%": lbl_svg, "%%LBLHTML%%": lbl_html,
        "%%PHONE%%": phone_html(), "%%XD%%": xiaodan_svg(), "%%CUBES%%": counter_cubes(),
        "%%TITLE%%": title_html(), "%%DATA%%": json.dumps(data, ensure_ascii=False),
        "%%TDATA%%": json.dumps(tdata, ensure_ascii=False), "%%BEATS%%": beat_html,
        "%%TSTART%%": str(t0), "%%TDUR%%": str(round(t_end - t0, 3)),
        "%%CANVAS%%": CANVAS, "%%INK%%": INK, "%%TANG%%": TANG, "%%COBALT%%": COBALT,
        "%%LBLFS%%": str(LBL_FS), "%%TFS%%": str(TT["fs"]),
    }
    (ROOT / "compositions").mkdir(exist_ok=True)
    outs = {"index": ROOT / "index.html", "world": ROOT / "compositions" / "world.html",
            "counter": ROOT / "compositions" / "counter.html", "title": ROOT / "compositions" / "title.html"}
    alltext = ""
    for name, path in outs.items():
        html = (HERE / f"{name}.tpl.html").read_text()
        for k, v in rep.items():
            html = html.replace(k, v)
        assert "%%" not in html, (name, html[html.index("%%"):html.index("%%") + 30])
        path.write_text(html)
        alltext += html

    # glyphs actually on screen (for the font subset)
    import re
    body = re.sub(r"<script.*?</script>|<style.*?</style>|<title>.*?</title>|<!--.*?-->", "", alltext, flags=re.S)
    text = re.sub(r"<[^>]+>", "", body)
    chars = set(ch for ch in text if not ch.isspace()) | set(" 0123456789$×")
    (HERE / "chars.txt").write_text("".join(sorted(chars)))
    print("wrote 4 files;", len(chars), "glyphs;", "YR", round(YR, 1), "S5", round(D["S5"], 1))


if __name__ == "__main__":
    build()
