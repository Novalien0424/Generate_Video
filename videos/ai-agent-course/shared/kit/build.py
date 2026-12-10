"""Kit sheet of 值班桌: the corrected reference every group copies. Silent; one scene per item, built only from
shared/lib (Desk.*). It is not part of a film; its frames are typed here because it has no narration.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/ai-agent-course/scripts/hfgroup.py kit     # build + sync + check + review + stills

k1 landing and re-read · k2 five-row board · k3 slips and the wheel · k4 cards and stamps · k5 the tablet ·
k6 title and closing furniture · k7 the other parts (cutter, drawer, ticks, pins, lock, cabinet, hollow things,
ruler, meter, hand, loop) · k8 numbers and steps (number tiles, a rail turning into its token ids, the step-tag row) ·
k9 product windows with the model inside and the signed-decimal wall · k10 the board's sign set in place, and a lift
from where an element is (episode 3's one-off components, folded into the library 2026-12-09) · k12 a portal screenshot on the monitor and a monitor swap by cut · k13 the funnel and the case card (desk-funnel.js, opt-in: episodes 2 and 7) · k11 photos and real
footage (desk-photo.js, 2026-12-09): contact sheet, print with detector boxes, threshold ruler, picture on the tablet,
ranked column, the monitor playing a blurred VORTEX recording (a push in on the control, a ring on its glass), the
phone and its banner (the made-up word in red). k14 the model's desk and the duty room (desk-room.js, opt-in:
episodes 4–10 and 13): the desk, its hand-over and new chat, the dashed hatch, the two-line model box with its dial,
lid, padlock and drawer, the dashed next version and notebook, episode 9's duty room (shut → open, a slip through the
hatch, both stamps, a result back, the stations, the shelf) and the mini view for episode 13's map.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "py"))
import hfkit  # noqa: E402

SOURCE = "實測｜Gemma 3 12B（公開模型，本機）｜2026-12-08｜不同模型，數字不同"

# ---------------------------------------------------------------- 1. landing and re-read
K1 = r"""
// the rail, full size (104 px), with the slot and its amber cursor; the board lands directly above the slot end
const R = S.rail({x: 30, y: 650, size: 112, pieces: ["台灣", "最高的", "山", "是"]});
const B1 = S.board({over: R, rows: [{label: "玉", pct: 91.3}, {label: "其餘", pct: 8.7}], label: 84, fig: 76, track: 560});
B1.in(9, "top");                       // within 0.3 s of the cut
const f1 = B1.inkAll(14);              // bars inked to scale after the labels; each figure prints as its bar finishes
B1.discuss(0, 34);
R.land(B1.row(0), 62, {board: B1});    // 13 frames: amber, lift, arc, tap under the lip, jolt, two ticks; rail +1 notch
B1.out(80, "top");
R.reread(84, 124);                     // 全部重讀: bracket, read head, slips tint as it passes, bracket retracts
const B2 = S.board({over: R, rows: [{label: "山", pct: 99.8}, {label: "其餘", pct: 0.2}], label: 84, fig: 76, track: 560});
B2.in(134, "top");
B2.inkAll(138);
B2.discuss(0, 158);
R.land(B2.row(0), 182, {board: B2});
B2.out(198, "top");
// between reads the rail switches to its compact size (68 px) so all fourteen slips fit and stay readable
const rest = ["，", "海拔", "3", "9", "5", "2", "公", "尺"], CS = 68, sc = CS / 112;
R.compact(202, 216, {x: Math.round((1920 - R.widthWith(rest) * sc) / 2), y: 500, size: CS});
R.drop("，", 228);
R.drop("海拔", 237);
R.drop("3", 247); R.drop("9", 255); R.drop("5", 263); R.drop("2", 271);
R.drop("公", 281); R.drop("尺", 289);
"""

# ---------------------------------------------------------------- 2. five-row board
K2 = r"""
S.sourceTag(%(src)s).in(8, "top");
const B = S.board({right: 30, y: 116, sign: "fixed", label: 72, fig: 72, rows: [
  {label: "搬運", em: "運", pct: 18.5}, {label: "搬動", em: "動", pct: 12.7}, {label: "家具", pct: 6.8},
  {label: "搬走", em: "走", pct: 6.4}, {label: "其餘", pct: 55.6}]});
B.in(9, "top");
const R = S.rail({slotAt: B.labelCx, y: 758, size: 60, pieces: ["後", "門", "有人", "搬"]});
const M = S.modelBox({x: 70, y: 250, w: 600, h: 330, label: "AI 模型", size: 72});
B.inkAll(14);
B.discuss(0, 26);
const P = B.pointer();
P.at(0, 66);
P.waver(70, 132, [0, 1, 2, 3], 5);     // 誰都有機會: it wavers across the four close bars and does not settle
""" % {"src": json.dumps(SOURCE, ensure_ascii=False)}

# ---------------------------------------------------------------- 3. slips and the wheel
K3 = r"""
const Q = S.request({from: "後門有人搬箱子進來", to: "給店長的通知", x: 104, y: 56, size: 48});
Q.in(8, "left");
S.printer({x: 26, y: 194, h: 620});
const T = [
  ["店長您好，後門發現有人正在搬箱子進來。", "有人"],
  ["店長您好，後門有可疑人士正在搬運箱子進來，請留意。", "可疑人士"],
  ["店長您好，後門有不明人士正在搬運箱子進來，請留意。", "不明人士"],
  ["店長您好，後門有工人正在搬運箱子進來。", "工人"],
  ["店長您好，後門有不明人士正在搬運箱子進來，請留意。", "不明人士"]];
