/* desk-table.js — the 接龍 table: slips (pieces), the slip rail with its slot, the clipboard board and the wheel.
   Every time argument is a scene-local frame; a method given one frame names the frame its move is COMPLETE on.
   Calls on one rail or board must be made in time order (layout is planned as the calls are made). */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;

  // ------------------------------------------------------------------ slips
  /** Box of a slip for `text` at font `size`: {w, h, pad, perf, lift} (all ∝ size; one rule for rail, board, chat). */
  D.slipDims = function (text, size, face) {
    const pad = Math.round(size * 0.22), h = Math.round(size * 1.36);
    const w = Math.max(Math.round(D.tw(text, size, face || "black") + 2 * pad), Math.round(h * 0.86));
    return { w, h, pad, perf: Math.round(h * 0.12), lift: Math.round(size * 0.1) };
  };
  /** A slip element (no timing). o: {text, size, face, em, kind: paper|amber|grey|hollow, onPaper, x, y, z, perf} */
  D.slipEl = function (parent, o) {
    const size = o.size || 104, face = o.face || "black", d = D.slipDims(o.text, size, face);
    const el = D.mk("div", "dk-slip" + (face === "mono" ? " mono" : face === "bold" ? " dk-bold" : "") +
      (o.kind && o.kind !== "paper" ? " " + o.kind : "") + (o.onPaper ? " on-paper" : ""), parent,
      { left: o.x || 0, top: o.y || 0, width: d.w, height: d.h, fontSize: size, zIndex: o.z || 3, paddingTop: Math.round(size * 0.12) });
    if (o.perf !== false) D.mk("i", "dk-perf", el, { top: d.perf });
    const t = D.mk("span", "", el);
    const em = o.em == null ? null : String(o.em);
    if (em && o.text.includes(em)) {
      const i = o.text.indexOf(em);
      if (i > 0) D.mk("span", "ctx", t, null, D.esc(o.text.slice(0, i)));
      D.mk("span", "em", t, null, D.esc(em));
      if (i + em.length < o.text.length) D.mk("span", "ctx", t, null, D.esc(o.text.slice(i + em.length)));
    } else t.textContent = o.text;
    return { el, text: t, d, size };
  };
  const COL = { paper: C.paper, amber: C.amber, grey: C.grey, tint: C.tint };
  /** extra methods for a slip handle */
  function slipMethods(S, H, s, kind) {
    H.col = kind || "paper";
    H.text = s.text.textContent; H.size = s.size; H.w = s.d.w; H.h = s.d.h; H.textEl = s.text;
    /** colour change complete on f (2 frames): "paper" | "amber" | "grey" | "tint" */
    H.paint = (f, k) => { S.to(H.el, f - 2, f, { backgroundColor: COL[k] }, "none"); H.col = k; return H; };
    H.amber = (f) => H.paint(f, "amber");
    H.paper = (f) => H.paint(f, "paper");
    H.grey = (f) => H.paint(f, "grey");
    /** turns into its hollow outline (dashed, no fill) on f */
    H.hollow = (f, onPaper) => {
      S.set(H.el, f, { backgroundColor: "rgba(0,0,0,0)", borderStyle: "dashed", boxShadow: "none", borderColor: onPaper ? C.ink : C.paper });
      S.set(s.text, f, { opacity: 0 });
      return H;
    };
    /** pressed into place (the re-read / "pressed into the rail"): 4 px down and back, peaking on f */
    H.press = (f) => {
      S.to(H.el, f - 2, f, { y: 5, boxShadow: SH(2, 3) }, "power2.out");
      S.to(H.el, f + 1, f + 6, { y: 0, boxShadow: SH(6, 7) }, "power2.out");
      return H;
    };
    /** a small figure on a paper tag above the slip (mono, ≥ 40 px on screen), printed on f */
    H.figure = (text, f, o) => {
      o = o || {};
      const sz = o.size || 40, w = Math.round(D.tw(text, sz, "mono") + 24), h = Math.round(sz * 1.3);
      const tag = D.mk("div", "dk-chip dk-mono", H.el, { left: (H.w - w) / 2 - 3, top: -h - (o.gap || 14), width: w, height: h, fontSize: sz, borderRadius: "8px", zIndex: 6 }, D.esc(text));
      const T = D.handle(S, tag, { x: 0, y: 0, w, h }, { hidden: true });
      T.in(f, "print", { dur: 5 });
      return T;
    };
    return H;
  }
  D.slipMethods = slipMethods;

  /** S.piece({text, x, y, size: 104, face, em, kind, hud, parent, z, hidden}) — one token on a paper slip. */
  D.def("piece", function (S, o) {
    const s = D.slipEl(S.parent(o), o);
    const H = D.handle(S, s.el, { x: o.x || 0, y: o.y || 0, w: s.d.w, h: s.d.h }, { hidden: o.hidden });
    return slipMethods(S, H, s, o.kind);
  });

  // ------------------------------------------------------------------ number tiles
  /* The one look a number has in the course (episode 3, S05 / S13 / S14): an ink tile with paper JetBrains Mono
     digits and a thin paper rule inside its edge. D.numTileEl(parent, {text, size, x, y, w, h, z}) → {el, w, h}. */
  D.numTileEl = function (parent, o) {
    const sz = o.size || 48, t = String(o.text);
    const w = o.w || Math.round(D.tw(t, sz, "mono") + sz * 0.9), h = o.h || Math.round(sz * 1.5);
    const el = D.mk("div", "dk-num dk-mono", parent, { left: o.x || 0, top: o.y || 0, width: w, height: h, fontSize: sz, zIndex: o.z || 30 }, D.esc(t));
    return { el, w, h };
  };
  /** S.numTile({text: "237702", x, y, size: 48, w, h, hud, parent, z, hidden}) — a number tile (digits ≥ 40 px on
      screen). Handle + .w .h; arrives with in(f, "drop" | "print" | "oversize" | edge). */
  D.def("numTile", function (S, o) {
    const t = D.numTileEl(S.parent(o), o);
    return Object.assign(D.handle(S, t.el, { x: o.x || 0, y: o.y || 0, w: t.w, h: t.h }, { hidden: o.hidden }), { w: t.w, h: t.h });
  });

  // ------------------------------------------------------------------ the rail
  /* S.rail({x, y, size: 112, pieces: ["台灣", …] | [{text, em, kind}], slot: true, blink: [f0, f1], z})
     (x, y) = top-left of the metal bar in world px; slips hang under its lip. size = slip font px (full 104–120,
     compact 60–72). The rail only grows to the right; nothing on it ever shifts. */
  D.def("rail", function (S, o) {
    const size = o.size || 112, face = o.face || "black";
    const gap = Math.round(size * 0.1), pad0 = Math.round(size * 0.3);
    const barH = Math.max(40, Math.round(size * 0.4)), tuck = Math.round(size * 0.12);
    const sd = D.slipDims("口", size, face);
    const g = D.mk("div", "dk-rail", S.parent(o), { zIndex: o.z || 20 });
    const inner = D.mk("div", "dk-abs", g, {});
    const bar = D.mk("div", "dk-railbar", inner, { left: 0, top: 0, width: 400, height: barH, zIndex: 5 });
    const sw = Math.round(barH * 0.52), st = Math.round((barH - sw) / 2) - 3;
    D.mk("i", "dk-screw", bar, { left: 8, top: st, width: sw, height: sw });
    D.mk("i", "dk-screw", bar, { right: 8, top: st, width: sw, height: sw });
    const slot = D.mk("div", "dk-slot", inner, { left: 0, top: barH - tuck, width: sd.w, height: sd.h, zIndex: 2 });
    const cur = D.mk("i", "dk-cursor", slot, { left: Math.round(size * 0.16), top: Math.round(sd.h * 0.22), width: Math.max(10, Math.round(size * 0.13)), height: Math.round(sd.h * 0.62) });
    const R = { S, el: g, inner, bar, slot, cursorEl: cur, size, face, barH, tuck, gap, items: [], slotW: sd.w, slotH: sd.h };
    let nextX = pad0, slotOn = o.slot !== false, amberP = null;
    const barW = () => nextX + (slotOn ? sd.w + gap : 0) + pad0 - gap * (slotOn ? 1 : 1);
    const slipTop = barH - tuck;
    function make(it, hidden) {
      it = typeof it === "string" ? { text: it } : it;
      const s = D.slipEl(inner, { text: it.text, size, face: it.face || face, em: it.em, kind: it.kind, x: nextX, y: slipTop, z: 3 });
      const P = slipMethods(S, D.handle(S, s.el, { x: nextX, y: slipTop, w: s.d.w, h: s.d.h }, { hidden }), s, it.kind);
      P.lx = nextX; P.ly = slipTop; P.i = R.items.length;
      R.items.push(P);
      nextX += s.d.w + gap;
      return P;
    }
    (o.pieces || []).forEach((p) => make(p, false));
    // slotAt: place the rail so the slot's centre is at that world x (e.g. under a board's label column)
    const st0 = { x: o.slotAt != null ? Math.round(o.slotAt - nextX - sd.w / 2) : o.x || 0, y: o.y || 0, sc: 1 };
    R.state = Object.assign({}, st0);
    S.init(g, { x: st0.x, y: st0.y, scale: 1, transformOrigin: "0 0" });
    S.init(bar, { width: barW() });
    S.init(slot, { x: nextX });
    if (!slotOn) S.init(slot, { autoAlpha: 0 });
    const blink = o.blink === false ? null : o.blink || [0, S.dur];
    if (blink) S.blink(cur, blink[0], blink[1], o.period || 30);

    /** world box of local rect under the rail's planned transform */
    const toWorld = (lx, ly, w, h) => ({ x: R.state.x + R.state.sc * lx, y: R.state.y + R.state.sc * ly, w: w * R.state.sc, h: h * R.state.sc, sc: R.state.sc });
    R.toWorld = toWorld;
    R.slotBox = () => toWorld(nextX, slipTop, sd.w, sd.h);
    R.box = () => toWorld(0, 0, barW(), slipTop + sd.h);
    R.pieceBox = (i) => { const P = R.items[i]; return toWorld(P.lx, P.ly, P.w, P.h); };
    R.slip = (i) => R.items[i < 0 ? R.items.length + i : i];
    /** local bar width the rail would have with these texts added (to plan a compact switch or a camera move) */
    R.widthWith = (texts) => texts.reduce((a, t) => a + D.slipDims(t, size, face).w + gap, nextX) + (slotOn ? sd.w : -gap) + pad0;

    /** the rail extends one notch and the slot re-opens at the new end, starting on f (6 frames) */
    function grow(f) {
      S.to(bar, f, f + 6, { width: barW() }, "back.out(1.8)");
      if (slotOn) {
        S.set(slot, f, { x: nextX, autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
        S.to(slot, f, f + 6, { clipPath: "inset(0% 0% 0% 0%)" }, "power2.out");
      }
    }
    R.grow = grow;
    /** the rail takes the weight: jolts `amp` px (4–6) on f */
    R.jolt = (f, amp) => { S.keys(inner, f - 1, [{ f, y: amp || 5, ease: "power2.out" }, { f: f + 2, y: -2, ease: "power2.inOut" }, { f: f + 5, y: 0, ease: "power2.out" }]); return R; };
    /** two ink ticks flick out from the top corners of piece P on f */
    R.clicks = function (f, P) {
      const L = P.lx - 8, Rr = P.lx + P.w + 8, T0 = slipTop + 6, k = Math.max(1, size / 104);
      const { box, svg } = D.svgBox(inner, 0, 0, 10, 10, 8);
      box.style.overflow = "visible";
      const ds = [[L, T0 + 12 * k, L - 30 * k, T0 - 6 * k], [L - 4 * k, T0 + 40 * k, L - 34 * k, T0 + 40 * k], [Rr, T0 + 12 * k, Rr + 30 * k, T0 - 6 * k], [Rr + 4 * k, T0 + 40 * k, Rr + 34 * k, T0 + 40 * k]];
      const paths = ds.map((d) => D.sv("path", { d: `M ${d[0]} ${d[1]} L ${d[2]} ${d[3]}`, pathLength: 1, style: `fill:none;stroke:${C.paper};stroke-width:${Math.round(6 * k)};stroke-linecap:butt;stroke-dasharray:1 1.2;stroke-dashoffset:1.1` }, svg));
      D.allow(box, "ignore");
      S.to(paths, f, f + 2, { strokeDashoffset: 0 }, "power2.out");
      S.to(paths, f + 3, f + 7, { strokeDashoffset: -1.1 }, "power2.in");
      return R;
    };
    /** quick drop (≤ 0.2 s): the slip falls into the slot and is placed on f. o: {kind, em, dur: 5, figure} */
    R.drop = function (text, f, oo) {
      oo = oo || {};
      const it = typeof text === "string" ? { text, kind: oo.kind, em: oo.em } : text;
      const P = make(it, true);
      S.set(slot, f - (oo.dur || 5) - 1, { autoAlpha: 0 });  // the slot steps aside before the slip falls into its place
      // up from under the rail into the lip (a slip never passes behind the bar)
      P.in(f, "drop", { dur: oo.dur || 5, dist: -Math.round(size * 0.5) });
      if (oo.figure) P.figure(oo.figure, f + 5, { size: Math.round(40 / R.state.sc), gap: Math.round(12 / R.state.sc) });
      R.jolt(f, 3);
      grow(f + 1);
      return P;
    };
    /* Landing (the course's idiom), complete on f, 13 frames: the source row's slip turns amber, lifts, swings round
       the board's left edge, sets down under the slot and taps up under the lip (back.out 1.6); the rail jolts and
       two ink ticks flick out; then the rail grows one notch. src = board.row(i) (or {text, em, token, box(), size}).
       o: {via: [x, y] world waypoint, straight: true, board} */
    R.land = function (src, f, oo) {
      oo = oo || {};
      const token = src.token || src.text;
      if (amberP) amberP.paper(f - 12);
      if (src.choose) src.choose(f - 13);
      const P = make({ text: token, kind: "amber" }, true);
      P.col = "amber";
      amberP = P;
      const b0 = src.tokenBox ? src.tokenBox() : src.box();
      const s0 = b0.size / size;                       // start scale (board label size / rail size)
      const sc = R.state.sc, drop = Math.round(size * 0.3);
      const end = toWorld(P.lx, P.ly + drop, P.w, P.h);
      const fly = D.slipEl(S.world, { text: token, size, face, kind: "amber", z: 45 });
      S.init(fly.el, { transformOrigin: "0 0", x: b0.x, y: b0.y, scale: s0, autoAlpha: 0 });
      // source: hide on lift-off (the em character only, for a single-character candidate in its word)
      if (src.lift) src.lift(f - 13); else if (src.lab) src.lab.hide(f - 13);
      S.set(fly.el, f - 13, { autoAlpha: 1 });
      const wS = P.w * s0, hS = P.h * s0, k = 1.1;
      S.to(fly.el, f - 12, f - 9, { scale: s0 * k, x: b0.x - (wS * (k - 1)) / 2, y: b0.y - (hS * (k - 1)) / 2, boxShadow: SH(18, 22) }, "power2.out");
      // slot to the right of the source: one arc (x leads, y follows) passes over its own bar, never another row's
      // label; slot to the left or under: swing round the board's left edge (o.board) or o.via
      const right = end.x > b0.x + b0.w * 0.4;
      const via = oo.via || (right || oo.straight ? null : [(oo.board ? oo.board.x : Math.min(b0.x, end.x)) - P.w * s0 * 0.6 - 30, b0.y + (end.y - b0.y) * 0.5]);
      if (via) {
        S.keys(fly.el, f - 9, [{ f: f - 6, x: via[0], ease: "power2.out" }, { f: f - 3, x: end.x, ease: "power2.in" }]);
        S.keys(fly.el, f - 9, [{ f: f - 6, y: via[1], ease: "power1.in" }, { f: f - 3, y: end.y, ease: "power2.in" }]);
      } else {
        S.to(fly.el, f - 9, f - 3, { x: end.x }, "power3.out");
        S.to(fly.el, f - 9, f - 3, { y: end.y }, "power2.in");
      }
      S.to(fly.el, f - 9, f - 3, { scale: sc, boxShadow: SH(6, 7) }, "power2.in");
      S.set(slot, f - 3, { autoAlpha: 0 });
      // the tap (back.out 1.6) is the flyer's own, so the piece is one element on screen from amber to rest
      S.to(fly.el, f - 3, f, { y: end.y - drop * sc }, "back.out(1.6)");
      S.set(fly.el, f, { autoAlpha: 0 });
      S.set(P.el, f, { autoAlpha: 1 });
      R.jolt(f, 5);
      R.clicks(f, P);
      grow(f + 1);
      return P;
    };
    /** the slower two-stage placement (one peak per episode): set down beside the slot, then tapped in on f */
    R.place = function (text, f, oo) {
      oo = oo || {};
      const P = make({ text, kind: oo.kind || "amber", em: oo.em }, true);
      const drop = Math.round(size * 0.9);
      S.set(P.el, f - 22, { autoAlpha: 1, y: drop, scale: 1.14 });
      S.to(P.el, f - 22, f - 15, { scale: 1 }, "power2.in");
      S.set(slot, f - 6, { autoAlpha: 0 });
      S.to(P.el, f - 6, f, { y: 0 }, "back.out(1.6)");
      R.jolt(f, 6);
      R.clicks(f, P);
      grow(f + 1);
      return P;
    };
    /* Re-read across [f0, f1]: a bracket draws above the whole rail with the tape label (default 全部重讀, 48 px on
       screen), a read head (≥ 44 px on screen) runs left to right and each slip tints as it passes; the bracket
       retracts by f1. Needs ≥ 30 frames. */
    R.reread = function (f0, f1, oo) {
      oo = oo || {};
      const sc = R.state.sc, n = R.items.length;
      const x0 = R.items[0].lx - 10, x1 = R.items[n - 1].lx + R.items[n - 1].w + 10;
      const yB = -Math.round(46 / sc) - 8, leg = Math.round(28 / sc);
      const { box, svg } = D.svgBox(inner, 0, 0, 10, 10, 9);
      box.style.overflow = "visible";
      D.allow(box, "ignore");
      const sw = Math.round(7 / sc);
      const br = D.sv("path", { d: `M ${x0} ${yB + leg} L ${x0} ${yB} L ${x1} ${yB} L ${x1} ${yB + leg}`, pathLength: 1,
        style: `fill:none;stroke:${C.paper};stroke-width:${sw};stroke-linejoin:miter;stroke-dasharray:1 1.2;stroke-dashoffset:1.1` }, svg);
      const ls = Math.round((oo.labelSize || 48) / sc), lab = oo.label === undefined ? "全部重讀" : oo.label;
      let tape = null;
      if (lab) {
        const tw = Math.round(D.tw(lab, ls, "black") + ls * 1.2), th = Math.round(ls * 1.5);
        tape = D.mk("div", "dk-tape dk-black", inner, { left: x0 + 24, top: yB - th - Math.round(10 / sc), width: tw, height: th, fontSize: ls, zIndex: 9 }, D.esc(lab));
        S.init(tape, { autoAlpha: 0 });
      }
      const hs = Math.round(60 / sc);  // the read head: 60 px on screen at any rail scale
      const head = D.mk("div", "dk-abs", inner, { left: 0, top: 0, width: hs, height: hs, zIndex: 10 },
        `<svg width="${hs}" height="${hs}" viewBox="0 0 46 46" style="overflow:visible;display:block"><circle cx="23" cy="19" r="19" fill="${C.teal}" stroke="${C.ink}" stroke-width="4"/><circle cx="23" cy="19" r="6" fill="${C.ink}"/><path d="M 13 34 L 23 46 L 33 34 Z" fill="${C.ink}"/></svg>`);
      S.init(head, { autoAlpha: 0, x: x0 - hs / 2, y: yB - hs * 0.45 });
      const tA = f0 + 7, tB = f1 - 9;
      S.to(br, f0, f0 + 6, { strokeDashoffset: 0 }, "power2.out");
      if (tape) { S.set(tape, f0 + 3, { autoAlpha: 1, y: -40 }); S.to(tape, f0 + 3, f0 + 7, { y: 0 }, "power2.in"); }
      S.set(head, tA, { autoAlpha: 1 });
      S.to(head, tA, tB, { x: x1 - hs / 2 }, "none");
      R.items.forEach((P) => {
        const cx = P.lx + P.w / 2, tf = Math.round(tA + ((cx - x0) / (x1 - x0)) * (tB - tA));
        const back = COL[P.col] || C.paper;
        S.to(P.el, tf - 2, tf, { backgroundColor: C.tint }, "none");
        P.press(tf + 1);
        S.to(P.el, tf + 6, tf + 10, { backgroundColor: back }, "none");
      });
      S.set(head, tB + 1, { autoAlpha: 0 });
      S.to(br, f1 - 7, f1, { strokeDashoffset: -1.1 }, "power2.in");
      if (tape) { S.to(tape, f1 - 7, f1 - 1, { y: -Math.round(140 / sc) }, "power2.in"); S.set(tape, f1, { autoAlpha: 0 }); }
      return R;
    };
    /** switch size across [f0, f1] between reads: {x, y, size} (the compact rail is 60–72 px) */
    R.compact = function (f0, f1, oo) {
      const sc = (oo.size || size) / size;
      R.state = { x: oo.x == null ? R.state.x : oo.x, y: oo.y == null ? R.state.y : oo.y, sc };
      S.to(g, f0, f1, { x: R.state.x, y: R.state.y, scale: sc }, "power2.inOut");
      return R;
    };
    /** move the whole rail across [f0, f1] (e.g. up and out of the way): {x, y} */
    R.move = (f0, f1, oo) => R.compact(f0, f1, Object.assign({ size: R.state.sc * size }, oo));
    /** index ticks numbered from 1 under (or above) pieces [i0, i1), printed one by one from f, `step` frames apart */
    R.ticks = function (f, oo) {
      oo = oo || {};
      const i0 = oo.from || 0, i1 = oo.to == null ? R.items.length : oo.to, step = oo.step == null ? 3 : oo.step;
      const sz = Math.round((oo.size || 40) / R.state.sc), out = [];
      for (let i = i0; i < i1; i++) {
        const P = R.items[i], t = String(oo.start == null ? i - i0 + 1 : oo.start + i - i0);
        const w = Math.max(Math.round(D.tw(t, sz, "mono") + sz * 0.5), sz), h = Math.round(sz * 1.2);
        const y = oo.side === "above" ? -h - Math.round(18 / R.state.sc) : slipTop + P.h + Math.round(14 / R.state.sc);
        const e = D.mk("div", "dk-chip dk-mono", inner, { left: P.lx + (P.w - w) / 2, top: y, width: w, height: h, fontSize: sz, borderRadius: "8px", zIndex: 6 }, t);
        const T = D.handle(S, e, { x: P.lx, y, w, h }, { hidden: true });
        T.in(f + (i - i0) * step, "drop", { dur: 4, dist: 20 });
        out.push(T);
      }
      return out;
    };
    /** a long run of n hollow slots unrolls after the slot, across [f0, f1] (a text still to be written) */
    R.hollowRun = function (f0, f1, n) {
      const out = [];
      for (let k = 0; k < n; k++) {
        const x = nextX + (k + 1) * (sd.w + gap);
        const e = D.mk("div", "dk-slot", inner, { left: x, top: slipTop, width: sd.w, height: sd.h, zIndex: 2, background: "transparent" });
        D.allow(e, "allow-overflow");
        const T = D.handle(S, e, { x, y: slipTop, w: sd.w, h: sd.h }, { hidden: true });
        T.in(Math.round(f0 + ((f1 - f0) * (k + 1)) / n), "print", { dur: 4 });
        out.push(T);
      }
      return out;
    };
    R.cursor = (f0, f1) => { S.blink(cur, f0, f1, o.period || 30); return R; };
    /* R.toNumbers(ids, f0, {step: 7, from: 0, size}) — the pieces turn into the numbers they are, one by one, in
       place under the lip (episode 3, S05). A tile is as wide as its digits (≥ 40 px on screen; default type 0.46 ×
       the rail's), so first the pieces make room: across the 9 frames before f0 − 4 they spread apart, each to the
       centre of its tile, and the bar extends (the slot closes if the tiles reach it). Then piece from+i's text goes
       and an ink number tile with ids[i] prints over it (4-frame wipe, complete on f0 + step·i). Call after the rail's
       last landing. Returns {tiles, back(f0, step), size}: back turns the tiles into their pieces again in the same
       order (each word returns as its tile has gone) and the pieces close up behind the last one (9 frames). */
    R.toNumbers = function (ids, f0, oo) {
      oo = oo || {};
      const step = oo.step == null ? 7 : oo.step, from = oo.from || 0, sc = R.state.sc;
      const fs = oo.size || Math.max(Math.round(size * 0.46), Math.ceil(40 / sc));
      const its = R.items.slice(from, from + ids.length);
      const ws = its.map((P, i) => Math.max(P.w, Math.round(D.tw(String(ids[i]), fs, "mono") + fs * 0.9)));
      const xs = [];
      its.forEach((P, i) => { const want = P.lx + P.w / 2 - ws[i] / 2; xs.push(i ? Math.max(want, xs[i - 1] + ws[i - 1] + gap) : want); });
      const last = its.length - 1, over = xs[last] + ws[last] / 2 - (its[last].lx + its[last].w / 2);
      const shift = -Math.min(over / 2, Math.max(0, xs[0] - pad0));
      const tx = xs.map((x) => Math.round(x + shift));
      const dx = its.map((P, i) => Math.round(tx[i] + (ws[i] - P.w) / 2 - P.lx));
      const fm1 = f0 - 4, fm0 = fm1 - 9;
      its.forEach((P, i) => { if (dx[i]) S.to(P.el, fm0, fm1, { x: dx[i] }, "power2.inOut"); });
      const tiles = its.map((P, i) => {
        const t = D.numTileEl(inner, { text: ids[i], size: fs, x: tx[i], y: slipTop, w: ws[i], h: P.h, z: 4 });
        const T = D.handle(S, t.el, { x: tx[i], y: slipTop, w: ws[i], h: P.h }, { hidden: true });
        T.piece = P; T.w = ws[i]; T.h = P.h;
        return T;
      });
      const end = tx[last] + ws[last] + pad0, b0 = barW();
      if (slotOn && end > nextX - gap) R.hideSlot(fm0);
      const grew = end > b0;
      if (grew) S.to(bar, fm0, fm1, { width: end }, "power2.inOut");
      tiles.forEach((T, i) => {
        const f = f0 + step * i;
        S.set(T.piece.textEl, f - 4, { autoAlpha: 0 });
        S.set(T.el, f - 4, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
        S.to(T.el, f - 4, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
        S.set(T.el, f, { clipPath: "none" });
        S.set(T.piece.el, f, { autoAlpha: 0 });
      });
      const back = (fb, st) => {
        st = st == null ? step : st;
        tiles.forEach((T, i) => {
          const f = fb + st * i;
          S.set(T.piece.el, f - 4, { autoAlpha: 1 });
          S.set(T.el, f - 4, { clipPath: "inset(0% 0% 0% 0%)" });
          S.to(T.el, f - 4, f, { clipPath: "inset(0% 0% 0% 100%)" }, "none");
          S.set(T.el, f, { autoAlpha: 0, clipPath: "none" });
          S.set(T.piece.textEl, f, { autoAlpha: 1 });
        });
        const fe = fb + st * last;
        its.forEach((P, i) => { if (dx[i]) S.to(P.el, fe + 1, fe + 10, { x: 0 }, "power2.inOut"); });
        if (grew) S.to(bar, fe + 1, fe + 10, { width: b0 }, "power2.inOut");
      };
      return { tiles, back, size: fs };
    };
    R.hideSlot = (f) => { S.set(slot, f, { autoAlpha: 0 }); slotOn = false; return R; };
    R.showSlot = (f) => { slotOn = true; S.set(slot, f, { autoAlpha: 1, x: nextX }); return R; };
    return R;
  });

  // ------------------------------------------------------------------ the board (clipboard)
  /* S.board({rows: [{label, pct, kind, em, token, fig}], x, y, over: rail, label: 80, fig, track: 560, sign, top})
     One row per candidate: label slip, bar inked in a track to scale (100 % = `track` px), figure (JetBrains Mono).
     A row labelled 其餘 is grey. em: the character a single-character candidate is (shown inside its word).
     sign: "fixed" (on from the start) | "build" (its halves land with board.sign(f1, f2)) | false.
     over: a rail — the board is placed directly above its slot (label column over the slot), clear of y ≥ 900. */
  D.def("board", function (S, o) {
    const L = o.label || 80, F = o.fig || L, T = o.track || 560;
    const rows = o.rows.map((r) => Object.assign({ kind: r.label === "其餘" ? "grey" : "ink", fig: r.pct.toFixed(1) + "%" }, r));
    const sd = rows.map((r) => D.slipDims(r.label, L, "black"));
    const labW = Math.max(...sd.map((d) => d.w), D.slipDims("其餘", L).w);
    const figW = Math.max(...rows.map((r) => D.tw(r.fig, F, "mono")));
    const pad = 26, gapA = 28, gapB = 24, rowH = sd[0].h, rowGap = o.rowGap == null ? (rows.length >= 5 ? 8 : Math.round(L * 0.2)) : o.rowGap;
    const pitch = rowH + rowGap, sign = o.sign || false, top0 = sign ? 54 : 22, rulerH = o.rulerH || (rows.length >= 5 ? 56 : 60);
    const W = Math.round(pad + labW + gapA + T + gapB + figW + pad);
    const Hh = top0 + rulerH + rows.length * pitch - rowGap + 18;
    let x = o.right != null ? 1920 - o.right - W : o.x, y = o.y;
    if (o.over) {
      const sb = o.over.slotBox();
      if (x == null) x = D.clamp(sb.x + sb.w / 2 - pad - labW / 2, 30, 1890 - W);
      if (y == null) y = Math.max(o.top || 100, Math.round(sb.y - (o.over.barH - o.over.tuck) * o.over.state.sc - 14 - Hh));
    }
    x = x || 0; y = y || 0;
    const el = D.mk("div", "dk-board", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 30 });
    const B = D.handle(S, el, { x, y, w: W, h: Hh }, { hidden: !o.shown });
    Object.assign(B, { x, y, w: W, h: Hh, L, F, T, pitch, rowH, rowsData: rows, rows: [], labelCx: x + pad + labW / 2 });
    // the clip bites only the top 14 px of the sheet, above the ruler's numbers
    if (!o.sign) D.mk("div", "dk-clip", el, { left: W / 2 - 110, top: -40, width: 220, height: 54, zIndex: 4 });
    const tx = pad + labW + gapA, ry = top0 + rulerH;
    B.trackX = tx;
    // ruler 0–50–100 along the top of the tracks (labels 40 px), guides at 50 and 100 through the rows
    const rul = D.svgBox(el, tx - 20, top0 - 4, T + 40, rulerH, 2);
    D.sv("path", { d: `M 20 ${rulerH - 8} H ${T + 20}`, style: `stroke:${C.ink};stroke-width:3;fill:none` }, rul.svg);
    [0, 25, 50, 75, 100].forEach((p) => {
      const xx = 20 + (T * p) / 100, big = p % 50 === 0;
      D.sv("path", { d: `M ${xx} ${rulerH - 8} V ${rulerH - (big ? 26 : 18)}`, style: `stroke:${C.ink};stroke-width:3;fill:none` }, rul.svg);
    });
    [0, 50, 100].forEach((p) => {
      const t = String(p), w = D.tw(t, 40, "mono");
      D.mk("div", "dk-txt dk-mono", el, { left: tx + (T * p) / 100 - w / 2, top: top0 - 4, fontSize: 40, zIndex: 3 }, t);
    });
    [50, 100].forEach((p) => D.mk("i", "dk-guide", el, { left: tx + (T * p) / 100 - 1.5, top: ry - 6, height: Hh - ry - 14, zIndex: 1 }));
    // rows
    rows.forEach((r, i) => {
      const gy = ry + i * pitch;
      const grp = D.mk("div", "dk-abs", el, { left: 0, top: gy, width: W, height: rowH, zIndex: 5 });
      const s = D.slipEl(grp, { text: r.label, size: L, em: r.em, kind: r.kind === "grey" ? "grey" : r.kind === "amber" ? "amber" : "paper", x: pad, y: 0, z: 6 });
      const lab = slipMethods(S, D.handle(S, s.el, { x: pad, y: 0, w: s.d.w, h: s.d.h }), s, r.kind === "grey" ? "grey" : "paper");
      const th = Math.round(rowH * 0.52), tyy = Math.round((rowH - th) / 2);
      const track = D.mk("div", "dk-track", grp, { left: tx - 3, top: tyy - 3, width: T, height: th, boxSizing: "content-box", zIndex: 4 });
      const fill = D.mk("div", "dk-fill" + (r.kind === "grey" ? " grey" : r.kind === "amber" ? " amber" : ""), track, { width: T });
      S.init(fill, { scaleX: o.inked ? r.pct / 100 : 0 });
      const fig = D.mk("div", "dk-txt dk-mono", grp, { left: tx + T + gapB, top: Math.round((rowH - F) / 2) + 2, fontSize: F, zIndex: 4 }, D.esc(r.fig));
      const figH = D.handle(S, fig, { x: tx + T + gapB, y: 0, w: figW, h: F }, { hidden: !o.inked });
      const R = { i, lab, fill, fig: figH, grp, track, label: r.label, em: r.em, token: r.token || r.em || r.label, pct: r.pct, size: L, y: gy };
      R.box = () => ({ x: B.x + pad, y: B.y + gy, w: s.d.w, h: s.d.h, size: L });
      // a single-character candidate leaves its word: the token slip starts on the em character
      if (r.em) {
        const pre = D.tw(r.label.slice(0, r.label.indexOf(r.em)), L, "black");
        R.tokenBox = () => {
          const td = D.slipDims(r.em, L);
          return { x: B.x + pad + s.d.pad + pre - td.pad + 3, y: B.y + gy, w: td.w, h: td.h, size: L };
        };
        const emEl = s.text.querySelector(".em");
        R.lift = (f) => S.set(emEl, f, { opacity: 0 });
      }
      R.choose = (f) => { lab.amber(f); S.to(fill, f - 2, f, { backgroundColor: C.amber }, "none"); };
      B.rows.push(R);
    });
    B.row = (i) => B.rows[i];
    /** ink row i's bar across [f0, f1]; its figure prints as the bar finishes */
    B.ink = function (i, f0, f1) {
      const R = B.rows[i];
      S.to(R.fill, f0, f1, { scaleX: R.pct / 100 }, "power1.out");
      R.fig.in(f1 + 4, "print", { dur: 4 });
      return B;
    };
    /** ink every row in turn from f0 (bar time ∝ its figure, 5–18 frames); returns the frame the last figure is on */
    B.inkAll = function (f0, gap) {
      let f = f0;
      B.rows.forEach((R, i) => { const n = Math.round(D.clamp(4 + R.pct * 0.15, 5, 18)); B.ink(i, f, f + n); f += n + (gap == null ? 2 : gap); });
      return f + 2;
    };
    B.choose = (i, f) => { B.rows[i].choose(f); return B; };
    /** the bar of the row being discussed turns amber (label stays paper) */
    B.discuss = (i, f) => { S.to(B.rows[i].fill, f - 2, f, { backgroundColor: C.amber }, "none"); return B; };
    /** row i's figure changes to pct across [f0, f1] (bar to scale); the new figure prints on f1 */
    B.setRow = function (i, pct, f0, f1, figText) {
      const R = B.rows[i], t = figText || pct.toFixed(1) + "%";
      S.to(R.fill, f0, f1, { scaleX: pct / 100 }, "power2.inOut");
      const e = D.mk("div", "dk-txt dk-mono", R.grp, { left: R.fig.box.x, top: Math.round((rowH - F) / 2) + 2, fontSize: F, zIndex: 4 }, D.esc(t));
      R.fig.hide(f0);
      const N = D.handle(S, e, R.fig.box, { hidden: true });
      N.in(f1, "print", { dur: 4 });
      R.fig = N; R.pct = pct;
      return B;
    };
    /** move row i to slot k (0 = top) across [f0, f1] */
    B.moveRow = (i, k, f0, f1, ease) => { S.to(B.rows[i].grp, f0, f1, { y: (k - i) * pitch }, ease || "power3.out"); return B; };
    /** every row turns hollow on f (unknown: dashed outlines, no bars, no figures) */
    B.hollow = function (f) {
      B.rows.forEach((R) => { R.lab.hollow(f, true); S.set(R.fill, f, { autoAlpha: 0 }); R.fig.hide(f); S.set(R.track, f, { borderStyle: "dashed" }); });
      return B;
    };
    // the fixed sign on the frame: 接這個字的機率 ≠「這句話是真的」的機率 (40 px). The quotes are needed:
    // without them the second half parses as 這句話是「真的機率」 (review round 1, 2026-12-08). 40 px keeps
    // the plate the width it had at 44 px without the quotes.
    if (sign) {
      const a = "接這個字的機率", b = " ≠「這句話是真的」的機率", fs = 40;
      const wA = D.tw(a, fs, "bold"), wB = D.tw(b, fs, "bold"), pw = Math.round(wA + wB + 48), ph = 62;
      const plate = D.mk("div", "dk-signplate dk-bold", el, { left: Math.round((W - pw) / 2), top: -32, width: pw, height: ph, fontSize: fs, zIndex: 8 });
      const sa = D.mk("div", "dk-txt", plate, { left: 24, top: 6, fontSize: fs }, a);
      const sb2 = D.mk("div", "dk-txt", plate, { left: 24 + wA, top: 6, fontSize: fs }, D.esc(b));
      B.signEl = plate;
      // the plate as a handle (board-local box), e.g. B.signH.out(f, "print") / in(f, "print") when a pulled-back
      // shot would take it under 30 px (episode 3, group D)
      B.signH = D.handle(S, plate, { x: Math.round((W - pw) / 2), y: -32, w: pw, h: ph });
      if (sign === "build") { S.init([sa, sb2], { autoAlpha: 0 }); S.init(plate, { autoAlpha: 0 }); }
      /** the plate is set down IN PLACE on the board's top edge with its first half, complete on f1 (from 1.08×,
          5 frames; it no longer drops from 40 px above, where it passed under the source tag: episode 3, group A);
          the second half is a hard hit on f2 */
      B.sign = function (f1, f2) {
        S.init(sb2, { transformOrigin: "0% 50%" });   // the second half pops out from its left edge, away from the first
        S.set(plate, f1 - 5, { autoAlpha: 1, y: 0, scale: 1.08 }); S.set(sa, f1 - 5, { autoAlpha: 1 });
        S.to(plate, f1 - 5, f1, { scale: 1 }, "power2.out");
        S.set(sb2, f2, { autoAlpha: 1, scale: 1.25 }); S.to(sb2, f2, f2 + 3, { scale: 1 }, "power2.out");
        return B;
      };
    }
    /** a pointer at the board's left edge: to(i, f) · waver(f0, f1, [rows], seed) · hop(f) · lock(i, f) */
    B.pointer = function () {
      const pw = 54, ph = 60;
      const p = D.mk("div", "dk-abs", el, { left: -pw - 4, top: 0, width: pw, height: ph, zIndex: 9 },
        `<svg width="${pw}" height="${ph}" viewBox="0 0 54 60" style="overflow:visible"><path d="M 4 4 L 50 30 L 4 56 Z" fill="${C.paper}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/></svg>`);
      const yOf = (i) => ry + i * pitch + (rowH - ph) / 2;
      const P = D.handle(S, p, { x: -pw, y: 0, w: pw, h: ph }, { hidden: true });
      P.to = (i, f, n) => { S.to(p, f - (n || 5), f, { y: yOf(i) }, "power3.out"); return P; };
      P.at = (i, f) => { S.set(p, f, { autoAlpha: 1, y: yOf(i) }); return P; };
      P.waver = (f0, f1, list, seed) => {
        const r = D.rng(seed || 3); let f = f0, k = 0;
        while (f + 6 <= f1) { const i = list[Math.floor(r() * list.length) % list.length]; const n = 5 + Math.floor(r() * 4); S.to(p, f, f + n, { y: yOf(i) + (r() - 0.5) * 10 }, "sine.inOut"); f += n; k++; }
        return P;
      };
      P.hop = (f) => { S.to(p, f - 6, f, { x: -60, y: "-=50" }, "power2.out"); return P; };
      P.lock = (i, f) => { P.to(i, f, 4); S.to(p, f, f + 3, { scale: 1.15 }, "power2.out"); S.to(p, f + 3, f + 6, { scale: 1 }, "power2.out"); return P; };
      S.init(p, { y: yOf(0) });
      return P;
    };
    return B;
  });

  // ------------------------------------------------------------------ the wheel
  /* S.wheel({x, y, r: 250, slices: [{label, pct, kind}], start: 0}) — a flat spinner disc seen from above, slices to
     scale clockwise from the pointer (top), labels level (they counter-rotate). (x, y) = centre in world px.
     spin(f0, f1, {to: i, turns: 3}) stops with slice i under the pointer on f1 and paints it amber.
     A slice narrower than 60° takes a two-line label.
     dashed: true — the wheel that is not there yet: slices, rim, hub and pointer as dashed outlines with no fill and no
     shadow, labels in the outline colour (paper on the mat; onPaper: true for ink on a card). */
  D.def("wheel", function (S, o) {
    const r = o.r || 250, cx = o.x || 960, cy = o.y || 540, size = o.size || 44;
    const dsh = !!o.dashed, ln = o.onPaper ? C.ink : C.paper, dash = "stroke-dasharray:14 10;";
    const g = D.mk("div", "dk-abs", S.parent(o), { left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, zIndex: o.z || 25 });
    const H = D.handle(S, g, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r }, { hidden: o.hidden });
    const disc = D.mk("div", "dk-abs", g, { width: 2 * r, height: 2 * r, borderRadius: "50%", boxShadow: dsh ? "none" : `10px 12px 0 ${C.shadow}`, zIndex: 1 });
    const rot = D.mk("div", "dk-abs", g, { width: 2 * r, height: 2 * r, zIndex: 2 });
    D.allow(rot, "allow-orbit");
    const sv = D.sv("svg", { width: 2 * r, height: 2 * r, viewBox: `0 0 ${2 * r} ${2 * r}`, class: "dk-svg" }, rot);
    const tot = o.slices.reduce((a, s) => a + s.pct, 0);
    let a = 0;
    const P = (ang, rr) => [r + rr * Math.sin((ang * Math.PI) / 180), r - rr * Math.cos((ang * Math.PI) / 180)];
    const slices = o.slices.map((s, i) => {
      const span = (360 * s.pct) / tot, a0 = a, a1 = a + span; a = a1;
      const p0 = P(a0, r - 2), p1 = P(a1, r - 2), large = span > 180 ? 1 : 0;
      const fill = s.kind === "grey" || s.label.startsWith("其餘") ? C.grey : s.kind === "amber" ? C.amber : C.paper;
      // dashed: the slice has no outline of its own (two dashed edges on one line read as a solid one); each
      // boundary is drawn once as a dashed radius, the rim as a dashed circle
      const path = D.sv("path", { d: `M ${r} ${r} L ${p0[0]} ${p0[1]} A ${r - 2} ${r - 2} 0 ${large} 1 ${p1[0]} ${p1[1]} Z`, style: dsh ? `fill:none;stroke:none` : `fill:${fill};stroke:${C.ink};stroke-width:4;stroke-linejoin:round` }, sv);
      if (dsh && o.slices.length > 1) D.sv("path", { d: `M ${r} ${r} L ${p0[0]} ${p0[1]}`, style: `fill:none;stroke:${ln};stroke-width:4;stroke-linecap:round;${dash}` }, sv);
      return { path, a0, a1, mid: (a0 + a1) / 2, span, s };
    });
    D.sv("circle", { cx: r, cy: r, r: r - 2, style: dsh ? `fill:none;stroke:${ln};stroke-width:5;${dash}` : `fill:none;stroke:${C.ink};stroke-width:5` }, sv);
    D.sv("circle", { cx: r, cy: r, r: 22, style: dsh ? `fill:none;stroke:${ln};stroke-width:4;stroke-dasharray:8 6` : `fill:${C.teal};stroke:${C.ink};stroke-width:4` }, sv);
    // level labels: name (Noto Black) and figure (mono); two lines in a narrow slice
    const labels = slices.map((q) => {
      const parts = q.s.label.split(" "), two = q.span < 60;
      const nm = parts[0], fg = parts.slice(1).join(" ");
      const w = two ? Math.max(D.tw(nm, size, "black"), D.tw(fg, size, "mono")) : D.tw(nm, size, "black") + D.tw(" " + fg, size, "mono");
      const h = two ? size * 2.15 : size * 1.1;
      const rr = q.span > 180 ? r * 0.5 : q.span < 60 ? r * 0.72 : r * 0.64;  // a narrow slice is widest near the rim
      const c = P(q.mid, rr);
      const e = D.mk("div", "dk-abs", rot, { left: c[0] - w / 2, top: c[1] - h / 2, width: Math.ceil(w) + 2, height: h, zIndex: 3, lineHeight: 1.05, whiteSpace: "nowrap", textAlign: "center" },
        `<span class="dk-black" style="font-size:${size}px">${D.esc(nm)}</span>${two ? "<br>" : " "}<span class="dk-mono" style="font-size:${size}px">${D.esc(fg)}</span>`);
      D.allow(e, "allow-orbit");
      if (dsh) e.style.color = ln;
      return e;
    });
    // the fixed pointer at the top
    const pt = D.mk("div", "dk-abs", g, { left: r - 34, top: -40, width: 68, height: 76, zIndex: 5 }, dsh
      ? `<svg width="68" height="76" viewBox="0 0 68 76" style="overflow:visible"><path d="M 6 4 H 62 L 34 72 Z" fill="none" stroke="${ln}" stroke-width="4" stroke-linejoin="round" stroke-dasharray="10 7"/></svg>`
      : `<svg width="68" height="76" viewBox="0 0 68 76" style="overflow:visible"><path d="M 6 4 H 62 L 34 72 Z" fill="${C.ink}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/><path d="M 16 12 H 52 L 34 56 Z" fill="${C.teal}"/></svg>`);
    let angle = o.start || 0;
    S.init(rot, { rotation: angle, transformOrigin: "50% 50%" });
    S.init(labels, { rotation: -angle, transformOrigin: "50% 50%" });
    Object.assign(H, { r, cx, cy, slices, labels, rotEl: rot, pointerEl: pt });
    /** spin across [f0, f1], decelerating to stop with slice `to` under the pointer; it turns amber on f1 */
    H.spin = function (f0, f1, oo) {
      oo = oo || {};
      const q = slices[oo.to || 0], turns = oo.turns == null ? 3 : oo.turns;
      const off = oo.offset || 0;
      let target = -q.mid + off;
      while (target <= angle) target += 360;
      target += 360 * (turns - 1);
      S.to(rot, f0, f1, { rotation: target }, oo.ease || "power3.out");
      S.to(labels, f0, f1, { rotation: -target }, oo.ease || "power3.out");
      angle = target;
      if (oo.paint !== false) S.to(q.path, f1, f1 + 2, { fill: C.amber }, "none");
      return H;
    };
    /** slice i pulses once (outline and label), peaking on f */
    H.pulseSlice = (i, f) => { S.to(slices[i].path, f - 3, f, { strokeWidth: 10 }, "power2.out"); S.to(slices[i].path, f, f + 6, { strokeWidth: 4 }, "power2.inOut"); S.to(labels[i], f - 3, f, { scale: 1.12 }, "power2.out"); S.to(labels[i], f, f + 6, { scale: 1 }, "power2.inOut"); return H; };
    /** repaint slice i ("paper" | "amber" | "grey") on f */
    H.paint = (i, f, k) => { S.to(slices[i].path, f - 2, f, { fill: COL[k] || k }, "none"); return H; };
    return H;
  });
})();
