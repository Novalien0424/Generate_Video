"""ch01 group B (S04–S07, film frames 1765–5176): writes index.html, compositions/*.html, assets/bkit.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch01 B

Never edit the generated HTML: change this file (or bkit.js / art_b.py) and rebuild. Every frame is
scene-local and comes from cues.json (CUE.bNN, injected by hfkit) or the narration's character times (W.*).

One world for the whole group, continuing S03's: the counter panel sits at x 1890–2990 (group A), the
bar opens at x 3240, the ledger at 4760, the stockroom below-right of the ledger; S07's sky and machine
hall are above the map. A scene (or part) starts by rebuilding the previous one's last picture in that
world with the same camera, so seams are continuous by construction.
"""
import ast
import json
import math
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
sys.path.insert(0, str(HERE))
import hfkit  # noqa: E402
import art_b as ART  # noqa: E402

G = hfkit.Group("ch01", "B")
S4, S5, S6, S7 = (G.scene(s) for s in ("S04", "S05", "S06", "S07"))

# ------------------------------------------------------------------ continuity with group A (read, never run)
A_DIR = HERE.parent / "A"
A_HANDOFF = json.loads((A_DIR / "handoff.json").read_text(encoding="utf-8"))["S03_last_frame"]
_A_TREE = ast.parse((A_DIR / "build.py").read_text(encoding="utf-8"))


def a_const(name):
    for node in _A_TREE.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)


COUNTER_HTML = a_const("COUNTER_HTML").replace('id="s03-mb"', 'id="s04-mb"')
NET2 = a_const("NET2")
PHONE2 = a_const("PHONE2")
PANEL_A = A_HANDOFF["counter_panel"]
HATCH_X = A_HANDOFF["hatch_inner_right_x"]
OL_Y = A_HANDOFF["order_line"]["y"]
LAB_A = A_HANDOFF["label"]
CHIP_A = A_HANDOFF["chip"]


def s03_last_cx():
    """S03 ends inside S.cam.move(W.jia + 8, S.dur, {cx: 2400}) from cx 2155 (inOut2): its value on the last frame."""
    sa = hfkit.Group("ch01", "A").scene("S03")
    f0, f1, f = sa.word("價錢") + 8, sa.dur, sa.dur - 1 + 1e-4
    u = min(1, max(0, (f - f0) / (f1 - f0)))
    e = 2 * u * u if u < 0.5 else 1 - (-2 * u + 2) ** 2 / 2
    return 2155 + (A_HANDOFF["camera"]["cx"] - 2155) * e


CAM0 = {"cx": round(s03_last_cx(), 3), "cy": A_HANDOFF["camera"]["cy"], "z": A_HANDOFF["camera"]["z"]}


def words(sc, table, shift=0):
    """const W = {name: scene-local frame of those words (minus shift for a later part of the scene)}."""
    return "const W = " + json.dumps({k: (sc.word(*v) if isinstance(v, tuple) else sc.word(v)) - shift for k, v in table.items()}) + ";\n"


class Raw(str):
    """JS source inserted as is by fill()."""


def fill(tpl, **vals):
    """@NAME → JSON value (numbers, strings, dicts) or Raw JS in a JS template; every @NAME must be given."""
    for k in sorted(vals, key=len, reverse=True):
        v = vals[k]
        tpl = tpl.replace("@" + k, v if isinstance(v, Raw) else json.dumps(v, ensure_ascii=False))
    import re
    left = re.findall(r"@[A-Z][A-Z0-9_]*", tpl)
    if left:
        raise KeyError(f"unfilled: {sorted(set(left))}")
    return tpl


# ------------------------------------------------------------------ world geometry (world px)
DH = 180                                   # 小單's height in this group (h·z ≥ 108 in the widest shot)
BX, BY, BW, BH = 3240, 300, 1100, 640      # the bar's open panel
BIN = (BX + 4, BY + 4)                     # its inner origin
DAN_X, DAN_Y = 3700, OL_Y - 10             # 小單 on the bar top (feet)
HELD_Y = DAN_Y - 70                        # held up for inspection
CARD = {"x": 676, "y": 24, "w": 388, "h": 348}   # rule card, panel-inner px (clear of 小單's tag in the wide shot)
ROWS_Y = [74, 182, 290]                    # rule rows (card-inner centre y)
CAM_BAR = {"cx": 3850, "cy": 530, "z": 1.15}   # S03's counter wholly out of frame (its back edge is x 2990)
G_WIDE = 1.25                              # 小單 grows (about its feet) as the camera pulls wide: ≥ 110 px in the wide shot
CAM_HAND = {"cx": 2880, "cy": 600, "z": 0.6}   # the handover: 前端 and 後端 side by side as 後端 lands
CAM_INSP = {"cx": 3850, "cy": 584, "z": 1.9}
CAM_W4 = {"cx": 2985, "cy": 668, "z": 0.62}  # S04's last frame: phone (HUD) left, bar on its machine right
PH_INSET = {"x": 60, "y": 150, "h": 780}
PH_W4 = {"x": 90, "y": 220, "h": 640}
MACH = {"x": 3290, "y": BY + BH + 4, "w": 1000, "h": 300}
LAB_B = {"x": 3100, "y": 92, "size": 130}
CHIP_B = {"x": 3550, "y": 140, "size": 66}
NL_PTS = [[2088, 765], [2195, 765], [2550, 1120], [2727, 1120], [3127, 720], [3150, 720]]  # dips through two unnamed stops
NL_STOPS = [[2638, 1120], [2925, 922]]


def w2s(cam, x, y):
    return ((x - cam["cx"]) * cam["z"] + 960, (y - cam["cy"]) * cam["z"] + 540)


def s2w(cam, x, y):
    return (cam["cx"] + (x - 960) / cam["z"], cam["cy"] + (y - 540) / cam["z"])


# the phone at S04's end, as a world element (S05 continues it in the world)
_p = s2w(CAM_W4, PH_W4["x"], PH_W4["y"])
PH_W4_WORLD = {"x": round(_p[0], 2), "y": round(_p[1], 2), "h": round(PH_W4["h"] / CAM_W4["z"], 2)}

# ------------------------------------------------------------------ S04 後端：做決定的人
S04_T = words(S4, {"dian": "店員", "gui": "規則", "er": "而且", "xin": "相信", "jiu": "就算有人", "jia": ("價錢", 6),
                   "yi": ("一塊錢", 6), "kuai": ("塊錢", 6), "zhong": "重算", "suan": ("算一次", 7), "ci": ("一次", 7),
                   "ni": ("你的手機", 8), "yuan": "遠端", "dn": "電腦"}) + r"""
// ---- the picture at frame 0 is S03's last frame (group A's world, rebuilt)
S.future(@NET2);
S.future({x0: 3700, y0: -900, x1: 7000, y1: 2000, seed: 41, n: 14});
S.cam.cut(0, @CAM0);
const P0 = S.phone(@PHONE2);
BK.phoneOutlines(P0, ["menu.menu", "menu.button", "menu.cart"]);
const labA = S.label({text: @LABA_T, x: @LABA_X, y: @LABA_Y, size: @LABA_S, z: 12});
const chipA = S.chip({text: @CHIPA_T, x: @CHIPA_X, y: @CHIPA_Y, kind: "outline", size: @CHIPA_S, z: 11});
const eq = [586, 664].map((y) => { const l = S.line({pts: [[1666, y], [1856, y]], w: 22, z: 6}); l.full(0); return l; });
const CP = BK.panel(S, Object.assign({html: @COUNTER, z: 5}, @PANELA));
const over = Bobo.mk("div", "bb-abs", S.world, {zIndex: "9", width: "4000px", height: "1500px", clipPath: "inset(-600px " + (4000 - @HX) + "px -200px -600px)"});
S.line({pts: [[2530, @OLY], [3100, @OLY]], w: 20, parent: over}).full(0);
const legacy = [P0.el, labA.el, chipA.el, CP.wrap, over].concat(eq.map((l) => l.el));

// ---- 0–47 小單 bursts out of the counter's back edge and runs to the bar, laying the line; the camera follows on
const OB = S.line({pts: [[2930, @OLY], [@DX, @OLY]], w: 20, z: 6});
OB.el.style.clipPath = "inset(-20px -20px -20px " + (2990 - (2930 - 60)) + "px)"; // starts at the counter's back edge
const D = S.dan({x: 2930, y: @DY, h: @DH, hidden: true, seed: 9, z: 5});
D.show(2).clip(0, 16, {left: 2990}).ride(2, 40, OB, 0, OB.L, {lay: true});
D.pose(40, "curious").look(44, -7, -1, 6).look(62, 8, -2, 7).look(84, 0, 0, 6).look(CUE.b01 + 2, -8, -6, 6).look(W.dian - 20, 0, 0, 8);
S.cam.move(CUE.b01 + 56, W.gui, {cx: @CAM_BAR.cx + 40}, {ease: "sine"}); // a slow drift along the bar (a pan, not a push)
S.cam.move(0, 44, @CAM_HAND, {ease: "inOut2", blur: true});
S.cam.move(CUE.b01 + 14, CUE.b01 + 52, @CAM_BAR, {ease: "inOut2"}); // then in to the bar
const st = S.station({kind: "bar", x: @DX + 90, y: @OLY, node: false, pic: {w: 300}, z: 5});
st.pop(22);
const BP = st.open(44, {x: @BX, y: @BY, w: @BW, h: @BH, html: @BARHTML});
S.label({text: @LABB_T, x: @LABB_X, y: @LABB_Y, size: @LABB_S, z: 12}).in(CUE.b01, "oversize");

// 小單 carries the price tag S03 handed through the hatch, and gets its amount + stamp later
BK.danAdd(D, @DANTAG);
const tag55 = BK.danPart(D, ".bt-55"), tag1 = BK.danPart(D, ".bt-1"), tagStrike = BK.danPart(D, ".bt-x"), stampG = BK.danPart(D, ".bt-stamp"), dLines = BK.danPart(D, ".d-lines");
S.init([tag1, tagStrike, stampG], {opacity: 0});

// ---- 店員: the clerk's gloved hand reaches in from the top edge and waves (the arms are drawn at the end of this file)
D.pose(W.dian + 2, "happy").look(W.dian - 4, 7, -8, 6);

// ---- 規則: the rule card flips down; b02–b04 the clerk's finger taps each rule as it gets its tick; the pearl jar shows its level
Bobo.arrive(S, document.getElementById("s04-card"), W.gui + 4, "flip");
D.pose(W.gui, "curious").look(W.gui + 2, 9, -3, 8);
@TICKS.forEach((t, i) => S.tick({x: t[0], y: t[1], size: 64, z: 9}).draw(CUE["b0" + (i + 2)]));
[CUE.b02, CUE.b03, CUE.b04].forEach((c) => D.hop(c - 3, c + 7, {x: @DX, y: @DY}, {peak: 22}).look(c - 3, 9, -2, 4)); // a little hop of approval on each tick
D.lean(CUE.b03 + 12, -5, 12).lean(CUE.b03 + 30, 4, 14).lean(CUE.b04 - 14, 0, 8); // shifts its weight while 營業中 is read
const jl = document.getElementById("s04-jl");
S.tween(jl, CUE.b04 - 13, CUE.b04, {attr: {y: 170, height: 20}}, {attr: {y: 86, height: 104}}, "expo.out");
S.tween(document.getElementById("s04-jar"), CUE.b04 - 2, CUE.b04 + 9, {y: -14}, {y: 0}, "back.out(3)");
D.pose(CUE.b04 + 8, "happy").look(CUE.b04 + 8, -4, 0, 6);

// ---- b05 而且 → 後端不會直接相信: the hands lift 小單; push in; a lens looks it over
D.slide(@HOLD1, @HOLD2, {x: @DX, y: @HY}).pose(@HOLD1, "alarmed");
S.cam.move(W.er - 2, CUE.b05 + 4, @CAM_INSP, {ease: "inOut2"});
legacy.forEach((e) => S.set(e, CUE.b05 + 6, {opacity: 0}));
const lensEl = Bobo.mk("div", "bb-abs", S.top, {zIndex: "8", width: "10px", height: "10px"});
BK.svg(lensEl, BK.art.lens(70), "-110 -110 300 300", 300, 300, -110, -110);
const lensP = BK.kf([[CUE.b05 + 14, [4420, 520]], [CUE.b05 + 30, [@DX + 118, @HY - 70], "out3"], [W.xin + 8, [@DX - 4, @HY - 150]], [W.xin + 30, [@DX + 2, @HY - 62]], [W.xin + 40, [@DX + 2, @HY - 62]], [W.xin + 52, [4500, 470], "in3"]]);
BK.pin(S, lensEl, (f) => (f < CUE.b05 + 14 || f > W.xin + 52 ? null : {x: lensP(f)[0], y: lensP(f)[1]}));
D.look(CUE.b05 + 22, 9, 2, 6).look(W.xin + 4, 0, -7, 8).look(W.xin + 26, 0, 6, 8).look(W.xin + 48, 0, 0, 6);
D.pose(W.xin + 30, "waiting");

// ---- b06 就算有人把手機上的價錢改成一塊錢: the phone inset slides in; a sneaky edit; 小單's tag reads $1
const PH = S.phone({x: @PHI_X, y: @PHI_Y, h: @PHI_H, screen: "cart", hud: true, z: 4});
PH.in(CUE.b06, "left", {dist: 900, dur: 16});
const p55 = BK.phoneText(PH, "cart", "$55"), p1 = p55.cloneNode(false);
p1.textContent = "$1"; p55.parentNode.appendChild(p1); S.init(p1, {opacity: 0});
const caret = Bobo.mk("i", "bb-abs", p55.parentNode, {left: "396px", top: "338px", width: "6px", height: "52px", background: "#111827"});
S.each((f) => { caret.style.opacity = f >= W.jia + 4 && f < W.yi + 18 && Math.floor((f - W.jia) / 6) % 2 === 0 ? "1" : "0"; });
S.finger({hud: true, scale: 0.8, z: 6}).tap(W.jia, {x: @PHI_X + 0.8125 * 360, y: @PHI_Y + 0.8125 * 520, hold: 8});
S.set(p55, W.yi, {opacity: 0}); S.set(p1, W.yi, {opacity: 1});
S.tween(p1, W.yi, W.yi + 6, {scale: 1.4, transformOrigin: "100% 50%"}, {scale: 1}, "expo.out");
D.look(CUE.b06 - 4, -9, 0, 8);
S.set(tag55, W.kuai, {opacity: 0}); S.set(tag1, W.kuai, {opacity: 1});
S.tween(tag1, W.kuai, W.kuai + 6, {scaleY: 0.1, svgOrigin: "92 -82"}, {scaleY: 1}, "back.out(1.8)");
D.pose(W.kuai + 3, "happy").look(W.kuai + 4, 3, -2, 6);

// ---- b07 後端還是會自己重算一次: a rubber-stamp block comes in from oversize and covers most of 小單 on 重 (a one-frame
//      squash), then lifts straight up and away, leaving the 重算 impression; the hit strikes $1 in red, $55 snaps back on 一次
D.pose(CUE.b07 + 14, "alarmed").look(CUE.b07 + 14, 0, -8, 6);
const sb = Bobo.mk("div", "bb-abs", S.top, {zIndex: "9", width: "10px", height: "10px"});
const sbs = BK.svg(sb, BK.art.stampBlock(), "-100 -100 200 200", 200, 200, -100, -100);
sbs.style.transformOrigin = "100px 100px";
const SBK = BK.kf([[W.zhong - 6, 3.4], [W.zhong, 1, "in2"], [W.zhong + 1, 1], [W.zhong + 4, 1.25, "out2"]]);
BK.pin(S, sb, (f) => (f < W.zhong - 6 || f > W.zhong + 3 ? null : {x: D.pos(f).x, y: D.pos(f).y - 104 - (f > W.zhong + 1 ? 130 * (f - W.zhong - 1) : 0), s: SBK(f)}));
S.each((f) => { sbs.style.transform = f === W.zhong ? "scale(1.12,0.86)" : "none"; });
S.set(stampG, W.zhong, {opacity: 1}); S.set(dLines, W.zhong, {opacity: 0});
S.tween(BK.danPart(D, ".bt-stampin"), W.zhong + 1, W.zhong + 5, {scale: 1.1, svgOrigin: "0 0"}, {scale: 1}, "power2.out");
S.cam.shake(W.zhong, {amp: 22, dur: 13});
D.pose(W.zhong, "squeezed").pose(W.zhong + 9, "alarmed").look(W.zhong + 9, 0, 0, 4);
S.set(tagStrike, W.zhong + 1, {opacity: 1}); // struck by the hit: in clear view from the frame the block lifts off until $55 returns
S.set([tag1, tagStrike], @SNAP55, {opacity: 0}); S.set(tag55, @SNAP55, {opacity: 1});
S.tween(tag55, @SNAP55, @SNAP55 + 6, {scaleY: 0.1, svgOrigin: "92 -82"}, {scaleY: 1}, "back.out(1.8)");
const row1 = document.getElementById("s04-r0");
S.tween(row1, W.ci - 4, W.ci + 8, {scale: 1}, {scale: 1.12, transformOrigin: "0% 50%"}, "power2.out");
S.tween(row1, W.ci + 8, W.ci + 20, {scale: 1.12}, {scale: 1, transformOrigin: "0% 50%"}, "power2.inOut");
S.set(p1, W.ci + 2, {opacity: 0}); S.set(p55, W.ci + 2, {opacity: 1});
D.pose(W.ci + 10, "happy").pose(CUE.b08 - 6, "neutral");

// ---- b08 後端不在你的手機裡: pull back wide; 小單 is set down; the phone and the bar end on opposite sides
S.cam.move(@PULL0, W.ni, @CAM_W4, {ease: "inOut2"});
D.slide(@DOWN0, @DOWN1, {x: @DX, y: @DY});
S.tween(PH.el, @PULL0 + 8, W.ni + 14, {x: 0, y: 0, scale: @PHI_K}, {x: @PHW_DX, y: @PHW_DY, scale: @PHW_K}, "power2.inOut");
D.look(W.ni, -6, 0, 10);

// ---- b09 它跑在遠端的電腦上: the machine rises under the bar; the long line draws phone → bar; chip
const mach = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@MX), top: Bobo.px(@MY), width: Bobo.px(@MW), height: Bobo.px(@MH), zIndex: "4"});
BK.svg(mach, BK.art.machine(@MW, @MH), "0 0 " + @MW + " " + @MH, @MW, @MH, 0, 0);
Bobo.arrive(S, mach, CUE.b09 + 8, "bottom", {dist: 900, dur: 14});
D.hop(CUE.b09 + 8, CUE.b09 + 20, {x: @DX, y: @DY}, {peak: 34}).pose(CUE.b09 + 8, "curious").pose(CUE.b09 + 22, "happy");
S.line({pts: @NL, r: 70, w: 20, z: 6}).draw(CUE.b09 + 2, W.yuan + 8);
@STOPS.forEach((p) => { const n = BK.svg(S.world, '<circle r="17" fill="#FAFAF7" stroke="#E5E7EB" stroke-width="9"/>', "-30 -30 60 60", 60, 60, p[0] - 30, p[1] - 30, 7); S.init(n, {opacity: 0}); S.set(n, CUE.b05 + 6, {opacity: 1}); });
S.chip({text: @CHIPB_T, x: @CHIPB_X, y: @CHIPB_Y, kind: "outline", size: @CHIPB_S, z: 11}).in(W.dn, "left", {dist: 420});
D.look(W.dn + 6, 0, 0, 6);

// ---- the clerk (someone behind the bar, not 小單): two matcha-gloved hands on milk-tea sleeves that reach in from the
//      top edge. The right one waves on 店員, taps each rule as it is ticked, then both take 小單 by its cap corners,
//      lift it for the inspection, set it down on the pull-back and withdraw. 小單 grows a little while the camera pulls wide.
const G4 = BK.kf([[@DOWN1 - 4, 1], [W.ni + 4, @GW, "inOut2"]]);
BK.danGrow(S, D, G4);
const capP = (f, side) => { const p = D.pos(f), g = G4(f); return [p.x + side * 54 * g, p.y - 150 * g]; }; // the glove tips pinch the cap corners
const above = (f, x) => { const c = S.cam.at(f); return [x, c.cy - 640 / c.z]; };
const TIP = @TIPS, HOV = TIP.map((t) => [t[0] - 26, t[1] - 44]), WAVE = [3830, 420];
const rk = BK.kf([[W.dian - 16, above(W.dian - 16, WAVE[0] + 40)], [W.dian, WAVE, "out3"], [W.gui + 2, WAVE],
  [W.gui + 16, HOV[0], "inOut2"], [CUE.b02 - 7, HOV[0]], [CUE.b02 - 3, TIP[0], "in2"], [CUE.b02 + 5, HOV[0], "out2"],
  [CUE.b03 - 16, HOV[0]], [CUE.b03 - 3, TIP[1], "inOut2"], [CUE.b03 + 5, HOV[1], "out2"],
  [CUE.b04 - 18, HOV[1]], [CUE.b04 - 3, TIP[2], "inOut2"], [CUE.b04 + 5, HOV[2], "out2"],
  [W.er - 14, [HOV[2][0] - 30, HOV[2][1] - 60], "inOut2"], [@HOLD0, capP(@HOLD0, 1), "inOut2"]]);
const lk = BK.kf([[W.er - 12, above(W.er - 12, @DX - 110)], [@HOLD0, capP(@HOLD0, -1), "out3"]]);
const grip = (f, side) => {
  if (f <= @DOWN1) { const c = capP(f, side), sq = f < @HOLD1 + 4 ? 6 * Math.sin((Math.PI * (f - @HOLD0)) / (@HOLD1 + 4 - @HOLD0)) : 0; return [c[0] - side * sq, c[1]]; }
  const u = Math.min(1, (f - @DOWN1) / 20), c = capP(@DOWN1, side); return [c[0] + side * 70 * u, c[1] - 1200 * u * u]; // let go, withdraw
};
BK.arm(S, 7, (f) => {
  if (f < W.dian - 16 || f > @DOWN1 + 20) return null;
  const p = f < @HOLD0 ? rk(f) : grip(f, 1);
  const bob = f > W.dian && f < W.er - 14 ? 5 * Math.sin((f - W.dian) * 0.2) : 0;
  const wave = f > W.dian - 2 && f < W.dian + 26 ? 24 * Math.sin((f - W.dian + 2) * 0.55) * Math.min(1, (W.dian + 26 - f) / 8) : 0;
  const tilt = f < W.er - 14 ? -0.32 : f < @HOLD0 ? Bobo.lerp(-0.32, 0.12, Bobo.EASE.inOut2((f - W.er + 14) / (@HOLD0 - W.er + 14))) : 0.12;
  return {x: p[0], y: p[1] + bob, kind: f < W.gui + 8 || f >= W.er - 8 ? "mitt" : "point", side: 1, tilt, r: wave, s: 1.2};
});
BK.arm(S, 7, (f) => { if (f < W.er - 12 || f > @DOWN1 + 20) return null; const p = f < @HOLD0 ? lk(f) : grip(f, -1); return {x: p[0], y: p[1], kind: "mitt", side: -1, tilt: -0.12, s: 1.2}; });
BK.danDangle(S, D, (f) => (f > @HOLD1 && f < @DOWN0 + 6 ? 15 * Math.min(1, (f - @HOLD1) / 10, (@DOWN0 + 6 - f) / 6) : 0)); // its feet swing while it is held up
"""

