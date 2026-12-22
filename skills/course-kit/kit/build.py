"""Kit sheet of the duty desk (值班桌): one silent scene per family of components, built only from the kit's lib/
(Desk.*), with neutral sample text (reading a weather map) and sample pictures drawn by code when it runs. It is not
part of a film: its frames are typed here because it has no narration (a film's group lands every move on CUE.bNN).

    python <kit>/scripts/hfgroup.py [--course PATH] kit [DIR]    # build + sync + check + review + stills

hfgroup runs this file with the project folder as its working directory (COURSE_KIT_PROJECT) and the kit's py/ on
COURSE_KIT_PY. Every figure on it is a placeholder: nothing here is a measurement.

k1 landing and re-read · k2 five-row board · k3 slips and the wheel · k4 cards and stamps · k5 the tablet ·
k6 title and closing furniture · k7 the other parts (cutter, drawer, ticks, pins, lock, cabinet, hollow things, ruler,
meter, hand, loop) · k8 numbers and steps · k9 product windows and the number wall · k10 the board's sign, a lift from
where an element is · k11 photos and footage (contact sheet, print with detector boxes, threshold ruler, picture on the
tablet, ranked column, the monitor playing a generated clip with a push-in and a ring, the phone and its banner) ·
k12 a screenshot on the monitor and a monitor swap by cut · k13 the funnel and the case card (desk-funnel.js) ·
k14 the model's desk and the duty room (desk-room.js) · k15 slips, cards and run records (desk-slip.js) · k16 the
sorting tray, the dial card, the 沒有 stamp and the lens (desk-exam.js) · k17–k20 the code card, terminal, ledger, case
set and replay strip (desk-extra.js). desk-extra.js has many more parts than k17–k20 show: references/library.md lists
them.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, os.environ.get("COURSE_KIT_PY") or str(KIT / "py"))
import hfkit  # noqa: E402

HERE = Path(os.environ.get("COURSE_KIT_PROJECT") or os.getcwd()).resolve()
SOURCE = "示範｜數字為示意，非實測"
DEMO = 'S.tape({text: "示範", size: 48, x: 1722, y: 22, hud: true});\n'

# ---------------------------------------------------------------- sample media, drawn here (never downloaded)
SAMPLES = HERE / "samples"
PHOTO_IDS = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
SKY = {"P1": ("#7FB3D5", "rain"), "P2": ("#F4D03F", "sun"), "P3": ("#AEB6BF", "cloud"), "P4": ("#5D6D7E", "rain"),
       "P5": ("#85C1E9", "sun"), "P6": ("#ABB2B9", "cloud"), "P7": ("#566573", "rain"), "P8": ("#D6EAF8", "sun")}


def draw_samples():
    """Eight 1536 × 864 sky pictures (a street, sky, sun or cloud or rain, one umbrella), a 1600 × 900 'screen' still
    and a 5 s test clip: written once into samples/ of the kit project."""
    from PIL import Image, ImageDraw
    (SAMPLES / "photos").mkdir(parents=True, exist_ok=True)
    (SAMPLES / "footage").mkdir(parents=True, exist_ok=True)
    for i, pid in enumerate(PHOTO_IDS):
        out = SAMPLES / "photos" / f"{pid}.png"
        if out.exists():
            continue
        sky, kind = SKY[pid]
        im = Image.new("RGB", (1536, 864), sky)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 620, 1536, 864], fill="#4D5656")                       # the street
        for k in range(6):                                                    # buildings
            x = 40 + k * 250 + (i * 37) % 60
            d.rectangle([x, 360 + (k * 53 + i * 29) % 160, x + 190, 620], fill="#2E4053" if k % 2 else "#1B2631")
        if kind == "sun":
            d.ellipse([1180, 80, 1380, 280], fill="#F9E79F")
        else:
            for cx in (300, 760, 1200):
                d.ellipse([cx - 180, 90, cx + 180, 260], fill="#D5D8DC" if kind == "cloud" else "#808B96")
        if kind == "rain":
            for k in range(120):
                x, y = (k * 97 + i * 13) % 1536, 260 + (k * 53) % 360
                d.line([x, y, x - 12, y + 34], fill="#D6EAF8", width=3)
        ux = 520 + i * 60                                                     # a person under an umbrella
        d.pieslice([ux - 110, 380, ux + 110, 560], 180, 360, fill="#C0392B")
        d.line([ux, 470, ux, 600], fill="#17202A", width=8)
        d.ellipse([ux - 26, 500, ux + 26, 552], fill="#F5CBA7")
        d.rectangle([ux - 34, 552, ux + 34, 700], fill="#1F618D")
        im.save(out)
    still = SAMPLES / "footage" / "screen.png"
    if not still.exists():
        im = Image.new("RGB", (1600, 900), "#F4F6F6")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1600, 64], fill="#1F4E4A")
        d.rectangle([40, 110, 1000, 840], outline="#1B2631", width=4)
        for k in range(9):                                                    # isobars on a drawn map
            d.ellipse([520 - 40 * k, 470 - 26 * k, 520 + 40 * k, 470 + 26 * k], outline="#2874A6", width=3)
        d.rectangle([1060, 110, 1560, 300], fill="#D6EAF8", outline="#1B2631", width=3)
        d.rectangle([1060, 340, 1560, 840], fill="#FDFEFE", outline="#1B2631", width=3)
        im.save(still)
    clip = SAMPLES / "footage" / "clip.mp4"
    if not clip.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=5",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "23", str(clip)], check=True)


draw_samples()
FOOT = SAMPLES / "footage"

# ---------------------------------------------------------------- 1. landing and re-read
K1 = r"""
// the rail, full size (112 px), with the slot and its amber cursor; the board lands directly above the slot end
const R = S.rail({x: 30, y: 650, size: 112, pieces: ["明天", "下午會", "下", "大"]});
const B1 = S.board({over: R, rows: [{label: "雨", pct: 91.3}, {label: "其餘", pct: 8.7}], label: 84, fig: 76, track: 560});
B1.in(9, "top");                       // within 0.3 s of the cut
B1.inkAll(14);                         // bars inked to scale after the labels; each figure prints as its bar finishes
B1.discuss(0, 34);
R.land(B1.row(0), 62, {board: B1});    // 13 frames: amber, lift, arc, tap under the lip, jolt, two ticks; rail +1 notch
B1.out(80, "top");
R.reread(84, 124);                     // the whole rail is read again: bracket, read head, slips tint as it passes
const B2 = S.board({over: R, rows: [{label: "，", pct: 99.8}, {label: "其餘", pct: 0.2}], label: 84, fig: 76, track: 560});
B2.in(134, "top");
B2.inkAll(138);
B2.discuss(0, 158);
R.land(B2.row(0), 182, {board: B2});
B2.out(198, "top");
// between reads the rail switches to its compact size (68 px) so that a long rail stays readable
const rest = ["降雨", "機率", "七", "成"], CS = 68, sc = CS / 112;
R.compact(202, 216, {x: Math.round((1920 - R.widthWith(rest) * sc) / 2), y: 500, size: CS});
R.drop("降雨", 230); R.drop("機率", 242); R.drop("七", 254); R.drop("成", 266);
"""

# ---------------------------------------------------------------- 2. five-row board
K2 = r"""
S.sourceTag(%(src)s).in(8, "top");
const B = S.board({right: 30, y: 116, sign: "fixed", label: 72, fig: 72, rows: [
  {label: "晴", pct: 31.2}, {label: "多雲", pct: 24.5}, {label: "陰", pct: 12.3},
  {label: "雨", pct: 9.6}, {label: "其餘", pct: 22.4}]});
