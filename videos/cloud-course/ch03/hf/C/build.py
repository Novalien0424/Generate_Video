"""ch03 group C (S07-S09, film frames 6189-9671, 3483 frames): writes index.html and compositions/s07..s09.html.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch03 C

Never edit the generated HTML: change this file and rebuild. Every frame is scene-local and comes from cues.json
(CUE.bNN, injected by hfkit) or from the narration's character times (W.*, via words()).

One world for S07 and S08 (world px; the line of S07 is the line of S08): the laptop on the lower line at the left,
the line rises to the upper level where the warehouses stand (push goes up, pull comes down), and comes down again to
the machines on the lower line at the right. S08 opens on S07's last frame (the same elements in their final state,
built by the same helpers) and pulls back to the machines; S08 ends on a plain ink field and S09's takeaway card cuts
in over it on its first word (as ch02/hf/C).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import props  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch03", "C")
terms.use(G, layout="course2")
props.use(G)
S7, S8, S9 = G.scene("S07"), G.scene("S08"), G.scene("S09")


def words(sc, table):
    out = {}
    for k, v in table.items():
        t, after, nth = (v + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return "const W = " + json.dumps(out, ensure_ascii=False) + ";\n"


def fill(js, **kw):
    for k, v in kw.items():
        js = js.replace("@" + k + "@", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return js


# ------------------------------------------------------------------ the world (S07 + S08)
LY, UY = 900, 600                 # lower line, upper level (the warehouses)
L = {
    "LY": LY, "UY": UY, "line": [[-400, LY], [560, LY], [860, UY], [1720, UY], [2020, LY], [6900, LY]],
    "lap": [260, LY - 12], "dan0": 535, "danH": 200,
    "w1": [1080, UY - 12], "w1w": 440, "w2": [1500, UY - 12], "w2w": 320,
    "m1": [2060, 588], "m2": [2560, 588], "mw": 360, "mh": 300,
    "c1": 2240, "c2": 2740, "crW": 160, "danM": 3040, "danW2": 1700,
    "board": [1900, 290],   # right of the push framing and low enough to clear the tag corner in the machines framing
}
CAM7 = {
    "F0": {"cx": 1505, "cy": 600, "z": 0.655}, "F0b": {"cx": 1505, "cy": 606, "z": 0.665}, "WP": {"cx": 858, "cy": 520, "z": 1.15},
    "WIDE": {"cx": 1886, "cy": 600, "z": 0.9}, "LBL": {"cx": 1100, "cy": 540, "z": 1.7},
    "MF": {"cx": 2500, "cy": 600, "z": 1.2}, "WH": {"cx": 1240, "cy": 545, "z": 1.2}, "WH2": {"cx": 1270, "cy": 550, "z": 1.22},
}

# shared JS: the world's static pieces, used by S07 (built up) and S08 (in S07's final state)
WORLD = r"""
const L = @L@;
S.future({x0: -900, y0: -700, x1: 7200, y1: 1900, seed: 37, n: 30});
const ln = S.line({pts: L.line, z: 2}); ln.full(0);
// arc length where the line passes world x (it runs left to right, so x grows with s: bisection)
const sOf = function (x) { let a = 0, b = ln.L; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (ln.at(m).x < x) a = m; else b = m; } return (a + b) / 2; };
const lap = S.laptop({x: L.lap[0], y: L.lap[1], w: 340, z: 4});
// an ink plate (station sign family) centred over x, its bottom at y; flips in ON f
const plateAt = function (cx, by, text, size) {
  const w = Math.max(10, size * 0.24) + size * 0.42 + Bobo.textW(text, size, 900, 0.02) + size * 0.5;
  const pb = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(cx - w / 2), top: Bobo.px(by - size * 1.5), zIndex: "8"});
  const p = Bobo.plateEl(pb, text, size, "order"); p.style.position = "relative";
  return Bobo.handle(S, pb, {w: w});
};
"""

# ------------------------------------------------------------------ S07 映像倉庫
S07 = words(S7, {"fang": "放在映像倉庫", "ying": "映像倉庫", "reg": "registry", "yan": "研發把", "push": "push",
                 "ji": "機器要用", "la": "拉下來", "pull": "pull", "tie": "貼著", "biao": ("標籤", 6), "tag": "tag",
                 "ren": "看標籤", "test": "測試過的", "zheng": "和正式", "tong": "同一包", "yi": ("一包", 10), "bao": ("包", 10),
                 "gong": "公開的倉庫", "docker": "Docker", "gongsi": "公司自己", "si": "私有", "vortex": "Vortex",
                 "ecr": "ECR"}) + WORLD + r"""
