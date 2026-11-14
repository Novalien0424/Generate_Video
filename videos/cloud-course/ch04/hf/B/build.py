"""ch04 group B (S04 機密要鎖起來 · S05 容器可以丟，資料不能丟 · S06 快取; 3647 frames): writes index.html,
compositions/s04.html s05.html s06.html, assets/groupb.js (copied from groupb.js beside this file).

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch04 B

Never edit the generated HTML: change this file (or groupb.js) and rebuild. Every frame is scene-local and comes from
cues.json (CUE.bNN) or the narration's character times (W.*, via words()).

One world for the whole group, laid out left to right along the order line (y 900), absolute world px in all three
scene files, so a seam is the same picture on both sides:
  x 0-1900      S04 region A: the rack of setting cards, the three secret cards and their three doors, sign 機密 / Secret
  x 1200-3700   S04 region B: the crate on the hub (x 2500) and six blue branches to six machines (copies)
  x 4700-6500   S04 region C: the safe (x 5400) with 付款 and 菜單, the Secrets Manager tile, the file secret.txt;
                at the end of S04 the bin rolls in at x 5200, which is where S05 opens
  x 5000-8500   S05: bin, the box on its treadmill (x 5960), the drawer (x 6400), the machine outline, the board,
                the machine-room racks (x 6900-7700) with Aurora, DynamoDB, DocumentDB and the document shelf;
                S06 opens on S05's last frame and pans right
  x 9500-11900  S06: 菜單 (x 9700), the cache stop (pops at x 11330, slides to x 10010), the ledger 資料庫 (x 11700),
                the tea-shop counter with its price notes
"""
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import props  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch04", "B")
S4, S5, S6 = G.scene("S04"), G.scene("S05"), G.scene("S06")


def words(sc, table):
    """{name: text | (text, after_beat) | (text, after_beat, nth)} → scene-local frames (character times)."""
    out = {}
    for k, v in table.items():
        if isinstance(v, tuple):
            t, after, nth = (v + (0,))[:3] if len(v) == 2 else v
        else:
            t, after, nth = v, None, 0
        out[k] = sc.word(t, after=after, nth=nth)
    return out


def chars(sc, text, after=None):
    """Frame of every character of `text` (first occurrence after beat `after`)."""
    start = sc.cues[after]["char"] if after else 0
    i = sc.text.find(text, start)
    assert i >= 0, text
    return [int(sc.times[i + j] * hfkit.FPS + 1e-6) for j in range(len(text))]


def compact(js):
    """Drop comment-only lines and join (keeps each scene file far under the lint's line cap).
    Every statement ends with a semicolon; no trailing // comments."""
    return " ".join(s.strip() for s in js.splitlines() if s.strip() and not s.strip().startswith("//"))


W4 = words(S4, {"jin": "金鑰", "ping": "憑證", "yonglai": "用來", "secret": "secret", "jimi": "機密", "mi2": "機密絕對", "shei1": "誰拿到",
                "cai": "才拿得到", "erqie": "而且", "secrets": "Secrets", "huai": "還有一個", "secret2": ("secret", 13), "dongxi": "東西"})
W5 = words(S5, {"rong": "容器壞了", "diu": "丟掉", "na": "那它", "suoyi": "所以要", "fang": "放在容器自己", "duzi": "肚子",
                "chucun": "儲存卷", "volume": "volume", "xin": "新的那個", "jie": "接上", "ziliao": "資料一樣", "you": "有儲存卷",
                "suoyi2": "所以像", "ziliaoku": "資料庫這種", "yun": "雲端代管", "vortex": "Vortex", "aurora": "Aurora",
                "dynamo": "DynamoDB", "docdb": "DocumentDB", "json": "JSON"})
B13 = chars(S5, "儲存卷，不等於有備份")
W5["board"] = [B13[0], B13[1], B13[2], B13[3] + 3, B13[4], B13[5] + 2, B13[8], B13[9]]  # 儲 存 卷 · ≠ · 備 份 on their words
W6 = words(S6, {"caidan": "菜單一天", "jiuxiang": "就像", "guitai": "櫃檯", "kuaiqu": "快取", "cache": "cache", "redis": "Redis",
                "vortex": "Vortex", "redis2": ("Redis", 13, 1)})

# faint future network: the same five regions in every scene file, so a seam shows the same lines on both sides
FUTS = [
    {"x0": -700, "y0": -700, "x1": 2000, "y1": 1700, "seed": 401, "n": 20},
    {"x0": 1100, "y0": -800, "x1": 4200, "y1": 1900, "seed": 402, "n": 26},
    {"x0": 3900, "y0": -600, "x1": 6900, "y1": 1700, "seed": 403, "n": 24},
    {"x0": 6300, "y0": -600, "x1": 9300, "y1": 1700, "seed": 404, "n": 26},
    {"x0": 8800, "y0": -600, "x1": 12700, "y1": 1700, "seed": 405, "n": 30},
]


def prelude(futs, split=None):
    """The order line at y 900. split = (x_a, x_b, f0, f1): the line is drawn as three pieces and the two outer pieces
    are hidden over [f0, f1) (off camera then), so at the group's midpoint frame (which --frame-check samples) no line
    SVG spills more than 120 px past the frame; rides use the whole line's geometry (LINE)."""
    js = ("const B = Bobo, mk = B.mk; const LY = 900, GY = 888;\n"
          f"const FUT = {json.dumps(futs)}.map((q) => S.future(q));\n")
    if split:
        xa, xb, f0, f1 = split
        js += ("const LP = B.path([[-700, LY], [12800, LY]]); const LINE = {at: LP.at, sOf: LP.sOf, w: 24, L: LP.L};\n"
               f"const SEG = [[-700, {xa}], [{xa}, {xb}], [{xb}, 12800]].map((a) => S.line({{pts: [[a[0], LY], [a[1], LY]]}}).full(0));\n"
               f"GB.win(S, [SEG[0].el, SEG[2].el], [[0, {f0}], [{f1}, 99999]]);\n")
    else:
        js += "const LINE = S.line({pts: [[-700, LY], [12800, LY]]}).full(0);\n"
    return js + "const sx = (x) => LINE.sOf([x, LY]);\n"


