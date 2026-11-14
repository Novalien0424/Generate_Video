"""ch02 group T2 (S07T 研發術語：佇列和它的親戚, 1713 frames): writes index.html, compositions/s07t.html, assets/tprops.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch02 T2

Never edit the generated HTML: change this file (or ../T1/tprops.js, the props shared by both 研發術語 groups of
unit 2) and rebuild. Every frame is scene-local and comes from cues.json (CUE.bNN) or character times (W.*).

World (one map):
  region A  the two lanes of S05, small: tangerine 要等 lane (訂單服務 → the window with its clock → 付款服務)
            and the green 不用等 lane (訂單服務 → the queue of cups → 通知服務); the board; the queue's stop Q (b01–b06)
  branches  three green lines leave Q, run in a short corridor and drop to three stops close by: SNS (x 1300),
            SES (x 1950), Kinesis (x 2600), all at y 1430 (b07–b15); each stop's passing props (subscribers, laptops)
            step away when the camera moves on, the devices of stop 3 sit below the row of stops
  the card  the term card rises (HUD) and takes the four tiles from the map; MQ joins; the camera of the card pushes
            to the Lambda tile, whose lower band opens on the worker panel (b16–b22); then the whole card (b23)
Frame 0 is the plate before.png (group C frame 629); the last frame is after.png (group C frame 630).
"""
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch02", "T2")
SC = G.scene("S07T")
PROPS = HERE.parent / "T1" / "tprops.js"   # one props file for both unit-2 asides (written in T1)