HOLD0 = S4.word("而且") + 6           # hands slide in to grip
HOLD1 = S4.cue(5) - 8                 # lift starts
HOLD2 = S4.cue(5) + 4                 # held up
PULL0 = S4.word("。", after=7) + 2     # pull back starts after the stamp settles
DOWN0, DOWN1 = PULL0 + 6, PULL0 + 26  # 小單 set down on the bar top while the camera pulls back
TICKS = [[BIN[0] + CARD["x"] + 4 + 52, BIN[1] + CARD["y"] + 4 + y] for y in ROWS_Y]
TIPS = [[BIN[0] + CARD["x"] + 4 + 14, BIN[1] + CARD["y"] + 4 + y + 10] for y in ROWS_Y]   # the clerk's fingertip, just left of each tick's circle
S04 = fill(S04_T, NET2=Raw(NET2), CAM0=CAM0, PHONE2=Raw(PHONE2), LABA_T=LAB_A["text"], LABA_X=LAB_A["x"], LABA_Y=LAB_A["y"],
           LABA_S=LAB_A["size"], CHIPA_T=CHIP_A["text"], CHIPA_X=CHIP_A["x"], CHIPA_Y=CHIP_A["y"], CHIPA_S=CHIP_A["size"],
           COUNTER=COUNTER_HTML, PANELA=PANEL_A, HX=HATCH_X, OLY=OL_Y, DX=DAN_X, DY=DAN_Y, DH=DH, HY=HELD_Y,
           CAM_BAR=CAM_BAR, CAM_HAND=CAM_HAND, CAM_INSP=CAM_INSP, CAM_W4=CAM_W4, BX=BX, BY=BY, BW=BW, BH=BH,
           BARHTML=ART.bar_html("s04", CARD, ROWS_Y, ["價錢 $55", "營業中", "庫存"]),
           LABB_T="後端", LABB_X=LAB_B["x"], LABB_Y=LAB_B["y"], LABB_S=LAB_B["size"], DANTAG=ART.dan_tag("$55", "$1", "重算"),
           HOLD0=HOLD0, HOLD1=HOLD1, HOLD2=HOLD2, DOWN1=DOWN1, SNAP55=max(S4.word("一次", after=7), S4.word("重算") + 11), DOWN0=DOWN0, PULL0=PULL0, TICKS=TICKS, TIPS=TIPS, GW=G_WIDE,
           PHI_X=PH_INSET["x"], PHI_Y=PH_INSET["y"], PHI_H=PH_INSET["h"], PHI_K=PH_INSET["h"] / 960,
           PHW_DX=PH_W4["x"] - PH_INSET["x"], PHW_DY=PH_W4["y"] - PH_INSET["y"], PHW_K=PH_W4["h"] / 960,
           MX=MACH["x"], MY=MACH["y"], MW=MACH["w"], MH=MACH["h"], NL=NL_PTS, STOPS=NL_STOPS,
           CHIPB_T="跑在：遠端的電腦", CHIPB_X=CHIP_B["x"], CHIPB_Y=CHIP_B["y"], CHIPB_S=CHIP_B["size"])

S4_SFX = [
    (2, "whoosh", "camera continues past the counter's back edge; 小單 bursts out of the hatch"),
    (8, "step", "小單 runs to the bar, laying the order line"),
    (22, "pop", "bar station picture pops"),
    (S4.cue(1) - 3, "whoosh", "bar picture opens into the bar"),
    (S4.cue(1), "pop", "label 後端 lands from oversize"),
    (S4.word("店員") - 6, "whoosh", "the clerk's gloved hand reaches in from above and waves"),
    (S4.word("規則") + 4, "flap", "rule card flips down"),
    (S4.cue(2), "tick", "rule 1 價錢 $55 ticked"),
    (S4.cue(3), "tick", "rule 2 營業中 ticked"),
    (S4.cue(4), "tick", "rule 3 庫存 ticked; pearl jar level rises"),
    (HOLD1, "whoosh", "hands lift 小單; camera pushes in"),
    (S4.cue(5) + 30, "slide", "lens swings in to inspect 小單"),
    (S4.cue(6), "slide", "phone inset slides in"),
    (S4.word("價錢", after=6), "tap", "sneaky finger taps the price"),
    (S4.word("一塊錢", after=6), "pop", "phone price becomes $1"),
    (S4.word("塊錢", after=6), "flap", "小單's tag flips to $1"),
    (S4.word("重算") - 6, "whoosh", "the stamp block comes in from oversize"),
    (S4.word("重算"), "stamp", "重算 stamped on 小單 (hard hit, camera shake)"),
    (S4.word("重算") + 1, "strike", "$1 struck through in red"),
    (max(S4.word("一次", after=7), S4.word("重算") + 11), "flap", "tag snaps back to $55; rule 價錢 $55 pulses"),
    (PULL0, "whoosh", "pull back wide: phone and bar separate"),
    (S4.cue(9) + 8, "slide", "the machine rises under the bar"),
    (S4.cue(9) + 2, "whoosh", "long line draws phone → bar"),
    (S4.word("電腦"), "slide", "chip 跑在：遠端的電腦 slides out"),
]

# ------------------------------------------------------------------ S05 資料庫：查得到的帳本
LX, LY, LW, LH = 4760, 260, 1200, 700        # the ledger's open panel
LIN = (LX + 4, LY + 4)
LED = ART.LED
LB_PTS = [[DAN_X, OL_Y], [LX + 12, OL_Y]]   # 後端 → 資料庫: 小單 lays it straight into its own row
CAM_TOWER = {"cx": 3740, "cy": 400, "z": 1.15}
CAM_LED = {"cx": 5350, "cy": 560, "z": 1.0}
CAM_LED2 = {"cx": 5380, "cy": 560, "z": 1.0}
CAM_WIDE5 = {"cx": 5000, "cy": 600, "z": 0.9}
CAM_END5 = {"cx": 4905, "cy": 610, "z": 0.86}
LAB_L = {"x": 4530, "y": 60, "size": 130}
SPLIT5 = 300
LAND = [S5.cue(1), 63, 77, 89, 99, 108, 116, 123, 129]        # slips land faster and faster (first on the cue)
T0 = S5.word("後端") - 5                                       # the tower topples as 後端 is said
RUN1 = S5.word("資料庫") - 2                                   # 小單 reaches its row
ROWS = [[LIN[0] + 150, LIN[1] + LED["row0"] + LED["rowh"] / 2 + k * LED["rowh"], [-2.5, 2, -1.5, 3, -2, 1.5, -3, 2.5, -1][k]] for k in range(9)]
HEAD = ["誰", "門市", "品項", "金額"]
CELLS = ["小安", "信義店", "珍珠奶茶", "$55"]
PH5 = {"x": 4250, "y": 330, "h": 640}
PH5B = {"x": 3870, "y": 360, "h": 640}
ORD = [{"name": "珍珠奶茶", "price": "$55", "note": "週五"}]
ME_W = (LIN[0] + 30, LIN[1] + LED["me"][0])                    # 小單's row, world top-left

