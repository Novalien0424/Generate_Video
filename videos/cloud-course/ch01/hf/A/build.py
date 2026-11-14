"""ch01 group A (S01–S03, film frames 0–1764): writes index.html and compositions/s01–s03.html.

    $PY videos/cloud-course/scripts/hfgroup.py build ch01 A     # this file, then lib copy + audio + fonts

Never edit the generated HTML: change this file and rebuild. Every frame below is scene-local and
comes from cues.json (CUE.bNN, injected by hfkit) or from the narration's character times (W.*).
World coordinates: S02 and S03 share one world (the phone docked beside the shop is the phone
S03 opens), so S02's last frame and S03's first frame are the same picture by construction.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402

G = hfkit.Group("ch01", "A")
S1, S2, S3 = G.scene("S01"), G.scene("S02"), G.scene("S03")


def words(sc, table):
    return "const W = " + json.dumps({k: sc.word(v) for k, v in table.items()}) + ";\n"


# ------------------------------------------------------------------ shared geometry
TITLE = ('{ep: "第 1 集", lines: ["一個雲端產品，", "實際由什麼組成？"], course: "雲端產品是怎麼跑起來的", '
         'lineY: 450, headY: 128, titleY: 520, size: 168, under: true, hold: true}')
NET2 = "{x0: -700, y0: -500, x1: 3700, y1: 1600, seed: 21, n: 16}"  # S02 + S03 share this world
PHONE2 = '{x: 1320, y: 300, h: 640, screen: "menu", z: 6}'
# close on the phone in the left third (cropped by the frame): S02's last frame = S03's first. cy 600 keeps the app
# header (Vortex 茶鋪) in frame at the start; S03 drifts down (640 by b03, 660 by b05) as the parts are named, so the
# 按鈕 chip's slide-in from the right passes above the corner mark
CAM_PHONE = "{cx: 1791.2, cy: 600, z: 1.95}"

# ------------------------------------------------------------------ S01 三秒鐘
S01 = words(S1, {"q": "哪些地方", "ni": "你的訂單", "dao": "到底", "qu": "去了", "na": "哪些", "di": "地方",
                 "d1": "訂單成立", "d2": "單成立", "d3": "成立", "d4": "立"}) + r"""
// the picture at frame 0: a large phone with the order in the cart, the board reading Vortex 茶鋪 (5 tile-widths:
// Vo · rt · ex in half-width tiles, then 茶 · 鋪; g 116 keeps it whole beside the phone, under the punch-in too)
S.future({x0: -700, y0: -600, x1: 4800, y1: 1700, seed: 12, n: 18});
const ph = S.phone({x: 300, y: 70, h: 940, screen: "cart", z: 6});
const bd = S.board({x: 790, y: 320, cols: 5, g: 116, idle: ["Vortex 茶鋪"], z: 5});

// b01 the cart count bumps (and the drink photo answers it)
ph.bump(CUE.b01);
S.tween(ph.part("cart.photo"), CUE.b01 - 5, CUE.b01, {scale: 1}, {scale: 1.05}, "power2.out");
S.tween(ph.part("cart.photo"), CUE.b01, CUE.b01 + 10, {scale: 1.05}, {scale: 1}, "back.out(2)");

// b02 送出訂單 is pressed: finger, ring, then the button spins while the order is away
const bp = ph.pt("cart.button");
S.finger({scale: 0.98}).tap(CUE.b02, {x: bp.x + 96, y: bp.y + 20});
ph.press(CUE.b02, {page: "cart"});
ph.spin(CUE.b02 + 5, CUE.b04, "cart");

// b03 the counter comes out of the phone's edge: 1 · 2 · 3 秒 (about 1.2 s), back in on b04
const c1 = S.board({x: 792, y: 700, cols: 1, g: 96, idle: ["1"], badge: false, hang: false, z: 3});
const c2 = S.board({x: 985, y: 700, cols: 1, g: 96, idle: ["秒"], badge: false, hang: false, z: 2});
c1.in(CUE.b03, "left", {dist: 280});
c1.flip(CUE.b03 + 18, ["2"]);
c1.flip(CUE.b03 + 36, ["3"]);
c2.in(CUE.b03 + 36, "flip");
c1.out(CUE.b04, "left", {dist: 300, dur: 7});
c2.out(CUE.b04, "left", {dist: 500, dur: 7});

