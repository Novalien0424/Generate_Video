/* desk-room.js — the model's desk and the duty room around it, drawn once here so that every
   group draws the same object. OPT-IN: not in hfkit.LIB. hfgroup copies it to assets/desk/ with the rest of
   the kit's lib/; a build that wants it calls G.add_script("assets/desk/desk-room.js") (after the library, before any
   scene). Time arguments are scene-local frames; a single frame names the frame the move is complete on.

   Parts: S.blotter (the desk: rim label, tab, token counter, hand-over, new chat, a chat stack, the top row of read
   strips), S.hatch (dashed / shut / open, a slide, never a hinge; slips pass through it), S.dutyRoom (the room:
   desk + model box + hatch + program side with its stamp station, three stations, outbox, logbook and search shelf;
   view "mini" for a map of the course), S.modelBox2 (the kit's model box with a two-line plate, an anchor for S.dial, an
   optional sliding lid over blank hatched tiles), S.boxDrawer (the tray that slides out of a model box with the file
   cards), S.nextBox (the dashed 下一版 box) and S.notebook (the dashed 記憶 notebook). Nobody sits anywhere: the
   program's parts move by themselves. Words default to the storyboards' code text. Geometry in references/library.md §5. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const DARK = "#2c6660", DEEP = "#1d4844";   // the metal of the model box (desk.css .dk-metal.dark) and a drawer floor
  const BLOT = "rgba(159, 211, 199, 0.1)", BLOT_LIT = "rgba(159, 211, 199, 0.26)";

  // ------------------------------------------------------------------ helpers
  // mixed text: ASCII runs in JetBrains Mono (Latin terms), the rest in Noto `face`
  const isLat = (ch) => ch.charCodeAt(0) < 0x2000;
  function runs(text) {
    const out = [];
    for (const ch of String(text)) {
      const m = isLat(ch), last = out[out.length - 1];
      if (last && (last.m === m || ch === " ")) last.t += ch; else out.push({ t: ch, m });
    }
    return out;
  }
  const mixW = (text, sz, face) => runs(text).reduce((w, r) => w + D.tw(r.t, sz, r.m ? "mono" : face || "black"), 0);
  const mixHTML = (text, face) => runs(text).map((r) => `<span class="${r.m ? "dk-mono" : "dk-" + (face || "black")}">${D.esc(r.t)}</span>`).join("");
  // a log line `1｜search_events｜ok`: mono parts, full-width bars set tight (0.4 em)
  const BAR = 0.4;
  const logW = (text, sz) => String(text).split("｜").reduce((w, p, i) => w + mixW(p, sz, "bold") + (i ? BAR * sz : 0), 0);
  const logHTML = (text) => String(text).split("｜").map((p) => mixHTML(p, "bold")).join(`<span class="dk-bold" style="margin:0 ${-(1 - BAR) / 2}em">｜</span>`);

  /** env: where a part draws (parent element) and how its px map to world px (a room may be scaled) */
  const env0 = (S, o) => ({ S, parent: S.parent(o), s: () => 1, toW: (x, y) => ({ x, y }) });
  const wbox = (env, b) => { const p = env.toW(b.x, b.y), k = env.s(); return { x: p.x, y: p.y, w: b.w * k, h: b.h * k }; };
  /** edge entrances from the frame edge in world px for an element drawn in env px (as desk-funnel's localize) */
  function local(env, H, lb) {
    const S = env.S, base = { in: H.in, out: H.out };
    const off = (how, dist) => {
      const w = wbox(env, typeof lb === "function" ? lb() : lb), d = dist || 0, k = env.s();
      if (how === "left") return { x: -(w.x + w.w + 90 + d) / k };
      if (how === "right") return { x: (1920 - w.x + 90 + d) / k };
      if (how === "top") return { y: -(w.y + w.h + 90 + d) / k };
      if (how === "bottom") return { y: (1080 - w.y + 90 + d) / k };
      return null;
    };
    H.in = (f, how, oo) => {
      oo = oo || {};
      const e = off(how || "left", oo.dist);
      if (!e) return base.in(f, how, oo);
      const n = oo.dur || 9;
      base.in(f, "cut"); S.set(H.el, f - n, Object.assign({ autoAlpha: 1 }, e)); S.to(H.el, f - n, f, { x: 0, y: 0 }, "power3.out");
      return H;
    };
    H.out = (f, how, oo) => {
      oo = oo || {};
      const e = off(how || "left", oo.dist);
      if (!e) return base.out(f, how, oo);
      S.to(H.el, f - (oo.dur || 7), f, e, "power2.in"); base.out(f, "cut");   // = autoAlpha 0 on f, and the handle knows it left
      return H;
    };
    return H;
  }

  // items moved by the room (pass, carry, strip): centre and scale in their parent's px, tracked per element
  const ST = new WeakMap();
  const baseC = (H) => ({ x: H.box.x + H.box.w / 2, y: H.box.y + H.box.h / 2 });
  const curOf = (H) => ST.get(H.el) || Object.assign(baseC(H), { s: 1 });
  function moveC(S, H, f0, f1, c, s, ease) {
    const b = baseC(H);
    if (!ST.has(H.el)) S.init(H.el, { transformOrigin: "50% 50%" });
    S.to(H.el, f0, f1, { x: c.x - b.x, y: c.y - b.y, scale: s }, ease || "power2.inOut");
    ST.set(H.el, { x: c.x, y: c.y, s });
  }
  function setC(S, H, f, c, s) {
    const b = baseC(H);
    if (!ST.has(H.el)) S.init(H.el, { transformOrigin: "50% 50%" });
    S.set(H.el, f, { x: c.x - b.x, y: c.y - b.y, scale: s, autoAlpha: 1 });
    ST.set(H.el, { x: c.x, y: c.y, s });
  }
  /** one text track per element: text(f) set by a single per-frame function (seek-safe) */
  function textTrack(S, el, first) {
    const segs = [];
    let last = null;
    S.each((f) => {
      let t = first;
      for (const g of segs) { if (f < g.f0) break; t = typeof g.v === "function" ? g.v(f) : g.v; }
      if (t !== last) { el.textContent = t; last = t; }
    });
    return { at: (f, v) => { segs.push({ f0: f, v }); segs.sort((a, b) => a.f0 - b.f0); } };
  }
  /** a blank paper strip (a read slip at strip size: grey bars, no words), amber edge optional */
  function blankStrip(S, parent, w, h, z) {
    const el = D.mk("div", "dk-paper", parent, { left: 0, top: 0, width: w, height: h, borderRadius: "4px", boxShadow: SH(5, 6), zIndex: z || 30 });
    const n = Math.max(1, Math.floor((h - 26) / 20));
    for (let k = 0; k < n; k++) D.mk("i", "dk-abs", el, { left: 16, top: 14 + k * 20, width: Math.round((w - 38) * (k === n - 1 && n > 1 ? 0.55 : 1)), height: 8, background: C.grey, borderRadius: "3px" });
    const edge = D.mk("i", "dk-abs", el, { left: -9, top: -9, width: w + 12, height: h + 12, border: `6px solid ${C.amber}`, borderRadius: "8px", zIndex: -1 });
    S.init(edge, { autoAlpha: 0 });
    S.init(el, { autoAlpha: 0 });
    const H = D.handle(S, el, { x: 0, y: 0, w, h });
    H.w = w; H.h = h; H.edge = edge;
    H.amber = (f) => { S.set(edge, f, { autoAlpha: 1 }); return H; };
    H.plain = (f) => { S.set(edge, f, { autoAlpha: 0 }); return H; };
    return H;
  }
  /** a level plate (metal, ink border) with text in Noto Black, (x, y) top-left; returns {el, w, h} */
  function plateEl(parent, text, sz, x, y, z, face, padK) {
    const w = Math.round(mixW(text, sz, face || "black") + sz * (padK || 1.1)), h = Math.round(sz * 1.6);
    const el = D.mk("div", "dk-plate", parent, { left: x, top: y, width: w, height: h, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", zIndex: z || 6 }, mixHTML(text, face || "black"));
    return { el, w, h };
  }

  // ------------------------------------------------------------------ the desk (blotter)
  function makeDesk(env, o) {
    const S = env.S, x = o.x, y = o.y, w = o.w, h = o.h;
    const wrap = D.mk("div", "dk-abs", env.parent, { left: 0, top: 0, width: 0, height: 0, zIndex: o.z || 14 });
    D.allow(wrap, "allow-overflow");
    S.init(wrap, { transformOrigin: `${x + w / 2}px ${y + h / 2}px` });
    const blot = D.mk("div", "dk-abs", wrap, { left: x, top: y, width: w, height: h, background: BLOT, border: `6px solid ${C.teal}`, borderRadius: "18px", boxShadow: SH(8, 10), zIndex: 1 });
    D.mk("i", "dk-abs", blot, { left: 10, top: 10, width: w - 32, height: h - 32, border: "2px solid rgba(159, 211, 199, 0.35)", borderRadius: "10px" });
    const layer = D.mk("div", "dk-abs", wrap, { left: 0, top: 0, width: 0, height: 0, zIndex: 5 });
    D.allow(layer, "allow-overflow");
    const at = o.labelAt || "tl", onTop = at[0] === "t", right = at[1] === "r";
    // the rim label (a small metal plate) and, beside it, the tab
    const ls = o.labelSize || 44, lab = o.label === false ? null : o.label || "桌上";
    const lw = lab ? Math.round(mixW(lab, ls, "black") + ls * 1.1) : 0, lh = Math.round(ls * 1.6);
    const ts = o.tabSize || Math.max(40, Math.round(ls * 0.91)), tabT = o.tab || null;
    const tw = tabT ? Math.round(mixW(tabT, ts, "black") + ts * 1.1) : 0, th = Math.round(ts * 1.6);
    const groupW = lw + (tabT ? 14 + tw : 0);
    const lx = o.labelX != null ? x + o.labelX : right ? x + w - 36 - groupW : x + 36;
    const ly = onTop ? y - Math.round(lh / 2) + 3 : y + h - 18 - lh;
    let labelBox = null, tabBox = null, tabH = null;
    if (lab) { plateEl(wrap, lab, ls, lx, ly, 6); labelBox = { x: lx, y: ly, w: lw, h: lh }; }
    if (tabT) {
      tabBox = { x: lx + (lab ? lw + 14 : 0), y: ly + Math.round((lh - th) / 2), w: tw, h: th };
      const te = D.mk("div", "dk-abs", wrap, { left: tabBox.x, top: tabBox.y, width: tw, height: th, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "12px 12px 4px 4px", boxShadow: SH(4, 5), fontSize: ts, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 6 }, mixHTML(tabT, "black"));
      tabH = local(env, D.handle(S, te, tabBox, { hidden: !!o.tabLater }), tabBox);
    }
    // the token counter on the rim (paper plate: words, a number tile, words)
    let counterH = null, counterBox = null, roll = null, tileEl = null;
    if (o.counter) {
      const co = typeof o.counter === "object" ? o.counter : { n: o.counter };
      const cs = co.size || 44, tpl = co.text || "桌上 {n} 個 token", k = tpl.indexOf("{n}");
      const pre = k < 0 ? tpl : tpl.slice(0, k), post = k < 0 ? "" : tpl.slice(k + 3);
      const digits = co.digits || Math.max(3, String(co.n).length);
      // a later film: sep: true — the figure with a thousands separator (8,093; while it rolls too); digits counts digits only and
      // the tile is as wide as digits + commas. Without sep exactly as before (String(n)).
      const fmt = co.sep ? (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ",") : String;
      const cols = co.sep ? digits + Math.floor((digits - 1) / 3) : digits;
      const pw = mixW(pre.trimEnd(), cs, "black"), qw = mixW(post.trimStart(), cs, "black");
      const tlw = Math.round(cols * 0.6 * cs + cs * 0.7), tlh = Math.round(cs * 1.3), gp = Math.round(cs * 0.3), pad = Math.round(cs * 0.4);
      const cw = Math.round(pad + pw + (pw ? gp : 0) + tlw + (qw ? gp : 0) + qw + pad), ch = Math.round(cs * 1.75);
      const cx = o.counterX != null ? x + o.counterX : (o.counterAt || "br")[1] === "l" ? x + 36 : x + w - 36 - cw;
      const cy = (o.counterAt || "br")[0] === "t" ? y - Math.round(ch / 2) + 3 : y + h - 18 - ch;
      counterBox = { x: cx, y: cy, w: cw, h: ch };
      const ce = D.mk("div", "dk-paper", wrap, { left: cx, top: cy, width: cw, height: ch, borderRadius: "8px", boxShadow: SH(5, 6), zIndex: 6 });
      const ty = Math.round((ch - 6 - cs) / 2) - 1;
      if (pw) D.mk("div", "dk-txt", ce, { left: pad - 3, top: ty, fontSize: cs }, mixHTML(pre.trimEnd(), "black"));
      const tile = D.numTileEl(ce, { text: fmt(co.n), size: cs, x: pad - 3 + pw + (pw ? gp : 0), y: Math.round((ch - 6 - tlh) / 2), w: tlw, h: tlh, z: 2 });
      tileEl = tile.el;
      if (qw) D.mk("div", "dk-txt", ce, { left: pad - 3 + pw + (pw ? gp : 0) + tlw + gp, top: ty, fontSize: cs }, mixHTML(post.trimStart(), "black"));
      counterH = local(env, D.handle(S, ce, counterBox, { hidden: !!co.later }), counterBox);
      const segs = [];
      let n0 = co.n;
      roll = { segs, get last() { return segs.length ? segs[segs.length - 1].b : n0; } };
      const E = gsap.parseEase("power2.out");
      textTrack(S, tileEl, fmt(n0)).at(0, (f) => {
        let v = n0;
        for (const g of segs) {
          if (f >= g.f1) v = g.b;
          else if (f > g.f0) { v = Math.round(D.lerp(g.a, g.b, E((f - g.f0) / Math.max(1, g.f1 - g.f0)))); break; }
          else break;
        }
        return fmt(v);
      });
    }
    const work = o.work || { x: x + 30, y: y + (onTop ? Math.round(lh / 2) + 26 : 30), w: w - 60, h: h - 60 - (onTop ? Math.round(lh / 2) : lh + 18) };
    const top = o.top || null;
    const box = { x, y, w, h };
    const DK = Object.assign(local(env, D.handle(S, wrap, box, { hidden: o.hidden }), box), { blot, layer, work, top, tabH, counterH, opts: o, env });
    DK.box = box;
    DK.put = (...hs) => { hs.forEach((H) => layer.appendChild(H.el || H)); return DK; };
    DK.tabIn = (f, how) => { if (tabH) tabH.in(f, how || "drop"); return DK; };
    DK.counterIn = (f, n, how) => { if (counterH) { if (n != null && n !== roll.last) DK.count(n, f - 1, f - 1); counterH.in(f, how || "drop"); } return DK; };
    DK.count = (n, f0, f1) => {
      if (!roll) return DK;
      f1 = f1 == null ? f0 : f1;
      roll.segs.push({ f0, f1, a: roll.last, b: n });
      S.to(tileEl, f1 - 2, f1, { scale: 1.12 }, "power2.out"); S.to(tileEl, f1, f1 + 5, { scale: 1 }, "power2.inOut");
      return DK;
    };
    // hand-over: the whole desk lifts (its shadow grows), nudges toward the model box, is set down on f; its rim
    // blinks paper-white on f and f + 1
    DK.handOver = (f, oo) => {
      oo = oo || {};
      const dur = oo.dur || 16, dist = oo.dist == null ? 40 : oo.dist;
      let dx = 0, dy = 0;
      const mb = oo.toward || (o.model && (o.model.box || o.model));
      if (dist) {
        const tx = mb ? mb.x + (mb.w || 0) / 2 : x + w / 2, ty = mb ? mb.y + (mb.h || 0) / 2 : y - 100;
        const vx = tx - (x + w / 2), vy = ty - (y + h / 2), l = Math.hypot(vx, vy) || 1;
        dx = (vx / l) * dist; dy = (vy / l) * dist;
      }
      const f0 = f - dur, a = f0 + Math.max(2, Math.round(dur * 0.4)), b = f0 + Math.round(dur * 0.6);
      S.to(wrap, f0, a, { x: dx, y: dy, scale: oo.lift || 1.02 }, "power2.out");
      S.to(wrap, b, f, { x: 0, y: 0, scale: 1 }, "power2.in");
      S.to(blot, f0, a, { boxShadow: SH(22, 26) }, "power2.out");
      S.to(blot, b, f, { boxShadow: SH(8, 10) }, "power2.in");
      S.set(blot, f, { borderColor: C.paper });
      S.set(blot, f + 2, { borderColor: C.teal });
      return DK;
    };
    // new chat: this desk slides out on fOut; an empty one (same place and words) arrives on fIn; returns it
    DK.newChat = (fOut, fIn, oo) => {
      oo = oo || {};
      DK.out(fOut, oo.out || "left");
      const N = makeDesk(env, Object.assign({}, o, { hidden: true, counter: oo.counter || null, tabLater: false }));
      N.in(fIn, oo.in || "right");
      return N;
    };
    DK.light = (f) => { S.to(blot, f - 4, f, { backgroundColor: BLOT_LIT }, "none"); return DK; };
    DK.dim = (f) => { S.to(blot, f - 4, f, { backgroundColor: BLOT }, "none"); return DK; };
    // the chat stack: next(h) gives the place of the next message (top-left, in env px), stacked down the work area
    let ny = work.y;
    DK.next = (hh, oo) => { oo = oo || {}; const r = { x: work.x + (oo.dx || 0), y: ny, w: work.w }; ny += hh + (oo.gap == null ? 20 : oo.gap); return r; };
    DK.nextY = () => ny;
    DK.cursor = (f0, f1, oo) => {
      oo = oo || {};
      const c = D.mk("i", "dk-abs", layer, { left: oo.x == null ? work.x + 6 : oo.x, top: oo.y == null ? ny : oo.y, width: 12, height: oo.h || 64, background: C.amber, borderRadius: "3px", zIndex: 2 });
      S.init(c, { autoAlpha: 0 });
      S.set(c, f0, { autoAlpha: 1 });
      S.blink(c, f0, f1, 30);
      S.set(c, f1, { autoAlpha: 0 });
      return c;
    };
    // the top row: strips with 40 px labels, in reading order (rows of 54 px; wraps; warns when full)
    const tr = { row: 0, x: 0 }, rowH = (top && top.rowH) || 54, gy = (top && top.gap) || 7, gx = 8;
    const rows = top ? Math.max(1, Math.floor((top.h + gy) / (rowH + gy))) : 0;
    DK.slot = (label, oo) => {
      oo = oo || {};
      if (!top) { console.warn("desk-room: this desk has no top row (pass top: {x, y, w, h})"); return null; }
      const sw = oo.w || Math.round(mixW(label, 40, "black") + 28);
      if (tr.x + sw > top.w && tr.x > 0) { tr.row++; tr.x = 0; }
      if (tr.row >= rows) console.warn(`desk-room: the top row is full; "${label}" goes past it`);
      const b = { x: top.x + tr.x, y: top.y + tr.row * (rowH + gy), w: sw, h: rowH };
      tr.x += sw + gx;
      return b;
    };
    DK.strip = (label, f, oo) => {
      oo = oo || {};
      const b = oo.box || DK.slot(label, oo);
      const el = D.mk("div", "dk-paper dk-black", layer, { left: b.x, top: b.y, width: b.w, height: b.h, background: oo.kind === "carbon" ? C.tint : C.paper, borderRadius: "4px", boxShadow: SH(4, 5), fontSize: 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 4 }, mixHTML(label, "black"));
      const H = Object.assign(local(env, D.handle(S, el, b, { hidden: true }), b), { label });
      if (oo.from) {
        const src = oo.from, dur = oo.dur || 10, k = Math.min(b.w / src.box.w, b.h / src.box.h);
        moveC(S, src, f - dur, f - 1, { x: b.x + b.w / 2, y: b.y + b.h / 2 }, k, "power2.inOut");
        S.set(src.el, f, { autoAlpha: 0 });
        H.in(f, "cut");
        S.set(el, f, { scale: 1.06 }); S.to(el, f, f + 3, { scale: 1 }, "power2.out");
      } else H.in(f, oo.how || "drop");
      return H;
    };
    DK.boxOf = (what) => {
      const m = { desk: box, work, top, label: labelBox, tab: tabBox, counter: counterBox };
      return m[what] ? wbox(env, m[what]) : wbox(env, box);
    };
    DK.toWorld = (px, py) => env.toW(px, py);
    DK.hatchAt = (hw, hh) => { hw = hw || 80; hh = hh || 240; return { x: x + w, y: Math.round(y + h / 2 - hh / 2), w: hw, h: hh }; };
    return DK;
  }

  /* S.blotter({x, y, w, h, label: "桌上", labelAt: "tl" | "tr" | "bl" | "br", labelX, labelSize: 44, tab, tabLater,
     counter: {n, text: "桌上 {n} 個 token", digits, size: 44, later} | n, counterAt: "br", work, top, model, hidden, z})
     — the model's desk: a pale-teal outlined blotter lying on the mat. (x, y, w, h) = the blotter in world px. */
  D.def("blotter", function (S, o) {
    o = Object.assign({ x: 120, y: 300, w: 1680, h: 580 }, o || {});
    return makeDesk(env0(S, o), o);
  });

  // ------------------------------------------------------------------ the hatch
  function makeHatch(env, o) {
    const S = env.S, x = o.x, y = o.y, w = o.w || 80, h = o.h || 240, vert = h >= w;
    const state = o.state || "shut", dashed = state === "dashed", line = o.onPaper ? C.ink : C.paper;   // onPaper: the dashed hatch in ink
    const g = D.mk("div", "dk-abs", env.parent, { left: 0, top: 0, width: 0, height: 0, zIndex: o.z || 12 });
    D.allow(g, "allow-overflow");
    const el = D.mk("div", "dk-abs", g, { left: x, top: y, width: w, height: h, zIndex: 2 });
    // its words (label, tab, tape, tags) lie above the desk's rim
    const gw = D.mk("div", "dk-abs", env.parent, { left: 0, top: 0, width: 0, height: 0, zIndex: o.wordsZ || 26 });
    D.allow(gw, "allow-overflow");
    const ins = 12, ow = w - 2 * ins, oh = h - 2 * ins;
    let hole, shutter;
    if (dashed) {
      D.mk("div", "dk-abs", el, { left: 0, top: 0, width: w, height: h, border: `4px dashed ${line}`, borderRadius: "10px" });
      hole = D.mk("div", "dk-abs", el, { left: ins, top: ins, width: ow, height: oh, overflow: "hidden" });
      shutter = D.mk("div", "dk-abs", hole, { left: 0, top: 0, width: ow, height: oh });
      const n = Math.max(2, Math.floor((vert ? oh : ow) / 34));
      for (let k = 0; k < n; k++) D.mk("i", "dk-abs", shutter, vert
        ? { left: 6, top: 14 + k * 34, width: ow - 12, height: 0, borderTop: `4px dashed ${line}` }
        : { left: 14 + k * 34, top: 6, width: 0, height: oh - 12, borderLeft: `4px dashed ${line}` });
    } else {
      D.mk("div", "dk-metal", el, { left: 0, top: 0, width: w, height: h, background: C.teal, borderRadius: "10px", boxShadow: SH(6, 8) });
      hole = D.mk("div", "dk-abs", el, { left: ins, top: ins, width: ow, height: oh, overflow: "hidden", background: C.shadow, border: `3px solid ${C.ink}`, borderRadius: "6px", zIndex: 2 });
      shutter = D.mk("div", "dk-abs", hole, { left: 0, top: 0, width: ow - 6, height: oh - 6, background: C.metal });
      const n = Math.floor(((vert ? oh : ow) - 6) / 22);
      for (let k = 0; k < n; k++) D.mk("i", "dk-abs", shutter, vert ? { left: 0, top: 9 + k * 22, width: ow - 6, height: 4, background: C.tealDk } : { left: 9 + k * 22, top: 0, width: 4, height: oh - 6, background: C.tealDk });
    }
    const slide = vert ? { y: oh } : { x: ow };
    if (state === "open" || o.open) S.init(shutter, slide);
    const box = { x, y, w, h }, cx = x + w / 2;
    const HT = Object.assign(local(env, D.handle(S, [g, gw], box, { hidden: o.hidden }), box), { group: g, words: gw, hatch: el, shutter, vertical: vert, state, env });
    // words round it: above (label, tape), below (tab, tag); each stacked away from the hatch
    let above = y - 12, below = y + h + 12;
    const placeAbove = (T, oo) => { const px = oo && oo.x != null ? oo.x : Math.round(cx - T.w / 2), py = oo && oo.y != null ? oo.y : Math.round(above - T.h); T.el.style.left = D.px(px); T.el.style.top = D.px(py); T.box = { x: px, y: py, w: T.w, h: T.h }; return py; };
    const placeBelow = (T, oo) => {
      let px = Math.round(cx - T.w / 2);
      if (env.tagRight != null) px = Math.min(px, env.tagRight - T.w);
      if (oo && oo.x != null) px = oo.x;
      const py = oo && oo.y != null ? oo.y : below;
      T.el.style.left = D.px(px); T.el.style.top = D.px(py); T.box = { x: px, y: py, w: T.w, h: T.h };
      return py;
    };
    if (o.label) {
      const T = D.tape(S, { text: o.label, size: o.labelSize || 48, face: "black", parent: gw, x: 0, y: 0, z: 4 });
      above = placeAbove(T) - 8;
      HT.labelH = local(env, T, T.box);
    }
    if (o.tab) {
      const T = D.chip(S, { text: o.tab, size: 40, face: "black", kind: "hollow", onPaper: o.onPaper, parent: gw, x: 0, y: 0, z: 4 });
      below = placeBelow(T) + T.h + 10;
      HT.tabH = local(env, T, T.box);
    }
    HT.open = (f, dur) => { dur = dur || 10; S.to(shutter, f - dur, f, slide, "power2.inOut"); return HT; };
    HT.shut = (f, dur) => { dur = dur || 10; S.to(shutter, f - dur, f, { x: 0, y: 0 }, "power2.inOut"); return HT; };
    HT.bump = (f) => { const v = vert ? { x: 7 } : { y: -7 }; S.to(el, f - 2, f, v, "power2.out"); S.to(el, f, f + 6, { x: 0, y: 0 }, "power2.inOut"); return HT; };
    HT.fillTab = (f) => {
      if (!HT.tabH) return HT;
      S.to(HT.tabH.el, f - 3, f, { backgroundColor: C.teal, color: C.ink, borderColor: C.ink }, "none");
      S.set(HT.tabH.el, f, { borderStyle: "solid", boxShadow: SH(4, 5) });
      return HT;
    };
    let tapeH = null;
    HT.tape = (text, f, oo) => {
      oo = oo || {};
      const T = D.tape(S, { text, size: oo.size || 44, face: "black", parent: gw, x: 0, y: 0, z: 5, hidden: true });
      if (env.tapeBelow) placeBelow(T, oo); else placeAbove(T, oo);
      if (tapeH) tapeH.out(f - 4, "lift", { dur: 4, dist: 30 });
      tapeH = local(env, T, T.box);
      tapeH.in(f, "print", { dur: 6 });
      HT.tapeH = tapeH;
      return tapeH;
    };
    HT.tag = (text, f, oo) => {
      oo = oo || {};
      const sz = oo.size || 40, tw = Math.round(D.tw(text, sz, "black") + sz * 0.9), th = Math.round(sz * 1.5);
      let tx = Math.round(cx), ty = env.tapeBelow ? y - 14 : below - 6, point = env.tapeBelow ? "down" : "up";
      if (!env.tapeBelow && env.tagRight != null && tx + tw / 2 > env.tagRight) tx = Math.round(env.tagRight - tw / 2);
      if (oo.x != null) tx = oo.x;
      if (oo.y != null) ty = oo.y;
      const T = D.tag(S, { text, size: sz, point: oo.point || point, x: tx, y: ty, parent: gw, z: 6, hidden: true });
      T.snap(f);
      return local(env, T, T.box);
    };
    /** where something stops against the shut hatch, coming from the desk side (or the far side) */
    HT.stopAt = (side) => vert ? { x: side === "far" ? x + w + 6 : x - 6, y: y + h / 2 } : { x: cx, y: side === "far" ? y - 6 : y + h + 6 };
    /** the crossing: a = the desk side, b = the far side, for a strip sw × sh */
    HT.path = (sw, sh) => vert
      ? { a: { x: x - 24 - sw / 2, y: y + h / 2 }, b: { x: x + w + 24 + sw / 2, y: y + h / 2 } }
      : { a: { x: cx, y: y + h + 24 + sh / 2 }, b: { x: cx, y: y - 24 - sh / 2 } };
    /* pass(H, f0, f1, {dir: "out" | "in", to, from, w: 220, amber: true}) — through the hatch. out: H shrinks toward
       the hatch, becomes a blank strip (no words: it was read on the desk) on the crossing, which passes and lands at
       `to` (centre, env px) on f1 with the amber edge (off 6 frames after landing; amber: false for none). in: a blank
       strip drops at `from`, passes back, and on the desk side turns into H, which grows to its own place (or `to`) by
       f1 (H should be made hidden). Returns the strip's handle (stamp on it, carry it on). */
    HT.pass = (H, f0, f1, oo) => {
      oo = oo || {};
      const dir = oo.dir || "out", parent = H.el.parentNode, span = (vert ? oh : ow) - 24;
      const asp = H.box.h / H.box.w;
      const sw = Math.round(Math.min(oo.w || 220, vert ? 9999 : span)), sh = Math.round(D.clamp(sw * asp, 90, vert ? span : 150));
      const P = blankStrip(S, parent, sw, sh, 30), pth = HT.path(sw, sh), A = pth.a, B = pth.b;
      const fa = f0 + Math.round((f1 - f0) * 0.35), fb = f0 + Math.round((f1 - f0) * 0.65), k0 = sw / H.box.w;
      if (dir === "out") {
        const to = oo.to || HT.landing || B;
        moveC(S, H, f0, fa, A, k0, "power2.in");
        S.set(H.el, fa, { autoAlpha: 0 });
        setC(S, P, fa, A, 1);
        moveC(S, P, fa, fb, B, 1, "none");
        moveC(S, P, fb, f1, to, 1, "power2.out");
        if (oo.amber !== false) { P.amber(fa); P.plain(f1 + (oo.amberHold || 6)); }
      } else {
        const from = oo.from || HT.landing || B, to = oo.to || baseC(H);
        S.init(H.el, { autoAlpha: 0 });
        setC(S, P, f0 - 4, { x: from.x, y: from.y - 30 }, 1);
        moveC(S, P, f0 - 4, f0, from, 1, "power2.in");
        moveC(S, P, f0, fa, B, 1, "power2.in");
        moveC(S, P, fa, fb, A, 1, "none");
        S.set(P.el, fb, { autoAlpha: 0 });
        setC(S, H, fb, A, k0);
        moveC(S, H, fb, f1, to, oo.scale || 1, "power3.out");
      }
      return P;
    };
    /** rise(H, f0, f1, {to}) — H comes up out of the hatch (from its middle, scaled to fit the opening) and grows to
        its own place (or `to`) by f1 (an early film S08 b19, an early film S13 b17) */
    HT.rise = (H, f0, f1, oo) => {
      oo = oo || {};
      const k = Math.min(1, (ow - 16) / H.box.w, (oh - 16) / H.box.h);
      setC(S, H, f0, { x: cx, y: y + h / 2 }, Math.max(0.2, k));
      moveC(S, H, f0, f1, oo.to || baseC(H), oo.scale || 1, "power3.out");
      return HT;
    };
    HT.boxOf = () => wbox(env, box);
    return HT;
  }

  /* S.hatch({x, y, w: 80, h: 240, state: "shut" | "open" | "dashed", open, label, labelSize: 48, tab, onPaper, hidden, z}) —
     the hatch: a sliding shutter in a pale-teal metal frame (or, "dashed", the not-yet-explained outline: paper
     dashes for the mat; onPaper: true draws them and the hollow tab in ink, for a hatch drawn on a card). (x, y) =
     top-left in world px. Tall (h ≥ w): the shutter slides down, slips cross left → right; wide: it slides right. */
  D.def("hatch", function (S, o) { return makeHatch(env0(S, o), o); });

  // ------------------------------------------------------------------ the model box with a two-line plate
  function plate2(parent, name, sub, ns, ss, face, z) {
    const pad = Math.round(ns * 0.4), gap = 8;
    const pw = Math.round(Math.max(mixW(name, ns, face), sub ? mixW(sub, ss, "black") : 0) + 2 * pad);
    const ph = Math.round(2 * pad + ns + (sub ? gap + ss : 0));
    const el = D.mk("div", "dk-plate", parent, { left: 0, top: 0, width: pw, height: ph, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: gap + "px", zIndex: z || 2 },
      `<div style="font-size:${ns}px;line-height:1;white-space:nowrap">${mixHTML(name, face)}</div>` + (sub ? `<div style="font-size:${ss}px;line-height:1;white-space:nowrap">${mixHTML(sub, "black")}</div>` : ""));
    return { el, w: pw, h: ph };
  }
  /* S.modelBox2({x, y, w: 520, h: 300, name: "模型名稱", sub: "公開模型，本機", size: 44, subSize: 40, face: "black",
     dial: false, bay: false, margin: 28, z, hidden}) — the kit's S.modelBox (body unchanged) with its plate in two
     lines (Latin in JetBrains Mono), widened to fit; the box widens to hold it. dial: true keeps the top-right corner
     clear for S.dial (dialAt()) under the padlock; bay: true adds a sliding lid over blank hatched number tiles under
     the plate (lid.open / slit / shut, ripple). lock(f, {name, sub} | {label}) is the kit's padlock (plate swap kept two
     lines). */
  D.def("modelBox2", function (S, o) {
    o = o || {};
    const ns = o.size || 44, ss = o.subSize || 40, face = o.face || "black", m = o.margin == null ? 28 : o.margin;
    const name = o.name || "模型名稱", sub = o.sub === undefined ? "公開模型，本機" : o.sub;
    const probe = plate2(null, name, sub, ns, ss, face);
    const side = o.dial || o.bay;
    const w = Math.max(o.w || 520, probe.w + 2 * m + (o.dial ? 150 : 0)), h = Math.max(o.h || 300, probe.h + 2 * m + (o.bay ? 150 : 0));
    const M = D.modelBox(S, Object.assign({}, o, { w, h, label: name }));
    const put = (P) => { const px = side ? m : Math.round((w - P.w) / 2) - 2, py = side ? m : Math.round((h - P.h) / 2) - 2; P.el.style.left = D.px(px); P.el.style.top = D.px(py); return { x: px, y: py }; };
    M.plate.remove();
    const P0 = plate2(M.el, name, sub, ns, ss, face, 2), pxy = put(P0);
    M.plate = P0.el; M.w = w; M.h = h; M.plateBox = { x: o.x + pxy.x, y: o.y + pxy.y, w: P0.w, h: P0.h };
    const kitLock = M.lock;
    M.lock = (f, oo) => {
      oo = oo || {};
      const L = kitLock(f, {});
      if (oo.name || oo.label || oo.sub) {
        const P = plate2(M.el, oo.name || oo.label, oo.label && !oo.name ? null : oo.sub === undefined ? sub : oo.sub, ns, ss, face, 2);
        put(P); S.init(P.el, { autoAlpha: 0 }); S.set(M.plate, f, { autoAlpha: 0 }); S.set(P.el, f, { autoAlpha: 1 }); M.plate = P.el;
      }
      return L;
    };
    /** where S.dial goes (in the box: pass the result to S.dial), under the kit padlock's body */
    M.dialAt = (r) => ({ x: w - 70, y: 40, r: r || 54, parent: M.el, z: 4, marks: [] });
    if (o.bay) {
      const bx = m, by = m + probe.h + 20, bw = w - 2 * m, bh = h - by - m;
      const bay = D.mk("div", "dk-abs", M.el, { left: bx, top: by, width: bw, height: bh, overflow: "hidden", background: DEEP, border: `3px solid ${C.ink}`, borderRadius: "8px", zIndex: 3 });
      const ts = 44, gp = 10, cols = Math.floor((bw - 6 - gp) / (ts + gp)), rws = Math.floor((bh - 6 - gp) / (ts + gp));
      const ox = Math.round((bw - 6 - cols * (ts + gp) + gp) / 2), oy = Math.round((bh - 6 - rws * (ts + gp) + gp) / 2), tiles = [];
      for (let r = 0; r < rws; r++) for (let c = 0; c < cols; c++) tiles.push(D.mk("i", "dk-abs", bay, { left: ox + c * (ts + gp), top: oy + r * (ts + gp), width: ts, height: ts, background: C.ink, border: `2px solid rgba(255, 246, 224, 0.45)`, borderRadius: "5px", backgroundImage: "repeating-linear-gradient(45deg, rgba(255, 246, 224, 0.42) 0 3px, transparent 3px 10px)" }));
      const lid = D.mk("div", "dk-metal", bay, { left: -3, top: -3, width: bw, height: bh, background: C.metal, boxShadow: "none", borderRadius: "8px", zIndex: 2 });
      D.mk("i", "dk-abs", lid, { left: 26, top: Math.round(bh / 2) - 40, width: 20, height: 80, background: C.ink, borderRadius: "8px" });
      if (o.lidOpen) S.init(lid, { x: bw });
      M.tiles = tiles;
      M.bayBox = { x: o.x + bx, y: o.y + by, w: bw, h: bh };
      M.lid = {
        el: lid,
        open: (f, dur) => { S.to(lid, f - (dur || 10), f, { x: bw }, "power2.inOut"); return M.lid; },
        slit: (f, gap, dur) => { S.to(lid, f - (dur || 10), f, { x: gap || 60 }, "power2.inOut"); return M.lid; },
        shut: (f, dur) => { S.to(lid, f - (dur || 10), f, { x: 0 }, "power2.inOut"); return M.lid; },
      };
      /** ripple(f0, f1, {seed, cols}) — a run of small nudges across the tiles (only the first `cols` columns: the slit) */
      M.ripple = (f0, f1, oo) => {
        oo = oo || {};
        const rnd = D.rng(oo.seed || 11), pick = tiles.filter((t, i) => oo.cols == null || i % cols < oo.cols);
        pick.forEach((t, i) => { const fk = Math.round(f0 + ((f1 - f0) * (i + rnd() * 0.8)) / pick.length); S.to(t, fk - 2, fk, { y: -6 }, "power2.out"); S.to(t, fk, fk + 4, { y: 0 }, "power2.inOut"); });
        return M;
      };
    }
    return M;
  });

  /* S.boxDrawer(box, {cards: ["model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"], side: "bottom" |
     "right" | "left", size: 40, open: false}) — a tray that slides out of a model box like a drawer (no hinge),
     holding file cards (mono 40). It sits under the box's edge, outside the box (the box is not changed). open(f),
     shut(f) (it is gone once shut), cardBox(i) (world box of card i when open), .cards (handles), .w .h */
  D.def("boxDrawer", function (S, box, o) {
    o = o || {};
    const side = o.side || "bottom", cs = o.size || 40;
    const cards = o.cards || ["model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"];
    const cw = Math.round(Math.max(...cards.map((t) => mixW(t, cs, "bold"))) + cs * 0.8), ch = Math.round(cs * 1.45), gp = 12;
    const tw = cw + 48, th = cards.length * (ch + gp) - gp + 48;
    const b = box.box, parent = box.el.parentNode, z = (parseInt(box.el.style.zIndex, 10) || 18) - 1;
    const cl = side === "right" ? { left: b.x + b.w - 6, top: Math.round(b.y + (b.h - th) / 2) } : side === "left" ? { left: b.x - tw - 18, top: Math.round(b.y + (b.h - th) / 2) } : { left: Math.round(b.x + (b.w - tw) / 2), top: b.y + b.h - 6 };
    const clip = D.mk("div", "dk-abs", parent, { left: cl.left, top: cl.top, width: tw + 24, height: th + 24, overflow: "hidden", zIndex: z });
    const tray = D.mk("div", "dk-metal dark", clip, { left: side === "left" ? 18 : 0, top: 0, width: tw, height: th });
    D.mk("i", "dk-abs", tray, { left: 12, top: 12, width: tw - 30, height: th - 30, background: DEEP, border: `3px solid ${C.ink}`, borderRadius: "8px" });
    const start = side === "right" ? { x: -tw - 30 } : side === "left" ? { x: tw + 30 } : { y: -th - 30 };
    const hs = cards.map((t, i) => {
      const bx = 24 - 3, by = 24 - 3 + i * (ch + gp);
      const e = D.mk("div", "dk-paper", tray, { left: bx, top: by, width: cw, height: ch, borderRadius: "4px", boxShadow: SH(4, 5), zIndex: 2 });
      D.mk("div", "dk-txt", e, { left: Math.round(cs * 0.4) - 3, top: Math.round((ch - 6 - cs) / 2), fontSize: cs }, mixHTML(t, "bold"));
      return D.handle(S, e, { x: cl.left + (side === "left" ? 18 : 0) + bx + 3, y: cl.top + by + 3, w: cw, h: ch });
    });
    S.init(clip, { autoAlpha: o.open ? 1 : 0 });
    if (!o.open) S.init(tray, start);
    const H = Object.assign(D.handle(S, clip, { x: cl.left, y: cl.top, w: tw, h: th }), { cards: hs, tray, w: tw, h: th });
    H.open = (f, dur) => { dur = dur || 10; S.set(clip, f - dur, { autoAlpha: 1 }); S.to(tray, f - dur, f, { x: 0, y: 0 }, "power3.out"); return H; };
    H.shut = (f, dur) => { dur = dur || 8; S.to(tray, f - dur, f, start, "power2.in"); S.set(clip, f, { autoAlpha: 0 }); return H; };
    H.cardBox = (i) => hs[i].box;
    return H;
  });

  /* S.nextBox({x, y, w: 520, h: 300, label: "下一版", size: 60, hidden}) — the next version that does not exist yet: the
     model box's outline, panel, screws and plate all dashed, no fill (label: "" = no plate at all). anchor("left" | "right" | "top" | "bottom") →
     the world point where a dashed arrow ends. */
  D.def("nextBox", function (S, o) {
    o = o || {};
    const w = o.w || 520, h = o.h || 300, sz = o.size || 60, label = o.label == null ? "下一版" : o.label === false ? "" : String(o.label);   // "" or false = no plate
    const el = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: h, border: `4px dashed ${C.paper}`, borderRadius: "14px", zIndex: o.z || 18 });
    D.mk("i", "dk-abs", el, { left: 14, top: 14, width: w - 36, height: h - 36, border: `3px dashed ${C.paper}`, borderRadius: "8px" });
    [[24, 24], [w - 50, 24], [24, h - 50], [w - 50, h - 50]].forEach(([x, y]) => D.mk("i", "dk-abs", el, { left: x, top: y, width: 18, height: 18, border: `3px dashed ${C.paper}`, borderRadius: "50%" }));
    const pw = Math.round(D.tw(label, sz, "black") + sz * 1.1), ph = Math.round(sz * 1.6);
    if (label) D.mk("div", "dk-abs dk-black", el, { left: Math.round((w - pw) / 2) - 4, top: Math.round((h - ph) / 2) - 4, width: pw, height: ph, border: `3px dashed ${C.paper}`, borderRadius: "10px", color: C.paper, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap" }, D.esc(label));
    const H = Object.assign(D.handle(S, el, { x: o.x, y: o.y, w, h }, { hidden: o.hidden }), { w, h });
    H.anchor = (sd) => sd === "right" ? { x: o.x + w + 10, y: o.y + h / 2 } : sd === "top" ? { x: o.x + w / 2, y: o.y - 10 } : sd === "bottom" ? { x: o.x + w / 2, y: o.y + h + 10 } : { x: o.x - 10, y: o.y + h / 2 };
    return H;
  });

  /* S.notebook({x, y, w: 300, h: 220, label: "記憶", size: 52, dashed: true, hidden}) — a notebook lying on the desk,
     rings down its left edge; dashed (no fill, paper lines) for a product's memory we cannot see. slide(f0, f1, {x, y,
     scale}) — it slides so its top-left is at world (x, y) (into the front of a chat's text). */
  D.def("notebook", function (S, o) {
    o = o || {};
    const w = o.w || 300, h = o.h || 220, sz = o.size || 52, dsh = o.dashed !== false, col = dsh ? C.paper : C.ink;
    const el = D.mk("div", dsh ? "dk-abs" : "dk-paper", S.parent(o), Object.assign({ left: o.x, top: o.y, width: w, height: h, borderRadius: "6px 14px 14px 6px", zIndex: o.z || 22 }, dsh ? { border: `4px dashed ${C.paper}` } : {}));
    const n = Math.floor((h - 30) / 38);
    for (let k = 0; k < n; k++) D.mk("i", "dk-abs", el, { left: -16, top: 22 + k * 38, width: 30, height: 18, border: `3px ${dsh ? "dashed" : "solid"} ${col}`, borderRadius: "9px", background: dsh ? "transparent" : C.metal });
    const lw = D.tw(o.label || "記憶", sz, "black");
    D.mk("div", "dk-txt dk-black", el, { left: Math.round((w - lw) / 2), top: Math.round((h - sz) / 2) - 4, fontSize: sz, color: col }, D.esc(o.label || "記憶"));
    const H = Object.assign(D.handle(S, el, { x: o.x, y: o.y, w, h }, { hidden: o.hidden }), { w, h });
    H.slide = (f0, f1, t) => { S.to(el, f0, f1, { x: t.x - o.x, y: t.y - o.y, scale: t.scale || 1 }, "power2.inOut"); return H; };
    return H;
  });

  // ------------------------------------------------------------------ the duty room (a film geometry, room px)
  const R0 = {
    desk: { x: 40, y: 110, w: 960, h: 770 }, box: { x: 40, y: 116, w: 416, h: 184 },
    work: { x: 64, y: 320, w: 920, h: 466 }, top: { x: 476, y: 124, w: 510, h: 176 },
    hatch: { x: 1000, y: 380, w: 80, h: 240 }, prog: { x: 1080, y: 110, w: 800, h: 770 },
    stamp: { x: 1104, y: 392, w: 356, h: 228 }, land: { x: 1238, y: 520 }, park: { x: 1370, y: 406, s: 76 },
    cabinet: { x: 1166, y: 222, w: 344, h: 150 }, drawer: { x: 1526, y: 222, w: 336, h: 150 },
    outbox: { x: 1480, y: 392, w: 376, h: 248 }, logbook: { x: 1140, y: 664, w: 716, h: 212 },
    shelf: { x: 1266, y: 150, w: 596, h: 230 },   // clear of the 程式 plate (x 1101–1250), also with P1 lifted
  };
  const OUTBOX = "寄件匣", OUTNOTE = "實驗用，不會真的送出", SHELF = "模擬的搜尋：只有 6 頁本機資料，不上網";

  /** a station: an element in the room body with a local handle; drop by default */
  function station(env, b, hidden, z) {
    const el = D.mk("div", "dk-abs", env.parent, { left: b.x, top: b.y, width: b.w, height: b.h, zIndex: z || 11 });
    const H = Object.assign(local(env, D.handle(env.S, el, b, { hidden }), b), { box: b });
    H.move = (f0, f1, t) => { env.S.init(el, { transformOrigin: "0 0" }); env.S.to(el, f0, f1, { x: (t.x == null ? b.x : t.x) - b.x, y: (t.y == null ? b.y : t.y) - b.y, scale: t.scale || 1 }, "power2.inOut"); return H; };
    return H;
  }
  /** a top-view drawer front on a station body that slides out of its top edge (open/shut); returns {open, shut, box} */
  function topDrawer(S, el, body, dx, dw, inner) {
    const d = D.mk("div", "dk-abs", el, { left: dx, top: 6, width: dw, height: 100, background: DEEP, border: `3px solid ${C.ink}`, borderRadius: "8px", zIndex: 1, overflow: "hidden" });
    inner(d);
    S.init(d, { autoAlpha: 0 });
    D.mk("i", "dk-abs", body, { left: dx - 3, top: 6, width: dw, height: 30, border: `3px solid ${C.ink}`, borderRadius: "6px", background: "rgba(22, 22, 22, 0.08)" });
    D.mk("i", "dk-abs", body, { left: dx - 3 + dw / 2 - 30, top: 15, width: 60, height: 12, background: C.ink, borderRadius: "6px" });
    return {
      drawerEl: d,
      open: (f, dur) => { dur = dur || 10; S.set(d, f - dur, { autoAlpha: 1 }); S.to(d, f - dur, f, { y: -90 }, "power3.out"); },
      shut: (f, dur) => { dur = dur || 8; S.to(d, f - dur, f, { y: 0 }, "power2.in"); S.set(d, f, { autoAlpha: 0 }); },
    };
  }

  /* S.dutyRoom({x: 0, y: 0, scale: 1, view: "full" | "mini", hatch: "shut" | "open" | "dashed", program: "solid" |
     "dashed" | false, stations: true | ["cabinet", "drawer", "outbox"], logbook, shelf, cards, counter, tab, label,
     name, sub, hidden, z}) — a film duty room seen from above: the desk (left), the model box on its top-left
     corner with its printer mouth on the right side, the hatch in the desk's right edge, the program side (right) with
     its plate 程式, the stamp station right of the hatch, the stations, the outbox, the logbook. (x, y) = where room
     px (0, 0) lands in the world; at scale 1 and (0, 0) room px are world px. */
  D.def("dutyRoom", function (S, o) {
    o = o || {};
    const mini = o.view === "mini", s0 = o.scale || (mini ? 0.36 : 1);
    const L = (base) => (mini ? Math.max(base, Math.ceil(40 / s0) + 1) : base);
    const st = { x: o.x || 0, y: o.y || 0, s: s0 };
    const wrap = D.mk("div", "dk-abs", S.parent(o), { left: 0, top: 0, width: 0, height: 0, zIndex: o.z || 12 });
    D.allow(wrap, "allow-overflow");
    const body = D.mk("div", "dk-abs", wrap, { left: 0, top: 0, width: 0, height: 0 });
    S.init(body, { transformOrigin: "0 0", x: st.x, y: st.y, scale: st.s });
    const env = { S, parent: body, s: () => st.s, toW: (x, y) => ({ x: st.x + x * st.s, y: st.y + y * st.s }), tapeBelow: false, tagRight: mini ? null : R0.logbook.x - 10 };
    const want = (k, def) => (o[k] === undefined ? def : o[k]);
    const stationsOn = o.stations === true ? ["cabinet", "drawer", "outbox"] : Array.isArray(o.stations) ? o.stations : [];

    // ---- program side: dashed outline or the metal counter, plate 程式, the stamp station on it
    const P = R0.prog, progState = o.program === false ? "none" : o.program === "dashed" ? "dashed" : "solid";
    const pg = D.mk("div", "dk-abs", body, { left: 0, top: 0, width: 0, height: 0, zIndex: 10 });
    const outline = D.mk("div", "dk-abs", pg, { left: P.x, top: P.y, width: P.w, height: P.h, border: `4px dashed ${C.paper}`, borderRadius: "18px" });
    const pbody = D.mk("div", "dk-metal", pg, { left: P.x, top: P.y, width: P.w, height: P.h, background: C.teal, borderRadius: "18px", zIndex: 1 });
    const ptop = D.mk("i", "dk-abs", pbody, { left: 11, top: 11, width: P.w - 28, height: P.h - 28, background: DARK, border: `3px solid ${C.ink}`, borderRadius: "12px" });
    const pplate = plateEl(pbody, o.plate || "程式", L(48), 21, 15, 4);
    const SS = R0.stamp;
    if (!mini) {
      const se = D.mk("div", "dk-metal", pbody, { left: SS.x - P.x - 3, top: SS.y - P.y - 3, width: SS.w, height: SS.h, background: C.metal, borderRadius: "12px", boxShadow: SH(6, 7), zIndex: 2 });
      D.mk("i", "dk-abs", se, { left: 14, top: 42, width: 236, height: 166, border: `3px dashed ${C.ink}`, borderRadius: "8px" });
    }
    if (progState !== "dashed") S.init(outline, { autoAlpha: 0 });
    if (progState !== "solid") S.init(pbody, { autoAlpha: 0 });
    const progH = local(env, D.handle(S, pbody, P), P);

    // ---- the hatch
    const hatch = makeHatch(env, Object.assign({}, R0.hatch, { state: o.hatch || (mini ? "open" : "shut"), z: 12 }));
    hatch.landing = R0.land;

    // ---- the desk
    const desk = makeDesk(env, Object.assign({}, R0.desk, {
      label: o.label || "桌上", labelAt: "bl", labelSize: L(44), tab: mini ? null : o.tab, tabLater: o.tabLater,
      counter: mini ? null : o.counter == null ? null : typeof o.counter === "object" ? o.counter : { n: o.counter, later: !!o.counterLater },
      work: R0.work, top: R0.top, model: R0.box, z: 14,
    }));

    // ---- the model box at the desk's top-left corner (two-line plate; blank plate in the mini view), printer mouth
    const B = R0.box;
    const model = mini
      ? D.modelBox(S, { parent: body, x: B.x, y: B.y, w: B.w, h: B.h, label: " ", z: 18 })
      : D.modelBox2(S, { parent: body, x: B.x, y: B.y, w: B.w, h: B.h, name: o.name || "模型名稱", sub: o.sub === undefined ? "（公開模型，本機）" : o.sub, margin: 12, z: 18 });
    const mw = model.w || B.w;
    if (mini) { model.plate.innerHTML = ""; model.plate.style.width = D.px(Math.round(B.w * 0.5)); model.plate.style.left = D.px(Math.round(B.w * 0.25)); }
    D.mk("i", "dk-abs", model.el, { left: mw - 14, top: Math.round(B.h * 0.3), width: 10, height: Math.round(B.h * 0.4), background: C.ink, borderRadius: "3px", zIndex: 3 });
    const mouth = { x: B.x + mw, y: B.y + Math.round(B.h / 2), h: Math.round(B.h * 0.4) };

    // ---- the self-moving stamp (nobody holds it), parked on the stamp station
    const PK = R0.park, block = D.mk("div", "dk-abs", body, { left: PK.x, top: PK.y, width: PK.s, height: PK.s, zIndex: 20 },
      `<svg width="${PK.s + 8}" height="${PK.s + 9}" viewBox="0 0 ${PK.s + 8} ${PK.s + 9}" style="overflow:visible"><rect x="8" y="9" width="${PK.s}" height="${PK.s}" rx="14" fill="${C.shadow}"/><rect x="0" y="0" width="${PK.s}" height="${PK.s}" rx="14" fill="${C.teal}" stroke="${C.ink}" stroke-width="4"/><rect x="12" y="12" width="${PK.s - 24}" height="${PK.s - 24}" rx="8" fill="${C.metal}" stroke="${C.ink}" stroke-width="3"/><circle cx="${PK.s / 2}" cy="${PK.s / 2}" r="${PK.s * 0.18}" fill="${C.ink}"/></svg>`);
    S.init(block, { transformOrigin: "50% 50%" });
    if (mini || progState !== "solid") S.init(block, { autoAlpha: 0 });

    // ---- stations (full view only); each is hidden unless asked for
    const stations = {};
    if (!mini) {
      // record cabinet `search_events`: metal, its drawer of index cards slides up out of the top edge
      {
        const b = R0.cabinet, H = station(env, b, !stationsOn.includes("cabinet"));
        const bodyEl = D.mk("div", "dk-metal", H.el, { left: 0, top: 0, width: b.w, height: b.h, background: C.metal, zIndex: 2 });
        const dw = 150, dx = b.w - dw - 16;
        const dr = topDrawer(S, H.el, bodyEl, dx, dw, (d) => { for (let k = 0; k < 4; k++) D.mk("i", "dk-abs", d, { left: 10, top: 10 + k * 20, width: dw - 26, height: 8, background: C.paper, borderRadius: "2px" }); });
        const pe = plateEl(bodyEl, o.cabinetLabel || "search_events", 40, 0, 50, 3, "bold", 0.6);
        pe.el.style.left = D.px(Math.round((b.w - pe.w) / 2) - 3);
        Object.assign(H, dr, { drawerBox: { x: b.x + dx, y: b.y - 84, w: dw, h: 100 } });
        stations.cabinet = H;
      }
      // photo drawer `get_snapshot`: dark metal, its shallow drawer (an empty print outline in it) slides up
      {
        const b = R0.drawer, H = station(env, b, !stationsOn.includes("drawer"));
        const bodyEl = D.mk("div", "dk-metal dark", H.el, { left: 0, top: 0, width: b.w, height: b.h, zIndex: 2 });
        const dw = 170, dx = b.w - dw - 16;
        const dr = topDrawer(S, H.el, bodyEl, dx, dw, (d) => { D.mk("i", "dk-abs", d, { left: 18, top: 10, width: dw - 42, height: 72, border: `3px dashed ${C.paper}`, borderRadius: "4px" }); });
        const pe = plateEl(bodyEl, o.drawerLabel || "get_snapshot", 40, 0, 50, 3, "bold", 0.6);
        pe.el.style.left = D.px(Math.round((b.w - pe.w) / 2) - 3);
        Object.assign(H, dr, { drawerBox: { x: b.x + dx, y: b.y - 84, w: dw, h: 100 } });
        stations.drawer = H;
      }
      // the drawers' take: an item (a strip) goes into the open drawer and is gone on f1
      ["cabinet", "drawer"].forEach((k) => {
        const H = stations[k];
        H.take = (it, f0, f1) => { const db = H.drawerBox; moveC(S, it, f0, f1 - 1, { x: db.x + db.w / 2, y: db.y + db.h / 2 }, curOf(it).s * 0.55, "power2.in"); S.set(it.el, f1, { autoAlpha: 0 }); return H; };
      });
      // the outbox 寄件匣: tape, count tile `0 則`, its note in two lines, a recess the cards drop into
      {
        const b = R0.outbox, H = station(env, b, !stationsOn.includes("outbox"));
        const bodyEl = D.mk("div", "dk-metal", H.el, { left: 0, top: 0, width: b.w, height: b.h, background: C.teal, zIndex: 2 });
        const T = D.tape(S, { text: o.outboxLabel || OUTBOX, size: 44, face: "black", parent: bodyEl, x: 8, y: 6, z: 3 });
        const nT = D.numTileEl(bodyEl, { text: String(o.outboxCount || 0), size: 44, x: 0, y: 8, w: 64, h: 58, z: 3 });
        const zw = D.tw("則", 44, "black");
        nT.el.style.left = D.px(b.w - 6 - 14 - zw - 10 - 64);
        D.mk("div", "dk-txt dk-black", bodyEl, { left: b.w - 6 - 14 - zw, top: 14, fontSize: 44 }, "則");
        const note = o.outboxNote || OUTNOTE, k = note.indexOf("，"), lines = k > 0 && D.tw(note, 40, "bold") > b.w - 40 ? [note.slice(0, k + 1), note.slice(k + 1)] : [note];
        lines.forEach((l, i) => D.mk("div", "dk-txt dk-bold", bodyEl, { left: 14, top: 84 + i * 46, fontSize: 40 }, D.esc(l)));
        const rec = { x: 10, y: 84 + lines.length * 46 + 4, w: b.w - 26, h: b.h - (84 + lines.length * 46 + 4) - 14 };
        const recess = D.mk("i", "dk-abs", bodyEl, { left: rec.x, top: rec.y, width: rec.w, height: rec.h, background: DEEP, border: `3px solid ${C.ink}`, borderRadius: "8px" });
        const cnt = textTrack(S, nT.el, String(o.outboxCount || 0));
        const cards = [];
        H.tapeH = T; H.recess = recess;
        /** count(n, f) — the count tile changes on f (a tap) */
        H.count = (n, f) => { cnt.at(f, String(n)); S.to(nT.el, f - 2, f, { scale: 1.14 }, "power2.out"); S.to(nT.el, f, f + 5, { scale: 1 }, "power2.inOut"); return H; };
        /** add(text, f) — a card (mono 40) is set down in the recess on f; the one before goes under it */
        H.add = (text, f) => {
          const cw = Math.round(mixW(text, 40, "bold") + 30), chh = Math.min(rec.h - 4, 56);
          const c = D.mk("div", "dk-paper", bodyEl, { left: rec.x + 8 + cards.length * 6, top: rec.y + Math.round((rec.h - chh) / 2), width: Math.min(cw, rec.w - 16), height: chh, borderRadius: "4px", boxShadow: SH(4, 5), zIndex: 4 + cards.length, fontSize: 40, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap" }, logHTML(text));
          const CH = D.handle(S, c, { x: b.x + rec.x, y: b.y + rec.y, w: cw, h: chh }, { hidden: true });
          CH.in(f, "oversize", { dur: 5, scale: 1.08 });   // set down in the recess (a drop would cross the note)
          if (cards.length) S.set(cards[cards.length - 1].el, f, { autoAlpha: 0 });
          cards.push(CH);
          return CH;
        };
        H.cards = cards;
        H.cardsBox = { x: b.x + rec.x, y: b.y + rec.y, w: rec.w, h: rec.h };
        stations.outbox = H;
      }
      // the search shelf: six page cards P1 … P6, its label on the front lip (two lines)
      {
        const b = R0.shelf, H = station(env, b, !o.shelf);
        const bodyEl = D.mk("div", "dk-metal", H.el, { left: 0, top: 0, width: b.w, height: b.h, background: C.teal, zIndex: 2 });
        D.mk("i", "dk-abs", bodyEl, { left: 8, top: 6, width: b.w - 22, height: 80, background: DARK, border: `3px solid ${C.ink}`, borderRadius: "6px" });
        const ids = o.pages || ["P1", "P2", "P3", "P4", "P5", "P6"], cw = 86, chh = 70, gap = Math.floor((b.w - 6 - 20 - ids.length * cw) / Math.max(1, ids.length - 1));
        H.cards = ids.map((id, i) => {
          const cx = 10 + i * (cw + gap), cy = 10;
          const c = D.mk("div", "dk-paper", H.el, { left: cx, top: cy, width: cw, height: chh, borderRadius: "4px", boxShadow: SH(4, 5), zIndex: 5 });
          D.mk("div", "dk-txt dk-mono", c, { left: 10, top: 10, fontSize: 44 }, D.esc(id));
          D.mk("i", "dk-abs", c, { left: 10, top: 58, width: cw - 26, height: 0, borderTop: `4px solid ${C.grey}` });
          const CH = D.handle(S, c, { x: b.x + cx, y: b.y + cy, w: cw, h: chh }, { hidden: !o.cards });
          CH.lift = (f) => { S.to(c, f - 4, f, { y: -12, scale: 1.1, boxShadow: SH(12, 14) }, "power2.out"); return CH; };
          CH.back = (f) => { S.to(c, f - 4, f, { y: 0, scale: 1, boxShadow: SH(4, 5) }, "power2.in"); return CH; };
          return CH;
        });
        const lab = o.shelfLabel || SHELF, k = lab.indexOf("：");
        const ll = D.tw(lab, 40, "bold") > b.w - 30 && k > 0 ? [lab.slice(0, k + 1), lab.slice(k + 1)] : [lab];
        ll.forEach((l, i) => D.mk("div", "dk-txt dk-bold", bodyEl, { left: 14, top: 94 + i * 50, fontSize: 40 }, D.esc(l)));
        H.deal = (f0, step) => { H.cards.forEach((c, i) => c.in(f0 + i * (step || 3), "drop")); return H; };
        stations.shelf = H;
      }
    }
    // the logbook 值班日誌: an open ledger (header in two lines on the left page, lines on the right page)
    {
      const b = R0.logbook, H = station(env, b, !(o.logbook || mini && o.logbook !== false), 11);
      const lp = mini ? 150 : 104, rows = o.logRows || 3, lh = 58;
      const left = D.mk("div", "dk-paper", H.el, { left: 0, top: 0, width: lp + 6, height: b.h, borderRadius: "8px 2px 2px 8px", zIndex: 2 });
      const right = D.mk("div", "dk-paper", H.el, { left: lp, top: 0, width: b.w - lp, height: b.h, borderRadius: "2px 8px 8px 2px", zIndex: 2 });
      D.mk("i", "dk-abs", H.el, { left: lp - 2, top: 6, width: 6, height: b.h - 12, background: C.ink, zIndex: 3 });
      for (let r = 0; r < rows; r++) D.mk("i", "dk-abs", right, { left: 14, top: 20 + r * lh + 50, width: b.w - lp - 36, height: 2, background: C.grey });
      if (!mini) ["值班", "日誌"].forEach((t, i) => D.mk("div", "dk-txt dk-black", left, { left: Math.round((lp + 6 - 6 - 80) / 2), top: 54 + i * 52, fontSize: 40 }, t));
      const lines = [], row0 = [], rowNow = [];
      let nl = 0;
      const rowY = (r) => 20 + r * lh;
      // the row for the next line; past `rows` the page moves up one line (the top line goes) just before f0
      const nextRow = (f0) => {
        if (nl >= rows) lines.forEach((ln, i) => {
          rowNow[i]--;
          if (rowNow[i] < 0) S.set(ln, f0 - 4, { autoAlpha: 0 });
          else S.to(ln, f0 - 6, f0 - 1, { y: (rowNow[i] - row0[i]) * lh }, "power2.inOut");
        });
        const r = Math.min(nl, rows - 1);
        row0.push(r); rowNow.push(r); nl++;
        return r;
      };
      /** write(text, f, {dur: 8}) — the logbook writes its own line (prints left → right, complete on f); past `rows`
          lines the page moves up one line */
      H.write = (text, f, oo) => {
        oo = oo || {};
        const r = nextRow(f - (oo.dur || 8));
        const ln = D.mk("div", "dk-txt", right, { left: 16, top: rowY(r), fontSize: 40, lineHeight: 1 }, logHTML(text));
        S.init(ln, { autoAlpha: 0 });
        S.set(ln, f - (oo.dur || 8), { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
        S.to(ln, f - (oo.dur || 8), f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
        lines.push(ln);
        return ln;
      };
      /** hollow(f, w) — a call that never happened: a dashed hollow line in the next row */
      H.hollow = (f, w) => {
        const r = nextRow(f - 3);
        const ln = D.mk("i", "dk-abs", right, { left: 14, top: rowY(r) - 4, width: w || 480, height: 48, border: `3px dashed ${C.ink}`, borderRadius: "6px" });
        S.init(ln, { autoAlpha: 0 }); S.set(ln, f - 3, { autoAlpha: 1, scale: 1.06 }); S.to(ln, f - 3, f, { scale: 1 }, "power2.out");
        lines.push(ln);
        return ln;
      };
      /** read(f0, f1) — each line tints in turn as a read head would pass it */
      H.read = (f0, f1) => { lines.forEach((ln, i) => { const fk = Math.round(f0 + ((f1 - f0) * i) / Math.max(1, lines.length)); S.to(ln, fk - 2, fk, { backgroundColor: C.tint }, "none"); S.to(ln, fk + 8, fk + 12, { backgroundColor: "rgba(207, 230, 216, 0)" }, "none"); }); return H; };
      /** plate(text, f) — a tape on its top edge (`我們寫的程式記的`) */
      H.plate = (text, f) => { const T = D.tape(S, { text, size: 40, face: "bold", parent: H.el, x: -40, y: -31, z: 6, hidden: true }); T.in(f, "drop"); H.plateH = T; return T; };
      H.lineBox = (r) => ({ x: b.x + lp + 16, y: b.y + rowY(r), w: b.w - lp - 32, h: 44 });
      stations.logbook = H;
    }

    // ---- the room handle
    const ALL = { x: 40, y: 110, w: 1840, h: 770 };
    const toWB = (bb) => wbox(env, bb);
    const R = Object.assign(D.handle(S, wrap, toWB(ALL), { hidden: o.hidden }), { body, env, desk, hatch, model, stations, program: progH, block, mouth, scale: st.s, view: mini ? "mini" : "full" });
    R.layer = desk.layer;
    R.logbook = stations.logbook;
    const baseIn = R.in;
    R.in = (f, how, oo) => {
      if (how === "oversize") { const bb = R.box; S.init(wrap, { transformOrigin: `${(bb.x + bb.w / 2).toFixed(1)}px ${(bb.y + bb.h / 2).toFixed(1)}px` }); }
      return baseIn(f, how, oo);
    };
    progH.firm = (f, how) => { progH.in(f, how || "right"); S.set(outline, f, { autoAlpha: 0 }); S.set(block, f, { autoAlpha: 1 }); return progH; };
    progH.light = (f) => { S.to(ptop, f - 4, f, { backgroundColor: C.tealDk }, "none"); return progH; };
    progH.dim = (f) => { S.to(ptop, f - 4, f, { backgroundColor: DARK }, "none"); return progH; };
    progH.plateEl = pplate.el;
    R.light = (side, f) => { (side === "program" ? progH : desk).light(f); return R; };
    R.dim = (side, f) => { (side === "program" ? progH : desk).dim(f); return R; };
    R.pass = (H, f0, f1, oo) => hatch.pass(H, f0, f1, oo);
    R.rise = (H, f0, f1, oo) => { hatch.rise(H, f0, f1, oo); return R; };
    /** carry(H, f0, f1, {x, y, scale, hide}) — an item's centre to (x, y) in room px (its scale as given) */
    R.carry = (H, f0, f1, t) => { moveC(S, H, f0, f1, { x: t.x, y: t.y }, t.scale == null ? curOf(H).s : t.scale, t.ease); if (t.hide) S.set(H.el, f1, { autoAlpha: 0 }); return R; };
    /* stamp("ok" | "refuse" | {text, color, tick}, f, {on: H, at: {x, y}, size: 52, shake}) — the stamp slides from its
       park over the slip (or the landing), presses on f and slides back; the impression (teal 檢查 ✓ / red 退件) hits
       on f + 2 inside H (it moves with it). Returns the impression's handle. */
    R.stamp = (kind, f, oo) => {
      oo = oo || {};
      const spec = typeof kind === "object" ? kind : kind === "refuse" ? { text: "退件", color: "red" } : { text: "檢查", color: "teal", tick: "after" };
      const sz = oo.size || 52;
      let parent = body, lx, ly, tgt, k = 1;
      if (oo.on) { const c = curOf(oo.on); tgt = { x: c.x, y: c.y }; k = c.s; parent = oo.on.el; lx = oo.on.box.w / 2 - 3; ly = oo.on.box.h / 2 - 3; }
      else { tgt = oo.at || R0.land; lx = tgt.x; ly = tgt.y; }
      const ST2 = D.stamp(S, { text: spec.text, x: lx, y: ly, size: Math.round(sz / k), color: spec.color, tick: !!spec.tick, parent, z: 40 });
      if (spec.tick === "after") { const sv = ST2.el.querySelector("svg"); ST2.el.appendChild(sv); sv.style.marginRight = "0"; sv.style.marginLeft = Math.round((sz / k) * 0.12) + "px"; }
      const dx = tgt.x - (PK.x + PK.s / 2), dy = tgt.y - (PK.y + PK.s / 2);
      S.to(block, f - 9, f - 3, { x: dx, y: dy }, "power2.inOut");
      S.to(block, f - 3, f, { scale: 0.84 }, "power2.in");
      S.to(block, f, f + 2, { scale: 1.06 }, "power2.out");
      S.to(block, f + 2, f + 9, { x: 0, y: 0, scale: 1 }, "power2.inOut");
      ST2.hit(f + 2, { shake: oo.shake });
      return ST2;
    };
    /** toShelf(f, {shelfIn: f + 22}) — the three stations lift out by the top edge, then the shelf slides in from the right
        (after they have gone: the two must not cross) */
    R.toShelf = (f, oo) => {
      oo = oo || {};
      ["cabinet", "drawer", "outbox"].forEach((k, i) => stations[k] && stations[k].out(f + 2 * i, "top"));
      stations.shelf.in(oo.shelfIn || f + 22, "right");
      return R;
    };
    R.newChat = (fOut, fIn, oo) => { const N = desk.newChat(fOut, fIn, oo); R.desk = N; R.layer = N.layer; return N; };
    R.move = (f0, f1, t) => {
      st.x = t.x == null ? st.x : t.x; st.y = t.y == null ? st.y : t.y; st.s = t.scale || st.s;
      S.to(body, f0, f1, { x: st.x, y: st.y, scale: st.s }, "power2.inOut");
      R.box = toWB(ALL); R.scale = st.s;
      return R;
    };
    R.toWorld = (x, y) => env.toW(x, y);
    R.boxOf = (what) => {
      const m = { desk: R0.desk, work: R0.work, top: R0.top, model: Object.assign({}, B, { w: mw }), hatch: R0.hatch, program: P, stamp: R0.stamp, cabinet: R0.cabinet, drawer: R0.drawer, outbox: R0.outbox, logbook: R0.logbook, shelf: R0.shelf, all: ALL };
      if (what === "landing") return env.toW(R0.land.x, R0.land.y);
      if (what === "mouth") return env.toW(mouth.x, mouth.y);
      return toWB(m[what] || ALL);
    };
    return R;
  });
  D.roomGeometry = R0;
})();
