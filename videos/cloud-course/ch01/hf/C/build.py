"""ch01 group C (S08–S10, film frames 5177–8844): writes index.html and compositions/s08, s09, s10a, s10b.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch01 C

Never edit the generated HTML: change this file (or groupc.js beside it) and rebuild. Every frame
is scene-local and comes from cues.json (CUE.bNN / sc.cue) or the narration's character times
(sc.word); the F tables below are those frames with named offsets, computed here so the sound
events use the very same numbers. groupc.js (the demonstration map and this group's one-off props)
is copied to assets/bobo/ with the geometry prepended and loaded by index.html after the library.

World: one map for S08, S09 and the S10 teaser (phone left, 後端 centre, 資料庫 and 儲存空間 on
the right). S09 rebuilds S08's finished map at frame 0, so S08's last frame is S09's first.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import framing  # noqa: E402  (group C framing audit, beside this file)

G = hfkit.Group("ch01", "C")
S8, S9, S10 = G.scene("S08"), G.scene("S09"), G.scene("S10")

SHOP = "Vortex 茶鋪"   # the shop (TREATMENT ## Brand); the board idles on it

# ------------------------------------------------------------------ geometry (world px)
PH = {"x": 60, "y": 220, "h": 1080}
YO, YR, YB, XL = 1030, 1190, 560, 520            # order line out, return track, photo line; lines start inside the phone
XBE, XDB, XST = 1150, 1950, 1950                 # 後端, 資料庫 (order line), 儲存空間 (photo line)
OUT = [[XL, YO], [XDB, YO]]
RET = [[XBE, YO], [XBE - 160, YR], [XL, YR]]
BLUE = [[XL, YB], [XST, YB]]
STEPS = [[790, YO], [990, YO], [1440, YO], [1810, YO], [1015, 1165], [790, YR]]   # ⑤ on the reply's diagonal
DAN_H, LIFT = 180, 12                            # 小單 stands on a line: feet = line y − half its width
WIDE = {"cx": 1168, "cy": 745, "z": 0.82}         # the whole map
GEO = {
    "ph": PH, "yO": YO, "yR": YR, "yB": YB, "xBE": XBE, "xDB": XDB, "xST": XST,
    "OUT": OUT, "RET": RET, "BLUE": BLUE, "FUT": [[XL, YB], [2100, YB]],
    "steps": STEPS, "stepSize": 112, "sign": 64, "pic": 360, "stoPicDy": -126,
    "fe": {"nx": 577, "ny": 688, "x": 611, "y": 640},
    "board": {"x": 1044, "y": 160, "g": 76}, "dial": {"x": 540, "y": 150},
    "card": {"x": 1700, "y": 1280, "size": 150, "rot": -14, "tagX": 1480, "tagY": 1200, "tagSize": 56},
    "a12": {"x": 720, "y": 548, "size": 64, "post": 40},
    "shop": "Vortex 茶鋪",
    "futures": [{"x0": -900, "y0": -500, "x1": 3300, "y1": 1800, "seed": 31, "n": 24},
                {"x0": -4600, "y0": -300, "x1": 3400, "y1": 4200, "seed": 47, "n": 34}],
}


def trap(u, a=0.25):
    u = max(0.0, min(1.0, u))
    v = 1 / (1 - a)
    if u < a:
        return v * u * u / (2 * a)
    if u <= 1 - a:
        return v * (a / 2 + (u - a))
    return 1 - v * (1 - u) * (1 - u) / (2 * a)


def ret_s(x):
    """Arc length on the return track (45° bend, r 60) of a point on its flat run."""
    tt = 60 * math.tan(math.pi / 8)
    return (math.hypot(160, 160) - tt) + 60 * math.pi / 4 + ((XBE - 160 - tt) - x)


def passes(f0, f1, s0, s1, s):
    """Frame at which a trapezoid ride from s0 to s1 over [f0, f1] passes s."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if (s0 + (s1 - s0) * trap(mid) - s) * (1 if s1 > s0 else -1) < 0:
            lo = mid
        else:
            hi = mid
    return round(f0 + (f1 - f0) * lo)


def so(x):
    return x - XL  # arc length on the straight order line


def js(name, obj):
    return f"const {name} = " + json.dumps(obj, ensure_ascii=False) + ";\n"


def sub(src, table):
    for k, v in table.items():
        src = src.replace(k, str(v))
    return src



# ------------------------------------------------------------------ the ledger inside 資料庫 (same register as group B's S05)
LEDGER_HEAD = ["誰", "門市", "品項", "金額"]
LEDGER_ROW = ["小安", "信義店", "珍珠奶茶", "$55"]


def ledger_html(cid, scale):
    """Ring binding, milk-tea header band, nine handwritten rows, then 小單's row (id <cid>-me, cells <cid>-c0..3)
    and the ruled empty page; drawn at 1192 × 692 and scaled into the panel."""
    import random
    INK, INK2, RULE, CANVAS, MILK, MAT, ORDER = "#111827", "#4B5563", "#E5E7EB", "#FAFAF7", "#C9A27E", "#7FB77E", "#FF6B3D"
    W_, H_ = 1192, 692
    cols = [(70, 250), (250, 520), (520, 860), (860, 1110)]
    hy0, hy1, row0, rowh, me0, me1 = 80, 146, 146, 32, 434, 512
    st = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
    g = f'<g {st}><rect x="2" y="2" width="{W_ - 4}" height="{H_ - 4}" rx="16" fill="#FFFFFF"/>'
    g += f'<rect x="0" y="0" width="{W_}" height="58" rx="14" fill="{INK}" stroke="none"/>'
    g += "".join(f'<rect x="{60 + i * 120}" y="20" width="44" height="18" rx="9" fill="{CANVAS}" stroke="none"/>' for i in range(10))
    g += f'<path d="M40 {hy0} V{H_ - 4}" stroke="{MILK}" stroke-width="4" fill="none"/>'
    g += "".join(f'<path d="M30 {y} H{W_ - 30}" stroke="{RULE}" stroke-width="3" fill="none"/>' for y in range(560, H_ - 8, 44))
    g += f'<rect x="30" y="{hy0}" width="{W_ - 60}" height="{hy1 - hy0}" fill="{MILK}"/>'
    g += "".join(f'<path d="M{x1} {hy1} V{me0}" stroke="{RULE}" stroke-width="3" fill="none"/>' for (_, x1) in cols[:-1])
    for i in range(9):
        y = row0 + i * rowh
        g += f'<path d="M30 {y + rowh} H{W_ - 30}" stroke="{RULE}" stroke-width="3" fill="none"/>'
        r = random.Random(i * 7 + 3)
        for (x0, x1) in cols:
            L = (x1 - x0 - 50) * r.uniform(0.45, 0.9)
            g += f'<path d="M{x0 + 22} {y + rowh / 2} H{x0 + 22 + L:.0f}" stroke="{INK2}" stroke-width="8" stroke-linecap="round"/>'
    g += f'<path d="M1150 58 V330 L1136 314 L1122 330 V58" fill="{MAT}"/></g>'
    txt = "position:absolute;white-space:nowrap;line-height:1;color:#111827;font-weight:900"
    h = f'<svg width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}" style="position:absolute;left:0;top:0">{g}</svg>'
    for t, (x0, _) in zip(LEDGER_HEAD, cols):
        h += f'<div style="{txt};left:{x0 + 22}px;top:{(hy0 + hy1) / 2 - 27}px;font-size:54px">{t}</div>'
    h += (f'<div id="{cid}-me" style="position:absolute;left:30px;top:{me0}px;width:{W_ - 60}px;height:{me1 - me0}px;'
          f'border:4px solid {INK};border-radius:10px;background:#FFFFFF;overflow:hidden">'
          f'<i style="position:absolute;left:0;top:0;width:16px;height:100%;background:{ORDER}"></i>')
    for i, (t, (x0, _)) in enumerate(zip(LEDGER_ROW, cols)):
        h += f'<div id="{cid}-c{i}" style="{txt};font-weight:700;left:{x0 - 30 + 22}px;top:{(me1 - me0) / 2 - 30}px;font-size:54px">{t}</div>'
    h += "</div>"
    return (f'<div style="position:absolute;left:0;top:0;width:{W_}px;height:{H_}px;transform:scale({scale});transform-origin:0 0">'
            f'{h}</div>')