// b04 訂單成立: a hard change on the word; the board announces it in yellow; small punch-in
ph.show("confirm", CUE.b04, "cut");
// each tile lands on its spoken character; the fifth slot (鋪) turns blank with 立 and stays ink-2
bd.flip(CUE.b04, ["訂單成立"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], at: [W.d1, W.d2, W.d3, W.d4]});
S.cam.punch(CUE.b04, {z: 1.05, dur: 5});

// b05 the board holds still for 11 frames after its last tile (立) lands, then is hoisted to the top of the
//     frame and stays whole there while the camera rises with 小單, who climbs out of the phone's top
//     (≥ 18 % of the frame); 小單 looks left, then right (held full-body leans); then the dotted, unknown
//     route runs out across the frame and three unnamed ？ stops pop along it on 去了 · 哪些 · 地方,
//     小單 turning to each; the board is hoisted fully out as 小單 sets off (b06)
const PTS = [[560, 58], [1300, 58], [1940, 698], [5400, 698]];
const route = S.line({pts: PTS, r: 130, dotted: true, gap: 54, z: 7});
const order = S.line({pts: PTS, r: 130, z: 8});
const HOIST = W.d4 + 11; // 立 lands on W.d4; board and camera hold still until here
bd.to(HOIST, HOIST + 24, {y: -630}, "power2.inOut"); // lags the camera's rise a little: never touches the top edge
bd.to(CUE.b06 - 6, CUE.b06 + 6, {y: -1150}, "power2.in"); // out of the top, whole, as the follow begins
const D = S.dan({x: 620, y: 46, h: 170, hidden: true, seed: 3});
D.emerge(HOIST, CUE.b05 + 2, {from: {x: 620, y: 250}, to: {x: 620, y: 46}, clipY: 70});
// the question (curious tilts +9°: the leans below are net -15° left, +15° right, then toward each ？)
D.pose(CUE.b05 + 1, "curious");
D.lean(CUE.b05 + 4, -24, 10).look(CUE.b05 + 4, -10, -1, 8);
D.lean(W.ni - 4, 6, 12).look(W.ni - 4, 10, -1, 8);
// stop 3 sits higher on the diagonal (was 1760, 518) so it settles clear of the corner mark (screen ≈ 1597, 917)
const QS = [[1000, 58, "below", W.qu], [1500, 258, "above", W.na], [1680, 438, "above", W.di]];
const qst = QS.map(([x, y, side, f]) => S.station({name: "？", x, y, pic: false, sign: 56, z: 9, plate: {side}}).pop(f));
[[2, 10, 1], [6, 9, 5], [9, 8, 8]].forEach(([ln, lx, ly], i) => D.lean(QS[i][3] - 4, ln, 6).look(QS[i][3] - 3, lx, ly, 5));
D.lean(W.di + 24, -9, 12).look(W.di + 28, 6, 0, 8);
D.blink(W.di + 40);
// the route: first dots under its feet, then it runs out stop by stop (reaching each ？ as it pops), then on
const sQ = QS.map(([x, y]) => route.sOf([x, y]) + 30);
route.draw(CUE.b05 - 8, CUE.b05, {s1: 120});
route.draw(W.dao - 14, W.qu - 1, {s1: sQ[0]});
route.draw(W.qu, W.na - 1, {s1: sQ[1]});
route.draw(W.na, W.di - 1, {s1: sQ[2]});
route.draw(W.di, W.di + 44, {s1: route.L});
qst.forEach((st, i) => { st.unplate(CUE.b07 - 12 + 2 * i); S.set(st.node, CUE.b07 - 2, {opacity: 0}); }); // leave as the card comes
// one rise from the punch-in to the board-and-小單 framing (the board stays wholly inside: about x 591–1805,
// y 35–368 on screen at the end), then a slow drift toward the stops while they pop
S.cam.move(HOIST, CUE.b05 + 10, {cx: 1103, cy: 118, z: 1.18}, {ease: "inOut2"});
S.cam.move(W.dao - 16, W.di + 20, {cx: 1140}, {ease: "sine"});

// b06 小單 sets off along the dotted route, laying the order line; the camera follows a beat behind
D.ride(CUE.b06, CUE.b06 + 80, order, order.sOf([620, 58]), order.L, {lay: true});
D.hide(CUE.b07 + 12); // out of frame by then: unmount it from the picture
S.cam.follow(D, CUE.b06 + 2, CUE.b07 - 8, {dx: 483, dx1: -150, lag: 6, lockY: true, cy1: 807.8, z1: 0.82, blur: true});

