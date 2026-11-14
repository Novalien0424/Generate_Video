"""S03 按責任拆開 (788 f): the block splits along its seams into four services of the same family.

The services are group B's K.svc props (ch02/hf/B/stage.py, imported read-only), so S03's last frame and
B's S04 first frame (a hard cut) show the same objects: picture (×3 = copies stacked behind), node,
plate (付款服務's on the left), the ledger store under the plate, each on its own short line stub.
"""
import json
import sys
from pathlib import Path

from geo_a import ST_X, LINE_Y, SERVICES
from sc02 import CRACKS, CUR, MEET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B"))
import stage  # noqa: E402  (group B's props; read-only)

W3 = {"mei": "每個", "fu": "負責", "gong": "工作", "chai": "拆開", "you": "有自己", "zi": ("自己", 5), "zl": "資料", "liao": ("料", 5),
      "geng": "更新", "wei": "微服務", "zhou": "週五", "wu": ("五", 7), "wu2": ("午", 7), "ding": ("訂單", 8), "fu2": ("付款", 8),
      "bu": ("不用", 9), "tz": ("通知", 10), "wz": ("文字", 10), "zi2": ("字", 10), "jing": ("驚動", 11)}

SVC = [["menu", "菜單服務", 1, "blue"], ["spike", "訂單服務", 3, "order"], ["till", "付款服務", 3, "order"], ["bell", "通知服務", 1, "green"]]
STUBS = [[x - (340 if i == 2 else 110), x + 110] for i, x in enumerate(ST_X)]   # B's stubs (±150) shorter: my row is tighter
CAMS = {"WZ": {"cx": 1398, "cy": 670, "z": 1.0},     # all four (line at 62 % height), the shrunken ghost above them, label/board above it
        "F": {"cx": 1913, "cy": 790, "z": 1.6}}
CARD = {"x": 2184, "y": 588, "w": 292, "h": 128}
LAB = {"x": 700, "y": 140}          # 單體式架構 / 微服務, top-left, just above the ghost
BD3 = {"x": 1480, "y": 160}         # the board, top-right, just above the ghost
GH = {"s": 0.52, "cx": 1398, "cy": 429}   # the ghost shrinks to this (scale, centre) above the gap between 訂單 and 付款
WHIP = {"f0": 768, "f1": 780, "acc": 480, "v": 80}   # whip-pan left: accelerate (in2) over 12 f, then 80 world px/frame
XN_W = 93          # "×3" at 56 px Black: × 56 + 3 34.1 + letter-spacing 2.2 (fontTools advances), after a 0.35 em gap
D3 = {"CAMS": CAMS, "CARD": CARD, "LAB": LAB, "BD3": BD3, "GH": GH, "WHIP": WHIP, "CRACKS": CRACKS, "CUR": CUR, "MEET": MEET, "SVC": SVC, "STUBS": STUBS, "XNW": XN_W}