# ------------------------------------------------------------------ S08 示範：跟著一張訂單走
c, w = S8.cue, S8.word
L_OUT = XDB - XL
R_END = ret_s(670)
F8 = dict(
    outD1=12, retD1=14, popDB=6, popST=10, feIn=14, demo=30, boardIn=18, settle=44,
    dialIn=c(1), slow=w("慢"), dialOff=w("慢") + 30,
    cardPop=c(2) - 14, cardFly0=c(2) - 10, cardPark=c(2), cardTag=w("付款"),
    s1=c(3), tap=w("送出"), spin0=w("送出") + 4, push0=w("送出") + 4, wrap0=c(4) - 14, wrapMid=c(4) - 7, wrap1=c(4), req=w("請求"),
    lead0=c(5) - 9, ride0=c(5), ride1=c(6) - 7, pan0=c(5) + 5, pan1=c(6) - 5,
    s2=c(6), atBE=w("後端", 6), card2=w("檢查"), r1=w("你是誰"), t1=w("誰"), r2=w("這家店"), t2=w("開"), cardOut=c(7) - 12,
    s3=c(7), cam3a=c(7) - 18, cam3b=c(8) - 19,
    q0=c(8), q1=w("查", 8), qSwap=w("飲料", 8), back0=w("現在", 8), back1=w("價錢", 8) + 12,
    s9=c(9), sum=w("總金額"),
    s4=c(10), fOut=c(10) + 19, ride4a=w("後端", 10) - 10, ride4b=w("訂單", 10), cam4a=c(10) + 9, cam4b=w("寫進") - 6,
    open=w("寫進"), rowEnd=c(11) - 2, stamp=w("才算數"), close=c(12) - 8, whip0=w("才算數") + 10, whip1=c(12) + 2,
    s5=c(12), rideBk0=c(12) - 11, rideBk1=w("後端", 12), placard=w("成功"), home0=w("成功") + 9, home1=c(13) - 13,
    cam6a=c(13) - 25, cam6b=c(13) + 3, s6=c(13), slide0=w("畫面") - 13, slide1=w("畫面") + 11,
    ok=w("訂單成立"), ok2=w("單成立"), ok3=w("成立"), ok4=w("立"),
    rp=c(14), pull0=c(14) - 24, hop0=c(14) - 20, hop1=c(14) - 4, three=c(14) + 90,  # the counter is a true clock: 3.0 s after 0.0
    after0=c(14) + 94, dialOut=c(14) + 104, idle=c(16) - 8, s15=c(15), photo=w("照片", 15), menu=w("照片", 15) - 4,
    s16=c(16), s17=c(17), s18=c(18), take=w("拿圖"), s19=c(19), sigh=w("麻煩"), beEnd=w("後端", 19), cardAway=c(3) + 18,   # shown parked with 下一集, then put away before the first push
)
# the replay at real speed: 小單 runs the loop ① → 資料庫 → back to 後端 → home inside 「六個步驟，來回一趟，三」
la, lb, lc = so(1900) - so(670), so(1900) - so(XBE), R_END
span = F8["three"] - F8["rp"]
fa = F8["rp"] + round(span * la / (la + lb + lc))
fb = fa + round(span * lb / (la + lb + lc))
F8.update(legA=fa, legB=fb)
FIRE = [passes(F8["rp"], fa, so(670), so(1900), so(x)) for x in [p[0] for p in STEPS[:4]]]
RS5 = math.hypot(XBE - STEPS[4][0], STEPS[4][1] - YO)   # arc length of ⑤ along the return (on its straight diagonal)
FIRE += [passes(fb, F8["three"], 0, R_END, RS5), F8["three"]]
F8["fire"] = FIRE
F8["count"] = [F8["rp"] + 15 * k for k in range(1, 7)]  # 0.5 … 3.0 s: a true clock, one step every 0.5 s
F8["zero"] = [F8["rp"] - 10 + 2 * k for k in range(4)]

P8 = {
    "WIDE": WIDE,
    "dan": [670, YO - LIFT], "danR": [670, YR - LIFT], "danBE": XBE, "danDB": 1560, "h": DAN_H,
    "sO": {"dan": so(670), "be": so(XBE), "db": so(1560), "lead": 150, "out0": so(1350), "far": so(1900), "L": L_OUT},
    "sR": R_END, "rule": {"x": 1350, "y": 735, "w": 480, "h": 236},
    "panel": {"x": 1650, "y": 625, "w": 600, "h": 350}, "dbTitle": [-282, -485], "dbTitleK": 0.6875, "formula": [XBE, 690],
    "cardFrom": [-1300, -440], "placardDy": -(DAN_H + 34), "slideX": -400, "phoneEdge": 577, "steps": STEPS,
}
# framings (world camera centre + zoom); each was chosen so every plate, badge, sign and the parked
# card is fully in or fully out (framing.audit below walks every frame and fails the build otherwise)
CAMS8 = {
    "cam0": {"cx": 782, "cy": 750, "z": 1.08}, "pushPhone": {"cx": 668, "cy": 830, "z": 1.2},
    "two": {"cx": 1730, "cy": 885, "z": 1.09},
    "ledger": {"cx": 1860, "cy": 872.5, "z": 1.9}, "back": {"cx": 780, "cy": 960, "z": 1.0},
    "home": {"cx": 735, "cy": 705, "z": 0.95},
}
F8 = {k: (v if not isinstance(v, float) else round(v)) for k, v in F8.items()}
CAM8 = [("cut", 0, CAMS8["cam0"]), ("move", 0, F8["settle"], WIDE, "out3"),
        ("move", F8["wrap1"] - 20, F8["wrap1"], CAMS8["pushPhone"]),
        ("move", F8["ride0"] + 17, F8["ride0"] + 35, CAMS8["two"], "inOut2", True),   # a quick pan catches 小單 up
        ("move", F8["cam4b"] - 10, F8["cam4b"], CAMS8["ledger"], "out3"),
        ("move", F8["whip0"] + 10, F8["whip1"] - 6, CAMS8["back"], "inOut2", True),
        ("move", F8["cam6b"] - 18, F8["cam6b"] - 2, CAMS8["home"]),
        ("move", F8["rp"] - 18, F8["rp"], WIDE),
        ("punch", F8["three"], 1.03, 4),
        ("move", F8["three"] + 2, F8["s15"], CAMS8["home"], "out3"),   # settles on 「飲料的照片呢」
        ("move", F8["s18"] - 14, F8["s18"], WIDE)]   # whole map before the blue path shoots across
