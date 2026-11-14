"""S01 週五中午 (679 f; the last 2.2 s are the pad: the title card holds)."""
import math
import hfkit
from geo_a import TITLE

W1 = {"vx": "Vortex", "shi": "十二點", "er": "二點", "dian": "點", "mai": "買一送一", "man": "慢", "kan": "看看菜單",
      "ka": "卡住", "da": "打不開", "bao": "包辦", "suo": "所有"}

# the rush: 14 slips, each its own seed; starts get closer together and speeds rise (accelerating)
ROW0 = [916, 832, 748, 664, 496, 412, 328, 244]
ROW1 = [[958, 646], [874, 646], [790, 646], [706, 646]]
ROW2 = [[916, 506], [832, 506]]
X0 = -760


GAPS = [6, 6, 5, 5, 4, 4, 3, 4, 3, 3, 2, 3, 2]   # uneven, shrinking: the rush accelerates; 10+ slips on screen by b03 + 1.4 s


B3 = hfkit.Group("ch02", "A").scene("S01").cue(3)   # the rush is timed from 「訂單一下子湧進來」


def rush():
    out = []
    for k in range(14):
        f0 = B3 - 38 + sum(GAPS[:k])
        v = 26 + 2.4 * k
        if k < 8:
            x = ROW0[k]
            f1 = f0 + round((x - X0) / v)
            out.append({"k": k, "f0": f0, "f1": f1, "x": x, "hop": None})
        else:
            f1 = f0 + round((150 - X0) / v)
            spot = (ROW1 + ROW2)[k - 8]
            out.append({"k": k, "f0": f0, "f1": f1, "x": 150, "hop": [f1 + 1, f1 + 15, spot[0], spot[1]]})
    return out


RUSH = rush()

