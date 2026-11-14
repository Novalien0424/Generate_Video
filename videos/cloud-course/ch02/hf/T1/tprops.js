/* tprops.js — scene props for the unit 2 研發術語 cutaways (ch02 T1 = S04T, ch02 T2 = S07T).
   Scene-specific drawing only (never in shared/): the unit's service stations, the service window, the rule
   card, the monolith block, the address strip and verb chips, the JSON slip, riders on lines, the dispatcher
   switch, the loudspeaker / envelope / device pictures and the Lambda worker. Same contract as the library:
   every visual is a pure function of scene-local frames; one frame = where the move is complete; nothing fades
   up and nothing grows from 0. The look follows ch02 groups A–C (B's stage.py K.svc / K.booth / K.card). */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, mk = B.mk, sv = B.sv, px = B.px, clamp01 = B.clamp01, lerp = B.lerp;
  const TK = (window.TK = {});
  const PH = 220 / 300;
  const INK = C.ink;
  const st3 = 'stroke="' + INK + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';

  // ---------------------------------------------------------------- a service station (S03/S04 family)
  // TK.svc(S, {kind, x, y, line, pw, name, sign, layout: "up" | "row", store, hidden, z, parent})
  // "up": picture above the node, plate on a post below (store under the plate, or under the node without one)
  // "row": node, picture to its right, plate right of the picture (the services column of S04T)
  // .pop(f) .show(f) .light(f) (node fills, bounce) .beat(f) (picture bounce) .xn(f, n) (×N on the plate)
  TK.svc = function (S, o) {
    const x = o.x, y = o.y, pw = o.pw || 170, ph = Math.round(pw * PH), r = 24, size = o.sign || 48, lc = B.col(o.line || "order");
    const row = o.layout === "row";
    const wrap = mk("div", "bb-abs", S.parent(o), { zIndex: String(o.z == null ? 5 : o.z) });
    const pr = row ? { x: x + r + 14, y: y - ph / 2 } : { x: x - pw / 2, y: y - r - 34 - ph };
    const pic = mk("div", "bb-pic", wrap, { left: px(pr.x), top: px(pr.y), width: px(pw), height: px(ph) });
    B.svgBox(pic, o.svg || B.pic(o.kind), "0 0 300 220", pw - 6, ph - 6, 0, 0);
    const ns = sv("svg", { class: "bb-svg", width: 2 * r + 24, height: 2 * r + 24, viewBox: -(r + 12) + " " + -(r + 12) + " " + (2 * r + 24) + " " + (2 * r + 24) }, wrap);
    ns.style.left = px(x - r - 12); ns.style.top = px(y - r - 12); ns.style.zIndex = "3";
    const node = sv("circle", { r: r, fill: "#FFFFFF", stroke: lc, "stroke-width": 8 }, ns);
    const parts = [ns, pic];
    let pb = null, plate = null, post = null;
    if (o.name) {
      if (row) pb = mk("div", "bb-abs", wrap, { left: px(pr.x + pw + 18), top: px(y - size * 0.75) });
      else {
        post = mk("i", "bb-post", wrap, { left: px(x - 1.5), top: px(y + r), height: "30px" });
        pb = mk("div", "bb-abs", wrap, { left: px(x - 8), top: px(y + r + 30) });
        parts.push(post);
      }
      plate = B.plateEl(pb, o.name, size, o.band || o.line || "order");
      plate.style.position = "relative";
      S.init(pb, { transformOrigin: "50% 0%" });
      parts.push(pb);
    }
    if (o.node === false) ns.style.display = "none";
    if (o.store) {
      const sw = o.storeW || 80, sh = Math.round(sw * PH), top = pb ? null : y + r;
      const host = pb || wrap;
      const cn = mk("i", "bb-abs", host, pb ? { left: "50%", top: "100%", width: "3px", height: "18px", marginLeft: "-1.5px", background: INK } : { left: px(x - 1.5), top: px(top), width: "3px", height: "24px", background: INK });
      const box = mk("div", "bb-pic", host, pb ? { left: "50%", top: "calc(100% + 18px)", width: px(sw), height: px(sh), borderRadius: "12px" } : { left: px(x - sw / 2), top: px(top + 24), width: px(sw), height: px(sh), borderRadius: "12px" });
      if (pb) S.init(box, { xPercent: -50 });
      B.svgBox(box, B.pic("ledger"), "0 0 300 220", sw - 6, sh - 6, 0, 0);
      if (!pb) parts.push(cn, box);
    }
    const H = B.handle(S, wrap, { pic, ns, node, pb, plate, post, x, y, r, pw, ph, pr, size });
    if (o.hidden) S.init(parts, { opacity: 0 });
    H.pop = function (f) {
      B.arrive(S, ns, f, "pop", { dur: 8 });
      B.arrive(S, pic, f + 4, "maskUp", { dur: 12 });
      if (post) S.set(post, f + 2, { opacity: 1 });
      if (pb) B.arrive(S, pb, f + 9, "flip", { dur: 9 });
      if (o.store && !pb) parts.slice(-2).forEach(function (e) { B.arrive(S, e, f + 8, "maskDown", { dur: 8 }); });
      return H;
    };
    H.show = function (f) { S.set(parts, f, { opacity: 1 }); return H; };
    H.light = function (f, d) {
      S.set(node, f, { attr: { fill: lc } });
      S.tween(ns, f, f + 10, { scale: 1.35 }, { scale: 1 }, "back.out(2)");
      if (d) S.set(node, f + d, { attr: { fill: "#FFFFFF" } });
      return H;
    };
    H.beat = function (f, s) {
      S.tween(pic, f - 4, f, { scale: 1, y: 0 }, { scale: s || 1.06, y: -6 }, "power2.out");
      S.tween(pic, f, f + 9, { scale: s || 1.06, y: -6 }, { scale: 1, y: 0 }, "back.out(2)");
      return H;
    };
    H.xn = function (f, n) {
      const xn = mk("span", "bb-xn", plate); xn.textContent = "×" + n;
      S.init(xn, { opacity: 0 }); S.set(xn, f, { opacity: 1 });
      return H;
    };
    return H;
  };

  // ---------------------------------------------------------------- the service window (B's K.booth, scalable)
  // TK.booth(S, {x (left edge), base (line y), s: 1, plate: "API" | null, open, clock, hand0, z, parent})
  // facade 220 × 248 (× s) standing on the line; roller shutter; plate on top; waiting clock on its top-left
  // .open(f, d) .plateIn(f) .clockIn(f) .hand(f0, f1, s0, s1, ease) (seconds, 10 s per turn) .clockBeat(f)
  TK.booth = function (S, o) {
    const s = o.s || 1, w = 220, top = o.base - 248 * s - 12 * s;
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(top), width: px(w), height: "248px", zIndex: String(o.z == null ? 6 : o.z) });
    S.init(wrap, { scale: s, transformOrigin: "0px 0px" });
    const H = B.handle(S, wrap, { x: o.x, base: o.base, top: top, w: w * s, h: 260 * s, s: s });
    B.svgBox(wrap, '<rect x="1.5" y="1.5" width="217" height="245" rx="14" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' +
      '<rect x="40" y="60" width="140" height="150" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' +
      '<rect x="41.5" y="168" width="137" height="40.5" fill="#C9A27E"/><path d="M41.5 168 H178.5" stroke="#111827" stroke-width="3"/>' +
      '<path d="M62 168 L66 132 H84 L88 168 Z M134 168 L137 140 H153 L156 168 Z" fill="#FFFFFF" stroke="#111827" stroke-width="3" stroke-linejoin="round"/>' +
      '<rect x="14" y="210" width="192" height="14" rx="4" fill="#C9A27E" stroke="#111827" stroke-width="3"/>' +
      '<path d="M30 236 H190" stroke="#E5E7EB" stroke-width="6" stroke-linecap="round"/>', "0 0 220 248", 220, 248, 0, 0);
    const clip = mk("div", "bb-abs", wrap, { left: "41.5px", top: "61.5px", width: "137px", height: "147px", overflow: "hidden" });
    const sh = mk("div", "bb-abs", clip, { left: "0px", top: "0px", width: "137px", height: "147px", background: "#FFFFFF" });
    B.svgBox(sh, '<path d="M0 21 H137 M0 42 H137 M0 63 H137 M0 84 H137 M0 105 H137 M0 126 H137" stroke="#111827" stroke-width="3"/><rect x="48" y="132" width="41" height="9" rx="4" fill="#111827"/>', "0 0 137 147", 137, 147, 0, 0);
    mk("div", "bb-abs", wrap, { left: "30px", top: "40px", width: "160px", height: "21px", background: INK, borderRadius: "6px" });
    H.shutter = sh;
    if (o.open) S.init(sh, { yPercent: -100 });
    H.open = function (f, d) { d = d || 16; S.tween(sh, f - d, f, { yPercent: 0 }, { yPercent: -100 }, "power2.inOut"); return H; };
    H.close = function (f, d) { d = d || 9; S.tween(sh, f - d, f, { yPercent: -100 }, { yPercent: 0 }, "power3.in"); return H; };
    if (o.plate) {
      const pbx = mk("div", "bb-abs", wrap, { left: px(w / 2), top: "-84px" });
      const pl = B.plateEl(pbx, o.plate, 56, "order"); pl.style.position = "relative";
      S.init(pbx, { xPercent: -50, opacity: o.plateOn ? 1 : 0 });
      H.plate = pbx;
      H.plateIn = function (f) { B.arrive(S, pbx, f, "flip", { dur: 9 }); return H; };
    }
    if (o.clock) {
      const cx = -34, cy = -30;
      let ticks = "";
      for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, r0 = i % 5 ? 36 : 29; ticks += '<path d="M' + (Math.sin(a) * r0).toFixed(1) + " " + (-Math.cos(a) * r0).toFixed(1) + " L" + (Math.sin(a) * 41).toFixed(1) + " " + (-Math.cos(a) * 41).toFixed(1) + '" stroke="#111827" stroke-width="' + (i % 5 ? 3 : 5) + '" stroke-linecap="round"/>'; }
      const ck = B.svgBox(wrap, '<rect x="-8" y="-58" width="16" height="12" rx="3" fill="#111827"/><circle r="46" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' + ticks +
        '<path class="k-hand" d="M0 6 V-33" stroke="#111827" stroke-width="6" stroke-linecap="round"/><circle r="6" fill="#FFD100" stroke="#111827" stroke-width="3"/>', "-60 -60 120 120", 120, 120, cx - 60, cy - 60);
      ck.style.zIndex = "2";
      const hand = ck.querySelector(".k-hand");
      S.init(ck, { transformOrigin: "60px 60px" });
      H.clock = ck;
      H.clockBeat = function (f) { S.tween(ck, f - 3, f, { scale: 1 }, { scale: 1.12 }, "power2.out"); S.tween(ck, f, f + 8, { scale: 1.12 }, { scale: 1 }, "back.out(2)"); return H; };
      const segs = [];
      H.hand = function (f0, f1, s0, s1, e) { segs.push([f0, f1, s0, s1, e || "none"]); segs.sort(function (a, b) { return a[0] - b[0]; }); return H; };
      S.each(function (f) {
        let v = o.hand0 || 0;
        for (const g of segs) { if (f < g[0]) break; v = f >= g[1] ? g[3] : lerp(g[2], g[3], B.ease(g[4])((f - g[0]) / Math.max(1, g[1] - g[0]))); }
        hand.setAttribute("transform", "rotate(" + (v * 36).toFixed(2) + ")");
      });
    }
    return H;
  };

  // ---------------------------------------------------------------- the rule card on its post (B's K.card, empty)
  // TK.card(S, {x, y, w, h, post, z, parent}) → .in(f) (post rises, card flips up) · .card (put content in it)
  TK.card = function (S, o) {
    const w = o.w, h = o.h;
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 6 : o.z) });
    const post = mk("i", "bb-abs", wrap, { left: px(w / 2 - 5), top: px(h - 6), width: "10px", height: px(o.post + 6), background: INK, borderRadius: "3px" });
    const card = mk("div", "bb-abs", wrap, { left: "0px", top: "0px", width: px(w), height: px(h), background: "#FFFFFF", border: "3px solid " + INK, borderRadius: "14px" });
    [16, w - 26].forEach(function (cx) { mk("i", "bb-abs", card, { left: px(cx), top: "10px", width: "10px", height: "10px", borderRadius: "5px", background: INK }); });
    const size = o.size || 30;
    (o.lines || []).forEach(function (t, i) { // S04's rule lines (first three characters in Black), as posted there
      const l = mk("div", "bb-abs", card, { left: "22px", top: px(36 + i * size * 1.7), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: INK });
      Array.from(t).forEach(function (ch, j) { const sp = mk("span", "", l); sp.textContent = ch; if (j < 3) sp.style.fontWeight = "900"; });
    });
    const H = B.handle(S, wrap, { card: card, post: post });
    S.init([post, card], { opacity: 0 });
    H.in = function (f) { B.arrive(S, post, f - 5, "maskUp", { dur: 7 }); B.arrive(S, card, f, "flipUp", { dur: 10 }); return H; };
    return H;
  };

  // ---------------------------------------------------------------- the monolith (S02's one block, small)
  // TK.block(S, {x, y, w, h, kinds, z, parent}) → .pulse(f) · .bays
  TK.block = function (S, o) {
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(o.w), height: px(o.h), zIndex: String(o.z == null ? 5 : o.z) });
    mk("div", "bb-panel", wrap, { left: "0px", top: "0px", width: px(o.w), height: px(o.h) });
    const pad = 14, gap = 10, n = (o.kinds || []).length, bw = (o.w - 8 - 2 * pad - (n - 1) * gap) / n, bh = o.h - 8 - 2 * pad;
    const bays = o.kinds.map(function (k, i) {
      const b = mk("div", "bb-pic", wrap, { left: px(4 + pad + i * (bw + gap)), top: px(4 + pad), width: px(bw), height: px(bh), borderRadius: "14px" });
      const iw = bw - 16, ih = iw * PH;
      B.svgBox(b, B.pic(k), "0 0 300 220", iw, ih, 5, bh - 6 - ih - 10);
      return b;
    });
    S.init(wrap, { transformOrigin: "50% 100%" });
    return B.handle(S, wrap, { bays: bays });
  };

  // ---------------------------------------------------------------- the address strip and the verb chips
  // TK.strip(S, {x, y, text: ["/orders/", "A-12"], size, z, parent}) → .unroll(f) (unrolls from the left, ON f)
  //   .under(f) (a tangerine underline draws under the last part, ON f) · .w .h
  TK.strip = function (S, o) {
    const size = o.size || 44, padX = Math.round(size * 0.55), padY = Math.round(size * 0.32);
    const parts = o.text || ["/orders/", "A-12"];
    const tw = parts.reduce(function (a, t) { return a + B.textW(t, size, 900, 0.02); }, 0);
    const w = tw + 2 * padX + 6, h = size + 2 * padY + 6;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), background: "#FFFFFF", border: "3px solid " + INK, borderRadius: "10px", zIndex: String(o.z == null ? 8 : o.z) });
    let x = padX;
    const spans = parts.map(function (t) {
      const s = mk("div", "bb-abs", el, { left: px(x), top: px(padY - 0.04 * size), fontSize: px(size), fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", letterSpacing: "0.02em", color: INK });
      s.textContent = t; const sw = B.textW(t, size, 900, 0.02); s._x = x; s._w = sw; x += sw;
      return s;
    });
    const last = spans[spans.length - 1];
    const ul = mk("i", "bb-abs", el, { left: px(last._x - 2), top: px(padY + size + 2), width: px(last._w + 4), height: "7px", borderRadius: "4px", background: C.order });
    S.init(ul, { opacity: 0 });
    const H = B.handle(S, el, { w: w, h: h, spans: spans });
    H.unroll = function (f) { B.arrive(S, el, f, "mask", { dur: 14 }); return H; };
    H.under = function (f) { B.arrive(S, ul, f, "mask", { dur: 7 }); return H; };
    return H;
  };
  // TK.verb(S, {x, y, en: "GET", zh: "查", size, z, parent}) an outline chip: English verb (Black) + Chinese (Bold)
  //   .pop(f) · .back(f) (steps back: drops and flips away, gone ON f) · .slide(f0, f1, dx) · .trim(f) (the
  //   Chinese half folds away so the chip reads the verb only, ON f) · .w (full) .wEn (verb only)
  TK.verb = function (S, o) {
    const size = o.size || 40, pX = size * 0.6, pY = size * 0.32, g = size * 0.32;
    const we = B.textW(o.en, size, 900, 0.02), wz = B.textW(o.zh, size, 700, 0);
    const w = pX + we + g + wz + pX + 6, wEn = pX + we + pX + 6, h = size + 2 * pY + 6;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), background: "#FFFFFF", border: "3px solid " + INK, borderRadius: "999px", overflow: "hidden", zIndex: String(o.z == null ? 9 : o.z) });
    const a = mk("div", "bb-abs", el, { left: px(pX), top: px(pY - 0.04 * size), fontSize: px(size), fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", letterSpacing: "0.02em", color: INK });
    a.textContent = o.en;
    const b = mk("div", "bb-abs", el, { left: px(pX + we + g), top: px(pY - 0.04 * size), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: INK });
    b.textContent = o.zh;
    S.init(el, { opacity: 0 });
    const H = B.handle(S, el, { w: w, wEn: wEn, h: h, zhEl: b });
    H.pop = function (f) { B.arrive(S, el, f, "pop", { dur: 8, from: 1.35 }); return H; };
    H.back = function (f) {
      S.tween(el, f - 9, f - 3, { y: 0 }, { y: 26 }, "power2.out");
      S.tween(el, f - 5, f, { rotationX: 0, transformPerspective: 700, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in");
      S.set(el, f, { opacity: 0 });
      return H;
    };
    H.slide = function (f0, f1, dx) { S.tween(el, f0, f1, { x: 0 }, { x: dx }, "power3.inOut"); return H; };
    H.trim = function (f) {
      S.tween(b, f - 6, f - 2, { rotationX: 0, transformPerspective: 600, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in");
      S.set(b, f - 2, { opacity: 0 });
      S.tween(el, f - 5, f, { width: w }, { width: wEn }, "power3.inOut");
      return H;
    };
    return H;
  };

  // ---------------------------------------------------------------- the JSON slip (a returned paper on a post)
  // TK.slip(S, {x, y, w, h, rows: [[key, value], …], size, post, z, parent}) → .emerge(f0, f1, {x, y, s}) (out of
  //   the window: from that point and scale to its place, ON f1) · .type(i, f0, f1) (row i typed, last char ON f1;
  //   its grey placeholder line goes as the row starts) · .tick(i, f) (a tangerine mark beside row i) · .rowY(i)
  TK.slip = function (S, o) {
    const w = o.w, h = o.h, size = o.size || 22, cap = Math.round(h * 0.14), rowH = Math.round(size * 1.62), padX = Math.round(size * 1.6);
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 8 : o.z) });
    let post = null;
    if (o.post) { post = mk("i", "bb-abs", wrap, { left: px(w / 2 - 5), top: px(h - 10), width: "10px", height: px(o.post + 10), background: INK, borderRadius: "3px" }); S.init(post, { opacity: 0 }); }
    const paper = mk("div", "bb-abs", wrap, { left: "0px", top: "0px", width: px(w), height: px(h) });
    // the slip: white paper, tangerine cap, torn bottom edge (小單's family, no face)
    const n = 10, tooth = w / n;
    let d = "M3 " + (cap + 12) + " Q3 3 15 3 L" + (w - 15) + " 3 Q" + (w - 3) + " 3 " + (w - 3) + " 15 L" + (w - 3) + " " + (h - 12);
    for (let i = n; i > 0; i--) d += " L" + ((i - 0.5) * tooth).toFixed(1) + " " + (h - 3) + " L" + ((i - 1) * tooth).toFixed(1) + " " + (h - 12);
    d += " Z";
    B.svgBox(paper, '<path d="' + d + '" fill="#FFFFFF" ' + st3 + '/>' +
      '<path d="M3 15 Q3 3 15 3 L' + (w - 15) + " 3 Q" + (w - 3) + " 3 " + (w - 3) + " 15 L" + (w - 3) + " " + cap + " L3 " + cap + ' Z" fill="' + C.order + '" ' + st3 + "/>", "0 0 " + w + " " + h, w, h, 0, 0);
    const y0 = cap + Math.round(size * 1.0);
    const rows = (o.rows || []).map(function (r, i) {
      const y = y0 + i * rowH;
      const ph = mk("i", "bb-abs", paper, { left: px(padX), top: px(y + size * 0.36), width: px((w - 2 * padX) * (i === 2 ? 0.55 : 0.85)), height: "6px", borderRadius: "3px", background: C.ink2 });
      const line = mk("div", "bb-abs", paper, { left: px(padX), top: px(y - 0.04 * size), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: INK });
      const chars = [];
      const add = function (t, bold) { Array.from(t).forEach(function (ch) { const s = mk("span", "", line); s.textContent = ch; if (bold) s.style.fontWeight = "900"; if (ch === " ") s.style.whiteSpace = "pre"; chars.push(s); }); };
      add(r[0], true); add(r[1], false);
      S.init(chars, { opacity: 0 });
      const tk = mk("i", "bb-abs", paper, { left: px(padX - size * 0.9), top: px(y + size * 0.2), width: px(size * 0.5), height: px(size * 0.5), borderRadius: "50%", background: C.order });
      S.init(tk, { opacity: 0 });
      return { ph: ph, chars: chars, tk: tk, y: y };
    });
    const H = B.handle(S, wrap, { paper: paper, post: post, w: w, h: h, rows: rows });
    H.rowY = function (i) { return o.y + rows[i].y; };
    S.init(wrap, { opacity: 0 });
    H.emerge = function (f0, f1, from) {
      S.set(wrap, f0, { opacity: 1 });
      S.tween(paper, f0, f1, { x: from.x - o.x, y: from.y - o.y, scale: from.s, transformOrigin: "0px 0px" }, { x: 0, y: 0, scale: 1 }, "expo.out");
      if (post) B.arrive(S, post, f1 + 6, "maskDown", { dur: 8 });
      return H;
    };
    H.type = function (i, f0, f1) {
      const R = rows[i];
      S.set(R.ph, f0, { opacity: 0 });
      R.chars.forEach(function (s, j) { S.set(s, Math.round(lerp(f0, f1, j / Math.max(1, R.chars.length - 1))), { opacity: 1 }); });
      return H;
    };
    H.tick = function (i, f) { B.arrive(S, rows[i].tk, f, "pop", { dur: 6, from: 1.6 }); return H; };
    return H;
  };

  // ---------------------------------------------------------------- riders: a glyph that travels on line handles
  // TK.rider(S, {svg, vb, size, lift, z, parent}) → .leg(line, f0, f1, s0, s1, ease) .on(f) .off(f) .pos(f)
  //   lift = share of the glyph above the line point (0.5 = centred on it, 1 = standing on it)
  TK.rider = function (S, o) {
    const size = o.size || 64, lift = o.lift == null ? 0.5 : o.lift;
    const el = mk("div", "bb-abs", S.parent(o), { width: px(size), height: px(size), zIndex: String(o.z == null ? 7 : o.z) });
    B.svgBox(el, o.svg, o.vb || "-32 -32 64 64", size, size, 0, 0);
    const legs = [], vis = [[-1e9, 0]];
    const R = { el: el, legs: legs, size: size };
    R.leg = function (line, f0, f1, s0, s1, e) { legs.push({ line: line, f0: f0, f1: f1, s0: s0, s1: s1, e: e || "trap" }); legs.sort(function (a, b) { return a.f0 - b.f0; }); return R; };
    R.on = function (f) { vis.push([f, 1]); vis.sort(function (a, b) { return a[0] - b[0]; }); return R; };
    R.off = function (f) { vis.push([f, 0]); vis.sort(function (a, b) { return a[0] - b[0]; }); return R; };
    R.pos = function (f) {
      if (!legs.length) return null;
      let p = legs[0].line.at(legs[0].s0);
      for (const L of legs) {
        if (f < L.f0) break;
        const u = clamp01((f - L.f0) / Math.max(1e-6, L.f1 - L.f0));
        p = L.line.at(lerp(L.s0, L.s1, B.ease(L.e)(u)));
      }
      return p;
    };
    S.each(function (f) {
      let v = 0; for (const e of vis) if (f >= e[0]) v = e[1];
      el.style.opacity = v ? "1" : "0";
      if (!v) return;
      const p = R.pos(f); if (!p) return;
      el.style.transform = "translate(" + (p.x - size / 2).toFixed(1) + "px," + (p.y - size * lift).toFixed(1) + "px)";
    });
    return R;
  };
  // glyphs for riders (viewBox -32 -32 64 64 unless noted)
  TK.G = {
    parcel: B.glyphSvg("parcel"),
    note: '<g stroke="#111827" stroke-width="3" stroke-linejoin="round"><rect x="-24" y="-24" width="48" height="52" rx="5" fill="#FFFFFF"/><path d="M-24 -19 Q-24 -24 -19 -24 H19 Q24 -24 24 -19 V-12 H-24 Z" fill="#00A651"/><path d="M-14 2 H14 M-14 14 H6" fill="none"/></g>',
    // a small order slip (小單's shape without a face), for slips dealt by the dispatcher
    slip: '<g transform="scale(0.36) translate(0 87)"><path d="' + B.SLIP + '" fill="#FFFFFF" stroke="#111827" stroke-width="8" stroke-linejoin="round"/><path d="' + B.CAP + '" fill="#FF6B3D" stroke="#111827" stroke-width="8" stroke-linejoin="round"/><path d="M-30 -96 H30 M-30 -72 H10" stroke="#4B5563" stroke-width="9" stroke-linecap="round"/></g>',
    dot: '<circle r="13" fill="#00A651" stroke="#111827" stroke-width="3"/>',
    cup: B.glyphSvg("cup"),
  };

  // ---------------------------------------------------------------- the dispatcher: a railway switch on the line
  // TK.sw(S, {x, y, r: 40, z, parent}) → .pop(f) .point(f, deg, d) (the arm turns to deg, ON f) .beat(f)
  TK.sw = function (S, o) {
    const r = o.r || 40;
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x - r - 30), top: px(o.y - r - 30), width: px(2 * r + 60), height: px(2 * r + 60), zIndex: String(o.z == null ? 6 : o.z) });
    const s = B.svgBox(wrap, '<circle r="' + r + '" fill="#FFFFFF" stroke="#111827" stroke-width="10"/><circle r="' + (r - 14) + '" fill="#C9A27E" stroke="#111827" stroke-width="3"/>' +
      '<g class="sw-arm"><path d="M-6 0 H' + (r + 18) + '" stroke="#111827" stroke-width="9" stroke-linecap="round"/><path d="M' + (r + 4) + " -12 L" + (r + 22) + " 0 L" + (r + 4) + ' 12" fill="none" stroke="#111827" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g><circle r="7" fill="#111827"/>',
      -(r + 30) + " " + -(r + 30) + " " + (2 * r + 60) + " " + (2 * r + 60), 2 * r + 60, 2 * r + 60, 0, 0);
    const arm = s.querySelector(".sw-arm");
    const turns = [[-1e9, o.deg || 0, 0]];
    S.each(function (f) {
      let a = turns[0][1];
      for (let i = 1; i < turns.length; i++) { const t = turns[i]; if (f < t[0] - t[2]) break; a = lerp(turns[i - 1][1], t[1], B.EASE.back(clamp01((f - (t[0] - t[2])) / Math.max(1, t[2])))); }
      arm.setAttribute("transform", "rotate(" + a.toFixed(2) + ")");
    });
    S.init(wrap, { opacity: 0 });
    const H = B.handle(S, wrap, { r: r });
    H.pop = function (f) { B.arrive(S, wrap, f, "pop", { dur: 8 }); return H; };
    H.point = function (f, deg, d) { turns.push([f, deg, d || 5]); turns.sort(function (a, b) { return a[0] - b[0]; }); for (let i = 1; i < turns.length; i++) turns[i][1] = turns[i][1]; return H; };
    return H;
  };

  // ---------------------------------------------------------------- pictures for S07T (300 × 220, 3 px ink, flat fills)
  TK.PIC = {
    // a loudspeaker on a stand, three sound arcs
    speaker: '<g ' + st3 + '><path d="M92 190 H148 M120 190 V146" fill="none"/><rect x="74" y="86" width="44" height="58" rx="6" fill="#C9A27E"/>' +
      '<path d="M118 92 L196 52 V178 L118 138 Z" fill="#FFFFFF"/><path d="M216 92 Q232 115 216 138 M236 76 Q260 115 236 154 M256 60 Q288 115 256 170" fill="none" stroke-width="5"/></g>' +
      '<path d="M40 204 H260" stroke="#111827" stroke-width="3" stroke-linecap="round"/>',
    // an envelope with its flap and a stamp
    envelope: '<g ' + st3 + '><rect x="62" y="58" width="176" height="118" rx="8" fill="#FFFFFF"/><path d="M62 66 L150 128 L238 66" fill="none"/>' +
      '<path d="M62 168 L126 116 M238 168 L174 116" fill="none"/><rect x="196" y="70" width="30" height="34" rx="3" fill="#C9A27E"/></g>' +
      '<path d="M40 204 H260" stroke="#111827" stroke-width="3" stroke-linecap="round"/>',
    // the envelope alone, for one that flies off (viewBox 56 52 188 130)
    envFly: '<g ' + st3 + '><rect x="62" y="58" width="176" height="118" rx="8" fill="#FFFFFF"/><path d="M62 66 L150 128 L238 66" fill="none"/>' +
      '<path d="M62 168 L126 116 M238 168 L174 116" fill="none"/><rect x="196" y="70" width="30" height="34" rx="3" fill="#C9A27E"/></g>',
    // a laptop (an email recipient)
    laptop: '<g ' + st3 + '><rect x="86" y="46" width="128" height="92" rx="8" fill="#FFFFFF"/><rect x="104" y="64" width="92" height="56" rx="4" fill="#FFFFFF"/>' +
      '<path d="M108 70 L150 98 L192 70" fill="none"/><path d="M62 138 H238 L224 162 H76 Z" fill="#C9A27E"/></g>' +
      '<path d="M40 204 H260" stroke="#111827" stroke-width="3" stroke-linecap="round"/>',
    // a small connected device (a box with a lens and an antenna)
    device: '<g ' + st3 + '><path d="M40 18 V2" fill="none"/><circle cx="40" cy="2" r="3" fill="#111827"/><rect x="6" y="18" width="68" height="46" rx="8" fill="#FFFFFF"/>' +
      '<circle cx="32" cy="41" r="13" fill="#C9A27E"/><circle cx="32" cy="41" r="5" fill="#111827"/><circle cx="60" cy="30" r="3.5" fill="#00A651" stroke="none"/></g>',
  };
  TK.picEl = function (S, o) { // a picture tile (station family) at (x, y), size w × h, picture markup in a 300 × 220 box
    const w = o.w, h = Math.round(w * PH);
    const el = mk("div", "bb-pic", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), zIndex: String(o.z == null ? 6 : o.z) });
    B.svgBox(el, o.svg, "0 0 300 220", w - 6, h - 6, 0, 0);
    return B.handle(S, el, { w: w, h: h });
  };
  // a station node alone (white, line-coloured ring): TK.node(S, {x, y, line, r, big, z, parent}) .pop(f)
  TK.node = function (S, o) {
    const r = o.r || 24, lc = B.col(o.line || "order");
    const ns = sv("svg", { class: "bb-svg", width: 2 * r + 24, height: 2 * r + 24, viewBox: -(r + 12) + " " + -(r + 12) + " " + (2 * r + 24) + " " + (2 * r + 24) }, S.parent(o));
    ns.style.left = px(o.x - r - 12); ns.style.top = px(o.y - r - 12); ns.style.zIndex = String(o.z == null ? 5 : o.z);
    const c = sv("circle", { r: r, fill: "#FFFFFF", stroke: o.big ? INK : lc, "stroke-width": o.big ? 10 : 8 }, ns);
    const H = B.handle(S, ns, { c: c });
    H.pop = function (f) { B.arrive(S, ns, f, "pop", { dur: 8 }); return H; };
    H.light = function (f, d) { S.set(c, f, { attr: { fill: lc } }); S.tween(ns, f, f + 10, { scale: 1.35 }, { scale: 1 }, "back.out(2)"); if (d) S.set(c, f + d, { attr: { fill: "#FFFFFF" } }); return H; };
    return H;
  };
  // a phone notification banner in the library's style, larger type: TK.banner(S, phone, f, text, {size})
  TK.banner = function (S, ph, f, text, q) {
    q = q || {};
    const size = q.size || 56, scr = ph.pages.cart.parentNode;
    const bn = mk("div", "bb-abs", scr, { left: "12px", top: "22px", width: "396px", height: px(size + 64), background: "#FFFFFF", border: "4px solid " + INK, borderRadius: "24px", zIndex: "6" });
    B.svgBox(bn, B.glyphSvg("bell"), "-32 -32 64 64", 64, 64, 14, (size + 64 - 8 - 64) / 2);
    const t = mk("div", "bb-abs", bn, { left: "86px", top: px((size + 56) / 2 - size * 0.54), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: INK });
    t.textContent = text;
    S.init(bn, { opacity: 0 });
    B.arrive(S, bn, f, "top", { dist: 220 });
    return B.handle(S, bn);
  };

  // ---------------------------------------------------------------- the stream: dots from many devices merge into one ribbon
  // TK.stream(S, {feeders: [[pts…]…], trunk: [pts…], starts: [f…], gap, speed, r, z, parent}) → .trickle(f) (sparse dots on
  // the trunk, entering from its start) .flow(f) (the trunk carries a full ribbon; feeders without their own start begin
  // here) · starts[j] = frame feeder j begins to carry dots · pure function of the frame (no state)
  TK.stream = function (S, o) {
    const gap = o.gap || 22, v = o.speed || 7, r = o.r || 10;
    const T = B.path(o.trunk, 40), F = (o.feeders || []).map(function (pts) { return B.path(pts, 30); });
    const xs = [], ys = [];
    o.trunk.concat.apply(o.trunk, o.feeders || []).forEach(function (p) { xs.push(p[0]); ys.push(p[1]); });
    const x0 = Math.min.apply(null, xs) - 30, y0 = Math.min.apply(null, ys) - 30, w = Math.max.apply(null, xs) - x0 + 30, h = Math.max.apply(null, ys) - y0 + 30;
    const svg = sv("svg", { class: "bb-svg", width: w, height: h, viewBox: x0 + " " + y0 + " " + w + " " + h }, S.parent(o));
    svg.style.left = px(x0); svg.style.top = px(y0); svg.style.zIndex = String(o.z == null ? 4 : o.z);
    const fl = (F.map(function (P) { return '<path d="' + P.d + '" fill="none" stroke="#00A651" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0.35"/>'; })).join("");
    B.svgFrag(svg, '<g class="st-f">' + fl + "</g>");
    const feedEl = svg.querySelector(".st-f"), fPaths = Array.from(feedEl.children);
    const nT = Math.ceil(T.L / gap) + 2, nF = F.map(function (P) { return Math.ceil(P.L / (gap * 2.4)) + 2; });
    const mkDot = function () { return sv("circle", { r: r, fill: "#00A651", stroke: INK, "stroke-width": 3 }, svg); };
    const tDots = []; for (let i = 0; i < nT; i++) tDots.push(mkDot());
    const fDots = F.map(function (P, j) { const a = []; for (let i = 0; i < nF[j]; i++) a.push(mkDot()); return a; });
    let tr = Infinity, fw = Infinity, end = Infinity;
    const H = B.handle(S, svg, {});
    H.trickle = function (f) { tr = f; return H; };
    H.flow = function (f) { fw = f; return H; };
    H.stop = function (f) { end = f; return H; };
    const st = function (j) { return o.starts && o.starts[j] != null ? o.starts[j] : fw; };
    S.each(function (f) {
      const first = Math.min.apply(null, [tr, fw].concat(F.map(function (P, j) { return st(j); })));
      const on = f >= first && f < end;
      svg.style.display = on ? "" : "none";
      if (!on) return;
      fPaths.forEach(function (pe, j) { pe.style.opacity = f >= st(j) ? "1" : "0"; });
      // trunk dots: a steady ribbon moving toward the trunk's end; before flow only a sparse trickle (every third dot)
      const off = ((f - tr) * v) % gap;
      tDots.forEach(function (d, i) {
        const s = off + i * gap - gap;
        const shown = s >= 0 && s <= T.L && (f >= fw || i % 2 === 0) && s <= (f - tr) * v;
        d.setAttribute("opacity", shown ? "1" : "0");
        if (shown) { const p = T.at(s); d.setAttribute("cx", p.x.toFixed(1)); d.setAttribute("cy", p.y.toFixed(1)); }
      });
      fDots.forEach(function (arr, j) {
        const P = F[j], g2 = gap * 2.4, f0 = st(j), o2 = ((f - f0) * v + j * 7) % g2;
        arr.forEach(function (d, i) {
          const s = o2 + i * g2 - g2;
          const shown = f >= f0 && s >= 0 && s <= P.L && s <= (f - f0) * v;
          d.setAttribute("opacity", shown ? "1" : "0");
          if (shown) { const p = P.at(s); d.setAttribute("cx", p.x.toFixed(1)); d.setAttribute("cy", p.y.toFixed(1)); }
        });
      });
    });
    return H;
  };

  // ---------------------------------------------------------------- the Lambda worker (inside a panel, panel px)
  // TK.worker(S, panel, {x (seat centre), ground (y of the green line), tx (treadmill left)}) →
  //   .wake(f) .run(f0, f1) .sleep(f) .dotted(f) (the rack's solid outline redraws dotted) · .rack {x, y, w, h}
  TK.worker = function (S, parent, o) {
    const cx = o.x, gy = o.ground, tx = o.tx;
    const rk = { x: cx - 74, y: gy - 104, w: 148, h: 104 };
    const W = mk("div", "bb-abs", parent, { left: "0px", top: "0px", width: "1px", height: "1px", zIndex: "3" });
    const svg = sv("svg", { class: "bb-svg", width: 900, height: 420, viewBox: (cx - 300) + " " + (gy - 380) + " 900 420" }, W);
    svg.style.left = px(cx - 300); svg.style.top = px(gy - 380);
    const R = rk.x, Ry = rk.y, rp = "M" + (R + 12) + " " + Ry + " H" + (R + rk.w - 12) + " Q" + (R + rk.w) + " " + Ry + " " + (R + rk.w) + " " + (Ry + 12) + " V" + (Ry + rk.h - 12) + " Q" + (R + rk.w) + " " + (Ry + rk.h) + " " + (R + rk.w - 12) + " " + (Ry + rk.h) +
      " H" + (R + 12) + " Q" + R + " " + (Ry + rk.h) + " " + R + " " + (Ry + rk.h - 12) + " V" + (Ry + 12) + " Q" + R + " " + Ry + " " + (R + 12) + " " + Ry + " Z";
    let m = '<path class="w-rackfill" d="' + rp + '" fill="#FFFFFF"/>' +
      '<g class="w-slots" ' + st3 + '><path d="M' + (R + 16) + " " + (Ry + 30) + " H" + (R + rk.w - 16) + " M" + (R + 16) + " " + (Ry + 58) + " H" + (R + rk.w - 16) + " M" + (R + 16) + " " + (Ry + 84) + " H" + (R + rk.w - 50) + '" fill="none"/>' +
      '<circle cx="' + (R + rk.w - 30) + '" cy="' + (Ry + 84) + '" r="7" fill="#7FB77E"/><circle cx="' + (R + rk.w - 30) + '" cy="' + (Ry + 16) + '" r="5" fill="#C9A27E"/></g>' +
      '<path class="w-solid" d="' + rp + '" fill="none" stroke="#111827" stroke-width="3" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="0"/>' +
      '<path class="w-dots" d="' + rp + '" fill="none" stroke="#111827" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="0 1000"/>';
    // the stool on the rack
    m += '<g ' + st3 + '><path d="M' + (cx - 24) + " " + Ry + " L" + (cx - 20) + " " + (Ry - 40) + " M" + (cx + 24) + " " + Ry + " L" + (cx + 20) + " " + (Ry - 40) + '" fill="none"/><rect x="' + (cx - 38) + '" y="' + (Ry - 52) + '" width="76" height="14" rx="5" fill="#C9A27E"/></g>';
    // the treadmill: belt with two rollers, a post and a handle
    const tw = 170, by = gy - 26;
    m += '<g ' + st3 + '><rect x="' + tx + '" y="' + by + '" width="' + tw + '" height="22" rx="11" fill="#FFFFFF"/><circle cx="' + (tx + 11) + '" cy="' + (by + 11) + '" r="6" fill="#111827"/><circle cx="' + (tx + tw - 11) + '" cy="' + (by + 11) + '" r="6" fill="#111827"/>' +
      '<path d="M' + (tx + tw - 14) + " " + by + " L" + (tx + tw - 26) + " " + (by - 96) + " H" + (tx + tw - 74) + '" fill="none"/></g>';
    m += '<g class="w-belt"></g>';
    // the worker sitting (asleep / awake) and running
    const sy = Ry - 52; // seat top
    m += '<g class="w-sit"><g ' + st3 + '><path d="M' + (cx - 10) + " " + sy + " L" + (cx - 34) + " " + (sy + 4) + " L" + (cx - 36) + " " + (sy + 40) + " M" + (cx + 8) + " " + sy + " L" + (cx - 16) + " " + (sy + 6) + " L" + (cx - 18) + " " + (sy + 40) + '" fill="none" stroke-width="5"/>' +
      '<rect x="' + (cx - 20) + '" y="' + (sy - 56) + '" width="40" height="58" rx="12" fill="#C9A27E"/><path d="M' + (cx - 14) + " " + (sy - 44) + " L" + (cx - 30) + " " + (sy - 10) + " M" + (cx + 14) + " " + (sy - 44) + " L" + (cx - 4) + " " + (sy - 12) + '" fill="none" stroke-width="5"/></g>' +
      '<g class="w-head"><circle cx="' + cx + '" cy="' + (sy - 80) + '" r="23" fill="#FFFFFF" ' + st3 + '/>' +
      '<path class="w-shut" d="M' + (cx - 12) + " " + (sy - 82) + " q4 4 8 0 M" + (cx + 4) + " " + (sy - 82) + ' q4 4 8 0" fill="none" ' + st3 + '/>' +
      '<g class="w-open"><circle cx="' + (cx - 8) + '" cy="' + (sy - 83) + '" r="3.6" fill="#111827"/><circle cx="' + (cx + 8) + '" cy="' + (sy - 83) + '" r="3.6" fill="#111827"/></g></g>' +
      '<path class="w-z" d="M' + (cx + 30) + " " + (sy - 118) + " h20 l-20 20 h20 M" + (cx + 60) + " " + (sy - 152) + ' h26 l-26 26 h26" fill="none" stroke="#111827" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/></g>';
    const ry = by; // runner's feet on the belt
    m += '<g class="w-run"><g ' + st3 + '><path class="w-legs" d="" fill="none" stroke-width="5"/><rect x="-18" y="' + (ry - 106) + '" width="36" height="56" rx="12" fill="#C9A27E"/>' +
      '<path class="w-arms" d="" fill="none" stroke-width="5"/></g><circle cx="0" cy="' + (ry - 128) + '" r="22" fill="#FFFFFF" ' + st3 + '/>' +
      '<circle cx="6" cy="' + (ry - 131) + '" r="3.6" fill="#111827"/><circle cx="16" cy="' + (ry - 131) + '" r="3.6" fill="#111827"/></g>';
    B.svgFrag(svg, m);
    const q = function (c) { return svg.querySelector("." + c); };
    const E = { sit: q("w-sit"), head: q("w-head"), shut: q("w-shut"), open: q("w-open"), z: q("w-z"), run: q("w-run"), legs: q("w-legs"), arms: q("w-arms"), belt: q("w-belt"), solid: q("w-solid"), dots: q("w-dots"), slots: q("w-slots"), fill: q("w-rackfill") };
    let belt = "";
    for (let i = 0; i < 6; i++) belt += '<path class="w-b' + i + '" d="M0 ' + (by + 5) + ' v12" stroke="#111827" stroke-width="3" stroke-linecap="round"/>';
    B.svgFrag(E.belt, belt);
    const bm = Array.from(E.belt.children);
    let wakeF = Infinity, runA = Infinity, runB = -Infinity, sleepF = Infinity, dotF = Infinity;
    const H = B.handle(S, W, { rack: rk, svg: svg });
    H.wake = function (f) { wakeF = f; return H; };
    H.run = function (f0, f1) { runA = f0; runB = f1; return H; };
    H.sleep = function (f) { sleepF = f; return H; };
    H.dotted = function (f) { dotF = f; return H; };
    const runX = tx + tw / 2 - 10, hop = 8;
    S.each(function (f) {
      const awake = f >= wakeF && f < sleepF;
      const running = f >= runA - hop && f < runB + hop;
      // sitting figure: asleep (head tilted, eyes shut, z) or awake (upright, eyes open); hidden while running
      E.sit.style.opacity = running ? "0" : "1";
      E.shut.style.opacity = awake ? "0" : "1"; E.open.style.opacity = awake ? "1" : "0";
      E.z.style.opacity = awake ? "0" : "1";
      E.z.setAttribute("transform", "translate(0 " + (-3 * Math.sin(f * 0.18)).toFixed(2) + ")");
      E.head.setAttribute("transform", awake ? "" : "rotate(14 " + cx + " " + (sy - 60) + ")");
      // runner: hops from the stool to the belt, runs, hops back
      E.run.style.opacity = running ? "1" : "0";
      let rx = runX, lift = 0;
      if (f < runA) { const u = clamp01((f - (runA - hop)) / hop); rx = lerp(cx, runX, B.EASE.inOut2(u)); lift = -40 * Math.sin(Math.PI * u) + lerp(sy - ry + 4, 0, u); }
      else if (f >= runB) { const u = clamp01((f - runB) / hop); rx = lerp(runX, cx, B.EASE.inOut2(u)); lift = -40 * Math.sin(Math.PI * u) + lerp(0, sy - ry + 4, u); }
      E.run.setAttribute("transform", "translate(" + rx.toFixed(1) + " " + lift.toFixed(1) + ")");
      const ph = f >= runA && f < runB ? Math.sin((f - runA) * 0.85) : 0;
      const a = 16 * ph;
      E.legs.setAttribute("d", "M-6 " + (ry - 52) + " L" + (-6 + a).toFixed(1) + " " + (ry - 26) + " L" + (-2 + 1.6 * a).toFixed(1) + " " + ry + " M6 " + (ry - 52) + " L" + (6 - a).toFixed(1) + " " + (ry - 26) + " L" + (10 - 1.6 * a).toFixed(1) + " " + ry);
      E.arms.setAttribute("d", "M-14 " + (ry - 96) + " L" + (-14 - a).toFixed(1) + " " + (ry - 70) + " M14 " + (ry - 96) + " L" + (14 + a).toFixed(1) + " " + (ry - 70));
      // belt marks move while the runner runs
      const mv = f >= runA && f < runB ? ((f - runA) * 6) % (tw / 6) : 0;
      bm.forEach(function (b, i) { const x = tx + 16 + ((i * tw / 6 - mv + tw) % (tw - 30)); b.setAttribute("transform", "translate(" + x.toFixed(1) + " 0)"); });
      // the rack: the solid outline is erased while a dotted one is drawn along it (10 frames ending ON dotF)
      const u = clamp01((f - (dotF - 10)) / 10);
      E.solid.setAttribute("stroke-dashoffset", (-100 * u).toFixed(2));
      let d = ""; const n = Math.floor(100 * u / 3.4);
      for (let i = 0; i <= n; i++) d += "0 3.4 ";
      E.dots.setAttribute("stroke-dasharray", u > 0 ? d + "0 1000" : "0 1000");
      E.slots.style.opacity = f >= dotF - 4 ? "0" : "1";
      E.fill.setAttribute("fill", f >= dotF - 4 ? "none" : "#FFFFFF");
    });
    return H;
  };

  // ---------------------------------------------------------------- small helpers
  // screen box of a world element of size w × h at world (x, y), at frame f (for kit fills that leave from the map)
  TK.screenBox = function (S, b, f) {
    const k = S.cam.at(f);
    return { x: (b.x - k.cx) * k.z + 960, y: (b.y - k.cy) * k.z + 540, w: b.w * k.z, h: b.h * k.z };
  };
  // world point for a screen point under a camera state {cx, cy, z}
  TK.toWorld = function (c, x, y) { return { x: (x - 960) / c.z + c.cx, y: (y - 540) / c.z + c.cy }; };
  // show / hide groups of elements over frame windows (pure function of f): TK.window(S, els, [[f0, f1], …])
  TK.window = function (S, els, spans) {
    els = [].concat(els);
    S.each(function (f) {
      const on = spans.some(function (w) { return f >= w[0] && f < w[1]; });
      els.forEach(function (e) { if (e) e.style.display = on ? "" : "none"; });
    });
  };
})();