const SL = T.map(([t, k], i) => S.sentence({text: t, n: i + 1, marks: [k], x: 100, y: 200 + i * 128, size: 46}).print(26 + 14 * i, 14));
const W = S.wheel({x: 1650, y: 500, r: 235, slices: [{label: "不明 62%", pct: 62}, {label: "工人 15%", pct: 15}, {label: "可疑 10%", pct: 10}, {label: "其餘 13%", pct: 13}]});
Q.underline("有人", 96);
SL[0].mark("有人", 104, "amber"); SL[3].mark("工人", 112, "amber"); SL[1].mark("可疑人士", 120, "amber");
SL[2].mark("不明人士", 128, "amber"); SL[4].mark("不明人士", 128, "amber");
W.spin(134, 186, {to: 0, turns: 3});   // deterministic: stops with 不明 under the pointer, which turns amber
W.pulseSlice(0, 196);
const DR = S.drawer({x: 1390, y: 240, w: 520, h: 520, side: "right"});
DR.open(226);
DR.take(W, 228, 242);
DR.shut(258);
"""

# ---------------------------------------------------------------- 4. cards and stamps
K4 = r"""
// A: the guess card and its ring (3.0 s)
const G = S.guessCard({q: "VORTEX 是幾塊？", options: ["1", "2", "3", "6"], x: 340, y: 250, w: 1240});
G.in(10);
G.ring(16, 106);
G.pick(2, 110);
G.out(126, "left");
// B: the four term cards land in turn from oversize and stay together (each read ≥ 1.5 s)
const t1 = S.termCard({term: "大型語言模型", size: 140, sub: {text: "LLM", size: 110, face: "mono", later: true}, x: 80, y: 50});
const t2 = S.termCard({term: "token", size: 140, x: 1230, y: 70});
const t3 = S.termCard({term: "prompt", size: 140, x: 1170, y: 430});
const t4 = S.termCard({term: "幻覺", size: 140, sub: {text: "hallucination", size: 48, face: "mono"}, x: 200, y: 536});
t1.in(140); t1.subIn(152); t2.in(164); t3.in(176); t4.in(188);
t1.out(244, "left"); t2.out(246, "right"); t3.out(248, "right"); t4.out(250, "left");   // each leaves by its own edge
// C: a sentence slip with the made-up words in red and two 我沒說 tags; stamps; the split card; the dial
const SL = S.sentence({text: "店長您好，後門有不明人士正在搬運箱子進來，請留意。", x: 80, y: 150, size: 46, marks: ["不明人士", "請留意"], hidden: true});
SL.in(262, "left");
SL.mark("不明人士", 270, "red"); SL.mark("請留意", 276, "red");
[["不明人士", 284], ["請留意", 290]].forEach(([w, f]) => { const b = SL.wordBox(w); S.tag({text: "我沒說", x: b.x + b.w / 2, y: b.y - 14, point: "down", color: "red", hidden: true}).snap(f); });
S.stamp({text: "虛構", x: 230, y: 400, size: 100}).hit(300, {shake: true});
S.stamp({text: "不會", x: 590, y: 400, size: 100}).hit(308);
S.stamp({text: "對", x: 930, y: 400, size: 100, color: "teal"}).hit(316);
const SP = S.splitCard({left: "問店長 → 照編 6／6", right: "問營業額 → 婉拒 6／6", x: 80, y: 600, w: 1300});
SP.in(322, "bottom"); SP.half(1, 330); SP.half(0, 340);
const DL = S.dial({x: 1590, y: 400, r: 110, label: "temperature", marks: [{text: "0", deg: -60}, {text: "0.8", deg: 60}], at: 0, hidden: true});
DL.in(300, "oversize");   // a dial arrives in place (oversize or cut): sliding a rotated knob reads as pivot drift DL.turn(346, 358, 1);
"""

# ---------------------------------------------------------------- 5. the tablet
K5 = r"""
// (a) the chat window, level, filling most of the frame
const T = S.tablet({x: 70, y: 30, w: 1780, h: 856});
// the answer's real pieces from the course model's tokenizer (ep03/FACTS.md, "Pieces shown on screen"): 21, not words
const CH = T.chat({question: "後門有人搬箱子進來。請用一句繁體中文寫成給店長的通知。", qSize: 48, size: 76, preset: 2,
  pieces: ["店", "長", "您", "好", "，", "後", "門", "有", "不明", "人士", "正在", "搬", "運", "箱", "子", "進", "來", "，", "請", "留意", "。"]});
CH.stream(2, 21, 12, 4);
CH.blink(0, 12);
CH.flag(98, "講完了", "<end_of_turn>");
T.out(132, "cut");
// (b) the back door as the camera's view at full tablet size, the product plate, the condition field
const P = S.plate({name: "VORTEX Think Alert", line: "官方公開說明：模型同時讀畫面與文字｜查核 2026-12-07", x: 40, y: 22, lineLater: true, hidden: true});
const T2 = S.tablet({x: 40, y: 236, w: 1220, h: 650, hidden: true});
T2.show(132);
const DR = T2.door({from: 0.06});
DR.walk(132, 232, {from: 0.06, to: 0.5});
P.in(144, "top"); P.lineIn(160);
const FD = S.field({label: "示意，非產品畫面", x: 1290, y: 420, w: 610, size: 50, hidden: true});
FD.in(152, "bottom");
FD.type("有人抱著箱子走進後門", 158, 194);
"""

# ---------------------------------------------------------------- 6. title and closing furniture
K6 = r"""
const TC = S.titleCard({ep: "第 3 集", words: ["它", "其實", "在", "接龍"], series: "AI 是怎麼想的", size: 160, y: 380});
TC.in(10, 5);
TC.slips.forEach((P) => P.hide(104)); TC.stamp.hide(104); TC.tape.hide(104);
const K = S.takeCard({header: "對客戶說", big: "寫得順 ≠ 查證過", line: "用您現場的影片一起驗", x: 260, y: 230, w: 1400});
K.in(104, "cut"); K.bigIn(118); K.lineIn(134);
K.out(214, "left");
const MAP = S.episodeMap({stops: 13, names: {3: "它其實在接龍", 4: "從接龍到助理"}, x: 80, y: 80, w: 1760, h: 300});
MAP.in(226, "bottom"); MAP.tick(3, 238); MAP.light(4, 246);
const N = S.nextCard({text: "下一集｜從接龍到助理", x: 300, y: 470, size: 110, hold: true});
N.in(258);
"""

# ---------------------------------------------------------------- 7. the other parts
K7 = r"""
// a sentence on a compact rail with index ticks, the cutter passing along it, pins
const R = S.rail({x: 40, y: 64, size: 64, pieces: ["後", "門", "有人", "搬", "箱", "。"], slot: false, blink: false});
R.ticks(66, {step: 3});
const cuts = [1, 2, 3, 4, 5].map((i) => R.pieceBox(i).x - 3);
const K = S.cutter({x: cuts[0], y: 34, h: 176});
K.pass(8, 58, cuts);
K.out(70, "top");
[3, 4].forEach((i, k) => { const b = R.pieceBox(i); S.pin({x: b.x + b.w / 2, y: b.y}).drop(92 + 4 * k); });
// the piece drawer: ready pieces, and the hollow place where VORTEX would be
const DW = S.drawer({x: 880, y: 30, w: 1000, h: 268, side: "right", size: 52, cols: 4,
  items: ["後", "有人", "box", "door", "V", "ORT", "EX", {text: "VORTEX", hollow: true}]});