S01 = ("const RUSH = " + __import__("json").dumps(RUSH) + ";\n") + r"""
const C = GEO.CAM, LY = GEO.LY;
S.cam.cut(0, C.A);
S.future(GEO.NET);
// frame 0: the shop and its 後端 on the order line, the board at 週五 11:59, two calm slips
const OL = S.line({pts: [[-2600, LY], [GEO.BE.x, LY]], z: 2}); OL.full(0);
const shop = S.storefront({x: 60, y: 327.5, w: 560, sign: "Vortex 茶鋪", signSize: 56, z: 3});
S.tween(shop.signEl, W.vx - 4, W.vx, {scale: 1}, {scale: 1.08}, "power2.out"); S.tween(shop.signEl, W.vx, W.vx + 10, {scale: 1.08}, {scale: 1}, "back.out(2)");   // the sign answers its name
const BE = S.station({kind: "bar4", name: "後端", x: GEO.BE.x, y: LY, node: "big", sign: 64, pic: {w: GEO.BE.picW}, z: 5}).show();
const bd = S.board({x: 700, y: 80, cols: 8, g: 64, idle: ["週五 11:59"], z: 6});
const d1 = S.dan({x: 700, y: LY - 12, h: 150, seed: 31});
const d2 = S.dan({x: 580, y: LY - 12, h: 150, seed: 32, pose: "curious"});
d1.walk(0, 96, {x: 1000, y: LY - 12});
d2.look(20, 5, -7, 8);

// b01 the clock flips to 12:00, each tile on its spoken character (十二點); the slips look up
bd.flip(W.shi, ["週五 12:00"], {hl: [[0, 3], [0, 4], [0, 5], [0, 6], [0, 7]], at: [W.shi, W.shi + 2, W.er, W.dian - 2, W.dian]});
d2.pose(W.dian + 2, "happy"); d1.look(W.dian, 4, -6, 8);

// b02 買一送一 unfurls over the shop from the top edge (a cloth banner on two strings)
const bn = Bobo.mk("div", "bb-abs", S.world, {left: "120px", top: "130px", zIndex: "7"});
Bobo.svgBox(bn, '<path d="M60 -1600 V0 M380 -1600 V0" stroke="#111827" stroke-width="3"/>', "0 -1600 440 1600", 440, 1600, 0, -1600);
const cloth = Bobo.svgBox(bn, '<rect x="10" y="0" width="420" height="16" rx="8" fill="#111827"/>' +
  '<path d="M24 14 H416 V150 L388 132 L360 150 L332 132 L304 150 L276 132 L248 150 L220 132 L192 150 L164 132 L136 150 L108 132 L80 150 L52 132 L24 150 Z" fill="#111827"/>' +
  '<rect x="24" y="14" width="14" height="118" fill="#FF6B3D"/>', "0 0 440 156", 440, 156, 0, 0);
const bt = Bobo.mk("div", "bb-text", bn, {left: "62px", top: "28px", fontSize: "86px", fontWeight: "900", color: "#FFFFFF", letterSpacing: "0.04em"});
bt.textContent = "買一送一";
bn.setAttribute("data-layout-allow-overflow", "");
S.init(bn, {opacity: 0}); S.set(bn, W.mai - 44, {opacity: 1});
S.tween(bn, W.mai - 44, W.mai - 30, {y: -420}, {y: 0}, "back.out(1.3)");   // the rolled banner drops in early, then unfurls on 買一送一
[cloth, bt].forEach((e) => { S.init(e, {clipPath: "inset(0% 0% 92% 0%)"}); S.tween(e, W.mai - 10, W.mai, {clipPath: "inset(0% 0% 92% 0%)"}, {clipPath: "inset(0% 0% -10% 0%)"}, "power3.out"); });

// b03 the rush: slips pour in from the left, faster and closer together; the camera pulls back to fit them
S.cam.move(CUE.b03 - 24, CUE.b03 + 12, C.B, {ease: "inOut2"});
const crowd = RUSH.map((r) => {
  const D = S.dan({x: -760, y: LY - 12, h: 150, seed: 40 + r.k, pose: r.k % 3 ? "alarmed" : "curious"});
  D.ride(r.f0, r.f1, OL, -760 + 2600, r.x + 2600);
  if (r.hop) { D.pose(r.hop[0], "happy"); D.hop(r.hop[0], r.hop[1], {x: r.hop[2], y: r.hop[3]}, {peak: 60 + 0.5 * (LY - r.hop[3])}); D.pose(r.hop[1] + 3, "squeezed"); }
  else D.pose(r.f1 + 4, r.k < 3 ? "squeezed" : (r.k % 2 ? "waiting" : "alarmed"));
  D.look(r.f1 + 10, r.k % 2 ? 6 : -5, 0, 6);
  return D;
});
d1.pose(CUE.b03 + 30, "alarmed").look(CUE.b03 + 30, -8, 0, 6).pose(RUSH[0].f1 + 2, "squeezed");
d2.pose(CUE.b03 + 34, "alarmed").look(CUE.b03 + 34, -8, 0, 6).pose(RUSH[4].f1 + 2, "squeezed");

// b04 checkout slows: the 下單 phone slides in at the left, 結帳中 with a spinner; 後端 gets its 慢 tab
const PL = S.phone({x: 60, y: 330, h: 650, screen: "cart", top: true, z: 12});   // lower: the banner and the shop sign stay whole above it
PL.btnText(CUE.b04 - 16, "結帳中", "cart"); PL.spin(CUE.b04 - 16, 99999, "cart");
PL.part("cart.spinner").style.left = "22px";
Array.from(PL.part("cart.button").querySelectorAll("span")).slice(-1)[0].style.cssText += ";font-size:66px;padding-left:34px";   // 結帳中 at 44 px on screen
PL.in(CUE.b04, "left", {dist: 640});
BE.slow(W.man); OL.slow(W.man, {s0: 3300, s1: 3866});   // locked grammar: the stretch into 後端 turns dashed + yellow 慢 tab

// b05 the 菜單 phone slides in at the right, scrolling the menu… and freezes mid-scroll
const PR = S.phone({x: 1540, y: 230, h: 650, screen: "menu", body: "blue", top: true, z: 12});
const pm = PR.pages.menu;
const vp = Bobo.mk("div", "bb-abs", pm, {left: "0px", top: "0px", width: "420px", height: "478px", overflow: "hidden"});
const list = Bobo.mk("div", "bb-abs", vp, {left: "0px", top: "0px", width: "420px", height: "960px"});
for (let i = 0; i < 4; i++) { list.appendChild(PR.parts["menu.photo" + i]); list.appendChild(PR.parts["menu.price" + i]); }
const more = [["$45", 1], ["$70", 3], ["$60", 0], ["$55", 2]].map((p, i) => GA.tile(list, 24 + (i % 2) * 192, 476 + Math.floor(i / 2) * 232, Bobo.DRINKS[p[1]], p[0]));
more.forEach((m) => { m.art.style.opacity = "0"; m.t.style.background = "#E5E7EB"; }); // never loaded
PR.in(CUE.b05, "right", {dist: 640});
const fg = S.finger({scale: 0.62, top: true, z: 14});
const sx = 1540 + 0.677 * 300, s0 = 230 + 0.677 * 640;
GA.swipe(S, fg, CUE.b05 + 22, CUE.b05 + 38, sx, s0, s0 - 190, 0.62);
S.tween(list, CUE.b05 + 24, CUE.b05 + 50, {y: 0}, {y: -150}, "expo.out");
const fg2 = S.finger({scale: 0.62, top: true, z: 14});
GA.swipe(S, fg2, CUE.b05 + 62, CUE.b05 + 76, sx, s0, s0 - 170, 0.62);
S.tween(list, CUE.b05 + 64, W.ka, {y: -150}, {y: -312}, "none");      // a steady scroll… that stops dead on 卡
S.tween(list, W.ka, W.ka + 3, {y: -316}, {y: -312}, "power2.out");
const spin = GA.spinner(S, pm, 210, 236, 62, {z: 9});
S.set(spin.el, W.ka + 2, {opacity: 1}); spin.run(W.ka + 2, 99999);
S.tween(spin.el, W.ka + 2, W.ka + 9, {scale: 1.5}, {scale: 1}, "expo.out");
const fg3 = S.finger({scale: 0.62, top: true, z: 14});
GA.swipe(S, fg3, W.ka + 26, W.ka + 38, sx, s0, s0 - 170, 0.62);       // swipes again: nothing moves

// b06 a ？ lands between the two phones
const q = S.text({text: "？", x: 1190, y: 345, size: 240, weight: 900, top: true, z: 13}).in(CUE.b06, "oversize");
[[0, -7], [9, 6], [18, -5], [27, 4], [36, 0]].forEach((r, i, a) => { if (i) S.tween(q.el, CUE.b06 + a[i - 1][0], CUE.b06 + r[0], {rotation: a[i - 1][1], transformOrigin: "50% 90%"}, {rotation: r[1]}, "sine"); });
q.out(CUE.b07 - 8, "top", {dist: 700});
[W.da - 8, W.da + 6].forEach((f) => S.finger({scale: 0.62, top: true, z: 14}).tap(f, {x: 1540 + 0.677 * 330, y: 230 + 0.677 * 330}));

// b07 the 菜單 phone's (blue) line draws into the same single 後端; the node lights; push to 後端
const blueL = S.line({pts: [[1780, LY], [GEO.BE.x, LY]], color: "blue", z: 2}).draw(CUE.b07 - 26, CUE.b07);
blueL.slow(CUE.b07 - 18, {s0: 0, s1: 1780 - GEO.BE.x - 34});   // the frozen menu's line into the slow 後端 is dashed too
S.ring({x: GEO.BE.x, y: LY, r0: 40, r1: 200, color: "order", w: 10}).spread(CUE.b07);
S.cam.move(CUE.b07 + 4, CUE.b07 + 42, C.D, {ease: "inOut2"});
// the phones step back to the frame edges, a third of each still in frame, their lines leading in to the one 後端
S.to(PL.el, CUE.b07 + 6, CUE.b07 + 38, {x: -267, y: 60}, "power2.inOut");   // out to a third, still inside the frame S.to(PR.el, CUE.b07 + 6, CUE.b07 + 38, {x: 276}, "power2.inOut");
bd.out(CUE.b07 + 16, "top", {dist: 1000});

// b08 the 後端 does all four jobs at once: the job names come out of its bays and juggle over it
const jobs = GEO.JOBS.map((t, i) => S.label({text: t, x: GEO.SLOTS[i][0], y: GEO.SLOTS[i][1], size: 44, z: 9}));
[0, 4, 8, 12].forEach((d, i) => jobs[i].in(CUE.b08 + d, "pop", {from: 1.25}));
// juggling: one pairwise swap (each pair arcs past itself, one over, one under), inside the frame; then the names
// settle for over a second before the title card
let slot = [0, 1, 2, 3];
[[CUE.b08 + 30, [[0, 1], [2, 3]]]].forEach(([f, pairs]) => {
  pairs.forEach(([a, b]) => {
    const ia = slot.indexOf(a), ib = slot.indexOf(b);
    [[ia, b, -40], [ib, a, 40]].forEach(([i, to, dy]) => {
      const p = GEO.SLOTS[to], q0 = GEO.SLOTS[slot[i]], o = GEO.SLOTS[i];
      S.to(jobs[i].el, f - 10, f, {x: p[0] - o[0]}, "power2.inOut");
      S.to(jobs[i].el, f - 10, f - 5, {y: (q0[1] + p[1]) / 2 + dy - o[1]}, "power2.out");
      S.to(jobs[i].el, f - 5, f, {y: p[1] - o[1]}, "power2.in");
    });
    slot[ia] = b; slot[ib] = a;
  });
});
S.each((f) => { const u = f - CUE.b08; BE.pic.style.transform = u > 0 && f < CUE.b09 + 27 ? "rotate(" + (1.3 * Math.sin(u * 1.1) * Math.min(1, u / 8)).toFixed(2) + "deg)" : "none"; });
crowd.forEach((D, i) => D.look(CUE.b08 + (i % 5), 3, -8, 6));
d1.look(CUE.b08, 4, -8, 6);

// b09 (pad) the title card rises from its line 0.3 s after the narration ends, and holds; under it the picture
//     becomes S02's opening (the 後端 on the card's line, the names over it), and in the pad's last 4 frames the
//     card closes onto its line, which is the 後端's line: S01's last frame is S02's first
const TC = S.titleCard(TITLE).in(CUE.b09);
const UNDER = S.dur - 6;
S.cam.cut(UNDER, C.D2);
crowd.concat([d1, d2]).forEach((D) => D.hide(UNDER));
[shop.el, bn, PL.el, PR.el].forEach((e) => S.set(e, UNDER, {opacity: 0})); OL.normal(UNDER);
blueL.recolour(UNDER, "order"); blueL.normal(UNDER); S.line({pts: [[GEO.BE.x, LY], [2800, LY]], z: 2}).full(UNDER); BE.normal(UNDER); S.set(BE.node, UNDER, {attr: {fill: "#FFFFFF"}});
TC.out(S.dur - 1, {dur: 4});
""".replace("TITLE", TITLE)