// b07 the route resolves into the title card: the ink rises from the line; 小單 runs on across it
S.titleCard(TITLE).in(CUE.b07);
""".replace("TITLE", TITLE)

S1_SFX = [
    (S1.cue(1), "pop", "cart count bumps to 1"),
    (S1.cue(2), "tap", "finger presses 送出訂單; ring spreads"),
    (S1.cue(3), "tick", "counter 1 (slides out of the phone edge)"),
    (S1.cue(3) + 18, "tick", "counter 2"),
    (S1.cue(3) + 36, "tick", "counter 3 秒"),
    (S1.cue(4), "confirm", "screen changes to 訂單成立 (hard change)"),
    (S1.cue(4), "flap", "board tile 訂 lands (each tile lands on its spoken character)"),
    (S1.word("單成立"), "flap", "board tile 單"),
    (S1.word("成立"), "flap", "board tile 成"),
    (S1.word("立"), "flap", "board tile 立"),
    (S1.word("立") + 11, "whoosh", "board hoisted to the top of the frame; camera rises with 小單"),
    (S1.cue(5) - 2, "pop", "小單 climbs out of the top of the phone"),
    (S1.word("到底") - 14, "slide", "the dotted route starts running out across the frame"),
    (S1.word("去了"), "pop", "？ stop 1 pops; 小單 turns to it"),
    (S1.word("哪些"), "pop", "？ stop 2 pops"),
    (S1.word("地方"), "pop", "？ stop 3 pops"),
    (S1.cue(6) - 6, "slide", "board hoisted out of the top of the frame"),
    (S1.cue(6), "step", "小單 sets off along the route"),
    (S1.cue(7) - 10, "whoosh", "title card rises from the line"),
    (S1.cue(7) + 12, "flap", "title characters flip down"),
]

# ------------------------------------------------------------------ S02 這門課和 Vortex 茶鋪
S02 = words(S2, {"ba": "八", "xu": "虛構", "bobo": "Vortex 茶鋪", "na": "哪一塊"}) + r"""
S.future(NET2);
// the title card from S01's last frame closes onto its line (frames 0–4; its lockup goes with it), which
// stays as the course line (b01 is frame 2 in this take: the stops start popping as the ends draw in)
S.titleCard(TITLE).show(0).out(4, {dur: 4});

// b01 eight stops pop along the course line; stop 1 is lit
const course = Bobo.mk("div", "bb-abs", S.hud, {zIndex: "4"});
const CL = S.line({pts: [[-80, 450], [2000, 450]], parent: course, z: 1});
CL.full(0);
// the title card's full-bleed line draws in its ends to the course line (x 80–1840): a round-cornered clip
S.tween(CL.el, 4, 16, {clipPath: "inset(52px 0px 52px 0px round 12px)"}, {clipPath: "inset(52px 224px 52px 224px round 12px)"}, "power2.inOut");
const NAMES = ["1 產品組成", "2 微服務", "3 容器", "4 多服務協作", "5 Kubernetes", "6 雲與地", "7 發布", "8 上線之後"];
// stop x: spaced by plate width so neighbours on the same side keep ≥ 40 px clear (5 Kubernetes is the widest)
const SX = [170, 348, 526, 704, 882, 1110, 1340, 1525];
const stops = NAMES.map((n, i) => S.station({name: n, x: SX[i], y: 450, pic: false, sign: 48, parent: course,
  band: i ? "ink2" : "order", plate: {side: i % 2 ? "above" : "below"}}));
const popF = stops.map((st, i) => Math.round(CUE.b01 + 8 + (i * (W.ba - CUE.b01 - 8)) / 7)); // after the doors close; stop 8 on 八
stops.forEach((st, i) => st.pop(popF[i]));
// the light travels along the line: each plate's band turns tangerine as it lands and hands it to the next
stops.forEach((st, i) => { if (!i) return; const band = st.plate._band;
  S.set(band, popF[i] + 9, {backgroundColor: "#FF6B3D"}); S.set(band, i < 7 ? popF[i + 1] + 9 : W.ba + 10, {backgroundColor: "#4B5563"}); });
stops[0].light(W.ba + 8);

// b02 不用寫程式 lands from the edge; the code glyph is set aside, small
const code = S.glyph("code", {x: 640, y: 790, size: 150, z: 6, hud: true});
code.in(CUE.b02 - 9, "drop", {dist: 110}); // starts below the plates
code.to(CUE.b02 - 1, CUE.b02 + 10, {x: -110, y: 96, rotation: -16, scale: 0.62}, "power3.out");
const chip = S.chip({text: "不用寫程式", x: 110, y: 690, kind: "ink", size: 68, z: 7, hud: true}).in(CUE.b02, "left");