DW.open(16);
// the model box and its lock, the cabinet, the loop
const M = S.modelBox({x: 40, y: 384, w: 450, h: 250, label: "AI 模型", size: 56});
M.lock(100, {label: "模型（沒動）"});
S.cabinet({x: 530, y: 350, w: 300, h: 400, label: "公司資料", size: 48});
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

# ---------------------------------------------------------------- 8. numbers and steps (episode 3, S05 / S13)
K8 = r"""
// the step-tag row: lights one by one; the step before goes back to its outline
const ST = S.stepTags({steps: ["切成小塊", "換成數字", "排成同一串", "接出文字"], x: 60, y: 56, size: 48});
ST.light(0, 14); ST.light(1, 44); ST.light(2, 112); ST.light(3, 140);
// a rail of real pieces (ep03/FACTS.md) turns into the numbers they are, in place: this model's token ids
const R = S.rail({x: 0, y: 236, size: 104, pieces: ["後", "門", "有人", "搬", "箱", "。"], slot: false, blink: false});
const RX = Math.round((1920 - R.box().w) / 2);
R.state.x = RX; S.init(R.el, {x: RX});
const N = R.toNumbers(["237702", "239058", "43345", "240996", "239346", "236924"], 52, {step: 8});
N.back(152, 4);
// one number tile on its own: a piece and the number it becomes
const P = S.piece({text: "後", size: 104, x: 560, y: 560, hidden: true});
P.in(70, "drop");
const AR = S.arrow({pts: [[740, 631], [960, 631]], color: "paper", w: 8});
AR.draw(76, 86);
const NT = S.numTile({text: "237702", size: 72, x: 1000, y: 577, hidden: true});
NT.in(92, "print");
"""

# ---------------------------------------------------------------- 9. product windows (episode 3, S03 / S06)
K9 = r"""
// a product (name as plain text, no logo) with its model inside: the lid lifts, the box is named, numbers inside
const PW = S.productWindow({name: "ChatGPT", model: "模型", x: 310, y: 110, w: 1300, h: 720, size: 64, tag: "產品",
  pieces: ["店", "長", "您", "好", "，"], labelLater: true});   // on from frame 0: the scene opens composed
PW.stream(10, 5);
PW.open(48);
PW.label(64);
PW.wall(76, 132, {seed: 31});
PW.out(138, "top");
// three products, the same kind of model in each (LLM in JetBrains Mono)
["ChatGPT", "Claude", "Gemini"].forEach((n, k) => {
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
const R = S.rail({x: 30, y: 650, size: 112, pieces: ["台灣", "最高的", "山", "是"]});
const B = S.board({over: R, sign: "build", rows: [{label: "玉", pct: 91.3}, {label: "其餘", pct: 8.7}], label: 84, fig: 76, track: 560});
B.in(9, "top");
B.inkAll(14);
B.sign(52, 68);                        // set down in place on the board's top edge (1.08× → 1), then the hard hit
// a tape moved by a tween, then lifted: it rises from where it is now (no jump back to where it was made)
const TP = S.tape({text: "猜下一個", x: 90, y: 430, size: 56, hidden: true});
TP.in(30, "left");
TP.to(80, 94, {x: 160, y: -130});
TP.out(124, "lift");
"""  % {"src": json.dumps(SOURCE, ensure_ascii=False)}

# ---------------------------------------------------------------- 11. photos and real footage (desk-photo.js)
P = hfkit.Project(HERE, dur_f=0)   # made here: k11 needs its pictures and footage copied in before its JS is written
LAB = hfkit.COURSE / "lab"
SEARCH = json.loads((LAB / "ep01_search.json").read_text(encoding="utf-8"))
NOTE = next(s["text"] for s in json.loads((LAB / "ep01_note_N_gemma3_12b.json").read_text(encoding="utf-8"))
            ["results"]["all_detections_N_r2"]["samples"] if s["run"] == "t0")
QUERY = "推著手推車的人"
RANK = next(q for q in SEARCH["queries"] if q["query"] == QUERY)["ranking"]
# every box the run wrote at or over the lowest threshold the scene shows (0.5), with how each label reads
WRONG = {"N": {"skateboard", "refrigerator"}, "B": {"refrigerator"}}
TABS = {("N", 0.8081): "below", ("N", 0.6747): "inside", ("B", 0.7581): "inside-right"}   # tab sides that keep tabs apart
DETS = {pid: [dict(d, kind="wrong" if d["label"] in WRONG[pid] else "right", tab=TABS.get((pid, d["score"]), "auto"))
              for d in hfkit.detections(pid, 0.5)] for pid in ("N", "B")}