# ====================================================================== S04 機密要鎖起來 (thoughtful, serious)
JS4 = r"""
const W = @W@;
const CAM = {A0: {cx: 680, cy: 650, z: 1.5}, A1: {cx: 925, cy: 600, z: 1.15}, A3: {cx: 1080, cy: 540, z: 0.98}, B1: {cx: 2440, cy: 690, z: 1.6}, B2: {cx: 2500, cy: 826, z: 0.8},
  B6: {cx: 3460, cy: 560, z: 1.2}, C7: {cx: 5180, cy: 720, z: 1.3}, C9: {cx: 5480, cy: 740, z: 1.5}, C11: {cx: 5480, cy: 650, z: 1.12}, C11b: {cx: 5470, cy: 640, z: 1.16}, C12: {cx: 5850, cy: 650, z: 1.08}, CT: {cx: 5640, cy: 700, z: 1.4}};
S.cam.cut(0, CAM.A0);
const tag = S.termTag({z: 50});
// ---------------------------------------------------------------- b01–b02: the rack of setting cards; three turn yellow and come forward, named
const rack = S.cardRack({x: 120, y: 420, cols: 5, rows: 3, cw: 150, ch: 96, gap: 20, z: 5});
const HL = [1, 7, 13];
rack.hl(CUE.b01 - 4, HL);
HL.forEach((i) => { const e = rack.cards[i].hlEl, band = e.querySelector("i"); e.style.background = "#FFFFFF"; band.style.background = "#FFD100"; band.style.height = "26px"; band.style.borderBottom = "3px solid #111827"; });
const NM = ["密碼", "金鑰", "憑證"], AT = [CUE.b02, W.jin, W.ping];
const SPOT = [[1290, 430, -5], [1560, 610, 4], [1290, 790, -2]];
const cards = NM.map((t, i) => {
  const c = S.setCard({x: SPOT[i][0], y: SPOT[i][1], lines: [t], size: 60, kind: "key", hidden: true, z: 8 + i});
  c.faces.w.el.querySelector("i").style.background = "#FFD100";
  const r = rack.cardRect(HL[i]), f = AT[i];
  c.place(f - 15, {x: r.x + r.w / 2, y: r.y + r.h / 2, s: r.w / c.cw, r: 0});
  c.show(f - 15);
  rack.hideCard(HL[i], f - 15);
  c.moveTo(f - 15, f, {x: SPOT[i][0], y: SPOT[i][1], s: 1, r: SPOT[i][2]}, {ease: "out3"});
  return c;
});
// ---------------------------------------------------------------- b03: what the three have in common: each opens a locked door (我有權限)
const DOOR = [[1520, 535], [1790, 715], [1520, GY]];
const doors = DOOR.map((d) => GB.bigDoor(S, {x: d[0], y: d[1], w: 120, h: 210, z: 7}));
doors.forEach((dr, i) => {
  const f = CUE.b03 + 8 * i;
  dr.in(W.yonglai + 8 + 3 * i, "maskUp", {dur: 12});
  cards[i].moveTo(f - 7, f - 1, {x: SPOT[i][0] + 20}, {ease: "out2"});
  dr.open(f);
  cards[i].moveTo(f + 4, f + 14, {x: SPOT[i][0]}, {ease: "inOut2"});
  dr.out(W.dongxi + 20, "maskUp");
});
S.cam.move(W.yonglai - 10, CUE.b03 - 8, CAM.A3);
// ---------------------------------------------------------------- b04: one sign over the three: 機密 / Secret
const brk = S.bracket({x0: 1140, x1: 1740, y: 356, side: "above", depth: 24, stem: 34, z: 7});
brk.draw(CUE.b04);
const sg = S.termSign({zh: "機密", en: "Secret", x: brk.tip.x, y: brk.tip.y, size: 64, state: "blank", anchor: "bottom", z: 9});
sg.in(CUE.b04, "drop"); sg.flip(W.secret, "two"); sg.pulse(W.jimi); sg.out(W.jimi + 21, "flip", {dur: 5});
tag.in(CUE.b04);
GB.win(S, [rack.el, brk.el, sg.el].concat(cards.map((c) => c.el)), [[0, W.mi2 + 12]]);
// ---------------------------------------------------------------- 小單
const D = S.dan({x: 1030, y: GY, h: 190, seed: 43});
D.pose(0, "curious").look(0, -8, -3).lean(0, -3, 1);
D.pose(CUE.b01, "alarmed").lean(CUE.b01, -7, 8).look(CUE.b01, -8, -7);
D.pose(CUE.b02 - 10, "curious").lean(CUE.b02 - 10, -2, 10);
D.look(CUE.b02 - 14, -7, -7).look(CUE.b02 - 4, 8, -6).lean(CUE.b02 - 4, 3, 10).look(W.jin - 6, 9, -3).look(W.ping - 6, 8, 1);
D.look(W.yonglai, 9, -2).look(CUE.b03 - 4, 9, -5).look(CUE.b03 + 12, 9, 2).blink(CUE.b03 + 30).pose(CUE.b03 + 18, "neutral");
D.look(CUE.b04 - 2, 7, -10).pose(W.secret, "neutral").blink(W.jimi + 4);
S.cam.move(CUE.b02 - 36, CUE.b02 + 2, CAM.A1, {ease: "inOut2"});
// ---------------------------------------------------------------- b05: a key drops into the open crate, struck in red; from here 小單 is uneasy
D.pose(W.jimi + 2, "curious").look(W.jimi + 2, 9, 0).lean(W.jimi + 2, 0, 8);
D.ride(W.jimi + 6, W.mi2 + 10, LINE, sx(1030), sx(2240));
S.cam.move(W.jimi + 6, W.mi2 + 6, CAM.B1, {blur: true});
const CR = S.crate({x: 2500, y: GY, w: 200, open: true, contents: ["key"], z: 7});
CR.put(0, CUE.b05, {dist: 560, dur: 16});
const k1 = S.strike({x0: 2434, y0: 788, x1: 2566, y1: 706, w: 10, z: 14});
k1.hit(CUE.b05); S.set(k1.el, CUE.b05 + 20, {opacity: 0});
S.cam.shake(CUE.b05, {amp: 7, dur: 10});
D.look(CUE.b05 - 12, 7, -8).pose(CUE.b05, "squeezed").lean(CUE.b05, -5, 4).pose(CUE.b05 + 20, "alarmed").lean(CUE.b05 + 20, -3, 10).look(CUE.b05 + 22, 8, -2);
CR.close(CUE.b05 + 22); CR.seal(CUE.b05 + 30); CR.lock(CUE.b05 + 36); CR.xray(CUE.b05 + 44, "key");
// ---------------------------------------------------------------- b06: six copies along six blue lines to six machines (wide)
const BR = [[[2500, LY], [2100, 500], [1700, 500]], [[2500, LY], [2100, 1300], [1700, 1300]], [[2500, LY], [2500, 380]],
  [[2500, LY], [2500, 1420]], [[2500, LY], [2900, 1300], [3300, 1300]], [[2500, LY], [2900, 500], [3300, 500]]];
const BRL = BR.map((pts) => S.line({pts, color: "blue", w: 16, z: 2}));
BRL.forEach((l, i) => l.draw(CUE.b05 + 50 + i, CUE.b05 + 66 + i));
const MS = BR.map((pts, i) => {
  const e = pts[pts.length - 1], m = S.machine({x: e[0] - 150, y: e[1] - 190, w: 300, h: 220, z: 3});
  S.init(m.art.all(".mc-ol"), {attr: {"stroke-dashoffset": 100}});
  m.draw(CUE.b05 + 64 + 2 * i);
  return m;
});
S.cam.move(CUE.b05 + 46, CUE.b06 - 8, CAM.B2);
const cps = CR.copies(CUE.b06, BRL.map((l) => { const p = l.at(110); return {x: p.x, y: p.y - 8}; }), {stagger: 2, dur: 12});
cps.forEach((c, i) => { c.xray(1, "key"); const f0 = CUE.b06 + 2 * i + 10; c.ride(f0, f0 + 40, BRL[i], 110, BRL[i].L); });
D.ride(CUE.b06 + 4, CUE.b06 + 52, LINE, sx(2240), sx(3050));
D.look(CUE.b06 + 4, -8, -6).look(CUE.b06 + 22, 8, -8).look(CUE.b06 + 40, -6, 4).look(CUE.b06 + 58, 7, -9).lean(CUE.b06 + 56, -3, 10);
// ---------------------------------------------------------------- b07 (PEAK): a stranger's hand opens one far copy and lifts the key out
S.cam.move(CUE.b06 + 62, CUE.b07 - 16, CAM.B6);
const c6 = cps[5];
const HD = S.hand({x: 3294, y: 260, size: 176, from: "top", z: 14, hidden: true});
HD.show(W.shei1); HD.reach(W.shei1, W.shei1 + 22, {x: 3294, y: 260});
c6.open(CUE.b07 - 14);
HD.lift(CUE.b07 - 14, CUE.b07 - 8, {x: 3294, y: 332});
const KY = S.key({x: 3300, y: 352, size: 72, hidden: true, z: 15, r: -10});
KY.show(CUE.b07 - 8); S.set(c6.items[0].el, CUE.b07 - 8, {opacity: 0});
KY.follow(CUE.b07 - 8, CUE.b07 + 80, HD, {dx: 6, dy: 20}); KY.hide(CUE.b07 + 80);
HD.lift(CUE.b07 - 8, CUE.b07, {x: 3310, y: 262});
HD.lift(CUE.b07, CUE.b07 + 50, {x: 3320, y: 248});
HD.leave(CUE.b07 + 56, CUE.b07 + 74);
const k2 = S.strike({x0: 3208, y0: 484, x1: 3392, y1: 372, w: 12, z: 13}); k2.hit(CUE.b07);
D.look(W.shei1, 5, -10).lean(W.shei1, 3, 10);
D.look(CUE.b07 - 12, 6, -9).lean(CUE.b07 - 12, -2, 6);
D.walk(CUE.b07, CUE.b07 + 14, {x: 2990, y: GY}).lean(CUE.b07, -6, 12);
// ---------------------------------------------------------------- b08–b09: the safe on the line; 付款 gets in, 菜單 is turned away
D.lean(CUE.b07 + 38, 0, 8).look(CUE.b07 + 38, 9, 0).pose(CUE.b07 + 40, "waiting");
D.ride(CUE.b07 + 44, CUE.b08 + 4, LINE, sx(2990), sx(5800));
S.cam.move(CUE.b07 + 44, CUE.b08 + 6, CAM.C7, {blur: true});
const SF = S.safe({x: 5400, y: LY - 24, w: 300, node: {line: "order"}, z: 6});
SF.pop(CUE.b08 - 4);
const pay = S.cbox({x: 5050, y: GY, bw: 120, running: true, name: "付款", plateDy: 32, z: 8});
const menu = S.cbox({x: 4800, y: GY, bw: 120, running: true, name: "菜單", plateDy: 32, z: 8, phase: 1.3});
D.pose(CUE.b08 + 6, "curious").look(CUE.b08 + 6, -8, -2);
SF.check(CUE.b09 - 10, pay, true);
pay.passOff(CUE.b09 + 18); SF.close(CUE.b09 + 24);
SF.check(W.cai + 4, menu, false);
menu.turn(W.cai + 16, "away"); menu.moveTo(W.cai + 20, W.cai + 50, {x: 4000}, {ease: "in2"});
D.look(CUE.b09 - 14, -9, -1).pose(CUE.b09, "happy").pose(W.cai + 4, "curious").look(W.cai + 2, -9, 1);
// ---------------------------------------------------------------- b09–b10: the key is replaced; the old one struck out
SF.lamp(W.erqie, "off"); SF.open(CUE.b10 - 4);
S.cam.move(CUE.b10 - 28, CUE.b10 - 2, CAM.C9);
SF.swap(CUE.b10); SF.strikeOld(CUE.b11);
D.pose(CUE.b10, "neutral").look(CUE.b10, -8, 1).look(CUE.b11 - 6, -6, 6).pose(CUE.b11, "curious");
pay.turn(CUE.b11 + 6, "left"); pay.moveTo(CUE.b11 + 8, CUE.b11 + 40, {x: 4000}, {ease: "in2"});
// ---------------------------------------------------------------- b11: Secrets Manager on the safe
S.cam.move(CUE.b12 - 40, CUE.b12 - 6, CAM.C11);
const TS = S.awsTile({id: "secrets-manager", x: 5400, y: 557, anchor: "bottom", z: 9});
TS.snap(W.secrets, {from: "top"});
D.look(CUE.b12 - 12, -6, -10).lean(CUE.b12 - 12, -3, 10).pose(W.secrets + 2, "happy").lean(W.secrets + 30, 0, 10);
S.cam.move(W.secrets + 2, CUE.b13 - 32, CAM.C11b, {ease: "sine"});
D.look(W.secrets + 34, -8, -2).pose(W.secrets + 40, "neutral").hop(W.secrets + 44, W.secrets + 58, {x: 5800, y: GY}, {peak: 34}).blink(W.secrets + 70);
TS.pulse(W.secrets + 50);
// ---------------------------------------------------------------- b12–b13: a file named secret, not encrypted
S.cam.move(CUE.b13 - 30, CUE.b13 - 2, CAM.C12);
D.pose(W.huai, "curious").look(W.huai, 7, -4);
const FL = S.fileSheet({x: 5880, y: 470, name: "secret.txt", lines: ["password=1234"], size: 52, z: 8});
FL.in(CUE.b13, "bottom");
const PL = S.padlock({x: 6480, y: 580, size: 110, z: 8, hidden: true}); PL.snap(W.secret2 + 4);
const k3 = S.strike({x0: 6428, y0: 642, x1: 6532, y1: 522, w: 12, z: 14}); k3.hit(CUE.b14);
D.look(CUE.b13 + 2, 9, -6).look(W.secret2 + 4, 9, -8).pose(CUE.b14, "alarmed").look(CUE.b14 + 8, 4, -4, 4).look(CUE.b14 + 14, 9, -4, 4).look(CUE.b14 + 20, 6, -6, 4);
tag.out(CUE.b14 + 40);
// ---------------------------------------------------------------- tail: the safe closes, the pieces slide off, the bin rolls in (S05 opens on it)
SF.close(CUE.b14 + 46);
[TS, FL, PL, k3, SF].forEach((h) => h.out(CUE.b14 + 58, "right", {dist: 1800}));
D.pose(CUE.b14 + 42, "neutral").look(CUE.b14 + 42, -8, 0);
S.cam.move(CUE.b14 + 50, CUE.b14 + 72, CAM.CT);
const BIN = S.bin({x: 5500, y: GY, w: 300, z: 5, hidden: true});
const OLD = S.cbox({x: 5500, y: GY - 200, bw: 110, name: "訂單", xray: ["order", "order", "order"], hidden: true});
BIN.hold(OLD, {r: @HOLD_R@});
const op = OLD.pos(0), F1 = CUE.b14 + 56, F2 = CUE.b14 + 72;
BIN.show(F1); BIN.place(F1, {x: 4100}); BIN.moveTo(F1, F2, {x: 5500}, {ease: "out3"});
OLD.show(F1); OLD.place(F1, {x: op.x - 1400}); OLD.moveTo(F1, F2, {x: op.x}, {ease: "out3"});
"""