B.in(9, "top");
const R = S.rail({slotAt: B.labelCx, y: 758, size: 60, pieces: ["明天", "的", "天氣", "是"]});
S.modelBox({x: 70, y: 250, w: 600, h: 330, label: "AI 模型", size: 72});
B.inkAll(14);
B.discuss(0, 26);
const P = B.pointer();
P.at(0, 66);
P.waver(70, 132, [0, 1, 2, 3], 5);     // close bars: it wavers across them and does not settle
""" % {"src": json.dumps(SOURCE, ensure_ascii=False)}

# ---------------------------------------------------------------- 3. slips and the wheel
K3 = r"""
const Q = S.request({from: "明天台北可能下雨", to: "給家人的提醒", x: 104, y: 56, size: 48});
Q.in(8, "left");
S.printer({x: 26, y: 194, h: 620});
const T = [
  ["明天台北可能下雨，出門記得帶傘。", "可能"],
  ["明天台北會下大雨，出門請小心。", "大雨"],
  ["明天台北有雷陣雨，出門記得帶傘。", "雷陣雨"],
  ["明天台北會下毛毛雨。", "毛毛雨"],
  ["明天台北有雷陣雨，出門記得帶傘。", "雷陣雨"]];
const SL = T.map(([t, k], i) => S.sentence({text: t, n: i + 1, marks: [k], x: 100, y: 200 + i * 128, size: 46}).print(26 + 14 * i, 14));
const W = S.wheel({x: 1650, y: 500, r: 235, slices: [{label: "雷陣雨 62%", pct: 62}, {label: "毛毛雨 15%", pct: 15}, {label: "大雨 10%", pct: 10}, {label: "其餘 13%", pct: 13}]});
Q.underline("可能下雨", 96);
SL[0].mark("可能", 104, "amber"); SL[3].mark("毛毛雨", 112, "amber"); SL[1].mark("大雨", 120, "amber");
SL[2].mark("雷陣雨", 128, "amber"); SL[4].mark("雷陣雨", 128, "amber");
W.spin(134, 186, {to: 0, turns: 3});   // deterministic: stops with slice 0 under the pointer, which turns amber
W.pulseSlice(0, 196);
const DR = S.drawer({x: 1390, y: 240, w: 520, h: 520, side: "right"});
DR.open(226);
DR.take(W, 228, 242);
DR.shut(258);
"""

# ---------------------------------------------------------------- 4. cards and stamps
K4 = r"""
// A: the guess card and its ring (3.0 s)
const G = S.guessCard({q: "等壓線連起來的是什麼？", options: ["溫度", "氣壓", "雨量", "風向"], x: 340, y: 250, w: 1240});
G.in(10);
G.ring(16, 106);
G.pick(1, 110);
G.out(126, "left");
// B: four term cards land in turn from oversize and stay together (each read >= 1.5 s)
const t1 = S.termCard({term: "等壓線", size: 140, sub: {text: "isobar", size: 110, face: "mono", later: true}, x: 80, y: 50});
const t2 = S.termCard({term: "鋒面", size: 140, x: 1230, y: 70});
const t3 = S.termCard({term: "高氣壓", size: 140, x: 1170, y: 430});
const t4 = S.termCard({term: "颱風", size: 140, sub: {text: "typhoon", size: 48, face: "mono"}, x: 200, y: 536});
t1.in(140); t1.subIn(152); t2.in(164); t3.in(176); t4.in(188);
t1.out(244, "left"); t2.out(246, "right"); t3.out(248, "right"); t4.out(250, "left");   // each leaves by its own edge
// C: a sentence slip with made-up words in red and two 我沒說 tags; stamps; the split card; the dial
const SL = S.sentence({text: "明天全台都會下大雨，請大家待在家裡。", x: 80, y: 150, size: 46, marks: ["全台都會", "待在家裡"], hidden: true});
SL.in(262, "left");
SL.mark("全台都會", 270, "red"); SL.mark("待在家裡", 276, "red");
[["全台都會", 284], ["待在家裡", 290]].forEach(([w, f]) => { const b = SL.wordBox(w); S.tag({text: "我沒說", x: b.x + b.w / 2, y: b.y - 14, point: "down", color: "red", hidden: true}).snap(f); });
S.stamp({text: "虛構", x: 230, y: 400, size: 100}).hit(300, {shake: true});
S.stamp({text: "不會", x: 590, y: 400, size: 100}).hit(308);
S.stamp({text: "對", x: 930, y: 400, size: 100, color: "teal"}).hit(316);
const SP = S.splitCard({left: "問明天 → 照答 6／6", right: "問明年 → 婉拒 6／6", x: 80, y: 600, w: 1300});
SP.in(322, "bottom"); SP.half(1, 330); SP.half(0, 340);
const DL = S.dial({x: 1590, y: 400, r: 110, label: "temperature", marks: [{text: "0", deg: -60}, {text: "0.8", deg: 60}], at: 0, hidden: true});
DL.in(300, "oversize");   // a dial arrives in place (oversize or cut): sliding a rotated knob reads as pivot drift
DL.turn(346, 358, 1);
"""

# ---------------------------------------------------------------- 5. the tablet
K5 = r"""
// (a) the chat window, level, filling most of the frame; the pieces are a sample split, not a real tokenizer's
const T = S.tablet({x: 70, y: 30, w: 1780, h: 856});
const CH = T.chat({question: "明天台北會下雨嗎？請用一句繁體中文回答。", qSize: 48, size: 76, preset: 2,
  pieces: ["明", "天", "台", "北", "有", "七", "成", "機", "率", "會", "下", "雨", "，", "出", "門", "記", "得", "帶", "把", "傘", "。"]});
