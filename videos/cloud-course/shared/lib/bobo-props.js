/* bobo-props.js - BoboLine shared runtime, part 5: the recurring props of units 3-4 (TREATMENT.md "From unit 3").
   Opt in with props.use(G) in a group's build.py (shared/py/props.py): it adds <script src="assets/bobo/bobo-props.js">
   after bobo-terms.js. Same contract as the rest of the library: every visual is a pure function of scene-local frames;
   a method given one frame names the frame where the move is COMPLETE (it lands on the cued word); [f0, f1] runs across
   the span; hard hits are zero-frame sets; nothing fades up and nothing grows from scale 0 (arrivals come from an edge,
   by flip, by mask, by unfolding out of something, or from oversize).
   ASCII ONLY in this file: every on-screen string is a parameter from the caller (group font subsets are computed from
   the project's sources, so a new character here would change every group's fonts).
   Drawings: the station-picture language. Outlines are 3 px ink at the size the prop is created at (texture lines scale
   with the prop, clamped); flat fills from the palette (white, milk-tea, matcha; green / grey / red only as status); no
   shading, no perspective. Create a prop at the size it is seen at; the camera zoom scales it like everything else.
   Anchors: things that stand take x, y = the foot centre on their ground line (progSlip, crate, cbox, treadmill, runbox,
   bin, drawer, safe, laptop, rack, press, registry, chair, toolbox, blocks, lever, wall, lot, orderSlip); frames and
   sheets take x, y = top-left (machine, machineGrid, vmFrame, dirBoard, recipe, tableSheet, ctlDesk, cardRack,
   fileSheet, addrBar, shelf); handheld parts take x, y = centre (setCard, flapPlate, arrowPlate, equals, padlock, key,
   wrench, eraser, hand). Every prop handle has the library's in / out / to / set / show / hide / pulse (on its body)
   and the movers below (place, moveTo, hop, ride, follow, tilt, shake, pos, pt, zAt). */
