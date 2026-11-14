"""S01 五個綠燈，一張失敗的訂單 (729 f; the pad's 2.2 s are the title card's hold).

The phone at left, five boxes on one laptop outline, the board above. Lamps turn green one by one, names flip on,
the board says 全部正常; an order goes out and the phone says 訂單失敗 while every lamp stays green; 小單 at the
訂單 box finds no way to 付款 and the boxes turn away; the title card. Under the card the picture cuts to S02's
opening (GA4.open02), so this scene's last frame is S02's first.
"""
import json


def timing(sc):
    w = sc.word
    T = {
        "lamps": [sc.cue(1), w("容器"), w("都亮"), w("了綠"), w("綠燈")],
        "names": [w("菜單"), w("訂單"), w("付款"), w("通知"), w("資料庫")],
        "fail": [w("訂單失敗"), w("單失敗"), w("失敗"), w("敗")],
        "each": [w("個服務"), w("服務都"), w("都好"), w("好好"), w("好的")],
        "mei": w("每個"), "yin": w("因為"), "hua": w("畫面"),
    }
    T["press"] = sc.cue(5)
    T["out"] = T["press"] + 4            # 小單 leaves the phone
    T["arr"] = T["press"] + 46           # … and reaches the 訂單 box
    T["under"] = sc.cue(9) + 2            # once the title card covers the frame: cut to S02's opening under it
    return T


JS = r"""
const G = GEO, CM = G.CAM1;
S.cam.cut(0, CM.A);
S.cam.move(0, 230, CM.A2, {ease: "inOut2"});
S.future(G.NET);
// S02's opening picture, hidden until the card has closed over this one
const W2 = Bobo.mk("div", "bb-abs", S.world, {left: "0px", top: "0px", zIndex: "3"});
S.init(W2, {opacity: 0}); S.set(W2, T.under, {opacity: 1});
const O2 = GA4.open02(S, G, W2, S.dur - 1);
O2.dan.show(T.under);
// this scene's own picture
const W1 = Bobo.mk("div", "bb-abs", S.world, {left: "0px", top: "0px", zIndex: "4"});
S.set(W1, T.under, {opacity: 0});
const lap = S.laptop({x: G.LAP.x, y: G.LAP.y, w: G.LAP.w, stage: true, parent: W1, z: 3});
const BX = G.BOX1.map((b, i) => S.cbox({x: b[1], y: b[2], bw: G.BW1, pic: b[3], nameSize: G.NS1, lamp: "off", phase: i * 1.3, parent: W1, z: b[2] > 600 ? 8 : 7}));
const bd = S.board({x: G.BOARD1.x, y: G.BOARD1.y, g: G.BOARD1.g, cols: 5, parent: W1, z: 6});
const ph = S.phone({x: G.PH1.x, y: G.PH1.y, h: G.PH1.h, screen: "cart", parent: W1, z: 6});
GA4.failPage(S, ph);
const L1 = S.line({pts: [[G.DAN1.x0 - 40, G.L1Y], [G.DAN1.x1, G.L1Y]], w: 20, z: 2, parent: W1});
const d1 = S.dan({x: G.DAN1.x0, y: G.DAN1.y, h: G.DAN1.h, hidden: true, seed: 21});

// b01 the five lamps turn green one after another (left to right), each box starts to jog
T.lamps.forEach((f, i) => BX[i].run(f).lampPulse(f));
// b02–b03 a name plate flips down on each box as its name is said; the fifth gets a nudge first (the cue)
G.BOX1.forEach((b, i) => BX[i].name(T.names[i], b[0]));
BX[4].bump(CUE.b03, {a: 0.12}).lampPulse(CUE.b03);
// b04 the board: 全部正常
bd.flip(CUE.b04, ["全部正常"], {stagger: 3});

// b05 to the phone; 送出訂單 is pressed (ring) and 小單 slips out of the phone's side, laying its line to 訂單
S.cam.move(T.press - 30, T.press, CM.B);
S.finger({scale: 0.72, z: 16}).tap(T.press, Object.assign(ph.pt("cart.button"), {angle: -26}));
ph.press(T.press);
ph.spin(T.press + 6, CUE.b06, "cart");
d1.show(T.out).clip(T.out, T.out + 26, {left: G.PH1.x + 460 * G.PH1.h / 960 - 4});
d1.ride(T.out, T.arr, L1, 40, L1.L, {lay: true});
d1.look(T.arr + 2, 6, -2, 5).lean(T.arr + 4, 9, 6).lean(T.arr + 14, 0, 6);
BX[1].lampPulse(T.arr + 10);
d1.look(T.hua, 5, -7, 6);

// b06 訂單失敗: a hard hit — the phone's page cuts to it, the board flaps it tile by tile on the spoken
// characters, a small punch-in; every lamp stays green and in frame. 小單 spins round, alarmed
ph.show("fail", CUE.b06, "cut");
bd.flip(CUE.b06, ["訂單失敗"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], at: T.fail});
S.cam.punch(CUE.b06, {z: 1.05, dur: 6});
d1.pose(CUE.b06, "alarmed").look(CUE.b06, -9, -3, 3).lean(CUE.b06, -6, 4);

// b07 PEAK (curious): every service is fine — each lamp pulses once on 每個服務都好好的 while 小單 checks them;
// pull back to boxes and phone and a ？ lands over the group from oversize
d1.pose(T.mei, "curious").lean(T.mei, 0, 8);
[[0, 6, -7], [1, 8, -1], [2, 9, -7], [3, 9, 0], [4, 9, -6]].forEach(([i, dx, dy]) => { BX[i].lampPulse(T.each[i]); d1.look(T.each[i] - 2, dx * 0.7, dy, 5); });
S.cam.move(CUE.b07 - 30, CUE.b07, CM.C);
const q = S.text({text: "？", x: G.Q1.x, y: G.Q1.y, size: 210, weight: 900, anchor: "center", parent: W1, z: 12}).in(CUE.b07, "oversize");
GA4.wobble(S, q.el, CUE.b07);
d1.lean(CUE.b07 + 4, 8, 10).look(CUE.b07 + 4, 3, -9, 6);
q.out(CUE.b08 - 14, "top", {dist: 900});

// b08 push to 小單 at 訂單: it looks for a way to 付款 — no line runs between any two boxes, and the boxes turn away
S.cam.move(CUE.b08 - 30, CUE.b08, CM.D);
d1.lean(T.yin, 0, 8).look(T.yin, 9, -6, 6);
[["left", 0], ["left", 2], ["away", 4], ["right", 6], ["right", 8]].forEach(([d, k], i) => BX[i].turn(CUE.b08 + k, d));
d1.look(CUE.b08 + 16, 9, -3, 5).lean(CUE.b08 + 16, 10, 8).look(CUE.b08 + 34, -9, -4, 6).lean(CUE.b08 + 34, -6, 8);
d1.pose(CUE.b08 + 50, "waiting").look(CUE.b08 + 50, 0, 0, 6).lean(CUE.b08 + 50, 0, 8);

// b09 the title card rises from its line and holds through the pad; as soon as it covers the frame the picture under it
// becomes S02's opening;
// in the last frames the card closes onto its line, which is S02's line through 訂單
const TC = S.titleCard(TITLE).in(CUE.b09);
S.cam.cut(T.under, G.CAM2.C0);
d1.hide(T.under);
TC.out(S.dur - 1, {dur: 4});
"""