REBUILD_BAR = r"""
S.future(@NET2);
S.future({x0: 3700, y0: -900, x1: 7000, y1: 2000, seed: 41, n: 14});
const P4 = S.phone(Object.assign({screen: "cart"}, @PHW));
const NL = S.line({pts: @NL, r: 70, w: 20, z: 6}); NL.full(0);
const OB = S.line({pts: [[2930, @OLY], [@DX, @OLY]], w: 20, z: 6}); OB.full(0);
OB.el.style.clipPath = "inset(-20px -20px -20px " + (2990 - (2930 - 60)) + "px)";
const stops = @STOPS.map((p) => BK.svg(S.world, '<circle r="17" fill="#FAFAF7" stroke="#E5E7EB" stroke-width="9"/>', "-30 -30 60 60", 60, 60, p[0] - 30, p[1] - 30, 7));
const BP = BK.panel(S, {x: @BX, y: @BY, w: @BW, h: @BH, html: @BARHTML, z: 5});
const labB = S.label({text: @LABB_T, x: @LABB_X, y: @LABB_Y, size: @LABB_S, z: 12});
const chipB = S.chip({text: @CHIPB_T, x: @CHIPB_X, y: @CHIPB_Y, kind: "outline", size: @CHIPB_S, z: 11});
const mach = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@MX), top: Bobo.px(@MY), width: Bobo.px(@MW), height: Bobo.px(@MH), zIndex: "4"});
BK.svg(mach, BK.art.machine(@MW, @MH), "0 0 " + @MW + " " + @MH, @MW, @MH, 0, 0);
const D = S.dan({x: @DX, y: @DY, h: @DH, pose: "happy", seed: 9, z: 5});
BK.danAdd(D, @DANTAG);
S.init([BK.danPart(D, ".bt-1"), BK.danPart(D, ".bt-x"), BK.danPart(D, ".d-lines")], {opacity: 0});
"""

S05A_T = REBUILD_BAR + r"""
S.cam.cut(0, @CAM_W4);
// ---- 0–47: push in on the bar; the S04 chip lifts away; 小單 looks up as the first slip falls
S.cam.move(2, 40, @CAM_TOWER, {ease: "inOut2"});
BK.danGrow(S, D, BK.kf([[2, @GW], [40, 1, "inOut2"]])); // back to its own size under the push (it still grows on screen)
chipB.out(66, "top", {dist: 900, dur: 9});
Bobo.leave(S, document.getElementById("s05a-card"), 46, "flip", {dur: 8}); // the rules have done their job
D.pose(26, "curious").look(26, 0, -9, 6);
// ---- b01 the slips pile up on 小單's head, faster and faster, until the tower sways
const N = 9, L = @LAND, T0 = @T0, ROW = @ROWS, base = @DY - @DH * 0.8 - 30;
const R = Bobo.rng(51), J = [...Array(N)].map(() => [(R() - 0.5) * 34, (R() - 0.5) * 16]);
const amp = BK.kf([[66, 0], [T0 - 4, 1, "in2"]]);
const sway = (f) => amp(f) * Math.sin((f - 66) * 0.34) + L.reduce((a, l) => a + 0.25 * BK.wob(f, l, 1, 5, 1.3), 0);
const lean = BK.kf([[T0, 0], [T0 + 9, 1.8, "in2"]]);
const lst = S.station({kind: "ledger", x: @LX + 150, y: @OLY, node: false, pic: {w: 300}, z: 5});
lst.pop(T0 + 2);
lst.open(@FLY1 - 2, {x: @LX, y: @LY, w: @LW, h: @LH, html: @LEDHTML});
const rows = [...Array(N)].map((_, k) => document.getElementById("s05a-row" + k));
[...Array(N)].forEach((_, i) => {
  const e = Bobo.mk("div", "bb-abs", S.world, {zIndex: "7"});
  BK.svg(e, BK.art.slip(116, 72), "-62 -40 124 80", 124, 80, -62, -40);
  const hf = (i + 1) / N, x0 = @DX + J[i][0], y0 = base - i * 44, r0 = J[i][1];
  const k = N - 1 - i, row = ROW[k], F0 = T0 + 4 + k, F1 = @FLY1 + k * 3;
  const tower = (f) => { const t = sway(f) + lean(f); return {x: x0 + t * 105 * Math.pow(hf, 1.5), y: y0 + Math.abs(t) * 14 * hf, r: r0 + t * 15 * hf}; };
  BK.drive(S, e, (f) => {
    if (f < L[i] - 9) return {o: 0};
    if (f < L[i]) { const u = (f - (L[i] - 9)) / 9, p = tower(L[i]); return {x: p.x + (1 - u) * 26, y: p.y - 760 * (1 - u * u), r: p.r + (1 - u) * 36}; }
    if (f < F0) return tower(f);
    if (f < F1) { const p = tower(F0), u = (f - F0) / (F1 - F0), v = Bobo.EASE.inOut2(u); return {x: Bobo.lerp(p.x, row[0], v), y: Bobo.lerp(p.y, row[1], v) - 340 * 4 * u * (1 - u), r: Bobo.lerp(p.r, row[2] + 360, v), s: 1 - 0.3 * v}; }
    return {o: 0};
  });
  // the slip writes itself into the ledger as a row: crooked at first, straightened on 整理
  S.init(rows[k], {rotation: row[2], x: (k % 2 ? 14 : -10), transformOrigin: "0% 50%"});
  Bobo.arrive(S, rows[k], F1 + 5, "mask", {dur: 6});
  S.tween(rows[k], W.zheng + k, W.zheng + k + 12, {rotation: row[2], x: (k % 2 ? 14 : -10)}, {rotation: 0, x: 0}, "back.out(1.6)");
});
D.pose(L[0], "squeezed");
// ---- the tower topples on 後端; 小單 squeezes out and lays the line straight into its own row in the ledger
const LB = S.line({pts: @LBP, w: 20, z: 6});
D.pose(T0 - 3, "alarmed").ride(T0 + 2, T0 + 30, LB, 0, LB.L, {lay: true}).pose(T0 + 10, "happy").look(T0 + 30, 8, 2, 6);
D.hop(@RUN1 - 10, @RUN1, {x: @LX + 64, y: @MEY + 62}, {peak: 70}).pose(@RUN1 - 1, "squeezed").hide(@RUN1 + 2);
const me = document.getElementById("s05a-me");
S.set(me, @RUN1 + 2, {opacity: 1});
S.tween(me, @RUN1 + 2, @RUN1 + 10, {scaleY: 1.4, transformOrigin: "0% 50%"}, {scaleY: 1}, "back.out(2)");
S.cam.move(T0, T0 + 34, @CAM_LED, {ease: "inOut2", blur: true});
S.label({text: @LABL_T, x: @LABL_X, y: @LABL_Y, size: @LABL_S, z: 12}).in(W.ku, "oversize");
[P4.el, NL.el, OB.el, BP.wrap, labB.el, mach].concat(stops).forEach((e) => S.set(e, T0 + 36, {opacity: 0}));
S.cam.move(T0 + 38, S.dur - 1, @CAM_LED2, {ease: "sine"});
"""
S05A = fill(S05A_T, NET2=Raw(NET2), PHW=PH_W4_WORLD, NL=NL_PTS, OLY=OL_Y, DX=DAN_X, DY=DAN_Y, DH=DH, STOPS=NL_STOPS,
            BX=BX, BY=BY, BW=BW, BH=BH, BARHTML=ART.bar_html("s05a", CARD, ROWS_Y, ["價錢 $55", "營業中", "庫存"], done=True),
            LABB_T="後端", LABB_X=LAB_B["x"], LABB_Y=LAB_B["y"], LABB_S=LAB_B["size"],
            CHIPB_T="跑在：遠端的電腦", CHIPB_X=CHIP_B["x"], CHIPB_Y=CHIP_B["y"], CHIPB_S=CHIP_B["size"],
            MX=MACH["x"], MY=MACH["y"], MW=MACH["w"], MH=MACH["h"], DANTAG=ART.dan_tag("$55", "$1", "重算"),
            CAM_W4=CAM_W4, CAM_TOWER=CAM_TOWER, CAM_LED=CAM_LED, CAM_LED2=CAM_LED2, LAND=LAND, T0=T0, ROWS=ROWS, GW=G_WIDE,
            FLY1=RUN1 - 22, RUN1=RUN1, MEY=LIN[1] + LED["me"][0], LBP=LB_PTS, LX=LX, LY=LY, LW=LW, LH=LH,
            LEDHTML=ART.ledger_html("s05a", HEAD, CELLS), LABL_T="資料庫", LABL_X=LAB_L["x"], LABL_Y=LAB_L["y"], LABL_S=LAB_L["size"])
S05A = words(S5, {"zheng": "整理", "ku": "資料庫"}) + S05A

S05B_T = r"""
S.future({x0: 3700, y0: -900, x1: 7000, y1: 2000, seed: 41, n: 14});
S.cam.cut(0, @CAM_LED2);
const LB = S.line({pts: @LBP, w: 20, z: 6}); LB.full(0);
const LP = BK.panel(S, {x: @LX, y: @LY, w: @LW, h: @LH, html: @LEDHTML, z: 5});
S.label({text: @LABL_T, x: @LABL_X, y: @LABL_Y, size: @LABL_S, z: 12});
// ---- b03–b06 誰 · 在哪一家店 · 點了什麼 · 付了多少: each header flips in on its words, then 小單's cell fills
[3, 4, 5, 6].forEach((b, i) => {
  Bobo.arrive(S, document.getElementById("s05b-h" + i), CUE["b0" + b], "flip");
  Bobo.arrive(S, document.getElementById("s05b-c" + i), CUE["b0" + b] + 7, "mask", {dur: 6});
});
S.cam.move(Math.max(1, CUE.b03 - 20), CUE.b03, {cx: @CAM_LED2.cx, cy: 528, z: 1.06}, {ease: "inOut2"}); // 資料庫 stays whole at the top
// ---- 一筆一筆記下來: the records answer one at a time, top to bottom
const recs = [...Array(9)].map((_, k) => document.getElementById("s05b-row" + k)).concat([document.getElementById("s05b-me")]);
recs.forEach((e, k) => { const f = W.bi + k * 3; S.tween(e, f, f + 4, {scaleY: 1}, {scaleY: 1.3, transformOrigin: "50% 50%"}, "power2.out"); S.tween(e, f + 4, f + 10, {scaleY: 1.3}, {scaleY: 1}, "power2.inOut"); });
// ---- b07 之後要查也很快: the lens zips down the rows and 小單's row snaps out in an instant
const lensEl = Bobo.mk("div", "bb-abs", S.top, {zIndex: "8", width: "10px", height: "10px"});
BK.svg(lensEl, BK.art.lens(70), "-110 -110 300 300", 300, 300, -110, -110);
const lp = BK.kf([[CUE.b07 - 16, [@LX + 1500, @LY + 150]], [CUE.b07 - 10, [@LX + 260, @LY + 200], "out3"], [CUE.b07 - 2, [@LX + 260, @MEY + 4], "in2"], [CUE.b07 + 8, [@LX + 260, @MEY + 4]], [CUE.b07 + 18, [@LX + 1600, @MEY - 200], "in3"]]);
BK.pin(S, lensEl, (f) => (f < CUE.b07 - 16 || f > CUE.b07 + 18 ? null : {x: lp(f)[0], y: lp(f)[1]}));
const card = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@MEX), top: Bobo.px(@MEY), width: "1132px", height: "78px", zIndex: "9"});
card.innerHTML = @CARD;
S.init(card, {opacity: 0, transformOrigin: "50% 50%"});
S.set(card, CUE.b07 - 2, {opacity: 1});
S.tween(card, CUE.b07 - 2, CUE.b07 + 2, {scale: 1, y: 0}, {scale: 1.04, y: @CARDDY}, "expo.out");
// ---- b08 隔天打開 App: the order line goes in; the day flips 週五 → 週六; the phone comes up and opens 訂單紀錄
Bobo.leave(S, LB.el, CUE.b08 - 22, "mask", {dur: 8});
S.cam.move(CUE.b08 - 26, CUE.b08 + 2, @CAM_WIDE5, {ease: "inOut2"});
const day = S.board({x: 4100, y: 120, cols: 2, g: 60, idle: [@D5], z: 6});
day.in(CUE.b08 - 10, "top", {dist: 700});
day.flip(CUE.b08, [@D6], {hl: [[0, 1]]});
const ph = S.phone(Object.assign({screen: "menu", orders: @ORD, z: 4}, @PH5));
ph.in(W.da + 2, "bottom", {dist: 900});
const ent = BK.phoneEntry(ph, @EN, @EP); S.init(ent, {opacity: 0});
ph.show("orders", W.kai + 4, "slide");
// ---- b09 還看得到昨天的訂單: where it is, the row turns over into a list item at full size; it travels under 小單's row
//      and up to the phone at that size, and shrinks only as it docks into 訂單紀錄
S.line({pts: @L9, w: 20, z: 6}).draw(CUE.b09 - 4, CUE.b09 + 12);
S.tween(card, CUE.b09, CUE.b09 + 4, {scaleY: 1.04}, {scaleY: 0.04}, "power2.in"); S.set(card, CUE.b09 + 4, {opacity: 0});
const tw = Bobo.mk("div", "bb-abs", S.world, {left: "0px", top: "0px", width: "372px", height: "108px", zIndex: "9"});
BK.entryEl(tw, @EN, @EP);
const F9 = [CUE.b09 + 4, CUE.b09 + 8, W.zuo + 4, W.zuo + 12], P0 = @P0, C1 = @C1, C2 = @C2, P1 = @P1, DK = @DOCK;
BK.drive(S, tw, (f) => {
  if (f < F9[0] || f >= F9[3]) return {o: 0};
  let c = P0, s = 1, sy = 1;
  if (f < F9[1]) sy = Math.max(0.03, Bobo.EASE.back((f - F9[0]) / (F9[1] - F9[0])));
  else if (f < F9[2]) { const t = Bobo.EASE.inOut2((f - F9[1]) / (F9[2] - F9[1])), a = (1 - t) * (1 - t) * (1 - t), b = 3 * (1 - t) * (1 - t) * t, d = 3 * (1 - t) * t * t, e = t * t * t; c = [a * P0[0] + b * C1[0] + d * C2[0] + e * P1[0], a * P0[1] + b * C1[1] + d * C2[1] + e * P1[1]]; }
  else { const u = Bobo.EASE.inOut2((f - F9[2]) / (F9[3] - F9[2])); c = [Bobo.lerp(P1[0], DK[0], u), Bobo.lerp(P1[1], DK[1], u)]; s = Bobo.lerp(1, @PK, u); }
  return {x: c[0] - 186 * s, y: c[1] - 54 * s * sy, s, sy};
});
S.set(ent, F9[3], {opacity: 1});
// ---- b10 換一支手機登入: a blue phone slides in from the side with the same order
S.cam.move(CUE.b10 - 22, CUE.b10 + 2, @CAM_END5, {ease: "inOut2"});
const ph2 = S.phone(Object.assign({body: "blue", screen: "orders", orders: @ORD, z: 4}, @PH5B)); ph2.in(CUE.b10, "left", {dist: 900});
const ent2 = BK.phoneEntry(ph2, @EN, @EP); Bobo.arrive(S, ent2, W.kan, "flip"); // the same order loads on 看得到
// ---- b11 因為訂單記在資料庫裡: the second phone is tied to the ledger too; chip
S.line({pts: @L11, w: 20, z: 6}).draw(CUE.b11, CUE.b11 + 24);
S.chip({text: @CHIP5, x: 4930, y: 990, kind: "outline", size: 56, z: 11}).in(W.ku2, "left", {dist: 300});
"""
ME_Y = LIN[1] + LED["me"][0]
PH_K = PH5["h"] / 960
DOCK = (PH5["x"] + PH_K * (20 + 24 + 186), PH5["y"] + PH_K * (20 + 140 + 110 + 54))
CARD_C = (ME_W[0] + 1132 / 2, ME_Y + 39)
P0_9 = (CARD_C[0], CARD_C[1] + 104)           # the snapped-out row's centre: the list item turns over there
S05B = fill(S05B_T, CAM_LED2=CAM_LED2, LBP=LB_PTS, LX=LX, LY=LY, LW=LW, LH=LH,
            LEDHTML=ART.ledger_html("s05b", HEAD, CELLS, rows_done=9, me_done=True),
            LABL_T="資料庫", LABL_X=LAB_L["x"], LABL_Y=LAB_L["y"], LABL_S=LAB_L["size"],
            MEX=ME_W[0], MEY=ME_Y, CARD=ART.row_card("s05b-card", CELLS), CAM_WIDE5=CAM_WIDE5, CAM_END5=CAM_END5,
            D5="週五", D6="週六", ORD=ORD, PH5=PH5, PH5B=PH5B,
            L9=[[LX + 40, ME_Y + 38], [LX - 60, ME_Y + 38], [LX - 140, ME_Y - 42], [PH5["x"] + 320, ME_Y - 42]],
            L11=[[PH5B["x"] + 153, PH5B["y"] + 640], [PH5B["x"] + 153, 1060], [LX - 120, 1060], [LX + 40, 900]],
            CHIP5="記在資料庫", CARDDY=104, EN="珍珠奶茶", EP="$55", PK=PH_K,
            P0=[round(v, 1) for v in P0_9], C1=[4300, 920], C2=[4520, 600], P1=[4660, 556], DOCK=[round(v, 1) for v in DOCK])