// b03 the plates fold, the course line shrinks to the top-left corner; the shop is built piece by piece
stops.forEach((st, i) => st.unplate(CUE.b03 - 44 + i));
// corner cluster: mini course line (y 96), the chip under it, the code glyph beside the chip, spaced
S.tween(course, CUE.b03 - 38, CUE.b03 - 4, {x: 0, y: 0, scale: 1}, {x: 24, y: 6, scale: 0.2, transformOrigin: "0px 0px"}, "power3.inOut");
chip.to(CUE.b03 - 34, CUE.b03 - 2, {x: -70, y: -558, scale: 0.62, transformOrigin: "0% 0%"}, "power3.inOut");
code.to(CUE.b03 - 30, CUE.b03, {x: -568, y: -550, rotation: 0, scale: 0.42}, "power3.inOut"); // under the chip, clear of the wider sign
const shop = S.storefront({x: 360, y: 340, w: 700, sign: "Vortex 茶鋪", signSize: 64, z: 3});
shop.build(CUE.b03 - 32, CUE.b03);
shop.sign(W.bobo);
S.tag({text: "虛構案例", x: 1056, y: 366, size: 40, len: 18, z: 8}).in(W.xu); // beside the (wider) sign, clear of the awning
S.cam.move(CUE.b03, CUE.b04, {cx: 940, cy: 660, z: 1.3}, {ease: "inOut2"}); // room between shop and phone for 研發

// b04 the phone with the app docks next to the shop
const ph = S.phone(PHONE2);
ph.in(CUE.b04, "right", {dist: 900});

// while the shop is described: the sign settles on its posts, then the awning ripples (no stretch > 2 s still)
S.tween(shop.signEl, CUE.b04 + 26, CUE.b04 + 34, {rotation: 0, transformOrigin: "50% 0%"}, {rotation: 3}, "sine.out");
S.tween(shop.signEl, CUE.b04 + 34, CUE.b04 + 44, {rotation: 3}, {rotation: -1.5}, "sine.inOut");
S.tween(shop.signEl, CUE.b04 + 44, CUE.b04 + 56, {rotation: -1.5}, {rotation: 0}, "sine.inOut");
const awning = shop.art.querySelector(".p-awning");
S.tween(awning, CUE.b04 + 66, CUE.b04 + 74, {scaleY: 1, transformOrigin: "50% 0%"}, {scaleY: 1.08}, "sine.out");
S.tween(awning, CUE.b04 + 74, CUE.b04 + 90, {scaleY: 1.08}, {scaleY: 1}, "back.out(2)");

// b05 a cutaway: the facade (awning included) wipes away between the roof and the ground line, and four
//     blocks fill the interior, 2 × 2, each about a fifth of the frame wide, in ink line, their pictures
//     unnamed (counter, bar / ledger, stock); no connectors
const blocks = shop.xray(CUE.b05, {blocks: [[50, 166, 260, 178], [330, 166, 260, 178], [50, 358, 260, 178], [330, 358, 260, 178]],
  links: null, awning: false, stroke: "ink", strokeWidth: 3, silColor: "ink", silWidth: 4.5, boldWidth: 5,
  pics: ["counter", "bar", "ledger", "stock"]});
blocks.forEach((b, i) => { const f = CUE.b05 + 4 + 8 * i, sil = b.parentNode.querySelector(".xs" + i);
  S.init(b, {opacity: 0}); S.set(b, f, {opacity: 1}); S.init(sil, {attr: {opacity: 0}}); S.set(sil, f + 3, {attr: {opacity: 1}});
  S.tween(b, f, f + 8, {scale: 1.25, transformOrigin: "50% 50%"}, {scale: 1}, "expo.out"); });

// b06 the bar's block lights in full colour; a large 研發 speech mark, between shop and phone, points into it
shop.lightBlock(1, CUE.b06); // the bar's block (top right): tangerine edge, its picture in full line and colour
S.bubble({text: "研發", x: 1058, y: 498, size: 56, tail: [-92, 62], z: 9}).pop(CUE.b06);
// a slow push from the last block's landing through the lit block (no still stretch between b05 and b06)
S.cam.move(CUE.b05 + 30, CUE.b06 + 28, {zMul: 1.06}, {ease: "inOut2"});