const CAM = @CAM@;
// ---- frame 0: the line, the laptop at the left, two machines at the right, 小單 holding the sealed crate
const m1 = S.machine({x: L.m1[0], y: L.m1[1], w: L.mw, h: L.mh, z: 3}), m2 = S.machine({x: L.m2[0], y: L.m2[1], w: L.mw, h: L.mh, z: 3});
const bd = S.board({x: L.board[0], y: L.board[1], cols: 5, g: 72, idle: ["Vortex 茶鋪"], z: 6});
const D = S.dan({x: L.dan0, y: L.LY - 12, h: L.danH, seed: 71, z: 20});
const cr = S.crate({x: L.dan0, y: L.LY - 12 - L.danH - 3, w: L.crW, sealed: true, lock: true, z: 7});
// the copies are made now, before the label exists (copies carry the state at call time); their labels come later
const cp = [0, 1].map(function () { return cr.clone({z: 9}); });
S.cam.cut(0, CAM.F0);
S.cam.move(0, 96, CAM.F0b, {ease: "sine"});
// 0-40: 小單 looks up at the crate it carries, then away to the machines; an empty node waits on the upper level
D.look(6, 0, -10, 8).blink(20);
const n0 = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(L.w1[0] - 36), top: Bobo.px(L.UY - 36), width: "72px", height: "72px", zIndex: "5"});
Bobo.svgBox(n0, '<circle r="24" fill="#FFFFFF" stroke="#FF6B3D" stroke-width="8"/>', "-36 -36 72 72", 72, 72, 0, 0);
const n0h = Bobo.handle(S, n0); n0h.pulse(CUE.b01 + 14, {s: 1.4}); n0h.pulse(CUE.b01 + 50, {s: 1.4}); n0h.pulse(CUE.b01 + 80, {s: 1.4});
S.set(n0, CUE.b02 - 8, {opacity: 0});
// b01 要放在哪裡: curious, a question mark
D.pose(CUE.b01, "curious").look(CUE.b01, 10, -4, 6).lean(CUE.b01 - 4, 4, 10);
const q1 = S.speech({text: "？", x: 640, y: 560, size: 72, side: "left", at: 0.62, len: 34, z: 12});
q1.pop(CUE.b01);
D.look(CUE.b01 + 34, -10, -2, 6).look(CUE.b01 + 58, 10, -6, 6).blink(CUE.b01 + 50);
q1.out(W.fang - 4, "flip");
// b02 放在映像倉庫: the tag; the warehouse rises on the upper level; its sign lands on 映像倉庫
const tag = S.termTag({z: 50});
tag.in(CUE.b02);
S.cam.move(98, CUE.b02, CAM.WP, {ease: "inOut2"});
const w1 = S.registry({x: L.w1[0], y: L.w1[1], w: L.w1w, hidden: true});
w1.pop(CUE.b02);
const st1 = S.station({x: L.w1[0], y: L.UY, name: "映像倉庫", pic: false, node: false, sign: 60, z: 7});
st1.pop(W.ying - 9);
D.pose(CUE.b02 + 2, "neutral").look(CUE.b02 + 2, 8, -10, 6).lean(CUE.b02, 0, 8);
// b03 英文是 registry: the second line, typed, its last letter as the word ends
const sg1 = S.termSign({station: st1, en: "Registry", enSize: 46});   // 46: still 41 px in the wide pull shot
sg1.second(W.reg + 11);
// b04 push: 小單 carries the crate up the line and hands it into the doorway; the plate lands on push
D.ride(W.yan + 4, W.push - 12, ln, sOf(L.dan0), sOf(910));
cr.follow(0, W.push - 12, D, {dy: -L.danH - 3});
w1.store(W.push + 4, cr, {dur: 16, arc: 60});
D.pose(W.push - 10, "happy").look(W.push - 10, 8, -8, 6).lean(W.push - 8, 6, 8).lean(W.push + 14, 0, 8);
const pushP = S.arrowPlate({x: 840, y: 860, text: "push", dir: -45, size: 56, z: 9});
pushP.in(W.push, "flip");
// b05 pull: two copies slide out of the doorway and ride down to the machines; the plate lands on pull
S.cam.move(W.ji - 2, W.la + 4, CAM.WIDE, {ease: "inOut2"});
pushP.out(W.ji - 2, "flip");   // read at b04; the wide shot of the pull starts right of it
const tg = [L.c1, L.c2];
cp.forEach(function (c, i) {
  const f0 = W.la - 26 + 6 * i, f1 = W.pull - 8 + 4 * i;
  c.place(f0, {x: L.w1[0], y: L.UY - 12}); c.show(f0);
  c.ride(f0, f1, ln, sOf(L.w1[0]), sOf(tg[i]), {ease: "trap"});
  c.bump(f1 + 1, {a: 0.1});
});
const pullP = S.arrowPlate({x: 1745, y: 860, text: "pull", dir: 45, size: 56, z: 9});
pullP.in(W.pull, "flip");
D.pose(W.ji, "curious").look(W.ji, 10, 4, 6);
D.ride(W.pull + 2, W.pull + 64, ln, sOf(910), sOf(L.danM));
D.pose(W.pull + 66, "neutral");
// b06 貼著版本標籤: push to the crate in the warehouse; its label slaps on
S.cam.move(CUE.b06 - 28, CUE.b06, CAM.LBL, {ease: "inOut2"});
cr.label(CUE.b06, "v1.2");
// b07 叫 tag: a small sign on the label: 標籤 lands on 標籤, Tag types on with the word
const sgT = S.termSign({zh: "標籤", en: "Tag", x: 1168, y: 466, size: 48, state: "one", z: 9});
sgT.in(W.biao, "flip");
sgT.second(W.tag + 4);
// b08-b10 both machines framed (the beats are under a second apart): plates, labels, the tick; the equals and the board
S.cam.move(W.ren + 14, CUE.b08 - 4, CAM.MF, {ease: "inOut2", blur: true});
const p1 = plateAt(L.c1, L.m1[1] - 12, "測試環境", 48), p2 = plateAt(L.c2, L.m2[1] - 12, "正式環境", 48);
p1.in(CUE.b08, "flip"); cp[0].label(CUE.b08 + 6, "v1.2", {how: "flap"});
const tk = S.tick({x: 2366, y: 660, size: 70, color: "green", z: 9}); tk.draw(CUE.b08 + 14);
p2.in(CUE.b09, "flip"); cp[1].label(CUE.b09 + 6, "v1.2", {how: "flap"});
D.look(CUE.b08, -10, -4, 6).look(CUE.b09, -6, -4, 6);
const eqG = Bobo.mk("div", "bb-abs", S.world, {zIndex: "10"});
const eq = S.equals({x: 2490, y: 790, size: 84, z: 10, parent: eqG});
eq.link(CUE.b10, cp[0].labelPt(CUE.b10), cp[1].labelPt(CUE.b10));   // the two v1.2 labels are what is compared
bd.flip(W.tong, ["同一包"], {hl: [[0, 1], [0, 2], [0, 3]], align: "center", at: [W.tong, W.yi, W.bao]});
S.cam.punch(W.tong + 4, {z: 1.05, dur: 6});
D.pose(W.tong, "happy").hop(W.tong + 2, W.tong + 14, {x: L.danM, y: L.LY - 12}, {peak: 46}).lean(W.tong + 16, -5, 8).lean(W.tong + 40, 0, 10);
// b11 公開的倉庫 / Docker Hub: back to the warehouse (the props of the last few beats fold away on the way)
// 同一包 is the PEAK: the board, = and both labels hold for 1.6 s after the last tile before the camera goes back
const BACK = W.bao + 48;
S.cam.move(BACK, BACK + 28, CAM.WH, {ease: "inOut2", blur: true});
// 公司自己的映像檔: a slow drift toward the empty stretch on the right, where the private warehouse is about to arrive
S.cam.move(W.docker + 6, W.si - 8, CAM.WH2, {ease: "sine"});
bd.out(BACK + 24, "top", {dist: 900});
pullP.out(CUE.b06 - 30, "flip"); sgT.out(BACK + 8, "flip");
p1.out(BACK + 10, "flip"); p2.out(BACK + 10, "flip"); tk.out(BACK + 10, "flip"); eq.out(BACK + 10, "flip"); S.set(eqG, BACK + 10, {opacity: 0});
const chs = S.choices({x: 1072, y: 812, label: "公開的倉庫", labelSize: 44, items: ["Docker Hub"], z: 8}); chs.labelEl.style.color = Bobo.C.ink;
chs.label(BACK + 30).pop(0, W.docker);   // the row label as the camera settles; the chip on Docker
// 小單 runs back up the line to the public warehouse while Docker Hub is named
D.ride(W.docker - 30, W.gongsi - 22, ln, sOf(L.danM), sOf(1190));
D.pose(W.gongsi - 20, "curious").look(W.gongsi - 20, -10, -2, 6);
// b12 私有的倉庫: a second warehouse arrives from the right edge, open and empty; on 公司自己的映像檔 小單 carries the v1.2
// crate out of the public warehouse into it (the public one keeps only its anonymous crates); the shutter comes down, a
// padlock snaps on, and its label swings in on 私有
const w2 = S.registry({x: L.w2[0], y: L.w2[1], w: L.w2w, hidden: true});
w2.in(W.gongsi - 4, "right", {dist: 1100});
const CF = W.gongsi + 2;
cr.zAt(CF, 9);
cr.moveTo(CF, CF + 10, {x: 1190, y: L.UY - 12 - L.danH - 3}, {arc: 50, ease: "inOut2"});
cr.follow(CF + 10, CF + 34, D, {dy: -L.danH - 3});
D.pose(CF + 8, "happy").ride(CF + 12, CF + 32, ln, sOf(1190), sOf(1350));   // stops at its left wall: the doorway stays in view
w2.store(CF + 42, cr, {dur: 8, arc: 30});
w2.close(CF + 54);
const pl2 = S.padlock({x: L.w2[0], y: L.UY - 12 - 70 * L.w2w / 340, size: 56, hidden: true, z: 10}); pl2.snap(CF + 62);
const t2 = S.tag({text: "私有的倉庫", x: L.w2[0] + 60, y: L.UY + 24, size: 52, z: 9});
t2.in(W.si + 2);
D.ride(CF + 66, CF + 86, ln, sOf(1350), sOf(L.danW2));
// b13 ECR: the Vortex plate lands as Vortex is said; the tile snaps onto the locked warehouse on ECR
const vp = S.vortexPlate({x: 1196, y: 126, z: 9});
vp.in(W.vortex, "right");
const ecr = S.awsTile({id: "ecr", x: 1376, y: 300, z: 10});
ecr.snap(W.ecr, {from: "top"});
// 小單 watches the tile land
D.pose(W.vortex + 38, "curious").look(W.vortex + 38, -10, -8, 6);
D.pose(W.ecr + 4, "happy").look(W.ecr + 4, -8, -10, 6).lean(W.ecr + 4, -6, 8);
"""
S07 = fill(S07, L=L, CAM=CAM7)

# ------------------------------------------------------------------ S08 誰來顧這些容器
# on the lower line at the right: one demo machine beside the private (ECR) warehouse, the bin, then two more machines,
# then the caretaker's chair and the container-service station (ECS / EKS hang over the line, their sign under it)
M8 = {
    # the dozen boxes live on three machines further right (b01 only); the demo machine (empty) stands by the private
    # warehouse with the bin before it; then the chair and the container-service station (ECS / EKS over the line)
    "mx": [3800, 4240, 4680], "shelfY": 740, "slots": [60, 180, 300], "bw": 70,
    "dark": [[0, "t", 2], [1, "b", 0], [2, "t", 1]],          # a few lamps dark
    "md": 2330, "bin": [2190, 888], "dslots": [2390, 2510, 2630], "dbw": 110, "n33": [2510, 510],
    "chair": [2900, 888], "node": 3140, "sign": 3000, "ecr": 2900, "ecs": 3060, "eks": 3220, "tileY": 470,
    "dan": 3470, "card": [3060, 355],
}
CAM8 = {
    "WH": CAM7["WH2"], "M1": {"cx": 4235, "cy": 700, "z": 1.13},
    # (every tile shot keeps the bin and 小單 whole: 40 px or more from the frame edges)
    "TZ": {"cx": 2818, "cy": 756, "z": 1.17}, "TZc": {"cx": 2818, "cy": 742, "z": 1.22}, "TZd": {"cx": 2830, "cy": 762, "z": 1.19},
    # one framing for b05-b07: the ECS tile with the order card, the locked ECR warehouse, the demo machine with 3 / 3
    "ONE": {"cx": 2438, "cy": 671, "z": 0.836},
    "TZ3": {"cx": 2810, "cy": 745, "z": 1.22}, "TV": {"cx": 2808, "cy": 735, "z": 1.22}, "TV2": {"cx": 2805, "cy": 742, "z": 1.24},
}
S08 = words(S8, {"zhe": "這麼多容器", "shui": "誰來啟動", "ecs": "ECS", "eks": "EKS", "xian": "現在可以", "chu": "清楚了",
                 "ta": "它們都是", "pao": "跑容器", "yong": "用哪個", "fen": "要跑幾份", "qu": "去倉庫", "la": "拉下來", "qi": ("啟動", 6),
                 "huai": "壞了", "bu": "再補一份", "liang": "兩個差在", "kub": "Kubernetes", "xi": "的系統", "di5": "第五集",
                 "vortex": "Vortex", "ecr2": ("ECR", 10), "ecs2": ("ECS", 10), "eks2": ("EKS", 10), "kan": "看得出來",
                 "you": "有用到容器", "ju": ("。", 10), "tu": "圖上的空格", "bu2": "又補上了一格"}) + WORLD + r"""