S05B = words(S5, {"bi": "一筆", "da": "打開", "kai": ("開", 8), "zuo": "昨天", "ku2": ("資料庫", 11), "kan": ("看得到", 10)}, shift=SPLIT5) + S05B

S5_SFX = [(2, "whoosh", "push in on the bar")] + [(f, "pop", f"slip {i + 1} lands on the pile") for i, f in enumerate(LAND)] + [
    (T0, "whoosh", "the tower topples; slips fly to the ledger"),
    (T0 + 2, "step", "小單 squeezes out and runs, laying the line"),
    (RUN1 - 22 - 2, "whoosh", "ledger picture opens"),
] + [(RUN1 - 22 + k * 3 + 5, "write", f"slip becomes row {k + 1}") for k in range(9)] + [
    (RUN1 + 2, "pop", "小單 lands in its own row"),
    (S5.word("資料庫"), "pop", "label 資料庫 lands"),
    (S5.word("整理"), "slide", "rows straighten"),
] + [(S5.cue(b), "flap", f"header {h} flips in") for b, h in zip((3, 4, 5, 6), HEAD)] + [
    (S5.cue(b) + 7, "write", f"cell {c} fills") for b, c in zip((3, 4, 5, 6), CELLS)] + [
    (S5.word("一筆"), "tick", "records answer one by one"),
    (S5.cue(7) - 2, "pop", "小單's row snaps out of the ledger"),
    (S5.cue(8) - 10, "slide", "day board drops in"),
    (S5.cue(8), "flap", "週五 → 週六"),
    (S5.word("打開") + 2, "slide", "phone comes up"),
    (S5.cue(9) - 4, "whoosh", "row travels to the phone"),
    (S5.word("昨天") + 12, "pop", "row lands in 訂單紀錄"),
    (S5.cue(10), "slide", "blue phone slides in"),
    (S5.cue(11), "whoosh", "second phone tied to the ledger"),
    (S5.word("資料庫", after=11), "pop", "chip 記在資料庫"),
]

# ------------------------------------------------------------------ S06 儲存空間：放大東西的倉庫
SX_, SY_, SW_, SH_ = 5050, 1200, 1300, 560     # the stockroom's open panel
SIN = (SX_ + 4, SY_ + 4)
STK = ART.STOCK
PH6 = {"x": 6440, "y": 1340, "h": 420}          # b07: the phone returns at the right of the shelves, on their baseline
C6A = {"cx": 4520, "cy": 650, "z": 1.25}
C6B = {"cx": 5105, "cy": 480, "z": 0.9}         # b02–b03: phone and the whole ledger in the lower two-thirds, the files drop into the space above
C6C = {"cx": 5700, "cy": 1330, "z": 0.95}
C6N = {"cx": 5050, "cy": 1315, "z": 0.68}        # b06: the ledger (left) and the whole shelf unit (right) on one baseline; row 45 px
C6 = {"cx": 5195, "cy": 1315, "z": 0.62}         # b07 and S06's last frame: the phone has come back at the right
LX2, LY2 = 3750, 1060                            # b06: the ledger comes down beside the shelves (bottoms on y 1760)
SPLIT6 = 340
ITEMS = [  # w, h, drop centre x, tag, floor centre x, shelf slot, shelf scale
    {"w": 240, "h": 190, "x": 5300, "tag": "2 MB", "fx": 5330, "slot": "photo", "k": 0.66},
    {"w": 250, "h": 200, "x": 5600, "tag": "80 MB", "fx": 5650, "slot": "video", "k": 0.66},
    {"w": 160, "h": 225, "x": 5870, "tag": "300 KB", "fx": 5960, "slot": "invoice", "k": 0.6},
]
for it in ITEMS:
    sx, sy = STK["slots"][it["slot"]]
    it["sx"], it["sy"] = SIN[0] + sx, SIN[1] + sy
LTOP, FLOOR = LY - 5, SY_ + SH_ - 4             # the files land resting on the ledger's top edge, not over it
PK = PH5["h"] / 960
TILE = (PH5["x"] + PK * (20 + 24 + 90), PH5["y"] + PK * (20 + 152 + 88))           # photo0 tile centre (S05 place)
PK6 = PH6["h"] / 960
TILE6 = (PH6["x"] + PK6 * (20 + 24 + 90), PH6["y"] + PK6 * (20 + 152 + 88))        # … the returned phone's photo tile
DROP = [S6.cue(2), S6.word("影片"), S6.word("發票")]
LAUNCH = S6.cue(3) + 30
ROW6 = {"x": LIN[0] + 30 + 4 + 52 + 8 * 66 + 80, "y": LIN[1] + 548 + 96}             # under "A-12" in the new row (66 px type)
ROWR = (LX2 + 4 + 30 + 1132, LY2 + 4 + 548 + 48)                                   # the new row's right end, after the ledger comes down
DOT6 = [[ROWR[0], ROWR[1]], [5000, ROWR[1]], [5000, ITEMS[0]["sy"] + 24], [ITEMS[0]["sx"] - 19, ITEMS[0]["sy"] + 24]]   # row → under the shelf → A-12's pin
BL6 = [[ITEMS[0]["sx"], 1470], [PH6["x"] - 4, 1470]]                                 # shelf A-12 → the phone
REBUILD_LEDGER = r"""
S.future({x0: 3700, y0: -900, x1: 7000, y1: 2000, seed: 41, n: 14});
const LP = BK.panel(S, {x: @LX, y: @LY, w: @LW, h: @LH, html: @LEDHTML, z: 5});
const labL0 = S.label({text: @LABL_T, x: @LABL_X, y: @LABL_Y, size: @LABL_S, z: 12});
"""
ITEM_JS = r"""
const mkItem = (n) => { const it = @ITEMS[n], e = Bobo.mk("div", "bb-abs", S.world, {zIndex: "9"}); e.setAttribute("data-layout-allow-overflow", ""); const b = Bobo.mk("div", "bb-abs", e, {left: Bobo.px(-it.w / 2), top: Bobo.px(-it.h), width: Bobo.px(it.w), height: Bobo.px(it.h)});
  b.innerHTML = BK.art.item(n, it.w, it.h); [b].concat(Array.from(b.querySelectorAll("svg, div"))).forEach((x) => x.setAttribute("data-layout-allow-overflow", "")); // they drop in from above the frame
  const t = Bobo.mk("div", "bb-tag", b, {right: "-40px", top: "-34px", fontSize: "48px", padding: "12px 16px", zIndex: "3"}); t.textContent = it.tag; return {e, t, it}; };
const IT = [0, 1, 2].map(mkItem);
"""
S06A_T = REBUILD_LEDGER + r"""
S.cam.cut(0, @CAM_END5);
const ph = S.phone(Object.assign({screen: "orders", orders: @ORD, z: 4}, @PH5)); BK.phoneEntry(ph, @EN, @EP);
const L9 = S.line({pts: @L9, w: 20, z: 6}); L9.full(0);
const L11 = S.line({pts: @L11, w: 20, z: 6}); L11.full(0);
const ph2 = S.phone(Object.assign({body: "blue", screen: "orders", orders: @ORD, z: 4}, @PH5B)); BK.phoneEntry(ph2, @EN, @EP);
const chipW = Bobo.mk("div", "bb-abs", S.world, {zIndex: "11"});
const chip5 = S.chip({text: @CHIP5, x: 4930, y: 990, kind: "outline", size: 56, z: 11, parent: chipW});
const c50 = S.cam.at(0), csx = (4930 - c50.cx) * c50.z + 960, csy = (990 - c50.cy) * c50.z + 540;
BK.drive(S, chipW, (f) => { const c = S.cam.at(f), k = c50.z / c.z; return {x: c.cx + (csx - 960) / c.z - k * 4930, y: c.cy + (csy - 540) / c.z - k * 990, s: k}; }); // holds its place on screen while the camera pushes past (kept out of the logo corner)
const day = S.board({x: 4100, y: 120, cols: 2, g: 60, idle: [@D6], z: 6});
day.tiles[1].seq[0][1] = Bobo.FLAP.hl;
// ---- 0–28: the stage clears; push in on the phone, which turns from its order list back to the menu
ph2.out(16, "left", {dist: 900}); Bobo.leave(S, L11.el, 16, "mask", {dur: 7}); Bobo.leave(S, L9.el, 18, "mask", {dur: 7});
chip5.out(34, "flip", {dur: 5}); day.out(18, "top", {dist: 900});
[[ph2.el, 17], [L11.el, 17], [L9.el, 19], [chip5.el, 35], [day.el, 19]].forEach((q) => S.set(q[0], q[1], {display: "none"}));
S.cam.move(8, CUE.b01 + 2, @CAM6A, {ease: "inOut2"});
ph.show("menu", W.cai + 4, "slide");
// ---- b01 每一杯飲料的照片呢: the photos pulse; the pearl milk tea's photo lifts off the screen
[0, 1, 2, 3].forEach((i) => { const t = ph.part("menu.photo" + i), f = CUE.b01 + i * 3; S.tween(t, f - 4, f, {scale: 1}, {scale: 1.12}, "power2.out"); S.tween(t, f, f + 8, {scale: 1.12}, {scale: 1}, "power2.inOut"); });
S.set(ph.part("menu.photo0.art"), W.zhao + 2, {opacity: 0});
""" + ITEM_JS + r"""
const LIFT = W.zhao + 2, FL = BK.kf([[LIFT, [@TILE_X, @TILE_Y + 48, 0.5]], [LIFT + 34, [@ITEMS[0].x, 170, 1], "out3"], [CUE.b02 - 9, [@ITEMS[0].x, 150, 1], "sine"]]);
const DR = @DROP, L0 = @LAUNCH, PRESS = BK.kf([[CUE.b03 - 2, 0], [CUE.b03 + 14, 1, "out2"]]);
IT.forEach((o, n) => {
  const it = o.it, land = DR[n], F0 = L0 - 2 + n, F1 = L0 + 36 + n * 6; // they leave a beat before the ledger snaps back, so its header never lands under them
  Bobo.arrive(S, o.t, land + 3, "flip"); Bobo.leave(S, o.t, L0 + 2, "flip", {dur: 4});
  if (n > 0) Bobo.arrive(S, o.e.firstChild, land - 8, "maskDown", {dur: 4});
  BK.drive(S, o.e, (f) => {
    if (n === 0 && f < LIFT) return {o: 0};
    if (n === 0 && f < land - 9) { const v = FL(f); return {x: v[0], y: v[1] + 4 * Math.sin(f * 0.25), s: v[2]}; }
    if (n > 0 && f < land - 11) return {o: 0};
    const d = n === 0 ? 9 : 11, cA = S.cam.at(land - d), top = n === 0 ? 150 : cA.cy - 540 / cA.z + it.h + 70 / cA.z; // wipes in 70 px below the top edge, then falls
    if (f < land) { const u = (f - (land - d)) / d; return {x: it.x, y: Bobo.lerp(top, @LTOP, u * u), sy: 1.08}; }
    const press = PRESS(f), jit = f > CUE.b03 + 14 && f < F0 ? 6 * Math.sin(f * 2.1 + n * 2) : 0, sink = 0.13 * 700 * press + 26 * press;
    if (f < F0) { const sq = BK.wob(f, land, 0.16, 4, 1.3); return {x: it.x + jit + (it.x - 5550) * 0.12 * press, y: @LTOP + sink, sx: 1 + sq * 0.6 + 0.1 * press, sy: 1 - sq - 0.2 * press}; }
    if (f < F1) { // spat out up and over the ledger's right shoulder, then down into the stockroom (never across its text)
      const t = (f - F0) / (F1 - F0), a = (1 - t) * (1 - t) * (1 - t), b = 3 * (1 - t) * (1 - t) * t, c = 3 * (1 - t) * t * t, d = t * t * t;
      const P0 = [it.x, @LTOP + sink], C1 = [it.x + 420, -720], C2 = [6420 + 60 * n, 520], P3 = [it.fx, @FLOOR];
      return {x: a * P0[0] + b * C1[0] + c * C2[0] + d * P3[0], y: a * P0[1] + b * C1[1] + c * C2[1] + d * P3[1], r: 360 * Bobo.EASE.inOut2(t) * (n === 1 ? -1 : 1), sy: 1 + 0.25 * Math.exp(-(f - F0) / 5)}; }
    return {x: it.fx, y: @FLOOR, sy: 1 - BK.wob(f, F1, 0.18, 4, 1.3)};
  });
  S.tween(LP.wrap, land, land + 4, {y: 0}, {y: 14}, "power2.out"); S.tween(LP.wrap, land + 4, land + 12, {y: 14}, {y: 0}, "back.out(2)");
});
S.cam.move(LIFT + 4, CUE.b02 - 6, @CAM6B, {ease: "inOut2"}); // and holds: the ledger stays whole while the files land on it
// ---- b03 通常不放資料庫: the files press in; the ledger bulges, strains, and spits them out
const le = LP.el;
le.style.transformOrigin = "50% 100%";
S.each((f) => {
  let sx = 1 + 0.12 * PRESS(f), sy = 1 - 0.13 * PRESS(f), r = 0;
  if (f > CUE.b03 + 14 && f < L0) { r = 0.9 * Math.sin(f * 2.3); sx += 0.012 * Math.sin(f * 3.1); }
  if (f >= L0) { const k = Math.exp(-(f - L0) / 7) * Math.cos((f - L0) * 0.85); sx = 1 - 0.09 * k; sy = 1 + 0.16 * k; }
  le.style.transform = "rotate(" + r.toFixed(2) + "deg) scale(" + sx.toFixed(4) + "," + sy.toFixed(4) + ")";
});
S.cam.shake(L0, {amp: 9, dur: 10});
S.cam.move(L0 + 6, L0 + 46, @CAM6C, {ease: "inOut2", blur: true});
// ---- b04 叫做儲存空間: the stockroom opens where they land; label; small 物件儲存
const sst = S.station({kind: "stock", x: @SX_ + 450, y: @SY_ + 500, node: false, pic: {w: 300}, z: 5});
sst.pop(L0 + 30);
sst.open(CUE.b04, {x: @SX_, y: @SY_, w: @SW_, h: @SH_, html: @STOCKHTML});
S.label({text: @LABS_T, x: @LABS_X, y: @LABS_Y, size: 130, band: "photo", z: 12}).in(W.chu, "oversize");
Bobo.arrive(S, BK.tab(S, {text: @SMALL, x: @SMALL_X, y: @SMALL_Y, size: 72}), W.jian + 2, "flip"); // 物件儲存 flips down from the sign as a tab
[ph.el].forEach((e) => S.set(e, S.dur - 1, {opacity: 0}));
"""
S06A = fill(S06A_T, LX=LX, LY=LY, LW=LW, LH=LH, LEDHTML=ART.ledger_html("s06a", HEAD, CELLS, rows_done=9, me_done=True, cells_done=4, headers_done=4, extra=ART.new_row("s06a")),
            LABL_T="資料庫", LABL_X=LAB_L["x"], LABL_Y=LAB_L["y"], LABL_S=LAB_L["size"], CAM_END5=CAM_END5, ORD=ORD, PH5=PH5, PH5B=PH5B,
            L9=[[LX + 40, ME_Y + 38], [LX - 60, ME_Y + 38], [LX - 140, ME_Y - 42], [PH5["x"] + 320, ME_Y - 42]],
            L11=[[PH5B["x"] + 153, PH5B["y"] + 640], [PH5B["x"] + 153, 1060], [LX - 120, 1060], [LX + 40, 900]],
            CHIP5="記在資料庫", D6="週六", CAM6A=C6A, CAM6B=C6B, CAM6C=C6C, ITEMS=ITEMS, EN="珍珠奶茶", EP="$55",
            TILE_X=round(TILE[0], 1), TILE_Y=round(TILE[1], 1), DROP=DROP, LAUNCH=LAUNCH, LTOP=LTOP, FLOOR=FLOOR,
            SX_=SX_, SY_=SY_, SW_=SW_, SH_=SH_, STOCKHTML=ART.stock_html(), LABS_T="儲存空間", LABS_X=SX_ + SW_ - 681, LABS_Y=SY_ - 330,
            SMALL="物件儲存", SMALL_X=SX_ + SW_ - 681 + 40, SMALL_Y=SY_ - 330 + 191)