S08 = js("F", F8) + js("P", P8) + js("CAMS", CAM8) + "const SHOP = " + json.dumps(SHOP) + ";\n" + "const LEDGER = " + json.dumps(ledger_html("s08-lg", 0.5)) + ";\n" + r"""
// ---- frame 0 is a hard cut into the map already assembling; the camera settles back to the whole map
const M = S.cMap({assemble: true, tagA12: true, orderNo: "訂單編號 A0421"});
const OUT = M.OUT, RET = M.RET, BLUE = M.BLUE, ph = M.ph, be = M.be, db = M.db, sto = M.sto, st = M.steps;
const D = S.dan({x: P.dan[0], y: P.dan[1], h: P.h, pose: "curious", seed: 8});
S.cCams(CAMS);
M.OUTD.draw(0, F.outD1, {s0: P.sO.out0}); M.RETD.draw(0, F.retD1, {s0: 200});
be.show(0); db.pop(F.popDB); sto.pop(F.popST);
M.feNode.in(F.feIn - 8, "pop"); M.fe.in(F.feIn, "flip"); S.demo().in(F.demo, "flip"); M.board.in(F.boardIn, "top", {dist: 900});
D.look(0, 8, -2, 6).look(F.popDB, 6, 0, 6);
const bePose = S.cPose(be.pic, {keys: [[F.s18 + 9, {sy: 1.12, sx: 0.97, r: -5}, {dur: 9, ease: "out2"}], [F.s18 + 22, {sy: 1.12, sx: 0.97, r: 4}, {dur: 11}],
  [F.take + 12, {sy: 1.1, r: -4}, {dur: 8}], [F.s19 + 6, {sy: 1.12, r: 0}, {dur: 7}], [F.sigh + 4, {sy: 1.16, sx: 0.96, r: 0}, {dur: 8}],
  [F.beEnd + 2, {sy: 0.84, sx: 1.08, r: 0}, {dur: 12, ease: "out2"}], [F.beEnd + 20, {sy: 0.93, sx: 1.04, r: 6, y: 6}, {dur: 16}]],
  jig: [[F.card2, F.t2 + 6, 1.6, 3.2], [F.s9, F.sum + 8, 2.2, 3.6], [F.fire[1] - 3, F.fire[1] + 9, 3, 4.5], [F.legB - 2, F.legB + 8, 2.4, 4.5]], breathe: {f0: F.beEnd + 20, amp: 0.016, period: 54}});

// b01 slow motion on: the dial lands, its pointer turns from 1× to 慢動作 on 慢; 小單 waits at the phone
const dial = S.cDial({x: window.BoboC_G.dial.x, y: window.BoboC_G.dial.y}).in(F.dialIn, "top", {dist: 700});
dial.turn(F.slow, "slow", 12).out(F.dialOff, "top", {dist: 700});   // retired after its beat
D.look(F.dialIn, 6, -4, 6).pose(F.slow, "waiting").look(F.slow + 2, 0, 0, 6);

// b02 先不管付款: the payment card is flicked to the wide frame's corner and gets the tag 下一集
S.init(M.card.el, {x: P.cardFrom[0], y: P.cardFrom[1], rotation: 0});
M.card.in(F.cardPop, "pop");
S.tween(M.card.el, F.cardFly0, F.cardPark, {x: P.cardFrom[0], y: P.cardFrom[1], rotation: 0}, {x: 0, y: 0, rotation: -14}, "power3.inOut");
M.cardTag.in(F.cardTag, "swing", {from: 55});
D.look(F.cardPop - 4, 8, -6, 5).look(F.cardFly0 + 2, 9, 2, 6).look(F.cardTag + 6, 0, 0, 6);

// b03 ① lands at the phone; 送出 is pressed and the button keeps spinning while the order is away
st[0].drop(F.s1);
const bp = ph.pt("menu.button");
S.finger({scale: 1.0, z: 9}).tap(F.tap, {x: bp.x + 80, y: bp.y + 24});
ph.press(F.tap, {page: "menu"}).spin(F.spin0, F.ok, "menu");
D.look(F.s1 - 2, 7, 0, 5).pose(F.tap - 8, "neutral").look(F.tap - 8, -8, 2, 5);

// b04 push toward the phone; 小單 hops and lands wrapped as the parcel 請求 (a bounce on 請求)
D.hop(F.wrap0, F.wrap1, {x: P.dan[0], y: P.dan[1]}, {peak: 90}).pose(F.wrapMid, "wrapped").look(F.wrapMid, 0, 0, 3);
D.hop(F.req - 7, F.req + 3, {x: P.dan[0], y: P.dan[1]}, {peak: 34});

// b05 小單 rides the network to 後端, laying the order line; the camera pans a beat behind
OUT.draw(F.lead0, F.ride0, {s0: 0, s1: P.sO.dan, ease: "inOut2"});
D.ride(F.ride0, F.ride1, OUT, P.sO.dan, P.sO.be, {lay: true});

// b06 ② at 後端: the parcel opens, 後端 lights, the rule card checks 你是誰 and 門市營業中
st[1].drop(F.s2);
D.hop(F.atBE - 14, F.atBE, {x: P.danBE, y: P.dan[1]}, {peak: 70}).pose(F.atBE - 7, "curious").look(F.atBE, 7, -6, 6);
be.light(F.atBE);
const rc = S.cRuleCard({x: P.rule.x, y: P.rule.y, w: P.rule.w, h: P.rule.h, rows: ["你是誰", "門市營業中"], size: 56, rowH: 96});
rc.in(F.card2, "flip").row(0, F.r1, F.t1).row(1, F.r2, F.t2).out(F.cardOut, "flip");
D.hop(F.t1 - 8, F.t1, {x: P.danBE, y: P.dan[1]}, {peak: 30}).hop(F.t2 - 8, F.t2, {x: P.danBE, y: P.dan[1]}, {peak: 30}).pose(F.t2, "happy");

// b07 ③ between 後端 and 資料庫; the camera opens to hold both stations
st[2].drop(F.s3);
D.pose(F.s3, "curious").look(F.q0, 8, -2, 6);

// b08 the price query rides to 資料庫 (laying that stretch) and $55 comes back
const qh = S.cHolder({z: 11});
const tag = Bobo.mk("div", "bb-abs", qh, {left: "-58px", top: "-58px", width: "116px", height: "116px"});
Bobo.svgBox(tag, Bobo.glyphSvg("pricetag"), "-32 -32 64 64", 116, 116, 0, 0);
const c55 = S.chip({text: "$55", kind: "outline", size: 60, parent: qh, anchor: "center"});
S.cTrack(qh, [{f0: F.q0, f1: F.q1, line: OUT, s0: P.sO.be, s1: P.sO.far - 40}, {f0: F.back0, f1: F.back1, line: OUT, s0: P.sO.far - 40, s1: P.sO.be + 40}], {dy: -84});
Bobo.arrive(S, tag, F.q0, "pop"); Bobo.leave(S, tag, F.qSwap - 1, "flip", {dur: 4});
c55.in(F.qSwap + 1, "pop").out(F.s9 - 2, "cut");
OUT.draw(F.q0, F.q1 + 2, {s0: P.sO.be, s1: P.sO.L});
db.light(F.q1 + 2);
S.init(db.pic, {transformOrigin: "50% 100%"});
S.tween(db.pic, F.q1 + 2, F.q1 + 6, {scale: 1}, {scale: 1.06}, "power2.out"); S.tween(db.pic, F.q1 + 6, F.q1 + 14, {scale: 1.06}, {scale: 1}, "back.out(2)");

// b09 後端 does its own sum: $55 × 1 = $55 (the bar shakes while it works)
const sum = S.chip({text: "$55 × 1 = $55", kind: "ink", size: 58, x: P.formula[0], y: P.formula[1], anchor: "center", z: 11});
sum.in(F.s9, "flip").out(F.fOut, "flip");
D.look(F.s9, 0, -8, 6).pose(F.sum, "happy");

// b10 ④ at 資料庫: 小單 rides there, the camera follows in and the ledger opens; a new row is written
st[3].drop(F.s4);
D.pose(F.ride4a - 4, "neutral").ride(F.ride4a, F.ride4b, OUT, P.sO.be, P.sO.db);
S.set(db.el, F.open - 30, {zIndex: 20}); S.set(db.el, F.close + 10, {zIndex: 5});
// 資料庫's own sign rises onto the opened page as its title (as 前端 rose over the counter in S03), and goes back on close
const dbPost = db.el.querySelector(".bb-post");
S.set(db.plateBox, F.open - 30, {zIndex: 9}); S.set(dbPost, F.open - 30, {opacity: 0});
S.init(db.plateBox, {transformOrigin: "0px 0px"});
S.tween(db.plateBox, F.open - 30, F.open - 14, {x: 0, y: 0, scale: 1}, {x: P.dbTitle[0], y: P.dbTitle[1], scale: P.dbTitleK}, "power2.inOut");   // up first, then the page opens under it
S.tween(db.plateBox, F.close, F.close + 9, {x: P.dbTitle[0], y: P.dbTitle[1], scale: P.dbTitleK}, {x: 0, y: 0, scale: 1}, "power2.inOut");  // home only after the page has closed
S.set(dbPost, F.close + 9, {opacity: 1}); S.set(db.plateBox, F.close + 10, {zIndex: 0});
const pan = db.open(F.open, {x: P.panel.x, y: P.panel.y, w: P.panel.w, h: P.panel.h, html: LEDGER});
const $ = (id) => document.getElementById(id);
// the new row is the real row: 小安 · 信義店 · 珍珠奶茶 · $55, written cell by cell until 寫進去
Bobo.arrive(S, $("s08-lg-me"), F.open + 4, "mask", {dur: 6});
[0, 1, 2, 3].forEach((i) => Bobo.arrive(S, $("s08-lg-c" + i), F.open + 12 + 9 * i, "mask", {dur: 7}));
D.pose(F.open - 2, "curious").look(F.open - 2, 6, -8, 6);

// b11 寫進去了，才算數: 已寫入 is stamped on the row — a zero-frame hit on 才算數 with a small shake
const stp = S.stamp({text: "已寫入", x: 430, y: 303, size: 44, color: "ink", rot: -4, parent: pan.inner});  // on the empty page under the new row
stp.el.style.background = "#FFFFFF";
stp.hit(F.stamp);
D.pose(F.stamp, "alarmed").hop(F.stamp, F.stamp + 10, {x: P.danDB, y: P.dan[1]}, {peak: 46}).pose(F.stamp + 14, "happy");
pan.close(F.close);

// b12 ⑤: the camera swings back to 後端 and the return track; 小單 comes back, gets the reply and rides home
M.RETP.draw(F.s5 - 6, F.s5 + 4);   // 第五步: the reply route appears from 後端 toward the phone; ⑤ lands on it
st[4].in(F.s5, "flip");   // flips in on its line (a drop would pass over ②)
D.pose(F.rideBk0 - 2, "neutral").ride(F.rideBk0, F.rideBk1, OUT, P.sO.db, P.sO.be);
const pl = S.cPlacard({lines: ["訂單編號", "A0421"], size: 50, stick: 34});
S.cOnDan(pl.el, D, {dy: P.placardDy});
S.init([pl.box, pl.stick], {opacity: 0});
S.set(pl.stick, F.placard - 6, {opacity: 1}); Bobo.arrive(S, pl.box, F.placard, "flipUp");
D.pose(F.placard, "happy").ride(F.home0, F.home1, RET, 0, P.sR, {lay: true});
RET.draw(F.home1, F.home1 + 6, {s0: P.sR, s1: RET.L, ease: "out2"});

// b13 ⑥ at the phone: the placard goes into the phone; 訂單成立 on the screen and on the board
st[5].in(F.s6, "flip");   // flips in on its line (a drop would cross ①, directly above)
D.look(F.slide0 - 4, -8, 0, 6);
S.set(pl.el, F.slide0 - 2, {clipPath: "inset(-600px -600px -600px " + (P.phoneEdge - P.dan[0]) + "px)"});
S.set(pl.stick, F.slide0, {opacity: 0});
S.tween(pl.box, F.slide0, F.slide1, {x: 0}, {x: P.slideX}, "power3.in"); S.set(pl.el, F.slide1 + 1, {opacity: 0});
ph.show("confirm", F.ok, "cut");
M.board.flip(F.ok, ["訂單成立"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], at: [F.ok, F.ok2, F.ok3, F.ok4]});
D.hop(F.ok - 8, F.ok + 2, {x: P.danR[0], y: P.danR[1]}, {peak: 60}).look(F.ok, 0, 0, 5);

// b14 the replay at real speed, the peak: the dial snaps to 1×, the board counts 0.0 → 3.0 秒,
//     小單 runs the whole loop and ① … ⑥ fire as it passes; the phone goes 送出 → 訂單成立 again
dial.in(F.rp - 7, "top", {dist: 700}); dial.turn(F.rp, "real", 6, "back");   // back for the snap to 1×
D.hop(F.hop0, F.hop1, {x: P.dan[0], y: P.dan[1]}, {peak: 100});
D.ride(F.rp, F.legA, OUT, P.sO.dan, P.sO.far).ride(F.legA, F.legB, OUT, P.sO.far, P.sO.be).ride(F.legB, F.three, RET, 0, P.sR);
M.board.flip(F.zero[0], ["0.0 秒"], {at: F.zero});
M.board.flip(F.three, ["3.0 秒"], {hl: "all", stagger: 0});   // under the counter; shows when the counter leaves
S.cCounter(M.board, {f0: F.rp, f1: F.idle - 7, steps: F.count, three: F.three});
F.fire.forEach((f, i) => { st[i].pulse(f, {s: 1.4}); S.ring({x: P.steps[i][0], y: P.steps[i][1], r0: 50, r1: 170, w: 12, z: 9}).spread(f); });
ph.show("menu", F.rp - 2, "cut").press(F.fire[0], {page: "menu", ring: false}).spin(F.fire[0] + 2, F.three, "menu");
ph.show("confirm", F.three, "cut");
S.tween(db.pic, F.fire[3] - 3, F.fire[3], {scale: 1}, {scale: 1.07}, "power2.out"); S.tween(db.pic, F.fire[3], F.fire[3] + 8, {scale: 1.07}, {scale: 1}, "back.out(2)");
D.pose(F.three, "happy").hop(F.three + 1, F.three + 11, {x: P.danR[0], y: P.danR[1]}, {peak: 70});

// b15 飲料的照片呢: the board rests, the dial leaves, the phone slides back to its menu; a photo pulses
dial.out(F.dialOut, "maskUp");
M.board.flip(F.idle, [SHOP]);
D.hop(F.after0, F.after0 + 14, {x: P.dan[0], y: P.dan[1]}, {peak: 90}).pose(F.after0 + 14, "curious").look(F.s15 - 4, -8, -4, 6);
ph.show("menu", F.menu, "slide");
[F.photo, F.photo + 12].forEach((f) => { const t = ph.part("menu.photo0"); S.tween(t, f - 5, f, {scale: 1}, {scale: 1.08}, "power2.out"); S.tween(t, f, f + 10, {scale: 1.08}, {scale: 1}, "back.out(2)"); });

// b16–b18 the photo's own path in blue: it starts from the phone, the phone holds A-12 from 後端,
//          then it runs straight to 儲存空間 over 後端's head and the photo comes back
BLUE.draw(F.s16, F.s16 + 24, {s0: 0, s1: 300});
D.look(F.s16, 8, -8, 6).look(F.s17 - 2, -6, -6, 6);
M.tagA12.in(F.s17, "swing", {from: 60});
BLUE.draw(F.s18, F.s18 + 25, {s0: 300, s1: BLUE.L});
D.look(F.s18 + 2, 9, -6, 6);
sto.light(F.s18 + 25);
S.init(sto.pic, {transformOrigin: "50% 100%"});
S.tween(sto.pic, F.take - 4, F.take, {scale: 1}, {scale: 1.06}, "power2.out"); S.tween(sto.pic, F.take, F.take + 8, {scale: 1.06}, {scale: 1}, "back.out(2)");
const phh = S.cHolder({z: 11});
const pg = Bobo.mk("div", "bb-abs", phh, {left: "-54px", top: "-54px", width: "108px", height: "108px"});
Bobo.svgBox(pg, Bobo.glyphSvg("photo"), "-32 -32 64 64", 108, 108, 0, 0);
S.cTrack(phh, [{f0: F.take + 2, f1: F.s19 + 1, line: BLUE, s0: BLUE.L - 30, s1: 70}], {dy: 6});
Bobo.arrive(S, pg, F.take, "oversize"); Bobo.leave(S, pg, F.s19 + 2, "cut");
S.tween(ph.part("menu.photo0"), F.s19 + 2, F.s19 + 12, {scale: 1.1}, {scale: 1}, "back.out(2)");

// b19 不用再麻煩後端: back on the whole map with both paths; 後端 stays idle and lets out a long breath
S.set(be.node, F.beEnd - 3, {attr: {fill: "#FFFFFF"}});
D.look(F.sigh, 8, -2, 8).pose(F.beEnd + 4, "happy");
// b03: the payment card and its tag are put away together, off the bottom (set aside for the next episode)
M.card.to(F.cardAway - 9, F.cardAway, {y: 320}, "power3.in"); M.cardTag.to(F.cardAway - 9, F.cardAway, {y: 320}, "power3.in");
S.set([M.card.el, M.cardTag.el], F.cardAway, {opacity: 0});
"""

