"""S01 在我電腦上可以跑 (842 f; the last 2.2 s are the pad: the title card holds)."""
import json
import math

from geo_a import S1, TITLE, js

W1 = {"zhou": "週一", "zao": "早上", "shang": "上，", "tong": "通知", "xin": "新版本", "ban": "版本",
      "yan": "研發在", "bi": "筆電", "dian": "電上", "ce": "測過", "guo": "過了", "qie": "一切", "zheng": "正常",
      "keshi": "可是", "fang": "放到", "zs": "正式的", "ji": "機器上", "qi": "啟動", "dong": "動就", "shi": "失敗", "bai": "敗",
      "ding": "盯著", "naju": "那句", "mei": "每個", "tong1": "同一份", "fen": "份程", "cheng": "程式，", "wei": "為什麼",
      "huan": "換一台", "jiqi": "機器就", "bu": "不行", "zhe": "這一集"}
QUOTE = "在我電腦上明明可以跑啊。"


def char_frames(sc, text):
    i = sc.text.find(text)
    assert i >= 0, text
    return [int(math.floor(sc.times[i + k] * 30 + 1e-6)) for k in range(len(text))]


def words(sc):
    out = {}
    for k, v in W1.items():
        out[k] = sc.word(*v) if isinstance(v, tuple) else sc.word(v)
    out["yi"] = out["zhou"] + 3
    return out


def head(sc):
    return (js("GEO", S1) + js("TITLE", TITLE) + "const W = " + json.dumps(words(sc)) + ";\n" +
            "const QT = " + json.dumps(char_frames(sc, QUOTE)) + ", QUOTE = " + json.dumps(QUOTE, ensure_ascii=False) + ";\n")


