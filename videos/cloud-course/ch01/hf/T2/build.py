"""ch01 group T2 (研發術語 cutaway S07T–S07U, 3186 frames): writes index.html, compositions/*.html, assets/t2kit.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch01 T2

Never edit the generated HTML: change this file (or t2kit.js) and rebuild. Every frame is scene-local and comes from
cues.json (CUE.bNN, injected by hfkit) or the narration's character times (W.*).

Two worlds. The doors (S07T beats 1–8) stand on their own stretch of line far below the home world; the camera
pushes through the AWS doorway onto the term card hung inside it, and the next part opens on the same card at home.
Home: the term card hangs at world (0, 0) at scale 1 (card px = world px); the order line runs under it (y LY) with
the four station pictures; a station's picture opens into a white inside panel in front of the card's lower band,
right under that station's column, so a tile and the picture that explains it share one framing. For 儲存 the board
slides along with the camera as 小單 walks on, so the 儲存 column ends up over the shelves.
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch01", "T2")
ST, SU = G.scene("S07T"), G.scene("S07U")


class Raw(str):
    """JS source inserted as is by fill()."""


def fill(tpl, **vals):
    """@NAME → JSON value or Raw JS in a JS template; every @NAME must be given."""
    for k in sorted(vals, key=len, reverse=True):
        v = vals[k]
        tpl = tpl.replace("@" + k, v if isinstance(v, Raw) else json.dumps(v, ensure_ascii=False))
    left = re.findall(r"@[A-Z][A-Z0-9_]*", tpl)
    if left:
        raise KeyError(f"unfilled: {sorted(set(left))}")
    return tpl


def words(sc, table, shift=0):
    """const W = {name: scene-local frame of those words (minus shift for a later part of the scene)}."""
    return "const W = " + json.dumps({k: (sc.word(*v) if isinstance(v, tuple) else sc.word(v)) - shift for k, v in table.items()}) + ";\n"


# ------------------------------------------------------------------ the doors (S07T beats 1–8), their own stretch of world
DG, DXC = 4100, 960                     # their line (ground) and centre x
BWD, BHD, DWD, DHD = 520, 680, 380, 290  # a machine room: facade w × h, doorway w × h (bottom centre)
DOORS = [[DXC - 610, "AWS", "Amazon"], [DXC, "Azure", "Microsoft"], [DXC + 610, "Google Cloud", "Google"]]
C0 = {"cx": DXC - 40, "cy": DG - 360, "z": 0.92}          # wide on the three doors, the sign above, the plate below the line
CP = {"cx": DOORS[0][0], "cy": DG - 170, "z": 1.6}        # push toward the AWS door
ZE = 5.4                                                  # through the doorway: its frame passes outside the screen
CE = {"cx": DOORS[0][0], "cy": DG - DHD / 2, "z": ZE}
CARD_IN = {"x": CE["cx"] - 960 / ZE, "y": CE["cy"] - 540 / ZE, "s": 1 / ZE}   # the card hangs in the doorway: on screen at (0, 0, 1) when the push ends
SPLIT1 = 491                            # s07tb starts here: the card at home, identical picture
PUSH = (384, 432)
THRU = (436, SPLIT1 - 1)

S07TA = r"""
const CUT = S.cutaway({before: "assets/plates/before.png", after: "assets/plates/after.png"});
CUT.open(10);   // frame 0 = the story's last frame. Not 8 or 9: the clock renders frame n at n + 1e-4, and the draft renderer's first two captures show frames 1 and 2, so the plate must stay whole through frame 2; open ON 10, tag ON 16
S.g0 = 0;
S.future({x0: -500, y0: @DG - 1300, x1: 2500, y1: @DG + 600, seed: 71, n: 13});
S.cam.cut(0, @C0);
const ln = S.line({pts: [[-800, @DG], [2800, @DG]], z: 2}); ln.full(0);
// ---- the term card, hung inside the AWS doorway (behind the shutter until it rolls up)
const back = T2.div(S.world, {left: Bobo.px(@DOORS[0][0] - @DWD / 2), top: Bobo.px(@DG - @DHD), width: "@DWDpx", height: "@DHDpx", background: "#FAFAF7", zIndex: "8"});
const K = S.termCard({filled: ["browser-app"], lit: ["前端"], x: @CARD_IN.x, y: @CARD_IN.y, s: @CARD_IN.s, z: 9});
// ---- three machine rooms on the line (racks in their windows), shutters down, blank name plates
const rooms = @DOORS.map((d, i) => {
  const w = T2.div(S.world, {left: Bobo.px(d[0] - @BWD / 2), top: Bobo.px(@DG - @BHD), width: "@BWDpx", height: "@BHDpx", zIndex: "11"});
  const a = T2.svg(w, T2.art.room(@BWD, @BHD, @DWD, @DHD, 6, false), "0 0 @BWD @BHD", @BWD, @BHD, 0, 0);
  const g = i ? T2.svg(w, T2.art.room(@BWD, @BHD, @DWD, @DHD, 6, true), "0 0 @BWD @BHD", @BWD, @BHD, 0, 0) : null;
  const sh = T2.div(w, {left: Bobo.px((@BWD - @DWD) / 2), top: Bobo.px(@BHD - @DHD), width: "@DWDpx", height: "@DHDpx", overflow: "hidden", zIndex: "3"});
  const rt = T2.div(sh, {left: "0px", top: "0px", width: "@DWDpx", height: "@DHDpx"});   // carries the rattle (the roll-up tweens the shutter inside it)
  const sa = T2.svg(rt, T2.art.shutter(@DWD, @DHD, false), "0 0 @DWD @DHD", @DWD, @DHD, 0, 0);
  const sg = i ? T2.svg(rt, T2.art.shutter(@DWD, @DHD, true), "0 0 @DWD @DHD", @DWD, @DHD, 0, 0) : null;
  if (g) { S.init([g, sg], {opacity: 0}); S.set([g, sg], CUE.b07 + 3, {opacity: 1}); S.set([a, sa], CUE.b07 + 3, {opacity: 0}); }
  // name plate: a blank ink plate the size of the two-line face; it swings back and the name swings down (flip ON its frame)
  const sz = 56, es = 44, bw = 13.44, wz = Bobo.textW(d[1], sz, 900, 0.02), we = Bobo.textW(d[2], es, 900, 0.02);
  const W2 = bw + sz * 0.42 + Math.max(wz, we) + sz * 0.5, H2 = sz * 0.25 + sz + sz * 0.16 + es + sz * 0.3, py = @BHD - @DHD - 44 - H2;
  const blank = Bobo.mk("div", "bt-face", w, {left: Bobo.px((@BWD - W2) / 2), top: Bobo.px(py), width: Bobo.px(W2), height: Bobo.px(H2), zIndex: "4"});
  Bobo.mk("i", "", blank, {width: Bobo.px(bw), background: "#4B5563"});
  const sign = S.termSign({zh: d[1], en: d[2], x: (@BWD - W2) / 2, y: py, size: sz, band: "ink2", parent: w, z: 4});
  S.init(sign.el, {opacity: 0});
  const flip = (f) => { S.tween(blank, f - 13, f - 9, {rotationX: 0, transformPerspective: 900, transformOrigin: "50% 0%"}, {rotationX: -95}, "power3.in"); S.set(blank, f - 9, {opacity: 0}); sign.in(f, "flip", {dur: 9}); };
  return {w, sh: sa, rt, flip, sign};
});
rooms[0].flip(@AWS_F); rooms[1].flip(CUE.b04); rooms[2].flip(CUE.b05);   // each name lands as it is spoken
// 「三家」: the three shutters rattle in turn, right to left, so the count ends on the AWS door just before its name turns
const RAT = (f, f0) => { const u = f - f0; if (u < 0 || u >= 15) return 0; if (u < 4) return -24 * Math.sin(u / 8 * Math.PI); if (u < 10) { const v = (u - 4) / 6; return -24 * (1 - v * v); } return -5 * Math.sin((u - 10) / 5 * Math.PI); };
[[2, @SAN], [1, @SAN + 6], [0, @SAN + 12]].forEach((q) => T2.drive(S, rooms[q[0]].rt, (f) => ({y: RAT(f, q[1])})));
// the racks' LEDs blink (a function of the frame)
const leds = Array.from(S.world.querySelectorAll(".rk-led"));
S.each((f) => { const g = f + S.g0; leds.forEach((c, i) => { const on = Math.sin(g * 0.21 + i * 1.7) + Math.sin(g * 0.13 + i * 0.6) > -0.5; c.setAttribute("fill", on ? "#7FB77E" : "#FFFFFF"); }); });
// ---- 出租 hangs on the middle room; b02 雲端廠商 / Cloud provider flips down on two posts above the three
const tag = S.tag({text: @RENT, x: @BWD / 2, y: 40, size: 64, parent: rooms[1].w, z: 6}); tag.in(40);   // for rent: up by 「租」
const cp = S.termSign({zh: @CP_ZH, en: @CP_EN, x: @DXC, y: @DG - @BHD - 236, size: 72, anchor: "top", z: 7});
cp.in(CUE.b02, "flip");
const posts = T2.svg(S.world, '<path d="M-150 0 V70 M150 0 V70" stroke="#111827" stroke-width="4"/>', "-160 0 320 70", 320, 70, @DXC - 160, @DG - @BHD - 64, 6);
S.init(posts, {opacity: 0}); S.set(posts, CUE.b02 - 9, {opacity: 1});
// ---- b06 the Vortex 參考 plate comes in from the right edge (below the line); b07 it docks under the AWS door
const vp = S.vortexPlate({x: @VPX1, y: @DG + 40, z: 8}); vp.in(CUE.b06, "right");
S.tween(vp.el, CUE.b07 - 22, CUE.b07, {x: 0}, {x: @VPX0 - @VPX1}, "power3.inOut");
// ---- b07 the AWS shutter rolls up (the card hangs inside), the other two step back and grey
S.tween(rooms[0].sh, CUE.b07 - 4, CUE.b07 + 14, {y: 0}, {y: -@DHD}, "power2.inOut");
[rooms[1], rooms[2]].forEach((r) => S.tween(r.w, CUE.b07, CUE.b07 + 12, {scale: 1, transformOrigin: "50% 100%"}, {scale: 0.86}, "power2.out"));
// ---- 小單 looks from door to door (curious), at each name as it lands; hops aside under the AWS door as it opens
const D = S.dan({x: 120, y: @DG - 12, h: 220, pose: "curious", seed: 31});
D.look(4, 6, -4).walk(12, 44, {x: @DOORS[0][0], y: @DG - 12}).look(46, 0, -11).lean(46, 5, 6).hop(50, 60, {x: @DOORS[0][0], y: @DG - 12}, {peak: 30}).look(60, 3, -10);   // up to the AWS shutter, on tiptoe
D.look(64, 9, -7).lean(64, 0, 6).walk(66, 100, {x: @DXC + 40, y: @DG - 12}).look(102, -2, -11).lean(102, -5, 8);   // along to the middle door, up at 出租
D.look(CUE.b02 - 4, 0, -11).lean(CUE.b02 - 4, 0, 8);   // up at 雲端廠商 as it flips down
D.look(@SAN - 44, -9, -3).lean(@SAN - 44, 0, 6).walk(@SAN - 40, @SAN - 10, {x: @DOORS[0][0], y: @DG - 12}).look(@SAN - 8, 9, -5);   // back along to the AWS door, then down the row
D.look(@SAN + 1, 9, -6).look(@SAN + 7, 6, -8).look(@SAN + 13, 0, -11).lean(@SAN + 13, 0, 8);   // eyes follow the rattles home
D.pose(@AWS_F + 2, "happy").hop(@AWS_F + 4, @AWS_F + 14, {x: @DOORS[0][0], y: @DG - 12}, {peak: 24});
D.pose(CUE.b04 - 6, "curious").look(CUE.b04 - 6, 7, -8).lean(CUE.b04 - 6, 4, 8).look(CUE.b05 - 6, 9, -5).lean(CUE.b05 - 6, 9, 8);
D.look(CUE.b06 - 8, 9, 4).pose(CUE.b06 + 10, "neutral").lean(CUE.b06 + 4, 4, 10);
D.pose(CUE.b07 - 30, "happy").lean(CUE.b07 - 30, 0, 6).walk(CUE.b07 - 28, CUE.b07 + 6, {x: @DOORS[0][0] - 330, y: @DG - 12}).look(CUE.b07 + 8, 8, -6);   // runs left with the plate
// ---- camera: wide, then a push toward the AWS door, then through the doorway onto the card
S.cam.move(@PUSH[0], @PUSH[1], @CP, {ease: "inOut2"});
S.cam.move(@THRU[0], @THRU[1], @CE, {ease: "inOut2"});
"""


def s07ta_js():
    return fill(S07TA, DG=DG, DXC=DXC, BWD=BWD, BHD=BHD, DWD=DWD, DHD=DHD, DOORS=DOORS, C0=C0, CP=CP, CE=CE, CARD_IN=CARD_IN,
                PUSH=PUSH, THRU=THRU, RENT="出租", CP_ZH="雲端廠商", CP_EN="Cloud provider", AWS_F=ST.word("AWS"), SAN=ST.word("三家") - 12,
                VPX1=DXC + 40, VPX0=DOORS[0][0] - 300)


def net(seed, rect, n, step=120):
    """Faint future-network lines kept inside rect (x0, y0, x1, y1): explicit lines for S.future, so its SVG box is known
    (the frame check samples the group midpoint and flags SVG more than 120 px outside the frame)."""
    import random
    x0, y0, x1, y1 = rect
    R = random.Random(seed)
    lines, sts = [], []
    for _ in range(n):
        if R.random() < 0.55:
            x, y, d = x0, y0 + step * R.randint(1, max(1, int((y1 - y0) / step) - 1)), (1, 0)
        else:
            x, y, d = x0 + step * R.randint(1, max(1, int((x1 - x0) / step) - 1)), y0, (0, 1)
        pts = [[x, y]]
        for _k in range(6):
            L = step * R.randint(2, 4)
            t = L
            if d[0] > 0: t = min(t, x1 - x)
            if d[1] > 0: t = min(t, y1 - y)
            if d[1] < 0: t = min(t, y - y0)
            if t < step * 0.5:
                break
            x, y = x + d[0] * t, y + d[1] * t
            pts.append([x, y])
            if t < L:
                break
            d = R.choice([(1, 1), (1, -1), (0, 1)] if d[1] == 0 else [(1, 0), (1, 0), (0, 1)])
        if len(pts) > 1:
            lines.append(pts)
            sts += [p for p in pts[1:-1] if R.random() < 0.6]
    return {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "n": 0, "lines": lines, "stations": sts}


# ------------------------------------------------------------------ home: the card at (0, 0, 1), the order line under it
LY = 1400                                 # the order line; station pictures 1122–1342, plates from 1454 down
STN = [["counter", "前端", -520, "order", 0], ["bar", "後端", 290, "order", 0], ["ledger", "資料庫", 1006, "order", 0], ["stock", "儲存空間", 1766, "photo", -320]]
PIC = lambda x: {"x": x - 150, "y": LY - 278, "w": 300, "h": 220}   # a station picture's rect (kit: node r 24, 34 gap, 300 × 220)
PY0, PY1 = 740, 1214                      # inside panels: in front of the card's lower band, right under a column
PB = {"x": 30, "y": PY0, "w": 518, "h": PY1 - PY0}                    # the bar, opened, under the 後端 column (card x 48–532)
DH = 176                                  # 小單 (≥ 108 px on screen in the widest shot, z 0.62)
DX_BAR = 470                              # where 小單 stands at the bar (left of the bracket stem; clear of the corner in every framing)
LINEUP = {"cx": 700, "cy": 800, "z": 0.62}   # the card over the line with all four stations
# settled framings keep every neighbour whole or wholly out, and the tag's corner (top-left 300 x 110) clear:
# with the card's band 2 on screen, the frame top falls between band 1 (to y 423) and band 2 (from 441) and the
# card's left edge sits right of x 300 on screen; otherwise the whole card is above the frame
BF = {"cx": 266.5, "cy": 1369, "z": 1.657}   # b10–b13: the bar, its sign, the chips beside it, 運算, 小單 (counter and ledger just out)
CW = {"cx": -32, "cy": 926, "z": 1.093}      # b14–b19: the 後端 column over the opened bar, 運算, the counter whole, the ledger out
HOLD = {"cx": 176, "cy": 1026, "z": 0.909}    # b20: column, bar, its sign, the bracket, the Vortex plate; counter and ledger whole
G1 = SPLIT1                                  # s07tb's frame 0 in the group (and in S07T)
NET_HOLD = net(17, (-930, 380, 1280, 1670), 9)       # stays (inside the hold framing + 120 px: the frame check's frame)
NET_LEFT = net(23, (-980, -120, 0, 380), 3)          # top-left of the lineup view, gone once off camera
NET_RIGHT = net(29, (1300, -120, 2300, 1680), 6)     # right of the lineup view, gone once off camera

S07TB = r"""
S.g0 = @G1;
S.termTag().show();
const NETS = [S.future(@NET_HOLD), S.future(@NET_LEFT), S.future(@NET_RIGHT)];
NETS.forEach((n) => Bobo.arrive(S, n.el, 56, "maskUp", {dur: 26}));      // the map's faint network is uncovered as the camera pulls back
const K = S.termCard({filled: ["browser-app"], lit: ["前端"], z: 9});
K.unlight("前端", 40); T2.texture(S, K);
const BA = K.tile("browser-app").el; S.each((f) => (BA.style.visibility = f >= 160 ? "hidden" : ""));   // band 1 is above the frame from here on (frame check)
// ---- b09 the order line under the card; the four station pictures pop along it; 小單 walks in and sets off for the bar
const LA = S.line({pts: [[-930, @LY], [1270, @LY]], z: 2}); LA.draw(34, 60);
const LB = S.line({pts: [[1270, @LY], [2700, @LY]], z: 2}); LB.draw(60, 72);
const stn = @STN.map((q) => S.station({kind: q[0], name: q[1], x: q[2], y: @LY, line: q[3], sign: 64, plate: {dx: q[4]}}));
stn.forEach((s, i) => s.pop(CUE.b09 - 24 + 8 * i));
[NETS[1].el, NETS[2].el, LB.el, stn[3].el].forEach((e) => S.set(e, 172, {display: "none"}));   // off camera from here on
const D = S.dan({x: -1280, y: @LY - 12, h: @DH, seed: 41, hidden: true});
D.show(46).walk(46, 72, {x: -760, y: @LY - 12}).look(74, 7, -2).walk(80, 158, {x: @DXB, y: @LY - 12});
S.cam.move(24, 70, @LINEUP, {ease: "inOut2"});
S.cam.move(82, 118, {cx: 700, cy: 1180, z: 0.7}, {ease: "inOut2"}); S.cam.move(118, 160, @BF, {ease: "inOut2"});   // down first, then in: no plate crosses the corner tab
// ---- b10 the bar's sign turns into 後端 / Back end; b11 the languages under it, one chip on each word
S.termSign({station: stn[1], en: @BACK_EN}).flip(CUE.b10);
const ch = S.choices({x: -290, y: 1454, label: @LANG_L, items: @LANGS, size: 44});   // beside the sign, left of it
ch.label(W.java - 10).pops([W.java, W.go, W.py]);
D.look(160, -6, 5).pose(205, "happy").look(205, 3, -8).lean(205, 4, 10).pose(W.java - 14, "neutral").lean(W.java - 14, 0, 8).look(W.java - 12, -3, 7);
// ---- b12 「用的全是 Go」: the Go chip lights tangerine ON 「Go」 and the small text-only Vortex 參考 mark snaps in right under it
ch.light(1, F.go);
const goC = ch.chip(1), VMW = Bobo.textW(@VM_TEXT, 40, 900, 0.02) + 38;
const vmG = S.vortexMark({x: -290 + parseFloat(goC.el.style.left) + (goC.w - VMW) / 2, y: @VMY, z: 7}); vmG.in(F.go + 7, "oversize", {dur: 6, from: 1.5});
ch.out(F.chipsOut, "mask"); vmG.out(F.chipsOut, "mask"); T2.signAway(S, stn[2], F.chipsOut + 4);   // the ledger's sign goes before the camera widens (it would pass under the corner tab)
D.look(F.vx, -8, 6).lean(F.vx, -3, 8);   // 「Vortex 的後端」 it turns to the chips
D.pose(F.go, "happy").lean(F.go + 1, -8, 5).lean(F.go + 8, 0, 8);   // a small nod toward the lit chip
// ---- b13 a finished program (a slip of code lines) hops off the bar and looks for somewhere to stand; b14 運算 / Compute, it steps under
const slipA = T2.div(S.world, {left: "0px", top: "0px", zIndex: "12"});
const slipS = T2.svg(slipA, T2.art.prog(), "-36 -94 72 96", 72, 96, -36, -94);
// 「寫好之後」 it pops up behind the bar and hops down; 「有地方跑」 off left along the line looking for a place, peers past the frame;
// 「負責跑程式的服務」 back right, looking up at the bar; b14 it steps under 運算
const hy = F.hy, fz = F.fz;
const SX = T2.kf([[F.em1, 330], [F.land, 30, "inOut2"], [hy, 30], [hy + 12, -90, "inOut2"], [hy + 16, -90], [hy + 28, -200, "inOut2"], [fz + 4, -200], [fz + 18, -60, "inOut2"], [fz + 20, -60], [fz + 34, 60, "inOut2"], [CUE.b14 + 2, 60], [CUE.b14 + 18, -100, "inOut2"], [F.inP0, -100], [F.inP1, 116, "inOut2"]]);
const SY = T2.kf([[F.em0, 1347], [F.em1, 1251, "out3"], [F.land, 1388, "in2"], [F.inP0, 1388], [F.inP1, 1038, "inOut2"]]);
const hop = (f, a, b, hh) => (f > a && f < b ? -hh * Math.sin(Math.PI * (f - a) / (b - a)) : 0);
const SR = T2.kf([[F.land, 0], [F.land + 4, -10], [hy - 2, -10], [hy + 2, -8], [hy + 28, -8], [hy + 32, -14], [hy + 38, -14], [fz + 3, 10], [fz + 6, 8], [fz + 34, 8], [fz + 38, 12], [CUE.b14 - 6, 12], [CUE.b14 - 2, -10], [CUE.b14 + 4, -8], [CUE.b14 + 18, -4], [CUE.b14 + 24, 0]]);
T2.drive(S, slipA, (f) => (f < F.em0 || f >= F.inP1 ? {o: 0} : {x: SX(f), y: SY(f) + hop(f, F.em1, F.land, 90) + hop(f, hy, hy + 12, 26) + hop(f, hy + 16, hy + 28, 26) + hop(f, fz + 4, fz + 18, 30) + hop(f, fz + 20, fz + 34, 30) + hop(f, CUE.b14 + 2, CUE.b14 + 18, 10) + hop(f, F.inP0, F.inP1, 130), r: SR(f)}));
S.each((f) => { const y = SY(f); slipS.style.clipPath = f < F.em1 ? "inset(0px 0px " + Math.max(0, y - 1249).toFixed(1) + "px 0px)" : "none"; });
const cs = S.termSign({zh: @COMP_ZH, en: @COMP_EN, x: -300, y: 1140, size: 56, z: 7}); cs.in(CUE.b14, "flip");
const csPost = T2.svg(S.world, '<path d="M0 0 V120" stroke="#111827" stroke-width="5"/>', "-4 0 8 120", 8, 120, -168, 1280, 6);
S.init(csPost, {opacity: 0}); S.set(csPost, CUE.b14 - 9, {opacity: 1});
D.pose(CUE.b13, "curious").look(CUE.b13, -8, -2).lean(CUE.b13, -6, 8).walk(hy + 4, hy + 26, {x: @DXB - 70, y: @LY - 12}).look(hy + 28, -9, -1).lean(hy + 28, -8, 8);   // a few steps after it
D.look(fz + 8, -7, -2).lean(fz + 8, -4, 8).look(CUE.b14 - 4, -9, -4).lean(CUE.b14 - 4, -9, 8);
D.pose(F.yun - 2, "happy").hop(F.yun, F.yun + 12, {x: @DXB - 70, y: @LY - 12}, {peak: 34}).look(F.yun + 14, -8, -3);   // 「運算」: it has its place
// ---- b15 widen to the bar and the card's 後端 column; the bar opens into its inside, in front of the card's lower band
S.cam.move(CUE.b15 - 56, CUE.b15 - 8, @CW, {ease: "inOut2"});
const PB = T2.panel(S, {src: @PIC_BAR, dst: @PB, z: 11}); PB.open(CUE.b15 - 18, 16); T2.cover(S, K, PB, ["儲存", "登入"], [[CUE.b15 - 18, F.close - 10]], [[CUE.b15 - 34, CUE.b15 - 18], [F.close - 10, F.close]]);
S.set(stn[1].pic, CUE.b15 - 34, {opacity: 0});
const I = PB.inner;
T2.svg(I, T2.art.jars(), "-4 -66 240 82", 240, 82, 22, 16);
T2.svg(I, T2.art.barTop(@PB.w), "0 0 @PBW 100", @PB.w, 100, 0, 376);
const tm = T2.svg(I, T2.art.treadmill(260), "-6 -100 320 182", 320, 182, 14, 198);
D.look(CUE.b15 - 48, -5, -9).lean(CUE.b15 - 48, -4, 10).pose(CUE.b15 - 48, "neutral");
K.fill("eks", CUE.b15).fill("ecs", CUE.b16);
// ---- b17 the program is packed into a box (a container); a second box follows; both run on the treadmill under EKS and ECS
const slipB = T2.div(I, {left: "86px", top: "298px", zIndex: "2"}); T2.svg(slipB, T2.art.prog(), "-36 -94 72 96", 72, 96, -36, -94);
T2.span(S, slipB, F.inP1, F.inP1 + 7);
const bx = [T2.box(S, I, 40, 186), T2.box(S, I, 150, 186)];
S.init([bx[0].w, bx[1].w], {opacity: 0});
S.set(bx[0].w, F.inP1, {opacity: 1}); Bobo.arrive(S, bx[0].fr, F.inP1 + 7, "maskUp", {dur: 7}); Bobo.arrive(S, bx[0].legs, F.inP1 + 7, "maskUp", {dur: 7}); Bobo.arrive(S, bx[0].lid, CUE.b17, "drop", {dur: 8, dist: 70});
Bobo.arrive(S, bx[1].w, F.box2, "left", {dur: 16, dist: 300});
T2.belt(S, tm, @G1 + CUE.b17); T2.jog(S, bx[0].bob, bx[0].legs, @G1 + F.box2, 0); T2.jog(S, bx[1].bob, bx[1].legs, @G1 + F.box2, 1.6);
// 「一個一個的容器裡跑」 the treadmill keeps running: the boxes slip back toward its end and catch up again, a closed loop
// (only ever back from their places, so box 2's tag never reaches the worker); left, not transform: the arrivals own that
const DRIFT = (f, a) => (f < a ? 0 : -17 * (1 - Math.cos(2 * Math.PI * (f - a) / 56)));
S.each((f) => { bx[0].w.style.left = (40 + DRIFT(f, F.run)).toFixed(2) + "px"; bx[1].w.style.left = (150 + DRIFT(f, F.run + 5)).toFixed(2) + "px"; });
D.pose(CUE.b17, "happy").look(CUE.b17, -8, -5);
D.walk(F.run - 2, F.run + 22, {x: 240, y: @LY - 12}).look(F.run + 24, -2, -10).lean(F.run + 24, -2, 8);   // over to watch the boxes run
// ---- b18 a tag 第 3 集 hangs from the boxes
const t3 = S.tag({text: @EP3, x: 90, y: 4, size: 40, len: 22, parent: bx[1].bob, z: 6}); S.init(t3.tagEl, {xPercent: -40}); t3.in(CUE.b18);
// ---- b19 Lambda lands; under it a small worker asleep on a stool (no treadmill); b20 a token comes in on the line: it wakes, runs, sleeps
K.fill("lambda", CUE.b19);
const wk = T2.worker(S, I, 360, 272, {k: 1.2, wake: CUE.b20, down: CUE.b20 + 10, run: CUE.b20 + 26, back: CUE.b20 + 34, home: CUE.b20 + 48, up: CUE.b20 + 58, sleep: CUE.b20 + 66, dx: 60});
Bobo.arrive(S, wk.wrap, CUE.b19 + 8, "maskUp", {dur: 10});
const tokA = T2.div(S.world, {left: "0px", top: "0px", zIndex: "12"}); T2.svg(tokA, T2.art.token(), "-22 -54 44 56", 62, 78, -31, -76);
const TX = T2.kf([[CUE.b20 - 44, -1000], [CUE.b20 - 12, 430, "out2"], [CUE.b20 - 2, 440, "inOut2"]]), TY = T2.kf([[CUE.b20 - 12, @LY - 12], [CUE.b20 - 2, 1116, "inOut2"]]);   // in along the line from past the frame's left edge
T2.drive(S, tokA, (f) => (f < CUE.b20 - 44 || f >= CUE.b20 - 2 ? {o: 0} : {x: TX(f), y: TY(f) + hop(f, CUE.b20 - 12, CUE.b20 - 2, 70)}));
const tokB = T2.div(I, {left: "0px", top: "0px", zIndex: "5"}); T2.svg(tokB, T2.art.token(), "-22 -54 44 56", 62, 78, -31, -76);
T2.drive(S, tokB, (f) => { if (f < CUE.b20 - 2) return {o: 0}; if (f < CUE.b20 + 10) return {x: 410, y: 376}; if (f < CUE.b20 + 26) { const p = wk.pos(f); return {x: p.x, y: p.y + 40}; } const u = Math.min(1, (f - CUE.b20 - 26) / 4); return {x: 488, y: 338 + 38 * u * u}; });
D.look(CUE.b18 - 6, 3, -9);   // up at the tag
// 「省事」 back under the sleeping worker; 「平常不佔機器」 it nods off too; the token startles it awake
D.pose(CUE.b19, "curious").look(CUE.b19, 2, -10).walk(F.sheng - 4, F.sheng + 22, {x: @DXB, y: @LY - 12}).look(F.sheng + 24, -6, -8).lean(F.sheng + 24, -3, 8);
D.pose(F.ping + 6, "asleep").lean(F.ping + 4, -8, 22).pose(CUE.b20, "alarmed").lean(CUE.b20, 3, 4).lean(CUE.b20 + 6, 0, 8).pose(CUE.b20 + 20, "happy").look(CUE.b20 + 20, -6, -3);
// ---- b21 a bracket ties the three tiles to the 後端 sign; the Vortex 參考 plate sits small beside the column; hold
const brS = T2.svg(S.world, '<path class="b1" d="M50 726 V735 H530 V726"/><path class="b2" d="M530 735 H556 V1454"/>', "40 716 530 748", 530, 748, 40, 716, 12);
brS.querySelectorAll("path").forEach((p, i) => { p.setAttribute("fill", "none"); p.setAttribute("stroke", "#111827"); p.setAttribute("stroke-width", "7"); p.setAttribute("pathLength", "100"); p.setAttribute("stroke-dasharray", "100 100"); p.setAttribute("stroke-dashoffset", "100"); p.style.strokeLinecap = "round"; p.style.strokeLinejoin = "round";
  S.tween(p, CUE.b21 - (i ? 12 : 20), CUE.b21 - (i ? 0 : 12), {attr: {"stroke-dashoffset": 100}}, {attr: {"stroke-dashoffset": 0}}, "power2.inOut"); });
