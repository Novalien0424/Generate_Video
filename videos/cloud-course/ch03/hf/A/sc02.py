"""S02 程式要的不只是程式 (966 f): the rack's shelf close up, the program's three needs, 相依套件 / Dependency, the laptop
that has them all, the rack that misses one, then the tea counter. Its last frame is S03's first (shared builders in grpA.js)."""
import json
import math

from geo_a import S2, TITLE, js

W2 = {"diu": "丟一個", "neng": "就能跑", "tao": "套件", "gongju": "工具", "xiang": "相依套件", "dep": "dependency",
      "ban": "版本也都對", "shao": "少了一個", "cha": "茶不夠", "zhen": "珍珠奶茶", "zhen2": "珍珠、", "tang": "糖、",
      "beizi": "杯子", "yi": "一點點"}
TEXTS = {"plate": "正式環境", "chip": "Python 3.12", "chips": ["Python 3.12", "Python 3.9"], "labs": ["套件 ×14", "系統工具"]}
TEA = ["茶", "珍珠", "糖", "杯子"]


def char_frames(sc, text):
    i = sc.text.find(text)
    assert i >= 0, text
    return [int(math.floor(sc.times[i + k] * 30 + 1e-6)) for k in range(len(text))]


def words(sc):
    w = {k: sc.word(v) for k, v in W2.items()}
    w["depEnd"] = char_frames(sc, "dependency")[-1]
    w["ticks"] = char_frames(sc, "上剛好")
    w["run"] = sc.word("都有")
    return w


def head(sc):
    return (js("GEO", S2) + js("TITLE", TITLE) + js("TX", TEXTS) + js("TEA", TEA) + "const W = " + json.dumps(words(sc)) + ";\n")