S03 = stage.props_js() + "\n" + ("const D3 = " + json.dumps(D3, ensure_ascii=False) + ";\n") + r"""
const C = GEO.CAM, LY = GEO.LY, SH = GEO.SHELL, BY = GEO.BAYS, BP = GEO.BAYPIC, X = GEO.STX, CM = D3.CAMS;
S.cam.cut(0, C.S2);
S.future(GEO.NET);
// frame 0 = S02's last frame: the cracked block, the board, 上線, 單體式架構, four cursors and 衝突
const OL = S.line({pts: [[-1000, LY], [3600, LY]], z: 2});   // never drawn: the path the riders follow
const OLs = [[-600, 1300], [1300, 3200]].map((r) => { const l = S.line({pts: [[r[0], LY], [r[1], LY]], z: 2}); l.full(0); return {l, X0: r[0] - 64}; });
const bd = S.board({x: GEO.BOARD2.x, y: GEO.BOARD2.y, cols: 8, g: GEO.BOARD2.g, idle: ["Vortex 茶鋪"], z: 6});   // centred, as S02 left it
const BE = S.station({kind: "bar4", name: "後端", x: GEO.BE.x, y: LY, node: "big", sign: 64, pic: {w: GEO.BE.picW}, z: 5}).show();
S.init(BE.pic, {opacity: 0});
const shell = Bobo.mk("div", "bb-panel", S.world, {left: SH.x + "px", top: SH.y + "px", width: SH.w + "px", height: SH.h + "px", zIndex: "4"}); // under the services (z 5)
// the ghost of the monolith: its outline and its four bays, dashed ink-2, where it stood (drawn as the bays empty)
const ghost = Bobo.mk("div", "bb-abs", S.world, {zIndex: "4"});
const gsv = Bobo.svgBox(ghost, '<rect class="g-out" x="2" y="2" width="' + (SH.w - 4) + '" height="' + (SH.h - 4) + '" rx="24" fill="none" stroke="#4B5563" stroke-width="4" stroke-dasharray="20 14" opacity="0"/>' +
  BY.map((b, i) => '<rect class="g-bay" x="' + (b.x - SH.x + 2) + '" y="' + (b.y - SH.y + 2) + '" width="' + (b.w - 4) + '" height="' + (b.h - 4) + '" rx="16" fill="none" stroke="#4B5563" stroke-width="3" stroke-dasharray="9 11" opacity="0"/>').join(""),
  "0 0 " + SH.w + " " + SH.h, SH.w, SH.h, SH.x, SH.y);
const gOut = gsv.querySelector(".g-out"), gBay = Array.from(gsv.querySelectorAll(".g-bay"));
// the four services (B's K.svc), hidden; their front pictures start as the four compartments
const sv = D3.SVC.map((d, i) => K.svc(S, {kind: d[0], name: d[1], x: X[i], y: LY, line: "order", rep: d[2], plateSide: i === 2 ? "left" : "right", hidden: true, z: 5}));
const fr = sv.map((s) => s.pics[0]), frs = fr.map((p) => p.querySelector("svg"));
frs[0].innerHTML = GA.menuArt(["珍", "殊", "珠"], true);
sv.forEach((s, i) => {
  S.init(fr[i], {opacity: 1, left: BY[i].x, top: BY[i].y, width: BY[i].w, height: BY[i].h});
  S.init(frs[i], {left: (BY[i].w - 6 - BP.w) / 2, top: BP.y, width: BP.w, height: BP.h});
  S.init([s.store.cn, s.store.box], {opacity: 0});
  s.pics.slice(1).forEach((p, k) => S.init(p, {x: -14 * (k + 1), y: 14 * (k + 1)}));
  if (s.xn) S.init(s.xn, {display: "inline-block", overflow: "hidden", whiteSpace: "nowrap", minWidth: 0, width: 0, marginLeft: 0, flex: "none"});
});
const blk = Bobo.mk("div", "bb-abs", S.world, {zIndex: "9"});
const jobs = GEO.JOBS.map((t, i) => S.label({text: t, x: BY[i].x + 16, y: BY[i].y + 18, size: 52, parent: blk, z: 12}));
const cracks = D3.CRACKS.map((p) => GA.crack(S, blk, p, 14));
cracks.forEach((c) => S.init(c.path, {attr: {"stroke-dashoffset": 0}}));
const lab = S.label({text: "單體式架構", x: 700, y: 120, size: 120, z: 10}).show();
const up = S.chip({text: "上線", x: 1990, y: 630, kind: "order", size: 72, z: 7}).show();
D3.CUR.forEach((c, i) => {
  const K2 = GA.cursor(S, blk, c[0], c[1], c[2], 120, 16);
  const tx = D3.MEET[0] + (i === 0 ? -76 : i === 2 ? 76 : 0) - c[0], ty = D3.MEET[1] + (i === 1 ? -76 : i === 3 ? 76 : 0) - c[1];
  S.init(K2.el, {x: tx, y: ty});
  S.tween(K2.el, 4 + 3 * i, 18 + 3 * i, {x: tx, y: ty}, {x: 0, y: 0}, "power3.in");
  S.set(K2.el, 18 + 3 * i, {opacity: 0});
});
const stamp = S.stamp({text: "衝突", x: D3.MEET[0], y: D3.MEET[1] - 34, size: 64, color: "red", rot: -8});
S.init(stamp.el, {opacity: 1}); stamp.out(28, "maskUp", {dur: 6});
up.out(30, "right", {dist: 900});
// the label and the board come down to sit just above the block (they will frame its ghost)
S.to(lab.el, 54, 90, {y: D3.LAB.y - 120}, "power2.inOut");
S.to(bd.el, 58, 94, {x: D3.BD3.x - GEO.BOARD2.x, y: D3.BD3.y - GEO.BOARD2.y}, "power2.inOut");
// 「按照負責的工作拆開」: the cracks close up and three clean seams are drawn between the compartments
cracks.forEach((c, i) => c.erase(W.fu - 6 + 4 * i, W.fu + 4 + 4 * i));
const seams = [0, 1, 2].map((i) => {
  const x = BY[i].x + BY[i].w + 6;
  const s = Bobo.svgBox(blk, '<path d="M0 0 V' + (SH.h - 20) + '" stroke="#FF6B3D" stroke-width="6" stroke-dasharray="18 14" style="stroke-linecap:butt"/>', "-6 -2 12 " + (SH.h - 16), 12, SH.h - 16, x - 6, SH.y + 10);
  s.style.zIndex = "13";
  S.init(s, {opacity: 0}); Bobo.arrive(S, s, W.gong + 4 * i, "maskDown", {dur: 12});
  return s;
});
fr.forEach((p) => { S.tween(p, W.chai, W.chai + 3, {x: 0}, {x: -4}, "power1.inOut"); S.tween(p, W.chai + 3, W.chai + 9, {x: -4}, {x: 0}, "back.out(3)"); });
// b01 the old name retires: 單體式架構 shrinks down onto the block's top-left edge, as the name of what is being split;
//     it rides with the ghost into its top-left corner and leaves with it on b10 (the top stays free until 微服務 on b07)
S.init(lab.el, {transformOrigin: "0px 0px"});
S.to(lab.el, CUE.b01 - 14, CUE.b01, {x: 4, y: SH.y - 72 - 120, scale: 0.4}, "power3.inOut");
S.to(lab.el, CUE.b04 + 10, CUE.b04 + 40, {x: D3.GH.cx - D3.GH.s * SH.w / 2 + 14 - 700, y: D3.GH.cy - D3.GH.s * SH.h / 2 + 8 - 120}, "power3.inOut");
// b01–b04: each compartment slides out along its seam and lands as a service, with weight; widen
const LAND = [CUE.b01, CUE.b02, CUE.b03, CUE.b04];
S.cam.move(CUE.b01 - 33, CUE.b01 - 1, CM.WZ, {ease: "inOut2"});
sv.forEach((s, i) => {
  const f = LAND[i], f0 = f - 16;
  S.tween(fr[i], f0, f, {left: BY[i].x, top: BY[i].y, width: BY[i].w, height: BY[i].h}, {left: X[i] - s.pw / 2, top: LY - 58 - s.ph, width: s.pw, height: s.ph}, "power3.in");
  S.tween(frs[i], f0, f, {left: (BY[i].w - 6 - BP.w) / 2, top: BP.y, width: BP.w, height: BP.h}, {left: 0, top: 0, width: s.pw - 6, height: s.ph - 6}, "power3.in");
  S.tween(fr[i], f, f + 10, {scaleY: 0.84, scaleX: 1.1, transformOrigin: "50% 100%"}, {scaleY: 1, scaleX: 1}, "back.out(2.6)");
  S.cam.shake(f, {amp: 6, dur: 9});
  jobs[i].out(f0 + 4, "flip", {dur: 5});
  S.set(gBay[i], f0, {attr: {opacity: 1}});                    // the bay it leaves stays as a dashed outline
  if (i < 3) S.set(seams[i], f0, {opacity: 0});
  if (i > 0) S.set(seams[i - 1], f0, {opacity: 0});
  Bobo.arrive(S, s.ns, f + 6, "pop", {dur: 8}); S.set(s.post, f + 6, {opacity: 1}); Bobo.arrive(S, s.pb, f + 13, "flip", {dur: 9});
});
S.set(frs[0].querySelector(".ga-txt"), LAND[0] - 16, {attr: {opacity: 0}}); S.set(frs[0].querySelector(".ga-bar"), LAND[0] - 16, {attr: {opacity: 1}});
// 小單 (from S02, in 菜單's compartment) hops out with 菜單服務 as it splits, then watches each of the others land
const D0 = S.dan({x: 849, y: 712, h: 130, seed: 7, pose: "alarmed"});
D0.el.style.scale = "var(--sq) 1"; S.init(D0.el, {"--sq": 1});
D0.look(-2, 6, -3, 1).pose(24, "neutral").look(24, 0, 0, 6).pose(W.gong, "curious").look(W.gong, 4, -5, 6);
D0.hop(LAND[0] - 14, LAND[0], {x: 742, y: LY - 12}, {peak: 90}).pose(LAND[0] + 2, "happy");
[LAND[1], LAND[2], LAND[3]].forEach((f, i) => D0.look(f - 8, 7, -2, 5).lean(f - 8, 3 + 3 * i, 8));
D0.lean(LAND[3] + 24, 0, 10).pose(LAND[3] + 20, "curious");
[[W.mei, -7], [W.mei + 14, 5], [W.mei + 29, 8], [W.mei + 44, 8]].forEach(([f, dx]) => D0.look(f - 4, dx, -2, 5));
D0.look(CUE.b05 + 2, 2, 6, 6);
// the 後端 sign folds away before the services settle; when the shell is empty it turns into its ghost (dashed outline)
Bobo.leave(S, BE.node.parentNode, CUE.b03 - 2, "flip", {dur: 6}); BE.unplate(CUE.b03);
S.set(shell, CUE.b04 + 6, {opacity: 0}); S.set(gOut, CUE.b04 + 6, {attr: {opacity: 1}});
// …then shrinks and rises into the space above the row, between 訂單 and 付款: all four now stand clear of it
S.init(ghost, {transformOrigin: (SH.x + SH.w / 2) + "px " + (SH.y + SH.h / 2) + "px"});
S.tween(ghost, CUE.b04 + 10, CUE.b04 + 40, {x: 0, y: 0, scale: 1}, {x: D3.GH.cx - (SH.x + SH.w / 2), y: D3.GH.cy - (SH.y + SH.h / 2), scale: D3.GH.s}, "power3.inOut");
// 「每個服務只管自己的事」: each service lights its own sign in turn
[W.mei, W.mei + 14, W.mei + 29, W.mei + 44].forEach((f, i) => {
  S.set(sv[i].node, f - 3, {attr: {fill: "#FF6B3D"}}); S.set(sv[i].node, f + 16, {attr: {fill: "#FFFFFF"}});
  S.tween(sv[i].pb, f - 4, f, {scale: 1}, {scale: 1.08}, "power2.out"); S.tween(sv[i].pb, f, f + 10, {scale: 1.08}, {scale: 1}, "back.out(2)");
});
// b05 each service gets its own data store (B's ledger under the plate), one per spoken syllable
[CUE.b05, W.zi, W.zl, W.liao].forEach((f, i) => { Bobo.arrive(S, sv[i].store.cn, f - 4, "maskDown", {dur: 5}); Bobo.arrive(S, sv[i].store.box, f, "maskDown", {dur: 8}); sv[i].beat(f + 4, 1.04); });
// b06 通知 updates on its own: it goes dark and comes back; the other three keep running
GA.shutter(S, fr[3], CUE.b06 + 6, W.geng + 8, {w: sv[3].pw - 6, h: sv[3].ph - 6, r: 30});
[0, 1, 2].forEach((i) => sv[i].beat(CUE.b06 + 10 + 7 * i, 1.04));
D0.pose(CUE.b06 + 6, "alarmed").look(CUE.b06 + 6, 8, -3, 5).lean(CUE.b06 + 6, 8, 8);           // 小單 starts at 通知 going dark…
D0.pose(W.geng + 10, "happy").lean(W.geng + 10, 0, 8).hop(W.geng + 14, W.geng + 26, {x: 742, y: LY - 12}, {peak: 40});   // …and cheers it back
// b07 這就是微服務: 微服務 lands from oversize where the old name used to hang, on the word
S.label({text: "微服務", x: D3.LAB.x, y: D3.LAB.y, size: 120, z: 10}).in(W.wei, "oversize");
S.tween(gOut, W.wei - 10, W.wei + 6, {attr: {"stroke-width": 4}}, {attr: {"stroke-width": 2.6}}, "power2.inOut");   // the ghost recedes
gBay.forEach((r) => S.tween(r, W.wei - 10, W.wei + 6, {attr: {"stroke-width": 3}}, {attr: {"stroke-width": 1.8}}, "power2.inOut"));
// b08 Friday noon again: the board flips to the day tag; the rush pours into 訂單服務, then on into 付款服務,
//     and those two (only) peel off two copies each (×3)
bd.flip(W.zhou + 2, ["週五 12:00"], {hl: [[0, 3], [0, 4], [0, 5], [0, 6], [0, 7]], at: [W.zhou + 2, W.wu + 2, W.wu + 4, W.wu2 - 4, W.wu2 - 1, W.wu2 + 2, W.wu2 + 5, W.wu2 + 8]});
[[1, W.ding], [2, W.fu2]].forEach(([i, f]) => {
  sv[i].pics.slice(1).forEach((p, k) => { S.set(p, f - 12 + 3 * k, {opacity: 1}); S.tween(p, f - 12 + 3 * k, f + 3 * k, {x: -14 * (k + 1), y: 14 * (k + 1)}, {x: 0, y: 0}, "back.out(1.8)"); });
  S.tween(sv[i].xn, f - 8, f, {width: 0, marginLeft: 0}, {width: D3.XNW, marginLeft: 19.6}, "power3.out");
  sv[i].beat(f + 6, 1.05);
});
const sOf = (x) => x + 1000;
[0, 7, 14].forEach((d, k) => {          // three slips ride in from the left and go into 訂單服務 through its node
  const f0 = CUE.b08 - 40 + d, f1 = f0 + 46, D = S.dan({x: -300, y: LY - 12, h: 140, seed: 80 + k, pose: k === 1 ? "curious" : "happy"});
  D.ride(f0, f1, OL, sOf(-300), sOf(X[1] + 60)); D.clip(f1 - 12, f1 + 2, {right: X[1]}); D.hide(f1 + 1);
  if (k === 0) sv[1].beat(f1 - 2, 1.05);   // one bounce as the first goes in (the ×3 bounce follows 14 frames later)
});
[0, 7, 14].forEach((d, k) => {          // …and three come out the other side and go into 付款服務
  const f0 = W.fu2 - 2 + d, f1 = f0 + 30, D = S.dan({x: X[1], y: LY - 12, h: 140, seed: 90 + k, pose: "happy", hidden: true});
  D.show(f0); D.ride(f0, f1, OL, sOf(X[1] - 60), sOf(X[2] + 60)); D.clip(f0, f0 + 8, {left: X[1]}); D.clip(f1 - 10, f1 + 2, {right: X[2]}); D.hide(f1 + 1);
  if (k === 1) sv[2].beat(f1 - 2, 1.05);
});
// 小單 joins the rush: into 訂單服務 after the three, and out again with the next three into 付款服務
D0.ride(CUE.b08 + 14, CUE.b08 + 34, OL, sOf(742), sOf(X[1] + 60)).clip(CUE.b08 + 26, CUE.b08 + 36, {right: X[1]}).hide(CUE.b08 + 35);
D0.show(W.fu2 + 19).ride(W.fu2 + 19, W.fu2 + 49, OL, sOf(X[1] - 60), sOf(X[2] + 60)).clip(W.fu2 + 19, W.fu2 + 27, {left: X[1]}).clip(W.fu2 + 39, W.fu2 + 51, {right: X[2]}).hide(W.fu2 + 50);
// b09 菜單不用動: a tick on its picture
S.tick({x: X[0] + 104, y: LY - 214, size: 72, z: 9}).draw(W.bu);
// b10 push to 通知 and 付款: 通知's message card, one line rewritten
S.cam.move(CUE.b10 - 6, CUE.b10 + 15, CM.F, {ease: "inOut2"});     // half a second after the tick, so it is read in frame
Bobo.leave(S, ghost, CUE.b10 + 11, "mask", {dur: 12}); Bobo.leave(S, lab.el, CUE.b10 + 11, "mask", {dur: 12});   // ghost and its name leave with the push
const K3 = D3.CARD, card = Bobo.mk("div", "bb-abs", S.world, {left: K3.x + "px", top: K3.y + "px", width: K3.w + "px", height: K3.h + "px", zIndex: "7",
  background: "#FFFFFF", border: "4px solid #111827", borderRadius: "22px"});
Bobo.svgBox(card, '<path d="M30 -16 L-4 0 L30 16" fill="#FFFFFF" stroke="#111827" stroke-width="4" style="stroke-linejoin:round"/><path d="M33 -13 V13" stroke="#FFFFFF" stroke-width="7"/>', "-6 -20 42 40", 42, 40, -38, 30);
Bobo.svgBox(card, Bobo.glyphSvg("bell"), "-32 -32 64 64", 76, 76, 14, 22);
Bobo.mk("i", "bb-abs", card, {left: "104px", top: "34px", width: "160px", height: "12px", borderRadius: "6px", background: "#4B5563"});
const bar2 = Bobo.mk("i", "bb-abs", card, {left: "104px", top: "78px", width: "120px", height: "12px", borderRadius: "6px", background: "#4B5563"});
const crt = Bobo.mk("i", "bb-abs", card, {left: "230px", top: "66px", width: "6px", height: "36px", background: "#FF6B3D"});
S.init(crt, {opacity: 0});
Bobo.arrive(S, card, CUE.b10, "oversize", {from: 1.3});
S.set(crt, W.tz, {opacity: 1});
S.tween(bar2, W.tz, W.tz + 9, {width: 120}, {width: 6}, "power2.in"); S.tween(crt, W.tz, W.tz + 9, {left: 230}, {left: 110}, "power2.in");
S.tween(bar2, W.wz, W.zi2 + 4, {width: 6}, {width: 150}, "none"); S.tween(crt, W.wz, W.zi2 + 4, {left: 110}, {left: 260}, "none");
S.set(crt, W.zi2 + 10, {opacity: 0});
// b11 also 不必驚動付款: the line between them parts into each service's own stub, and 通知 alone redeploys;
//     付款 does not react
const FB = CUE.b11, ends = [-612, 3212];
const gaps = [[ends[0], D3.STUBS[0][0]]].concat([0, 1, 2].map((i) => [D3.STUBS[i][1], D3.STUBS[i + 1][0]]), [[D3.STUBS[3][1], ends[1]]]);
sv.forEach((s, i) => S.line({pts: [[D3.STUBS[i][0], LY], [D3.STUBS[i][1], LY]], color: D3.SVC[i][3], parent: s.el, z: 1}).full(FB + 12));
S.each((f) => {
  if (f < FB) { OLs.forEach((o) => { o.l.el.style.clipPath = "none"; }); return; }
  const u = Bobo.EASE.inOut2(Bobo.clamp01((f - FB) / 12));
  let vis = [], a = ends[0] - 20;
  gaps.forEach((g, k) => {
    const c = k === 0 ? g[0] : k === 4 ? g[1] : (g[0] + g[1]) / 2, h = k === 0 || k === 4 ? g[1] - g[0] : (g[1] - g[0]) / 2;
    const h0 = k === 0 ? g[0] + u * h : c - u * h, h1 = k === 4 ? g[1] - u * h : c + u * h;
    if (k === 0) { a = h0; return; }
    vis.push([a, k === 4 ? h1 : h0]); a = h1;
  });
  if (u >= 1) vis = [];
  OLs.forEach((o) => { o.l.el.style.clipPath = vis.length ? "path('" + vis.map((v) => "M" + (v[0] - o.X0).toFixed(1) + " 0 H" + (v[1] - o.X0).toFixed(1) + " V128 H" + (v[0] - o.X0).toFixed(1) + " Z").join(" ") + "')" : "inset(0px 100% 0px 0px)"; });
});
[[0, "#0072CE"], [3, "#00A651"]].forEach(([i, c]) => { S.set(sv[i].node, FB + 12, {attr: {stroke: c}}); S.set(sv[i].plate._band, FB + 12, {backgroundColor: c}); });
GA.shutter(S, fr[3], FB + 4, FB + 30, {w: sv[3].pw - 6, h: sv[3].ph - 6, r: 30});
// pad: a whip-pan to the left (toward 訂單服務) with the directional blur, at full speed on the last frame;
//      group B's S04 opens inside the same move, arriving from the right
const WP = D3.WHIP;
S.cam.move(WP.f0, WP.f1, {cx: CM.F.cx - WP.acc}, {ease: "in2", blur: true});
S.cam.move(WP.f1, WP.f1 + 40, {cx: CM.F.cx - WP.acc - WP.v * 40}, {ease: "none", blur: true});
"""