// pad: the corner cluster leaves and the camera pushes into the phone (S03 opens on it)
[course, chip.el, code.el].forEach((e) => { e.setAttribute("data-layout-allow-overflow", ""); S.to(e, W.na + 16, W.na + 24, {y: "-=420"}, "power3.in"); S.set(e, W.na + 24, {opacity: 0}); });
S.cam.move(W.na + 12, S.dur, CAM_PHONE, {ease: "inOut3"});
""".replace("TITLE", TITLE).replace("NET2", NET2).replace("PHONE2", PHONE2).replace("CAM_PHONE", CAM_PHONE)

S2_SFX = [(round(S2.cue(1) + 8 + i * (S2.word("八") - S2.cue(1) - 8) / 7), "pop", f"course stop {i + 1} pops") for i in range(8)] + [
    (S2.cue(2) - 9, "pop", "code glyph drops in"),
    (S2.cue(2), "slide", "chip 不用寫程式 slides in; code glyph set aside"),
    (S2.cue(3) - 44, "flap", "course plates fold away"),
    (S2.cue(3) - 38, "whoosh", "course line shrinks into the corner"),
] + [(round(S2.cue(3) - 24 + i * 24 / 6), "pop", f"storefront piece lands: {p}") for i, p in enumerate(
    ["ground", "wall", "roof", "window", "door", "awning", "plants"])] + [
    (S2.word("虛構"), "pop", "tag 虛構案例 swings in"),
    (S2.word("Vortex 茶鋪"), "chime", "shop sign Vortex 茶鋪 flips down (shop bell)"),
    (S2.cue(4), "slide", "phone docks beside the shop"),
    (S2.cue(4) + 26, "slide", "the shop sign settles on its posts"),
    (S2.cue(4) + 66, "slide", "the awning ripples"),
    (S2.cue(5), "whoosh", "facade wipes away (cutaway)"),
] + [(S2.cue(5) + 4 + 8 * i, "pop", f"inner block {i + 1} of 4 appears") for i in range(4)] + [
    (S2.cue(6), "pop", "inner block lights; 研發 speech mark"),
    (S2.word("哪一塊") + 12, "whoosh", "push into the phone"),
]

# ------------------------------------------------------------------ S03 前端：你摸得到的那一面
COUNTER_HTML = (
    '<svg width="1092" height="632" viewBox="0 0 1092 632" style="position:absolute;left:0;top:0">'
    '<g stroke="#111827" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
    '<path d="M0 316 H1092" stroke="#E5E7EB" stroke-width="10" fill="none"/>'
    '<rect x="840" y="118" width="200" height="300" rx="12" fill="#C9A27E"/>'
    '<rect x="862" y="140" width="156" height="268" rx="8" fill="#FAFAF7"/>'
    '<path d="M880 170 H1000 M880 196 H960" stroke="#E5E7EB" stroke-width="8" fill="none"/>'
    '<rect x="520" y="196" width="250" height="14" rx="4" fill="#C9A27E"/>'
    '<path d="M546 196 L542 150 H574 L570 196 Z M606 196 L602 150 H634 L630 196 Z M666 196 L662 150 H694 L690 196 Z M726 196 L722 150 H754 L750 196 Z" fill="#FFFFFF"/>'
    '<path d="M543.4 166 L546 196 H570 L572.6 166 Z M663.4 172 L666 196 H690 L692.6 172 Z" fill="#C9A27E"/><path d="M603.4 170 L606 196 H630 L632.6 170 Z" fill="#7FB77E"/>'
    '<path d="M328 400 L346 364 M376 400 L358 364" fill="none"/>'
    '<rect x="296" y="268" width="128" height="100" rx="10" fill="#FFFFFF"/><rect x="310" y="282" width="100" height="70" rx="5" fill="#7FB77E"/>'
    '<path d="M104 400 L98 344 H140 L134 400 Z" fill="#FFFFFF"/><path d="M100.7 370 L104 400 H134 L137.3 370 Z" fill="#C9A27E"/><path d="M92 344 H146" stroke-width="7" fill="none"/><path d="M126 344 L134 318" stroke-width="5" fill="none"/>'
    '<path d="M176 400 L170 344 H212 L206 400 Z" fill="#FFFFFF"/><path d="M172.7 366 L176 400 H206 L209.3 366 Z" fill="#7FB77E"/><path d="M164 344 H218" stroke-width="7" fill="none"/>'
    '<rect x="16" y="400" width="1060" height="32" rx="6" fill="#FFFFFF"/>'
    '<rect x="30" y="432" width="1032" height="200" fill="#C9A27E"/>'
    '<path d="M133 432 V632 M236 432 V632 M339 432 V632 M442 432 V632 M545 432 V632 M648 432 V632 M751 432 V632 M854 432 V632 M957 432 V632" fill="none"/>'
    '</g></svg>'
    '<div id="s03-mb" style="position:absolute;left:110px;top:36px;width:340px;height:210px">'
    '<svg width="340" height="210" viewBox="0 0 340 210" style="position:absolute;left:0;top:0">'
    '<g stroke="#111827" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
    '<rect x="4" y="4" width="332" height="202" rx="12" fill="#111827" stroke="#C9A27E" stroke-width="8"/>'
    '<g stroke="#FFFFFF" fill="none"><path d="M32 30 L36 70 H56 L60 30 Z" fill="#C9A27E"/><path d="M32 110 L36 150 H56 L60 110 Z" fill="#7FB77E"/></g>'
    '<path d="M84 42 H232 M84 62 H190 M84 122 H246 M84 142 H200" stroke="#FFFFFF" stroke-width="7" fill="none"/>'
    '<path d="M268 42 H306 M268 122 H306" stroke="#C9A27E" stroke-width="7" fill="none"/>'
    '</g></svg></div>'
)
PANEL = {"x": 1890, "y": 300, "w": 1100, "h": 640}
IN = (PANEL["x"] + 4, PANEL["y"] + 4)          # the panel's inner origin in world px
HATCH_X = IN[0] + 1018                          # inner right edge of the hatch: things vanish past it
SLAB_Y = IN[1] + 400                            # counter top
S03 = words(S3, {"kan": "看得到", "mo": "摸得到", "ji": "記下來", "yin": "不做飲料", "jia": "價錢",
                 "shou": "手機", "liu": "瀏覽器"}) + r"""
