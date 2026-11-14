"""S02 一個大後端 (941 f): the big 後端 opens into one block with four compartments, and hurts three ways."""
import json
from geo_a import TITLE, BAY_WS, BAY_GAP, BAY_IN, SHELL

W2 = {"cai": "菜單", "ding": "訂單", "fu": "付款", "tong": "通知", "hao": "好懂", "yici": "一次", "dan": "單體式架構",
      "ma": "麻煩", "jiu": "就來", "le": ("來了", 5), "gai": "改一個", "cuo": "錯字", "zi": ("字", 6),
      "shang": ("上線", 7), "xian": ("線", 7), "ji": "機器", "li": "力氣", "guang": "吃光", "si": "四個", "cai2": ("踩", 12)}


def lay(ws):
    """Bay rects [x, w] for four widths (the shell's inner width stays constant)."""
    out, x = [], SHELL["x"] + BAY_IN
    for w in ws:
        out.append([x, w])
        x += w + BAY_GAP
    return out


LAYOUTS = {"E": lay(BAY_WS), "SW1": lay([250, 282, 342, 254]), "SW2": lay([236, 262, 402, 228]), "SQ": lay([180, 256, 446, 246])}
CRACKS = [[[1150, 382], [1163, 410], [1146, 432], [1171, 466], [1157, 494]],
          [[1652, 758], [1637, 726], [1660, 700], [1641, 664]],
          [[702, 580], [728, 592], [741, 574], [770, 588]]]
# four cursors: [start x, start y (off-frame), rotation, reach x, reach y]; tips meet at (1300, 530) ± 76 after the bounce
CUR = [[200, 470, 90, 880, 470], [1500, -300, 180, 1340, 520], [2800, 640, -90, 1760, 600], [1100, 1400, 0, 1160, 700]]
MEET = [1298, 630]

