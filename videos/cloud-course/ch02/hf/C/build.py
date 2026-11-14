"""ch02 group C (S07–S09, film frames 5240–8554): writes index.html and compositions/s07–s09.html.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch02 C

Never edit the generated HTML: change this file (or cprops.py) and rebuild. Every frame is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (W.*).

S07 opens on group B's last frame, rebuilt by ch02/hf/B/stage.py from B's handoff.json; S08 opens on
S07's last frame by the same route (the state S07 ends in); S08 ends on a plain ink field and S09's
takeaway card cuts in over it on its first word.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
sys.path.insert(0, str(HERE.parent / "B"))
sys.path.insert(0, str(HERE))
import hfkit  # noqa: E402
import stage  # noqa: E402
import cprops  # noqa: E402

G = hfkit.Group("ch02", "C")
S7, S8, S9 = G.scene("S07"), G.scene("S08"), G.scene("S09")
B_END = json.loads((HERE.parent / "B/handoff.json").read_text(encoding="utf-8"))["S06_last_frame"]["stage_state"]


def words(sc, table):
    out = {}
    for k, v in table.items():
        t, after, nth = (v + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return "const W = " + json.dumps(out) + ";\n"


def fill(js, **kw):
    for k, v in kw.items():
        js = js.replace("@" + k + "@", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return js


SC = dict(stage.CAMS)
SC.update({
    "queue": {"cx": 1312, "cy": 820, "z": 1.35}, "queue2": {"cx": 1340, "cy": 812, "z": 1.29},
    "panel2": {"cx": 2596, "cy": 568, "z": 0.88},  # the desk with 付款服務 and 通知服務 whole beside it; 示意 over clear canvas
    "phone": {"cx": 803, "cy": 741, "z": 1.36},
    # S08: the 代價 tag stands whole at the left while a cost is named (b01–b02, b05, b07–b08: those shots keep
    # the stage right of it) and is out of the frame in between (b03–b04, b06)
    "wholeR": {"cx": 1100, "cy": 722, "z": 0.675}, "links": {"cx": 1832, "cy": 398, "z": 1.12},
    "hang": {"cx": 1501, "cy": 328, "z": 1.79},
    "ctl": {"cx": 2042, "cy": 626, "z": 0.9}, "trace": {"cx": 1124, "cy": 741, "z": 0.68},
    "build": {"cx": 3275, "cy": 553, "z": 1.6},
    "shrink": {"cx": 214, "cy": -426, "z": 0.28}, "id": {"cx": 960, "cy": 540, "z": 1},
    "board": {"cx": 2517, "cy": 598, "z": 0.944},
})
COMMON = r"""
const sv = ST.svc, bo = ST.booth, dk = ST.desk, PL = ST.ph.L, PR = ST.ph.R, ln = ST.ln, P = ST.P, Q = ST.Q, CAM = @CAM@;
const dan = function (seed, z) { return S.dan({x: P.phL[0] + P.phW / 2, y: P.phL[1], h: P.danH, hidden: true, seed: seed, z: z || 20}); };
// an order leaves the 下單 phone: rises out of its top, hops onto the order line, runs to x
const run = function (d, f, x, walk) {
  d.emerge(f, f + 8, {from: {x: P.phL[0] + P.phW / 2, y: P.phL[1] + 170}, to: {x: P.phL[0] + P.phW / 2, y: P.phL[1]}, clipY: P.phL[1]});
  d.hop(f + 9, f + 18, {x: P.phL[0] + 240, y: ST.danY}, {peak: 80});
  d.walk(f + 19, f + 19 + walk, {x: x, y: ST.danY});
};
// into 訂單服務's node (the station takes it)
const sink = function (d, f) {
  d.hop(f, f + 9, {x: P.spike[0] + 20, y: ST.danY}, {peak: 60});
  d.slide(f + 10, f + 17, {x: P.spike[0] + 20, y: ST.danY + 180}, {ease: "in2"}).clip(f + 9, f + 20, {below: ST.danY}).hide(f + 18);
};
// the call to 付款服務: a tangerine dot runs from 訂單服務 to the window and back
const sSp = ST.s.spike, sWin = ln.order.sOf([P.boothX + 60, P.rowY]);
const blip = Bobo.mk("div", "bb-abs", S.world, {width: "34px", height: "34px", borderRadius: "17px", background: Bobo.C.order, border: "5px solid #FFFFFF", zIndex: "4"});
S.init(blip, {opacity: 0, xPercent: -50, yPercent: -50});
const BL = [];
const call = function (f0, f1) { BL.push([f0, f1]); S.set(blip, f0, {opacity: 1}); S.set(blip, f1, {opacity: 0}); bo.hand(Math.round((f0 + f1) / 2) - 3, Math.round((f0 + f1) / 2) + 1, 0, 1, "out2"); bo.hand(f1 + 6, f1 + 8, 1, 0); };
S.each(function (f) { for (const b of BL) if (f >= b[0] && f <= b[1]) { const u = (f - b[0]) / (b[1] - b[0]), s = sSp + (sWin - sSp) * (u < 0.5 ? u * 2 : (1 - u) * 2), p = ln.order.at(s); blip.style.left = p.x.toFixed(1) + "px"; blip.style.top = p.y.toFixed(1) + "px"; } });
""".strip()

# ------------------------------------------------------------------ S07 示範二：讓通知變慢
TAKES = [300, 360, 412, 455, 545, 575, 605]         # 通知服務 takes a message now and then (slow: 30 秒); at the
                                                   # end (b08, the whole stage) it keeps serving, about one a second
ADDS = [330, 384, 392, 400, 408, 416, 424, 432, 440, 448]
S07_END_Q = 3 + 1 + len(ADDS) - len(TAKES)
S07 = words(S7, {"hui": "恢復", "zheng": "正常", "man": "變慢", "zhe": "這一次", "san": "三", "cheng": "成立",
                 "ba": "把通知", "gen": "根本", "yue": "越排", "wan": "晚了"}) + r"""