const vp = S.vortexPlate({layout: "stack", x: -372, y: 560}); vp.in(CUE.b21 + 8, "left");   // level with the tiles: its slide stays below the tag
S.cam.move(CUE.b21 - 35, CUE.b21 - 3, @HOLD, {ease: "inOut2"});
D.hop(CUE.b21 + 11, CUE.b21 + 25, {x: @DXB, y: @LY - 12}, {peak: 40}).look(CUE.b21 + 27, -7, -4);
// ---- (pad, after the last word) the 後端 stop folds away: bracket, 運算, the plate, the bar's inside, its sign; 小單 looks on down the line
Bobo.leave(S, brS, F.fold, "mask", {dur: 6}); cs.out(F.fold + 2, "flip"); S.set(csPost, F.fold + 2, {opacity: 0}); vp.out(F.fold + 6, "left");
t3.out(F.fold + 2, "flip", {dur: 4}); PB.close(F.close, 10); S.set(stn[1].pic, F.close, {opacity: 1}); T2.signAway(S, stn[1], F.close + 4);
D.look(F.close + 4, 7, -3).lean(F.close + 4, 0, 8);
"""


def s07tb_frames():
    """Every S07TB frame that is not a cue itself, derived from the cues and the narration's words (s07tb-local)."""
    c = lambda n: ST.cue(n) - G1
    w = lambda t, after=0: ST.word(t, after=after) - G1 if after else ST.word(t) - G1
    end = ST.dur - G1                                    # s07tb's length
    assert ST.speech_end - G1 < end - 31, "the pad fold must start after the last word"
    return {
        "vx": w("Vortex", 11), "go": w("Go", 12),          # b12: 「Vortex 的後端，用的全是 Go」
        "chipsOut": c(15) - 68,                          # chips, mark and the ledger's sign go before the widen
        "em0": c(13) - 12, "em1": c(13) - 2, "land": c(13) + 16,   # 「寫好之後」 the slip pops up behind the bar, hops down
        "hy": w("有地方跑"), "fz": w("負責"),               # its wander: off left, then back right
        "yun": w("運算"),
        "inP0": c(17) - 27, "inP1": c(17) - 9,           # it hops into the bar's inside, then the box closes on b17
        "box2": c(17) + 22, "run": w("裡跑") + 4,
        "sheng": w("省事"), "ping": w("平常"),
        "fold": end - 31, "close": end - 17,             # the pad fold (after the last word)
    }