S06A = words(S6, {"cai": "菜單", "zhao": "照片", "chu": "儲存空間", "jian": "間"}) + S06A

S06B_T = REBUILD_LEDGER + r"""
S.cam.cut(0, @CAM6C);
S.set(labL0.el, 1, {display: "none"}); // 資料庫's label goes while it is off-screen: the last shot frames the whole ledger without it
const ph = S.phone(Object.assign({screen: "menu", z: 4}, @PH6)); // away until b07, when the photo is sent to it
ph.in(CUE.b07 - 2, "right", {dist: 900, dur: 14});
const tileArt = ph.part("menu.photo0.art"); S.init(tileArt, {opacity: 0});
BK.panel(S, {x: @SX_, y: @SY_, w: @SW_, h: @SH_, html: @STOCKHTML, z: 5});
S.label({text: @LABS_T, x: @LABS_X, y: @LABS_Y, size: 130, band: "photo", z: 12});
BK.tab(S, {text: @SMALL, x: @SMALL_X, y: @SMALL_Y, size: 72});
""" + ITEM_JS + r"""
// ---- b05 想成倉庫: each file hops onto its shelf; the photo's shelf gets its tag A-12
const SH = [CUE.b05 - 9, CUE.b05 - 3, CUE.b05 + 3];
const BL = S.line({pts: @BL6, w: 20, color: "photo", z: 8});
IT.forEach((o, n) => {
  const it = o.it, f0 = SH[n], f1 = f0 + 14;
  S.init(o.t, {opacity: 0});
  BK.drive(S, o.e, (f) => {
    if (f < f0) return {x: it.fx, y: @FLOOR};
    if (f < f1) { const u = (f - f0) / (f1 - f0), v = Bobo.EASE.inOut2(u); return {x: Bobo.lerp(it.fx, it.sx, v), y: Bobo.lerp(@FLOOR, it.sy, v) - 170 * Math.sin(Math.PI * u), s: Bobo.lerp(1, it.k, v)}; }
    if (n > 0 || f < CUE.b07) { // the photo hops on its shelf as 照片 is typed into the row
      const hu = n === 0 ? (f - @HOP6) / 12 : -1, hop = hu > 0 && hu < 1 ? 40 * Math.sin(Math.PI * hu) : 0;
      return {x: it.sx, y: it.sy - hop, s: it.k, sy: 1 - BK.wob(f, f1, 0.14, 4, 1.3) - (n === 0 ? BK.wob(f, @HOP6 + 12, 0.12, 4, 1.3) : 0)}; }
    // b07: the photo is taken off shelf A-12 and sent down the blue line to the phone
    const t0 = CUE.b07 + 6, t1 = W.na + 14, t2 = t1 + 6;
    if (f < t0) return {x: it.sx, y: it.sy - 26 * Bobo.EASE.out2((f - CUE.b07) / 6), s: it.k};
    if (f < t1) { const u = Bobo.EASE.inOut2((f - t0) / (t1 - t0)), p = BL.at(u * BL.L); return {x: p.x, y: p.y + 60, s: it.k}; }
    if (f < t2) { const u = Bobo.EASE.in2((f - t1) / (t2 - t1)); return {x: Bobo.lerp(BL.at(BL.L).x, @TILE6_X, u), y: Bobo.lerp(BL.at(BL.L).y + 60, @TILE6_Y + 95 * @TK, u), s: Bobo.lerp(it.k, @TK, u)}; }
    return {o: 0};
  });
});
const a12 = S.tag({text: "A-12", x: @ITEMS[0].sx, y: @ITEMS[0].sy + 18, size: 66, z: 10}).in(W.ku, "drop", {dist: 160});
// ---- b06 帳本裡只記一行字: pull back; the ledger comes down beside the shelves, both on one baseline; the row types itself as it
//      is said, and a dotted link travels from the row to shelf A-12 while it types
S.cam.move(W.ku + 10, CUE.b06 + 4, @CAM6, {ease: "inOut2"});
const LDX = BK.kf([[W.ku + 10, 0], [CUE.b06 + 4, @LDX, "out2"]]), LDY = BK.kf([[W.ku + 10, 0], [CUE.b06 + 4, @LDY, "in2"]]); // a curve: across first, then down
BK.drive(S, LP.wrap, (f) => ({x: LDX(f), y: LDY(f)}));
S.label({text: @LABL_T, x: @LABL2X, y: @LABL2Y, size: @LABL_S, z: 12}).in(CUE.b06 + 15, "oversize"); // both places named, side by side, once the ledger has settled
const nr = document.getElementById("s06b-new"), nt = document.getElementById("s06b-newt"), TF = @TYPEF;
Bobo.arrive(S, nr, TF[0] - 2, "flip");
BK.type(S, nt, @ROWTXT, TF);
BK.caret(S, nt, TF, CUE.b07 - 14, 66); // the row keeps a blinking caret until the fetch
// the shelf's tag never quite settles: a lazy swing all through the typing, a kick when A-12 is typed and when the photo is
// taken, and still again by the scene's last frame (S07 opens on it at rest)
const swayEnv = BK.kf([[W.ku + 4, 0], [W.ku + 30, 1, "inOut2"], [CUE.b07 + 26, 1], [S.dur - 8, 0, "inOut2"]]);
S.each((f) => { // soft-limited to ±11°: a tag turned further reads as covered to the layout check (its box is axis-aligned)
  const raw = 9 * swayEnv(f) * Math.sin((f - W.ku - 4) * 0.13) + BK.wob(f, TF[8], 16, 12, 0.5) + BK.wob(f, CUE.b07 + 6, 12, 9, 0.6);
  a12.el.style.rotate = (11 * Math.tanh(raw / 11)).toFixed(2) + "deg"; });
S.line({pts: @DOT6, w: 14, color: "photo", dotted: true, gap: 30, z: 8}).draw(TF[3] + 10, TF[11]); // reaches A-12 as A-12 is typed
// ---- b07 照著位置去拿: the phone comes back at the right; the photo is taken off A-12 and travels the blue line into it
S.cam.move(CUE.b07 - 12, CUE.b07 + 8, @CAM6E, {ease: "inOut2"});
BL.draw(CUE.b07 + 2, W.na + 4);
S.set(tileArt, W.na + 20, {opacity: 1});
S.tween(ph.part("menu.photo0"), W.na + 20, W.na + 28, {scale: 1.14}, {scale: 1}, "back.out(2)");
"""
ROWTXT = "珍珠奶茶｜照片：A-12"
Z6 = S6.word("只記", after=6)                                                    # 只記一行字: the row's first characters are on screen as it begins
TYPEF = [Z6 - SPLIT6 + 4 * i for i in range(4)] + [S6.word("的照片", after=6) - SPLIT6] + \
        [S6.word("照片", after=6) - SPLIT6, S6.word("片", after=6) - SPLIT6, S6.word("，", after=6) - SPLIT6] + \
        [S6.word(c, after=6) - SPLIT6 for c in ("哪", "個", "位", "置")]
S06B = fill(S06B_T, LX=LX, LY=LY, LW=LW, LH=LH, LEDHTML=ART.ledger_html("s06b", HEAD, CELLS, rows_done=9, me_done=True, cells_done=4, headers_done=4, extra=ART.new_row("s06b")),
            LABL_T="資料庫", LABL_X=LAB_L["x"], LABL_Y=LAB_L["y"], LABL_S=LAB_L["size"], CAM6C=C6C, PH6=PH6,
            SX_=SX_, SY_=SY_, SW_=SW_, SH_=SH_, STOCKHTML=ART.stock_html(), LABS_T="儲存空間", LABS_X=SX_ + SW_ - 681, LABS_Y=SY_ - 330,
            SMALL="物件儲存", SMALL_X=SX_ + SW_ - 681 + 40, SMALL_Y=SY_ - 330 + 191, ITEMS=ITEMS, FLOOR=FLOOR, BL6=BL6, TILE6_X=round(TILE6[0], 1), TILE6_Y=round(TILE6[1], 1),
            CAM6=C6N, CAM6E=C6, LABL2X=LX2, LABL2Y=LY2 - 198, ROWTXT=ROWTXT, TYPEF=TYPEF, DOT6=DOT6, HOP6=TYPEF[5] - 3, LDX=LX2 - LX, LDY=LY2 - LY, TK=round(0.5 * PK6 / PK, 4))
S06B = words(S6, {"ku": "倉庫", "yi": ("一行字", 6), "na": "去拿", "yong": "要用", "hou2": "時候"}, shift=SPLIT6) + S06B

S6_SFX = [
    (16, "slide", "blue phone and lines clear away; the phone turns back to its menu"),
    (29, "flap", "chip 記在資料庫 flips away"),
    (S6.cue(1), "pop", "menu photos pulse"),
    (S6.word("照片") + 2, "whoosh", "the drink photo lifts off the screen"),
    (DROP[0], "stamp", "照片 lands on the ledger with weight (2 MB)"),
    (DROP[1], "stamp", "影片 lands with weight (80 MB)"),
    (DROP[2], "stamp", "發票 lands with weight (300 KB)"),
    (S6.cue(3), "slide", "the files press into the ledger; it bulges"),
    (LAUNCH, "pop", "spring: the ledger spits the files out"),
    (LAUNCH + 4, "whoosh", "camera follows them down to the stockroom"),
    (S6.cue(4) - 14, "whoosh", "stockroom opens"),
    (S6.word("儲存空間"), "pop", "label 儲存空間"),
    (S6.word("間") + 2, "flap", "tab 物件儲存 flips down under the sign"),
    (S6.cue(5) - 9, "slide", "files slide onto the shelves"),
    (S6.word("倉庫"), "pop", "tag A-12 swings in"),
    (S6.word("一行字", after=6) + 4, "flap", "the ledger's new row turns over"),
    (S6.word("珍", after=6), "write", "the row types itself: 珍珠奶茶｜照片：A-12"),
    (S6.word("倉庫") + 10, "slide", "the ledger comes down beside the shelves"),
    (TYPEF[3] + 10, "write", "dotted link travels from the row to shelf A-12 while it types"),
    (S6.cue(7) - 16, "slide", "the phone comes back at the right"),
    (S6.cue(7) + 2, "slide", "photo taken off the shelf, sent down the blue line"),
    (S6.word("去拿") + 20, "pop", "photo lands back in the phone's menu"),
]

# ------------------------------------------------------------------ S07 機器在哪裡
PR_BAR, PR_LED, PR_STK = (3640, 442), (4760, 442), (5350, 1422)    # the three station pictures' rects (300 × 220)
CLX, CLY = [4300, 4720, 5140], 721                                  # the gathered cluster (picture bottom-centres)
C7M = {"cx": 4700, "cy": 980, "z": 0.68}
C7G = {"cx": 4720, "cy": 731, "z": 1.1}       # the gathered three, centred and large: they fill the frame between the fold and the tilt
C7S = {"cx": 4570, "cy": -1560, "z": 0.9}      # more sky, less white: the cloud fills the lower part only
C7H = {"cx": 4560, "cy": -1500, "z": 0.85}       # the floor sits above the logo corner (bottom-right 290 x 104 px)
C7R = {"cx": 4140, "cy": -1370, "z": 1.15}    # in on the rented machine (the first one); 儲存空間 and the 機房 sign stay wholly out of frame
C7R2 = {"cx": 4720, "cy": -1500, "z": 0.85}   # back out as the added machine slides in at the end of the row
C7F = {"cx": 4930, "cy": -1460, "z": 0.74}
CARRY = C7S["cy"] - 601                         # how far the three ride up in the tilt (the hall's geometry hangs on it)
RT = CLY + CARRY                                                    # rack tops (the cards land on them)
FLOOR7 = RT + 440                                                   # the hall floor: shorter racks, larger blocks
RACKS = [3880, 4300, 4720, 5140, 5560]          # four in the hall + the one added on 不夠再加: never more than five in frame
RW, RH = 280, FLOOR7 - RT
AC_X = 5330                                          # the AC hangs at the right end of the hall
PS = 76                                              # station-card sign plates: 56 px or more on screen in every hall shot
PERCH = [[-70, 1.22], [0, 1.0], [-36, 1.12]]        # on the cloud: different heights and sizes, each on its own bump
CLOUD_O = (4720, -1200)
SPLIT7A, SPLIT7B = 330, 634    # parts: map → lid → hall | chores, rent, more | the blocks (the hall is built and settled before each seam)
CARDS = [["bar", "後端", "order", PR_BAR], ["ledger", "資料庫", "order", PR_LED], ["stock", "儲存空間", "photo", PR_STK]]