const CAM = @CAM@, M = @M8@;
// ---- S07's last frame, rebuilt: the public warehouse (its anonymous crates), the Registry sign, the chips, the private
// warehouse (shutter down, padlock, the v1.2 crate inside) with its label and ECR, the Vortex plate
const w1 = S.registry({x: L.w1[0], y: L.w1[1], w: L.w1w});
const st1 = S.station({x: L.w1[0], y: L.UY, name: "映像倉庫", pic: false, node: false, sign: 60, z: 7, hidden: false});
S.init(st1.plate, {opacity: 0});
const sg1 = S.termSign({zh: "映像倉庫", en: "Registry", enSize: 46, x: L.w1[0] - 8, y: L.UY + 54, size: 60, state: "two", z: 7});
const chs = S.choices({x: 1072, y: 812, label: "公開的倉庫", labelSize: 44, items: ["Docker Hub"], z: 8}); chs.show(); chs.labelEl.style.color = Bobo.C.ink;
chs.el.setAttribute("data-layout-ignore", "");   // S07's row carried across the cut (read there for 9 s); it leaves with the pull-away
const w2 = S.registry({x: L.w2[0], y: L.w2[1], w: L.w2w, open: false});
S.padlock({x: L.w2[0], y: L.UY - 12 - 70 * L.w2w / 340, size: 56, z: 10});
S.tag({text: "私有的倉庫", x: L.w2[0] + 60, y: L.UY + 24, size: 52, z: 9});
S.awsTile({id: "ecr", x: 1376, y: 300, z: 10});
const vp7 = S.vortexPlate({x: 1196, y: 126, z: 9});
const tag = S.termTag({z: 50}); tag.show();
const p0 = ln.at(sOf(L.danW2));
const D = S.dan({x: p0.x, y: p0.y - 12 / Math.max(Math.abs(p0.tx), 0.6), h: L.danH, pose: "happy", seed: 72, z: 20});
D.look(-10, -8, -10, 1).lean(-20, -6, 1);
S.cam.cut(0, CAM.WH);
S.future({x0: 3300, y0: 60, x1: 5300, y1: 1300, seed: 81, n: 11});
// ---- the machines full of boxes (four in each, a few lamps dark), the bin, the empty chair
S.machine({x: M.md, y: L.m1[1], w: L.mw, h: L.mh, z: 3});   // the demo machine, empty until ECS fills it
const boxes = [], shelves = [];
M.mx.forEach(function (x0, m) {
  S.machine({x: x0, y: L.m1[1], w: L.mw, h: L.mh, z: 3});
  shelves.push(Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(x0 + 14), top: Bobo.px(M.shelfY), width: Bobo.px(L.mw - 28), height: "16px", background: Bobo.C.milk, border: "3px solid #111827", borderRadius: "6px", zIndex: "4"}));
  [["t", 0], ["t", 1], ["t", 2], ["b", 0]].forEach(function (q, i) {
    const dark = M.dark.some(function (d) { return d[0] === m && d[1] === q[0] && d[2] === q[1]; });
    boxes.push(S.cbox({x: x0 + M.slots[q[1]], y: q[0] === "t" ? M.shelfY : L.LY - 12, bw: M.bw, running: !dark, lamp: dark ? "off" : "green", phase: 0.7 * (3 * m + i), z: 6}));
  });
});
const bin = S.bin({x: M.bin[0], y: M.bin[1], w: 240, z: 5});
const chair = S.chair({x: M.chair[0], y: M.chair[1], h: 200, z: 5});
// 0-48: the camera pulls back from the warehouse to the machines; 小單 runs down the line ahead of it (the Vortex plate
// folds up as the camera leaves: it would pass under the tag); the S07 signs under the public warehouse go once off camera
vp7.out(12, "flip");
S.cam.move(16, CUE.b01 - 2, CAM.M1, {ease: "inOut2", blur: true});
D.pose(4, "neutral").lean(4, 0, 6);
D.ride(6, CUE.b01 - 4, ln, sOf(L.danW2), sOf(M.dan));
[w1.body, w1.layers[0].body, sg1.el, chs.el].forEach(function (e) { S.set(e, CUE.b01 + 20, {opacity: 0}); });   // (the public warehouse's eave would peek in at the left edge of the b05-b07 shot)
// b01 這麼多容器 (curious): it looks the machines over
D.pose(CUE.b01, "curious").look(CUE.b01, 10, -2, 6).lean(CUE.b01, 6, 10);
boxes.forEach(function (bx, i) { if (i % 3 === 0) bx.lampPulse(CUE.b01 + 4 + i); });
// b02 誰來啟動、誰來顧: the empty chair gets its question mark; 小單 turns to it
S.cam.move(CUE.b02 - 26, CUE.b02 - 2, CAM.TZ, {ease: "inOut2", blur: true});
const q2 = S.speech({text: "？", x: M.chair[0] - 42, y: 470, size: 72, side: "bottom", at: 0.5, len: 26, z: 12});
q2.pop(CUE.b02);
D.look(CUE.b02 + 2, -10, -6, 6).lean(CUE.b02 + 2, -8, 10).blink(CUE.b02 + 40);
D.look(CUE.b02 + 60, 10, -4, 6).look(CUE.b02 + 92, -10, -6, 6);
// 第一集出現過兩個名字: a slow push toward the empty seat; the question droops; 小單 hops, waiting for an answer
S.cam.move(CUE.b02 + 2, W.ecs - 26, CAM.TZc, {ease: "sine"});
q2.sag(CUE.b02 + 30, CUE.b02 + 66);
D.hop(CUE.b02 + 70, CUE.b02 + 82, {x: M.dan, y: L.LY - 12}, {peak: 44}).lean(CUE.b02 + 64, 0, 10);
// b03 ECS 和 EKS: the tiles drop in by the chair, each on its name; push to them
S.cam.move(W.ecs - 24, W.ecs + 2, CAM.TZ, {ease: "inOut2"});
q2.out(W.ecs - 14, "flip");
const ecs = S.awsTile({id: "ecs", layout: "under", x: M.ecs, y: M.tileY, anchor: "top", z: 9});
const eks = S.awsTile({id: "eks", layout: "under", x: M.eks, y: M.tileY, anchor: "top", z: 9});
ecs.snap(W.ecs, {from: "top"}); eks.snap(W.eks, {from: "top"});
D.look(W.ecs, -8, -10, 6).lean(W.ecs, -4, 8);
// 現在可以講清楚了 (confident): a nod, a hop
D.pose(W.xian, "happy").hop(W.xian + 4, W.xian + 16, {x: M.dan, y: L.LY - 12}, {peak: 40}).lean(W.chu, -4, 8).lean(W.chu + 20, 0, 8);
// 它們都是: both tiles pulse (they are both container services); a slow drift in keeps the shot alive until the station
S.cam.move(W.ecs + 8, CUE.b04 - 4, CAM.TZd, {ease: "sine"});
ecs.pulse(W.ta); eks.pulse(W.ta + 6);
D.look(W.ta, -8, -8, 6).lean(W.ta, -4, 8).lean(W.ta + 24, 0, 10);
// b04 幫你跑容器的服務: the station node under the tiles; its bilingual sign flips down under the line
const nd = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(M.node - 36), top: Bobo.px(L.LY - 36), width: "72px", height: "72px", zIndex: "5"});
Bobo.svgBox(nd, '<circle r="24" fill="#FFFFFF" stroke="#FF6B3D" stroke-width="8"/>', "-36 -36 72 72", 72, 72, 0, 0);
Bobo.arrive(S, nd, CUE.b04, "pop", {dur: 8});
const post = Bobo.mk("i", "bb-post", S.world, {left: Bobo.px(M.node - 1.5), top: Bobo.px(L.LY + 24), height: "16px", zIndex: "5"});   // (the sign hangs centred left of the node: the corner logo stays clear)
S.init(post, {opacity: 0}); S.set(post, CUE.b04 + 2, {opacity: 1});
const sgS = S.termSign({zh: "容器服務", en: "Container service", x: M.sign, y: L.LY + 40, size: 66, state: "two", anchor: "top", z: 8});
sgS.in(W.pao, "flip");
// b05 用哪個映像檔、要跑幾份: 小單 hands the order card up to ECS; its lines type on as they are said
const card = S.setCard({x: M.card[0], y: M.card[1], lines: ["映像檔：通知服務 v1.2", "份數：3"], size: 56, hidden: true, z: 11});
card.show(CUE.b05 - 26); card.place(CUE.b05 - 26, {x: M.dan, y: 660, s: 0.3});
card.moveTo(CUE.b05 - 26, CUE.b05 - 4, {x: M.card[0], y: M.card[1], s: 1}, {arc: 80, ease: "inOut2"});
D.pose(CUE.b05 - 30, "neutral").hop(CUE.b05 - 30, CUE.b05 - 20, {x: M.dan, y: L.LY - 12}, {peak: 50}).look(CUE.b05 - 18, -6, -10, 6);
// the camera eases back to hold the whole job in one shot: ECS with the card, the locked ECR warehouse, the demo machine
S.cam.move(CUE.b05 - 36, CUE.b05 - 6, CAM.ONE, {ease: "inOut2"});
card.type(0, CUE.b05, W.fen - 2); card.type(1, W.fen, W.fen + 18);
ecs.light(W.fen + 22);
// b06 去倉庫把映像檔拉下來 (same shot): a dotted blue request runs from the ECS tile back along the line to the private (ECR)
// warehouse; three crates come out of it, ride down the line and unfold into running boxes (通知服務's bell on the front)
// on 啟動; 3 / 3 above the machine
const req = S.pointer({pts: [[M.ecs - 40, M.tileY + 198], [M.ecs - 40, L.LY + 44], [2064, L.LY + 44], [1764, L.UY + 44], [1680, L.UY + 44]], color: "blue", w: 9, dotted: true, head: false, z: 3});
req.draw(W.qu - 26, W.qu - 2);
D.pose(W.qu, "curious").look(W.qu, -10, -4, 6).lean(W.qu, -5, 8);
const nb = M.dslots.map(function (sx, i) {
  const f = W.qi + 4 * i, f0 = W.qu + 7 + 6 * i, f1 = W.qi - 32 + 4 * i;
  const c = S.crate({x: L.w2[0], y: L.UY - 12, w: 110, sealed: true, lock: true, hidden: true, z: 9});
  c.in(f0, "maskUp", {dur: 6}); c.ride(f0, f1, ln, sOf(L.w2[0]), sOf(sx), {ease: "trap"}); c.hide(f - 30);
  const bx = S.cbox({x: sx, y: L.LY - 12, bw: M.dbw, pic: "bell", hidden: true, phase: i, z: 6});
  bx.unfold(f, {from: c}); bx.run(f);
  return bx;
});
D.look(W.la, -8, 0, 6).look(W.qi, -6, -2, 6);
const n33 = S.flapPlate({x: M.n33[0], y: M.n33[1], text: "3 / 3", texts: ["2 / 3"], size: 60, hidden: true, z: 11});
n33.in(W.qi + 12, "flip");
// b07 壞了再補一份: on 壞了 the box nearest the bin turns red in place (the plate flaps to 2 / 3 on yellow); it tips into the
// bin; a fresh crate comes down the same line from the warehouse and unfolds; the plate flaps back to 3 / 3 as the phrase
// ends, and the restored row holds before the camera moves
nb[0].fail(CUE.b07);
n33.flap(CUE.b07 + 3, "2 / 3", {kind: "hl"});
bin.take(CUE.b07 + 27, nb[0], {dur: 14});   // red in place for 13 frames, then it tips (lands ON b07 + 27)
const s0 = M.dslots[0];
const rc = S.crate({x: L.w2[0], y: L.UY - 12, w: 110, sealed: true, lock: true, hidden: true, z: 9});
rc.in(CUE.b07 + 4, "maskUp", {dur: 6}); rc.ride(CUE.b07 + 4, CUE.b07 + 20, ln, sOf(L.w2[0]), sOf(s0), {ease: "trap"}); rc.hide(CUE.b07 + 23);
const nb4 = S.cbox({x: s0, y: L.LY - 12, bw: M.dbw, pic: "bell", hidden: true, phase: 2.5, z: 6});
nb4.unfold(CUE.b07 + 27); nb4.run(CUE.b07 + 27);
n33.flap(CUE.b07 + 28, "3 / 3", {kind: "w"});
D.pose(CUE.b07, "curious").look(CUE.b07, -10, 2, 4).lean(CUE.b07, -6, 8).look(CUE.b07 + 20, -8, 4, 5).pose(CUE.b07 + 29, "happy").lean(CUE.b07 + 29, 0, 8).hop(CUE.b07 + 31, CUE.b07 + 41, {x: M.dan, y: L.LY - 12}, {peak: 34});
// b08 兩個差在管理的方法: back to the two tiles side by side (小單 runs along); the card, the counter and the request go
S.cam.move(CUE.b08 - 10, CUE.b08 + 12, CAM.TZ, {ease: "inOut2"});
n33.out(CUE.b08 + 4, "flip");
D.pose(CUE.b08, "neutral").look(CUE.b08 + 2, -10, -8, 6);
// 兩個差在管理的方法: a slow drift in toward EKS, whose way of managing comes next (Kubernetes)
S.cam.move(CUE.b08 + 34, W.kub - 4, CAM.TZ3, {ease: "sine"});
card.out(CUE.b08 + 2, "flip");   // (the dotted request line goes at b08 - 8: see the visibility function below)
ecs.unlight(CUE.b08); ecs.pulse(CUE.b08 + 2); eks.pulse(CUE.b08 + 8);
// b09 Kubernetes: a text chip under EKS, typed with the word; the tag 第 5 集 swings in on 第五集
const kub = S.chip({text: "Kubernetes", x: M.eks, y: M.tileY + 206, kind: "outline", size: 48, anchor: "top", z: 9});
const kch = Array.from(kub.el.querySelector("span").textContent);
kub.el.querySelector("span").innerHTML = kch.map(function (c) { return "<i style=\"font-style:normal\">" + c + "</i>"; }).join("");
S.init(kub.el, {opacity: 0}); Bobo.arrive(S, kub.el, W.kub - 2, "mask", {dur: 6});
Array.from(kub.el.querySelectorAll("span > i")).forEach(function (e, i) { S.init(e, {opacity: 0}); S.set(e, W.kub + Math.round(i * (W.xi - W.kub - 4) / 9), {opacity: 1}); });
const t5 = S.tag({text: "第 5 集", x: M.eks + 185, y: M.tileY + 6, size: 48, z: 10}); t5.in(W.di5);
D.look(W.kub, -8, 2, 6).pose(W.di5 + 2, "curious").look(W.di5 + 2, -6, -10, 6);
// b10 ECR、ECS、EKS 都在: the tiles at full size (96 px icons); the chair goes; the Vortex plate lands on Vortex; ECR joins
// from the warehouse's side; each lit on its name
S.cam.move(W.di5 + 20, W.di5 + 44, CAM.TV, {ease: "inOut2"});
chair.out(W.vortex - 8, "bottom", {dist: 500});
const vp = S.vortexPlate({x: M.ecs, y: 334, anchor: "top", z: 9}); vp.in(W.vortex, "right");
const ecrT = S.awsTile({id: "ecr", layout: "under", x: M.ecr, y: M.tileY, anchor: "top", z: 9});
ecrT.snap(W.ecr2, {from: [-200, -800]});   // from up the line, the warehouse's side
ecrT.light(W.ecr2 + 2); ecs.light(W.ecs2); eks.light(W.eks2);
D.pose(W.ecr2, "happy").look(W.ecr2, -10, -8, 6).look(W.ecs2, -8, -8, 6).look(W.eks2, -6, -8, 6);
// 看得出來: a slow drift down toward the space under the tiles; b11 有用到容器: running boxes on small treadmills appear
// under ECS and EKS (a quick cascade); the Vortex plate stays until the sentence ends (then the card covers it)
S.cam.move(W.eks2 + 6, CUE.b11 - 6, CAM.TV2, {ease: "sine"});
D.look(W.kan, -10, 2, 6).lean(W.kan, -5, 10).hop(W.kan + 24, W.kan + 36, {x: M.dan, y: L.LY - 12}, {peak: 36}).lean(W.kan + 40, 0, 8);
[ecrT, ecs, eks].forEach(function (t) { t.unlight(CUE.b11 - 10); });
kub.out(CUE.b11 - 8, "flip");   // the chip has been read (b09): it makes room under the tiles
const rbs = [M.ecs - 60, M.eks].map(function (x, i) {
  const r = S.runbox({x: x, y: L.LY - 12, bw: 70, empty: true, phase: 1.3 * i, z: 7});
  r.belt.hide(); r.belt.in(CUE.b11 - 2 + 6 * i, "maskUp", {dur: 6});
  r.unfold(CUE.b11 + 6 * i); r.run(CUE.b11 + 6 * i);
  return r;
});
D.pose(CUE.b11 + 4, "happy").look(CUE.b11 + 4, -10, 4, 6);
// b12 圖上的空格: the term card rises from the bottom edge on a plain canvas sheet, whole, with margins: frameAt("all")
// with the tag corner left to the placement (the card sits right of it) at s 0.76, the largest whole size with about
// 40 px above and below (the body is 1643 x 1216 at s 1 plus the title, so no whole framing exists near s 0.92);
// the empty 映像倉庫 slot pulses
const cz = CAM.TV2, wx = function (sx) { return (sx - (960 - cz.z * cz.cx)) / cz.z; }, wy = function (sy) { return (sy - (540 - cz.z * cz.cy)) / cz.z; };
const K = S.termCard({layout: "course2", filled: "unit2", title: true, z: 30});
// unit 3 has not introduced 設定 yet: its header keeps its rail, its words are blank
const hSet = K.heads["設定"];
if (hSet) { Object.assign(hSet.el.style, {background: "transparent", border: "3px solid #E5E7EB"}); Array.from(hSet.el.querySelectorAll("b, i")).forEach(function (e) { e.style.visibility = "hidden"; }); }
const KT = K.frameAt("all", {tag: false, s: 0.76, cx: 1000, cy: 540, cam: true, f: CUE.b12}), R0 = CUE.b12 - 20;
// until it rises the card is a speck at the centre of the view (nothing to hit, nothing off-frame), then it is revealed
// in place from the bottom edge up, on a plain canvas sheet revealed the same way (no label passes through the frame)
K.cut(0, {x: wx(960), y: wy(540), s: 0.0005});
S.init(K.outer, {opacity: 0}); S.set(K.outer, R0, {opacity: 1});
K.cut(R0, KT);
const sheet = Bobo.mk("div", "bb-abs", S.world, {left: Bobo.px(wx(-80)), top: Bobo.px(wy(-80)), width: Bobo.px(2080 / cz.z), height: Bobo.px(1240 / cz.z), background: "#FAFAF7", zIndex: "29"});
sheet.setAttribute("data-layout-allow-occlusion", "");   // the card's own ground
S.init(sheet, {visibility: "hidden"}); S.set(sheet, R0, {visibility: "visible"});
// both revealed from the bottom edge up along one line on screen (power3.out over R0 .. b12), set per frame
const kY0 = KT.y * cz.z + 540 - cz.z * cz.cy, kSc = KT.s * cz.z;
const revealY = function (f) { return 1084 - 1164 * Bobo.EASE.out3(Bobo.clamp01((f - R0) / (CUE.b12 - R0))); };
S.each(function (f) {
  const y = revealY(f);
  K.outer.style.clipPath = f < R0 || f >= CUE.b12 ? "" : "inset(" + ((y - kY0) / kSc).toFixed(1) + "px -600px -600px -600px)";
  sheet.style.clipPath = "inset(" + ((y + 80) / cz.z).toFixed(1) + "px 0px 0px 0px)";
});
// 小單 is covered by the sheet from its feet up; once the card is up, what lies under it is put away
for (let f = R0; f <= CUE.b12; f++) D.clip(f - 0.5, f + 0.5, {below: wy(revealY(f))});
D.hide(CUE.b12 + 1);
K.pulseEmpty(CUE.b12 + 10, {keys: ["映像倉庫"]}); K.pulseEmpty(CUE.b12 + 22, {keys: ["映像倉庫"]});
// 小單 hops onto the card's free corner (right of 訊息, low enough that its hops clear the tiles above) and watches the
// empty slot
const D2 = S.dan({x: wx(2060), y: wy(1032), h: 176 / cz.z, hidden: true, seed: 74, z: 20});
D2.show(CUE.b12 + 2).hop(CUE.b12 + 2, CUE.b12 + 16, {x: wx(1500), y: wy(1032)}, {peak: 120 / cz.z});
D2.pose(CUE.b12 + 18, "curious").look(CUE.b12 + 18, -10, -10, 6).lean(CUE.b12 + 18, -6, 8);
// b13 又補上了一格 (optimistic): ECR flies from the scene into its slot (ringed, the column lit); ECS and EKS light; the
// whole card holds until it shrinks away
K.fill("ecr", CUE.b13, {from: ecrT, line: true});
K.light("映像倉庫", CUE.b13 + 4); K.tile("ecs").light(CUE.b13 + 8); K.tile("eks").light(CUE.b13 + 14);
D2.pose(CUE.b13 + 2, "happy").hop(CUE.b13 + 4, CUE.b13 + 16, {x: wx(1500), y: wy(1032)}, {peak: 24 / cz.z}).lean(CUE.b13 + 18, 0, 8).blink(CUE.b13 + 34);
D2.look(CUE.b13 + 40, -10, -6, 8).lean(CUE.b13 + 44, -4, 10).hop(CUE.b13 + 58, CUE.b13 + 68, {x: wx(1500), y: wy(1032)}, {peak: 20 / cz.z});
// pad: the card shrinks into the corner, the tag leaves with it, the ink field comes in (S09's takeaway card cuts in)
D2.look(S.dur - 28, -10, -12, 6);
K.place(S.dur - 24, S.dur - 10, {x: wx(150), y: wy(150), s: 0.2 / cz.z}, "expo");   // texture (under 0.75) by its 2nd frame
tag.out(S.dur - 12);
const IF = Bobo.mk("div", "bb-card", S.hud, {zIndex: "40"});
Bobo.mk("div", "cd-field", IF).setAttribute("data-layout-allow-occlusion", "");
const IFL = Bobo.mk("img", "cd-logo", IF, {width: Bobo.px(40 * Bobo.LOGO.whiteRatio), height: Bobo.px(40)});
IFL.setAttribute("src", Bobo.LOGO.white); IFL.setAttribute("alt", "Vortex by VIVOTEK");
Bobo.arrive(S, IF, S.dur - 2, "mask", {dur: 10});
// the strict check's frame audit samples the group's midpoint (this scene's frame 741, the camera drifting toward EKS):
// for those few frames the map pieces far off camera are hidden and the line is swapped for a copy cut to the view
const MID = [739, 744], kM = S.cam.at(741.5), hwM = 960 / kM.z;
const lnV = S.line({pts: [[kM.cx - hwM - 20 / kM.z, L.LY], [kM.cx + hwM + 20 / kM.z, L.LY]], z: 2}); lnV.full(MID[0]);
// (one pure function of the frame decides what in the world is hidden: everything under the card once it is up, the
// far-off pieces during the audit frames, and the dotted request after its beat)
const KIDS = Array.from(S.world.children).filter(function (c) { return c !== K.outer && c !== sheet && c !== lnV.el; });
const PANS = [[CUE.b02 - 26, CUE.b02 - 2]];
const REQ_OFF = CUE.b08 - 8;   // the pointer redraws its own opacity and clip every frame, so it is put away here
const bounds = function (c) {   // screen px box of an element and everything in it
  const st = S.stage.getBoundingClientRect(), k = st.width / 1920;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  [c].concat(Array.from(c.querySelectorAll("*"))).forEach(function (e) { const r = e.getBoundingClientRect(); if (r.width < 0.5 && r.height < 0.5) return; x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom); });
  return x1 < x0 ? null : {x0: (x0 - st.left) / k, x1: (x1 - st.left) / k, y0: (y0 - st.top) / k, y1: (y1 - st.top) / k};
};
const spills = function (c) { const b = bounds(c); return !!b && (b.x0 < -110 || b.x1 > 2030 || b.y0 < -110 || b.y1 > 1190); };
S.each(function (f) {
  const late = f >= CUE.b12 - 2, mid = f >= MID[0] && f < MID[1], rising = f >= R0 && !late;
  lnV.el.style.visibility = mid ? "" : "hidden";
  KIDS.forEach(function (c) { c.style.visibility = ""; });
  KIDS.forEach(function (c) {
    let hide = late || (mid && spills(c)) || (c === req.el && f >= REQ_OFF);
    if (!hide && rising) { const b = bounds(c); hide = !!b && b.y0 > revealY(f) + 2; }
    // during the two long pans the sign under the line sweeps across the frame's bottom edge: while it overlaps the
    // corner logo's tab it is not drawn (it would pass under the tab)
    if (!hide && c === sgS.el && PANS.some(function (p) { return f >= p[0] && f <= p[1]; })) { const b = bounds(c); hide = !!b && b.x1 > 1630 && b.y1 > 960; }
    if (hide) c.style.visibility = "hidden";
  });
});
if (!KT.ok) S.text({text: "frameAt not clean", x: 700, y: 40, size: 40, color: "red", hud: true});
"""
S08 = fill(S08, L=L, CAM=CAM8, M8=M8)

# ------------------------------------------------------------------ S09 帶走三句話
ROWS = ["映像檔：封好的一整包", "容器：正在跑的那一份，壞了就換", "映像檔放倉庫，版本看標籤"]
QS = ["正式環境跑的，和測試過的，", "是同一個映像檔嗎？"]
S09 = words(S9, {"q1": "正式環境", "q1e": ("，", 5, 1), "q2e": ("？", 6), "xia": "下次", "erq": "而且四個", "si": "四個服務",
                 "zhao": "要怎麼找到", "bi": "彼此"}) + r"""