def sfx3(S3):
    w = S3.word
    W = {k: (w(*v) if isinstance(v, tuple) else w(v)) for k, v in W3.items()}
    ev = [(10, "whoosh", "the four cursors pull back out"), (28, "slide", "衝突 wipes away"),
          (30, "slide", "上線 leaves")]
    ev += [(W["gong"] + 4 * i, "write", f"seam {i + 1} drawn between the compartments") for i in range(3)]
    ev += [(W["chai"], "tick", "the compartments shiver")]
    for b, n in zip((1, 2, 3, 4), SERVICES):
        ev += [(S3.cue(b) - 16, "slide", f"{n} slides out along its seam"), (S3.cue(b), "stamp", f"{n} lands (clean separation)"),
               (S3.cue(b) + 13, "flap", f"sign {n} flips down")]
    ev += [(S3.cue(3) - 2, "flap", "後端 sign folds away")]
    ev += [(f, "pop", "a ledger drops under its service") for f in (S3.cue(5), W["zi"], W["zl"], W["liao"])]
    ev += [(S3.cue(6) + 6, "stamp", "通知 goes dark (restart)"), (W["geng"] + 8, "confirm", "通知 back; the others never stopped"),
           (W["wei"], "chime", "微服務 lands in its place (the unit's motif note)"), (W["zhou"], "tick", "the board starts to turn")]
    ev += [(f, "flap", "board: 週五 12:00") for f in (W["zhou"] + 2, W["wu"] + 2, W["wu2"] - 4, W["wu2"] + 8)]
    ev += [(W["ding"], "pop", "訂單服務 peels off two copies (×3)"), (W["fu2"], "pop", "付款服務 peels off two copies (×3)")]
    ev += [(S3.cue(8) - 40 + d, "step", "a slip rides in toward 訂單服務") for d in (0, 7, 14)]
    ev += [(S3.cue(8) + 6 + d, "pop", "a slip goes into 訂單服務") for d in (0, 7, 14)]
    ev += [(W["fu2"] - 2 + d, "step", "a slip comes out of 訂單服務 and heads for 付款服務") for d in (0, 7, 14)]
    ev += [(W["fu2"] + 28 + d, "pop", "a slip goes into 付款服務") for d in (0, 7, 14)]
    ev += [(54, "slide", "label and board come down to frame the block"), (S3.cue(4) + 6, "write", "the empty shell becomes its dashed ghost"),
           (S3.cue(10) + 11, "whoosh", "the ghost and its name wipe away with the push"),
           (S3.cue(1) - 14, "slide", "單體式架構 shrinks onto the block as its name")]
    ev += [(W["bu"], "tick", "菜單: tick"), (S3.cue(10) - 6, "whoosh", "push to 通知 and 付款"), (S3.cue(10), "pop", "message card pops"),
           (W["tz"], "write", "a line erased"), (W["wz"], "write", "the line retyped"),
           (S3.cue(11), "slide", "the line parts into each service's own stub"),
           (S3.cue(11) + 4, "stamp", "通知 redeploys alone"), (S3.cue(11) + 30, "confirm", "通知 back; 付款 never flinched"),
           (WHIP["f0"], "whoosh", "whip-pan to the left (S04 continues the same move)")]
    ev += [(S3.cue(1), "pop", "小單 hops out with 菜單服務"), (W["geng"] + 26, "pop", "小單 hops: 通知 is back"),
           (S3.cue(8) + 14, "step", "小單 joins the rush into 訂單服務"), (W["fu2"] + 19, "step", "小單 comes out and runs on into 付款服務")]
    ev += [(f, "tick", f"sign {n} lights") for f, n in zip((W["mei"], W["mei"] + 14, W["mei"] + 29, W["mei"] + 44), SERVICES)]
    return ev