HALL_JS = r"""
const RK = @RACKS, RT = @RT, RW = @RW, RH = @RH;
const mkRack = (x, z) => { const e = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(x - RW / 2), top: Bobo.px(RT), width: Bobo.px(RW), height: Bobo.px(RH), zIndex: String(z || 3)}); BK.svg(e, BK.art.rack(RW, RH), "0 0 " + RW + " " + RH, RW, RH, 0, 0); return e; };
const floor = S.line({pts: [[2900, @FLOOR + 7], [6500, @FLOOR + 7]], color: "ink", w: 14, z: 2}); floor.full(0); // the ground, inside the hall and outside it
const leds = () => Array.from(S.world.querySelectorAll(".rk-led"));
const blink = (f0, stop) => leds().forEach((c, i) => { const f = f0 + @OFF, ff = Math.min(f, stop || 1e9), on = Math.sin(ff * 0.21 + i * 1.7) + Math.sin(ff * 0.13 + i * 0.6) > -0.4; c.setAttribute("fill", on ? "#7FB77E" : "#FFFFFF"); });
const netW = Bobo.mk("div", "bb-abs", S.world, {left: "2900px", top: "-2300px", width: "3700px", height: "1300px", overflow: "hidden", zIndex: "1"}); // the hall's faint network, down to the floor
S.future({x0: 2940, y0: -2260, x1: 6560, y1: -1060, seed: 77, n: 8, parent: Bobo.mk("div", "bb-abs", netW, {left: "-2900px", top: "2300px"})});
const mkCard = (parent, kind, name, band, z) => { const c = Bobo.mk("div", "bb-abs", parent, {zIndex: String(z || 6)}); const pic = BK.picCard(S, kind, {x: -150, y: -220, w: 300, h: 220}, c, 1); const pw = Bobo.mk("div", "bb-abs", c, {left: "-150px", top: "18px", zIndex: "2"}); Bobo.plateEl(pw, name, @PS, band).style.position = "relative"; return {c, pic, pw}; };
"""
HALL_BUILT_JS = r"""
const wall = S.line({pts: [[3640, @FLOOR], [3640, -1880], [6600, -1880]], color: "ink", w: 14, r: 40, z: 2});
const tray = Bobo.mk("div", "bb-abs", S.world, {left: "3660px", top: "-1868px", width: "2920px", height: "90px", zIndex: "3"});
BK.svg(tray, '<g stroke="#111827" stroke-width="4" stroke-linecap="round"><rect x="0" y="0" width="2900" height="22" rx="6" fill="#C9A27E"/><path d="M0 32 H2900" fill="none" stroke-width="7"/><path d="M0 44 H2900" fill="none" stroke="#4B5563" stroke-width="7"/><path d="M160 20 V52 M480 20 V52 M800 20 V52 M1120 20 V52 M1440 20 V52 M1760 20 V52 M2080 20 V52 M2400 20 V52 M2720 20 V52" fill="none" stroke-width="5"/></g>', "-10 -10 2920 90", 2920, 90, -10, -10);
const ac = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@ACX), top: "-1830px", width: "210px", height: "116px", zIndex: "4"}); // at the right end, clear of the chore tags
BK.svg(ac, BK.art.ac(210, 116), "0 0 210 116", 210, 116, 0, 0);
const lab7 = S.label({text: @LAB7, x: 3700, y: -2066, size: 130, z: 12});
"""

S07A_T = r"""
S.future({x0: 3700, y0: -900, x1: 7000, y1: 2000, seed: 41, n: 14});
S.cam.cut(0, @C6);
// ---- the picture at frame 0 is S06's last frame
const LP = BK.panel(S, {x: @LX, y: @LY, w: @LW, h: @LH, html: @LEDHTML, z: 5});
const labL = S.label({text: @LABL_T, x: @LABL_X, y: @LABL_Y, size: @LABL_S, z: 12});
const SP = BK.panel(S, {x: @SX_, y: @SY_, w: @SW_, h: @SH_, html: @STOCKHTML, z: 5});
@SHELVED.forEach((q) => { const w = Bobo.mk("div", "bb-abs", SP.inner, {left: Bobo.px(q.x), top: Bobo.px(q.y), width: Bobo.px(q.w), height: Bobo.px(q.h), zIndex: "4"}); const b = Bobo.mk("div", "bb-abs", w, {width: Bobo.px(q.w0), height: Bobo.px(q.h0), transform: "scale(" + q.k + ")", transformOrigin: "0px 0px"}); b.innerHTML = BK.art.item(q.n, q.w0, q.h0); });
S.tag({text: "A-12", x: @A12X, y: @A12Y, size: 66, parent: SP.inner, z: 5});
const labS = S.label({text: @LABS_T, x: @LABS_X, y: @LABS_Y, size: 130, band: "photo", z: 12});
const tabS = BK.tab(S, {text: @SMALL, x: @SMALL_X, y: @SMALL_Y, size: 72});
const dot = S.line({pts: @DOT6, w: 14, color: "photo", dotted: true, gap: 30, z: 8}); dot.full(0);
const bl = S.line({pts: @BL6, w: 20, color: "photo", z: 8}); bl.full(0);
const ph = S.phone(Object.assign({screen: "menu", z: 4}, @PH6));
""" + HALL_JS + r"""
// ---- 0–70 講到這裡，你可能會問: S06's last picture holds whole (ledger, shelf A-12, phone) while its lines and labels clear;
//      the phone steps out, and one fast blurred pan carries us to the gathering while the two rooms fold into their pictures
Bobo.leave(S, dot.el, 14, "mask", {dur: 6}); Bobo.leave(S, bl.el, 16, "mask", {dur: 6}); [[dot.el, 15], [bl.el, 17]].forEach((q) => S.set(q[0], q[1], {display: "none"}));
labS.out(16, "flip"); labL.out(16, "flip"); Bobo.leave(S, tabS, 15, "flip", {dur: 6}); S.set(tabS, 16, {display: "none"}); ph.out(@PH_OUT, "right", {dist: 1100, dur: 10});
BK.closePanel(S, SP, @FOLD_S, {x: @PRS[0], y: @PRS[1], w: 300, h: 220}, 12); S.set(SP.wrap, @FOLD_S, {display: "none"});
BK.closePanel(S, LP, @FOLD_L, {x: @PRL[0], y: @PRL[1], w: 300, h: 220}, 12); S.set(LP.wrap, @FOLD_L, {display: "none"});
S.cam.move(@PAN0, @PAN1, @C7G, {ease: "inOut2", blur: true});
// ---- the three places as cards in the screen layer (so the tilt can carry them sharp while the world streaks):
//      the rooms' pictures glide into a row, the bar slides in on 後端; each sign flips in as it is named
const CL = @CLX, NAME = [W.hou + 4, W.zi, W.cang];
const PATH = [BK.kf([[W.hou - 12, [3000, @CLY]], [W.hou, [CL[0], @CLY], "expo"]]), BK.kf([[@FOLD_L, @FROM[1]], [@FOLD_L + 34, [CL[1], @CLY], "inOut2"]]), BK.kf([[@FOLD_S, @FROM[2]], [@FOLD_S + 38, [CL[2], @CLY], "inOut2"]])];
const SHOW = [W.hou - 12, @FOLD_L, @FOLD_S], HOP = [W.dao, W.di, W.zai], HUD = [[-30, -4], [16, 3], [-12, -2.5]];
const LEVEL = BK.kf([[@T0, 0], [CUE.b02 - 2, 1, "inOut2"]]), PER = @PERCH, SET = BK.kf([[@GO + 3, 0], [@GO + 11, 1, "in2"]]);
const carry = (f) => (f < @T0 ? 0 : f > CUE.b02 ? @CARRY : (@CARRY * (S.cam.at(f).cy - @CGY)) / (@CSY - @CGY)); // they ride the tilt up
const bob = (f) => (f > CUE.b02 && f < @LID0 ? 7 * Math.sin((f - CUE.b02) * 0.33) * Math.min(1, (@LID0 - f) / 8) : 0);
const cards = @CARDS.map((c, i) => {
  const k = mkCard(S.under, c[0], c[1], c[2], 6);
  BK.pin(S, k.c, (f) => { if (f < SHOW[i]) return null; const q = PATH[i](f), h = f > HOP[i] && f < HOP[i] + 10 ? -34 * Math.sin((Math.PI * (f - HOP[i])) / 10) : 0, u = 1 - LEVEL(f);
    const L = LEVEL(f), D = SET(f), land = BK.wob(f, @GO + 11, 9, 4, 1.4);
    return {x: q[0], y: q[1] + carry(f) + bob(f) + h + HUD[i][0] * u + PER[i][0] * L * (1 - D) + land, r: HUD[i][1] * u, s: 1 + (PER[i][1] - 1) * L * (1 - D)}; });
  // a loose huddle on the ground; perched at their own heights and sizes on the cloud; set down onto their machines as the lid lifts
  Bobo.arrive(S, k.pw, NAME[i], "flip");
  return k;
});
// ---- the map under them: the order line reaches 後端 and 資料庫, the blue line reaches 儲存空間 as each is said
const gl = S.line({pts: [[3300, @GY], [CL[1], @GY]], w: 24, z: 2}); gl.draw(W.hou + 2, W.zi + 3);
const gb = S.line({pts: [[3300, @GY + 200], [CL[2] - 200, @GY + 200], [CL[2], @GY]], w: 24, color: "photo", z: 2}); gb.draw(W.zi + 10, W.cang);
[[CL[0], "order", W.hou + 2 + Math.round((W.zi + 1 - W.hou) * (CL[0] - 3300) / (CL[1] - 3300))], [CL[1], "order", W.zi + 3], [CL[2], "photo", W.cang]].forEach((n) => S.station({x: n[0], y: @GY, line: n[1], pic: false, z: 3}).pop(n[2]));
// ---- b01 這些東西到底在哪裡: the 在哪裡？ tag drops in over the three and swings
const pin = Bobo.mk("div", "bb-abs", S.under, {zIndex: "7"});
BK.svg(pin, '<path d="M0 -1400 V0" stroke="#111827" stroke-width="5"/>', "-10 -1400 20 1400", 20, 1400, -10, -1400);
const pt = Bobo.mk("div", "bb-tag", pin, {fontSize: "84px", padding: "22px 30px", top: "0px"}); pt.textContent = @PIN; S.init(pt, {xPercent: -50});
const pdrop = BK.kf([[CUE.b01 - 10, -620], [CUE.b01, 0, "back"]]);
BK.pin(S, pin, (f) => (f < CUE.b01 - 10 || f > @PINOUT ? null : {x: 4720, y: @PINY + pdrop(f) + carry(f) + bob(f) - (f > @PINOUT - 10 ? 1400 * Math.pow((f - @PINOUT + 10) / 10, 3) : 0), r: BK.wob(f, CUE.b01, 6, 14, 0.42)}));
// ---- b02 雲端不在天上: tilt up, fast — the three ride along and land perched on a cloud…
S.cam.move(@T0, CUE.b02, @C7S, {ease: "inOut2", blur: true});
S.cam.move(CUE.b02 + 2, @GRAB, @C7L, {ease: "inOut2"}); // …and comes down a little: the cloud sits on the ground, 小單 at its foot
RK.slice(0, 4).forEach((x) => mkRack(x));
S.init(floor.el, {opacity: 0}); S.set(floor.el, CUE.b02, {opacity: 1}); // the ground the cloud sits on (out of frame until the camera comes down)
const cloud = Bobo.mk("div", "bb-abs", S.world, {zIndex: "8"});
BK.svg(cloud, BK.art.cloud(@CLOUDC, 9) + '<rect x="-880" y="-150" width="1760" height="300" fill="#FFFFFF"/>' +
  '<clipPath id="cl7u"><rect x="-1300" y="118" width="2600" height="200"/></clipPath><g clip-path="url(#cl7u)" opacity="0.34" fill="#C9A27E">' +
  @CLOUDB.map((c) => '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + c[2] + '"/>').join("") + "</g>" + BK.art.cloudArcs(@ARCS), "-1240 -560 2480 1020", 2480, 1020, -1240, -560); // a tea-tone underside
// the lid: still while the three perch; trembles while 小單 strains; comes half up, tilted at 小單's side, and holds; then it flies off
const RISE = BK.kf([[@UP0, 0], [@HOLD7, -120, "out3"], [@GO, -120], [@GO + 3, -150, "out2"], [@LID1, -1900, "in2"]]);
const ROT = BK.kf([[@UP0, 0], [@HOLD7, 5, "out3"], [@GO, 5], [@GO + 3, 6], [@LID1, 16, "in2"]]);
const shk = (f) => (f >= @STR0 && f < @UP0 ? 1 : f >= @HOLD7 && f < @GO ? 0.6 : 0);
BK.drive(S, cloud, (f) => ({x: @CLO[0] + 2 * shk(f) * Math.sin(f * 3.7), y: @CLO[1] + bob(f) + RISE(f) + 3 * shk(f) * Math.sin(f * 2.9), r: ROT(f) + 0.3 * shk(f) * Math.sin(f * 4.1)}));
@SKY.forEach((c, i) => { const e = Bobo.mk("div", "bb-abs", S.world, {zIndex: "8"}); BK.svg(e, BK.art.cloud(c[2], 7), "-400 -300 800 600", 800, 600, -400, -300); BK.drive(S, e, (f) => ({x: c[0] + (f - 180) * (i % 2 ? -0.5 : 0.5), y: c[1] + (f - 3 > @GO + 3 ? 1.25 * (RISE(f - 3) + 150) : 0)})); });
// ---- 小單 climbs up at the cloud's foot, takes hold of its edge, strains (a beat of effort), heaves the lid half up and holds it
//      there with the machines peeking out underneath, then shoves it away and hops into the hall
const D = S.dan({x: @DX7, y: @FLOOR + 420, h: @DH, hidden: true, seed: 21, z: 6});
D.show(@CL0).pose(@CL0, "curious").hop(@CL0, @CL1, {x: @DX7, y: @FLOOR}, {peak: 140}).look(@CL1 - 2, 8, -8, 6);
D.slide(@GRAB, @GRAB + 4, {x: @DX7 + 130, y: @FLOOR}).pose(@GRAB, "neutral").look(@GRAB, 6, -8, 4).pose(@STR0, "squeezed"); // in under the cloud's edge
D.pose(@GO + 3, "happy").look(@GO + 3, 3, -10, 5).hop(@IN0, @IN1, {x: @DXH, y: @FLOOR}, {peak: 240}).look(@IN1, -5, -8, 8);
BK.danStretch(S, D, (f) => { // crouch, strain, push up, hold, heave, let go — about its feet (net of the effort face's own squash)
  const q = st7(f);
  return f >= @STR0 && f < @GO + 3 ? [q[0] / 1.16, q[1] / 0.8, q[2]] : q;
});
function st7(f) {
  if (f < @GRAB || f > @GO + 16) return [1, 1, 0];
  if (f < @STR0) { const u = Bobo.EASE.out2((f - @GRAB) / (@STR0 - @GRAB)); return [1 + 0.08 * u, 1 - 0.14 * u, 0]; }
  if (f < @UP0) { const u = (f - @STR0) / (@UP0 - @STR0); return [1.08 - 0.04 * u, 0.86 + 0.12 * u, 3 * Math.sin(f * 3.1)]; }
  if (f < @HOLD7) { const u = Bobo.EASE.out3((f - @UP0) / (@HOLD7 - @UP0)); return [1.04 - 0.12 * u, 0.98 + 0.24 * u, 2 * Math.sin(f * 3.1)]; } // stands up under the edge: the lid rides on its cap
  if (f < @GO) return [0.92, 1.22 + 0.02 * Math.sin(f * 2.7), 2.5 * Math.sin(f * 3.3)];
  if (f < @GO + 3) return [0.88, 1.22 + (0.14 * (f - @GO)) / 3, 0];
  const t = f - @GO - 3; return [1 - 0.12 * Math.exp(-t / 2.5), 1 + 0.36 * Math.exp(-t / 2.5) * Math.cos(t * 0.9), 0];
}
// ---- …and under the lid, the machine hall (b03 別人機房裡的電腦)
""" + HALL_BUILT_JS + r"""
wall.draw(@LID1 - 4, @LID1 + 14);
Bobo.arrive(S, netW, @LID1 + 14, "maskUp", {dur: 22}); // the hall's faint network is uncovered from the floor up once the lid is gone
Bobo.arrive(S, tray, @LID1 + 12, "mask", {dur: 12});
Bobo.arrive(S, ac, @LID1 + 22, "pop", {dur: 8});
lab7.in(CUE.b03, "oversize");
S.cam.move(@LID1 - 2, CUE.b03 + 20, @C7H, {ease: "inOut2"});
S.each((f) => blink(f));
"""
SHELVED = []
for n, it in enumerate(ITEMS):
    if n == 0:
        continue                                  # the photo went to the phone at the end of S06
    k = it["k"]
    SHELVED.append({"n": n, "k": k, "w0": it["w"], "h0": it["h"], "w": it["w"] * k, "h": it["h"] * k,
                    "x": it["sx"] - SIN[0] - it["w"] * k / 2, "y": it["sy"] - SIN[1] - it["h"] * k})