S8_SFX = [
    (F8["popST"], "pop", "儲存空間 node pops"), (F8["popDB"], "pop", "資料庫 node pops"),
    (F8["demo"], "flap", "示意 badge flips in"), (F8["boardIn"], "slide", "board lowers in"),
    (F8["dialIn"], "slide", "speed dial drops in"), (F8["slow"], "whoosh", "dial turns 1× → 慢動作 (slow-down sweep)"),
    (F8["cardPop"], "pop", "payment card appears"), (F8["cardPark"], "whoosh", "payment card flicked to the corner"),
    (F8["cardTag"], "pop", "tag 下一集 swings on the card"),
    (F8["s1"], "step", "① lands (note 1)"), (F8["tap"], "tap", "送出 pressed; ring"), (F8["wrap1"], "pop", "小單 lands wrapped as 請求"),
    (F8["ride0"], "whoosh", "小單 rides to 後端, laying the line"), (F8["ride1"], "chime", "arrives at 後端"),
    (F8["s2"], "step", "② lands (note 2)"), (F8["atBE"], "chime", "後端 lights; parcel opens"), (F8["card2"], "flap", "rule card flips down"),
    (F8["t1"], "tick", "你是誰 ticked"), (F8["t2"], "tick", "門市營業中 ticked"),
    (F8["s3"], "step", "③ lands (note 3)"), (F8["q0"], "whoosh", "price query rides to 資料庫"), (F8["q1"], "chime", "資料庫 answers"),
    (F8["qSwap"], "flap", "$55 comes up"), (F8["back0"], "whoosh", "$55 rides back"), (F8["s9"], "flap", "$55 × 1 = $55 at 後端"),
    (F8["s4"], "step", "④ lands (note 4)"), (F8["ride4a"], "whoosh", "小單 rides to 資料庫"), (F8["open"], "whoosh", "ledger opens"),
    (F8["open"] + 8, "write", "the new row is written (until 寫進去)"), (F8["stamp"], "stamp", "已寫入 stamped on 才算數"),
    (F8["close"], "whoosh", "ledger closes; camera swings back"), (F8["s5"], "step", "⑤ lands (note 5)"),
    (F8["rideBk0"], "whoosh", "小單 back to 後端"), (F8["placard"], "pop", "reply placard 訂單編號 A0421"),
    (F8["home0"], "whoosh", "小單 rides home, laying the return"), (F8["s6"], "step", "⑥ lands (note 6)"),
    (F8["slide0"], "slide", "placard goes into the phone"), (F8["ok"], "confirm", "screen 訂單成立"),
] + [(f, "flap", "board tile 訂/單/成/立") for f in (F8["ok"], F8["ok2"], F8["ok3"], F8["ok4"])] + [
    (F8["pull0"], "whoosh", "pull back to the whole map"), (F8["rp"], "slide", "dial snaps back to 1×"),
] + [(f, "step", f"replay: step {i + 1} fires (fast note {i + 1})") for i, f in enumerate(FIRE)] + [
    (f, "tick", "counter steps 0.5 s (cut)") for f in F8["count"]] + [
    (F8["three"], "confirm", "3.0 秒 lands yellow, exactly 3.0 s after 0.0; screen 訂單成立"),
    (F8["idle"], "flap", "board back to Vortex 茶鋪"), (F8["menu"], "slide", "phone back to its menu"), (F8["photo"], "pop", "drink photo pulses on 照片"),
    (F8["s16"], "slide", "blue path starts from the phone"), (F8["s17"], "pop", "tag A-12 swings on the phone"),
    (F8["s18"], "whoosh", "blue path runs to 儲存空間"), (F8["take"], "chime", "photo taken at 儲存空間"),
    (F8["s19"], "pop", "photo lands in the phone"), (F8["beEnd"], "whoosh", "後端 lets out a breath (soft)"),
]