def sfx4(sc):
    c, w = sc.cue, W4
    return [
        (c(1), "flap", "three setting cards flip to yellow"),
        (c(1) + 2, "delay", "low tone under the danger"),
        (c(2), "slide", "密碼 comes forward"), (w["jin"], "slide", "金鑰 comes forward"), (w["ping"], "slide", "憑證 comes forward"),
        (w["yonglai"] + 8, "slide", "three locked doors rise beside the three cards"),
        (c(3), "tap", "密碼 opens its door"), (c(3) + 8, "tap", "金鑰 opens its door"), (c(3) + 16, "tap", "憑證 opens its door"),
        (c(4), "pop", "tag 研發術語 in; blank sign drops over the three cards"),
        (w["secret"], "flap", "sign flips to 機密 / Secret"),
        (w["jimi"] + 8, "whoosh", "小單 runs to the crate, the camera pans"),
        (c(5), "strike", "the key in the crate is struck in red"),
        (c(5) + 22, "tap", "the crate's lid closes"), (c(5) + 36, "tick", "padlock clicks shut"),
        (c(6) - 4, "whoosh", "six copies slide out of the crate"),
        (c(6) + 24, "slide", "the copies travel along the six blue lines"),
        (c(6) + 52, "tap", "the copies arrive at the six machines"),
        (w["shei1"], "slide", "a stranger's hand reaches down to one far copy"),
        (c(7) - 14, "tap", "the copy's lid is opened"),
        (c(7), "strike", "the key is lifted out; the copy is struck in red"),
        (c(7) + 46, "whoosh", "小單 runs along the line to the safe"),
        (c(8) - 4, "chime", "the safe pops on the line"),
        (c(9) - 10, "slide", "付款 shows its pass"), (c(9) - 10, "confirm", "the safe's lamp goes green"), (c(9), "slide", "the safe door swings open"),
        (w["cai"] + 4, "strike", "菜單's pass is refused and struck"),
        (c(10) - 4, "slide", "the safe opens again"), (c(10), "tap", "the old key slides out, the new one in"),
        (c(11), "strike", "the old key is struck out"),
        (w["secrets"], "pop", "tile Secrets Manager snaps onto the safe"),
        (c(13), "slide", "the file secret.txt slides up from the bottom edge"),
        (w["secret2"] + 4, "tick", "a padlock drops beside the file"),
        (c(14), "strike", "the padlock is struck out"),
        (c(14) + 46, "tap", "the safe door shuts"),
        (c(14) + 58, "whoosh", "the safe and the file slide off; the bin rolls in"),
    ]


