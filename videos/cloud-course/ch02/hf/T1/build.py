"""ch02 group T1 (S04T 研發術語：API 的總窗口, 1578 frames): writes index.html, compositions/s04t.html, assets/tprops.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch02 T1

Never edit the generated HTML: change this file (or tprops.js beside it) and rebuild. Every frame is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (W.*).

The aside is one world laid out left to right along the order line:
  region A (x 0–1900)    the monolith block and the four small services under two blank signs (b01–b03)
  region B (x 1900–3100) the service window with its rule card, address strip, verb chips and JSON slip (b04–b09)
  region C (x 3400–5300) three phones → the front window (API Gateway) → the four services; 訂單服務 ×3 behind
                         the dispatcher switch (負載平衡器 / ELB) (b10–b18); the term card peeks from the bottom (b19–b20)
Frame 0 is the plate before.png (group B frame 587); the last frame is after.png (group B frame 588).
"""
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch02", "T1")
SC = G.scene("S04T")


def words(sc, table):
    """{name: text | (text, after_beat, nth)} → `const W = {...}` (scene-local frames from character times)."""
    out = {}
    for k, v in table.items():
        t, after, nth = (v + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return out


def compact(js):
    """Drop comment-only lines and join (keeps the scene file under the lint's line cap).
    Every statement ends with a semicolon and there are no trailing // comments."""
    return " ".join(s.strip() for s in js.splitlines() if s.strip() and not s.strip().startswith("//"))


WT = words(SC, {
    "qian": "前面", "dan": "單體", "wei": "微服務", "ji": "幾個詞", "xie": "寫法", "dong": "東西",
    "zeng": "要新增", "chang": ("常見", 4), "jian": ("見的", 4), "de4": ("的 API", 4), "fa": ("法叫", 4), "shan": "要刪", "chuan": "傳回來", "hao": "好的", "yihang": "一行", "yige": ("一個", 9),
    "lan": "欄位", "dao": "到一個", "fu": ("服務", 12), "gate": "Gateway", "you": "有人", "qing": ("請求", 15),
    "ping": "平均", "fen": "分下", "qu": "下去", "liang": "這兩個", "vortex": "Vortex",
})

JS = r"""
const W = @W@;
const B = Bobo, C = B.C, mk = B.mk;
const XC = 3400, LY = 800;
const X = (x) => x + XC;
const CAM = {
  A: {cx: 940, cy: 590, z: 1.05}, B1: {cx: 2400, cy: 590, z: 1.55}, B2: {cx: 2280, cy: 520, z: 1.4},
  B1c: {cx: 2250, cy: 590, z: 1.55}, B1d: {cx: 2230, cy: 590, z: 1.66}, B2b: {cx: 2300, cy: 510, z: 1.46},
  B3: {cx: 2560, cy: 560, z: 1.3}, B4: {cx: 2840, cy: 560, z: 1.8},
  C: {cx: X(960), cy: 520, z: 1}, D: {cx: X(1250), cy: 450, z: 1.3}, E: {cx: X(965), cy: 588, z: 0.9}
};
const END = S.dur - 1;
const CUT = S.cutaway({before: "assets/plates/before.png", after: "assets/plates/after.png"});
CUT.open(9);
CUT.close();
S.cam.cut(0, CAM.A);
// ---------------------------------------------------------------- region A: the block and the four small services
const futA = S.future({x0: -400, y0: -300, x1: 2200, y1: 1400, seed: 41, n: 12});
const futB = S.future({x0: 1500, y0: -200, x1: 3300, y1: 1300, seed: 43, n: 10});
const futC = S.future({x0: X(-300), y0: -300, x1: X(2300), y1: 1300, seed: 47, n: 12});
const LA = S.line({pts: [[-200, LY], [3260, LY]]}).full(0);
const LG = S.line({pts: [[640, 1300], [640, 960], [800, LY]], color: "green"}).full(0);
const blk = TK.block(S, {x: 110, y: 462, w: 620, h: 250, kinds: ["menu", "spike", "till", "bell"], z: 5});
const bpost = mk("i", "bb-post", S.world, {left: "418.5px", top: "712px", height: "56px", zIndex: "4"});
const bnode = B.svgBox(S.world, '<circle r="34" fill="#FFFFFF" stroke="#111827" stroke-width="10"/>', "-46 -46 92 92", 92, 92, 374, LY - 46);
bnode.style.zIndex = "5";
const svA = [["menu", 990], ["spike", 1220], ["till", 1450], ["bell", 1680]].map((d) => TK.svc(S, {kind: d[0], x: d[1], y: LY, pw: 170, store: true, z: 5}));
const sg1 = S.termSign({zh: "單體式架構", en: "Monolith", x: 110, y: 236, size: 64, state: "blank"});
const sg2 = S.termSign({zh: "微服務", en: "Microservices", x: 972, y: 236, size: 64, state: "blank"});
blk.pulse(W.dan);
sg1.flip(CUE.b02, "two");
svA.forEach((s, i) => s.beat(W.wei + 6 + 4 * i));
sg2.flip(CUE.b03, "two");
TK.window(S, [futA.el, LG.el, blk.el, bpost, bnode, sg1.el, sg2.el].concat(svA.map((s) => s.el)), [[0, CUE.b04 + 4]]);
// ---------------------------------------------------------------- 小單
const D = S.dan({x: 830, y: LY - 12, h: 170, seed: 12});
D.look(W.qian, -8, -2).lean(W.qian, -4, 8).pose(CUE.b02 - 8, "curious").look(CUE.b02 - 8, -9, -3);
D.look(W.wei - 4, 9, -3).lean(W.wei - 4, 6, 8).pose(CUE.b03, "happy");
D.pose(CUE.b03 + 8, "neutral").lean(CUE.b03 + 8, 0, 6).look(CUE.b03 + 8, 4, 0);
D.ride(CUE.b03 + 12, CUE.b04 - 2, LA, LA.sOf([830, LY]), LA.sOf([2690, LY]));
// ---------------------------------------------------------------- region B: the window, its rule card, REST, the address, JSON
S.cam.move(CUE.b04 - 24, CUE.b04, CAM.B1, {blur: true});
const bo = TK.booth(S, {x: 2400, base: LY, plate: "API", z: 6});
bo.plateIn(CUE.b04);
bo.open(CUE.b04 + 36, 14);
D.look(CUE.b04 + 18, -9, -2).pose(CUE.b04 + 22, "waiting");
const rc = TK.card(S, {x: 1900, y: 530, w: 344, h: 146, post: 124, z: 6, size: 30, lines: ["給我：訂單編號、金額", "回你：成功／失敗"]});
rc.in(CUE.b04 + 6);
// 「還有幾個詞常跟著出現」: 小單 walks over to the rule card (the camera follows) and reads it, line by line
D.pose(W.ji, "curious").look(W.ji, -9, -1).walk(W.ji + 2, W.ji + 34, {x: 2330, y: LY - 12});
S.cam.move(W.ji + 2, W.ji + 38, CAM.B1c, {ease: "inOut2"});
D.lean(W.ji + 36, -6, 8).look(W.ji + 38, -9, -8).look(W.ji + 52, -9, -3).look(W.ji + 66, -7, 2);
// then a slow push on the card while its row label types on and REST lands
S.cam.move(W.ji + 40, CUE.b06 - 24, CAM.B1d, {ease: "sine"});
D.look(W.chang - 4, -7, -10).lean(W.chang - 4, -3, 8);
const chL = S.choices({x: 1900, y: 466, label: "常見的寫法", items: [], z: 7});
const chR = S.choices({x: 2096, y: 664, items: ["REST"], size: 44, z: 9});
// 常見的寫法 types on as 「現在最常見的 API 寫法」 is said (one character per spoken character)
const labTimes = [W.chang, W.jian, W.de4, W.xie, W.fa];
chL.labelEl.textContent = "";
const labSp = Array.from("常見的寫法").map((c) => { const e = mk("span", "", chL.labelEl); e.textContent = c; return e; });
S.set(chL.labelEl, labTimes[0], {opacity: 1});
labSp.forEach((e, i) => { S.init(e, {opacity: 0}); S.set(e, labTimes[i], {opacity: 1}); });
chR.pop(0, CUE.b05);
D.pose(CUE.b05, "happy").look(CUE.b05, -6, 6);
const stp = TK.strip(S, {x: 2480, y: 340, size: 44, z: 8});
stp.unroll(CUE.b06);
stp.under(W.dong);
S.cam.move(CUE.b06 - 22, CUE.b06, CAM.B2);
// a slow drift toward the address while 「用網址指出你要的東西」 is said
S.cam.move(CUE.b06 + 3, CUE.b07 - 6, CAM.B2b, {ease: "sine"});
D.pose(CUE.b06 - 6, "neutral").look(CUE.b06 - 6, 5, -10).lean(CUE.b06 - 6, 0, 8).blink(W.dong + 4);
const VB = [["GET", "查"], ["POST", "新增"], ["DELETE", "刪"]];
const vw = VB.map((v) => TK.verb(S, {x: 0, y: 0, en: v[0], zh: v[1], size: 40}));
let vx = 2480 - 22 - vw.reduce((a, v) => a + v.w, 0) - 2 * 22;
vw.forEach((v) => { v.el.style.left = vx.toFixed(1) + "px"; v.el.style.top = (340 + (stp.h - v.h) / 2).toFixed(1) + "px"; v.x0 = vx; vx += v.w + 22; });
vw[0].pop(CUE.b07); vw[1].pop(W.zeng); vw[2].pop(W.shan);
D.look(CUE.b07 - 4, -9, -9).look(W.zeng - 4, -5, -9).look(W.shan - 4, 0, -10);
vw[1].back(W.shan + 26); vw[2].back(W.shan + 28);
vw[0].trim(W.shan + 34);
vw[0].slide(W.shan + 28, W.shan + 42, 2480 - 10 - vw[0].wEn - vw[0].x0);
const sl = TK.slip(S, {x: 2780, y: 466, w: 280, h: 206, post: 128, size: 24, z: 8,
  rows: [['"訂單": ', '"A-12"'], ['"品項": ', '"珍珠奶茶"'], ['"金額": ', "55"]]});
sl.emerge(W.chuan + 24, CUE.b08 - 6, {x: 2450, y: 610, s: 0.4});
S.cam.move(W.chuan - 4, W.chuan + 22, CAM.B3);
const js = S.chip({text: "JSON", x: 2752, y: 434, kind: "outline", size: 40, z: 9});
js.in(CUE.b08, "pop");
// 「傳回來的資料」: 小單 goes back to the window's side to take the answer
D.walk(W.chuan - 6, W.chuan + 22, {x: 2690, y: LY - 12});
D.look(W.chuan + 24, 8, -6).lean(W.chuan + 24, 5, 8).pose(CUE.b08, "happy");
S.cam.move(CUE.b09 - 22, CUE.b09, CAM.B4);
D.pose(CUE.b09, "curious").look(CUE.b09, 7, -9);
sl.type(0, CUE.b09 + 2, W.hao);
sl.type(1, W.hao + 4, W.yihang - 4);
sl.type(2, W.yihang - 2, W.yige);
sl.tick(0, W.yihang + 2); sl.tick(1, W.yige + 2); sl.tick(2, W.lan + 2);
D.pose(W.lan, "happy").blink(W.lan + 12);
TK.window(S, [futB.el, bo.el, rc.el, chL.el, chR.el, stp.el, sl.el, js.el].concat(vw.map((v) => v.el)), [[CUE.b04 - 28, CUE.b10 - 16]]);
const LA2 = S.line({pts: [[2306, LY], [3250, LY]]}).full(0);
TK.window(S, [LA.el], [[0, CUE.b09 + 1]]);
TK.window(S, [LA2.el], [[CUE.b09 + 1, CUE.b10 - 16]]);
// ---------------------------------------------------------------- region C: three phones → the front window → the services
S.cam.move(CUE.b10 - 16, CUE.b10, CAM.C, {blur: true});
const phs = [70, 330, 590].map((t) => S.phone({x: X(36), y: t, h: 240, screen: "menu", z: 6}));
phs.forEach((p, i) => p.in(CUE.b10 - 2 + 3 * i, "left", {dist: 420, dur: 12}));
const lp = [
  S.line({pts: [[X(100), 190], [X(175), 190], [X(435), 450], [X(486), 450]], z: 2}),
  S.line({pts: [[X(100), 450], [X(486), 450]], z: 2}),
  S.line({pts: [[X(100), 710], [X(175), 710], [X(435), 450], [X(486), 450]], z: 2})
];
const lf = {
  spike: S.line({pts: [[X(700), 450], [X(1400), 450]], z: 2}),
  menu: S.line({pts: [[X(700), 450], [X(1160), 450], [X(1380), 230], [X(1400), 230]], z: 2}),
  till: S.line({pts: [[X(700), 450], [X(1160), 450], [X(1380), 670], [X(1400), 670]], z: 2}),
  bell: S.line({pts: [[X(700), 450], [X(930), 450], [X(1370), 890], [X(1400), 890]], z: 2})
};
const SV = [["menu", "菜單服務", 230], ["spike", "訂單服務", 450], ["till", "付款服務", 670], ["bell", "通知服務", 890]];
const sv = {};
SV.forEach((d) => { sv[d[0]] = TK.svc(S, {kind: d[0], name: d[1], x: X(1400), y: d[2], pw: 140, sign: 48, layout: "row", z: 5}); });
// the three requests leave the phones toward the services (each lays its line); the front window rises in their
// way and takes all three
const P = TK.G;
const r1 = TK.rider(S, {svg: P.parcel, size: 76, lift: 0.82, z: 5}).on(CUE.b10 + 4).off(W.fu + 2);
const r3 = TK.rider(S, {svg: P.parcel, size: 76, lift: 0.82, z: 5}).on(CUE.b10 + 10).off(W.fu + 4);
r1.leg(lp[0], CUE.b10 + 6, W.dao + 8, 0, lp[0].L); lp[0].draw(CUE.b10 + 6, W.dao + 8, {s1: lp[0].L});
r3.leg(lp[2], CUE.b10 + 12, W.dao + 20, 0, lp[2].L); lp[2].draw(CUE.b10 + 12, W.dao + 20, {s1: lp[2].L});
D.hide(CUE.b10 - 14).place(CUE.b10 - 13, X(100), 438).size(CUE.b10 - 13, CUE.b10 - 12, 150).pose(CUE.b10 - 13, "wrapped").look(CUE.b10 - 13, 0, 0).lean(CUE.b10 - 13, 0, 1);
D.show(CUE.b10 + 6).clip(CUE.b10 + 6, CUE.b10 + 22, {left: X(150)});
D.ride(CUE.b10 + 8, W.dao + 14, lp[1], 0, lp[1].L, {lay: true});
const gw = TK.booth(S, {x: X(450), base: 450, s: 1.2, z: 6});
B.arrive(S, gw.el, CUE.b11 - 6, "maskUp", {dur: 12});
gw.open(CUE.b11, 10);
D.clip(CUE.b11 - 4, CUE.b12, {right: X(452)});
const gpost = mk("i", "bb-post", S.world, {left: (X(582) - 1.5) + "px", top: "460px", height: "28px", zIndex: "5"});
B.arrive(S, gpost, CUE.b11, "maskDown", {dur: 6});
const gs = S.termSign({zh: "API Gateway", en: "API 總窗口", x: X(520), y: 486, size: 56, state: "blank"});
gs.in(CUE.b11 + 6, "flip");
// b12 the window forwards each request to a different service along short lines
Object.values(lf).forEach((l, i) => l.draw(CUE.b12 - 14 + i, CUE.b12, {s1: l.L}));
r1.leg(lf.menu, CUE.b12, W.fu, 0, lf.menu.L - 22);
r3.leg(lf.till, CUE.b12 + 2, W.fu + 2, 0, lf.till.L - 22);
D.clip(CUE.b12, CUE.b12 + 12, {left: X(716)});
D.ride(CUE.b12, W.fu, lf.spike, 0, lf.spike.sOf([X(1362), 450]));
D.pose(W.fu + 2, "happy");
sv.menu.light(W.fu, 12); sv.menu.beat(W.fu + 4);
sv.spike.beat(W.fu + 4);
sv.till.light(W.fu + 2, 12); sv.till.beat(W.fu + 6);
// b13 the window's sign flips to API Gateway / API 總窗口; the official tile lands under it
gs.flip(CUE.b13, "two");
const tAG = S.awsTile({id: "api-gateway", x: X(520), y: 644, layout: "under", size: 44, z: 8});
tAG.snap(W.gate, {from: "bottom", dist: 380});
D.look(CUE.b13 - 6, -9, -3).lean(CUE.b13 - 6, -7, 8).pose(CUE.b13, "curious").pose(W.gate + 6, "happy").lean(W.gate + 6, 0, 8);
// b14 push to 訂單服務: it becomes three parallel copies (replica grammar); the other three services step away
S.cam.move(CUE.b14 - 24, CUE.b14, CAM.D);
sv.menu.out(CUE.b14 - 25, "top", {dist: 500}); sv.till.out(CUE.b14 - 25, "bottom", {dist: 500}); sv.bell.out(CUE.b14 - 24, "bottom", {dist: 600});
[lf.menu, lf.till, lf.bell].forEach((l, i) => S.tween(l.el, CUE.b14 - 34 + i, CUE.b14 - 24 + i, {clipPath: "inset(-40px 0px -40px 0px)"}, {clipPath: "inset(-40px 0px -40px 100%)"}, "power3.in"));
const trk = [-150, 150].map((dy) => S.line({pts: [[X(1200), 450], [X(1220), 450], [X(1370), 450 + dy], [X(1400), 450 + dy]], z: 2}));
const cp = [-150, 150].map((dy) => TK.svc(S, {kind: "spike", x: X(1400), y: 450, pw: 140, layout: "row", z: 4}));
cp.forEach((c, i) => { S.init(c.el, {opacity: 0}); S.set(c.el, CUE.b14 - 12, {opacity: 1}); S.tween(c.el, CUE.b14 - 12, CUE.b14, {y: 0}, {y: i ? 150 : -150}, "expo.out"); });
trk.forEach((t) => t.draw(CUE.b14 - 12, CUE.b14, {s1: t.L}));
sv.spike.xn(CUE.b14, 3);
// 小單 runs to the front of the copies: it is the "someone" who deals the requests (前面還要有人)
const spur = S.line({pts: [[X(1200), 450], [X(1200), 580], [X(1040), 580]], z: 2});
spur.draw(W.you - 16, W.you - 2, {s1: spur.L});
D.pose(CUE.b14 + 6, "neutral").look(CUE.b14 + 6, -8, 0).walk(CUE.b14 + 10, W.you - 18, {x: X(1250), y: 438});
D.hop(W.you - 16, W.you + 2, {x: X(1104), y: 568}, {peak: 80});
const sw = TK.sw(S, {x: X(1200), y: 450, r: 40, z: 7});
sw.pop(W.you);
// the dispatcher deals: one, two, three, one, two, three … (each slip comes out of the front window)
const ANG = [-45, 0, 45];
const DEAL = [W.qing, W.ping, W.fen, W.qu, W.qu + 19, W.qu + 38, CUE.b16 + 10, CUE.b16 + 34, CUE.b17 + 6, CUE.b17 + 30, CUE.b18 + 14, CUE.b18 + 39, CUE.b18 + 63];
const sIn = lf.spike.sOf([X(1200), 450]);
DEAL.forEach((f, i) => {
  const k = i % 3;
  sw.point(f - 2, ANG[k], 6);
  const r = TK.rider(S, {svg: P.slip, size: 58, lift: 0.86, z: 5}).on(f - 22).off(f + 15);
  r.leg(lf.spike, f - 22, f, 0, sIn, "out2");
  if (k === 1) r.leg(lf.spike, f, f + 14, sIn, lf.spike.L - 26, "in2");
  else r.leg(trk[k ? 1 : 0], f, f + 14, 0, trk[k ? 1 : 0].L - 26, "in2");
  const tgt = k === 1 ? sv.spike : cp[k ? 1 : 0];
  tgt.light(f + 14, 6);
  if (f < CUE.b16 - 20) D.lean(f - 6, k === 0 ? -9 : k === 2 ? 9 : 0, 5);
});
D.pose(W.you + 4, "happy").look(W.you + 4, 6, -2);
// b16–b18 the role gets its names: 負載平衡器, then Load balancer, then the ELB tile lands on the dispatcher
const ds = S.termSign({zh: "負載平衡器", en: "Load balancer", x: X(818), y: 250, size: 56, state: "blank"});
ds.in(W.you + 8, "drop");
ds.flip(CUE.b16, "one");
ds.second(CUE.b17);
const tELB = S.awsTile({id: "elb", x: X(1222), y: 56, layout: "under", size: 44, z: 8});
tELB.snap(CUE.b18, {from: "top", dist: 320});
D.pose(CUE.b16 - 8, "curious").look(CUE.b16 - 8, -6, -9).lean(CUE.b16 - 8, 0, 6);
D.pose(CUE.b17 - 6, "alarmed").lean(CUE.b17 - 6, -9, 6).look(CUE.b17 - 6, -4, -10);
D.pose(CUE.b17 + 22, "curious").lean(CUE.b17 + 22, 0, 8);
D.look(CUE.b18 - 6, 5, -10).pose(CUE.b18 + 4, "happy");
// b19 pull back; the term card peeks from the bottom edge with 入口 lit; the Vortex plate comes in from the right
S.cam.move(CUE.b18 + 54, CUE.b19, CAM.E);
const RISE = CUE.b19 - 16;
const K = S.termCard({filled: "unit1", hud: true, x: -16, y: 1150, s: 1});
K.outer.setAttribute("data-layout-allow-overflow", "");
S.init(K.outer, {clipPath: "inset(-700px 0px 640px 0px)"});
S.each((f) => { K.outer.style.display = f < RISE ? "none" : ""; });
K.place(RISE, CUE.b19, {y: 636}, "expo");
K.light("入口", CUE.b19);
// right-middle, above the card band and well clear of the corner lockup (its clear space is the lockup height on every side)
const vp = S.vortexPlate({hud: true, layout: "stack", size: 40, logo: 32, x: 1590, y: 520});
vp.in(W.vortex, "right");
D.look(CUE.b19 - 10, 0, 6).pose(W.vortex, "curious").look(W.vortex, 8, 4);
// b20 the two tiles leave the map along short dotted lines and settle into the 入口 column
K.fill("api-gateway", CUE.b20, {from: {el: tAG.el, box: TK.screenBox(S, tAG.box, CUE.b20 - 12)}, line: true});
K.fill("elb", CUE.b20 + 6, {from: {el: tELB.el, box: TK.screenBox(S, tELB.box, CUE.b20 - 6)}, line: true});
D.look(CUE.b20 - 10, 4, 9).pose(CUE.b20 + 8, "happy").hop(CUE.b20 + 12, CUE.b20 + 26, {x: X(1104), y: 568}, {peak: 46});
TK.window(S, [futC.el, gw.el, gpost, gs.el, tAG.el, tELB.el, sw.el, spur.el, ds.el].concat(phs.map((p) => p.el), lp.map((l) => l.el), Object.values(lf).map((l) => l.el), Object.values(sv).map((s) => s.el), trk.map((t) => t.el), cp.map((c) => c.el)), [[CUE.b10 - 16, S.dur + 1]]);
"""


def sfx(sc):
    """Visible events a sound lands on: (frame, kind, note), frames from the same expressions as the JS."""
    c, w = sc.cue, WT
    ev = [
        (9, "flap", "flap wipe opens the 研發術語 canvas"),
        (c(2), "flap", "blank sign flips to 單體式架構 / Monolith"),
        (c(3), "flap", "blank sign flips to 微服務 / Microservices"),
        (c(4) - 12, "whoosh", "camera pans to the service window; 小單 runs along the line"),
        (c(4), "flap", "the window's API plate flips down"),
        (c(4) + 36, "slide", "the window's shutter rolls up"),
        (w["ji"], "slide", "the rule card goes up on its post"),
        (c(5), "pop", "chip REST pinned on the rule card"),
        (c(6), "slide", "the address strip /orders/A-12 unrolls"),
        (w["dong"], "write", "A-12 underlined"),
        (c(7), "pop", "verb chip GET 查"),
        (w["zeng"], "pop", "verb chip POST 新增"),
        (w["shan"], "pop", "verb chip DELETE 刪"),
        (w["shan"] + 28, "slide", "POST and DELETE step back; GET joins the address"),
        (c(8) - 6, "slide", "the slip comes back out through the window"),
        (c(8), "pop", "chip JSON on the slip"),
        (w["hao"], "write", "row 1 typed: \"訂單\": \"A-12\""),
        (w["yihang"] - 4, "write", "row 2 typed: \"品項\": \"珍珠奶茶\""),
        (w["yige"], "write", "row 3 typed: \"金額\": 55"),
        (w["lan"] + 2, "tick", "one field per row: the third row is marked"),
        (c(10) - 8, "whoosh", "camera travels to the phones and the services"),
        (c(10) + 4, "step", "three requests leave the phones"),
        (c(11), "slide", "the front window rises and its shutter rolls up"),
        (w["dao"] + 14, "tap", "all three requests arrive at the front window"),
        (c(12), "slide", "the window forwards the requests along short lines"),
        (w["fu"], "chime", "菜單, 訂單 and 付款 each receive a request"),
        (c(13), "flap", "sign flips to API Gateway / API 總窗口"),
        (w["gate"], "pop", "official tile API Gateway snaps in"),
        (c(14), "slide", "訂單服務 becomes three copies (×3)"),
        (w["you"], "pop", "the dispatcher switch pops in front of the copies"),
        (w["qing"], "tick", "slip dealt to copy 1"),
        (w["ping"], "tick", "slip dealt to copy 2"),
        (w["fen"], "tick", "slip dealt to copy 3"),
        (w["qu"], "tick", "slip dealt to copy 1"),
        (c(16), "flap", "dispatcher sign flips to 負載平衡器"),
        (c(17), "write", "second line Load balancer typed on"),
        (c(18), "pop", "official tile ELB snaps onto the dispatcher"),
        (c(19), "slide", "the term card rises from the bottom edge, 入口 lit"),
        (w["vortex"], "pop", "the Vortex 參考 plate comes in from the right"),
        (c(20), "tap", "API Gateway settles into 入口"),
        (c(20) + 6, "tap", "ELB settles into 入口"),
        (sc.dur - 1, "flap", "flap wipe closes onto the story's next frame"),
    ]
    return ev


# ------------------------------------------------------------------ write
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "tprops.js", HERE / "assets/tprops.js")
terms.use(G)
G.add_script("assets/tprops.js")
js = JS.replace("@W@", json.dumps(WT))
G.write_scene("s04t", "S04T", compact(js))
G.write_index("第 2 集 · group T1 (S04T 研發術語)")
for f, kind, note in sfx(SC):
    G.sfx("S04T", f, kind, note)
print("sfx:", G.write_sfx(), len(G.events), "events")
print("group T1:", G.dur_f, "frames; W =", WT)