TAKE = ('{ep: "第 1 集", margin: 96, g: 66, rows: ["四種角色：前端、後端、資料庫、儲存空間", "前端在你手上，其他都在遠端機房", "方塊是分工，不等於機器數量"]}')

# ------------------------------------------------------------------ S09 知道路徑，才知道卡在哪
c, w = S9.cue, S9.word
F9 = dict(
    pulse=c(1), what=w("有什麼用"), imagine=w("想像"), two=w("兩種"), kinds=w("種狀"), push0=c(3) - 12, s2=c(2), s3=c(3), grey=[c(3) + 4 * i for i in range(4)], dull=w("灰色"), look=w("照著"), fine=w("沒事"),
    s4=c(4), order=w("下單"), wide0=w("照著") - 3, s5=c(5), warn=w("倉庫"), s6=c(6), s7=c(7), all=w("照片都在"),
    send=w("送出", 7), s8=c(8), ride1=c(8) + 56, waitCam1=c(9) - 3, surf0=w("知道路徑") - 6, surf1=w("知道路徑") + 6,
    s9=c(9), lens1=w("一段", 9, 1), back=w("往回"), find=w("知道路徑") + 13, s10=c(10), wide1=c(11) - 5, wide0b=w("只說") - 13,
    s11=c(11), sag1=w("」", 11), b2=w("研發"), end=S9.speech_end, dur=S9.dur, breathe0=F8["beEnd"] + 20 - S8.dur,
)
P9 = {
    "WIDE": WIDE,
    "corner": {"cx": 240, "cy": 1233, "z": 0.45},
    "dan": [670, YO - LIFT], "h": DAN_H, "steps": STEPS, "sO": {"dan": so(670), "L": L_OUT, "be": so(XBE), "pin": so(1630)},
    "sR": {"six": ret_s(STEPS[5][0]), "five": math.hypot(XBE - STEPS[4][0], STEPS[4][1] - YO)}, "pin": [1630, YO - LIFT], "tick": [900, YO], "dbX": XDB, "lineY": YO,
}
CAMS9 = {"close3": {"cx": 700, "cy": 862, "z": 1.1}, "map": {"cx": 1190, "cy": 718, "z": 0.86},
         "send": {"cx": 740, "cy": 840, "z": 1.15}, "four": {"cx": 1812, "cy": 892, "z": 1.4}}
CAM9 = [("cut", 0, WIDE),
        ("move", F9["push0"], F9["s3"], CAMS9["close3"]),                       # b03 push to the phone
        ("move", F9["order"] - 14, F9["order"] + 2, CAMS9["map"]),                 # b04 back out: the order still goes through
        ("move", F9["s8"] - 16, F9["s8"], CAMS9["send"]),                          # b08 push to the spinning button
        ("move", F9["waitCam1"] - 16, F9["waitCam1"], CAMS9["map"]),                    # the whole loop for the lens (no pan)
        ("move", F9["find"] - 6, F9["find"] + 14, CAMS9["four"]),               # in on the stuck stretch
        ("move", F9["wide1"] - 16, F9["wide1"], WIDE),
        ("move", F9["end"], F9["end"] + 14, P9["corner"], "out2")]
S09 = js("F", F9) + js("P", P9) + js("CAMS", CAM9) + r"""
// S08's finished map, exactly as its last frame left it
const M = S.cMap({done: true, tagA12: true, card: false, orderNo: "訂單編號 A0421"});
const OUT = M.OUT, RET = M.RET, BLUE = M.BLUE, ph = M.ph, be = M.be, db = M.db, sto = M.sto, st = M.steps;
S.cCams(CAMS);
// S08 ends with 後端 slumped; it sits up as the paths go thick on b01 and stays upright for the troubleshooting
S.cPose(be.pic, {keys: [[0, {sy: 0.93, sx: 1.04, r: 6, y: 6}], [F.pulse, {sy: 1.06, sx: 0.98, r: 0, y: 0}, {dur: F.pulse, ease: "out2"}], [F.pulse + 9, {sy: 1, sx: 1}, {dur: 9}]],
  breathe: {f0: F.breathe0, amp: 0.016, period: 54, until: F.pulse}});
S.init(db.node, {attr: {fill: Bobo.C.order}}); S.init(sto.node, {attr: {fill: Bobo.C.blue}});
const D = S.dan({x: P.dan[0], y: P.dan[1], h: P.h, pose: "happy", seed: 9});
D.look(-10, 8, -2, 1);
const demo = S.demo().show();

// b01 畫出這條路有什麼用: both paths flash thick once and the badges ripple ① → ⑥ (a hard change on the word)
[OUT, RET, BLUE].forEach((l) => S.tween(l.path, F.pulse, F.pulse + 16, {attr: {"stroke-width": 40}}, {attr: {"stroke-width": 24}}, "power2.out"));
st.forEach((b, i) => b.pulse(F.pulse + 3 + 2 * i, {s: 1.3}));
D.pose(F.what, "curious").look(F.what, 0, 0, 6).look(F.imagine, 2, -9, 8);
[OUT, RET].forEach((l) => S.tween(l.path, F.two - 4, F.two + 10, {attr: {"stroke-width": 34}}, {attr: {"stroke-width": 24}}, "power2.out"));
S.tween(BLUE.path, F.kinds - 4, F.kinds + 10, {attr: {"stroke-width": 34}}, {attr: {"stroke-width": 24}}, "power2.out");
D.look(F.two, 8, 4, 6).look(F.kinds, 8, -8, 6).look(F.kinds + 24, 0, 0, 8);

// b02 狀況一 (blue band: it is about the photo path) arrives from the right edge
M.board.flip(F.s2, ["狀況一"], {align: "center", hl: [[0, 1], [0, 2], [0, 3]], stagger: 3});

// b03 push to the phone: the photo tiles turn grey one by one on 全部變成灰色
const tile = (i) => ph.part("menu.photo" + i), art = (i) => ph.part("menu.photo" + i + ".art");
F.grey.forEach((f, i) => { S.set(art(i), f, {opacity: 0}); S.set(tile(i), f, {backgroundColor: "#E5E7EB"}); S.tween(tile(i), f, f + 8, {scale: 0.92}, {scale: 1}, "back.out(2)"); });
D.look(F.s3, -8, -6, 6).pose(F.dull, "alarmed");

// b04 但還是可以下單: 送出訂單 still works — a small 訂單成立 banner
const bp = ph.pt("menu.button");
S.finger({scale: 0.9, z: 9}).tap(F.s4, {x: bp.x + 80, y: bp.y + 24});
ph.press(F.s4, {page: "menu"});
const banner = S.cBanner({x: 100, y: 262, w: 438, h: 124, size: 50, text: "訂單成立"}).in(F.order, "maskDown");
D.pose(F.order, "happy").hop(F.order - 8, F.order + 2, {x: P.dan[0], y: P.dan[1]}, {peak: 50});

// b05 widen: the photo path turns dashed with a warning sign near 儲存空間
D.look(F.look, 8, -4, 8);  // 照著圖看: 小單 looks along the map
BLUE.slow(F.s5, {s0: 30, s1: BLUE.L - 40});
const wn = S.cWarn({x: 1700, y: 545, size: 120, post: 70}).in(F.warn, "oversize");
D.look(F.s5, 9, -6, 6).pose(F.s5, "curious");

// b06 訂單這條路沒事: the order path stays solid, with a tick
const tk = S.tick({x: P.tick[0], y: P.tick[1], size: 104, z: 9}).draw(F.s6);
D.pose(F.s6, "happy").hop(F.fine - 6, F.fine + 4, {x: P.dan[0], y: P.dan[1]}, {peak: 40});

// b07 狀況二 (tangerine band: the order path); the map resets to healthy
M.board.flip(F.s7, ["狀況二"], {align: "center", hl: [[0, 1], [0, 2], [0, 3]], stagger: 3});
BLUE.normal(F.s7); wn.out(F.s7, "flip"); tk.out(F.s7, "flip");
banner.out(F.s7, "maskUp");
[0, 1, 2, 3].forEach((i) => { const f = F.s7 + 4 + 2 * i; S.set(art(i), f, {opacity: 1}); S.set(tile(i), f, {backgroundColor: "#FAFAF7"}); });
[0, 1, 2, 3].forEach((i) => S.tween(tile(i), F.all - 4 + i, F.all + 6 + i, {scale: 1.08}, {scale: 1}, "back.out(2)"));
D.pose(F.s7, "neutral").look(F.all, -8, -4, 6);

// b08 送出 again: 小單 leaves wrapped; the camera pushes to the phone where the button just spins
S.finger({scale: 0.9, z: 9}).tap(F.send, {x: bp.x + 80, y: bp.y + 24});
ph.press(F.send, {page: "menu"}).spin(F.send + 6, F.dur + 1, "menu");
D.hop(F.send - 12, F.send, {x: P.dan[0], y: P.dan[1]}, {peak: 60}).pose(F.send - 6, "wrapped").ride(F.send + 2, F.ride1, OUT, P.sO.dan, P.sO.L);
D.emerge(F.ride1 + 2, F.ride1 + 12, {from: {x: P.dbX, y: P.dan[1]}, to: {x: P.dbX, y: P.dan[1] + 240}, clipY: P.lineY}).hide(F.ride1 + 13);  // in through 資料庫's node (off camera)
D.emerge(F.surf0, F.surf1, {from: {x: P.dbX, y: P.dan[1] + 240}, to: {x: P.dbX, y: P.dan[1]}, clipY: P.lineY});  // …and up again where the lens finds it
D.pose(F.surf0, "waiting").look(F.surf1, -6, 0, 6);
db.wait(F.surf1 + 3);

// b09 一段一段往回查: a lens walks the order path back from ⑥, past ⑤, to the stretch before ④, and finds ？
const ln = S.cLens({r: 84});
const lt = S.cTrack(ln.wrap, [{f0: F.lens1 - 2, f1: F.lens1 + 8, line: RET, s0: P.sR.six, s1: P.sR.five},
  {f0: F.back, f1: F.back + 16, line: RET, s0: P.sR.five, s1: 0}, {f0: F.back + 16, f1: F.find - 6, line: OUT, s0: P.sO.be, s1: P.sO.pin}]);
ln.in(F.s9, "pop");
st[5].pulse(F.s9 + 2, {s: 1.35}); st[4].pulse(F.lens1 + 8, {s: 1.35});
ln.find(F.find);
D.look(F.find, -9, -2, 6);

// b10 卡在哪一段: the lens lifts off and the pin drops on that stretch with 卡在這一段
ln.out(F.s10 - 12, "top", {dist: 300});
const pin = S.cPin({x: P.pin[0], y: P.pin[1], h: 150, text: "卡在這一段", size: 64, chipDx: -200, chipDy: 82});   // the pill under the pin
pin.in(F.s10, "drop", {dist: 260});

// b11 只說一句「App 壞了」: back to the whole map; the vague bubble sags and gives way to 第 ④ 步沒回應
const b1 = S.bubble({text: "App 壞了", x: 560, y: 250, size: 64, tail: [-70, 60], z: 12}).pop(F.s11);
b1.sag(F.s11 + 10, F.sag1 + 4); b1.out(F.b2 - 1, "flip");
S.bubble({text: "第 ④ 步沒回應", x: 1420, y: 552, size: 64, tail: [170, 186], z: 12}).pop(F.b2);   // above, its tail down to the pin
D.look(F.b2, -8, -6, 8);   // still waiting: stuck until someone fixes step ④

// pad: the corner cluster leaves, the map shrinks into the top-right corner and the takeaway card wipes in
demo.out(F.end + 4, "flip");
S.set([S.world, S.top], F.dur - 6, {opacity: 0});
const tkc = S.takeawayCard(TAKE);
S.init([tkc.el.querySelector(".cd-ep"), tkc.el.querySelector(".cd-line")], {opacity: 0});
Bobo.arrive(S, tkc.el, F.dur - 6, "mask", {dur: 14});
"""
S09 = S09.replace("TAKE", TAKE)
S9_SFX = [
    (F9["pulse"], "whoosh", "both paths flash; badges ripple"), (F9["s2"], "flap", "board flips to 狀況一 (yellow)"),
] + [(f, "delay", "a photo tile goes grey (dull tone)") for f in F9["grey"]] + [
    (F9["s4"], "tap", "送出訂單 pressed"), (F9["order"], "confirm", "small 訂單成立 banner"),
    (F9["s5"], "delay", "photo path turns dashed"), (F9["warn"], "pop", "warning sign near 儲存空間"),
    (F9["s6"], "tick", "order path tick"), (F9["s7"], "flap", "board flips to 狀況二 (yellow); the map resets"),
    (F9["send"], "tap", "送出 pressed again; 小單 leaves"), (F9["s8"], "tick", "spinner keeps turning"),
    (F9["surf1"], "pop", "小單 surfaces at 資料庫, waiting"), (F9["surf1"] + 3, "delay", "clock on 資料庫"),
    (F9["s9"], "step", "lens at ⑥ (quiet step)"), (F9["lens1"] + 8, "step", "lens at ⑤"), (F9["back"] + 16, "step", "lens past 後端"),
    (F9["find"], "pop", "？ in the lens"), (F9["s10"], "stamp", "pin drops: 卡在這一段"),
    (F9["s11"], "pop", "bubble App 壞了"), (F9["b2"], "pop", "bubble 第 ④ 步沒回應"),
    (F9["end"], "whoosh", "map shrinks into the corner"), (F9["dur"] - 20, "whoosh", "takeaway card wipes in"),
]

