"""S03 設定：同一包，不同環境 (998 f).

Starts on S02's last frame (GA4.final02). 小單 runs on along the line, laying it, to a crate 訂單 v2.0 and carries it
to the middle of a new stage; a 測試環境 zone and a 正式環境 zone arrive with their own ledgers. Rebuild for one
address? (a wrench at the lid, a pile of near-identical crates) — 不用. 設定 / Config: the card bounces off the
sealed crate; boxes unfold from it into both zones and take a card each in their slot; 環境變數; the cards gather
into a rack: Parameter Store with the small Vortex 參考 mark. The last frame is followed by a hard cut to group B.
"""
import json


def timing(sc):
    w = sc.word
    T = {"ce": w("測試用"), "zheng": w("正式的"), "nan": w("難道"), "she": w("設定，"), "c": w("config"),
         "huan": w("環境變數"), "aws": w("在 AWS") if "在 AWS" in sc.text else w("AWS"), "ji": w("集中"), "P": w("Parameter")}
    T["ride"] = [8, 44]            # 小單 runs down its branch and on to the crate, laying the line
    T["lift"] = [44, 52]           # the crate hops onto its head
    T["carry"] = [56, 92]          # it carries it to the middle
    T["down"] = [96, 108]          # and sets it down on the line
    T["pan"] = [682, 702]          # b10: from 測試環境 to 正式環境
    T["ins2"] = 712                # the second card slides into its slot
    T["wide"] = [716, 740]         # widen to both zones for b11
    T["hop3"] = [800, 816]         # 小單 hops over the crate to its line up
    T["ride2"] = [818, 864]        # the 正式 card's copy rides on 小單's head
    T["up"] = [834, 862]           # 小單 rides up beside the rack
    T["drop"] = [864, 872]         # … and the copy drops into the rack's last slot
    T["copies"] = [836, 862]       # the 測試 card's copy flies up into the rack
    return T