def s07tb_js():
    w = words(ST, {"java": "Java", "go": ("Go", 11), "py": "Python"}, shift=G1)
    F = s07tb_frames()
    return w + "const F = " + json.dumps(F) + ";\n" + fill(S07TB, G1=G1, LY=LY, STN=STN, DH=DH, DXB=DX_BAR, LINEUP=LINEUP, BF=BF, CW=CW, HOLD=HOLD,
                    NET_HOLD=NET_HOLD, NET_LEFT=NET_LEFT, NET_RIGHT=NET_RIGHT, BACK_EN="Back end", LANG_L="常用的語言",
                    LANGS=["Java", "Go", "Python"], COMP_ZH="運算", COMP_EN="Compute", PIC_BAR=PIC(290), PB=PB, PBW=PB["w"], EP3="第 3 集",
                    VM_TEXT="Vortex 參考", VMY=1600)   # the mark under the chips row (its foot clears the caption band in the BF framing)


_FB = s07tb_frames()
SFX_B = [
    (G1 + 56, "whoosh", "pull back from the card to the map below it"),
    (ST.cue(9) - 24, "chime", "station 前端 pops on the line"),
    (ST.cue(9) - 16, "chime", "station 後端 pops"),
    (ST.cue(9) - 8, "chime", "station 資料庫 pops"),
    (ST.cue(9), "chime", "station 儲存空間 pops"),
    (ST.cue(10), "flap", "the bar's sign flips to 後端 / Back end"),
    (ST.word("Java"), "pop", "chip Java"),
    (ST.word("Go", after=11), "pop", "chip Go"),
    (ST.word("Python"), "pop", "chip Python"),
    (G1 + _FB["go"], "tick", "chip Go lights tangerine on 「用的全是 Go」"),
    (G1 + _FB["go"] + 7, "tap", "the small Vortex 參考 mark snaps in under the Go chip"),
    (G1 + _FB["em0"], "pop", "the program slip pops up behind the bar"),
    (G1 + _FB["land"], "tap", "the slip lands on the line"),
    (ST.cue(14), "flap", "運算 / Compute flips down"),
    (ST.cue(15) - 18, "slide", "the bar opens into its inside"),
    (ST.cue(15), "tick", "EKS snaps into the card"),
    (ST.cue(16), "tick", "ECS snaps into the card"),
    (ST.cue(17), "stamp", "the box closes over the program"),
    (G1 + _FB["box2"], "slide", "a second box slides onto the treadmill"),
    (ST.cue(18), "tap", "tag 第 3 集 swings in"),
    (ST.cue(19), "tick", "Lambda snaps into the card"),
    (ST.cue(20) - 2, "pop", "a token hops up to the sleeping worker"),
    (ST.cue(20), "step", "the worker wakes and runs"),
    (ST.cue(20) + 58, "tap", "the worker sits back down"),
    (ST.cue(21), "write", "the bracket draws to the 後端 sign"),
    (ST.cue(21) + 8, "slide", "Vortex 參考 plate slides in beside the column"),
    (G1 + _FB["fold"] + 8, "slide", "after the last word the 後端 stop folds away: bracket, 運算, plate, the bar's inside"),
]