PH = P.photos([r["id"] for r in RANK])
# 34.2–41.0 s: the field is empty from 33.7 s (DHL cleared), typing from about 35.3 s; the top 56 px go (automation
# labels reach y ≈ 51, the portal header ends at y 48); scooter plates pixelated by hfkit.PIXELATE
FILM = P.footage("V20261209-55-think-alert-blur.mp4", 34.2, 41.0, (0, 56, 1920, 1024))
K11 = r"""
// (a) the contact sheet: the 13 test pictures (AI 生成) in a level 5 × 3 grid, ids on their borders, one label
const IDS = ["E", "A", "B", "B2", "C", "D", "S", "T", "P", "O", "EN", "X", "N"];
const CS = S.contactSheet({prints: IDS.map((id) => ({src: PH[id], id})), cols: 5, x: 60, y: 76, w: 1800, gap: 30});
CS.deal(4, 3);                         // one drop every 3 frames, then the sheet's label
CS.amber(12, 66);                      // N, the print under discussion
CS.lift(12, 86, 108, {x: 480, y: 150, w: 800});   // out of the grid, over whole ids only; lands as a print at its size
CS.out(152, "bottom");
// (b) one print with every box RT-DETR v2 wrote at 0.5 or over (lab/ep01_detect.json via hfkit.detections), then
// the threshold: raised to 0.6 the 0.54 box goes grey dashed, back at 0.5 it is back (still a wrong label)
const ST = S.sourceTag("實測｜RT-DETR v2（公開模型，本機）｜2026-12-09");
ST.in(168, "top");
const P = S.print({src: PH.N, id: "N", x: 60, y: 150, w: 1100, hidden: true});
P.in(168, "drop");
const BX = DETS.N.map((d) => P.box(Object.assign({hidden: true}, d)));
BX.forEach((B, k) => B.in(188 + 9 * k));
const R = S.thresholdRuler({x: 1250, y: 430, w: 620, at: 0.5, label: "門檻", hidden: true});
R.in(246, "right");
R.pin(0.5447, 262);                    // the second 冰箱 box, just over 0.5
R.move(286, 304, 0.6);                 // the threshold goes up past the pin …
R.apply(308, BX);                      // … and 冰箱 0.54 is under it: grey dashed
R.move(336, 354, 0.5);                 // back to 0.5 …
R.apply(358, BX);                      // … and the box is back, still a wrong label
P.out(372, "left"); R.out(372, "right");
// (c) a picture filling the tablet (S.tablet at the picture's aspect + S.tabletPhoto) with its boxes at 0.5
const T = S.tablet({x: 290, y: 96, w: 1340, h: 784, hidden: true});
T.in(396, "bottom");
const TP = S.tabletPhoto({tablet: T, src: PH.B});
DETS.B.forEach((d, k) => TP.box(Object.assign({hidden: true}, d)).in(414 + 6 * k));
T.out(474, "top"); ST.out(474, "top");
// (d) the ranked column: the 13 pictures for the query in SigLIP 2's order (lab/ep01_search.json); #12 is N
const ST3 = S.sourceTag("實測｜SigLIP 2（公開模型，本機）｜2026-12-09");
ST3.in(488, "top");
const RK = S.rankedColumn({items: RANK.map((r) => ({src: PH[r.id], id: r.id, fig: r.cosine.toFixed(4)})), x: 40, y: 40, w: 330, rows: 3, hidden: true});
RK.in(490, "left");
const Q = S.tape({text: QUERY, x: 900, y: 440, size: 52, hidden: true});
Q.in(496, "right");
RK.discuss(0, 506);
RK.scrollTo(11, 536, 566, {slot: 1});  // down the column to #11–#13, #12 in the middle row
RK.discuss(11, 574);
RK.out(644, "left"); Q.out(644, "right"); ST3.out(646, "top");
// (e) the monitor: the blurred Think Alert recording (34.2–41 s) plays on frames %(at)d–%(end)d (build.py media); its
// first frame shows before, its last frame holds after. Its plate names the source; the camera then pushes in on the
// custom-target control before the typing starts (the UI text reads about 40 px), the source tag standing in for the
// plate while it is out of frame, and a red ink ring is drawn round the control on the glass
const M = S.monitor({film: "film", x: 260, y: 98, w: 1400, hidden: true});
M.in(662, "bottom");                   // the plate is read (2 s) while the poster shows the empty field
const ZF = M.focus(714, 732, {x: 1490, y: 520, w: 350, h: 130}, {z: 4.4});
const ST2 = S.sourceTag("VORTEX 示範站｜錄製 2026-12-09");
ST2.in(736, "top");
const RG = M.ring(770, {x: 1503, y: 532, w: 320, h: 108, pad: 44, z: ZF});  // label, field and counter (pad: screen px)
RG.clear(912);
M.out(922, "cut"); M.unfocus(922, 922); ST2.out(922, "top");   // a cut back to the desk (the plate is not shown twice)
// (f) the store manager's phone: the 22:14 notification; the model's sentence (t0) lands as its text, 推滑板 in red
const ST4 = S.sourceTag("實測｜Gemma 3 12B（公開模型，本機）｜2026-12-09");
const PN = S.phone({x: 1240, y: 150, w: 520, title: "後門", text: "有人進入", time: "22:14", thumb: PH.N, later: true, hidden: true});
PN.in(940, "right");                   // the thumbnail is generated picture N: the phone carries the label
PN.buzz(948);
PN.notify(956);
const BU = S.bubble({text: NOTE, x: 90, y: 330, w: 1000, size: 44, side: "left", hidden: true});
BU.in(974, "left"); ST4.in(974, "top");
BU.type(976, 1070);                    // the model writes it at a reading pace (~12 characters a second)
S.markWord(BU, "推滑板", 1080);         // nobody pushes a skateboard: the made-up words go red
PN.land(NOTE, 1146, {from: BU, marks: ["推滑板"]});   // flies at 1136, lands on 1146; held to the end (2.5 s)
"""
K11_AT = 700
K11 = (f"const PH = {json.dumps(PH)};\nconst QUERY = {json.dumps(QUERY, ensure_ascii=False)};\n"
       f"const NOTE = {json.dumps(NOTE, ensure_ascii=False)};\nconst RANK = {json.dumps(RANK)};\n"
       f"const DETS = {json.dumps(DETS)};\n"
       + K11 % {"at": K11_AT, "end": K11_AT + FILM["frames"] - 1})