# ====================================================================== S05 容器可以丟，資料不能丟
JS5 = r"""
const W = @W@;
const CAM = {C0: {cx: 5640, cy: 700, z: 1.4}, C2: {cx: 5580, cy: 720, z: 1.75}, C4: {cx: 5890, cy: 730, z: 1.4}, C5: {cx: 5895, cy: 728, z: 1.37},
  C9: {cx: 5895, cy: 728, z: 1.37}, C10: {cx: 6360, cy: 720, z: 1.45}, C11: {cx: 6010, cy: 600, z: 0.95}, C11a: {cx: 6030, cy: 596, z: 0.975}, C11b: {cx: 6040, cy: 585, z: 0.99},
  C13: {cx: 6120, cy: 600, z: 0.97}, C14: {cx: 7620, cy: 610, z: 1.04}, C16: {cx: 8240, cy: 690, z: 1.45}};
S.cam.cut(0, CAM.C0);
const tag = S.termTag({z: 50});
// ---------------------------------------------------------------- the bin with the discarded 訂單 box (as S04's last frame)
const BIN = S.bin({x: 5500, y: GY, w: 300, z: 5});
const OLD = S.cbox({x: 5500, y: GY - 200, bw: 110, name: "訂單", xray: ["order", "order", "order"]});
BIN.hold(OLD, {r: @HOLD_R@});
const D = S.dan({x: 5800, y: GY, h: 190, seed: 52});
D.look(-12, -8, 0, 1);
// b01–b03: what about the data inside? it goes with the box
D.pose(W.rong - 6, "curious").look(W.rong - 6, -9, -5).lean(W.rong - 6, -4, 10);
D.walk(W.rong + 10, W.rong + 30, {x: 5720, y: GY});
BIN.bump(W.diu + 4);
S.cam.move(W.na - 34, CUE.b02, CAM.C2);
OLD.xray(CUE.b02);
const Q = S.text({text: "？", x: 5620, y: 560, size: 120, weight: 900, anchor: "center", z: 12});
Q.in(CUE.b02 + 6, "oversize"); S.set(Q.el, CUE.b03 - 1, {opacity: 0});
D.look(CUE.b02, -8, -8);
BIN.sink(CUE.b03); S.cam.shake(CUE.b03, {amp: 8, dur: 10});
D.pose(CUE.b03, "alarmed").lean(CUE.b03, -7, 5).look(CUE.b03, -7, 2);
// b04: a fresh box with the slips in its belly: struck
S.cam.move(CUE.b04 - 34, CUE.b04 - 2, CAM.C4);
D.pose(W.suoyi - 4, "curious").lean(W.suoyi - 4, 0, 6).hop(W.suoyi + 2, W.suoyi + 24, {x: 5340, y: GY}, {peak: 260}).look(W.suoyi + 26, 8, -2).lean(W.suoyi + 26, 3, 10);
const RB = S.runbox({x: 5960, y: GY, bw: 120, empty: true, socket: true, xray: ["order", "order", "order"], name: "訂單", plateDy: 132});
RB.belt.in(CUE.b04 - 30, "maskUp", {dur: 10});
RB.unfold(CUE.b04 - 18); RB.run(CUE.b04 - 18);
RB.box.xray(CUE.b04 - 8);
const bc = RB.box.centre(300);
const kS = S.strike({x0: bc.x - 46, y0: bc.y + 36, x1: bc.x + 46, y1: bc.y - 36, w: 12, z: 14}); kS.hit(CUE.b04); kS.pulse(W.duzi);
D.pose(CUE.b04, "squeezed").pose(CUE.b04 + 16, "curious");
// b05–b06: a drawer outside the box, plugged in; the slips move into it
const DR = S.drawer({x: 6400, y: GY, w: 160, slips: ["", "", ""], z: 6});
DR.in(CUE.b05, "right");
S.cam.move(CUE.b05 - 26, CUE.b05, CAM.C5);
D.look(CUE.b05 - 4, 9, -3);
DR.plug(CUE.b06, RB.box);
DR.takeSlips(CUE.b06 + 4, CUE.b06 + 34, RB.box, {n: 3}); RB.box.itemsOut(CUE.b06 + 4);
S.set(kS.el, CUE.b06 + 4, {opacity: 0});
D.pose(CUE.b06 + 36, "happy").pose(CUE.b06 + 58, "neutral");
// b07–b08: its sign: 儲存卷 / Volume
tag.in(CUE.b07);
const SV = S.termSign({zh: "儲存卷", en: "Volume", x: 6400, y: 470, size: 56, state: "one", anchor: "top", z: 9});
SV.in(W.chucun, "flip"); SV.flip(W.volume, "two");
const svPost = mk("i", "bb-post", S.world, {left: "6398.5px", top: "606px", height: "44px", zIndex: "5"});
S.init(svPost, {opacity: 0}); S.set(svPost, W.volume, {opacity: 1});
D.look(W.chucun - 6, 7, -9);
// b09–b10: the box is replaced; the new one plugs into the same drawer; the slips are still there
DR.unplug(CUE.b09 - 18);
S.cam.move(CUE.b09 - 26, CUE.b09 - 2, CAM.C9);
BIN.take(CUE.b09, RB.box, {slot: 0, plate: false});
RB.belt.stop(CUE.b09);
const bp = RB.box.pos(0);
const NB = S.cbox({x: bp.x, y: bp.y, bw: 120, socket: true, name: "訂單", plateDy: 132, hidden: true, z: 6, phase: 2});
NB.unfold(W.xin); NB.run(W.xin); RB.belt.run(W.xin);
DR.plug(W.jie + 9, NB);
D.look(CUE.b09 - 16, 2, -10).look(CUE.b09 + 2, -9, -2).pose(CUE.b09 + 2, "alarmed").pose(W.xin + 4, "curious").look(W.xin + 4, 8, -2);
D.ride(W.jie - 16, W.jie + 14, LINE, sx(5340), sx(6700));
S.cam.move(W.jie - 16, MID - 6, CAM.C10);
DR.open(CUE.b10);
GB.win(S, [BIN.el, BIN.layers[0].body, OLD.el, RB.box.el], [[0, MID - 8], [MID + 9, 99999]]);
const TK = S.tick({x: 6538, y: 690, size: 76, z: 12}); TK.draw(CUE.b10 + 8); S.set(TK.el, CUE.b11 - 6, {opacity: 0});
D.look(CUE.b10 - 6, -9, -4).pose(CUE.b10 + 4, "happy").hop(CUE.b10 + 6, CUE.b10 + 20, {x: 6700, y: GY}, {peak: 50});
// b11–b13: box and drawer sit in one machine; the machine fails; 儲存卷 ≠ 備份 (PEAK, serious)
DR.close(CUE.b11 - 6);
S.cam.move(CUE.b11 - 22, CUE.b11 + 2, CAM.C11);
const MC = S.machine({x: 5740, y: 440, w: 860, h: 462, z: 3});
S.init(MC.art.all(".mc-ol"), {attr: {"stroke-dashoffset": 100}}); MC.draw(CUE.b11 + 14);
const BD = S.board({x: 5752, y: 140, cols: 8, g: 64});
BD.in(CUE.b11 + 24, "top");
D.pose(CUE.b11, "curious").look(CUE.b11, -9, -4);
S.cam.move(CUE.b11 + 4, CUE.b12 - 2, CAM.C11a, {ease: "sine"});
D.look(CUE.b11 + 40, -9, -10).look(CUE.b11 + 70, -9, 2).blink(CUE.b11 + 86);
MC.fail(CUE.b12, [NB, RB.belt, DR]);
S.cam.shake(CUE.b12, {amp: 10, dur: 12});
D.pose(CUE.b12, "alarmed").lean(CUE.b12, -8, 6).walk(CUE.b12 + 2, CUE.b12 + 14, {x: 6740, y: GY});
S.cam.move(CUE.b12 + 16, W.you - 4, CAM.C11b, {ease: "sine"});
D.lean(W.ziliao, -4, 30).look(W.ziliao, -9, 4);
BD.flip(W.board[0], ["儲存卷 ≠ 備份"], {hl: [[0, 4]], at: W.board});
D.look(W.board[0] - 8, -3, -10).pose(CUE.b13, "squeezed").pose(CUE.b13 + 34, "curious").lean(CUE.b13 + 34, -2, 12);
S.cam.move(CUE.b13 + 40, CUE.b14 - 40, CAM.C13, {ease: "sine"});
D.look(W.suoyi2, -9, 6).pose(W.suoyi2, "neutral").lean(W.suoyi2, 0, 10);
DR.pulse(W.ziliaoku + 6);
// b14–b15: managed databases: the machine-room racks, 雲端代管, Aurora and DynamoDB, Vortex 參考
D.look(CUE.b14 - 30, 9, -3).pose(CUE.b14 - 30, "curious").walk(CUE.b14 - 36, CUE.b14 - 6, {x: 6775, y: GY});
S.cam.move(CUE.b14 - 36, CUE.b14 + 2, CAM.C14, {blur: true});
const RK = [7000, 7380, 7800].map((x) => S.rack({x, y: GY, w: 240, h: 360, z: 4}));
RK.forEach((r, i) => r.in(CUE.b14 - 6 + 3 * i, "right", {dist: 1600, dur: 16}));
const RAIL = mk("div", "bb-abs", S.world, {left: "6860px", top: "396px", width: "660px", height: "8px", background: "#111827", borderRadius: "4px", zIndex: "4"});
B.arrive(S, RAIL, CUE.b14 + 2, "right", {dist: 1600, dur: 16});
const TG = S.tag({text: "雲端代管", x: 7000, y: 400, size: 44, len: 30, z: 9}); TG.in(W.yun + 6);
const VP = S.vortexPlate({x: 6800, y: 246, z: 8}); VP.in(W.vortex, "right");
const TA = S.awsTile({id: "aurora", x: 7000, y: 588, layout: "under", anchor: "top", z: 7}); TA.snap(W.aurora, {from: "top"});
const TD = S.awsTile({id: "dynamodb", x: 7380, y: 588, layout: "under", anchor: "top", z: 7}); TD.snap(W.dynamo, {from: "top"});
D.look(W.yun, 7, -9).look(W.vortex - 4, 6, -10).look(W.aurora - 4, 8, -6).look(W.dynamo - 4, 9, -5).pose(W.aurora, "neutral");
// b16–b17: DocumentDB, and a JSON-like document slides onto its shelf
S.cam.move(CUE.b16 - 36, CUE.b16 - 2, CAM.C16);
D.ride(CUE.b16 - 36, CUE.b16 - 4, LINE, sx(6775), sx(8660));
const LOT = S.lot({x: 7800, y: 786, w: 360, h: 196, z: 6}); S.init(LOT.el, {opacity: 0}); S.set(LOT.el, CUE.b16 - 10, {opacity: 1}); LOT.draw(CUE.b16 + 2); S.set(LOT.el, W.docdb, {opacity: 0});
const TDD = S.awsTile({id: "documentdb", x: 7800, y: 588, layout: "under", anchor: "top", z: 7}); TDD.snap(W.docdb, {from: "top"});
const VMD = S.vortexMark({x: 7800, y: 794, anchor: "top", z: 8}); VMD.in(W.docdb + 8, "flip");
const SH = S.shelf({x: 8030, y: 760, w: 520, z: 5}); SH.in(W.docdb + 16, "right");
@DOCS@
DC1.show(CUE.b17 - 14); DC1.place(CUE.b17 - 14, {x: 9150}); DC1.moveTo(CUE.b17 - 14, CUE.b17, {x: 8282}, {ease: "out3"});
DC2.show(CUE.b17 + 4); DC2.place(CUE.b17 + 4, {x: 9170}); DC2.moveTo(CUE.b17 + 4, CUE.b17 + 18, {x: 8304}, {ease: "out3"});
D.look(CUE.b16 + 14, -9, -6).pose(CUE.b16 + 14, "curious").look(CUE.b17 - 6, -9, -2).pose(CUE.b17, "happy").pose(CUE.b17 + 26, "neutral");
tag.out(CUE.b17 + 36);
"""