SFX_A = [
    (3, "flap", "cutaway: the flap wipe opens the canvas"),
    (40, "tap", "出租 swings in on the middle machine room"),
    (60, "tap", "小單 lands from tiptoe at the AWS shutter"),
    (ST.cue(2), "flap", "雲端廠商 / Cloud provider flips down"),
    (ST.word("AWS"), "flap", "door 1 plate flips to AWS (on the spoken name)"),
    (ST.cue(4), "flap", "door 2 plate flips to Azure"),
    (ST.cue(5), "flap", "door 3 plate flips to Google Cloud"),
    (ST.cue(6), "slide", "Vortex 參考 plate comes in from the right"),
    (ST.cue(7), "tap", "the plate latches under the AWS door"),
    (ST.cue(7) + 8, "slide", "the AWS shutter rolls up; the other two step back"),
    (THRU[0] + 14, "whoosh", "through the AWS doorway onto the term card"),
]

# ------------------------------------------------------------------ S07U: the ledger (two pages), then on to the shelves with the board, then the whole card
G2 = SU.start                              # 1626: S07U's frame 0 in the group
SLIDE = 760                                 # the board slides with the camera as 小單 walks on: 儲存 then sits over the shelves
PLL = {"x": 450, "y": PY0, "w": 540, "h": PY1 - PY0}     # the ledger's left page: 關聯式 (under Aurora); right of the bar's picture
PLR = {"x": 1005, "y": PY0, "w": 591, "h": PY1 - PY0}    # its right page: NoSQL (under DynamoDB); left of the shelves' picture
PS = {"x": 1037, "y": PY0, "w": 833, "h": PY1 - PY0}     # the stockroom, opened, right of the 儲存 rail and the S3 slot (after the slide)
HOLD_T = {"cx": HOLD["cx"], "cy": 1634, "z": HOLD["z"]}  # straight down off the card (its headers rise at x > 300: clear of the tag)
LF = {"cx": 1028, "cy": 1368, "z": 1.66}    # b01: the ledger, its sign, 小單 (card above the frame; bar and shelves wholly out)
LP2_OUT = {"cx": 668.5, "cy": 1570, "z": 1.024}  # out along the line (card still above), then straight up onto it
LP2 = {"cx": 668.5, "cy": 959.5, "z": 1.024}     # b02–b12: band 2 whole, card's left edge at x 300, both pages, bar picture; shelves out
LW = {"cx": 668.5 + SLIDE, "cy": 959.5, "z": 1.024}   # b13: along the line with the board (it stays put on screen)
SF = {"cx": 1444, "cy": 1272, "z": 1.0}     # b14–b18: 儲存 column and the stockroom, the ledger picture, the shelves' sign, 小單
SF2 = {"cx": 1408, "cy": 1272, "z": 1.0}    # 「存進去」: a step left after 小單 (frame from x 448: the bar's picture, to 440, stays out)
FINAL = {"cx": 1538, "cy": 530, "z": 0.92}  # the whole card (names 37 px), pictures beside the rails, 小單 on the line's spur at right
NET_FAR = net(31, (2300, -120, 3200, 1680), 6)
NET_TOP = net(37, (300, -120, 1300, 380), 3)
DX_LED = 1220                               # 小單 at the ledger; then under the left page (700), the right page (1180), the shelves (1180 + SLIDE)