(function () {
  "use strict";
  const B = window.Bobo;
  if (!B || !B.scene) throw new Error("bobo-props.js needs bobo-core.js first");
  const C = B.C, mk = B.mk, sv = B.sv, px = B.px, clamp01 = B.clamp01, lerp = B.lerp, EASE = B.EASE, ease = B.ease;
  const handle = B.handle, arrive = B.arrive, leave = B.leave;
  const reg = (name, fn) => { if (B[name] !== undefined) throw new Error("bobo-props: Bobo." + name + " already exists"); B._reg(name, fn); };
  const PR = (B.PROPS = { version: 1 });
  const A = (PR.art = {});

  // ---------------------------------------------------------------- styles (one sheet, injected once)
  const CSS = [
    ".bp-root { position: absolute; left: 0; top: 0; }",
    ".bp-part { position: absolute; }",
    ".bp-part > svg { position: absolute; left: 0; top: 0; overflow: visible; }",
    ".bp-flap { position: absolute; }",
    ".bp-flap > .half { position: absolute; left: 0; overflow: hidden; backface-visibility: hidden; }",
    ".bp-flap > .half > span { position: absolute; left: 0; text-align: center; white-space: nowrap; }",
    ".bp-flap > .hinge { position: absolute; left: 0; height: 2px; background: #111827; z-index: 400; }",
    ".bp-flap > .frame { position: absolute; left: 0; top: 0; border: 3px solid #111827; z-index: 401; }",
    ".bp-t { position: absolute; white-space: nowrap; line-height: 1; color: #111827; }",
    ".bp-t > span { display: inline-block; white-space: pre; }",
    ".bp-card { position: absolute; background: #FFFFFF; border: 3px solid #111827; overflow: hidden; backface-visibility: hidden; }",
    ".bp-btn { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 999px; border: 4px solid #111827; font-weight: 900; line-height: 1; letter-spacing: 0.06em; white-space: nowrap; }",
    ".bp-panel { position: absolute; background: #111827; border-radius: 22px; }",
  ].join("\n");
  if (!document.getElementById("bobo-props-css")) {
    const st = document.createElement("style");
    st.id = "bobo-props-css"; st.textContent = CSS;
    document.head.appendChild(st);
  }

  // ---------------------------------------------------------------- palette, strokes, text
  const PAL = { ink: C.ink, white: C.white, milk: C.milk, matcha: C.matcha, canvas: C.canvas, ink2: C.ink2, rule: C.rule, order: C.order, green: C.green, red: C.red, yellow: C.yellow };
  // grey = the stepped-back look of a dead machine: ink-2 line, rule fills (white becomes canvas)
  const GREY = { ink: C.ink2, white: C.canvas, milk: C.rule, matcha: C.rule, canvas: C.canvas, ink2: C.ink2, rule: C.rule, order: C.rule, green: C.rule, red: C.rule, yellow: C.rule };
  // lamp states: green = running, grey = stopped, red = failed, off = dark (not started)
  const LAMP = { green: C.green, run: C.green, grey: C.rule, stop: C.rule, red: C.red, fail: C.red, off: C.ink2, dark: C.ink2, yellow: C.yellow };
  PR.PAL = PAL; PR.GREY = GREY; PR.LAMP = LAMP;
  const LW = 3;
  const r2 = (v) => Math.round(v * 100) / 100;
  const sw = (k, n) => r2((n == null ? LW : n) / k); // n screen px as a stroke width in design units
  const tw = (k, n) => r2(Math.max(0.55 * n, Math.min(1.6 * n, n * k)) / k); // texture line: scales with the prop, clamped
  const ST = (k, c, n) => 'stroke="' + c + '" stroke-width="' + sw(k, n) + '" stroke-linejoin="round" stroke-linecap="round"';
  PR.sw = sw; PR.tw = tw; PR.ST = ST;
  const textW = (t, s, w, sp) => {
    if (B.textW) return B.textW(t, s, w, sp);
    const a = Array.from(String(t == null ? "" : t));
    return a.reduce((q, ch) => q + (ch.charCodeAt(0) < 128 ? 0.6 : 1), 0) * s + a.length * s * (sp || 0);
  };
  PR.textW = textW;
  const clampN = (v, a, b) => Math.max(a, Math.min(b, v));
  const lampOf = (c) => LAMP[c] || c;

  // a drawn part: a div at (x, y) holding an <svg> of fn(PAL) in viewBox vb, sized w x h; .grey(f) swaps in fn(GREY)
  function part(S, parent, q) {
    const el = mk("div", "bp-part", parent, { left: px(q.x || 0), top: px(q.y || 0), width: px(q.w), height: px(q.h) });
    if (q.z != null) el.style.zIndex = String(q.z);
    const make = (p) => { const s = sv("svg", { class: "bb-svg", width: q.w, height: q.h, viewBox: q.vb }, el); B.svgFrag(s, q.fn(p)); return s; };
    const P = { el, svg: make(PAL), q };
    P.grey = (f) => { if (P.gsvg) return P; const g = make(GREY); P.gsvg = g; S.init(g, { opacity: 0 }); S.set(g, f, { opacity: 1 }); S.set(P.svg, f, { opacity: 0 }); return P; };
    P.all = (sel) => Array.from(el.querySelectorAll(sel)); // both drawings (query at S.later time, after grey())
    return P;
  }
  PR.part = part;
  // text at (x, y) = its top-left (or centred on x with q.center); q.chars splits it into spans for typing
  function txt(parent, text, q) {
    const size = q.size, wt = q.weight || 900, ls = q.ls == null ? 0.02 : q.ls;
    const w = textW(text, size, wt, ls);
    const el = mk("div", "bp-t", parent, { left: px(q.center ? q.x - w / 2 : q.x), top: px(q.y - 0.04 * size), fontSize: px(size), fontWeight: String(wt), color: q.color || C.ink, letterSpacing: ls + "em" });
    if (q.z != null) el.style.zIndex = String(q.z);
    if (q.chars) el._chars = Array.from(String(text)).map((ch) => { const s = mk("span", "", el); s.textContent = ch; return s; });
    else el.textContent = text;
    el._w = w;
    return el;
  }
  PR.txt = txt;
  // GSAP warns on an empty target list (an empty table cell): set only lists that hold something
  const initSome = (S, els, v) => { if (els && els.length) S.init(els, v); };
  const setSome = (S, els, f, v) => { if (els && els.length) S.set(els, f, v); };
  const typeOn = (S, chars, f0, f1) => { chars.forEach((s, j) => { S.init(s, { opacity: 0 }); S.set(s, Math.round(lerp(f0, f1, chars.length > 1 ? j / (chars.length - 1) : 1)), { opacity: 1 }); }); };
  PR.typeOn = typeOn;
  // an ink sign plate with a coloured band (the library's plate), in a wrapper placed at (x, y): anchor "top" (x = centre,
  // y = top), "bottom" (x = centre, y = bottom), "left" (x, y = top-left)
  function signPlate(S, parent, text, size, band, q) {
    const wrap = mk("div", "bb-abs", parent, { left: px(q.x), top: px(q.y) });
    if (q.z != null) wrap.style.zIndex = String(q.z);
    const pl = B.plateEl(wrap, text, size, band || "order");
    pl.style.position = "relative";
    const w = textW(text, size, 900, 0.02) + Math.max(10, size * 0.24) + size * 0.42 + size * 0.5, h = size * 1.5;
    if (q.anchor !== "left") S.init(wrap, { xPercent: -50, yPercent: q.anchor === "bottom" ? -100 : 0 });
    wrap._w = w; wrap._h = h; wrap._plate = pl;
    return wrap;
  }
  PR.signPlate = signPlate;
  const greyPlate = (S, wrap, f) => { if (!wrap) return; S.set(wrap._plate, f, { backgroundColor: C.ink2 }); if (wrap._plate._band) S.set(wrap._plate._band, f, { backgroundColor: C.rule }); };

  // ---------------------------------------------------------------- a split-flap piece of any width
  // One board tile for a whole word: it flips like the board's tiles (the old top half falls, the new bottom half swings
  // down, back.out), the new face complete ON f. kinds: n (ink-2, white text) | hl (yellow, ink text: the board highlight)
  // | w (white, ink text, 3 px ink frame) | ink (ink, white text) | red (failure)
  const FK = { n: [C.ink2, C.white], hl: [C.yellow, C.ink], w: [C.white, C.ink], ink: [C.ink, C.white], red: [C.red, C.white], blank: [C.ink2, C.white] };
  function flapCell(S, parent, o) {
    const w = o.w, h = o.h, size = o.size, wt = o.weight || 900, rad = px(o.rad == null ? Math.round(h * 0.14) : o.rad);
    const el = mk("div", "bp-flap", parent, { left: px(o.x), top: px(o.y), width: px(w), height: px(h) });
    if (o.z != null) el.style.zIndex = String(o.z);
    const faces = [];
    const add = (text, kind) => {
      const cc = FK[kind] || FK.n, k = faces.length;
      const half = (top, zz) => {
        const d = mk("div", "half", el, { width: px(w), height: px(h / 2), top: top ? "0px" : px(h / 2), background: cc[0], zIndex: String(zz), borderRadius: top ? rad + " " + rad + " 0 0" : "0 0 " + rad + " " + rad });
        d.setAttribute("data-layout-ignore", ""); // clipped half glyphs, as the board's tiles
        const sp = mk("span", "", d, { width: px(w), height: px(h), lineHeight: px(h), fontSize: px(size), fontWeight: String(wt), top: top ? "0px" : px(-h / 2), color: cc[1], letterSpacing: "0.02em" });
        sp.textContent = text;
        return d;
      };
      const F = { top: half(true, 100 - k), bot: half(false, k + 1), text, kind };
      if (k > 0) { S.init([F.top, F.bot], { opacity: 0 }); S.init(F.bot, { rotationX: 90, transformOrigin: "50% 0%", transformPerspective: 520 }); }
      faces.push(F);
      return F;
    };
    add(o.text == null ? "" : String(o.text), o.kind || "n");
    // the hinge shows only at the two edges (a line across a whole word would read as a strike-through)
    const hw = Math.max(6, Math.min(16, w * 0.07));
    mk("i", "hinge", el, { top: px(h / 2 - 1.5), width: px(hw), height: "3px" });
    mk("i", "hinge", el, { top: px(h / 2 - 1.5), left: px(w - hw), width: px(hw), height: "3px" });
    let frame = null;
    if (o.frame || (o.frame !== false && o.kind === "w")) frame = mk("i", "frame", el, { width: px(w), height: px(h), borderRadius: rad });
    const H = { el, w, h, faces, frame };
    H.flip = (f, text, kind) => {
      const prev = faces[faces.length - 1], F = add(String(text), kind || prev.kind);
      const f0 = f - 6;
      S.set([F.top, F.bot], f0, { opacity: 1 });
      S.tween(prev.top, f0, f0 + 2.4, { rotationX: 0, transformOrigin: "50% 100%", transformPerspective: 520 }, { rotationX: -90 }, "power1.in");
      S.tween(F.bot, f0 + 2.4, f, { rotationX: 90, transformOrigin: "50% 0%", transformPerspective: 520 }, { rotationX: 0 }, "back.out(1.8)");
      S.set(prev.top, f0 + 2.6, { opacity: 0 });
      S.set(prev.bot, f + 0.2, { opacity: 0 });
      return H;
    };
    H.cut = (f, text, kind) => { const prev = faces[faces.length - 1], F = add(String(text), kind || prev.kind); S.init(F.bot, { rotationX: 0 }); S.set([F.top, F.bot], f, { opacity: 1 }); S.set([prev.top, prev.bot], f, { opacity: 0 }); return H; };
    return H;
  }
  // the width a flap cell needs for every text it will show
  const flapW = (texts, size, wt) => Math.max(size * 1.4, ...texts.map((t) => textW(String(t), size, wt || 900, 0.02))) + size * 0.8;
  PR.flapCell = flapCell; PR.flapW = flapW;

  // ---------------------------------------------------------------- the mover: props that travel, tip, fall and follow
  // State {x, y (the anchor in parent px), r (deg), s (scale), px, py (rotation/scale pivot relative to the anchor)}.
  // Segments run one after another (never overlapping, like camera moves); additive effects (bob, squash, shake) stack.
  function mover(S, roots, ax, ay, x0, y0) {
    roots.forEach((r) => { r.style.left = px(x0 - ax); r.style.top = px(y0 - ay); r.style.transformOrigin = "0px 0px"; r.setAttribute("data-layout-allow-orbit", ""); });
    const segs = [], adds = [], st0 = { x: x0, y: y0, r: 0, s: 1, px: 0, py: 0 };
    const M = { x0, y0, ax, ay, segs, adds, roots };
    M.seg = (g) => { segs.push(g); segs.sort((a, b) => a.f0 - b.f0); return M; };
    M.add = (fn) => { adds.push(fn); return M; };
    M.state = (f) => {
      let st = st0;
      for (const g of segs) {
        if (f < g.f0) break;
        const u = clamp01((f - g.f0) / Math.max(1e-6, g.f1 - g.f0));
        if (f <= g.f1) return g.fn(st, u, f);
        st = g.fn(st, 1, g.f1);
      }
      return st;
    };
    M.extra = (f) => {
      let x = 0, y = 0, r = 0, sx = 1, sy = 1;
      for (const a of adds) { const q = a(f); if (!q) continue; x += q.x || 0; y += q.y || 0; r += q.r || 0; sx *= q.sx == null ? 1 : q.sx; sy *= q.sy == null ? 1 : q.sy; }
      return { x, y, r, sx, sy };
    };
    S.later(() => {
      if (!segs.length && !adds.length) return;
      S.each((f) => {
        const s = M.state(f), e = M.extra(f), pvx = ax + s.px, pvy = ay + s.py;
        const t = "translate(" + (s.x - x0 + e.x + pvx).toFixed(2) + "px," + (s.y - y0 + e.y + pvy).toFixed(2) + "px) rotate(" + (s.r + e.r).toFixed(2) + "deg) scale(" + (s.s * e.sx).toFixed(4) + "," + (s.s * e.sy).toFixed(4) + ") translate(" + (-pvx).toFixed(2) + "px," + (-pvy).toFixed(2) + "px)";
        roots.forEach((r) => (r.style.transform = t));
      });
    });
    return M;
  }
  // the same picture with its pivot moved to p (relative to the anchor), so a new segment can turn about another point
  const repivot = (st, p) => {
    if (!p || (p[0] === st.px && p[1] === st.py)) return st;
    const a = (st.r * Math.PI) / 180, c = Math.cos(a) * st.s, sn = Math.sin(a) * st.s, dx = st.px - p[0], dy = st.py - p[1];
    return Object.assign({}, st, { x: st.x + dx - (c * dx - sn * dy), y: st.y + dy - (sn * dx + c * dy), px: p[0], py: p[1] });
  };
  const squash = (f1, a, d) => (f) => { const u = (f - f1) / (d || 8); if (u < 0 || u > 1) return null; const v = Math.sin(Math.PI * u) * a * (1 - u * 0.5); return { sx: 1 + v, sy: 1 - v }; };
  PR.mover = mover;
  function moves(S, H, M) {
    const pick = (st, q) => Object.assign({}, st, q.x == null ? {} : { x: q.x }, q.y == null ? {} : { y: q.y }, q.r == null ? {} : { r: q.r }, q.s == null ? {} : { s: q.s });
    // place(f, {x, y, r, s, piv}): a cut to that state ON f
    H.place = (f, q) => { M.seg({ f0: f - 0.02, f1: f - 0.01, fn: (st) => pick(repivot(st, q.piv), q) }); return H; };
    // moveTo(f0, f1, {x, y, r, s, piv}, {ease: "inOut2", arc: px of lift at mid-flight, land: squash amount})
    H.moveTo = (f0, f1, q, o) => {
      o = o || {};
      const e = ease(o.ease || "inOut2"), arc = o.arc || 0, piv = q.piv || o.piv;
      M.seg({ f0, f1, fn: (st, u) => {
        const a = repivot(st, piv), v = e(u);
        return { x: lerp(a.x, q.x == null ? a.x : q.x, v), y: lerp(a.y, q.y == null ? a.y : q.y, v) - arc * 4 * u * (1 - u), r: lerp(a.r, q.r == null ? a.r : q.r, v), s: lerp(a.s, q.s == null ? a.s : q.s, v), px: a.px, py: a.py };
      } });
      if (o.land) M.add(squash(f1, o.land));
      return H;
    };
    // hop(f0, f1, {x, y}, {peak: 60}): an arc with a squash on landing (ON f1)
    H.hop = (f0, f1, q, o) => H.moveTo(f0, f1, q, Object.assign({ ease: "inOut2", arc: (o && o.peak) || 60, land: 0.12 }, o));
    // ride(f0, f1, line, s0, s1, {ease: "trap", dy}): travel along a library line (stands on its top edge by default)
    H.ride = (f0, f1, line, s0, s1, o) => {
      o = o || {};
      const e = ease(o.ease || "trap"), dy = o.dy == null ? -(line.w || 24) / 2 : o.dy, dx = o.dx || 0;
      M.seg({ f0, f1, fn: (st, u) => { const p = line.at(lerp(s0, s1, e(u))); return Object.assign({}, st, { x: p.x + dx, y: p.y + dy }); } });
      return H;
    };
    // follow(f0, f1, target, {dx, dy}): stay with another handle (anything with pos(f), e.g. Dan (the order slip) or a hand)
    H.follow = (f0, f1, target, o) => {
      o = o || {};
      M.seg({ f0, f1, fn: (st, u, f) => { const p = target.pos(f); return Object.assign({}, st, { x: p.x + (o.dx || 0), y: p.y + (o.dy || 0) }); } });
      return H;
    };
    H.tilt = (f0, f1, r, o) => H.moveTo(f0, f1, { r, piv: o && o.piv }, { ease: (o && o.ease) || "out3" });
    H.shake = (f, o) => { const amp = (o && o.amp) || 6, d = (o && o.dur) || 12; M.add((ff) => { const u = (ff - f) / d; return u < 0 || u > 1 ? null : { x: amp * Math.pow(1 - u, 2) * Math.sin(u * Math.PI * 7) }; }); return H; };
    H.bump = (f, o) => { M.add(squash(f, (o && o.a) || 0.1, (o && o.dur) || 8)); return H; };
    // pos(f) = the anchor in parent px; pt(lx, ly, f) = a point given in root px, in parent px at frame f
    H.pos = (f) => { const s = M.state(f || 0), e = M.extra(f || 0); return { x: s.x + e.x, y: s.y + e.y, r: s.r + e.r, s: s.s }; };
    H.pt = (lx, ly, f) => {
      const s = M.state(f || 0), e = M.extra(f || 0), a = ((s.r + e.r) * Math.PI) / 180, c = Math.cos(a), sn = Math.sin(a);
      const qx = (lx - M.ax - s.px) * s.s * e.sx, qy = (ly - M.ay - s.py) * s.s * e.sy;
      return { x: s.x + e.x + s.px + c * qx - sn * qy, y: s.y + e.y + s.py + sn * qx + c * qy };
    };
    // toLocal(x, y, f): a parent-px point in root px at frame f (the inverse of pt)
    H.toLocal = (x, y, f) => {
      const s = M.state(f || 0), e = M.extra(f || 0), a = -((s.r + e.r) * Math.PI) / 180, c = Math.cos(a), sn = Math.sin(a);
      const dx = x - (s.x + e.x + s.px), dy = y - (s.y + e.y + s.py);
      return { x: (c * dx - sn * dy) / (s.s * e.sx) + M.ax + s.px, y: (sn * dx + c * dy) / (s.s * e.sy) + M.ay + s.py };
    };
    H.zAt = (f, z) => { S.set(M.roots, f, { zIndex: z }); return H; };
    return H;
  }
  // a prop's root (+ optional extra layers at z + dz, moved together: a bin's front over what is inside it)
  function base(S, o, q) {
    const par = S.parent(o), z = o.z == null ? (q.z == null ? 6 : q.z) : o.z;
    const root = mk("div", "bp-root", par, { width: px(q.w), height: px(q.h), zIndex: String(z) });
    const body = mk("div", "bb-abs", root, { width: px(q.w), height: px(q.h) });
    const extra = (q.layers || []).map((dz) => {
      const r = mk("div", "bp-root", par, { width: px(q.w), height: px(q.h), zIndex: String(z + dz) });
      return { root: r, body: mk("div", "bb-abs", r, { width: px(q.w), height: px(q.h) }), z: z + dz };
    });
    const M = mover(S, [root].concat(extra.map((e) => e.root)), q.ax, q.ay, o.x, o.y);
    const H = handle(S, body, { root, body, M, w: q.w, h: q.h, ax: q.ax, ay: q.ay, z, parent: par, layers: extra });
    moves(S, H, M);
    const all = [body].concat(extra.map((e) => e.body));
    if (extra.length) {
      H.in = (f, how, qq) => { all.forEach((b) => arrive(S, b, f, how, qq)); return H; };
      H.out = (f, how, qq) => { all.forEach((b) => leave(S, b, f, how, qq)); return H; };
      H.show = (f) => { all.forEach((b) => (f == null ? S.init(b, { opacity: 1 }) : S.set(b, f, { opacity: 1 }))); return H; };
      H.hide = (f) => { all.forEach((b) => (f == null ? S.init(b, { opacity: 0 }) : S.set(b, f, { opacity: 0 }))); return H; };
    }
    if (o.hidden) S.init(all, { opacity: 0 });
    return H;
  }
  PR.base = base;
  // design units -> root px for a prop whose viewBox starts at (bx, by) and is drawn at scale k
  const R = (bx, by, k) => ({ x: (dx) => (dx - bx) * k, y: (dy) => (dy - by) * k });

  // ---------------------------------------------------------------- shared small art (design units)
  // the program slip (unit 1's T2 art): 0,0 = foot centre; 72 x 96 box from (-36, -94)
  A.slip = (k, p) => '<g ' + ST(k, p.ink) + '><path d="M-33 -90 H33 V-10 L27.5 -4 L22 -10 L16.5 -4 L11 -10 L5.5 -4 L0 -10 L-5.5 -4 L-11 -10 L-16.5 -4 L-22 -10 L-27.5 -4 L-33 -10 Z" fill="' + p.white + '"/>' +
    '<path d="M-22 -74 H6 M-14 -61 H18 M-14 -48 H12 M-6 -35 H20 M-22 -22 H0" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 5) + '"/></g>';
  // a key: bow at the left, teeth at the right; centred on 0,0; about 100 x 36
  A.key = (k, p, fill) => '<g ' + ST(k, p.ink) + '><path d="M-14 -6 H40 V6 H34 V14 H26 V6 H20 V12 H12 V6 H-14 Z" fill="' + (fill || p.milk) + '"/>' +
    '<circle cx="-30" cy="0" r="17" fill="' + (fill || p.milk) + '"/><circle cx="-30" cy="0" r="6" fill="' + p.canvas + '"/></g>';
  // a padlock: shackle (class pl-sh, lifted when open) over a white body with a keyhole; centred on 0,0 (body -14..14)
  A.padlock = (k, p) => '<g ' + ST(k, p.ink) + '><path class="pl-sh" d="M-11 -8 V-20 A11 11 0 0 1 11 -20 V-8" fill="none" stroke-width="' + tw(k, 6) + '"/>' +
    '<rect x="-18" y="-10" width="36" height="30" rx="6" fill="' + p.white + '"/><circle cx="0" cy="2" r="4" fill="' + p.ink + '" stroke="none"/><rect x="-1.8" y="2" width="3.6" height="9" fill="' + p.ink + '" stroke="none"/></g>';
  // an order slip token (white, tangerine cap, torn foot), 0,0 = foot centre, w x h
  A.orderSlip = (k, p, w, h) => {
    const n = Math.max(5, Math.round(w / 12)), t = w / n, cap = h * 0.16, r = Math.min(10, w * 0.12), x0 = -w / 2;
    let d = "M" + x0 + " " + (-h + r) + " Q" + x0 + " " + -h + " " + (x0 + r) + " " + -h + " H" + (-x0 - r) + " Q" + -x0 + " " + -h + " " + -x0 + " " + (-h + r) + " V" + -h * 0.08;
    for (let i = n; i > 0; i--) d += " L" + r2(x0 + (i - 0.5) * t) + " 0 L" + r2(x0 + (i - 1) * t) + " " + r2(-h * 0.08);
    d += " Z";
    const c = "M" + x0 + " " + (-h + r) + " Q" + x0 + " " + -h + " " + (x0 + r) + " " + -h + " H" + (-x0 - r) + " Q" + -x0 + " " + -h + " " + -x0 + " " + (-h + r) + " V" + r2(-h + cap) + " H" + x0 + " Z";
    return '<g ' + ST(k, p.ink) + '><path d="' + d + '" fill="' + p.white + '"/><path d="' + c + '" fill="' + p.order + '"/></g>';
  };
  // a sheet (file) w x h with ruled lines, 0,0 = foot centre
  A.sheet = (k, p, w, h) => '<g ' + ST(k, p.ink) + '><path d="M' + -w / 2 + ' 0 V' + -h + ' H' + (w / 2 - w * 0.28) + ' L' + w / 2 + ' ' + (-h + w * 0.28) + ' V0 Z" fill="' + p.white + '"/>' +
    '<path d="M' + r2(-w * 0.3) + ' ' + r2(-h * 0.6) + ' H' + r2(w * 0.3) + ' M' + r2(-w * 0.3) + ' ' + r2(-h * 0.36) + ' H' + r2(w * 0.18) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 3) + '"/></g>';
  // a toolbox, 0,0 = foot centre, about 120 x 100
  A.toolbox = (k, p) => '<g ' + ST(k, p.ink) + '><path d="M-26 -78 V-96 H26 V-78" fill="none" stroke-width="' + tw(k, 6) + '"/>' +
    '<rect x="-56" y="-66" width="112" height="66" rx="8" fill="' + p.milk + '"/><rect x="-60" y="-82" width="120" height="20" rx="6" fill="' + p.white + '"/>' +
    '<rect x="-9" y="-72" width="18" height="16" rx="3" fill="' + p.ink + '"/><path d="M-56 -30 H56" fill="none"/></g>';
  // three package blocks (a pyramid), 0,0 = foot centre, block b
  A.blocks = (k, p, b) => { const f = [p.white, p.milk, p.matcha]; return '<g ' + ST(k, p.ink) + '>' + [[-b / 2 - 1, -b], [b / 2 + 1, -b], [0, -2 * b - 2]].map((q, i) => '<rect x="' + r2(q[0] - b / 2) + '" y="' + r2(q[1]) + '" width="' + b + '" height="' + b + '" rx="' + r2(b * 0.14) + '" fill="' + f[i] + '"/>').join("") + "</g>"; };
  A.tick = (k, c, s) => '<path d="M' + r2(-0.42 * s) + ' ' + r2(0.02 * s) + ' L' + r2(-0.12 * s) + ' ' + r2(0.32 * s) + ' L' + r2(0.45 * s) + ' ' + r2(-0.3 * s) + '" fill="none" stroke="' + c + '" stroke-width="' + r2(s * 0.2) + '" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 200"/>';
  A.cross = (k, c, s) => '<path d="M' + r2(-0.32 * s) + ' ' + r2(-0.32 * s) + ' L' + r2(0.32 * s) + ' ' + r2(0.32 * s) + ' M' + r2(0.32 * s) + ' ' + r2(-0.32 * s) + ' L' + r2(-0.32 * s) + ' ' + r2(0.32 * s) + '" fill="none" stroke="' + c + '" stroke-width="' + r2(s * 0.2) + '" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200"/>';

  // ================================================================ 8. small parts used by the big props
  // ---------------------------------------------------------------- the program slip
  // S.progSlip({x, y, h: 96, z, parent, hidden}) - unit 1's slip (lines of code). .run(f0, f1) bobs as it runs (put a
  // small treadmill under it: S.treadmill({w: 110, post: false})) ; .fall(f, {dir: 1}) falls flat about its foot corner
  // (complete ON f, a small bounce) ; .stand(f) ; .grey(f) ; movers (hop onto things, ride a line)
  reg("progSlip", function (S, o) {
    o = o || {};
    const h = o.h || 96, k = h / 96, w = 72 * k;
    const H = base(S, o, { w, h, ax: w / 2, ay: 90 * k + 1.5 });
    const P = part(S, H.body, { w, h, vb: "-36 -94 72 96", fn: (p) => A.slip(k, p) });
    Object.assign(H, { k, art: P, kind: "slip" });
    H.grey = (f) => { P.grey(f); return H; };
    const runs = [];
    H.run = (f0, f1) => { runs.push([f0, f1 == null ? 1e9 : f1]); return H; };
    H.M.add((f) => { for (const r of runs) if (f >= r[0] && f < r[1]) { const t = (f - r[0]) * 0.5; return { y: -6 * k * Math.abs(Math.sin(t)), r: 3 * Math.sin(t * 0.5) }; } return null; });
    H.fall = (f, q) => {
      const d = (q && q.dir) || 1;
      H.moveTo(f - 9, f, { r: 90 * d, piv: [33 * k * d, 0] }, { ease: "in2" });
      H.M.add((ff) => (ff < f || ff > f + 14 ? null : { r: -d * 8 * Math.exp(-(ff - f) / 3) * Math.sin((ff - f) * 1.1) }));
      return H;
    };
    H.stand = (f) => H.moveTo(f - 8, f, { r: 0 }, { ease: "back" });
    return H;
  });

  // ---------------------------------------------------------------- an order slip (the order slip family, no face) with a label
  // S.orderSlip({x, y, text: "A-13", size: 44, w, z, parent, hidden}) - foot centre; the label sits under the cap
  reg("orderSlip", function (S, o) {
    const size = o.size || 44, w = o.w || Math.max(size * 2.3, textW(o.text || "", size, 900, 0.02) + size * 0.9), h = o.h || Math.round(w * 1.25);
    const k = 1, H = base(S, o, { w: w + 8, h: h + 8, ax: w / 2 + 4, ay: h + 4 });
    const P = part(S, H.body, { w: w + 8, h: h + 8, vb: r2(-w / 2 - 4) + " " + r2(-h - 4) + " " + (w + 8) + " " + (h + 8), fn: (p) => A.orderSlip(k, p, w, h) +
      '<path d="M' + r2(-w * 0.3) + ' ' + r2(-h * 0.34) + ' H' + r2(w * 0.3) + ' M' + r2(-w * 0.3) + ' ' + r2(-h * 0.22) + ' H' + r2(w * 0.12) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="5" stroke-linecap="round"/>' });
    let label = null;
    if (o.text) label = txt(H.body, o.text, { x: (w + 8) / 2, y: 4 + h * 0.16 + h * 0.1, size, center: true });
    Object.assign(H, { art: P, label, kind: "order", sw: w, sh: h });
    H.grey = (f) => { P.grey(f); if (label) S.set(label, f, { color: C.ink2 }); return H; };
    return H;
  });

  // ================================================================ 1. the crate (an image)
  // Design units: body x -100..100, y -130..0 (foot centre 0,0); two lid flaps meet over the seam (-106..106, -148..-128);
  // a seal band (ink strap) runs over the seam and down the front; the padlock hangs on its clip; the version label sits
  // bottom-right; the x-ray window is a porthole on the left. Width w (px, the body) = 200 * k.
  const CRATE_POSE = { slip: { y: -96, r: -7 }, chip: { y: -152, r: -9 }, blocks: { y: -110, r: 0 }, toolbox: { y: -108, r: 6 }, key: { y: -140, r: -10 }, card: { y: -136, r: -6 }, order: { y: -104, r: 4 } };
  A.crateBody = (k, p) => '<g ' + ST(k, p.ink) + '><rect x="-100" y="-130" width="200" height="130" rx="8" fill="' + p.milk + '"/>' +
    '<path d="M-82 -87 H82 M-82 -43 H82" fill="none"/>' +
    '<rect x="-100" y="-130" width="18" height="130" rx="6" fill="' + p.milk + '"/><rect x="82" y="-130" width="18" height="130" rx="6" fill="' + p.milk + '"/>' +
    '<g fill="' + p.ink + '" stroke="none"><circle cx="-91" cy="-118" r="2.8"/><circle cx="-91" cy="-12" r="2.8"/><circle cx="91" cy="-118" r="2.8"/><circle cx="91" cy="-12" r="2.8"/></g></g>';
  A.crateFlap = (k, p, side) => '<g ' + ST(k, p.ink) + '><rect x="' + (side < 0 ? -106 : 0) + '" y="-148" width="106" height="20" rx="6" fill="' + p.milk + '"/></g>';
  A.crateItem = (k, p, kind, x, text) => {
    const q = CRATE_POSE[kind] || CRATE_POSE.card, g = (s, inner) => '<g transform="translate(' + x + " " + q.y + ") rotate(" + q.r + ") scale(" + s + ')">' + inner + "</g>";
    if (kind === "slip") return g(0.8, A.slip(k * 0.8, p));
    if (kind === "blocks") return g(1, A.blocks(k, p, 24));
    if (kind === "toolbox") return g(0.6, A.toolbox(k * 0.6, p));
    if (kind === "key") return g(0.62, A.key(k * 0.62, p));
    if (kind === "order") return g(1, A.orderSlip(k, p, 40, 52));
    if (kind === "chip") return "";
    return g(0.9, B.glyphSvg("card"));
  };
  reg("crate", function (S, o) {
    o = o || {};
    const k = (o.w || 200) / 200, bx = -150, by = -262, VB = "-150 -262 300 274";
    const H = base(S, o, { w: 300 * k, h: 274 * k, ax: 150 * k, ay: 262 * k });
    const X = R(bx, by, k), whole = (fn, z) => part(S, H.body, { w: 300 * k, h: 274 * k, vb: VB, fn, z });
    const st = { open: !!o.open, sealed: !!(o.sealed || o.locked), lock: !!(o.lock || o.locked), label: o.label || null, name: o.name || null };
    Object.assign(H, { k, kind: "crate", st, cpiv: [0, -65 * k] });
    // contents (behind the front): drawn items + an HTML chip
    const box = mk("div", "bb-abs", H.body, { width: px(300 * k), height: px(274 * k), zIndex: "1" });
    const items = (o.contents || []).map((it) => (typeof it === "string" ? { kind: it } : it));
    const n = items.length;
    items.forEach((it, i) => {
      const x = n === 1 ? 0 : r2(-62 + (124 * i) / (n - 1));
      it.x = x;
      if (it.kind === "chip") {
        const size = 20 * k, cw = textW(it.text || "", size, 900, 0.02) + size * 1.1, ch = size * 1.55;
        const el = mk("div", "bb-abs", box, { left: px(X.x(x) - cw / 2), top: px(X.y(CRATE_POSE.chip.y) - ch / 2), width: px(cw), height: px(ch), background: C.white, border: "3px solid " + C.ink, borderRadius: "999px" });
        S.init(el, { rotation: CRATE_POSE.chip.r });
        el.setAttribute("data-layout-ignore", ""); // the crate's own small copy of the chip: texture (the chip itself is read before it goes in)
        txt(el, it.text || "", { x: cw / 2 - 3, y: (ch - size) / 2 - 3, size, center: true });
        it.el = el; it.pt = [X.x(x), X.y(CRATE_POSE.chip.y)]; it.h = ch;
      } else {
        const P = part(S, box, { w: 300 * k, h: 274 * k, vb: VB, fn: (p) => A.crateItem(k, p, it.kind, x) });
        it.el = P.el; it.art = P;
        const hh = { slip: 74 * k, blocks: 50 * k, toolbox: 60 * k, key: 24 * k, card: 36 * k, order: 52 * k }[it.kind] || 40 * k;
        const centre = it.kind === "key" || it.kind === "card";
        it.pt = [X.x(x), X.y(CRATE_POSE[it.kind] ? CRATE_POSE[it.kind].y : -120) - (centre ? 0 : 0)]; it.h = hh;
      }
      if (!o.filled && !o.open) S.init(it.el, { opacity: 0 });
      else if (!o.filled) S.init(it.el, { opacity: 0 });
    });
    if (!st.open) S.init(box, { y: 64 * k });
    const body = whole((p) => A.crateBody(k, p), 3);
    const strap = whole((p) => '<rect x="-9" y="-130" width="18" height="130" fill="' + p.ink + '"/><rect x="-15" y="-134" width="30" height="16" rx="4" fill="' + p.white + '" ' + ST(k, p.ink) + "/>", 4);
    if (!st.sealed) S.init(strap.el, { opacity: 0 });
    // the x-ray porthole (left of the strap)
    const win = mk("div", "bb-abs", H.body, { width: px(300 * k), height: px(274 * k), zIndex: "4" });
    // the porthole sits on the left of the strap; with a name plate on the front it drops to the bottom-left plank
    const frontPlate = o.nameAt === "front", wx = frontPlate ? -60 : -50, wy = frontPlate ? -22 : -64, wr = frontPlate ? 18 : 27;
    const winArt = (what) => part(S, win, { w: 300 * k, h: 274 * k, vb: VB, fn: (p) => '<circle cx="' + wx + '" cy="' + wy + '" r="' + wr + '" fill="' + p.white + '" ' + ST(k, p.ink) + '/>' +
      '<g transform="translate(' + wx + " " + wy + ") scale(" + r2(wr / 27) + ") translate(" + -wx + " " + -wy + ')">' + (what === "key" ? '<g transform="translate(' + (wx + 2) + " " + wy + ') scale(0.42)">' + A.key(k * 0.42, p) + "</g>" :
        what === "slips" ? '<g transform="translate(' + (wx - 9) + " " + (wy + 14) + ')">' + A.orderSlip(k, p, 18, 24) + '</g><g transform="translate(' + (wx + 9) + " " + (wy + 16) + ')">' + A.orderSlip(k, p, 18, 24) + "</g>" :
          '<g transform="translate(' + (wx - 8) + " " + (wy + 16) + ') scale(0.36)">' + A.slip(k * 0.36, p) + '</g><g transform="translate(' + (wx + 12) + " " + (wy + 15) + ')">' + A.blocks(k, p, 9) + "</g>") + "</g>" });
    const wins = {};
    // the two flaps (each turns about its outer hinge) carry their half of the strap
    const flapEl = (side) => {
      const fw = mk("div", "bb-abs", H.body, { width: px(300 * k), height: px(274 * k), zIndex: "5" });
      const P = part(S, fw, { w: 300 * k, h: 274 * k, vb: VB, fn: (p) => A.crateFlap(k, p, side) });
      const sP = part(S, fw, { w: 300 * k, h: 274 * k, vb: VB, fn: (p) => '<rect x="' + (side < 0 ? -9 : 0) + '" y="-147" width="9" height="18" fill="' + p.ink + '"/>' });
      if (!st.sealed) S.init(sP.el, { opacity: 0 });
      S.init(fw, { transformOrigin: px(X.x(side * 104)) + " " + px(X.y(-130)), rotation: st.open ? side * 112 : 0 });
      fw.setAttribute("data-layout-allow-orbit", ""); // a lid flap turns about its hinge
      return { el: fw, art: P, strap: sP };
    };
    const fl = flapEl(-1), fr = flapEl(1);
    // the padlock on the clip
    const lockP = part(S, H.body, { w: 300 * k, h: 274 * k, vb: VB, z: 6, fn: (p) => '<g transform="translate(0 -106)">' + A.padlock(k, p) + "</g>" });
    if (!st.lock) S.init(lockP.el, { opacity: 0 });
    S.init(lockP.el, { transformOrigin: px(X.x(0)) + " " + px(X.y(-128)) });
    // the version label (a white flap cell, bottom-right) and the name plate
    const lsz = o.labelSize || Math.round(clampN(26 + 12 * k, 40, 60));
    const lw = flapW([].concat(o.labels || [], st.label ? [st.label] : [], ["v0.0"]), lsz), lh = lsz * 1.42;
    let cell = null;
    const mkCell = (text) => { cell = flapCell(S, H.body, { x: X.x(96) - lw, y: X.y(-5) - lh, w: lw, h: lh, size: lsz, text, kind: "w", z: 7 }); return cell; };
    if (st.label) mkCell(st.label);
    const psz = o.nameSize || Math.round(clampN(44 * k, 40, 64));
    let plate = null, plates = [];
    const nameAt = o.nameAt || ((textW(o.name || "", psz, 900) + psz * 1.2) * 1.0 < 150 * k && psz * 1.5 < 40 * k ? "front" : "above");
    const mkPlate = (text) => {
      const pw = nameAt === "front" ? { x: X.x(0), y: X.y(-68) - psz * 0.75, anchor: "top" } : nameAt === "below" ? { x: X.x(0), y: X.y(0) + 14, anchor: "top" } : { x: X.x(0), y: X.y(-160), anchor: "bottom" };
      const wp = signPlate(S, H.body, text, psz, o.band || "order", Object.assign(pw, { z: 8 }));
      plates.push(wp); plate = wp; return wp;
    };
    if (st.name) mkPlate(st.name);
    Object.assign(H, { items, flaps: [fl, fr], lockEl: lockP.el, strapEl: strap.el, win, cellOf: () => cell, plateOf: () => plate });
    // ---- methods
    // put(i, f): content i drops into the open crate from above, landing ON f ; take(f, ext, i, {dur, arc}): another prop
    // (a slip, a flapPlate chip, a toolbox, blocks...) flies into slot i and becomes the crate's own copy ON f
    H.put = (i, f, q) => { const it = items[i]; arrive(S, it.el, f, "drop", { dist: (q && q.dist) || 240 * k, dur: (q && q.dur) || 10 }); return H; };
    H.take = (f, ext, i, q) => {
      q = q || {};
      const it = items[i], d = q.dur || 14, t = H.pt(it.pt[0], it.pt[1] + (st.open ? 0 : 64 * k), f);
      const s = q.s || clampN(it.h / Math.max(1, ext.h), 0.25, 1.2);
      ext.moveTo(f - d, f, { x: t.x, y: t.y, s }, { arc: q.arc == null ? 90 : q.arc, ease: "inOut2" });
      ext.hide(f);
      S.init(it.el, { opacity: 0 }); S.set(it.el, f, { opacity: 1 });
      S.tween(it.el, f, f + 6, { y: -6 * k }, { y: 0 }, "back.out(2)");
      return H;
    };
    // open(f) / close(f): the flaps swing (contents rise / sink); a locked crate tugs instead of opening
    H.open = (f) => {
      if (o.locked) return H.tug(f);
      S.tween(fl.el, f - 9, f, { rotation: 0 }, { rotation: -112 }, "expo.out");
      S.tween(fr.el, f - 9, f, { rotation: 0 }, { rotation: 112 }, "expo.out");
      S.tween(box, f - 8, f - 1, { y: 64 * k }, { y: 0 }, "power2.out");
      if (st.lock) { S.tween(lockP.el, f - 10, f - 4, { y: 0 }, { y: -30 * k }, "power2.out"); S.set(lockP.el, f - 4, { opacity: 0 }); st.lock = false; }
      st.open = true; return H;
    };
    H.close = (f) => {
      S.tween(box, f - 10, f - 4, { y: 0 }, { y: 64 * k }, "power2.in");
      S.tween(fl.el, f - 8, f, { rotation: -112 }, { rotation: 0 }, "back.out(1.3)");
      S.tween(fr.el, f - 8, f, { rotation: 112 }, { rotation: 0 }, "back.out(1.3)");
      st.open = false; return H;
    };
    // seal(f): the band wraps over the seam and down the front (complete ON f)
    H.seal = (f) => {
      S.set([fl.strap.el, fr.strap.el], f - 9, { opacity: 1 });
      S.set(strap.el, f - 8, { opacity: 1 });
      S.tween(strap.el, f - 8, f, { clipPath: "inset(0px 0px " + px(274 * k - X.y(-148)) + " 0px)" }, { clipPath: "inset(0px 0px 0px 0px)" }, "power2.out");
      st.sealed = true; return H;
    };
    // lock(f): the padlock drops onto the clip and its shackle snaps shut ON f (a hard click)
    H.lock = (f) => {
      const sh = lockP.all(".pl-sh");
      S.set(lockP.el, f - 8, { opacity: 1 });
      S.tween(lockP.el, f - 8, f - 1, { y: -60 * k }, { y: 0 }, "power2.in");
      S.init(sh, { y: -7 }); S.set(sh, f, { y: 0 });
      S.tween(lockP.el, f, f + 6, { scale: 1.12 }, { scale: 1 }, "power3.out");
      st.lock = true; return H;
    };
    // tug(f): something tries the lid; the flaps rattle and the padlock jumps, and it stays shut (ends ON f)
    H.tug = (f) => {
      const k1 = [[0, 0], [3, -9], [5, 0], [8, -6], [10, 0], [12, -3], [14, 0]];
      for (let i = 1; i < k1.length; i++) {
        const a = f - 14 + k1[i - 1][0], b = f - 14 + k1[i][0];
        S.tween(fl.el, a, b, { rotation: k1[i - 1][1] }, { rotation: k1[i][1] }, "power1.inOut");
        S.tween(fr.el, a, b, { rotation: -k1[i - 1][1] }, { rotation: -k1[i][1] }, "power1.inOut");
        S.tween(lockP.el, a, b, { rotation: k1[i - 1][1] * 1.4 }, { rotation: k1[i][1] * 1.4 }, "power1.inOut");
      }
      return H;
    };
    // label(f, text, {how: "slap" | "flap" | "cut"}): the version label slaps on (from oversize) ON f; later calls flap it
    H.label = (f, text, q) => {
      const how = (q && q.how) || "slap";
      if (!cell) {
        if (how === "flap") { mkCell(""); cell.flip(f, text); }
        else { mkCell(text); if (how === "cut") { S.init(cell.el, { opacity: 0 }); S.set(cell.el, f, { opacity: 1 }); } else arrive(S, cell.el, f, "oversize", { from: 1.6, dur: 6 }); }
      } else cell.flip(f, text);
      st.label = text; return H;
    };
    // name(f, text): the name plate flips down ON f (again: the new plate flips over the old)
    H.name = (f, text) => {
      const prev = plate, wp = mkPlate(text || o.name);
      arrive(S, wp, f, "flip", { dur: 9 });
      if (prev) S.set(prev, f - 2, { opacity: 0 });
      st.name = text || o.name; return H;
    };
    // xray(f, "contents" | "key" | "slips"): the porthole opens (a circular mask from its centre) ON f ; xrayOff(f)
    H.xray = (f, what) => {
      what = what || "contents";
      const P = wins[what] || (wins[what] = winArt(what));
      S.init(P.el, { opacity: 0 });
      S.set(P.el, f - 8, { opacity: 1 });
      const cx = px(X.x(wx)), cy = px(X.y(wy));
      S.tween(P.el, f - 8, f, { clipPath: "circle(0px at " + cx + " " + cy + ")" }, { clipPath: "circle(" + px((wr + 3) * k) + " at " + cx + " " + cy + ")" }, "power3.out");
      H._win = P; return H;
    };
    H.xrayOff = (f) => { if (H._win) S.set(H._win.el, f, { opacity: 0 }); return H; };
    // the inside slip bobs as it runs (an open crate on a machine)
    H.runSlip = (f0, f1) => { const it = items.find((q) => q.kind === "slip"); if (!it) return H; S.each((f) => { if (f < f0 || f >= (f1 == null ? 1e9 : f1)) { it.el.style.transform = ""; return; } it.el.style.transform = "translateY(" + (-5 * k * Math.abs(Math.sin((f - f0) * 0.5))).toFixed(2) + "px)"; }); return H; };
    // clone(over): a new crate in the same state (sealed, locked, label, name, contents) at the same place, hidden
    H.clone = (over) => S.crate(Object.assign({}, o, { x: o.x, y: o.y, open: st.open, sealed: st.sealed, lock: st.lock, locked: o.locked, label: st.label, name: st.name, filled: true, hidden: true, z: H.z - 1 }, over || {}));
    // copies(f, [{x, y}...], {stagger: 3, dur: 14, arc: 50}): copies slide out from behind it; copy i lands ON f + i * stagger
    H.copies = (f, targets, q) => {
      q = q || {};
      const stg = q.stagger == null ? 3 : q.stagger, d = q.dur || 14;
      return targets.map((t, i) => {
        const fi = f + i * stg, p = H.pos(fi - d), c = H.clone({ x: p.x, y: p.y });
        c.show(fi - d);
        c.moveTo(fi - d, fi, { x: t.x, y: t.y, s: t.s }, { arc: q.arc == null ? 50 : q.arc, ease: "inOut3" });
        return c;
      });
    };
    // fold(f, {from: {x, y, w, h}}): the crate folds out of a picture (a station's picture rect): from that rect's size
    // and place to its own, ON f (the picture itself is the caller's to hide)
    H.fold = (f, q) => {
      const r = q.from, s0 = clampN(r.w / (200 * k), 0.4, 3), d = q.dur || 14;
      S.init(H.body, { opacity: 0 }); S.set(H.body, f - d, { opacity: 1 });
      H.place(f - d, { x: r.x + r.w / 2, y: r.y + r.h, s: s0 });
      H.moveTo(f - d, f, { x: o.x, y: o.y, s: 1 }, { ease: "inOut3" });
      return H;
    };
    H.grey = (f) => {
      [body, strap, fl.art, fr.art, fl.strap, fr.strap, lockP].forEach((P) => P.grey(f));
      items.forEach((it) => { if (it.art) it.art.grey(f); });
      plates.forEach((wp) => greyPlate(S, wp, f));
      return H;
    };
    H.top = (f) => H.pt(X.x(0), X.y(-150), f);
    H.labelPt = (f) => H.pt(X.x(96) - lw / 2, X.y(-5) - lh / 2, f);
    H.windowPt = (f) => H.pt(X.x(wx), X.y(wy), f);
    H.itemPt = (i, f) => H.pt(items[i].pt[0], items[i].pt[1], f);
    return H;
  });

  // ================================================================ 2. the box on a treadmill (a running container)
  // ---------------------------------------------------------------- the treadmill (unit 1's T2 art)
  // S.treadmill({x, y, w: 260 (belt px), k, post: true, legs: true, lamp: "off", running}) - foot centre on the ground;
  // the belt top is 78 k above it. .run(f) .stop(f) .fail(f) .lamp(f, c) (the post's little screen shows the box's
  // state) ; .grey(f) ; .beltY(f) ; .slotX(u) (u 0..1 along the belt, parent px)
  A.treadmill = (k, p, L, o) => '<g ' + ST(k, p.ink) + '>' +
    (o.legs !== false ? '<path d="M13 36 L4 78 M' + (L - 13) + ' 36 L' + (L - 4) + ' 78" fill="none" stroke-width="' + tw(k, 5) + '"/>' : "") +
    (o.post !== false ? '<path d="M' + (L - 18) + ' 20 L' + (L + 18) + ' -74" fill="none" stroke-width="' + tw(k, 6) + '"/><rect x="' + (L + 2) + '" y="-96" width="46" height="30" rx="6" fill="' + p.ink + '"/>' : "") +
    '<rect x="1.5" y="1.5" width="' + (L - 3) + '" height="36" rx="18" fill="' + p.white + '"/>' +
    '<circle cx="19.5" cy="19.5" r="10" fill="' + p.milk + '"/><circle cx="' + (L - 19.5) + '" cy="19.5" r="10" fill="' + p.milk + '"/>' +
    '<path class="tm-d" d="M22 7 H' + (L - 22) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 5) + '" stroke-dasharray="14 16"/>' +
    '<path class="tm-d2" d="M22 32 H' + (L - 22) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 5) + '" stroke-dasharray="14 16"/></g>';
  // run / stop / fail / lamp events -> state at f, cumulative running frames (continuous belt and jog phase)
  function stateLine(init) {
    const ev = [[-1e9, init]];
    const L = { ev };
    L.push = (f, s) => { ev.push([f, s]); ev.sort((a, b) => a[0] - b[0]); return L; };
    L.at = (f) => { let s = ev[0][1]; for (const e of ev) if (f >= e[0]) s = e[1]; return s; };
    L.ran = (f, on) => { let t = 0, cur = null, from = 0; for (const e of ev) { if (e[0] > f) break; if (cur && on(cur)) t += Math.max(0, e[0]) - from; cur = e[1]; from = Math.max(0, e[0]); } if (cur && on(cur)) t += f - from; return Math.max(0, t); };
    return L;
  }
  reg("treadmill", function (S, o) {
    o = o || {};
    const k = o.k || (o.w || 260) / 260, L = (o.w || 260) / k, bx = -8, by = -100;
    const H = base(S, o, { w: (L + 60) * k, h: 186 * k, ax: (L / 2 + 8) * k, ay: 178 * k, z: o.z == null ? 4 : o.z });
    const VB = bx + " " + by + " " + (L + 60) + " 186";
    const P = part(S, H.body, { w: (L + 60) * k, h: 186 * k, vb: VB, fn: (p) => A.treadmill(k, p, L, o) });
    const lampP = o.post === false ? null : part(S, H.body, { w: (L + 60) * k, h: 186 * k, vb: VB, fn: () => '<rect class="tm-lamp" x="' + (L + 9) + '" y="-90" width="32" height="18" rx="3" fill="' + C.ink2 + '"/>' });
    const runL = stateLine(o.running ? "run" : "off"), lampL = stateLine(o.running ? "green" : (o.lamp || "off"));
    let greyF = Infinity;
    Object.assign(H, { k, L, kind: "treadmill", runL });
    H.run = (f) => { runL.push(f, "run"); lampL.push(f, "green"); return H; };
    H.stop = (f) => { runL.push(f, "stop"); lampL.push(f, "grey"); return H; };
    H.fail = (f) => { runL.push(f, "fail"); lampL.push(f, "red"); return H; };
    H.lamp = (f, c) => { lampL.push(f, c); return H; };
    H.grey = (f) => { P.grey(f); greyF = f; runL.push(f, "stop"); return H; };
    H.beltY = (f) => H.pos(f).y - 78 * k;
    H.slotX = (u) => H.pos(0).x - (L / 2) * k + u * L * k;
    S.later(() => {
      const d1 = P.all(".tm-d"), d2 = P.all(".tm-d2"), lamp = lampP ? lampP.all(".tm-lamp")[0] : null;
      S.each((f) => {
        const t = runL.ran(f, (s) => s === "run") * 3.2;
        d1.forEach((e) => e.setAttribute("stroke-dashoffset", t.toFixed(1)));
        d2.forEach((e) => e.setAttribute("stroke-dashoffset", (-t).toFixed(1)));
        if (lamp) lamp.setAttribute("fill", f >= greyF ? C.rule : lampOf(lampL.at(f)));
      });
    });
    return H;
  });

  // ---------------------------------------------------------------- the container box (unit 1's T2 box + a lamp)
  // Box local units (T2): lid 0..20, front 18..98, legs to 110, 92 wide; the lamp is a dome on the lid. bw = box px (92).
  A.boxLegs = (k, p) => '<g ' + ST(k, p.ink) + '><path class="lg-a" d="M30 98 V110 H22" fill="none"/><path class="lg-b" d="M62 98 V110 H70" fill="none"/></g>';
  A.boxLid = (k, p) => '<g ' + ST(k, p.ink) + '><rect x="1.5" y="1.5" width="89" height="17" rx="5" fill="' + p.milk + '"/><path d="M46 2 V18" fill="none"/></g>';
  const FR0 = (k, p) => '<rect x="1.5" y="1.5" width="89" height="77" rx="6" fill="' + p.milk + '"/>';
  A.boxFront = (k, p, kind, pic) => {
    const g = (s) => '<g transform="translate(0 18)" ' + ST(k, p.ink) + ">" + s + "</g>", code = (cx) => '<path d="M' + r2(cx - 10.4) + ' 46.4 H' + (cx + 8) + ' M' + r2(cx - 6.4) + ' 54.4 H' + r2(cx + 11.2) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 4) + '"/>';
    if (kind === "away") return g(FR0(k, p) + '<path d="M1.5 24 H90.5" fill="none"/><path d="M28 46 H64 M28 56 H64 M28 66 H64" fill="none" stroke="' + p.ink2 + '" stroke-width="' + tw(k, 3) + '"/>');
    if (kind === "left" || kind === "right") {
      const L = kind === "left", cx = L ? 34 : 58, sx = L ? 74 : 1.5;
      return g(FR0(k, p) + '<rect x="' + sx + '" y="1.5" width="16.5" height="77" rx="5" fill="' + p.milk + '"/><path d="M1.5 24 H90.5" fill="none"/><circle cx="' + cx + '" cy="50.4" r="17" fill="' + p.white + '"/>' + code(cx - 1));
    }
    if (kind === "xray") return g(FR0(k, p) + '<rect x="8" y="8" width="76" height="64" rx="4" fill="' + p.white + '"/>');
    if (kind === "pic") {
      const s = 0.2, pk = k * s;
      return g(FR0(k, p) + '<path d="M1.5 24 H90.5" fill="none"/><rect x="13" y="30" width="66" height="44" rx="5" fill="' + p.white + '"/>' +
        '<g class="bb-picbold" style="--boldw: ' + sw(pk, 2.2) + 'px" transform="translate(16 32) scale(' + s + ')">' + (B.pic(pic || "ledger")) + "</g>");
    }
    return g(FR0(k, p) + '<path d="M1.5 24 H90.5" fill="none"/><circle cx="46" cy="50.4" r="19.2" fill="' + p.white + '"/>' + code(46));
  };
  // what stands inside a box's x-ray window: prog (the program slip), sheet (a file), order (an order slip), and the
  // program's needs: chip (language), blocks (packages), tools (toolbox)
  A.boxItem = (k, p, kind) => kind === "prog" ? '<g transform="scale(0.34)">' + A.slip(k * 0.34, p) + "</g>" : kind === "order" ? A.orderSlip(k, p, 20, 27) :
    kind === "chip" ? '<rect x="-11" y="-14" width="22" height="12" rx="6" fill="' + p.white + '" ' + ST(k, p.ink) + "/>" :
      kind === "blocks" ? A.blocks(k, p, 9) : kind === "tools" ? '<g transform="scale(0.2)">' + A.toolbox(k * 0.2, p) + "</g>" : A.sheet(k, p, 20, 26);
  // S.cbox({x, y, bw: 92, lamp: "off" | "green" | "grey" | "red", running, front: "window" | "pic" | "away" | "left" |
  //   "right", pic: "ledger" | "menu" | "spike" | "till" | "bell" | "bar" | "counter" | "stock", name, nameSize: 48,
  //   addr, addrs: [all values], addrSize: 40, slot: true, socket: true, xray: ["prog" | "sheet" | "order"...],
  //   plateDy (px under the foot), hidden, z, parent})
  // Status: .run(f) (jogs, lamp green) .stop(f) (lamp grey) .fail(f) (lamp red, slumps) .lamp(f, c) .lampPulse(f)
  // Story: .unfold(f, {from: crate}) .turn(f, dir) .name(f, text) .addr(f, text) .insert(f, card, {depth}) .socketPt(f)
  //   .xray(f) .strikeItem(f, i) .spill(f0, f1, {to, n, dir}) .pass(f, {side}) .grey(f)
  reg("cbox", function (S, o) {
    o = o || {};
    const k = (o.bw || 92) / 92, bx = -60, by = -16, VB = "-60 -16 212 134";
    const H = base(S, o, { w: 212 * k, h: 134 * k, ax: 106 * k, ay: 126 * k + 1.5 });
    const X = R(bx, by, k), W = 212 * k, Hh = 134 * k, whole = (parent, fn, z) => part(S, parent, { w: W, h: Hh, vb: VB, fn, z });
    Object.assign(H, { k, kind: "box", cpiv: [0, -(126 - 65) * k] });
    const bob = mk("div", "bb-abs", H.body, { width: px(W), height: px(Hh), zIndex: "2" });
    const passP = whole(bob, (p) => '<g transform="translate(46 58) scale(0.62)">' + B.glyphSvg("card").replace(/#111827/g, p.ink).replace(/#FFFFFF/g, p.white).replace(/#C9A27E/g, p.milk) + "</g>", 1);
    S.init(passP.el, { opacity: 0 });
    const legs = whole(bob, (p) => A.boxLegs(k, p), 2);
    const fronts = {};
    const front = (kind) => fronts[kind] || (fronts[kind] = whole(bob, (p) => A.boxFront(k, p, kind, o.pic), 3));
    let face = o.front || (o.pic ? "pic" : "window");
    front(face);
    const lid = whole(bob, (p) => A.boxLid(k, p), 5);
    const lamp = whole(bob, () => '<path class="bx-lamp" d="M33.5 1.5 A12.5 12.5 0 0 1 58.5 1.5 Z" fill="' + C.ink2 + '" ' + ST(k, C.ink) + "/>", 6);
    let slotP = null, sockP = null;
    if (o.slot) slotP = whole(bob, (p) => '<rect x="77" y="44" width="7" height="34" rx="3.5" fill="' + p.ink + '"/>', 7);
    if (o.socket) sockP = whole(bob, (p) => '<circle cx="91" cy="84" r="6.5" fill="' + p.white + '" ' + ST(k, p.ink) + '/><circle cx="91" cy="84" r="2.4" fill="' + p.ink + '"/>', 7);
    // inside (x-ray): up to three items standing in the window
    const inner = (o.xray || []).map((kind, i, a) => {
      const cx = a.length === 1 ? 46 : a.length >= 4 ? 19 + (54 * i) / (a.length - 1) : 22 + (48 * i) / (a.length - 1);
      const el = whole(bob, (p) => '<g transform="translate(' + r2(cx) + ' 84)">' + A.boxItem(k, p, kind) + "</g>", 4);
      return { el: el.el, art: el, cx, kind };
    });
    if (inner.length) { front("xray"); S.init(fronts.xray.el, { opacity: 0 }); S.init(inner.map((q) => q.el), { opacity: 0 }); }
    if (face !== "window" && fronts.window) S.init(fronts.window.el, { opacity: 0 });
    // plates: name under the foot, address above the lamp
    const nsz = o.nameSize || 48, plateDy = o.plateDy == null ? 12 : o.plateDy;
    let plate = null; const plates = [];
    const mkPlate = (text) => { const wp = signPlate(S, H.body, text, nsz, o.band || "order", { x: X.x(46), y: H.ay + plateDy, anchor: "top", z: 9 }); plates.push(wp); plate = wp; return wp; };
    if (o.name) mkPlate(o.name);
    const asz = o.addrSize || 40, aw = flapW([].concat(o.addrs || [], o.addr ? [o.addr] : [], ["10.0.0.00"]), asz), ah = asz * 1.42;
    let acell = null;
    const mkAddr = (text) => { acell = flapCell(S, H.body, { x: X.x(46) - aw / 2, y: X.y(-12) - 10 - ah, w: aw, h: ah, size: asz, text, kind: "w", z: 9 }); return acell; };
    if (o.addr) mkAddr(o.addr);
    // ---- status
    const runL = stateLine(o.running ? "run" : "off"), lampL = stateLine(o.running ? "green" : (o.lamp || "off"));
    let greyF = Infinity;
    const pulses = [];
    H.run = (f) => { runL.push(f, "run"); lampL.push(f, "green"); return H; };
    H.stop = (f) => { runL.push(f, "stop"); lampL.push(f, "grey"); return H; };
    H.lamp = (f, c) => { lampL.push(f, c); return H; };
    H.lampPulse = (f) => { pulses.push(f); return H; };
    H.fail = (f) => {
      runL.push(f, "fail"); lampL.push(f, "red");
      H.M.add((ff) => { if (ff < f) return null; const u = EASE.back(clamp01((ff - f) / 8)); return { r: 5 * u, y: 2 * k * u }; });
      return H;
    };
    // turn(f, "front" | "away" | "left" | "right"): a quick squash flip to a new facing, ON f
    const turns = [];
    H.turn = (f, dir) => {
      const to = dir === "front" ? (o.pic ? "pic" : "window") : dir;
      const a = front(face), b = front(to);
      if (a !== b) { S.init(b.el, { opacity: 0 }); S.set(a.el, f - 3, { opacity: 0 }); S.set(b.el, f - 3, { opacity: 1 }); }
      turns.push(f); face = to; return H;
    };
    // unfold(f, {from: crate, dur}): the box unfolds ON f (front and legs rise, the lid drops on). With from, a copy of
    // the crate first peels off it, hops here and folds flat as the box rises out of it.
    H.unfold = (f, q) => {
      q = q || {};
      S.init(H.body, { opacity: 0 }); S.set(H.body, f - 15, { opacity: 1 });
      arrive(S, front(face).el, f - 8, "maskUp", { dur: 7 }); arrive(S, legs.el, f - 8, "maskUp", { dur: 7 });
      arrive(S, lid.el, f, "drop", { dur: 8, dist: 60 * k }); arrive(S, lamp.el, f, "drop", { dur: 8, dist: 60 * k });
      if (q.from) {
        const c = q.from, ck = c.k, g = mk("div", "bb-abs", H.body, { width: px(300 * ck), height: px(274 * ck), zIndex: "8" });
        part(S, g, { w: 300 * ck, h: 274 * ck, vb: "-150 -262 300 274", fn: (p) => A.crateBody(ck, p) + A.crateFlap(ck, p, -1) + A.crateFlap(ck, p, 1) + (c.st.sealed ? '<rect x="-9" y="-147" width="18" height="147" fill="' + p.ink + '"/>' : "") });
        const fa = f - 30, fb = f - 15, fc = f - 8, s1 = (bw() * 1.05) / (200 * ck);
        S.init(g, { opacity: 0, transformOrigin: px(150 * ck) + " " + px(262 * ck) });
        S.set(g, fa, { opacity: 1 }); S.set(g, fc, { opacity: 0 });
        S.each((ff) => {
          if (ff < fa || ff >= fc) return;
          const cp = c.pos(fa), me = H.pos(fb), u = clamp01((ff - fa) / (fb - fa)), v = EASE.inOut2(u);
          const x = lerp(cp.x, me.x, v) - me.x, y = lerp(cp.y, me.y, v) - me.y - 120 * k * 4 * u * (1 - u);
          const s = lerp(1, s1, v), flat = ff < fb ? 1 : 1 - 0.85 * EASE.in3(clamp01((ff - fb) / (fc - fb)));
          g.style.transform = "translate(" + (x + H.ax - 150 * ck).toFixed(2) + "px," + (y + H.ay - 262 * ck).toFixed(2) + "px) scale(" + s.toFixed(4) + "," + (s * flat).toFixed(4) + ")";
        });
        S.set(H.body, fa, { opacity: 1 });
        S.init([front(face).el, legs.el, lid.el, lamp.el], { opacity: 0 });
      }
      // its plates (name, address) flip in once the box stands, never while the copy is in the air
      plates.concat(acell ? [acell.el] : []).forEach((e) => arrive(S, e, f + 7, "flip", { dur: 8 }));
      return H;
    };
    // plateOff(f): name and address plates flip away, gone ON f (a box going into the bin) ; plateText()
    H.plateOff = (f, q) => {
      const els = plates.concat(acell ? [acell.el] : []);
      if (!els.length) return H;
      if (f <= 0) S.init(els, { opacity: 0 });
      else if (q && q.cut) S.set(els, f, { opacity: 0 });
      else els.forEach((e) => leave(S, e, f, "flip", { dur: 5 }));
      return H;
    };
    H.plateText = () => (plate ? plate._plate.querySelector("b").textContent : null);
    const bw = () => 92 * k;
    H.name = (f, text) => { const prev = plate, wp = mkPlate(text); arrive(S, wp, f, "flip", { dur: 9 }); if (prev) S.set(prev, f - 2, { opacity: 0 }); return H; };
    // addr(f, text, {how: "flap" | "drop"}): the address plate flaps to text ON f (first call: drops in unless it exists)
    H.addr = (f, text, q) => {
      if (!acell) { mkAddr(text); if (q && q.how === "flap") { const c = acell; c.faces[0].top.querySelector("span").textContent = ""; c.faces[0].bot.querySelector("span").textContent = ""; c.flip(f, text); } else arrive(S, acell.el, f, "flip", { dur: 9 }); }
      else acell.flip(f, text);
      return H;
    };
    // insert(f, card, {depth: 0.45}): a setCard slides into the side slot (the rest of it stays out, readable) ON f
    H.insert = (f, card, q) => {
      const cw = card.cw || card.w, depth = (q && q.depth) || (card.lead ? (card.lead + 3) / cw : 0.2), sp = H.pt(X.x(80.5), X.y(61), f);
      const xOut = sp.x + cw / 2 + 24, xIn = sp.x + cw / 2 - depth * cw;
      card.moveTo(f - 16, f - 6, { x: xOut, y: sp.y, r: 0 }, { ease: "inOut2", arc: 40 });
      card.moveTo(f - 6, f, { x: xIn, y: sp.y }, { ease: "in2" });
      S.each((ff) => { if (ff < f - 6) return; const c = card.pos(ff), left = c.x - cw / 2, cut = Math.max(0, sp.x - left); card.body.style.clipPath = "inset(-20px -20px -20px " + ((card.w - cw) / 2 + cut).toFixed(1) + "px)"; });
      return H;
    };
    H.socketPt = (f) => H.pt(X.x(95), X.y(84), f);
    // xray(f): the front opens into a window on what is inside (the items given by o.xray), ON f
    H.xray = (f) => { if (!inner.length) return H; S.set(fronts.xray.el, f - 6, { opacity: 1 }); arrive(S, fronts.xray.el, f, "maskDown", { dur: 6 }); inner.forEach((q, i) => arrive(S, q.el, f + i, "drop", { dur: 5, dist: 20 * k })); return H; };
    H.item = (i) => inner[i];
    H.itemPt = (i, f) => H.pt(X.x(inner[i].cx), X.y(84), f);
    H.strikeItem = (f, i) => {
      const q = inner[i], cx = q.cx;
      const s = whole(bob, () => '<path d="M' + (cx - 14) + ' 92 L' + (cx + 14) + ' 52" stroke="' + C.red + '" stroke-width="' + sw(k, 7) + '" stroke-linecap="round"/>', 8);
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 }); return H;
    };
    // items leave the box (they are the caller's to show elsewhere): hidden ON f
    H.itemsOut = (f) => { inner.forEach((q) => S.set(q.el, f, { opacity: 0 })); return H; };
    // spill(f0, f1, {to: parent x where they stop, n: 3, dir: 1}): loose sheets slide out of the box and pile against x
    H.spill = (f0, f1, q) => {
      q = q || {};
      const n = q.n || 3, dir = q.dir || 1, P0 = H.pt(X.x(46), X.y(70), f0), stop = q.to == null ? P0.x + dir * 120 * k : q.to;
      const out = [];
      for (let i = 0; i < n; i++) {
        const sh = S.progSlip({ x: P0.x, y: P0.y, h: 50 * k, parent: H.parent, z: H.z + 1, hidden: true });
        sh.art.svg.innerHTML = ""; B.svgFrag(sh.art.svg, A.sheet((50 * k) / 96, PAL, 56, 72).replace("<g ", '<g transform="translate(0 -2)" '));
        const fi = f0 + Math.round(((f1 - f0) * i) / (n + 1)), gx = stop - dir * (10 + i * 7) * k, gy = H.pos(f1).y - i * 3 * k;
        sh.show(fi); sh.moveTo(fi, fi + 10, { x: gx, y: gy, r: dir * (20 + i * 25) }, { arc: 30 * k, ease: "out2" });
        out.push(sh);
      }
      return out;
    };
    // pass(f, {side: 1}): a pass card slides out from behind the box toward the side ON f
    H.pass = (f, q) => { H._passSide = (q && q.side) || 1; const d = H._passSide * 62 * k; S.set(passP.el, f - 8, { opacity: 1 }); S.tween(passP.el, f - 8, f, { x: 0, y: 6 * k }, { x: d, y: -4 * k }, "back.out(1.4)"); return H; };
    H.passOff = (f) => { S.set(passP.el, f, { opacity: 0 }); return H; };
    // passStrike(f): the shown pass is struck out in red (refused), a hard hit ON f
    H.passStrike = (f) => {
      const cx = 46 + (H._passSide || 1) * 62, cy = 54;
      const s = whole(bob, () => '<path d="M' + (cx - 26) + " " + (cy + 19) + " L" + (cx + 26) + " " + (cy - 19) + '" stroke="' + C.red + '" stroke-width="' + sw(k, 8) + '" stroke-linecap="round"/>', 9);
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 }); return H;
    };
    H.grey = (f) => {
      greyF = f; runL.push(f, "stop");
      [legs, lid, passP].concat(Object.values(fronts), inner.map((q) => q.art), slotP ? [slotP] : [], sockP ? [sockP] : []).forEach((P) => P.grey(f));
      plates.forEach((wp) => greyPlate(S, wp, f));
      return H;
    };
    H.top = (f) => H.pt(X.x(46), X.y(-12), f);
    H.centre = (f) => H.pt(X.x(46), X.y(58), f);
    // per frame: lamp colour, jog (bob + legs), turn squash
    S.later(() => {
      const la = legs.all(".lg-a"), lb = legs.all(".lg-b"), lp = lamp.all(".bx-lamp");
      S.each((f) => {
        const run = runL.at(f) === "run" && f < greyF, t = runL.ran(f, (s) => s === "run") * 0.55 + (o.phase || 0);
        let sq = 1;
        for (const tf of turns) { const u = (f - (tf - 6)) / 6; if (u >= 0 && u <= 1) sq = Math.min(sq, 0.15 + 0.85 * Math.abs(Math.cos(u * Math.PI))); }
        let ps = 1;
        for (const pf of pulses) { const u = (f - (pf - 4)) / 12; if (u >= 0 && u <= 1) ps = Math.max(ps, 1 + 0.35 * Math.sin(Math.PI * u)); }
        bob.style.transformOrigin = px(H.ax) + " " + px(H.ay);
        bob.style.transform = "translateY(" + (run ? -4 * k * Math.abs(Math.sin(t)) : 0).toFixed(2) + "px) scaleX(" + sq.toFixed(4) + ")";
        la.forEach((e) => e.setAttribute("transform", "rotate(" + (run ? 24 * Math.sin(t) : 0).toFixed(1) + " 30 98)"));
        lb.forEach((e) => e.setAttribute("transform", "rotate(" + (run ? -24 * Math.sin(t) : 0).toFixed(1) + " 62 98)"));
        lp.forEach((e) => { e.setAttribute("fill", f >= greyF ? C.rule : lampOf(lampL.at(f))); e.setAttribute("transform", ps > 1 ? "translate(46 1.5) scale(" + ps.toFixed(3) + ") translate(-46 -1.5)" : ""); });
      });
    });
    return H;
  });

  // ---------------------------------------------------------------- a box on its treadmill
  // S.runbox({x, y (ground), bw: 92, post, ...cbox options, empty: false}) -> .box (cbox) .belt (treadmill); run / stop /
  // fail / lamp / grey act on both; unfold / name / addr / insert / ... are .box's. The box stands at 43 % of the belt;
  // its name plate hangs under the treadmill. empty: the treadmill waits with no box (call unfold).
  reg("runbox", function (S, o) {
    o = o || {};
    const k = (o.bw || 92) / 92;
    const belt = S.treadmill({ x: o.x, y: o.y, k, w: 260 * k, post: o.post, legs: o.legs, running: o.running, lamp: o.lamp, parent: o.parent, hud: o.hud, under: o.under, z: o.z == null ? 4 : o.z });
    const box = S.cbox(Object.assign({}, o, { x: o.x + (112 - 130) * k, y: o.y - 78 * k + 1.5, plateDy: o.plateDy == null ? 78 * k + 14 : o.plateDy, z: (o.z == null ? 4 : o.z) + 2, hidden: o.empty || o.hidden }));
    const H = { box, belt, k, kind: "runbox" };
    ["run", "stop", "fail", "lamp", "grey"].forEach((m) => (H[m] = (f, a) => { box[m](f, a); belt[m](f, a); return H; }));
    ["unfold", "name", "addr", "insert", "turn", "xray", "strikeItem", "spill", "pass", "lampPulse"].forEach((m) => (H[m] = (...a) => { box[m](...a); return H; }));
    H.in = (f, how, q) => { belt.in(f, how, q); box.in(f, how, q); return H; };
    H.out = (f, how, q) => { belt.out(f, how, q); box.out(f, how, q); return H; };
    H.show = (f) => { belt.show(f); box.show(f); return H; };
    H.hide = (f) => { belt.hide(f); box.hide(f); return H; };
    return H;
  });
  // S.boxRow({x, y, n, bw: 92, gap: 30, belt: false, ...cbox options}) -> {boxes, xn(f, n, {size}) a xN chip, x0, x1}
  reg("boxRow", function (S, o) {
    const k = (o.bw || 92) / 92, gap = o.gap == null ? 30 * k : o.gap, n = o.n || 2, span = n * 92 * k + (n - 1) * gap;
    const boxes = [];
    for (let i = 0; i < n; i++) boxes.push(S.cbox(Object.assign({}, o, { x: o.x - span / 2 + 46 * k + i * (92 * k + gap), phase: i * 1.3, name: o.names ? o.names[i] : o.name })));
    const H = { boxes, x0: o.x - span / 2, x1: o.x + span / 2, kind: "boxRow" };
    H.xn = (f, nn, q) => { const size = (q && q.size) || 48; const c = S.chip({ text: "\u00d7" + (nn || n), x: H.x1 + 16, y: o.y - 126 * k, kind: "ink", size, parent: o.parent, hud: o.hud, under: o.under, z: (o.z || 6) + 3 }); c.in(f, "oversize"); return c; };
    ["run", "stop", "lamp", "grey"].forEach((m) => (H[m] = (f, a, stg) => { boxes.forEach((b, i) => b[m](f + i * (stg || 0), a)); return H; }));
    return H;
  });
  // S.wall({x, y (ground), h: 240, w: 26}) - a partition panel between two boxes. .drop(f) from the top edge, lands ON f
  reg("wall", function (S, o) {
    const h = o.h || 240, w = o.w || 26;
    const H = base(S, o, { w: w + 8, h: h + 4, ax: w / 2 + 4, ay: h + 2 });
    const P = part(S, H.body, { w: w + 8, h: h + 4, vb: r2(-w / 2 - 4) + " " + (-h - 2) + " " + (w + 8) + " " + (h + 4), fn: (p) => {
      let s = '<g ' + ST(1, p.ink) + '><rect x="' + -w / 2 + '" y="' + -h + '" width="' + w + '" height="' + h + '" rx="5" fill="' + p.white + '"/>';
      for (let y = -h + 26; y < -10; y += 26) s += '<path d="M' + -w / 2 + " " + (y + 16) + " L" + w / 2 + " " + y + '" fill="none" stroke="' + p.ink2 + '" stroke-width="3"/>';
      return s + '<rect x="' + (-w / 2 - 3) + '" y="' + (-h - 1) + '" width="' + (w + 6) + '" height="14" rx="4" fill="' + p.milk + '"/></g>';
    } });
    H.art = P;
    H.drop = (f, q) => { H.in(f, "top", { dur: (q && q.dur) || 12 }); if (!q || q.shake !== false) S.cam.shake(f, { amp: 6, dur: 8 }); return H; };
    H.grey = (f) => { P.grey(f); return H; };
    return H;
  });

  // ================================================================ 3. the bin (discarded containers)
  // S.bin({x, y (ground), w: 300, z}) - an open skip on two wheels; things inside sit between its back and front.
  // .take(f, box, {slot: 0, dur: 18}) the box tips in (arcs over, turns on its side, drops) ON f, its lamp goes off ;
  // .hold(box, {slot}) a box already lying in it at frame 0 ; .slip(f, {text, size, slot}) an order slip rises out of it
  // and sticks up, its label readable, ON f (returns the orderSlip) ; .sink(f) everything inside sinks out of sight ON f
  reg("bin", function (S, o) {
    o = o || {};
    const k = (o.w || 300) / 300, VB = "-160 -190 320 196", W = 320 * k, Hh = 196 * k;
    const H = base(S, o, { w: W, h: Hh, ax: 160 * k, ay: 190 * k, layers: [2], z: o.z == null ? 5 : o.z });
    const front = H.layers[0];
    const P = part(S, front.body, { w: W, h: Hh, vb: VB, fn: (p) => '<g ' + ST(k, p.ink) + '>' +
      '<circle cx="-84" cy="-13" r="12" fill="' + p.white + '"/><circle cx="84" cy="-13" r="12" fill="' + p.white + '"/><circle cx="-84" cy="-13" r="3.5" fill="' + p.ink + '"/><circle cx="84" cy="-13" r="3.5" fill="' + p.ink + '"/>' +
      '<path d="M-110 -26 H110 L128 -150 H-128 Z" fill="' + p.rule + '"/>' +
      '<path d="M-64 -38 L-74 -140 M0 -38 V-140 M64 -38 L74 -140" fill="none" stroke-width="' + sw(k, 3) + '"/>' +
      '<rect x="-142" y="-166" width="284" height="20" rx="8" fill="' + p.ink + '"/></g>' });
    Object.assign(H, { k, kind: "bin", art: P, inside: [] });
    const zIn = H.z + 1, slots = [0, -64, 64, -32, 32];
    // a box rests tipped over (r 74 deg) with its upper part above the rim; everything inside is clipped at the bin's floor
    const pose = (box, slot) => { const c = { x: o.x + slots[slot || 0] * k, y: o.y - 168 * k }; return { x: c.x - box.cpiv[0], y: c.y - box.cpiv[1] }; };
    const floorY = () => H.pos(0).y - 27 * k;
    // the box's name, re-hung upright on the bin's front (its own plate went with it)
    const binPlate = (box, f, q) => {
      const t = q.plate === false ? null : q.plate || (box.plateText ? box.plateText() : null);
      if (!t) return;
      const wp = signPlate(S, front.body, t, q.plateSize || 44, q.band || "order", { x: 160 * k, y: (190 - 112) * k, anchor: "top", z: 3 });
      if (f <= 0) S.init(wp, { opacity: 1 }); else arrive(S, wp, f, "flip", { dur: 9 });
    };
    H.take = (f, box, q) => {
      q = q || {};
      const d = q.dur || 18, t = pose(box, q.slot), piv = box.cpiv;
      if (box.plateOff) box.plateOff(f - d + 5);
      box.zAt(f - d, zIn);
      box.moveTo(f - d, f, { x: t.x, y: t.y, r: q.r == null ? 74 : q.r, piv }, { arc: q.arc == null ? 160 * k : q.arc, ease: "inOut2" });
      box.bump(f + 1, { a: 0.08 });
      if (box.stop) box.stop(f);
      if (box.lamp) box.lamp(f, "off");
      binPlate(box, f + 8, q);
      H.inside.push({ h: box, y: t.y, from: f - d });
      return H;
    };
    H.hold = (box, q) => {
      q = q || {};
      const t = pose(box, q.slot);
      if (box.plateOff) box.plateOff(-1);
      box.zAt(0, zIn); box.place(0, { x: t.x, y: t.y, r: q.r == null ? 74 : q.r, piv: box.cpiv });
      if (box.lamp) box.lamp(-1, "off");
      binPlate(box, 0, q);
      H.inside.push({ h: box, y: t.y, from: 0 });
      return H;
    };
    H.slip = (f, q) => {
      q = q || {};
      const s = S.orderSlip({ x: o.x + (q.dx == null ? 58 : q.dx) * k, y: o.y - 60 * k, text: q.text, size: q.size || 44, parent: H.parent, z: zIn });
      const up = o.y - 166 * k + s.sh * (q.out == null ? 0.3 : q.out);
      S.init(s.body, { opacity: 0 }); S.set(s.body, f - 12, { opacity: 1 });
      s.moveTo(f - 12, f, { y: up, r: q.r == null ? 8 : q.r }, { ease: "back" });
      H.inside.push({ h: s, y: up, from: f - 12 });
      return s;
    };
    H.sink = (f) => { H.inside.forEach((q) => q.h.moveTo(f - 10, f, { y: q.y + 170 * k }, { ease: "in2" })); return H; };
    S.later(() => S.each((f) => H.inside.forEach((q) => {
      if (f < q.from) { q.h.root.style.clipPath = ""; return; }
      const y = floorY(), xa = H.pos(0).x - 4000, xb = H.pos(0).x + 4000, pts = [[xa, y - 6000], [xb, y - 6000], [xb, y], [xa, y]].map((p) => q.h.toLocal(p[0], p[1], f));
      q.h.root.style.clipPath = "polygon(" + pts.map((p) => p.x.toFixed(1) + "px " + p.y.toFixed(1) + "px").join(", ") + ")";
    })));
    H.grey = (f) => { P.grey(f); return H; };
    H.mouth = (f) => H.pt(160 * k, 24 * k, f);
    return H;
  });

  // ================================================================ 4. the drawer unit (a volume)
  // S.drawer({x, y (ground), w: 160, slips: ["A-13", "", ""], slipSize: 44, z}) - a two-drawer cabinet (milk, white drawer
  // fronts) that stands outside a box. .open(f, {lift: true}) the top drawer's front folds down: order slips stand inside,
  // and the first (labelled) slip rises out of it, readable, ON f ; .close(f) ; .drop(f) an order slip drops into the top
  // slit ON f ; .plug(f, box) a cable runs from its side to the box's socket and clicks in ON f ; .unplug(f) ;
  // .takeSlips(f0, f1, box, {n: 3}) slips ride the cable from the box into it (last one in ON f1) ; .grey(f)
  reg("drawer", function (S, o) {
    o = o || {};
    const k = (o.w || 160) / 160, VB = "-100 -248 200 254", W = 200 * k, Hh = 254 * k, X = R(-100, -248, k);
    const H = base(S, o, { w: W, h: Hh, ax: 100 * k, ay: 248 * k, z: o.z == null ? 6 : o.z });
    const whole = (fn, z) => part(S, H.body, { w: W, h: Hh, vb: VB, fn, z });
    const slips = o.slips || ["A-13", "", ""];
    const cab = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-80" y="-232" width="160" height="232" rx="10" fill="' + p.milk + '"/>' +
      '<rect x="-84" y="-240" width="168" height="14" rx="5" fill="' + p.ink + '"/><rect x="-26" y="-238" width="52" height="5" rx="2.5" fill="' + p.canvas + '" stroke="none"/>' +
      '<rect x="-66" y="-110" width="132" height="94" rx="8" fill="' + p.white + '"/><rect x="-28" y="-74" width="56" height="11" rx="5" fill="' + p.ink + '"/><rect x="-20" y="-98" width="40" height="13" rx="3" fill="' + p.white + '" stroke="' + p.ink2 + '"/>' +
      '<path d="M-80 -122 A10 10 0 0 0 -80 -102" fill="' + p.white + '"/><circle cx="-82" cy="-112" r="3" fill="' + p.ink + '"/></g>', 1);
    const inside = whole((p) => {
      let s = '<g ' + ST(k, p.ink) + '><rect x="-66" y="-216" width="132" height="94" rx="8" fill="' + p.canvas + '"/>';
      [-42, -14, 14, 42].forEach((x, i) => (s += '<g transform="translate(' + x + " " + (-126 + (i % 2) * 3) + ")" + '">' + A.orderSlip(k, p, 26, 64 - (i % 2) * 8) + "</g>"));
      return s + "</g>";
    }, 2);
    const frontA = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-66" y="-216" width="132" height="94" rx="8" fill="' + p.white + '"/><rect x="-28" y="-180" width="56" height="11" rx="5" fill="' + p.ink + '"/><rect x="-20" y="-204" width="40" height="13" rx="3" fill="' + p.white + '" stroke="' + p.ink2 + '"/></g>', 4);
    const frontB = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-66" y="-216" width="132" height="94" rx="8" fill="' + p.milk + '"/></g>', 4);
    S.init(frontB.el, { opacity: 0 });
    Object.assign(H, { k, kind: "drawer" });
    const hinge = X.y(-122), opens = stateLine(false);
    let lifted = null;
    H.open = (f, q) => {
      opens.push(f - 10, "opening"); opens.push(f, true);
      if (slips[0] && !(q && q.lift === false)) {
        if (!lifted) lifted = S.orderSlip({ x: o.x - 14 * k, y: o.y - 150 * k, text: slips[0], size: o.slipSize || 44, parent: H.parent, z: H.z + 2, hidden: true });
        const ly = o.y - 236 * k + lifted.sh * 0.4;
        S.set(lifted.body, f - 9, { opacity: 1 });
        arrive(S, lifted.body, f, "maskUp", { dur: 9 });
        lifted.moveTo(f - 9, f, { y: ly, r: -6 }, { ease: "out3" });
        H.lifted = lifted;
      }
      return H;
    };
    H.close = (f) => { opens.push(f - 8, "closing"); opens.push(f, false); if (lifted) lifted.out(f - 6, "flip", { dur: 4 }); return H; };
    S.later(() => S.each((f) => {
      let a = 0, prev = { s: false, f: -1e9 };
      for (const e of opens.ev) {
        if (f < e[0]) { if (e[1] === true && prev.s === "opening") a = clamp01((f - prev.f) / (e[0] - prev.f)); else if (e[1] === false && prev.s === "closing") a = 1 - clamp01((f - prev.f) / (e[0] - prev.f)); break; }
        prev = { s: e[1], f: e[0] }; a = e[1] === true ? 1 : e[1] === false ? 0 : a;
      }
      const c = Math.cos(EASE.inOut2(a) * Math.PI * 0.8);
      const show = c >= 0 ? frontA : frontB, hide = c >= 0 ? frontB : frontA;
      show.el.style.opacity = "1"; hide.el.style.opacity = "0";
      [frontA.el, frontB.el].forEach((e) => { e.style.transformOrigin = "0px " + hinge.toFixed(1) + "px"; e.style.transform = "scaleY(" + Math.max(0.04, Math.abs(c)).toFixed(4) + ")" + (c < 0 ? " scaleY(-1)" : ""); });
    }));
    H.drop = (f, q) => {
      const s = S.progSlip({ x: o.x, y: o.y - 300 * k, h: 50 * k, parent: H.parent, z: H.z - 1, hidden: true });
      s.art.svg.innerHTML = ""; B.svgFrag(s.art.svg, '<g transform="scale(' + r2(72 / 30) + ') translate(0 2)">' + A.orderSlip(((50 * k) / 96) * (72 / 30), PAL, 28, 38) + "</g>"); // stroke for the drawn scale
      S.set(s.body, f - 12, { opacity: 1 }); s.moveTo(f - 12, f, { y: o.y - 200 * k }, { ease: "in2" }); S.set(s.body, f, { opacity: 0 });
      return H;
    };
    H.socket = (f) => H.pt(X.x(-90), X.y(-112), f);
    // cables: one per plug(), drawn from the drawer's socket to the box's
    const cables = [];
    let greyF = Infinity;
    H.plug = (f, box, q) => {
      const d = (q && q.dur) || 12, cb = { box, f0: f - d, f1: f - 2, f, end: Infinity, endA: Infinity };
      const s = sv("svg", { class: "bb-svg", width: 10, height: 10, viewBox: "0 0 10 10" }, H.parent);
      s.style.zIndex = String(Math.max(H.z, box.z || 6) + 1); s.style.left = "0px"; s.style.top = "0px";
      cb.path = sv("path", { d: "M0 0", fill: "none", stroke: C.ink, "stroke-width": 8 * Math.max(0.6, k), "stroke-linecap": "round" }, s);
      cb.head = sv("rect", { width: 16 * k, height: 12 * k, rx: 3 * k, fill: C.ink }, s);
      cb.svg = s; cables.push(cb); H.cable = cb;
      box.bump(f, { a: 0.04, dur: 6 });
      return H;
    };
    H.unplug = (f) => { const cb = cables[cables.length - 1]; if (cb) { cb.endA = f - 8; cb.end = f; } return H; };
    const curve = (a, b) => [a, { x: a.x - 70 * k, y: a.y + 70 * k }, { x: b.x + 60 * k, y: b.y + 70 * k }, b];
    const bez = (P, t) => { const u = 1 - t; return { x: u * u * u * P[0].x + 3 * u * u * t * P[1].x + 3 * u * t * t * P[2].x + t * t * t * P[3].x, y: u * u * u * P[0].y + 3 * u * u * t * P[1].y + 3 * u * t * t * P[2].y + t * t * t * P[3].y }; };
    H.cableAt = (t, f) => { const cb = cables[cables.length - 1]; return bez(curve(H.socket(f), cb.box.socketPt(f)), t); };
    S.later(() => S.each((f) => cables.forEach((cb) => {
      let t = f < cb.f0 ? 0 : f < cb.f1 ? EASE.out2((f - cb.f0) / (cb.f1 - cb.f0)) : 1;
      if (f >= cb.endA) t = 1 - clamp01((f - cb.endA) / Math.max(1, cb.end - cb.endA));
      if (t <= 0.001) { cb.svg.style.display = "none"; return; }
      cb.svg.style.display = "";
      const P = curve(H.socket(f), cb.box.socketPt(f)), n = 24, pts = [];
      for (let i = 0; i <= n; i++) pts.push(bez(P, (i / n) * t));
      const xs = pts.map((q) => q.x), ys = pts.map((q) => q.y), x0 = Math.min(...xs) - 20, y0 = Math.min(...ys) - 20, w = Math.max(...xs) - x0 + 20, h = Math.max(...ys) - y0 + 20;
      cb.svg.setAttribute("width", w.toFixed(1)); cb.svg.setAttribute("height", h.toFixed(1)); cb.svg.setAttribute("viewBox", x0.toFixed(1) + " " + y0.toFixed(1) + " " + w.toFixed(1) + " " + h.toFixed(1));
      cb.svg.style.left = x0.toFixed(1) + "px"; cb.svg.style.top = y0.toFixed(1) + "px";
      cb.path.setAttribute("d", "M" + pts.map((q) => q.x.toFixed(1) + " " + q.y.toFixed(1)).join(" L"));
      const e = pts[pts.length - 1], click = f >= cb.f && f < cb.f + 3 ? -3 * k : 0;
      cb.head.setAttribute("x", (e.x - 8 * k + click).toFixed(1)); cb.head.setAttribute("y", (e.y - 6 * k).toFixed(1));
      const g = f >= greyF ? C.ink2 : C.ink; cb.path.setAttribute("stroke", g); cb.head.setAttribute("fill", g);
    })));
    H.takeSlips = (f0, f1, box, q) => {
      const n = (q && q.n) || 3, d = 10;
      const toks = [];
      for (let i = 0; i < n; i++) {
        const fa = f0 + Math.round(((f1 - d - f0) * i) / Math.max(1, n - 1)), fb = fa + d;
        const t = S.progSlip({ x: 0, y: 0, h: 34 * k, parent: H.parent, z: H.z + 3, hidden: true });
        t.art.svg.innerHTML = ""; B.svgFrag(t.art.svg, '<g transform="scale(' + r2(72 / 26) + ')">' + A.orderSlip(((34 * k) / 96) * (72 / 26), PAL, 22, 30) + "</g>");
        S.set(t.body, fa, { opacity: 1 }); S.set(t.body, fb, { opacity: 0 });
        t.M.seg({ f0: fa, f1: fb, fn: (st, u, f) => { const p = H.cableAt(1 - EASE.inOut2(u), f); return Object.assign({}, st, { x: p.x, y: p.y + 10 * k }); } });
        toks.push(t);
      }
      return toks;
    };
    H.grey = (f) => { [cab, inside, frontA, frontB].forEach((P) => P.grey(f)); greyF = f; if (lifted) lifted.grey(f); return H; };
    H.top = (f) => H.pt(X.x(0), X.y(-240), f);
    return H;
  });

  // ================================================================ 5. the safe (secrets)
  // S.safe({x, y (ground), w: 200, node: {line: "order"} | false, name, nameSize: 48, z}) - a milk-tea safe with a white
  // door (dial, spoked handle, hinges) and a status lamp on top; inside, a key on a shelf.
  // .pop(f) (as a station: picture rises, plate flips) ; .open(f) the door swings open about its hinge ON f ; .close(f) ;
  // .check(f, box, ok) the box shows its pass, the lamp answers (green opens the door, red refuses with a rattle) ON f ;
  // .refuse(f) ; .swap(f) the old key slides out and a new one slides in ON f ; .strikeOld(f) red strike across the old key
  // ; .lamp(f, c) ; .grey(f)
  reg("safe", function (S, o) {
    o = o || {};
    const k = (o.w || 200) / 200, VB = "-200 -222 400 228", W = 400 * k, Hh = 228 * k, X = R(-200, -222, k);
    const H = base(S, o, { w: W, h: Hh, ax: 200 * k, ay: 222 * k });
    const whole = (fn, z) => part(S, H.body, { w: W, h: Hh, vb: VB, fn, z });
    const shell = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-84" y="-12" width="26" height="12" rx="3" fill="' + p.ink + '"/><rect x="58" y="-12" width="26" height="12" rx="3" fill="' + p.ink + '"/>' +
      '<rect x="-100" y="-202" width="200" height="192" rx="14" fill="' + p.milk + '"/><rect x="-84" y="-188" width="168" height="164" rx="8" fill="' + p.canvas + '"/>' +
      '<rect x="-84" y="-92" width="168" height="10" fill="' + p.milk + '"/></g>', 1);
    const keyOld = whole((p) => '<g transform="translate(0 -122)">' + A.key(k, p, p.milk) + "</g>", 2);
    const keyNew = whole((p) => '<g transform="translate(0 -122)">' + A.key(k, p, p.matcha) + "</g>", 2);
    S.init(keyNew.el, { opacity: 0 });
    const doorF = whole((p) => {
      let s = '<g ' + ST(k, p.ink) + '><rect x="-84" y="-188" width="168" height="164" rx="8" fill="' + p.white + '"/>' +
        '<rect x="-92" y="-168" width="12" height="26" rx="3" fill="' + p.ink + '"/><rect x="-92" y="-70" width="12" height="26" rx="3" fill="' + p.ink + '"/>' +
        '<circle cx="-24" cy="-106" r="34" fill="' + p.white + '"/><circle cx="-24" cy="-106" r="10" fill="' + p.ink + '"/>';
      for (let i = 0; i < 8; i++) { const a = (i * Math.PI) / 4; s += '<path d="M' + r2(-24 + Math.cos(a) * 22) + " " + r2(-106 + Math.sin(a) * 22) + " L" + r2(-24 + Math.cos(a) * 29) + " " + r2(-106 + Math.sin(a) * 29) + '" fill="none" stroke="' + p.ink2 + '"/>'; }
      for (let i = 0; i < 3; i++) { const a = (i * 2 * Math.PI) / 3 - Math.PI / 2; s += '<path d="M44 -106 L' + r2(44 + Math.cos(a) * 24) + " " + r2(-106 + Math.sin(a) * 24) + '" fill="none" stroke-width="' + tw(k, 5) + '"/><circle cx="' + r2(44 + Math.cos(a) * 24) + '" cy="' + r2(-106 + Math.sin(a) * 24) + '" r="5" fill="' + p.milk + '"/>'; }
      return s + '<circle cx="44" cy="-106" r="7" fill="' + p.ink + '"/></g>';
    }, 4);
    const doorB = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-84" y="-188" width="168" height="164" rx="8" fill="' + p.milk + '"/><rect x="-70" y="-172" width="140" height="132" rx="6" fill="none" stroke="' + p.ink2 + '"/></g>', 4);
    S.init(doorB.el, { opacity: 0 });
    const lamp = whole(() => '<path class="sf-lamp" d="M42 -201 A14 14 0 0 1 70 -201 Z" fill="' + C.ink2 + '" ' + ST(k, C.ink) + "/>", 5);
    Object.assign(H, { k, kind: "safe" });
    let node = null, plate = null;
    if (o.node) {
      const lc = B.col(o.node.line || "order");
      node = sv("svg", { class: "bb-svg", width: 72, height: 72, viewBox: "-36 -36 72 72" }, H.body);
      node.style.left = px(H.ax - 36); node.style.top = px(H.ay - 36); node.style.zIndex = "6";
      sv("circle", { r: 24, fill: C.white, stroke: lc, "stroke-width": 8 }, node);
    }
    if (o.name) plate = signPlate(S, H.body, o.name, o.nameSize || 48, o.band || "order", { x: H.ax, y: H.ay + (node ? 54 : 14), anchor: "top", z: 7 });
    const doorL = stateLine(false), lampL = stateLine(o.lamp || "off");
    let greyF = Infinity;
    H.open = (f) => { doorL.push(f - 10, "opening"); doorL.push(f, true); return H; };
    H.close = (f) => { doorL.push(f - 8, "closing"); doorL.push(f, false); return H; };
    H.lamp = (f, c) => { lampL.push(f, c); return H; };
    H.refuse = (f) => { lampL.push(f, "red"); H.shake(f + 8, { amp: 5 * k, dur: 10 }); return H; };
    H.check = (f, box, ok, q) => {
      if (box && box.pass) box.pass(f - 10, { side: (q && q.side) || 1 });
      if (ok) { lampL.push(f, "green"); H.open(f + 10); } else { H.refuse(f); if (box && box.passStrike) box.passStrike(f); }
      return H;
    };
    H.swap = (f) => {
      S.tween(keyOld.el, f - 16, f - 8, { x: 0, y: 0 }, { x: 170 * k, y: 106 * k }, "power2.inOut");
      S.tween(keyOld.el, f - 8, f - 4, { rotation: 0 }, { rotation: 8 }, "power2.out");
      S.set(keyNew.el, f - 10, { opacity: 1 });
      S.tween(keyNew.el, f - 10, f, { x: 190 * k }, { x: 0 }, "expo.out");
      H._oldKey = { x: X.x(170), y: X.y(-16) };
      return H;
    };
    H.strikeOld = (f) => {
      const c = H._oldKey || { x: X.x(0), y: X.y(-122) };
      const s = part(S, H.body, { w: W, h: Hh, vb: VB, z: 9, fn: () => '<path d="M' + (c.x / k - 200 - 46) + " " + (c.y / k - 222 + 22) + " L" + (c.x / k - 200 + 52) + " " + (c.y / k - 222 - 24) + '" stroke="' + C.red + '" stroke-width="' + sw(k, 12) + '" stroke-linecap="round"/>' });
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 });
      return H;
    };
    H.pop = (f) => { arrive(S, H.body, f + 4, "maskUp", { dur: 12 }); if (node) arrive(S, node, f, "pop", { dur: 8 }); if (plate) arrive(S, plate, f + 9, "flip", { dur: 9 }); return H; };
    H.grey = (f) => { [shell, keyOld, keyNew, doorF, doorB].forEach((P) => P.grey(f)); greyF = f; greyPlate(S, plate, f); return H; };
    H.keyPt = (f) => H.pt(X.x(0), X.y(-122), f);
    S.later(() => {
      const lp = lamp.all(".sf-lamp")[0], hx = X.x(-84);
      S.each((f) => {
        let a = 0, prev = { s: false, f: -1e9 };
        for (const e of doorL.ev) {
          if (f < e[0]) { if (e[1] === true && prev.s === "opening") a = EASE.out3(clamp01((f - prev.f) / (e[0] - prev.f))); else if (e[1] === false && prev.s === "closing") a = 1 - EASE.in2(clamp01((f - prev.f) / (e[0] - prev.f))); break; }
          prev = { s: e[1], f: e[0] }; a = e[1] === true ? 1 : e[1] === false ? 0 : a;
        }
        const c = Math.cos(a * Math.PI * (125 / 180));
        doorF.el.style.opacity = c >= 0 ? "1" : "0"; doorB.el.style.opacity = c >= 0 ? "0" : "1";
        [doorF.el, doorB.el].forEach((e) => { e.style.transformOrigin = hx.toFixed(1) + "px 0px"; e.style.transform = "scaleX(" + (c >= 0 ? Math.max(0.03, c) : -Math.max(0.03, -c)).toFixed(4) + ")"; });
        lp.setAttribute("fill", f >= greyF ? C.rule : lampOf(lampL.at(f)));
      });
    });
    return H;
  });

  // ================================================================ 6. the directory board (DNS)
  // S.dirBoard({x, y (top-left), rows: [[name, addr]...], addrs: [every address it will show], g: 52, title: [line1,
  // line2], titleSize: 56, filled: true, hang: false, z}) - the board's look (ink plate, tangerine band, flap cells): a
  // name cell, an arrow, an address cell per row. .fill(f, {stagger: 3}) cells flip from blank to text, the first ON f
  // (the signature cascade) ; .light(f, i) / .unlight(f, i) row i flips to the yellow highlight ; .answer(f, i, addr)
  // the address flaps to a new value (lit) ; .title(f) the title plate flips down onto the board ;
  // .ask(f, {x, y}, i, {dur}) a dotted request line draws from a point to row i, arriving ON f ; .reply(f, i, {x, y})
  // from row i on to the target ; .rowPt(i, "left" | "right") ; .w .h
  reg("dirBoard", function (S, o) {
    const g = o.g || 52, rows = o.rows || [], th = Math.round(g * 1.5), gap = Math.round(g * 0.22), pad = Math.round(g * 0.34), band = Math.round(g * 0.12);
    const nw = flapW(rows.map((r) => r[0]), g), aw = flapW(rows.map((r) => r[1]).concat(o.addrs || []), g), arw = Math.round(g * 1.1);
    const W = pad + nw + gap + arw + gap + aw + pad, Hh = band + pad + rows.length * th + (rows.length - 1) * gap + pad;
    const H = base(S, o, { w: W, h: Hh, ax: 0, ay: 0 });
    const plate = mk("div", "bb-abs", H.body, { width: px(W), height: px(Hh), background: C.ink, borderRadius: "18px", overflow: "hidden" });
    mk("i", "bb-abs", plate, { width: px(W), height: px(band), background: B.col(o.band || "order") });
    if (o.hang) [0.22, 0.78].forEach((u) => mk("i", "bb-abs", H.body, { left: px(W * u), top: px(-1400), width: "3px", height: "1400px", background: C.ink }));
    const cells = rows.map((r, i) => {
      const y = band + pad + i * (th + gap), filled = o.filled !== false;
      const a = flapCell(S, H.body, { x: pad, y, w: nw, h: th, size: g, text: filled ? r[0] : "", kind: "n", z: 2 });
      const b = flapCell(S, H.body, { x: pad + nw + gap + arw + gap, y, w: aw, h: th, size: g, text: filled ? r[1] : "", kind: "n", z: 2 });
      const ar = sv("svg", { class: "bb-svg", width: arw, height: th, viewBox: "0 0 " + arw + " " + th }, H.body);
      ar.style.left = px(pad + nw + gap); ar.style.top = px(y); ar.style.zIndex = "2";
      sv("path", { d: "M" + arw * 0.12 + " " + th / 2 + " H" + arw * 0.86 + " M" + arw * 0.6 + " " + (th / 2 - g * 0.3) + " L" + arw * 0.88 + " " + th / 2 + " L" + arw * 0.6 + " " + (th / 2 + g * 0.3), fill: "none", stroke: C.white, "stroke-width": Math.max(5, g * 0.12), "stroke-linecap": "round", "stroke-linejoin": "round" }, ar);
      return { a, b, y, text: r.slice(), lit: false };
    });
    Object.assign(H, { kind: "dirBoard", cells, W, H2: Hh, g });
    H.w = W; H.h = Hh;
    H.fill = (f, q) => { const stg = (q && q.stagger) || 3; let j = 0; cells.forEach((c) => { c.a.flip(f + j++ * stg, c.text[0]); c.b.flip(f + j++ * stg, c.text[1]); }); return H; };
    H.light = (f, i) => { const c = cells[i]; c.a.flip(f, c.text[0], "hl"); c.b.flip(f + 2, c.text[1], "hl"); c.lit = true; return H; };
    H.unlight = (f, i) => { const c = cells[i]; c.a.flip(f, c.text[0], "n"); c.b.flip(f + 2, c.text[1], "n"); c.lit = false; return H; };
    H.answer = (f, i, addr, q) => { const c = cells[i]; c.text[1] = addr; c.b.flip(f, addr, q && q.hl === false ? "n" : "hl"); if (!c.lit && !(q && q.hl === false)) { c.a.flip(f - 2, c.text[0], "hl"); c.lit = true; } return H; };
    H.rowPt = (i, side) => { const c = cells[i], p = H.pos(0); return { x: p.x + (side === "right" ? W : 0), y: p.y + c.y + th / 2 }; };
    if (o.title) {
      const ts = o.titleSize || 56, t2 = Math.max(40, Math.round(ts * 0.72)), bw = Math.max(10, ts * 0.24), w1 = textW(o.title[0], ts, 900, 0.02), w2 = o.title[1] ? textW(o.title[1], t2, 900, 0.02) : 0;
      const pw = bw + ts * 0.42 + Math.max(w1, w2) + ts * 0.5, ph = o.title[1] ? ts * 0.25 + ts + ts * 0.16 + t2 + ts * 0.3 : ts * 1.5;
      const tp = mk("div", "bb-abs", H.body, { left: px(pad), top: px(-ph - 8), width: px(pw), height: px(ph), background: C.ink, borderRadius: "10px", overflow: "hidden", zIndex: "3" });
      mk("i", "bb-abs", tp, { width: px(bw), height: px(ph), background: B.col(o.titleBand || "order") });
      txt(tp, o.title[0], { x: bw + ts * 0.42, y: ts * 0.25, size: ts, color: C.white });
      if (o.title[1]) txt(tp, o.title[1], { x: bw + ts * 0.42, y: ts * 0.25 + ts + ts * 0.16, size: t2, color: C.white });
      S.init(tp, { opacity: 0 });
      H.titleEl = tp; H.titleH = ph;
      H.title = (f) => { arrive(S, tp, f, "flip", { dur: 9 }); return H; };
    }
    // dotted request lines (ink dots), drawn from a to b arriving ON f
    const dotted = (f, a, b, d) => {
      const x0 = Math.min(a.x, b.x) - 12, y0 = Math.min(a.y, b.y) - 12, w = Math.abs(a.x - b.x) + 24, h = Math.abs(a.y - b.y) + 24;
      const s = sv("svg", { class: "bb-svg", width: w, height: h, viewBox: x0 + " " + y0 + " " + w + " " + h }, H.parent);
      s.style.left = px(x0); s.style.top = px(y0); s.style.zIndex = String(H.z + 1);
      s.setAttribute("data-layout-allow-overflow", "");
      const L = Math.hypot(b.x - a.x, b.y - a.y), gp = 18, nd = Math.floor(L / gp) + 1;
      const p = sv("path", { d: "M" + a.x + " " + a.y + " L" + b.x + " " + b.y, fill: "none", stroke: C.ink, "stroke-width": 9, "stroke-linecap": "round", "stroke-dasharray": "0 " + gp }, s);
      S.init(s, { opacity: 0 }); S.set(s, f - d, { opacity: 1 });
      S.tween(p, f - d, f, { attr: { "stroke-dasharray": "0 " + gp + " 0 100000" } }, { attr: { "stroke-dasharray": "0 " + gp } }, "none");
      S.each((ff) => { const u = clamp01((ff - (f - d)) / d), m = Math.floor(EASE.out2(u) * (nd - 1)); let str = ""; for (let i = 0; i <= m; i++) str += "0 " + gp + " "; p.setAttribute("stroke-dasharray", str + "0 100000"); });
      return s;
    };
    // the lines attach to the side of the row nearer the other end (they never cross the board)
    const side = (pt) => (pt.x > H.pos(0).x + W / 2 ? "right" : "left");
    H.ask = (f, from, i, q) => dotted(f, from, H.rowPt(i, (q && q.side) || side(from)), (q && q.dur) || 12);
    H.reply = (f, i, to, q) => dotted(f, H.rowPt(i, (q && q.side) || side(to)), to, (q && q.dur) || 12);
    return H;
  });

  // ================================================================ 7. machines
  // ---------------------------------------------------------------- the laptop
  // S.laptop({x, y (ground), w: 320, stage: false, z}) - ink bezel, white screen, milk-tea base (stage: a light outline
  // bezel; the screen is a stage for boxes: .screenRect(f)). .open(f) the lid unfolds from the base ON f ; .close(f) ;
  // .mark(f, "tick" | "cross", {color}) a big mark draws on the screen ON f ; .text(f, str, {size: 44}) a line under it ;
  // .battery(f0, f1, {from: 1, to: 0}) the battery mark drains (green, then yellow under half, red under a fifth) ;
  // .grey(f, [props]) the screen goes off and everything on it greys
  reg("laptop", function (S, o) {
    o = o || {};
    const k = (o.w || 320) / 320, VB = "-170 -222 340 228", W = 340 * k, Hh = 228 * k, X = R(-170, -222, k);
    const H = base(S, o, { w: W, h: Hh, ax: 170 * k, ay: 222 * k, z: o.z == null ? 4 : o.z });
    const whole = (parent, fn, z) => part(S, parent, { w: W, h: Hh, vb: VB, fn, z });
    const stage = !!o.stage;
    const baseP = whole(H.body, (p) => '<g ' + ST(k, p.ink) + '><path d="M-162 -26 H162 L150 -3 Q148 1 144 1 H-144 Q-148 1 -150 -3 Z" fill="' + (stage ? p.white : p.milk) + '"/><path d="M-26 -26 V-19 H26 V-26" fill="none"/></g>', 1);
    const lidW = mk("div", "bb-abs", H.body, { width: px(W), height: px(Hh), zIndex: "2" });
    S.init(lidW, { transformOrigin: "0px " + px(X.y(-26)) });
    const lid = whole(lidW, (p) => '<g ' + ST(k, p.ink) + '><rect x="-146" y="-214" width="292" height="190" rx="12" fill="' + (stage ? p.white : p.ink) + '"/><rect x="-132" y="-202" width="264" height="164" rx="6" fill="' + (stage ? p.canvas : p.white) + '"/></g>', 1);
    const scr = mk("div", "bb-abs", lidW, { width: px(W), height: px(Hh), zIndex: "2" });
    Object.assign(H, { k, kind: "laptop", lidEl: lidW, screen: scr });
    let markP = null, textEl = null, batt = null, greyF = Infinity;
    H.open = (f) => { S.tween(lidW, f - 10, f, { scaleY: 0.06 }, { scaleY: 1 }, "back.out(1.3)"); return H; };
    H.close = (f) => { S.tween(lidW, f - 7, f, { scaleY: 1 }, { scaleY: 0.06 }, "power3.in"); return H; };
    H.mark = (f, kind, q) => {
      const cy = q && q.centre ? -120 : -142, c = kind === "cross" ? C.red : (q && q.color ? B.col(q.color) : C.green);
      if (markP) S.set(markP.el, f - 6, { opacity: 0 });
      markP = whole(scr, () => '<g transform="translate(0 ' + cy + ')">' + (kind === "cross" ? A.cross(k, c, 74) : A.tick(k, c, 74)) + "</g>", 2);
      const pth = markP.all("path");
      S.init(markP.el, { opacity: 0 }); S.set(markP.el, f - 6, { opacity: 1 });
      S.tween(pth, f - 6, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.out");
      return H;
    };
    H.text = (f, str, q) => {
      const size = (q && q.size) || 44;
      if (textEl) S.set(textEl, f - 6, { opacity: 0 });
      textEl = txt(scr, str, { x: X.x(0), y: X.y(-74) - size / 2, size, center: true, z: 3 });
      arrive(S, textEl, f, "mask", { dur: 8 });
      return H;
    };
    H.battery = (f0, f1, q) => {
      q = q || {};
      if (!batt) {
        batt = whole(scr, (p) => '<g ' + ST(k, p.ink) + '><rect x="62" y="-194" width="56" height="28" rx="5" fill="' + p.white + '"/><rect x="118" y="-185" width="6" height="10" rx="2" fill="' + p.ink + '"/><rect class="bt-fill" x="66" y="-190" width="48" height="20" rx="3" fill="' + C.green + '" stroke="none"/></g>', 4);
        batt.drains = [];
      }
      batt.drains.push([f0, f1, q.from == null ? 1 : q.from, q.to == null ? 0 : q.to]);
      return H;
    };
    H.screenRect = (f) => { const a = H.pt(X.x(-132), X.y(-202), f), b = H.pt(X.x(132), X.y(-38), f); return { x: a.x, y: a.y, w: b.x - a.x, h: b.y - a.y }; };
    H.grey = (f, props) => { [baseP, lid].forEach((P) => P.grey(f)); greyF = f; if (markP) S.set(markP.el, f, { opacity: 0 }); if (textEl) S.set(textEl, f, { color: C.ink2 }); (props || []).forEach((p) => p && p.grey && p.grey(f)); return H; };
    S.later(() => {
      if (!batt) return;
      const fills = batt.all(".bt-fill");
      S.each((f) => {
        let v = batt.drains[0][2];
        for (const d of batt.drains) { if (f < d[0]) break; v = lerp(d[2], d[3], clamp01((f - d[0]) / Math.max(1, d[1] - d[0]))); }
        const c = f >= greyF ? C.rule : v > 0.5 ? C.green : v > 0.2 ? C.yellow : C.red;
        fills.forEach((e) => { e.setAttribute("width", Math.max(0.01, 48 * v).toFixed(2)); e.setAttribute("fill", c); });
      });
    });
    return H;
  });

  // ---------------------------------------------------------------- the server rack (unit 1's machine-room rack)
  // S.rack({x, y (ground), w: 150, h: 260, name, nameSize: 48, shelf: false, z}) - white cabinet, ink top band, units with
  // matcha LEDs, two feet; name plate above. shelf: the top unit is an open shelf (.shelfPt(f): its floor centre).
  // .fail(f) a red strike across it, LEDs dead (hard hit ON f) ; .mark(f, "tick" | "cross") ; .name(f, text) ; .grey(f)
  A.rack = (p, w, h, shelf) => {
    let s = '<g ' + ST(1, p.ink) + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="12" fill="' + p.white + '"/><rect x="2" y="2" width="' + (w - 4) + '" height="26" rx="10" fill="' + p.ink + '"/>';
    let y0 = 40;
    if (shelf) { s += '<rect x="16" y="38" width="' + (w - 32) + '" height="74" rx="6" fill="' + p.canvas + '"/>'; y0 = 124; }
    const n = Math.floor((h - y0 - 30) / 40);
    for (let i = 0; i < n; i++) {
      const y = y0 + i * 40;
      s += '<rect x="20" y="' + y + '" width="' + (w - 40) + '" height="30" rx="5" fill="' + p.canvas + '"/>';
      s += '<path d="M34 ' + (y + 15) + " H" + (w * 0.5) + '" fill="none" stroke="' + p.ink2 + '" stroke-width="5"/>';
      s += '<circle class="rk-led" cx="' + (w - 40) + '" cy="' + (y + 15) + '" r="7" fill="' + p.matcha + '"/>';
    }
    return s + '<rect x="24" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + p.ink + '"/><rect x="' + (w - 74) + '" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + p.ink + '"/></g>';
  };
  reg("rack", function (S, o) {
    o = o || {};
    const w = o.w || 150, h = o.h || 260;
    const H = base(S, o, { w: w + 8, h: h + 18, ax: w / 2 + 4, ay: h + 14, z: o.z == null ? 4 : o.z });
    const VB = "-4 -2 " + (w + 8) + " " + (h + 18);
    const P = part(S, H.body, { w: w + 8, h: h + 18, vb: VB, fn: (p) => A.rack(p, w, h, o.shelf) });
    Object.assign(H, { kind: "rack", art: P });
    const nsz = o.nameSize || 48;
    let plate = null; const plates = [];
    const mkPlate = (t) => { const wp = signPlate(S, H.body, t, nsz, o.band || "order", { x: w / 2 + 4, y: -12, anchor: "bottom", z: 5 }); plates.push(wp); plate = wp; return wp; };
    if (o.name) mkPlate(o.name);
    H.name = (f, t) => { const prev = plate, wp = mkPlate(t); arrive(S, wp, f, "flip", { dur: 9 }); if (prev) S.set(prev, f - 2, { opacity: 0 }); return H; };
    H.fail = (f) => {
      const s = part(S, H.body, { w: w + 8, h: h + 18, vb: VB, z: 6, fn: () => '<path d="M-10 ' + (h + 6) + " L" + (w + 10) + ' 6" stroke="' + C.red + '" stroke-width="14" stroke-linecap="round"/>' });
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 });
      const leds = P.all(".rk-led"); if (leds.length) S.set(leds, f, { attr: { fill: C.rule } });
      return H;
    };
    H.mark = (f, kind) => {
      const r = Math.min(w * 0.3, 52), c = kind === "cross" ? C.red : C.green;
      const s = part(S, H.body, { w: w + 8, h: h + 18, vb: VB, z: 6, fn: (p) => '<g transform="translate(' + w / 2 + " " + h * 0.52 + ')"><circle r="' + r + '" fill="' + p.white + '" ' + ST(1, p.ink, 4) + "/>" + (kind === "cross" ? A.cross(1, c, r * 1.3) : A.tick(1, c, r * 1.3)) + "</g>" });
      S.init(s.el, { opacity: 0 }); S.set(s.el, f - 6, { opacity: 1 });
      S.tween(s.all("path"), f - 5, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.out");
      return H;
    };
    H.shelfPt = (f) => H.pt(w / 2 + 4, 112 + 2, f);
    H.grey = (f) => { P.grey(f); plates.forEach((wp) => greyPlate(S, wp, f)); return H; };
    return H;
  });

  // ---------------------------------------------------------------- a machine outline
  // S.machine({x, y (top-left), w, h, fill: "none" | "white", z: 3}) - a rounded outline with an ink top band (three
  // lights) and two feet; it holds boxes and a drawer drawn above it. .draw(f) the outline draws round ON f ;
  // .fail(f, [props]) a red strike across the whole machine and everything in it greys (hard hit ON f) ; .grey(f) ; .rect()
  reg("machine", function (S, o) {
    const w = o.w, h = o.h, VB = "-6 -6 " + (w + 12) + " " + (h + 22);
    const H = base(S, o, { w: w + 12, h: h + 22, ax: 6, ay: 6, z: o.z == null ? 3 : o.z });
    const L = 2 * (w + h) - (8 - 2 * Math.PI) * 18;
    const P = part(S, H.body, { w: w + 12, h: h + 22, vb: VB, fn: (p) => '<g ' + ST(1, p.ink) + '>' +
      '<rect class="mc-ol" x="0" y="0" width="' + w + '" height="' + h + '" rx="18" fill="' + (o.fill === "white" ? p.white : "none") + '" pathLength="100" stroke-dasharray="100 200"/>' +
      '<g class="mc-band"><rect x="8" y="8" width="' + (w - 16) + '" height="22" rx="8" fill="' + p.ink + '"/><circle cx="' + (w - 26) + '" cy="19" r="4" fill="' + p.white + '" stroke="none"/><circle cx="' + (w - 42) + '" cy="19" r="4" fill="' + p.white + '" stroke="none"/><circle cx="' + (w - 58) + '" cy="19" r="4" fill="' + p.white + '" stroke="none"/></g>' +
      '<g class="mc-feet"><rect x="' + w * 0.12 + '" y="' + h + '" width="' + Math.min(70, w * 0.16) + '" height="12" rx="4" fill="' + p.ink + '"/><rect x="' + (w * 0.88 - Math.min(70, w * 0.16)) + '" y="' + h + '" width="' + Math.min(70, w * 0.16) + '" height="12" rx="4" fill="' + p.ink + '"/></g></g>' });
    Object.assign(H, { kind: "machine", art: P, L });
    H.draw = (f, q) => {
      const d = (q && q.dur) || 14;
      S.tween(P.all(".mc-ol"), f - d, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.inOut");
      S.init(P.all(".mc-band, .mc-feet"), { opacity: 0 }); S.set(P.all(".mc-band, .mc-feet"), f - 4, { opacity: 1 });
      return H;
    };
    H.fail = (f, props) => {
      const s = part(S, H.body, { w: w + 12, h: h + 22, vb: VB, z: 8, fn: () => '<path d="M' + w * 0.06 + " " + h * 0.94 + " L" + w * 0.94 + " " + h * 0.06 + '" stroke="' + C.red + '" stroke-width="16" stroke-linecap="round"/>' });
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 });
      P.grey(f); (props || []).forEach((p) => p && p.grey && p.grey(f));
      return H;
    };
    H.grey = (f, props) => { P.grey(f); (props || []).forEach((p) => p && p.grey && p.grey(f)); return H; };
    H.rect = () => ({ x: o.x, y: o.y, w, h });
    return H;
  });
  // S.machineGrid({x, y, cols: 5, rows: 4, cw: 150, ch: 104, gap: 34, z}) - twenty small machine outlines.
  // .pop(f, {stagger: 5}) row r pops in (from oversize) ON f + r * stagger ; .fail(i, f) machine i: red strike, greys ;
  // .cell(i) {x, y, w, h} (parent px) ; .top(i) its top centre (where boxes hover)
  reg("machineGrid", function (S, o) {
    const cols = o.cols || 5, rows = o.rows || 4, cw = o.cw || 150, ch = o.ch || 104, gap = o.gap == null ? 34 : o.gap;
    const W = cols * cw + (cols - 1) * gap, Hh = rows * ch + (rows - 1) * (gap + 10);
    const H = base(S, o, { w: W + 20, h: Hh + 30, ax: 10, ay: 10, z: o.z == null ? 3 : o.z });
    const cells = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const x = 10 + c * (cw + gap), y = 10 + r * (ch + gap + 10);
      const P = part(S, H.body, { x: x - 4, y: y - 4, w: cw + 8, h: ch + 18, vb: "-4 -4 " + (cw + 8) + " " + (ch + 18), fn: (p) => '<g ' + ST(1, p.ink) + '><rect x="0" y="0" width="' + cw + '" height="' + ch + '" rx="12" fill="' + p.white + '"/>' +
        '<rect x="6" y="6" width="' + (cw - 12) + '" height="16" rx="6" fill="' + p.ink + '"/><circle cx="' + (cw - 20) + '" cy="14" r="3" fill="' + p.white + '" stroke="none"/><circle cx="' + (cw - 32) + '" cy="14" r="3" fill="' + p.white + '" stroke="none"/>' +
        '<rect x="' + cw * 0.14 + '" y="' + ch + '" width="' + cw * 0.18 + '" height="9" rx="3" fill="' + p.ink + '"/><rect x="' + cw * 0.68 + '" y="' + ch + '" width="' + cw * 0.18 + '" height="9" rx="3" fill="' + p.ink + '"/></g>' });
      cells.push({ P, x, y, r, c });
    }
    Object.assign(H, { kind: "machineGrid", cells, W, H2: Hh });
    H.pop = (f, q) => { const stg = (q && q.stagger) || 5; cells.forEach((c) => arrive(S, c.P.el, f + c.r * stg + c.c, "oversize", { from: 1.35, dur: 8 })); return H; };
    H.fail = (i, f) => {
      const c = cells[i];
      const s = part(S, H.body, { x: c.x - 4, y: c.y - 4, w: cw + 8, h: ch + 18, vb: "-4 -4 " + (cw + 8) + " " + (ch + 18), z: 4, fn: () => '<path d="M' + cw * 0.08 + " " + ch * 0.92 + " L" + cw * 0.92 + " " + ch * 0.08 + '" stroke="' + C.red + '" stroke-width="12" stroke-linecap="round"/>' });
      S.init(s.el, { opacity: 0 }); S.set(s.el, f, { opacity: 1 }); c.P.grey(f);
      return H;
    };
    H.cell = (i) => { const c = cells[i], p = H.pos(0); return { x: p.x + c.x - 10, y: p.y + c.y - 10, w: cw, h: ch }; };
    H.top = (i) => { const r = H.cell(i); return { x: r.x + r.w / 2, y: r.y }; };
    return H;
  });

  // ---------------------------------------------------------------- the VM frame
  // S.vmFrame({x, y (top-left), w, h, os: "...", osSize: 40, mode: "boxes" | "computers", n: 3, z}) - a large frame (white,
  // ink outline, ink top band) standing on a milk beam. boxes: one layer plate (text os) across its floor, boxes stand on
  // it (.slot(i, n) foot point). computers: n whole small computers side by side, each with its own layer plate (text os)
  // and a program slip on it. .layers(f0, {stagger: 6}) the plates drop in, the first ON f0 ; .sag(f) the beam bends and
  // the frame sinks under the weight ON f ; .addBoxes(f, boxes, {stagger: 4}) boxes drop onto the plate ;
  // .pin() top centre (for a hanging tag such as unit 1's for-rent sign) ; .grey(f)
  reg("vmFrame", function (S, o) {
    const w = o.w, h = o.h, osz = o.osSize || 40, mode = o.mode || "boxes", n = o.n || 3, band = 30, pad = 22, plH = Math.round(osz * 1.7);
    const H = base(S, o, { w: w + 40, h: h + 60, ax: 20, ay: 10, z: o.z == null ? 3 : o.z });
    const sagL = [];
    const frame = mk("div", "bb-abs", H.body, { width: px(w + 40), height: px(h + 60), zIndex: "1" });
    const beam = part(S, H.body, { w: w + 40, h: h + 60, vb: "-20 -10 " + (w + 40) + " " + (h + 60), z: 0, fn: (p) => '<g ' + ST(1, p.ink) + '><path class="vm-beam" d="M-12 ' + (h + 8) + " H" + (w + 12) + '" stroke="' + p.ink + '" stroke-width="18" stroke-linecap="round"/><path class="vm-beam2" d="M-12 ' + (h + 8) + " H" + (w + 12) + '" stroke="' + p.milk + '" stroke-width="12" stroke-linecap="round"/>' +
      '<path d="M' + w * 0.1 + " " + (h + 16) + " V" + (h + 44) + " M" + w * 0.9 + " " + (h + 16) + " V" + (h + 44) + '" fill="none" stroke-width="8"/></g>' });
    const fr = part(S, frame, { w: w + 40, h: h + 60, vb: "-20 -10 " + (w + 40) + " " + (h + 60), fn: (p) => '<g ' + ST(1, p.ink) + '><rect x="0" y="0" width="' + w + '" height="' + h + '" rx="22" fill="' + p.white + '"/><rect x="10" y="10" width="' + (w - 20) + '" height="' + band + '" rx="9" fill="' + p.ink + '"/>' +
      [1, 2, 3].map((i) => '<circle cx="' + (w - 14 - i * 18) + '" cy="' + (10 + band / 2) + '" r="4.5" fill="' + p.white + '" stroke="none"/>').join("") + "</g>" });
    const plates = [];
    const plate = (x, y, pw, text) => {
      const el = mk("div", "bb-abs", frame, { left: px(20 + x), top: px(10 + y), width: px(pw), height: px(plH), background: C.milk, border: "3px solid " + C.ink, borderRadius: "10px", zIndex: "2" });
      txt(el, text, { x: pw / 2 - 3, y: (plH - osz) / 2 - 3, size: osz, center: true });
      plates.push(el); return el;
    };
    const comps = [];
    if (mode === "computers") {
      const gp = 18, cw = (w - 2 * pad - (n - 1) * gp) / n, ch = h - band - 20 - 2 * pad + 4, cy = band + 20 + pad - 4;
      for (let i = 0; i < n; i++) {
        const cx = pad + i * (cw + gp);
        part(S, frame, { x: 20 + cx - 4, y: 10 + cy - 4, w: cw + 8, h: ch + 8, vb: "-4 -4 " + (cw + 8) + " " + (ch + 8), z: 1, fn: (p) => '<g ' + ST(1, p.ink) + '><rect x="0" y="0" width="' + cw + '" height="' + ch + '" rx="14" fill="' + p.canvas + '"/><rect x="7" y="7" width="' + (cw - 14) + '" height="16" rx="6" fill="' + p.ink + '"/></g>' });
        const pl = plate(cx + 10, cy + ch - plH - 10, cw - 20, o.os || "");
        // the program and what it needs (packages, toolbox) stand on this computer's own OS plate
        const sh = Math.min((ch - plH - 40) * 0.82, cw * 0.62), floor = cy + ch - plH - 12;
        const sl = S.progSlip({ x: o.x + cx + cw * 0.34, y: o.y + floor, h: sh, parent: H.parent, z: H.z + 1 });
        const nk = Math.min(sh / 150, (cw * 0.44) / 120);
        part(S, frame, { x: 20 + cx + cw * 0.53, y: 10 + floor - 110 * nk, w: 120 * nk, h: 112 * nk, vb: "-10 -110 120 112", z: 3, fn: (p) => '<g transform="translate(22 0)">' + A.blocks(nk, p, 24) + '</g><g transform="translate(76 0) scale(0.42)">' + A.toolbox(nk * 0.42, p) + "</g>" });
        comps.push({ pl, sl, cx, cw });
      }
    } else plate(pad, h - pad - plH, w - 2 * pad, o.os || "");
    Object.assign(H, { kind: "vmFrame", plates, comps, plateTop: h - pad - plH });
    H.layers = (f0, q) => { const stg = (q && q.stagger) || 6; plates.forEach((el, i) => arrive(S, el, f0 + i * stg, "drop", { dist: 120, dur: 9 })); return H; };
    H.sag = (f, q) => { sagL.push([f - 10, f, (q && q.amount) || 16]); comps.forEach((c) => c.sl.moveTo(f - 10, f, { y: c.sl.pos(f - 10).y + ((q && q.amount) || 16) }, { ease: "out3" })); return H; };
    H.slot = (i, nn) => { const p = H.pos(0), cw = (w - 2 * pad) / nn; return { x: p.x + pad + (i + 0.5) * cw, y: p.y + h - pad - plH }; };
    H.addBoxes = (f, boxes, q) => { const stg = (q && q.stagger) || 4; boxes.forEach((b, i) => b.in(f + i * stg, "drop", { dist: 180, dur: 10 })); return H; };
    H.pin = () => { const p = H.pos(0); return { x: p.x + w / 2, y: p.y }; };
    H.grey = (f) => { fr.grey(f); beam.grey(f); plates.forEach((el) => S.set(el, f, { backgroundColor: C.rule, borderColor: C.ink2 })); comps.forEach((c) => c.sl.grey(f)); return H; };
    S.later(() => {
      if (!sagL.length) return;
      const bm = beam.all(".vm-beam, .vm-beam2");
      S.each((f) => {
        let a = 0;
        for (const s of sagL) if (f >= s[0]) a = s[2] * EASE.out3(clamp01((f - s[0]) / (s[1] - s[0])));
        bm.forEach((e) => e.setAttribute("d", "M-12 " + (h + 8) + " Q" + w / 2 + " " + (h + 8 + 2 * a).toFixed(1) + " " + (w + 12) + " " + (h + 8)));
        frame.style.transform = "translateY(" + (a * 0.9).toFixed(2) + "px) scaleY(" + (1 - a * 0.0012).toFixed(4) + ")";
        frame.style.transformOrigin = "50% " + px(h + 10);
      });
    });
    return H;
  });

  // ================================================================ 8. small parts
  // ---------------------------------------------------------------- cards: settings, key, note, order
  // S.setCard({x, y (centre), lines: ["DB=..."], size: 40, kind: "set" | "key" | "note", w, z}) - a white card: set = an ink
  // lead band on its left edge (the part that goes into a box's slot, so the text stays out and readable), key = a milk
  // key panel on the left, note = a matcha band on top; lines in body type. .type(i, f0, f1) line i types on (last
  // character ON f1) ; .retype(i, f0, f1, text) ; .flipTo(f, "hl" | "w") the card turns over to yellow (the board
  // highlight) and back ; .bounce(f, {x, y}) it hits a point ON f and springs back ; .grey(f) ; .cw (card width) ; .lead
  reg("setCard", function (S, o) {
    const size = o.size || 40, lines = o.lines || [""], kind = o.kind || "set", pad = Math.round(size * 0.5);
    const kp = kind === "key" ? Math.round(size * 1.9) : kind === "set" ? Math.round(size * 0.62) : 0, bh = kind === "note" ? Math.round(size * 0.34) : 0;
    const cw = o.w || Math.max(...lines.map((t) => textW(t, size, 700, 0))) + 2 * pad + kp + 6;
    const ch = o.h || bh + pad * 0.8 + lines.length * size * 1.34 + pad * 0.6 + 6;
    const H = base(S, o, { w: cw + 40, h: ch + 40, ax: (cw + 40) / 2, ay: (ch + 40) / 2 });
    const faces = {};
    const face = (fk) => {
      const el = mk("div", "bp-card", H.body, { left: "20px", top: "20px", width: px(cw), height: px(ch), borderRadius: px(Math.round(size * 0.28)), background: fk === "hl" ? C.yellow : C.white });
      if (bh) mk("i", "bb-abs", el, { width: px(cw), height: px(bh), background: C.matcha, borderBottom: "3px solid " + C.ink });
      if (kind === "set") mk("i", "bb-abs", el, { width: px(kp), height: px(ch), background: C.ink });
      if (kind === "key") { mk("i", "bb-abs", el, { width: px(kp), height: px(ch), background: C.milk, borderRight: "3px solid " + C.ink }); const ks = sv("svg", { class: "bb-svg", width: kp, height: ch, viewBox: "-50 " + -ch / 2 + " 100 " + ch }, el); B.svgFrag(ks, '<g transform="rotate(-30) scale(0.8)">' + A.key(0.8 * kp / 100, PAL, C.white) + "</g>"); }
      const ls = lines.map((t, i) => txt(el, t, { x: kp + pad, y: bh + pad * 0.8 + i * size * 1.34 - 3, size, weight: 700, ls: 0, chars: fk === "w" }));
      return (faces[fk] = { el, ls });
    };
    face("w");
    Object.assign(H, { kind: "card", faces, cw, ch, lead: kind === "set" ? kp : 0 });
    H.type = (i, f0, f1) => { typeOn(S, faces.w.ls[i]._chars, f0, f1); return H; };
    H.retype = (i, f0, f1, text) => {
      const old = faces.w.ls[i]; S.set(old, f0, { opacity: 0 });
      const nl = txt(faces.w.el, text, { x: kp + pad, y: bh + pad * 0.8 + i * size * 1.34 - 3, size, weight: 700, ls: 0, chars: true });
      typeOn(S, nl._chars, f0 + 2, f1); faces.w.ls[i] = nl; return H;
    };
    let cur = "w";
    H.flipTo = (f, fk) => {
      fk = fk || "hl"; const a = faces[cur], b = faces[fk] || face(fk);
      S.tween(a.el, f - 12, f - 8, { rotationX: 0, transformPerspective: 700, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in");
      S.set(a.el, f - 8, { opacity: 0 }); S.init(b.el, { opacity: 0 });
      arrive(S, b.el, f, "flip", { dur: 8 }); cur = fk; return H;
    };
    H.bounce = (f, q) => {
      const p0 = H.pos(f - 10);
      H.moveTo(f - 10, f, { x: q.x, y: q.y, r: 0 }, { ease: "in2" });
      H.moveTo(f, f + 12, { x: lerp(p0.x, q.x, 0.25), y: p0.y, r: -10 }, { ease: "out3", arc: 50 });
      H.bump(f, { a: 0.14, dur: 6 });
      return H;
    };
    H.grey = (f) => { Object.values(faces).forEach((fc) => { S.set(fc.el, f, { backgroundColor: C.canvas, borderColor: C.ink2 }); fc.ls.forEach((l) => S.set(l, f, { color: C.ink2 })); }); return H; };
    return H;
  });
  // ---------------------------------------------------------------- a flap plate (the board's flap for one word)
  // S.flapPlate({x, y (centre), text, texts: [every value], size: 44, kind: "w" | "n" | "hl" | "ink", z}) - the language
  // chip (Go 1.22 -> Go 1.19 on yellow), counters (3 s), an address. .flap(f, text, {kind}) ON f ; .cut(f, text)
  reg("flapPlate", function (S, o) {
    const size = o.size || 44, w = o.w || flapW([].concat(o.texts || [], [o.text || ""]), size), h = Math.round(size * 1.42);
    const H = base(S, o, { w, h, ax: w / 2, ay: h / 2 });
    const cell = flapCell(S, H.body, { x: 0, y: 0, w, h, size, text: o.text || "", kind: o.kind || "w" });
    Object.assign(H, { kind: "flap", cell });
    H.flap = (f, text, q) => { cell.flip(f, text, q && q.kind); return H; };
    H.cut = (f, text, q) => { cell.cut(f, text, q && q.kind); return H; };
    return H;
  });
  // ---------------------------------------------------------------- the recipe sheet (Dockerfile)
  // S.recipe({x, y (top-left of the paper), w: 640, lines: [...], size: 40, title, titleSize: 56, z}) - a paper sheet on a
  // roll. .unroll(f) it rolls out downward ON f ; .type(i, f0, f1) line i types on ; .title(f) the title plate flips down
  // onto its top edge ; .grey(f) ; .h (paper height)
  reg("recipe", function (S, o) {
    const size = o.size || 40, lines = o.lines || [], w = o.w || 640, pad = Math.round(size * 0.7), lh = Math.round(size * 1.7);
    const ph = pad + lines.length * lh + pad * 0.6;
    const H = base(S, o, { w: w + 40, h: ph + 60, ax: 20, ay: 20 });
    const paper = mk("div", "bb-abs", H.body, { left: "20px", top: "20px", width: px(w), height: px(ph), background: C.white, border: "3px solid " + C.ink, borderRadius: "8px", zIndex: "1" });
    const ls = lines.map((t, i) => txt(paper, t, { x: pad, y: pad + i * lh, size, weight: 700, ls: 0, chars: true }));
    ls.forEach((l) => initSome(S, l._chars, { opacity: 0 }));
    const roll = (y) => mk("div", "bb-abs", H.body, { left: "8px", top: px(y), width: px(w + 24), height: "22px", background: C.milk, border: "3px solid " + C.ink, borderRadius: "11px", zIndex: "2" });
    roll(9); const rb = roll(20 + ph - 11);
    Object.assign(H, { kind: "recipe", paper, lines: ls, h: ph });
    H.unroll = (f, q) => { const d = (q && q.dur) || 14; S.tween(paper, f - d, f, { clipPath: "inset(0px 0px " + px(ph) + " 0px)" }, { clipPath: "inset(0px 0px 0px 0px)" }, "power2.out"); S.tween(rb, f - d, f, { y: -ph + 22 }, { y: 0 }, "power2.out"); return H; };
    H.type = (i, f0, f1) => { typeOn(S, ls[i]._chars, f0, f1); return H; };
    H.show = (f) => { ls.forEach((l) => (f == null ? initSome(S, l._chars, { opacity: 1 }) : setSome(S, l._chars, f, { opacity: 1 }))); return H; };
    if (o.title) {
      const tp = signPlate(S, H.body, o.title, o.titleSize || 56, o.band || "order", { x: 20 + 30, y: 20 - (o.titleSize || 56) * 1.5 + 12, anchor: "left", z: 3 });
      S.init(tp, { opacity: 0 }); H.titleEl = tp;
      H.title = (f) => { arrive(S, tp, f, "flip", { dur: 9 }); return H; };
    }
    H.grey = (f) => { S.set(paper, f, { borderColor: C.ink2 }); ls.forEach((l) => S.set(l, f, { color: C.ink2 })); return H; };
    return H;
  });
  // ---------------------------------------------------------------- the list sheet (a compose file): columns typed on
  // S.tableSheet({x, y (top-left), heads: [4], rows: [[4]...], size: 40, z}) .unroll(f) (from the left, ON f) ;
  // .col(i, f0, f1) column i: its head, then its cells type on ; .cellPt(r, c) ; .w .h
  reg("tableSheet", function (S, o) {
    const size = o.size || 40, heads = o.heads || [], rows = o.rows || [], pad = Math.round(size * 0.6), lh = Math.round(size * 1.6);
    const cws = heads.map((hd, c) => Math.max(textW(hd, size, 900, 0), ...rows.map((r) => textW(r[c] || "", size, 700, 0))) + 2 * pad);
    const rg = Math.round(size * 0.3), w = cws.reduce((a, b) => a + b, 0) + 6, ph = lh * (rows.length + 1) + pad + rg;
    const H = base(S, o, { w: w + 40, h: ph + 40, ax: 20, ay: 20 });
    const paper = mk("div", "bb-abs", H.body, { left: "20px", top: "20px", width: px(w), height: px(ph), background: C.white, border: "3px solid " + C.ink, borderRadius: "8px", zIndex: "1", overflow: "hidden" });
    mk("i", "bb-abs", paper, { left: "0px", top: px(lh + pad * 0.3), width: px(w), height: "4px", background: C.ink });
    for (let r = 1; r < rows.length; r++) mk("i", "bb-abs", paper, { left: px(pad * 0.5), top: px(lh * (r + 1) + pad * 0.3 + rg), width: px(w - pad), height: "3px", background: C.rule });
    const cols = heads.map((hd, c) => {
      const x = cws.slice(0, c).reduce((a, b) => a + b, 0);
      if (c) mk("i", "bb-abs", paper, { left: px(x), top: px(pad * 0.3), width: "3px", height: px(ph - pad * 0.6), background: C.rule });
      const head = txt(paper, hd, { x: x + pad, y: pad * 0.5, size, weight: 900, ls: 0, chars: true });
      const cells = rows.map((r, j) => txt(paper, r[c] || "", { x: x + pad, y: pad * 0.5 + lh * (j + 1) + rg, size, weight: 700, ls: 0, chars: true }));
      [head].concat(cells).forEach((t) => initSome(S, t._chars, { opacity: 0 }));
      return { head, cells, x };
    });
    const rl = mk("div", "bb-abs", H.body, { left: "9px", top: "8px", width: "22px", height: px(ph + 24), background: C.milk, border: "3px solid " + C.ink, borderRadius: "11px", zIndex: "2" });
    Object.assign(H, { kind: "tableSheet", cols, w, h: ph });
    H.unroll = (f, q) => { const d = (q && q.dur) || 16; S.tween(paper, f - d, f, { clipPath: "inset(0px " + px(w) + " 0px 0px)" }, { clipPath: "inset(0px 0px 0px 0px)" }, "power2.out"); S.tween(rl, f - d, f, { x: 0 }, { x: w }, "power2.out"); return H; };
    H.col = (i, f0, f1) => { const c = cols[i], all = [c.head].concat(c.cells), n = all.length; all.forEach((t, j) => typeOn(S, t._chars, Math.round(lerp(f0, f1, j / n)), Math.round(lerp(f0, f1, (j + 0.8) / n)))); return H; };
    H.show = (f) => { cols.forEach((c) => [c.head].concat(c.cells).forEach((t) => (f == null ? initSome(S, t._chars, { opacity: 1 }) : setSome(S, t._chars, f, { opacity: 1 })))); return H; };
    H.cellPt = (r, c) => { const p = H.pos(0); return { x: p.x + 20 + cols[c].x + pad, y: p.y + 20 + pad * 0.5 + lh * (r + 1) + rg + size / 2 }; };
    return H;
  });
  // ---------------------------------------------------------------- the press (build)
  // S.press({x, y (ground), w: 300, name: "Build", nameSize: 56, z}) - posts, an ink beam with its sign, a milk ram over a
  // white bed. .stamp(f, {sheet, out, outTo: {x, y}, shake}) the ram comes down ON f (a hard hit: the sheet goes, the out
  // crate is there on the bed), rises again, and the crate slides off to outTo ; .bedPt(f) the bed's top centre
  reg("press", function (S, o) {
    o = o || {};
    const k = (o.w || 300) / 300, VB = "-170 -352 340 358", X = R(-170, -352, k);
    const H = base(S, o, { w: 340 * k, h: 358 * k, ax: 170 * k, ay: 352 * k, z: o.z == null ? 5 : o.z });
    const whole = (fn, z) => part(S, H.body, { w: 340 * k, h: 358 * k, vb: VB, fn, z });
    const frm = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-150" y="-46" width="300" height="46" rx="8" fill="' + p.milk + '"/><rect x="-118" y="-62" width="236" height="18" rx="5" fill="' + p.white + '"/>' +
      '<rect x="-142" y="-300" width="24" height="256" rx="6" fill="' + p.white + '"/><rect x="118" y="-300" width="24" height="256" rx="6" fill="' + p.white + '"/>' +
      '<rect x="-160" y="-334" width="320" height="38" rx="9" fill="' + p.ink + '"/></g>', 1);
    const ram = whole((p) => '<g ' + ST(k, p.ink) + '><rect x="-12" y="-298" width="24" height="40" fill="' + p.ink + '"/><rect x="-104" y="-262" width="208" height="46" rx="8" fill="' + p.milk + '"/><path d="M-104 -232 H104" fill="none"/></g>', 2);
    let plate = null;
    if (o.name) plate = signPlate(S, H.body, o.name, o.nameSize || 56, o.band || "order", { x: X.x(0), y: X.y(-340), anchor: "bottom", z: 3 });
    Object.assign(H, { k, kind: "press", plate });
    H.bedPt = (f) => H.pt(X.x(0), X.y(-62), f);
    H.stamp = (f, q) => {
      q = q || {};
      S.tween(ram.el, f - 6, f, { y: 0 }, { y: 152 * k }, "power3.in");
      S.tween(ram.el, f + 3, f + 14, { y: 152 * k }, { y: 0 }, "power2.inOut");
      if (q.sheet) q.sheet.hide(f);
      if (q.out) { const b = H.bedPt(f); q.out.place(f, { x: b.x, y: b.y }); q.out.show(f); q.out.bump(f + 1, { a: 0.14 }); if (q.outTo) q.out.moveTo(f + 8, f + 22, q.outTo, { ease: "inOut2" }); }
      if (q.shake !== false) S.cam.shake(f, { amp: 10, dur: 10 });
      return H;
    };
    H.grey = (f) => { frm.grey(f); ram.grey(f); greyPlate(S, plate, f); return H; };
    return H;
  });
  // ---------------------------------------------------------------- the registry (a warehouse station) and its locked variant
  // S.registry({x, y (ground), w: 340, locked: false, open: true, z}) - gabled ink roof, milk walls, a wide doorway with
  // crates on a shelf inside and a roll-up shutter; locked: the shutter is down with a padlock on it.
  // .pop(f) the building rises (mask) ON f ; .open(f) / .close(f) the shutter ; .store(f, crate) the crate travels into the
  // doorway and stands inside ON f ; .doorPt(f) the doorway's floor centre ; .grey(f)
  reg("registry", function (S, o) {
    o = o || {};
    const k = (o.w || 340) / 340, VB = "-180 -286 360 292", W = 360 * k, Hh = 292 * k, X = R(-180, -286, k);
    const H = base(S, o, { w: W, h: Hh, ax: 180 * k, ay: 286 * k, layers: [2], z: o.z == null ? 4 : o.z });
    const front = H.layers[0], whole = (parent, fn, z) => part(S, parent, { w: W, h: Hh, vb: VB, fn, z });
    const back = whole(H.body, (p) => '<g ' + ST(k, p.ink) + '><rect x="-66" y="-152" width="132" height="152" fill="' + p.canvas + '"/><rect x="-62" y="-104" width="124" height="9" rx="3" fill="' + p.milk + '"/>' +
      '<g transform="translate(-30 -104) scale(0.2)">' + A.crateBody(0.2 * k, p) + '<rect x="-106" y="-148" width="212" height="20" rx="6" fill="' + p.milk + '"/></g><g transform="translate(26 -104) scale(0.2)">' + A.crateBody(0.2 * k, p) + '<rect x="-106" y="-148" width="212" height="20" rx="6" fill="' + p.milk + '"/></g></g>', 1);
    const walls = whole(front.body, (p) => '<g ' + ST(k, p.ink) + '><path d="M-150 0 V-196 H150 V0 H66 V-152 H-66 V0 Z" fill="' + p.milk + '"/><path d="M-172 -192 L0 -276 L172 -192 Z" fill="' + p.ink + '"/>' +
      '<rect x="-74" y="-162" width="148" height="14" rx="4" fill="' + p.ink + '"/><path d="M-150 -100 H-80 M80 -100 H150" fill="none" stroke="' + p.ink2 + '"/>' +
      '<rect x="-24" y="-238" width="48" height="30" rx="4" fill="' + p.milk + '" stroke="' + p.white + '"/><rect x="-4" y="-238" width="8" height="30" fill="' + p.white + '" stroke="none"/></g>', 1);
    const clip = mk("div", "bb-abs", front.body, { left: px(X.x(-66)), top: px(X.y(-152)), width: px(132 * k), height: px(152 * k), overflow: "hidden", zIndex: "2" });
    const shut = mk("div", "bb-abs", clip, { width: px(132 * k), height: px(152 * k) });
    part(S, shut, { w: 132 * k, h: 152 * k, vb: "0 0 132 152", fn: (p) => { let s = '<rect x="0" y="0" width="132" height="152" fill="' + p.milk + '"/>'; for (let y = 19; y < 152; y += 19) s += '<path d="M0 ' + y + ' H132" stroke="' + p.ink + '" stroke-width="' + sw(k, 3) + '"/>'; return s + '<rect x="46" y="136" width="40" height="9" rx="4" fill="' + p.ink + '"/>'; } });
    const lockP = o.locked ? whole(front.body, (p) => '<g transform="translate(0 -70) scale(1.25)">' + A.padlock(k * 1.25, p) + '</g><path d="M-30 -90 H30" stroke="' + p.ink + '" stroke-width="' + sw(k, 5) + '"/>', 3) : null;
    const isOpen = o.locked ? false : o.open !== false;
    if (isOpen) S.init(shut, { y: -152 * k });
    Object.assign(H, { k, kind: "registry", back, walls, zIn: H.z + 1 });
    H.open = (f) => { S.tween(shut, f - 14, f, { y: 0 }, { y: -152 * k }, "power2.inOut"); return H; };
    H.close = (f) => { S.tween(shut, f - 9, f, { y: -152 * k }, { y: 0 }, "power3.in"); return H; };
    H.doorPt = (f) => H.pt(X.x(0), X.y(0), f);
    H.store = (f, crate, q) => { const d = (q && q.dur) || 16, p = H.doorPt(f); crate.zAt(f - d, H.zIn); crate.moveTo(f - d, f, { x: p.x, y: p.y - 4 * k }, { ease: "inOut2", arc: (q && q.arc) || 40 }); return H; };
    H.pop = (f) => { H.in(f, "maskUp", { dur: 12 }); return H; };
    H.grey = (f) => { back.grey(f); walls.grey(f); if (lockP) lockP.grey(f); return H; };
    return H;
  });
  // ---------------------------------------------------------------- the control desk (unit 2's demonstration desk family)
  // S.ctlDesk({x, y (top-left), buttons: [{text, kind: "order" | "outline"}...], size: 48, z}) - an ink desk with pill
  // buttons (tangerine, or white with ink outline). .press(i, f) button i goes down ON f with a tap ring ; .btnPt(i, f)
  reg("ctlDesk", function (S, o) {
    const size = o.size || 48, pad = Math.round(size * 0.62), gap = Math.round(size * 0.6), bh = Math.round(size * 1.5) + 8;
    const bws = (o.buttons || []).map((b) => textW(b.text, size, 900, 0.06) + size * 1.4 + 8);
    const W = o.w || pad * 2 + bws.reduce((a, b) => a + b, 0) + gap * Math.max(0, bws.length - 1), Hh = pad * 2 + bh;
    const H = base(S, o, { w: W, h: Hh, ax: 0, ay: 0 });
    mk("div", "bp-panel", H.body, { width: px(W), height: px(Hh) });
    let x = pad;
    const btns = (o.buttons || []).map((b, i) => {
      const el = mk("div", "bp-btn", H.body, { left: px(x), top: px(pad), width: px(bws[i]), height: px(bh), fontSize: px(size), background: b.kind === "outline" ? C.white : C.order, color: C.ink, zIndex: "2" });
      el.textContent = b.text; const r = { el, x: x + bws[i] / 2, y: pad + bh / 2 }; x += bws[i] + gap; return r;
    });
    Object.assign(H, { kind: "ctlDesk", btns, W, H2: Hh });
    H.btnPt = (i, f) => H.pt(btns[i].x, btns[i].y, f);
    H.press = (i, f) => {
      const b = btns[i];
      S.tween(b.el, f - 3, f, { scale: 1, y: 0 }, { scale: 0.9, y: 4 }, "power2.in");
      S.tween(b.el, f, f + 8, { scale: 0.9, y: 4 }, { scale: 1, y: 0 }, "back.out(2)");
      const p = H.btnPt(i, f);
      S.ring({ x: p.x, y: p.y, r0: 30, r1: 110, parent: H.parent, z: H.z + 2 }).spread(f);
      return H;
    };
    return H;
  });
  // ---------------------------------------------------------------- the lever
  // S.lever({x, y (ground), w: 160, name: "...", nameSize: 48, z}) - an ink base, a rod with a tangerine knob, the plate
  // under the base. .pull(f) the rod swings from up-left to down-right and snaps there ON f
  reg("lever", function (S, o) {
    const k = (o.w || 160) / 160, VB = "-120 -230 240 236", X = R(-120, -230, k);
    const H = base(S, o, { w: 240 * k, h: 236 * k, ax: 120 * k, ay: 230 * k });
    const rod = part(S, H.body, { w: 240 * k, h: 236 * k, vb: VB, z: 1, fn: (p) => '<path d="M0 -58 V-196" stroke="' + p.ink + '" stroke-width="' + r2(12) + '" stroke-linecap="round"/><circle cx="0" cy="-200" r="20" fill="' + p.order + '" ' + ST(k, p.ink) + "/>" });
    part(S, H.body, { w: 240 * k, h: 236 * k, vb: VB, z: 2, fn: (p) => '<g ' + ST(k, p.ink) + '><rect x="-80" y="-66" width="160" height="66" rx="12" fill="' + p.ink + '"/><rect x="-46" y="-72" width="92" height="12" rx="6" fill="' + p.ink2 + '"/><circle cx="0" cy="-58" r="10" fill="' + p.white + '"/></g>' });
    S.init(rod.el, { transformOrigin: px(X.x(0)) + " " + px(X.y(-58)), rotation: -36 });
    rod.el.setAttribute("data-layout-allow-orbit", ""); // the rod turns about its pivot
    let plate = null;
    if (o.name) plate = signPlate(S, H.body, o.name, o.nameSize || 48, o.band || "order", { x: H.ax, y: H.ay + 12, anchor: "top", z: 3 });
    Object.assign(H, { kind: "lever", rod: rod.el, plate });
    H.pull = (f) => { S.tween(rod.el, f - 7, f, { rotation: -36 }, { rotation: 40 }, "power2.in"); S.tween(rod.el, f, f + 6, { rotation: 40 }, { rotation: 34 }, "back.out(2)"); return H; };
    return H;
  });
  // ---------------------------------------------------------------- push / pull arrow plates
  // S.arrowPlate({x, y (centre), text: "push", dir: deg (0 right, -90 up, 90 down, -45 up-right), size: 44, z}) - an ink
  // pill with white text and a white arrow pointing along dir (the text stays level). Arrives with .in(f, "flip")
  reg("arrowPlate", function (S, o) {
    const size = o.size || 44, aw = size * 1.15, tw0 = textW(o.text || "", size, 900, 0.02), pd = size * 0.55, w = pd + tw0 + size * 0.35 + aw + pd * 0.7, h = size * 1.55;
    const H = base(S, o, { w, h, ax: w / 2, ay: h / 2 });
    mk("div", "bb-abs", H.body, { width: px(w), height: px(h), background: C.ink, borderRadius: px(h / 2) });
    txt(H.body, o.text || "", { x: pd, y: (h - size) / 2, size, color: C.white });
    const s = sv("svg", { class: "bb-svg", width: aw, height: aw, viewBox: "-50 -50 100 100" }, H.body);
    s.style.left = px(pd + tw0 + size * 0.35); s.style.top = px((h - aw) / 2);
    sv("path", { d: "M-34 0 H30 M6 -24 L32 0 L6 24", fill: "none", stroke: C.white, "stroke-width": 15, "stroke-linecap": "round", "stroke-linejoin": "round", transform: "rotate(" + (o.dir || 0) + ")" }, s);
    H.kind = "arrowPlate";
    return H;
  });
  // ---------------------------------------------------------------- the equals sign that links two things
  // S.equals({x, y (centre), size: 76, z}) .link(f, a, b) dotted ink guides run to points a and b and the sign lands ON f
  reg("equals", function (S, o) {
    const s0 = o.size || 76;
    const H = base(S, o, { w: s0 + 8, h: s0 + 8, ax: s0 / 2 + 4, ay: s0 / 2 + 4 });
    part(S, H.body, { w: s0 + 8, h: s0 + 8, vb: "-50 -50 100 100", fn: (p) => '<circle r="44" fill="' + p.white + '" ' + ST(s0 / 100, p.ink) + '/><path d="M-22 -11 H22 M-22 11 H22" stroke="' + p.ink + '" stroke-width="11" stroke-linecap="round"/>' });
    H.kind = "equals";
    H.link = (f, a, b) => {
      [a, b].forEach((pt) => {
        const x0 = Math.min(o.x, pt.x) - 10, y0 = Math.min(o.y, pt.y) - 10, w = Math.abs(pt.x - o.x) + 20, h = Math.abs(pt.y - o.y) + 20;
        const sv0 = sv("svg", { class: "bb-svg", width: w, height: h, viewBox: x0 + " " + y0 + " " + w + " " + h }, H.parent);
        sv0.style.left = px(x0); sv0.style.top = px(y0); sv0.style.zIndex = String(H.z - 1);
        const pth = sv("path", { d: "M" + o.x + " " + o.y + " L" + pt.x + " " + pt.y, stroke: C.ink, "stroke-width": 7, "stroke-linecap": "round", fill: "none", pathLength: 100, "stroke-dasharray": "0.1 3.2" }, sv0);
        S.init(sv0, { opacity: 0 }); S.set(sv0, f - 8, { opacity: 1 });
        S.tween(sv0, f - 8, f - 2, { clipPath: "inset(0px 100% 0px 0px)" }, { clipPath: "inset(0px 0% 0px 0px)" }, "power2.out");
        void pth;
      });
      S.init(H.body, { opacity: 0 }); S.set(H.body, f, { opacity: 1 }); H.pulse(f + 4, { s: 1.12 });
      return H;
    };
    return H;
  });
  // ---------------------------------------------------------------- the caretaker's chair
  // S.chair({x, y (ground), h: 180, z}) - an empty chair (milk back and seat, ink legs)
  reg("chair", function (S, o) {
    const k = (o.h || 180) / 180;
    const H = base(S, o, { w: 150 * k, h: 190 * k, ax: 75 * k, ay: 184 * k });
    const P = part(S, H.body, { w: 150 * k, h: 190 * k, vb: "-75 -184 150 190", fn: (p) => '<g ' + ST(k, p.ink) + '><path d="M-50 -76 L-56 0 M50 -76 L56 0 M-52 -36 H52" fill="none" stroke-width="' + tw(k, 6) + '"/>' +
      '<rect x="-48" y="-178" width="96" height="86" rx="16" fill="' + p.milk + '"/><path d="M-22 -166 V-104 M22 -166 V-104" fill="none" stroke="' + p.white + '" stroke-width="' + tw(k, 8) + '"/><rect x="-62" y="-94" width="124" height="20" rx="7" fill="' + p.white + '"/></g>' });
    Object.assign(H, { kind: "chair", art: P });
    H.grey = (f) => { P.grey(f); return H; };
    return H;
  });
  // ---------------------------------------------------------------- tools for Dan (the order slip): wrench and eraser
  // S.wrench({x, y (centre), size: 150, r, z}) .pry(f0, f1) rocks at its jaw ; .down(f, {y}) drops and lies flat ON f
  reg("wrench", function (S, o) {
    const k = (o.size || 150) / 150;
    const H = base(S, o, { w: 160 * k, h: 70 * k, ax: 80 * k, ay: 35 * k });
    part(S, H.body, { w: 160 * k, h: 70 * k, vb: "-80 -35 160 70", fn: (p) => '<g ' + ST(k, p.ink) + '><rect x="-72" y="-9" width="112" height="18" rx="9" fill="' + p.white + '"/><rect x="-72" y="-9" width="42" height="18" rx="9" fill="' + p.milk + '"/>' +
      '<path d="M34 -12 A27 27 0 1 1 46 22 L58 8 L72 8 L72 -8 L58 -8 L46 -22 Z" fill="' + p.white + '"/></g>' });
    if (o.r) H.place(0, { r: o.r });
    H.kind = "wrench";
    const pries = [];
    H.pry = (f0, f1) => { pries.push([f0, f1]); return H; };
    H.M.add((f) => { for (const q of pries) if (f >= q[0] && f < q[1]) return { r: 13 * Math.sin((f - q[0]) * 0.9) }; return null; });
    H.down = (f, q) => { H.moveTo(f - 10, f, { y: (q && q.y) == null ? H.pos(f - 10).y + 60 : q.y, r: 0 }, { ease: "in2" }); H.bump(f, { a: 0.12 }); return H; };
    return H;
  });
  // S.eraser({x, y (centre), size: 110, z}) .raise(f) lifts with a wobble ON f ; .rub(f0, f1) scrubs side to side
  reg("eraser", function (S, o) {
    const k = (o.size || 110) / 110;
    const H = base(S, o, { w: 120 * k, h: 60 * k, ax: 60 * k, ay: 30 * k });
    part(S, H.body, { w: 120 * k, h: 60 * k, vb: "-60 -30 120 60", fn: (p) => '<g ' + ST(k, p.ink) + '><rect x="-52" y="-22" width="104" height="44" rx="9" fill="' + p.white + '"/><rect x="-52" y="-22" width="62" height="44" rx="9" fill="' + p.matcha + '"/><path d="M10 -22 V22" fill="none"/></g>' });
    H.kind = "eraser";
    H.raise = (f) => { const p = H.pos(f - 10); H.moveTo(f - 10, f, { y: p.y - 40 * k, r: -22 }, { ease: "back" }); return H; };
    const rubs = [];
    H.rub = (f0, f1) => { rubs.push([f0, f1]); return H; };
    H.M.add((f) => { for (const q of rubs) if (f >= q[0] && f < q[1]) return { x: 10 * k * Math.sin((f - q[0]) * 1.05) }; return null; });
    return H;
  });
  // ---------------------------------------------------------------- parts that sit inside the story
  // S.toolbox({x, y (ground), w: 120}) ; S.blocks({x, y (ground), b: 34}) .stack(f0, f1) the three blocks drop in, the
  // last ON f1 ; S.padlock({x, y (centre), size: 90}) .snap(f) drops and clicks shut ON f ; S.key({x, y (centre), size: 120,
  // fill: "milk" | "matcha"})
  reg("toolbox", function (S, o) {
    const k = (o.w || 120) / 120;
    const H = base(S, o, { w: 130 * k, h: 104 * k, ax: 65 * k, ay: 100 * k });
    const P = part(S, H.body, { w: 130 * k, h: 104 * k, vb: "-65 -100 130 104", fn: (p) => A.toolbox(k, p) });
    Object.assign(H, { kind: "toolbox", art: P });
    H.grey = (f) => { P.grey(f); return H; };
    return H;
  });
  reg("blocks", function (S, o) {
    const b = o.b || 34, w = 2 * b + 12, h = 2 * b + 8;
    const H = base(S, o, { w, h, ax: w / 2, ay: h - 3 });
    const fills = ["white", "milk", "matcha"], pos = [[-b / 2 - 1, -b], [b / 2 + 1, -b], [0, -2 * b - 2]];
    const els = pos.map((q, i) => part(S, H.body, { w, h, vb: r2(-w / 2) + " " + r2(-h + 3) + " " + w + " " + h, fn: (p) => '<rect x="' + r2(q[0] - b / 2) + '" y="' + r2(q[1]) + '" width="' + b + '" height="' + b + '" rx="' + r2(b * 0.14) + '" fill="' + p[fills[i]] + '" ' + ST(1, p.ink) + "/>" }));
    Object.assign(H, { kind: "blocks", els });
    H.stack = (f0, f1) => { els.forEach((P, i) => arrive(S, P.el, Math.round(lerp(f0, f1, i / 2)), "drop", { dist: 90, dur: 8 })); return H; };
    H.grey = (f) => { els.forEach((P) => P.grey(f)); return H; };
    return H;
  });
  reg("padlock", function (S, o) {
    const k = (o.size || 90) / 50;
    const H = base(S, o, { w: 50 * k, h: 60 * k, ax: 25 * k, ay: 30 * k });
    const P = part(S, H.body, { w: 50 * k, h: 60 * k, vb: "-25 -34 50 60", fn: (p) => A.padlock(k, p) });
    Object.assign(H, { kind: "padlock", art: P });
    H.snap = (f) => { const sh = P.all(".pl-sh"); H.in(f - 1, "drop", { dist: 60 * k, dur: 7 }); S.init(sh, { y: -7 }); S.set(sh, f, { y: 0 }); H.pulse(f + 3); return H; };
    H.grey = (f) => { P.grey(f); return H; };
    return H;
  });
  reg("key", function (S, o) {
    const k = (o.size || 120) / 100;
    const H = base(S, o, { w: 100 * k, h: 44 * k, ax: 50 * k, ay: 22 * k });
    const P = part(S, H.body, { w: 100 * k, h: 44 * k, vb: "-52 -22 100 44", fn: (p) => A.key(k, p, p[o.fill || "milk"]) });
    if (o.r) H.place(0, { r: o.r });
    Object.assign(H, { kind: "key", art: P });
    H.grey = (f) => { P.grey(f); return H; };
    return H;
  });
  // ---------------------------------------------------------------- shelf, lot, bracket, pointer
  // S.shelf({x, y (plank top-left), w}) a milk plank on two ink brackets ; .pt(u) a foot point on it (u 0..1)
  reg("shelf", function (S, o) {
    const w = o.w || 400;
    const H = base(S, o, { w: w + 8, h: 70, ax: 4, ay: 4, z: o.z == null ? 3 : o.z });
    part(S, H.body, { w: w + 8, h: 70, vb: "-4 -4 " + (w + 8) + " 70", fn: (p) => '<g ' + ST(1, p.ink) + '><path d="M' + w * 0.16 + " 16 V60 L" + (w * 0.16 + 34) + " 16 M" + w * 0.84 + " 16 V60 L" + (w * 0.84 - 34) + ' 16" fill="none" stroke-width="5"/><rect x="0" y="0" width="' + w + '" height="18" rx="5" fill="' + p.milk + '"/></g>' });
    H.kind = "shelf";
    H.pt = (u) => ({ x: o.x + u * w, y: o.y });
    return H;
  });
  // S.lot({x, y (ground), w: 120, h: 140}) a dotted outline where a box used to stand ; .draw(f) ON f
  reg("lot", function (S, o) {
    const w = o.w || 120, h = o.h || 140;
    const H = base(S, o, { w: w + 12, h: h + 12, ax: w / 2 + 6, ay: h + 6, z: o.z == null ? 3 : o.z });
    const P = part(S, H.body, { w: w + 12, h: h + 12, vb: r2(-w / 2 - 6) + " " + (-h - 6) + " " + (w + 12) + " " + (h + 12), fn: (p) => '<rect class="lt-ol" x="' + -w / 2 + '" y="' + -h + '" width="' + w + '" height="' + h + '" rx="12" fill="none" stroke="' + p.ink2 + '" stroke-width="6" stroke-linecap="round" stroke-dasharray="0.1 14"/>' });
    H.kind = "lot";
    H.draw = (f, q) => { const d = (q && q.dur) || 12; S.tween(P.el, f - d, f, { clipPath: "inset(0px 100% 0px 0px)" }, { clipPath: "inset(0px 0% 0px 0px)" }, "power2.out"); return H; };
    return H;
  });
  // S.bracket({x0, x1, y, side: "below" | "above", depth: 26, stem: 34, w: 8}) - a bracket under (or over) a span with a
  // stem from its middle; .tip = the stem's end (where a label plate goes) ; .draw(f) ON f
  reg("bracket", function (S, o) {
    const d = o.depth || 26, st = o.stem == null ? 34 : o.stem, sg = o.side === "above" ? -1 : 1, lw = o.w || 8, x0 = o.x0, x1 = o.x1, y = o.y, m = (x0 + x1) / 2;
    const bx = x0 - 20, by = Math.min(y, y + sg * (d + st)) - 20, bw = x1 - x0 + 40, bh = d + st + 40;
    const H = base(S, Object.assign({}, o, { x: bx, y: by }), { w: bw, h: bh, ax: 0, ay: 0, z: o.z == null ? 8 : o.z });
    part(S, H.body, { w: bw, h: bh, vb: bx + " " + by + " " + bw + " " + bh, fn: (p) => '<path d="M' + x0 + " " + y + " V" + (y + sg * d) + " H" + x1 + " V" + y + " M" + m + " " + (y + sg * d) + " V" + (y + sg * (d + st)) + '" fill="none" stroke="' + p.ink + '" stroke-width="' + lw + '" stroke-linecap="round" stroke-linejoin="round"/>' });
    Object.assign(H, { kind: "bracket", tip: { x: m, y: y + sg * (d + st) } });
    H.draw = (f, q) => { const dd = (q && q.dur) || 10; H.in(f, "mask", { dur: dd }); return H; };
    return H;
  });
  // S.pointer({pts: [[x, y]...] (45/90-degree polyline), color: "ink", w: 7, head: true, dotted: false, z}) - a line that
  // draws from its first point to an arrowhead at its last. .draw(f0, f1) ; .out(f)
  reg("pointer", function (S, o) {
    const P = B.path(o.pts, o.r == null ? 30 : o.r), c = B.col(o.color || "ink"), lw = o.w || 7, [x0, y0, x1, y1] = P.box, pd = 30;
    const s = sv("svg", { class: "bb-svg", width: x1 - x0 + 2 * pd, height: y1 - y0 + 2 * pd, viewBox: x0 - pd + " " + (y0 - pd) + " " + (x1 - x0 + 2 * pd) + " " + (y1 - y0 + 2 * pd) }, S.parent(o));
    s.style.left = px(x0 - pd); s.style.top = px(y0 - pd); s.style.zIndex = String(o.z == null ? 9 : o.z);
    const ln = sv("path", { d: P.d, fill: "none", stroke: c, "stroke-width": lw, "stroke-linecap": "round", "stroke-linejoin": "round" }, s);
    const end = P.at(P.L), a = Math.atan2(end.ty, end.tx), hl = lw * 2.6;
    const head = o.head === false ? null : sv("path", { d: "M" + (end.x - Math.cos(a - 0.5) * hl) + " " + (end.y - Math.sin(a - 0.5) * hl) + " L" + end.x + " " + end.y + " L" + (end.x - Math.cos(a + 0.5) * hl) + " " + (end.y - Math.sin(a + 0.5) * hl), fill: "none", stroke: c, "stroke-width": lw, "stroke-linecap": "round", "stroke-linejoin": "round" }, s);
    const H = handle(S, s, { L: P.L, P });
    const draws = [];
    H.draw = (f0, f1) => { draws.push([f0, f1]); return H; };
    S.later(() => {
      if (!draws.length) return;
      S.each((f) => {
        let d = 0; for (const q of draws) if (f >= q[0]) d = Math.max(d, P.L * B.trap(clamp01((f - q[0]) / Math.max(1, q[1] - q[0]))));
        ln.setAttribute("stroke-dasharray", o.dotted ? "0.1 " + lw * 2.4 : d.toFixed(1) + " 100000");
        if (o.dotted) s.style.clipPath = "none";
        s.style.opacity = d > 0.5 ? "" : "0";
        if (head) head.style.opacity = d >= P.L - 1 ? "1" : "0";
      });
    });
    return H;
  });
  // ---------------------------------------------------------------- racks of cards, files, address bars, a hand
  // S.cardRack({x, y (top-left), cols: 4, rows: 3, cw: 96, ch: 62, gap: 16}) - a rack of setting cards (Parameter Store).
  // .hl(f, [i...]) those cards flip to yellow ; .cardRect(i) {x, y, w, h} (parent px) ; .hideCard(i, f)
  reg("cardRack", function (S, o) {
    const cols = o.cols || 4, rows = o.rows || 3, cw = o.cw || 96, ch = o.ch || 62, gap = o.gap || 16, pad = 22;
    const W = 2 * pad + cols * cw + (cols - 1) * gap, Hh = 2 * pad + rows * ch + (rows - 1) * gap;
    const H = base(S, o, { w: W, h: Hh, ax: 0, ay: 0 });
    mk("div", "bb-abs", H.body, { width: px(W), height: px(Hh), background: C.white, border: "3px solid " + C.ink, borderRadius: "16px" });
    const cards = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const x = pad + c * (cw + gap), y = pad + r * (ch + gap);
      const mkc = (bg) => { const el = mk("div", "bp-card", H.body, { left: px(x), top: px(y), width: px(cw), height: px(ch), borderRadius: "9px", background: bg, zIndex: "2" }); mk("i", "bb-abs", el, { width: px(cw), height: "11px", background: C.ink }); mk("i", "bb-abs", el, { left: "12px", top: px(ch * 0.5), width: px(cw * 0.6), height: "6px", borderRadius: "3px", background: C.ink2 }); return el; };
      cards.push({ el: mkc(C.white), x, y, mkc });
    }
    Object.assign(H, { kind: "cardRack", cards });
    H.hl = (f, idx) => { idx.forEach((i, j) => { const c = cards[i], y = c.mkc(C.yellow); S.init(y, { opacity: 0 }); S.set(c.el, f - 6 + j * 2, { opacity: 0 }); arrive(S, y, f + j * 2, "flip", { dur: 7 }); c.hlEl = y; }); return H; };
    H.cardRect = (i) => { const c = cards[i], p = H.pos(0); return { x: p.x + c.x, y: p.y + c.y, w: cw, h: ch }; };
    H.hideCard = (i, f) => { const c = cards[i]; S.set([c.el].concat(c.hlEl ? [c.hlEl] : []), f, { opacity: 0 }); return H; };
    return H;
  });
  // S.fileSheet({x, y (top-left), name: "secret.txt", lines: ["password=1234"], size: 40, w}) - a file lying open: a page
  // with a folded corner, its name on top over a rule, its lines under it
  reg("fileSheet", function (S, o) {
    const size = o.size || 40, lines = o.lines || [], pad = Math.round(size * 0.7), lh = Math.round(size * 1.5);
    const w = o.w || Math.max(textW(o.name || "", size, 900, 0.02), ...lines.map((t) => textW(t, size, 700, 0))) + 2 * pad + size;
    const h = pad + size + pad * 0.8 + lines.length * lh + pad * 0.7, fold = Math.round(size * 1.1);
    const H = base(S, o, { w: w + 8, h: h + 8, ax: 4, ay: 4 });
    part(S, H.body, { w: w + 8, h: h + 8, vb: "-4 -4 " + (w + 8) + " " + (h + 8), fn: (p) => '<g ' + ST(1, p.ink) + '><path d="M0 0 H' + (w - fold) + " L" + w + " " + fold + " V" + h + ' H0 Z" fill="' + p.white + '"/><path d="M' + (w - fold) + " 0 V" + fold + " H" + w + '" fill="' + p.canvas + '"/>' +
      '<path d="M' + pad + " " + (pad + size + pad * 0.4) + " H" + (w - pad) + '" fill="none" stroke="' + p.ink2 + '"/></g>' });
    const nm = txt(H.body, o.name || "", { x: 4 + pad, y: 4 + pad, size });
    const ls = lines.map((t, i) => txt(H.body, t, { x: 4 + pad, y: 4 + pad + size + pad * 0.8 + i * lh, size, weight: 700, ls: 0 }));
    Object.assign(H, { kind: "fileSheet", nameEl: nm, lines: ls, w, h });
    return H;
  });
  // S.addrBar({x, y (top-left), text: "www...", size: 40, w}) - a browser address bar. .type(f0, f1) the address types on
  reg("addrBar", function (S, o) {
    const size = o.size || 40, pad = Math.round(size * 0.55), dots = size * 2.2, w = o.w || textW(o.text || "", size, 700, 0) + dots + 2 * pad, h = Math.round(size * 1.7);
    const H = base(S, o, { w: w + 8, h: h + 8, ax: 4, ay: 4 });
    part(S, H.body, { w: w + 8, h: h + 8, vb: "-4 -4 " + (w + 8) + " " + (h + 8), fn: (p) => '<g ' + ST(1, p.ink) + '><rect x="0" y="0" width="' + w + '" height="' + h + '" rx="' + h / 2 + '" fill="' + p.white + '"/>' +
      [0, 1, 2].map((i) => '<circle cx="' + (pad + size * 0.25 + i * size * 0.5) + '" cy="' + h / 2 + '" r="' + size * 0.13 + '" fill="' + p.ink2 + '" stroke="none"/>').join("") + "</g>" });
    const t = txt(H.body, o.text || "", { x: 4 + pad + dots - pad * 0.4, y: 4 + (h - size) / 2, size, weight: 700, ls: 0, chars: true });
    Object.assign(H, { kind: "addrBar", textEl: t, w, h });
    H.type = (f0, f1) => { typeOn(S, t._chars, f0, f1); return H; };
    H.endPt = (f) => H.pt(4 + w, 4 + h / 2, f);
    return H;
  });
  // S.hand({x, y (the grip point), size: 160, from: "top" | "left" | "right", z}) - an anonymous hand on an ink-2 sleeve,
  // reaching in from an edge. .reach(f0, f1, {x, y}) from beyond the edge to the point, ON f1 ; .lift(f0, f1, {x, y}) ;
  // .leave(f0, f1) back out past the edge ; pos(f) (for things it carries: thing.follow(f0, f1, hand, {dx, dy}))
  reg("hand", function (S, o) {
    const k = (o.size || 160) / 160, rot = { top: 0, left: -90, right: 90, bottom: 180 }[o.from || "top"];
    const H = base(S, o, { w: 160 * k, h: 420 * k, ax: 80 * k, ay: 380 * k, z: o.z == null ? 14 : o.z });
    part(S, H.body, { w: 160 * k, h: 420 * k, vb: "-80 -380 160 420", fn: (p) => '<g ' + ST(k, p.ink) + '><rect x="-34" y="-380" width="68" height="300" fill="' + p.ink2 + '"/><rect x="-40" y="-96" width="80" height="22" rx="6" fill="' + p.ink + '"/>' +
      '<path d="M-36 -74 V-6 Q-36 22 -18 26 H18 Q36 22 36 -6 V-74 Z" fill="' + p.white + '"/><path d="M-36 -40 Q-60 -36 -54 -6 Q-50 8 -36 6" fill="' + p.white + '"/><path d="M-14 -6 V20 M4 -6 V22 M20 -6 V20" fill="none"/></g>' });
    H.body.setAttribute("data-layout-allow-overflow", "");
    H.place(0, { r: rot });
    H.kind = "hand";
    const away = (q) => { const d = 900, a = (rot * Math.PI) / 180; return { x: q.x + Math.sin(a) * d, y: q.y - Math.cos(a) * d }; };
    H.reach = (f0, f1, q) => { H.place(f0, Object.assign(away(q), { r: rot })); H.moveTo(f0, f1, { x: q.x, y: q.y }, { ease: "out3" }); return H; };
    H.lift = (f0, f1, q) => H.moveTo(f0, f1, q, { ease: "inOut2" });
    H.leave = (f0, f1) => { const p = H.pos(f0); H.moveTo(f0, f1, away(p), { ease: "in3" }); return H; };
    return H;
  });
})();