S01 = r"""
const LY = GEO.LY, GY = LY - 12, CAM = GEO.CAM;
S.cam.cut(0, CAM.C0);
S.future(GEO.NET);
const OL = S.line({pts: [[-500, LY], [2600, LY]], z: 2}); OL.full(0);
// frame 0: the board (idle), the 通知 station with its bell on the line, 小單 beside it
const ST = S.station({kind: "bell", name: "通知服務", x: GEO.ST.x, y: LY, sign: 56, pic: {w: GEO.ST.picW}, z: 5}).show();
const bd = S.board(Object.assign({idle: ["Vortex 茶鋪"], z: 6}, GEO.BOARD));
const dan = S.dan({x: GEO.DAN.x, y: GY, h: GEO.DAN.h, seed: 31});
dan.look(6, 3, -9, 8);                                          // looks up as the board starts to flap
S.cam.move(2, 98, {zMul: 1.02}, {ease: "sine"});

// b01 the board flaps to 週一 09:00 (週 一 on their spoken characters, the time cascades through 早上)
bd.flip(W.zhou, ["週一 09:00"], {hl: [[0, 3], [0, 4], [0, 5], [0, 6], [0, 7]], at: [W.zhou, W.yi, W.yi + 2, W.zao, W.zao + 2, W.zao + 4, W.zao + 7, W.zao + 10]});
// the program slip, tagged 新版本, rides in from the left edge and stops at the station
const sl = S.progSlip({x: 300, y: GY, h: GEO.SLIP_H, z: 7});
sl.ride(W.tong - 10, W.xin, OL, 300 + 500, 872 + 500);
const fol = Bobo.mk("div", "bb-abs", S.world, {zIndex: "8"});
const tg = S.tag({text: "新版本", x: 0, y: 0, size: 40, parent: fol, len: 40});
tg.in(W.ban, "swing", {dur: 14});
GA.follow(S, fol, (f) => sl.pt(sl.w * 0.24, sl.h * 0.16, f));
dan.look(W.tong - 6, -9, 0, 8).pose(W.xin, "curious").lean(W.xin, -4, 8);
S.init(ST.pic, {transformOrigin: "50% 100%"});
[0, 3, 6, 9].forEach((d, i) => S.tween(ST.pic, W.tong + d, W.tong + d + 3, {rotation: i % 2 ? 1.6 : -1.6}, {rotation: i === 3 ? 0 : (i % 2 ? -1.6 : 1.6)}, "sine.inOut"));   // the bell rings on 通知

// b02 the camera goes to the laptop; it slides in from the left edge and opens; the slip hops onto it and runs
S.cam.move(W.shang + 64, CUE.b02, CAM.C1, {ease: "inOut2"});
const lp = S.laptop({x: GEO.LAP.x, y: GY, w: GEO.LAP.w, z: 4});
const DECK = GY - 26 * lp.k;
const belt = S.treadmill({x: GEO.BELT.x, y: DECK + 20, w: GEO.BELT.w, post: false, legs: false, z: 5});
const BELTY = belt.beltY(0) + 2;
S.init(lp.lidEl, {scaleY: 0.06});
lp.in(CUE.b02, "left", {dist: 900}); belt.in(CUE.b02, "left", {dist: 900});
lp.open(W.bi);
sl.hop(W.bi + 2, W.ce, {x: GEO.BELT.x, y: BELTY}, {peak: 170});
belt.run(W.guo); sl.run(W.guo, W.keshi + 4);
dan.pose(CUE.b02 - 20, "neutral").look(CUE.b02 - 14, -9, -2, 8).lean(W.bi, -6, 10);

// b03 一切正常: a green tick and 可以跑 on the laptop; 小單 is pleased
lp.mark(CUE.b03, "tick"); lp.text(W.zheng, "可以跑", {size: 52});
dan.pose(CUE.b03 + 2, "happy").lean(CUE.b03, 0, 8).hop(CUE.b03 + 4, CUE.b03 + 16, {x: GEO.DAN.x, y: GY}, {peak: 26});

// b04 the slip leaves the laptop and rides the line to the rack (正式環境), which rises on the line; the camera follows
const RK = GEO.RACK, PK = GEO.PLANK;
const rk = S.rack({x: RK.x, y: GY, w: RK.w, h: RK.h, z: 4});
const RTOP = GY - RK.h - 14 + 2;
const pk = GA.plank(S, S.world, PK.x, RTOP - 16, PK.w, 5);
const rp = GA.plate(S, S.world, "正式環境", RK.x, LY + 54, LY + 12, 56, 5);
rk.in(W.zs - 4, "maskUp", {dur: 12}); Bobo.arrive(S, pk, W.zs - 2, "mask", {dur: 10});
S.init(rp.post, {opacity: 0}); S.set(rp.post, W.zs + 2, {opacity: 1}); Bobo.arrive(S, rp.wrap, W.zs + 9, "flip", {dur: 9});
belt.stop(W.keshi + 4);
sl.hop(W.keshi + 5, W.fang, {x: GEO.RIDE[0], y: GY}, {peak: 60});
sl.ride(W.fang + 1, W.ji, OL, GEO.RIDE[0] + 500, GEO.RIDE[1] + 500);
sl.hop(W.ji + 1, W.ji + 13, {x: GEO.RIDE[2], y: RTOP - 16}, {peak: 120});
S.cam.move(W.keshi + 2, W.ji - 4, CAM.C2, {ease: "inOut2", blur: true});
dan.pose(W.keshi, "curious").look(W.keshi, 9, 0, 8).lean(W.keshi, 5, 10);

// b05 啟動就失敗: hard hit; red strike on the rack, the slip falls flat, the board flaps 啟動失敗, 小單 alarmed
rk.fail(CUE.b05);
sl.fall(W.dong + 7, {dir: 1});
bd.flip(CUE.b05, ["啟動失敗"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], at: [W.qi, W.qi + 2, W.shi, W.bai, W.qi + 4, W.qi + 6, W.qi + 8, W.qi + 10]});
dan.pose(CUE.b05, "alarmed").lean(CUE.b05, -8, 5).look(CUE.b05, 8, -4, 4);
S.cam.punch(CUE.b05, {z: 1.035, dur: 5});

// b06 研發盯著螢幕: a speech mark tagged 研發 drops in over the laptop with three dots; the camera pulls back
const SP = GEO.SPEECH;
const sp = GA.speech2(S, {lines: SP.lines, x: SP.x, y: SP.y, size: SP.size, tailAt: SP.tail, len: SP.len, z: 9});   // the episode's line: two lines, 58 px world = 67 px on screen
S.chip({text: "研發", kind: "ink", size: 48, parent: sp.el, x: -28, y: -60, z: 3});
sp.in(CUE.b06, "top", {dist: 800});
sp.chars.forEach((c, i) => { S.init(c, {opacity: 0}); S.set(c, QT[i], {opacity: 1}); });   // each character on its spoken frame
GA.dots(S, sp.box, sp.w / 2, sp.h / 2 - 4, 13, CUE.b06 - 14, QT[0]);
S.cam.move(CUE.b06 - 22, CUE.b06 + 8, CAM.C3, {ease: "inOut2"});
dan.pose(CUE.b06 - 4, "curious").look(CUE.b06 - 4, -9, -5, 10);
dan.walk(CUE.b06 + 6, CUE.b06 + 44, {x: GEO.DAN.x2, y: GY}).lean(CUE.b06 + 46, -6, 12);   // 小單 goes over to look at the laptop
dan.look(W.naju, -4, -2, 10).blink(W.mei + 4);
S.cam.move(CUE.b06 + 12, CUE.b08 - 6, {cx: CAM.C3.cx - 15}, {ease: "sine"});              // a slow drift while the dots wait
S.cam.move(CUE.b08 - 4, CUE.b09 - 12, {cx: CAM.C3.cx - 30}, {ease: "sine"});

// b07 the mark fills, each character on its spoken frame (typed above); PEAK playful: 小單 gives the camera a knowing look
dan.pose(QT[5], "waiting").lean(QT[5], 3, 8).look(QT[5], 0, 2, 6);

// b08 同一份程式: the same slip twice (laptop: running, tick; rack: fallen, cross), a ？ between them (PEAK curious)
sp.out(CUE.b08 - 4, "top", {dist: 800});
const Q = GEO.Q;
const q = S.text({text: "？", x: Q.x, y: Q.y, size: Q.size, weight: 900, anchor: "center", z: 9});
q.in(CUE.b08, "oversize");
[[0, -7], [9, 6], [18, -5], [27, 4], [36, 0]].forEach((r, i, a) => { if (i) S.tween(q.el, CUE.b08 + a[i - 1][0], CUE.b08 + r[0], {rotation: a[i - 1][1], transformOrigin: "50% 90%"}, {rotation: r[1]}, "sine"); });
[0, 1, 2, 3].forEach((i) => S.tween(q.el, CUE.b08 + 38 + 22 * i, CUE.b08 + 60 + 22 * i, {y: i % 2 ? -10 : 0}, {y: i % 2 ? 0 : -10}, "sine.inOut"));   // it floats while the question is asked
const sl2 = S.progSlip({x: GEO.BELT.x, y: BELTY, h: GEO.SLIP_H, z: 7, hidden: true});
sl2.in(W.fen, "drop", {dist: 180}); sl2.run(W.fen + 2); belt.run(W.fen);
lp.mark(W.fen, "tick");
rk.mark(W.cheng, "cross");
dan.pose(CUE.b08, "curious").lean(CUE.b08, -2, 10).look(CUE.b08, 8, -9, 8);
dan.look(W.huan, -9, -3, 8).look(W.jiqi, 9, -3, 8).look(W.bu + 8, 0, -8, 8);

// b09 the title card rises from its line and holds through the pad; under it the map is cleared, and in the pad's last
//     6 frames the card closes onto its line: S01's last frame is that line alone on the canvas, S02's first frame
const TC = S.titleCard(TITLE).in(CUE.b09);
S.set([S.world, S.top], CUE.b09, {opacity: 0});
TC.out(S.dur - 1, {dur: 6});
const eb = Bobo.mk("i", "bb-abs", S.under, {left: "-40px", top: (TITLE.lineY - 12) + "px", width: "2000px", height: "24px", background: "#FF6B3D", borderRadius: "12px"});
eb.setAttribute("data-layout-allow-overflow", ""); S.init(eb, {opacity: 0}); S.set(eb, S.dur - 1, {opacity: 1});
"""