S.future(NET2);
S.cam.cut(0, CAM_PHONE);
const ph = S.phone(PHONE2);

// b01 the screen in your hand: a touch on a drink photo (the camera settles in)
const t0 = ph.pt("menu.photo0");
S.finger({scale: 0.67, z: 9}).tap(CUE.b01 + 30, {x: t0.x + 26, y: t0.y + 30});
S.ring({x: t0.x, y: t0.y, r0: 24, r1: 110, w: 8, z: 8}).spread(CUE.b01 + 30);
S.cam.move(0, CUE.b03, {cy: 640}, {ease: "sine"}); // a slow drift down the phone: the close-up never sits still
S.cam.move(CUE.b03, CUE.b05 - 26, {cy: 660}, {ease: "sine"});

// b02–b04 菜單、按鈕、購物車: each part is outlined as it is named (the tangerine button gets an ink
// outline), and its name chip lands to the right of the phone, tied to the outline by a short line
ph.outline("menu.menu", CUE.b02).outline("menu.button", CUE.b03, {color: "ink"}).outline("menu.cart", CUE.b04);
[[[1650, 470], [1880, 470], [2030, 620], [2500, 620]], [[1700, 960], [2060, 960], [2200, 820], [2500, 820]]].forEach((pts, i) =>
  S.line({pts, color: "future", w: 16, r: 60, z: 1}).draw(CUE.b02 - 20 + 30 * i, CUE.b04 + 20 + 20 * i)); // the network draws on behind
[["菜單", CUE.b02, 569.3, 1760], ["按鈕", CUE.b03, 818.7, 1990], ["購物車", CUE.b04, 751.3, 1880]].forEach(([t, f, y, cx], i) => {
  const lw = Bobo.mk("div", "bb-abs", S.world, {zIndex: "7"});
  S.line({pts: [[1612, y], [cx - 4, y]], w: 3, color: "ink", parent: lw}).draw(f - 6, f);
  const c = S.chip({text: t, x: cx, y, kind: "ink", size: 34, anchor: "midleft", z: 8}).in(f, "right", {dist: 700});
  c.out(CUE.b05 - 10 + 2 * i, "flip");  // the three chips fold away as 前端 comes in (it lands on b05)
  S.set(lw, CUE.b05 - 14 + 2 * i, {opacity: 0});
});
// 摸得到: a touch on the button
const bt = ph.pt("menu.button");
S.finger({scale: 0.67, z: 9}).tap(W.mo, {x: bt.x + 60, y: bt.y + 14});
ph.press(W.mo, {page: "menu"});
// pull back as 前端 lands
S.cam.move(CUE.b05 - 24, CUE.b05 - 4, {cx: 1873.8, cy: 620, z: 1.3}, {ease: "inOut2"});