def js(sc):
    import geo4
    return ("const T = " + json.dumps(timing(sc)) + ";\nconst TITLE = " + json.dumps(geo4.TITLE, ensure_ascii=False) + ";\n") + JS


def sfx(sc):
    T = timing(sc)
    ev = [(f, "tick", f"lamp {i + 1} of 5 turns green (rising)") for i, f in enumerate(T["lamps"])]
    ev += [(f, "flap", f"name plate {n} flips down") for f, n in zip(T["names"], ["菜單", "訂單", "付款", "通知", "資料庫"])]
    ev += [(sc.cue(4), "flap", "board flaps 全部正常")]
    ev += [(T["press"] - 30, "whoosh", "camera eases to the phone"),
           (T["press"], "tap", "送出訂單 pressed (ring)"),
           (T["out"] + 8, "step", "小單 slips out of the phone and runs to 訂單, laying its line"),
           (T["arr"], "pop", "小單 arrives at the 訂單 box"),
           (sc.cue(6), "strike", "訂單失敗 on the phone (failure tone; bed drops out)"),
           (T["fail"][1], "flap", "board flaps 訂單失敗 tile by tile")]
    ev += [(sc.cue(7) - 30, "whoosh", "pull back to boxes and phone"),
           (sc.cue(7), "pop", "？ lands over the boxes"),
           (sc.cue(8) - 30, "whoosh", "push to 小單 at the 訂單 box"),
           (sc.cue(8), "slide", "the five boxes turn away from each other"),
           (sc.cue(9) - 10, "whoosh", "title card rises from its line (bed returns)"),
           (sc.cue(9) + 12, "flap", "title characters flip down"),
           (sc.dur - 5, "whoosh", "title card closes onto its line (S02's line)")]
    return ev