S02 = r"""
const LY = GEO.LY, GY = LY - 12, CAM = GEO.CAM, SH = GEO.SH;
S.cam.cut(0, CAM.C2a);
const NET = S.future(GEO.NET);
const OLB = GA.bar(S, S.world, -200, 2520, LY);   // runs past both edges in every S02 framing
const dan = S.dan({x: GEO.DAN.x - 380, y: GY, h: GEO.DAN.h, seed: 32});
// frame 0 = S01's last frame: the title card's line alone on the canvas. The line contracts into the rack's shelf plank
// while the map comes in around it (network and order line by mask, the rack down from the plank, 小單 walking in)
const sh = GA.shelf(S, GEO, TX);
const k = CAM.C2a.z, PX = (SH.plank.x - CAM.C2a.cx) * k + 960, PY = (sh.pt - CAM.C2a.cy) * k + 540;
const bar = Bobo.mk("i", "bb-abs", S.under, {left: "-40px", top: "438px", width: "2000px", height: "24px", background: "#FF6B3D", borderRadius: "12px", border: "0px solid #111827", boxSizing: "border-box"});
bar.setAttribute("data-layout-allow-overflow", "");
S.tween(bar, 1, 14, {left: -40, top: 438, width: 2000, height: 24}, {left: PX, top: PY, width: SH.plank.w * k, height: 18 * k}, "power3.inOut");
S.tween(bar, 8, 14, {backgroundColor: "#FF6B3D", borderWidth: 0}, {backgroundColor: "#C9A27E", borderWidth: 3 * k}, "power1.inOut");
S.set(bar, 15, {opacity: 0}); S.init(sh.plank, {opacity: 0}); S.set(sh.plank, 15, {opacity: 1});
Bobo.arrive(S, NET.el, 18, "mask", {dur: 16}); Bobo.arrive(S, OLB, 12, "mask", {dur: 12});
dan.walk(6, CUE.b01 - 2, {x: GEO.DAN.x, y: GY});
sh.rack.in(26, "maskDown", {dur: 10}); S.init(sh.plate.post, {opacity: 0}); S.set(sh.plate.post, 27, {opacity: 1}); Bobo.arrive(S, sh.plate.wrap, 34, "flip");
sh.belt.in(22, "drop", {dist: 120});
[sh.chip, sh.blocks, sh.blab, sh.tool, sh.tlab].forEach((h) => h.hide());
sh.lots.forEach((L) => L.hide());
S.cam.move(22, CUE.b06 - 34, {zMul: 1.025}, {ease: "sine"});

// b01 the lone slip is tossed onto the shelf and lies there, its belt still
const sl = sh.slip;
sl.place(0, {x: 560, y: 470}); sl.hop(10, CUE.b01, {x: SH.slipX, y: sh.beltY}, {peak: 190}); sl.fall(CUE.b01 + 9);
sl.bump(W.neng + 6, {a: 0.08});
dan.look(CUE.b01 - 12, 9, -6, 8).pose(CUE.b01 + 10, "curious");

// b02 three empty outlines draw around it; b03-b05 they fill: Python 3.12, the packages, the system tools
sh.lots.forEach((L, i) => { L.show(CUE.b02 - 12 + 6 * i); L.draw(CUE.b02 + 6 * i); });
dan.look(CUE.b02, 9, -9, 8);
const tag = S.termTag({z: 50}); tag.in(CUE.b03);                                          // Python is a real name: the tag comes in with it
sh.chip.in(CUE.b03, "flip");
sh.blocks.show(); sh.blocks.stack(CUE.b04, W.tao - 10); sh.blab.in(W.tao, "mask");
sh.tool.in(CUE.b05, "drop", {dist: 160}); sh.tlab.in(W.gongju, "mask");
dan.pose(CUE.b03 + 4, "neutral").look(CUE.b04, 9, -7, 8).look(CUE.b05, 10, -6, 8);

// b06 研發叫相依套件 (the tag is already up): one bracket gathers the three; its sign lands 相依套件, then Dependency types on as it is spoken
const BR = SH.bracket, bk = S.bracket({x0: BR.x0, x1: BR.x1, y: BR.y, side: "above", parent: sh.g, z: 7}); bk.draw(CUE.b06);
const sg = S.termSign({zh: "相依套件", en: "Dependency", enSize: 48, x: (BR.x0 + BR.x1) / 2, y: bk.tip.y, size: 56, state: "blank", anchor: "bottom", parent: sh.g, z: 8});   // en 48: >= 45 px in the wide framing
sg.in(CUE.b06 + 4, "flip").flip(W.xiang, "one").second(W.depEnd, {step: (W.depEnd - W.dep) / 9});
S.cam.move(CUE.b06 - 30, CUE.b06, CAM.C2b, {ease: "inOut2"});
dan.pose(CUE.b06, "curious").lean(CUE.b06, 4, 10).look(CUE.b06, 8, -10, 8);

// b07 筆電上剛好都有: the laptop at left (from the left edge) with all three, three small ticks, its slip runs
const LP = GEO.LAP, lp = S.laptop({x: LP.x, y: GY, w: LP.w, z: 4});
const DECK = GY - 26 * lp.k;
const lb = S.treadmill({x: LP.belt, y: DECK + 20, w: 150, post: false, legs: false, z: 5});
const ls = S.progSlip({x: LP.belt, y: lb.beltY(0) + 2, h: 110, z: 7});
const lc = S.flapPlate({x: LP.chip, y: DECK - 40, text: TX.chip, size: SH.chipSize, kind: "w", z: 7});
const lk = S.blocks({x: LP.blocks, y: DECK, b: 28, z: 7}), lt = S.toolbox({x: LP.tool, y: DECK, w: 84, z: 7});
[lp, lb, ls, lc, lk, lt].forEach((h) => h.in(CUE.b07, "left", {dist: 1100}));
[LP.chip, LP.blocks, LP.tool].forEach((x, i) => S.tick({x, y: DECK - 142, size: 56, z: 8}).draw(W.ticks[i]));
lb.run(W.run); ls.run(W.run);
lc.pulse(W.ban + 4);
S.cam.move(CUE.b07 - 28, CUE.b07, CAM.W2, {ease: "inOut2"});
dan.pose(CUE.b07 - 10, "neutral").lean(CUE.b07 - 10, 0, 8).look(CUE.b07 - 12, -9, -3, 8).pose(W.run, "happy");
dan.hop(W.run + 4, W.run + 16, {x: GEO.DAN.x, y: GY}, {peak: 34}).look(W.ban, -9, 0, 6);
S.cam.move(CUE.b07 + 4, CUE.b08 - 4, {cy: CAM.W2.cy + 16}, {ease: "sine"});              // a slow drift while the laptop runs (no zoom: Dependency stays >= 44 px)

// b08 可能少了一個: on the rack the toolbox drops out: its slot stays, a dashed outline with a red 缺
sh.tool.out(CUE.b08 + 8, "bottom", {dist: 700}); sh.tlab.out(CUE.b08 + 8, "mask");
const que = S.text({text: "缺", x: SH.slots[2], y: sh.pt - SH.slotH / 2 - 4, size: 84, weight: 900, color: "red", anchor: "center", parent: sh.g, z: 8});
que.in(W.shao, "oversize");
dan.pose(CUE.b08 + 6, "alarmed").look(CUE.b08 + 4, 10, -4, 6).lean(CUE.b08 + 4, -4, 6);

// b09 版本差了一點點: the rack's chip flaps to Python 3.9 on yellow; its slip does not run; the tag leaves
sh.chip.flap(CUE.b09, TX.chips[1], {kind: "hl"});
sl.bump(W.yi, {a: 0.07});
dan.pose(CUE.b09 + 6, "waiting");
tag.out(CUE.b10 - 18);

// b10 一杯珍珠奶茶: the rack picture turns into the counter; push to the counter; the cup's four needs land on their words
const ct = GA.counterG(S, GEO, {texts: TEA});
GA.turnOut(S, sh.g, CUE.b10 - 6); GA.turnIn(S, ct.g, CUE.b10, 6);
ct.needs.forEach((e) => S.init(e, {opacity: 0})); ct.chips.forEach((c) => c.hide());
ct.lot.hide(); S.init([ct.grey], {opacity: 0});
ct.drink.style.transformOrigin = "50% 100%"; Bobo.arrive(S, ct.drink, W.zhen, "oversize", {from: 1.4});
[W.cha, W.zhen2, W.tang, W.beizi].forEach((f, i) => { Bobo.arrive(S, ct.needs[i], f, "drop", {dist: 160}); ct.chips[i].in(f + 4, "flip"); });
S.cam.move(CUE.b10 - 16, CUE.b10 + 14, CAM.CC, {ease: "inOut2"});
dan.pose(CUE.b10, "neutral").look(CUE.b10, 9, -6, 8);
[W.cha, W.zhen2, W.tang, W.beizi].forEach((f, i) => dan.look(f - 2, 4 + 2 * i, -7, 6));

// b11 少一樣: the pearls are taken away (to the top edge); their spot stays a dotted outline
Bobo.leave(S, ct.needs[1], CUE.b11, "top", {dist: 900});
ct.lot.show(CUE.b11); ct.lot.draw(CUE.b11 + 10);
dan.pose(CUE.b11, "alarmed").look(CUE.b11 - 4, 4, -10, 6);

// b12 做不出同一杯: the cup comes out wrong, grey with a red strike (hard hit); 小單 winces (PEAK playful); hold
S.set(ct.drink, CUE.b12, {opacity: 0}); S.set(ct.grey, CUE.b12, {opacity: 1}); ct.strike.hit(CUE.b12);
S.cam.shake(CUE.b12, {amp: 8, dur: 10});
dan.pose(CUE.b12, "squeezed").lean(CUE.b12, -6, 6).look(CUE.b12, -3, 0, 4);
// (S03's transition_in) in the pad's last frames the counter turns back into a shelf with the slip and its three needs
// (the plank alone on its brackets: the rack and its 正式環境 plate return only in S03's map shot)
const sh2 = GA.shelf(S, GEO, Object.assign({alone: true}, TX)); sh2.slip.fall(-20);   // the program and its needs on a plain shelf: not the 正式環境 rack
GA.turnOut(S, ct.g, S.dur - 8); GA.turnIn(S, sh2.g, S.dur - 2, 6); S.set(sh2.g, S.dur - 1, {clearProps: "transform"});   // ends flat (2D), as S03 starts
dan.pose(S.dur - 16, "curious").lean(S.dur - 16, 0, 8).look(S.dur - 16, 6, -6, 8);
"""