S07U = r"""
S.g0 = @G2;
const CUT = S.cutaway({after: "assets/plates/after.png"}); CUT.tag.show();
[@NET_HOLD, @NET_LEFT, @NET_RIGHT, @NET_FAR, @NET_TOP].forEach((n) => S.future(n));
const K = S.termCard({filled: ["browser-app", "eks", "ecs", "lambda"], z: 9});
const BA = K.tile("browser-app").el; S.each((f) => (BA.style.visibility = f < 1338 ? "hidden" : ""));   // above the frame until the whole card
S.cam.cut(0, @HOLD);
// ---- frame 0 = S07T's last frame: the line, the stations (bar's and ledger's signs away), 小單 at the bar looking on
S.line({pts: [[-930, @LY], [1270, @LY]], z: 2}).full(0); S.line({pts: [[1270, @LY], [3200, @LY]], z: 2}).full(0);
const stn = @STN.map((q) => S.station({kind: q[0], name: q[1], x: q[2], y: @LY, line: q[3], sign: 64, plate: {dx: q[4]}, hidden: false}));
const post = (i) => stn[i].el.querySelector(".bb-post");
S.init([stn[1].plateBox, post(1)], {opacity: 0});
[2, 3].forEach((i) => S.init([stn[i].plate, post(i)], {opacity: 0}));   // their signs flip in on their words
const D = S.dan({x: @DXB, y: @LY - 12, h: @DH, seed: 41, pose: "happy"}); D.look(-20, 7, -3, 1);
// ---- 0–34 小單 walks on to the ledger: the camera drops straight off the card, then along the line; b01 資料庫 / Database・DB
D.walk(6, 34, {x: @DXL, y: @LY - 12}).look(36, -4, 6).pose(36, "neutral");
S.cam.move(2, 16, @HOLD_T, {ease: "inOut2"}); S.cam.move(16, 34, @LF, {ease: "inOut2"});
S.termSign({station: stn[2], en: @DB_EN}).flip(CUE.b01); S.set(post(2), CUE.b01 - 9, {opacity: 1});
T2.signAway(S, stn[2], 84);   // its job is done once the pages open (it would sit cut at the frame's foot)
// ---- b02 the ledger opens; its two pages part into two pictures; b03 關聯式資料庫 / SQL; b04 the rows snap into a ruled table
const PL = T2.panel(S, {src: @SRC_L, dst: @PLL, z: 11}), PR = T2.panel(S, {src: @SRC_R, dst: @PLR, z: 11});
PL.open(CUE.b02 - 3, 16); PR.open(CUE.b02 + 1, 16); S.set(stn[2].pic, CUE.b02 - 19, {opacity: 0});
T2.cover(S, K, PL, ["訊息"], [[CUE.b02 + 1, 880]], [[CUE.b02 - 19, CUE.b02 + 1], [870, 880]]); T2.cover(S, K, PR, [], [], [[CUE.b02 - 15, CUE.b02 + 1], [870, 880]]);
S.cam.move(62, 76, @LP2_OUT, {ease: "inOut2"}); S.cam.move(76, 92, @LP2, {ease: "inOut2"});   // out along the line, then straight up onto the card
D.look(CUE.b02, -2, -9).pose(CUE.b02 + 6, "happy").walk(150, 190, {x: 700, y: @LY - 12}).look(192, 2, -9);
const L = PL.inner;
S.termSign({zh: @REL_ZH, en: "SQL", x: 20, y: 14, size: 48, parent: L, z: 3}).in(CUE.b03, "flip");
const TC = [[0, 80], [80, 220], [220, 410], [410, 520]];
const tb = T2.div(L, {left: "10px", top: "150px", width: "520px", height: "158px", zIndex: "2"});
const hb = T2.div(tb, {left: "0px", top: "0px", width: "520px", height: "50px", background: "#C9A27E", border: "3px solid #111827", borderRadius: "8px 8px 0 0", boxSizing: "border-box"});
const grid = T2.svg(tb, '<path d="M1.5 48 V156.5 H518.5 V48 M80 50 V158 M220 50 V158 M410 50 V158 M0 86 H520 M0 122 H520" fill="none" stroke="#111827" stroke-width="3"/>', "0 0 520 158", 520, 158, 0, 0, 4);
@HEADS.forEach((t, i) => { const e = T2.div(tb, {left: (TC[i][0] + 14) + "px", top: "5px", fontSize: "40px", fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", color: "#111827", zIndex: "5"}); e.textContent = t; Bobo.arrive(S, e, CUE.b04 + 3 * i, "flip", {dur: 8}); Bobo.leave(S, e, 869, "flip", {dur: 4}); });
Bobo.arrive(S, hb, CUE.b04, "flip", {dur: 8}); Bobo.arrive(S, grid, CUE.b04, "mask", {dur: 8});
const LOOSE = [[-18, -46, -5], [24, -14, 4], [-10, 18, -3]];
[0, 1, 2].forEach((i) => { const r = T2.div(tb, {left: "0px", top: (50 + 36 * i) + "px", width: "520px", height: "36px", zIndex: "1", background: "#FFFFFF", border: "3px solid #E5E7EB", borderRadius: "4px", boxSizing: "border-box"}); T2.svg(r, T2.art.bars(7 * i + 5, TC, 15, 7), "0 0 520 36", 514, 30, 0, 0);
  S.init(r, {x: LOOSE[i][0], y: LOOSE[i][1], rotation: LOOSE[i][2]}); S.tween(r, CUE.b04 - 12 + 2 * i, CUE.b04 - 4 + 2 * i, {x: LOOSE[i][0], y: LOOSE[i][1], rotation: LOOSE[i][2]}, {x: 0, y: 0, rotation: 0}, "back.out(1.6)"); });
D.pose(CUE.b04, "happy").hop(CUE.b04 + 2, CUE.b04 + 14, {x: 700, y: @LY - 12}, {peak: 36});
// ---- b05 b06 the common ones: MySQL, PostgreSQL; b07 Aurora lands in the 資料庫 column, a small Vortex 參考 mark beside it
S.choices({x: 10, y: 322, label: @COMMON, items: ["MySQL", "PostgreSQL"], size: 44, parent: L, z: 3}).label(CUE.b05 - 12).pops([CUE.b05, CUE.b06]);
K.fill("aurora", CUE.b07);
const vm = S.vortexMark({x: 770, y: 612, z: 12}); vm.in(CUE.b07 + 8, "mask"); vm.out(CUE.b11 - 10, "mask");   // in the free slot beside Aurora until DynamoDB comes
D.look(CUE.b05 - 6, -2, 8).lean(CUE.b06 + 10, 9, 6).lean(CUE.b06 + 17, -9, 8).lean(CUE.b06 + 26, 0, 7).look(CUE.b07 - 4, -2, -10);   // a happy wiggle under the chips (a hop would reach them)
// ---- b08 NoSQL on the right page; b09 loose cards of different shapes drop into an open box; b10 the box becomes a row, more coming from the right
const R = PR.inner;
S.termSign({zh: "NoSQL", x: 20, y: 14, size: 48, parent: R, state: "one", z: 3}).in(CUE.b08, "flip");
D.walk(468, 500, {x: 1180, y: @LY - 12}).pose(CUE.b09 - 14, "curious").look(CUE.b09 - 14, -6, -8).pose(CUE.b10, "happy");
// 「擴充」 it hops as the cards keep coming; 「AWS 上最有名的是」 it walks back under the 資料庫 column and looks up at the free slot
D.look(CUE.b10 + 4, 4, -8).hop(@KUO + 2, @KUO + 14, {x: 1180, y: @LY - 12}, {peak: 30}).look(@KUO + 16, 5, -7);
D.walk(@AWSU - 5, @AWSU + 27, {x: @DXD, y: @LY - 12}).pose(@AWSU + 29, "curious").look(@AWSU + 29, -3, -11).lean(@AWSU + 29, -3, 8);
const crate = (x) => { const w = T2.div(R, {left: x + "px", top: "250px", width: "160px", height: "150px", zIndex: "6"}); T2.svg(w, T2.art.crate(160, 150, true), "-14 -26 188 176", 188, 176, -14, -26); return w; };
crate(20); [196, 372, 548].forEach((x, i) => Bobo.arrive(S, crate(x), CUE.b10 - 12 + 6 * i, "right", {dur: 14, dist: 600 - x}));
const card = (x, y, w, h, n, f) => { const c = T2.div(R, {left: x + "px", top: y + "px", width: w + "px", height: h + "px", zIndex: "2"}); T2.svg(c, T2.art.card(w, h, n), "0 0 " + w + " " + h, w, h, 0, 0); Bobo.arrive(S, c, f, "drop", {dur: 10, dist: 300}); };
@CARDS.forEach((q) => card(...q));
// ---- b11 DynamoDB; b12 使用者 組織 設備 slide into the DynamoDB box on their words; the Vortex 參考 plate beside them
K.fill("dynamodb", CUE.b11);
@RECS.forEach((q, i) => { const c = T2.div(R, {left: "25px", top: q[2] + "px", width: "150px", height: "56px", background: "#FFFFFF", border: "3px solid #111827", borderRadius: "8px", boxSizing: "border-box", zIndex: String(3 + i)});
  const t = T2.div(c, {left: "12px", top: "5px", fontSize: "40px", fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", color: "#111827"}); t.textContent = q[0]; Bobo.arrive(S, c, W[q[1]], "left", {dur: 12, dist: 420}); });
S.vortexPlate({layout: "stack", x: 250, y: 20, parent: R, z: 7}).in(W.vx, "right");   // on 「Vortex 的使用者…」: it is Vortex's data
D.pose(CUE.b11 + 2, "happy").lean(CUE.b11 + 2, 0, 8).walk(W.vx - 28, W.vx - 4, {x: @DXR, y: @LY - 12}).look(W.vx - 2, 3, -10).look(W.users - 4, 0, -11);   // over to the DynamoDB box for its records
D.lean(W.users + 6, 7, 10).look(W.org - 2, 1, -11);   // it leans in as the records arrive
D.lean(W.dev + 4, 0, 4).hop(W.dev + 6, W.dev + 18, {x: @DXR, y: @LY - 12}, {peak: 36}).look(W.dev + 20, 2, -9);   // all three in: a hop
D.lean(W.zhu + 2, -6, 6).lean(W.zhu + 10, 0, 8);   // 「主要就記在這裡」 a nod
// ---- the pages fold back; b13 小單 walks on to the shelves; the board slides along with the camera (it stays put on screen); then down
PL.close(880, 10); PR.close(880, 10); S.set(stn[2].pic, 880, {opacity: 1});
D.walk(896, 936, {x: 1180 + @SLIDE, y: @LY - 12}).look(938, -4, 6).pose(938, "neutral");
S.cam.move(896, 936, @LW, {ease: "inOut2"}); K.place(896, 936, {x: @SLIDE, y: 0, s: 1});
S.cam.move(938, 952, @SF, {ease: "inOut2"});   // straight down: the card's text stays right of the tag
// ---- b14 儲存空間 / 物件儲存 Object storage; the shelves open beside the 儲存 column; b15 a tea photo wrapped whole; b16 A-12, onto the shelf
S.termSign({station: stn[3], en: @OBJ_EN}).flip(CUE.b14); S.set(post(3), CUE.b14 - 9, {opacity: 1});
const PS = T2.panel(S, {src: @PIC_STK, dst: @PS, z: 11}); PS.open(1006, 16); S.set(stn[3].pic, 990, {opacity: 0});
T2.cover(S, K, PS, ["登入", "訊息"], [[1006, 1340]], [[990, 1006], [1340, 1350]]);
const P3 = PS.inner;
const cart = (y, items) => '<g transform="translate(0 ' + y + ')" stroke="#111827" stroke-width="4" stroke-linejoin="round">' + items.map((c) => T2.art.carton(c[0], c[1], c[2], c[3])).join("") + "</g>";
T2.svg(P3, T2.art.shelves(530, 474, [130, 290, 440]) + cart(290, [[44, 80, 90, "#FFFFFF"], [134, 56, 64, "#C9A27E"], [360, 120, 100, "#C9A27E"]]) + cart(440, [[44, 110, 90, "#C9A27E"], [170, 90, 110, "#FFFFFF"], [276, 120, 84, "#C9A27E"], [410, 70, 70, "#FFFFFF"]]), "0 0 530 474", 530, 474, 0, 0);
T2.svg(P3, '<g stroke="#111827" stroke-width="4" stroke-linejoin="round"><rect x="560" y="290" width="260" height="16" rx="5" fill="#C9A27E"/><path d="M584 306 V474 M796 306 V474" fill="none" stroke-width="6"/></g>', "0 0 833 474", 833, 474, 0, 0);
const pc = T2.div(P3, {left: "620px", top: "190px", width: "130px", height: "100px", zIndex: "3"});
T2.svg(pc, T2.art.photo(130, 100), "0 0 130 100", 130, 100, 0, 0);
const fl = [0, 1].map((i) => T2.svg(pc, T2.art.paper(66, 100), "0 0 66 100", 66, 100, i ? 64 : 0, 0));
const strg = T2.svg(pc, '<path d="M65 0 V100 M0 50 H130" fill="none" stroke="#111827" stroke-width="5" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100"/>', "0 0 130 100", 130, 100, 0, 0);
const lab = T2.div(pc, {left: "7px", top: "21px", padding: "6px 10px", background: "#FFFFFF", border: "3px solid #111827", borderRadius: "6px", fontSize: "40px", fontWeight: "900", lineHeight: "1", color: "#111827", whiteSpace: "nowrap", zIndex: "3"}); lab.textContent = @A12;
Bobo.arrive(S, pc, 1026, "drop", {dur: 10, dist: 160});
S.init(fl, {opacity: 0}); S.set(fl[0], CUE.b15 - 16, {opacity: 1}); S.set(fl[1], CUE.b15 - 12, {opacity: 1});
S.tween(fl[0], CUE.b15 - 16, CUE.b15 - 8, {rotationY: -100, transformPerspective: 600, transformOrigin: "0% 50%"}, {rotationY: 0}, "power2.out");
S.tween(fl[1], CUE.b15 - 12, CUE.b15 - 4, {rotationY: 100, transformPerspective: 600, transformOrigin: "100% 50%"}, {rotationY: 0}, "power2.out");
S.tween(strg.querySelector("path"), CUE.b15 - 6, CUE.b15, {attr: {"stroke-dashoffset": 100}}, {attr: {"stroke-dashoffset": 0}}, "power2.inOut");
Bobo.arrive(S, lab, CUE.b16, "oversize", {dur: 6, from: 1.5});
S.tween(pc, CUE.b16 + 4, CUE.b16 + 24, {x: 0}, {x: -415}, "power2.inOut");
D.pose(CUE.b15 - 10, "curious").look(CUE.b15 - 10, -8, -4).pose(CUE.b16, "happy");
// 「當成一個物件」 小單 comes over under the table to see the parcel; it watches it slide onto the shelf
D.walk(W.wujian - 30, W.wujian - 6, {x: 1720, y: @LY - 12}).look(W.wujian - 4, -2, -10).look(CUE.b16 + 8, -9, -6);
// 「存進去」 小單 follows the parcel in under the shelves, toward the 儲存 column; the camera eases a step after it (the bar's picture stays out)
D.look(@CUN - 6, -9, -4).walk(@CUN, @CUN + 32, {x: @DXS, y: @LY - 12}); S.cam.move(@CUN - 2, @CUN + 34, @SF2, {ease: "inOut2"});
// ---- b17 「AWS 的物件儲存叫」: 小單 looks up at the empty 儲存 slot, which pulses; it stretches up; S3 lands on its name; b18 photo and video crates beside it
D.pose(CUE.b17 - 4, "curious").look(CUE.b17 - 4, -9, -8); K.pulseEmpty(CUE.b17 + 10, {keys: ["儲存"]});
D.lean(@JIAO - 2, -7, 12).look(@JIAO, -10, -9);
K.fill("s3", W.s3);
const gd = T2.svg(S.world, '<path d="M944 960 H1236" fill="none" stroke="#4B5563" stroke-width="7" stroke-dasharray="0 18" style="stroke-linecap:round"/>', "930 950 320 20", 320, 20, 930, 950, 12);
Bobo.arrive(S, gd, W.s3 + 14, "mask", {dur: 12}); S.set(gd, 1336, {opacity: 0}); K.tile("s3").light(W.s3 + 14); K.tile("s3").unlight(1336);   // S3 is this stockroom: a guide to the parcel it keeps
D.pose(W.s3 + 4, "happy").lean(W.s3 + 2, 0, 6).hop(W.s3 + 6, W.s3 + 18, {x: @DXS, y: @LY - 12}, {peak: 30});
[["photo", W.photo, 30], ["video", W.video, 150]].forEach((q) => { const c = T2.div(P3, {left: q[2] + "px", top: "40px", width: "110px", height: "90px", zIndex: "4"}); T2.svg(c, T2.art.fileCrate(110, 90, q[0]), "0 0 110 90", 110, 90, 0, 0); Bobo.arrive(S, c, q[1], "right", {dur: 14, dist: 833 - q[2]}); });
D.look(W.photo - 6, -4, -10).pose(W.video + 12, "neutral").walk(W.video + 15, W.video + 45, {x: @DXP, y: @LY - 12}).look(W.video + 47, -6, -6);   // 「多半放在這裡」 and on toward the spur
// ---- b19 the whole card: 小單 climbs the line's spur beside it, alarmed at the wall of names, then shrugs into happy
PS.close(1350, 10); S.set(stn[3].pic, 1350, {opacity: 1});
const SP = S.line({pts: [[@DXP, @LY], [2452, @LY], [2452, 880], [2392, 880]], z: 3});
D.ride(1340, 1390, SP, 0, SP.L, {lay: true}).pose(1390, "alarmed").look(1390, -8, -4).lean(1390, -6, 6);   // it comes up the spur after the camera lands
D.pose(1406, "happy").lean(1406, 0, 8).hop(1408, 1422, {x: 2392, y: 868}, {peak: 56}).lean(1428, -8, 12).lean(W.mei + 2, 0, 10);   // 「不用背」 a big hop of relief; 「只要記得」 it leans in to the headers
S.cam.move(1338, 1372, @FINAL, {ease: "inOut2"});
// ---- b20 the headers light one by one; each role's station picture pops in beside its rail
@LIT.forEach((q) => { K.light(q[0], W[q[1]]); const p = Bobo.mk("div", "bb-pic", S.world, {left: q[3] + "px", top: q[4] + "px", width: "220px", height: "161px", zIndex: "8"});
  Bobo.svgBox(p, Bobo.pic(q[2]), "0 0 300 220", 214, 155, 0, 0); Bobo.arrive(S, p, W[q[1]] + 4, "pop", {dur: 8, from: 1.3}); D.look(W[q[1]] - 4, q[5], -4); });
// ---- (pad) the flap wipe closes back onto the story's next frame
CUT.close();
"""


