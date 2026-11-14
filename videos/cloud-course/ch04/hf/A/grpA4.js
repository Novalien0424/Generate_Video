/* grpA4.js — ch04 group A helpers (S01–S03), loaded after the shared library, the terms kit and the props.
   Scene-specific drawing and the constructors of S02's world, shared by three files so the scene seams match:
   S01 shows S02's opening picture under its title card (open02), S02 builds and animates it, S03 starts on
   S02's last frame (final02). Every frame is scene-local; G = the GEO table build.py injects into each scene. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, mk = B.mk, px = B.px;
  const GA = (window.GA4 = {});

  // ---------------------------------------------------------------- the phone's 訂單失敗 page
  // a red failure disc with a white cross over 訂單失敗 in red (failure only); show it with ph.show("fail", f, "cut")
  GA.failPage = (S, ph) => {
    const scr = ph.pages.cart.parentNode;
    const p = mk("div", "ph-page", scr, { top: "140px", width: "420px", height: "670px" });
    B.svgBox(p, '<circle r="86" fill="' + C.red + '"/><path d="M-34 -34 L34 34 M34 -34 L-34 34" fill="none" stroke="#FFFFFF" stroke-width="17" stroke-linecap="round"/>',
      "-92 -92 184 184", 184, 184, 118, 70);
    const t = mk("div", "ph-t", p, { left: "0px", top: "300px", width: "420px", textAlign: "center", fontSize: "80px", fontWeight: "900", color: C.red });
    t.textContent = "訂單失敗";
    S.init(p, { opacity: 0 });
    ph.pages.fail = p;
    return p;
  };

  // ---------------------------------------------------------------- S02's world
  GA.ord = (S, G, q) => S.cbox(Object.assign({ x: G.ORD, y: G.FOOT, bw: G.BW, pic: "spike", name: "訂單", nameSize: G.NS, plateDy: G.PDY,
    addrSize: G.AS, addrs: ["10.0.0.12"], running: true, z: 7 }, q));
  GA.pay = (S, G, x, q) => S.cbox(Object.assign({ x, y: G.FOOT, bw: G.BW, pic: "till", name: "付款", nameSize: G.NS, plateDy: G.PDY,
    addrSize: G.AS, addrs: ["10.0.0.27", "10.0.0.41"], running: true, z: 7 }, q));
  // the order line into 訂單 and the faint future line on from it; their far ends sit in a plain sub-wrapper (.far) that a
  // scene may hide while they are off camera (S02's wide answer shot is the group's --frame-check sample)
  GA.lines = (S, G, parent) => {
    const far = mk("div", "bb-abs", parent || S.world, { left: "0px", top: "0px" });
    const LA = S.line({ pts: [[G.LFAR[0] - 10, G.LY], [G.ORD, G.LY]], w: G.LW, z: 2, parent });
    const LAf = S.line({ pts: [[G.LX0, G.LY], [G.LFAR[0], G.LY]], w: G.LW, z: 2, parent: far });
    const LG = S.line({ pts: [[G.ORD, G.LY], [G.LFAR[1] + 10, G.LY]], w: G.LW, color: "future", z: 1, parent });
    const LGf = S.line({ pts: [[G.LFAR[1], G.LY], [G.LGX, G.LY]], w: G.LW, color: "future", z: 1, parent: far });
    [LA, LAf, LG, LGf].forEach((l) => l.full(0));
    return { LA, LG, LAf, LGf, far };
  };
  GA.lineC = (S, G, parent) => S.line({ pts: [[G.ORD, G.LY], [G.P2, G.LY]], w: G.LW, z: 2, parent });
  GA.dan2 = (S, G, q) => S.dan(Object.assign({ x: G.DAN2X, y: G.FOOT, h: 150, pose: "curious", seed: 23 }, q));
  GA.dir = (S, G, q) => S.dirBoard(Object.assign({ x: G.DIR.x, y: G.DIR.y, g: G.DIR.g, rows: [["付款", "10.0.0.41"], ["菜單", "10.0.0.15"], ["通知", "10.0.0.33"]],
    title: ["DNS", "網域名稱系統"], hang: true, z: 6 }, q));
  // Route 53 and the Vortex 參考 plate dock on the top edge of the internet's lookup (as DNS / 網域名稱系統 docks on the
  // tea shop's board): the real product's lookup, apart from the tea shop's rows
  // the DNS service as its own group, docked on neither lookup: a row label DNS 服務 (ink, body type), Route 53 under it and
  // the Vortex 參考 plate beside the tile
  const R53 = () => B.tileGeom("route53", {});
  GA.dnsLabel = (S, G, parent) => S.text({ text: "DNS 服務", x: G.DNSG.x, y: G.DNSG.y, size: 40, weight: 700, color: "ink", z: 9, parent });
  GA.tile = (S, G, parent) => S.awsTile({ id: "route53", x: G.DNSG.x, y: G.DNSG.y + 54, z: 9, parent });
  GA.vplate = (S, G, parent) => S.vortexPlate({ x: G.DNSG.x + R53().w + 20, y: G.DNSG.y + 54, layout: "stack", size: 40, logo: 32, z: 9, parent });
  GA.slotR53 = (S, G, parent) => S.lot({ x: G.DNSG.x + R53().w / 2, y: G.DNSG.y + 54 + R53().h, w: R53().w - 6, h: R53().h - 6, z: 8, parent });
  // the internet's own lookup, in the directory's row grammar: a plate holding the browser's address bar, an arrow and its
  // answer cell (203.0.113.10, a documentation-range address). final: built answered (S03's first frame)
  GA.netPlate = (S, G, parent, final) => {
    const N = G.NET2, g = 44, pad = 18, band = 6, PR = B.PROPS;
    const wrap = mk("div", "bb-abs", parent || S.world, { left: px(N.x), top: px(N.y), zIndex: "6" });
    const plate = mk("div", "bb-abs", wrap, { background: C.ink, borderRadius: "18px", overflow: "hidden" });
    const bar = S.addrBar({ x: pad, y: band + pad, text: "www.example.com", size: 40, parent: wrap, z: 2 });
    const th = Math.round(g * 1.42), y2 = band + pad + bar.h + 8 + 14, cw = PR.flapW(["203.0.113.10"], g), arw = 56;
    const W = Math.max(bar.w + 8, 12 + arw + cw) + 2 * pad, cx = W - pad - cw;
    plate.style.width = px(W); wrap.style.width = px(W);
    mk("i", "bb-abs", plate, { width: px(W), height: px(band), background: C.order });
    const cell = PR.flapCell(S, wrap, { x: cx, y: y2, w: cw, h: th, size: g, text: final ? "203.0.113.10" : "", kind: final ? "hl" : "n", z: 2 });
    if (final) S.init(cell.faces[0].bot, { rotationX: 0, transformOrigin: "50% 0%", transformPerspective: 520 });   // as a flipped-in face rests
    const ar = B.sv("svg", { class: "bb-svg", width: arw, height: th, viewBox: "0 0 " + arw + " " + th }, wrap);
    ar.style.left = px(cx - 12 - arw); ar.style.top = px(y2); ar.style.zIndex = "2";
    B.sv("path", { d: "M" + arw * 0.12 + " " + th / 2 + " H" + arw * 0.86 + " M" + arw * 0.6 + " " + (th / 2 - g * 0.3) + " L" + arw * 0.88 + " " + th / 2 + " L" + arw * 0.6 + " " + (th / 2 + g * 0.3),
      fill: "none", stroke: C.white, "stroke-width": 6, "stroke-linecap": "round", "stroke-linejoin": "round" }, ar);
    const Hh = y2 + th + pad;
    plate.style.height = px(Hh); wrap.style.height = px(Hh);
    const H = B.handle(S, wrap, { bar, cell, w: W, h: Hh });
    H.answer = (f) => { cell.flip(f, "203.0.113.10", "hl"); return H; };
    return H;
  };
  // the dotted link between the tea shop's DNS board and the internet's lookup (the same kind of directory)
  // it sits in its own clipped wrapper so it can retract (the pointer itself resets its clip every frame)
  GA.dnsLink = (S, G, parent) => {
    const wrap = mk("div", "bb-abs", parent || S.world, { left: "0px", top: "0px", width: "4000px", height: "2000px" });
    S.init(wrap, { clipPath: "inset(-1000px 0px -1000px -1000px)" });
    const ptr = S.pointer({ pts: G.DNSLINK, dotted: true, w: 9, head: false, z: 7, parent: wrap });
    const H = { ptr, wrap };
    // retract(f0, f1): it withdraws from the web lookup's end back into the tea shop's board, gone ON f1
    H.retract = (f0, f1) => {
      const a = G.DNSLINK[1][0] + 20, b = G.DNSLINK[0][0] - 20;
      S.tween(wrap, f0, f1, { clipPath: "inset(-1000px " + (4000 - a) + "px -1000px -1000px)" }, { clipPath: "inset(-1000px " + (4000 - b) + "px -1000px -1000px)" }, "power2.in");
      S.set(wrap, f1, { opacity: 0 }); return H;
    };
    return H;
  };
  // 小單's branch up from 付款 and the platform line under both lookups
  GA.lines2b = (S, G, parent) => ({
    LV: S.line({ pts: G.LV, w: G.LW, z: 2, parent }),
    LPL: S.line({ pts: [[G.LV[1][0], G.PLATY], [G.PLX[0], G.PLATY]], w: G.LW, z: 2, parent }),
    LPR: S.line({ pts: [[G.LV[1][0], G.PLATY], [G.PLX[1], G.PLATY]], w: G.LW, z: 2, parent }),
  });
  GA.note = (S, G, parent) => S.setCard({ x: G.NOTE.x, y: G.NOTE.y, lines: ["付款＝10.0.0.27"], size: G.NOTE.size, kind: "note", z: 9, parent });
  GA.bin = (S, G) => S.bin({ x: G.BIN.x, y: G.BIN.y, w: G.BIN.w, z: 5 });
  GA.lot = (S, G, parent) => S.lot({ x: G.LOT.x, y: G.LOT.y, w: G.LOT.w, h: G.LOT.h, z: 3, parent });

  // S02's opening picture, as S02's frame 0 appears at frame `at` of this scene's clock (S01: its last frame; S02: 0).
  // parent: a wrapper (S01 hides it until its title card closes). The boxes' jog phase is shifted so they match.
  GA.open02 = (S, G, parent, at) => {
    const L = GA.lines(S, G, parent);
    L.LB = S.line({ pts: [[G.ORD, G.LY], [G.LBX, G.LY]], w: G.LW, z: 2, parent }); L.LB.full(0);   // the title card's line, beyond 訂單
    const ord = GA.ord(S, G, { parent, phase: G.PH.ord - 0.55 * at });
    const p1 = GA.pay(S, G, G.P1, { parent, phase: G.PH.p1 - 0.55 * at });
    const dan = GA.dan2(S, G, { hidden: at > 0 });
    return { L, ord, p1, dan };
  };

  // S02's last frame (G.END02) as this scene's frame 0: everything built in its final state, nothing animating.
  // par: a plain wrapper (no stacking context) for everything S03 leaves behind, so S03 can drop it once off camera;
  // the far future line (LG2) and 小單 stay out of it
  GA.final02 = (S, G, par) => {
    const L = GA.lines(S, G, par);
    L.LG2 = S.line({ pts: [[G.LGX, G.LY], [G.LX1, G.LY]], w: G.LW, color: "future", z: 1 }); L.LG2.full(0);   // the future line on into S03's stage
    const LC = GA.lineC(S, G, par); LC.full(0);
    const ord = GA.ord(S, G, { addr: "10.0.0.12", phase: G.PH.ord + 0.55 * G.END02, parent: par });
    const lot = GA.lot(S, G, par);
    const p2 = GA.pay(S, G, G.P2, { addr: "10.0.0.41", phase: G.PH.p2 + 0.55 * (G.END02 - G.P2RUN), parent: par });
    const note = GA.note(S, G, par); note.retype(0, -12, -6, "付款");
    const D = GA.dir(S, G, { parent: par });
    GA.litRow(S, D, 0); GA.flippedLook(S, D);
    S.init(D.titleEl, { opacity: 1 });
    D.reply(-1, 0, G.REPT);   // (the request line withdrew in S02 once the row answered)
    const L2 = GA.lines2b(S, G, par); [L2.LV, L2.LPL, L2.LPR].forEach((l) => l.full(0));
    const NP = GA.netPlate(S, G, par, true);   // (the dotted link between the lookups retracted before Route 53 landed)
    GA.dnsLabel(S, G, par); GA.tile(S, G, par); GA.vplate(S, G, par);
    const dan = GA.dan2(S, G, { x: G.DAN2TOP, y: G.PLATY - G.LW / 2, pose: "happy" });
    dan.look(-1, 2, -10, 1);   // as S02 left it, looking up at the DNS 服務 group
    S.init([NP.el, D.titleEl], { scale: 1 });   // as their pulses left them (same layer treatment)
    return { L, LC, L2, ord, p2, lot, note, D, NP, dan };   // the bin left S02's world once the camera rose to the directory
  };
  // a directory row shown lit (yellow) from frame 0: the face light() leaves, without the flip
  GA.litRow = (S, D, i) => {
    const c = D.cells[i];
    [c.a, c.b].forEach((cell) => { const F = cell.faces[cell.faces.length - 1]; [F.top, F.bot].forEach((h) => { h.style.background = C.yellow; h.querySelector("span").style.color = C.ink; }); });
  };
  // every directory cell as it rests after a flip (its new bottom half keeps the flip's 3D transform), so a board built
  // filled matches one whose cells were flipped in
  GA.flippedLook = (S, D) => D.cells.forEach((c) => [c.a, c.b].forEach((cell) => { const F = cell.faces[cell.faces.length - 1]; S.init(F.bot, { rotationX: 0, transformOrigin: "50% 0%", transformPerspective: 520 }); }));
  // a box's side slot appears with the box when it unfolds (the props kit shows it from the copy's flight on)
  GA.slotWith = (S, box, f) => { const el = box.body.firstChild.children[5]; if (el && /width="7"/.test(el.innerHTML)) { S.init(el, { opacity: 0 }); S.set(el, f - 8, { opacity: 1 }); } return box; };

  // ---------------------------------------------------------------- S03: an environment zone
  // q = {x, y, w, h, name, db, side: "left" | "right"}: a white room (3 px ink) with its sign plate on the outer top corner and
  // its own ledger (the 資料庫 picture with a plate under it) on the outer side. .in(f, how) arrives whole from an edge.
  GA.zone = (S, q) => {
    const wrap = mk("div", "bb-abs", S.world, { left: px(q.x), top: px(q.y), width: px(q.w), height: px(q.h), zIndex: "3" });
    mk("div", "bb-abs", wrap, { left: "0px", top: "0px", width: px(q.w), height: px(q.h), background: C.white, border: "3px solid " + C.ink, borderRadius: "28px", boxSizing: "border-box" });
    const ps = 56, pw = B.textW(q.name, ps, 900, 0.02) + Math.max(10, ps * 0.24) + ps * 0.42 + ps * 0.5;
    const pb = mk("div", "bb-abs", wrap, { left: px(q.side === "left" ? 24 : q.w - 24 - pw), top: px(-ps * 0.75) });
    B.plateEl(pb, q.name, ps, "order").style.position = "relative";
    const pic = { w: 240, h: 176 }, picX = q.side === "left" ? 40 : q.w - 40 - pic.w, picY = 70;
    const pe = mk("div", "bb-pic", wrap, { left: px(picX), top: px(picY), width: px(pic.w), height: px(pic.h) });
    B.svgBox(pe, B.pic("ledger"), "0 0 300 220", pic.w - 6, pic.h - 6, 0, 0);
    const ds = 48, dw = B.textW(q.db, ds, 900, 0.02) + Math.max(10, ds * 0.24) + ds * 0.42 + ds * 0.5;
    const db = mk("div", "bb-abs", wrap, { left: px(picX + pic.w / 2 - dw / 2), top: px(picY + pic.h + 14) });
    B.plateEl(db, q.db, ds, "order").style.position = "relative";
    const H = B.handle(S, wrap, { pic: pe, plate: pb, db });
    // its sign folds up about its top edge (gone ON f) and unfolds again (whole ON f)
    H.fold = (f) => { S.tween(pb, f - 5, f, { rotationX: 0, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in"); S.set(pb, f, { opacity: 0 }); return H; };
    H.unfold = (f) => { S.set(pb, f - 9, { opacity: 1 }); S.tween(pb, f - 9, f, { rotationX: -95, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: 0 }, "back.out(1.6)"); return H; };
    H.pulsePic = (f) => { S.tween(pe, f - 4, f, { scale: 1 }, { scale: 1.07 }, "power2.out"); S.tween(pe, f, f + 9, { scale: 1.07 }, { scale: 1 }, "power2.inOut"); return H; };
    return H;
  };

  // ---------------------------------------------------------------- a two-line chip (the term in body type over its English)
  // q = {x, y (centre), zh, en, zs: 52, es: 44, parent, z}: white, 3 px ink outline, round ends; the English line in ink-2
  GA.chip2 = (S, q) => {
    const zs = q.zs || 52, es = q.es || 44, pad = Math.round(zs * 0.7);
    const w = Math.max(B.textW(q.zh, zs, 700), B.textW(q.en, es, 700)) + 2 * pad, h = Math.round(zs * 0.5) + zs + Math.round(zs * 0.22) + es + Math.round(zs * 0.5);
    const el = mk("div", "bb-abs", S.parent(q), { left: px(q.x), top: px(q.y), width: px(w), height: px(h), background: C.white, border: "3px solid " + C.ink,
      borderRadius: px(Math.round(h * 0.32)), boxSizing: "border-box", zIndex: String(q.z == null ? 9 : q.z) });
    const a = mk("div", "bb-text", el, { left: "0px", width: px(w - 6), textAlign: "center", top: px(Math.round(zs * 0.5) - 3), fontSize: px(zs), fontWeight: "700", color: C.ink });
    a.textContent = q.zh;
    const b = mk("div", "bb-text", el, { left: "0px", width: px(w - 6), textAlign: "center", top: px(Math.round(zs * 0.5) + zs + Math.round(zs * 0.22) - 3), fontSize: px(es), fontWeight: "700", color: C.ink2 });
    b.textContent = q.en;
    S.init(el, { xPercent: -50, yPercent: -50 });
    return B.handle(S, el, { w, h });
  };

  // a ？ that wobbles about its foot after it lands (frames relative to its landing f)
  GA.wobble = (S, el, f, n) => {
    const k = [[0, -7], [8, 6], [16, -5], [24, 4], [32, -2], [40, 0]].slice(0, n || 6);
    for (let i = 1; i < k.length; i++) S.tween(el, f + k[i - 1][0], f + k[i][0], { rotation: k[i - 1][1], transformOrigin: "50% 90%" }, { rotation: k[i][1] }, "sine.inOut");
  };
})();