CLOUDB = [[x, 76, 130] for x in range(-1000, 1001, 100)] + [[-1000, 21, 175], [980, 26, 170]]   # the base: it sits on the ground (rim at y -985)
CLOUDC = [[-420, -140, 180], [0, -50, 200], [420, -106, 180], [-980, -168, 82], [-700, -168, 82], [-560, -168, 82], [-280, -168, 82], [-140, -168, 82], [140, -168, 82], [280, -168, 82], [560, -168, 82], [-880, -170, 170], [640, -160, 150], [-760, -60, 200], [-260, -10, 200], [220, -10, 200], [720, -40, 210], [-80, -192, 60], [80, -192, 60]] + CLOUDB   # bumps under the perched cards, shoulders over every rack corner, base on the ground (coverage checked: no rack shows before the lift)
ARCS = [[-600, 40, 60], [-170, 70, 70], [300, 50, 60], [700, 30, 50], [-930, 30, 46]]
SKY = [[3880, -2030, [[-90, 10, 70], [0, -20, 90], [100, 10, 66]]], [5600, -2070, [[-110, 10, 64], [-10, -24, 88], [90, 6, 72], [170, 18, 48]]]]
T0_7 = S7.word("？") + 3
LID0 = S7.word("不在") + 6                       # the perched three stop bobbing: 小單 has hold of the cloud
CL0 = S7.word("雲端"); CL1 = CL0 + 11              # 小單 climbs up at the cloud's foot
GRAB, STR0 = S7.word("不在") + 2, S7.word("不在") + 6   # takes hold; strains
UP0, HOLD7 = S7.word("天上") + 1, S7.word("天上") + 8   # the lid comes half up; held there about half a second
GO = HOLD7 + 15                                   # the heave: the lid comes away
LID1 = GO + 17                                    # the lid is gone
IN0, IN1 = GO + 7, GO + 21                        # 小單 hops into the hall
PINOUT = UP0 + 3
C7L = {"cx": 4450, "cy": -1420, "z": 0.8}         # the cloud's foot: the ground, 小單 (144 px), the perched three, the lid's left edge
DX7, DXH = 3470, 4090                              # 小單 at the cloud's foot; then in the hall, between machines 1 and 2
DAN7_END = 5330                                   # where 小單 hops aside as the new machine slides in (S07B's end, S07C's start)
S07A = fill(S07A_T, C6=C6, LX=LX2, LY=LY2, LW=LW, LH=LH,
            LEDHTML=ART.ledger_html("s07a", HEAD, CELLS, rows_done=9, me_done=True, cells_done=4, headers_done=4, extra=ART.new_row("s07a", ROWTXT)),
            LABL_T="資料庫", LABL_X=LX2, LABL_Y=LY2 - 198, LABL_S=LAB_L["size"], SX_=SX_, SY_=SY_, SW_=SW_, SH_=SH_,
            STOCKHTML=ART.stock_html(), SHELVED=SHELVED, A12X=ITEMS[0]["sx"] - SIN[0], A12Y=ITEMS[0]["sy"] - SIN[1] + 18,
            LABS_T="儲存空間", LABS_X=SX_ + SW_ - 681, LABS_Y=SY_ - 330, SMALL="物件儲存", SMALL_X=SX_ + SW_ - 681 + 40, SMALL_Y=SY_ - 330 + 191,
            DOT6=DOT6, BL6=BL6, PH6=PH6, RACKS=RACKS, RT=RT, RW=RW, RH=RH, FLOOR=FLOOR7,
            PRL=(LX2, LY2 + PR_LED[1] - LY), PRS=PR_STK, C7M=C7M, C7G=C7G, C7S=C7S, C7H=C7H, CGY=C7G["cy"], CSY=C7S["cy"], CARRY=CARRY,
            FROM=[[PR_BAR[0] + 150, PR_BAR[1] + 220], [LX2 + 150, LY2 + PR_LED[1] - LY + 220], [PR_STK[0] + 150, PR_STK[1] + 220]],
            CLX=CLX, CLY=CLY, CARDS=[c[:3] for c in CARDS], T0=T0_7, GY=CLY + 240, OFF=0, LID0=LID0, LID1=LID1, PIN="在哪裡？", PINY=CLY - 220 - 40 - 128,
            PINOUT=PINOUT, CLOUDC=CLOUDC, CLO=list(CLOUD_O), SKY=SKY, LAB7="機房", PS=PS, PERCH=PERCH, ARCS=ARCS, ACX=AC_X,
            FOLD_S=52, FOLD_L=58, PAN0=46, PAN1=64, PH_OUT=44, CLOUDB=CLOUDB, C7L=C7L, CL0=CL0, CL1=CL1, GRAB=GRAB, STR0=STR0,
            UP0=UP0, HOLD7=HOLD7, GO=GO, IN0=IN0, IN1=IN1, DX7=DX7, DXH=DXH, DH=DH)
S07A = words(S7, {"hou": "後端", "zi": "資料庫", "cang": "倉庫", "dao": "到底", "di": "底", "zai": ("在哪", 1)}) + S07A

S07B_T = r"""
S.cam.cut(0, @C7H);
""" + HALL_JS + HALL_BUILT_JS + r"""
wall.full(0);
RK.slice(0, 4).forEach((x) => mkRack(x));
@CARDS.forEach((c, i) => { const k = mkCard(S.world, c[0], c[1], c[2], 6); k.c.style.left = Bobo.px(@CLX[i]); k.c.style.top = Bobo.px(@RT); });
// ---- b04–b06 不用自己買機器、拉網路、顧冷氣: three chores hang on what they are about; each is struck as it is said
const CH = @CHORES, ST = [W.mai, CUE.b05, CUE.b06];
CH.forEach((c, i) => {
  const t = S.tag({text: c[0], x: c[1], y: c[2], size: @CHS, z: 10}).in(W.shop + 4 + i * 7); // they swing in as the shop is named, each clean well before its strike
  const cy = c[2] + 46 + 3 + 0.28 * @CHS + @CHS / 2, w = c[0].length * @CHS / 2 + 14; // through the middle of the word, thin enough to leave it readable
  const k = S.strike({x0: c[1] - w, y0: cy + 9, x1: c[1] + w, y1: cy - 9, w: 6, z: 11}).hit(ST[i]);
  t.out(CUE.b06 + 22 + i * 2, "flip", {dur: 6}); Bobo.leave(S, k.el, CUE.b06 + 21 + i * 2, "cut"); // gone before the push
});
// ---- b07 跟雲端廠商租: a 租用 tag on one machine; push to it
S.tag({text: @RENT, x: @R4, y: @RT, size: 64, z: 10}).in(CUE.b07);
S.cam.move(CUE.b07 - 18, CUE.b07 + 2, @C7R, {ease: "inOut2"});
// ---- b08 用多少算多少: a usage meter on that machine ticks up and down with the load; b09 不夠再加: it pegs, another machine slides in
const gz = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@R4), top: Bobo.px(@RT + 250), zIndex: "9"});
BK.svg(gz, BK.art.gauge(78), "-90 -90 180 180", 180, 180, -90, -90);
Bobo.arrive(S, gz, CUE.b08 - 4, "pop", {dur: 8});
const needle = gz.querySelector(".gauge-n");
const load = (f) => (f < CUE.b08 ? -55 : f < W.bu ? -20 + 34 * Math.sin((f - CUE.b08) * 0.22) * Math.sin((f - CUE.b08) * 0.05 + 0.6) : f < W.jia ? Bobo.lerp(-20, 68, Bobo.EASE.out3(Math.min(1, (f - W.bu) / 8))) + 3 * Math.sin(f * 2.4) : Bobo.lerp(68, -12, Bobo.EASE.out3(Math.min(1, (f - W.jia) / 12))));
S.each((f) => { needle.setAttribute("transform", "rotate(" + load(f).toFixed(1) + ")"); blink(f); });
const r5 = mkRack(@R5);
r5.setAttribute("data-layout-allow-overflow", ""); S.init(r5, {x: 1100});
S.tween(r5, W.jia - 12, W.jia + 2, {x: 1100}, {x: 0}, "power2.out"); // slides in from the side on 加, decelerating into the row
S.cam.move(@RUN0 + 6, W.jia + 2, @C7R2, {ease: "inOut2"}); // follows 小單's dash along the row; the meter stays in view
// ---- 小單, the viewer's stand-in: watches each chore struck off; climbs onto the first machine and hangs 租用 on it; watches the
//      meter from up there; jumps down and dashes to the end of the row; hops aside as the new machine slides in
const D = S.dan({x: @DXH, y: @FLOOR, h: @DH, pose: "happy", seed: 21, z: 6});
D.look(-1, -5, -8, 1).pose(W.shop - 6, "curious").look(W.shop, -7, -7, 6).look(W.shop + 7, 1, -9, 6).look(W.shop + 14, 8, -7, 6); // each chore tag as it swings in
[[W.mai, -7], [CUE.b05, 0], [CUE.b06, 8]].forEach((q) => D.hop(q[0] - 3, q[0] + 6, {x: @DXH, y: @FLOOR}, {peak: 22}).pose(q[0] - 3, "happy").look(q[0] - 6, q[1], -8, 4).pose(q[0] + 10, "curious"));
D.look(CUE.b07 - 30, -6, -6, 5).hop(CUE.b07 - 25, CUE.b07 - 13, {x: @RX0, y: @RT}, {peak: 170}).pose(CUE.b07 - 13, "happy");
D.lean(CUE.b07 - 13, 13, 4).look(CUE.b07 - 13, 8, 7, 4).lean(CUE.b07 - 1, 0, 6); // leans over the edge: hangs 租用 on the machine
D.pose(CUE.b08 - 6, "curious").lean(CUE.b08 - 4, 9, 6).look(CUE.b08 - 4, 4, 9, 5).look(CUE.b08 + 6, -3, 9, 6).look(CUE.b08 + 13, 6, 9, 6);
D.lean(@RUN0 - 4, 0, 4).hop(@RUN0, @RUN0 + 8, {x: @DXH, y: @FLOOR}, {peak: 60}).walk(@RUN0 + 8, W.bu + 2, {x: @RUNX, y: @FLOOR});
D.pose(W.bu + 2, "alarmed").look(W.bu + 2, -8, -3, 4).look(W.jia - 13, 9, 0, 3).hop(W.jia - 10, W.jia, {x: @ASIDE, y: @FLOOR}, {peak: 90});
D.pose(W.jia + 2, "happy").look(W.jia + 4, 8, -3, 6);
// ---- 還有一件事常被誤會: pull back over the whole hall
"""
CHORES = [["買機器", RACKS[0], -1850], ["拉網路", RACKS[2], -1850], ["顧冷氣", AC_X + 105, -1714]]   # pins: the cable tray above machine 1, the tray mid-hall, under the AC
S07B = fill(S07B_T, C7H=C7H, RACKS=RACKS, RT=RT, RW=RW, RH=RH, FLOOR=FLOOR7, LAB7="機房", CARDS=[c[:3] for c in CARDS], CLX=CLX,
            CHORES=CHORES, OFF=SPLIT7A, RENT="租用", R4=RACKS[0], R5=RACKS[4], C7R=C7R, C7R2=C7R2, C7F=C7F, PS=PS, ACX=AC_X, CHS=66,
            DXH=DXH, DH=DH, RX0=RACKS[0] - 68, RUN0=S7.cue(8) + 14 - SPLIT7A, RUNX=RACKS[4] - 120, ASIDE=DAN7_END)
S07B = words(S7, {"mai": "買機器", "shop": "茶鋪", "er": "而是", "bu": ("不夠", 9), "jia": ("加", 9)}, shift=SPLIT7A) + S07B