# ------------------------------------------------------------------ S10 帶走三句話 (two parts: the cards, then the teaser + end card)
c, w = S10.cue, S10.word
CUT = c(8)                                         # s10b starts on the hard cut to 後端 (「生意越來越好」)
F10 = dict(
    head=8, ep=12, mline0=w("一個"), mline1=w("四種角色") - 2, four=[w("四種角色") + 5 * i for i in range(4)], recap=w("下次"),
    fe=w("前端"), be=w("後端"), db=w("資料庫"), st=w("儲存空間"), stOff=w("。", 2) + 12,
    fe2=w("前端", 3), fe2Off=w("，", 3, 1), far=w("遠端"), farOff=w("。", 3) + 4,
    box=w("方塊"), boxOff=w("，", 4, 1), mach=w("機器"), machOff=w("。", 4) + 4,
    dIn=c(5) + 3, dAt=c(6) - 6, q1=w("？", 6) - 3, q2=w("？", 7) - 2, but=w("不過"), shop=w("Vortex"),
)
TK = (F10["fe"], F10["be"], F10["db"], F10["st"])
S10A = js("F", F10) + r"""
// The ink field is already in from S09's last frames; the header reveals on 「最後帶走三句話」.
const tk = S.takeawayCard(TAKE);
S.init(tk.el, {opacity: 1});
S.cSpread(tk, 918);  // the three rows run to 85 % of the frame height
const ep = tk.el.querySelector(".cd-ep"), hd = tk.el.querySelector(".cd-line");
Bobo.arrive(S, hd, F.head, "mask", {dur: F.head});
Bobo.arrive(S, ep, F.ep, "flip");

// b02 第一: row 1 flips in; the four places pop as they are named, the map's corner echo (top right),
//     and each name's tiles turn yellow while it is spoken
tk.row(0, CUE.b02);
const mk = S.cMarks({parent: tk.el, y: 250, x0: 780, xs: [880, 1150, 1430, 1720], kinds: ["counter", "bar", "ledger", "stock"],
  names: ["前端", "後端", "資料庫", "儲存空間"], w: 184, sign: 54});
mk.line(F.mline0, F.mline1);                       // 一個雲端產品大致有… the short line draws
F.four.forEach((f, i) => mk.pop(i, f));            // 四種角色: four places pop, one per character
const NAMES = [F.fe, F.be, F.db, F.st];             // each lights and flips down its name plate as it is spoken
NAMES.forEach((f, i) => { mk.light(i, f, i < 3 ? NAMES[i + 1] : F.stOff); mk.name(i, f + 4); });
S.cHi(tk, 0, 5, 6, F.fe, F.be); S.cHi(tk, 0, 8, 9, F.be, F.db); S.cHi(tk, 0, 11, 13, F.db, F.st); S.cHi(tk, 0, 15, 18, F.st, F.stOff);

// b03 第二 / b04 第三: rows 2 and 3, the spoken words lit in turn
tk.row(1, CUE.b03); S.cHi(tk, 1, 0, 5, F.fe2, F.fe2Off); S.cHi(tk, 1, 11, 14, F.far, F.farOff);
mk.light(0, F.fe2, F.fe2Off); [1, 2, 3].forEach((i) => mk.light(i, F.far + 2 * (i - 1), F.farOff));  // 前端 in your hand · the rest far away
tk.row(2, CUE.b04); S.cHi(tk, 2, 0, 4, F.box, F.boxOff); S.cHi(tk, 2, 6, 12, F.mach, F.machOff);
// 方塊是分工: two role blocks (後端, 資料庫) stacked on one server rack, drawn as in group B's final comparison
const sk = S.cStack({parent: tk.el, x: 1340, y: 704, w: 120, kinds: ["ledger", "bar"]});
Bobo.arrive(S, sk.rack, CUE.b04 + 20, "maskUp", {dur: 10});
Bobo.arrive(S, sk.pics[1], CUE.b04 + 28, "maskUp", {dur: 8}); Bobo.arrive(S, sk.pics[0], CUE.b04 + 34, "maskUp", {dur: 8});
sk.pics.forEach((d) => { S.set(d, F.box, {borderColor: Bobo.C.order}); S.set(d, F.boxOff, {borderColor: Bobo.C.ink}); });   // 方塊 lights the two blocks
S.set(sk.top, F.mach, {attr: {fill: Bobo.C.order}}); S.set(sk.top, F.machOff, {attr: {fill: Bobo.C.ink}});                // 機器 lights the one machine
S.tween(sk.wrap, F.mach, F.mach + 8, {y: 0}, {y: -10}, "back.out(2)"); S.tween(sk.wrap, F.machOff, F.machOff + 6, {y: -10}, {y: 0}, "power2.inOut");
[0, 1, 2, 3].forEach((i) => mk.light(i, F.recap + 5 * i, F.recap + 30));  // 下次跟研發討論: the path lights once, left to right

// b05 問研發的一句話 turns in over the takeaways; 小單 runs in laying the order line and stops, curious
Bobo.leave(S, ep, CUE.b05 - 13, "flip", {dur: 5}); Bobo.leave(S, hd, CUE.b05 - 13, "maskUp", {dur: 6});
const q = S.questionCard({ep: "第 1 集", lines: ["這個操作會經過哪幾段？", "資料最後存在哪裡？"], line: {auto: false}, under: false, z: 45, caretHold: 24}).in(CUE.b05, "turn");
S.set(tk.el, CUE.b05 + 1, {opacity: 0});
const D = S.dan({x: -90, y: q.pt.y, h: 214, hidden: true, seed: 12});
S.hud.appendChild(D.el); D.el.style.zIndex = "50";
D.show(F.dIn).walk(F.dIn, F.dAt, {x: q.pt.x, y: q.pt.y});
S.cLay(q.line, D, F.dAt, F.dAt + 10, {from: F.dIn});
D.pose(F.dAt, "curious").look(F.dAt + 2, -9, -7, 6);

// b06 / b07 the two questions type on as they are spoken; 小單 reads along
q.type(0, CUE.b06, F.q1).type(1, CUE.b07, F.q2);
D.look(CUE.b07 - 2, -9, -2, 6).pose(F.q2 + 6, "neutral").look(F.q2 + 6, -6, -4, 8);
D.pose(F.but, "curious").look(F.but, 9, -1, 6).pose(F.shop + 6, "alarmed");
""".replace("TAKE", TAKE)