def sfx2(sc):
    w = words(sc)
    c = sc.cue
    return [(8, "slide", "the title line contracts into the rack's shelf plank"),
            (12, "step", "小單 walks in"),
            (c(1), "pop", "the slip lands on the shelf"),
            (c(1) + 9, "step", "the slip falls flat (belt still)"),
            (c(2), "tick", "three dotted outlines draw"),
            (c(3), "pop", "need 1: Python 3.12"),
            (c(4), "pop", "need 2: package blocks stack"),
            (c(5), "pop", "need 3: toolbox"),
            (c(3) - 8, "slide", "研發術語 tag slides in with the language chip"), (c(6), "tick", "the bracket draws"),
            (w["xiang"], "flap", "sign 相依套件 flips down"),
            (w["dep"], "write", "Dependency types on"),
            (c(7), "slide", "the laptop slides in with its set"),
            (w["ticks"][0], "tick", "tick 1 on the laptop"), (w["ticks"][1], "tick", "tick 2"), (w["ticks"][2], "tick", "tick 3"),
            (c(8) + 2, "whoosh", "the toolbox drops out of the rack's shelf"),
            (w["shao"], "delay", "red 缺 (low tone on the missing one)"),
            (c(9), "flap", "chip flaps to Python 3.9 on yellow"),
            (c(10) - 10, "whoosh", "the rack turns into the counter; push in"),
            (w["zhen"], "pop", "the full pearl milk tea"),
            (w["cha"], "pop", "茶"), (w["zhen2"], "pop", "珍珠"), (w["tang"], "pop", "糖"), (w["beizi"], "pop", "杯子"),
            (c(11) - 5, "whoosh", "the pearls leave to the top edge"),
            (c(12), "strike", "the cup comes out grey, struck"),
            (sc.dur - 10, "whoosh", "the counter turns back into the shelf")]