def sfx1(sc):
    w = words(sc)
    c = sc.cue
    ev = [(w["zhou"], "flap", "board flaps: 週"), (w["yi"], "flap", "board flaps: 一"), (w["zao"], "flap", "board time cascades 09:00"),
          (w["tong"] - 10, "slide", "the program slip rides in from the left edge"),
          (w["ban"], "pop", "tag 新版本 swings in on the slip"),
          (c(2), "slide", "the laptop slides in from the left edge"),
          (w["bi"], "tap", "the laptop lid opens"),
          (w["ce"], "step", "the slip hops onto the laptop; its belt starts"),
          (c(3), "tick", "green tick on the laptop"),
          (w["zheng"], "chime", "可以跑 on the laptop"),
          (w["keshi"] + 5, "step", "the slip hops off the laptop onto the line"),
          (w["zs"] - 4, "slide", "the rack 正式環境 rises on the line"),
          (w["zs"] + 9, "flap", "plate 正式環境 flips down"),
          (w["ji"] + 13, "step", "the slip lands on the rack's shelf"),
          (c(5), "strike", "red strike on the rack (dull; bed drops out)"),
          (w["shi"], "flap", "board flaps 啟動失敗"),
          (c(6) - 22, "whoosh", "camera pulls back to laptop and rack"),
          (c(6), "pop", "speech mark tagged 研發 drops in with three dots"),
          (c(7), "write", "the quote types on, character by character"),
          (c(8), "pop", "？ lands between the machines"),
          (w["fen"], "tick", "the same slip runs again on the laptop: tick redrawn"),
          (w["cheng"], "delay", "cross on the rack"),
          (c(9) - 10, "whoosh", "title card rises from its line (bed enters)"),
          (c(9) + 12, "flap", "title characters flip down"),
          (sc.dur - 7, "whoosh", "title card closes onto its line")]
    return ev