JS = r"""
const G = GEO, CM = G.CAM3, X = G.XB;
S.cam.cut(0, G.CAM2.D2);
S.future(G.NET);
const PAR = Bobo.mk("div", "bb-abs", S.world, {left: "0px", top: "0px"});
const F = GA4.final02(S, G, PAR), dan = F.dan;
S.set(PAR, 30, {opacity: 0});   // S02's world, left behind mid-whip (its corner would sit in the frames ahead)
// 0–46 小單 runs from the platform down its branch to the main line and on to a crate, laying the line; the camera travels
// with it (blurred pan) past 訂單 and 付款, linked on their line
F.ord.lampPulse(8); F.p2.lampPulse(12);
const LD = S.line({pts: [[G.DAN2TOP, G.PLATY], [G.LV[0][0], G.PLATY], [G.LV[0][0], G.LY], [X - 200, G.LY]], w: G.LW, z: 2});
dan.pose(T.ride[0] - 4, "neutral").ride(T.ride[0], T.ride[1], LD, 0, LD.L, {lay: true});
S.cam.move(6, 44, CM.B1, {blur: true});
const CR = S.crate({x: X - 20, y: G.FOOT, w: 240, sealed: true, lock: true, label: "v2.0", labelSize: 44, name: "訂單", nameSize: 56, z: 6});
// b01 小單 holds the sealed crate 訂單 v2.0 over its head (squeezed under it), carries it to the middle and sets it down
CR.hop(T.lift[0], T.lift[1], {x: X - 200, y: G.FOOT - 124}, {peak: 80});
dan.pose(T.lift[1], "squeezed");
CR.follow(T.lift[1], T.down[0], dan, {dx: 0, dy: -124});
dan.walk(T.carry[0], T.carry[1], {x: X - 30, y: G.FOOT});
CR.hop(T.down[0], T.down[1], {x: X, y: G.FOOT}, {peak: 50});
dan.pose(T.down[1], "happy").walk(T.down[1] + 4, T.down[1] + 20, {x: X - 230, y: G.FOOT});
// b02–b03 widen: the 測試環境 zone arrives from the left edge, the 正式環境 zone from the right, each with its own ledger
S.cam.move(CUE.b02 - 30, CUE.b02, CM.BW);
const ZL = GA4.zone(S, Object.assign({name: "測試環境", db: "測試資料庫", side: "left"}, G.ZL)).in(CUE.b02, "left");
const ZR = GA4.zone(S, Object.assign({name: "正式環境", db: "正式資料庫", side: "right"}, G.ZR)).in(CUE.b03, "right");
// each zone keeps a dotted place where its container will run
[[G.ZLBOX, CUE.b02], [G.ZRBOX, CUE.b03]].forEach(([b, f]) => { const lt = S.lot({x: b.x, y: b.y, w: 140, h: 166, z: 4}); lt.hide(); lt.show(f + 4); lt.draw(f + 16); });
dan.pose(CUE.b02, "neutral").look(CUE.b02 - 4, -9, -2, 6); ZL.pulsePic(T.ce + 18);
dan.look(CUE.b03 - 4, 9, -2, 6); ZR.pulsePic(T.zheng + 4);
// b04 PEAK (curious): push to the crate; a wrench pries at its lid while a pile of near-identical crates looms behind; ？
dan.pose(T.nan, "curious").look(T.nan, 6, -6, 6).lean(T.nan + 2, 8, 10);
S.cam.move(CUE.b04 - 30, CUE.b04, CM.P);
ZL.fold(CUE.b04 - 28); ZR.fold(CUE.b04 - 28);   // the zone signs fold up as we push in (they would cross the tag corner on the way back) …
const STK = G.STACK.map((p, i) => S.crate({x: X + p[0], y: p[1], w: 170, sealed: true, hidden: true, z: 4}));
STK.forEach((c, i) => c.in(CUE.b04 - 24 + i * 3, "drop", {dist: 420}));
const WR = S.wrench({x: X + 96, y: G.FOOT - 168, size: 150, r: -32, z: 9}).in(CUE.b04 - 24, "drop");
WR.pry(CUE.b04 - 12, CUE.b05 - 10);
CR.tug(CUE.b04 - 1); CR.tug(CUE.b04 + 20);
const q = S.text({text: "？", x: X + 195, y: 380, size: 160, weight: 900, anchor: "center", z: 11}).in(CUE.b04, "drop");
GA4.wobble(S, q.el, CUE.b04, 5);
// b05 不用: a clean hit — the pile is gone, the wrench is put down, the crate stays sealed; 小單 lights up
STK.forEach((c) => c.hide(CUE.b05));
q.hide(CUE.b05);
WR.moveTo(CUE.b05 - 10, CUE.b05, {x: X + 210, y: G.FOOT - 14, r: 0}, {ease: "in2"}); WR.bump(CUE.b05, {a: 0.12});
CR.bump(CUE.b05, {a: 0.08});
dan.pose(CUE.b05, "happy").lean(CUE.b05, 0, 6).hop(CUE.b05 + 2, CUE.b05 + 14, {x: X - 230, y: G.FOOT}, {peak: 34});
WR.out(CUE.b05 + 44, "right");
dan.lean(CUE.b05 + 28, 12, 8).lean(CUE.b05 + 40, 0, 8); CR.bump(CUE.b05 + 38, {a: 0.06});
// b06–b07 研發術語 slides in; a small card arrives over the crate; its sign 設定 (left of it) lands on its word, then takes Config
const tag = S.termTag({z: 50});
tag.in(CUE.b06);
const card = S.setCard({x: X + 120, y: 350, lines: ["DB＝測試資料庫"], size: 44, kind: "set", z: 9});
card.in(CUE.b06, "flip"); card.type(0, CUE.b10 - 24, CUE.b10 - 12);
const sign = S.termSign({zh: "設定", en: "Config", size: 56, state: "one", x: X - 300, y: 270, z: 9}).in(T.she, "flip");
sign.flip(T.c, "two");
dan.look(CUE.b06, 9, -6, 6);
// b08 the card tries the crate's lid and bounces off: it stays outside the sealed image
card.bounce(CUE.b08, {x: X + 320, y: 500});   // its left end strikes the lid's right end (the crate's plate stays clear)
card.moveTo(CUE.b08 + 14, CUE.b08 + 28, {x: X + 120, y: 350, r: 0}, {ease: "inOut2"});
CR.tug(CUE.b08 + 12);
dan.pose(CUE.b08, "alarmed").pose(CUE.b08 + 14, "neutral");
// b09 starting a container: the crate unfolds a running box with a slot in its side
const b1 = S.cbox({x: X + 190, y: G.FOOT, bw: 104, slot: true, hidden: true, z: 7});
b1.unfold(CUE.b09, {from: CR}); b1.run(CUE.b09); GA4.slotWith(S, b1, CUE.b09);
// b10 one zone at a time, each card readable as it goes in: the box hops into 測試環境 and takes DB＝測試資料庫 in its
// slot (framing on that zone); a pan to 正式環境, where a second box unfolds and takes DB＝正式資料庫; each box links to
// its own ledger; then widen to both zones for b11
S.cam.move(CUE.b09 + 3, CUE.b10 - 4, CM.ZLF);
sign.out(CUE.b09, "flip");
b1.hop(CUE.b09 + 5, CUE.b09 + 25, {x: G.ZLBOX.x, y: G.ZLBOX.y}, {peak: 170});
// the cards travel around the labels, never across them: card 1 left over the crate's plate, then down; card 2 right, then down
card.moveTo(CUE.b09 + 5, CUE.b09 + 10, {x: 2600, y: 330, r: 0}).moveTo(CUE.b09 + 10, CUE.b10 - 17, {x: 2600, y: 723});
b1.insert(CUE.b10, card);
const LZ1 = S.line({pts: G.ZLLINE, w: 14, z: 4}), LZ2 = S.line({pts: G.ZRLINE, w: 14, z: 4});
LZ1.draw(CUE.b10 + 4, CUE.b10 + 16); ZL.pulsePic(CUE.b10 + 18);
dan.look(CUE.b10 - 6, -9, -3, 6);
S.cam.move(T.pan[0], T.pan[1], CM.ZRF, {blur: true});
const b2 = S.cbox({x: G.ZRBOX.x, y: G.ZRBOX.y, bw: 104, slot: true, hidden: true, z: 7});
b2.unfold(T.pan[1] + 2, {from: CR}); b2.run(T.pan[1] + 2); GA4.slotWith(S, b2, T.pan[1] + 2);
const card2 = S.setCard({x: 3200, y: 350, lines: ["DB＝正式資料庫"], size: 44, kind: "set", hidden: true, z: 9});
card2.show(T.pan[0] - 6); card2.type(0, T.pan[0] + 6, T.pan[0] + 18);
card2.moveTo(T.pan[0] - 6, T.pan[0] + 8, {x: 3200, y: 723});
b2.insert(T.ins2, card2);
LZ2.draw(T.ins2 + 2, T.ins2 + 18); ZR.pulsePic(T.ins2 + 20);
S.cam.move(T.wide[0], T.wide[1], CM.BW);
ZL.unfold(T.wide[1] + 10); ZR.unfold(T.wide[1] + 14);   // … the zone signs unfold once the frame has widened
// b11 both cards pulse on the cue; the chip 環境變數 / Environment variable pops in over them on its word
card.pulse(CUE.b11, {s: 1.06}); card2.pulse(CUE.b11 + 2, {s: 1.06});
const chip = GA4.chip2(S, {x: X, y: 230, zh: "環境變數", en: "Environment variable", z: 10}).in(T.huan, "pop");
dan.pose(T.huan, "happy").look(T.huan, 0, -9, 6);
b1.lampPulse(T.aws + 2); b2.lampPulse(T.aws + 6);
// b12 the cards gather. 小單 hops over the crate; a copy of the 正式 card hops onto its head; a rack drops in above; the
// 測試 card's copy flies up into it while 小單 rides its own line up beside the rack (the camera follows) and drops its
// copy into the last slot; the Parameter Store tile snaps in over the rack on its word
dan.pose(T.hop3[0] - 2, "neutral").hop(T.hop3[0], T.hop3[1], {x: G.LU[0][0], y: G.FOOT}, {peak: 280});
dan.pose(T.hop3[1] + 2, "curious").look(T.hop3[1] + 2, 6, -9, 6);
chip.out(T.hop3[0] - 4, "top", {dist: 900});   // read from its word for 1.5 s; gone before 小單 hops past
const rk = S.cardRack({x: G.RACK.x, y: G.RACK.y, cols: 4, rows: 3, z: 6}).in(T.ji, "top");
rk.hideCard(5, 0); rk.hideCard(7, 0);
ZL.fold(T.copies[0]); ZR.fold(T.copies[0]);   // the zone signs fold away as the camera rises (they would pass under the corner tab)
const blank = (c, p) => S.setCard({x: p.x, y: p.y, lines: [""], w: c.cw, size: 44, kind: "set", hidden: true, z: 12});   // one more such card
const r5 = rk.cardRect(5), r7 = rk.cardRect(7);
const cpL = blank(card, card.pos(T.copies[0]));
cpL.show(T.copies[0]).moveTo(T.copies[0], T.copies[1], {x: r5.x + r5.w / 2, y: r5.y + r5.h / 2, s: r5.w / card.cw}, {arc: 120, ease: "inOut2"});
cpL.hide(T.copies[1] + 1); S.set(rk.cards[5].el, T.copies[1] + 1, {opacity: 1});
const cpR = blank(card2, card2.pos(T.ride2[0]));
cpR.show(T.ride2[0]).moveTo(T.ride2[0], T.ride2[0] + 10, {x: G.LU[0][0], y: G.FOOT - 150 - 34, s: 0.45}, {arc: 60});
cpR.follow(T.ride2[0] + 10, T.drop[0], dan, {dx: 0, dy: -184});
cpR.moveTo(T.drop[0], T.drop[1], {x: r7.x + r7.w / 2, y: r7.y + r7.h / 2, s: r7.w / card2.cw}, {arc: 70, ease: "inOut2"});
cpR.hide(T.drop[1] + 1); S.set(rk.cards[7].el, T.drop[1] + 1, {opacity: 1});
const LU = S.line({pts: G.LU, w: G.LW, z: 2}), LP = S.line({pts: G.LP, w: G.LW, z: 2});
dan.ride(T.up[0], T.up[1], LU, 0, (G.LU[0][1] - G.LU[1][1]) + (G.DAN3END - G.LU[1][0]), {lay: true});
LP.draw(T.up[1], T.up[1] + 12);
const tg = Bobo.tileGeom("parameter-store", {});
const TX = X - tg.w / 2, TY = G.RACK.y - 34 - tg.h;
S.cam.move(T.copies[0] + 2, CUE.b12, {cx: TX + 394, cy: TY + 256, z: 1.6});
S.awsTile({id: "parameter-store", x: TX, y: TY, z: 9}).snap(T.P, {from: "top", dist: 520});
dan.pose(T.drop[1] + 2, "happy").look(T.drop[1] + 2, -6, -9, 6).lean(T.drop[1] + 4, -6, 8);
// b13 the small Vortex 參考 mark beside the tile; 小單 gives a small hop; the tag leaves; hold
const mk = S.vortexMark({x: TX + tg.w + 26, y: TY + (tg.h - 68) / 2, z: 9}).in(CUE.b13, "right");
dan.lean(CUE.b13 + 2, 0, 6).hop(CUE.b13 + 6, CUE.b13 + 18, {x: G.DAN3END, y: G.LU[2][1] - G.LW / 2}, {peak: 34}).look(CUE.b13 + 20, 4, -8, 6);
dan.blink(CUE.b13 + 46);
tag.out(S.dur - 38);
"""


