/* desk-exam.js — shared objects for exam and sorting scenes (added 2026-12-15):
   the sorting tray and its small cell, the 沒有 stamp, the guess card with a dial, and the magnifier that shows the
   picture enlarged. Opt-in: G.add_script("assets/desk/desk-exam.js") in build.py (after the library, like
   desk-room.js). Documented in the kit's references/library.md ("Exam parts").
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. Calls that change
   a pile (add, send, lift, back, count) must be made in time order: the tray keeps its state as the script runs. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });
  const LABEL = () => D.photoLabel || "AI 生成的測試畫面";
  const labelOf = (o) => (D.photoLabelOf ? D.photoLabelOf(o) : typeof o.label === "string" ? o.label : LABEL());

  /** a rounded-rectangle path (x, y, w, h, r) for an SVG stroke that is drawn on with stroke-dashoffset */
  const rrPath = (x, y, w, h, r) => `M ${x + r} ${y} H ${x + w - r} A ${r} ${r} 0 0 1 ${x + w} ${y + r} V ${y + h - r} A ${r} ${r} 0 0 1 ${x + w - r} ${y + h} H ${x + r} A ${r} ${r} 0 0 1 ${x} ${y + h - r} V ${y + r} A ${r} ${r} 0 0 1 ${x + r} ${y} Z`;
  /** the discussion rim round a w × h box in `parent` at (x, y): 8 px, its inner edge 6 px outside, radius 16 */
  function rimOn(S, parent, x, y, w, h, color) {
    const m = 14, s = D.svgBox(parent, x - m, y - m, w + 2 * m, h + 2 * m, 12);
    const p = D.sv("path", { d: rrPath(4, 4, w + 20, h + 20, 16), pathLength: 1, style: `fill:none;stroke:${color || C.ink};stroke-width:8;stroke-dasharray:1 1.2;stroke-dashoffset:1` }, s.svg);
    return {
      el: s.box,
      draw: (f) => { if (f <= 0) S.init(p, { strokeDashoffset: 0 }); else S.to(p, f - 4, f, { strokeDashoffset: 0 }, "power2.out"); },
      clear: (f) => S.to(p, f - 4, f, { strokeDashoffset: -1.1 }, "power2.in"),
    };
  }
  /** a number tile that can change its figure: one element per figure, swapped on the frame (seek-safe; a tap) */
  function tileSwap(S, parent, o) {
    const made = {}, list = [];
    let cur = null;
    const get = (t) => {
      if (made[t]) return made[t];
      let el;
      if (o.hollow) {
        const sz = o.size, col = o.onPaper ? C.ink : C.paper;
        const w = Math.round(D.tw(t, sz, "mono") + sz * 0.9), h = Math.round(sz * 1.5);
        el = D.mk("div", "dk-abs dk-mono", parent, { left: o.x, top: o.y, width: w, height: h, fontSize: sz, lineHeight: 1, border: `3px dashed ${col}`, borderRadius: "8px", color: col, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: o.z || 6 }, D.esc(t));
        el._w = w;
      } else { const T = D.numTileEl(parent, { text: t, size: o.size, x: o.x, y: o.y, z: o.z || 6 }); el = T.el; el._w = T.w; }
      S.init(el, { autoAlpha: 0, transformOrigin: "0% 50%" });
      list.push(el);
      return (made[t] = el);
    };
    return {
      show(t, f, tap) {
        const el = get(String(t));
        if (el === cur) return el;
        const fa = Math.max(0, tap === false || f <= 0 ? f : f - 3);
        if (cur) S.set(cur, fa, { autoAlpha: 0 });
        S.set(el, fa, { autoAlpha: 1, scale: tap === false || f <= 0 ? 1 : 1.15 });
        if (tap !== false && f > 0) S.to(el, f - 3, f, { scale: 1 }, "power2.out");
        cur = el;
        return el;
      },
      hide(f) { if (cur) S.set(cur, f, { autoAlpha: 0 }); cur = null; },
      get cur() { return cur; },
      els: list,
    };
  }

  // ------------------------------------------------------------------ the sorting tray
  const CELLS = ["抓到", "漏報", "誤報", "正確沒報"];
  const ALIAS = { hit: 0, miss: 1, fa: 2, falseAlarm: 2, ok: 3, quiet: 3 };
  const CXY = [[284, 92], [864, 92], [284, 366], [864, 366]], CW = 560, CHh = 258, TW = 1440, TH = 640;
  const ci = (c) => {
    const k = typeof c === "number" ? c : CELLS.indexOf(c) >= 0 ? CELLS.indexOf(c) : ALIAS[c];
    if (k == null || k < 0 || k > 3) throw new Error(`sortTray: no cell "${c}" (抓到 漏報 誤報 正確沒報, or 0–3)`);
    return k;
  };
  const FANS = { 1: true, 2: true };   // the error cells fan their prints (two at most) so each id reads
  /* S.sortTray({x, y, scale: 1, rows: [5, 8], heads: ["真的有", "真的沒有"], cols: ["響了", "沒響"], names: true,
     tiles: true, count: true, label: true | "<text>" | false, labelSize: 40, piles: {抓到: [{src, id, grade}], …},
     minScale, hidden, z, parent}) — the episode's 2 × 2 tray (builder-spec "Sorting tray"): 1440 × 640 object px
     placed at world (x, y) with `scale` (its words read ≥ 40 px from 0.72 up). Cells 抓到 漏報 誤報 正確沒報 (or 0–3,
     hit miss fa ok). A cell with no print is a dashed ink outline with no fill; it fills on the frame its first
     print lands. Tiles read `n ／ d` (d = its row's count) and follow the piles (count: false to set them yourself).
     The label tape keeps labelSize px on screen at any scale (on the top edge at object x 24; where the tape would
     reach the 響了 head it sits above the edge instead).
       add(spec, cell, f, {from: {sheet, i} | {x, y, w} | handle, dur: 12, hide: handle}) — a pile print (S.print w
         100, id 56, no label) lands on f in the cell's next place; `from` = where it starts: {sheet: G, i} (contact
         sheet G's print i, which is put away as it sets off; the sheet's ids, key chips, tabs and label it flies over
         go for the frames it covers them), or a world box (it shrinks from that size as it travels; `hide` is put
         away as it sets off); without from it drops in (5 frames). Ids of pile prints a flying print crosses (add,
         send, lift) go for the frames they are crossed. An id shown and covered again within 24 frames never shows.
         f ≤ 0: there from frame 0. spec.grade "right" | "wrong" puts the grade mark on it. Returns the print.
       send(id, cell, f0, f1) — a print slides from its pile to another cell (both piles re-lay)
       lift(id, f0, f1, {x, y, w, label: true}) — the print rises out of its pile and travels until its picture is w
         wide with the print's top-left at world (x, y); on f1 it is swapped for a S.print made at that size (with
         its label tape and grade mark); returns that print. Its place in the pile is kept (counts unchanged).
       back(id, f0, f1) — the lifted print returns to its place.
       name(cell, f) — the cell's name prints in (names: false or a list of the named cells keeps the others off)
       tile(cell, f) / count(cell, n, f) — the tile shows / changes to n ／ d (a 3-frame tap)
       chip(cell, text, f) — a term chip (mono, ≥ 44 px: 40 / minScale) at cell px (150, 14), printed in; returns it
       rim(cell, f) / unrim(cell, f) — the 8 px discussion rim draws on (4 frames) / off
       pulse(cell, f) — the cell (and its prints) beats 1 → 1.03 → 1, peaking on f (10 frames)
       move(f0, f1, {x, y, scale}) — the whole tray slides and scales (the label tape keeps its size)
     Positions (world px, as of the last move): cellBox(c), rowBox(r), colBox(c), toWorld(x, y); .items[id] =
     {P, cell}; .cells[k] = {el, bg, dash, nameEl, rimEl}; .s (scale), .w, .h. */
  D.def("sortTray", function (S, o) {
    o = o || {};
    const s0 = o.scale || 1, rows = o.rows || [5, 8], heads = o.heads || ["真的有", "真的沒有"], cols = o.cols || ["響了", "沒響"];
    const st = { x: o.x || 0, y: o.y || 0, s: s0 };
    const g = D.mk("div", "dk-abs", S.parent(o), { left: st.x, top: st.y, width: Math.round(TW * s0), height: Math.round(TH * s0), zIndex: o.z || 20 });
    const inner = D.mk("div", "dk-abs", g, { left: 0, top: 0, width: TW, height: TH });
    S.init(inner, { transformOrigin: "0 0", scale: s0 });
    D.mk("div", "dk-metal", inner, { left: 0, top: 0, width: TW, height: TH, borderRadius: "14px", boxShadow: SH(10, 12) });
    [[22, 22], [TW - 22, 22], [22, TH - 22], [TW - 22, TH - 22]].forEach(([x, y]) => D.mk("i", "dk-screw", inner, { left: x - 9, top: y - 9, width: 18, height: 18, background: C.teal, zIndex: 2 }));
    [[cols[0], 564], [cols[1], 1144]].forEach(([t, cx]) => D.mk("div", "dk-txt dk-black", inner, { left: cx - D.tw(t, 60, "black") / 2, top: 16, fontSize: 60, zIndex: 90 }, D.esc(t)));
    [0, 1].forEach((r) => {
      const cy = r ? 495 : 221;
      D.mk("div", "dk-txt dk-black", inner, { left: 32, top: cy - 66, fontSize: 60, zIndex: 90 }, D.esc(heads[r]));
      D.mk("div", "dk-txt dk-mono", inner, { left: 32, top: cy + 6, fontSize: 60, zIndex: 90 }, D.esc(String(rows[r])));
    });
    const named = (k) => (o.names === false ? false : Array.isArray(o.names) ? o.names.map(ci).includes(k) : true);
    const tiled = (k) => (o.tiles === false ? false : Array.isArray(o.tiles) ? o.tiles.map(ci).includes(k) : true);
    const cells = CXY.map(([x, y], k) => {
      const el = D.mk("div", "dk-abs", inner, { left: x, top: y, width: CW, height: CHh, zIndex: 4 });
      S.init(el, { transformOrigin: "50% 50%" });
      const bg = D.mk("div", "dk-abs", el, { left: 0, top: 0, width: CW, height: CHh, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "10px" });
      const dash = D.mk("div", "dk-abs", el, { left: 0, top: 0, width: CW, height: CHh, border: `4px dashed ${C.ink}`, borderRadius: "10px" });
      // the cell's words lie on a layer of their own above every print (a print travelling over a cell passes under
      // its name, tile and chip, so none of them is ever covered); the cell's metal and rim stay under the piles
      const tx = D.mk("div", "dk-abs", inner, { left: x, top: y, width: CW, height: CHh, zIndex: 90 });
      S.init(tx, { transformOrigin: "50% 50%" });
      const nameEl = D.mk("div", "dk-txt dk-black", tx, { left: 18, top: 14, fontSize: 60, zIndex: 3 }, D.esc(CELLS[k]));
      const nameH = D.handle(S, nameEl, { x: 18, y: 14, w: D.tw(CELLS[k], 60, "black"), h: 60 }, { hidden: !named(k) });
      const tiles = tileSwap(S, tx, { size: 56, x: 18, y: 92, z: 5 });
      const rim = rimOn(S, el, 0, 0, CW, CHh);
      return { el, tx, bg, dash, nameEl, nameH, tiles, rimEl: rim.el, rim, ids: [], filled: false };
    });
    const T = Object.assign(H0(S, g, st.x, st.y, TW * s0, TH * s0, o), { cells, items: {}, w: TW * s0, h: TH * s0, inner });
    Object.defineProperty(T, "s", { get: () => st.s });
    const den = (k) => rows[k < 2 ? 0 : 1];
    const fillState = (k, f) => {
      const want = cells[k].ids.length > 0;
      if (want === cells[k].filled && f > 0) return;
      cells[k].filled = want;
      S.set(cells[k].bg, Math.max(0, f), { autoAlpha: want ? 1 : 0 });
      S.set(cells[k].dash, Math.max(0, f), { autoAlpha: want ? 0 : 1 });
    };
    cells.forEach((c, k) => { S.init(c.bg, { autoAlpha: 0 }); });
    const auto = o.count !== false;
    const tileTo = (k, f, tap) => cells[k].tiles.show(`${cells[k].ids.length} ／ ${den(k)}`, f, tap);
    cells.forEach((c, k) => { if (tiled(k)) tileTo(k, 0, false); });

    // ---- the label tape: labelSize px on screen at any scale; lifted above the edge where it would reach 響了
    let tape = null, tape0 = null;
    const tapeAt = (s) => {
      const left = Math.round(24 * s), clash = 24 + tape.w / s > 504 - 6;
      return { left, top: clash ? Math.round(16 * s - 4 - tape.h) : -Math.round(tape.h / 2) };
    };
    if (o.label !== false) {
      tape = D.tape(S, { text: labelOf(o), size: o.labelSize || 40, face: "bold", parent: g, x: 0, y: 0, z: 8 });
      tape0 = tapeAt(s0);
      tape.el.style.left = D.px(tape0.left); tape.el.style.top = D.px(tape0.top);
      tape.box.x = tape0.left; tape.box.y = tape0.top;
    }
    T.tape = tape;

    // ---- piles
    const slot = (k, j, n) => {
      const [x, y] = CXY[k];
      if (FANS[k] && n <= 2) return { x: x + 318 + 90 * j, y: y + 88 };
      const q = Math.min(j, 3);
      return { x: x + 374 + 12 * q, y: y + 34 + 12 * q };
    };
    const idShows = (k, j, n) => (FANS[k] && n <= 2) || j === n - 1;
    const it = T.items;
    /* a travelling print covers what it passes over: every pile id it crosses (and, for a flight from a contact sheet,
       the sheet's ids, key chips, answer tabs and label) is taken off on the first frame it is crossed and comes back
       on the frame after the last (the check reads text under an opaque print as hidden). rectAt(f) → the moving
       print's world box [x0, y0, x1, y1] on frame f. Ids the move ends on (a pile it lands on) are left to the pile. */
    const ovl = (a, r) => a[0] < r[2] && a[2] > r[0] && a[1] < r[3] && a[3] > r[1];
    const guard = (mover, f0, f1, rectAt, extra) => {
      const texts = [];
      Object.keys(it).forEach((id) => {
        const J = it[id];
        if (id === mover || J.out || !J.P.idEl || !J.idVis) return;
        const a = T.toWorld(J.home.x + J.pos.x + J.P.idBox.x, J.home.y + J.pos.y + J.P.idBox.y);
        texts.push({ el: J.P.idEl, r: [a.x, a.y, a.x + J.P.idBox.w * st.s, a.y + J.P.idBox.h * st.s] });
      });
      (extra || []).forEach((t) => texts.push(t));
      texts.forEach((t) => {
        let a = null, b = null;
        for (let f = f0; f <= f1; f++) if (ovl(rectAt(f), t.r)) { if (a == null) a = f; b = f; }
        if (a == null) return;
        S.set(t.el, Math.max(0, a), { autoAlpha: 0 });
        if (b < f1) S.set(t.el, b + 1, { autoAlpha: 1 });
      });
    };
    // the texts of a contact sheet (world boxes), but print i's own
    const sheetTexts = (G, i) => {
      const out = [];
      G.prints.forEach((Q, j) => {
        if (j === i) return;
        const c = G.cell(j);
        if (Q.idEl && Q.idBox) out.push({ el: Q.idEl, r: [c.x + Q.idBox.x, c.y + Q.idBox.y, c.x + Q.idBox.x + Q.idBox.w, c.y + Q.idBox.y + Q.idBox.h] });
        [Q.keyH, Q.answerH].forEach((K) => { if (K) out.push({ el: K.el, r: [c.x + K.box.x + 3, c.y + K.box.y + 3, c.x + K.box.x + 3 + K.box.w, c.y + K.box.y + 3 + K.box.h] }); });
      });
      if (G.tape) { const b = G.tape.box, x = G.box.x + b.x, y = G.box.y + b.y; out.push({ el: G.tape.el, r: [x, y, x + G.tape.w, y + G.tape.h] }); }
      return out;
    };
    // the world box of tray print I at transform (x, y, scale k), origin top-left
    const boxAt = (I, x, y, k) => { const a = T.toWorld(I.home.x + x, I.home.y + y); return [a.x, a.y, a.x + I.P.w * k * st.s, a.y + I.P.h * k * st.s]; };
    const lerpAt = (f0, f1, ease, f) => gsap.parseEase(ease)(D.clamp((f - f0) / Math.max(1, f1 - f0), 0, 1));
    const placeOf = (id) => { const I = it[id]; return { x: I.home.x + I.pos.x, y: I.home.y + I.pos.y }; };
    // re-lay cell k across [f0, f1]: every print not in `skip` goes to its place; ids shown / hidden as they are covered
    const relay = (k, f0, f1, skip) => {
      const ids = cells[k].ids, n = ids.length;
      ids.forEach((id, j) => {
        const I = it[id], p = slot(k, j, n), vis = idShows(k, j, n);
        if (id !== skip && !I.out) {
          const at = { x: p.x - I.home.x, y: p.y - I.home.y };
          if (at.x !== I.pos.x || at.y !== I.pos.y) {
            if (f1 <= 0) S.init(I.P.el, at); else S.to(I.P.el, f0, f1, at, "power2.inOut");
            I.pos = at;
          }
          S.set(I.P.el, Math.max(0, f1), { zIndex: 10 + j });
          if (I.P.idEl && vis !== I.idVis) idTo(I, vis, Math.max(0, vis ? f1 : f0));
        }
      });
    };
    // an id shown, then covered within 0.8 s, is never shown (no one could read it; the check flags it as unread)
    const idTo = (I, vis, f) => {
      S.set(I.P.idEl, f, { autoAlpha: vis ? 1 : 0 });
      if (!vis && I.idShowAt != null && f - I.idShowAt < 24) S.set(I.P.idEl, I.idShowAt, { autoAlpha: 0 });
      I.idShowAt = vis ? f : null;
      I.idVis = vis;
    };
    const toTray = (wx, wy) => ({ x: (wx - st.x) / st.s, y: (wy - st.y) / st.s });
    T.toWorld = (x, y) => ({ x: st.x + x * st.s, y: st.y + y * st.s });
    T.add = (spec, cell, f, oo) => {
      oo = oo || {};
      const k = ci(cell), j = cells[k].ids.length;
      if (it[spec.id]) throw new Error(`sortTray.add: ${spec.id} is already in the tray`);
      cells[k].ids.push(spec.id);
      const n = j + 1, p = slot(k, j, n), z = 10 + j;
      const P = D.print(S, { parent: inner, src: spec.src, id: spec.id, px: spec.px, x: p.x, y: p.y, w: 100, idSize: 56, label: false, z, hidden: f > 0 });
      S.init(P.el, { transformOrigin: "0 0" });
      if (spec.grade) P.grade(spec.grade, 0);
      const I = (it[spec.id] = { P, cell: k, home: p, pos: { x: 0, y: 0 }, idVis: true, out: false });
      if (f <= 0) {
        relay(k, 0, 0, spec.id);
        const vis = idShows(k, j, n);
        if (P.idEl && !vis) { S.init(P.idEl, { autoAlpha: 0 }); I.idVis = false; }
      } else {
        const dur = oo.dur || 12, f0 = f - dur;
        if (oo.from) {
          const fs = oo.from.sheet ? oo.from : null;
          const b = fs ? fs.sheet.cell(fs.i) : oo.from.box && oo.from.el ? oo.from.box : oo.from, q = toTray(b.x, b.y), k0 = (b.w || 134 * st.s) / (134 * st.s);
          const sx = q.x - p.x, sy = q.y - p.y;
          S.set(P.el, f0, { autoAlpha: 1, x: sx, y: sy, scale: k0, zIndex: 60 });
          S.to(P.el, f0, f, { x: 0, y: 0, scale: 1 }, "power2.inOut");
          S.set(P.el, f, { zIndex: z });
          const hideH = oo.hide || (fs ? fs.sheet.prints[fs.i] : oo.from.el ? oo.from : null);
          if (hideH) S.set(hideH.el || hideH, f0, { autoAlpha: 0 });
          guard(spec.id, f0, f, (g2) => { const u = lerpAt(f0, f, "power2.inOut", g2); return boxAt(I, sx * (1 - u), sy * (1 - u), k0 + (1 - k0) * u); }, fs ? sheetTexts(fs.sheet, fs.i) : null);
        } else P.in(f, "drop", { dur: 5 });
        if (P.idEl) { S.set(P.idEl, Math.max(0, f0), { autoAlpha: 0 }); I.idVis = false; idTo(I, idShows(k, j, n), f); }
        relay(k, f - 6, f, spec.id);
        // the print it lands on loses its id a few frames before it is covered (the check reads half-covered text)
        cells[k].ids.forEach((id) => { const J = it[id]; if (id !== spec.id && J.P.idEl && !J.idVis) S.set(J.P.idEl, Math.max(0, f - 4), { autoAlpha: 0 }); });
      }
      fillState(k, f);
      if (auto && (tiled(k) || cells[k].tiles.cur)) tileTo(k, f);
      return P;
    };
    T.send = (id, cell, f0, f1) => {
      const I = it[id], a = I.cell, k = ci(cell);
      if (a === k) return T;
      cells[a].ids.splice(cells[a].ids.indexOf(id), 1);
      cells[k].ids.push(id);
      const n = cells[k].ids.length, p = slot(k, n - 1, n), to = { x: p.x - I.home.x, y: p.y - I.home.y };
      const from = Object.assign({}, I.pos);
      guard(id, f0, f1, (g2) => { const u = lerpAt(f0, f1, "power2.inOut", g2); return boxAt(I, from.x + (to.x - from.x) * u, from.y + (to.y - from.y) * u, 1.06); });
      S.set(I.P.el, f0, { zIndex: 60 });
      S.to(I.P.el, f0, f1, to, "power2.inOut");
      S.to(I.P.el, f0, f0 + 4, { scale: 1.06 }, "power2.out");
      S.to(I.P.el, f1 - 4, f1, { scale: 1 }, "power2.in");
      S.set(I.P.el, f1, { zIndex: 10 + n - 1 });
      I.pos = to; I.cell = k;
      if (I.P.idEl) { S.set(I.P.idEl, f0, { autoAlpha: 0 }); I.idShowAt = null; idTo(I, idShows(k, n - 1, n), f1); }
      relay(a, f0, f1);
      relay(k, f1 - 6, f1, id);
      cells[k].ids.forEach((x) => { const J = it[x]; if (x !== id && J.P.idEl && !J.idVis) S.set(J.P.idEl, f1 - 4, { autoAlpha: 0 }); });
      fillState(a, f1); fillState(k, f1);
      if (auto) { if (tiled(a) || cells[a].tiles.cur) tileTo(a, f1); if (tiled(k) || cells[k].tiles.cur) tileTo(k, f1); }
      return T;
    };
    T.lift = (id, f0, f1, t) => {
      t = t || {};
      const I = it[id], P = I.P, w = t.w || 640, k = w / (100 * st.s), bd = 17;
      const q = toTray(t.x + bd, t.y + bd), to = { x: q.x - bd * k - I.home.x, y: q.y - bd * k - I.home.y };
      guard(id, f0, f1, (g2) => { const u = lerpAt(f0 + 4, f1, "power2.inOut", g2); return boxAt(I, I.pos.x + (to.x - I.pos.x) * u, I.pos.y - 10 + (to.y - I.pos.y + 10) * u, Math.max(1.04, 1.04 + (k - 1.04) * u)); });
      S.set(P.el, f0, { zIndex: 70 });
      if (P.idEl) S.set(P.idEl, f0, { autoAlpha: 0 });
      S.to(P.el, f0, f0 + 4, { y: I.pos.y - 10, scale: 1.04 }, "power2.out");
      S.to(P.el, f0 + 4, f1, Object.assign({ scale: k }, to), "power2.inOut");
      S.set(P.el, f1, { autoAlpha: 0 });
      const Q = D.print(S, { src: P.photo.img.getAttribute("src"), id, x: t.x, y: t.y, w, label: t.label == null ? true : t.label, labelSize: t.labelSize, hidden: true, z: t.z || 48, parent: t.parent });
      Q.show(f1);
      if (P.gradeH) Q.grade(P.gradeH.kind, 0);
      I.out = true; I.lifted = Q; I.liftTo = to; I.liftK = k;
      return Q;
    };
    T.back = (id, f0, f1) => {
      const I = it[id], P = I.P;
      if (I.lifted) I.lifted.hide(f0);
      S.set(P.el, f0, { autoAlpha: 1 });
      S.to(P.el, f0, f1, { x: I.pos.x, y: I.pos.y, scale: 1 }, "power2.inOut");
      const j = cells[I.cell].ids.indexOf(id), n = cells[I.cell].ids.length;
      S.set(P.el, f1, { zIndex: 10 + j });
      if (P.idEl && I.idVis) S.set(P.idEl, f1, { autoAlpha: 1 });
      I.out = false; I.lifted = null;
      return T;
    };
    T.name = (cell, f) => { cells[ci(cell)].nameH.in(f, "print"); return T; };
    T.tile = (cell, f) => { tileTo(ci(cell), f); return T; };
    T.count = (cell, n, f) => { const k = ci(cell); cells[k].tiles.show(`${n} ／ ${den(k)}`, f); return T; };
    const chipSize = Math.max(44, Math.ceil(40 / (o.minScale || s0)));
    T.chip = (cell, text, f) => {
      const C2 = D.chip(S, { text, face: "mono", size: chipSize, parent: cells[ci(cell)].tx, x: 150, y: 14, z: 7, hidden: true });
      C2.in(f, "print", { dur: 6 });
      return C2;
    };
    T.rim = (cell, f) => { cells[ci(cell)].rim.draw(f); return T; };
    T.unrim = (cell, f) => { cells[ci(cell)].rim.clear(f); return T; };
    T.pulse = (cell, f, oo) => {
      const k = ci(cell), c = cells[k], m = (oo && oo.k) || 1.03, cc = { x: CXY[k][0] + CW / 2, y: CXY[k][1] + CHh / 2 };
      S.to([c.el, c.tx], f - 5, f, { scale: m }, "power2.out");
      S.to([c.el, c.tx], f, f + 5, { scale: 1 }, "power2.inOut");
      c.ids.forEach((id) => {
        const I = it[id];
        if (I.out) return;
        const p = placeOf(id);
        S.to(I.P.el, f - 5, f, { x: I.pos.x + (m - 1) * (p.x - cc.x), y: I.pos.y + (m - 1) * (p.y - cc.y), scale: m }, "power2.out");
        S.to(I.P.el, f, f + 5, { x: I.pos.x, y: I.pos.y, scale: 1 }, "power2.inOut");
      });
      return T;
    };
    T.move = (f0, f1, v) => {
      const nx = v.x == null ? st.x : v.x, ny = v.y == null ? st.y : v.y, ns = v.scale || st.s;
      S.to(g, f0, f1, { x: nx - (o.x || 0), y: ny - (o.y || 0) }, "power2.inOut");
      if (ns !== st.s) S.to(inner, f0, f1, { scale: ns }, "power2.inOut");
      if (tape) { const a = tapeAt(ns); S.to(tape.el, f0, f1, { x: a.left - tape0.left, y: a.top - tape0.top }, "power2.inOut"); }
      Object.assign(st, { x: nx, y: ny, s: ns });
      return T;
    };
    T.cellBox = (cell) => { const [x, y] = CXY[ci(cell)], a = T.toWorld(x, y); return { x: a.x, y: a.y, w: CW * st.s, h: CHh * st.s }; };
    T.rowBox = (r) => { const a = T.toWorld(24, r ? 366 : 92); return { x: a.x, y: a.y, w: (1424 - 24) * st.s, h: CHh * st.s }; };
    T.colBox = (c) => { const a = T.toWorld(c ? 864 : 284, 16); return { x: a.x, y: a.y, w: CW * st.s, h: (624 - 16) * st.s }; };
    T.pileOf = (cell) => cells[ci(cell)].ids.slice();
    // piles there from frame 0
    if (o.piles) Object.keys(o.piles).forEach((c) => o.piles[c].forEach((sp) => T.add(sp, c, 0)));
    cells.forEach((c, k) => { if (!c.ids.length) fillState(k, 0); });
    return T;
  });

  /* S.trayCell({name, tile, x, y, w: 370, h: 80, size: 44, dashed, onPaper, hollow, hidden, z, parent}) — one tray
     cell, small: the score cards' error row (C, D; on paper: onPaper: true) and S13's 漏了 · 多抓的 (hollow: true,
     the tile a dashed outline: `＿ 項`). Name Black 44 at (16, centred), its tile (a number tile, 44) 14 px after it;
     the cell widens if they need more than w. dashed: the empty cell (dashed outline, no fill; paper dashes and name
     on the mat, ink on paper). count(text, f) — the tile changes (a tap) · fill(f) / empty(f) · rim(f) / unrim(f) ·
     pulse(f). .w .h .nameEl */
  D.def("trayCell", function (S, o) {
    const sz = o.size || 44, th = Math.round(sz * 1.5), nw = D.tw(o.name || "", sz, "black");
    const tile0 = o.tile == null ? "" : String(o.tile), tw0 = tile0 ? D.tw(tile0, sz, "mono") + sz * 0.9 : 0;
    const h = o.h || 80, w = Math.max(o.w || 370, Math.ceil(16 + nw + (tile0 ? 14 + tw0 : 0) + 16));
    const line = o.onPaper ? C.ink : C.paper;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x || 0, top: o.y || 0, width: w, height: h, zIndex: o.z || 30 });
    S.init(e, { transformOrigin: "50% 50%" });
    const bg = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w, height: h, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "10px" });
    const dash = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w, height: h, border: `4px dashed ${line}`, borderRadius: "10px" });
    const nameEl = D.mk("div", "dk-txt dk-black", e, { left: 16, top: Math.round((h - sz) / 2), fontSize: sz, color: C.ink, zIndex: 3 }, D.esc(o.name || ""));
    const tiles = tileSwap(S, e, { size: sz, x: Math.round(16 + nw + 14), y: Math.round((h - th) / 2), hollow: !!o.hollow, onPaper: !o.dashed || o.onPaper, z: 4 });
    if (tile0) tiles.show(tile0, 0, false);
    const H = Object.assign(H0(S, e, o.x || 0, o.y || 0, w, h, o), { w, h, nameEl });
    const state = (dashed, f) => {
      S.set(bg, f, { autoAlpha: dashed ? 0 : 1 });
      S.set(dash, f, { autoAlpha: dashed ? 1 : 0 });
      S.set(nameEl, f, { color: dashed ? line : C.ink });
    };
    state(!!o.dashed, 0);
    const rim = rimOn(S, e, 0, 0, w, h, line);
    H.count = (text, f) => { tiles.show(String(text), f); return H; };
    H.fill = (f) => { state(false, f); return H; };
    H.empty = (f) => { state(true, f); return H; };
    H.rim = (f) => { rim.draw(f); return H; };
    H.unrim = (f) => { rim.clear(f); return H; };
    H.pulse = (f, k) => { S.to(e, f - 5, f, { scale: k || 1.03 }, "power2.out"); S.to(e, f, f + 5, { scale: 1 }, "power2.inOut"); return H; };
    return H;
  });

  // ------------------------------------------------------------------ the 沒有 stamp
  /* S.noStamp({x, y, small: false, plate: "永遠回答「沒有」", line, mark: "沒有", markSize, form: "top" | "block",
     hidden, z, parent}) — the always-沒有 system: a grey self-inking desk stamp. No face, nothing that reads as a robot.
     Its texts are options (a film: plate 永遠回答「不符合」, line 沒有模型：程式一律這樣答, mark 不符合; `text` is plate).
     form "top" (a film, default): seen from above, body 220 × 220 (C.grey, 3 px ink, radius 20), a base plate line
       16 px inside in C.mute, a round grip r 66 in C.mute; small: body 120, grip r 36. The plate is a tape (Bold 44,
       409 × 68; small: 40, 372) 14 px under the body, centred; a line is a second tape (Bold 40) 8 px under it. The
       mark: Black 40 in a 4 px rounded box (108 × 56 for 沒有). (x, y) = the body's top-left.
     form "block" (a film, builder-spec "Grey self-inking desk stamp"): body 520 × 220 (radius 18) with a stem
       80 × 30 and an elliptic grip 180 × 90 on its top edge; the plate a Black 40 tape centred at body top + 36, the
       line Bold 40 ink centred at body top + 130; it stamps in place by dropping 40 px and back (6 frames); the mark is
       Black 56 in a 3 px box. (x, y) = the body's top-left (the grip stands 110 px above it).
       stamp(f, x, y) or stamp(f, target) — one stamp complete on f: "top" hops there, "block" drops in place; the
         mark lands at world (x, y) or on the target (below). Returns the mark's handle.
       hop(target, f, {dur: 4, at, size, scale: 1}) — ("top") it rises 40 px (shadow 22/26), travels and presses (body
         scaleY 0.94 for 2 frames) on f over target, whose mark hits on f (2 frames from 1.18×). target: a print
         handle (the mark lies on it, centred on its picture, and moves with it; its world place is read from its
         box, or give at: {x, y}), or {x, y} (a mark on the desk at that world point). size / scale: the mark's px
         on screen and the target's scale (a print in a tray at 0.72: scale 0.72 keeps it 40 px)
       run(targets | contactSheet, f0, step: 4, {first: 10}) — hops along them, one mark every `step` frames from f0
         (≤ 0.15 s apart: step ≤ 4); a contact sheet gives its prints and their world places
       sweep(f0, f1, {x, y, w, h, cell: [cw, ch], lead: 8, parent}) — ("top") one pass across a grid (world rect): it
         travels to the rect's left edge (lead frames), then sweeps to the right edge pressing every 4 frames while a
         grey wash with a small mark per cell covers what it has passed. f1 − f0 ≤ 36 (1.2 s). Returns the wash.
       home(f0, f1) — it hops back over its tape · move(f0, f1, {x, y, small}) — it and its tape slide (and change form)
       The tapes stay at home while the stamp hops: the label lies where the stamp stands.
     Parts: .body (the moving stamp), .tapeH, .lineH, .impressions (handles) */
  D.def("noStamp", function (S, o) {
    o = o || {};
    const block = o.form === "block", small = !block && !!o.small;
    const bs = small ? 120 : 220, bw0 = block ? 520 : bs, gr = small ? 36 : 66, inset = small ? 9 : 16, tsz = block ? 40 : small ? 40 : 44;
    const text = o.plate || o.text || "永遠回答「沒有」", mtext = o.mark || "沒有", msz = o.markSize || (block ? 56 : 40);
    const tw = Math.round(D.tw(text, tsz, block ? "black" : "bold") + tsz * 1.3), th = Math.round(tsz * 1.55);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: bw0, height: block ? bs : bs + 14 + th, zIndex: o.z || 44 });
    const body = D.mk("div", "dk-abs", g, { left: 0, top: 0, width: bw0, height: bs, zIndex: 3 });
    S.init(body, { transformOrigin: "0 0" });
    const press = D.mk("div", "dk-abs", body, { left: 0, top: 0, width: bw0, height: bs });
    S.init(press, { transformOrigin: "50% 50%" });
    let tp, lineH = null, shell, boxH = bs, boxY = 0, boxX = 0, boxW = bw0;
    if (block) {
      D.mk("i", "dk-abs", press, { left: bw0 / 2 - 40, top: -30, width: 80, height: 34, background: C.grey, border: `3px solid ${C.ink}`, zIndex: 1 });
      D.mk("i", "dk-abs", press, { left: bw0 / 2 - 90, top: -110, width: 180, height: 90, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: "50%", boxShadow: SH(6, 8), zIndex: 2 });
      shell = D.mk("div", "dk-abs", press, { left: 0, top: 0, width: bw0, height: bs, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: "18px", boxShadow: SH(10, 12), zIndex: 3 });
      tp = D.tape(S, { text, size: tsz, face: "black", parent: press, x: Math.round(bw0 / 2 - tw / 2), y: Math.round(36 - th / 2), z: 4 });
      if (o.line) {
        const lw = D.tw(o.line, 40, "bold");
        const le = D.mk("div", "dk-txt dk-bold", press, { left: Math.round(bw0 / 2 - lw / 2), top: 110, fontSize: 40, color: C.ink, zIndex: 4 }, D.esc(o.line));
        lineH = D.handle(S, le, { x: bw0 / 2 - lw / 2, y: 110, w: lw, h: 40 });
      }
      boxY = -110; boxH = bs + 110;
    } else {
      tp = D.tape(S, { text, size: tsz, face: "bold", parent: g, x: Math.round(bs / 2 - tw / 2), y: bs + 14, z: 1 });
      shell = D.mk("div", "dk-abs", press, { left: 0, top: 0, width: bs, height: bs, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: (small ? 12 : 20) + "px", boxShadow: SH(10, 12) });
      D.mk("i", "dk-abs", press, { left: inset, top: inset, width: bs - 2 * inset, height: bs - 2 * inset, border: `3px solid ${C.mute}`, borderRadius: (small ? 6 : 10) + "px" });
      D.mk("i", "dk-abs", press, { left: bs / 2 - gr, top: bs / 2 - gr, width: 2 * gr, height: 2 * gr, background: C.mute, border: `3px solid ${C.ink}`, borderRadius: "50%" });
      boxX = Math.min(0, Math.round(bs / 2 - tw / 2)); boxW = Math.max(bs, tw); boxH = bs + 14 + th;
      if (o.line) {
        lineH = D.tape(S, { text: o.line, size: 40, face: "bold", parent: g, x: 0, y: bs + 14 + th + 8, z: 1 });
        const lx = Math.round(bs / 2 - lineH.w / 2);
        lineH.el.style.left = D.px(lx); lineH.box.x = lx;
        boxX = Math.min(boxX, lx); boxW = Math.max(bs, tw, lineH.w); boxH += 8 + lineH.h;
        g.style.height = D.px(boxH);
      }
    }
    const N = Object.assign(H0(S, g, o.x + boxX, o.y + boxY, boxW, boxH, o), { body, tapeH: tp, lineH, impressions: [], form: block ? "block" : "top" });
    // where the body is: g's place (gx, gy), its size and its offset from home (dx, dy); calls in time order
    const at = { gx: o.x, gy: o.y, size: bs, dx: 0, dy: 0 };
    const kNow = () => at.size / bs;
    const mark = (parent, cx, cy, sz, f) => {
      const k = sz / msz, bd = block ? 3 : 4 * (sz / 40), w = Math.round(D.tw(mtext, sz, "black") + 0.7 * sz), h = Math.round(1.4 * sz);
      const el = D.mk("div", "dk-abs dk-black", parent, { left: cx - w / 2, top: cy - h / 2, width: w, height: h, fontSize: sz, lineHeight: 1, color: C.mute, border: `${bd.toFixed(1)}px solid ${C.mute}`, borderRadius: Math.round(10 * k * (msz / 40)) + "px", background: "rgba(255, 246, 224, 0.86)", display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 12 }, D.esc(mtext));
      el.style.filter = S.rough;
      const I = D.handle(S, el, { x: cx - w / 2, y: cy - h / 2, w, h }, { hidden: f > 0 });
      if (f > 0) { S.set(el, f - 2, { autoAlpha: 1, scale: 1.18 }); S.to(el, f - 2, f, { scale: 1 }, "power3.in"); }
      N.impressions.push(I);
      return I;
    };
    // the impression's parent and centre (parent px) and the world point the stamp presses on
    const spot = (t, oo) => {
      if (t && t.el && t.photo) {
        const P = t, cx = 14 + P.pw / 2, cy = 14 + P.ph / 2;
        const wpt = (oo && oo.at) || { x: P.box.x + 3 + cx, y: P.box.y + 3 + cy };
        return { parent: P.el, cx, cy, w: wpt };
      }
      return { parent: S.parent(oo || {}), cx: t.x, cy: t.y, w: t };
    };
    const pressAt = (f) => { S.to(press, f, f + 1, { scaleY: 0.94 }, "none"); S.to(press, f + 1, f + 2, { scaleY: 1 }, "power2.out"); };
    const travel = (f0, f, p) => {   // rise on f0 + 1, travel raised, come down on f
      const k = kNow(), dx = p.x - at.gx - at.size / 2, dy = p.y - at.gy - at.size / 2, up = 1 + (f - f0 > 4 ? 1 : 0);
      S.to(body, f0, f0 + up, { x: at.dx, y: at.dy - 40, scale: k * 1.04 }, "power2.out");
      S.to(shell, f0, f0 + up, { boxShadow: SH(22, 26) }, "power2.out");
      S.to(body, f0 + up, f - 1, { x: dx, y: dy - 40 }, "power2.inOut");
      S.to(body, f - 1, f, { y: dy, scale: k }, "power2.in");
      S.to(shell, f - 1, f, { boxShadow: SH(10, 12) }, "power2.in");
      at.dx = dx; at.dy = dy;
    };
    const drop = (f) => { S.to(body, f - 3, f, { y: at.dy + 40 }, "power2.in"); S.to(body, f, f + 3, { y: at.dy }, "power2.out"); };
    N.hop = (t, f, oo) => {
      oo = oo || {};
      const sp = spot(t, oo), d = Math.max(3, oo.dur || 4);
      if (block) drop(f);
      else { travel(f - d, f, sp.w); pressAt(f); }
      return mark(sp.parent, sp.cx, sp.cy, (oo.size || msz) / (oo.scale || 1), f);
    };
    N.stamp = (f, a, b, oo) => (typeof a === "number" ? N.hop({ x: a, y: b }, f, oo) : N.hop(a, f, b));
    N.run = (ts, f0, step, oo) => {
      oo = oo || {};
      step = step || 4;
      let list = ts;
      if (ts && ts.prints && ts.cell) list = ts.prints.map((P, i) => { const c = ts.cell(i); return { P, at: { x: c.x + 17 + P.pw / 2, y: c.y + 17 + P.ph / 2 } }; });
      return list.map((t, i) => {
        const P = t.P || t, a = t.P ? { at: t.at } : {};
        return N.hop(P, f0 + i * step, Object.assign({ dur: i ? step : oo.first || 10, size: oo.size, scale: oo.scale }, a));
      });
    };
    N.sweep = (f0, f1, r) => {
      const lead = r.lead || 8, cy = r.y + r.h / 2;
      travel(f0 - lead, f0, { x: r.x, y: cy });
      const k = kNow(), x1 = r.x + r.w - at.gx - at.size / 2;
      S.to(body, f0, f1, { x: x1 }, "none");
      for (let f = f0; f < f1; f += 4) pressAt(f);
      at.dx = x1;
      const wash = D.mk("div", "dk-abs", S.parent(r), { left: r.x, top: r.y, width: r.w, height: r.h, zIndex: (o.z || 44) - 1 });
      D.allow(wash, "allow-overlap");
      wash.setAttribute("data-layout-ignore", "");
      D.mk("i", "dk-abs", wash, { left: 0, top: 0, width: r.w, height: r.h, background: C.grey, opacity: 0.62 });
      if (r.cell) {
        const [cw, ch] = r.cell, s = D.svgBox(wash, 0, 0, r.w, r.h, 2), id = S.uid("nsp");
        const pat = D.sv("pattern", { id, width: cw, height: ch, patternUnits: "userSpaceOnUse" }, D.sv("defs", {}, s.svg));
        D.sv("rect", { x: cw * 0.18, y: ch * 0.22, width: cw * 0.64, height: ch * 0.56, rx: Math.min(cw, ch) * 0.12, style: `fill:none;stroke:${C.mute};stroke-width:${Math.max(1, Math.min(cw, ch) * 0.08).toFixed(2)}` }, pat);
        D.sv("rect", { x: 0, y: 0, width: r.w, height: r.h, fill: `url(#${id})` }, s.svg);
      }
      S.init(wash, { autoAlpha: 0 });
      S.set(wash, f0, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
      S.to(wash, f0, f1, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      return D.handle(S, wash, { x: r.x, y: r.y, w: r.w, h: r.h });
    };
    N.home = (f0, f1) => { travel(f0, f1, { x: at.gx + at.size / 2, y: at.gy + at.size / 2 }); at.dx = 0; at.dy = 0; S.set(body, f1, { x: 0, y: 0 }); return N; };
    N.move = (f0, f1, v) => {
      const nx = v.x == null ? at.gx : v.x, ny = v.y == null ? at.gy : v.y, ns = block || v.small == null ? at.size : v.small ? 120 : 220;
      S.to(g, f0, f1, { x: nx - o.x, y: ny - o.y }, "power2.inOut");
      if (ns !== at.size) {
        const nt = ns === 120 ? 40 / tsz : 44 / tsz, ntw = tw * nt;
        S.to(body, f0, f1, { scale: ns / bs }, "power2.inOut");
        S.to(tp.el, f0, f1, { scale: nt, x: ns / 2 - ntw / 2 - Math.round(bs / 2 - tw / 2), y: ns - bs, transformOrigin: "0 0" }, "power2.inOut");
        if (lineH) S.to(lineH.el, f0, f1, { scale: nt, x: ns / 2 - (lineH.w * nt) / 2 - lineH.box.x, y: ns - bs - (1 - nt) * (th + 8), transformOrigin: "0 0" }, "power2.inOut");
      }
      Object.assign(at, { gx: nx, gy: ny, size: ns });
      return N;
    };
    return N;
  });

  // ------------------------------------------------------------------ the guess card with a dial
  /* S.dialCard({q, marks: 13 | ["0", …], x, y, w: 1240, size: 64, r: 250, labelSize: 44, park: 200, hidden, z}) — the
     guess card (S.guessCard: question in Black, the ring timer top right, in(f) from oversize, ring(f0, f1)) with a
     half-round dial in place of option chips, centred under the question: arc r 250 from mark 0 at the left over the
     top to the last mark at the right, ink ticks 24 long inside it, labels mono 44 at r + 44, an ink needle (r − 20) ×
     10 on a teal hub r 22, parked at 200° (below the left end, off the marks). marks: the last mark (0 … n) or the
     labels. The card grows by what the dial needs under the question (12 px clear above its top labels).
       waver(f0, f1, seed) — the needle swings among the middle marks, never resting on one, until f1
       snap(i, f, {dur: 8}) — it snaps to mark i (back.out, settled on f; f ≤ 0: there from frame 0)
       park(f0, f1) — back to the park
     At rest the needle is a drawn line; the turning needle shows only while it turns (a card that slides or lifts
     with a turned needle in it reads to the check as a needle off its pivot).
     Parts: .needle, .markEls, .angle(i) (degrees, 180 = mark 0), .dialBox (card px) */
  D.def("dialCard", function (S, o) {
    o = o || {};
    const labs = Array.isArray(o.marks) ? o.marks.map(String) : Array.from({ length: (o.marks == null ? 10 : o.marks) + 1 }, (_, i) => String(i));
    const n = labs.length, r = o.r || 250, ls = o.labelSize || 44, lr = r + 44, nl = r - 20, park = o.park == null ? 200 : o.park;
    const H = D.guessCard(S, Object.assign({}, o, { options: [], size: o.size || 64 }));
    const sz = o.size || 64, qs = Array.isArray(o.q) ? o.q : String(o.q).split("\n"), lh = Math.round(sz * 1.25);
    const qBottom = 70 + (qs.length - 1) * lh + sz, w = H.w;
    const cx = Math.round(w / 2), cy = Math.round(qBottom + 12 + lr + ls / 2);
    const below = Math.max(25, nl * Math.max(0, Math.sin(((park - 180) * Math.PI) / 180)) + 6, ls / 2);
    const h = Math.round(cy + below + 18);
    H.el.style.height = D.px(h);
    H.h = h; H.box.h = h;
    const ang = (i) => 180 - (i * 180) / (n - 1);
    const rad = (a) => (a * Math.PI) / 180;
    const s = D.svgBox(H.el, 0, 0, w, h, 2);
    D.sv("path", { d: `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy} Z`, style: `fill:${C.metal};stroke:${C.ink};stroke-width:4;stroke-linejoin:round` }, s.svg);
    const markEls = labs.map((t, i) => {
      const a = rad(ang(i)), c = Math.cos(a), sn = Math.sin(a);
      D.sv("path", { d: `M ${cx + r * c} ${cy - r * sn} L ${cx + (r - 24) * c} ${cy - (r - 24) * sn}`, style: `stroke:${C.ink};stroke-width:4;stroke-linecap:round` }, s.svg);
      const tw = D.tw(t, ls, "mono");
      return D.mk("div", "dk-txt dk-mono", H.el, { left: cx + lr * c - tw / 2, top: cy - lr * sn - ls / 2, fontSize: ls, color: C.ink, zIndex: 3 }, D.esc(t));
    });
    // a square centred on the hub holds the needle (from its centre to its right edge): it turns about its own centre
    const needle = D.mk("div", "dk-abs", H.el, { left: cx - nl, top: cy - nl, width: 2 * nl, height: 2 * nl, zIndex: 4 });
    D.mk("i", "dk-abs", needle, { left: nl, top: nl - 5, width: nl, height: 10, background: C.ink, borderRadius: "5px" });
    S.init(needle, { transformOrigin: "50% 50%", rotation: -park, autoAlpha: 0 });
    /* at rest the needle is a drawn line (no transform), and the turning one shows only while it turns: a card that
       slides or lifts with a turned needle in it reads to the check as a needle off its pivot */
    const still = (a) => {
      const q = nl + 8, t = (a * Math.PI) / 180, sv = D.svgBox(H.el, cx - q, cy - q, 2 * q, 2 * q, 4);
      D.sv("line", { x1: q + 5 * Math.cos(t), y1: q - 5 * Math.sin(t), x2: q + (nl - 5) * Math.cos(t), y2: q - (nl - 5) * Math.sin(t), style: `stroke:${C.ink};stroke-width:10;stroke-linecap:round` }, sv.svg);
      return sv.box;
    };
    let rest = still(park), restEnd = 0;
    const motion = (f0, f1, a1) => {
      if (f0 <= restEnd && restEnd > 0) { S.set(rest, restEnd, { autoAlpha: 0 }); S.set(needle, restEnd, { autoAlpha: 1 }); }
      else { S.set(rest, f0, { autoAlpha: 0 }); S.set(needle, f0, { autoAlpha: 1 }); }
      rest = still(a1); S.init(rest, { autoAlpha: 0 });
      S.set(rest, f1, { autoAlpha: 1 }); S.set(needle, f1, { autoAlpha: 0 });
      restEnd = f1;
    };
    D.mk("i", "dk-abs", H.el, { left: cx - 22, top: cy - 22, width: 44, height: 44, borderRadius: "50%", background: C.teal, border: `3px solid ${C.ink}`, zIndex: 5 });
    Object.assign(H, { needle, markEls, angle: ang, dialBox: { x: cx - lr - 40, y: cy - lr - ls / 2, w: 2 * lr + 80, h: lr + ls / 2 + below } });
    H.waver = (f0, f1, seed) => {
      const rnd = D.rng(seed == null ? 5 : seed), lo = Math.floor((n - 1) * 0.25), hi = Math.ceil((n - 1) * 0.75), step = 180 / (n - 1);
      let f = f0, last = null, first = true;
      while (f < f1) {
        let a;
        do { a = ang(hi) + rnd() * (ang(lo) - ang(hi)); } while (last != null && Math.abs(a - last) < 1.2 * step);
        const off = ((a - ang(0)) / -step) % 1;   // never rest on a mark: keep 0.25–0.75 of a step away from one
        if (off < 0.25 || off > 0.75) a -= (0.5 - off) * step * (a > 90 ? 1 : -1);
        const d = first ? 12 : 8 + Math.floor(rnd() * 6), fe = Math.min(f1, f + d);
        S.to(needle, f, fe, { rotation: -a }, "sine.inOut");
        last = a; f = fe; first = false;
      }
      if (last != null) motion(f0, f, last);
      return H;
    };
    H.snap = (i, f, oo) => {
      const d = (oo && oo.dur) || 8;
      if (f <= 0) { S.init(needle, { rotation: -ang(i) }); S.init(rest, { autoAlpha: 0 }); rest = still(ang(i)); }
      else { S.to(needle, f - d, f, { rotation: -ang(i) }, "back.out(1.7)"); motion(f - d, f, ang(i)); }
      return H;
    };
    H.park = (f0, f1) => { S.to(needle, f0, f1, { rotation: -park }, "power2.inOut"); motion(f0, f1, park); return H; };
    return H;
  });

  // ------------------------------------------------------------------ the magnifier that shows the picture enlarged
  /* S.magnifier({on: print, rect: [x0, y0, x1, y1], zoom: 2, r: 140, x, y, scale: 1, label, labelSize: 40, handle:
     "right" | "left", hidden, z}) — a lens that shows rectangle `rect` (the picture's own px) of the same image,
     `zoom` × the print as shown (scale = the print's own scale on the desk, e.g. a pile print in a tray at 0.72),
     centred in the lens; nothing else is drawn in it. (x, y) = the lens centre in world px (default: over the rect
     on the print, read from the print's box: a print made in the world). label: a tape (Bold 40) under the lens
     (放大 5 倍, 原圖, JPEG 品質 60). Arrives like any handle (in(f, "oversize") or from an edge); move(f0, f1, x, y).
     Without `on` this is the library's plain lens ring (desk-paper.js), unchanged. */
  const plainLens = D.magnifier;
  D.magnifier = function (S, o) {
    if (!o || !o.on) return plainLens(S, o);
    const P = o.on, ph = P.photo || P, r = o.r || 140, zoom = o.zoom || 2, sc = o.scale || 1, rc = o.rect;
    const rx = (rc[0] + rc[2]) / 2, ry = (rc[1] + rc[3]) / 2, kk = ph.k * sc * zoom, px = ph.px || [1536, 864];
    let cx = o.x, cy = o.y;
    if (cx == null || cy == null) { const a = ph.at(rx, ry); cx = P.box.x + 17 + a.x * sc; cy = P.box.y + 17 + a.y * sc; }
    const side = o.handle === "left" ? -1 : 1, hl = o.handle === false ? 0 : 140, c = r + 10;
    const lw = Math.round(2 * r + 20 + hl + 30), lh = Math.round(2 * r + 20 + hl + 30);
    const ox = side > 0 ? 0 : hl + 30;
    const g = D.mk("div", "dk-abs", S.parent(o), { left: cx - c - ox, top: cy - c, width: lw, height: lh, zIndex: o.z || 46 });
    D.allow(g, "allow-overlap");
    const s = D.svgBox(g, 0, 0, lw, lh, 1), C0 = c + ox, e0 = r * 0.72;
    if (hl) {
      const d = `M ${C0 + side * e0} ${c + e0} L ${C0 + side * (e0 + hl)} ${c + e0 + hl}`;
      D.sv("path", { d, style: `stroke:${C.shadow};stroke-width:34;stroke-linecap:round;transform:translate(6px,7px)` }, s.svg);
      D.sv("path", { d, style: `stroke:${C.ink};stroke-width:30;stroke-linecap:round` }, s.svg);
    }
    D.mk("i", "dk-abs", g, { left: C0 - r + 6, top: c - r + 7, width: 2 * r, height: 2 * r, borderRadius: "50%", background: C.shadow, zIndex: 1 });
    const lens = D.mk("div", "dk-abs", g, { left: C0 - r, top: c - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", background: C.ink, zIndex: 2 });
    const img = D.mk("img", "dk-abs", lens, { left: r - rx * kk, top: r - ry * kk, width: px[0] * kk, height: px[1] * kk, objectFit: "fill" });
    img.alt = "";
    img.src = ph.img.getAttribute("src");
    const rs = D.svgBox(g, 0, 0, lw, lh, 3);
    D.sv("circle", { cx: C0, cy: c, r, style: `fill:none;stroke:${C.ink};stroke-width:16` }, rs.svg);
    D.sv("circle", { cx: C0, cy: c, r, style: `fill:none;stroke:${C.teal};stroke-width:7` }, rs.svg);
    const M = Object.assign(H0(S, g, cx - c - ox, cy - c, lw, lh, o), { lens, img, cx, cy, r, zoom: kk / (ph.k * sc) });
    if (o.label) {
      const ts = o.labelSize || 40, T = D.tape(S, { text: o.label, size: ts, face: "bold", parent: g, x: 0, y: 0, z: 4 });
      const tx = Math.round(C0 - T.w / 2), ty = Math.round(c + r + 16);
      T.el.style.left = D.px(tx); T.el.style.top = D.px(ty);
      T.box.x = tx; T.box.y = ty;
      M.tape = T;
    }
    M.move = (f0, f1, x, y) => { S.to(g, f0, f1, { x: x - cx, y: y - cy }, "power2.inOut"); return M; };
    return M;
  };
})();