@STAGE@
@KC@
@COMMON@
// 0–24: S06's end hold continues: the 菜單 phone's last reopen (tapped in S06) lands on @XS@ — the blue dot
// finishes its run back to the phone, the fresh page slides in, the 1 秒 chip pulses
const XS = @XS@;
const dotX = Bobo.mk("div", "bb-abs", S.world, {width: "34px", height: "34px", borderRadius: "17px", background: Bobo.C.blue, border: "5px solid #FFFFFF", zIndex: "4"});
S.init(dotX, {opacity: 0, xPercent: -50, yPercent: -50}); S.set(dotX, 0, {opacity: 1}); S.set(dotX, XS + 1, {opacity: 0});
S.each(function (f) { if (f >= XS - 29 && f <= XS) { const u = (f - (XS - 29)) / 29, s = (u < 0.5 ? u * 2 : (1 - u) * 2) * ln.blue.L, p = ln.blue.at(s); dotX.style.left = p.x.toFixed(1) + "px"; dotX.style.top = p.y.toFixed(1) + "px"; } });
K.reopen(S, PR, XS); PR.bump(XS); ST.one.pulse(XS, {s: 1.18});
// b01 付款服務 back to 1 秒, on the panel (its 慢 tab and the dashed stretch go as it lands); the framing
// also holds 通知服務, whose slider is next
S.future({x0: 2500, y0: -200, x1: 4200, y1: 1700, seed: 61, n: 9});
S.cam.cut(CUE.b01, CAM.panel2);
const r2 = dk.rows[2], r3 = dk.rows[3];
dk.slide(2, W.hui - 8, W.zheng, {at: 0.12, val: "1 秒"}); S.set(r2.vals[0], W.zheng - 6, {opacity: 0});
Bobo.leave(S, sv.till.tab, W.zheng + 6, "flip"); ln.order.normal(W.zheng + 6);
// b02 換通知服務變慢: its slider to 30 秒; 通知服務 gets the yellow 慢 tab
dk.slide(3, CUE.b02 + 6, W.man, {at: 0.97, val: "30 秒"}); S.set(r3.vals[0], W.man - 6, {opacity: 0});
sv.bell.slow(W.man + 8); ST.slowGreenTail(W.man + 8);
// (its 慢 tab hangs at the left of the sign: the bottom-right corner of the frame is the brand mark's)
sv.bell.tab.style.right = "auto"; sv.bell.tab.style.left = Bobo.px(-60);   // only its last stretch: the hand-off to the queue is not slowed
// b03 下單照樣三秒成立: an order goes out; 付款服務 answers in 1 秒; the counter stops at 3 秒
PL.show("cart", W.zhe - 8, "cut");
S.cam.move(W.zhe - 6, CUE.b03 - 2, CAM.left, {ease: "inOut2"});
const F0 = CUE.b03 - 3;
PL.press(F0, {page: "cart"}); PL.spin(F0 + 2, W.cheng, "cart"); PL.show("confirm", W.cheng, "cut");
// the count starts with the press and lands 3 on 成立, together with 訂單成立
ST.cnt.d.in(F0 + 3, "right", {dist: 230}); ST.cnt.s.in(F0 + 6, "right", {dist: 230});
ST.cnt.d.flip(Math.round((F0 + 3 + W.cheng) / 2), ["2"]); ST.cnt.d.flip(W.cheng, ["3"]);
const D2 = dan(51); run(D2, F0 + 1, P.spike[0] - 70, 10);
D2.pose(F0 + 30, "happy"); call(F0 + 29, F0 + 41); sink(D2, F0 + 38);
ST.cnt.d.out(CUE.b04 - 30, "right", {dist: 230}); ST.cnt.s.out(CUE.b04 - 28, "right", {dist: 230});
// b04 放進佇列就走了: 訂單服務 drops the message down the green line into the queue and turns back to work
const noteEl = Bobo.mk("div", "bb-abs", S.world, {width: "72px", height: "72px", zIndex: "8"});
Bobo.svgBox(noteEl, K.NOTE, "-32 -32 64 64", 72, 72, 0, 0);
const sHead = ST.qHead, sStart = sHead - 7 * 78, N0 = CUE.b04 - 24;
S.init(noteEl, {opacity: 0}); S.set(noteEl, N0, {opacity: 1}); S.set(noteEl, CUE.b04 - 10, {opacity: 0});
S.each(function (f) { if (f < N0 || f > CUE.b04 - 10) return; const u = Bobo.clamp01((f - N0) / 14), p = ln.green.at(sStart * Bobo.EASE.inOut2(u)); noteEl.style.transform = "translate(" + (p.x - 36).toFixed(1) + "px," + (p.y - 66).toFixed(1) + "px)"; });
Q.add(CUE.b04); K.noteTok(Q, 72);
sv.spike.beat(N0 + 2, 1.07).lean(CUE.b04 - 4, CUE.b04 + 6, 0, -5).lean(CUE.b05 - 10, CUE.b05, -5, 0);
// b05 根本沒有等它: 訂單服務 is already serving the next order (the camera stays on the stage from the phones to
// 通知服務, so the next order is seen arriving and being served)
const D3 = dan(52); run(D3, CUE.b05 - 28, P.spike[0] - 70, 12);
D3.pose(CUE.b05 + 2, "happy"); sv.spike.beat(CUE.b05 + 4, 1.06); call(CUE.b05 + 4, CUE.b05 + 16); sink(D3, CUE.b05 + 14);
// b06 越排越長: messages keep joining; 通知服務 takes one only now and then; pull along the line
// (adds are registered before takes: a take claims the oldest cup that exists by then)
@ADDS@.forEach(function (f) { Q.add(f); });
@TAKES@.forEach(function (f) { Q.take(f); S.tween(sv.bell.pg, f - 6, f + 4, {scale: 1}, {scale: 1.04}, "sine.inOut"); S.tween(sv.bell.pg, f + 4, f + 20, {scale: 1.04}, {scale: 1}, "sine.inOut"); });
S.cam.move(CUE.b06 - 8, CUE.b06 + 32, CAM.queue2, {ease: "inOut2"});   // 越排越長: in on the queue
// b07 晚了半分鐘才跳出來: the message reaches 通知服務 at last; the banner drops on the phone, +30 秒
const bn = KC.banner(S, PL, "訂單已收到");
bn.drop(CUE.b07);
const late = KC.lateTag(S, {x: 128, y: 520, text: "+30 秒", size: 52});
late.in(CUE.b07 + 8, "flip");
// (a cut: any move from the queue to the phone carries the 慢 tab through the brand corner)
S.cam.cut(CUE.b07, CAM.phone);
// b08 慢歸慢，但沒有人被卡住: the whole stage: every window clear, only the queue long (still served, slowly)
S.cam.move(CUE.b08 - 26, CUE.b08, CAM.whole, {ease: "inOut2"});
// 沒有人被卡住: one more order goes straight through (the window answers at once) while the queue is served
const D4 = dan(53); run(D4, CUE.b08 + 8, P.spike[0] - 70, 12);
D4.pose(CUE.b08 + 38, "happy"); sv.spike.beat(CUE.b08 + 40, 1.06); call(CUE.b08 + 40, CUE.b08 + 52); sink(D4, CUE.b08 + 50);
"""
XS = json.loads((HERE.parent / "B/handoff.json").read_text(encoding="utf-8"))["menu_reopen_across_the_seam"]["land_S07_frame"]
S07 = fill(S07, STAGE=stage.stage_js(B_END), KC=cprops.kc_js(), COMMON=COMMON, CAM=SC, TAKES=TAKES, ADDS=ADDS, XS=XS)
b = S7.cue
S7_SFX = [
    (XS, "chime", "the 菜單 phone opens in 1 秒 once more (S06's end hold, continued)"),
    (b(1), "whoosh", "cut to the control panel beside 付款服務 and 通知服務"),
    (S7.word("恢復") - 8, "slide", "付款服務 slider dragged back"), (S7.word("正常"), "flap", "1 秒 flips on"),
    (S7.word("正常") + 6, "pop", "付款服務's 慢 tab folds away; its stretch turns solid"),
    (b(2) + 6, "slide", "通知服務 slider dragged"), (S7.word("變慢"), "flap", "30 秒 flips on"),
    (S7.word("變慢") + 8, "delay", "通知服務 gets the yellow 慢 tab"),
    (S7.word("這一次") - 6, "whoosh", "camera to the 下單 phone"),
    (b(3) - 3, "tap", "送出訂單 pressed"), (b(3), "slide", "counter slides out with the press"),
    (round((b(3) - 3 + 3 + S7.word("成立")) / 2), "tick", "counter 2"), (S7.word("成立"), "tick", "counter 3, on 成立"),
    (b(3) + 26, "tick", "付款服務 answers in 1 秒 (quick blip)"), (S7.word("成立"), "confirm", "訂單成立 on time, 3 秒"),
    (b(4) - 24, "slide", "訂單服務 drops the message down the green line"), (b(4), "pop", "the message joins the queue"),
    (b(6) - 8, "whoosh", "camera in on the queue"),
    (b(5) - 10, "step", "the next order arrives at 訂單服務"), (b(5) + 10, "tick", "付款服務 answers in 1 秒"),
] + [(f, "pop", "a message joins the queue") for f in ADDS] + [(f, "chime", "通知服務 takes one message (slow)") for f in TAKES] + [
    (S7.word("變慢") + 8, "delay", "通知服務's last stretch of green turns dashed"),
    (b(7) - 4, "whoosh", "cut to the 下單 phone"), (b(7), "chime", "banner 訂單已收到 drops in (late)"),
    (b(7) + 8, "delay", "+30 秒 tag flips down"), (b(8) - 26, "whoosh", "pull back to the whole stage"),
    (b(8) + 8, "step", "one more order goes straight through"), (b(8) + 40, "tick", "付款服務 answers in 1 秒"),
]
S07_END = dict(B_END, cam="whole", sliders={"bell": [0.97, "30 秒"]}, slow=["bell"], tabLeft=["bell"], dashed=["greenTail"], queue=S07_END_Q,
               left="confirm", counter=None, clock=True, limit=True, hand=0, board=None, limitSize=52)

# ------------------------------------------------------------------ S08 拆開的代價
# the trail runs just off the coloured lines: above the order line out, below it back, left of and below the green
# out above the order line (through the window), back below 訂單服務's sign and ledger, down left of the green
# line and along under it to 通知服務
TRAIL = [[404, 500], [404, 336], [2210, 336], [2210, 416], [1520, 416], [1520, 660], [1000, 660], [1000, 945], [1600, 945]]
HOPS = [[1308, 290], [2320, 290], [1090, 730], [1640, 920]]    # numbered badges at each hop (④ seated on 通知服務's node)
# each 上線 control docks to the right of its station's picture, top-aligned (the same place for all four)
DEPLOY = {"spike": [1276, 140], "till": [2286, 140], "bell": [1766, 680], "menu": [1276, 940]}
BRX = 1430                                                      # where the answer is lost (between the window and 訂單服務)
DHX = 1320                                                      # where the order waits, on 訂單服務's side of the break
S08 = words(S8, {"dan": "但", "duan": "會斷", "gang": "剛才", "er": "而且", "zhe": "這種", "zai": "再來",
                 "yiq": "以前上線", "shang": "上線", "si": ("四", 6), "bu": "部署", "gu": ("顧", 6), "hai": "還有",
                 "yz": "一張訂單", "suo": "所以", "fu": ("服", 9), "wu": ("務", 9), "shu": "數量", "liang": "量",
                 "bushi": ("不是", 9), "chan": "產品還小", "tuan": "團隊", "wang": "往往", "jian": "服務之間", "cha": ("查", 7)}) + r"""
