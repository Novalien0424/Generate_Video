/* desk-paper.js — paper on the desk: sentence slips (printed strips), the request strip, tags, stamps, chips,
   notes, tape labels, strikes, sheets, bubbles, the shop sign, and the cards (guess, term, split, title,
   take-away, episode map, next episode), the source tag, the bracket, the arrow and the magnifier.
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });

  // a later film (2026-12-17): options tone (a grey or pale-teal ground), h (a shorter cell, text centred) and edge (chip: an
  // amber outline); methods flip(text, f) (turns over in place to a second text) and underline (now on tapes too).
  // Without the new options a chip or tape is drawn exactly as before.
  const TONE = { grey: C.grey, teal: C.teal };
  /* turnable(S, H, e, o, sz, face, pad, bw) — H.text, H.underline(f, {word, color}) and H.flip(text, f, {dur: 6}) on a
     chip (bw 3, pad 1.1 × size) or a tape (bw 0, pad 1.3 × size). The underline is a 5 px bar under the text (or one
     word of it) inside the label, drawn in 4 frames, complete on f; in a short label (h option) it is kept inside the
     border, so it touches the letters' feet. flip: the label squashes to no height (power2.in, f − dur … f − dur/2),
     its text is swapped and its width re-fitted from the left (the left edge stays), and it opens again (power2.out,
     complete on f); underlines drawn before go with the old text. Later calls (underline, another flip) use the new
     text; H.w and H.box follow it (call them in time order). */
  const turnable = (S, H, e, o, sz, face, pad, bw) => {
    H.text = String(o.text);
    const unders = [];
    let cur = null;
    H.underline = (f, oo) => {
      oo = oo || {};
      const t = H.text, k = oo.word != null ? t.indexOf(oo.word) : 0;
      if (k < 0) { console.warn(`${bw ? "chip" : "tape"}: "${oo.word}" is not in "${t}"`); return null; }
      const tw = D.tw(t, sz, face), wd = oo.word != null ? oo.word : t, h = H.h;
      // a later film: color "pencil" (or "mute") — the pencil-grey underline (C.mute: a reasonable guess, not a measurement)
      const col = oo.color === "pencil" || oo.color === "mute" ? C.mute : oo.color === "paper" || o.kind === "ink" ? C.paper : oo.color === "red" ? C.red : C.ink;
      const base = Math.round((h - 2 * bw) / 2 + sz * 0.5 + 2), top = o.h ? Math.min(base, h - 2 * bw - 5) : base;
      const u = D.mk("i", "dk-abs", e, { left: Math.round((H.w - 2 * bw - tw) / 2 + D.tw(t.slice(0, k), sz, face)), top, width: Math.round(D.tw(wd, sz, face)), height: 5, background: col, borderRadius: "2px", zIndex: 2 });
      if (f > 0) { S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(u, f - 4, { autoAlpha: 1 }); S.to(u, f - 4, f, { scaleX: 1 }, "power2.out"); }
      unders.push(u);
      return u;
    };
    const span = (t) => D.mk("span", "dk-abs", e, { left: 0, top: 0, right: 0, bottom: 0, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", lineHeight: 1 }, D.esc(t));
    H.flip = (text, f, oo) => {
      oo = oo || {};
      const n = Math.max(2, oo.dur || 6), mid = f - Math.round(n / 2), t = String(text);
      if (!cur) {   // the label's own text moves into a span (the same place: centred in the same box)
        Array.from(e.childNodes).forEach((nd) => { if (nd.nodeType === 3) e.removeChild(nd); });
        cur = span(H.text);
      }
      const nx = span(t), w2 = Math.round(D.tw(t, sz, face) + pad);
      S.init(nx, { autoAlpha: 0 });
      S.to(e, f - n, mid, { scaleY: 0 }, "power2.in");
      S.set(cur, mid, { autoAlpha: 0 }); S.set(nx, mid, { autoAlpha: 1 }); S.set(e, mid, { width: w2 });
      unders.forEach((u) => S.set(u, mid, { autoAlpha: 0 }));
      unders.length = 0;
      S.to(e, mid, f, { scaleY: 1 }, "power2.out");
      cur = nx; H.text = t; H.w = w2; H.box = Object.assign({}, H.box, { w: w2 });
      return H;
    };
    return H;
  };

  /** S.tape({text, x, y, size: 48, face: "black", hud, tone: "grey" | "teal", h}) — a strip of labelling tape with words
      on it (h: a shorter strip, the text centred; tone: its ground); flip(text, f), underline(f, {word})  */
  D.def("tape", function (S, o) {
    const sz = o.size || 48, face = o.face || "black";
    const w = Math.round(D.tw(o.text, sz, face) + sz * 1.3), h = o.h || Math.round(sz * 1.55);
    if (o.h && o.h < sz + 6) console.warn(`tape: h ${o.h} leaves no room round ${sz} px text`);
    const e = D.mk("div", "dk-tape dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, zIndex: o.z || 30 }, D.esc(o.text));
    if (TONE[o.tone]) e.style.background = TONE[o.tone];
    const H = H0(S, e, o.x, o.y, w, h, o);
    H.w = w; H.h = h;
    return turnable(S, H, e, o, sz, face, sz * 1.3, 0);
  });

  /** S.chip({text, x, y, size: 48, kind: "paper" | "ink" | "hollow", face: "black", tone: "grey" | "teal", h, edge:
      "amber" | "teal" | "red"}) — a small rounded label (h: a shorter chip, the text centred; tone: its ground; edge: a
      4 px coloured outline in place of the ink one: amber, stamp teal or stamp red, a later film added teal and red); light(f),
      underline(f, {word}), flip(text, f) ; edge(color, f, {w: 4}) (a later film: the edge arrives on a beat) */
  const CH_EDGE = { amber: C.amber, teal: C.stampTeal, red: C.red };
  D.def("chip", function (S, o) {
    const sz = o.size || 48, face = o.face || "black";
    const w = Math.round(D.tw(o.text, sz, face) + sz * 1.1), h = o.h || Math.round(sz * 1.6);
    if (o.h && o.h < sz + 8) console.warn(`chip: h ${o.h} leaves no room round ${sz} px text`);
    const e = D.mk("div", "dk-chip dk-" + face + (o.kind && o.kind !== "paper" ? " " + o.kind : ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, zIndex: o.z || 30 }, D.esc(o.text));
    if (o.kind === "hollow") e.style.color = o.onPaper ? C.ink : C.paper, (e.style.borderColor = o.onPaper ? C.ink : C.paper);
    if (TONE[o.tone]) e.style.background = TONE[o.tone];
    if (CH_EDGE[o.edge]) e.style.border = `4px solid ${CH_EDGE[o.edge]}`;
    const H = H0(S, e, o.x, o.y, w, h, o);
    H.w = w; H.h = h;
    /** turn into the ink (lit) chip on f */
    H.light = (f) => { S.to(e, f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); return H; };
    /* edge(color, f, {w: 4}) — a later film: a coloured edge ("amber" | "teal" | "red", or a CSS colour) laid over the chip's own
       edge, set down from 1.06× over 4 frames, complete on f (f ≤ 0: there from frame 0); called again it changes
       colour on f; edge(null, f) takes it away on f. It follows a flip (it is the chip's own box). Returns the element. */
    const bw0 = CH_EDGE[o.edge] ? 4 : 3;
    H.edge = (color, f, oo) => {
      oo = oo || {};
      const c = CH_EDGE[color] || color, ew = oo.w || 4;
      if (!H.edgeEl) {
        H.edgeEl = D.mk("i", "dk-abs", e, { left: -bw0, top: -bw0, right: -bw0, bottom: -bw0, border: `${ew}px solid ${c || C.ink}`, borderRadius: "999px", boxSizing: "border-box", zIndex: 3 });
        S.init(H.edgeEl, { autoAlpha: 0, transformOrigin: "50% 50%" });
        if (color == null) return H.edgeEl;
        if (!(f > 0)) S.init(H.edgeEl, { autoAlpha: 1 });
        else { S.set(H.edgeEl, f - 4, { autoAlpha: 1, scale: 1.06 }); S.to(H.edgeEl, f - 4, f, { scale: 1 }, "power3.out"); }
      } else if (color == null) S.set(H.edgeEl, f, { autoAlpha: 0 });
      else S.set(H.edgeEl, f, { autoAlpha: 1, borderColor: c });
      return H.edgeEl;
    };
    /* underline(f, {word, color}) — a 5 px underline under the chip's text (or one word of it), inside the chip, drawn in
       4 frames, complete on f; ink (paper on an ink chip). Returns the element. (a later film; a later film: through turnable, the
       same place and look on a chip of the default height) */
    return turnable(S, H, e, o, sz, face, sz * 1.1, bw0);
  });

  /** S.note({text, x, y, size: 40, face: "bold"}) — a small paper note (≥ 40 px), e.g. 約 26 萬種接法 */
  D.def("note", function (S, o) {
    const sz = o.size || 40, face = o.face || "bold";
    const lines = String(o.text).split("\n");
    const w = Math.round(Math.max(...lines.map((l) => D.tw(l, sz, face))) + sz * 0.9), h = Math.round(sz * (1.25 * lines.length + 0.55));
    const e = D.mk("div", "dk-paper dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, lineHeight: 1.25, padding: `${Math.round(sz * 0.27)}px ${Math.round(sz * 0.42)}px`, whiteSpace: "nowrap", borderRadius: "6px", boxShadow: SH(5, 6), zIndex: o.z || 30 }, lines.map(D.esc).join("<br>"));
    const H = H0(S, e, o.x, o.y, w, h, o);
    H.w = w; H.h = h;
    return H;
  });

  /** S.tag({text, x, y, size: 44, color: "ink" | "red", point: "down" | "up" | "left" | null}) — a label with a
      pointer notch; (x, y) is the tip of the pointer (or the top-left without one). snap(f): it snaps on in 3 frames. */
  D.def("tag", function (S, o) {
    const sz = o.size || 44, col = o.color === "red" ? C.red : C.ink, face = o.face || "black";
    const w = Math.round(D.tw(o.text, sz, face) + sz * 0.9), h = Math.round(sz * 1.5), nt = 16;
    let x = o.x, y = o.y;
    if (o.point === "down") { x -= w / 2; y -= h + nt; } else if (o.point === "up") { x -= w / 2; y += nt; } else if (o.point === "left") { x += nt; y -= h / 2; }
    const e = D.mk("div", "dk-abs dk-" + face, S.parent(o), { left: x, top: y, width: w, height: h, zIndex: o.z || 40 });
    const box = D.mk("div", "dk-abs", e, { width: w, height: h, background: C.paper, border: `4px solid ${col}`, borderRadius: "8px", boxShadow: SH(5, 6), color: col, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap" }, D.esc(o.text));
    if (o.point) {
      const nd = o.point === "down" ? `M ${w / 2 - 14} ${h - 2} L ${w / 2} ${h + nt} L ${w / 2 + 14} ${h - 2}` : o.point === "up" ? `M ${w / 2 - 14} 2 L ${w / 2} ${-nt} L ${w / 2 + 14} 2` : `M 2 ${h / 2 - 14} L ${-nt} ${h / 2} L 2 ${h / 2 + 14}`;
      const s = D.svgBox(e, 0, 0, w, h, 2);
      D.sv("path", { d: nd + " Z", style: `fill:${C.paper};stroke:${col};stroke-width:4;stroke-linejoin:round` }, s.svg);
      s.box.style.overflow = "visible";
    }
    const H = H0(S, e, x, y, w, h + nt, o);
    H.w = w; H.h = h; H.boxEl = box;
    H.snap = (f) => { H.in(f, "oversize", { dur: 3, scale: 1.22 }); return H; };
    return H;
  });

  /** S.stamp({text, x, y, size: 96, color: "red" | "teal", tick, hud}) — a rubber-stamp impression (level, rough
      edge). (x, y) = centre. hit(f): it hits on f (2 frames) and leaves ink; {shake: true} knocks the desk. */
  D.def("stamp", function (S, o) {
    const sz = o.size || 96, teal = o.color === "teal", tick = o.tick || teal;
    const tkw = tick ? Math.round(sz * 0.95) : 0;
    const w = Math.round(D.tw(o.text, sz, "black") + sz * 0.7 + tkw), h = Math.round(sz * 1.45), bw = Math.max(6, Math.round(sz * 0.08));
    const e = D.mk("div", "dk-stamp " + (teal ? "teal" : "red"), S.parent(o), { left: o.x - w / 2, top: o.y - h / 2, width: w, height: h, fontSize: sz, borderWidth: bw + "px", zIndex: o.z || 42 });
    if (tick) e.innerHTML = `<svg width="${tkw}" height="${sz}" viewBox="0 0 100 100" style="margin-right:${Math.round(sz * 0.08)}px"><path d="M 10 55 L 40 82 L 92 18" style="fill:none;stroke:${C.stampTeal};stroke-width:16;stroke-linecap:round;stroke-linejoin:round"/></svg>`;
    D.mk("span", "", e, null, D.esc(o.text));
    e.style.filter = S.rough;
    const H = H0(S, e, o.x - w / 2, o.y - h / 2, w, h, { hidden: true });
    H.w = w; H.h = h;
    H.hit = (f, oo) => {
      S.set(e, f - 2, { autoAlpha: 1, scale: 1.18 });
      S.to(e, f - 2, f, { scale: 1 }, "power3.in");
      if (oo && oo.shake) S.shake(f, oo.amp || 6);
      return H;
    };
    return H;
  });

  /** S.strike({x0, y0, x1, y1, color: "ink", w: 8}) — a struck-through line; hit(f) draws it in 3 frames */
  D.def("strike", function (S, o) {
    const x = Math.min(o.x0, o.x1) - 10, y = Math.min(o.y0, o.y1) - 10;
    const s = D.svgBox(S.parent(o), x, y, Math.abs(o.x1 - o.x0) + 20, Math.abs(o.y1 - o.y0) + 20, o.z || 44);
    const p = D.sv("path", { d: `M ${o.x0 - x} ${o.y0 - y} L ${o.x1 - x} ${o.y1 - y}`, pathLength: 1, style: `fill:none;stroke:${o.color === "red" ? C.red : C.ink};stroke-width:${o.w || 8};stroke-linecap:round;stroke-dasharray:1 1.2;stroke-dashoffset:1` }, s.svg);
    const H = H0(S, s.box, x, y, 0, 0);
    H.hit = (f) => { S.to(p, f - 3, f, { strokeDashoffset: 0 }, "power2.out"); return H; };
    H.clear = (f) => { S.to(p, f - 4, f, { strokeDashoffset: -1.1 }, "power2.in"); return H; };
    return H;
  });

  /* S.sentence({text, x, y, size: 46, n, marks: ["有人"], w, printer}) — one finished output of the model, printed on
     a strip (44–48 px Noto Bold), optionally numbered. mark(word, f, "amber" | "red" | "teal" | "ink"): the key word
     lights (amber = the chosen continuation, a highlight behind ink; red = a word the model made up; teal = a right
     answer or a kept rule, in stamp teal with a teal underline; ink = an ink underline, pointed at without a verdict;
     one kind per word). print(f, dur): it prints
     out of the desk printer (from its left end), complete on f. wordBox(word) = the word's world box (for tags). */
  D.def("sentence", function (S, o) {
    const sz = o.size || 46, face = "bold";
    const bd = o.n != null ? Math.round(sz * 1.05) : 0, padL = Math.round(sz * 0.45), padR = Math.round(sz * 0.55);
    // pill : the numbered tab grows into a pill as wide as its digits + 0.6 × their size (two digits: "10" at
    // mono 40 makes it 72 wide) and the text moves right by the extra; without it, the fixed circle as before
    const nfs = Math.max(40, Math.round(sz * 0.86)), bw = bd && o.pill ? Math.max(bd, Math.round(D.tw(String(o.n), nfs, "mono") + nfs * 0.6)) : bd;
    const tw = D.tw(o.text, sz, face), w = o.w || Math.round(padL + (bd ? bw + sz * 0.4 : 0) + tw + padR), h = Math.round(sz * 1.62);
    const e = D.mk("div", "dk-paper dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, borderRadius: "4px", boxShadow: SH(6, 7), zIndex: o.z || 20 });
    const tx = padL + (bd ? bw + Math.round(sz * 0.4) : 0), ty = Math.round((h - sz) / 2) - 2;
    if (bd) D.mk("div", "dk-abs dk-mono", e, { left: padL - 6, top: (h - bd) / 2 - 3, width: bw, height: bd, borderRadius: bw > bd ? D.px(bd / 2) : "50%", background: C.ink, color: C.paper, fontSize: Math.max(40, Math.round(sz * 0.86)), lineHeight: bd + "px", textAlign: "center" }, String(o.n));
    // the text, split at the words that can be marked
    const words = (o.marks || []).slice().sort((a, b) => o.text.indexOf(a) - o.text.indexOf(b));
    const line = D.mk("div", "dk-txt", e, { left: tx, top: ty, fontSize: sz, zIndex: 2 });
    let i = 0;
    const spans = {};
    for (const wd of words) {
      const k = o.text.indexOf(wd, i);
      if (k < 0) continue;
      if (k > i) D.mk("span", "", line, null, D.esc(o.text.slice(i, k)));
      const sp = D.mk("span", "", line, { position: "relative", zIndex: 2 }, D.esc(wd));
      const pre = D.tw(o.text.slice(0, k), sz, face), ww = D.tw(wd, sz, face);
      const hl = D.mk("i", "dk-abs", e, { left: tx + pre - 4, top: ty - 6, width: ww + 8, height: sz + 14, background: C.amber, borderRadius: "4px", zIndex: 1 });
      S.init(hl, { scaleX: 0, transformOrigin: "0 50%" });
      const ul = D.mk("i", "dk-abs", e, { left: tx + pre, top: ty + sz + 6, width: ww, height: 5, background: C.red, zIndex: 1 });
      S.init(ul, { scaleX: 0, transformOrigin: "0 50%" });
      spans[wd] = { sp, hl, ul, x: tx + pre, w: ww };
      i = k + wd.length;
    }
    if (i < o.text.length) D.mk("span", "", line, null, D.esc(o.text.slice(i)));
    const H = H0(S, e, o.x, o.y, w, h, o);
    Object.assign(H, { w, h, spans, size: sz });
    H.mark = (wd, f, kind) => {
      const q = spans[wd];
      if (kind === "red") { S.to(q.sp, f - 2, f, { color: C.red }, "none"); S.to(q.ul, f - 3, f, { scaleX: 1 }, "power2.out"); }
      else if (kind === "teal" || kind === "ink") {
        // teal = a right answer or a kept rule (stamp teal, readable on paper); ink = pointed at, no verdict
        q.ul.style.background = kind === "teal" ? C.stampTeal : C.ink;
        if (kind === "teal") S.to(q.sp, f - 2, f, { color: C.stampTeal }, "none");
        S.to(q.ul, f - 3, f, { scaleX: 1 }, "power2.out");
      }
      else S.to(q.hl, f - 3, f, { scaleX: 1 }, "power2.out");
      return H;
    };
    H.unmark = (wd, f) => { const q = spans[wd]; S.to([q.hl, q.ul], f - 2, f, { scaleX: 0 }, "none"); S.to(q.sp, f - 2, f, { color: C.ink }, "none"); return H; };
    H.wordBox = (wd) => { const q = spans[wd]; return { x: o.x + q.x, y: o.y + ty, w: q.w, h: sz }; };
    /** printed beside the desk printer, head first: the slip slides 40 px out of the printer while its text is
        printed left → right (reading order), complete on f (`dur` frames, linear like a printer). The print's clip
        stays on the slip afterwards (clip-path inset 0: anything parented to the slip that reaches outside its box is
        cut, and the slip shows no drop shadow), as every delivered episode was built. {unclip: true} clears it on f
        (clip-path none), so rings, tags and marks parented to the slip show whole; the slip keeps its printed look
        (no shadow) unless {shadow: true} gives it the paper shadow back on f. */
    H.print = (f, dur, oo) => {
      oo = oo || {};
      const n = dur || 14;
      S.init(e, { autoAlpha: 0 });
      S.set(e, f - n, { autoAlpha: 1, x: -40, clipPath: `inset(0px ${w}px 0px 0px)` });
      S.to(e, f - n, f, { x: 0, clipPath: "inset(0px 0px 0px 0px)" }, "none");
      if (oo.unclip || oo.shadow) S.set(e, f, Object.assign({ boxShadow: oo.shadow ? SH(6, 7) : "none" }, oo.unclip ? { clipPath: "none" } : {}));
      return H;
    };
    // ---- Added later: the text in pieces (tokens), dividers between them, an end marker
    const endX = w - 3 + 10, endW = Math.max(22, Math.round(sz * 0.5));   // the end marker: just past the right edge
    const pieceGeo = (pieces) => {
      let acc = "";
      const out = pieces.map((p) => { const a = D.tw(acc, sz, face); acc += p; return { text: p, x: tx + a, w: D.tw(acc, sz, face) - a }; });
      if (!o.text.startsWith(acc)) console.warn(`sentence: the pieces do not spell the text's start ("${acc.slice(0, 24)}…")`);
      return out;
    };
    /** pieceBoxes(pieces) — world boxes of consecutive pieces of the text from its start (["店", "長", …]; a piece ""
        is the end marker's place, just past the slip's right edge). For S.stepDot and for tags. */
    H.pieceBoxes = (pieces) => pieceGeo(pieces).map((g) => (g.text === "" ? { x: o.x + endX, y: o.y + 3 + ty - 7, w: endW, h: sz + 8 } : { x: Math.round(o.x + 3 + g.x), y: o.y + 3 + ty, w: Math.round(g.w), h: sz }));
    /** textBox() — the world box of the whole text */
    H.textBox = () => ({ x: o.x + 3 + tx, y: o.y + 3 + ty, w: Math.round(tw), h: sz });
    /** dividers(pieces, f0, f1, {color: "mute"}) — thin pencil-grey rules (3 px) at the boundaries between the pieces,
        drawn left → right across [f0, f1] (each draws down in 2 frames; f0 ≤ 0: there from frame 0). A last piece ""
        adds the end marker: a dashed outline (paper on the mat, onPaper: ink) just past the slip's right edge, drawn on
        f1 (print the slip with {unclip: true} so it shows). Returns {els, endEl, boxes, pulse(f0, step = 2, {end}),
        pulseEnd(f)}: pulse flashes each piece in turn (tint behind it, 4 frames), left → right. */
    H.dividers = (pieces, f0, f1, oo) => {
      oo = oo || {};
      const G = pieceGeo(pieces), vis = G.filter((g) => g.text !== ""), hasEnd = G.length > vis.length;
      const col = oo.color === "grey" ? C.grey : oo.color && oo.color !== "mute" ? oo.color : C.mute;
      const xs = vis.slice(1).map((g) => g.x);
      const els = xs.map((xx, k) => {
        const d = D.mk("i", "dk-abs", e, { left: Math.round(xx - 1.5), top: ty - 4, width: 3, height: sz + 8, background: col, borderRadius: "2px", zIndex: 3 });
        const t = xs.length > 1 ? Math.round(f0 + ((f1 - f0) * k) / (xs.length - 1)) : f1;
        if (f0 > 0) { S.init(d, { autoAlpha: 0 }); S.set(d, t - 2, { autoAlpha: 1, clipPath: "inset(0% 0% 100% 0%)" }); S.to(d, t - 2, t, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); }
        return d;
      });
      let endEl = null;
      if (hasEnd) {
        endEl = D.mk("i", "dk-abs", e, { left: endX - 3, top: ty - 7, width: endW, height: sz + 8, border: `3px dashed ${o.onPaper ? C.ink : C.paper}`, borderRadius: "4px", zIndex: 3 });
        D.allow(endEl, "allow-overflow");
        if (f0 > 0) { S.init(endEl, { autoAlpha: 0 }); S.set(endEl, f1, { autoAlpha: 1 }); }
      }
      const flash = vis.map((g) => { const fl = D.mk("i", "dk-abs", e, { left: Math.round(g.x - 2), top: ty - 6, width: Math.round(g.w + 4), height: sz + 12, background: C.tint, borderRadius: "4px", zIndex: 1 }); S.init(fl, { autoAlpha: 0 }); return fl; });
      const R = { els, endEl, boxes: H.pieceBoxes(pieces) };
      R.pulseEnd = (t) => { if (endEl) { S.to(endEl, t - 3, t, { scale: 1.25 }, "power2.out"); S.to(endEl, t, t + 6, { scale: 1 }, "power2.inOut"); } return R; };
      R.pulse = (t0, st, o2) => {
        st = st == null ? 2 : st;
        flash.forEach((fl, k) => { const t = t0 + k * st; S.set(fl, t - 2, { autoAlpha: 1 }); S.set(fl, t + 2, { autoAlpha: 0 }); });
        if (o2 && o2.end) R.pulseEnd(t0 + flash.length * st);
        return R;
      };
      return R;
    };
    /** underline(f, {color: "ink"}) — a 5 px underline under the whole text, drawn left → right (4 frames) */
    H.underline = (f, oo) => {
      const u = D.mk("i", "dk-abs", e, { left: tx, top: ty + sz + 6, width: Math.round(tw), height: 5, background: (oo && oo.color) || C.ink, borderRadius: "2px", zIndex: 3 });
      if (f > 0) { S.init(u, { scaleX: 0, transformOrigin: "0 50%" }); S.to(u, f - 4, f, { scaleX: 1 }, "power2.out"); }
      return u;
    };
    return H;
  });

  /** S.printer({x, y, h}) — the small desk printer a sentence slip comes out of; (x, y) = top-left, its mouth is at
      x + 70 (put the slip's left edge there). */
  D.def("printer", function (S, o) {
    const h = o.h || 110, w = 74;
    const s = D.svgBox(S.parent(o), o.x, o.y, w, h, o.z || 22);
    D.sv("rect", { x: 6, y: 6, width: w - 6, height: h - 6, rx: 10, style: `fill:${C.shadow}` }, s.svg);
    D.sv("rect", { x: 0, y: 0, width: w - 6, height: h - 6, rx: 10, style: `fill:${C.teal};stroke:${C.ink};stroke-width:3` }, s.svg);
    D.sv("rect", { x: w - 20, y: 12, width: 8, height: h - 30, style: `fill:${C.ink}` }, s.svg);
    D.sv("circle", { cx: 22, cy: 24, r: 7, style: `fill:${C.ink}` }, s.svg);
    return H0(S, s.box, o.x, o.y, w, h, o);
  });

  /** S.request({from, to, x, y, size: 48}) — the request strip: `from` → `to`. underline(word, f) underlines a word of `from`. */
  D.def("request", function (S, o) {
    const sz = o.size || 48, face = "bold";
    const wa = D.tw(o.from, sz, face), wb = D.tw(o.to, sz, face), ar = sz * 1.6, pad = Math.round(sz * 0.5);
    const w = Math.round(pad * 2 + wa + ar + wb), h = Math.round(sz * 1.75);
    const e = D.mk("div", "dk-paper dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, borderRadius: "4px", zIndex: o.z || 22 });
    const ty = Math.round((h - sz) / 2) - 2;
    D.mk("div", "dk-txt", e, { left: pad, top: ty, fontSize: sz }, D.esc(o.from));
    D.mk("div", "dk-txt", e, { left: pad + wa + ar, top: ty, fontSize: sz }, D.esc(o.to));
    const s = D.svgBox(e, pad + wa + 10, 0, ar - 20, h, 2);
    D.sv("path", { d: `M 4 ${h / 2} H ${ar - 34} M ${ar - 48} ${h / 2 - 14} L ${ar - 32} ${h / 2} L ${ar - 48} ${h / 2 + 14}`, style: `fill:none;stroke:${C.ink};stroke-width:5;stroke-linecap:round;stroke-linejoin:round` }, s.svg);
    const H = H0(S, e, o.x, o.y, w, h, o);
    Object.assign(H, { w, h });
    H.underline = (wd, f) => {
      const k = o.from.indexOf(wd), x0 = pad + D.tw(o.from.slice(0, k), sz, face), ww = D.tw(wd, sz, face);
      const u = D.mk("i", "dk-abs", e, { left: x0, top: ty + sz + 6, width: ww, height: 7, background: C.ink });
      S.init(u, { scaleX: 0, transformOrigin: "0 50%" });
      S.to(u, f - 3, f, { scaleX: 1 }, "power2.out");
      return H;
    };
    return H;
  });

  /** S.sheet({x, y, w, h, hollow, onPaper, lines: 0}) — a sheet of paper (lines = faint ruled lines, no words);
      hollow: a dashed outline with no fill (a thing that does not exist). */
  D.def("sheet", function (S, o) {
    const e = D.mk("div", "dk-paper" + (o.hollow ? " hollow" : "") + (o.onPaper ? " on-paper" : ""), S.parent(o), { left: o.x, top: o.y, width: o.w, height: o.h, zIndex: o.z || 10 });
    for (let k = 0; k < (o.lines || 0); k++) D.mk("i", "dk-abs", e, { left: 40, top: 60 + k * 46, width: o.w - 80, height: 4, background: o.hollow ? "transparent" : C.tint });
    return Object.assign(H0(S, e, o.x, o.y, o.w, o.h, o), { w: o.w, h: o.h });
  });

  /** S.bubble({text, x, y, w, size: 44, side: "right" | "left", hollow, onPaper, parent}) — a chat bubble; text wraps to w.
      type(f0, f1): the text types out with a caret (seek-safe). sway(f0, f1): leans one way, then the other. */
  D.def("bubble", function (S, o) {
    const sz = o.size || 44, face = o.face || "bold", pad = Math.round(sz * 0.6);
    const lines = D.wrap(o.text, sz, face, (o.w || 900) - 2 * pad);
    const w = o.w || Math.round(Math.max(...lines.map((l) => D.tw(l, sz, face))) + 2 * pad), lh = Math.round(sz * 1.36), h = lines.length * lh + 2 * pad - (lh - sz);
    // a later film: onPaper gives a hollow bubble its ink outline (desk.css .hollow.on-paper); without it as before
    const e = D.mk("div", "dk-bubble dk-" + face + (o.side === "left" ? " left" : "") + (o.hollow ? " hollow" : "") + (o.onPaper ? " on-paper" : ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 20 });
    const chars = [];
    lines.forEach((l, k) => {
      const ln = D.mk("div", "dk-txt", e, { left: pad - 3, top: pad - 3 - Math.round(sz * 0.04) + k * lh, fontSize: sz });
      for (const ch of l) chars.push(D.mk("span", "", ln, null, D.esc(ch)));
    });
    const H = H0(S, e, o.x, o.y, w, h, o);
    Object.assign(H, { w, h, lines, chars });
    H.type = (f0, f1) => {
      const caret = D.mk("i", "dk-abs", e, { width: Math.round(sz * 0.12), height: sz, background: C.ink, top: 0, left: 0, zIndex: 3 });
      S.init(chars, { opacity: 0 });
      S.init(caret, { autoAlpha: 0 });
      const n = chars.length;
      S.set(caret, f0, { autoAlpha: 1, x: pad - 3, y: pad - 3 });
      let k = 0;
      lines.forEach((l, li) => {
        let xx = pad - 3;
        for (const ch of l) {
          const f = Math.round(f0 + ((f1 - f0) * (k + 1)) / n);
          xx += D.tw(ch, sz, face);
          S.set(chars[k], f, { opacity: 1 });
          S.set(caret, f, { x: xx + 2, y: pad - 3 + li * lh });
          k++;
        }
      });
      S.blink(caret, f1, f1 + 45, 30);
      S.set(caret, f1 + 45, { autoAlpha: 0 });
      return H;
    };
    H.sway = (f0, f1, amp) => {
      amp = amp || 40; let f = f0, s = 1;
      while (f + 10 <= f1) { S.to(e, f, f + 10, { x: s * amp }, "sine.inOut"); f += 10; s = -s; }
      S.to(e, f, Math.max(f + 1, f1), { x: 0 }, "sine.inOut");
      return H;
    };
    return H;
  });

  /** S.sign({text: "松柏店", x, y, size: 110, hollow: true}) — a shop sign; hollow = dashed board and outlined
      letters (a place that does not exist). */
  D.def("sign", function (S, o) {
    const sz = o.size || 110, w = Math.round(D.tw(o.text, sz, "black") + sz * 1.0), h = Math.round(sz * 1.6);
    const e = D.mk("div", "dk-paper dk-black" + (o.hollow ? " hollow" : ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: o.z || 20 }, D.esc(o.text));
    if (o.hollow) { e.style.color = "transparent"; e.style.webkitTextStroke = `3px ${C.paper}`; }
    return Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h });
  });

  /* S.stepTags({steps: ["切成小塊", "換成數字", …], x, y, size: 48, gap: 77, ahead: false, onPaper}) — a row of small
     tags joined by arrows, lighting one by one (a film, S13). light(k, f): step k prints in ink (6 frames, complete
     on f) and the arrow into it draws; the step lit before goes back to its outline. Steps not yet reached are hidden
     (ahead: true shows every step and arrow as outlines from the start or from in()). done(f): the lit step goes
     back to its outline. The row is one handle: out(f, how) takes it away whole. Width: H.w. */
  D.def("stepTags", function (S, o) {
    const sz = o.size || 48, gap = o.gap || Math.round(sz * 1.6), steps = o.steps || [], col = o.onPaper ? C.ink : C.paper;
    const ws = steps.map((t) => Math.round(D.tw(t, sz, "black") + sz * 1.1)), h = Math.round(sz * 1.6);
    const W = ws.reduce((a, b) => a + b, 0) + gap * Math.max(0, steps.length - 1);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: h, zIndex: o.z || 30 });
    const H = Object.assign(H0(S, g, o.x, o.y, W, h, o), { w: W, h });
    const ol = [], ink = [], arr = [], xs = [];
    let x = 0;
    steps.forEach((t, k) => {
      xs.push(x);
      if (k) {
        const aw = gap - 20, s = D.svgBox(g, x - gap + 10, 0, aw, h, 2), m = h / 2;
        D.sv("path", { d: `M 3 ${m} H ${aw - 5} M ${aw - 21} ${m - 14} L ${aw - 5} ${m} L ${aw - 21} ${m + 14}`, style: `fill:none;stroke:${col};stroke-width:6;stroke-linecap:round;stroke-linejoin:round` }, s.svg);
        arr.push(s.box);
      }
      const e = D.mk("div", "dk-step dk-black", g, { left: x, top: 0, width: ws[k], height: h, fontSize: sz, zIndex: 3 }, D.esc(t));
      if (o.onPaper) { e.style.color = C.ink; e.style.borderColor = C.ink; }
      ol.push(e);
      ink.push(D.mk("div", "dk-step ink dk-black", g, { left: x, top: 0, width: ws[k], height: h, fontSize: sz, zIndex: 4 }, D.esc(t)));
      x += ws[k] + gap;
    });
    if (!o.ahead) S.init([...ol, ...arr], { autoAlpha: 0 });
    S.init(ink, { autoAlpha: 0 });
    let cur = -1;
    H.light = (k, f) => {
      // an outline and its ink tag are never both up (the check reads text under text as occluded)
      if (cur >= 0 && cur !== k) { S.set(ink[cur], f - 6, { autoAlpha: 0 }); S.set(ol[cur], f - 6, { autoAlpha: 1 }); }
      S.set(ol[k], f - 6, { autoAlpha: 0 });
      S.set(ink[k], f - 6, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
      S.to(ink[k], f - 6, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      S.set(ink[k], f, { clipPath: "none" });
      if (k > 0 && !o.ahead) {
        S.set(arr[k - 1], f - 6, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
        S.to(arr[k - 1], f - 6, f - 2, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      }
      cur = k;
      return H;
    };
    H.done = (f) => { if (cur >= 0) { S.set(ink[cur], f, { autoAlpha: 0 }); S.set(ol[cur], f, { autoAlpha: 1 }); } cur = -1; return H; };
    Object.assign(H, { tags: ol, inks: ink, arrows: arr });
    /* chipLine(k, text, f, {line: 1 | 2, kind: "paper" | "grey" | "ink" | "hollow", size: 40, face: "bold", tab, w, how,
       onPaper}) → chip handle (added 2026-12-16 for a later film training strip) — a chip (Bold 40, 64 tall) centred under
       station k, its top 92 px under the row's top (line 2: 162). It belongs to the row (moves and leaves with it) and
       stays while another station is lit. f ≤ 0: there from frame 0; otherwise it slides down out from under the
       station (8 frames, power3.out, complete on f), or arrives as handle.in(f, how) when `how` is given.
       kind "grey": a grey chip (a scope tag); "hollow": a dashed slot sized for `text` (paper dashes on the mat, ink
       with onPaper) with no words in it until fill(f) prints them. tab: a grey tab (Bold 40) on the chip's top-right
       corner from the chip's arrival. The chip handle: tab(text, f) clicks the tab on (4 frames) and returns its
       handle; fill(f) (hollow only); .slot (the dashed element), .tabH, .text, .box (world). */
    const lines = {};
    H.chipLines = lines;
    H.chipLine = (k, text, f, oo) => {
      oo = oo || {};
      if (xs[k] == null) { console.warn(`stepTags: no station ${k}`); return null; }
      const csz = oo.size || 40, face = oo.face || "bold", line = oo.line || 1, kind = oo.kind || (oo.hollow ? "hollow" : "paper");
      const cw = Math.round(oo.w || D.tw(text, csz, face) + csz * 1.1), chh = Math.round(csz * 1.6);
      const lx = Math.round(xs[k] + ws[k] / 2 - cw / 2), ly = 92 + (line - 1) * 70;
      const st = { left: lx, top: ly, width: cw, height: chh, fontSize: csz, zIndex: 5 };
      const mkChip = (kd, words) => {
        const e = D.mk("div", "dk-chip dk-" + face + (kd === "ink" ? " ink" : kd === "hollow" ? " hollow" : ""), g, st, D.esc(words));
        if (kd === "grey") e.style.background = C.grey;
        if (kd === "hollow") { e.style.borderColor = o.onPaper || oo.onPaper ? C.ink : C.paper; e.style.color = o.onPaper || oo.onPaper ? C.ink : C.paper; }
        return e;
      };
      const el = mkChip(kind, kind === "hollow" ? oo.slotText || "" : text);
      const box = { x: o.x + lx, y: o.y + ly, w: cw, h: chh };
      const L = Object.assign(D.handle(S, el, box, {}), { w: cw, h: chh, text, kind, line, station: k, slot: kind === "hollow" ? el : null });
      if (oo.how) L.in(f, oo.how);
      else if (f > 0) {
        S.init(el, { autoAlpha: 0 });
        S.set(el, f - 8, { autoAlpha: 1, y: -24, clipPath: "inset(24px -10% -30% -10%)" });
        S.to(el, f - 8, f, { y: 0, clipPath: "inset(0px -10% -30% -10%)" }, "power3.out");
        S.set(el, f, { clipPath: "none" });
      }
      // the tab: on the chip's top-right corner, 12 px down from the chip's top so it stays clear of the stations
      L.tab = (t, ft, o2) => {
        const tw = Math.round(D.tw(t, 40, "bold") + 32), tx = lx + cw - 12, ty = ly - 12;
        const te = D.mk("div", "dk-abs dk-bold", g, { left: tx, top: ty, width: tw, height: 52, background: C.grey, color: C.ink, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(3, 4), fontSize: 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 6 }, D.esc(t));
        if (ty < h + 2 && xs.some((sx, i) => tx < sx + ws[i] && tx + tw > sx)) console.warn(`stepTags: the tab "${t}" touches a station`);
        const TH = D.handle(S, te, { x: o.x + tx, y: o.y + ty, w: tw, h: 52 }, {});
        if (ft > 0) { S.init(te, { autoAlpha: 0 }); S.set(te, ft - 4, { autoAlpha: 1, y: -14 }); S.to(te, ft - 4, ft, { y: 0 }, "power3.out"); }
        L.tabH = TH;
        return TH;
      };
      if (oo.tab) L.tab(oo.tab, f);
      // a hollow slot fills: the dashed outline goes and the paper chip prints in its place (8 frames, complete on f)
      L.fill = (ff, words) => {
        if (kind !== "hollow") { console.warn("stepTags: fill() is for a hollow chip line"); return L; }
        const fe = mkChip("paper", words || text);
        if (ff <= 0) { S.init(el, { autoAlpha: 0 }); return L; }
        S.init(fe, { autoAlpha: 0 });
        S.set(el, ff - 8, { autoAlpha: 0 });
        S.set(fe, ff - 8, { autoAlpha: 1, clipPath: "inset(-10% 100% -30% -2%)" });
        S.to(fe, ff - 8, ff, { clipPath: "inset(-10% -4% -30% -2%)" }, "none");
        S.set(fe, ff, { clipPath: "none" });
        L.filled = fe;
        return L;
      };
      (lines[k] = lines[k] || {})[line] = L;
      return L;
    };
    return H;
  });

  // ------------------------------------------------------------------ cards
  function card(S, o, w, h, cls) {
    const e = D.mk("div", "dk-paper " + (cls || ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 40 });
    return { e, H: Object.assign(H0(S, e, o.x, o.y, w, h, { hidden: o.hidden !== false }), { w, h }) };
  }

  // ------------------------------------------------------------------ the sorting card's rows (2026-12-16, a later film)
  // A row is a Bold label and its option chips (Black 44, paper with an ink edge, 70 tall), laid out the same on the
  // sorting card (S.guessCard({rows})) and alone as a strip (S.guessRow), so a row brought back later matches.
  const rowChipH = (cs) => Math.round(cs * 1.6);
  const optChip = (parent, t, x, y, cs) => {
    const mono = /^[0-9.]+$/.test(t), w = Math.round(D.tw(t, cs, mono ? "mono" : "black") + cs * 1.1), h = rowChipH(cs);
    const el = D.mk("div", "dk-chip " + (mono ? "dk-mono" : "dk-black"), parent, { left: x, top: y, width: w, height: h, fontSize: cs, zIndex: 3 }, D.esc(t));
    return { el, x, y, w, h, text: t };
  };
  const rowParts = (parent, r, g) => {   // g: {x, y, labW, ls, cs, gap, colGap}
    const ch = rowChipH(g.cs), lw = D.tw(r.label, g.ls, "bold");
    const lab = D.mk("div", "dk-txt dk-bold", parent, { left: g.x, top: g.y + Math.round((ch - g.ls) / 2) - 2, fontSize: g.ls, zIndex: 3 }, D.esc(r.label));
    let cx = Math.round(g.x + (g.labW != null ? g.labW : lw) + g.colGap);
    const chips = (r.options || []).map((t) => { const c = optChip(parent, t, cx, g.y, g.cs); cx += c.w + g.gap; return c; });
    return { lab, lw, lx: g.x, labTop: g.y + Math.round((ch - g.ls) / 2) - 2, chips, end: chips.length ? cx - g.gap : g.x + lw, y: g.y, h: ch, ls: g.ls };
  };
  // one wipe left → right across several elements (parent px spans [a, b]), each on its own text element; complete on f1
  const sweep = (S, items, f0, f1) => {
    const A = Math.min(...items.map((i) => i.a)), B = Math.max(...items.map((i) => i.b));
    const T = (v) => Math.round(f0 + ((f1 - f0) * (v - A)) / Math.max(1, B - A));
    items.forEach((it) => {
      if (f1 <= 0) { S.init(it.el, { autoAlpha: 1 }); return; }
      const s = Math.min(T(it.a), f1 - 2), e = Math.max(s + 2, T(it.b));
      S.init(it.el, { autoAlpha: 0 });
      S.set(it.el, s, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% -2%)" });
      S.to(it.el, s, e, { clipPath: "inset(-20% -4% -20% -2%)" }, "none");
      S.set(it.el, e, { clipPath: "none" });
    });
  };
  const inkChip = (S, el, f, until) => {
    S.to(el, f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none");
    if (until != null) S.to(el, until - 2, until, { backgroundColor: C.paper, color: C.ink }, "none");
  };
  const tapEl = (S, el, f, k) => { S.to(el, f - 3, f, { scale: k || 1.1 }, "power2.out"); S.to(el, f, f + 5, { scale: 1 }, "power2.inOut"); };
  const underlineEl = (S, parent, x, y, w, f) => {
    const u = D.mk("i", "dk-abs", parent, { left: x, top: y, width: w, height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
    if (f > 0) { S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(u, f - 4, { autoAlpha: 1 }); S.to(u, f - 4, f, { scaleX: 1 }, "power2.out"); }
    return u;
  };
  /* the sorting card: S.guessCard({q, rows: [{label, options: [a, b]}], options: [confidence chips], w: 1600, size: 56,
     qFace: "black", rowSize: 48, chipSize: 44, rowPitch: 90, optionsX: 60}) — the guess card (teal rule, heading lines,
     ring timer in the top-right corner) with labelled rows of chips under the heading (rows at a pitch of 90, the
     first 36 px under the heading) and the `options` as a last row of the same chips (no label). Height: heading +
     rows + 52 (628 with a two-line heading at 56, three rows and the confidence row). */
  function rowsCard(S, o) {
    const sz = o.size || 56, w = o.w || 1600, qf = o.qFace || "black";
    const qs = Array.isArray(o.q) ? o.q.map(String) : String(o.q || "").split("\n"), lh = Math.round(sz * 1.25);
    const ls = o.rowSize || 48, cs = o.chipSize || 44, ch = rowChipH(cs), pitch = o.rowPitch || 90, gap = 24;
    const R0 = 70 + (qs.length - 1) * lh + sz + 36, nR = o.rows.length;
    const labW = Math.ceil(Math.max(...o.rows.map((r) => D.tw(r.label, ls, "bold"))));
    const opts = o.options || [], optY = R0 + nR * pitch;
    const h = Math.round((opts.length ? optY : R0 + (nR - 1) * pitch) + ch + 52);
    const { e, H } = card(S, o, w, h);
    const X = (v) => o.x + 3 + v, Y = (v) => o.y + 3 + v;
    D.mk("i", "dk-abs", e, { left: 0, top: 26, width: w - 6, height: 6, background: C.teal });
    H.lines = qs.map((t, k) => D.mk("div", "dk-txt dk-" + qf, e, { left: 60, top: 70 + k * lh, fontSize: sz, zIndex: 2 }, D.esc(t)));
    const ringR = 87, band = 40, ro = ringR + band / 2 + 3, rbx = ro + 4, ringL = w - 54 - 2 * ro;
    const rs = D.svgBox(e, ringL, 36, 2 * rbx, 2 * rbx, 3);
    D.sv("circle", { cx: rbx, cy: rbx, r: ringR, style: `fill:none;stroke:${C.tint};stroke-width:${band}` }, rs.svg);
    const ring = D.sv("circle", { cx: rbx, cy: rbx, r: ringR, pathLength: 1, transform: `rotate(-90 ${rbx} ${rbx})`, style: `fill:none;stroke:${C.ink};stroke-width:${band};stroke-dasharray:1 1;stroke-dashoffset:1` }, rs.svg);
    D.sv("circle", { cx: rbx, cy: rbx, r: ro, style: `fill:none;stroke:${C.ink};stroke-width:4` }, rs.svg);
    H.ringEl = rs.box;
    const rows = o.rows.map((r, k) => rowParts(e, r, { x: 60, y: R0 + k * pitch, labW, ls, cs, gap, colGap: 40 }));
    let ox = o.optionsX || 60;
    const oc = opts.map((t) => { const c = optChip(e, t, ox, optY, cs); ox += c.w + gap; return c; });
    // limits: nothing under the ring, nothing past the card's right edge, the card above the caption band
    const ringBot = 36 + 2 * rbx;
    qs.forEach((t, k) => { if (70 + k * lh < ringBot && 60 + D.tw(t, sz, qf) > ringL - 12) console.warn(`guessCard: line ${k + 1} runs under the ring timer: ${t}`); });
    rows.forEach((r, k) => { if (r.y < ringBot && r.end > ringL - 12) console.warn(`guessCard: row ${k + 1} runs under the ring timer`); if (r.end > w - 60) console.warn(`guessCard: row ${k + 1} is wider than the card`); });
    if (ox - gap > w - 60) console.warn("guessCard: the options row is wider than the card");
    if (!o.parent && !o.hud && o.y + h > 900) console.warn(`guessCard: the card reaches y ${o.y + h} (the caption band starts at 900)`);
    H.rows = rows; H.chips = oc.map((c) => c.el); H.optBox = { x: X(60), y: Y(optY), w: Math.max(0, ox - gap - 60), h: ch };
    H.in = ((orig) => (f, how, oo) => orig(f, how || "oversize", oo))(H.in);
    H.ring = (f0, f1) => { S.to(ring, f0, f1, { strokeDashoffset: 0 }, "none"); return H; };
    H.ringFull = (f) => { if (!(f > 0)) S.init(ring, { strokeDashoffset: 0 }); else S.set(ring, f, { strokeDashoffset: 0 }); return H; };
    if (o.ringFull) H.ringFull(0);
    const chipOf = (k, i) => (k === "options" ? oc[i] : rows[k] && rows[k].chips[i]);
    const rowItems = (r) => [{ el: r.lab, a: r.lx, b: r.lx + r.lw }, ...r.chips.map((c) => ({ el: c.el, a: c.x, b: c.x + c.w }))];
    /** rowIn(k, f, {dur: 10}) — row k prints left → right (label, then its chips), complete on f; a row given a rowIn
        is hidden until then (f ≤ 0: there from frame 0) */
    H.rowIn = (k, f, oo) => { const r = rows[k]; if (r) sweep(S, rowItems(r), f - ((oo && oo.dur) || 10), f); return H; };
    /** optionsIn(f, {dur: 10}) — the last row of chips prints (hidden until then once called) */
    H.optionsIn = (f, oo) => { if (oc.length) sweep(S, oc.map((c) => ({ el: c.el, a: c.x, b: c.x + c.w })), f - ((oo && oo.dur) || 10), f); return H; };
    /** pick(i, f, {until}) — option i lights (ink), and goes back to paper on `until` */
    H.pick = (i, f, oo) => { if (oc[i]) inkChip(S, oc[i].el, f, oo && oo.until); return H; };
    /** pickRow(k, i, f, {until}) — chip i of row k lights */
    H.pickRow = (k, i, f, oo) => { const c = chipOf(k, i); if (c) inkChip(S, c.el, f, oo && oo.until); return H; };
    /** tap(k, i, f) — chip i of row k (k "options": the last row; i "label": the row's label) beats once (10 %) */
    H.tap = (k, i, f) => { const el = i === "label" ? rows[k] && rows[k].lab : (chipOf(k, i) || {}).el; if (el) tapEl(S, el, f); return H; };
    /** tapRun(i, f0, step = 4) — chip i of every row taps, top to bottom */
    H.tapRun = (i, f0, step) => { rows.forEach((r, k) => H.tap(k, i, f0 + k * (step || 4))); return H; };
    /** underline(k, f) — a 5 px ink underline under row k's label (4 frames) */
    H.underline = (k, f) => { const r = rows[k]; return r ? underlineEl(S, e, r.lx, r.labTop + ls + 7, Math.round(r.lw), f) : null; };
    /** qMark(k, word, f, {kind: "amber" | "ink", until}) — the amber highlighter behind `word` in heading line k (or an
        ink underline under it), complete on f; until: it goes. Returns the element. */
    H.qMark = (k, word, f, oo) => {
      oo = oo || {};
      const t = qs[k] || "", i = t.indexOf(word);
      if (i < 0) { console.warn(`guessCard: "${word}" is not in line ${k + 1}`); return null; }
      const x0 = 60 + D.tw(t.slice(0, i), sz, qf), ww = D.tw(word, sz, qf), y0 = 70 + k * lh;
      const amb = (oo.kind || "amber") === "amber";
      const m = amb ? D.mk("i", "dk-abs", e, { left: x0 - 4, top: y0 - 6, width: ww + 8, height: sz + 12, background: C.amber, borderRadius: "4px", zIndex: 1 })
        : D.mk("i", "dk-abs", e, { left: x0, top: y0 + sz + 6, width: ww, height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
      // a later film: {now: true} — settled from frame 0 (a frame carried over a cut); without it as before
      if (oo.now) S.init(m, { autoAlpha: 1, scaleX: 1, transformOrigin: "0 50%" });
      else {
        S.init(m, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" });
        S.set(m, f - 3, { autoAlpha: 1 }); S.to(m, f - 3, f, { scaleX: 1 }, "power2.out");
      }
      if (oo.until != null) S.set(m, oo.until, { autoAlpha: 0 });
      return m;
    };
    /** rowTab(k, text, f, {kind: "grey"}) → handle — a small tab (Bold 40) clicks on at the right end of row k */
    H.rowTab = (k, text, f, oo) => {
      oo = oo || {};
      const r = rows[k], tw = Math.round(D.tw(text, 40, "bold") + 40), tx = r.end + 28, ty = r.y + Math.round((ch - 60) / 2);
      if (tx + tw > w - 30) console.warn(`guessCard: the tab "${text}" runs past the card`);
      const te = D.mk("div", "dk-abs dk-bold", e, { left: tx, top: ty, width: tw, height: 60, background: oo.kind === "paper" ? C.paper : C.grey, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(3, 4), fontSize: 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 4 }, D.esc(text));
      const TB = D.handle(S, te, { x: X(tx), y: Y(ty), w: tw, h: 60 }, {});
      if (f > 0) { S.init(te, { autoAlpha: 0 }); S.set(te, f - 4, { autoAlpha: 1, x: 18 }); S.to(te, f - 4, f, { x: 0 }, "power3.out"); }
      return TB;
    };
    /** lineTab(k, text, f, {chip: false, kind, tone: "grey", face, size: 40, h, gap: 28, how}) → handle  — a tab
        clicks on `gap` px past heading line k's last character, centred on the line (4 frames from 18 px right, complete
        on f; `how`: a handle entrance instead; f ≤ 0: there from frame 0): a grey tape (S.tape, Bold 40, 62 tall) or,
        with chip: true, an S.chip (Black 40, 64 tall; kind "paper" | "ink" | "hollow", tone). Its box is world px;
        flip(text, f) turns it over in place, underline(f, {word}) marks it. Warns past the card or under the ring. */
    H.lineTab = (k, text, f, oo) => {
      oo = oo || {};
      const t = qs[k];
      if (t == null) { console.warn(`guessCard: lineTab: no heading line ${k + 1}`); return null; }
      const ts = oo.size || 40, chip = !!oo.chip, th = oo.h || Math.round(ts * (chip ? 1.6 : 1.55));
      const tx = Math.round(60 + D.tw(t, sz, qf) + (oo.gap != null ? oo.gap : 28)), ty = Math.round(70 + k * lh + (sz - th) / 2);
      const spec = { text, size: ts, face: oo.face || (chip ? "black" : "bold"), h: oo.h, kind: chip ? oo.kind : undefined, tone: chip ? oo.tone : oo.tone || "grey", onPaper: true, parent: e, x: tx, y: ty, z: 4, hidden: f > 0 };
      const TB = chip ? D.chip(S, spec) : D.tape(S, spec);
      TB.box = { x: X(tx), y: Y(ty), w: TB.w, h: TB.h };
      if (tx + TB.w > w - 30) console.warn(`guessCard: the tab "${text}" runs past the card`);
      if (ty < ringBot && tx + TB.w > ringL - 12) console.warn(`guessCard: the tab "${text}" runs under the ring timer`);
      if (f > 0) {
        if (oo.how) TB.in(f, oo.how);
        else { S.set(TB.el, f - 4, { autoAlpha: 1, x: 18 }); S.to(TB.el, f - 4, f, { x: 0 }, "power3.out"); }
      }
      return TB;
    };
    /** loop(k, f, {dur: 10}) — a dashed ink loop draws once round row k's chips (left → right, complete on f) */
    H.loop = (k, f, oo) => {
      const r = rows[k], c0 = r.chips[0], pd = 8;
      if (!c0) return null;
      const bx = c0.x - pd - 3, by = r.y - pd - 3, bw = r.end - c0.x + 2 * pd + 6, bh = ch + 2 * pd + 6;
      const s = D.svgBox(e, bx, by, bw, bh, 4);
      D.sv("rect", { x: 3, y: 3, width: bw - 6, height: bh - 6, rx: Math.round((bh - 6) / 2), style: `fill:none;stroke:${C.ink};stroke-width:5;stroke-dasharray:16 11;stroke-linecap:round` }, s.svg);
      const n = (oo && oo.dur) || 10;
      if (f > 0) { S.init(s.box, { autoAlpha: 0 }); S.set(s.box, f - n, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(s.box, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); }
      return s.box;
    };
    /** cursor(k, f0, f1, {period: 30}) — the amber cursor blinks at row k's left (in the card's margin) from f0 to f1 */
    H.cursor = (k, f0, f1, oo) => {
      const r = rows[k] || { y: optY };
      const cu = D.mk("i", "dk-abs", e, { left: 30, top: r.y + Math.round((ch - ls - 14) / 2), width: 9, height: ls + 14, background: C.amber, borderRadius: "3px", zIndex: 3 });
      S.init(cu, { autoAlpha: 0 }); S.set(cu, f0, { autoAlpha: 1 }); S.blink(cu, f0, f1, (oo && oo.period) || 30);
      if (!(oo && oo.keep)) S.set(cu, f1, { autoAlpha: 0 });
      return cu;
    };
    /** rowBox(k) · chipBox(k, i) (k "options" for the last row) · labelBox(k): world boxes */
    H.rowBox = (k) => { const r = rows[k]; return { x: X(r.lx), y: Y(r.y), w: r.end - r.lx, h: ch }; };
    H.chipBox = (k, i) => { const c = chipOf(k, i); return c && { x: X(c.x), y: Y(c.y), w: c.w, h: c.h }; };
    H.labelBox = (k) => { const r = rows[k]; return { x: X(r.lx), y: Y(r.labTop), w: r.lw, h: ls }; };
    return H;
  }
  /* S.guessRow({label, options: [a, b], extra: [{text, tick}], x, y, size: 48, chipSize: 44, parent, hidden, z: 40}) — one
     row of the sorting card alone, on a paper strip (padding 18 × 28): the label (Bold 48), its chips (Black 44) and,
     40 px further, `extra` chips (a confidence chip brought back with it); a chip with tick: true keeps 64 px after it
     for a pencil tick. pick(i, f, {until}) (chips counted options first, then extra), tap(i, f), underline(f) (the
     label), tick(i, f) (a pencil-grey tick after chip i, drawn in 4 frames), chipBox(i), labelBox(). .w .h */
  D.def("guessRow", function (S, o) {
    o = o || {};
    const ls = o.size || 48, cs = o.chipSize || 44, ch = rowChipH(cs), padX = 28, padY = 18;
    const e = D.mk("div", "dk-paper", S.parent(o), { left: o.x || 0, top: o.y || 0, width: 10, height: 10, zIndex: o.z || 40 });
    const r = rowParts(e, { label: o.label, options: o.options }, { x: padX, y: padY, labW: null, ls, cs, gap: 24, colGap: 40 });
    let ex = r.end + 40;
    const ticks = [];
    const extra = (o.extra || []).map((sp) => {
      const t = typeof sp === "string" ? { text: sp } : sp, c = optChip(e, t.text, ex, padY, cs);
      ex += c.w + (t.tick ? 64 : 0) + 24;
      ticks.push(t.tick ? { x: c.x + c.w + 12, y: padY + Math.round((ch - 44) / 2) } : null);
      return c;
    });
    const end = extra.length ? ex - 24 : r.end, W = Math.round(end + padX + 6), Hh = padY * 2 + ch + 6;
    e.style.width = D.px(W); e.style.height = D.px(Hh);
    const x = o.x || 0, y = o.y || 0;
    if (!o.parent && !o.hud && (x < 40 || x + W > 1880 || y + Hh > 900)) console.warn(`guessRow: x ${x}–${x + W}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const all = [...r.chips, ...extra];
    const H = Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, label: r.lab, chips: all.map((c) => c.el) });
    H.pick = (i, f, oo) => { if (all[i]) inkChip(S, all[i].el, f, oo && oo.until); return H; };
    H.tap = (i, f) => { const el = i === "label" ? r.lab : all[i] && all[i].el; if (el) tapEl(S, el, f); return H; };
    H.underline = (f) => underlineEl(S, e, r.lx, r.labTop + ls + 7, Math.round(r.lw), f);
    H.tick = (i, f) => {
      const tp = ticks[i - r.chips.length];
      if (!tp) { console.warn("guessRow: tick: that chip has no tick: true"); return null; }
      const s = D.svgBox(e, tp.x, tp.y, 52, 44, 4);
      D.sv("path", { d: "M 6 24 L 19 37 L 46 7", style: `fill:none;stroke:${C.mute};stroke-width:7;stroke-linecap:round;stroke-linejoin:round` }, s.svg);
      if (f > 0) { S.init(s.box, { autoAlpha: 0 }); S.set(s.box, f - 4, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(s.box, f - 4, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); }
      return s.box;
    };
    H.chipBox = (i) => { const c = all[i]; return c && { x: x + 3 + c.x, y: y + 3 + c.y, w: c.w, h: c.h }; };
    H.labelBox = () => ({ x: x + 3 + r.lx, y: y + 3 + r.labTop, w: r.lw, h: ls });
    return H;
  });
  /* S.guessCard({q, options: ["1","2","3","6"], x, y, w: 1240, size: 84}) — the question put to the viewer, its option
     chips and a ring timer. in(f) (from oversize) · ring(f0, f1) fills it (the motion of the hold) ·
     pick(i, f) lights option i · stampOver(text, f) stamps across the options (red).
     q may hold several lines ("line 1\nline 2" or ["line 1", "line 2"]): each line after the first is set
     round(1.25 × size) below the one before and the card grows by that much per line, the chips moving down with it
     (the layout a film groups B and D built by hand). A one-line q is laid out exactly as before. Lines whose
     top is beside the ring must end left of it (w − 286 from the card's left edge): with several lines a console
     warning (a check error under --strict) says when one does not. .lines = the line elements. */
  D.def("guessCard", function (S, o) {
    if (o.rows && o.rows.length) return rowsCard(S, o);   // the sorting card (2026-12-16): its own layout, below
    const sz = o.size || 84, w = o.w || 1240, opts = o.options || [], qf = o.qFace || "black";
    const qs = Array.isArray(o.q) ? o.q.map(String) : String(o.q).split("\n"), lh = Math.round(sz * 1.25), extra = (qs.length - 1) * lh;
    const hasOpts = opts.length > 0, h = Math.round(sz * 1.6 + 60 + (hasOpts ? 150 : 0) + 40) + extra;
    const { e, H } = card(S, o, w, h);
    D.mk("i", "dk-abs", e, { left: 0, top: 26, width: w - 6, height: 6, background: C.teal });
    H.lines = qs.map((t, k) => D.mk("div", "dk-txt dk-" + qf, e, { left: 60, top: 70 + k * lh, fontSize: sz }, D.esc(t)));
    // the ring timer: r 87 with a 40 px band (a film found the r 58 / 22 px ring did not register as motion in a
    // freeze scan and scaled it 1.5× per group, E with a thicker band); its outline sits just outside the band.
    // Card size unchanged: the ring fills the card's top-right corner, clear of the option chips' row.
    const ringR = 87, band = 40, ro = ringR + band / 2 + 3, rbx = ro + 4;
    const rs = D.svgBox(e, w - 54 - 2 * ro, 36, 2 * rbx, 2 * rbx, 3);
    // ringSize "small" : the ring at 66 % in the corner (150 px across, top 16);
    // a one-line card without options is then sz + 108 tall with its line centred (Black 72: 180, line top 54)
    if (o.ringSize === "small") {
      rs.box.style.top = "16px";
      S.init(rs.box, { scale: 0.66, transformOrigin: "100% 0%" });
      if (!hasOpts && qs.length === 1) {
        const h2 = Math.max(sz + 108, 16 + Math.ceil(0.66 * 2 * rbx) + 14);
        e.style.height = h2 + "px"; H.h = h2; H.box.h = h2;
        H.lines[0].style.top = Math.round((h2 - sz) / 2) + "px";
      }
    }
    // several lines only (a one-line card stays exactly as it was, warnings included: check --strict fails on one)
    // a later film: with ringSize "small" the warnings use the small ring's box (top 16, 66 %, right edge kept); else as before
    const rSmall = o.ringSize === "small", rBot = rSmall ? 16 + 0.66 * 2 * rbx : 36 + 2 * rbx, rLeft = rSmall ? w - 54 - 2 * ro + 0.34 * 2 * rbx : w - 54 - 2 * ro;
    if (qs.length > 1) qs.forEach((t, k) => { if (70 + k * lh < rBot && 60 + D.tw(t, sz, qf) > rLeft - 12) console.warn(`guessCard: line ${k + 1} runs under the ring timer: ${t}`); });
    D.sv("circle", { cx: rbx, cy: rbx, r: ringR, style: `fill:none;stroke:${C.tint};stroke-width:${band}` }, rs.svg);
    const ring = D.sv("circle", { cx: rbx, cy: rbx, r: ringR, pathLength: 1, transform: `rotate(-90 ${rbx} ${rbx})`, style: `fill:none;stroke:${C.ink};stroke-width:${band};stroke-dasharray:1 1;stroke-dashoffset:1` }, rs.svg);
    D.sv("circle", { cx: rbx, cy: rbx, r: ro, style: `fill:none;stroke:${C.ink};stroke-width:4` }, rs.svg);
    H.ringEl = rs.box;
    const chips = [];
    let cx = 60;
    opts.forEach((t) => {
      const mono = /^[0-9.]+$/.test(t), cs = mono ? 72 : 60;
      const cw = Math.max(150, Math.round(D.tw(t, cs, mono ? "mono" : "black") + 80)), ch = 112;
      const c = D.mk("div", "dk-chip " + (mono ? "dk-mono" : "dk-black"), e, { left: cx, top: h - ch - 46, width: cw, height: ch, fontSize: cs, borderRadius: "16px" }, D.esc(t));
      chips.push(c); cx += cw + 40;
    });
    H.chips = chips; H.optBox = { x: o.x + 40, y: o.y + h - 180, w: cx, h: 150 };
    H.in = ((orig) => (f, how, oo) => orig(f, how || "oversize", oo))(H.in);
    H.ring = (f0, f1) => { S.to(ring, f0, f1, { strokeDashoffset: 0 }, "none"); return H; };
    /** ringFull(f) — the ring full from f (f ≤ 0: from frame 0, a scene that opens on a held card); option ringFull: true
        is the same from frame 0  */
    H.ringFull = (f) => { if (!(f > 0)) S.init(ring, { strokeDashoffset: 0 }); else S.set(ring, f, { strokeDashoffset: 0 }); return H; };
    if (o.ringFull) H.ringFull(0);
    if (!o.parent && !o.hud && o.y + H.h > 900 && o.ringSize === "small") console.warn(`guessCard: the card reaches y ${o.y + H.h} (the caption band starts at 900)`);
    H.pick = (i, f) => { S.to(chips[i], f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); return H; };
    H.stampOver = (text, f, oo) => {
      const st = D.stamp(S, Object.assign({ text, x: o.x + Math.min(cx, w) / 2, y: o.y + h - 100, size: 110, z: (o.z || 40) + 2, parent: S.parent(o) }, oo || {}));
      st.hit(f, { shake: true });
      return st;
    };
    // ---- Added later: the marks a plain card takes (the sorting card has its own, as before)
    const findIn = (k, word, nth) => {
      const t = qs[k] || "";
      let i = -1;
      for (let c = 0; c <= (nth || 0); c++) { i = t.indexOf(word, i + 1); if (i < 0) break; }
      if (i < 0) { console.warn(`guessCard: "${word}" is not in line ${k + 1}`); return null; }
      return { x0: 60 + D.tw(t.slice(0, i), sz, qf), ww: D.tw(word, sz, qf), y0: 70 + k * lh };
    };
    /** qMark(k, word, f, {kind: "amber" | "ink", until, nth}) — the amber highlighter behind `word` in line k (or a 5 px
        ink underline under it), complete on f (3 frames); until: it goes on that frame. Returns the element. */
    H.qMark = (k, word, f, oo) => {
      oo = oo || {};
      const q = findIn(k, word, oo.nth);
      if (!q) return null;
      const m = (oo.kind || "amber") === "amber"
        ? D.mk("i", "dk-abs", e, { left: q.x0 - 4, top: q.y0 - 6, width: q.ww + 8, height: sz + 12, background: C.amber, borderRadius: "4px", zIndex: -1 })   // under the line (the card is its own stacking context)
        : D.mk("i", "dk-abs", e, { left: q.x0, top: q.y0 + sz + 6, width: q.ww, height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
      if (f > 0 && !oo.now) { S.init(m, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(m, f - 3, { autoAlpha: 1 }); S.to(m, f - 3, f, { scaleX: 1 }, "power2.out"); }   // a later film: {now: true} = settled from frame 0, as f ≤ 0
      if (oo.until != null) S.set(m, oo.until, { autoAlpha: 0 });
      return m;
    };
    /** cursor(k, word, f0, f1, {period: 30, keep}) — the amber cursor blinks in `word` of line k (the blank `＿＿`) from
        f0; gone on f1 unless keep. Returns it. */
    H.cursor = (k, word, f0, f1, oo) => {
      oo = oo || {};
      const q = findIn(k, word, oo.nth);
      if (!q) return null;
      const cw = Math.max(9, Math.round(sz * 0.16));
      const cu = D.mk("i", "dk-abs", e, { left: Math.round(q.x0 + q.ww / 2 - cw / 2), top: q.y0 - 2, width: cw, height: sz + 4, background: C.amber, borderRadius: "3px", zIndex: 3 });
      S.init(cu, { autoAlpha: 0 }); S.set(cu, f0, { autoAlpha: 1 }); S.blink(cu, f0, f1, oo.period || 30);
      if (!oo.keep) S.set(cu, f1, { autoAlpha: 0 });
      return cu;
    };
    /** tab(text, f, {x: 60, size: 44, face: "black"}) → tape handle — a tab on the card's top edge (S.tape parented to the
        card, 40 px above it), dropping on (4 frames, complete on f; f ≤ 0: there from frame 0) */
    H.tab = (text, f, oo) => {
      oo = oo || {};
      const T = D.tape(S, { text, size: oo.size || 44, face: oo.face || "black", x: oo.x == null ? 60 : oo.x, y: -40, parent: e, hidden: f > 0, z: 6 });
      if (f > 0) T.in(f, "drop", { dur: 4 });
      if (T.w + (oo.x == null ? 60 : oo.x) > rLeft) console.warn(`guessCard: the tab "${text}" reaches the ring timer`);
      return T;
    };
    /** loop(f, {dur: 10}) — a dashed ink loop draws once round the option chips (left → right, complete on f) */
    H.loop = (f, oo) => {
      if (!chips.length) return null;
      const pd = 14, top = h - 112 - 46, bx = 60 - pd - 3, by = top - pd - 3, bw = cx - 40 - 60 + 2 * pd + 6, bh = 112 + 2 * pd + 6;
      const s = D.svgBox(e, bx, by, bw, bh, 4);
      D.sv("rect", { x: 3, y: 3, width: bw - 6, height: bh - 6, rx: 28, style: `fill:none;stroke:${C.ink};stroke-width:5;stroke-dasharray:16 11;stroke-linecap:round` }, s.svg);
      const n = (oo && oo.dur) || 10;
      if (f > 0) { S.init(s.box, { autoAlpha: 0 }); S.set(s.box, f - n, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(s.box, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); }
      return s.box;
    };
    /** pick(i, f, {until}) — as before; until: the chip goes back to paper on that frame (a pick that goes back) */
    H.pick = ((orig) => (i, f, oo) => { orig(i, f); if (oo && oo.until != null && chips[i]) S.to(chips[i], oo.until - 2, oo.until, { backgroundColor: C.paper, color: C.ink }, "none"); return H; })(H.pick);
    /** wordBox(k, word, {nth}) — world box of `word` in line k; lineBox(k) — of line k */
    H.wordBox = (k, word, oo) => { const q = findIn(k, word, oo && oo.nth); return q && { x: o.x + 3 + q.x0, y: o.y + 3 + q.y0, w: Math.round(q.ww), h: sz }; };
    H.lineBox = (k) => ({ x: o.x + 63, y: o.y + 73 + k * lh, w: Math.round(D.tw(qs[k] || "", sz, qf)), h: sz });
    return H;
  });

  /* S.termCard({term, face: "mono" | "black", size: 150, sub: {text, size, face}, x, y, w}) — a new term, printed large
     (Latin terms in JetBrains Mono, Chinese in Noto Black, ≥ 140 px). in(f) sets it down from oversize;
     subIn(f) drops the second line; tab(text, f) adds a tab on its top edge (e.g. 第 6 集). */
  D.def("termCard", function (S, o) {
    const sz = o.size || 150, face = o.face || (/^[\x00-\x7F]+$/.test(o.term) ? "mono" : "black");
    const sub = o.sub || null, ssz = sub ? sub.size || 56 : 0, sface = sub ? sub.face || (/^[\x00-\x7F]+$/.test(sub.text) ? "mono" : "bold") : "";
    const tw = Math.max(D.tw(o.term, sz, face), sub ? D.tw(sub.text, ssz, sface) : 0);
    const w = o.w || Math.round(tw + 2 * Math.max(90, sz * 0.6)), h = Math.round(sz * 1.5 + (sub ? ssz * 1.5 + 10 : 0) + 70);
    const { e, H } = card(S, o, w, h);
    D.mk("i", "dk-abs", e, { left: 0, top: 22, width: w - 6, height: 6, background: C.teal });
    D.mk("div", "dk-txt dk-" + face, e, { left: Math.round((w - D.tw(o.term, sz, face)) / 2), top: 56, fontSize: sz }, D.esc(o.term));
    let subEl = null;
    if (sub) {
      subEl = D.mk("div", "dk-txt dk-" + sface, e, { left: Math.round((w - D.tw(sub.text, ssz, sface)) / 2), top: Math.round(56 + sz * 1.28), fontSize: ssz }, D.esc(sub.text));
      if (sub.later) S.init(subEl, { autoAlpha: 0 });
    }
    H.in = ((orig) => (f, how, oo) => orig(f, how || "oversize", oo))(H.in);
    H.subIn = (f) => { S.set(subEl, f - 5, { autoAlpha: 1, y: -40 }); S.to(subEl, f - 5, f, { y: 0 }, "power2.in"); return H; };
    H.tab = (text, f) => {
      const ts = 44, tw2 = Math.round(D.tw(text, ts, "black") + 50), th = 70;
      const t = D.mk("div", "dk-chip dk-black ink", e, { left: w - tw2 - 40, top: -th + 18, width: tw2, height: th, fontSize: ts, borderRadius: "10px 10px 0 0", zIndex: -1 }, D.esc(text));
      const T = D.handle(S, t, { x: w - tw2 - 40, y: -th, w: tw2, h: th }, { hidden: true });
      S.set(t, f - 4, { autoAlpha: 1, y: 40 }); S.to(t, f - 4, f, { y: 0 }, "power3.out");
      return T;
    };
    return H;
  });

  /** S.splitCard({left, right, x, y, w: 1500, size: 60}) — two halves split by a centre line; half(0 | 1, f) prints a half. */
  D.def("splitCard", function (S, o) {
    const sz = o.size || 60, w = o.w || 1500, h = Math.round(sz * 2.6);
    const { e, H } = card(S, o, w, h);
    const s = D.svgBox(e, w / 2 - 3, 18, 6, h - 42, 2);
    D.sv("path", { d: `M 3 0 V ${h - 42}`, style: `stroke:${C.ink};stroke-width:5;stroke-dasharray:14 10` }, s.svg);
    const halves = [o.left, o.right].map((t, k) => {
      const tw = D.tw(t, sz, "black");
      const el = D.mk("div", "dk-txt dk-black", e, { left: Math.round(k * w / 2 + (w / 2 - tw) / 2), top: Math.round((h - sz) / 2) - 3, fontSize: sz }, D.esc(t));
      S.init(el, { autoAlpha: 0 });
      return el;
    });
    H.half = (k, f) => {
      S.set(halves[k], f - 8, { autoAlpha: 1, clipPath: k ? "inset(0% 0% 0% 100%)" : "inset(0% 100% 0% 0%)" });
      S.to(halves[k], f - 8, f, { clipPath: "inset(0% 0% 0% 0%)" }, "power2.out");
      return H;
    };
    H.halves = halves;
    return H;
  });

  /* S.titleCard({ep: "第 3 集", words: ["它","其實","在","接龍"], series: "AI 是怎麼想的", size: 160, y: 360})
     The episode title as word slips (≥ 150 px) centred as the hero, the episode number as a red stamp, the series
     name on a tape label. in(f, step): the slips turn over like tickets (the one 3D flip allowed), one every
     `step` frames, the stamp hits and the tape prints; everything is placed by f + 3·step + 12. */
  D.def("titleCard", function (S, o) {
    const sz = o.size || 160, gap = Math.round(sz * 0.16), y = o.y == null ? 330 : o.y;
    const ds = o.words.map((t) => D.slipDims(t, sz));
    const tot = ds.reduce((a, d) => a + d.w, 0) + gap * (ds.length - 1);
    let x = Math.round(960 - tot / 2);
    const par = S.parent(o);
    const slips = o.words.map((t, i) => {
      const s = D.slipEl(par, { text: t, size: sz, x, y, z: 40 });
      const P = D.slipMethods(S, D.handle(S, s.el, { x, y, w: s.d.w, h: s.d.h }, { hidden: true }), s);
      P.x = x; x += s.d.w + gap;
      return P;
    });
    const sh = ds[0].h;
    const st = D.stamp(S, { text: o.ep, x: Math.round(960 - tot / 2) + 130, y: y - 110, size: 76, parent: par });
    const tp = D.tape(S, { text: o.series, x: 0, y: y + sh + 60, size: 60, parent: par, hidden: true });
    S.init(tp.el, { x: Math.round(960 - tp.w / 2) });
    tp.box.x = Math.round(960 - tp.w / 2);
    const H = { slips, stamp: st, tape: tp, box: { x: 960 - tot / 2, y: y - 170, w: tot, h: sh + 300 } };
    H.in = function (f, step) {
      step = step || 4;
      slips.forEach((P, i) => {
        const t = f + i * step;
        S.set(P.el, t - 6, { autoAlpha: 1, rotationX: -90, transformPerspective: 1400 });
        S.to(P.el, t - 6, t, { rotationX: 0 }, "power2.out");
      });
      const fe = f + (slips.length - 1) * step;
      st.hit(fe + 8, { shake: true });
      tp.in(fe + 14, "print", { dur: 8 });
      return H;
    };
    return H;
  });

  /* S.takeCard({header: "對客戶說", big: "寫得順 ≠ 查證過", line: "用您現場的影片一起驗", x, y, w: 1400})
     header on a tape label (48 px), the big line (100 px Noto Black), a second line (48 px Bold).
     in(f, how) · bigIn(f) (from oversize) · lineIn(f) (prints). */
  /* Added 2026-12-15 (a later film S15; a one-line card is laid out and moves exactly as before): `big` may hold several lines
     ("line 1\nline 2" or ["…", "…"]), each round(1.25 × bigSize) below the one before; the card and the second line move
     down by that much per line. bigIn(f, k) sets big line k down (bigIn(f) all of them at once, as before).
     lineIn(f, {upTo: "…"}) prints the second line only up to and including that text; the next lineIn(f) prints the
     rest. .bigs (the big line elements), bigWordBox(k, word) → the word's world box (an underline under it). */
  D.def("takeCard", function (S, o) {
    const bs = o.bigSize || 100, ls = o.lineSize || 48, w = o.w || 1400;
    const bigT = Array.isArray(o.big) ? o.big.map(String) : String(o.big).split("\n"), blh = Math.round(bs * 1.25), extra = (bigT.length - 1) * blh;
    const h = o.h || Math.round(150 + bs * 1.4 + ls * 1.6 + 40) + extra;
    const { e, H } = card(S, o, w, h);
    const hd = D.tape(S, { text: o.header, x: 50, y: -30, size: 48, parent: e });
    const bigs = bigT.map((t, k) => D.mk("div", "dk-txt dk-black", e, { left: 70, top: 120 + k * blh, fontSize: bs }, D.esc(t)));
    const ln = o.line ? D.mk("div", "dk-txt dk-bold", e, { left: 74, top: Math.round(120 + bs * 1.35) + extra, fontSize: ls }, D.esc(o.line)) : null;
    bigs.forEach((big) => S.init(big, { autoAlpha: 0 }));
    if (ln) S.init(ln, { autoAlpha: 0 });
    if (bigT.length > 1) bigT.forEach((t) => { if (70 + D.tw(t, bs, "black") > w - 40) console.warn(`takeCard: the big line "${t}" runs past the card`); });
    H.header = hd; H.bigs = bigs;
    const bigOne = (big, f) => { S.set(big, f - 8, { autoAlpha: 1, scale: 1.18, transformOrigin: "0% 50%" }); S.to(big, f - 8, f - 2, { scale: 0.985 }, "power2.in"); S.to(big, f - 2, f, { scale: 1 }, "power2.out"); };
    H.bigIn = (f, k) => {
      if (k == null) bigs.forEach((big) => bigOne(big, f));
      else if (bigs[k]) bigOne(bigs[k], f);
      else console.warn(`takeCard: no big line ${k}`);
      return H;
    };
    let part = 0;   // > 0 once lineIn printed only part of the line (upTo)
    H.lineIn = (f, oo) => {
      if (!(oo && oo.upTo != null) && !part) { S.set(ln, f - 8, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(ln, f - 8, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); return H; }
      const full = D.tw(o.line, ls, "bold");
      let v = full;
      if (oo && oo.upTo != null) { const i = o.line.indexOf(oo.upTo); if (i < 0) console.warn(`takeCard: "${oo.upTo}" is not in the line`); else v = D.tw(o.line.slice(0, i + oo.upTo.length), ls, "bold"); }
      const cp = (u) => (u >= full - 0.5 ? "inset(-20% -4% -20% 0%)" : `inset(-20% ${(100 * (1 - u / full)).toFixed(2)}% -20% 0%)`);
      if (!part) S.set(ln, f - 8, { autoAlpha: 1, clipPath: cp(0) });
      S.to(ln, f - 8, f, { clipPath: cp(v) }, "none");
      part = v >= full - 0.5 ? 0 : v;
      return H;
    };
    H.bigWordBox = (k, word) => {
      const t = bigT[k] || "", i = t.indexOf(word);
      if (i < 0) { console.warn(`takeCard: "${word}" is not in big line ${k}`); return null; }
      return { x: o.x + 3 + 70 + D.tw(t.slice(0, i), bs, "black"), y: o.y + 3 + 120 + k * blh, w: D.tw(word, bs, "black"), h: bs };
    };
    return H;
  });

  /* S.episodeMap({stops: 13, names: {3: "它其實在接龍", 4: "從接龍到助理"}, x, y, w: 1760}) — a paper strip with
     numbered stops; named stops print their name (odd above the line? no: the first named below, the next above).
     tick(n, f): stop n gets a teal tick · light(n, f): stop n lights (ink disc, paper number) · the named stops'
     labels stay level and ≥ 44 px. numbers: false (films revised 2026-12-22: no film number on screen) leaves the
     discs empty and prints the names alone, e.g. {stops: 2, numbers: false, names: {1: "模型的桌面", 2: "…"}}. */
  D.def("episodeMap", function (S, o) {
    const n = o.stops || 13, w = o.w || 1760, h = o.h || 300, names = o.names || {}, num = o.numbers !== false;
    const { e, H } = card(S, o, w, h);
    const x0 = 80, dx = (w - 160) / (n - 1), ly = Math.round(h / 2);
    const s = D.svgBox(e, 0, 0, w, h, 1);
    D.sv("path", { d: `M ${x0} ${ly} H ${x0 + dx * (n - 1)}`, style: `stroke:${C.ink};stroke-width:6` }, s.svg);
    const discs = {}, named = Object.keys(names).map(Number).sort((a, b) => a - b);
    for (let k = 1; k <= n; k++) {
      const cx = x0 + dx * (k - 1), r = 34;
      const d = D.mk("div", "dk-abs dk-mono", e, { left: cx - r, top: ly - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: C.paper, border: `4px solid ${C.ink}`, fontSize: 40, lineHeight: 2 * r - 8 + "px", textAlign: "center", zIndex: 3 }, num ? String(k) : "");
      discs[k] = { d, cx };
    }
    const labels = {};
    named.forEach((k, j) => {
      const t = num ? `${k} ${names[k]}` : String(names[k]), tw = D.tw(t, 44, "bold"), above = j % 2 === 1;
      const lx = D.clamp(discs[k].cx - tw / 2, 20, w - 20 - tw);
      labels[k] = D.mk("div", "dk-txt dk-bold", e, { left: lx, top: above ? ly - 34 - 76 : ly + 34 + 30, fontSize: 44 }, D.esc(t));
    });
    H.tick = (k, f) => {
      const t = D.mk("div", "dk-abs", e, { left: discs[k].cx + 14, top: ly - 70, width: 64, height: 64, zIndex: 5 },
        `<svg width="64" height="64" viewBox="0 0 100 100"><path d="M 10 55 L 40 82 L 92 18" style="fill:none;stroke:${C.stampTeal};stroke-width:18;stroke-linecap:round;stroke-linejoin:round"/></svg>`);
      S.init(t, { autoAlpha: 0 });
      S.set(t, f - 2, { autoAlpha: 1, scale: 1.4 }); S.to(t, f - 2, f, { scale: 1 }, "power3.in");
      return H;
    };
    H.light = (k, f) => { S.to(discs[k].d, f - 3, f, { backgroundColor: C.ink, color: C.paper, scale: 1.12 }, "power2.out"); return H; };
    H.discs = discs; H.labels = labels;
    return H;
  });

  /** S.nextCard({text: "下一集｜從接龍到助理", note, x, y, w, size: 120}) — the next-episode card (data-hold for the end). */
  /* Added 2026-12-15 (a later film S15; a card without `lines` is exactly as before): lines: ["…", "…"] stacks Bold lines
     (lineSize: 56) under the title, round(1.3 × lineSize) apart, the block centred under it; the card grows to hold
     them (taller, and wider if a line is wider than the title). Each line is hidden until lineIn(k, f) prints it
     (8 frames, complete on f). .lines (elements), lineBox(k) (world). */
  D.def("nextCard", function (S, o) {
    const sz = o.size || 120, tw = D.tw(o.text, sz, "black");
    const L = o.lines ? o.lines.map(String) : [], lsz = o.lineSize || 56, lp = Math.round(lsz * 1.3);
    const lws = L.map((t) => D.tw(t, lsz, "bold")), lw = L.length ? Math.max(...lws) : 0;
    const l0 = Math.round(sz * 1.62 + lsz * 0.5), extra = L.length ? l0 + (L.length - 1) * lp + lsz - sz * 1.62 : 0;
    const w = o.w || Math.round(Math.max(tw, lw) + 220), h = o.h || Math.round(sz * 2.2 + (o.note ? 90 : 0) + extra);
    const { e, H } = card(S, o, w, h);
    D.mk("i", "dk-abs", e, { left: 0, top: 26, width: w - 6, height: 6, background: C.teal });
    D.mk("div", "dk-txt dk-black", e, { left: Math.round((w - tw) / 2), top: Math.round(sz * 0.62), fontSize: sz }, D.esc(o.text));
    if (o.note) D.mk("div", "dk-txt dk-bold", e, { left: w - 60 - D.tw(o.note, 44, "bold"), top: h - 90, fontSize: 44 }, D.esc(o.note));
    if (o.hold) e.setAttribute("data-hold", "");
    if (L.length) {
      const lx = Math.round((w - lw) / 2);
      if (lw > w - 80) console.warn(`nextCard: a line (${Math.round(lw)} px) is wider than the card`);
      if (l0 + (L.length - 1) * lp + lsz > h - 20 - (o.note ? 90 : 0)) console.warn("nextCard: the lines run past the card's foot (h too small)");
      H.lines = L.map((t, k) => { const el = D.mk("div", "dk-txt dk-bold", e, { left: lx, top: l0 + k * lp, fontSize: lsz }, D.esc(t)); S.init(el, { autoAlpha: 0 }); return el; });
      H.lineIn = (k, f) => {
        const el = H.lines[k];
        if (!el) { console.warn(`nextCard: no line ${k}`); return H; }
        S.set(el, f - 8, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% 0%)" }); S.to(el, f - 8, f, { clipPath: "inset(-20% -4% -20% 0%)" }, "none");
        return H;
      };
      H.lineBox = (k) => ({ x: o.x + 3 + lx, y: o.y + 3 + l0 + k * lp, w: lws[k], h: lsz });
      /* a later film: word marks on a printed line (nothing changes unless called).
         mark(k, word, f, {kind: "amber" | "ink", until, nth, now}) — the amber highlighter behind `word` in line k (under
           its letters), or a 5 px ink underline 6 px under it; 3 frames, complete on f (f ≤ 0 or now: from frame 0);
           until: gone on that frame. Returns the element.
         tap(k, word, f, {hop: 10, nth}) — the word hops `hop` px and settles, peaking on f (3 frames up, 5 back): the
           word is set in its own span the first time (its letters stay where they are). tapRun(k, [words], f0, step = 8)
           — the words in turn.
         wordBox(k, word, {nth}) — the word's world box (at the card's resting place). */
      const findW = (k, word, nth) => {
        const t = L[k];
        if (t == null) { console.warn(`nextCard: no line ${k}`); return null; }
        let i = -1;
        for (let c = 0; c <= (nth || 0); c++) { i = t.indexOf(word, i + 1); if (i < 0) break; }
        if (i < 0) { console.warn(`nextCard: "${word}" is not in line ${k}`); return null; }
        return { i, x0: lx + D.tw(t.slice(0, i), lsz, "bold"), ww: D.tw(word, lsz, "bold"), y0: l0 + k * lp };
      };
      H.wordBox = (k, word, oo) => { const q = findW(k, word, oo && oo.nth); return q && { x: o.x + 3 + q.x0, y: o.y + 3 + q.y0, w: q.ww, h: lsz }; };
      H.mark = (k, word, f, oo) => {
        oo = oo || {};
        const q = findW(k, word, oo.nth);
        if (!q) return null;
        const m = (oo.kind || "amber") === "amber"
          ? D.mk("i", "dk-abs", e, { left: Math.round(q.x0 - 4), top: q.y0 - 6, width: Math.round(q.ww + 8), height: lsz + 12, background: C.amber, borderRadius: "4px", zIndex: -1 })   // under the line (the card is its own stacking context)
          : D.mk("i", "dk-abs", e, { left: Math.round(q.x0), top: q.y0 + lsz + 6, width: Math.round(q.ww), height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
        if (f > 0 && !oo.now) { S.init(m, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(m, f - 3, { autoAlpha: 1 }); S.to(m, f - 3, f, { scaleX: 1 }, "power2.out"); }
        if (oo.until != null) S.set(m, oo.until, { autoAlpha: 0 });
        return m;
      };
      const spanW = (k, word, nth) => {
        const q = findW(k, word, nth), el = H.lines[k];
        if (!q) return null;
        let pos = 0;
        for (const nd of [...el.childNodes]) {
          const len = nd.textContent.length;
          if (nd.nodeType === 1 && pos === q.i && nd.textContent === word) return nd;
          if (nd.nodeType === 3 && q.i >= pos && q.i + word.length <= pos + len) {
            const mid = nd.splitText(q.i - pos);
            mid.splitText(word.length);
            const sp = document.createElement("span");
            sp.style.display = "inline-block";
            sp.textContent = mid.textContent;
            el.replaceChild(sp, mid);
            return sp;
          }
          pos += len;
        }
        console.warn(`nextCard: "${word}" overlaps a word tapped before in line ${k}`);
        return null;
      };
      H.tap = (k, word, f, oo) => {
        oo = oo || {};
        const sp = spanW(k, word, oo.nth);
        if (!sp) return H;
        S.to(sp, f - 3, f, { y: -(oo.hop == null ? 10 : oo.hop) }, "power2.out"); S.to(sp, f, f + 5, { y: 0 }, "power2.in");
        return H;
      };
      H.tapRun = (k, words, f0, step) => { (words || []).forEach((wd, i) => H.tap(k, wd, f0 + i * (step == null ? 8 : step))); return H; };
      /* a later film (nothing changes unless called):
         ring(k, word, f, {color: "pencil" | "ink" | "amber" | "teal", nth, pad: 8, w: 5, dur: 6, until}) — a rounded ring
           drawn round `word` in line k (pencil grey C.mute by default: the viewer's own pick), complete on f (f ≤ 0:
           there from frame 0); until: gone on that frame. Returns the element.
         dim(k, word, f, {to: 0.4, dur: 6, nth}) — the word steps back to `to` (grey on the card), complete on f (f ≤ 0:
           dimmed from frame 0); undim(k, word, f, {dur: 6, nth}). It shares tap's span (a dimmed word can still hop). */
      const RC = { pencil: C.mute, mute: C.mute, ink: C.ink, amber: C.amber, teal: C.stampTeal };
      H.ring = (k, word, f, oo) => {
        oo = oo || {};
        const q = findW(k, word, oo.nth);
        if (!q) return null;
        const p = oo.pad == null ? 8 : oo.pad, sw = oo.w || 5, col = RC[oo.color || "pencil"] || oo.color;
        const bx = Math.round(q.x0 - p - sw), by = q.y0 - p - sw, bw = Math.round(q.ww + 2 * (p + sw)), bh = lsz + 2 * (p + sw);
        const s = D.svgBox(e, bx, by, bw, bh, 4);
        const rc = D.sv("rect", { x: sw / 2 + 1, y: sw / 2 + 1, width: bw - sw - 2, height: bh - sw - 2, rx: Math.min(24, bh / 2 - sw), pathLength: 1, style: `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:round;stroke-dasharray:1 1.2;stroke-dashoffset:${f > 0 ? 1 : 0}` }, s.svg);
        if (f > 0) S.to(rc, f - (oo.dur || 6), f, { strokeDashoffset: 0 }, "power2.out");
        if (oo.until != null) S.set(s.box, oo.until, { autoAlpha: 0 });
        return s.box;
      };
      H.dim = (k, word, f, oo) => {
        oo = oo || {};
        const sp = spanW(k, word, oo.nth);
        if (!sp) return H;
        const v = oo.to != null ? oo.to : 0.4, n = oo.dur || 6;
        if (f <= 0) S.init(sp, { opacity: v }); else S.to(sp, f - n, f, { opacity: v }, "power1.inOut");
        return H;
      };
      H.undim = (k, word, f, oo) => { oo = oo || {}; const sp = spanW(k, word, oo.nth); if (sp) S.to(sp, f - (oo.dur || 6), f, { opacity: 1 }, "power1.inOut"); return H; };
    }
    return H;
  });

  /** S.sourceTag(text, {size: 40, y: 22, right: 40}) — the taped source label, top right, screen space (HUD). in(f) drops it in. */
  D.def("sourceTag", function (S, text, o) {
    o = o || {};
    const sz = o.size || 40, w = Math.round(D.tw(text, sz, "mono") + sz * 1.2), h = Math.round(sz * 1.5);
    const x = 1920 - (o.right || 40) - w, y = o.y || 22;
    const e = D.mk("div", "dk-abs dk-mono", S.hud, { left: x, top: y, width: w, height: h, fontSize: sz, lineHeight: 1, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "6px", boxShadow: SH(5, 6), display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 60 }, D.esc(text));
    D.mk("i", "dk-abs", e, { left: -16, top: -12, width: 60, height: 24, background: "rgba(159,211,199,0.9)", transform: "rotate(-24deg)" });
    return Object.assign(H0(S, e, x, y, w, h, { hidden: o.hidden !== false }), { w, h });
  });

  /** S.bracket({x0, x1, y, label, size: 48, side: "above" | "below", on: "mat" | "paper", color}) — a bracket over a
      span with a tape label. Drawn in paper for the mat (default); on: "paper" draws it in ink, for a bracket on a
      card or sheet; color (any CSS colour) overrides both. draw(f) (6 frames) · retract(f). */
  D.def("bracket", function (S, o) {
    const leg = 30, dir = o.side === "below" ? -1 : 1, x = Math.min(o.x0, o.x1);
    const s = D.svgBox(S.parent(o), x - 10, o.y - 10 - (dir < 0 ? leg : 0), Math.abs(o.x1 - o.x0) + 20, leg + 20, o.z || 32);
    const yy = 10 + (dir < 0 ? leg : 0);
    const col = o.color || (o.on === "paper" ? C.ink : C.paper);
    const p = D.sv("path", { d: `M 10 ${yy + dir * leg} V ${yy} H ${Math.abs(o.x1 - o.x0) + 10} V ${yy + dir * leg}`, pathLength: 1, style: `fill:none;stroke:${col};stroke-width:7;stroke-dasharray:1 1.2;stroke-dashoffset:1.1` }, s.svg);
    let tp = null;
    // a later film: face (e.g. "bold") sets the label tape's face; without it the tape's own default (Black) as before
    if (o.label) { tp = D.tape(S, { text: o.label, x: x + 20, y: dir > 0 ? o.y - 90 : o.y + 16, size: o.size || 48, face: o.face, parent: S.parent(o), hidden: true, z: o.z || 32 }); }
    const H = H0(S, s.box, x, o.y, Math.abs(o.x1 - o.x0), leg);
    H.draw = (f) => { S.to(p, f - 6, f, { strokeDashoffset: 0 }, "power2.out"); if (tp) tp.in(f + 3, "drop", { dur: 4 }); return H; };
    H.retract = (f) => { S.to(p, f - 6, f, { strokeDashoffset: -1.1 }, "power2.in"); if (tp) tp.out(f, "lift"); return H; };
    H.tape = tp;
    return H;
  });

  /** S.arrow({pts: [[x, y], …], color: "paper" | "ink", w: 7}) — a drawn arrow; draw(f0, f1) · clear(f) */
  D.def("arrow", function (S, o) {
    const xs = o.pts.map((p) => p[0]), ys = o.pts.map((p) => p[1]);
    const bx = Math.min(...xs) - 30, by = Math.min(...ys) - 30;
    const s = D.svgBox(S.parent(o), bx, by, Math.max(...xs) - bx + 30, Math.max(...ys) - by + 30, o.z || 33);
    const col = o.color === "ink" ? C.ink : o.color === "red" ? C.red : C.paper, sw = o.w || 7;
    const pts = o.pts.map((p) => [p[0] - bx, p[1] - by]);
    const d = "M " + pts.map((p) => p.join(" ")).join(" L ");
    const line = D.sv("path", { d, pathLength: 1, style: `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1.2;stroke-dashoffset:1` }, s.svg);
    const a = pts[pts.length - 1], b = pts[pts.length - 2], ang = Math.atan2(a[1] - b[1], a[0] - b[0]), k = 22;
    const head = D.sv("path", { d: `M ${a[0] - k * Math.cos(ang - 0.5)} ${a[1] - k * Math.sin(ang - 0.5)} L ${a[0]} ${a[1]} L ${a[0] - k * Math.cos(ang + 0.5)} ${a[1] - k * Math.sin(ang + 0.5)}`, style: `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:round;stroke-linejoin:round` }, s.svg);
    S.init(head, { opacity: 0 });
    const H = H0(S, s.box, bx, by, 0, 0);
    H.draw = (f0, f1) => { S.to(line, f0, f1, { strokeDashoffset: 0 }, "power1.inOut"); S.set(head, f1, { opacity: 1 }); return H; };
    H.clear = (f) => { S.to(line, f - 5, f, { strokeDashoffset: -1.1 }, "power2.in"); S.set(head, f - 5, { opacity: 0 }); return H; };
    return H;
  });

  /** S.magnifier({x, y, r: 110}) — a lens ring with a handle (no zoom; it frames what it is over); (x, y) = lens centre */
  D.def("magnifier", function (S, o) {
    const r = o.r || 110, sz = r * 2 + 170;
    const s = D.svgBox(S.parent(o), o.x - r - 10, o.y - r - 10, sz, sz, o.z || 46);
    D.allow(s.box, "allow-overlap");
    const c = r + 10;
    D.sv("path", { d: `M ${c + r * 0.72} ${c + r * 0.72} L ${c + r * 0.72 + 140} ${c + r * 0.72 + 140}`, style: `stroke:${C.shadow};stroke-width:34;stroke-linecap:round;transform:translate(6px,7px)` }, s.svg);
    D.sv("path", { d: `M ${c + r * 0.72} ${c + r * 0.72} L ${c + r * 0.72 + 140} ${c + r * 0.72 + 140}`, style: `stroke:${C.ink};stroke-width:30;stroke-linecap:round` }, s.svg);
    D.sv("circle", { cx: c, cy: c, r, style: `fill:none;stroke:${C.ink};stroke-width:16` }, s.svg);
    D.sv("circle", { cx: c, cy: c, r, style: `fill:none;stroke:${C.teal};stroke-width:7` }, s.svg);
    const H = H0(S, s.box, o.x - r - 10, o.y - r - 10, sz, sz, o);
    H.move = (f0, f1, x, y) => { S.to(s.box, f0, f1, { x: x - o.x, y: y - o.y }, "power2.inOut"); return H; };
    return H;
  });
})();