def sfx1(S1):
    w = S1.word
    ev = [(f, "flap", f"board tile flips: 11:59 → 12:00 ({n})") for f, n in zip(
        [w("十二點"), w("十二點") + 2, w("二點"), w("點") - 2, w("點")], ["1", "2", ":", "0", "0"])]
    ev += [(w("點"), "chime", "noon: the clock reads 12:00"),
           (w("買一送一") - 32, "whoosh", "rolled banner drops from the top edge"),
           (w("買一送一"), "pop", "買一送一 banner unfurls"),
           (S1.cue(3) - 24, "whoosh", "camera pulls back for the rush")]
    ev += [(r["f0"] + 14, "step", f"slip {r['k'] + 1} of 14 pours in (rising rush of paper)") for r in RUSH]
    ev += [(r["hop"][1], "pop", f"slip {r['k'] + 1} lands on the pile") for r in RUSH if r["hop"]]
    ev += [(S1.cue(4), "slide", "下單 phone slides in: 結帳中 + spinner"),
           (w("慢"), "delay", "後端 gets the yellow 慢 tab"),
           (S1.cue(5), "slide", "菜單 phone slides in (bed-map: bed drops out on this cue)"),
           (S1.cue(5) + 24, "whoosh", "finger scrolls the menu"),
           (S1.cue(5) + 64, "whoosh", "second scroll"),
           (w("卡住"), "stamp", "the menu stops dead mid-scroll (freeze); spinner appears"),
           (w("卡住") + 26, "tap", "a third swipe: nothing moves"),
           (S1.cue(6), "pop", "？ lands between the phones"),
           (S1.cue(7) - 26, "whoosh", "blue line draws from the 菜單 phone to 後端"),
           (S1.cue(7), "chime", "both lines end at the one 後端 (ring)"),
           (S1.cue(7) + 4, "whoosh", "camera pushes to 後端; the phones step back to the frame edges")]
    ev += [(S1.cue(8) + d, "pop", f"job name {n} pops out of the 後端") for d, n in zip([0, 4, 8, 12], ["菜單", "訂單", "付款", "通知"])]
    ev += [(S1.cue(8) + 30, "whoosh", "the four jobs juggle (one swap), then settle"),
           (S1.cue(9) - 10, "whoosh", "title card rises from its line (bed returns: bed-map S01-b09)"),
           (S1.cue(9) + 12, "flap", "title characters flip down"),
           (S1.dur - 5, "whoosh", "title card closes onto its line (the 後端's line)")]
    return ev