S02 = ("const LAYS = " + json.dumps(LAYOUTS) + ", CRACKS = " + json.dumps(CRACKS) + ", CUR = " + json.dumps(CUR) + ", MEET = " + json.dumps(MEET) + ";\n") + r"""
const C = GEO.CAM, LY = GEO.LY, SH = GEO.SHELL, BY = GEO.BAYS, BP = GEO.BAYPIC;
S.cam.cut(0, C.D2);
S.future(GEO.NET);
// frame 0 = S01's last frame: the title card has just closed onto its line, which is the 後端's line
// the order line, drawn as two plain rounded bars (same look as S.line): straight, never animated, and not
// counted as media by the frame check when the push to 菜單 lets it run past both edges
[[100, 1300], [1300, 2800]].forEach((r) => Bobo.mk("i", "bb-abs", S.world, {left: (r[0] - 12) + "px", top: (LY - 12) + "px", width: (r[1] - r[0] + 24) + "px", height: "24px", borderRadius: "12px", background: "#FF6B3D", zIndex: "2"}));
const BE = S.station({kind: "bar4", name: "後端", x: GEO.BE.x, y: LY, node: "big", sign: 64, pic: {w: GEO.BE.picW}, z: 5}).show();
const blk = Bobo.mk("div", "bb-abs", S.world, {zIndex: "9"});
// the job names wait over the 後端, just above this framing, in the order S01's juggling left them (訂單 通知 菜單 付款);
// they come into view as the camera pulls back
const POS = GEO.POS;
const PL0 = GEO.JOBS.map((t, i) => GEO.SLOTS[POS[i]]);
const jobs = GEO.JOBS.map((t, i) => S.label({text: t, x: PL0[i][0], y: PL0[i][1], size: 44, parent: blk, z: 12}));
// b01 「同一個程式」: the 後端 opens into one big block; the names line up above it; four compartments slot in
const P = BE.open(CUE.b01 - 2, {x: SH.x, y: SH.y, w: SH.w, h: SH.h, html: "", dur: 16});   // whole and in frame by the cue
// once open, the panel hands over to an identical shell inside the block group (so the whole block can swell as one)
const shell = Bobo.mk("div", "bb-panel", blk, {left: SH.x + "px", top: SH.y + "px", width: SH.w + "px", height: SH.h + "px", zIndex: "1"});
S.init(shell, {opacity: 0}); S.set(shell, CUE.b01 - 1, {opacity: 1}); S.set(P.el, CUE.b01 - 1, {opacity: 0});
S.cam.move(2, CUE.b01 - 2, C.S2c, {ease: "inOut2"});
const HOV = [880, 1180, 1480, 1780];   // hover spots sit between the compartments' plate spots: no drop crosses a waiting name
jobs.forEach((j, i) => S.to(j.el, 4, CUE.b01 - 2, {x: HOV[POS[i]] - PL0[i][0], y: 268 - PL0[i][1], scale: 52 / 44, transformOrigin: "0px 0px"}, "power2.inOut"));
const picAt = (w) => ({x: (w - 6 - BP.w) / 2, y: BP.y, w: BP.w, h: BP.h});
const bays = GEO.KINDS.map((k, i) => {
  const b = GA.bay(S, blk, k, BY[i], picAt(BY[i].w), {z: 9, text: i === 0 ? ["珍", "殊", "珠"] : null});
  b.svg.setAttribute("preserveAspectRatio", "none");
  Bobo.arrive(S, b.el, CUE.b01 + 7 * i, "drop", {dist: 160});   // the compartments slot in from the cue
  return b;
});
S.cam.move(CUE.b01 + 2, W.tong + 10, {zMul: 1.025}, {ease: "sine"});    // a slow drift while the block fills
S.cam.move(CUE.b02 - 22, CUE.b02 - 2, C.S2a, {ease: "inOut2"});            // make room for the chips
// each name drops into its compartment on its spoken word
const land = [W.cai, W.ding, W.fu, W.tong];
jobs.forEach((j, i) => {
  const f = land[i], tx = BY[i].x + 16 - PL0[i][0], ty = BY[i].y + 18 - PL0[i][1];
  S.set(j.el, f - 13, {zIndex: 15}); S.set(j.el, f + 1, {zIndex: 12});   // the flying name rises, crosses above the others, drops in
  S.to(j.el, f - 13, f - 8, {y: 176 - PL0[i][1]}, "power2.out");
  S.to(j.el, f - 9, f - 3, {x: tx}, "power2.inOut");
  S.to(j.el, f - 4, f, {y: ty}, "power2.in");
  S.tween(bays[i].el, f, f + 9, {scale: 1.04}, {scale: 1}, "back.out(2)");
});
// b02 簡單、好懂 slide out from behind the block
const c1 = S.chip({text: "簡單", x: 1960, y: 270, kind: "outline", size: 60, z: 4}).in(CUE.b02, "left", {dist: 330});
const c2 = S.chip({text: "好懂", x: 1990, y: 375, kind: "outline", size: 60, z: 4}).in(W.hao, "left", {dist: 330});
// b03 one 上線 control, pressed once: the whole block deploys together
const up = S.chip({text: "上線", x: 1990, y: 630, kind: "order", size: 72, z: 7}).in(CUE.b03, "right", {dist: 700});
const UPC = {x: 1990 + 116, y: 630 + 60};   // 小單 stands on its top edge (y 628), clear of 好懂 above
const press = (f) => {   // 小單 lands on the button: it goes down under its feet
  S.tween(up.el, f - 3, f, {scale: 1}, {scale: 0.92}, "power2.in"); S.tween(up.el, f, f + 8, {scale: 0.92}, {scale: 1}, "back.out(2)");
  S.ring({x: UPC.x, y: UPC.y, r0: 60, r1: 200, color: "order"}).spread(f);
};
// 小單 (the one we follow, 130 px) walks in with the control and jumps on it
const D0 = S.dan({x: 2400, y: LY - 12, h: 130, seed: 7, pose: "happy", hidden: true});
D0.el.style.scale = "var(--sq) 1"; S.init(D0.el, {"--sq": 1});      // a sideways squeeze (CSS scale, about its feet)
D0.show(CUE.b02 - 2).walk(CUE.b02, CUE.b03 - 4, {x: 1945, y: LY - 12}).pose(CUE.b03 - 2, "curious").look(CUE.b03, 6, -5, 6);
D0.hop(W.yici - 12, W.yici, {x: UPC.x, y: 628}, {peak: 50}).pose(W.yici + 2, "happy");
D0.hop(W.yici + 20, W.yici + 32, {x: 1945, y: LY - 12}, {peak: 60});
press(W.yici);
bays.forEach((b) => { S.set(b.el, W.yici + 3, {borderColor: "#FF6B3D"}); S.set(b.el, W.yici + 16, {borderColor: "#111827"}); });
// b04 單體式架構 lands from oversize on the term itself
S.label({text: "單體式架構", x: 700, y: 120, size: 120, z: 10}).in(W.dan, "oversize");
// b05 the product grows: the block swells, strains and cracks; slow pull back
c1.out(CUE.b05 + 6, "right", {dist: 900}); c2.out(CUE.b05 + 9, "right", {dist: 900});
S.init(blk, {transformOrigin: "1300px 760px"});
S.tween(blk, CUE.b05, CUE.b05 + 30, {scale: 1}, {scale: 1.06}, "power2.inOut");
S.tween(blk, W.le + 4, W.le + 20, {scale: 1.06}, {scale: 1}, "back.out(1.6)");
S.each((f) => { const u = f - (CUE.b05 + 30); blk.style.marginLeft = u > 0 && f < W.le + 4 ? (2.5 * Math.sin(u * 1.7)).toFixed(2) + "px" : "0px"; });
const cracks = CRACKS.map((p) => GA.crack(S, blk, p, 14));
[W.ma, W.jiu, W.le].forEach((f, i) => cracks[i].draw(f));
S.cam.move(CUE.b05 - 6, CUE.b05 + 50, {cx: 1580, cy: 480, z: 0.93}, {ease: "sine"});
// b06 菜單改一個錯字: push to 菜單; 殊 is deleted and 珠 typed in
S.cam.move(CUE.b06 - 24, CUE.b06, C.P6, {ease: "inOut2"});
const sv0 = bays[0].svg, caret = sv0.querySelector(".ga-caret"), typo = sv0.querySelector(".ga-typo"), fix = sv0.querySelector(".ga-fix");
[0, 8, 16, 24].forEach((d) => { S.set(caret, W.gai + d, {attr: {opacity: 1}}); S.set(caret, W.gai + d + 5, {attr: {opacity: 0.001}}); });
S.set(caret, W.gai + 29, {attr: {opacity: 1}});
S.set(typo, W.cuo - 6, {attr: {opacity: 0}});
S.tween(caret, W.cuo - 6, W.cuo - 4, {attr: {x: 194}}, {attr: {x: 157}}, "none");
S.set(fix, W.zi, {attr: {opacity: 1}});
S.tween(fix, W.zi, W.zi + 7, {scale: 1.35, transformOrigin: "50% 60%"}, {scale: 1}, "back.out(2)");
S.tween(caret, W.zi, W.zi + 1, {attr: {x: 157}}, {attr: {x: 194}}, "none");
S.set(caret, W.zi + 12, {attr: {opacity: 0}});
// b07 the whole 後端 redeploys: back to the block, 上線 pressed, all four compartments go dark and restart together
S.cam.move(CUE.b07 - 16, CUE.b07, C.S2, {ease: "inOut2"});
D0.pose(W.ma, "alarmed").look(W.ma, -5, -7, 6);
D0.hop(CUE.b06 - 22, CUE.b06 - 12, {x: 2120, y: LY - 12}, {peak: 50}).hide(CUE.b06 - 11);   // hops off right as the camera pushes to 菜單
D0.show(CUE.b07 - 30).walk(CUE.b07 - 26, CUE.b07 - 14, {x: 1945, y: LY - 12});               // and walks back while the camera returns
D0.hop(CUE.b07 - 10, CUE.b07 + 2, {x: UPC.x, y: 628}, {peak: 50}).pose(CUE.b07 + 6, "waiting");
press(CUE.b07 + 2);
// once all four are back, 小單 jumps onto the block's roof, runs along it and drops into 菜單's compartment
D0.pose(W.xian + 3, "happy").hop(W.xian + 8, W.xian + 20, {x: 1850, y: SH.y - 2}, {peak: 110});
D0.walk(W.xian + 22, W.xian + 50, {x: 860, y: SH.y - 2}).hop(W.xian + 52, W.xian + 64, {x: 843, y: 712}, {peak: 70}).pose(W.xian + 66, "curious");
bays.forEach((b, i) => GA.shutter(S, b.el, CUE.b07 + 10, W.xian + 3, {w: BY[i].w - 6, h: BY[i].h - 6, r: 40}));
// b08 付款 gets busy: slips stream in through the 後端's door and the 付款 compartment swells
const tween4 = (f0, f1, L, e) => bays.forEach((b, i) => {
  S.to(b.el, f0, f1, {left: L[i][0], width: L[i][1]}, e || "power2.inOut");
  S.to(b.svg, f0, f1, L === LAYS.E ? {left: (L[i][1] - 6 - BP.w) / 2, width: BP.w} : {left: 10, width: L[i][1] - 26}, e || "power2.inOut");
  S.to(jobs[i].el, f0, f1, {x: L[i][0] + 16 - PL0[i][0]}, e || "power2.inOut");
});
[0, 9, 17, 24, 30].forEach((d, k) => {
  const D = S.dan({x: 2700, y: LY - 12, h: 120, seed: 60 + k, pose: "happy"});
  const f0 = CUE.b08 - 20 + d, f1 = f0 + 34;
  D.walk(f0, f1, {x: 1236, y: LY - 12}); D.clip(f0, f1 + 2, {left: GEO.BE.x}); D.hide(f1 + 1);
  S.tween(bays[2].el, f1 - 4, f1 + 6, {scale: 1.06}, {scale: 1}, "back.out(2)");
});
tween4(CUE.b08 - 6, CUE.b08 + 18, LAYS.SW1, "back.out(1.4)");
S.tween(D0.el, CUE.b08 - 6, CUE.b08 + 18, {"--sq": 1}, {"--sq": 0.93}, "back.out(1.4)");
// b09 the board slides in from the side: 機器資源 fills to the top
const bd = S.board({x: GEO.BOARD2.x, y: GEO.BOARD2.y, cols: 8, g: GEO.BOARD2.g, idle: ["機器資源"], z: 6}).in(CUE.b09, "right", {dist: 900});
bd.flip(W.ji - 4, ["機器資源    "], {hl: [[0, 4], [0, 5], [0, 6], [0, 7]], at: [W.ji - 4, W.ji + 4, W.li + 2, W.guang]});
tween4(W.li - 8, W.guang, LAYS.SW2, "power2.inOut");
D0.pose(W.li - 8, "alarmed").slide(W.li - 8, W.guang, {x: LAYS.SW2[0][0] + LAYS.SW2[0][1] / 2, y: 712});
S.tween(D0.el, W.li - 8, W.guang, {"--sq": 0.93}, {"--sq": 0.84}, "power2.inOut");
S.to(bays[2].svg, W.li - 8, W.guang, {height: 214, top: BP.y - 22}, "power2.inOut");
// b10 菜單 is squeezed thin and spins; its customer waits
tween4(CUE.b10 - 14, CUE.b10, LAYS.SQ, "power3.out");
D0.pose(CUE.b10 - 12, "squeezed").slide(CUE.b10 - 14, CUE.b10, {x: LAYS.SQ[0][0] + LAYS.SQ[0][1] / 2, y: 712});
S.tween(D0.el, CUE.b10 - 14, CUE.b10, {"--sq": 0.84}, {"--sq": 0.6}, "power3.out");   // squeezed thin with its compartment
const sp = GA.spinner(S, blk, LAYS.SQ[0][0] + LAYS.SQ[0][1] / 2, 535, 34, {z: 13});
S.set(sp.el, CUE.b10, {opacity: 1}); sp.run(CUE.b10, CUE.b10 + 40);
S.tween(sp.el, CUE.b10, CUE.b10 + 7, {scale: 1.5}, {scale: 1}, "expo.out");
// …then everything settles back before the next pain; the customer goes in
const BACK = CUE.b10 + 40;
S.set(sp.el, BACK, {opacity: 0});
tween4(BACK - 2, BACK + 12, LAYS.E, "back.out(1.3)");
S.to(bays[2].svg, BACK - 2, BACK + 12, {height: BP.h, top: BP.y}, "power2.out");
bd.flip(BACK, ["Vortex 茶鋪"], {stagger: 2, align: "center"});   // the meter's moment is over: back to its idle name
D0.slide(BACK - 2, BACK + 12, {x: LAYS.E[0][0] + LAYS.E[0][1] / 2, y: 712}).pose(BACK + 2, "happy");
S.tween(D0.el, BACK - 2, BACK + 12, {"--sq": 0.6}, {"--sq": 1}, "back.out(1.6)");
D0.pose(CUE.b11 + 2, "alarmed").look(CUE.b11 + 2, -6, -4, 6).look(CUE.b12 - 6, 6, -3, 5).pose(CUE.b12, "squeezed").pose(CUE.b12 + 14, "alarmed");
// b11 four teams reach into the same code from four edges; b12 they collide in the middle: 衝突, and shove again
CUR.forEach((c, i) => {
  const K = GA.cursor(S, blk, c[0], c[1], c[2], 120, 16);
  S.init(K.el, {opacity: 0}); S.set(K.el, CUE.b11 - 14 + 4 * i, {opacity: 1});
  S.tween(K.el, CUE.b11 - 14 + 4 * i, CUE.b11 + 4 * i, {x: 0, y: 0}, {x: c[3] - c[0], y: c[4] - c[1]}, "expo.out");
  [0, 1, 2].forEach((k) => S.to(K.el, CUE.b11 + 10 + 4 * i + 12 * k, CUE.b11 + 16 + 4 * i + 12 * k, {x: c[3] - c[0] + (k % 2 ? -14 : 12), y: c[4] - c[1] + (k % 2 ? 10 : -8)}, "power2.inOut"));
  const tx = MEET[0] + (i === 0 ? -26 : i === 2 ? 26 : 0) - c[0], ty = MEET[1] + (i === 1 ? -26 : i === 3 ? 26 : 0) - c[1];
  const bx = i === 0 ? -50 : i === 2 ? 50 : 0, by = i === 1 ? -50 : i === 3 ? 50 : 0;
  S.to(K.el, CUE.b12 - 12, CUE.b12, {x: tx, y: ty}, "power3.in");
  S.to(K.el, CUE.b12, CUE.b12 + 8, {x: tx + bx, y: ty + by}, "back.out(2)");
  S.to(K.el, W.cai2 - 6, W.cai2, {x: tx + bx * 0.2, y: ty + by * 0.2}, "power3.in");
  S.to(K.el, W.cai2, W.cai2 + 10, {x: tx + bx, y: ty + by}, "back.out(2)");
});
const stp = S.stamp({text: "衝突", x: MEET[0], y: MEET[1] - 34, size: 64, color: "red", rot: -8}).hit(CUE.b12);
S.tween(stp.el, W.cai2, W.cai2 + 6, {scale: 1.18}, {scale: 1}, "power3.out"); S.cam.shake(W.cai2, {amp: 7, dur: 9});
""".replace("TITLE", TITLE)