def words(sc, table):
    out = {}
    for k, v in table.items():
        t, after, nth = (v + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return out


def compact(js):
    return " ".join(s.strip() for s in js.splitlines() if s.strip() and not s.strip().startswith("//"))


WT = words(SC, {
    "yu": "逾時", "gang": "剛才", "aws": ("AWS", 5), "yi": ("一則", 8), "tong": ("同時", 8), "email": ("Email", 12),
    "yuan": "源源", "liu": ("資料流", 13), "zhe": "這些名字", "vortex": "Vortex", "ye": "也是", "jia": "這一家",
    "you": "有訊息", "zhong": ("這種做法", 21), "pao": ("跑一小段", 19), "lian": "連機器",
})

JS = r"""
const W = @W@;
const B = Bobo, C = B.C, mk = B.mk;
const CAM = {
  A: {cx: 960, cy: 560, z: 1}, Q: {cx: 1076, cy: 760, z: 1.75}, W: {cx: 1620, cy: 1070, z: 0.9},
  F1: {cx: 1410, cy: 1420, z: 1.25}, PH: {cx: 1756, cy: 1430, z: 1.8}, F2: {cx: 2200, cy: 1320, z: 1.9},
  F3a: {cx: 2330, cy: 1460, z: 1.4}, F3: {cx: 2310, cy: 1570, z: 1.3}, PB: {cx: 1715, cy: 1000, z: 0.72}
};
const CUT = S.cutaway({before: "assets/plates/before.png", after: "assets/plates/after.png"});
CUT.open(9);
CUT.close();
CUT.tag.el.style.zIndex = "20";
S.cam.cut(0, CAM.A);
// the map is texture below 0.75 zoom (the kit card's threshold: overviews, the pull back under the card) and while the
// camera's pan blur streaks it (the library's own 0.6 px filter threshold): nothing in it is read in those frames
S.each((f) => { const bl = S.cam.blurAt(f); if (S.cam.at(f).z < 0.75 || bl[0] + bl[1] > 0.6) S.world.setAttribute("data-layout-ignore", ""); else S.world.removeAttribute("data-layout-ignore"); });
const P = TK.G;
// ---------------------------------------------------------------- region A: the two lanes (S05's picture, small)
const futA = S.future({x0: -300, y0: -200, x1: 2200, y1: 1100, seed: 51, n: 12});
const futB = S.future({x0: 600, y0: 1000, x1: 3300, y1: 2200, seed: 53, n: 14});
const LT = S.line({pts: [[40, 440], [1560, 440]]}).full(0);
const LB = S.line({pts: [[40, 860], [1600, 860]], color: "green"}).full(0);
const tSp = TK.svc(S, {kind: "spike", name: "訂單服務", x: 300, y: 440, pw: 170, sign: 44});
const tTi = TK.svc(S, {kind: "till", name: "付款服務", x: 1360, y: 440, pw: 170, sign: 44});
const bo = TK.booth(S, {x: 900, base: 440, plate: "API", plateOn: true, clock: true, hand0: 2, z: 6});
bo.hand(CUE.b01 + 46, CUE.b01 + 49, 2, 3).hand(CUE.b02 + 24, CUE.b02 + 27, 3, 4).hand(CUE.b04 - 3, CUE.b04, 4, 5);
const bSp = TK.svc(S, {kind: "spike", name: "訂單服務", x: 300, y: 860, pw: 170, sign: 44, line: "green", band: "order"});
const bBe = TK.svc(S, {kind: "bell", name: "通知服務", x: 1380, y: 860, pw: 170, sign: 44, line: "green"});
const Qu = S.queue({line: LB, s: LB.sOf([920, 860]), gap: 80, dir: -1, size: 72});
for (let i = 0; i < 4; i++) Qu.add(-40 + i);
Qu.add(CUE.b03);
const ss = S.termSign({zh: "同步", en: "Sync", x: 1610, y: 290, size: 64, state: "blank"});
const as = S.termSign({zh: "非同步", en: "Async", x: 1630, y: 690, size: 64, state: "blank"});
ss.in(CUE.b01, "drop");
as.in(CUE.b01 + 6, "drop");
ss.flip(CUE.b02, "two");
as.flip(CUE.b03, "two");
const bd = S.board({x: 1170, y: 24, cols: 4, g: 64, idle: ["逾時"], z: 8});
bd.flip(3, ["逾時"], {hl: [[0, 1], [0, 2]], align: "center"});
bd.in(W.yu, "top", {dist: 360});
bd.flip(CUE.b04, ["Timeout"], {hl: "all"});
bo.clockBeat(CUE.b04);
// 小單 waits at the window; the limit comes, it is let go and walks back along its lane
const D = S.dan({x: 850, y: 428, h: 150, pose: "waiting", seed: 21});
S.hud.appendChild(D.el);
D.el.style.zIndex = "15";
D.look(10, 8, -2).look(CUE.b02 - 6, 3, -10).look(CUE.b02 + 20, 8, -2).look(CUE.b03 - 6, 4, 9).lean(CUE.b03 - 6, 4, 8);
D.look(W.yu - 4, 6, -9).lean(W.yu - 4, 0, 6);
D.pose(CUE.b04, "alarmed").lean(CUE.b04, -6, 4);
D.pose(CUE.b04 + 14, "neutral").lean(CUE.b04 + 14, 0, 6).look(CUE.b04 + 14, -8, 0).walk(CUE.b04 + 18, CUE.b05 - 8, {x: -130, y: 428});
D.hide(CUE.b05 - 6);
// b05 the line of cups gets its stop and its sign (push to the queue); cups keep joining and 通知服務 takes them
const qn = TK.node(S, {x: 1010, y: 860, line: "green", z: 6});
qn.pop(CUE.b05 - 14);
const qpost = mk("i", "bb-post", S.world, {left: "1008.5px", top: "755px", height: "84px", zIndex: "5"});
B.arrive(S, qpost, CUE.b05 - 10, "maskUp", {dur: 6});
const qs = S.termSign({zh: "訊息佇列", en: "Message queue", x: 774, y: 600, size: 64, state: "blank"});
qs.in(CUE.b05 - 8, "drop");
qs.flip(CUE.b05, "two");
S.cam.move(CUE.b05 - 40, CUE.b05, CAM.Q);
Qu.add(CUE.b05 + 30); Qu.take(CUE.b05 + 46); Qu.add(W.aws); Qu.take(W.aws + 30); Qu.add(CUE.b06 - 14);
bBe.beat(CUE.b05 + 46); bBe.beat(W.aws + 30);
const tSQS = S.awsTile({id: "sqs", x: 610, y: 585, layout: "under", size: 44, z: 8});
tSQS.snap(CUE.b06, {from: "left", dist: 420});
// ---------------------------------------------------------------- b07 three green branches leave Q and end in three stops close by
// (the corridor segments are split where the stop-2 framing begins, so the midpoint frame keeps every line near the frame)
const SY = 1430;
const BR = {
  b1: S.line({pts: [[1010, 860], [970, 900], [970, 1140], [1300, 1140], [1300, 1420]], color: "green", z: 2}),
  b2a: S.line({pts: [[1010, 860], [1010, 1080], [1720, 1080]], color: "green", z: 2}),
  b2c: S.line({pts: [[1700, 1080], [1950, 1080], [1950, 1420]], color: "green", z: 2}),
  b3a: S.line({pts: [[1010, 860], [1050, 900], [1050, 1020], [1720, 1020]], color: "green", z: 2}),
  b3c: S.line({pts: [[1700, 1020], [2600, 1020], [2600, 1420]], color: "green", z: 2}),
  b3d: S.line({pts: [[2600, 1046], [2600, 1420]], color: "green", z: 2})
};
const D7 = CUE.b07 - 18;
BR.b1.draw(D7, CUE.b07); BR.b2a.draw(D7, D7 + 12); BR.b2c.draw(D7 + 12, CUE.b07); BR.b3a.draw(D7, D7 + 9); BR.b3c.draw(D7 + 9, CUE.b07); BR.b3d.full(CUE.b07);
S.cam.move(CUE.b07 - 22, CUE.b07, CAM.W);
const n1 = TK.node(S, {x: 1300, y: SY, line: "green", z: 6}).pop(CUE.b07 + 2);
const n2 = TK.node(S, {x: 1950, y: SY, line: "green", z: 6}).pop(CUE.b07 + 4);
const n3 = TK.node(S, {x: 2600, y: SY, line: "green", z: 6}).pop(CUE.b07 + 6);
// ---------------------------------------------------------------- stop 1: SNS, the loudspeaker; one message to every subscriber
S.cam.move(CUE.b08 - 24, CUE.b08, CAM.F1, {blur: true});
const st1 = TK.svc(S, {svg: TK.PIC.speaker, x: 1300, y: SY, pw: 190, node: false, z: 5});
S.init(st1.pic, {opacity: 0});
B.arrive(S, st1.pic, CUE.b08, "maskUp", {dur: 12});
const tSNS = S.awsTile({id: "sns", x: 1055, y: 1210, layout: "under", size: 44, z: 8});
tSNS.snap(CUE.b08 + 9, {from: "left", dist: 360});
const p1 = mk("i", "bb-post", S.world, {left: "1298.5px", top: "1454px", height: "30px", zIndex: "5"});
B.arrive(S, p1, CUE.b08 + 14, "maskDown", {dur: 6});
const sg1 = S.termSign({zh: "發布／訂閱", en: "Pub/Sub", x: 949, y: 1484, size: 56, state: "blank"});
sg1.in(CUE.b08 + 20, "drop");
const SL = [
  S.line({pts: [[1324, 1430], [1380, 1430], [1620, 1190], [1660, 1190]], color: "green", z: 2}),
  S.line({pts: [[1324, 1430], [1660, 1430]], color: "green", z: 2}),
  S.line({pts: [[1324, 1430], [1380, 1430], [1620, 1670], [1660, 1670]], color: "green", z: 2})
];
SL.forEach((l, i) => l.draw(CUE.b08 - 16 + 2 * i, CUE.b08 - 4 + 2 * i));
const sb1 = TK.picEl(S, {svg: B.pic("bell"), x: 1660, y: 1135, w: 150, z: 6});
const ph = S.phone({x: 1660, y: 1230, h: 400, screen: "confirm", z: 6});
const sb3 = TK.picEl(S, {svg: B.pic("ledger"), x: 1660, y: 1615, w: 150, z: 6});
sb1.in(CUE.b08 - 6, "right", {dist: 300}); ph.in(CUE.b08 - 2, "right", {dist: 300}); sb3.in(CUE.b08 + 2, "right", {dist: 300});
const lm = S.line({pts: [[1300, 1340], [1300, 1430]], color: "green", w: 2, z: 1});
const m0 = TK.rider(S, {svg: P.note, size: 58, z: 7}).on(W.yi - 2).off(W.tong - 18);
m0.leg(lm, W.yi - 2, W.tong - 18, 0, lm.L, "in2");
const cps = SL.map((l) => TK.rider(S, {svg: P.note, size: 58, z: 7}).on(W.tong - 18).off(CUE.b09 + 2).leg(l, W.tong - 18, CUE.b09, 0, l.L - 4, "inOut2"));
// the broadcast: a ring goes out from the loudspeaker as the message leaves, and all three lines carry it at once
S.ring({x: 1300, y: 1480, r0: 50, r1: 260, color: "green", w: 12, z: 6}).spread(W.yi - 14);
SL.forEach((l) => { S.tween(l.path, W.tong - 18, W.tong - 9, {attr: {"stroke-width": 24}}, {attr: {"stroke-width": 40}}, "power2.out"); S.tween(l.path, CUE.b09, CUE.b09 + 10, {attr: {"stroke-width": 40}}, {attr: {"stroke-width": 24}}, "power2.inOut"); });
sb1.pulse(CUE.b09); ph.bump(CUE.b09); sb3.pulse(CUE.b09);
sg1.flip(CUE.b10, "two");
S.cam.move(CUE.b11 - 22, CUE.b11, CAM.PH);
TK.banner(S, ph, CUE.b11, "訂單已收到", {size: 56});
// the subscribers step away as the camera leaves for stop 2 (one stop at a time)
sb3.out(CUE.b12 - 14, "bottom", {dist: 500}); sb1.out(CUE.b12 - 12, "bottom", {dist: 700}); ph.out(CUE.b12 - 10, "bottom", {dist: 600});
SL.forEach((l, i) => S.tween(l.el, CUE.b12 - 20 + i, CUE.b12 - 12 + i, {clipPath: "inset(-40px 0px -40px 0px)"}, {clipPath: "inset(-40px 0px -40px 100%)"}, "power3.in"));
// ---------------------------------------------------------------- stop 2: SES sends email to two laptops
S.cam.move(CUE.b12 - 46, CUE.b12, CAM.F2, {blur: true});
const st2 = TK.svc(S, {svg: TK.PIC.envelope, x: 1950, y: SY, pw: 190, node: false, z: 5});
S.init(st2.pic, {opacity: 0});
B.arrive(S, st2.pic, CUE.b12, "maskUp", {dur: 12});
const tSES = S.awsTile({id: "ses", second: "寄 Email", x: 2065, y: 1185, layout: "under", size: 44, z: 8});
tSES.snap(CUE.b12 + 9, {from: "right", dist: 400});
const lap = [1165, 1365].map((y) => TK.picEl(S, {svg: TK.PIC.laptop, x: 2400, y: y, w: 140, z: 6}));
lap[0].in(CUE.b12 + 4, "right", {dist: 300}); lap[1].in(CUE.b12 + 8, "right", {dist: 300});
const envs = [0, 1].map(() => B.svgBox(S.world, TK.PIC.envFly, "56 52 188 130", 120, 83, 1890, 1260));
envs.forEach((e, i) => {
  const f0 = (i ? W.email : CUE.b12 + 14), dy = i ? 115 : -85;
  e.style.zIndex = "7";
  S.init(e, {opacity: 0});
  S.set(e, f0, {opacity: 1});
  S.tween(e, f0, f0 + 9, {x: 0, y: 0, rotation: 0}, {x: 300, y: -190, rotation: -8}, "power2.out");
  S.tween(e, f0 + 9, f0 + 18, {x: 300, y: -190, rotation: -8}, {x: 520, y: dy, rotation: 0}, "power2.in");
  S.set(e, f0 + 18, {opacity: 0});
  lap[i].pulse(f0 + 20);
});
lap[0].out(CUE.b13 - 4, "bottom", {dist: 600}); lap[1].out(CUE.b13 - 2, "bottom", {dist: 500});
// ---------------------------------------------------------------- stop 3: Kinesis takes a stream from a dozen devices
// three rows of four devices on feeder lines that merge into one ribbon; the first row arrives as the tile lands
S.cam.move(CUE.b13 - 23, CUE.b13, CAM.F3a, {blur: true});
S.cam.move(CUE.b15 - 22, CUE.b15, CAM.F3);
n3.light(CUE.b13, 10);
const tKIN = S.awsTile({id: "kinesis", x: 2640, y: 1180, layout: "under", size: 44, z: 8});
tKIN.snap(CUE.b13 + 9, {from: "top", dist: 360});
const sg3 = S.termSign({zh: "串流", en: "Streaming", x: 2642, y: 1396, size: 56, state: "blank"});
sg3.in(CUE.b13 + 20, "drop");
sg3.flip(CUE.b14, "two");
const RY = [1660, 1780, 1900], M = [2390, 1780], ROWF = [CUE.b13 - 18, W.yuan, CUE.b15 - 10];
const dv = [];
RY.forEach((y, r) => { for (let i = 0; i < 4; i++) { const e = B.svgBox(S.world, TK.PIC.device, "0 0 80 66", 80, 66, 1890 + 100 * i, y - 74); e.style.zIndex = "6"; B.arrive(S, e, ROWF[r] + 3 * i, "left", {dist: 300, dur: 12}); dv.push(e); } });
const strm = TK.stream(S, {trunk: [M, [2600, 1780], [2600, 1456]], feeders: [[[1860, 1660], [2270, 1660], [2390, 1780]], [[1860, 1780], [2390, 1780]], [[1860, 1900], [2270, 1900], [2390, 1780]]],
  starts: [CUE.b13 - 12, W.yuan + 10, CUE.b15], gap: 26, speed: 16, r: 10, z: 4});
strm.trickle(CUE.b13 - 12 + 36).flow(CUE.b15).stop(CUE.b16 - 6);
// ---------------------------------------------------------------- b16 pull back; the card rises and takes the four tiles from the map
S.cam.move(CUE.b16 - 54, CUE.b16 - 30, CAM.PB);
const RISE = CUE.b16 - 30;
const K = S.termCard({filled: Bobo.TERM_UNIT1.concat(["api-gateway", "elb"]), title: true, hud: true, x: 0, y: 1150, s: 1});
K.outer.setAttribute("data-layout-allow-overflow", "");
S.each((f) => { K.outer.style.display = f < RISE ? "none" : ""; });
K.place(RISE, CUE.b16, {y: 0}, "inOut2");
const fly = (id, t, f) => K.fill(id, f, {from: {el: t.el, box: TK.screenBox(S, t.box, f - 14)}, dur: 14, line: true});
fly("sns", tSNS, CUE.b16 - 14); fly("ses", tSES, CUE.b16 - 10); fly("sqs", tSQS, CUE.b16 - 6); fly("kinesis", tKIN, CUE.b16 - 2);
K.light("訊息", W.vortex + 20);
const vp = S.vortexPlate({hud: true, layout: "stack", size: 40, logo: 32, x: 1606, y: 610});
vp.in(CUE.b16 + 12, "right");
// b17 the MQ tile (also a queue) joins, next to SQS; its second line stays on the scene's own tile
const tMQ = S.awsTile({id: "amazon-mq", second: "也是佇列", x: 1608, y: 330, layout: "under", size: 44, hud: true, z: 12});
tMQ.snap(CUE.b17, {from: "right", dist: 420});
tMQ.pulse(W.ye + 4, {s: 1.12});
K.fill("amazon-mq", W.jia + 18, {from: tMQ, line: true});
vp.out(CUE.b18 - 18, "right");
// b18 push to the Lambda tile; the card's lower band opens on the worker panel
K.place(CUE.b18 - 22, CUE.b18 - 14, {x: 213}, "inOut2");
K.place(CUE.b18 - 14, CUE.b18, {y: -592, s: 1.4}, "inOut2");
K.tile("lambda").light(CUE.b18);
const panel = mk("div", "bb-abs", K.el, {left: "24px", top: "731px", width: "1548px", height: "309px", background: "#FAFAF7", border: "3px solid #111827", borderRadius: "0px 0px 24px 24px", overflow: "hidden", zIndex: "8"});
S.init(panel, {opacity: 0});
B.arrive(S, panel, CUE.b18 - 2, "maskDown", {dur: 10});
B.leave(S, panel, CUE.b23, "maskUp", {dur: 8});
// while it wipes open or shut the panel crosses band 3's labels (as a flying tile crosses labels in the kit)
S.each((f) => { const w = (f >= CUE.b18 - 12 && f < CUE.b18) || (f >= CUE.b23 - 8 && f < CUE.b23); if (w) panel.setAttribute("data-layout-allow-occlusion", ""); else panel.removeAttribute("data-layout-allow-occlusion"); });
const band3 = [];
["儲存", "登入", "訊息"].forEach((k) => { const h = K.heads[k]; band3.push(h.el); h.c.slots.forEach((s) => { band3.push(s.el); if (s.id && K.tiles[s.id]) band3.push(K.tiles[s.id].el); }); });
TK.window(S, band3, [[0, CUE.b18 - 1], [CUE.b23 - 8, S.dur + 1]]);
K.unlight("訊息", CUE.b18 - 1);
// the panel's green line: the stretch under 小單 is there when the panel opens; the rest draws in with the message
const gl = S.line({parent: panel, pts: [[1620, 270], [690, 270]], color: "green", w: 20, z: 2});
gl.draw(CUE.b18 - 12, CUE.b18 - 2, {s0: 0, s1: 620}).draw(W.you - 6, CUE.b19 - 2, {s0: 620, s1: gl.sOf([700, 270])});
K.tile("lambda").pulse(W.you + 8, {s: 1.12});
S.ring({parent: panel, x: 712, y: 236, r0: 40, r1: 190, color: "green", w: 10, z: 7}).spread(CUE.b19 - 2);
const wk = TK.worker(S, panel, {x: 407, ground: 270, tx: 520});
const tok = TK.rider(S, {parent: panel, svg: P.note, size: 56, lift: 0.95, z: 6}).on(W.you - 6).off(W.pao + 30);
tok.leg(gl, W.you - 6, CUE.b19 - 2, 0, gl.sOf([712, 270]), "out2");
wk.wake(CUE.b19).run(W.pao, CUE.b20 - 8).sleep(CUE.b20);
const tk = S.tick({parent: panel, x: 712, y: 232, size: 60, z: 6});
tk.draw(W.pao + 30);
wk.dotted(CUE.b21);
const tag = S.tag({parent: panel, text: "AWS 代管", x: 214, y: 150, size: 40, z: 6});
tag.in(CUE.b21 + 8);
const sgS = S.termSign({parent: panel, zh: "無伺服器", en: "Serverless", x: 736, y: 22, size: 44, state: "blank"});
sgS.in(W.zhong + 6, "drop");
sgS.flip(CUE.b22, "two");
// 小單 walks onto the panel's green line and watches the worker
const DP = TK.toWorld(CAM.PB, 1753, 809), DIN = TK.toWorld(CAM.PB, 2010, 809);
D.place(CUE.b18 - 4, DIN.x, DIN.y).size(CUE.b18 - 4, CUE.b18 - 3, 150 / CAM.PB.z).pose(CUE.b18 - 4, "neutral").look(CUE.b18 - 4, -8, 0).lean(CUE.b18 - 4, 0, 1);
D.show(CUE.b18 + 22).walk(CUE.b18 + 24, CUE.b18 + 54, {x: DP.x, y: DP.y});
D.pose(CUE.b18 + 56, "curious").look(CUE.b18 + 56, -8, 2);
D.look(W.you, -6, 6).pose(CUE.b19, "alarmed").pose(CUE.b19 + 16, "happy").look(CUE.b19 + 16, -9, 0);
D.pose(CUE.b20, "neutral").blink(CUE.b20 + 6).look(CUE.b21 - 6, -10, 3).pose(CUE.b21 + 8, "curious");
D.look(CUE.b22 - 6, -6, -6).pose(CUE.b22, "happy");
D.walk(CUE.b23 - 14, CUE.b23 + 2, {x: DIN.x, y: DIN.y});
// b23 the panel closes; the whole card for a beat, 入口 and 訊息 lit; then the wipe closes onto the story
K.place(CUE.b23, CUE.b23 + 12, {y: 0, s: 1}, "inOut2");
K.place(CUE.b23 + 12, CUE.b23 + 21, {x: 0}, "inOut2");
K.light("入口", CUE.b23 + 22);
K.light("訊息", CUE.b23 + 26);
// ---------------------------------------------------------------- where each part of the map is visible
const regA = [futA.el, LT.el, LB.el, tSp.el, tTi.el, bo.el, bSp.el, bBe.el, ss.el, as.el, bd.el, qn.el, qpost, qs.el, tSQS.el].concat(Qu.toks.map((t) => t.el));
TK.window(S, regA, [[0, CUE.b08], [CUE.b16 - 56, CUE.b16 - 6]]);
TK.window(S, [BR.b1.el, n1.el, st1.el, tSNS.el, p1, sg1.el, lm.el, m0.el].concat(cps.map((c) => c.el)), [[CUE.b07 - 24, CUE.b12], [CUE.b16 - 56, CUE.b16 - 6]]);
TK.window(S, [sb1.el, ph.el, sb3.el].concat(SL.map((l) => l.el)), [[CUE.b07 - 24, CUE.b12]]);
TK.window(S, [BR.b2a.el, BR.b3a.el], [[CUE.b07 - 24, CUE.b12], [CUE.b13 - 24, CUE.b16 - 6]]);
TK.window(S, [BR.b2c.el, BR.b3d.el, n2.el, n3.el, st2.el, tSES.el].concat(envs), [[CUE.b07 - 24, CUE.b16 - 6]]);
TK.window(S, [BR.b3c.el], [[CUE.b07 - 24, CUE.b12], [CUE.b13 - 24, CUE.b16 - 6]]);
TK.window(S, lap.map((l) => l.el), [[CUE.b07 - 24, CUE.b13]]);
TK.window(S, [tKIN.el, sg3.el].concat(dv), [[CUE.b13 - 24, CUE.b16 - 6]]);
TK.window(S, [futB.el], [[CUE.b07 - 24, S.dur + 1]]);
"""


def sfx(sc):
    c, w = sc.cue, WT
    return [
        (9, "flap", "flap wipe opens the 研發術語 canvas"),
        (c(1), "pop", "two blank sign plates drop onto the lanes"),
        (c(1) + 49, "tick", "the window's clock ticks (小單 waiting)"),
        (c(2), "flap", "sign flips to 同步 / Sync"),
        (c(3), "flap", "sign flips to 非同步 / Async"),
        (c(3), "pop", "a cup joins the queue"),
        (w["yu"], "slide", "the board drops in showing 逾時"),
        (c(4), "flap", "the board's yellow 逾時 flaps to Timeout"),
        (c(4), "delay", "the clock reaches its limit; 小單 is let go"),
        (c(5) - 14, "pop", "the queue's stop pops"),
        (c(5), "flap", "sign flips to 訊息佇列 / Message queue"),
        (c(5) + 30, "pop", "a cup joins the queue"),
        (c(5) + 46, "tap", "通知服務 takes the first cup"),
        (w["aws"], "pop", "a cup joins the queue"),
        (c(6), "pop", "official tile SQS snaps in beside the sign"),
        (c(7) - 18, "whoosh", "three green branch lines draw out of the stop; the camera widens"),
        (c(7) + 2, "pop", "three unnamed stops pop"),
        (c(8) - 12, "whoosh", "camera travels to stop 1"),
        (c(8), "chime", "stop 1 opens on a loudspeaker"),
        (c(8) + 9, "pop", "official tile SNS snaps in"),
        (w["yi"] - 2, "pop", "one message leaves the loudspeaker"),
        (w["yi"] - 14, "whoosh", "a broadcast ring goes out from the loudspeaker"),
        (c(9), "chime", "three copies reach three subscribers at the same moment"),
        (c(10), "flap", "sign flips to 發布／訂閱 / Pub/Sub"),
        (c(11), "slide", "the push banner 訂單已收到 drops on the phone"),
        (c(12) - 12, "whoosh", "camera travels to stop 2"),
        (c(12) + 9, "pop", "official tile SES (寄 Email) snaps in"),
        (c(12) + 14, "whoosh", "an envelope flies off"),
        (w["email"], "whoosh", "a second envelope flies off"),
        (c(13) - 12, "whoosh", "camera travels to stop 3"),
        (c(13) + 9, "pop", "official tile Kinesis snaps in"),
        (c(13) - 18, "slide", "the first row of four devices arrives on its feeder line"),
        (w["yuan"], "tick", "four more devices join; the first data dots reach the stop"),
        (c(14), "flap", "sign flips to 串流 / Streaming"),
        (c(15), "slide", "the last four devices arrive; the dots become one ribbon"),
        (c(16) - 30, "slide", "the term card rises from the bottom edge"),
        (c(16) - 14, "tap", "SNS settles into 訊息"),
        (c(16) - 6, "tap", "SQS settles into 訊息"),
        (c(16) + 12, "pop", "the Vortex 參考 plate comes in from the right"),
        (c(17), "pop", "official tile Amazon MQ (也是佇列) snaps in"),
        (w["jia"] + 18, "tap", "Amazon MQ settles next to SQS"),
        (c(18), "chime", "the Lambda tile lights; the worker panel opens"),
        (c(19) - 2, "tap", "a message token arrives on the green line"),
        (c(19), "pop", "the worker wakes"),
        (w["pao"], "step", "the worker runs a few quick steps"),
        (w["pao"] + 30, "confirm", "the task is done (tick)"),
        (c(20), "slide", "the worker sits back down, asleep"),
        (c(21), "write", "the rack redraws as a dotted outline"),
        (c(21) + 8, "pop", "tag AWS 代管 swings in"),
        (w["zhong"] + 6, "pop", "a blank sign plate drops in over the worker"),
        (c(22), "flap", "the sign flips to 無伺服器 / Serverless"),
        (c(23) + 20, "chime", "the whole card, 入口 and 訊息 lit"),
        (sc.dur - 1, "flap", "flap wipe closes onto the story's next frame"),
    ]


# ------------------------------------------------------------------ write
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(PROPS, HERE / "assets/tprops.js")
terms.use(G)
G.add_script("assets/tprops.js")
G.write_scene("s07t", "S07T", compact(JS.replace("@W@", json.dumps(WT))))
G.write_index("第 2 集 · group T2 (S07T 研發術語)")
for f, kind, note in sfx(SC):
    G.sfx("S07T", f, kind, note)
print("sfx:", G.write_sfx(), len(G.events), "events")
print("group T2:", G.dur_f, "frames; W =", WT)