def js(sc):
    return "const T = " + json.dumps(timing(sc)) + ";\n" + JS


def sfx(sc):
    T = timing(sc)
    c = sc.cue
    return [(8, "chime", "訂單 and 付款 pulse on their line: they found each other"),
            (T["ride"][0] + 4, "whoosh", "camera travels right with 小單 (blurred pan)"),
            (T["ride"][0] + 8, "step", "小單 runs on, laying the line"),
            (T["lift"][1], "pop", "the crate 訂單 v2.0 hops onto 小單's head"),
            (T["down"][1], "stamp", "小單 sets the crate down"),
            (c(2), "slide", "zone plate 測試環境 arrives from the left"),
            (c(3), "slide", "zone plate 正式環境 arrives from the right"),
            (c(4) - 22, "pop", "near-identical crates pile up behind"),
            (c(4) - 12, "tick", "wrench clinks at the lid (rattle)"),
            (c(4), "pop", "？"),
            (c(5), "stamp", "不用: the pile vanishes, the wrench is put down"),
            (c(6), "slide", "研發術語 tag slides in; a card arrives beside the crate"),
            (T["she"], "flap", "sign 設定"),
            (T["c"], "flap", "second line Config"),
            (c(8), "tap", "the card bounces off the sealed lid"),
            (c(9), "pop", "the crate unfolds a running box with a slot"),
            (c(9) + 3, "whoosh", "camera to 測試環境"),
            (c(10), "slide", "a card slides into the box's slot (DB＝測試資料庫)"),
            (c(10) + 6, "chime", "the box links to its ledger"),
            (T["pan"][0] + 2, "whoosh", "pan to 正式環境 (blurred)"),
            (T["pan"][1] + 2, "pop", "a second box unfolds in 正式環境"),
            (T["ins2"], "slide", "a card slides into its slot (DB＝正式資料庫)"),
            (T["ins2"] + 6, "chime", "the box links to its ledger"),
            (T["huan"], "pop", "chip 環境變數 / Environment variable"),
            (T["hop3"][1], "pop", "小單 hops over the crate"),
            (T["ride2"][0] + 10, "pop", "a copy of the 正式 card lands on 小單's head"),
            (T["copies"][0] + 6, "whoosh", "a card flies up into the rack; the camera follows"),
            (T["up"][0] + 6, "step", "小單 rides up its line beside the rack"),
            (T["copies"][1] + 1, "tick", "the 測試 card's copy lands in the rack"),
            (T["drop"][1] + 1, "tick", "小單 drops its card into the last slot"),
            (T["P"], "pop", "Parameter Store tile snaps in"),
            (c(13), "slide", "Vortex 參考 mark beside the tile"),
            (c(13) + 18, "pop", "小單 gives a small hop"),
            (sc.dur - 38, "slide", "研發術語 tag leaves")]