DOCS = r"""
const DC1 = S.setCard({x: 8282, y: 680, lines: ['{ "訂單": "A-13",', '"品項": "珍珠奶茶" }'], size: 40, kind: "note", hidden: true, z: 8});
DC1.place(0, {y: 760 - DC1.ch / 2});
const DC2 = S.setCard({x: 8304, y: 660, lines: [""], w: DC1.cw, h: DC1.ch, kind: "note", hidden: true, z: 7});
DC2.place(0, {y: 744 - DC1.ch / 2});
[0.42, 0.66].forEach((u, i) => mk("i", "bb-abs", DC2.faces.w.el, {left: "24px", top: (DC1.ch * u).toFixed(1) + "px", width: (DC1.cw * (i ? 0.46 : 0.62)).toFixed(1) + "px", height: "8px", borderRadius: "4px", background: "#4B5563"}));
"""


def sfx5(sc):
    c, w = sc.cue, W5
    return [
        (w["diu"] + 4, "tap", "the bin bumps: the discarded 訂單 box in it"),
        (c(2), "slide", "the discarded box's front opens on the order slips"),
        (c(2) + 6, "pop", "？ from oversize"),
        (c(3), "stamp", "box and slips sink into the bin"),
        (c(4) - 18, "pop", "a fresh 訂單 box unfolds on its treadmill"),
        (c(4), "strike", "the slips in its belly are struck in red"),
        (c(5), "slide", "the drawer slides in from the right edge"),
        (c(6), "tap", "the cable clicks into the box"),
        (c(6) + 18, "slide", "the slips ride the cable into the drawer"),
        (c(7), "pop", "tag 研發術語 slides in"),
        (w["chucun"], "flap", "the drawer's sign 儲存卷"),
        (w["volume"], "flap", "second line Volume"),
        (c(9), "stamp", "the old box tips into the bin"),
        (w["xin"], "pop", "a new box unfolds"),
        (w["jie"] + 9, "tap", "the new box plugs into the same drawer"),
        (c(10), "slide", "the drawer opens: the slips are there"),
        (c(10) + 8, "confirm", "a tick"),
        (c(11) + 14, "write", "the machine outline draws round box and drawer"),
        (c(12), "strike", "the machine is struck in red; everything in it greys"),
        (c(12) + 1, "delay", "failure tone"),
        (w["board"][0], "flap", "board: 儲存卷"), (c(13), "flap", "board: ≠ (yellow)"), (w["board"][6], "flap", "board: 備份"),
        (c(14) - 6, "whoosh", "the machine-room racks slide in from the right edge"),
        (w["yun"] + 6, "pop", "tag 雲端代管 swings in"),
        (w["vortex"], "slide", "the Vortex 參考 plate"),
        (w["aurora"], "pop", "tile Aurora"), (w["dynamo"], "pop", "tile DynamoDB"),
        (c(16), "write", "an empty slot outlines on the third rack"),
        (w["docdb"], "pop", "tile DocumentDB"), (w["docdb"] + 8, "slide", "the small Vortex 參考 mark beside it"),
        (c(17), "slide", "the document card slides onto the shelf"),
        (c(17) + 18, "slide", "a second document slides in behind it"),
    ]


