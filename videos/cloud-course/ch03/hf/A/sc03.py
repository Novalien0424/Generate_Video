"""S03 映像檔：整份封起來 (944 f): the counter turns back into the shelf; 小單 pulls an open crate onto the line; everything goes
in, it is sealed (映像檔 / Image), compared with a tea kit, locked; copies open the same on the laptop and the 正式環境 rack
(S01's puzzle answered); the recipe sheet (Dockerfile) and the press (Build). Last frame: the press, its sign, the new crate."""
import json
import math

from geo_a import S3, js
from sc02 import TEXTS, TEA

W3 = {"jie": "解法", "bu": "不要再", "cheng": "程式和", "xu": "需要的", "suo": "所有", "dong": "東西", "yici": "一次",
      "feng": "封成", "yibao": "一包。", "ying": "映像檔，", "img": "image", "ni": "你可以", "cha": "茶葉", "zhen": "珍珠、糖",
      "tang": "糖，", "zuo": "作法", "fh": "封好之後", "kai": "開都", "dou": "都是", "shi": "是同", "tong": "同一份",
      "zen": "怎麼封", "docker": "Dockerfile", "zhao": "照著", "ba": "把映像檔做", "yan": "研發說", "build": "build"}
RECIPE = ["1 基底：Python 3.12", "2 加入：套件", "3 加入：程式", "4 啟動指令"]


def char_frames(sc, text):
    i = sc.text.find(text)
    assert i >= 0, text
    return [int(math.floor(sc.times[i + k] * 30 + 1e-6)) for k in range(len(text))]


def words(sc):
    w = {k: sc.word(v) for k, v in W3.items()}
    w["imgEnd"] = char_frames(sc, "image")[-1]
    return w


def head(sc):
    return (js("GEO", S3) + js("TX", TEXTS) + js("TEA", TEA) + js("RECIPE", RECIPE) + "const W = " + json.dumps(words(sc)) + ";\n")