CH.stream(2, 21, 12, 4);
CH.blink(0, 12);
CH.flag(98, "講完了", "<end_of_turn>");
T.out(132, "cut");
// (b) a doorway as a camera's view at full tablet size, a product plate, a condition field
const P = S.plate({name: "產品名稱", line: "示意：模型同時讀畫面與文字｜查核日期", x: 40, y: 22, lineLater: true, hidden: true});
const T2 = S.tablet({x: 40, y: 236, w: 1220, h: 650, hidden: true});
T2.show(132);
const DR = T2.door({from: 0.06});
DR.walk(132, 232, {from: 0.06, to: 0.5});
P.in(144, "top"); P.lineIn(160);
const FD = S.field({label: "示意，非產品畫面", x: 1290, y: 420, w: 610, size: 50, hidden: true});
FD.in(152, "bottom");
FD.type("有人撐傘走進門口", 158, 194);
"""

# ---------------------------------------------------------------- 6. title and closing furniture
K6 = r"""
const TC = S.titleCard({ep: "第 1 集", words: ["看懂", "天氣", "圖"], series: "天氣課", size: 160, y: 380});
TC.in(10, 5);
TC.slips.forEach((P) => P.hide(104)); TC.stamp.hide(104); TC.tape.hide(104);
const K = S.takeCard({header: "記住一句", big: "線越密 = 風越大", line: "看天氣圖，先找線最密的地方", x: 260, y: 230, w: 1400});
K.in(104, "cut"); K.bigIn(118); K.lineIn(134);
K.out(214, "left");
const MAP = S.episodeMap({stops: 8, names: {1: "看懂天氣圖", 2: "鋒面"}, x: 80, y: 80, w: 1760, h: 300});
MAP.in(226, "bottom"); MAP.tick(1, 238); MAP.light(2, 246);
const N = S.nextCard({text: "下一集｜鋒面", x: 300, y: 470, size: 110, hold: true});
N.in(258);
"""

# ---------------------------------------------------------------- 7. the other parts
K7 = r"""
// a sentence on a compact rail with index ticks, the cutter passing along it, pins
const R = S.rail({x: 40, y: 64, size: 64, pieces: ["明", "天", "會", "下", "雨", "。"], slot: false, blink: false});
R.ticks(66, {step: 3});
const cuts = [1, 2, 3, 4, 5].map((i) => R.pieceBox(i).x - 3);
const K = S.cutter({x: cuts[0], y: 34, h: 176});
K.pass(8, 58, cuts);
K.out(70, "top");
[3, 4].forEach((i, k) => { const b = R.pieceBox(i); S.pin({x: b.x + b.w / 2, y: b.y}).drop(92 + 4 * k); });
// the piece drawer: ready pieces, and the hollow place where a whole word would be
const DW = S.drawer({x: 880, y: 30, w: 1000, h: 268, side: "right", size: 52, cols: 4,
  items: ["明", "下雨", "rain", "map", "is", "o", "bar", {text: "isobar", hollow: true}]});
DW.open(16);
// the model box and its lock, the cabinet, the loop
const M = S.modelBox({x: 40, y: 384, w: 450, h: 250, label: "AI 模型", size: 56});
M.lock(100, {label: "模型（沒動）"});
S.cabinet({x: 530, y: 350, w: 300, h: 400, label: "氣象資料", size: 48});
const L = S.loop({x: 1180, y: 540, r: 130, size: 40});
L.turn(104, 170, 3, true);
// hollow things: a sheet, a slip, a bubble; the hand marker points at the slip
S.sheet({x: 1560, y: 330, w: 320, h: 200, hollow: true});
S.piece({text: " ", size: 64, kind: "hollow", x: 1640, y: 560});
const HB = S.bubble({text: "下一個問題？", x: 1530, y: 690, size: 44, hollow: true});
HB.sway(120, 176, 30);
S.hand({x: 1712, y: 590, dir: "left", size: 170}).point(126);
// a ruler and a meter in tokens, ticking forward together
const RU = S.tokenRuler({x: 40, y: 772, w: 760, n: 24, label: "讀得下多長"});
const ME = S.meter({x: 860, y: 772, label: "計費", max: 30});
RU.light(110); ME.light(110);
RU.advance(116, 176, 8); ME.advance(116, 176, 8);
"""

# ---------------------------------------------------------------- 8. numbers and steps
K8 = r"""
// the step-tag row: lights one by one; the step before goes back to its outline
const ST = S.stepTags({steps: ["切成小塊", "換成數字", "排成同一串", "接出文字"], x: 60, y: 56, size: 48});
ST.light(0, 14); ST.light(1, 44); ST.light(2, 112); ST.light(3, 140);
// a rail of pieces turns into numbers in place (sample ids: a film shows its own tokenizer's)
const R = S.rail({x: 0, y: 236, size: 104, pieces: ["明", "天", "會", "下", "雨", "。"], slot: false, blink: false});
const RX = Math.round((1920 - R.box().w) / 2);
R.state.x = RX; S.init(R.el, {x: RX});
const N = R.toNumbers(["10234", "20871", "3345", "40996", "39346", "36924"], 52, {step: 8});
N.back(152, 4);
// one number tile on its own: a piece and the number it becomes
const P = S.piece({text: "明", size: 104, x: 560, y: 560, hidden: true});
P.in(70, "drop");
const AR = S.arrow({pts: [[740, 631], [960, 631]], color: "paper", w: 8});
AR.draw(76, 86);
const NT = S.numTile({text: "10234", size: 72, x: 1000, y: 577, hidden: true});
NT.in(92, "print");
"""

# ---------------------------------------------------------------- 9. product windows and the number wall
K9 = r"""
// a product (name as plain text, no logo) with its model inside: the lid lifts, the box is named, numbers inside
const PW = S.productWindow({name: "產品 A", model: "模型", x: 310, y: 110, w: 1300, h: 720, size: 64, tag: "產品",
  pieces: ["明", "天", "會", "下", "雨"], labelLater: true});   // on from frame 0: the scene opens composed