// b05 前端 lands beside the phone, from oversize (the scene's one big word)
const lab = S.label({text: "前端", x: 1827.6, y: 435, size: 130, z: 12}).in(CUE.b05, "oversize");

// b06 the counter appears beside the phone: 前端's station picture opens into the counter;
//     an "=" made of two order-line bars links phone and counter; the camera widens to hold both
const st = S.station({kind: "counter", x: 2040, y: 1000, node: false, pic: {w: 300}, z: 5});
st.pop(CUE.b06 - 26);
lab.to(CUE.b06 - 18, CUE.b06 + 12, {x: -167.6, y: -343}, "power2.inOut"); // the word rises to sign the whole station
const P = st.open(CUE.b06, {x: PX, y: PY, w: PW, h: PH, html: COUNTER});
[586, 664].forEach((y, i) => S.line({pts: [[1666, y], [1856, y]], w: 22, z: 6}).draw(CUE.b06 + 2 + 3 * i, CUE.b06 + 12 + 3 * i));
S.cam.move(CUE.b06 - 18, CUE.b06 + 16, {cx: 2155, cy: 530, z: 1.0}, {ease: "inOut2"});

// b07 the counter's menu board turns to face the viewer
const mb = document.getElementById("s03-mb");
S.init(mb, {rotationY: 86, transformPerspective: 1200, transformOrigin: "50% 50%"});
S.tween(mb, CUE.b07 - 11, CUE.b07, {rotationY: 86}, {rotationY: 0}, "back.out(1.3)");

// b08 your order is written down: a slip gets its lines and wakes up as 小單
const over = Bobo.mk("div", "bb-abs", S.world, {zIndex: "9", width: "4000px", height: "1500px", clipPath: "inset(-600px " + (4000 - HX) + "px -200px -600px)"});
const D = S.dan({x: 2560, y: SY + 6, h: 170, hidden: true, seed: 5, wakePose: "happy"});
D.write(CUE.b08 - 20, W.ji);
D.pose(W.ji + 16, "neutral").look(W.ji + 16, 6, -1, 6);

// b09 再往後送: 小單 heads for the back, laying the order line into the hatch
const OL = S.line({pts: [[2530, SY + 16], [3100, SY + 16]], w: 20, parent: over});
D.ride(CUE.b09 - 6, CUE.b09 + 26, OL, OL.sOf([2560, SY + 16]), OL.L, {lay: true});
D.clip(CUE.b09 - 6, S.dur, {right: HX});

// after 小單 has gone through it comes back larger (sized up out of sight behind the wall: 200 is as big as
// the hatch takes with its left side clear of the left jamb; the right jamb hides its right side) and peeks
// out on b10: it watches the phone light up on 手機, hops on 瀏覽器, and goes back in before b11
D.size(CUE.b10 - 6, CUE.b10 - 4, 200);
D.slide(CUE.b10 + 4, CUE.b10 + 16, {x: 2882, y: SY + 6}, {ease: "out3"});
D.lean(CUE.b10 + 8, -6, 8).pose(CUE.b10 + 10, "curious").look(CUE.b10 + 12, -8, 0, 6);
D.look(W.shou - 4, -12, 1, 5);
D.pose(W.liu, "happy").hop(W.liu + 2, W.liu + 14, {x: 2882, y: SY + 6}, {peak: 26});
D.lean(CUE.b10 + 80, 0, 8).slide(CUE.b10 + 82, CUE.b10 + 92, {x: 3060, y: SY + 6}, {ease: "in3"});

// 手機 · 瀏覽器: the phone's three outlines pulse in turn on each word (the front end runs on that screen)
["menu.menu", "menu.button", "menu.cart"].forEach((p, i) => { ph.pulseOutline(p, W.shou + 5 * i, {w: 18}); ph.pulseOutline(p, W.liu + 5 * i, {w: 18}); });

// b10 跑在：你的手機、瀏覽器 slides out from under the label
S.chip({text: "跑在：你的手機、瀏覽器", x: 2110, y: 140, kind: "outline", size: 58, z: 11}).in(CUE.b10, "left", {dist: 420});