@STAGE@
@KC@
@COMMON@
// ---- S07's last frame: the late banner and its +30 秒 tag on the 下單 phone
const bn = KC.banner(S, PL, "訂單已收到"); bn.show();
const late = KC.lateTag(S, {x: 128, y: 520, text: "+30 秒", size: 52});
// 聽起來很美好: the demonstration's props leave — badge, desk, banner and +30 秒, the 1 秒 chip, the menu path's
// tick, 通知服務's 慢 tab — and the waiting cups are served; the stage makes room for the price tag
ST.badge.out(26, "flip"); dk.out(22, "bottom", {dist: 1400});
Bobo.leave(S, bn.el, 16, "top", {dur: 7, dist: 220}); late.out(16, "flip");
ST.one.out(20, "flip"); Bobo.leave(S, ST.tick.el, 20, "flip"); Bobo.leave(S, sv.bell.tab, 24, "flip"); ln.green.normal(24);
for (let i = 0; i < @QN@; i++) Q.take(8 + 5 * i);
S.cam.move(24, CUE.b01, CAM.wholeR, {ease: "inOut2"});
S.future({x0: 2500, y0: -200, x1: 4200, y1: 1700, seed: 61, n: 9});
// b01 拆開不是免費的: the 代價 tag unrolls at the left
const tag = KC.priceTag(S, {x: 26, y: 70, w: 360, h: 1010, header: "代價", rows: ["網路", "維運", "追查"]});
tag.unroll(CUE.b01);
// b02 網路. The tag stays whole whenever it is on screen: it slides out while the camera is in the stage
// (b03–b04, b06) and back in as the next cost is named (b05 維運, b07 追查)
tag.fill(0, CUE.b02);
tag.slide(CUE.b02 + 30, CUE.b02 + 42, 0, -440);
tag.slide(CUE.b05 - 18, CUE.b05 - 4, -440, 0);
tag.slide(CUE.b05 + 50, CUE.b05 + 62, 0, -440);
tag.slide(CUE.b07 - 15, CUE.b07 - 1, -440, 0);
// b03 網路會慢、會斷: the links flicker; the one to 付款服務 drops (red: it failed)
S.cam.move(W.jian + 6, CUE.b03, CAM.links, {ease: "inOut2"});
[0, 7, 15, 24].forEach(function (d, i) { const f = CUE.b03 + d; [ln.order, ln.green, ln.blue].forEach(function (l, j) { if ((i + j) % 2 === 0) { l.slow(f, {s0: 20, s1: l.L - 20}); l.normal(f + 4); } }); });
// the request gets through: an order steps out of 訂單服務 and sends its request through the window to
// 付款服務, which rings once (the charge may well have gone through) … the answer is what is lost: on its way
// back it breaks between the window and 訂單服務 (red strike, the line greyed from there back to 訂單服務),
// short of the order waiting for it
const BRX = @BRX@, DHX = @DHX@;
const DH = S.dan({x: P.spike[0] + 30, y: ST.danY, h: P.danH, hidden: true, seed: 57, z: 20});
DH.show(CUE.b03 - 4).walk(CUE.b03 - 2, CUE.b03 + 20, {x: DHX, y: ST.danY});
DH.pose(CUE.b03 + 22, "curious").look(CUE.b03 + 22, 8, -2, 5);
const sReq0 = ln.order.sOf([DHX + 50, P.rowY]), sTill = ln.order.sOf(P.till), sBrk = ln.order.sOf([BRX, P.rowY]);
const RQ = [W.duan - 22, W.duan - 12], RG = W.duan - 10, AN = [W.duan - 8, W.duan];
const blipR = Bobo.mk("div", "bb-abs", S.world, {width: "34px", height: "34px", borderRadius: "17px", background: Bobo.C.order, border: "5px solid #FFFFFF", zIndex: "8"});
S.init(blipR, {opacity: 0, xPercent: -50, yPercent: -50}); S.set(blipR, RQ[0], {opacity: 1}); S.set(blipR, AN[1], {opacity: 0});
S.each(function (f) {
  let s = null;
  if (f >= RQ[0] && f <= RQ[1]) s = sReq0 + (sTill - sReq0) * Bobo.EASE.inOut2((f - RQ[0]) / (RQ[1] - RQ[0]));
  else if (f > RQ[1] && f < AN[0]) s = sTill;
  else if (f >= AN[0] && f <= AN[1]) s = sTill + (sBrk - sTill) * Bobo.clamp01((f - AN[0]) / (AN[1] - AN[0]));
  if (s == null) return; const p = ln.order.at(s); blipR.style.left = p.x.toFixed(1) + "px"; blipR.style.top = p.y.toFixed(1) + "px";
});
sv.till.beat(RG, 1.09); S.ring({x: P.till[0], y: P.rowY - 140, r0: 70, r1: 200, w: 10, z: 7}).spread(RG);
const greyBack = S.line({pts: [[P.spike[0] + 26, P.rowY], [BRX, P.rowY]], color: "#C8CDD5", z: 3});
greyBack.full(W.duan);
S.init(greyBack.el, {visibility: "hidden"}); S.set(greyBack.el, W.duan, {visibility: "visible"});
greyBack.hide = function (f) { S.set(greyBack.el, f, {visibility: "hidden"}); };
const brk = S.strike({x0: BRX - 32, y0: P.rowY + 44, x1: BRX + 32, y1: P.rowY - 44, w: 16, z: 9});
brk.hit(W.duan); S.cam.shake(W.duan, {amp: 6, dur: 8});
// 剛才的逾時就是這樣來的: the order waits by the window; its clock runs out to 5 秒 … (b04) and 扣了沒？
DH.pose(W.gang, "waiting").look(W.gang, 6, -6, 6);
bo.hand(W.gang + 26, W.er, 0, 5, "none");
// … and it fidgets while it waits: looks to the window, back to 訂單服務, small anxious hops
DH.look(W.gang + 30, 8, -4, 5).lean(W.gang + 30, 5, 8).hop(W.gang + 52, W.gang + 62, {x: DHX, y: ST.danY}, {peak: 34});
DH.pose(W.er, "alarmed").look(W.er, -4, -4, 5).lean(W.er + 6, -6, 8);
DH.look(CUE.b04 + 30, 8, -6, 5).lean(CUE.b04 + 30, 5, 8).hop(CUE.b04 + 56, CUE.b04 + 66, {x: DHX, y: ST.danY}, {peak: 30});
DH.look(CUE.b04 + 90, -6, -4, 5).lean(CUE.b04 + 90, -5, 8).hop(CUE.b04 + 120, CUE.b04 + 130, {x: DHX, y: ST.danY}, {peak: 30}).lean(CUE.b04 + 140, 0, 8);
// 扣了沒？ is the waiting order's own question: a bubble just above it, left of the clock, its tail a short
// point down to its face (nothing between them)
const ask = Bobo.mk("div", "bb-abs", S.world, {left: (DHX - 174) + "px", top: "64px", padding: "14px 22px", background: "#FFFFFF", border: "4px solid #111827", borderRadius: "26px", fontSize: "52px", fontWeight: "900", lineHeight: "1.1", color: "#111827", whiteSpace: "nowrap", zIndex: "10"});
ask.textContent = "扣了沒？";
Bobo.svgBox(ask, '<path d="M4 2 L24 42 L44 2" fill="#FFFFFF" stroke="#111827" stroke-width="4" stroke-linejoin="round"/><path d="M8 0 H40" stroke="#FFFFFF" stroke-width="6"/>', "0 0 48 46", 48, 46, 150, 86);
S.init(ask, {opacity: 0, transformOrigin: "174px 132px"});
Bobo.arrive(S, ask, CUE.b04, "oversize", {dur: 8});
S.cam.move(CUE.b04 - 24, CUE.b04, CAM.hang, {ease: "inOut2"});
// 再來: the link is mended; the order goes home
Bobo.leave(S, ask, W.zai, "flip");
DH.pose(W.zai + 10, "neutral").lean(W.zai + 10, 0, 6);
greyBack.hide(W.zai + 12); brk.hide(W.zai + 12);
DH.walk(W.zai + 14, W.zai + 30, {x: P.spike[0] + 30, y: ST.danY});   // (back along the mended line)
DH.slide(W.zai + 31, W.zai + 38, {x: P.spike[0] + 30, y: ST.danY + 180}, {ease: "in2"}).clip(W.zai + 30, W.zai + 40, {below: ST.danY}).hide(W.zai + 39);
bo.hand(W.zai + 12, W.zai + 16, 5, 0, "out2");
// the zoom settles before the pan does, so 通知服務 rises into the frame left of the brand corner
const camCurve = function (f0, f1, A, Z, wx, wy, wz) {
  const io = function (u) { u = Math.min(1, Math.max(0, u)); return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; };
  const w = function (t, ab) { return io((t - ab[0]) / (ab[1] - ab[0])); };
  S.cam.follow({pos: function (f) { const t = Math.min(1, Math.max(0, (f - f0) / (f1 - f0))); return {x: A.cx + (Z.cx - A.cx) * w(t, wx), y: A.cy + (Z.cy - A.cy) * w(t, wy)}; }}, f0, f1, {lag: 0, blend: 1, z1: Z.z, ease: function (t) { return w(t, wz); }, blur: false});
};
camCurve(W.zai, CUE.b05, CAM.hang, CAM.wholeR, [0, 1], [0, 1], [0, 0.7]);
// b05 維運. The waiting clock and its 5 秒 marker belonged to S06's demonstration: they fold away now
tag.fill(1, CUE.b05);
Bobo.leave(S, bo.limit, CUE.b05 + 12, "flip"); Bobo.leave(S, bo.clock, CUE.b05 + 14, "flip");
// b06 現在是四個: one 上線 control splits into four; one after another each docks beside its station's
// picture, each with its own dashboard, ticking at its own rhythm through the hold
const D0 = [1500, 560], DP = @DEPLOY@;
const FP = {spike: W.bu, till: W.bu + 13, bell: W.bu + 22, menu: W.bu + 33};   // when each 上線 button is pressed
const ORDER = ["spike", "till", "bell", "menu"];
const ctl = ORDER.map(function (k, i) { const c = KC.deploy(S, {x: D0[0], y: D0[1], z: 12 - i}); S.init(c.el, {opacity: 0}); return [k, c]; });
Bobo.arrive(S, ctl[0][1].el, W.shang, "oversize");
S.cam.move(CUE.b06 - 26, CUE.b06, CAM.ctl, {ease: "inOut2"});
ctl.forEach(function (kc, i) {
  const k = kc[0], c = kc[1], t = DP[k], f0 = CUE.b06 - 6 + 6 * i;
  if (i) S.set(c.el, f0, {opacity: 1});
  S.tween(c.el, f0, f0 + 14, {x: 0, y: 0}, {x: t[0] - D0[0], y: t[1] - D0[1]}, "expo.out");
  S.set(c.dash, W.si + 6 * i, {opacity: 1}); S.tween(c.dash, W.si - 6 + 6 * i, W.si + 6 * i, {scaleY: 0.2}, {scaleY: 1}, "expo.out");
  const fp = FP[k];
  S.tween(c.btn, fp - 3, fp, {scale: 1}, {scale: 0.92}, "power2.in"); S.tween(c.btn, fp, fp + 8, {scale: 0.92}, {scale: 1}, "back.out(2)");
  c.out(W.hai + 2 + 2 * i, "flip");
});
// each dashboard's bars keep moving, each at its own rhythm, from 四 until the controls fold away;
// 付款服務's dashboard restarts on 有人顧 (its bars drop out and come back one by one)
const RST = W.gu - 6, BAR0 = W.si + 4, BAR1 = W.hai + 12;
const barAt = function (i, j, f) {
  const base = 0.5 + 0.2 * j;
  if (f < BAR0) return base;
  const g = Math.min(f, BAR1) - BAR0, T = 20 + 9 * i + 5 * j, ph = 1.3 * j + 0.8 * i;
  let v = 0.5 + 0.42 * Math.sin(2 * Math.PI * g / T + ph + Math.asin((base - 0.5) / 0.42));
  if (i === 1) {
    const fr = Math.min(f, BAR1), up = RST + 10 + 4 * j;
    if (fr >= RST && fr < up) v = Math.max(0.06, v * (1 - Bobo.clamp01((fr - RST) / 4)));
    else if (fr >= up && fr < up + 8) v = 0.06 + (v - 0.06) * Bobo.EASE.out3((fr - up) / 8);
  }
  return v;
};
S.each(function (f) { ctl.forEach(function (kc, i) { kc[1].bars.forEach(function (bar, j) { bar.style.transform = "scaleY(" + barAt(i, j, f).toFixed(3) + ")"; }); }); });
// 每一個都要部署: one finger presses the four 上線 buttons in turn (spike, till, bell, menu)
(function () {
  const fs = 0.62, ang = -32, rad = ang * Math.PI / 180, ax = -Math.sin(rad), ay = Math.cos(rad), far = 760 * fs, near = 26 * fs;
  // the button's right end: 上線 stays readable
  const pt = function (k) { return [DP[k][0] + 152, DP[k][1] + 36]; };
  const p0 = pt(ORDER[0]);
  const fg = Bobo.mk("div", "bb-finger", S.world, {left: (p0[0] - 48) + "px", top: (p0[1] - 48) + "px", zIndex: "14"});
  Bobo.mk("div", "fg-body", fg); Bobo.mk("div", "fg-nail", fg);
  fg.setAttribute("data-layout-allow-overflow", ""); fg.setAttribute("data-layout-allow-occlusion", "");
  S.init(fg, {opacity: 0, transformOrigin: "48px 48px", rotation: ang, scale: fs});
  const off = function (k, d) { const p = pt(k); return {x: p[0] - p0[0] + ax * d, y: p[1] - p0[1] + ay * d}; };
  const f0 = FP[ORDER[0]];
  S.set(fg, f0 - 16, {opacity: 1});
  S.tween(fg, f0 - 16, f0 - 4, off(ORDER[0], far), off(ORDER[0], near), "expo.out");
  ORDER.forEach(function (k, i) {
    const f = FP[k];
    S.tween(fg, f - 4, f, off(k, near), off(k, 0), "power2.in");
    S.tween(fg, f + 2, f + 5, off(k, 0), off(k, near), "power2.out");
    if (i + 1 < ORDER.length) S.tween(fg, f + 5, FP[ORDER[i + 1]] - 4, off(k, near), off(ORDER[i + 1], near), "power2.inOut");
  });
  const fl = FP.menu;
  S.tween(fg, fl + 5, fl + 13, off("menu", near), off("menu", far), "power3.in"); S.set(fg, fl + 13, {opacity: 0});
})();
// b07 追查 (on the tag at the side)
tag.fill(2, CUE.b07);
// 出問題比較難查 … 一張訂單經過好幾個服務: the camera frames the whole route; an order rises out of the 下單
// phone and runs it, laying its trail — kept just off the coloured lines, on a white halo, so it reads as
// its own path
S.cam.move(CUE.b07 - 22, CUE.b07 - 2, CAM.trace, {ease: "inOut2"});
const halo = S.line({pts: @TRAIL@, r: 50, color: "#FFFFFF", w: 30, z: 9});
const tr = S.line({pts: @TRAIL@, r: 50, color: "ink", w: 14, dotted: true, gap: 30, z: 10});
halo.draw(W.cha + 10, CUE.b08 - 6, {s0: 0, s1: halo.L, ease: "trap"});
const DR = S.dan({x: @TRAIL@[0][0], y: @TRAIL@[0][1], h: 165, hidden: true, seed: 58, z: 21});
DR.emerge(W.cha, W.cha + 10, {from: {x: @TRAIL@[0][0], y: @TRAIL@[0][1] + 180}, to: {x: @TRAIL@[0][0], y: @TRAIL@[0][1]}, clipY: @TRAIL@[0][1]});
DR.ride(W.cha + 10, CUE.b08 - 6, tr, 0, tr.L, {lay: true});
DR.slide(CUE.b08 - 4, CUE.b08 + 4, {x: @TRAIL@[8][0] + 40, y: @TRAIL@[8][1] + 190}, {ease: "in2"}).clip(CUE.b08 - 5, CUE.b08 + 6, {below: @TRAIL@[8][1]}).hide(CUE.b08 + 5);
// b08 要一段一段去追: the lens (15 % of the frame height) starts on clear canvas at the top of the route and
// follows it stretch by stretch; a small numbered badge drops at each hop as the lens reaches it
const lens = KC.lens(S, {r: 150});
lens.el.setAttribute("data-layout-allow-occlusion", "");   // a glass passing over the route (it moves on)
// (the last stretch stops short of 通知服務's sign, so the glass never sits on it)
const st = [tr.sOf([404, 336]), tr.sOf([1150, 336]), tr.sOf([2160, 336]), tr.sOf([1150, 660]), tr.sOf([1440, 945])];
lens.track([0, 1, 2, 3].map(function (k) { return {f0: CUE.b08 + 2 + 14 * k, f1: CUE.b08 + 12 + 14 * k, line: tr, s0: st[k], s1: st[k + 1]}; }));
// (arrive / leave on the inner glass: the outer element's transform belongs to the per-frame tracking)
const lensIn = lens.el.firstChild;
S.init(lensIn, {transformOrigin: (lens.r + 14) + "px " + (lens.r + 14) + "px"});
S.set(lens.el, CUE.b08 - 8, {opacity: 1});
Bobo.arrive(S, lensIn, CUE.b08, "oversize", {dur: 8});
const OUT = W.suo + 16;
const hops = @HOPS@.map(function (h, k) { const s = S.step({n: k + 1, x: h[0], y: h[1], size: 84, z: 12}); s.drop(CUE.b08 + 12 + 14 * k); s.out(OUT, "flip"); return s; });
[tr.el, halo.el].forEach(function (e) { S.init(e, {visibility: "visible"}); S.set(e, OUT, {visibility: "hidden"}); });
// b09 服務的數量不是成績單: the board, large, below 付款服務, the stage it counts on its left; struck on 不是
tag.roll(W.suo + 8); Bobo.leave(S, lensIn, CUE.b08 + 58, "flip");
S.cam.move(W.suo + 12, CUE.b09 - 2, CAM.board, {ease: "inOut2", blur: true});
const bd = S.board({x: 2120, y: 700, cols: 6, g: 100, idle: ["Vortex 茶鋪"], hang: false, z: 8});
bd.in(W.suo + 22, "mask", {dur: 10});   // revealed in place as the camera arrives (a drop would pass over 付款服務's sign)
bd.flip(W.suo + 24, ["服務數量：4"], {hl: [[0, 5]], stagger: 2});
const sk = S.strike({x0: 2278, y0: 908, x1: 3140, y1: 756, w: 22, z: 9}); sk.hit(W.bushi);
// the struck board holds until the camera carries on to the block (it slides away as the frame leaves it)
bd.out(W.tuan + 10, "bottom", {dist: 700, dur: 7}); sk.out(W.tuan + 10, "bottom", {dist: 700, dur: 7});
// b10 產品還小、團隊也小: a small team; 一個整理得好的後端: one tidy 後端, its four bays neat
S.cam.move(W.tuan - 4, W.tuan + 20, CAM.build, {ease: "inOut2"});
const tm = KC.team(S, {x: 3330, y: 620, z: 7});
tm.figs.forEach(function (g, i) { Bobo.arrive(S, g, W.tuan + 10 + 4 * i, "drop", {dist: 120}); });
const bl = S.line({pts: [[2560, 620], [3720, 620]], z: 2}); bl.draw(CUE.b10 - 18, CUE.b10 + 4);
const tidy = S.station({kind: "bar4", name: "後端", x: 3010, y: 620, node: "big", sign: 64, line: "order", pic: {w: 520}, z: 5});
tidy.pop(CUE.b10);
// b11 往往更省事 (the white outlined chip, as in S02), over the block and the team, which sit low in the frame
S.chip({text: "小產品、小團隊：先別急著拆", x: 2835, y: 280, kind: "outline", size: 48, z: 8}).in(CUE.b11, "mask");
// pad: the map shrinks into the corner and the ink field comes in (S09's takeaway card cuts in over it)
S.cam.move(S.dur - 20, S.dur - 8, CAM.shrink, {ease: "inOut3"});
const IF = Bobo.mk("div", "bb-card", S.hud, {zIndex: "40"});
Bobo.mk("div", "cd-field", IF).setAttribute("data-layout-allow-occlusion", "");
const IFL = Bobo.mk("img", "cd-logo", IF, {width: Bobo.px(40 * Bobo.LOGO.whiteRatio), height: Bobo.px(40)});
IFL.setAttribute("src", Bobo.LOGO.white); IFL.setAttribute("alt", "Vortex by VIVOTEK");
Bobo.arrive(S, IF, S.dur - 3, "mask", {dur: 10});
"""
S08 = fill(S08, STAGE=stage.stage_js(S07_END), KC=cprops.kc_js(), COMMON=COMMON, CAM=SC, TRAIL=TRAIL, DEPLOY=DEPLOY,
           HOPS=HOPS, BRX=BRX, DHX=DHX, QN=S07_END_Q)
b = S8.cue
S8_SFX = [
    (26, "flap", "示意 badge folds away"), (8, "slide", "control desk slides away"),
    (9, "slide", "late banner and +30 秒 tag leave"), (24, "whoosh", "the stage makes room"),
    (8, "chime", "通知服務 serves the waiting cups, quickly"), (20, "flap", "1 秒 chip, the menu tick and 通知服務's 慢 tab fold away"),
    (b(1) - 14, "slide", "the 代價 tag unrolls"), (b(1) + 8, "pop", "three numbered lines"),
    (b(2), "flap", "網路"), (b(2) + 30, "slide", "the 代價 tag slides out at the left"),
    (b(5) - 18, "slide", "the 代價 tag slides back in"), (b(5) + 50, "slide", "the 代價 tag slides out"),
    (b(7) - 15, "slide", "the 代價 tag slides back in"),
    (S8.word("服務之間") + 6, "whoosh", "slow push to the links"),
    (b(3), "delay", "links flicker"), (b(3) + 15, "delay", "links flicker"),
    (b(3) - 4, "step", "an order steps out of 訂單服務"),
    (S8.word("會斷") - 22, "slide", "its request runs through the window to 付款服務"),
    (S8.word("會斷") - 10, "chime", "付款服務 rings once (charged?)"),
    (S8.word("會斷"), "strike", "the answer is lost on its way back (red strike; greyed back to 訂單服務)"),
    (S8.word("剛才") + 26, "tick", "the window's clock runs toward 5 秒"),
    (S8.word("而且"), "delay", "timed out: the order is left waiting, alarmed"),
    (b(4) - 24, "whoosh", "push in"), (b(4), "pop", "扣了沒？"),
    (S8.word("再來") + 12, "pop", "the link is mended; the order goes home"),
    (S8.word("再來"), "whoosh", "back to the whole stage"), (b(5), "flap", "維運"),
    (b(5) + 12, "flap", "the waiting clock and its 5 秒 marker fold away"),
    (S8.word("上線"), "pop", "one 上線 control"), (b(6) - 26, "whoosh", "camera to the four stations"),
] + [(b(6) - 6 + 6 * i + 14, "pop", "a control docks beside its station") for i in range(4)] + [
    (S8.word("四", after=6), "pop", "four small dashboards"),
] + [(S8.word("部署") + d, "tap", "a finger presses a 上線 button (a service is deployed)") for d in (0, 13, 22, 33)] + [
    (S8.word("顧", after=6) - 6, "delay", "付款服務's dashboard restarts (bars drop out, come back)"),
    (S8.word("還有") + 2, "flap", "controls fold away"), (b(7), "flap", "追查"),
    (S8.word("查", after=7) - 20, "whoosh", "camera frames the whole route"),
    (S8.word("查", after=7), "step", "an order rises out of the 下單 phone"),
    (S8.word("查", after=7) + 10, "write", "the order runs the route, laying its dotted trail"),
    (b(8) - 4, "step", "the order drops into 通知服務"),
    (b(8), "pop", "the lens"),
] + [(b(8) + 12 + 14 * k, "pop", f"the lens reaches hop {k + 1}: badge {k + 1} drops") for k in range(4)] + [
    (S8.word("所以") + 8, "slide", "the 代價 tag rolls up"),
    (S8.word("所以") + 22, "whoosh", "board is revealed in place and flips to 服務數量：4"),
    (S8.word("所以") + 24, "flap", "the board's tiles flap to 服務數量：4"),
    (S8.word("不是", after=9), "strike", "服務數量：4 struck through"),
    (S8.word("團隊") - 4, "whoosh", "camera carries on to the block; the struck board slides away"),
    (S8.word("團隊") + 10, "pop", "a small team"), (b(10) - 18, "slide", "a short line draws"), (b(10), "chime", "one tidy 後端 pops"),
    (b(11), "slide", "chip 小產品、小團隊：先別急著拆"), (S8.dur - 20, "whoosh", "the map shrinks into the corner"),
    (S8.dur - 13, "whoosh", "the ink field comes in"),
]

# ------------------------------------------------------------------ S09 帶走三句話
ROWS = ["按責任拆開：各自更新、各自加人手", "靠 API 溝通：要答案就等，交代事情排隊", "代價：網路、維運、追查"]
QS = ["哪一段是要等的？", "其中一個慢了，使用者會看到什麼？"]
XS = [330, 760, 1190, 1620]
S09 = words(S9, {"q1": ("？", 6), "q2": ("？", 7), "xin": "新的麻煩", "erq": "而且你", "xia": "下次"}) + r"""
@KC@
const P = {danH: 160};
S.future({x0: -400, y0: -300, x1: 2400, y1: 1400, seed: 71, n: 12});
// 0–3: S08's last frame (the ink field); b01 the takeaway card cuts in on 帶走三句話
const IF = Bobo.mk("div", "bb-card", S.hud, {zIndex: "39"});
Bobo.mk("div", "cd-field", IF).setAttribute("data-layout-allow-occlusion", "");
const IFL = Bobo.mk("img", "cd-logo", IF, {width: Bobo.px(40 * Bobo.LOGO.whiteRatio), height: Bobo.px(40)});
IFL.setAttribute("src", Bobo.LOGO.white); IFL.setAttribute("alt", "Vortex by VIVOTEK");
S.set(IF, CUE.b01 + 1, {opacity: 0});
const T = S.takeawayCard({ep: "第 2 集", header: "帶走三句話", rows: @ROWS@, g: 72, under: true});
T.in(CUE.b01, "cut");
// b02–b04 each row as its 第一／第二／第三 begins; the words that matter flip to yellow as they are said
T.row(0, CUE.b02); T.row(1, CUE.b03); T.row(2, CUE.b04);
// each phrase lights up as it is said (a yellow tile with ink type flips over the grey one) and flips
// back to grey when the next phrase starts
const lit = function (t, on, off) {
  const y = Bobo.mk("div", "bb-tile", T.el, {left: t.style.left, top: t.style.top, width: t.style.width, height: t.style.height, borderRadius: t.style.borderRadius, background: "#FFD100", zIndex: "2"});
  const ys = Bobo.mk("div", "bb-abs", y, {left: "0px", top: "0px", width: T.tw + "px", height: T.th + "px", lineHeight: T.th + "px", textAlign: "center", fontSize: T.g + "px", fontWeight: "900", color: "#111827", whiteSpace: "nowrap"});
  ys.textContent = t.textContent;
  S.init(y, {opacity: 0, transformOrigin: "50% 50%"});
  S.set(y, on - 3, {opacity: 1}); S.tween(y, on - 3, on, {scaleY: 0.06}, {scaleY: 1}, "back.out(1.8)");
  S.tween(y, off - 3, off, {scaleY: 1}, {scaleY: 0.06}, "power1.in"); S.set(y, off, {opacity: 0});
  S.set(t, on - 3, {opacity: 0}); S.set(t, off, {opacity: 1});   // the grey tile hides under its yellow twin
};
@HL@.forEach(function (h) { for (let j = h[1]; j < h[2]; j++) lit(T.rows[h[0]][j], Math.round(h[3] + (j - h[1]) * 1.5), Math.round(h[4] + (j - h[1]) * 1.2)); });
// once the first phrase has lit, 小單 comes in from the right, laying a short line under the right end of
// the rows (clear of the tiles), and reads along: it looks up as each row arrives …
// (the line stops short of the bottom-right corner: that is the brand mark's, with its clear space)
const tl0 = S.line({pts: [[1580, 1012], [1180, 1012]], parent: T.el, z: 3});
const DT = S.dan({x: 2080, y: 1000, h: P.danH, hidden: true, seed: 35, z: 8});
const DT0 = @DT0@;
DT.show(DT0).hop(DT0 + 2, DT0 + 16, {x: 1580, y: 1000}, {peak: 110}).ride(DT0 + 18, DT0 + 36, tl0, 0, 120, {lay: true});
DT.pose(DT0 + 38, "curious").look(DT0 + 38, -8, -10, 6).blink(DT0 + 70);
[CUE.b03, CUE.b04].forEach(function (f, i) { DT.look(f + 2, -10, -6 + 4 * i, 6).lean(f + 2, -5, 8).lean(f + 40, 0, 10).blink(f + 52); });
// … 下次聽到研發說 it looks the three rows over, top to bottom, and leaves with them (b05 可以問一句: the
// question card turns in under 小單)
DT.look(W.xia, -10, -12, 6).lean(W.xia, -7, 8).look(W.xia + 24, -10, -4, 6).look(W.xia + 46, -10, 4, 6).lean(W.xia + 50, 0, 8);
DT.pose(CUE.b05 - 34, "neutral").walk(CUE.b05 - 32, CUE.b05 - 24, {x: 1580, y: 1000}).hop(CUE.b05 - 23, CUE.b05 - 12, {x: 2080, y: 1000}, {peak: 110}).hide(CUE.b05 - 12);
T.out(CUE.b05 - 12, "left", {dur: 8, dist: 1920});
const Qc = S.questionCard({ep: "第 2 集", header: "問研發的一句話", lines: @QS@, line: true});
Qc.in(CUE.b05, "turn");
const D = S.dan({x: -140, y: Qc.pt.y, h: P.danH, hidden: true, seed: 33, z: 8});
D.show(CUE.b05 + 20).walk(CUE.b05 + 22, CUE.b05 + 50, Qc.pt);
D.pose(CUE.b05 + 52, "curious").look(CUE.b05 + 52, -8, -6, 6);
// b06 / b07 typed as asked
Qc.type(0, CUE.b06, W.q1); Qc.type(1, CUE.b07, W.q2);
D.blink(W.q1 + 6).look(W.q2 + 8, -4, -8, 6);
// after the second question 小單 looks back at question 1, walks along under question 2 reading it, and
// nods (a small hop): that is the question to ask
D.lean(W.q2 + 14, -8, 8).look(W.q2 + 14, -10, -12, 6).lean(W.q2 + 32, 0, 6);
D.walk(W.q2 + 34, W.q2 + 58, {x: Qc.pt.x + 150, y: Qc.pt.y}).look(W.q2 + 60, -6, -10, 6);
D.hop(W.q2 + 66, W.q2 + 76, {x: Qc.pt.x + 150, y: Qc.pt.y}, {peak: 16}).pose(W.q2 + 76, "happy").blink(W.q2 + 86);
// b08 新的麻煩來了: cut to the four services, lining up, each needing a machine
S.set(Qc.el, CUE.b08, {opacity: 0}); D.hide(CUE.b08);
const SV = [["menu", "菜單服務", "blue"], ["spike", "訂單服務", "order"], ["till", "付款服務", "order"], ["bell", "通知服務", "green"]].map(function (d, i) {
  const s = K.svc(S, {kind: d[0], name: d[1], x: @XS@[i], y: 330, line: d[2], pw: 220, sign: 52, z: 6});
  s.in(CUE.b08 + 16 + 5 * i, "right", {dist: 1900, dur: 14});   // the slide starts on the cut, after the question card has gone
  return s;
});
// b09 每一個都要裝到機器上: four machines wait below; each service tries to land and does not fit
const MC = @XS@.map(function (x, i) { const m = KC.machine(S, {x: x, y: 700, w: 230, z: 5}); m.in(CUE.b09 + 4 * i, "drop", {dist: 160}); return m; });
SV.forEach(function (s, i) {
  const f = CUE.b09 + 14 + 7 * i;
  S.to(s.el, f, f + 8, {y: 140}, "power2.in");
  S.to(s.el, f + 8, f + 22, {y: 0}, "back.out(2.4)");
  s.lean(f + 8, f + 14, 0, i % 2 ? 7 : -7).lean(f + 14, f + 26, i % 2 ? 7 : -7, 0, "back.out(2)");
  s.out(W.erq + 2 + 2 * i, "top", {dist: 1000, dur: 8});
});
MC.forEach(function (m, i) { m.out(W.erq + 6 + 2 * i, "bottom", {dist: 700, dur: 8}); });
// b10 在我電腦上明明可以跑啊: the laptop (smug tick) against the server (flat, red cross)
const lp = KC.laptop(S, {x: 250, y: 470, z: 6}), sr = KC.server(S, {x: 1330, y: 380, z: 6});
lp.in(W.erq + 26, "left", {dist: 900}); sr.in(W.erq + 30, "right", {dist: 900});
lp.tick(CUE.b10 - 12, 14); lp.shine(CUE.b10 - 6); sr.cross(CUE.b10 - 8);
const bub = S.bubble({text: "在我電腦上明明可以跑啊", x: 310, y: 250, size: 56, tail: [70, 96], z: 9});
bub.pop(CUE.b10);
lp.pulse(CUE.b10 + 40, {s: 1.04}); lp.pulse(CUE.b10 + 56, {s: 1.03});
// push until the laptop and the server fill the width between them
S.cam.move(CUE.b10, CUE.b10 + 34, {cx: 940, cy: 533, z: 1.28}, {ease: "inOut2"});
S.cam.cut(CUE.b11, @ID@);
// b11 下一集: the next-episode card wipes in; 小單 walks up the line toward the next stop, and holds
const Nc = S.nextCard({label: "下一集", title: "第 3 集｜Docker 與容器解決什麼問題？", line: true, hold: true});
Nc.in(CUE.b11, "wipe");
// (h 140 so it clears the title's second line)
const DN = S.dan({x: -140, y: Nc.pt.y, h: 140, hidden: true, seed: 37, z: 8});
DN.show(CUE.b11 + 16).walk(CUE.b11 + 18, CUE.b11 + 48, Nc.pt);
DN.pose(CUE.b11 + 50, "happy").look(CUE.b11 + 50, 8, -2, 6);
// it glances up at the title, blinks, then settles looking toward the next stop for the end hold
DN.look(CUE.b11 + 56, -6, -10, 6).blink(CUE.b11 + 66);
DN.walk(CUE.b11 + 88, CUE.b11 + 106, {x: Nc.pt.x + 70, y: Nc.pt.y}).look(CUE.b11 + 108, 8, -2, 6);   // then the 2.5 s end hold
"""
HL = [[0, 0, 5, S9.word("按")], [0, 6, 10, S9.word("各自更新")], [0, 11, 16, S9.word("各自加人手")],
      [1, 0, 6, S9.word("靠")], [1, 7, 12, S9.word("要答案") + 3], [1, 13, 19, S9.word("交代")],
      [2, 0, 2, S9.word("代價")], [2, 3, 5, S9.word("網路")], [2, 6, 8, S9.word("維運")], [2, 9, 11, S9.word("查問題")]]
# each phrase goes back to grey as the next starts; the last of a row when its words end (so at rest, with all
# three rows said, no tile is yellow)
ROW_END = [S9.word("。", after=2) - 4, S9.word("。", after=3) - 4, S9.word("。", after=4) - 4]
for k, h in enumerate(HL):
    nxt = HL[k + 1][3] if k + 1 < len(HL) and HL[k + 1][0] == h[0] else ROW_END[h[0]]
    h.append(nxt - 2)
S09 = fill(S09, KC=stage.props_js() + "\n" + cprops.kc_js(), ROWS=ROWS, QS=QS, XS=XS, ID=SC["id"], HL=HL, DT0=HL[0][3] + 10)
b = S9.cue
S9_SFX = [
    (b(1), "flap", "帶走三句話 card"), (b(2), "flap", "row 1"), (b(3), "flap", "row 2"), (b(4), "flap", "row 3"),
] + [(h[3], "flap", "key words flip to yellow") for h in HL] + [
    (HL[0][3] + 12, "step", "小單 comes onto the card from the right, laying a short line"), (b(5) - 32, "step", "小單 walks off"),
    (b(5) - 12, "whoosh", "takeaways slide away; question card turns in"), (b(5) + 22, "step", "小單 walks up the line"),
    (b(6), "write", "question 1 typed"), (b(7), "write", "question 2 typed"),
    (S9.word("？", after=7) + 34, "step", "小單 walks along under the second question"),
    (S9.word("？", after=7) + 66, "step", "小單 nods (a small hop)"),
    (b(8) + 2, "whoosh", "cut: four services slide in and line up"),
] + [(b(9) + 4 * i, "pop", "a machine drops in") for i in range(4)] + [
    (b(9) + 22 + 7 * i, "tap", "a service tries to land and bounces off") for i in range(4)] + [
    (S9.word("而且你") + 2, "whoosh", "services and machines clear"),
    (S9.word("而且你") + 26, "slide", "laptop and server slide in"),
    (b(10) - 12, "write", "the laptop's tick (with a flourish)"), (b(10) - 8, "strike", "the server's red cross"),
    (b(10), "pop", "bubble 在我電腦上明明可以跑啊"), (b(10) + 40, "pop", "the laptop, pleased with itself"),
    (b(11), "whoosh", "next-episode card wipes in"), (b(11) + 18, "step", "小單 walks toward the next stop"),
    (b(11) + 88, "step", "小單 takes two more steps toward the next stop"),
]

# ------------------------------------------------------------------ write
G.write_scene("s07", "S07", S07)
G.write_scene("s08", "S08", S08)
G.write_scene("s09", "S09", S09)
G.write_index("第 2 集 · group C (S07–S09)")
for sc, ev in ((S7, S7_SFX), (S8, S8_SFX), (S9, S9_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({"note": "Last group of unit 2: the film ends on the next-episode card (下一集 · 第 3 集｜Docker 與容器解決什麼問題？), "
                         "held from S09 beat 11 to the end, 小單 standing on its line looking toward the next stop.",
                 "S07_end_stage_state": S07_END})
print("group C:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
