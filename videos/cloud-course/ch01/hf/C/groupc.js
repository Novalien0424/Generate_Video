/* groupc.js — ch01 group C (S08–S10) scene helpers, built on the shared Bobo runtime.
   build.py copies this file to assets/bobo/groupc.js with the geometry prepended (window.BoboC_G)
   and index.html loads it after the library. Everything here is scene-specific to this group: the
   demonstration map (S08/S09/S10 teaser) and one-off props (speed dial, rule card, ledger page,
   placard, warning sign, lens, pin). Same rules as the library: scene-local frames, a single frame
   names where a move lands, no clock, seeded randomness only. Components register as S.c<Name>. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, reg = B._reg, G = window.BoboC_G;
  const { mk, sv, svgBox, px, clamp01, lerp, EASE, trap, arrive, leave, handle } = B;

  // ---------------------------------------------------------------- carriers
  // A world element carried along lines. segs: [{f0, f1, line, s0, s1, ease}] in time order
  // (ease defaults to the line's constant-speed trapezoid). Returns {el, pos(f)} — usable as a
  // camera follow target.
  reg("cTrack", function (S, el, segs, o) {
    o = o || {};
    const dx = o.dx || 0, dy = o.dy || 0;
    const ez = (g) => (g.ease ? B.ease(g.ease) : (u) => trap(u, 0.25));
    const pos = (f) => {
      let p = null;
      for (const g of segs) {
        if (f < g.f0) { if (!p) p = g.line.at(g.s0); break; }
        const u = clamp01((f - g.f0) / Math.max(1e-6, g.f1 - g.f0));
        p = g.line.at(lerp(g.s0, g.s1, ez(g)(u)));
        if (f <= g.f1) break;
      }
      return { x: p.x + dx, y: p.y + dy };
    };
    S.each((f) => { const p = pos(f); el.style.left = px(p.x); el.style.top = px(p.y); });
    return { el, pos };
  });
  // An element that rides above 小單 (feet + offset), e.g. a placard held overhead.
  reg("cOnDan", function (S, el, dan, o) {
    o = o || {};
    const pos = (f) => { const p = dan.pos(f); return { x: p.x + (o.dx || 0), y: p.y + (o.dy || 0) }; };
    S.each((f) => { const p = pos(f); el.style.left = px(p.x); el.style.top = px(p.y); });
    return { el, pos };
  });
  // A point carrier for world things: a 0×0 div whose child is centred on the point.
  reg("cHolder", function (S, o) {
    const w = mk("div", "bb-abs", S.parent(o), { zIndex: String(o.z == null ? 9 : o.z) });
    w.setAttribute("data-layout-allow-overflow", "");
    return w;
  });

  // ---------------------------------------------------------------- procedural pose of a picture
  // keys: [[f, {r, sx, sy, x, y}, ease]] — value reached ON f (eased from the previous key);
  // jig: [[f0, f1, amp°, hz]] a working shake (enveloped); breathe: {f0, amp, period, until} slow sy breath.
  // Returns {at(f) → {r, sx, sy, x, y}} so others (a pile on top) can follow the same motion.
  reg("cPose", function (S, el, o) {
    el.style.transformOrigin = o.origin || "50% 100%";
    const keys = (o.keys || []).slice().sort((a, b) => a[0] - b[0]);
    const base = { r: 0, sx: 1, sy: 1, x: 0, y: 0 };
    const at = (f) => {
      let cur = Object.assign({}, base), prevF = -1e9;
      for (const k of keys) {
        const tgt = Object.assign({}, cur, k[1]);
        if (f >= k[0]) { cur = tgt; prevF = k[0]; continue; }
        const span = k[2] && k[2].dur ? k[2].dur : 12;
        const f0 = Math.max(prevF, k[0] - span);
        if (f > f0) {
          const u = B.ease((k[2] && k[2].ease) || "inOut2")(clamp01((f - f0) / Math.max(1e-6, k[0] - f0)));
          const v = {};
          for (const n in tgt) v[n] = lerp(cur[n], tgt[n], u);
          return add(v, f);
        }
        return add(cur, f);
      }
      return add(cur, f);
    };
    const add = (v, f) => {
      const out = Object.assign({}, v);
      for (const j of o.jig || []) {
        if (f < j[0] || f > j[1]) continue;
        const u = (f - j[0]) / Math.max(1, j[1] - j[0]);
        const amp = typeof j[2] === "function" ? j[2](u) : j[2] * Math.sin(Math.PI * u);
        out.r += amp * Math.sin(2 * Math.PI * j[3] * (f - j[0]) / B.FPS);
      }
      if (o.breathe && f >= o.breathe.f0 && (o.breathe.until == null || f < o.breathe.until)) out.sy *= 1 + o.breathe.amp * Math.sin(2 * Math.PI * (f - o.breathe.f0) / o.breathe.period);
      return out;
    };
    S.each((f) => {
      const v = at(f);
      el.style.transform = "translate(" + v.x.toFixed(2) + "px," + v.y.toFixed(2) + "px) rotate(" + v.r.toFixed(3) + "deg) scale(" + v.sx.toFixed(4) + "," + v.sy.toFixed(4) + ")";
    });
    return { at };
  });

  // ---------------------------------------------------------------- the demonstration map
  // S.cMap({assemble: true}) — S08 builds it; ({done: true, …}) — S09/S10 start on it finished.
  // Options for the finished map: steps (badges), card (parked payment card), board, tagA12, blue.
  reg("cMap", function (S, o) {
    o = o || {};
    const M = {};
    G.futures.forEach((fu) => S.future(fu));
    M.FUT = S.line({ pts: G.FUT, color: "future", w: 16, z: 1 }).full(0);
    if (o.assemble) {
      M.OUTD = S.line({ pts: G.OUT, dotted: true, gap: 54, z: 2 });
      M.RETD = S.line({ pts: G.RET, color: "future", w: 16, z: 1 });
      M.RETP = S.line({ pts: G.RET, dotted: true, gap: 54, z: 2 });  // the reply route, announced at step ⑤
    }
    M.OUT = S.line({ pts: G.OUT, z: 3 });
    M.RET = S.line({ pts: G.RET, z: 3 });
    M.BLUE = S.line({ pts: G.BLUE, color: "photo", z: 3 });
    if (o.done) { M.OUT.full(0); M.RET.full(0); if (o.blue !== false) M.BLUE.full(0); }
    M.ph = S.phone({ x: G.ph.x, y: G.ph.y, h: G.ph.h, screen: "menu", orderNo: o.orderNo, z: 6 });
    // 前端 sign under the phone's exit, like a station plate
    const fn = svgBox(S.world, '<circle r="24" fill="#FFFFFF" stroke="' + C.order + '" stroke-width="8"/>', "-36 -36 72 72", 72, 72, G.fe.nx - 36, G.fe.ny - 36);
    fn.style.zIndex = "7";
    const fw = mk("div", "bb-abs", S.world, { left: px(G.fe.x), top: px(G.fe.y), zIndex: "7" });
    B.plateEl(fw, "前端", G.sign, "order").style.position = "relative";
    M.fe = handle(S, fw); M.feNode = handle(S, fn);
    const st = (kind, name, x, y, line, ex) => S.station(Object.assign({ kind, name, x, y, line, sign: G.sign, z: 5, hidden: !o.done, pic: { w: G.pic } }, ex || {}));
    M.be = st("bar", "後端", G.xBE, G.yO, "order");
    M.db = st("ledger", "資料庫", G.xDB, G.yO, "order");
    M.sto = st("stock", "儲存空間", G.xST, G.yB, "photo", { plate: { side: "above" }, pic: { w: G.pic, dy: G.stoPicDy } });
    if (o.steps !== false) M.steps = G.steps.map((p, i) => S.step({ n: i + 1, x: p[0], y: p[1], size: G.stepSize, z: 8 }));
    if (o.board !== false) M.board = S.board({ x: G.board.x, y: G.board.y, cols: 5, g: G.board.g, idle: [G.shop], z: 7 });  // Vo·rt·ex·茶·鋪
    if (o.card !== false) { // the payment card set aside for the next episode, parked at the wide frame's corner
      const cw = mk("div", "bb-abs", S.world, { left: px(G.card.x - G.card.size / 2), top: px(G.card.y - G.card.size / 2), width: px(G.card.size), height: px(G.card.size), zIndex: "9" });
      svgBox(cw, B.glyphSvg("card"), "-32 -32 64 64", G.card.size, G.card.size, 0, 0);
      S.init(cw, { rotation: G.card.rot });
      M.card = handle(S, cw);
      M.cardTag = S.tag({ text: "下一集", x: G.card.tagX, y: G.card.tagY, size: G.card.tagSize, len: 40, z: 9 });
    }
    if (o.tagA12) M.tagA12 = S.cFlag({ text: "A-12", x: G.a12.x, y: G.a12.y, size: G.a12.size, post: G.a12.post, z: 9 });
    return M;
  });

  // ---------------------------------------------------------------- props
  // Speed dial (HUD): ink plate, 慢動作 · knob · 1×. .set(f, "slow" | "real", dur) turns the pointer.
  reg("cDial", function (S, o) {
    const W = 476, H = 140;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(W), height: px(H), zIndex: "7" });
    [0.22, 0.78].forEach((u) => mk("i", "bd-hang", el, { position: "absolute", left: px(W * u), top: "-1400px", width: "3px", height: "1400px", background: C.ink }));
    const pl = mk("div", "bb-abs", el, { left: "0px", top: "0px", width: px(W), height: px(H), background: C.ink, borderRadius: "18px", overflow: "hidden" });
    mk("i", "bb-abs", pl, { left: "0px", top: "0px", width: px(W), height: "9px", background: C.order });
    const lab = (t, x) => { const d = mk("div", "bb-text", pl, { left: px(x), top: "46px", fontSize: "52px", fontWeight: "900", color: C.white }); d.textContent = t; return d; };
    lab("慢動作", 26); lab("1×", 378);
    const ks = svgBox(pl, '<g stroke="' + C.white + '" stroke-width="5" stroke-linecap="round">' +
      '<path d="M -48 -26 L -60 -33 M 48 -26 L 60 -33" fill="none"/></g>' +
      '<circle r="40" fill="' + C.white + '" stroke="' + C.ink2 + '" stroke-width="4"/>', "-70 -70 140 140", 140, 140, 203, 8);
    // the pointer's angle is procedural (an SVG rotate set per frame from the turns), not a CSS rotation tween
    const ptr = mk("div", "bb-abs", pl, { left: "203px", top: "8px", width: "140px", height: "140px" });
    svgBox(ptr, '<g class="dl-ptr" transform="rotate(60)"><path d="M 0 0 L 0 -32" stroke="' + C.order + '" stroke-width="12" stroke-linecap="round" fill="none"/></g><circle r="9" fill="' + C.ink + '"/>', "-70 -70 140 140", 140, 140, 0, 0);
    const pg = ptr.querySelector(".dl-ptr");
    ks.style.zIndex = "1"; ptr.style.zIndex = "2";
    const turns = [];
    let ang = 60;
    S.each((f) => {
      let a = 60;
      for (const t of turns) {
        if (f < t.f0) break;
        a = f >= t.f1 ? t.a1 : lerp(t.a0, t.a1, B.ease(t.e)(clamp01((f - t.f0) / Math.max(1e-6, t.f1 - t.f0))));
      }
      pg.setAttribute("transform", "rotate(" + a.toFixed(2) + ")");
    });
    const H2 = handle(S, el);
    H2.turn = (f, to, d, e) => { const a = to === "slow" ? -60 : 60; turns.push({ f0: f - d, f1: f, a0: ang, a1: a, e: e || "inOut2" }); turns.sort((x, y) => x.f0 - y.f0); ang = a; return H2; };
    return H2;
  });

  // A hanging sign plate in the world (like the board): ink plate with a coloured band, on two strings.
  reg("cSign", function (S, o) {
    const w = mk("div", "bb-abs", S.world, { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 7 : o.z) });
    const pl = B.plateEl(w, o.text, o.size || 64, o.band || "order");
    pl.style.position = "relative";
    const W = (o.size || 64) * (Array.from(o.text).length * 1.02 + 0.95);
    if (o.hang !== false) [0.2, 0.8].forEach((u) => mk("i", "bb-abs", w, { left: px(W * u), top: "-1400px", width: "3px", height: "1400px", background: C.ink, zIndex: "-1" }));
    return handle(S, w, { plate: pl });
  });
  // A tag standing on a short post above a line (the location the phone holds): base ON (x, y).
  // .in(f) swings up from its base.
  reg("cFlag", function (S, o) {
    const w = mk("div", "bb-abs", S.world, { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 9 : o.z) });
    const post = o.post || 50, size = o.size || 56;
    mk("i", "bb-abs", w, { left: "-2px", top: px(-post), width: "4px", height: px(post), background: C.ink });
    const pin = svgBox(w, '<circle r="6" fill="' + C.ink + '"/>', "-8 -8 16 16", 16, 16, -8, -8);
    pin.style.zIndex = "2";
    const t = mk("div", "bb-tag", w, { fontSize: px(size), padding: px(size * 0.28) + " " + px(size * 0.42), top: px(-post) });
    t.textContent = o.text;
    S.init(t, { xPercent: -50, yPercent: -100 });
    const H2 = handle(S, w, { tagEl: t });
    H2.in = (f, how, q) => { arrive(S, w, f, how || "swing", Object.assign({ origin: "0px 0px", from: 60 }, q)); return H2; };
    return H2;
  });
  // A server rack (group B's drawing: white cabinet, ink top band, slot rows with a line and a small light), w × h.
  B.cRack = function (w, h) {
    const st = 'stroke="' + C.ink + '" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';
    let m = '<g ' + st + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="12" fill="#FFFFFF"/>' +
      '<rect class="rk-top" x="2" y="2" width="' + (w - 4) + '" height="26" rx="10" fill="' + C.ink + '"/>';
    const n = Math.floor((h - 70) / 40);
    for (let i = 0; i < n; i++) {
      const y = 40 + i * 40;
      m += '<rect x="20" y="' + y + '" width="' + (w - 40) + '" height="30" rx="5" fill="' + C.canvas + '"/>';
      m += '<path d="M34 ' + (y + 15) + ' H' + (w * 0.5) + '" fill="none" stroke="' + C.ink2 + '" stroke-width="5"/>';
      m += '<circle cx="' + (w - 40) + '" cy="' + (y + 15) + '" r="7" fill="' + C.matcha + '"/>';
    }
    return m + '<rect x="24" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + C.ink + '"/><rect x="' + (w - 74) + '" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + C.ink + '"/></g>';
  };
  // Two role blocks (station pictures) stacked on one rack, at (x, y) top-left inside parent; returns parts to animate.
  reg("cStack", function (S, o) {
    // the rack is drawn at 200 × 260 (four slots, group B's proportions) and scaled to the pictures' width
    const w = o.w, ph = Math.round(w * 220 / 300), gap = 6, k = w / 200, rh = Math.round(274 * k);
    const wrap = mk("div", "bb-abs", o.parent, { left: px(o.x), top: px(o.y), width: px(w), height: px(2 * ph + 2 * gap + rh), zIndex: "3" });
    const pics = o.kinds.map((k, i) => {
      const d = mk("div", "bb-pic", wrap, { left: "0px", top: px(i * (ph + gap)), width: px(w), height: px(ph) });
      svgBox(d, B.pic(k), "0 0 300 220", w - 6, ph - 6, 0, 0);
      return d;
    });
    const rack = mk("div", "bb-abs", wrap, { left: "0px", top: px(2 * (ph + gap)), width: px(w), height: px(rh) });
    svgBox(rack, B.cRack(200, 260), "0 0 200 274", w, rh, 0, 0);
    S.init(pics.concat([rack]), { opacity: 0 });
    return { wrap, pics, rack, top: rack.querySelector(".rk-top") };
  });
  // Rule card at 後端 (S08 ②): white card with an ink clip, two rows (text + tick). Rows land on cue.
  reg("cRuleCard", function (S, o) {
    const el = mk("div", "bb-abs", S.world, { left: px(o.x), top: px(o.y), width: px(o.w), height: px(o.h), zIndex: "10" });
    mk("div", "bb-abs", el, { left: "0px", top: "0px", width: px(o.w), height: px(o.h), background: C.white, border: "4px solid " + C.ink, borderRadius: "16px" });
    mk("i", "bb-abs", el, { left: px(o.w / 2 - 50), top: "-14px", width: "100px", height: "30px", background: C.ink, borderRadius: "8px" });
    const rows = o.rows.map((t, i) => {
      const y = 46 + i * o.rowH;
      const tx = mk("div", "bb-text", el, { left: "110px", top: px(y), fontSize: px(o.size), fontWeight: "900", color: C.ink });
      tx.textContent = t;
      const tk = S.tick({ x: 58, y: y + o.size / 2, size: 66, parent: el, z: 2 });
      return { tx, tk };
    });
    const H2 = handle(S, el);
    H2.row = (i, fText, fTick) => { arrive(S, rows[i].tx, fText, "mask", { dur: 8 }); rows[i].tk.draw(fTick); return H2; };
    return H2;
  });

  // The ledger opened inside 資料庫 (panel inner 592 × 292): old rows on the left page; the new row is
  // written on the empty right-hand page. Ids <id>-band, <id>-mini, <id>-n0..n2.
  B.cLedgerHTML = function (id) {
    const ink = 'stroke="' + C.ink + '" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';
    const mini = (x, y, extra) => '<g ' + (extra || "") + ' transform="translate(' + x + " " + y + ') scale(0.2)">' + B.danMini().replace(/fill="#111827"/, 'fill="' + C.order + '"') + "</g>";
    let rows = "";
    [92, 140, 188, 236].forEach((y) => {
      rows += mini(58, y + 12);
      rows += '<path d="M 82 ' + (y - 10) + ' H 134 M 150 ' + (y - 10) + ' H 206 M 222 ' + (y - 10) + ' H 262" stroke="' + C.ink2 + '" stroke-width="7" stroke-linecap="round" fill="none"/>';
      rows += '<path d="M 40 ' + (y + 10) + ' H 278" stroke="' + C.rule + '" stroke-width="4" fill="none"/>';
    });
    const stroke = (n, x0, x1) => '<path id="' + id + "-n" + n + '" d="M ' + x0 + " 88 H " + x1 + '" stroke="' + C.ink + '" stroke-width="8" stroke-linecap="round" fill="none" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100"/>';
    return '<svg width="592" height="292" viewBox="0 0 592 292" style="position:absolute;left:0;top:0"><g ' + ink + '>' +
      '<path d="M 296 26 Q 170 8 22 18 V 272 Q 170 262 296 282 Z" fill="#FFFFFF"/>' +
      '<path d="M 296 26 Q 422 8 570 18 V 272 Q 422 262 296 282 Z" fill="#FFFFFF"/>' +
      '<rect x="40" y="38" width="236" height="20" rx="4" fill="' + C.milk + '"/>' +
      '<rect x="316" y="38" width="236" height="20" rx="4" fill="' + C.milk + '"/>' +
      '<path d="M 318 140 H 552 M 318 188 H 552 M 318 236 H 552 M 430 58 V 256" stroke="' + C.rule + '" fill="none"/>' +
      '<path d="M 250 12 V 80 L 262 70 L 274 80 V 10" fill="' + C.matcha + '"/>' +
      '</g>' + rows +
      '<rect id="' + id + '-band" x="314" y="68" width="242" height="44" rx="8" fill="' + C.milk + '" opacity="0.55"/>' +
      mini(336, 108, 'id="' + id + '-mini" opacity="0"') +
      stroke(0, 360, 410) + stroke(1, 440, 494) + stroke(2, 508, 540) +
      "</svg>";
  };

  // Placard 小單 holds overhead: white tag, ink border, lines of Black type (centred on its point).
  reg("cPlacard", function (S, o) {
    const w = mk("div", "bb-abs", S.world, { zIndex: String(o.z == null ? 12 : o.z) });
    const box = mk("div", "bb-abs", w, { background: C.white, border: "4px solid " + C.ink, borderRadius: "12px", padding: "12px 22px 14px", fontSize: px(o.size), fontWeight: "900", lineHeight: "1.15", color: C.ink, textAlign: "center", whiteSpace: "nowrap" });
    box.innerHTML = o.lines.map((t) => "<div>" + t + "</div>").join("");
    S.init(box, { xPercent: -50, yPercent: -100 });
    const stick = mk("i", "bb-abs", w, { left: "-2px", top: "-6px", width: "4px", height: px(o.stick || 40), background: C.ink });
    return { el: w, box, stick };
  });

  // Warning sign near a troubled path: a yellow triangle with an ink "!" on a short post.
  reg("cWarn", function (S, o) {
    const s = o.size || 120;
    const w = mk("div", "bb-abs", S.world, { left: px(o.x - s / 2), top: px(o.y - s - (o.post || 60)), width: px(s), height: px(s + (o.post || 60)), zIndex: "9" });
    svgBox(w, '<path d="M 0 ' + (s * 0.5) + ' V ' + (s * 0.5 + (o.post || 60)) + '" stroke="' + C.ink + '" stroke-width="6"/>' +
      '<path d="M 0 ' + (-s * 0.42) + ' L ' + (s * 0.5) + ' ' + (s * 0.42) + ' L ' + (-s * 0.5) + ' ' + (s * 0.42) + ' Z" fill="' + C.yellow + '" stroke="' + C.ink + '" stroke-width="6" stroke-linejoin="round"/>' +
      '<path d="M 0 ' + (-s * 0.14) + ' V ' + (s * 0.14) + '" stroke="' + C.ink + '" stroke-width="' + (s * 0.1) + '" stroke-linecap="round"/><circle cy="' + (s * 0.29) + '" r="' + (s * 0.06) + '" fill="' + C.ink + '"/>',
      (-s / 2) + " " + (-s / 2) + " " + s + " " + (s + (o.post || 60)), s, s + (o.post || 60), 0, 0);
    S.init(w, { transformOrigin: "50% 100%" });
    return handle(S, w);
  });

  // Lens (magnifier) walking the order path; .find(f) turns the glass white with ？.
  reg("cLens", function (S, o) {
    const r = o.r || 82;
    const w = mk("div", "bb-abs", S.world, { zIndex: "11" });
    w.setAttribute("data-layout-allow-overflow", "");
    const g = mk("div", "bb-abs", w, { left: px(-r - 14), top: px(-r - 14), width: px(2 * r + 28 + r), height: px(2 * r + 28 + r) });
    const glass = svgBox(g, '<circle r="' + r + '" fill="#FFFFFF"/>', (-r - 14) + " " + (-r - 14) + " " + (2 * r + 28) + " " + (2 * r + 28), 2 * r + 28, 2 * r + 28, 0, 0);
    const q = mk("div", "bb-text", g, { left: px(r + 14), top: px(r + 14), fontSize: px(r * 1.25), fontWeight: "900", color: C.ink });
    q.textContent = "？";
    S.init(q, { xPercent: -50, yPercent: -50, opacity: 0 });
    svgBox(g, '<path d="M ' + (r * 0.72) + ' ' + (r * 0.72) + ' L ' + (r * 1.45) + ' ' + (r * 1.45) + '" stroke="' + C.ink + '" stroke-width="' + (r * 0.3) + '" stroke-linecap="round"/>' +
      '<circle r="' + r + '" fill="none" stroke="' + C.ink + '" stroke-width="' + (r * 0.17) + '"/>', (-r - 14) + " " + (-r - 14) + " " + (2 * r + 28 + r) + " " + (2 * r + 28 + r), 2 * r + 28 + r, 2 * r + 28 + r, 0, 0);
    S.init(glass, { opacity: 0 });
    const H2 = handle(S, g, { wrap: w, q, glass });
    H2.find = (f) => { S.set(glass, f - 4, { opacity: 1 }); arrive(S, q, f, "oversize", { dur: 8, from: 1.5 }); return H2; };
    return H2;
  });

  // Map pin with its flag chip: tip ON (x, y); .in(f) drops with a settle.
  reg("cPin", function (S, o) {
    const w = mk("div", "bb-abs", S.world, { left: px(o.x), top: px(o.y), zIndex: "12" });
    const h = o.h || 150;
    svgBox(w, '<path d="M 0 0 C -10 -28 -48 -58 -48 -96 A 48 48 0 1 1 48 -96 C 48 -58 10 -28 0 0 Z" fill="' + C.ink + '"/><circle cy="-96" r="18" fill="#FFFFFF"/>',
      "-52 -150 104 152", 104 * h / 150, 152 * h / 150, -52 * h / 150, -150 * h / 150);
    const chip = S.chip({ text: o.text, kind: "ink", size: o.size || 56, parent: w, x: o.chipDx, y: o.chipDy });
    chip.el.style.zIndex = "2";
    return handle(S, w, { chip });
  });


  // ---------------------------------------------------------------- card extras (S10)
  // Four small place marks on the takeaway card: a short order line with a node under each picture.
  reg("cMarks", function (S, o) {
    const el = o.parent, y = o.y, w = o.w || 180, h = Math.round(w * 220 / 300), ps = o.sign || 44;
    const ls = svgBox(el, '<path d="M ' + o.x0 + " " + y + " H 1960" + '" stroke="' + C.order + '" stroke-width="20" fill="none" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100"/>', "0 0 1920 1080", 1920, 1080, 0, 0);
    ls.setAttribute("data-layout-allow-overflow", "");
    const path = ls.querySelector("path");
    const items = o.kinds.map((k, i) => {
      const x = o.xs[i];
      const ns = svgBox(el, '<circle r="18" fill="' + C.ink + '" stroke="#FFFFFF" stroke-width="8"/>', "-30 -30 60 60", 60, 60, x - 30, y - 30);
      const dot = ns.querySelector("circle");
      const pic = mk("div", "bb-pic", el, { left: px(x - w / 2), top: px(y - 34 - h), width: px(w), height: px(h) });
      svgBox(pic, B.pic(k), "0 0 300 220", w - 6, h - 6, 0, 0);
      const pb = mk("div", "bb-abs", el, { left: px(x), top: px(y + 30) });
      const plate = B.plateEl(pb, o.names[i], ps, "order"); plate.style.position = "relative";
      S.init(pb, { xPercent: -50 });
      S.init([ns, pic, pb], { opacity: 0 });
      return { ns, dot, pic, pb };
    });
    const M2 = {
      line: (f0, f1) => { S.tween(path, f0, f1, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "sine.inOut"); return M2; },
      pop: (i, f) => { arrive(S, items[i].ns, f, "pop", { dur: 8 }); arrive(S, items[i].pic, f + 3, "maskUp", { dur: 10 }); return M2; },
      name: (i, f) => { arrive(S, items[i].pb, f, "flip", { dur: 9 }); return M2; },
      // lit: the node fills tangerine and the picture takes a tangerine frame, with a small lift; unlit on f1
      light: (i, f0, f1) => {
        const it = items[i];
        S.set(it.dot, f0, { attr: { fill: C.order } }); S.set(it.pic, f0, { borderColor: C.order });
        S.tween(it.pic, f0, f0 + 8, { y: 0 }, { y: -10 }, "back.out(2)");
        if (f1 != null) { S.set(it.dot, f1, { attr: { fill: C.ink } }); S.set(it.pic, f1, { borderColor: C.ink }); S.tween(it.pic, f1, f1 + 6, { y: -10 }, { y: 0 }, "power2.inOut"); }
        return M2;
      },
    };
    return M2;
  });
  // Yellow highlight on takeaway tiles a..b of row r: each tile itself flaps over to yellow with ink
  // type on f0 (the spoken words) and back to grey on f1 — no overlay, so nothing sits on the text.
  const flapTo = (S, t, sp, f, bg, fg) => {
    S.tween(t, f - 6, f - 3, { rotationX: 0, transformPerspective: 600, transformOrigin: "50% 50%" }, { rotationX: -90 }, "power1.in");
    S.set(t, f - 3, { backgroundColor: bg }); S.set(sp, f - 3, { color: fg });
    S.tween(t, f - 3, f, { rotationX: 90 }, { rotationX: 0 }, "back.out(1.8)");
  };
  reg("cHi", function (S, card, r, a, b, f0, f1) {
    for (let j = a; j <= b; j++) {
      const t = card.rows[r][j], sp = t.querySelector("span");
      flapTo(S, t, sp, f0 + Math.round((j - a) * 1.4), C.yellow, C.ink);
      if (f1 != null) flapTo(S, t, sp, f1 + (j - a), B.FLAP.n.bg, C.white);
    }
  });
  // Spread the takeaway rows evenly from their first row down to yEnd (the library caps the row gap at 64 px).
  reg("cSpread", function (S, card, yEnd) {
    const n = card.rows.length, top0 = parseFloat(card.rows[0][0].style.top), th = card.th;
    const gap = (yEnd - top0 - n * th) / Math.max(1, n - 1);
    card.rows.forEach((row, i) => { const y = top0 + i * (th + gap); row.forEach((t) => { t.style.top = px(y); }); });
  });
  // A card's order line laid under 小單's feet (screen px; the line runs x0 → 1960): until fStop it
  // reaches 小單's x, then runs on to the right edge by fEnd.
  reg("cLay", function (S, line, dan, fStop, fEnd, o) {
    o = o || {};
    const path = line.el.querySelector("path"), x0 = -40, W = 2000;
    const off = (x) => Math.max(0, Math.min(100, 100 - (100 * (x - x0)) / W));
    S.each((f) => {
      let x;
      if (f < (o.from || 0)) x = x0;
      else if (f <= fStop) x = dan.pos(f).x + 24;
      else x = lerp(dan.pos(fStop).x + 24, 1960, EASE.out2(clamp01((f - fStop) / Math.max(1, fEnd - fStop))));
      path.setAttribute("stroke-dashoffset", off(x).toFixed(3));
    });
  });

  // Camera keyframes emitted by build.py (the same lists its framing audit walks).
  reg("cCams", function (S, list) {
    list.forEach((c) => {
      if (c[0] === "cut") S.cam.cut(c[1], c[2]);
      else if (c[0] === "move") S.cam.move(c[1], c[2], c[3], { ease: c[4] || "inOut2", blur: !!c[5] });
      else if (c[0] === "punch") S.cam.punch(c[1], { z: c[2], dur: c[3] });
    });
  });
  // A notification banner over the phone screen, larger than the phone kit's (read at whole-map scale).
  reg("cBanner", function (S, o) {
    const w = mk("div", "bb-abs", S.world, { left: px(o.x), top: px(o.y), width: px(o.w), height: px(o.h), zIndex: "8", background: C.white, border: "5px solid " + C.ink, borderRadius: "26px", overflow: "hidden" });
    svgBox(w, B.glyphSvg("bell"), "-32 -32 64 64", o.h * 0.62, o.h * 0.62, o.h * 0.22, o.h * 0.17);
    const t = mk("div", "bb-text", w, { left: px(o.h * 0.98), top: px((o.h - 10 - o.size) / 2), fontSize: px(o.size), fontWeight: "700", color: C.ink });
    t.textContent = o.text;
    return handle(S, w);
  });
  // The replay counter on the board, set by cut (no flap): four tiles drawn over the board's own tiles show
  // 0.0秒 from f0, step to the next 0.5 s on each frame in o.steps, and turn yellow with ink type at o.three;
  // gone at f1 (the board underneath already reads 3.0秒 in yellow, and flaps back to idle from there).
  reg("cCounter", function (S, board, o) {
    const plate = board.el.querySelector(".bd-plate"), g = Math.round(board.th / 1.72);
    const tiles = [0, 1, 2, 3, 4].map((c) => {   // 3 · . · 0 · (space) · 秒
      const t = board.tiles[c].el;
      const d = mk("div", "bb-tile", plate, { left: t.style.left, top: t.style.top, width: t.style.width, height: t.style.height,
        background: B.FLAP.n.bg, borderRadius: px(g * 0.1), zIndex: "500", overflow: "hidden", opacity: "0" });
      mk("i", "hinge", d, { top: px(board.th / 2 - 1), width: t.style.width, zIndex: "0" });
      return d;
    });
    const glyph = (d, ch) => {
      const sp = mk("span", "", d, { position: "absolute", left: "0px", top: "0px", width: d.style.width, height: d.style.height,
        lineHeight: d.style.height, textAlign: "center", fontSize: px(g), fontWeight: "900", color: "#FFFFFF", zIndex: "1" });
      sp.textContent = ch;
      return sp;
    };
    const units = ["0", "1", "2", "3"].map((ch) => glyph(tiles[0], ch));
    const dot = glyph(tiles[1], ".");
    const tenths = ["0", "5"].map((ch) => glyph(tiles[2], ch));
    const sec = glyph(tiles[4], "秒");
    const all = units.concat(tenths, [dot, sec]);
    S.each((f) => {
      const on = f >= o.f0 && f < o.f1;
      tiles.forEach((d) => { d.style.opacity = on ? "1" : "0"; });
      if (!on) return;
      let k = 0;
      o.steps.forEach((sf) => { if (f >= sf) k++; });
      const u = Math.floor(k / 2), t = k % 2;   // one step = 0.5 s
      units.forEach((sp, i) => { sp.style.opacity = i === u ? "1" : "0"; });
      tenths.forEach((sp, i) => { sp.style.opacity = i === t ? "1" : "0"; });
      const hl = f >= o.three;
      tiles.forEach((d) => { d.style.background = hl ? C.yellow : B.FLAP.n.bg; });
      all.forEach((sp) => { sp.style.color = hl ? C.ink : "#FFFFFF"; });
    });
  });
  // Pile sway: dans standing on a picture that rotates about a pivot (world px) by pose.at(f).r.
  // Registered after the dans, so it runs after their own renderers and adds the turn on top.
  reg("cSway", function (S, list, pivot, pose, o) {
    o = o || {};
    S.each((f) => {
      const v = pose.at(f), r = v.r, rad = (r * Math.PI) / 180, c = Math.cos(rad), s = Math.sin(rad);
      const sink = o.sink ? (1 - v.sy) * o.sink : 0;
      list.forEach((it) => {
        if (f < it.from || it.dan.el.style.opacity === "0") return;
        if (!it.pile) { /* queued on the line: only the squash of the crowd, no turn */ return; }
        const p = it.dan.pos(f), vx = p.x - pivot.x, vy = p.y + (it.pile ? sink : 0) - pivot.y;
        const dx = (vx * c - vy * s - vx) * S.now.z, dy = (vx * s + vy * c - vy + (it.pile ? sink : 0)) * S.now.z;
        it.dan.el.style.transform = "translate(" + dx.toFixed(2) + "px," + dy.toFixed(2) + "px) " + it.dan.el.style.transform + " rotate(" + r.toFixed(3) + "deg)";
      });
    });
  });
})();
