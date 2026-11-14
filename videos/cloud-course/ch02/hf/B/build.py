"""ch02 group B (S04–S06, film frames 2408–5239): writes index.html and compositions/s04–s06.html.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch02 B

Never edit the generated HTML: change this file (or stage.py) and rebuild. Every frame below is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (W.*).

Worlds. S04 and S05 share one world: S04's row of services (菜單 · 訂單 · 付款 · 通知 on their own
line stubs, gaps between them) becomes S05's top lane (要等), and the bottom lane (不用等) opens
below it, so S04's last frame is S05's first by construction. S06 is the demo stage (stage.py),
which group C continues in S07–S09; S05 ends on the full-bleed rule card and S06 cuts from that
card to the stage on its first word.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
sys.path.insert(0, str(HERE))
import hfkit  # noqa: E402
import stage  # noqa: E402

G = hfkit.Group("ch02", "B")
S4, S5, S6 = G.scene("S04"), G.scene("S05"), G.scene("S06")


def words(sc, table):
    """{name: (text, after, nth) | text} → `const W = {name: scene-local frame}` for the scene's JS."""
    out = {}
    for k, v in table.items():
        t, after, nth = (v + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return "const W = " + json.dumps(out) + ";\n"


def fill(js, **kw):
    for k, v in kw.items():
        js = js.replace("@" + k + "@", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return js


# ------------------------------------------------------------------ the S04/S05 world (px)
Y, Y2, DIV = 600, 1300, 900                     # top-lane line, bottom-lane line, the centre line
XF = {"menu": 300, "spike": 860, "till": 1800, "bell": 2360}
XO = {"menu": 160, "spike": 40, "till": -40, "bell": -60}   # S04 frame 0: still close together
BX = 1470                                       # booth (window) left edge, flush with 付款服務's picture
CARD = {"x": 1020, "y": 288, "w": 344, "h": 146, "post": 166, "size": 30,
        "lines": ["給我：訂單編號、金額", "回你：成功／失敗"]}
BELL2, QHEAD = 1740, 730                        # bottom lane: 通知服務 x; queue head (arc length on the green line)
SVC = [["menu", "菜單服務", "blue", 1], ["spike", "訂單服務", "order", 3], ["till", "付款服務", "order", 3], ["bell", "通知服務", "green", 1]]
CAM = {
    "s04_0": {"cx": 1344, "cy": 545, "z": 1.65}, "s04_b01": {"cx": 1350, "cy": 545, "z": 1.4},
    "s04_win": {"cx": 1690, "cy": 400, "z": 2.2}, "s04_card": {"cx": 1400, "cy": 395, "z": 2.1},
    "s04_end": {"cx": 1350, "cy": 545, "z": 1.4},
    "wide": {"cx": 1234, "cy": 890, "z": 0.8}, "top": {"cx": 1270, "cy": 470, "z": 1.25},
    "bottom": {"cx": 1275, "cy": 1248, "z": 1.24}, "rule": {"cx": 1120, "cy": 916, "z": 0.78},
}
NET = "{x0: -500, y0: -300, x1: 3000, y1: 1900, seed: 24, n: 16}"

ROW = r"""
S.future(@NET@);
const XF = @XF@, Y = @Y@, BX = @BX@;
const sv = {};
@SVC@.forEach(function (d) {
  const k = d[0];
  sv[k] = K.svc(S, {kind: k, name: d[1], x: XF[k], y: Y, line: d[2], rep: d[3], plateSide: k === "till" ? "left" : "right", z: 5});
  S.line({pts: [[XF[k] - (k === "till" ? 340 : 150), Y], [XF[k] + 150, Y]], color: d[2], parent: sv[k].el, z: 1}).full(0);
});
""".strip()


def row_js():
    return fill(ROW, NET=NET, XF=XF, Y=Y, BX=BX, SVC=SVC)


def ticks(f0, f1, s0, every=15, step=0.5):
    """Clock-hand segments that tick: a quick step every `every` frames from f0 to f1."""
    segs, s, f = [], s0, f0
    while f + every <= f1:
        f += every
        segs.append([f - 3, f, s, s + step])
        s += step
    return segs, s


# ------------------------------------------------------------------ S04 API：服務之間的窗口
S04 = words(S4, {"l1": "什麼", "l2": ("什麼", None, 1), "b": "照著"}) + r"""
@ROW@
const XO = @XO@;
Object.keys(XO).forEach(function (k) { S.init(sv[k].el, {x: XO[k]}); S.tween(sv[k].el, 0, 46, {x: XO[k]}, {x: 0}, "expo.out"); });
// frame 0: a whip-pan cut. S03 ends mid-pan, the camera moving left at 128 screen px per frame with the
// directional blur; S04 opens with the camera still travelling the same way at the same screen speed (so the
// same blur), then decelerates onto 訂單服務 and 付款服務 in 9 frames; then it widens as the four settle
const C0 = @C0@, WV = @WHIPS@ / C0.z;   // world px per frame at this zoom
S.cam.cut(0, {cx: C0.cx + WV * 9 / 3, cy: C0.cy, z: C0.z});
S.cam.move(0, 9, C0, {ease: "out3", blur: true});
S.cam.move(9, CUE.b01, @C1@, {ease: "out3"});
// b01 訂單服務 and 付款服務 lean toward each other across the gap
sv.spike.lean(22, 46, 0, 4, "power2.out").lean(CUE.b02 + 6, CUE.b02 + 20, 4, 0);
sv.till.lean(22, 46, 0, -4, "power2.out").lean(CUE.b02 + 6, CUE.b02 + 20, -4, 0);
// b01 小單 steps out of 訂單服務 and walks up to the edge of the gap, laying its line; it looks from one
// service to the other as the ？ lands, up at API, then waits there (it reads the window's rule card too)
const lnS = S.line({pts: [[XF.spike, Y], [BX, Y]], z: 3});
const DS0 = 220;
const D = S.dan({x: 930, y: Y - 12, h: 140, hidden: true, seed: 8, z: 6});
D.show(CUE.b01 - 10).clip(CUE.b01 - 10, CUE.b01 + 4, {left: 1000});
D.slide(CUE.b01 - 10, CUE.b01 + 2, {x: 1030, y: Y - 12}, {ease: "out3"});
lnS.draw(CUE.b01 - 8, CUE.b01 + 12, {s0: 0, s1: DS0});
D.walk(CUE.b01 + 4, CUE.b01 + 18, {x: XF.spike + DS0, y: Y - 12});
D.pose(CUE.b02 - 10, "curious").look(CUE.b02 - 8, 9, -1, 5).lean(CUE.b02 - 8, 6, 6);
D.look(CUE.b02 + 10, -9, -1, 5).lean(CUE.b02 + 10, -6, 6).look(CUE.b02 + 26, 9, -2, 5).lean(CUE.b02 + 26, 4, 6);
D.look(CUE.b03 + 2, 6, -9, 5).lean(CUE.b03 + 2, 0, 6).blink(CUE.b03 + 30);
D.pose(CUE.b04 - 30, "waiting").look(CUE.b04 - 30, 8, -3, 6);
D.look(CUE.b06 - 4, 3, -10, 6).blink(CUE.b07 - 6).look(CUE.b08, 8, -4, 6);
// b02 a ？ in the gap; b03 API replaces it (hard swap)
const q = S.text({text: "？", x: 1365, y: 455, size: 230, weight: 900, anchor: "center", z: 9});
q.in(CUE.b02, "oversize"); q.hide(CUE.b03);
const api = S.label({text: "API", x: 1365, y: 455, size: 130, anchor: "center", z: 9});
api.el.style.borderRadius = "23px";
api.in(CUE.b03, "cut");
// b04 the window grows out of 付款服務's side and its shutter rolls up; API becomes its sign; push in
const bo = K.booth(S, {x: BX, base: Y, plate: false, open: false, z: 4});
S.init(bo.el, {clipPath: "inset(-2000px -4000px -2000px 1690px)"});
S.tween(bo.el, CUE.b04 - 26, CUE.b04 - 12, {clipPath: "inset(-2000px -4000px -2000px 1690px)"}, {clipPath: "inset(-2000px -4000px -2000px 1400px)"}, "power3.out");
S.set(bo.el, CUE.b04 - 11, {clipPath: "none"});
bo.open(CUE.b04, 16);
api.to(CUE.b04 - 22, CUE.b04 - 2, {x: BX + 110 - 1365, y: (Y - 260 - 42) - 455, scale: 56 / 130}, "power3.inOut");
S.cam.move(CUE.b04 - 26, CUE.b04, @CW@, {ease: "inOut2"});
// b05 the rule card is posted beside the window (the camera makes room for it)
const cd = K.card(S, @CARD@);
cd.in(CUE.b05);
S.cam.move(CUE.b05 - 18, CUE.b05 + 6, @CC@, {ease: "inOut2", blur: true});
// the card goes up with its two field labels typed straight away (給我：, 回你：), so it is never blank;
// b06 / b07 the answers are typed as they are said
const typeOn = function (sp, f0, f1) { sp.forEach(function (s, j) { S.set(s, Math.round(Bobo.lerp(f0, f1, j / Math.max(1, sp.length - 1))), {opacity: 1}); }); };
cd.lines.forEach(function (sp) { S.init(sp, {opacity: 0}); });
typeOn(cd.lines[0].slice(0, 3), CUE.b05 + 10, CUE.b05 + 16);
typeOn(cd.lines[1].slice(0, 3), CUE.b05 + 20, CUE.b05 + 26);
typeOn(cd.lines[0].slice(3), CUE.b06, W.l1 + 4);
typeOn(cd.lines[1].slice(3), CUE.b07, W.l2 + 2);
// b08 a curtain keeps 付款服務's inside hidden; widen
sv.till.curtain(CUE.b08);
// (a cut, not a pull-back: any widen from the card brings 付款服務 ×3 up through the brand corner)
S.cam.cut(CUE.b08, @CE@);
// b09 小單 (waiting at the edge of the gap since b01) lays the line to the window, goes through it and comes
// back stamped 成功
// after the cut 小單 waits at the gap: glances at the window, back, and shifts its weight
D.look(CUE.b08 + 14, 2, -8, 6).hop(CUE.b08 + 26, CUE.b08 + 36, {x: XF.spike + DS0, y: Y - 12}, {peak: 28}).look(CUE.b08 + 46, 8, -3, 6).hop(CUE.b08 + 58, CUE.b08 + 68, {x: XF.spike + DS0, y: Y - 12}, {peak: 22});
D.pose(CUE.b09 - 10, "neutral").look(CUE.b09 - 6, 8, -1, 6);
D.ride(CUE.b09, CUE.b09 + 24, lnS, DS0, BX - 40 - XF.spike, {lay: true});
lnS.draw(CUE.b09 + 24, CUE.b09 + 30, {s0: BX - 40 - XF.spike, s1: lnS.L});
D.hop(CUE.b09 + 26, CUE.b09 + 36, {x: BX + 90, y: Y - 50}, {peak: 70});
D.slide(CUE.b09 + 38, CUE.b09 + 46, {x: BX + 270, y: Y - 50}, {ease: "in2"});
D.clip(CUE.b09 + 38, CUE.b09 + 60, {right: BX + 180});
K.stampOn(S, D, CUE.b09 + 46, "成功");
D.pose(CUE.b09 + 46, "happy").look(CUE.b09 + 46, 0, 0, 4);
D.slide(CUE.b09 + 48, CUE.b09 + 58, {x: BX + 96, y: Y - 50}, {ease: "out3"});
D.hop(CUE.b09 + 62, CUE.b09 + 72, {x: BX - 60, y: Y - 12}, {peak: 60});
"""
WHIPS = 128   # screen px per frame at the cut: group A's S03 ends panning left at 80 world px/frame at z 1.6
S04 = fill(S04, ROW=row_js(), XO=XO, C0=CAM["s04_0"], C1=CAM["s04_b01"], CW=CAM["s04_win"], CC=CAM["s04_card"],
           CE=CAM["s04_end"], CARD=CARD, WHIPS=WHIPS)
b = S4.cue
S4_SFX = [
    (0, "whoosh", "whip-pan cut in: the camera arrives from the right, blurred, and settles"),
    (b(1) - 10, "step", "小單 steps out of 訂單服務 and walks to the edge of the gap, laying its line"),
    (b(2), "pop", "？ lands in the gap from oversize"),
    (b(3), "flap", "API replaces the ？ (hard swap)"),
    (b(4) - 26, "slide", "the window grows out of 付款服務's side"),
    (b(4) - 16, "slide", "roller shutter rolls up (until the cue)"),
    (b(4) - 2, "pop", "API settles on the window as its sign"),
    (b(5), "flap", "rule card flips up on its post"),
    (b(5) + 10, "write", "the card's field labels typed: 給我： / 回你："),
    (b(6), "write", "rule line 1 typed: 訂單編號、金額"),
    (b(7), "write", "rule line 2 typed: 成功／失敗"),
    (b(8), "slide", "curtain closes over 付款服務's inside"),
    (b(8) + 36, "step", "小單 lands an impatient hop at the gap"), (b(8) + 68, "step", "and another"),
    (b(9), "step", "小單 runs to the window, laying the line"),
    (b(9) + 36, "pop", "小單 hops onto the sill"),
    (b(9) + 46, "stamp", "成功 stamped (inside the window)"),
    (b(9) + 58, "pop", "小單 comes back out through the window, stamped 成功"),
    (b(9) + 72, "step", "小單 hops down onto the line"),
]

# ------------------------------------------------------------------ S05 要等的，和不用等的
RULE = r"""
const RC = Bobo.mk("div", "bb-card", S.hud, {zIndex: "40"});
Bobo.mk("div", "cd-field", RC).setAttribute("data-layout-allow-occlusion", "");
const RCL = Bobo.mk("img", "cd-logo", RC, {width: Bobo.px(40 * Bobo.LOGO.whiteRatio), height: Bobo.px(40)});
RCL.setAttribute("src", Bobo.LOGO.white); RCL.setAttribute("alt", "Vortex by VIVOTEK");
Bobo.mk("div", "cd-line", RC, {left: "108px", top: "96px", fontSize: "76px"}).textContent = "怎麼分？";
Bobo.mk("i", "bb-abs", RC, {left: "112px", top: "198px", width: "180px", height: "14px", background: Bobo.C.order});
const RL = @LINES@.map(function (d, i) {
  const l = Bobo.mk("div", "cd-line", RC, {left: "112px", top: (d[2]) + "px", fontSize: "116px"});
  return Array.from(d[0]).map(function (ch, j) { const s = Bobo.mk("span", "", l); s.textContent = ch; if (ch === " ") s.style.width = "0.32em"; if (ch === "→") s.style.color = d[1]; return s; });
});
""".strip()
RULE_LINES = [["需要答案 → 要等", "#FF6B3D", 250], ["交代事情 → 排隊", "#00A651", 810]]
RULE_W = 1060


def rule_js():
    return fill(RULE, LINES=RULE_LINES)


hand_top, s_end = ticks(880, 1124, 0, every=16, step=0.5)
S05 = words(S5, {"yao": "要等", "bu": "不用等", "xia": "下單", "fen": "怎麼分", "gao": "訂單服務只要", "jian": "這件事", "pai": ("排隊", 6)}) + r"""
@ROW@
const Y2 = @Y2@, DIV = @DIV@, BELL2 = @BELL2@;
// ---- S04's last frame: the window (sign, open shutter, rule card), the curtain, 小單 stamped 成功
const lnS = S.line({pts: [[XF.spike, Y], [BX, Y]], z: 3}); lnS.full(0);
const bo = K.booth(S, {x: BX, base: Y, plate: true, open: true, z: 4});
const cd = K.card(S, @CARD@);
sv.till.curtain(null);
const D0 = S.dan({x: BX - 60, y: Y - 12, h: 150, pose: "happy", seed: 8, z: 6});
K.stampOn(S, D0, 0, "成功", true);
S.cam.cut(0, @CEND@);
// 0–56 小單 holds up its 成功, then runs home into 訂單服務; the rule card turns away (it was read in S04);
//      菜單服務 and 通知服務 leave while still off camera; the camera pulls back for two lanes
D0.look(20, -8, 0, 5).pose(22, "neutral");
D0.walk(26, 50, {x: 930, y: Y - 12}).clip(26, 56, {left: 1000}).hide(52);
sv.menu.out(16, "left", {dist: 900}); sv.bell.out(18, "right", {dist: 1000});
S.to(cd.el, 52, 61, {rotationY: 90, transformPerspective: 1200, transformOrigin: "172px 100px"}, "power3.in"); S.set(cd.el, 61, {opacity: 0});
S.cam.move(24, CUE.b01 + 4, @WIDE@, {ease: "inOut3"});
// b01 the lanes open from the centre line: 要等 on top, 不用等 below
const dvd = Bobo.mk("div", "bb-abs", S.world, {left: "-500px", top: (DIV - 3) + "px", width: "3400px", height: "6px", borderRadius: "3px", background: Bobo.C.ink, zIndex: "1"});
dvd.setAttribute("data-layout-allow-overflow", "");
S.init(dvd, {clipPath: "inset(0px 50% 0px 50%)"});
S.tween(dvd, CUE.b01 - 18, CUE.b01, {clipPath: "inset(0px 50% 0px 50%)"}, {clipPath: "inset(0px 0% 0px 0%)"}, "power2.inOut");
const tag1 = Bobo.mk("div", "bb-abs", S.world, {left: "560px", top: "262px", zIndex: "8"}); Bobo.plateEl(tag1, "要等", 64, "order").style.position = "relative";
const tag2 = Bobo.mk("div", "bb-abs", S.world, {left: "560px", top: (DIV + 44) + "px", zIndex: "8"}); Bobo.plateEl(tag2, "不用等", 64, "green").style.position = "relative";
Bobo.arrive(S, tag1, W.yao, "flip"); Bobo.arrive(S, tag2, W.bu, "flip");
const ph1 = S.phone({x: 530, y: 400, h: 400, screen: "cart", z: 7});
ph1.in(CUE.b01, "left", {dist: 900});
const lnA = S.line({pts: [[722, Y], [XF.spike, Y]], z: 3}); lnA.draw(CUE.b01 + 2, CUE.b01 + 14);
const ph2 = S.phone({x: 530, y: Y2 - 200, h: 400, screen: "cart", z: 7});
ph2.in(CUE.b01 + 6, "maskDown", {dur: 14});
const sp2 = K.svc(S, {kind: "spike", name: "訂單服務", x: XF.spike, y: Y2, line: "order", rep: 3, hidden: true, z: 5});
sp2.pop(CUE.b01 + 6);
const lnA2 = S.line({pts: [[722, Y2], [XF.spike, Y2]], z: 3}); lnA2.draw(CUE.b01 + 8, CUE.b01 + 20);
// ---- top lane. 你下單的時候: the order leaves the phone and runs to 付款服務's window
ph1.press(W.xia, {page: "cart"}); ph1.spin(W.xia + 3, CUE.b04 + 41, "cart");
const D1 = S.dan({x: 690, y: Y - 12, h: 150, hidden: true, seed: 12, z: 6});
D1.show(W.xia + 4).clip(W.xia + 4, W.xia + 22, {left: 722});
D1.walk(W.xia + 6, CUE.b02 - 9, {x: BX - 150, y: Y - 12});
S.cam.move(CUE.b02 - 46, CUE.b02 - 2, @TOP@, {ease: "inOut2"});
// b02 扣款成功了嗎？ is held up to the window and stays there, readable, until the answer 成功 comes back
const qs = K.note(S, {x: BX - 94, y: 404, text: "扣款成功了嗎？", size: 33, band: "order", z: 9});
Bobo.arrive(S, qs.el, CUE.b02, "pop", {dur: 8});
Bobo.leave(S, qs.el, CUE.b04 + 10, "flip");
D1.look(CUE.b02 - 4, 8, -2, 5);
// while it waits for the answer 小單 fidgets at the window: leans in, looks back, leans in again
D1.lean(CUE.b02 + 16, 7, 8).hop(CUE.b02 + 36, CUE.b02 + 46, {x: BX - 150, y: Y - 12}, {peak: 40}).look(CUE.b02 + 50, -6, -6, 6).lean(CUE.b02 + 52, -3, 8).blink(CUE.b02 + 66);
D1.hop(CUE.b02 + 88, CUE.b02 + 98, {x: BX - 150, y: Y - 12}, {peak: 40}).lean(CUE.b02 + 100, 8, 8).look(CUE.b02 + 100, 8, -4, 6);
D1.lean(CUE.b02 + 118, 0, 8);
// b03 it can only wait: foot tapping, the clock on the window ticks, the phone spins
D1.pose(CUE.b03, "waiting");
bo.clockIn(CUE.b03);
@HAND1@
// b04 同步呼叫; the answer 成功 comes back, the phone shows 訂單成立
const lb1 = S.label({text: "同步呼叫", x: 900, y: 148, size: 76, z: 8}).in(CUE.b04, "oversize");
K.stampOn(S, D1, CUE.b04 + 10, "成功");
S.cam.shake(CUE.b04 + 10, {amp: 6, dur: 8});
D1.pose(CUE.b04 + 10, "happy");
// 小單 brings 成功 back and stands beside the phone, clear of it; the phone turns to 訂單成立; 同步呼叫 is read
D1.look(CUE.b04 + 14, -8, 0, 4).walk(CUE.b04 + 16, CUE.b04 + 34, {x: 1070, y: Y - 12});
D1.look(CUE.b04 + 42, -8, 2, 5).lean(CUE.b04 + 42, -6, 8);
ph1.show("confirm", CUE.b04 + 44, "cut");
D1.look(CUE.b04 + 56, 2, -6, 6).lean(CUE.b04 + 56, 0, 8);
// ---- bottom lane. b05 通知服務 appears at the far end, its job a notification; the green line reaches it
S.cam.move(CUE.b05 + 2, CUE.b05 + 30, @BOTTOM@, {ease: "inOut2"});
// while the camera is on the bottom lane the top lane is wholly off frame: unmount it from the picture
const TOPLANE = [sv.spike.el, sv.till.el, lnS.el, lnA.el, bo.el, tag1, ph1.el, lb1.el];
S.init(TOPLANE, {visibility: "visible"}); S.set(TOPLANE, CUE.b05 + 32, {visibility: "hidden"}); S.set(TOPLANE, CUE.b11 - 27, {visibility: "visible"});
const gr = S.line({pts: [[XF.spike, Y2], [BELL2, Y2]], color: "green", z: 3});
const grRoute = S.line({pts: [[XF.spike + 40, Y2], [BELL2, Y2]], color: "green", dotted: true, gap: 46, z: 2});
grRoute.draw(CUE.b01 + 4, CUE.b01 + 26);
gr.draw(CUE.b05 + 16, CUE.b05 + 34);
const be2 = K.svc(S, {kind: "bell", name: "通知服務", x: BELL2, y: Y2, line: "green", hidden: true, z: 5});
be2.pop(CUE.b05 + 34);
const job = K.job(S, {x: BELL2 - 88, y: Y2 - 330, z: 7});
job.in(CUE.b05 + 50, "pop");
const Q = S.queue({line: gr, s: @QHEAD@, gap: 78});
[64, 76, 88].forEach(function (d) { Q.add(CUE.b05 + d); });
// 告訴你訂單收到了: 通知服務's job rings once; 這件事: the second order leaves the bottom phone, strolls to 訂單服務
be2.beat(CUE.b05 + 74, 1.08); job.pulse(CUE.b05 + 76, {s: 1.12});
ph2.press(W.jian, {page: "cart"}); ph2.spin(W.jian + 3, CUE.b08, "cart");
const D2 = S.dan({x: 690, y: Y2 - 12, h: 150, hidden: true, seed: 15, z: 6});
D2.show(W.jian + 4).clip(W.jian + 4, W.jian + 24, {left: 722});
D2.walk(W.jian + 6, W.jian + 46, {x: 1090, y: Y2 - 12});
D2.pose(W.jian + 50, "curious").look(W.jian + 50, 8, -2, 6).look(W.jian + 72, 4, 6, 6).blink(W.jian + 84).look(W.gao + 10, 8, -6, 6);
// b06 把話留下來: the message 請通知客人 is written (above 小單), and held about 1.5 s
const nt = K.note(S, {x: 1080, y: Y2 - 262, text: "請通知客人", size: 36, band: "green", z: 9});
nt.write(CUE.b06 - 26, CUE.b06 - 6);
// b07 放進一個排隊的地方: on 排隊 it drops into the line of waiting cups; 小單 gives it a push. The token keeps
// its words (a small slip above it) while it waits in the queue
const tok0 = gr.at(@QHEAD@ - 3 * 78 - 4 * 78);
S.to(nt.el, W.pai - 14, W.pai - 10, {x: tok0.x - (1080 + nt.el.offsetWidth / 2), y: (Y2 - 40) - (Y2 - 262 + nt.el.offsetHeight / 2), scale: 0.4, transformOrigin: "50% 50%"}, "power3.in");
S.set(nt.el, W.pai - 10, {opacity: 0});
Q.add(W.pai); K.noteTok(Q, 72);
const ntk = Q.toks[Q.toks.length - 1];
const ntl = Bobo.mk("div", "bb-abs", ntk.el, {left: "36px", top: "-62px", padding: "5px 10px 4px", background: "#FFFFFF", border: "3px solid #111827", borderTop: "9px solid #00A651", borderRadius: "8px", fontSize: "36px", fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: "#111827"});
ntl.textContent = "請通知客人";
S.init(ntl, {xPercent: -50});
D2.hop(W.pai - 16, W.pai - 8, {x: 1120, y: Y2 - 12}, {peak: 40}).pose(W.pai - 16, "neutral");
// b08 and turns back at once; the phone shows 訂單成立 while the message is still in line
D2.look(W.pai + 2, -8, 0, 4).pose(W.pai + 2, "happy");
D2.walk(W.pai + 6, CUE.b08 + 6, {x: 690, y: Y2 - 12}).clip(W.pai + 22, CUE.b08 + 12, {left: 722}).hide(CUE.b08 + 6);
ph2.show("confirm", CUE.b08, "cut");
// b09 非同步; b10 訊息佇列 under the cups, and 通知服務 takes the first cup, at its own pace
const lb2 = S.label({text: "非同步", x: 1112, y: DIV + 52, size: 84, band: "green", z: 8}).in(CUE.b09, "oversize");
S.label({text: "訊息佇列", x: 1290, y: Y2 + 40, size: 72, band: "green", z: 8}).in(CUE.b10, "oversize");
[0, 46, 92, 138, 184, 230].forEach(function (d) { Q.take(CUE.b10 + d); be2.beat(CUE.b10 + d + 6, 1.07); });
[26, 72, 118, 164, 210, 256].forEach(function (d) { Q.add(CUE.b10 + d); });
// ---- the top lane again, off camera: the next order waits at the window (seen when we pull back)
const D3 = S.dan({x: 690, y: Y - 12, h: 150, hidden: true, seed: 21, z: 6});
D3.show(CUE.b10 - 36).clip(CUE.b10 - 36, CUE.b10 - 20, {left: 722});
D3.walk(CUE.b10 - 34, CUE.b11 - 22, {x: BX - 150, y: Y - 12}).pose(CUE.b11 - 20, "waiting");
@HAND2@
// b11 怎麼分？ pull back to both lanes; the labels and the window's card fold away and the rule card
//     turns in over the lanes' left halves (the lanes keep running to its right)
S.cam.move(CUE.b11 - 26, CUE.b11 - 2, @RULECAM@, {ease: "inOut2"});
// the two term plates stay, each sliding to the part of its own lane the rule card leaves open
S.tween(lb1.el, CUE.b11 - 26, CUE.b11 - 2, {x: 0, y: 0}, {x: 1930 - 900, y: 252 - 148}, "power2.inOut");
S.tween(lb2.el, CUE.b11 - 26, CUE.b11 - 2, {x: 0, y: 0}, {x: 1900 - 1112, y: 960 - (DIV + 52)}, "power2.inOut");
@RULE@
S.init(RC, {opacity: 0, clipPath: "inset(0px @RCUT@px 0px 0px)"});
S.set(RC, CUE.b11 - 12, {opacity: 1});
S.tween(RC, CUE.b11 - 12, CUE.b11, {rotationY: 80, transformPerspective: 2400, transformOrigin: "0% 50%"}, {rotationY: 0}, "expo.out");
// b12 / b13 each rule arrives as its sentence begins
RL.forEach(function (sp, i) { const f = i ? CUE.b13 : CUE.b12; sp.forEach(function (s, j) { Bobo.arrive(S, s, f + j * 1.3, "flip", {dur: 9}); }); });
// pad: the card takes the whole frame (S06 opens on it)
S.tween(RC, S.dur - 32, S.dur - 18, {clipPath: "inset(0px @RCUT@px 0px 0px)"}, {clipPath: "inset(0px 0px 0px 0px)"}, "power3.inOut");
"""
hand1, _ = ticks(S5.cue(3), S5.cue(4) + 10, 0, every=10, step=0.5)
S05 = fill(S05, ROW=row_js(), Y2=Y2, DIV=DIV, BELL2=BELL2, CARD=CARD, CEND=CAM["s04_end"], WIDE=CAM["wide"], TOP=CAM["top"],
           BOTTOM=CAM["bottom"], RULECAM=CAM["rule"], QHEAD=QHEAD, RULE=rule_js(), RCUT=1920 - RULE_W,
           HAND1="\n".join(f"bo.hand({a}, {b_}, {c}, {d});" for a, b_, c, d in hand1),
           HAND2=(f"bo.hand({S5.cue(11) - 21}, {S5.cue(11) - 19}, {hand1[-1][3]}, 0, 'out2');\n" +
                  "\n".join(f"bo.hand({a}, {b_}, {c}, {d});" for a, b_, c, d in hand_top)))
b = S5.cue
S5_SFX = [
    (52, "flap", "the window's rule card turns away"),
    (24, "whoosh", "camera pulls back toward two lanes"),
    (26, "step", "小單 runs back into 訂單服務 with the answer"),
    (b(1) - 18, "slide", "the centre line draws outward"),
    (b(1), "whoosh", "top phone slides in; bottom lane opens"),
    (S5.word("要等"), "flap", "lane sign 要等 flips down"),
    (S5.word("不用等"), "flap", "lane sign 不用等 flips down"),
    (S5.word("下單"), "tap", "下單 pressed on the top phone"),
    (S5.word("下單") + 6, "step", "the order runs to 付款服務's window"),
    (b(2), "pop", "slip 扣款成功了嗎？ held up to the window"),
    (b(4) + 10, "flap", "the slip folds away as 成功 comes back"),
    (b(3), "pop", "the waiting clock pops on the window"),
] + [(a, "tick", "the waiting clock ticks (top lane)") for a, _, _, _ in hand1] + [
    (b(4), "pop", "label 同步呼叫 lands"),
    (b(4) + 10, "stamp", "the answer 成功 is stamped on 小單"),
    (b(4) + 16, "step", "小單 brings 成功 back to the phone"),
    (b(4) + 44, "confirm", "top phone: 訂單成立"),
    (b(5) + 2, "whoosh", "camera moves to the bottom lane"),
    (b(5) + 34, "chime", "通知服務 appears at the far end"),
    (b(5) + 50, "pop", "its job: a notification"),
] + [(b(5) + d, "pop", "a cup joins the queue") for d in (64, 76, 88)] + [
    (b(5) + 74, "chime", "通知服務's job rings once"),
    (S5.word("這件事"), "tap", "下單 pressed on the bottom phone"),
    (S5.word("這件事") + 6, "step", "the second order strolls to 訂單服務"),
    (b(6) - 26, "write", "the message 請通知客人 is written"),
    (S5.word("排隊", after=6) - 16, "step", "小單 pushes the message"),
    (S5.word("排隊", after=6), "pop", "the message lands among the cups, still readable"),
    (S5.word("排隊", after=6) + 6, "step", "小單 turns back at once"),
    (b(8), "confirm", "bottom phone: 訂單成立 (the message still in line)"),
    (b(9), "pop", "label 非同步 lands"),
    (b(10), "pop", "label 訊息佇列 lands"),
] + [(b(10) + d, "chime", "通知服務 takes the first cup") for d in (0, 46, 92, 138, 184, 230)] + [
    (b(11) - 26, "whoosh", "pull back to both lanes; 同步呼叫 and 非同步 slide along their lanes"),
    (b(11) - 12, "whoosh", "the rule card turns in with its header 怎麼分？"),
    (b(12), "flap", "rule 需要答案 → 要等"),
    (b(13), "flap", "rule 交代事情 → 排隊"),
    (S5.dur - 32, "whoosh", "the card takes the whole frame"),
] + [(a, "tick", "the clock ticks (top lane, beside the rule card)") for a, _, _, _ in hand_top if a >= S5.cue(11)]

# ------------------------------------------------------------------ S06 示範一：讓付款變慢
SC = stage.CAMS
CNT = [S6.cue(4) + 48 * i for i in range(8)]       # counter 1 … 8: the 8 lands ON beat 7
assert CNT[-1] == S6.cue(7), CNT
STILL0 = S6.cue(7) - 4                                # beat 7: the picture stills for 45 frames (1.5 s)
OPENS = [S6.cue(5) + 32 * i for i in range(4)] + [STILL0 - 4 - 31 * k for k in (2, 1, 0)]   # the menu opens in 1 秒, again and again, until the still
OPENS_END = [S6.cue(12) + 21 + 31 * k for k in range(3)]        # … and through the end hold
XSEAM = OPENS_END[-1] + 31                                         # this one lands in S07 (frame XSEAM - S6.dur)
assert XSEAM > S6.dur and XSEAM - 29 < S6.dur, (XSEAM, S6.dur)
assert all(b - a >= 31 for a, b in zip(OPENS, OPENS[1:])), OPENS
REL = [S6.cue(11) + 14 * i for i in range(6)]        # each waiting order released at 5 秒
ARR = [S6.word("如果") + 12 * i for i in range(5)]    # orders 2–6 leave the phone, one after another
S06 = words(S6, {"bu": "不過", "ru": "如果", "yu": "逾時", "shi": ("時", 10), "ding": "訂單服務在等", "deng": "等付款", "she": "設一個"}) + r"""
@STAGE@
const sv = ST.svc, bo = ST.booth, dk = ST.desk, PL = ST.ph.L, PR = ST.ph.R, ln = ST.ln, P = ST.P;
// camera moves whose axes keep their own timing, so plates never travel under the brand corner
const camCurve = function (f0, f1, A, Z, wx, wy, wz) {
  const io = function (u) { u = Math.min(1, Math.max(0, u)); return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; };
  const w = function (t, ab) { return io((t - ab[0]) / (ab[1] - ab[0])); };
  S.cam.follow({pos: function (f) { const t = Math.min(1, Math.max(0, (f - f0) / (f1 - f0))); return {x: A.cx + (Z.cx - A.cx) * w(t, wx), y: A.cy + (Z.cy - A.cy) * w(t, wy)}; }}, f0, f1, {lag: 0, blend: 1, z1: Z.z, ease: function (t) { return w(t, wz); }, blur: false});
};
// 0–1: S05's last frame (the rule card); hard cut on the first word to the stage, mostly built and still assembling
@RULE@
S.set(RC, CUE.b01, {opacity: 0});
// time warp for everything procedural: the picture stills for beat 7
const STILL0 = @STILL0@, STILL1 = STILL0 + 45;
const warp = (f) => f < STILL0 ? f : f < STILL1 ? STILL0 : f - (STILL1 - STILL0);
// b02 push to the panel, framed whole beside 付款服務 (the drag and its effect in one picture); 付款服務's
// slider pulses at 1 秒
S.cam.move(CUE.b02 - 26, CUE.b02, @CPANEL@, {ease: "inOut2"});
const r2 = dk.rows[2];
[r2.knob, r2.val].forEach(function (e) { S.tween(e, CUE.b02 - 5, CUE.b02, {scale: 1}, {scale: 1.35}, "power2.out"); S.tween(e, CUE.b02, CUE.b02 + 10, {scale: 1.35}, {scale: 1}, "back.out(2)"); });
// 付款服務 at work: brisk beats while it answers in 1 秒
[44, 62, 80].forEach(function (f) { sv.till.beat(f, 1.05); });
// b03 dragged to 8 秒; 付款服務 visibly slows (慢 tab, sluggish beats)
dk.slide(2, CUE.b03 - 18, CUE.b03, {at: 0.86, val: "8 秒"});
S.set(r2.vals[0], CUE.b03 - 6, {opacity: 0});   // the library flips the new value in over the old one
sv.till.slow(CUE.b03 + 24);
[CUE.b03 + 40, CUE.b03 + 110].forEach(function (f) { S.tween(sv.till.pg, f - 14, f, {scale: 1}, {scale: 1.035}, "sine.inOut"); S.tween(sv.till.pg, f, f + 22, {scale: 1.035}, {scale: 1}, "sine.inOut"); });
// the order leaves the 下單 phone and runs to the window; the spinner turns
const F0 = CUE.b03 + 29;
PL.press(F0, {page: "cart"}); PL.spin(F0 + 2, CUE.b12, "cart");
const spn = PL.parts["cart.spinner"];
S.each(function (f) { if (f >= F0 + 2 && f < CUE.b12) spn.style.transform = "rotate(" + (((warp(f) - F0) * 12) % 360).toFixed(1) + "deg)"; });
const DS = [];
const dan = function (seed) { const d = S.dan({x: P.phL[0] + P.phW / 2, y: P.phL[1], h: P.danH, hidden: true, seed: seed, z: 20 - DS.length}); DS.push(d); return d; };
const leave = function (d, f, k, walk) {
  d.emerge(f, f + 10, {from: {x: P.phL[0] + P.phW / 2, y: P.phL[1] + 170}, to: {x: P.phL[0] + P.phW / 2, y: P.phL[1]}, clipY: P.phL[1]});
  d.hop(f + 12, f + 24, {x: P.phL[0] + 240, y: ST.danY}, {peak: 90});
  d.walk(f + 26, f + 26 + walk, ST.slot(k));
};
const D1 = dan(31);
leave(D1, F0 + 2, 0, CUE.b04 - F0 - 31);
camCurve(CUE.b04 - 44, CUE.b04, @CPANEL@, @CLEFT@, [0, 1], [0, 0.7], [0, 0.7]);
// b04 waiting: the counter comes out of the phone and climbs, the clock on the window ticks with it
D1.pose(CUE.b04 - 2, "waiting").look(CUE.b04 - 2, 6, -4, 6);
ST.cnt.d.in(CUE.b04, "right", {dist: 230}); ST.cnt.s.in(CUE.b04 + 3, "right", {dist: 230});
bo.clockIn(CUE.b04);
const CNT = @CNT@;
CNT.forEach(function (f, i) { if (i) ST.cnt.d.flip(f, [String(i + 1)]); bo.hand(f - 4, f, i, i + 1, "out2"); });
// 因為訂單服務在等付款: 訂單服務 leans toward the window (back upright while the camera is on the 菜單 phone);
// 小單 fidgets at the window: looks up at the clock, leans in, an impatient little hop
sv.spike.lean(W.ding - 4, W.ding + 10, 0, 5, "power2.out").lean(CUE.b05 + 14, CUE.b05 + 26, 5, 0);
D1.look(CUE.b04 + 22, 2, -8, 6).look(CUE.b04 + 40, 6, -4, 6).lean(CUE.b04 + 56, 8, 8).lean(CUE.b04 + 72, 0, 8);
D1.hop(W.deng, W.deng + 10, ST.slot(0), {peak: 46}).look(W.deng + 14, 2, -8, 6);
// b05 the menu phone opens its menu in 1 秒, again and again, while the order phone spins
camCurve(CUE.b05 - 26, CUE.b05, @CLEFT@, @CRIGHT@, [0, 1], [0, 0.6], [0, 1]);
// 小單 at the window has left the top of the frame by now; it is off-frame until the pull back brings it in
D1.hide(CUE.b05 - 15); D1.show(CUE.b06 - 26);
const OPENS = @OPENS@, kR = P.phH / 960;
const one = ST.one;
const dot = Bobo.mk("div", "bb-abs", S.world, {width: "34px", height: "34px", borderRadius: "17px", background: Bobo.C.blue, border: "5px solid #FFFFFF", zIndex: "4"});
S.init(dot, {opacity: 0, xPercent: -50, yPercent: -50});
OPENS.forEach(function (f, i) {
  S.finger({scale: 0.62, z: 12}).tap(f - 30, {x: P.phR[0] + kR * 176, y: P.phR[1] + kR * 868});
  K.reopen(S, PR, f);
  PR.bump(f);
  sv.menu.beat(f - 15, 1.07);
  if (i === 0) one.in(f, "oversize"); else one.pulse(f, {s: 1.18});
  S.set(dot, f - 29, {opacity: 1}); S.set(dot, f + 1, {opacity: 0});
});
// … and through the end hold on the busy message the 菜單 phone keeps opening in 1 秒 (the point once more).
// The last one is tapped here and lands in S07 (group C draws its page and the rest of the dot's run)
const OPENS_END = @OPENS_END@, XSEAM = @XSEAM@;
OPENS_END.concat([XSEAM]).forEach(function (f) {
  S.finger({scale: 0.62, z: 12}).tap(f - 30, {x: P.phR[0] + kR * 176, y: P.phR[1] + kR * 868});
  if (f !== XSEAM) { K.reopen(S, PR, f); PR.bump(f); sv.menu.beat(f - 15, 1.07); one.pulse(f, {s: 1.18}); }
  S.set(dot, f - 29, {opacity: 1}); S.set(dot, f + 1, {opacity: 0});
});
const DOTS = OPENS.concat(OPENS_END, [XSEAM]);
S.each(function (f) {
  for (const o of DOTS) if (f >= o - 29 && f <= o) { const u = (f - (o - 29)) / 29, s = (u < 0.5 ? u * 2 : (1 - u) * 2) * ln.blue.L, p = ln.blue.at(s); dot.style.left = p.x.toFixed(1) + "px"; dot.style.top = p.y.toFixed(1) + "px"; }
});
// b06 pull back: only the order → payment path is slow (dashed); the menu path stays clear
camCurve(CUE.b06 - 26, CUE.b06, @CRIGHT@, @CWHOLE@, [0, 1], [0.2, 1], [0, 1]);
ST.slowOrder(CUE.b06);
ST.tick.draw(CUE.b06 + 12);
// 小單 taps its foot at the window until 不過
for (let f = CUE.b06 + 6; f < W.bu - 8; f += 16) D1.lean(f, 6, 3).lean(f + 7, 0, 4);
// b07 等待不能沒有上限: the picture stills for 1.5 s; only the counter reaches 8. Then cut back to the left
// side of the stage, where the next orders leave the phone (如果每一張訂單都一直等下去)
D1.pose(W.bu, "alarmed").look(W.bu, 0, -4, 4);
S.cam.cut(STILL1 + 1, @CLEFT@);
// b08 the waiting orders pile up at the window, squeezed; push to the window
const ARR = @ARR@;
ARR.forEach(function (f, i) { const d = dan(40 + i); leave(d, f, i + 1, 34 - 2 * i); d.pose(f + 26 + 34 - 2 * i, "squeezed"); });
D1.pose(CUE.b08, "squeezed");
S.cam.move(CUE.b08 - 22, CUE.b08, @CWIN@, {ease: "inOut2"});
bo.hand(W.ru, CUE.b10, 8, 9.6);
// b09 訂單服務 sags under the stack; the stack jostles toward the window in waves, back to front, and
// looks up at the clock on 所以要設一個時間上限
sv.spike.sag(CUE.b09 - 8, CUE.b09 + 14);
[CUE.b09 + 21, CUE.b09 + 53, CUE.b09 + 85].forEach(function (f0) { DS.forEach(function (d, k) { const f = f0 + 2 * (DS.length - 1 - k); d.lean(f, 7, 5).lean(f + 9, 0, 8); }); });
DS.forEach(function (d, k) { d.look(W.she + k, 2, -8, 6); });
// b10 逾時: the limit marker drops onto the clock at 5 秒; the board announces it in yellow
bo.limitIn(CUE.b10);
const bd = S.board({hud: true, x: 1100, y: 34, cols: 6, g: 72, idle: ["Vortex 茶鋪"], z: 8});
// it lands as it flips, so it never sits on its idle Vortex 茶鋪 while the orders are stuck
bd.in(W.yu - 4, "drop", {dist: 330});
bd.flip(W.yu - 4, ["  逾時  "], {hl: [[0, 2], [0, 3]], at: [W.yu - 6, W.yu - 4, W.yu, W.shi, W.shi + 2, W.shi + 4]});
bd.out(CUE.b12 - 24, "top", {dist: 500, dur: 7});
// b11 each order that reaches 5 秒 is released: it springs up and away out of the frame (back to the
// customer: 付款忙碌中); the rest step up
const REL = @REL@;
REL.forEach(function (r, k) {
  if (k) bo.hand(r - 12, r, 4.3 + 0.1 * k, 5, "none");
  if (k < 5) bo.hand(r + 1, r + 2, 5, 4.4 + 0.1 * k, "none");
  const d = DS[k];
  d.pose(r - 1, "alarmed").hop(r, r + 14, {x: P.spike[0] - 60 - 24 * k, y: -300}, {peak: 80});
  d.hide(r + 14);
  for (let j = k + 1; j < DS.length; j++) DS[j].slide(r + 3, r + 11, ST.slot(j - k - 1), {ease: "out3"});
  bo.clockBeat(r);
});
bo.hand(REL[5] + 4, REL[5] + 12, 5, 0, "out2");
// b12 付款忙碌中，請稍後再試 on the 下單 phone; 訂單服務 straightens up
sv.spike.unsag(REL[5] - 2, REL[5] + 18);
camCurve(CUE.b12 - 24, CUE.b12, @CWIN@, @CEND@, [0, 0.8], [0.4, 1], [0, 1]);
PL.show("busy", CUE.b12, "cut");
ST.cnt.d.out(CUE.b12 + 12, "right", {dist: 230}); ST.cnt.s.out(CUE.b12 + 14, "right", {dist: 230});
"""
S06 = fill(S06, STAGE=stage.stage_js({"assemble": 14, "fold": 30, "limitSize": 52}), RULE=rule_js(), CNT=CNT, OPENS=OPENS, ARR=ARR, REL=REL, STILL0=STILL0,
           OPENS_END=OPENS_END, XSEAM=XSEAM,
           CPANEL=SC["panel"], CLEFT=SC["left"], CRIGHT=SC["right"], CWHOLE=SC["whole"],
           CWIN=SC["window"], CEND=SC["leftEnd"])
b = S6.cue
S6_SFX = [
    (b(1), "whoosh", "hard cut from the rule card to the stage, still assembling"),
] + [(11 + 3 * i, "flap", "a station's sign flips down") for i in range(4)] + [
    (14, "slide", "phones slide up; control desk flips up"), (14, "pop", "示意 badge"),
    (20, "slide", "訂單服務's and 付款服務's ×3 copies fold into one; ×3 leaves their plates"),
    (b(2) - 26, "whoosh", "push to the panel beside 付款服務"),
    (b(2), "tick", "付款服務 slider pulses at 1 秒"),
    (b(3) - 18, "slide", "付款服務 slider dragged to 8 秒"),
    (b(3), "flap", "8 秒 flips on"),
    (b(3) + 24, "delay", "付款服務 gets its yellow 慢 tab"),
    (b(3) + 29, "tap", "送出訂單 pressed on the 下單 phone"),
    (b(3) + 43, "step", "the order runs to the window"),
    (b(4), "slide", "counter slides out of the phone"),
    (b(4), "pop", "the waiting clock pops on the window"),
] + [(f, "tick", f"counter {i + 1} (slow tick under the spinner)") for i, f in enumerate(CNT)] + [
    (b(5) - 26, "whoosh", "move to the 菜單 phone"),
] + [(f - 30, "tap", "menu tab tapped") for f in OPENS] + [(f, "chime", "the menu opens in 1 秒 (bright tick)") for f in OPENS] + [
    (S6.word("訂單服務在等") - 4, "slide", "訂單服務 leans toward the window"),
    (S6.word("等付款"), "step", "小單 hops impatiently at the window"),
    (b(6) - 26, "whoosh", "pull back to the whole stage"),
    (b(6), "delay", "the order → payment path turns dashed"),
    (b(6) + 12, "tick", "the menu path gets its tick"),
] + [(f + 26, "step", "another order joins the stack") for f in ARR] + [
    (b(8) - 22, "whoosh", "push to the window"),
    (b(9) - 8, "delay", "訂單服務 sags (rising strain)"),
] + [(b(9) + d, "step", "the stack jostles toward the window") for d in (21, 53, 85)] + [
    (b(10), "stamp", "limit marker 5 秒 drops onto the clock"),
    (S6.word("逾時") - 15, "whoosh", "board drops in, flipping as it lands"),
    (S6.word("逾時"), "flap", "board tile 逾"),
    (S6.word("時", after=10), "flap", "board tile 時"),
] + [(r, "strike", "an order released at 5 秒: it springs up and out of the frame") for r in REL] + [
    (REL[5] - 2, "pop", "訂單服務 straightens up"),
    (b(12) - 14, "whoosh", "board hoisted away"),
    (b(12), "confirm", "下單 phone: 付款忙碌中，請稍後再試"),
    (b(12) + 12, "slide", "counter slides back into the phone"),
] + [(f - 30, "tap", "the 菜單 tab tapped again (end hold)") for f in OPENS_END + [XSEAM]] + [(f, "chime", "the menu opens in 1 秒 (end hold)") for f in OPENS_END] + [
]

# ------------------------------------------------------------------ write
PROPS = stage.props_js() + "\n"
G.write_scene("s04", "S04", PROPS + S04)
G.write_scene("s05", "S05", PROPS + S05)
G.write_scene("s06", "S06", S06)
G.write_index("第 2 集 · group B (S04–S06)")
for sc, ev in ((S4, S4_SFX), (S5, S5_SFX), (S6, S6_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())

END = {"cam": "leftEnd", "sliders": {"till": [0.86, "8 秒"]}, "slow": ["till"], "dashed": ["order"], "queue": 3, "limitSize": 52,
       "left": "busy", "right": "menu", "counter": None, "clock": True, "limit": True, "hand": 0, "board": None,
       "demo": True, "window": "open", "menuTick": True, "chip1s": True}
G.write_handoff({
    "note": "S06's last frame, for group C (S07 continues on the demo stage). Build it with stage.py: "
            "sys.path.insert(0, <ch02/hf/B>); import stage; js = stage.stage_js(S06_last_frame['stage_state']). "
            "World px; camera = centre + zoom (stage.CAMS). 小單: none on screen (all six released).",
    "S06_last_frame": {
        "stage_state": END,
        "camera": stage.CAMS["leftEnd"],
        "phones": {"left (下單, ink)": "page 'busy': 付款忙碌中，請稍後再試", "right (菜單, blue)": "menu page; the blue chip `1 秒` beside it"},
        "chip_1s": {"text": "1 秒", "x": 810, "y": 990, "size": 50, "colour": "blue (K.chipBlue, ST.one)", "on": True},
        "marks": {"慢 tab": "付款服務", "dashed": "order line from 訂單服務 to 付款服務", "clock": "on the window, hand at 0",
                  "limit": "5 秒 marker on the clock", "menu tick": "on the blue line", "board": "gone (hoisted away)",
                  "訂單服務": "upright", "counter": "slid back into the 下單 phone", "示意": "top-left"},
        "sliders": {"菜單服務": "1 秒", "訂單服務": "1 秒", "付款服務": "8 秒 (knob at 0.86)", "通知服務": "1 秒"},
        "queue": "3 cups on the green line, head at 通知服務",
        "still": "ch02/hf/B/stills/B-f2831.png",
    },
    "menu_reopen_across_the_seam": {
        "note": "the 菜單 phone keeps opening in 1 秒 through S06's end hold; the last reopen is tapped in S06 and lands "
                "in S07. At S06's last frame the blue dot (34 px, blue fill, 5 px white ring, z 4, in S.world) is on its "
                "way back along ST.ln.blue; S07 continues it: dot round trip over S06 frames [land - 29, land], "
                "s = (u < .5 ? 2u : 2(1-u)) · L, u = (f - (land - 29)) / 29; then K.reopen(S, ST.ph.R, land), "
                "ST.ph.R.bump(land), ST.one.pulse(land, {s: 1.18})",
        "land_S06_frame": XSEAM, "land_S07_frame": XSEAM - S6.dur,
    },
})
print("group B:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
