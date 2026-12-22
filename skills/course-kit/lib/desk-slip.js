/* desk-slip.js — multi-line paper (the tool-call slip, the result card, the alert card, the task card) and the run
   record (run cells, run strips), drawn once so that every group draws the same object (2026-12-15). OPT-IN, after the library: G.add_script("assets/desk/desk-slip.js"). It needs
   nothing from desk-room.js, and items made with parent: R.layer pass the hatch like any handle.

     S.slip({kind: "slip" | "result" | "alert" | "task", lines, x, y, fence, tag, tab2, spans, parent, hidden})
       print(f, dur) · mark(word, f, kind) · underline(word, f) · ring(word, f) · strike(word, f) · want(text, f)
       wordBox(word) · lineBox(i)
     S.runCells({x, y, n: 10, cells, legend, onPaper, parent, hidden})
       fill(i, glyph, f, {color}) · run(list, f0, step) · draw(f0, step) · pulse(f) · cellBox(i)
     S.runStrip({x, y, tag, steps, slot: 300, onPaper, parent, hidden})
       fill(f0, step) · light(i, f) · wrong(i, f) · plain(i, f) · insert(after, step, f) · tileBox(i)
   Added later: runStrip {empty: true} or a step's state "empty" (an empty dashed
   outline) · fillTile(i, f) · tap(i | "tag", f) · {ligatures: false};  slip tap(word, f) · edge(color, f) · printTo(i, upTo, f)
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const isLat = (ch) => ch.charCodeAt(0) < 0x2000;
  const COL = { red: C.red, teal: C.stampTeal, mute: C.mute, ink: C.ink, paper: C.paper, grey: C.mute };
  const col = (c, dflt) => (c ? COL[c] || c : dflt);

  // ------------------------------------------------------------------ the slip / card
  // kinds: the spec's numbers (builder-spec "Other shared objects"); pad = [vertical, horizontal]
  const KINDS = {
    slip: { size: 44, pitch: 58, pad: [16, 20], mono: true, header: null },
    result: { size: 44, pitch: 60, pad: [16, 20], mono: false, header: "工具結果：" },
    alert: { size: 44, pitch: 60, pad: [14, 20], mono: false, header: null },
    task: { size: 44, pitch: 62, pad: [20, 28], mono: false, header: null },
  };
  /* S.slip({kind: "slip", lines: ["…", {text, color, face, size}], text, x, y, size: 44, pitch, pad: [v, h], mono, header,
     fence: true | "```json", tag, tab2: {text, kind: "ink"}, spans: [{word, color, line, nth, underline}], w, cx, parent,
     hidden, z}) — paper (3 px ink, radius 4, shadow 8/10) with lines of mixed faces: in a slip (mono: true) every
     ASCII character is JetBrains Mono Bold and the rest Noto Sans CJK TC Bold (JSON with Chinese strings); in the
     cards (mono: false) everything is Noto Bold. Kinds set size, pitch and padding: slip 44/58, 16 × 20; result
     44/60, 16 × 20, first line `工具結果：` (header: "【工具結果】" | false); alert 44/60, 14 × 20; task 44/62, 20 × 28.
     fence: the grey fence lines (```json above, ``` below; Mono Bold 40, C.mute). tag: the run tag as a tab (paper,
     3 px ink, Bold 40) across the top edge, 16 px from the left; tab2 the same at the right (an early film `單子 n`, kind
     "ink"). spans: words coloured from frame 0 (red / teal / mute, with underline: true their underline too).
     (x, y) = the paper's top-left (cx instead of x: centred on cx); the handle's box is the paper (the tab stands 44 px above it). */
  D.def("slip", function (S, o) {
    o = o || {};
    const K = KINDS[o.kind || "slip"] || KINDS.slip;
    const sz = o.size || K.size, pitch = o.pitch || K.pitch, pad0 = o.pad || K.pad, mono = o.mono != null ? o.mono : K.mono;
    // a tab stands 12 px into the paper: the first line starts 12 px lower (padTop) so the tab never touches it
    const pad = pad0, padTop = pad0[0] + (o.tag || o.tab2 ? 12 : 0);
    const L = (o.lines || String(o.text || "").split("\n")).map((l) => (typeof l === "string" ? { text: l } : Object.assign({}, l)));
    const header = o.header === undefined ? K.header : o.header;
    if (header) L.unshift({ text: header });
    if (o.fence) { L.unshift({ text: o.fence === true ? "```json" : String(o.fence), fence: true }); L.push({ text: "```", fence: true }); }
    // per character: face, width, x
    const lines = L.map((l, i) => {
      const lsz = l.size || (l.fence ? 40 : sz);
      let x = 0;
      const chars = [...String(l.text)].map((ch) => {
        const face = l.fence || l.face === "mono" || (mono && !l.face && isLat(ch)) ? "mono" : l.face || "bold";
        const w = D.tw(ch, lsz, face), c = { ch, face, x, w };
        x += w;
        return c;
      });
      return Object.assign(l, { size: lsz, chars, w: x, top: padTop + i * pitch + (l.fence ? Math.round((sz - lsz) / 2) : 0) });
    });
    const maxW = Math.max(...lines.map((l) => l.w));
    const W = Math.round(o.w || maxW + 2 * pad[1] + 6), last = lines[lines.length - 1];
    const Hh = Math.round(6 + padTop + pad[0] + (lines.length - 1) * pitch + sz);
    if (o.cx != null) o = Object.assign({}, o, { x: Math.round(o.cx - W / 2) });   // cx: centred on that x
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: Hh, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: o.z || 20 });
    lines.forEach((l) => {
      const le = D.mk("div", "dk-abs", e, { left: pad[1], top: l.top, height: l.size, fontSize: l.size, lineHeight: 1, whiteSpace: "pre", zIndex: 2, color: l.fence ? C.mute : col(l.color, C.ink) });
      l.el = le;
      l.chars.forEach((c) => { c.span = D.mk("span", "dk-" + c.face, le, null, D.esc(c.ch)); });
    });
    // tabs across the top edge (44 px above it, 12 px into it)
    const tab = (text, kind, right) => {
      const tw = Math.round(D.tw(text, 40, "bold") + 32 + 6), th = 56;
      const t = D.mk("div", "dk-abs dk-bold", e, { left: right ? W - 3 - 16 - tw : 16 - 3, top: -44 - 3, width: tw, height: th, background: kind === "ink" ? C.ink : C.paper, color: kind === "ink" ? C.paper : C.ink, border: `3px solid ${C.ink}`, borderRadius: "8px 8px 2px 2px", boxShadow: SH(4, 5), fontSize: 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 3 }, D.esc(text));
      return t;
    };
    const tabEl = o.tag ? tab(o.tag, "paper", false) : null;
    const tab2El = o.tab2 ? tab(o.tab2.text || o.tab2, o.tab2.kind || "ink", true) : null;
    const H = Object.assign(D.handle(S, e, { x: o.x, y: o.y, w: W, h: Hh }, { hidden: o.hidden }), { w: W, h: Hh, size: sz, lines, tabEl, tab2El });

    // ---- words
    const find = (word, oo) => {
      oo = oo || {};
      let nth = oo.nth || 0;
      for (let li = 0; li < lines.length; li++) {
        if (oo.line != null && li !== oo.line) continue;
        const t = lines[li].chars.map((c) => c.ch).join("");
        let k = -1;
        while ((k = t.indexOf(word, k + 1)) >= 0) {
          if (nth-- === 0) { const cs = [...t.slice(0, k)].length; return { li, a: cs, b: cs + [...word].length }; }
        }
      }
      console.warn(`slip: "${word}" is not on it`);
      return null;
    };
    const geo = (q) => {
      const l = lines[q.li], c0 = l.chars[q.a], c1 = l.chars[q.b - 1];
      return { x: pad[1] + c0.x, y: l.top, w: c1.x + c1.w - c0.x, h: l.size, l };
    };
    const spansOf = (q) => lines[q.li].chars.slice(q.a, q.b).map((c) => c.span);
    const bar = (g, color, f) => {
      const u = D.mk("i", "dk-abs", e, { left: g.x, top: g.y + g.h + 6, width: g.w, height: 6, background: color, borderRadius: "2px", zIndex: 1 });
      S.init(u, { scaleX: f > 0 ? 0 : 1, transformOrigin: "0 50%" });
      if (f > 0) S.to(u, f - 3, f, { scaleX: 1 }, "power2.out");
      return u;
    };
    const paint = (els, color, f) => { if (f > 0) S.to(els, f - 2, f, { color }, "none"); else S.init(els, { color }); };
    /** mark(word, f, "red" | "teal" | "ink" | "amber" | "mute", {line, nth}) — red: the letters turn stamp red with a
        red underline (a made-up or wrong word); teal: stamp teal with a teal underline (right, kept); ink: an ink
        underline, no verdict; amber: a highlight behind the ink (the one thing under discussion); mute: grey letters.
        Complete on f (f ≤ 0: from the first frame). Returns the underline (or highlight) element. */
    H.mark = (word, f, kind, oo) => {
      const q = find(word, oo);
      if (!q) return null;
      const g = geo(q), sp = spansOf(q);
      if (kind === "amber") {
        const hl = D.mk("i", "dk-abs", e, { left: g.x - 4, top: g.y - 6, width: g.w + 8, height: g.h + 12, background: C.amber, borderRadius: "4px", zIndex: 1 });
        S.init(hl, { scaleX: f > 0 ? 0 : 1, transformOrigin: "0 50%" });
        if (f > 0) S.to(hl, f - 3, f, { scaleX: 1 }, "power2.out");
        return hl;
      }
      if (kind === "red" || kind === "teal" || kind === "mute") paint(sp, COL[kind], f);
      if (kind === "mute") return null;
      return bar(g, kind === "red" ? C.red : kind === "teal" ? C.stampTeal : C.ink, f);
    };
    /** underline(word, f, {color: "ink" | "teal" | "red", line, nth}) — a 6 px bar under the word, drawn left → right */
    H.underline = (word, f, oo) => { oo = oo || {}; const q = find(word, oo); return q ? bar(geo(q), col(oo.color, C.ink), f) : null; };
    /** ring(word, f, {color: "red" | "teal" | "ink", pad: 8, w: 5, line, nth}) — a rounded ring drawn round the word
        (6 frames, complete on f); it stands outside the paper's text box, so nothing clips it */
    H.ring = (word, f, oo) => {
      oo = oo || {};
      const q = find(word, oo);
      if (!q) return null;
      const g = geo(q), p = oo.pad == null ? 8 : oo.pad, sw = oo.w || 5;
      const bx = g.x - p - sw, by = g.y - p - sw, bw = g.w + 2 * (p + sw), bh = g.h + 2 * (p + sw);
      const s = D.svgBox(e, bx, by, bw, bh, 4);
      const r = Math.min(18, bh / 2 - sw);
      D.sv("rect", { x: sw / 2 + 1, y: sw / 2 + 1, width: bw - sw - 2, height: bh - sw - 2, rx: r, pathLength: 1, style: `fill:none;stroke:${col(oo.color, C.red)};stroke-width:${sw};stroke-linecap:round;stroke-dasharray:1 1.2;stroke-dashoffset:${f > 0 ? 1 : 0}` }, s.svg);
      const rc = s.svg.firstChild;
      if (f > 0) S.to(rc, f - 6, f, { strokeDashoffset: 0 }, "power2.out");
      return s.box;
    };
    /** strike(word, f, {color: "red"}) — a 6 px line through the word (3 frames) */
    H.strike = (word, f, oo) => {
      oo = oo || {};
      const q = find(word, oo);
      if (!q) return null;
      const g = geo(q);
      const u = D.mk("i", "dk-abs", e, { left: g.x - 4, top: g.y + Math.round(g.h / 2) - 3, width: g.w + 8, height: 6, background: col(oo.color, C.red), borderRadius: "3px", zIndex: 3 });
      S.init(u, { scaleX: f > 0 ? 0 : 1, transformOrigin: "0 50%" });
      if (f > 0) S.to(u, f - 3, f, { scaleX: 1 }, "power2.out");
      return u;
    };
    /** wordBox(word, {line, nth}) — the word's box in the slip's parent px (a tag, an arrow, a ring of your own) */
    H.wordBox = (word, oo) => { const q = find(word, oo); if (!q) return null; const g = geo(q); return { x: o.x + 3 + g.x, y: o.y + 3 + g.y, w: g.w, h: g.h }; };
    H.lineBox = (i) => { const l = lines[i]; return { x: o.x + 3 + pad[1], y: o.y + 3 + l.top, w: l.w, h: l.size }; };
    /** pieceBoxes(i, pieces) — a later film: world boxes of consecutive pieces of line i from its start (["1.", "  ", "**",
        "Analyze", …]; joined, they must spell the line's start), for S.stepDot */
    H.pieceBoxes = (i, pieces) => {
      const l = lines[i], t = l.chars.map((c) => c.ch).join("");
      let k = 0;
      if (!t.startsWith(pieces.join(""))) console.warn(`slip: the pieces do not spell line ${i + 1}'s start`);
      return pieces.map((p) => {
        const n = [...p].length, c0 = l.chars[Math.min(k, l.chars.length - 1)], c1 = l.chars[Math.min(k + n, l.chars.length) - 1];
        k += n;
        return { x: o.x + 3 + pad[1] + c0.x, y: o.y + 3 + l.top, w: c1.x + c1.w - c0.x, h: l.size };
      });
    };
    (o.spans || []).forEach((s) => { const q = find(s.word, s); if (!q) return; if (s.color) paint(spansOf(q), col(s.color), 0); if (s.underline) bar(geo(q), col(s.color, C.ink), 0); });

    // ---- Added later: a word tap, an edge colour, a line printed up to a word
    /** tap(word, f, {hop: 10, k: 1, line, nth}) — the word's characters hop `hop` px up and settle, peaking on f (3
        frames up, power2.out; 5 back, power2.in); k > 1 also grows them about their own foot. A hop never makes
        neighbouring characters overlap (a scale of 1.15 on digits did, in a later film A and B). */
    H.tap = (word, f, oo) => {
      oo = oo || {};
      const q = find(word, oo);
      if (!q) return H;
      const sp = spansOf(q), hop = oo.hop == null ? 10 : oo.hop, k = oo.k || 1, up = { y: -hop };
      if (k !== 1) up.scale = k;
      S.init(sp, { display: "inline-block", transformOrigin: "50% 80%" });
      S.to(sp, f - 3, f, up, "power2.out"); S.to(sp, f, f + 5, { y: 0, scale: 1 }, "power2.in");
      return H;
    };
    /** edge(color, f, {w: 6, pulse: false, k: 1.04}) — the slip's edge turns `color` ("amber" | "red" | "teal" | "ink" or a
        CSS colour): a w-px border over the paper's own 3 px ink edge, set down from 1.04× over 4 frames (complete on f;
        f ≤ 0: there from frame 0). Called again it changes colour (2 frames); edge(null, f) takes it away. pulse: true
        beats the whole slip once on f (H.pulse(f, k)). Call it after print() has finished. Returns the edge element. */
    H.edge = (color, f, oo) => {
      oo = oo || {};
      const c = color === "amber" ? C.amber : col(color, C.ink), w = oo.w || 6;
      if (!H.edgeEl) {
        H.edgeEl = D.mk("i", "dk-abs", e, { left: -3, top: -3, width: W, height: Hh, border: `${w}px solid ${c}`, borderRadius: "4px", zIndex: 5 });
        S.init(H.edgeEl, { autoAlpha: 0, transformOrigin: "50% 50%" });
        if (color == null) return H.edgeEl;
        if (!(f > 0)) S.init(H.edgeEl, { autoAlpha: 1 });
        else { S.set(H.edgeEl, f - 4, { autoAlpha: 1, scale: 1.04 }); S.to(H.edgeEl, f - 4, f, { scale: 1 }, "power3.out"); }
      } else if (color == null) S.set(H.edgeEl, f, { autoAlpha: 0 });
      else { S.set(H.edgeEl, f - 2, { autoAlpha: 1, borderWidth: w }); S.to(H.edgeEl, f - 2, f, { borderColor: c }, "none"); }
      if (oo.pulse && f > 0) H.pulse(f, oo.k || 1.04);
      return H.edgeEl;
    };
    /** printTo(i, upTo, f, {dur: 8}) — line i (counted as lineBox counts: header and fence lines included) prints left
        → right up to and including the word `upTo` (null: to its end), a character at a time over dur frames, complete
        on f; the next call on the same line goes on from there. The rest of the line is hidden from frame 0 on its first
        call; the paper stays whole (use it on a slip that is already down; print() is the receipt feed). f ≤ 0: that part
        is there from frame 0. Underlines and marks are not clipped. */
    H.printTo = (i, upTo, f, oo) => {
      const l = lines[i];
      if (!l) { console.warn(`slip: no line ${i}`); return H; }
      let b = l.chars.length;
      if (upTo != null) { const q = find(upTo, { line: i, nth: (oo && oo.nth) || 0 }); if (!q) return H; b = q.b; }
      if (l.shown == null) { l.chars.forEach((c) => S.init(c.span, { autoAlpha: 0 })); l.shown = 0; }
      const a = l.shown, m = b - a, n = (oo && oo.dur) || 8;
      if (m <= 0) return H;
      l.chars.slice(a, b).forEach((c, j) => { if (!(f > 0)) S.init(c.span, { autoAlpha: 1 }); else S.set(c.span, Math.round(f - n + (n * (j + 1)) / m), { autoAlpha: 1 }); });
      l.shown = b;
      return H;
    };

    /** want(text, f, {how: "drop"}) — the model's ask, `它要：…`: a paper note (Bold 40) 12 px under the slip's
        bottom-right corner, right-aligned; in the slip's parent. Lift it off (H.wantH.out(f, "lift")) as the slip starts
        its pass. */
    H.want = (text, f, oo) => {
      oo = oo || {};
      const w = Math.round(D.tw(text, 40, "bold") + 36);
      const T = D.note(S, { text, size: 40, face: "bold", x: o.x + W - w, y: o.y + Hh + 12, parent: S.parent(o), hidden: true, z: (o.z || 20) + 1 });
      T.in(f, oo.how || "drop");
      H.wantH = T;
      return T;
    };
    /** print(f, dur) — the slip feeds out like a receipt: the paper grows down from its top edge while each line prints
        left → right (a character at a time, the line's turn in proportion to its length), complete on f. Nothing is
        clipped: rings, underlines and tabs show whole. */
    H.print = (f, dur) => {
      const n = dur || Math.max(14, Math.min(40, Math.round(lines.reduce((a, l) => a + l.chars.length, 0) / 4)));
      const f0 = f - n, total = lines.reduce((a, l) => a + Math.max(1, l.chars.length), 0);
      const h0 = Math.round(6 + padTop);
      S.init(e, { autoAlpha: 0 });
      S.set(e, f0, { autoAlpha: 1, height: h0 });
      let acc = 0, fPrev = f0;
      const t0 = f0 + 1, T = f - t0;
      lines.forEach((l, i) => {
        const fi = Math.round(t0 + (T * acc) / total), cnt = Math.max(1, l.chars.length);
        const bottom = Math.min(Hh, Math.round(3 + l.top + l.size + pad[0]));
        if (fi > fPrev) S.to(e, fPrev, fi, { height: bottom }, "none"); else S.set(e, fi, { height: bottom });
        fPrev = Math.max(fPrev, fi);
        l.chars.forEach((c, k) => { S.init(c.span, { autoAlpha: 0 }); S.set(c.span, Math.round(t0 + (T * (acc + k)) / total), { autoAlpha: 1 }); });
        acc += cnt;
      });
      if (fPrev < f) S.to(e, fPrev, f, { height: Hh }, "none"); else S.set(e, f, { height: Hh });
      return H;
    };
    return H;
  });

  // ------------------------------------------------------------------ run cells
  const GLYPH = {
    bell: (s, c) => `<path d="M 9 25 C 9 13 12 7.5 17 7.5 C 22 7.5 25 13 25 25" style="${s}"/><path d="M 5 25 L 29 25" style="${s}"/><path d="M 17 3.5 L 17 7" style="${s}"/><circle cx="17" cy="30" r="2.6" fill="${c}"/>`,
    struck: (s, c) => GLYPH.bell(s, c) + `<path d="M 4 4 L 30 30" style="fill:none;stroke:${c};stroke-width:5;stroke-linecap:round"/>`,
    note: (s) => `<path d="M 9 3.5 H 21 L 26 8.5 V 30.5 H 9 Z" style="${s}"/><path d="M 13.5 15 H 21.5 M 13.5 22.5 H 21.5" style="${s}"/>`,
  };
  /** the 34 px glyph as an svg string: "bell" | "struck" | "note", in colour c (4 px stroke, round caps) */
  D.runGlyph = (kind, c) => {
    const s = `fill:none;stroke:${c};stroke-width:4;stroke-linecap:round;stroke-linejoin:round`;
    return `<svg width="34" height="34" viewBox="0 0 34 34" style="overflow:visible">${(GLYPH[kind] || GLYPH.bell)(s, c)}</svg>`;
  };
  const parseCell = (v) => (v == null ? null : typeof v === "string" ? { g: v.split(":")[0], color: v.split(":")[1] }
    : v.text != null ? { g: { text: v.text, kind: v.kind }, color: v.color || v.c } : { g: v.g || v.glyph, color: v.color || v.c });
  /* a later film: a word cell {text: "門", kind: "amber"} is paper with a 4 px amber edge (S.chip's edge: "amber"), for the one cell
     under discussion; fill(i, {text, kind: "amber"}, f) or cells: [{text, kind: "amber"}]. Other kinds as before.
     S.runCells({x, y, n: 10, cells: ["bell:teal", "struck:red", "note:mute", null …], size: 48, gap: 6, legend: true |
     text, onPaper, parent, hidden, z}) — one cell per run: 48 × 48 paper, 3 px ink, radius 6, the glyph in a 34 px box
     (bell = notify, struck = cancel, note = 附註) coloured by the verdict (teal, red, mute); a run not yet made is a
     3 px dashed outline (paper on the mat, ink with onPaper), no glyph. legend: `鈴：通知｜劃掉的鈴：取消` (Bold 40) 56 px
     above the row (paper on the mat, ink on paper). (x, y) = the first cell's top-left; a row of ten is 534 wide. */
  D.def("runCells", function (S, o) {
    o = o || {};
    const cs = o.size || 48, gap = o.gap == null ? 6 : o.gap, onPaper = !!o.onPaper, line = onPaper ? C.ink : C.paper;
    const init = o.cells || [], n = o.n || init.length || 10;
    // perRow : cells wrap into rows `gap` apart; without it one row, exactly as before
    const per = Math.min(n, o.perRow || n), nRows = Math.ceil(n / per), W = per * cs + (per - 1) * gap, HH = nRows * cs + (nRows - 1) * gap;
    const legend = o.legend === true ? "鈴：通知｜劃掉的鈴：取消" : o.legend || null, lgH = legend ? 56 : 0;
    const el = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: HH, zIndex: o.z || 20 });
    const lg = legend ? D.mk("div", "dk-txt dk-bold", el, { left: 0, top: -lgH, fontSize: 40, color: line }, D.esc(legend)) : null;
    const cells = [];
    for (let i = 0; i < n; i++) {
      const left = (i % per) * (cs + gap), top = Math.floor(i / per) * (cs + gap);
      const hollow = D.mk("i", "dk-abs", el, { left, top, width: cs, height: cs, border: `3px dashed ${line}`, borderRadius: "6px" });
      const cell = D.mk("div", "dk-abs", el, { left, top, width: cs, height: cs, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "6px", boxShadow: onPaper ? "none" : SH(3, 4) });
      S.init(cell, { autoAlpha: 0, transformOrigin: "50% 50%" });
      cells.push({ hollow, cell, glyph: null, on: false });
    }
    const H = Object.assign(D.handle(S, el, { x: o.x, y: o.y - lgH, w: Math.max(W, lg ? D.tw(legend, 40, "bold") : 0), h: HH + lgH }, { hidden: o.hidden }), { cells, legendEl: lg, n, W });
    const glyphEl = (i, g, c) => {
      if (g && typeof g === "object") {   // a later film: a word in the cell (Bold 40, ink) on paper, or on grey (kind "grey")
        const ib = g.kind === "amber" ? cs - 8 : cs - 6;   // a later film: inside the amber cell's 4 px edge
        return D.mk("div", "dk-abs dk-bold", cells[i].cell, { left: 0, top: 0, width: ib, height: ib, fontSize: g.size || 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", color: col(c, C.ink) }, D.esc(g.text));
      }
      const ge = D.mk("div", "dk-abs", cells[i].cell, { left: Math.round((cs - 6 - 34) / 2), top: Math.round((cs - 6 - 34) / 2), width: 34, height: 34 }, D.runGlyph(g, col(c, C.ink)));
      return ge;
    };
    /** fill(i, "bell" | "struck" | "note" | "hollow", f, {color}) — cell i takes the glyph on f (the cell sets down from
        1.15×, the glyph knocks in); a later fill replaces it (a flip); "hollow" puts the dashed outline back */
    H.fill = (i, g, f, oo) => {
      oo = oo || {};
      const c = cells[i];
      if (!c) return H;
      if (g === "hollow") {
        if (c.glyph) S.set(c.glyph, f, { autoAlpha: 0 });
        S.set(c.cell, f, { autoAlpha: 0 }); S.set(c.hollow, f, { autoAlpha: 1 });
        c.on = false; c.glyph = null;
        return H;
      }
      const ge = glyphEl(i, g, oo.color);
      S.init(ge, { autoAlpha: 0, transformOrigin: "50% 50%" });
      // a later film: a word cell is paper, or grey with kind "grey" (the cell's colour changes as it sets down or flips)
      const bg = g && typeof g === "object" && g.kind === "grey" ? C.grey : C.paper;
      if (bg !== (c.bg || C.paper)) { S.set(c.cell, c.on ? f : f - 2, { backgroundColor: bg }); c.bg = bg; }
      // a later film: kind "amber" — a paper word cell with a 4 px amber edge (the chip's edge: "amber"); another kind puts the
      // 3 px ink edge back. Cells that never take "amber" are set exactly as before
      const amb = !!(g && typeof g === "object" && g.kind === "amber");
      if (amb !== !!c.amber) { S.set(c.cell, c.on ? f : f - 2, amb ? { borderColor: C.amber, borderWidth: 4 } : { borderColor: C.ink, borderWidth: 3 }); c.amber = amb; }
      if (!c.on) { S.set(c.hollow, f - 2, { autoAlpha: 0 }); S.set(c.cell, f - 2, { autoAlpha: 1, scale: 1.15 }); S.to(c.cell, f - 2, f, { scale: 1 }, "power2.out"); }
      else S.keys(c.cell, f - 2, [{ f, scale: 0.88, ease: "power2.out" }, { f: f + 3, scale: 1, ease: "power2.inOut" }]);
      if (c.glyph) S.set(c.glyph, f - 2, { autoAlpha: 0 });
      S.set(ge, f - 2, { autoAlpha: 1, scale: 1.3 }); S.to(ge, f - 2, f, { scale: 1 }, "power2.out");
      c.on = true; c.glyph = ge;
      return H;
    };
    /** run(list, f0, step = 3) — quick ticks: cell k takes list[k] ("bell:teal", {g, color}, null = skip) on f0 + k·step */
    H.run = (list, f0, step) => { list.forEach((v, k) => { const p = parseCell(v); if (p) H.fill(k, p.g, f0 + k * (step || 3), { color: p.color }); }); return H; };
    /** draw(f0, step = 1) — the empty row draws: the legend prints, the dashed cells set down one by one (cell k on f0 + k·step) */
    H.draw = (f0, step) => {
      step = step == null ? 1 : step;
      cells.forEach((c, k) => { if (c.on) return; S.init(c.hollow, { autoAlpha: 0, transformOrigin: "50% 50%" }); S.set(c.hollow, f0 + k * step - 3, { autoAlpha: 1, scale: 1.2 }); S.to(c.hollow, f0 + k * step - 3, f0 + k * step, { scale: 1 }, "power2.out"); });
      if (lg) { S.init(lg, { autoAlpha: 0 }); S.set(lg, f0 - 6, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(lg, f0 - 6, f0, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); }
      return H;
    };
    /** pulse(f, [i…]) — the filled cells (or the ones named) beat once, peaking on f */
    H.pulse = (f, idx) => { (idx || cells.map((c, k) => k)).forEach((k) => { if (cells[k]) S.keys(cells[k].cell, f - 3, [{ f, scale: 1.12, ease: "power2.out" }, { f: f + 5, scale: 1, ease: "power2.inOut" }]); }); return H; };
    H.cellBox = (i) => ({ x: o.x + (i % per) * (cs + gap), y: o.y + Math.floor(i / per) * (cs + gap), w: cs, h: cs });
    init.forEach((v, k) => { const p = parseCell(v); if (p && p.g !== "hollow") { const c = cells[k], ge = glyphEl(k, p.g, p.color); S.init(c.hollow, { autoAlpha: 0 }); S.init(c.cell, { autoAlpha: 1 }); if (p.g && p.g.kind === "grey") { S.init(c.cell, { backgroundColor: C.grey }); c.bg = C.grey; } if (p.g && p.g.kind === "amber") { S.init(c.cell, { borderColor: C.amber, borderWidth: 4 }); c.amber = true; } c.on = true; c.glyph = ge; } });
    return H;
  });

  // ------------------------------------------------------------------ run strips
  /* S.runStrip({x, y, tag, steps: ["send_notification", {text, state: "lit" | "wrong" | "hollow"}, …] | 12, slot: 300,
     onPaper, parent, hidden, z}) — one run's steps: the run tag as a paper chip (Bold 40) in a `slot`-wide place at the
     left, then the tiles (paper, 3 px ink, radius 6, height 56, JetBrains Mono Bold 40, 12 px each side; steps: n →
     numbered tiles 1 … n, 56 × 56) joined by 4 px arrows 36 long in 48 px gaps. States: lit (C.tint fill), wrong (a red
     4 px outline and red letters), hollow (did not happen: 3 px dashed, no fill, C.mute letters on paper, paper on the
     mat). The arrows are ink on paper and paper on the mat (onPaper). Strips stack at a pitch of 66. */
  D.def("runStrip", function (S, o) {
    o = o || {};
    const onPaper = !!o.onPaper, line = onPaper ? C.ink : C.paper, th = 56, ga = 48, ts = 40;
    const numbered = typeof o.steps === "number";
    const steps = numbered ? Array.from({ length: o.steps }, (v, k) => ({ text: String(k + 1) })) : (o.steps || []).map((s) => (typeof s === "string" ? { text: s } : Object.assign({}, s)));
    const slot = o.slot != null ? o.slot : o.tag ? 300 : 0;
    const el = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: 0, height: th, zIndex: o.z || 20 });
    let tagEl = null;
    if (o.tag) {
      const cw = Math.round(D.tw(o.tag, 40, "bold") + 40 + 6);
      if (cw > slot - 8) console.warn(`runStrip: the tag "${o.tag}" (${cw} px) does not fit its ${slot} px slot`);
      tagEl = D.mk("div", "dk-chip dk-bold", el, { left: 0, top: 0, width: cw, height: th, fontSize: 40 }, D.esc(o.tag));
    }
    const tileW = (s) => (numbered ? th : Math.round(D.tw(s.text, ts, "mono") + 24 + 6));
    // a later film: state "empty" (or option empty: true for every step) — an empty dashed outline (3 px, no fill, no text, no
    // shadow; paper on the mat, ink with onPaper) as wide as its tile will be; fillTile(i, f) sets the tile down in it.
    // The tile it becomes is s.then ("plain" default, "lit", "wrong"). Steps without it are built exactly as before.
    const mkTile = (s, x) => {
      const empty = s.state === "empty" || (o.empty && s.state == null);
      if (empty) s = Object.assign({}, s, { state: s.then || "plain", empty: true });
      const w = tileW(s), hollow = s.state === "hollow";
      const t = D.mk("div", "dk-abs dk-mono", el, { left: x, top: 0, width: w, height: th, background: hollow ? "transparent" : s.state === "lit" ? C.tint : C.paper, border: `3px ${hollow ? "dashed" : "solid"} ${hollow ? line : C.ink}`, borderRadius: "6px", boxShadow: hollow ? "none" : SH(4, 5), color: hollow ? (onPaper ? C.mute : C.paper) : s.state === "wrong" ? C.red : C.ink, fontSize: ts, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 2 }, D.esc(s.text));
      if (o.ligatures === false) Object.assign(t.style, { fontVariantLigatures: "none", fontFeatureSettings: '"liga" 0, "calt" 0' });
      const red = D.mk("i", "dk-abs", t, { left: -4, top: -4, width: w + 2, height: th + 2, border: `4px solid ${C.red}`, borderRadius: "7px" });
      S.init(red, { autoAlpha: s.state === "wrong" ? 1 : 0 });
      S.init(t, { transformOrigin: "50% 50%" });
      if (!empty) return { el: t, red, w, x, s, dx: 0 };
      const ghost = D.mk("div", "dk-abs", el, { left: x, top: 0, width: w, height: th, border: `3px dashed ${line}`, borderRadius: "6px", zIndex: 1 });
      S.init(t, { autoAlpha: 0 });
      return { el: t, red, w, x, s, dx: 0, ghost, empty: true };
    };
    const mkArrow = (x) => {
      const s = D.svgBox(el, x, 0, ga, th, 1);
      D.sv("path", { d: `M 6 ${th / 2} H 41 M 33 ${th / 2 - 8} L 41 ${th / 2} L 33 ${th / 2 + 8}`, style: `fill:none;stroke:${line};stroke-width:4;stroke-linecap:round;stroke-linejoin:round` }, s.svg);
      S.init(s.box, { transformOrigin: "0 50%" });
      return { el: s.box, x, dx: 0 };
    };
    const tiles = [], arrows = [null];
    let x = slot;
    steps.forEach((s, k) => {
      if (k) { arrows.push(mkArrow(x)); x += ga; }
      const T = mkTile(s, x); tiles.push(T); x += T.w;
      // a later film: the arrow into an empty tile is drawn when the tile fills (fillTile)
      if (k && T.empty) { const A = arrows[k]; A.later = true; S.init(A.el, { autoAlpha: 0, scaleX: 0 }); }
    });
    const H = Object.assign(D.handle(S, el, { x: o.x, y: o.y, w: x, h: th }, { hidden: o.hidden }), { tiles, arrows, tagEl, slot });
    H.w = x; H.h = th;
    el.style.width = D.px(x);
    /** fill(f0, step = 4) — the strip fills: tile k drops in on f0 + k·step, the arrow before it draws just ahead of it */
    H.fill = (f0, step) => {
      step = step || 4;
      tiles.forEach((T, k) => {
        const f = f0 + k * step;
        S.init(T.el, { autoAlpha: 0 });
        S.set(T.el, f - 4, { autoAlpha: 1, y: -18 }); S.to(T.el, f - 4, f, { y: 0 }, "power2.in");
        const A = arrows[k];
        if (A) { S.init(A.el, { autoAlpha: 0, scaleX: 0 }); S.set(A.el, f - 6, { autoAlpha: 1 }); S.to(A.el, f - 6, f - 3, { scaleX: 1 }, "power2.out"); }
        if (T.ghost) S.set(T.ghost, f, { autoAlpha: 0 });   // a later film: an empty outline goes as its tile lands
      });
      return H;
    };
    /** a later film: fillTile(i, f, {dur: 5}) — empty tile i fills: its tile sets down in the dashed outline from 1.12× (hard
        settle, complete on f; the outline goes as it starts) and the arrow into it draws just ahead (f − dur … f − dur + 3).
        Any tile can be set down this way; f ≤ 0: filled from frame 0 (a later scene's same call, all filled). */
    H.fillTile = (i, f, oo) => {
      const T = tiles[i];
      if (!T) { console.warn(`runStrip: no tile ${i}`); return H; }
      const n = (oo && oo.dur) || 5, A = arrows[i];
      if (!(f > 0)) {
        S.init(T.el, { autoAlpha: 1 });
        if (T.ghost) S.init(T.ghost, { autoAlpha: 0 });
        if (A && A.later && !A.shown) { A.shown = true; S.init(A.el, { autoAlpha: 1, scaleX: 1 }); }
        return H;
      }
      S.init(T.el, { autoAlpha: 0 });
      S.set(T.el, f - n, { autoAlpha: 1, scale: 1.12 }); S.to(T.el, f - n, f, { scale: 1 }, "power3.out");
      if (T.ghost) S.set(T.ghost, f - n, { autoAlpha: 0 });
      if (A && A.later && !A.shown) { A.shown = true; S.set(A.el, f - n, { autoAlpha: 1 }); S.to(A.el, f - n, f - n + 3, { scaleX: 1 }, "power2.out"); }
      return H;
    };
    /** a later film: tap(i | "tag", f, {k: 1.08}) — tile i (or the tag chip) beats once, peaking on f (3 frames up, 5 back) */
    H.tap = (i, f, oo) => {
      const t = i === "tag" ? tagEl : tiles[i] && tiles[i].el;
      if (!t) return H;
      S.init(t, { transformOrigin: "50% 50%" });
      S.keys(t, f - 3, [{ f, scale: (oo && oo.k) || 1.08, ease: "power2.out" }, { f: f + 5, scale: 1, ease: "power2.inOut" }]);
      return H;
    };
    const tint = (i, f, bg) => { const T = tiles[i]; if (T) S.to(T.el, f - 2, f, { backgroundColor: bg }, "none"); };
    /** light(i, f) — tile i lights (C.tint fill) */
    H.light = (i, f) => { tint(i, f, C.tint); return H; };
    /** wrong(i, f) — tile i turns wrong: red 4 px outline, red letters (a knock) */
    H.wrong = (i, f) => { const T = tiles[i]; if (!T) return H; S.set(T.red, f - 2, { autoAlpha: 1 }); S.to(T.el, f - 2, f, { color: C.red }, "none"); S.keys(T.el, f - 2, [{ f, scale: 1.08, ease: "power2.out" }, { f: f + 4, scale: 1, ease: "power2.inOut" }]); return H; };
    /** plain(i, f) — back to paper and ink */
    H.plain = (i, f) => { const T = tiles[i]; if (!T) return H; S.set(T.red, f, { autoAlpha: 0 }); S.to(T.el, f - 2, f, { color: C.ink, backgroundColor: C.paper }, "none"); return H; };
    /** insert(after, step, f) — a tile is put in after tile `after` (e.g. {text: "再傳", state: "hollow"}): the tiles
        after it slide right (6 frames) and the new one sets down with its arrow on f; indices after it move up by one */
    H.insert = (after, s, f) => {
      s = typeof s === "string" ? { text: s } : s;
      const prev = tiles[after], end = prev.x + prev.dx + prev.w, last = after === tiles.length - 1;
      // not last: the new tile takes the next tile's place (the arrow before that one now points at it) and a new arrow
      // goes after it; last: a new arrow, then the tile
      const T = mkTile(s, end + ga), A = mkArrow(last ? end : end + ga + T.w), dx = T.w + ga;
      tiles.slice(after + 1).forEach((t) => { t.dx += dx; S.to(t.el, f - 8, f - 2, { x: t.dx }, "power2.inOut"); if (t.ghost) S.to(t.ghost, f - 8, f - 2, { x: t.dx }, "power2.inOut"); });
      arrows.slice(after + 2).forEach((a) => { if (a) { a.dx += dx; S.to(a.el, f - 8, f - 2, { x: a.dx }, "power2.inOut"); } });
      S.init(T.el, { autoAlpha: 0 }); S.set(T.el, f - 4, { autoAlpha: 1, scale: 1.14 }); S.to(T.el, f - 4, f, { scale: 1 }, "power2.out");
      // a later film: put in before an empty tile whose arrow waits for it, the waiting arrow (now pointing at the new tile)
      // draws with the insert and the new arrow waits for the empty tile instead; otherwise as before
      const P = last ? null : arrows[after + 1], waits = !!(P && P.later && !P.shown);
      S.init(A.el, { autoAlpha: 0, scaleX: 0 });
      if (waits) { A.later = true; P.shown = true; S.set(P.el, f - 4, { autoAlpha: 1 }); S.to(P.el, f - 4, f - 1, { scaleX: 1 }, "power2.out"); }
      else { S.set(A.el, f - 4, { autoAlpha: 1 }); S.to(A.el, f - 4, f - 1, { scaleX: 1 }, "power2.out"); }
      tiles.splice(after + 1, 0, T);
      if (last) arrows.push(A); else arrows.splice(after + 2, 0, A);
      H.w += dx; H.box.w = H.w; el.style.width = D.px(H.w);
      return H;
    };
    /** tileBox(i) — tile i's box in the strip's parent px (after inserts) */
    H.tileBox = (i) => { const T = tiles[i]; return T && { x: o.x + T.x + T.dx, y: o.y, w: T.w, h: th }; };
    return H;
  });
})();