# ====================================================================== S06 快取 (the idea first, the name last)
JS6 = r"""
const W = @W@;
const CAM = {E0: {cx: 8240, cy: 690, z: 1.45}, E1: {cx: 11300, cy: 690, z: 1.15}, E3: {cx: 9720, cy: 680, z: 1.35}, E5: {cx: 10488, cy: 790, z: 0.78},
  E7: {cx: 11170, cy: 690, z: 1.2}, E8: {cx: 10080, cy: 660, z: 1.08}, E10: {cx: 10250, cy: 650, z: 0.9}, E11: {cx: 10350, cy: 620, z: 1},
  E13: {cx: 10100, cy: 680, z: 1.15}, E13a: {cx: 10090, cy: 676, z: 1.135}, E13b: {cx: 10110, cy: 680, z: 1.17}, E13c: {cx: 10116, cy: 682, z: 1.19}};
S.cam.cut(0, CAM.E0);
const tag = S.termTag({z: 50});
// ---------------------------------------------------------------- S05's last frame: the third rack, DocumentDB with its mark, the shelf with two documents
S.rack({x: 7800, y: GY, w: 240, h: 360, z: 4});
S.awsTile({id: "documentdb", x: 7800, y: 588, layout: "under", anchor: "top", z: 7});
S.vortexMark({x: 7800, y: 794, anchor: "top", z: 8});
S.shelf({x: 8030, y: 760, w: 520, z: 5});
@DOCS@
DC1.show(); DC2.show();
const D = S.dan({x: 8660, y: GY, h: 190, seed: 63});
D.look(-12, -9, -2, 1);
// ---------------------------------------------------------------- b01: the line on to 菜單 and the ledger; a helper stop with a blank plate beside the ledger
S.cam.move(1, 21, CAM.E1, {blur: true});
D.ride(6, 23, LINE, sx(8660), sx(10920));
const MENU = S.station({kind: "menu", name: "菜單", x: 9700, y: LY, hidden: false});
const LEDG = S.station({kind: "ledger", name: "資料庫", x: 11500, y: LY, hidden: false});
const STOP = mk("div", "bb-abs", S.world, {left: "11140px", top: "900px", zIndex: "6"});
const sNode = B.svgBox(STOP, '<circle r="19" fill="#FFFFFF" stroke="#FF6B3D" stroke-width="7"/>', "-26 -26 52 52", 52, 52, -26, -26);
sNode.style.zIndex = "3";
B.arrive(S, sNode, CUE.b01, "pop", {dur: 8});
const sPost = mk("i", "bb-post", STOP, {left: "-1.5px", top: "19px", height: "29px"});
S.init(sPost, {opacity: 0}); S.set(sPost, CUE.b01 + 2, {opacity: 1});
const SGq = S.termSign({zh: "？", en: "", x: -8, y: 48, size: 72, state: "one", parent: STOP, z: 7});
SGq.in(CUE.b01 + 9, "flip");
const SGa = S.termSign({zh: "快取", en: "", x: -8, y: 48, size: 72, state: "one", parent: STOP, z: 8});
D.pose(CUE.b01, "curious").look(CUE.b01, 8, 2).lean(CUE.b01 + 4, 4, 10).look(CUE.b01 + 16, 8, 7);
// ---------------------------------------------------------------- b02–b03: the menu is looked at 38,000 times and never changes
const CNT = S.flapPlate({x: 9700, y: 556, text: "0", texts: ["38,000"], size: 56, kind: "n", z: 8, hidden: true});
CNT.in(W.caidan - 6, "flip");
["1,250", "4,800", "9,600", "15,300", "22,700", "29,400", "34,100"].forEach((v, i) => CNT.cut(W.caidan + 2 * i, v));
CNT.flap(CUE.b02, "38,000");
S.cam.move(W.caidan - 30, W.caidan - 2, CAM.E3, {blur: true});
D.lean(W.caidan - 34, 0, 6).look(W.caidan - 34, -9, 0).ride(W.caidan - 32, W.caidan - 2, LINE, sx(10920), sx(9520));
D.pose(CUE.b02, "alarmed").look(CUE.b02 - 4, 6, -10).pose(CUE.b03 - 8, "curious").look(CUE.b03 - 2, 8, -3).look(CUE.b03 + 18, 6, -10).look(CUE.b03 + 30, 8, -3);
B.handle(S, MENU.pic).pulse(CUE.b03 + 4);
// ---------------------------------------------------------------- b04–b05: every request walks the long line to the ledger and back; a queue; 慢
S.cam.move(CUE.b04 - 22, CUE.b04, CAM.E5);
const sM = sx(9746), sL = sx(11454);
[CUE.b04 - 8, CUE.b04 + 10, CUE.b04 + 28, CUE.b04 + 46].forEach((f) => {
  const t = GB.tok(S, {x: 9746, y: GY});
  t.in(f + 4, "pop", {dur: 6}); t.ride(f, f + 56, LINE, sM, sL); t.ride(f + 62, f + 118, LINE, sL, sM); t.hide(f + 118);
});
const QT = [9440, 9374, 9308].map((x, i) => { const t = GB.tok(S, {x, y: GY, hidden: false}); t.in(CUE.b04 + 12 + 20 * i, "left", {dist: 900}); return t; });
D.pose(CUE.b04 + 4, "waiting").look(CUE.b04 + 4, 9, 0);
LINE.slow(CUE.b05, {s0: sM + 14, s1: sL - 14});
const TAB = S.flapPlate({x: 9938, y: 996, text: "慢", texts: ["快"], size: 52, kind: "hl", z: 8, hidden: true});
TAB.in(CUE.b05, "flip");
D.pose(CUE.b05, "squeezed").pose(CUE.b05 + 20, "waiting");
// ---------------------------------------------------------------- b06–b07: copy the answer onto a small board at the helper stop; keep it at hand, next to 菜單
S.cam.move(CUE.b06 - 34, CUE.b06 - 4, CAM.E7);
const ANS = GB.tok(S, {x: 11454, y: GY});
ANS.show(CUE.b06 - 30); ANS.ride(CUE.b06 - 30, CUE.b06 - 18, LINE, sL, sx(11200)); ANS.hop(CUE.b06 - 18, CUE.b06 - 10, {x: 11140, y: 770}, {peak: 40}); ANS.hide(CUE.b06 - 10);
const CB = GB.cacheBoard(S, {x: -100, y: -193, w: 200, h: 140, hook: 0, parent: STOP, z: 6});
CB.in(CUE.b06 - 22, "maskUp"); CB.write(0, CUE.b06 - 10); CB.write(1, CUE.b06 - 5); CB.write(2, CUE.b06);
S.tween(STOP, CUE.b06 + 2, CUE.b07, {x: 0}, {x: -1080}, "inOut2");
S.cam.move(CUE.b06 + 2, CUE.b07 + 2, CAM.E8, {blur: true});
// ---------------------------------------------------------------- b08–b09: next time straight from the board; 慢 → 快; the queue clears
D.pose(CUE.b08 - 6, "curious").hop(CUE.b08 - 2, CUE.b08 + 8, {x: 9990, y: GY}, {peak: 46}).pose(CUE.b08 + 8, "happy").hop(CUE.b08 + 14, CUE.b08 + 24, {x: 9520, y: GY}, {peak: 40});
QT.forEach((t, i) => { const f = CUE.b08 + 32 + 8 * i; t.moveTo(f - 8, f, {x: 9520}); t.hop(f, f + 8, {x: 9990, y: GY}, {peak: 36}); t.hop(f + 10, f + 22, {x: 8800, y: GY}, {peak: 30}); });
[CUE.b09 + 6, CUE.b09 + 20].forEach((f) => { const t = GB.tok(S, {x: 9520, y: GY, hidden: false}); t.in(f, "left", {dist: 900}); t.hop(f + 2, f + 10, {x: 9990, y: GY}, {peak: 36}); t.hop(f + 12, f + 24, {x: 8800, y: GY}, {peak: 30}); });
TAB.flap(CUE.b09, "快", {kind: "n"}); LINE.normal(CUE.b09);
S.cam.move(CUE.b09 - 20, CUE.b09 + 4, CAM.E10);
D.pose(CUE.b09, "happy").look(CUE.b09, 8, -4);
// ---------------------------------------------------------------- b10 (PEAK, playful): the counter with its price notes
const CTR = GB.pic(S, "counter", {x: 10450, y: 340, w: 700, z: 5}); CTR.in(W.jiuxiang + 8, "maskUp", {dur: 12});
const N1 = S.setCard({x: 10670, y: 739, lines: ["珍珠奶茶 $55"], size: 44, kind: "note", z: 8, hidden: true}); N1.place(0, {r: -4}); N1.in(CUE.b10, "oversize");
const N2 = S.setCard({x: 10962, y: 739, lines: ["綠茶 $60"], size: 44, kind: "note", z: 8, hidden: true}); N2.place(0, {r: 3}); N2.in(W.guitai, "oversize");
S.cam.move(CUE.b10 - 40, CUE.b10 - 6, CAM.E11);
D.pose(W.jiuxiang, "neutral").look(W.jiuxiang, 9, 0).ride(W.jiuxiang - 2, W.jiuxiang + 40, LINE, sx(9520), sx(11220));
D.look(CUE.b10 - 6, -9, -4).pose(CUE.b10, "happy").hop(CUE.b10 + 6, CUE.b10 + 22, {x: 11220, y: GY}, {peak: 70}).look(W.guitai, -9, -2);
// ---------------------------------------------------------------- b11–b12: only now the name: 快取 / Cache on the helper's plate
S.cam.move(CUE.b11 - 22, CUE.b11 + 6, CAM.E13);
[CTR, N1, N2].forEach((h) => h.out(CUE.b11 - 10, "bottom"));
D.pose(CUE.b11 - 26, "neutral").ride(CUE.b11 - 24, CUE.b11 + 2, LINE, sx(11220), sx(10470));
tag.in(CUE.b11);
SGq.out(W.kuaiqu - 9, "flip", {dur: 4}); SGa.in(W.kuaiqu, "flip");
const SGb = S.termSign({zh: "快取", en: "Cache", x: -8, y: 48, size: 72, state: "two", parent: STOP, z: 9});
SGa.out(W.cache - 9, "flip", {dur: 4}); SGb.in(W.cache, "flip");
D.look(W.kuaiqu - 8, -7, 7).pose(W.kuaiqu, "happy").hop(W.kuaiqu + 4, W.kuaiqu + 18, {x: 10470, y: GY}, {peak: 40}).look(W.cache - 6, -7, 9).blink(W.cache + 14);
S.cam.move(CUE.b11 + 8, W.vortex + 2, CAM.E13a, {ease: "sine"});
// ---------------------------------------------------------------- b13–b14: Redis; Valkey on the Vortex diagram, held to the end
const CH = S.choices({x: 9940, y: 470, label: "常見的", items: ["Redis"], z: 8}); CH.label(CUE.b13); CH.pop(0, W.redis); CH.chip(0).pulse(W.redis2);
const VT = S.awsTile({id: "valkey", x: 10220, y: 470, z: 8}); VT.snap(CUE.b14, {from: "right"});
const VM = S.vortexMark({x: 10220, y: 614, z: 8}); VM.in(W.vortex + 4, "right");
S.cam.move(W.vortex + 6, CUE.b14 - 2, CAM.E13b, {ease: "sine"});
D.look(CUE.b13, -9, -8).pose(W.redis, "curious").look(W.vortex, -4, -9).pose(CUE.b14, "happy").look(CUE.b14, -3, -9);
S.cam.move(CUE.b14 + 4, S.dur - 1, CAM.E13c, {ease: "sine"});
D.look(CUE.b14 + 26, -9, -7).lean(CUE.b14 + 26, -3, 10).look(CUE.b14 + 52, -2, -9).lean(CUE.b14 + 52, 1, 10).blink(CUE.b14 + 70);
tag.out(S.dur - 9);
"""