def sfx2(S2):
    w = S2.word
    W = {k: (w(*v) if isinstance(v, tuple) else w(v)) for k, v in W2.items()}
    ev = [
          (S2.cue(1) - 18, "whoosh", "後端 opens into one big block (calm tone)")]
    ev += [(S2.cue(1) + 7 * i, "pop", f"compartment {n} slots in") for i, n in enumerate(["菜單", "訂單", "付款", "通知"])]
    ev += [(W[k], "flap", f"name {n} drops into its compartment") for k, n in (("cai", "菜單"), ("ding", "訂單"), ("fu", "付款"), ("tong", "通知"))]
    ev += [(S2.cue(2), "slide", "chip 簡單 slides out of the block"), (W["hao"], "slide", "chip 好懂"),
           (S2.cue(3), "slide", "上線 control slides in"), (W["yici"], "tap", "小單 jumps on 上線: pressed once; the block deploys"),
           (W["dan"], "pop", "label 單體式架構 lands"), (S2.cue(5), "whoosh", "the block swells (strain creak)")]
    ev += [(W[k], "strike", "a crack runs through the block") for k in ("ma", "jiu", "le")]
    ev += [(S2.cue(6) - 24, "whoosh", "push to 菜單"), (W["cuo"] - 6, "tap", "殊 deleted"), (W["zi"], "write", "珠 typed in"),
           (S2.cue(7) + 2, "tap", "小單 jumps on 上線 again"), (S2.cue(7) + 10, "stamp", "all four compartments go dark (restart sound)"),
           (W["xian"] + 3, "confirm", "all four come back together")]
    ev += [(S2.cue(8) + 14 + d, "step", "a slip goes into the 後端; 付款 swells") for d in (0, 9, 17, 24, 30)]
    ev += [(S2.cue(2), "step", "小單 walks in beside the block"), (W["xian"] + 20, "pop", "小單 lands on the block's roof"),
           (W["xian"] + 22, "step", "小單 runs along the roof"), (W["xian"] + 64, "pop", "小單 drops into 菜單's compartment"),
           (S2.cue(10), "delay", "小單 squeezed thin as 付款 swells")]
    ev += [(S2.cue(9), "slide", "board slides in: 機器資源")]
    ev += [(f, "flap", "meter cell fills") for f in (W["ji"] - 4, W["ji"] + 4, W["li"] + 2, W["guang"])]
    ev += [(S2.cue(10), "delay", "菜單 squeezed thin, spinner"), (S2.cue(10) + 40, "flap", "board flips back to its idle Vortex 茶鋪; compartments settle")]
    ev += [(S2.cue(11) + 4 * i, "tap", f"cursor {i + 1} reaches in") for i in range(4)]
    ev += [(S2.cue(12), "stamp", "cursors collide: 衝突 (four overlapping clicks)"), (W["cai2"], "stamp", "a second shove on 踩到腳")]
    return ev