S03 = r"""
const LY = GEO.LY, GY = LY - 12, CAM = GEO.CAM, SH = GEO.SH;
S.cam.cut(0, CAM.CC);
S.future(GEO.NET); S.future(GEO.NETL);
GA.bar(S, S.world, -1100, 2600, LY);
const dan = S.dan({x: GEO.DAN.x, y: GY, h: GEO.DAN.h, seed: 33, pose: "curious"});
dan.look(-1, 6, -6, 1);
// frame 0 = S02's last frame: the shelf with the slip (lying) and its three needs, just turned back from the counter
const sh = GA.shelf(S, GEO, Object.assign({alone: true}, TX));   // = S02's last frame: the shelf alone, no rack, no plate
sh.slip.fall(-20);
const BD = S.board(Object.assign({idle: ["Vortex 茶鋪"], z: 6}, GEO.BOARD));
BD.flip(1, ["啟動失敗"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], stagger: 0});   // as S01 left it (off camera until the pull-back)

// b01 解法很直接: 小單 brightens, runs off left and comes back pulling an open crate onto the line
const CR = GEO.CRATE;
const cr = S.crate({x: CR.x - 900, y: GY, w: CR.w, open: true, contents: ["slip", {kind: "chip", text: TX.chip}, "blocks", "toolbox"], z: 6});
dan.pose(CUE.b01, "happy").lean(CUE.b01, 0, 6).hop(CUE.b01 + 2, CUE.b01 + 14, {x: GEO.DAN.x, y: GY}, {peak: 40});
dan.walk(CUE.b01 + 18, W.bu - 6, {x: -300, y: GY});
dan.walk(W.bu - 2, W.cheng - 18, {x: CR.x + 240, y: GY});
cr.follow(W.bu - 2, W.cheng - 18, dan, {dx: -240});
GA.rope(S, cr, 120 * CR.w / 200, -150, dan, -42, -84, W.bu - 2, W.cheng - 12);
S.cam.move(CUE.b01 + 6, W.bu + 4, CAM.F1, {ease: "inOut2"});

// b02 一次封成一包: the slip, Python 3.12, the packages and the toolbox fly in one by one; the lid snaps; the seal band wraps it
[[sh.slip, W.cheng], [sh.chip, W.xu], [sh.blocks, W.suo], [sh.tool, W.dong]].forEach(([h, f], i) => cr.take(f, h, i, {dur: 20, arc: 240}));
sh.lots[0].out(W.xu - 16, "mask"); sh.lots[1].out(W.suo - 16, "mask"); sh.blab.out(W.suo - 16, "mask"); sh.lots[2].out(W.dong - 16, "mask"); sh.tlab.out(W.dong - 16, "mask");
cr.close(W.feng); cr.seal(W.yibao);
dan.look(W.cheng - 24, 10, -6, 8).look(W.feng, -10, -4, 8).pose(W.yibao + 2, "happy");
S.cam.move(W.yici - 8, W.feng + 16, CAM.PF1, {ease: "inOut2"});
S.set(sh.g, CUE.b03 - 4, {opacity: 0});                                    // off camera now: the map takes its place

// b03-b04 the tag slides in; the crate's station sign lands 映像檔, then takes Image as it is spoken
const tag = S.termTag({z: 50}); tag.in(CUE.b03);
const sg = S.termSign({zh: "映像檔", en: "Image", x: CR.x, y: LY + 54, size: 72, state: "one", anchor: "top", z: 7});   // 72: Image stays >= 40 px at the map pull-back
const post = Bobo.mk("i", "bb-post", S.world, {left: (CR.x - 1.5) + "px", top: (LY + 12) + "px", height: "42px", zIndex: "7"});
S.init(post, {opacity: 0}); S.set(post, W.ying - 8, {opacity: 1});
sg.in(W.ying, "flip").second(W.imgEnd, {step: 3});
dan.look(CUE.b03, -6, 6, 8);

// b05 一份封好的材料包: the sealed tea kit slides in beside it from the right edge; its window's contents answer their words
const PO = GEO.POUCH, po = GA.thing(S, S.world, GA.pouch(), PO.x, GY, PO.w, PO.h, 6);
Bobo.arrive(S, po, CUE.b05, "right", {dist: 1100});
S.cam.move(CUE.b05 - 22, CUE.b05 + 4, CAM.PF1b, {ease: "inOut2"});
dan.look(CUE.b05 - 6, 9, -4, 8).pose(W.cha, "curious");
// everything in one kit, in action: on 茶葉, 珍珠, 糖 and 作法 each item lifts out of the window, shows itself large over the
// pouch, and drops back in as the next comes up (the recipe card last, held through 都在裡面); 小單 follows each with its eyes
const WIN = (dx, dy) => ({x: PO.x + dx, y: GY - 4 + dy});
const KIT = [["tea", ".pp-tea", WIN(-48, -113), {x: PO.x - 92, y: 612}, W.cha],
  ["pearls", ".pp-pearls", WIN(4, -88), {x: PO.x + 92, y: 612}, W.zhen],
  ["sugar", ".pp-sugar", WIN(57, -93), {x: PO.x - 92, y: 612}, W.tang],
  ["card", ".pp-card", WIN(24, -160), {x: PO.x, y: 606}, W.zuo]];
KIT.forEach(([k, c, win, spot, f], i) => {
  const fIn = i < 3 ? KIT[i + 1][4] - 8 : W.fh - 12;
  GA.kitItem(S, S.world, k, spot, win, f, fIn, po.querySelector(c), 9);
  dan.look(f - 6, spot.x > PO.x ? 10 : 8, -10, 6);
});
dan.lean(W.cha - 6, 4, 10).lean(W.fh - 10, 0, 8).pose(W.zuo + 6, "happy");
S.cam.move(CUE.b05 + 30, CUE.b06 - 14, {cx: CAM.PF1b.cx + 25, zMul: 1.03}, {ease: "sine"});   // a slow push toward the kit

// b06 內容就不再改: the padlock clicks onto the seal; a hand tries the lid, it stays shut
cr.lock(CUE.b06);
const hd = S.hand({x: CR.x + 10, y: GY - 222, size: 140, from: "top", hidden: true});
hd.show(CUE.b06 + 2); hd.reach(CUE.b06 + 2, CUE.b06 + 12, {x: CR.x + 10, y: GY - 222});
cr.tug(CUE.b06 + 28); hd.leave(CUE.b06 + 30, CUE.b07 - 4);
dan.pose(CUE.b06 - 4, "neutral").look(CUE.b06, -9, -6, 6);

// the map (S01's machines), placed while off camera
const LM = GEO.LAPM, lpm = S.laptop({x: LM.x, y: GY, w: LM.w, z: 4});
const RM = GEO.RACKM, rkm = S.rack({x: RM.x, y: GY, w: RM.w, h: RM.h, z: 4});
const RT = GY - RM.h - 14 + 2, pkm = GA.plank(S, S.world, RM.x - GEO.PLANKM.w / 2, RT - 16, GEO.PLANKM.w, 5);
const rpm = GA.plate(S, S.world, TX.plate, RM.x, LY + 54, LY + 12, 56, 5);
const MAP = [lpm.el, rkm.el, pkm, rpm.wrap, rpm.post];
S.init(MAP, {opacity: 0}); S.set(MAP, CUE.b03, {opacity: 1});

// b07 不管送到哪一台機器: pull back to the map; two copies slide out from behind the crate and travel to the laptop and the rack
Bobo.leave(S, po, CUE.b07 - 4, "right", {dist: 1100});
S.cam.move(CUE.b07 - 26, CUE.b07 + 10, CAM.M, {ease: "inOut2"});
const DK = GY - 26 * lpm.k, cps = cr.copies(CUE.b07, [{x: CR.x - 170, y: GY, s: 0.45}, {x: CR.x + 170, y: GY, s: 0.45}], {stagger: 3, dur: 12});
cps[0].moveTo(CUE.b07 + 4, CUE.b08 - 22, {x: LM.x + 150, y: GY}, {ease: "inOut2"}).hop(CUE.b08 - 21, CUE.b08 - 8, {x: LM.x + 150, y: DK}, {peak: 90});
cps[1].moveTo(CUE.b07 + 6, CUE.b08 - 20, {x: RM.x, y: GY}, {ease: "inOut2"}).hop(CUE.b08 - 19, CUE.b08 - 6, {x: RM.x, y: RT - 16}, {peak: 150});
dan.pose(CUE.b07, "curious").look(CUE.b07 + 4, -9, -4, 8).look(CUE.b07 + 26, 9, -4, 8);

// b08 打開都是同一份: both open with the same contents and run, two green ticks, the board flaps 可以跑 (PEAK confident)
cps.forEach((c) => { c.open(CUE.b08); c.runSlip(CUE.b08 + 4); });
lpm.mark(W.kai + 4, "tick"); rkm.mark(W.dou, "tick");
BD.flip(W.dou, ["可以跑"], {hl: [[0, 0], [0, 1], [0, 2]], at: [W.dou, W.shi, W.tong, W.tong + 3]});
dan.pose(W.kai, "happy").look(W.kai, 0, -6, 6).hop(W.tong, W.tong + 14, {x: CR.x + 240, y: GY}, {peak: 60});

// b09 寫在一張清單上: push to the sheet; it rolls out beside the crate, its four lines type on
S.cam.move(CUE.b09 - 26, CUE.b09, CAM.PF2, {ease: "inOut2"});
S.set(MAP.concat(cps.map((c) => c.root)), CUE.b09 - 2, {opacity: 0});
const SHT = GEO.SHEET, rc = S.recipe({x: SHT.x, y: SHT.y, w: SHT.w, lines: RECIPE, size: 40, title: "Dockerfile", titleSize: 56, z: 8});
rc.hide(); S.set(rc.el, CUE.b09 - 14, {opacity: 1}); rc.unroll(CUE.b09);   // (recipe.show() reveals the lines, not the sheet)
RECIPE.forEach((t, i) => rc.type(i, CUE.b09 + 2 + 9 * i, CUE.b09 + 8 + 9 * i));
dan.walk(CUE.b09 - 24, CUE.b09 - 4, {x: CR.x - 270, y: GY}).pose(CUE.b09 - 2, "curious").look(CUE.b09, 9, -8, 8);

// b10 叫 Dockerfile: the sheet's title plate flips down on the word
rc.title(W.docker);

// b11 研發說 build: the press comes down; the sheet goes onto its bed; the stamp lands on build; a sealed crate drops out; the tag leaves
S.cam.move(W.zhao - 4, W.zhao + 40, CAM.PF3, {ease: "inOut2"});
const PR = GEO.PRESS, pr = S.press({x: PR.x, y: GY, w: PR.w, name: "Build", z: 6});
pr.in(W.ba + 12, "top", {dist: 1000});
Bobo.arrive(S, pr.plate, W.build, "flip");
const BED = pr.bedPt(0);
rc.moveTo(W.ba + 16, W.ba + 36, {x: BED.x - SHT.w * 0.2, y: BED.y - rc.h * 0.4 - 22, s: 0.4}, {ease: "inOut2", arc: 60});
const OUT = GEO.OUT, oc = S.crate({x: 0, y: 0, w: OUT.w, sealed: true, lock: true, hidden: true, z: 7});
pr.stamp(W.build, {sheet: rc, out: oc, outTo: {x: OUT.x, y: GY}});
dan.walk(W.zhao - 4, W.zhao + 38, {x: PR.x - 330, y: GY}).pose(W.zhao + 36, "curious").look(W.ba + 16, 9, -6, 8);
dan.pose(W.build + 2, "happy").hop(W.build + 4, W.build + 16, {x: PR.x - 330, y: GY}, {peak: 40});
// the hold (S03's longer pad): no new read. 小單 trots over to the new crate and pats it twice; the tag leaves; it settles
const PAT = OUT.x + OUT.w / 2 + 92;
dan.walk(W.build + 22, W.build + 50, {x: PAT, y: GY}).look(W.build + 52, -9, 2, 6);
[[W.build + 54, W.build + 60], [W.build + 62, W.build + 68]].forEach(([a, b]) => { dan.lean(a, -12, 4).lean(b - 2, -2, 4); oc.bump(a + 4, {a: 0.07, dur: 6}); });
dan.lean(W.build + 70, 0, 5).pose(W.build + 70, "happy");
tag.out(W.build + 58);
"""