def sfx6(sc):
    c, w = sc.cue, W6
    return [
        (4, "whoosh", "the camera pans along the line; the racks slide off"),
        (c(1), "chime", "a small helper stop pops beside the ledger, its plate reads ？"),
        (w["caidan"] - 6, "flap", "a counter flips up over 菜單"),
        (w["caidan"] + 2, "tick", "the counter races"),
        (c(2), "flap", "the counter lands on 38,000"),
        (c(3) + 4, "pop", "the menu board, unchanged"),
        (c(4) - 4, "step", "requests set off along the long line to the ledger"),
        (c(4) + 30, "step", "more requests walk to the ledger and back"),
        (c(5), "delay", "the line turns dashed; yellow tab 慢"),
        (c(6) - 22, "slide", "a small board rises at the helper stop"),
        (c(6) - 10, "write", "the answer is copied onto it, line by line"),
        (c(6) + 10, "whoosh", "the stop slides along the line to 菜單"),
        (c(8), "tap", "小單 gets its answer from the board at once"),
        (c(8) + 32, "tap", "the queue is served from the board"),
        (c(9), "flap", "慢 flips to 快; the line is solid again"),
        (w["jiuxiang"] + 8, "slide", "the tea-shop counter rises"),
        (c(10), "pop", "price note 珍珠奶茶 $55 slaps on"),
        (w["guitai"], "pop", "price note 綠茶 $60 slaps on"),
        (c(10) + 22, "tap", "小單 hops"),
        (c(11), "pop", "tag 研發術語 slides in"),
        (w["kuaiqu"], "flap", "the ？ plate flips to 快取"),
        (w["cache"], "flap", "second line Cache"),
        (c(13), "slide", "row label 常見的"), (w["redis"], "pop", "chip Redis"),
        (w["vortex"] + 4, "slide", "the small Vortex 參考 mark"), (c(14), "pop", "tile Valkey snaps in"),
    ]


