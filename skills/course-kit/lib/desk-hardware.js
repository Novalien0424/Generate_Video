/* desk-hardware.js — desk hardware in the same flat style (3 px ink line, hard shadow down-right): the tablet with
   its chat window and the back-door camera view, the product plate, the condition field, the model box and its
   lock, the cabinet, drawers, the piece cutter, pins, the hand marker, the dial, the token ruler and meter, and
   the loop (全部重讀 → 清單 → 接一塊). Time arguments are scene-local frames. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });

  // ------------------------------------------------------------------ tablet
  /* S.tablet({x, y, w: 1640, h: 840}) — a tablet lying level on the desk (never rotated); T.screen is its screen
     (drawn in screen px from its top-left; T.sw × T.sh). T.chat({…}) and T.door({…}) fill the screen. */
  D.def("tablet", function (S, o) {
    const w = o.w || 1640, h = o.h || 840, bz = o.bezel || 34;
    const e = D.mk("div", "dk-tablet", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 10 });
    D.mk("i", "dk-abs", e, { left: 12, top: h / 2 - 7, width: 12, height: 12, borderRadius: "50%", background: "#3c5f5a" });
    const scr = D.mk("div", "dk-screen", e, { left: bz, top: bz, width: w - 2 * bz, height: h - 2 * bz });
    const T = H0(S, e, o.x, o.y, w, h, o);
    Object.assign(T, { w, h, screen: scr, sw: w - 2 * bz, sh: h - 2 * bz, sx: o.x + bz, sy: o.y + bz });

    /* T.chat({question, qSize: 44, size: 60, preset: 0}) — the chat window: the question bubble (right) and the
       answer arriving piece by piece (left, wrapping). C.stream(i0, i1, f0, step) or C.at(i, f): piece i drops on f
       (≤ 0.2 s, 4 frames); C.flag(f, text, note): the end flag after the last piece. */
    T.chat = function (oo) {
      const qs = oo.qSize || 44, ps = oo.size || 60, M = 56;
      const q = D.bubble(S, { text: oo.question, x: T.sw - M - Math.min(T.sw * 0.66, D.tw(oo.question, qs, "bold") + qs * 1.2), y: M, w: Math.min(T.sw * 0.66, Math.round(D.tw(oo.question, qs, "bold") + qs * 1.2)), size: qs, parent: scr });
      const a0y = M + q.h + 54, lineH = Math.round(D.slipDims("口", ps).h + 22), gap = Math.round(ps * 0.14);
      const items = [];
      let x = M, y = a0y;
      // the answer bubble's frame grows with the pieces; pieces are slips laid in reading order
      (oo.pieces || []).forEach((t, i) => {
        const d = D.slipDims(t, ps);
        if (x + d.w > T.sw - M - 40) { x = M; y += lineH; }
        const s = D.slipEl(scr, { text: t, size: ps, x, y, z: 4 });
        const P = D.slipMethods(S, D.handle(S, s.el, { x, y, w: d.w, h: d.h }, { hidden: i >= (oo.preset || 0) }), s);
        P.lx = x; P.ly = y;
        items.push(P);
        x += d.w + gap;
      });
      const cur = D.mk("i", "dk-cursor", scr, { left: 0, top: 0, width: Math.round(ps * 0.13), height: Math.round(ps * 0.95), zIndex: 5 });
      const curAt = (i) => { const P = items[i]; return P ? { x: P.lx + P.w + 10, y: P.ly + (P.h - ps * 0.95) / 2 } : { x: M, y: a0y + 10 }; };
      const c0 = curAt((oo.preset || 0) - 1);
      S.init(cur, { x: c0.x, y: c0.y });
      const Cc = { question: q, items, cursor: cur };
      Cc.at = (i, f) => { items[i].in(f, "drop", { dur: 4, dist: 26 }); const c = curAt(i); S.set(cur, f, { x: c.x, y: c.y }); return Cc; };
      Cc.stream = (i0, i1, f0, step) => { for (let i = i0; i < i1; i++) Cc.at(i, f0 + (i - i0) * (step || 6)); return Cc; };
      Cc.blink = (f0, f1) => { S.blink(cur, f0, f1, 30); return Cc; };
      Cc.flag = (f, text, note) => {
        const last = items[items.length - 1], fs = 44;
        const fw = Math.round(D.tw(text || "講完了", fs, "black") + 70), fh = Math.min(74, last.h);
        const fx = last.lx + last.w + 26, fy = last.ly + last.h - fh;  // inside the last piece's line, never over the line above
        const fl = D.mk("div", "dk-abs", scr, { left: fx, top: fy, width: fw + 10, height: fh, zIndex: 6 });
        D.mk("i", "dk-abs", fl, { left: 0, top: 0, width: 8, height: fh, background: C.ink, borderRadius: "3px" });
        D.mk("div", "dk-abs dk-black", fl, { left: 8, top: 0, width: fw, height: fh, background: C.paper, border: `4px solid ${C.ink}`, borderRadius: "0 10px 10px 0", fontSize: fs, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap" }, D.esc(text || "講完了"));
        const F = D.handle(S, fl, { x: fx, y: fy, w: fw, h: fh }, { hidden: true });
        F.in(f, "drop", { dur: 5, dist: 30 });
        S.set(cur, f - 5, { autoAlpha: 0 });
        if (note) {
          const nt = D.mk("div", "dk-txt dk-mono", scr, { left: fx, top: fy + fh + 18, fontSize: 40, color: C.ink, zIndex: 6 }, D.esc(note));
          const N = D.handle(S, nt, { x: fx, y: fy + fh + 18, w: D.tw(note, 40, "mono"), h: 40 }, { hidden: true });
          N.in(f + 6, "print", { dur: 6 });
          F.note = N;
        }
        return F;
      };
      return Cc;
    };

    /* T.door({}) — the back door as the camera's view, filling the whole screen: wall, a schematic door, a plain
       figure with no face carrying a box. walk(f0, f1, {from: 0.08, to: 0.52}) carries it toward the door
       (fractions of the screen width); again(f) puts it back at the start for a replay. */
    T.door = function (oo) {
      oo = oo || {};
      const W = T.sw, Hh = T.sh, s = D.svgBox(scr, 0, 0, W, Hh, 2);
      const g = (tag, a) => D.sv(tag, a, s.svg);
      g("rect", { x: 0, y: 0, width: W, height: Hh, style: "fill:#cfe2da" });
      const floor = Math.round(Hh * 0.8);
      g("rect", { x: 0, y: floor, width: W, height: Hh - floor, style: "fill:#a9c4b9" });
      g("path", { d: `M 0 ${floor} H ${W}`, style: `stroke:${C.ink};stroke-width:4` });
      for (let k = 1; k < 9; k++) g("path", { d: `M 0 ${Math.round((floor * k) / 9)} H ${W}`, style: "stroke:#bcd3ca;stroke-width:3" });
      const dw = Math.round(W * 0.2), dh = Math.round(floor * 0.72), dx = Math.round(W * 0.64), dy = floor - dh;
      g("rect", { x: dx - 22, y: dy - 22, width: dw + 44, height: dh + 22, style: `fill:#8fb3a6;stroke:${C.ink};stroke-width:4` });
      g("rect", { x: dx, y: dy, width: dw, height: dh, style: `fill:${C.paper};stroke:${C.ink};stroke-width:4` });
      g("rect", { x: dx + 26, y: dy + 30, width: dw - 52, height: dh * 0.32, rx: 6, style: `fill:none;stroke:${C.ink};stroke-width:3` });
      g("rect", { x: dx + 26, y: dy + dh * 0.46, width: dw - 52, height: dh * 0.46, rx: 6, style: `fill:none;stroke:${C.ink};stroke-width:3` });
      g("circle", { cx: dx + dw - 30, cy: dy + dh * 0.52, r: 10, style: `fill:${C.ink}` });
      // viewfinder corners (it is a camera picture)
      const k = 54, m = 26;
      [[m, m, 1, 1], [W - m, m, -1, 1], [m, Hh - m, 1, -1], [W - m, Hh - m, -1, -1]].forEach(([x, y, sx, sy]) =>
        g("path", { d: `M ${x} ${y + sy * k} V ${y} H ${x + sx * k}`, style: `fill:none;stroke:${C.ink};stroke-width:6` }));
      // the figure (no face) carrying a box
      const fh = Math.round(floor * 0.56), fwid = Math.round(fh * 0.34);
      const fig = D.mk("div", "dk-abs", scr, { left: 0, top: floor - fh, width: fwid + 120, height: fh, zIndex: 3 });
      const fs = D.sv("svg", { width: fwid + 120, height: fh, viewBox: `0 0 ${fwid + 120} ${fh}`, class: "dk-svg" }, fig);
      const hr = fwid * 0.3, cx = fwid * 0.5;
      D.sv("rect", { x: cx - fwid * 0.42, y: hr * 2 + 10, width: fwid * 0.84, height: fh * 0.5, rx: fwid * 0.36, style: `fill:#3d4a47;stroke:${C.ink};stroke-width:4` }, fs);
      D.sv("rect", { x: cx - fwid * 0.36, y: fh * 0.62, width: fwid * 0.26, height: fh * 0.38, rx: 10, style: `fill:#3d4a47;stroke:${C.ink};stroke-width:4` }, fs);
      D.sv("rect", { x: cx + fwid * 0.1, y: fh * 0.62, width: fwid * 0.26, height: fh * 0.38, rx: 10, style: `fill:#3d4a47;stroke:${C.ink};stroke-width:4` }, fs);
      D.sv("circle", { cx, cy: hr + 4, r: hr, style: `fill:#3d4a47;stroke:${C.ink};stroke-width:4` }, fs);
      const bw = fwid * 1.05, bh = fwid * 0.82;
      D.sv("rect", { x: cx + fwid * 0.18, y: fh * 0.3, width: bw, height: bh, style: `fill:${C.paper};stroke:${C.ink};stroke-width:4` }, fs);
      D.sv("path", { d: `M ${cx + fwid * 0.18} ${fh * 0.3 + bh * 0.3} H ${cx + fwid * 0.18 + bw}`, style: `stroke:${C.grey};stroke-width:10` }, fs);
      const x0 = (oo.from == null ? 0.08 : oo.from) * W;
      S.init(fig, { x: x0 });
      const Dr = { el: s.box, figure: fig, floor };
      Dr.walk = (f0, f1, w2) => {
        w2 = w2 || {};
        const xa = (w2.from == null ? 0.08 : w2.from) * W, xb = (w2.to == null ? 0.52 : w2.to) * W;
        S.set(fig, f0, { x: xa });
        S.to(fig, f0, f1, { x: xb }, "none");
        for (let f = f0; f + 8 <= f1; f += 8) { S.to(fig, f, f + 4, { y: -8 }, "sine.out"); S.to(fig, f + 4, f + 8, { y: 0 }, "sine.in"); }
        return Dr;
      };
      return Dr;
    };
    return T;
  });

  /** S.plate({name: "產品功能", line, x, y, w, size: 76}) — an engraved metal nameplate: the product name
      large (mono), the source and check date beneath (mono 40 px). lineIn(f) prints the second line; lineOut(f). */
  /* Added 2026-12-15 (a later film S13; a plate without `lines` is exactly as before): lines: [{text, face: "bold", size: 48}]
     (or strings) stacked under the name (and under `line`), round(1.6 × size) apart; the plate grows to hold them.
     A line shows from frame 0 unless lineIn(k, f, {dur: 8}) prints it character by character, complete on f
     (lineIn(f) with one argument is still the mono `line`). tab(text, f) — an ink tab (Black 44) rises onto the top
     edge at the right, as S.termCard's. chip(k, text, f, {size: 40}) — a pale-teal place chip (Black) clicks on just
     past line k's right end. .lines [{el, w, top, size}], lineBox(k) (world). */
  D.def("plate", function (S, o) {
    const ns = o.size || 76, ls = 40;
    const LN = (o.lines || []).map((l) => (typeof l === "string" ? { text: l } : Object.assign({}, l)));
    const lnW = LN.map((l) => D.tw(l.text, l.size || 48, l.face || "bold"));
    const w = o.w || Math.round(Math.max(D.tw(o.name, ns, "mono"), o.line ? D.tw(o.line, ls, "mono") : 0, ...lnW) + 140);
    let h = Math.round(ns * 1.5 + (o.line ? ls * 1.7 : 0) + 30);
    let ly = o.line ? Math.round(28 + ns * 1.32) + ls + 22 : Math.round(28 + ns * 1.32);
    const lineTops = LN.map((l, k) => { const t = ly; ly += Math.round((l.size || 48) * 1.6); return t; });
    if (LN.length) h = Math.max(h, lineTops[LN.length - 1] + (LN[LN.length - 1].size || 48) + 40);
    const e = D.mk("div", "dk-plate", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 40 });
    [[18, 18], [w - 40, 18], [18, h - 40], [w - 40, h - 40]].forEach(([x, y]) => D.mk("i", "dk-screw", e, { left: x, top: y, width: 18, height: 18 }));
    D.mk("div", "dk-txt dk-mono", e, { left: 70, top: 28, fontSize: ns }, D.esc(o.name));
    let ln = null;
    if (o.line) { ln = D.mk("div", "dk-txt dk-mono", e, { left: 72, top: Math.round(28 + ns * 1.32), fontSize: ls }, D.esc(o.line)); if (o.lineLater) S.init(ln, { autoAlpha: 0 }); }
    const H = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h });
    const lineInOld = (f) => { S.set(ln, f - 8, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(ln, f - 8, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); return H; };
    if (!LN.length) { H.lineIn = lineInOld; return H; }
    H.lines = LN.map((l, k) => {
      const sz = l.size || 48, face = l.face || "bold";
      if (sz < 40) console.warn(`plate: line ${k} at ${sz} px (under 40)`);
      if (72 + lnW[k] > w - 50) console.warn(`plate: line ${k} "${l.text}" runs past the plate`);
      const el = D.mk("div", "dk-txt dk-" + face, e, { left: 72, top: lineTops[k], fontSize: sz });
      const chars = [...l.text].map((ch) => D.mk("span", "", el, null, D.esc(ch)));
      return { el, chars, w: lnW[k], top: lineTops[k], size: sz, face };
    });
    H.lineIn = (k, f, oo) => {
      if (f === undefined) return lineInOld(k);
      const L = H.lines[k];
      if (!L) { console.warn(`plate: no line ${k}`); return H; }
      const n = (oo && oo.dur) || 8, m = L.chars.length;
      L.chars.forEach((c, i) => { S.init(c, { opacity: 0 }); S.set(c, Math.round(f - n + (n * (i + 1)) / m), { opacity: 1 }); });
      return H;
    };
    H.lineBox = (k) => { const L = H.lines[k]; return L && { x: o.x + 3 + 72, y: o.y + 3 + L.top, w: L.w, h: L.size }; };
    H.tab = (text, f) => {
      const ts = 44, tw2 = Math.round(D.tw(text, ts, "black") + 50), th = 70;
      if (tw2 > w - 80) console.warn(`plate: the tab "${text}" is wider than the plate`);
      const t = D.mk("div", "dk-chip dk-black ink", e, { left: w - tw2 - 40, top: -th + 18, width: tw2, height: th, fontSize: ts, borderRadius: "10px 10px 0 0", zIndex: -1 }, D.esc(text));
      const T = D.handle(S, t, { x: o.x + w - tw2 - 40, y: o.y - th + 18, w: tw2, h: th }, { hidden: true });
      S.set(t, f - 4, { autoAlpha: 1, y: 40 }); S.to(t, f - 4, f, { y: 0 }, "power3.out");
      return T;
    };
    H.chip = (k, text, f, oo) => {
      const L = H.lines[k];
      if (!L) { console.warn(`plate: no line ${k}`); return null; }
      const cs = (oo && oo.size) || 40, cw = Math.round(D.tw(text, cs, "black") + cs * 1.1), ch = Math.round(cs * 1.6);
      const cx = Math.round(72 + L.w + 24), cy = Math.round(L.top + (L.size - ch) / 2);
      if (cx + cw > w - 30) console.warn(`plate: the chip "${text}" runs past the plate`);
      const c = D.mk("div", "dk-chip dk-black", e, { left: cx, top: cy, width: cw, height: ch, fontSize: cs, background: C.teal, zIndex: 3 }, D.esc(text));
      const CH = D.handle(S, c, { x: o.x + 3 + cx, y: o.y + 3 + cy, w: cw, h: ch }, { hidden: true });
      CH.in(f, "oversize", { dur: 4 });
      return CH;
    };
    return H;
  });

  /** S.field({label: "示意，非產品畫面", x, y, w: 900, size: 50}) — a condition field (label tab + input box).
      type(text, f0, f1) types with a caret · light(f) tints it · clear(f) empties it. */
  D.def("field", function (S, o) {
    const sz = o.size || 50, w = o.w || 900, h = Math.round(sz * 1.9), lsz = 40;
    const lw = Math.round(D.tw(o.label, lsz, "bold") + 40), lh = Math.round(lsz * 1.5);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: h + lh, zIndex: o.z || 36 });
    D.mk("div", "dk-abs dk-bold", e, { left: 0, top: 0, width: lw, height: lh, background: C.ink, color: C.paper, fontSize: lsz, lineHeight: lh + "px", textAlign: "center", borderRadius: "8px 8px 0 0", whiteSpace: "nowrap" }, D.esc(o.label));
    const box = D.mk("div", "dk-abs", e, { left: 0, top: lh, width: w, height: h, background: C.paper, border: `4px solid ${C.ink}`, borderRadius: "0 10px 10px 10px", boxShadow: SH(8, 9) });
    const H = Object.assign(H0(S, e, o.x, o.y, w, h + lh, o), { w, h: h + lh, boxEl: box });
    const caret = D.mk("i", "dk-abs", box, { left: 30, top: (h - sz * 1.05) / 2 - 4, width: 6, height: Math.round(sz * 1.05), background: C.ink, zIndex: 3 });
    S.init(caret, { autoAlpha: 0 });
    let cur = null;
    H.type = (text, f0, f1) => {
      if (cur) S.set(cur, f0, { autoAlpha: 0 });
      const ln = D.mk("div", "dk-txt dk-bold", box, { left: 30, top: Math.round((h - sz) / 2) - 5, fontSize: sz }, "");
      const chars = [...text].map((ch) => D.mk("span", "", ln, null, D.esc(ch)));
      S.init(chars, { opacity: 0 });
      S.set(caret, f0, { autoAlpha: 1, x: 0 });
      let xx = 0;
      chars.forEach((c, k) => { const f = Math.round(f0 + ((f1 - f0) * (k + 1)) / chars.length); xx += D.tw([...text][k], sz, "bold"); S.set(c, f, { opacity: 1 }); S.set(caret, f, { x: xx + 4 }); });
      S.blink(caret, f1, f1 + 45, 30);
      S.set(caret, f1 + 45, { autoAlpha: 0 });
      cur = ln;
      return H;
    };
    H.light = (f) => { S.to(box, f - 3, f, { backgroundColor: C.tint, borderColor: C.ink }, "none"); return H; };
    H.clear = (f) => { if (cur) S.set(cur, f, { autoAlpha: 0 }); S.to(box, f - 2, f, { backgroundColor: C.paper }, "none"); return H; };
    return H;
  });

  /** S.modelBox({x, y, w: 520, h: 300, label: "AI 模型", size: 60, face: "black" | "mono"}) — the model: a closed metal box with a label
      plate. lock(f, {label}) drops a padlock on it (and may change the plate, e.g. 模型（沒動）). */
  D.def("modelBox", function (S, o) {
    const w = o.w || 520, h = o.h || 300, sz = o.size || 60, face = o.face || "black";
    const e = D.mk("div", "dk-metal dark", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 18 });
    D.mk("i", "dk-abs", e, { left: 16, top: 16, width: w - 38, height: h - 38, border: `3px solid ${C.ink}`, borderRadius: "8px", background: "#346f68" });
    [[28, 28], [w - 50, 28], [28, h - 50], [w - 50, h - 50]].forEach(([x, y]) => D.mk("i", "dk-screw", e, { left: x, top: y, width: 18, height: 18 }));
    const mk = (t) => {
      const pw = Math.round(D.tw(t, sz, face) + sz * 1.1), ph = Math.round(sz * 1.6);
      return D.mk("div", "dk-plate dk-" + face, e, { left: (w - pw) / 2 - 2, top: (h - ph) / 2 - 2, width: pw, height: ph, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", zIndex: 2 }, D.esc(t));
    };
    let plate = mk(o.label || "AI 模型");
    const H = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h, plate });
    H.lock = (f, oo) => {
      oo = oo || {};
      const lk = D.mk("div", "dk-abs", e, { left: w - 130, top: -66, width: 120, height: 150, zIndex: 5 },
        `<svg width="120" height="150" viewBox="0 0 120 150" style="overflow:visible"><path class="shk" d="M 30 70 V 42 A 30 30 0 0 1 90 42 V 70" style="fill:none;stroke:${C.ink};stroke-width:14"/><rect x="14" y="66" width="92" height="76" rx="12" style="fill:${C.teal};stroke:${C.ink};stroke-width:5"/><circle cx="60" cy="98" r="10" style="fill:${C.ink}"/><rect x="56" y="100" width="8" height="24" style="fill:${C.ink}"/></svg>`);
      const shk = lk.querySelector(".shk");
      const L = D.handle(S, lk, { x: o.x + w - 130, y: o.y - 66, w: 120, h: 150 }, { hidden: true });
      L.in(f - 4, "drop", { dur: 5, dist: 60 });
      S.init(shk, { y: -18 });
      S.to(shk, f - 3, f, { y: 0 }, "power3.in");
      if (oo.label) { const np = mk(oo.label); S.init(np, { autoAlpha: 0 }); S.set(plate, f, { autoAlpha: 0 }); S.set(np, f, { autoAlpha: 1 }); H.plate = np; }
      return L;
    };
    return H;
  });

  /** S.cabinet({x, y, w: 380, h: 460, label: "公司資料", size: 52}) — a closed filing cabinet (seen from the front) */
  D.def("cabinet", function (S, o) {
    const w = o.w || 380, h = o.h || 460, sz = o.size || 52;
    const e = D.mk("div", "dk-metal", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 18 });
    const dh = (h - 40) / 3;
    for (let k = 0; k < 3; k++) {
      const d = D.mk("i", "dk-abs", e, { left: 18, top: 18 + k * dh, width: w - 42, height: dh - 12, border: `3px solid ${C.ink}`, borderRadius: "8px", background: "#b7d8cf" });
      D.mk("i", "dk-abs", d, { left: (w - 42) / 2 - 50, top: dh - 46, width: 100, height: 16, borderRadius: "8px", background: C.ink });
    }
    const lw = Math.round(D.tw(o.label, sz, "black") + 40);
    D.mk("div", "dk-abs dk-black", e, { left: (w - lw) / 2 - 2, top: 38, width: lw, height: Math.round(sz * 1.5), background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", fontSize: sz, lineHeight: Math.round(sz * 1.5) - 6 + "px", textAlign: "center", whiteSpace: "nowrap" }, D.esc(o.label));
    return Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h });
  });

  /* S.drawer({x, y, w, h, side: "right", items: [{text, hollow}], size: 60, cols}) — a desk drawer (a tray seen
     from above) that slides out from the frame edge `side`: open(f) · shut(f). items are pieces in compartments;
     {hollow: true} is the dashed place of a piece that does not exist. take(H, f0, f1) carries another object
     (e.g. the wheel) onto the drawer; shut(f, [handles]) takes them along. */
  D.def("drawer", function (S, o) {
    const w = o.w || 900, h = o.h || 360, sz = o.size || 60, side = o.side || "right";
    const e = D.mk("div", "dk-metal", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 24, background: "#2c6660" });
    D.mk("i", "dk-abs", e, { left: 16, top: 16, width: w - 38, height: h - 38, border: `3px solid ${C.ink}`, borderRadius: "8px", background: "#1d4844" });
    const items = (o.items || []).map(() => null);
    const cols = o.cols || Math.max(1, (o.items || []).length);
    const cw = (w - 60) / cols;
    (o.items || []).forEach((it, k) => {
      it = typeof it === "string" ? { text: it } : it;
      const d = D.slipDims(it.text, sz, it.face);
      const r = Math.floor(k / cols), c = k % cols, x = 30 + c * cw + (cw - d.w) / 2, y = 30 + r * (d.h + 30) + 6;
      if (it.hollow) { D.mk("div", "dk-slot", e, { left: x, top: y, width: d.w, height: d.h, background: "transparent" }); items[k] = null; }
      else { const s = D.slipEl(e, { text: it.text, size: sz, face: it.face, x, y, z: 3 }); items[k] = D.slipMethods(S, D.handle(S, s.el, { x: o.x + x, y: o.y + y, w: d.w, h: d.h }), s); }
    });
    const H = Object.assign(H0(S, e, o.x, o.y, w, h, { hidden: true }), { w, h, items });
    let carried = [];
    H.open = (f) => H.in(f, side, { dur: 10 });
    H.take = (G, f0, f1) => { S.to(G.el, f0, f1, { x: o.x + w / 2 - (G.box.x + G.box.w / 2), y: o.y + h / 2 - (G.box.y + G.box.h / 2), scale: Math.min(1, (h - 40) / G.box.h) }, "power2.inOut"); carried.push(G); return H; };
    H.shut = (f) => {
      const d = side === "right" ? { x: 1920 - o.x + 90 } : side === "left" ? { x: -(o.x + w + 90) } : { y: 1080 - o.y + 90 };
      S.to(e, f - 8, f, d, "power2.in");
      carried.forEach((G) => { const cur = {}; if (d.x != null) cur.x = "+=" + d.x; if (d.y != null) cur.y = "+=" + d.y; S.to(G.el, f - 8, f, cur, "power2.in"); S.set(G.el, f, { autoAlpha: 0 }); });
      S.set(e, f, { autoAlpha: 0 });
      return H;
    };
    return H;
  });

  /** S.cutter({x, y, h: 220}) — the piece cutter: a blade on a handle; (x, y) = the blade's top. to(f0, f1, x) slides
      it · chop(f) the blade falls (hard hit on f) and lifts · pass(f0, f1, [x…]) chops at each x in turn. */
  D.def("cutter", function (S, o) {
    const h = o.h || 220, w = 90;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x - w / 2, top: o.y - 70, width: w, height: h + 70, zIndex: o.z || 48 },
      `<svg width="${w}" height="${h + 70}" viewBox="0 0 ${w} ${h + 70}" style="overflow:visible"><rect x="8" y="6" width="${w - 10}" height="64" rx="14" style="fill:${C.shadow}"/><rect x="2" y="0" width="${w - 10}" height="64" rx="14" style="fill:${C.teal};stroke:${C.ink};stroke-width:4"/><path d="M ${w / 2 - 14} 64 H ${w / 2 + 10} L ${w / 2 + 2} ${h + 64} L ${w / 2 - 6} ${h + 64} Z" style="fill:${C.paper};stroke:${C.ink};stroke-width:4;stroke-linejoin:round"/></svg>`);
    D.allow(e, "allow-overlap");
    const H = Object.assign(H0(S, e, o.x - w / 2, o.y - 70, w, h + 70, o), { x: o.x });
    let cx = o.x;
    H.to = (f0, f1, x) => { S.to(e, f0, f1, { x: x - o.x }, "power2.inOut"); cx = x; return H; };
    H.chop = (f) => { S.to(e, f - 3, f, { y: 40 }, "power3.in"); S.to(e, f + 1, f + 6, { y: 0 }, "power2.out"); S.shake(f, 3); return H; };
    H.pass = (f0, f1, xs) => { const n = xs.length, step = (f1 - f0) / n; xs.forEach((x, k) => { const fa = Math.round(f0 + k * step); H.to(fa, fa + Math.max(3, Math.round(step) - 4), x); H.chop(Math.round(fa + step)); }); return H; };
    return H;
  });

  /** S.pin({x, y, size: 44}) — a push pin seen from above; drop(f) */
  D.def("pin", function (S, o) {
    const r = (o.size || 44) / 2;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x - r, top: o.y - r, width: 2 * r + 8, height: 2 * r + 8, zIndex: o.z || 46 },
      `<svg width="${2 * r + 8}" height="${2 * r + 8}"><circle cx="${r + 6}" cy="${r + 7}" r="${r}" fill="${C.shadow}"/><circle cx="${r}" cy="${r}" r="${r - 2}" fill="${C.teal}" stroke="${C.ink}" stroke-width="4"/><circle cx="${r - 4}" cy="${r - 4}" r="${r * 0.32}" fill="${C.paper}"/></svg>`);
    const H = H0(S, e, o.x - r, o.y - r, 2 * r, 2 * r, { hidden: true });
    /** (x, y) is the pin's centre: put it on a slip's top edge (box.y), never over its letters */
    H.drop = (f) => H.in(f, "oversize", { dur: 5, scale: 1.6 });
    return H;
  });

  /** S.hand({x, y, dir: "down" | "up" | "left" | "right", size: 150}) — a flat pointing hand (no face, no glove
      detail); (x, y) = the fingertip. point(f) sets it down there; to(f0, f1, x, y). */
  D.def("hand", function (S, o) {
    const s = o.size || 150, dir = o.dir || "down", rot = { down: 90, left: 180, up: 270, right: 0 }[dir];
    // drawn pointing right with the fingertip at (100, 50); turned about the box centre, the box placed so the tip is (x, y)
    const bx = { right: o.x - s, left: o.x, down: o.x - s / 2, up: o.x - s / 2 }[dir], by = { right: o.y - s / 2, left: o.y - s / 2, down: o.y - s, up: o.y }[dir];
    const e = D.mk("div", "dk-abs", S.parent(o), { left: bx, top: by, width: s, height: s, zIndex: o.z || 47 },
      `<svg width="${s}" height="${s}" viewBox="0 0 100 100" style="overflow:visible"><g transform="rotate(${rot} 50 50) translate(4 5)" fill="${C.shadow}"><path d="M 100 44 H 52 C 46 44 44 40 44 36 V 34 C 30 34 22 40 14 46 L 6 52 V 78 H 52 C 60 78 62 72 60 68 C 66 68 68 60 64 56 C 70 54 70 48 66 44 Z"/></g><g transform="rotate(${rot} 50 50)"><path d="M 100 44 H 52 C 46 44 44 40 44 36 V 34 C 30 34 22 40 14 46 L 6 52 V 78 H 52 C 60 78 62 72 60 68 C 66 68 68 60 64 56 C 70 54 70 48 66 44 Z" fill="${C.paper}" stroke="${C.ink}" stroke-width="3.5" stroke-linejoin="round"/></g></svg>`);
    const H = H0(S, e, bx, by, s, s, { hidden: true });
    const dv = { down: [0, -1], up: [0, 1], left: [1, 0], right: [-1, 0] }[o.dir || "down"];
    H.point = (f) => { S.set(e, f - 6, { autoAlpha: 1, x: dv[0] * 60, y: dv[1] * 60 }); S.to(e, f - 6, f, { x: 0, y: 0 }, "power3.out"); return H; };
    H.move = (f0, f1, x, y) => { S.to(e, f0, f1, { x: x - o.x, y: y - o.y }, "power2.inOut"); return H; };
    return H;
  });

  /* S.dial({x, y, r: 130, label: "temperature", marks: [{text: "0", deg: -60}, {text: "0.8", deg: 60}], at: 0})
     a metal knob seen from above; marks are level labels round it (mono 52 px); the label sits under it (mono 56).
     turn(f0, f1, i) turns the knob's pointer to mark i (a click on f1). */
  D.def("dial", function (S, o) {
    const r = o.r || 130, ms = 52, cx = o.x, cy = o.y, marks = o.marks || [];
    const g = D.mk("div", "dk-abs", S.parent(o), { left: cx - r - 110, top: cy - r - 110, width: 2 * r + 220, height: 2 * r + 260, zIndex: o.z || 30 });
    const c = r + 110;
    const s = D.svgBox(g, 0, 0, 2 * r + 220, 2 * r + 220, 1);
    D.sv("circle", { cx: c + 10, cy: c + 12, r, style: `fill:${C.shadow}` }, s.svg);
    D.sv("circle", { cx: c, cy: c, r, style: `fill:${C.metal};stroke:${C.ink};stroke-width:5` }, s.svg);
    for (let k = 0; k < 24; k++) { const a = (k * 15 * Math.PI) / 180; D.sv("path", { d: `M ${c + (r - 6) * Math.sin(a)} ${c - (r - 6) * Math.cos(a)} L ${c + (r - 20) * Math.sin(a)} ${c - (r - 20) * Math.cos(a)}`, style: `stroke:${C.tealDk};stroke-width:4` }, s.svg); }
    marks.forEach((m) => {
      const a = (m.deg * Math.PI) / 180, sn = Math.sin(a), tw = D.tw(m.text, ms, "mono");
      const ty = c - (r + 52) * Math.cos(a), tx = c + (r + 36) * sn + (sn > 0.3 ? tw / 2 : sn < -0.3 ? -tw / 2 : 0);
      D.sv("path", { d: `M ${c + (r + 6) * Math.sin(a)} ${c - (r + 6) * Math.cos(a)} L ${c + (r + 26) * Math.sin(a)} ${c - (r + 26) * Math.cos(a)}`, style: `stroke:${C.paper};stroke-width:7` }, s.svg);
      D.mk("div", "dk-txt dk-mono", g, { left: tx - tw / 2, top: ty - ms / 2, fontSize: ms, color: C.paper }, D.esc(m.text));
    });
    const knob = D.mk("div", "dk-abs", g, { left: c - r * 0.62, top: c - r * 0.62, width: r * 1.24, height: r * 1.24, zIndex: 3 },
      `<svg width="${r * 1.24}" height="${r * 1.24}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="${C.teal}" stroke="${C.ink}" stroke-width="4"/><rect x="45" y="6" width="10" height="40" rx="4" fill="${C.ink}"/></svg>`);
    if (o.label) { const lw = D.tw(o.label, 56, "mono"); D.mk("div", "dk-txt dk-mono", g, { left: c - lw / 2, top: c + r + 96, fontSize: 56, color: C.paper }, D.esc(o.label)); }
    S.init(knob, { rotation: marks[o.at || 0] ? marks[o.at || 0].deg : 0, transformOrigin: "50% 50%" });
    const H = Object.assign(H0(S, g, cx - r - 110, cy - r - 110, 2 * r + 220, 2 * r + 260, o), { knob });
    H.turn = (f0, f1, i) => { S.to(knob, f0, f1, { rotation: marks[i].deg }, "power2.inOut"); return H; };
    return H;
  });

  /** S.tokenRuler({x, y, w: 900, n: 24, label: "讀得下多長", unit: "token"}) — a ruler marked in tokens (a tick per
      token, numbered every 4). light(f) lights it · advance(f0, f1, k) moves the marker k tokens on (one per step). */
  D.def("tokenRuler", function (S, o) {
    const w = o.w || 900, n = o.n || 24, h = 110, step = (w - 80 - 150) / n;
    const e = D.mk("div", "dk-metal", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 28, background: C.grey });
    const s = D.svgBox(e, 0, 0, w, h, 2);
    for (let k = 0; k <= n; k++) D.sv("path", { d: `M ${40 + k * step} 0 V ${k % 4 === 0 ? 46 : 28}`, style: `stroke:${C.ink};stroke-width:4` }, s.svg);
    for (let k = 0; k <= n; k += 4) { const t = String(k), tw = D.tw(t, 40, "mono"); D.mk("div", "dk-txt dk-mono", e, { left: 40 + k * step - tw / 2, top: 54, fontSize: 40 }, t); }
    const un = o.unit || "token";
    D.mk("div", "dk-txt dk-mono", e, { left: w - 26 - D.tw(un, 40, "mono"), top: 28, fontSize: 40 }, D.esc(un));
    const mark = D.mk("i", "dk-abs", e, { left: 40 - 6, top: -14, width: 12, height: 62, background: C.ink, borderRadius: "4px", zIndex: 3 });  // stops above the numbers
    let lab = null;
    if (o.label) lab = D.chip(S, { text: o.label, x: o.x, y: o.y - 96, size: 48, parent: S.parent(o) });
    const H = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h, label: lab });
    let pos = 0;
    H.light = (f) => { S.to(e, f - 3, f, { backgroundColor: C.teal }, "none"); return H; };
    H.advance = (f0, f1, k) => { const st = (f1 - f0) / k; for (let j = 1; j <= k; j++) { pos++; const fa = Math.round(f0 + (j - 1) * st); S.to(mark, fa, Math.round(fa + Math.min(4, st)), { x: pos * step }, "power2.out"); } return H; };
    return H;
  });

  /** S.meter({x, y, label: "計費", unit: "token", start: 0, max: 40}) — a counter in tokens (mono 72 px).
      light(f) · advance(f0, f1, k): counts k tokens on, one per step (the digits roll, seek-safe). */
  D.def("meter", function (S, o) {
    const ds = 72, max = o.max || 40, start = o.start || 0, digits = String(max).length;
    const ww = Math.round(D.tw("0".repeat(digits), ds, "mono") + 60), w = ww + 210, h = 120;
    const e = D.mk("div", "dk-metal", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 28, background: C.grey });
    const win = D.mk("div", "dk-abs", e, { left: 20, top: 9, width: ww, height: 96, background: C.ink, borderRadius: "8px", overflow: "hidden" });
    const roll = D.mk("div", "dk-abs dk-mono", win, { left: 0, top: 0, width: ww, color: C.paper, fontSize: ds, lineHeight: "96px", textAlign: "center" },
      Array.from({ length: max + 1 }, (_, k) => String(k)).join("<br>"));
    D.allow(roll, "allow-overflow");
    D.allow(roll, "ignore");
    S.init(roll, { y: -start * 96 });
    D.mk("div", "dk-txt dk-mono", e, { left: ww + 44, top: 36, fontSize: 44 }, D.esc(o.unit || "token"));
    let lab = null;
    if (o.label) lab = D.chip(S, { text: o.label, x: o.x, y: o.y - 96, size: 48, parent: S.parent(o) });
    const H = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h, label: lab });
    let v = start;
    H.light = (f) => { S.to(e, f - 3, f, { backgroundColor: C.teal }, "none"); return H; };
    H.advance = (f0, f1, k) => { const st = (f1 - f0) / k; for (let j = 1; j <= k; j++) { v = Math.min(max, v + 1); const fa = Math.round(f0 + (j - 1) * st); S.to(roll, fa, Math.round(fa + Math.min(4, st)), { y: -v * 96 }, "power2.out"); } return H; };
    return H;
  });

  /* S.loop({x, y, r: 190, steps: ["全部重讀", "清單", "接一塊"], size: 44}) — the three-step cycle drawn as chips round a
     circle with arrows; a runner goes round. (x, y) = centre. turn(f0, f1, n, accel) runs n laps across [f0, f1]
     (each faster when accel) · lap(f, frames) one lap ending on f · light(k, f) lights step k. */
  D.def("loop", function (S, o) {
    const r = o.r || 190, sz = o.size || 44, cx = o.x, cy = o.y, steps = o.steps || ["全部重讀", "清單", "接一塊"];
    const W = 2 * r + 420, Hh = 2 * r + 200, c = [W / 2, Hh / 2];
    const g = D.mk("div", "dk-abs", S.parent(o), { left: cx - W / 2, top: cy - Hh / 2, width: W, height: Hh, zIndex: o.z || 30 });
    const s = D.svgBox(g, 0, 0, W, Hh, 1);
    const ang = steps.map((_, k) => -90 + (k * 360) / steps.length);
    const pt = (a, rr) => [c[0] + rr * Math.cos((a * Math.PI) / 180), c[1] + rr * Math.sin((a * Math.PI) / 180)];
    ang.forEach((a, k) => {
      const a0 = a + 26, a1 = ang[(k + 1) % steps.length] + (k + 1 === steps.length ? 360 : 0) - 26;
      const p0 = pt(a0, r), p1 = pt(a1, r);
      D.sv("path", { d: `M ${p0[0]} ${p0[1]} A ${r} ${r} 0 0 1 ${p1[0]} ${p1[1]}`, style: `fill:none;stroke:${C.paper};stroke-width:7;stroke-linecap:round` }, s.svg);
      const p2 = pt(a1 - 7, r + 16), p3 = pt(a1 - 7, r - 16);
      D.sv("path", { d: `M ${p2[0]} ${p2[1]} L ${p1[0]} ${p1[1]} L ${p3[0]} ${p3[1]}`, style: `fill:none;stroke:${C.paper};stroke-width:7;stroke-linecap:round;stroke-linejoin:round` }, s.svg);
    });
    const chips = steps.map((t, k) => {
      const p = pt(ang[k], r), w = Math.round(D.tw(t, sz, "black") + sz * 1.1), h = Math.round(sz * 1.6);
      return D.mk("div", "dk-chip dk-black", g, { left: p[0] - w / 2, top: p[1] - h / 2, width: w, height: h, fontSize: sz, zIndex: 3 }, D.esc(t));
    });
    const run = D.mk("i", "dk-abs", g, { left: c[0] - 20, top: c[1] - r - 20, width: 40, height: 40, borderRadius: "50%", background: C.teal, border: `4px solid ${C.ink}`, zIndex: 2 });
    D.allow(run, "allow-orbit");
    const orbit = D.mk("div", "dk-abs", g, { left: 0, top: 0, width: W, height: Hh, zIndex: 2 });  // the runner passes under the chips
    orbit.appendChild(run);
    S.init(orbit, { rotation: 0, transformOrigin: `${c[0]}px ${c[1]}px` });
    const H = Object.assign(H0(S, g, cx - W / 2, cy - Hh / 2, W, Hh, o), { chips });
    let rot = 0;
    H.lap = (f, n) => { n = n || 12; rot += 360; S.to(orbit, f - n, f, { rotation: rot }, "none"); return H; };
    H.turn = (f0, f1, n, accel) => {
      n = n || 3; const wts = Array.from({ length: n }, (_, k) => (accel ? Math.pow(0.62, k) : 1)), tot = wts.reduce((a, b) => a + b, 0);
      let f = f0; wts.forEach((wt) => { const d = ((f1 - f0) * wt) / tot; rot += 360; S.to(orbit, f, f + d, { rotation: rot }, "none"); f += d; });
      return H;
    };
    H.light = (k, f) => { S.to(chips[k], f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); S.to(chips[k], f + 6, f + 9, { backgroundColor: C.paper, color: C.ink }, "none"); return H; };
    return H;
  });

  // ------------------------------------------------------------------ inside the model
  /* S.numberWall({x, y, w: 600, h: 240, seed: 1, size: 24, color: teal, bg, rows, parent, hud, z}) — the texture inside
     an opened model (a film, S03 / S06): rows of small signed decimals with two places (-1.73  0.42 …), seeded
     with Desk.rng, clipped to w × h. TEXTURE ONLY, never a measured value: it carries data-layout-ignore (it is not
     text a viewer must read) and no figure in it is ever named. bg: a fill behind it (e.g. Desk.C.ink for a slit).
     print(f0, f1) prints its visible rows in turn · drift(f0, f1, dy) scrolls it up dy px (default: the rows held
     below the window, about h) at a constant speed — the motion of a hold. */
  D.def("numberWall", function (S, o) {
    const w = o.w || 600, h = o.h || 240, sz = o.size || 24, lh = Math.round(sz * 1.3), col = o.color || C.teal;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x || 0, top: o.y || 0, width: w, height: h, overflow: "hidden", borderRadius: "6px", zIndex: o.z == null ? 20 : o.z });
    if (o.bg) e.style.background = o.bg;
    D.allow(e, "ignore");
    const inner = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w });
    D.allow(inner, "ignore");
    const r = D.rng(o.seed == null ? 1 : o.seed), cw = D.tw("0", sz, "mono") || sz * 0.6;
    const cols = Math.max(1, Math.floor((Math.floor((w - sz) / cw) + 2) / 7)), seen = Math.ceil(h / lh), n = o.rows || seen * 2 + 1;
    const rw = (cols * 7 - 2) * cw, x0 = Math.round((w - rw) / 2), y0 = Math.round(sz * 0.25);
    const rows = [];
    for (let i = 0; i < n; i++) {
      const v = [];
      for (let c = 0; c < cols; c++) { const x = r() * 4 - 2, t = (x < 0 ? "-" : "") + Math.abs(x).toFixed(2); v.push(t === "-0.00" ? " 0.00" : t.padStart(5, " ")); }
      const row = D.mk("div", "dk-txt dk-mono", inner, { left: x0, top: y0 + i * lh, fontSize: sz, color: col, whiteSpace: "pre", opacity: o.opacity == null ? 0.9 : o.opacity }, v.join("  "));
      D.allow(row, "ignore");
      rows.push(row);
    }
    const H = Object.assign(H0(S, e, o.x || 0, o.y || 0, w, h, o), { w, h, rows, inner, lh });
    H.print = (f0, f1) => {
      const k = Math.min(seen + 1, n), d = (f1 - f0) / k;
      rows.forEach((row, i) => {
        const f = Math.round(f0 + d * Math.min(i, k - 1));
        S.init(row, { clipPath: "inset(0% 100% 0% 0%)" });
        S.to(row, f, f + 4, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      });
      return H;
    };
    let dy0 = 0;
    H.drift = (f0, f1, dy) => { dy0 += dy == null ? Math.max(0, n * lh - h - lh) : dy; S.to(inner, f0, f1, { y: -dy0 }, "none"); return H; };
    return H;
  });

  /* S.productWindow({name, model: "模型", x, y, w: 1200, h: 640, size: 56, modelSize: 48, tag: "產品", pieces,
     pieceSize, bezel, labelLater, hidden}) — a chat product standing on the desk with its model inside (a film,
     S03 / S06): a tablet whose screen carries the product's NAME AS PLAIN TEXT (no logo) over an answer line, and
     under it a metal bay shut by a lid. The tag (e.g. 產品, ≥ 40 px) hangs over the tablet's top-left corner, 40 px
     above y; nothing else leaves the w × h box. Methods:
       open(f, {to: "right" | "left"}) — the lid lifts (complete on f, 5 frames) and slides off by that frame edge
         (9 frames): inside, a dark metal box plated with `model` (Latin, e.g. LLM, in JetBrains Mono); the plate
         is set as the lid clears it, on f + 10 (never text under the lid)
       label(f) — (labelLater: true) the box lights and its plate is set on f
       wall(f0, f1, {seed}) — the box's inside shows a numberWall (texture) from f0, drifting until f1
       stream(f0, step: 6) — the answer pieces (pieces: [...], real tokens) drop in turn
     Parts: .tablet (tablet handle) .model (modelBox handle) .lid .tagH .nameEl; the window is one handle. */
  D.def("productWindow", function (S, o) {
    const w = o.w || 1200, h = o.h || 640, sz = o.size || 56, msz = o.modelSize || 48;
    const bayH = o.bayH || Math.round(D.clamp(h * 0.3, 140, 220)), th = h - bayH, bz = o.bezel || (w < 800 ? 16 : 28);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 16 });
    const H = Object.assign(H0(S, g, o.x, o.y, w, h, o), { w, h });
    // the bay (dark compartment) under the tablet, the model in it, the lid over it
    const bay = D.mk("div", "dk-metal dark", g, { left: 40, top: th - 4, width: w - 80, height: bayH + 4, zIndex: 1 });
    D.mk("i", "dk-abs", bay, { left: 14, top: 14, width: w - 80 - 34, height: bayH + 4 - 34, border: `3px solid ${C.ink}`, borderRadius: "8px", background: "#1d4844" });
    const mface = o.modelFace || (/^[\x00-\x7F]+$/.test(o.model || "") ? "mono" : "black");
    const mlab = o.model || "模型", pw = D.tw(mlab, msz, mface) + msz * 1.1;
    const mh = bayH - 32, mw = Math.round(Math.min(w - 160, Math.max(pw + 130, mh * 1.9)));
    const M = D.modelBox(S, { parent: g, x: Math.round((w - mw) / 2), y: th + 12, w: mw, h: mh, label: mlab, size: msz, face: mface, z: 2 });
    const mIn = M.el.querySelector("i");
    S.init(M.plate, { autoAlpha: 0, transformOrigin: "50% 50%" });   // no text under the shut lid: open() or label() shows it
    const lw = w - 100, lh = bayH - 14;
    const lid = D.mk("div", "dk-metal", g, { left: 50, top: th + 4, width: lw, height: lh, zIndex: 4 });
    D.mk("i", "dk-abs", lid, { left: lw / 2 - 60, top: lh / 2 - 11, width: 120, height: 22, background: C.ink, borderRadius: "8px" });
    [[16, 16], [lw - 36, 16], [16, lh - 36], [lw - 36, lh - 36]].forEach(([x, y]) => D.mk("i", "dk-screw", lid, { left: x, top: y, width: 16, height: 16 }));
    // the tablet: name (plain text) and an answer line
    const T = D.tablet(S, { parent: g, x: 0, y: 0, w, h: th, bezel: bz, z: 3 });
    const scr = T.screen, M0 = Math.round(sz * 0.55);
    const nameEl = D.mk("div", "dk-txt dk-black", scr, { left: M0, top: M0, fontSize: sz, zIndex: 2 }, D.esc(o.name || ""));
    D.mk("i", "dk-abs", scr, { left: M0, top: M0 + Math.round(sz * 1.3), width: T.sw - 2 * M0, height: 3, background: C.tealDk });
    const ps = o.pieceSize || Math.max(44, Math.round(sz * 1.1)), ry = M0 + Math.round(sz * 1.3) + 3;
    const py = Math.round(ry + Math.max(18, (T.sh - ry - D.slipDims("口", ps).h) / 2));   // the answer line, centred below the name
    const pieces = [];
    let px = M0;
    (o.pieces || []).forEach((t) => {
      const d = D.slipDims(t, ps);
      if (px + d.w > T.sw - M0) return;
      const s = D.slipEl(scr, { text: t, size: ps, x: px, y: py, z: 3 });
      pieces.push(D.slipMethods(S, D.handle(S, s.el, { x: px, y: py, w: d.w, h: d.h }, { hidden: true }), s));
      px += d.w + Math.round(ps * 0.14);
    });
    if (!pieces.length) [0.62, 0.44].forEach((k, i) => D.mk("i", "dk-abs", scr, { left: M0, top: Math.round(ry + (T.sh - ry) / 2 - 25 + i * 34), width: Math.round((T.sw - 2 * M0) * k), height: 16, borderRadius: "8px", background: C.tint }));
    let tagH = null;
    if (o.tag !== false) tagH = D.tag(S, { text: o.tag || "產品", x: Math.round(sz * 0.4), y: -40, size: o.tagSize || 48, parent: g, z: 6 });
    H.open = (f, oo) => {
      oo = oo || {};
      const right = (oo.to || "right") === "right", wx = o.x + 50;
      const dx = right ? 1920 - wx + 90 : -(wx + lw + 90);
      S.to(lid, f - 5, f, { y: -30, scale: 1.02, boxShadow: `14px 18px 0 ${C.shadow}` }, "power2.out");
      if (!o.labelLater) { S.set(M.plate, f + 10, { autoAlpha: 1, scale: 1.15 }); S.to(M.plate, f + 10, f + 13, { scale: 1 }, "power2.out"); }
      S.to(lid, f + 1, f + 10, { x: dx }, "power2.in");
      S.set(lid, f + 10, { autoAlpha: 0 });
      return H;
    };
    H.label = (f) => {
      S.to(mIn, f - 2, f, { backgroundColor: C.teal }, "none");
      S.to(mIn, f + 6, f + 14, { backgroundColor: "#346f68" }, "power2.inOut");
      S.set(M.plate, f, { autoAlpha: 1, scale: 1.25 }); S.to(M.plate, f, f + 4, { scale: 1 }, "power2.out");
      return H;
    };
    H.wall = (f0, f1, oo) => {
      oo = oo || {};
      const NW = D.numberWall(S, { parent: M.el, x: 19, y: 19, w: mw - 44, h: mh - 44, seed: oo.seed == null ? 7 : oo.seed, size: oo.size || 20, bg: C.ink, z: 0 });
      M.el.insertBefore(NW.el, M.el.children[1]);   // over the box's floor, under its screws and plate
      S.init(NW.el, { autoAlpha: 0, scaleY: 0, transformOrigin: "50% 50%" });
      S.set(NW.el, f0, { autoAlpha: 1 }); S.to(NW.el, f0, f0 + 8, { scaleY: 1 }, "power2.out");
      if (f1 > f0 + 8) NW.drift(f0, f1);
      H.wallH = NW;
      return NW;
    };
    H.stream = (f0, step) => { pieces.forEach((P, i) => P.in(f0 + i * (step || 6), "drop", { dur: 4, dist: 26 })); return H; };
    Object.assign(H, { tablet: T, model: M, lid, tagH, nameEl, pieces, bay });
    return H;
  });
})();