def s07u_js():
    w = words(SU, {"vx": ("Vortex", 11), "zhu": "主要", "wujian": ("物件", 15), "users": "使用者", "org": "組織", "dev": "設備", "s3": "S3", "photo": "照片", "video": "影片",
                   "mei": "每個名字", "dou": "都對得", "zhe": "這四個", "jiao": "角色"})
    b, c9 = SU.cue(10), SU.cue(9)
    cards = [[30, 196, 90, 60, 2, c9 - 16], [102, 156, 70, 100, 5, c9 - 6], [46, 206, 120, 56, 3, c9 + 4],
             [286, 214, 60, 72, 4, b + 18], [212, 228, 110, 60, 2, b + 25], [446, 210, 72, 80, 4, b + 39], [390, 232, 90, 56, 3, b + 53],
             [226, 200, 84, 70, 3, b + 67], [566, 226, 110, 60, 2, b + 81], [392, 198, 96, 64, 3, b + 95], [262, 236, 80, 50, 2, b + 109]]   # 資料再多: they keep coming
    recs = [["使用者", "users", 196], ["組織", "org", 146], ["設備", "dev", 96]]
    lit = [["前端", "mei", "counter", 534, 141, -8], ["後端", "dou", "bar", 534, 441, -8], ["資料庫", "zhe", "ledger", 2348, 441, 2], ["儲存", "jiao", "stock", 534, 741, -8]]
    return w + fill(S07U, G2=G2, NET_HOLD=NET_HOLD, NET_LEFT=NET_LEFT, NET_RIGHT=NET_RIGHT, NET_FAR=NET_FAR, NET_TOP=NET_TOP, HOLD=HOLD, HOLD_T=HOLD_T,
                    LY=LY, STN=STN, DXB=DX_BAR, DXL=DX_LED, DH=DH, LF=LF, LP2_OUT=LP2_OUT, LP2=LP2, LW=LW, DB_EN="Database・DB",
                    SRC_L={"x": 856, "y": LY - 278, "w": 150, "h": 220}, SRC_R={"x": 1006, "y": LY - 278, "w": 150, "h": 220}, PLL=PLL, PLR=PLR,
                    REL_ZH="關聯式資料庫", HEADS=["誰", "哪家店", "點了什麼", "金額"], COMMON="常見的", CARDS=cards, RECS=recs, SLIDE=SLIDE,
                    OBJ_EN="物件儲存 Object storage", PIC_STK=PIC(1766), PS=PS, SF=SF, A12="A-12", FINAL=FINAL, LIT=lit,
                    KUO=SU.word("擴充"), AWSU=SU.word("AWS"), DXD=880, DXR=1100, CUN=SU.word("存進去"), JIAO=SU.word("物件儲存叫") + 3,
                    DXS=1300, DXP=1560, SF2=SF2)