# ------------------------------------------------------------------ write
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "groupb.js", HERE / "assets/groupb.js")
terms.use(G, layout="course2")
props.use(G)
G.add_script("assets/groupb.js")
HOLD_R = "74"
js4 = prelude(FUTS[:4]) + JS4.replace("@W@", json.dumps(W4)).replace("@HOLD_R@", HOLD_R)
# group midpoint (sampled by --frame-check) = group frame 1719 = S05 local 661; the camera holds C10 there (x 5698-7022):
# the middle piece of the line is 5700-7020 and 小單 is in frame
MID5 = G.dur_f // 2 - S5.start
js5 = prelude(FUTS[2:5], split=(5700, 7020, MID5 - 8, MID5 + 9)) + f"const MID = {MID5};\n" + JS5.replace("@W@", json.dumps(W5)).replace("@HOLD_R@", HOLD_R).replace("@DOCS@", DOCS)
js6 = prelude(FUTS[2:5]) + JS6.replace("@W@", json.dumps(W6)).replace("@DOCS@", DOCS)
G.write_scene("s04", "S04", compact(js4))
G.write_scene("s05", "S05", compact(js5))
G.write_scene("s06", "S06", compact(js6))
G.write_index("第 4 集 · group B (S04–S06)")
for sid, fn in (("S04", sfx4), ("S05", sfx5), ("S06", sfx6)):
    for f, kind, note in fn(G.scene(sid)):
        G.sfx(sid, f, kind, note)
print("sfx:", G.write_sfx(), len(G.events), "events")
G.write_handoff({
    "group": "B", "last_frame": G.dur_f - 1, "scene": "S06",
    "next": "group C opens with a hard cut (S07: a wide table of everything so far)",
    "last_picture": "S06 hold: the cache stop beside 菜單 (small ink board, sign 快取 / Cache), row label 常見的 with chip "
                    "Redis, tile Valkey with the small Vortex 參考 mark; 菜單 station with its counter 38,000 and a white 快 tab; "
                    "小單 happy on the order line (y 900); the 研發術語 tag has left",
})
print("group B:", G.dur_f, "frames; W4 =", W4, "W5 =", W5, "W6 =", W6)