def sfx3(sc):
    w = words(sc)
    c = sc.cue
    return [(c(1) + 14, "pop", "小單 hops, brightening"),
            (c(1) + 18, "step", "小單 runs off left"),
            (w["bu"] - 2, "slide", "小單 pulls the open crate onto the line"),
            (w["cheng"], "pop", "the slip drops into the crate"), (w["xu"], "pop", "Python 3.12 drops in"),
            (w["suo"], "pop", "the packages drop in"), (w["dong"], "pop", "the toolbox drops in"),
            (w["feng"], "tap", "the lid snaps shut"), (w["yibao"], "slide", "the seal band wraps it"),
            (w["ying"], "flap", "sign 映像檔 flips down"), (w["img"], "write", "Image types on"),
            (c(5), "slide", "the tea kit slides in from the right edge"),
            (w["cha"], "pop", "tea leaves lift out of the kit's window"), (w["zhen"], "pop", "pearls lift out"),
            (w["tang"], "pop", "sugar lifts out"), (w["zuo"], "pop", "the recipe card lifts out"),
            (c(6), "stamp", "padlock clicks onto the seal"), (c(6) + 20, "tick", "the hand tries the lid; it stays shut"),
            (c(7) - 26, "whoosh", "pull back to the map"), (c(7), "slide", "two copies slide out and travel"),
            (c(8) - 6, "step", "copies land on the laptop and the rack"),
            (c(8), "confirm", "both open, the same contents run (bed: drive)"),
            (w["kai"] + 4, "tick", "tick on the laptop"), (w["dou"], "flap", "board flaps 可以跑; tick on the rack"),
            (c(9) - 26, "whoosh", "push to the recipe sheet"), (c(9), "slide", "the sheet unrolls"), (c(9) + 2, "write", "four lines type on"),
            (w["docker"], "flap", "title plate Dockerfile flips down"),
            (w["zhao"] - 4, "whoosh", "camera moves to the press"), (w["ba"] + 12, "slide", "the press comes down from the top edge"),
            (w["build"], "stamp", "the press stamps on build; sign Build"),
            (w["build"] + 8, "slide", "a sealed crate slides out"),
            (w["build"] + 22, "step", "小單 trots over to the new crate"),
            (w["build"] + 58, "tap", "小單 pats the crate"), (w["build"] + 66, "tap", "and pats it again")]


def handoff(sc):
    return {"group": "A", "last_scene": "S03", "last_frame": "the Build press (sign Build) with a new sealed, padlocked crate "
            "(no label) beside it on the order line; 小單 happy left of the press; 研發術語 tag gone",
            "next": "group B opens with a hard cut to the shelf with the sealed crate (label v1.2 from group B on)",
            "crate": {"w": S3["OUT"]["w"], "sealed": True, "lock": True, "label": None}}