S07C_T = r"""
S.cam.cut(0, @C7R2);
S.cam.move(2, CUE.b10 - 10, @C7P10, {ease: "inOut2"}); // 還有一件事常被誤會: pull back over the hall and the ground outside it
S.cam.move(CUE.b11 - 30, CUE.b11 - 6, @C7P, {ease: "inOut2"}); // pull back as they squeeze together
""" + HALL_JS + HALL_BUILT_JS + r"""
wall.full(0);
const racks = RK.map((x) => mkRack(x));
const cards = @CARDS.map((c, i) => { const k = mkCard(S.world, c[0], c[1], c[2], 6); k.c.style.left = Bobo.px(@CLX[i]); k.c.style.top = Bobo.px(@RT); return k; });
const rent = S.tag({text: @RENT, x: @R4, y: @RT, size: 64, z: 10});
const gz = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(@R4), top: Bobo.px(@RT + 250), zIndex: "9"});
BK.svg(gz, BK.art.gauge(78), "-90 -90 180 180", 180, 180, -90, -90);
gz.querySelector(".gauge-n").setAttribute("transform", "rotate(-12)");
S.each((f) => blink(f, @FREEZE));
// ---- 租用 and the meter go as we pull back; so do the AC and the 機房 sign (the hall itself stays: walls, cable tray, network)
rent.out(26, "flip"); Bobo.leave(S, gz, 28, "flip", {dur: 6});
[ac, lab7.el].forEach((e, i) => { Bobo.leave(S, e, 30 + i * 2, "flip", {dur: 8}); S.set(e, 31 + i * 2, {display: "none"}); });
// ---- 小單 (beside the new machine at the end of S07B) trots off to the right and out of the picture before the diagram
const D = S.dan({x: @DANX, y: @FLOOR, h: @DH, pose: "happy", seed: 23, z: 6});
D.look(-1, 8, -3, 1).pose(5, "curious").walk(7, 30, {x: 6080, y: @FLOOR}).hide(31);
// ---- b10 圖上畫了四個方塊，不代表有四台機器: the four role blocks as a diagram — 前端 outside the hall, on a phone, lower and to the
//      left (never on a machine); 後端, 資料庫, 儲存空間 over their machines; a count bracket over all four carries ＝4 台？, struck on 機器
const fph = S.phone({x: @FPX, y: @FPY, h: @FPH, screen: "menu", z: 4});
Object.values(fph.pages).forEach((p) => (p.style.display = "none")); // a blank screen: the 前端 block is what this phone shows
fph.in(CUE.b10 - 4, "left", {dist: 1000});
const fe = mkCard(S.world, "counter", @FE, "order", 6); fe.c.style.left = Bobo.px(@FEX); fe.c.style.top = Bobo.px(@FPY + 320); // on the phone's screen
Bobo.arrive(S, fe.c, CUE.b10, "drop", {dist: 240});
const brk = S.line({pts: [[@FEX, @BRA], [@FEX, @BRY], [RK[3], @BRY], [RK[3], @BRK]], w: 8, color: "ink", r: 16, z: 9});
brk.draw(W.you - 12, W.you - 2);
const ticks = [RK[1], RK[2]].map((x) => { const t = S.line({pts: [[x, @BRY], [x, @BRK]], w: 8, color: "ink", z: 9}); t.draw(W.you - 6, W.you - 2); return t; });
const eq = S.chip({text: @EQ4, x: @EQX, y: @EQY, kind: "outline", size: 72, z: 10}).in(W.you, "flip"); // on the bracket, across the four
const ek = S.strike({x0: @EQX - 12, y0: @EQY + 112, x1: @EQX + @EQW + 12, y1: @EQY + 16, w: 14, z: 11}).hit(W.qi);
// ---- b11 一開始…擠在同一台: 前端 (with its phone) and 儲存空間 step out; 後端 and 資料庫 hop onto one machine, stacked and squeezed;
//      the roof (wall line, cable tray) lifts off during the pull-back so the stack and the copies stand clear
[fe.c, fph.el, cards[2].c, eq.el, ek.el].forEach((e, i) => { Bobo.leave(S, e, CUE.b11 - 14 + Math.min(i, 3), "flip", {dur: 6}); S.set(e, CUE.b11 - 13 + Math.min(i, 3), {display: "none"}); });
[brk].concat(ticks).forEach((l) => { Bobo.leave(S, l.el, CUE.b11 - 12, "mask", {dur: 6}); S.set(l.el, CUE.b11 - 11, {display: "none"}); });
[[wall.el, CUE.b11 - 6], [tray, CUE.b11 - 4]].forEach((q) => { Bobo.leave(S, q[0], q[1], "maskUp", {dur: 10}); S.set(q[0], q[1] + 1, {display: "none"}); });
const LAND = [W.shi, W.pao, W.hao];
const ANS = (f, f0) => (f > f0 - 4 && f < f0 + 10 ? 0.09 * Math.sin((Math.PI * (f - f0 + 4)) / 14) : 0); // a beat of answer on 少 / 多
[[0, CUE.b11 - 14, CUE.b11, RK[0] - @CLX[0], 0], [1, CUE.b11 - 10, CUE.b11 + 6, RK[0] - @CLX[1], -@STACK]].forEach((m) => {
  const [i, f0, f1, dx, dy] = m;
  BK.drive(S, cards[i].c, (f) => {
    if (f < f0) return {};
    if (f < f1) { const u = (f - f0) / (f1 - f0), v = Bobo.EASE.inOut2(u); return {x: dx * v, y: dy * v - 200 * Math.sin(Math.PI * u)}; }
    const q = BK.wob(f, f1, 0.2, 4, 1.2), a = ANS(f, W.shao), env = Math.min(1, Math.max(0, (f - f1 - 8) / 14)) * Math.min(1, Math.max(0, (LAND[0] - 10 - f) / 16));
    const tt = env * Math.sin((f - f1) * 0.17); // squeezed: the top block teeters, the bottom one takes the weight
    const spawn = i === 0 ? LAND.reduce((acc, l) => acc + BK.wob(f, l - 16, 0.12, 3, 1.6), 0) : 0; // 後端 squashes as each copy is spawned
    return {x: dx, y: dy, sx: 1 + q * 0.5 + a + (i === 0 ? 0.025 * Math.abs(tt) : 0) + spawn * 0.5, sy: 1 - q + a - (i === 0 ? 0.03 * Math.abs(tt) : 0) - spawn, r: i === 1 ? 2.6 * tt : 0};
  });
});
// ---- b12 同時跑好幾份: 後端 peels off three copies, one onto each of three machines
const SL0 = CUE.b13 + 24, SL1 = CUE.b13 + 56;
// the machine nobody uses leaves as the copies peel off: no idle racks between the groups
S.tween(racks[1], LAND[0] - 16, LAND[0] - 4, {y: 0}, {y: -140}, "power3.in"); Bobo.leave(S, racks[1], LAND[0] - 4, "maskUp", {dur: 12}); S.set(racks[1], LAND[0] - 3, {display: "none"});
[2, 3, 4].forEach((r, j) => {
  const k = mkCard(S.world, @CARDS[0][0], @CARDS[0][1], @CARDS[0][2], 7), x0 = RK[1], y0 = @RT - 150, x1 = RK[r], f0 = LAND[j] - 16, f1 = LAND[j];
  BK.drive(S, k.c, (f) => {
    if (f < f0) return {o: 0};
    if (f < f0 + 4) { const u = (f - f0) / 4; return {x: x0, y: y0, s: Bobo.lerp(1.3, 1, Bobo.EASE.expo(u))}; } // pops out beside the stack, where the unused machine is leaving
    if (f < f1) { const u = (f - f0 - 4) / (f1 - f0 - 4), v = Bobo.EASE.inOut2(u); return {x: Bobo.lerp(x0, x1, v), y: Bobo.lerp(y0, @RT, v) - 220 * Math.sin(Math.PI * u)}; }
    const q = BK.wob(f, f1, 0.2, 4, 1.2), a = ANS(f, W.duo);
    return {x: x1, y: @RT, sx: 1 + q * 0.5 + a, sy: 1 - q + a};
  });
});
// ---- b13 方塊畫的是分工: the takeaway chip, large, over the right side (the left side's tower balances it)
S.chip({text: @CHIP7, x: @CHIP7X, y: @CHIP7Y, kind: "outline", size: 90, z: 11}).in(CUE.b13, "top", {dist: 500});
// ---- b14 可以比方塊少，也可以比方塊多: the two groups settle; under each, a bracket draws and its tag drops onto it on its word —
//      both tags at one height, the right bracket spanning all three machines
S.cam.move(SL0, SL1 + 2, @C7F2, {ease: "inOut2"}); // the two groups settle, apart, with room for their tags under the floor
[[RK[0] - 110, RK[0] + 110, W.shao, @TAGL, RK[0]], [RK[2] - 110, RK[4] + 110, W.duo, @TAGR, RK[3]]].forEach((q) => {
  S.line({pts: [[q[0], @FLOOR + 12], [q[0], @BRB], [q[1], @BRB], [q[1], @FLOOR + 12]], w: 8, color: "ink", r: 10, z: 9}).draw(q[2] - 30, q[2] - 20);
  S.tag({text: q[3], x: q[4], y: @BRB, size: 66, len: 18, z: 10}).in(q[2], "drop", {dist: 120, dur: 22}); // a slow, weighted drop that lands on its word
});
"""
C7P10 = {"cx": 4480, "cy": -1430, "z": 0.74}    # b10: the diagram — the phone outside at the left to the fifth machine at the right
C7P = {"cx": 4715, "cy": -1495, "z": 0.85}       # b11–b13: the five machines, the stack and the copies
C7F2 = {"cx": 4715, "cy": -1363, "z": 0.74}      # b14: the two groups, apart, their tags under the floor and clear of the bottom 12 %
STACK = 220 + 18 + PS * 1.5 + 8                   # 資料庫's picture sits on 後端's, its sign between the two pictures
SLIDE = 0
EQ_W = 369                                        # ＝4 台？ at size 72 (3.8 em + padding + border)
FEX, FPH = 3420, 600                              # b10: 前端's phone, outside the hall wall (x 3640), standing on the ground
FPY = FLOOR7 - FPH
BRY = -1735                                       # the count bracket over the four blocks
S07C = fill(S07C_T, C7P=C7P, C7F2=C7F2, C7R2=C7R2, RACKS=RACKS, RT=RT, RW=RW, RH=RH, FLOOR=FLOOR7, LAB7="機房", CARDS=[c[:3] for c in CARDS], CLX=CLX,
            OFF=SPLIT7B, RENT="租用", R4=RACKS[0], FREEZE=S7.word("多", after=14) + 12, FE="前端", PS=PS,
            EQ4="＝4 台？", EQX=(FEX + RACKS[3]) / 2 - EQ_W / 2, EQY=BRY - 63.5, C7P10=C7P10, EQW=EQ_W, STACK=STACK, ACX=AC_X,
            FEX=FEX, FPX=FEX - FPH * 460 / 960 / 2, FPY=FPY, FPH=FPH, BRA=FPY - 16, BRY=BRY, BRK=RT - 220 - 22, BRB=FLOOR7 + 40,
            DANX=DAN7_END, DH=DH,
            CHIP7="方塊是分工", CHIP7X=RACKS[3] - 281, CHIP7Y=-2045, TAGL="方塊 2・機器 1", TAGR="方塊 1・機器 3")
S07C = words(S7, {"you": ("有四台", 10), "qi": ("機器", 10), "shi": ("同時", 12), "pao": ("跑", 12), "hao": ("好幾", 12),
                  "shao": ("少", 14), "duo": ("多", 14)}, shift=SPLIT7B) + S07C

S7_SFX = [
    (14, "slide", "lines and labels of S06 clear"),
    (34, "slide", "the phone steps out"),
    (46, "whoosh", "fast blurred pan to the three gathering; the rooms fold into their pictures"),
    (S7.word("後端"), "pop", "後端's card pops in"),
    (S7.word("後端") + 4, "flap", "sign 後端"),
    (S7.word("資料庫"), "flap", "sign 資料庫"),
    (S7.word("倉庫"), "flap", "sign 儲存空間"),
    (S7.word("倉庫") + 6, "slide", "the three gather"),
    (S7.cue(1), "pop", "在哪裡？ tag drops in"),
    (T0_7, "whoosh", "fast tilt up to the sky"),
    (S7.cue(2), "chime", "the three perched on a cloud"),
    (CL0 + 4, "step", "小單 climbs up at the cloud's foot"),
    (STR0, "delay", "小單 strains under the cloud's edge (a beat of effort)"),
    (UP0, "whoosh", "the lid comes half up on 小單's cap; the machines peek out"),
    (GO, "whoosh", "the heave: the lid flies away (heavy)"),
    (IN0, "step", "小單 hops into the hall"),
    (LID1 - 4, "slide", "the hall's walls draw in"),
    (S7.cue(3), "pop", "label 機房"),
    (S7.word("茶鋪") + 4, "pop", "chore tags swing in"),
    (S7.word("買機器"), "strike", "買機器 struck"),
    (S7.cue(5), "strike", "拉網路 struck"),
    (S7.cue(6), "strike", "顧冷氣 struck"),
    (S7.cue(6) + 14, "whoosh", "struck tags fall away"),
    (S7.cue(7) - 25, "step", "小單 hops up onto the first machine"),
    (S7.cue(7), "pop", "租用 tag swings onto a machine (小單 hangs it)"),
    (S7.cue(8) + 14, "step", "小單 jumps down and dashes along the row"),
    (S7.word("加", after=9) - 10, "step", "小單 hops aside"),
    (S7.cue(8) - 4, "tick", "usage meter appears and ticks with the load"),
    (S7.word("不夠", after=9), "delay", "meter pegs: not enough"),
    (S7.word("加", after=9), "slide", "another machine slides into the row"),
    (SPLIT7B + 2, "whoosh", "pull back over the hall"),
    (SPLIT7B + 30, "slide", "the AC and the 機房 sign flip away"),
    (S7.cue(10) - 18, "slide", "前端's phone slides in outside the hall"),
    (S7.cue(10), "pop", "前端 drops onto its phone: the four blocks as a diagram"),
    (S7.word("有四台", after=10) - 12, "slide", "count bracket draws over the four blocks"),
    (S7.word("有四台", after=10), "flap", "＝4 台？ appears"),
    (S7.word("機器", after=10), "strike", "＝4 台？ struck"),
    (S7.cue(11) - 14, "whoosh", "前端 and 儲存空間 step out"),
    (S7.cue(11), "stamp", "後端 lands on one machine"),
    (S7.cue(11) + 6, "stamp", "資料庫 lands on top of it, squeezed"),
    (S7.word("同時", after=12), "pop", "後端 copy 1 lands"),
    (S7.word("跑", after=12), "pop", "後端 copy 2 lands"),
    (S7.word("好幾", after=12), "pop", "後端 copy 3 lands"),
    (S7.cue(13), "slide", "chip 方塊是分工"),
    (S7.word("同時", after=12) - 16, "whoosh", "the machine nobody uses lifts away as the copies peel off"),
    (S7.cue(13) + 24, "slide", "camera settles on the two groups"),
    (S7.word("少", after=14) - 14, "slide", "bracket draws under the left machine"),
    (S7.word("少", after=14), "pop", "tag 方塊 2・機器 1 lands on 少"),
    (S7.word("多", after=14) - 14, "slide", "bracket draws under the three right machines"),
    (S7.word("多", after=14), "pop", "tag 方塊 1・機器 3 lands on 多"),
]

# ------------------------------------------------------------------ write
G.write_scene("s04", "S04", S04)
G.write_scene("s05a", "S05", S05A, start=S5.start, dur=SPLIT5)
G.write_scene("s05b", "S05", S05B, start=S5.start + SPLIT5, dur=S5.dur - SPLIT5)
G.write_scene("s06a", "S06", S06A, start=S6.start, dur=SPLIT6)
G.write_scene("s06b", "S06", S06B, start=S6.start + SPLIT6, dur=S6.dur - SPLIT6)
G.write_scene("s07a", "S07", S07A, start=S7.start, dur=SPLIT7A)
G.write_scene("s07b", "S07", S07B, start=S7.start + SPLIT7A, dur=SPLIT7B - SPLIT7A)
G.write_scene("s07c", "S07", S07C, start=S7.start + SPLIT7B, dur=S7.dur - SPLIT7B)
G.write_index("第 1 集 · group B (S04–S07)")
idx = G.dir / "index.html"
idx.write_text(idx.read_text(encoding="utf-8").replace('<script src="assets/bobo/bobo-cast.js"></script>',
               '<script src="assets/bobo/bobo-cast.js"></script>\n<script src="assets/bkit.js"></script>'), encoding="utf-8")
(G.dir / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "bkit.js", G.dir / "assets/bkit.js")
for sc, ev in ((S4, S4_SFX), (S5, S5_SFX), (S6, S6_SFX), (S7, S7_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({
    "note": ("S07's last frame (group frame %d, film frame %d), for group C. Settled: the comparison of beat 14 is complete " % (G.dur_f - 1, G.start_f + G.dur_f - 1) +
             "and holds still through the pad (rack LEDs freeze after 多); nothing leaves the frame. Group C opens on a hard cut, "
             "so nothing here has to continue. The bottom-right 290 x 104 px is kept free for the Vortex corner mark. World px; camera = centre + zoom."),
    "S07_last_frame": {
        "camera": C7F2,
        "floor": {"y": FLOOR7, "line": "ink, 14 px, across the frame"},
        "hall": ("a faint future network (rule grey, seed 77) fills the background behind the racks, from the top of the frame down "
                 "to the floor line; the roof (wall line, cable tray), the AC and the 機房 sign went during beats 10–11"),
        "left_group": {"machine_x": RACKS[0], "rack": {"top_y": RT, "w": RW, "h": RH},
                       "blocks": "後端 picture-block on the machine, 資料庫 picture-block stacked on it (picture bottoms at y %d and %d)" % (RT, RT - STACK),
                       "bracket": {"x0": RACKS[0] - 110, "x1": RACKS[0] + 110, "y": FLOOR7 + 40, "line": "ink 8 px, ends turned up to the floor"},
                       "tag": {"text": "方塊 2・機器 1", "pin": [RACKS[0], FLOOR7 + 40], "size": 66, "string": 18}},
        "right_group": {"machines_x": RACKS[2:5], "rack": {"top_y": RT, "w": RW, "h": RH},
                        "blocks": "one 後端 picture-block on each machine",
                        "bracket": {"x0": RACKS[2] - 110, "x1": RACKS[4] + 110, "y": FLOOR7 + 40, "line": "ink 8 px under all three machines"},
                        "tag": {"text": "方塊 1・機器 3", "pin": [RACKS[3], FLOOR7 + 40], "size": 66, "string": 18}},
        "tags_on_screen": "both tag tops at the same height; bottoms about y 925 px of 1080 (clear of the bottom 12 %)",
        "chip": {"text": "方塊是分工", "x": RACKS[3] - 281, "y": -2045, "size": 90, "kind": "outline"},
        "block": "picture card 300 × 220 (station picture, 3 px ink line, white field) with an ink sign plate size 76 hanging below it; tangerine band",
        "palette_in_use": "ink plates with tangerine bands; no red, no yellow, no blue in the last frame",
        "xiaodan": "in S07 until beat 9 (lifts the cloud lid, hangs 租用, hops aside for the new machine); it walks out right before beat 10",
        "still": "ch01/hf/B/stills/B-f%04d.png" % (G.dur_f - 1),
    },
})
print("group B:", G.dur_f, "frames;", [(h["id"], h["start"], h["dur"]) for h in G.hosts])