SFX_U = [
    (SU.cue(1), "flap", "the ledger's sign flips in: 資料庫 / Database・DB"),
    (SU.cue(2), "slide", "the ledger opens; its two pages part"),
    (SU.cue(3), "flap", "關聯式資料庫 / SQL flips down"),
    (SU.cue(4) - 4, "tick", "the rows snap into the ruled table"),
    (SU.cue(5), "pop", "chip MySQL"),
    (SU.cue(6), "pop", "chip PostgreSQL"),
    (SU.cue(7), "tick", "Aurora snaps into the card"),
    (SU.cue(8), "flap", "NoSQL flips down on the right page"),
    (SU.cue(9) - 16, "tap", "a two-line card drops into the box"),
    (SU.cue(9) - 6, "tap", "a five-line card drops in"),
    (SU.cue(9) + 4, "tap", "a wide card drops in"),
    (SU.cue(10) - 12, "slide", "a second box slides in"),
    (SU.cue(10) - 6, "slide", "a third box"),
    (SU.cue(10), "slide", "a fourth box, running off the page"),
    (SU.cue(11), "tick", "DynamoDB snaps into the card"),
    (SU.word("使用者"), "slide", "record 使用者 slides into the box"),
    (SU.word("組織"), "slide", "record 組織"),
    (SU.word("設備"), "slide", "record 設備"),
    (SU.word("Vortex", after=11), "tap", "Vortex 參考 plate slides in beside the DynamoDB box on 「Vortex 的」"),
    (880, "slide", "the pages fold back into the ledger"),
    (910, "whoosh", "小單 walks on; the board slides along"),
    (SU.cue(14), "flap", "the shelves' sign flips in: 儲存空間 / 物件儲存 Object storage"),
    (1006, "slide", "the stockroom opens beside the 儲存 column"),
    (1026, "tap", "the tea photo drops onto the table"),
    (SU.cue(15) - 8, "write", "the paper folds round the photo, string tied"),
    (SU.cue(16), "stamp", "label A-12 slaps on"),
    (SU.cue(16) + 14, "slide", "the parcel slides onto the shelf"),
    (SU.word("S3"), "tick", "S3 snaps into the card on its name"),
    (SU.word("S3") + 14, "write", "a dotted guide ties the S3 tile to the A-12 parcel"),
    (SU.word("照片"), "slide", "the photo crate slides onto the shelf"),
    (SU.word("影片"), "slide", "the video crate slides on"),
    (1350, "whoosh", "pull back to the whole card; 小單 climbs the spur"),
    (SU.word("每個名字"), "flap", "header 前端 lights"),
    (SU.word("都對得"), "flap", "header 後端 lights"),
    (SU.word("這四個"), "flap", "header 資料庫 lights"),
    (SU.word("角色"), "flap", "header 儲存 lights"),
    (SU.dur - 9, "flap", "the flap wipe closes onto the story"),
]

