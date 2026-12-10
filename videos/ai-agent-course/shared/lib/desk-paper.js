/* desk-paper.js — paper on the desk: sentence slips (printed strips), the request strip, tags, stamps, chips,
   notes, tape labels, strikes, sheets, bubbles, the shop sign, and the cards (guess, term, split, title,
   take-away, episode map, next episode), the source tag, the bracket, the arrow and the magnifier.
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });

  /** S.tape({text, x, y, size: 48, face: "black", hud}) — a strip of labelling tape with words on it */
  D.def("tape", function (S, o) {
    const sz = o.size || 48, face = o.face || "black";
    const w = Math.round(D.tw(o.text, sz, face) + sz * 1.3), h = Math.round(sz * 1.55);
    const e = D.mk("div", "dk-tape dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, zIndex: o.z || 30 }, D.esc(o.text));
    const H = H0(S, e, o.x, o.y, w, h, o);
    H.w = w; H.h = h;
    return H;
  });

  /** S.chip({text, x, y, size: 48, kind: "paper" | "ink" | "hollow", face: "black"}) — a small rounded label */
  D.def("chip", function (S, o) {
    const sz = o.size || 48, face = o.face || "black";
    const w = Math.round(D.tw(o.text, sz, face) + sz * 1.1), h = Math.round(sz * 1.6);
    const e = D.mk("div", "dk-chip dk-" + face + (o.kind && o.kind !== "paper" ? " " + o.kind : ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, zIndex: o.z || 30 }, D.esc(o.text));
    if (o.kind === "hollow") e.style.color = o.onPaper ? C.ink : C.paper, (e.style.borderColor = o.onPaper ? C.ink : C.paper);
    const H = H0(S, e, o.x, o.y, w, h, o);
    H.w = w; H.h = h;
    /** turn into the ink (lit) chip on f */
    H.light = (f) => { S.to(e, f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); return H; };
    return H;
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
    const tw = D.tw(o.text, sz, face), w = o.w || Math.round(padL + (bd ? bd + sz * 0.4 : 0) + tw + padR), h = Math.round(sz * 1.62);
    const e = D.mk("div", "dk-paper dk-" + face, S.parent(o), { left: o.x, top: o.y, width: w, height: h, fontSize: sz, borderRadius: "4px", boxShadow: SH(6, 7), zIndex: o.z || 20 });
    const tx = padL + (bd ? bd + Math.round(sz * 0.4) : 0), ty = Math.round((h - sz) / 2) - 2;
    if (bd) D.mk("div", "dk-abs dk-mono", e, { left: padL - 6, top: (h - bd) / 2 - 3, width: bd, height: bd, borderRadius: "50%", background: C.ink, color: C.paper, fontSize: Math.max(40, Math.round(sz * 0.86)), lineHeight: bd + "px", textAlign: "center" }, String(o.n));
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

  /** S.bubble({text, x, y, w, size: 44, side: "right" | "left", hollow, parent}) — a chat bubble; text wraps to w.
      type(f0, f1): the text types out with a caret (seek-safe). sway(f0, f1): leans one way, then the other. */
  D.def("bubble", function (S, o) {
    const sz = o.size || 44, face = o.face || "bold", pad = Math.round(sz * 0.6);
    const lines = D.wrap(o.text, sz, face, (o.w || 900) - 2 * pad);
    const w = o.w || Math.round(Math.max(...lines.map((l) => D.tw(l, sz, face))) + 2 * pad), lh = Math.round(sz * 1.36), h = lines.length * lh + 2 * pad - (lh - sz);
    const e = D.mk("div", "dk-bubble dk-" + face + (o.side === "left" ? " left" : "") + (o.hollow ? " hollow" : ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 20 });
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
     tags joined by arrows, lighting one by one (episode 3, S13). light(k, f): step k prints in ink (6 frames, complete
     on f) and the arrow into it draws; the step lit before goes back to its outline. Steps not yet reached are hidden
     (ahead: true shows every step and arrow as outlines from the start or from in()). done(f): the lit step goes
     back to its outline. The row is one handle: out(f, how) takes it away whole. Width: H.w. */
  D.def("stepTags", function (S, o) {
    const sz = o.size || 48, gap = o.gap || Math.round(sz * 1.6), steps = o.steps || [], col = o.onPaper ? C.ink : C.paper;
    const ws = steps.map((t) => Math.round(D.tw(t, sz, "black") + sz * 1.1)), h = Math.round(sz * 1.6);
    const W = ws.reduce((a, b) => a + b, 0) + gap * Math.max(0, steps.length - 1);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: h, zIndex: o.z || 30 });
    const H = Object.assign(H0(S, g, o.x, o.y, W, h, o), { w: W, h });
    const ol = [], ink = [], arr = [];
    let x = 0;
    steps.forEach((t, k) => {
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
    return H;
  });

  // ------------------------------------------------------------------ cards
  function card(S, o, w, h, cls) {
    const e = D.mk("div", "dk-paper " + (cls || ""), S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 40 });
    return { e, H: Object.assign(H0(S, e, o.x, o.y, w, h, { hidden: o.hidden !== false }), { w, h }) };
  }
  /* S.guessCard({q, options: ["1","2","3","6"], x, y, w: 1240, size: 84}) — the question put to the viewer, its option
     chips and a ring timer. in(f) (from oversize) · ring(f0, f1) fills it (the motion of the hold) ·
     pick(i, f) lights option i · stampOver(text, f) stamps across the options (red).
     q may hold several lines ("line 1\nline 2" or ["line 1", "line 2"]): each line after the first is set
     round(1.25 × size) below the one before and the card grows by that much per line, the chips moving down with it
     (the layout episode 8's groups B and D built by hand). A one-line q is laid out exactly as before. Lines whose
     top is beside the ring must end left of it (w − 286 from the card's left edge): with several lines a console
     warning (a check error under --strict) says when one does not. .lines = the line elements. */
  D.def("guessCard", function (S, o) {
    const sz = o.size || 84, w = o.w || 1240, opts = o.options || [];
    const qs = Array.isArray(o.q) ? o.q.map(String) : String(o.q).split("\n"), lh = Math.round(sz * 1.25), extra = (qs.length - 1) * lh;
    const hasOpts = opts.length > 0, h = Math.round(sz * 1.6 + 60 + (hasOpts ? 150 : 0) + 40) + extra;
    const { e, H } = card(S, o, w, h);
    D.mk("i", "dk-abs", e, { left: 0, top: 26, width: w - 6, height: 6, background: C.teal });
    H.lines = qs.map((t, k) => D.mk("div", "dk-txt dk-black", e, { left: 60, top: 70 + k * lh, fontSize: sz }, D.esc(t)));
    // the ring timer: r 87 with a 40 px band (episode 3 found the r 58 / 22 px ring did not register as motion in a
    // freeze scan and scaled it 1.5× per group, E with a thicker band); its outline sits just outside the band.
    // Card size unchanged: the ring fills the card's top-right corner, clear of the option chips' row.
    const ringR = 87, band = 40, ro = ringR + band / 2 + 3, rbx = ro + 4;
    const rs = D.svgBox(e, w - 54 - 2 * ro, 36, 2 * rbx, 2 * rbx, 3);
    // several lines only (a one-line card stays exactly as it was, warnings included: check --strict fails on one)
    if (qs.length > 1) qs.forEach((t, k) => { if (70 + k * lh < 36 + 2 * rbx && 60 + D.tw(t, sz, "black") > w - 54 - 2 * ro - 12) console.warn(`guessCard: line ${k + 1} runs under the ring timer: ${t}`); });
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
    H.pick = (i, f) => { S.to(chips[i], f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); return H; };
    H.stampOver = (text, f, oo) => {
      const st = D.stamp(S, Object.assign({ text, x: o.x + Math.min(cx, w) / 2, y: o.y + h - 100, size: 110, z: (o.z || 40) + 2, parent: S.parent(o) }, oo || {}));
      st.hit(f, { shake: true });
      return st;
    };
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
  D.def("takeCard", function (S, o) {
    const bs = o.bigSize || 100, ls = o.lineSize || 48, w = o.w || 1400, h = o.h || Math.round(150 + bs * 1.4 + ls * 1.6 + 40);
    const { e, H } = card(S, o, w, h);
    const hd = D.tape(S, { text: o.header, x: 50, y: -30, size: 48, parent: e });
    const big = D.mk("div", "dk-txt dk-black", e, { left: 70, top: 120, fontSize: bs }, D.esc(o.big));
    const ln = o.line ? D.mk("div", "dk-txt dk-bold", e, { left: 74, top: Math.round(120 + bs * 1.35), fontSize: ls }, D.esc(o.line)) : null;
    S.init(big, { autoAlpha: 0 });
    if (ln) S.init(ln, { autoAlpha: 0 });
    H.header = hd;
    H.bigIn = (f) => { S.set(big, f - 8, { autoAlpha: 1, scale: 1.18, transformOrigin: "0% 50%" }); S.to(big, f - 8, f - 2, { scale: 0.985 }, "power2.in"); S.to(big, f - 2, f, { scale: 1 }, "power2.out"); return H; };
    H.lineIn = (f) => { S.set(ln, f - 8, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(ln, f - 8, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); return H; };
    return H;
  });

  /* S.episodeMap({stops: 13, names: {3: "它其實在接龍", 4: "從接龍到助理"}, x, y, w: 1760}) — a paper strip with
     numbered stops; named stops print their name (odd above the line? no: the first named below, the next above).
     tick(n, f): stop n gets a teal tick · light(n, f): stop n lights (ink disc, paper number) · the named stops'
     labels stay level and ≥ 44 px. */
  D.def("episodeMap", function (S, o) {
    const n = o.stops || 13, w = o.w || 1760, h = o.h || 300, names = o.names || {};
    const { e, H } = card(S, o, w, h);
    const x0 = 80, dx = (w - 160) / (n - 1), ly = Math.round(h / 2);
    const s = D.svgBox(e, 0, 0, w, h, 1);
    D.sv("path", { d: `M ${x0} ${ly} H ${x0 + dx * (n - 1)}`, style: `stroke:${C.ink};stroke-width:6` }, s.svg);
    const discs = {}, named = Object.keys(names).map(Number).sort((a, b) => a - b);
    for (let k = 1; k <= n; k++) {
      const cx = x0 + dx * (k - 1), r = 34;
      const d = D.mk("div", "dk-abs dk-mono", e, { left: cx - r, top: ly - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: C.paper, border: `4px solid ${C.ink}`, fontSize: 40, lineHeight: 2 * r - 8 + "px", textAlign: "center", zIndex: 3 }, String(k));
      discs[k] = { d, cx };
    }
    const labels = {};
    named.forEach((k, j) => {
      const t = `${k} ${names[k]}`, tw = D.tw(t, 44, "bold"), above = j % 2 === 1;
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
  D.def("nextCard", function (S, o) {
    const sz = o.size || 120, tw = D.tw(o.text, sz, "black"), w = o.w || Math.round(tw + 220), h = o.h || Math.round(sz * 2.2 + (o.note ? 90 : 0));
    const { e, H } = card(S, o, w, h);
    D.mk("i", "dk-abs", e, { left: 0, top: 26, width: w - 6, height: 6, background: C.teal });
    D.mk("div", "dk-txt dk-black", e, { left: Math.round((w - tw) / 2), top: Math.round(sz * 0.62), fontSize: sz }, D.esc(o.text));
    if (o.note) D.mk("div", "dk-txt dk-bold", e, { left: w - 60 - D.tw(o.note, 44, "bold"), top: h - 90, fontSize: 44 }, D.esc(o.note));
    if (o.hold) e.setAttribute("data-hold", "");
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
    if (o.label) { tp = D.tape(S, { text: o.label, x: x + 20, y: dir > 0 ? o.y - 90 : o.y + 16, size: o.size || 48, parent: S.parent(o), hidden: true, z: o.z || 32 }); }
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