# s10b local frames: CUE.b08 = 0 (the cut), b09, b10
cb = lambda b: c(b) - CUT
wb = lambda t, after=None, nth=0: w(t, after, nth) - CUT
PILE = [[1050, 708], [1150, 708], [1250, 708], [1100, 562], [1200, 562]]
QUEUE0 = [1020, 910, 800]                         # already waiting at the cut
QUEUE = [690, 600]                                # late arrivals; the last one can barely get out of the phone
ARR = [-8, 6, 16, 25, 33, 40, 46]                 # ride starts (local frames): the first is already running at the cut
assert ARR[-1] < cb(10)
F10B = dict(push0=cb(9) - 8, busy=wb("忙不過來"), wob0=10, dIn=cb(10) + 2, dAt=cb(10) + 30, layEnd=cb(10) + 46,
            look=wb("為什麼"), happy=wb("拆開"), end=S10.speech_end - CUT)
P10 = {"pile": PILE, "queue0": QUEUE0, "queue": QUEUE, "arr": ARR, "edge": 577,
       "sO": {"edge": so(580), "run": so(700)}, "pivot": [XBE, 972], "picH": 264, "speed": (700 - 580) / 6}
CAMS10 = {"tease": {"cx": 1062, "cy": 798, "z": 1.36}, "push": {"cx": 1020, "cy": 735, "z": 1.55}}  # push: a quick push in, 後端's plate goes fully out
CAM10B = [("cut", 0, CAMS10["tease"]), ("move", F10B["push0"], cb(9), CAMS10["push"], "out3"), ("cut", cb(10) + 1, {"cx": 960, "cy": 540, "z": 1})]
S10B = js("F", F10B) + js("P", P10) + js("CAMS", CAM10B) + r"""
// b08 a hard cut close on 後端 on the clean map: a queue is already waiting, and slips keep coming out of
//     the phone, faster and faster, hopping over the queue onto the bar
const M = S.cMap({done: true, steps: false, board: false, card: false, orderNo: "訂單編號 A0421"});
S.init(M.db.node, {attr: {fill: Bobo.C.order}}); S.init(M.sto.node, {attr: {fill: Bobo.C.blue}});
S.cCams(CAMS);
const list = [];
P.queue0.forEach((x, i) => {
  const d = S.dan({x: x, y: 1018, h: 150, seed: 20 + i, pose: "waiting"});
  d.look(-10, -6, 0, 1);
  list.push({dan: d, from: 0, pile: false});
});
P.arr.forEach((t, i) => {
  const d = S.dan({x: 580, y: 1018, h: 150, hidden: true, seed: 30 + i, pose: "neutral"});
  d.show(Math.max(0, t)).clip(Math.min(0, t), t + 12, {left: P.edge});
  if (i < P.pile.length) {
    const sp = P.pile[i];
    d.ride(t, t + 6, M.OUT, P.sO.edge, P.sO.run).hop(t + 6, t + 20, {x: sp[0], y: sp[1]}, {peak: sp[1] < 600 ? 200 : 150});
    d.pose(t + 20, i < 3 ? "squeezed" : "alarmed");
    list.push({dan: d, from: t + 20, pile: true});
  } else {
    const qx = P.queue[i - P.pile.length], dur = Math.max(4, Math.round((qx - 580) / P.speed));
    d.ride(t, t + dur, M.OUT, P.sO.edge, qx - 520).pose(t + dur, "squeezed");
    if (qx < P.edge + 60) d.clip(t, CUE.b10 + 1, {left: P.edge});  // stuck half inside the phone
    list.push({dan: d, from: t + dur, pile: false});
  }
});
list.forEach((it) => it.dan.hide(CUE.b10 + 1));
// 後端 sags under the pile and wobbles harder as it grows
const pose = S.cPose(M.be.pic, {keys: [[P.arr[1] + 20, {sy: 0.97}, {dur: 6}], [P.arr[3] + 20, {sy: 0.94, sx: 1.02}, {dur: 6}], [P.arr[4] + 20, {sy: 0.9, sx: 1.04}, {dur: 6}]],
  jig: [[F.wob0, CUE.b10 + 4, (u) => 1.2 + 6 * u * u, 1.7]]});
S.cSway(list, {x: P.pivot[0], y: P.pivot[1]}, pose, {sink: P.picH});

// b09 開始忙不過來了: push in; the whole stack shudders; everyone squeezes
S.cam.shake(F.busy, {amp: 7, dur: 16});
list.forEach((it, i) => it.dan.pose(CUE.b09 + 2 * (i % 5), it.pile && i % 2 ? "alarmed" : "squeezed"));

// b10 下一集: the end card wipes in; 小單 runs in laying the line toward the next stop and stops, curious; hold
const nc = S.nextCard({label: "下一集", title: "第 2 集｜為什麼要拆成微服務？", line: {auto: false}, under: false, hold: true, z: 45}).in(CUE.b10, "wipe");
const E = S.dan({x: -90, y: nc.pt.y, h: 128, hidden: true, seed: 14});  // under 140 px so it clears the two-line title
S.hud.appendChild(E.el); E.el.style.zIndex = "50";
E.show(F.dIn).walk(F.dIn, F.dAt, {x: nc.pt.x, y: nc.pt.y});
// the line runs on from 小單 to the right edge (out2 over [dAt, layEnd]); the next stop pops as the line reaches nc.nodePt
S.cLay(nc.line, E, F.dAt, F.layEnd, {from: F.dIn});
const lx0 = nc.pt.x + 24, reach = Math.ceil(F.dAt + (1 - Math.sqrt(1 - (nc.nodePt.x - lx0) / (1960 - lx0))) * (F.layEnd - F.dAt));
Bobo.arrive(S, nc.line.node, reach + 8, "pop", {dur: 8});
E.pose(F.dAt, "curious").look(F.dAt + 2, 9, -2, 6).look(F.look, 4, -8, 8).pose(F.happy, "happy").look(F.end, 9, -3, 10);
"""
S10_SFX = [
    (F10["head"], "flap", "帶走三句話 revealed"), (c(2), "flap", "row 1 flips in"), (c(3), "flap", "row 2 flips in"), (c(4), "flap", "row 3 flips in"),
] + [(f, "pop", "place mark pops (四種角色)") for f in F10["four"]] + [(f, "flap", "place mark lights; its name plate flips down") for f in TK] + [
    (F10["fe2"], "tick", "前端在你手上 lit"), (F10["far"], "tick", "遠端機房 lit"), (F10["box"], "tick", "方塊是分工 lit"), (F10["mach"], "tick", "機器數量 lit"),
    (c(5), "whoosh", "question card turns in"), (F10["dIn"], "step", "小單 runs in laying the line"),
    (c(6), "write", "question 1 types on"), (c(7), "write", "question 2 types on"), (F10["shop"] + 6, "pop", "小單 startled"),
    (CUT, "whoosh", "cut back to 後端"),
] + [(CUT + max(0, t) + (20 if i < len(PILE) else 0), "pop", "another order slip lands") for i, t in enumerate(ARR)] + [
    (c(9), "delay", "後端 wobbles under the pile"), (CUT + F10B["busy"], "stamp", "the stack shudders (soft)"),
    (c(10), "whoosh", "next-episode card wipes in"), (CUT + F10B["dIn"], "step", "小單 runs toward the next stop"),
    (CUT + math.ceil(F10B["dAt"] + (1 - math.sqrt(1 - (1480 - 1244) / (1960 - 1244))) * (F10B["layEnd"] - F10B["dAt"])), "chime", "the next stop pops as the line reaches it"), (CUT + F10B["happy"], "pop", "小單 happy"),
]
S10A_DUR = CUT