# k12: a portal screenshot on the monitor (P.still), a ring in the screenshot's px, then a second monitor at the same
# place swapped in by cut (one monitor shows one clip or one still)
SHOT1 = P.still("V20261209-52-line-crossing-panel-blur.png", (100, 120, 1700, 840))
SHOT2 = P.still("V20261209-05-notification-line-crossing-entry-blur.png", (1290, 60, 610, 820))
K12 = (f"const SHOT1 = {json.dumps(SHOT1)};\nconst SHOT2 = {json.dumps(SHOT2)};\n" + r"""
const ST = S.sourceTag("VORTEX 示範站｜2026-12-09");
const M1 = S.monitor({still: SHOT1, x: 300, y: 150, w: 1320, hidden: true});
M1.in(12, "right"); ST.in(12, "top");
const R1 = M1.ring(52, {x: 1510, y: 515, w: 270, h: 110});
const M2 = S.monitor({still: SHOT2, x: 640, y: 120, w: 620, plate: false, hidden: true});
M1.out(96, "cut"); M2.in(96, "cut");
M2.ring(126, {x: 1310, y: 150, w: 420, h: 60});
""")

# ---------------------------------------------------------------- 13. the funnel and the case card (desk-funnel.js)
# opt-in: loaded after the library by add_script (episodes 2 and 7 only); every state and move once
P.add_script("assets/desk/desk-funnel.js")
PH13 = P.photos(["B", "H", "B2", "N"])
K13 = f"const PH = {json.dumps(PH13)};\n" + r"""
// (a) ep02 S04 b11 → S05: one chute with three dashed gates, the count at its mouth; frames thin at each gate
const F = S.funnel({x: 300, y: 90, state: "hollow", mouth: "2,592,000 張／天", model: "會看畫面的模型"});
F.stream(4, 70, {seed: 3});
F.split(96);                           // the chute splits under gate 2 (S05 b1) …
F.firm(104, 6);                        // … and the gates firm up into plates 1, 2, 4, then 3 on the new exit
F.mouth("現場", 132);
F.name(1, 146); F.label(1, 152);       // name, then its in → out label (S05 b3)
F.hang(1, "在線？", 164); F.hang(1, "有錄？", 172); F.hang(1, "夠清楚？", 180);   // chips off plate 1 (b4–b6)
F.name(2, 206); F.label(2, 212);
F.hang(2, "你設的規則", 226);          // b10
F.exit("left", 246); F.exit("right", 256); F.unhang(1, 256); F.unhang(2, 256);   // the two exits light (b12)
F.name(3, 274); F.search(274); F.label(3, 280);
F.name(4, 298);
[0, 1, 2].forEach((i) => F.pass({hollow: true}, 302 + 6 * i, 320 + 6 * i, {gate: 4, to: "box"}));   // b14
F.model("會看畫面的模型｜又慢又貴", 344); F.label(4, 350);   // b15
F.read(362, 410);                      // a read head down the chute, mouth to box (b17)
// (b) ep07 S01: the plates tap in turn, plate 4 takes the amber edge, the box lights, three prints into the tray
F.tapAll(424, 8);
F.amber(4, 466);
F.modelLight(478);
F.tray(490);
["B", "H", "B2"].forEach((id, i) => F.pass({src: PH[id], id}, 496 + 10 * i, 516 + 10 * i, {gate: 4, to: "tray"}));
F.stop({src: PH.N, id: "N"}, 556, 576, {gate: 3, aside: 600});   // a print stopped at gate 3 and set aside
// (c) the strip (ep07 S01 b6), the tag taped on the chute; the case card large, small, forward for its stamps, back
F.strip(616, 636, {x: 60, y: 440, scale: 0.88});
F.tag(648);
const CC = S.caseCard({print: {src: PH.N, id: "N"}, large: {x: 1150, y: 40}, hidden: true});
CC.in(660);
CC.amber(1, 674);
CC.back(694, 708);                     // into its small state, top left
CC.forward(724, 738, {x: 1150, y: 40});
CC.stamp(1, 752);
CC.back(772, 786);                     // small: 1 拍到 ✓
CC.amber(2, 798);
CC.forward(808, 822, {x: 1150, y: 40});
CC.stamp(2, 834); CC.stamp(3, 848, {shake: true}); CC.amber(4, 856); CC.stamp(4, 866);
CC.back(890, 904);                     // small: ✓ ✓ ✗ —
// (d) the tray slides to a model and gives up one print (ep07 S01 b10, ep02 S11 b8)
F.trayTo(916, 936, {x: 1300, y: 500});
F.trayLift(944);
const MB = S.modelBox({x: 1420, y: 120, w: 440, h: 240, label: "AI 模型", size: 56, hidden: true});
MB.in(952, "right");
F.trayTake(1, 962, 978, {x: 1640, y: 240});
F.out(996, "left"); CC.out(996, "left"); MB.out(996, "right");
// (e) the exit view as a group's first frame (ep02 S11), a queue over gate 4; one plate and the search box alone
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
# opt-in: loaded after the library by add_script (episodes 4–10 and 13); every state and move once
P.add_script("assets/desk/desk-room.js")
K14 = r"""
// (a) ep05 S02: the model box at the desk's top edge (outside it), the desk 桌上; messages stack down it like a chat
const MB = S.modelBox2({x: 120, y: 40, w: 470, h: 220, name: "Gemma 3 12B", sub: "（公開模型，本機）"});
const DK = S.blotter({x: 120, y: 300, w: 1600, h: 570, labelX: 520, tab: "上下文", tabLater: true, model: MB});
const say = (D0, t, f, how, dx) => { const p = D0.next(71); const M = S.sentence({text: t, size: 44, x: p.x + (dx || 0), y: p.y, parent: D0.layer, hidden: true}); M.in(f, how); return M; };
say(DK, "我們店的店長姓林，後門的攝影機叫 C7。請記住。", 14, "bottom");
say(DK, "好的，我記住了。店長姓林，後門的攝影機叫 C7。", 44, "print", 140);   // the model's reply prints
say(DK, "後門的攝影機叫什麼？", 74, "bottom");
DK.tabIn(100);                         // S02 b7: the tab 上下文 on the rim beside 桌上
DK.handOver(150, {dur: 18, dist: 60}); // S02 b11 (PEAK): lift, to the box, set down, rim blinks — 0.6 s
say(DK, "後門的攝影機叫 C7。", 172, "print", 140);
[196, 206, 216].forEach((f) => DK.handOver(f, {dur: 8, dist: 0}));   // S02 b14: short lift and set-down, no slide
const DK2 = DK.newChat(250, 266);      // b19–b20: the desk slides out left, an empty one in from the right
DK2.cursor(266, 330);
// (b) ep04 S08 / ep08 S13: the dashed hatch 搜尋 in the desk's edge, tab 第 8、9 集; a dashed slip rises out of it
const HT = S.hatch(Object.assign(DK2.hatchAt(80, 240), {state: "dashed", label: "搜尋", tab: "第 8、9 集", hidden: true}));
HT.in(290, "right");
HT.open(320);
const Q = S.piece({text: "搜尋：松柏店 值班規則", size: 56, face: "bold", kind: "hollow", x: 760, y: 520, hidden: true});
HT.rise(Q, 332, 350);
HT.fillTab(376);
[DK2, HT, Q].forEach((H) => H.out(420, "left")); MB.out(420, "top");
// (c) ep04: one box shape, a two-line plate; the dial under the padlock, the lid over blank tiles, the drawer
const M4 = S.modelBox2({x: 160, y: 84, w: 1000, h: 430, name: "Gemma 3 12B 對話版", sub: "公開模型，本機", dial: true, bay: true, hidden: true});
M4.in(436, "oversize");                // a box with a dial arrives in place (a sliding rotated knob reads as pivot drift)
const DL = S.dial(Object.assign(M4.dialAt(), {marks: [{text: "", deg: -40}, {text: "", deg: 40}], at: 0, hidden: true}));
DL.show(452);                          // shown once the box has arrived: a turned knob carried by the box's arrival reads as pivot drift
M4.lid.open(462);
M4.ripple(470, 500, {seed: 4});
M4.lid.slit(516, 60);                  // S06 b8: almost shut, a slit on the tiles
DL.turn(526, 534, 1);
M4.lock(556);                          // S07 b5: the kit's padlock drops onto the dial
const DR = S.boxDrawer(M4);            // S10 b3: the tray slides out with the two file cards
DR.open(588);
DR.shut(652);                          // S10 b8
const NB = S.nextBox({x: 1300, y: 150, hidden: true});
NB.in(606, "right");                   // S10 b16: 下一版
const A0 = NB.anchor("left"), AR = S.arrow({pts: [[1178, A0.y], [A0.x, A0.y]]});
AR.draw(616, 628);
const NK = S.notebook({x: 1460, y: 560, hidden: true});
NK.in(620, "right");                   // S10 b12: the dashed notebook 記憶
NK.slide(664, 680, {x: 1300, y: 580});
M4.out(706, "cut"); NB.out(706, "right"); NK.out(706, "right"); AR.clear(700);
// (d) ep09 S03: the duty room; the hatch shut, the program side a dashed outline
const R = S.dutyRoom({hatch: "shut", program: "dashed", counter: 421, counterLater: true, hidden: true});
R.in(718, "right");
const TG = R.hatch.tag("沒接任何系統", 736);
const NO = S.sheet({x: 560, y: 440, w: 260, h: 120, hollow: true, parent: R.layer, hidden: true});
NO.in(746, "drop");
const SP = R.hatch.stopAt();
R.carry(NO, 754, 768, {x: SP.x - 130, y: SP.y});   // b7: it slides to the shutter …
R.hatch.bump(769);                                 // … bumps it and stops
NO.out(796, "lift"); TG.out(796, "top");
R.hatch.open(810);                     // b10: the shutter slides open; the counter is set down, plate 程式
R.program.firm(820);
R.stations.cabinet.in(838, "drop"); R.stations.drawer.in(846, "drop"); R.stations.outbox.in(854, "drop");   // b12
R.logbook.in(862, "drop");
R.desk.strip("交代", 874); R.desk.strip("工具清單", 880);   // ep09 S04 b2: read items go to the top row
R.desk.handOver(898, {dur: 12});        // ≤ 0.4 s
R.desk.counterIn(898);
const J1 = S.note({text: '{"tool": "search_events",\n"args": {"camera": "C7",\n"date": "2026-12-08"}}', face: "mono", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
J1.in(916, "print");
const S1 = R.pass(J1, 950, 972);       // S04 b5: through the hatch (amber edge) onto the stamp station
R.desk.strip("單子 1", 962, {kind: "carbon"});
R.stamp("ok", 990, {on: S1});          // teal 檢查 ✓
R.stations.cabinet.open(1004);
R.stations.cabinet.take(S1, 1006, 1020);
R.stations.cabinet.shut(1034);
R.logbook.write("1｜search_events｜ok", 1014);
const RC = S.note({text: "【工具結果】\nE2｜22:14｜越線（由外往內）｜物件：人", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
R.pass(RC, 1044, 1070, {dir: "in"});   // b6: the result comes back through the hatch
R.desk.strip("結果 1", 1196, {from: RC});   // b8: read, then into the top row
R.desk.count(742, 1204, 1218);         // the counter rolls, hard stop
const J2 = S.note({text: '{"tool": "get_snapshot",\n"args": {"event_id": "E2"}}', face: "mono", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
J2.in(1232, "print");
const S2 = R.pass(J2, 1256, 1276);
R.desk.strip("單子 2", 1268, {kind: "carbon"});
R.stamp("refuse", 1292, {on: S2, shake: true});   // red 退件
R.logbook.write("2｜get_snapshot｜bad_args", 1306);
S2.out(1326, "lift");
R.stations.drawer.open(1326); R.stations.drawer.shut(1360);
R.stations.outbox.add("N001｜店長", 1338); R.stations.outbox.count(1, 1338);
R.logbook.write("3｜send_notification｜ok", 1348);
R.logbook.plate("我們寫的程式記的", 1362);
R.light("desk", 1372); R.light("program", 1382); R.dim("desk", 1398); R.dim("program", 1398);
R.toShelf(1410);                       // S09 b7: the three stations give way to the shelf
R.stations.shelf.deal(1428, 3);        // b8: six page cards drop
R.stations.shelf.cards[0].lift(1456);  // S10 b9: P1 lifts off the shelf
// (e) ep13 S11: the room as a small map stop (words drawn at 40 px on screen)
R.out(1488, "left");
const MI = S.dutyRoom({view: "mini", x: 640, y: 300, scale: 0.36, hidden: true});
MI.in(1504, "oversize");
MI.desk.handOver(1542, {dur: 12, dist: 24});
MI.hatch.shut(1558); MI.hatch.open(1576);
"""

ITEMS = [  # (id, js, frames, [(review label, local frame)] ≤ 3, media)
    ("k1", K1, 320, [("k1-land-yu", 62), ("k1-reread", 104), ("k1-end", 312)]),
    ("k2", K2, 150, [("k2-board", 64), ("k2-waver", 110)]),
    ("k3", K3, 268, [("k3-slips", 132), ("k3-wheel", 210)]),
    ("k4", K4, 372, [("k4-ring", 90), ("k4-terms", 236), ("k4-stamps", 366)]),
    ("k5", K5, 240, [("k5-chat", 124), ("k5-door", 232)]),
    ("k6", K6, 312, [("k6-title", 96), ("k6-take", 206), ("k6-next", 306)]),
    ("k7", K7, 186, [("k7-parts", 180)]),
    ("k8", K8, 180, [("k8-steps", 44), ("k8-ids", 110), ("k8-back", 176)]),
    ("k9", K9, 272, [("k9-open", 70), ("k9-wall", 130), ("k9-three", 266)]),
    ("k10", K10, 140, [("k10-sign", 70), ("k10-lift", 121)]),
    ("k11", K11, 1220, [("k11-threshold", 312), ("k11-rank12", 600), ("k11-ring", 790)], [P.clip("film", FILM, at=K11_AT)]),
    ("k12", K12, 160, [("k12-still", 60), ("k12-swap", 130)]),
    ("k13", K13, 1090, [("k13-funnel", 352), ("k13-stamps", 880), ("k13-exit", 1080)]),
    ("k14", K14, 1594, [("k14-desk", 160), ("k14-room", 1110), ("k14-mini", 1584)]),
]

P.dur_f = sum(i[2] for i in ITEMS)
t0, starts = 0, {}
for cid, js, n, marks, *media in ITEMS:
    P.write_comp(cid, t0, n, js, marks=marks, media=media[0] if media else ())
    starts[cid] = t0
    t0 += n
P.write_index("值班桌 kit sheet", audio=None)

# stills (1280 px) at each item's most complete moment and the landing of 玉 frame by frame; review = the cue sheet
A = lambda cid, f: starts[cid] + f  # noqa: E731
stills = {"k1-landing-%02d" % k: A("k1", f) for k, f in enumerate([48, 50, 52, 54, 56, 58, 60, 62, 64, 66])}
stills.update({"k1-reread": A("k1", 106), "k1-complete": A("k1", 314), "k2-complete": A("k2", 146), "k3-complete": A("k3", 214),
               "k4-guess": A("k4", 104), "k4-terms": A("k4", 238), "k4-complete": A("k4", 368), "k5-chat": A("k5", 126),
               "k5-door": A("k5", 236), "k6-title": A("k6", 100), "k6-take": A("k6", 210), "k6-complete": A("k6", 308),
               "k7-complete": A("k7", 182), "k8-ids": A("k8", 116), "k8-complete": A("k8", 178), "k9-first": A("k9", 0),
               "k9-open": A("k9", 72), "k9-wall": A("k9", 128), "k9-three": A("k9", 268), "k10-sign": A("k10", 72),
               "k10-moved": A("k10", 112), "k10-lift": A("k10", 121), "k10-complete": A("k10", 138),
               "k11-sheet": A("k11", 60), "k11-lifted": A("k11", 124), "k11-boxes": A("k11", 230),
               "k11-threshold": A("k11", 314), "k11-back": A("k11", 362), "k11-tablet": A("k11", 440), "k11-rank-top": A("k11", 520),
               "k11-rank12": A("k11", 600), "k11-monitor-first": A("k11", 690), "k11-monitor": A("k11", 712),
               "k11-focus": A("k11", 745), "k11-ring": A("k11", 800), "k11-typed": A("k11", 900), "k11-monitor-held": A("k11", 914), "k11-phone": A("k11", 1110),
               "k11-landed": A("k11", 1200), "k12-still": A("k12", 70), "k12-swap": A("k12", 140)})
# k13: the funnel and the case card (desk-funnel.js)
stills.update({"k13-first": A("k13", 1), "k13-stream": A("k13", 40), "k13-firm": A("k13", 116), "k13-chips": A("k13", 236),
               "k13-full": A("k13", 356), "k13-read": A("k13", 392), "k13-tray": A("k13", 540), "k13-aside": A("k13", 606),
               "k13-large": A("k13", 690), "k13-small1": A("k13", 792), "k13-stamps": A("k13", 880), "k13-small4": A("k13", 912),
               "k13-take": A("k13", 984), "k13-exit": A("k13", 1088)})
review = {"k1 board in": A("k1", 9), "k1 bars": A("k1", 40), "k1 yu lift": A("k1", 52), "k1 yu tap": A("k1", 62),
          "k1 grown": A("k1", 74), "k1 reread": A("k1", 100), "k1 board 2": A("k1", 166), "k1 shan": A("k1", 182),
          "k1 compact": A("k1", 218), "k1 digits": A("k1", 262), "k1 end": A("k1", 312),
          "k2 inked": A("k2", 64), "k2 waver": A("k2", 120), "k3 printing": A("k3", 70), "k3 marked": A("k3", 130),
          "k3 spin": A("k3", 160), "k3 stopped": A("k3", 214), "k3 drawer": A("k3", 250), "k4 ring": A("k4", 60),
          "k4 picked": A("k4", 112), "k4 terms": A("k4", 238), "k4 tags": A("k4", 296), "k4 end": A("k4", 368),
          "k5 stream": A("k5", 60), "k5 flag": A("k5", 126), "k5 door": A("k5", 180), "k5 typed": A("k5", 236),
          "k6 title": A("k6", 40), "k6 take": A("k6", 200), "k6 map": A("k6", 250), "k6 next": A("k6", 308),
          "k7 cut": A("k7", 40), "k7 mid": A("k7", 130), "k7 end": A("k7", 182),
          "k8 step 1": A("k8", 14), "k8 flipping": A("k8", 70), "k8 tile": A("k8", 100), "k8 back": A("k8", 168),
          "k9 stream": A("k9", 40), "k9 lid": A("k9", 54), "k9 label": A("k9", 66), "k9 wall": A("k9", 110),
          "k9 three in": A("k9", 162), "k9 opened": A("k9", 232), "k10 board": A("k10", 40), "k10 sign": A("k10", 50),
          "k10 hit": A("k10", 70), "k10 lift": A("k10", 120),
          "k11 dealt": A("k11", 48), "k11 lift": A("k11", 98), "k11 lifted": A("k11", 120), "k11 boxes": A("k11", 220),
          "k11 ruler": A("k11", 262), "k11 greyed": A("k11", 312), "k11 back": A("k11", 362),
          "k11 tablet": A("k11", 430), "k11 rank": A("k11", 510),
          "k11 scroll": A("k11", 552), "k11 rank12": A("k11", 590), "k11 monitor": A("k11", 700), "k11 typing": A("k11", 760),
          "k11 ring": A("k11", 790), "k11 held": A("k11", 905), "k11 notify": A("k11", 970), "k11 writing": A("k11", 1000),
          "k11 marked": A("k11", 1090), "k11 bubble": A("k11", 1110), "k11 flying": A("k11", 1140), "k11 landed": A("k11", 1170)}
review.update({"k13 hollow": A("k13", 30), "k13 split": A("k13", 98), "k13 firmed": A("k13", 124), "k13 chips": A("k13", 190),
               "k13 exits": A("k13", 258), "k13 gate 4": A("k13", 312), "k13 read": A("k13", 386), "k13 tap": A("k13", 440),
               "k13 amber": A("k13", 470), "k13 tray": A("k13", 512), "k13 stop": A("k13", 580), "k13 strip": A("k13", 626),
               "k13 tag": A("k13", 654), "k13 large": A("k13", 676), "k13 back": A("k13", 700), "k13 stamp 1": A("k13", 756),
               "k13 small": A("k13", 790), "k13 stamp 3": A("k13", 850), "k13 small 4": A("k13", 910),
               "k13 tray to": A("k13", 940), "k13 take": A("k13", 970), "k13 exit view": A("k13", 1040)})
# k14: the model's desk and the duty room (desk-room.js)
stills.update({"k14-first": A("k14", 1), "k14-chat": A("k14", 96), "k14-handover": A("k14", 140), "k14-answer": A("k14", 190),
               "k14-newchat": A("k14", 286), "k14-hatch": A("k14", 384), "k14-box": A("k14", 548), "k14-drawer": A("k14", 630),
               "k14-next": A("k14", 696), "k14-shut": A("k14", 772), "k14-stations": A("k14", 890), "k14-slip": A("k14", 940),
               "k14-pass": A("k14", 962), "k14-stamp": A("k14", 1000), "k14-result": A("k14", 1110), "k14-refuse": A("k14", 1304),
               "k14-log": A("k14", 1368), "k14-shelf": A("k14", 1474), "k14-mini": A("k14", 1590)})
review.update({"k14 chat": A("k14", 80), "k14 tab": A("k14", 110), "k14 lift": A("k14", 140), "k14 set down": A("k14", 151),
               "k14 answer": A("k14", 186), "k14 new chat": A("k14", 300), "k14 hatch open": A("k14", 340), "k14 tab filled": A("k14", 400),
               "k14 lid": A("k14", 490), "k14 lock": A("k14", 570), "k14 drawer": A("k14", 620), "k14 next box": A("k14", 690),
               "k14 shut": A("k14", 760), "k14 bump": A("k14", 770), "k14 firm": A("k14", 830), "k14 stations": A("k14", 890),
               "k14 slip": A("k14", 936), "k14 passing": A("k14", 960), "k14 stamp ok": A("k14", 996), "k14 cabinet": A("k14", 1016),
               "k14 result": A("k14", 1100), "k14 strip": A("k14", 1214), "k14 refuse": A("k14", 1300), "k14 outbox": A("k14", 1354),
               "k14 lit": A("k14", 1390), "k14 shelf": A("k14", 1468), "k14 mini": A("k14", 1564)})
(HERE / "stills.json").write_text(json.dumps({"stills": stills, "review": review}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("kit:", len(ITEMS), "scenes,", P.dur_f, "frames =", round(P.dur_f / hfkit.FPS, 2), "s;", starts)