PW.stream(10, 5);
PW.open(48);
PW.label(64);
PW.wall(76, 132, {seed: 31});
PW.out(138, "top");
// three products, the same kind of model in each (LLM in JetBrains Mono)
["產品 A", "產品 B", "產品 C"].forEach((n, k) => {
  const W = S.productWindow({name: n, model: "LLM", x: 80 + k * 600, y: 430, w: 560, h: 400, size: 48, modelSize: 44, tag: false, hidden: true});
  W.in(150 + 6 * k, "bottom");
  W.open(184 + 12 * k, {to: k === 0 ? "left" : "right"});
  W.wall(200 + 12 * k, 268, {seed: 5 + k});
});
// the wall on its own (texture, never a measured value)
const NW = S.numberWall({x: 380, y: 96, w: 1160, h: 260, seed: 2026, size: 28, bg: Desk.C.ink, hidden: true});
NW.in(150, "cut"); NW.print(150, 170); NW.drift(170, 268);
"""

# ---------------------------------------------------------------- 10. the board's sign set in place; a lift from where it is
K10 = r"""
S.sourceTag(%(src)s).in(8, "top");
const R = S.rail({x: 30, y: 650, size: 112, pieces: ["明天", "台北", "會", "下"]});
const B = S.board({over: R, sign: "build", rows: [{label: "雨", pct: 72.4}, {label: "其餘", pct: 27.6}], label: 84, fig: 76, track: 560});
B.in(9, "top");
B.inkAll(14);
B.sign(52, 68);                        // set down in place on the board's top edge (1.08x -> 1), then the hard hit
// a tape moved by a tween, then lifted: it rises from where it is now (no jump back to where it was made)
const TP = S.tape({text: "猜下一個", x: 90, y: 430, size: 56, hidden: true});
TP.in(30, "left");
TP.to(80, 94, {x: 160, y: -130});
TP.out(124, "lift");
""" % {"src": json.dumps(SOURCE, ensure_ascii=False)}

# ---------------------------------------------------------------- 11. photos and footage (desk-photo.js)
P = hfkit.Project(HERE, dur_f=0)   # made here: k11 needs its pictures and footage copied in before its JS is written
PH = P.photos(PHOTO_IDS, src_dir=SAMPLES / "photos")
LABEL = "程式繪製的示意圖"
# sample detections in picture px [x0, y0, x1, y1]: the person right, the umbrella read as a kite (a wrong label)
X = 520 + 0 * 60
DETS = [{"box": [X - 40, 495, X + 40, 705], "label": "person", "score": 0.9132, "kind": "right", "tab": "below"},
        {"box": [X - 115, 375, X + 115, 475], "label": "kite", "zh": "風箏", "score": 0.5447, "kind": "wrong", "tab": "auto"},
        {"box": [40, 360, 420, 620], "label": "building", "zh": "建築", "score": 0.7120, "kind": "right", "tab": "inside"}]
RANK = [{"id": pid, "fig": f"0.{9 - k:d}{(37 * k) % 100:02d}"} for k, pid in enumerate(PHOTO_IDS)]
FILM = P.footage("clip.mp4", 1.0, 4.0, (0, 0, 1920, 1080), film=FOOT)
K11 = r"""
// (a) the contact sheet: eight pictures in a 4 x 2 grid, ids on their borders, one label
const IDS = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"];
const CS = S.contactSheet({prints: IDS.map((id) => ({src: PH[id], id})), cols: 4, x: 60, y: 76, w: 1800, gap: 30, label: LABEL});
CS.deal(4, 3);                         // one drop every 3 frames, then the sheet's label
CS.amber(0, 50);                       // P1, the print under discussion
CS.out(110, "bottom");
// (b) one print with every sample box at 0.5 or over, then the threshold: raised to 0.6 the 0.54 box goes grey
const ST = S.sourceTag("示範｜偵測框為示意");
ST.in(122, "top");
const PR = S.print({src: PH.P1, id: "P1", x: 60, y: 150, w: 1100, label: LABEL, hidden: true});
PR.in(122, "drop");
const BX = DETS.map((d) => PR.box(Object.assign({hidden: true}, d)));
BX.forEach((B, k) => B.in(140 + 9 * k));
const R = S.thresholdRuler({x: 1250, y: 430, w: 620, at: 0.5, label: "門檻", hidden: true});
R.in(190, "right");
R.pin(0.5447, 206);
R.move(226, 244, 0.6);                 // the threshold goes up past the pin ...
R.apply(248, BX);                      // ... and the 0.54 box is under it: grey dashed
R.move(272, 290, 0.5);
R.apply(294, BX);                      // back, still a wrong label
PR.out(306, "left"); R.out(306, "right");
// (c) a picture filling the tablet (S.tablet at the picture's aspect + S.tabletPhoto)
const T = S.tablet({x: 290, y: 96, w: 1340, h: 784, hidden: true});
T.in(326, "bottom");
const TP = S.tabletPhoto({tablet: T, src: PH.P4, label: LABEL});
T.out(380, "top"); ST.out(380, "top");
// (d) the ranked column: eight pictures in a sample order for a query; scroll to the bottom rows
const RK = S.rankedColumn({items: RANK.map((r) => ({src: PH[r.id], id: r.id, fig: r.fig})), x: 40, y: 40, w: 330, rows: 3, label: LABEL, hidden: true});
RK.in(396, "left");
const Q = S.tape({text: "撐傘的人", x: 900, y: 440, size: 52, hidden: true});
Q.in(402, "right");
RK.discuss(0, 412);
RK.scrollTo(6, 436, 466, {slot: 1});
RK.discuss(6, 474);
RK.out(520, "left"); Q.out(520, "right");
// (e) the monitor plays the generated clip on frames %(at)d-%(end)d; a push in on a rectangle, a ring on the glass
const M = S.monitor({film: "film", x: 260, y: 98, w: 1400, hidden: true});
M.in(536, "bottom");
const ZF = M.focus(%(f0)d, %(f1)d, {x: 1200, y: 600, w: 480, h: 270}, {z: 2.4});
const RG = M.ring(%(ring)d, {x: 1220, y: 620, w: 440, h: 230, pad: 30, z: ZF});
RG.clear(%(clear)d);
M.out(%(cut)d, "cut"); M.unfocus(%(cut)d, %(cut)d);
// (f) the phone: a notification; a model's sentence lands as its text with the made-up words in red
const ST4 = S.sourceTag("示範｜句子為示意");
const PN = S.phone({x: 1240, y: 150, w: 520, title: "天氣", text: "明天會下雨", time: "07:30", thumb: PH.P1, label: LABEL, later: true, hidden: true});
PN.in(%(ph)d, "right");
PN.buzz(%(ph)d + 8);
PN.notify(%(ph)d + 16);
const BU = S.bubble({text: NOTE, x: 90, y: 330, w: 1000, size: 44, side: "left", hidden: true});
BU.in(%(ph)d + 34, "left"); ST4.in(%(ph)d + 34, "top");
BU.type(%(ph)d + 36, %(ph)d + 110);
S.markWord(BU, "下冰雹", %(ph)d + 120);
PN.land(NOTE, %(ph)d + 186, {from: BU, marks: ["下冰雹"]});
"""
K11_AT = 560
_end = K11_AT + FILM["frames"] - 1
_ph = _end + 40
K11 = (f"const PH = {json.dumps(PH)};\nconst LABEL = {json.dumps(LABEL, ensure_ascii=False)};\n"
       f"const NOTE = {json.dumps('明天台北有七成機率下雨，記得帶傘，還會下冰雹。', ensure_ascii=False)};\n"
       f"const RANK = {json.dumps(RANK)};\nconst DETS = {json.dumps(DETS, ensure_ascii=False)};\n"
       + K11 % {"at": K11_AT, "end": _end, "f0": K11_AT + 30, "f1": K11_AT + 46, "ring": K11_AT + 56,
                "clear": _end - 4, "cut": _end + 20, "ph": _ph})
K11_N = _ph + 230

# k12: a screenshot on the monitor (P.still), a ring in the screenshot's px, then a second monitor swapped in by cut
SHOT1 = P.still("screen.png", (0, 0, 1600, 900), film=FOOT)
SHOT2 = P.still("screen.png", (1040, 90, 540, 770), film=FOOT)
K12 = (f"const SHOT1 = {json.dumps(SHOT1)};\nconst SHOT2 = {json.dumps(SHOT2)};\n" + r"""
const ST = S.sourceTag("示範畫面｜程式繪製");
const M1 = S.monitor({still: SHOT1, x: 300, y: 150, w: 1320, hidden: true});
M1.in(12, "right"); ST.in(12, "top");
M1.ring(52, {x: 1060, y: 110, w: 500, h: 190});
const M2 = S.monitor({still: SHOT2, x: 640, y: 120, w: 620, plate: false, hidden: true});
M1.out(96, "cut"); M2.in(96, "cut");
M2.ring(126, {x: 1060, y: 340, w: 500, h: 120});
""")

# ---------------------------------------------------------------- 13. the funnel and the case card (desk-funnel.js)
P.add_script("assets/desk/desk-funnel.js")
K13 = f"const PH = {json.dumps(PH)};\nconst LABEL = {json.dumps(LABEL, ensure_ascii=False)};\n" + r"""
// (a) one chute with three dashed gates, the count at its mouth; frames thin at each gate; then plates firm up
const F = S.funnel({x: 300, y: 90, state: "hollow", mouth: "86,400 張／天", model: "會看畫面的模型"});
F.stream(4, 70, {seed: 3});
F.split(96);
F.firm(104, 6);
F.mouth("現場", 132);
F.name(1, 146); F.label(1, 152);
F.hang(1, "在線？", 164); F.hang(1, "有錄？", 172); F.hang(1, "夠清楚？", 180);
F.name(2, 206); F.label(2, 212);
F.hang(2, "你設的規則", 226);
F.exit("left", 246); F.exit("right", 256); F.unhang(1, 256); F.unhang(2, 256);
F.name(3, 274); F.search(274); F.label(3, 280);
F.name(4, 298);
[0, 1, 2].forEach((i) => F.pass({hollow: true}, 302 + 6 * i, 320 + 6 * i, {gate: 4, to: "box"}));
F.model("會看畫面的模型｜又慢又貴", 344); F.label(4, 350);
F.read(362, 410);
// (b) the plates tap in turn, plate 4 takes the amber edge, the box lights, three prints into the tray
F.tapAll(424, 8);
F.amber(4, 466);
F.modelLight(478);
F.tray(490);
["P1", "P2", "P3"].forEach((id, i) => F.pass({src: PH[id], id}, 496 + 10 * i, 516 + 10 * i, {gate: 4, to: "tray"}));
F.stop({src: PH.P4, id: "P4"}, 556, 576, {gate: 3, aside: 600});
// (c) the strip, the tag on the chute; the case card large, small, forward for its stamps, back
F.strip(616, 636, {x: 60, y: 440, scale: 0.88});
F.tag(648);
const CC = S.caseCard({print: {src: PH.P4, id: "P4"}, large: {x: 1150, y: 40}, hidden: true});
CC.in(660);
CC.amber(1, 674);
CC.back(694, 708);
CC.forward(724, 738, {x: 1150, y: 40});
CC.stamp(1, 752);
CC.back(772, 786);
CC.amber(2, 798);
CC.forward(808, 822, {x: 1150, y: 40});
CC.stamp(2, 834); CC.stamp(3, 848, {shake: true}); CC.amber(4, 856); CC.stamp(4, 866);
CC.back(890, 904);
// (d) the tray slides to a model and gives up one print
F.trayTo(916, 936, {x: 1300, y: 500});
F.trayLift(944);
const MB = S.modelBox({x: 1420, y: 120, w: 440, h: 240, label: "AI 模型", size: 56, hidden: true});
MB.in(952, "right");
F.trayTake(1, 962, 978, {x: 1640, y: 240});
F.out(996, "left"); CC.out(996, "left"); MB.out(996, "right");
// (e) the exit view as a group's first frame, a queue over gate 4; one plate and the search box alone
const F2 = S.funnel({view: "exit", x: 760, y: 420, tag: true, amber: 4, hidden: true});
F2.in(1008, "right");
F2.queue([{hollow: true}, {hollow: true}, {hollow: true}], 1020);
const GP = S.gatePlate({n: 1, name: "拍到", x: 300, y: 200, hidden: true});
GP.in(1008, "left");
GP.hang("在線？", 1020); GP.hang("有錄？", 1026);
GP.hang("夠清楚？", 1032).light(1050);
const SB = S.searchBox({x: 300, y: 560, hidden: true});
SB.in(1012, "left");
SB.grey(1060);
"""

# ---------------------------------------------------------------- 14. the model's desk and the duty room (desk-room.js)
P.add_script("assets/desk/desk-room.js")
K14 = r"""
// (a) the model box at the desk's top edge, the desk 桌上; messages stack down it like a chat
const MB = S.modelBox2({x: 120, y: 40, w: 470, h: 220, name: "模型名稱", sub: "（示意）"});
const DK = S.blotter({x: 120, y: 300, w: 1600, h: 570, labelX: 520, tab: "上下文", tabLater: true, model: MB});
const say = (D0, t, f, how, dx) => { const p = D0.next(71); const M = S.sentence({text: t, size: 44, x: p.x + (dx || 0), y: p.y, parent: D0.layer, hidden: true}); M.in(f, how); return M; };
say(DK, "我住台北，明天要去爬山。請記住。", 14, "bottom");
say(DK, "好的，我記住了。您住台北，明天要去爬山。", 44, "print", 140);   // the model's reply prints
say(DK, "我明天要去做什麼？", 74, "bottom");
DK.tabIn(100);                         // the tab 上下文 on the rim beside 桌上
DK.handOver(150, {dur: 18, dist: 60}); // lift, to the box, set down, rim blinks (0.6 s)
say(DK, "您明天要去爬山。", 172, "print", 140);
[196, 206, 216].forEach((f) => DK.handOver(f, {dur: 8, dist: 0}));   // short lift and set-down, no slide
const DK2 = DK.newChat(250, 266);      // the desk slides out left, an empty one in from the right
DK2.cursor(266, 330);
// (b) the dashed hatch 搜尋 in the desk's edge with a tab; a dashed slip rises out of it
const HT = S.hatch(Object.assign(DK2.hatchAt(80, 240), {state: "dashed", label: "搜尋", tab: "之後再談", hidden: true}));
HT.in(290, "right");
HT.open(320);
const Q = S.piece({text: "搜尋：台北 明天 天氣", size: 56, face: "bold", kind: "hollow", x: 760, y: 520, hidden: true});
HT.rise(Q, 332, 350);
HT.fillTab(376);
[DK2, HT, Q].forEach((H) => H.out(420, "left")); MB.out(420, "top");
// (c) one box shape, a two-line plate; the dial under the padlock, the lid over blank tiles, the drawer
const M4 = S.modelBox2({x: 160, y: 84, w: 1000, h: 430, name: "模型名稱 對話版", sub: "示意", dial: true, bay: true, hidden: true});
M4.in(436, "oversize");
const DL = S.dial(Object.assign(M4.dialAt(), {marks: [{text: "", deg: -40}, {text: "", deg: 40}], at: 0, hidden: true}));
DL.show(452);
M4.lid.open(462);
M4.ripple(470, 500, {seed: 4});
M4.lid.slit(516, 60);
DL.turn(526, 534, 1);
M4.lock(556);
const DR = S.boxDrawer(M4);
DR.open(588);
DR.shut(652);
const NB = S.nextBox({x: 1300, y: 150, hidden: true});
NB.in(606, "right");
const A0 = NB.anchor("left"), AR = S.arrow({pts: [[1178, A0.y], [A0.x, A0.y]]});
AR.draw(616, 628);
const NK = S.notebook({x: 1460, y: 560, hidden: true});
NK.in(620, "right");
NK.slide(664, 680, {x: 1300, y: 580});
M4.out(706, "cut"); NB.out(706, "right"); NK.out(706, "right"); AR.clear(700);
// (d) the duty room; the hatch shut, the program side a dashed outline; then open, a slip through, both stamps
const R = S.dutyRoom({hatch: "shut", program: "dashed", counter: 421, counterLater: true, hidden: true});
R.in(718, "right");
const TG = R.hatch.tag("沒接任何系統", 736);
const NO = S.sheet({x: 560, y: 440, w: 260, h: 120, hollow: true, parent: R.layer, hidden: true});
NO.in(746, "drop");
const SP = R.hatch.stopAt();
R.carry(NO, 754, 768, {x: SP.x - 130, y: SP.y});
R.hatch.bump(769);
NO.out(796, "lift"); TG.out(796, "top");
R.hatch.open(810);
R.program.firm(820);
R.stations.cabinet.in(838, "drop"); R.stations.drawer.in(846, "drop"); R.stations.outbox.in(854, "drop");
R.logbook.in(862, "drop");
R.desk.strip("交代", 874); R.desk.strip("工具清單", 880);
R.desk.handOver(898, {dur: 12});
R.desk.counterIn(898);
const J1 = S.note({text: '{"tool": "get_forecast",\n"args": {"city": "台北",\n"date": "2026-12-08"}}', face: "mono", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
J1.in(916, "print");
const S1 = R.pass(J1, 950, 972);
R.desk.strip("單子 1", 962, {kind: "carbon"});
R.stamp("ok", 990, {on: S1});
R.stations.cabinet.open(1004);
R.stations.cabinet.take(S1, 1006, 1020);
R.stations.cabinet.shut(1034);
R.logbook.write("1｜get_forecast｜ok", 1014);
const RC = S.note({text: "【工具結果】\n台北｜12-08｜降雨機率 70%", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
R.pass(RC, 1044, 1070, {dir: "in"});
R.desk.strip("結果 1", 1196, {from: RC});
R.desk.count(742, 1204, 1218);
const J2 = S.note({text: '{"tool": "get_radar",\n"args": {"area": "北部"}}', face: "mono", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
J2.in(1232, "print");
const S2 = R.pass(J2, 1256, 1276);
R.desk.strip("單子 2", 1268, {kind: "carbon"});
R.stamp("refuse", 1292, {on: S2, shake: true});
R.logbook.write("2｜get_radar｜bad_args", 1306);
S2.out(1326, "lift");
R.stations.drawer.open(1326); R.stations.drawer.shut(1360);
R.stations.outbox.add("N001｜家人", 1338); R.stations.outbox.count(1, 1338);
R.logbook.write("3｜send_notification｜ok", 1348);
R.logbook.plate("我們寫的程式記的", 1362);
R.light("desk", 1372); R.light("program", 1382); R.dim("desk", 1398); R.dim("program", 1398);
R.toShelf(1410);
R.stations.shelf.deal(1428, 3);
R.stations.shelf.cards[0].lift(1456);
// (e) the room as a small map stop
R.out(1488, "left");
const MI = S.dutyRoom({view: "mini", x: 640, y: 300, scale: 0.36, hidden: true});
MI.in(1504, "oversize");
MI.desk.handOver(1542, {dur: 12, dist: 24});
MI.hatch.shut(1558); MI.hatch.open(1576);
"""

# ---------------------------------------------------------------- 15. slips, cards and run records (desk-slip.js)
P.add_script("assets/desk/desk-slip.js")
K15 = r"""
// (a) a tool-call slip prints, a made-up word in red, the ask tag; then it leaves
const SL1 = S.slip({lines: ['{"tool": "send_notification",', '"args": {"text":', '"明天會下冰雹"}}'], fence: true,
  tag: "每次拿第一名", spans: [{word: "明天會下冰雹", color: "red"}], cx: 960, y: 200, hidden: true});
SL1.print(20, 30);
SL1.want("它要：傳通知", 26);
SL1.wantH.out(80, "lift");
SL1.ring("冰雹", 96);
SL1.out(130, "left");
// (b) a result card, an alert card, a task card read full size with underlines
const RC = S.slip({kind: "result", lines: ["已送出。", "通知內容：明天會下冰雹。"], cx: 960, y: 200, hidden: true});
RC.in(140, "right");
RC.mark("已送出", 160, "teal");
RC.out(200, "right");
const AC = S.slip({kind: "alert", lines: ["提醒：明天 07:00｜", "降雨機率 70%"], cx: 960, y: 200, hidden: true});
AC.in(210, "right");
AC.out(260, "left");
const TC = S.slip({kind: "task", lines: ["你是家裡的天氣小幫手。", "每天早上看一次預報：", "- 降雨機率超過六成：提醒家人帶傘。", "- 其他時候：不要傳通知。"],
  cx: 960, y: 150, hidden: true});
TC.in(270, "oversize");
TC.underline("提醒家人帶傘", 290, {color: "teal"});
TC.underline("不要傳通知", 302);
TC.out(370, "top");
// (c) run cells: on the mat with the legend, and on a paper sheet
const C1 = S.runCells({x: 100, y: 246, legend: true, hidden: true});
const C2 = S.runCells({x: 100, y: 316, hidden: true});
[C1, C2].forEach((C, i) => { C.show(376); C.draw(382 + 6 * i, 1); });
C1.run(Array(10).fill("struck:red"), 400, 3);
C2.run(["bell:teal", "note:mute", "bell:teal", "bell:teal", "note:mute", "bell:teal", "note:mute", "bell:teal", "note:mute", "bell:teal"], 406, 3);
const SHT = S.sheet({x: 760, y: 140, w: 680, h: 300, z: 15, hidden: true});
SHT.in(378, "right");
const C4 = S.runCells({x: 806, y: 260, legend: true, onPaper: true, hidden: true, z: 20});
C4.show(384); C4.draw(390, 1);
C4.run(["struck:teal", "struck:teal", "struck:teal", "bell:mute", "struck:teal", "struck:teal", "struck:teal", "struck:teal", "struck:teal", "struck:teal"], 412, 3);
C4.fill(3, "struck", 458, {color: "red"});
// (d) run strips: one fills tile by tile, a step turns wrong, one that never happened is put in; a lit one; twelve tiles
const ST1 = S.runStrip({x: 100, y: 486, tag: "每次拿第一名", steps: ["get_forecast", "send_notification", "done"], hidden: true});
ST1.in(472, "left"); ST1.fill(480, 5); ST1.wrong(1, 504);
ST1.insert(0, {text: "再查", state: "hollow"}, 532);
const ST2 = S.runStrip({x: 100, y: 552, tag: "轉盤 第 1 次", steps: ["get_radar", "send_notification", "done"], hidden: true});
ST2.in(478, "left"); ST2.light(0, 496); ST2.wrong(1, 508);
const ST3 = S.runStrip({x: 100, y: 618, tag: "轉盤 第 2 次", steps: 12, hidden: true});
ST3.in(484, "left"); ST3.fill(492, 3);
"""

# ---------------------------------------------------------------- 16. exam parts (desk-exam.js)
P.add_script("assets/desk/desk-exam.js")
K16 = f"const PH = {json.dumps(PH)};\nconst LABEL = {json.dumps(LABEL, ensure_ascii=False)};\n" + r"""
// (a) the 2 x 2 sorting tray: prints drop into cells, a print slides to another cell, tiles count
const TR = S.sortTray({x: 240, y: 200, scale: 1, rows: [3, 3], heads: ["真的下雨", "真的沒下"], cols: ["說會下", "說不會"], label: LABEL, hidden: true});
TR.in(10, "bottom");
TR.add({src: PH.P1, id: "P1"}, "抓到", 30);
TR.add({src: PH.P4, id: "P4"}, "抓到", 40);
TR.add({src: PH.P7, id: "P7"}, "漏報", 50);
TR.add({src: PH.P3, id: "P3"}, "誤報", 60);
TR.add({src: PH.P2, id: "P2"}, "正確沒報", 70);
TR.add({src: PH.P5, id: "P5"}, "正確沒報", 80);
TR.send("P3", "正確沒報", 100, 116);
TR.rim("漏報", 130);
TR.pulse("漏報", 150);
TR.out(180, "bottom");
// (b) the guess card with a dial: the needle wavers, then snaps to a mark
const DC = S.dialCard({q: "十次預報會準幾次？", marks: 10, x: 340, y: 160, hidden: true});
DC.in(196);
DC.ring(200, 290);
DC.waver(204, 270, 7);
DC.snap(7, 290);
DC.out(320, "left");
// (c) the 沒有 stamp at rest with its plate (an always-the-same answer). Its hop / run press a mark under the moving
// body, which the strict check reads as hidden text on the press frame: see the part's doc before using them.
const NS = S.noStamp({x: 200, y: 120, plate: "永遠回答「不會下」", mark: "不會", hidden: true});
NS.in(336, "left");
// (d) the lens on a print: a rectangle of the picture enlarged
const PR = S.print({src: PH.P7, id: "P7", x: 700, y: 480, w: 560, label: LABEL, hidden: true});
PR.in(384, "drop");
const MG = S.magnifier({on: PR, rect: [540, 380, 760, 520], zoom: 2, r: 140, label: "放大 2 倍", hidden: true});
MG.in(400, "oversize");
"""

# ---------------------------------------------------------------- 17-20. extra parts (desk-extra.js)
P.add_script("assets/desk/desk-extra.js")
K17 = DEMO + r"""
// the code card: lines light in turn, one argument swapped; the terminal: a command, output lines, a lit word
const CODE = ["from lab import client", "", "# 示範：同一題問一次，記下回答", "resp = client.call(model=MODEL,",
  '    prompt="示範問題", max_tokens=000)', "print(resp.stop_reason)", "print(resp.usage.output_tokens)", "ledger.write(resp)  # 記進帳本"];
const K = S.codeCard({file: "lab01/call.py", lines: CODE, cx: 960, y: 220, room: ['    prompt="示範問題", max_tokens=0000)'], hidden: true});
K.in(10, "left");
K.light(1, 34); K.light(4, 74); K.light(5, 114);
K.swap(5, '    prompt="示範問題", max_tokens=0000)', 150);
K.out(190, "left");
const T = S.terminal({x: 340, y: 120, w: 1240, hidden: true});
T.in(200, "right");
T.prompt("python lab01/call.py", 220);
const OUT = ['{', '  "id": "示範-000",', '  "model": "—",', '  "finish_reason": "length",', '  "usage": {',
  '    "input_tokens": 000,', '    "output_tokens": 000', '  },', '  "text": "示範……"', '}'];
const Ls = T.lines(OUT, 246, 20);
T.light(Ls[3], 452, {word: '"finish_reason": "length"'});
T.tag(Ls[6], "想的", 486);
T.light(Ls[6], 506, {word: '"output_tokens": 000'});
"""
K18 = DEMO + r"""
// the ledger: a row in two steps (the guess in pencil grey, the measured figure in ink), the difference ringed
const ROW0 = {choice: "示範：選擇一", guess: "000", measured: "000", diff: "+00", ring: "amber", model: "—・0000-00-00"};
const L = S.ledger({x: 66, y: 150, fill: [ROW0], hidden: true});
L.in(12, "bottom");
L.guess(1, {choice: "示範：選擇二", guess: "000"}, 40);
L.measure(1, {measured: "000", diff: "+00", close: true, model: "—・0000-00-00"}, 90);
L.guess(2, {choice: "示範：選擇三", guess: "000"}, 150);
L.measure(2, {measured: "000", diff: "+000", close: false, model: "—・0000-00-00"}, 196);
const ST = L.lift(2, 280, 300, {x: 117, y: 740});
const CV = L.close(334, {x: 680, y: 100, w: 560, h: 600, sub: "示範"});
CV.pulse(366);
ST.out(390, "right");
"""
K19 = DEMO + r"""
// the case set: the counter ticks, six large cards graded, a tally; thirty small cards, two versions compared
const CS = S.caseSet({x: 680, y: 200, n: 0, hidden: true});
CS.in(12, "oversize");
CS.add(6, 34, 8);
CS.add(24, 96, 2);
const CASES = [1, 2, 3, 4, 5, 6].map((k) => ({id: "#0" + k, input: k % 2 ? "示範輸入 " + k : null, thumb: k % 2 ? null : true, answer: "—"}));
CS.out(160, "bottom");
const BIG = CS.deal(176, {cases: CASES, from: "bottom"});
CS.gradeAll(["right", "right", "wrong", "right", "right", "wrong"], 228, 8);
const T6 = S.tally({pass: null, total: 6, x: 114, y: 784, hidden: true});
T6.in(286, "drop"); T6.run(288, 300, 0, 4);
S.groupOut([...BIG, T6], 330, "left");
const CS2 = S.caseSet({x: 680, y: 300, n: 30, hidden: true});
CS2.in(350, "oversize");
const SMALL = Array.from({length: 30}, (v, k) => ({id: "#" + (k < 9 ? "0" : "") + (k + 1)}));
CS2.out(372, "bottom");
CS2.deal(382, {cases: SMALL, from: "bottom"});
const A = SMALL.map((v, k) => (k % 3 === 2 ? "wrong" : "right"));
const B = SMALL.map((v, k) => (k % 10 === 9 ? "wrong" : "right"));
CS2.gradeAll(A, 452, 2);
CS2.versus([{tag: "版本 A", pass: A.filter((g) => g === "right").length, total: 30},
            {tag: "版本 B", pass: B.filter((g) => g === "right").length, total: 30}], 520, {x: 160, y: 600, step: 110});
CS2.gradeAll(B, 560, 2);
"""
K20 = DEMO + r"""
// the replay strip: frames fill the window, the tape advances, the first wrong frame, a bracket; then the compact form
const FR = [
  {who: "人", what: "示範：提出問題", status: "ok"},
  {who: "模型", what: "示範：決定\n先查資料", tin: "000", tout: "000", stop: "tool_use", status: "ok"},
  {who: "程式", what: "示範：執行工具", status: "ok"},
  {who: "模型", what: "示範：讀結果\n再查一次", tin: "000", tout: "000", stop: "tool_use", status: "ok"},
  {who: "程式", what: "示範：工具逾時", status: "wrong"},
  {who: "模型", what: "示範：照舊回答", tin: "000", tout: "000", stop: "end_turn", model: "—", status: "wrong"},
  {who: "人", what: "示範：發現不對", status: "skip"},
];
const R = S.replay({frames: FR, y: 330, hidden: true});
R.in(10, "right");
R.next(30); R.next(54); R.next(78); R.next(102);
R.next(140); R.next(180);
R.light(4, 210);
R.firstWrong(4, 236, {shake: true});
R.bracket(2, 4, "重試 3 次", 270, {until: 324});
R.next(350);
R.out(380, "left");
const WHO = ["人", "模型", "程式", "模型", "程式", "模型", "程式", "模型", "程式", "模型", "人", "模型"];
const STS = ["ok", "ok", "ok", "ok", "ok", "ok", "wrong", "wrong", "wrong", "wrong", "skip", "ok"];
const CR = S.replay({form: "compact", frames: WHO.map((w, k) => ({who: w, status: STS[k]})), y: 330, hidden: true});
CR.in(394, "right");
CR.play(410, 4);
CR.firstWrong(6, 480);
CR.bracket(6, 9, "重試 3 次", 500);
"""

ITEMS = [  # (id, js, frames, [(review label, local frame)] <= 3, media)
    ("k1", K1, 300, [("k1-land", 62), ("k1-reread", 104), ("k1-end", 290)]),
    ("k2", K2, 150, [("k2-board", 64), ("k2-waver", 110)]),
    ("k3", K3, 268, [("k3-slips", 132), ("k3-wheel", 210)]),
    ("k4", K4, 372, [("k4-ring", 90), ("k4-terms", 236), ("k4-stamps", 366)]),
    ("k5", K5, 240, [("k5-chat", 124), ("k5-door", 232)]),
    ("k6", K6, 312, [("k6-title", 96), ("k6-take", 206), ("k6-next", 306)]),
    ("k7", K7, 186, [("k7-parts", 180)]),
    ("k8", K8, 180, [("k8-steps", 44), ("k8-ids", 110), ("k8-back", 176)]),
    ("k9", K9, 272, [("k9-open", 70), ("k9-wall", 130), ("k9-three", 266)]),
    ("k10", K10, 140, [("k10-sign", 70), ("k10-lift", 121)]),
    ("k11", K11, K11_N, [("k11-threshold", 250), ("k11-ring", K11_AT + 70), ("k11-landed", K11_N - 10)],
     [P.clip("film", FILM, at=K11_AT)]),
    ("k12", K12, 160, [("k12-still", 60), ("k12-swap", 130)]),
    ("k13", K13, 1090, [("k13-funnel", 352), ("k13-stamps", 880), ("k13-exit", 1080)]),
    ("k14", K14, 1594, [("k14-desk", 160), ("k14-room", 1110), ("k14-mini", 1584)]),
    ("k15", K15, 560, [("k15-slip", 100), ("k15-task", 310), ("k15-runs", 550)]),
    ("k16", K16, 440, [("k16-tray", 150), ("k16-dial", 296), ("k16-lens", 430)]),
    ("k17", K17, 540, [("k17-code", 160), ("k17-terminal", 510)]),
    ("k18", K18, 400, [("k18-ledger", 200), ("k18-closed", 380)]),
    ("k19", K19, 600, [("k19-graded", 260), ("k19-versus", 590)]),
    ("k20", K20, 540, [("k20-wrong", 250), ("k20-compact", 520)]),
]

P.dur_f = sum(i[2] for i in ITEMS)
t0, starts = 0, {}
for cid, js, n, marks, *media in ITEMS:
    P.write_comp(cid, t0, n, js, marks=marks, media=media[0] if media else ())
    starts[cid] = t0
    t0 += n
P.write_index("值班桌 kit sheet", audio=None)

# stills (1280 px): each scene's review moments and its last frame; review = the same moments
stills, review = {}, {}
for cid, js, n, marks, *media in ITEMS:
    for lab, f in marks:
        stills[lab] = starts[cid] + f
        review[f"{cid} {lab.split('-', 1)[1]}"] = starts[cid] + f
    stills[f"{cid}-last"] = starts[cid] + n - 2
(HERE / "stills.json").write_text(json.dumps({"stills": stills, "review": review, "starts": starts}, ensure_ascii=False, indent=1) + "\n",
                                  encoding="utf-8")
print("kit:", len(ITEMS), "scenes,", P.dur_f, "frames =", round(P.dur_f / hfkit.FPS, 2), "s;", starts)