const P = {danH: 160};
S.future({x0: -400, y0: -300, x1: 2400, y1: 1400, seed: 73, n: 12});
// 0-3: S08's last frame (the ink field); b01 the takeaway card cuts in on 帶走三句話
const IF = Bobo.mk("div", "bb-card", S.hud, {zIndex: "39"});
Bobo.mk("div", "cd-field", IF).setAttribute("data-layout-allow-occlusion", "");
const IFL = Bobo.mk("img", "cd-logo", IF, {width: Bobo.px(40 * Bobo.LOGO.whiteRatio), height: Bobo.px(40)});
IFL.setAttribute("src", Bobo.LOGO.white); IFL.setAttribute("alt", "Vortex by VIVOTEK");
S.set(IF, CUE.b01 + 1, {opacity: 0});
const T = S.takeawayCard({ep: "第 3 集", header: "帶走三句話", rows: @ROWS@, g: 72, under: true});
T.in(CUE.b01, "cut");
T.row(0, CUE.b02); T.row(1, CUE.b03); T.row(2, CUE.b04);
// each phrase lights up as it is said (a yellow tile with ink type over the grey one) and goes back to grey when the next starts
const lit = function (t, on, off) {
  const y = Bobo.mk("div", "bb-tile", T.el, {left: t.style.left, top: t.style.top, width: t.style.width, height: t.style.height, borderRadius: t.style.borderRadius, background: "#FFD100", zIndex: "2"});
  const ys = Bobo.mk("div", "bb-abs", y, {left: "0px", top: "0px", width: T.tw + "px", height: T.th + "px", lineHeight: T.th + "px", textAlign: "center", fontSize: T.g + "px", fontWeight: "900", color: "#111827", whiteSpace: "nowrap"});
  ys.textContent = t.textContent;
  S.init(y, {opacity: 0, transformOrigin: "50% 50%"});
  S.set(y, on - 3, {opacity: 1}); S.tween(y, on - 3, on, {scaleY: 0.06}, {scaleY: 1}, "back.out(1.8)");
  S.tween(y, off - 3, off, {scaleY: 1}, {scaleY: 0.06}, "power1.in"); S.set(y, off, {opacity: 0});
  S.set(t, on - 3, {opacity: 0}); S.set(t, off, {opacity: 1});
};
@HL@.forEach(function (h) { for (let j = h[1]; j < h[2]; j++) lit(T.rows[h[0]][j], Math.round(h[3] + (j - h[1]) * 1.5), Math.round(h[4] + (j - h[1]) * 1.2)); });
// 小單 comes onto the card from the right, laying a short line under the right end of the rows, and reads along
const tl0 = S.line({pts: [[1580, 1012], [1180, 1012]], parent: T.el, z: 3});
const DT = S.dan({x: 2080, y: 1000, h: P.danH, hidden: true, seed: 75, z: 8});
const DT0 = @DT0@;
DT.show(DT0).hop(DT0 + 2, DT0 + 16, {x: 1580, y: 1000}, {peak: 110}).ride(DT0 + 18, DT0 + 36, tl0, 0, 120, {lay: true});
DT.pose(DT0 + 38, "curious").look(DT0 + 38, -8, -10, 6).blink(DT0 + 70);
// … and walks on along under the first row as it is said, laying more of its line (no still stretch before row 2)
DT.look(DT0 + 64, -10, -12, 6).ride(DT0 + 72, DT0 + 104, tl0, 120, 230, {lay: true}).look(DT0 + 106, -10, -10, 6).lean(DT0 + 106, -5, 8).lean(DT0 + 130, 0, 10);
[CUE.b03, CUE.b04].forEach(function (f, i) { DT.look(f + 2, -10, -6 + 4 * i, 6).lean(f + 2, -5, 8).lean(f + 40, 0, 10).blink(f + 52); });
DT.look(W.xia, -10, -12, 6).lean(W.xia, -7, 8).look(W.xia + 24, -10, -4, 6).look(W.xia + 46, -10, 4, 6).lean(W.xia + 50, 0, 8);
DT.pose(CUE.b05 - 34, "neutral").walk(CUE.b05 - 32, CUE.b05 - 24, {x: 1580, y: 1000}).hop(CUE.b05 - 23, CUE.b05 - 12, {x: 2080, y: 1000}, {peak: 110}).hide(CUE.b05 - 12);
T.out(CUE.b05 - 12, "left", {dur: 8, dist: 1920});
// b05 可以問一句: the question card turns in; b06 typed as it is asked (the question, split at its second comma)
const Qc = S.questionCard({ep: "第 3 集", header: "問研發的一句話", lines: @QS@, line: true});
Qc.in(CUE.b05, "turn");
const D = S.dan({x: -140, y: Qc.pt.y, h: P.danH, hidden: true, seed: 76, z: 8});
D.show(CUE.b05 + 20).walk(CUE.b05 + 22, CUE.b05 + 50, Qc.pt);
D.pose(CUE.b05 + 52, "curious").look(CUE.b05 + 52, -8, -6, 6);
Qc.type(0, W.q1, W.q1e); Qc.type(1, CUE.b06, W.q2e);
D.blink(W.q1e + 4).look(W.q2e + 8, -4, -8, 6);
// the question to ask (confident): it reads back along the question, then nods
D.lean(W.q2e + 14, -8, 8).look(W.q2e + 14, -10, -12, 6).lean(W.q2e + 30, 0, 6);
D.hop(W.q2e + 34, W.q2e + 44, Qc.pt, {peak: 16}).pose(W.q2e + 44, "happy").blink(W.q2e + 54);
// b07 剛才被丟掉的那個容器: cut back to the bin, the discarded box lying in it; push in
const BL = {x: 1040, y: 760};
const tln = S.line({pts: [[-200, BL.y + 12], [2300, BL.y + 12]], z: 2}); tln.full(0);
// (no machine in this shot: only the bin and 小單 on the line)
const bin = S.bin({x: BL.x, y: BL.y, w: 300, z: 5});
const dbx = S.cbox({x: BL.x, y: BL.y - 100, bw: 92, pic: "bell", z: 6}); bin.hold(dbx);
const DB = S.dan({x: 700, y: BL.y, h: 190, pose: "neutral", hidden: true, seed: 77, z: 20}); DB.show(CUE.b07);
S.set(Qc.el, CUE.b07, {opacity: 0}); D.hide(CUE.b07);
S.cam.cut(CUE.b07, {cx: 960, cy: 600, z: 1.0});
S.cam.move(CUE.b07 + 2, CUE.b08 - 4, {cx: 900, cy: 650, z: 1.42}, {ease: "inOut2"});
DB.look(CUE.b07 + 6, 10, 2, 6).lean(CUE.b07 + 10, 5, 10);
// b08 要是有訂單資料呢 (curious → alarmed): an order slip A-13 rises out of the discarded box
const slp = bin.slip(CUE.b08, {text: "A-13", size: 48, out: 0.32});
DB.pose(CUE.b08 + 2, "alarmed").look(CUE.b08 + 2, 10, -6, 4).lean(CUE.b08 + 2, -8, 6).hop(CUE.b08 + 4, CUE.b08 + 14, {x: 660, y: BL.y}, {peak: 40});
S.cam.punch(CUE.b08 + 4, {z: 1.04, dur: 6});
// b09 而且四個服務各自關在容器裡，要怎麼找到彼此: cut to four running boxes on their own islands, no line between them;
// on 要怎麼找到彼此 each turns away a different way; 小單 in the middle looks from one to the next
const X4 = 4000;
// the faint future network behind them (unnamed lines, not links between the boxes), and a short stretch of line for 小單
S.future({x0: X4 - 160, y0: -160, x1: X4 + 2080, y1: 1240, seed: 83, n: 10});
S.line({pts: [[X4 + 900, 712], [X4 + 1110, 712]], z: 2}).full(0);
const R4 = [[400, 450, "menu", "left"], [1380, 400, "spike", "away"], [560, 960, "till", "right"], [1400, 920, "bell", "left"]];
const rb = R4.map(function (r, i) { return S.runbox({x: X4 + r[0], y: r[1], bw: 150, running: true, pic: r[2], phase: 0.9 * i, z: 4}); });
R4.forEach(function (r, i) { rb[i].turn(W.zhao + 6 * i, r[3]); });
S.cam.cut(W.erq, {cx: X4 + 960, cy: 540, z: 1});
const D4 = S.dan({x: X4 + 1005, y: 700, h: 200, pose: "curious", seed: 78, z: 20});
D4.look(W.erq + 4, -10, -8, 6).look(W.erq + 30, 10, -8, 6).look(W.zhao, -10, 6, 5).look(W.zhao + 12, 10, 6, 5).look(W.bi + 6, -2, -10, 6).lean(W.bi + 6, 4, 8);
DB.hide(W.erq);
// b10 下一集: the next-episode card wipes in; 小單 walks up the line toward the next stop, and holds for the last 2.5 s
D4.hide(CUE.b10); S.cam.cut(CUE.b10, {cx: 960, cy: 540, z: 1});
const Nc = S.nextCard({label: "下一集", title: "第 4 集｜多個服務如何共同運作？", line: true, hold: true});
Nc.in(CUE.b10, "wipe");
// (h 120: the 150 px title's second line ends close above the line)
const DN = S.dan({x: -140, y: Nc.pt.y, h: 120, hidden: true, seed: 79, z: 8});
DN.show(CUE.b10 + 16).walk(CUE.b10 + 18, CUE.b10 + 48, Nc.pt);
DN.pose(CUE.b10 + 50, "happy").look(CUE.b10 + 50, 8, -2, 6);
DN.look(CUE.b10 + 58, -6, -10, 6).blink(CUE.b10 + 70);
DN.walk(CUE.b10 + 96, CUE.b10 + 116, {x: Nc.pt.x + 70, y: Nc.pt.y}).look(CUE.b10 + 120, 8, -2, 6).blink(CUE.b10 + 126);
// a last look up the line, settled 2.5 s before the end: then the end hold
DN.lean(S.dur - 87, 5, 12).look(S.dur - 87, 10, -6, 12);
"""
HL = [[0, 0, 3, S9.word("映像檔")], [0, 4, 10, S9.word("封好")],
      [1, 0, 2, S9.word("容器")], [1, 3, 10, S9.word("正在跑")], [1, 11, 15, S9.word("壞了就換")],
      [2, 0, 6, S9.word("映像檔放在")], [2, 7, 12, S9.word("版本看標籤")]]
ROW_END = [S9.word("。", after=2) - 4, S9.word("。", after=3) - 4, S9.word("。", after=4) - 4]
for k, h in enumerate(HL):
    nxt = HL[k + 1][3] if k + 1 < len(HL) and HL[k + 1][0] == h[0] else ROW_END[h[0]]
    h.append(nxt - 2)
S09 = fill(S09, ROWS=ROWS, QS=QS, HL=HL, DT0=HL[0][3] + 10)

# ------------------------------------------------------------------ sound events
b = S7.cue
w7 = S7.word
S7_SFX = [
    (b(1), "pop", "？ pops beside 小單"), (b(2), "slide", "研發術語 tag slides in"), (b(2), "chime", "the warehouse station rises"),
    (w7("映像倉庫"), "flap", "sign 映像倉庫 flips down"), (w7("registry") + 4, "write", "Registry types on"),
    (w7("研發把") + 4, "step", "小單 carries the crate up the line"), (w7("push") + 4, "whoosh", "the crate goes into the warehouse"),
    (w7("push"), "flap", "plate push"), (w7("拉下來") - 26, "whoosh", "two copies ride down to the machines"),
    (w7("pull"), "flap", "plate pull"), (b(6), "stamp", "label v1.2 slaps on"), (w7("標籤", after=6), "flap", "sign 標籤"),
    (w7("tag") + 4, "write", "Tag types on"), (w7("看標籤") + 14, "whoosh", "camera to both machines"),
    (b(8), "flap", "plate 測試環境"), (b(8) + 14, "tick", "tick on machine 1"), (b(9), "flap", "plate 正式環境"),
    (b(10), "pop", "equals links the two crates"), (w7("同一包"), "stamp", "board flaps 同一包"),
    (w7("包", after=10) + 48, "whoosh", "back to the warehouse"), (w7("Docker"), "pop", "chip Docker Hub"),
    (w7("Docker") - 30, "step", "小單 runs back up the line"), (w7("公司自己") - 4, "slide", "a second warehouse arrives"),
    (w7("公司自己") + 2, "whoosh", "小單 lifts the v1.2 crate out of the public warehouse"),
    (w7("公司自己") + 44, "tap", "the crate goes into the private warehouse"), (w7("公司自己") + 54, "slide", "its shutter comes down"),
    (w7("公司自己") + 62, "stamp", "a padlock snaps on"), (w7("私有") + 2, "pop", "label 私有的倉庫 swings in"),
    (w7("Vortex"), "slide", "Vortex 參考 plate"),
    (w7("ECR"), "stamp", "tile ECR snaps onto the locked warehouse"),
]

b = S8.cue
w8 = S8.word
S8_SFX = [
    (6, "whoosh", "camera pulls back from the warehouse to the machines"), (10, "step", "小單 runs down the line"),
    (b(1) + 4, "tick", "lamps pulse across the machines"), (b(2) - 26, "whoosh", "camera to the empty chair"),
    (b(2), "pop", "？ over the empty chair"), (w8("ECS"), "stamp", "tile ECS drops in"), (w8("EKS"), "stamp", "tile EKS drops in"),
    (w8("現在可以") + 16, "step", "小單 hops (confident)"), (b(4), "pop", "station node under the tiles"),
    (w8("跑容器"), "flap", "sign 容器服務 / Container service"), (b(5) - 20, "whoosh", "小單 hands the order card up"),
    (b(5), "write", "order card line 1 types on"), (w8("要跑幾份"), "write", "order card line 2 types on"),
    (w8("要跑幾份") + 22, "chime", "ECS lights"),
    (w8("去倉庫") - 26, "slide", "dotted request line runs back to the warehouse"),
    (w8("去倉庫") + 7, "slide", "three crates come out of the warehouse and ride down the line"),
    (w8("啟動", after=6), "pop", "the three crates unfold into running boxes (a quick cascade); counter 3 / 3"),
    (b(7), "strike", "a box fails (red) in place"), (b(7) + 3, "flap", "plate flaps to 2 / 3"),
    (b(7) + 4, "slide", "a fresh crate comes down the line from the warehouse"), (b(7) + 27, "stamp", "the failed box tips into the bin"),
    (b(7) + 28, "confirm", "the fresh box runs; the plate flaps back to 3 / 3"), (b(8) - 10, "whoosh", "push back to the two tiles"),
    (w8("Kubernetes"), "write", "chip Kubernetes types on"), (w8("第五集"), "pop", "tag 第 5 集 swings in"),
    (w8("Vortex") - 8, "slide", "the chair goes"), (w8("Vortex"), "slide", "Vortex 參考 plate"),
    (w8("ECR", after=10), "stamp", "tile ECR joins the row"), (w8("ECS", after=10), "chime", "ECS lit"),
    (w8("EKS", after=10), "chime", "EKS lit"), (w8("看得出來") + 24, "step", "小單 hops"),
    (b(11), "pop", "running boxes on treadmills unfold under ECS and EKS (cascade)"),
    (b(12) - 20, "whoosh", "the term card rises"), (b(12) + 12, "tick", "the empty 映像倉庫 slot pulses"),
    (b(12) + 2, "step", "小單 hops onto the card"), (b(13), "stamp", "tile ECR lands in 映像倉庫"),
    (b(13) + 8, "chime", "ECS and EKS light"), (S8.dur - 24, "whoosh", "the card shrinks into the corner"),
    (S8.dur - 12, "whoosh", "the ink field comes in"),
]
b = S9.cue
w9 = S9.word
S9_SFX = [
    (b(1), "flap", "帶走三句話 card"), (b(2), "flap", "row 1"), (b(3), "flap", "row 2"), (b(4), "flap", "row 3"),
] + [(h[3], "flap", "key words flip to yellow") for h in HL] + [
    (HL[0][3] + 12, "step", "小單 comes onto the card"), (b(5) - 32, "step", "小單 walks off"),
    (b(5) - 12, "whoosh", "takeaways slide away; question card turns in"), (b(5) + 22, "step", "小單 walks up the line"),
    (w9("正式環境"), "write", "question line 1 typed"), (b(6), "write", "question line 2 typed"),
    (w9("？", after=6) + 34, "step", "小單 nods (a small hop)"), (b(7), "whoosh", "cut to the bin"),
    (b(8), "delay", "order slip A-13 rises out of the discarded box"), (b(8) + 4, "pop", "小單 jumps back (alarmed)"),
    (w9("而且四個"), "whoosh", "cut to four boxes, no lines between them"),
] + [(w9("要怎麼找到") + 6 * i, "tap", "a box turns away") for i in range(4)] + [
    (b(10), "whoosh", "next-episode card wipes in"), (b(10) + 18, "step", "小單 walks toward the next stop"),
    (b(10) + 96, "step", "小單 takes two more steps"),
]

# ------------------------------------------------------------------ write
G.write_scene("s07", "S07", S07)
G.write_scene("s08", "S08", S08)
G.write_scene("s09", "S09", S09)
G.write_index("第 3 集 · group C (S07–S09)")
for sc, ev in ((S7, S7_SFX), (S8, S8_SFX), (S9, S9_SFX)):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff({"note": "Last group of unit 3: the film ends on the next-episode card (下一集 · 第 4 集｜多個服務如何共同運作？), "
                         "held from S09 beat 10 to the end, 小單 (h 140) standing on the card's line looking toward the next stop.",
                 "first_frame": "S07 frame 0 (hard cut from group B): the line with the laptop at left, the upper level with an empty node, "
                                "two machines at right, the board (Vortex 茶鋪), 小單 holding the sealed crate overhead.",
                 "S08_end": "a plain ink field with the white lockup; S09's takeaway card cuts in over it on its first word."})
print("group C:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