def handoff(S3):
    F, Wp = CAMS["F"], WHIP
    last = S3.dur - 1
    cx_last = F["cx"] - Wp["acc"] - Wp["v"] * (last - Wp["f1"])
    return {
        "note": "S03's last frame (group frame %d = S03 frame %d) is a blurred mid-pan, not a hold: the camera is whip-panning LEFT "
                "(toward 訂單服務) at full speed. Group B's S04 opens inside the same move, arriving from the right with the same blur. "
                "World px; screen = (p - c)·z + (960, 540). The services are group B's K.svc (stage.props_js())." % (S3.start + last, last),
        "S03_last_frame": {
            "camera": {"cx": cx_last, "cy": F["cy"], "z": F["z"]},
            "pan": {"direction": "left (cx decreasing)", "world_px_per_frame": Wp["v"], "screen_px_per_frame": Wp["v"] * F["z"],
                    "blur": "library pan blur: horizontal stdDeviation = |Δcx|·z·0.22 = %.1f px" % (Wp["v"] * F["z"] * 0.22),
                    "profile": "starts at S03 frame %d from the hold %s, accelerates (in2) for 12 frames to full speed at frame %d, constant after"
                               % (Wp["f0"], json.dumps(F), Wp["f1"])},
            "hold_before_the_pan": F,
            "services": [{"name": d[1], "kind": d[0], "x": x, "y": LINE_Y, "rep": d[2], "line_stub": {"from": s[0], "to": s[1], "color": d[3]},
                          "plateSide": "left" if d[0] == "till" else "right", "sign": 56, "pw": 220, "store": "K.store (ledger 96 px, white frame)"}
                         for d, x, s in zip(SVC, ST_X, STUBS)],
            "k_svc_call": "K.svc(S, {kind, name, x, y: 800, line: 'order', rep, plateSide}); after the line parts: 菜單服務 node + band blue, 通知服務 node + band green",
            "in_frame_at_the_last_frame": "mid-pan between 付款服務 and 訂單服務 (blurred): 付款服務 ×3 sliding right, 訂單服務 ×3 entering from the left",
            "notify_card": dict(CARD, note="white card right of 通知服務's picture: 4 px ink border, radius 22, bell glyph, two ink-2 bars, tail pointing left to the bell"),
            "out_of_frame_but_in_the_world": {"board": "週五 12:00 at (%d, %d), 8 tiles g 56, 12:00 yellow" % (BD3["x"], BD3["y"]),
                                              "label": "微服務 at (%d, %d) size 120" % (LAB["x"], LAB["y"]),
                                              "ghost": "dashed outline of the old block, shrunk ×%.2f to centre (%d, %d); wiped away on b10" % (GH["s"], GH["cx"], GH["cy"]),
                                              "menu": "菜單服務 x %d" % ST_X[0]},
            "future_network": "GEO.NET in ch02/hf/A/geo_a.py: {x0: -1500, y0: -700, x1: 3600, y1: 1700, seed: 22, n: 24}",
            "xiaodan": "none on screen (小單 and the rush went into 訂單服務 and 付款服務 before b09)",
            "still": "ch02/hf/A/stills/A-f%04d.png (with A-f%04d, A-f%04d)" % (S3.start + last, S3.start + last - 2, S3.start + last - 1),
        },
    }