# ------------------------------------------------------------------ write
(G.dir / "assets/bobo").mkdir(parents=True, exist_ok=True)
(G.dir / "assets/bobo/groupc.js").write_text("window.BoboC_G = " + json.dumps(GEO) + ";\n" + (HERE / "groupc.js").read_text(encoding="utf-8"), encoding="utf-8")
if "groupc.js" not in hfkit.LIB:
    hfkit.LIB.append("groupc.js")
G.write_scene("s08", "S08", S08)
G.write_scene("s09", "S09", S09)
G.write_scene("s10a", "S10", S10A, start=S10.start, dur=S10A_DUR)
G.write_scene("s10b", "S10", S10B, start=S10.start + CUT, dur=S10.dur - CUT)
G.write_index("第 1 集 · group C (S08–S10)")
for sc, ev in ((S8, S8_SFX), (S9, S9_SFX), (S10, S10_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({
    "note": f"Group C is the last group of ch01 (film frames {G.start_f}–{G.start_f + G.dur_f - 1}, {G.dur_f} frames). Its last frame is the 下一集 end card held over S10's pad.",
    "S10_last_frame": {"card": "S.nextCard({label: '下一集', title: '第 2 集｜為什麼要拆成微服務？', line: {auto: false}, under: false, hold: true}) fully in",
                       "xiaodan": "on the card's order line at nc.pt (library default), h 128, pose happy, looking right at the next stop node nc.nodePt",
                       "camera": {"cx": 960, "cy": 540, "z": 1}},
    "world_map_S08_S09": {"phone": PH, "order_out": OUT, "return": RET, "photo_line": BLUE, "stations": {"後端": [XBE, YO], "資料庫": [XDB, YO], "儲存空間": [XST, YB]},
                          "steps": STEPS, "wide_camera": WIDE, "board_idle": SHOP, "reserved_corner_screen_px": [1630, 960, 1920, 1080],
                          "note": "S08's finished map with both paths: ch01/hf/C/stills/C-f1562.png"},
})
print("group C:", G.dur_f, "frames;", [h["id"] for h in G.hosts], "fire", FIRE, "count", F8["count"])

# ------------------------------------------------------------------ framing audit (every frame, every camera move)
def plate(x, y, n, above=False):
    w_ = 74.2 + 65.3 * n
    top = y - 24 - 30 - 96 if above else y + 24 + 30
    return (x - 8, top, x - 8 + w_, top + 96)


def badge(p):
    return (p[0] - 56, p[1] - 56, p[0] + 56, p[1] + 56)


BIG = 10 ** 6
P_BE, P_DB, P_ST = plate(XBE, YO, 2), plate(XDB, YO, 3), plate(XST, YB, 4, above=True)
P_FE, N_FE = (611, 640, 816, 736), (553, 664, 601, 712)
PIC_BE, PIC_DB, PIC_ST = (970, 708, 1330, 972), (1770, 708, 2130, 972), (1770, 112, 2130, 376)
PHONE, SCREEN = (60, 220, 578, 1300), (82, 242, 556, 1278)
BOARD, DIAL, A12 = (1044, 160, 1719, 345), (540, 150, 1016, 290), (610, 400, 830, 550)
CARD, CARDTAG = (1608, 1188, 1792, 1372), (1372, 1196, 1590, 1327)


def common(f_db, f_st, f_steps, f_board, f_a12, card=None, end=BIG):
    o = [("後端 plate", "label", P_BE, 0, end), ("資料庫 plate", "label", P_DB, f_db, end), ("儲存空間 plate", "label", P_ST, f_st, end),
         ("前端 plate", "label", P_FE, 0, end), ("前端 node", "label", N_FE, 0, end),
         ("後端 picture", "pic", PIC_BE, 0, end, 0.3), ("資料庫 picture", "pic", PIC_DB, f_db, end, 0.3), ("儲存空間 picture", "pic", PIC_ST, f_st, end, 0.3),
         ("phone", "phone", PHONE, 0, end, 0.2), ("phone screen", "screen", SCREEN, 0, end, 0)]
    if f_board is not None:
        o.append(("board", "hang", BOARD, f_board, end))
    if f_a12 is not None:
        o.append(("A-12 tag", "label", A12, f_a12, end))
    for i, (pt, f) in enumerate(zip(STEPS, f_steps or [])):
        o.append((f"step {i + 1}", "label", badge(pt), f, end))
    if card:
        UNION = (CARDTAG[0], CARD[1], CARD[2], CARD[3])
        o += [("payment card", "label", CARD, card[0], card[1]), ("下一集 tag", "label", CARDTAG, card[2], card[1]),
              ("card + its tag (one object)", "label", UNION, card[2], card[1])]
    return o


F8i = F8
O8 = common(F8i["popDB"] + 9, F8i["popST"] + 9, [F8i["s1"], F8i["s2"], F8i["s3"], F8i["s4"], F8i["s5"], F8i["s6"]], F8i["boardIn"], F8i["s17"],
            card=(F8i["cardPark"], F8i["cardAway"] + 1, F8i["cardTag"]))
O8 = [o for o in O8 if o[0] not in ("資料庫 plate", "資料庫 picture")] + [
    ("資料庫 plate", "label", P_DB, F8i["popDB"] + 9, F8i["open"] - 30), ("資料庫 plate", "label", P_DB, F8i["close"] + 10, BIG),
    ("資料庫 picture", "pic", PIC_DB, F8i["popDB"], F8i["open"] - 14, 0.3), ("資料庫 picture", "pic", PIC_DB, F8i["close"], BIG, 0.3),
    ("資料庫 title", "label", (1660, 599, 1846, 665), F8i["open"] - 14, F8i["close"]), ("ledger page", "pic", (1650, 625, 2250, 975), F8i["open"], F8i["close"], 0.3),
    ("dial", "hang", DIAL, F8i["dialIn"], F8i["dialOff"] - 6), ("dial", "hang", DIAL, F8i["rp"] - 7, F8i["dialOut"] - 6), ("rule card", "label", (1350, 720, 1830, 971), F8i["card2"], F8i["cardOut"] - 5),
    ("formula", "label", (920, 640, 1380, 740), F8i["s9"], F8i["fOut"] - 5)]
O9 = common(0, 0, [0] * 6, 0, 0, end=F9["end"]) + [
    ("warning sign", "label", (1640, 355, 1760, 545), F9["warn"], F9["s7"]),
    ("tick", "label", (848, 978, 952, 1082), F9["s6"], F9["s7"]), ("banner", "label", (100, 262, 538, 386), F9["order"], F9["s7"]),
    ("clock", "label", (2227, 1098, 2304, 1175), F9["surf1"] + 3, F9["end"]), ("pin flag", "label", (1430, 1100, 1830, 1207), F9["s10"], F9["end"]),
    ("pin", "label", (1582, 868, 1678, 1018), F9["s10"], F9["end"]), ("bubble 1", "label", (500, 250, 920, 440), F9["s11"], F9["b2"]),
    ("bubble 2", "label", (1420, 552, 1960, 682), F9["b2"], F9["end"])]
O10 = [o for o in common(0, 0, None, None, None, end=cb(10)) if o[1] != "screen"]
probs = (framing.audit("S08", CAM8, O8, S8.dur, demo=(F8["demo"], S8.dur)) +
         framing.audit("S09", CAM9, O9, S9.dur, demo=(0, F9["end"] + 4)) +
         framing.audit("S10b", CAM10B, O10, S10.dur - CUT))
print("framing audit:", "clean" if not probs else f"{len(probs)} problems")
for pr in probs:
    print("  ", pr)