// b11 a shaker and a price tag appear over the counter, then are handed to the back (S04's subject)
const gs = S.glyph("shaker", {x: 2470, y: 600, size: 124, parent: over});
const gt = S.glyph("pricetag", {x: 2630, y: 600, size: 124, parent: over});
gs.in(CUE.b11, "oversize");
gt.in(CUE.b11 + 5, "oversize");
gs.to(W.yin + 12, W.yin + 30, {x: HX - 2470 + 80}, "power3.in");
gt.to(W.jia + 2, W.jia + 20, {x: HX - 2630 + 80}, "power3.in");
S.cam.move(W.jia + 8, S.dur, {cx: 2400}, {ease: "inOut2", blur: true});
"""
for k, v in {"NET2": NET2, "CAM_PHONE": CAM_PHONE, "PHONE2": PHONE2, "COUNTER": json.dumps(COUNTER_HTML),
             "PX": PANEL["x"], "PY": PANEL["y"], "PW": PANEL["w"], "PH": PANEL["h"], "HX": HATCH_X, "SY": SLAB_Y}.items():
    S03 = S03.replace(k, str(v))

S3_SFX = [
    (S3.cue(1) + 30, "tap", "finger touches a drink photo"),
    (S3.cue(2), "tap", "menu outlined; chip 菜單 lands"),
    (S3.cue(3), "tap", "button outlined (ink); chip 按鈕 lands"),
    (S3.cue(4), "tap", "cart outlined; chip 購物車 lands"),
    (S3.cue(5) - 10, "slide", "the three name chips fold away"),
    (S3.word("摸得到"), "tap", "finger presses the button"),
    (S3.cue(5), "pop", "label 前端 lands from oversize"),
    (S3.cue(6) - 22, "pop", "counter picture pops"),
    (S3.cue(6), "whoosh", "counter picture opens into the counter; camera widens"),
    (S3.cue(7), "flap", "menu board turns to face the viewer"),
    (S3.cue(8) - 20, "write", "the slip is written line by line (pen scratch until 記下來)"),
    (S3.word("記下來"), "pop", "小單 wakes up"),
    (S3.cue(9) - 6, "step", "小單 heads for the back, laying the order line"),
    (S3.cue(10), "slide", "chip 跑在：你的手機、瀏覽器 slides out"),
    (S3.cue(10) + 4, "slide", "小單 peeks back out of the hatch (larger)"),
    (S3.word("手機"), "tick", "phone outlines pulse in turn (menu, button, cart)"),
    (S3.word("瀏覽器"), "tick", "phone outlines pulse in turn again"),
    (S3.word("瀏覽器") + 2, "pop", "小單 hops in the hatch"),
    (S3.cue(10) + 82, "slide", "小單 goes back into the hatch"),
    (S3.cue(11), "pop", "shaker and price tag appear over the counter"),
    (S3.word("不做飲料") + 12, "slide", "shaker handed through the hatch"),
    (S3.word("價錢") + 2, "slide", "price tag handed through the hatch"),
    (S3.word("價錢") + 8, "whoosh", "camera pans toward the back (S04)"),
]

# ------------------------------------------------------------------ write
G.write_scene("s01", "S01", S01)
G.write_scene("s02", "S02", S02)
G.write_scene("s03", "S03", S03)
G.write_index("第 1 集 · group A (S01–S03)")
for sc, ev in ((S1, S1_SFX), (S2, S2_SFX), (S3, S3_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({
    "note": "S03's last frame, for group B (S04 arrives behind the counter, continuing S03's move). World px; camera = centre + zoom.",
    "S03_last_frame": {"camera": {"cx": 2400, "cy": 530, "z": 1.0},
                       "counter_panel": PANEL, "hatch_inner_right_x": HATCH_X, "counter_top_y": SLAB_Y,
                       "order_line": {"y": SLAB_Y + 16, "w": 20, "enters_hatch_at_x": HATCH_X, "colour": "order"},
                       "label": {"text": "前端", "x": 1660, "y": 92, "size": 130},
                       "chip": {"text": "跑在：你的手機、瀏覽器", "x": 2110, "y": 140, "size": 58, "kind": "outline"},
                       "phone": PHONE2 + " (menu page, header 'Vortex 茶鋪'; three outlines: menu and cart tangerine, button ink)",
                       "corner_mark": "Vortex lockup on its canvas tab (bottom-right 290 x 120 px), automatic from hfkit; nothing readable under it",
                       "eq_bars": "two order-line bars x 1666–1856 at y 586 and 664 (the = between phone and counter)",
                       "future_network": NET2, "xiaodan": "inside the hatch (gone)",
                       "still": "ch01/hf/A/stills/A-f1820.png"},
})
print("group A:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