# ------------------------------------------------------------------ write
(G.dir / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "t2kit.js", G.dir / "assets/t2kit.js")
terms.use(G)
G.add_script("assets/t2kit.js")
G.write_scene("s07ta", "S07T", s07ta_js(), start=0, dur=SPLIT1)
G.write_scene("s07tb", "S07T", s07tb_js(), start=SPLIT1, dur=ST.dur - SPLIT1)
G.write_scene("s07u", "S07U", s07u_js())
G.write_index("ch01 · group T2 (S07T–S07U 研發術語)")
for f, kind, note in SFX_A + SFX_B:
    G.sfx("S07T", f, kind, note)
for f, kind, note in SFX_U:
    G.sfx("S07U", f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({
    "note": ("Insert group T2 (研發術語 S07T–S07U) opens on assets/plates/before.png (group B's last frame) and closes on "
             "assets/plates/after.png (group C's first frame): frame 0 and frame %d are those plates, so neither neighbour has to "
             "continue anything from this group." % (G.dur_f - 1)),
    "term_card_after_T2": {"filled": ["browser-app", "eks", "ecs", "lambda", "aurora", "dynamodb", "s3"],
                           "lit_at_end": ["前端", "後端", "資料庫", "儲存"], "title": "not shown (T3 flips it down)"},
    "lambda_worker": "t2kit.js T2.art.worker(): round white head, matcha cap and apron, 3 px ink line; sits on a milk-tea stool "
                     "(T2.art.stool), wakes when a token (mini order slip) arrives; reusable for unit 2",
})
print("group T2:", G.dur_f, "frames;", [(h["id"], h["start"], h["dur"]) for h in G.hosts])
