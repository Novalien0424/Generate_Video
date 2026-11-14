/* bobo-core.js — 波波線 shared runtime, part 1: math, scene + camera, lines, small components, board.
   Loaded once by index.html (after gsap.min.js); scene files call window.Bobo.
   Rules: every visual is a pure function of timeline time (no clock, no Math.random: seeded rng only);
   every call takes SCENE-LOCAL FRAMES; a method that names one frame names the frame where the move
   is COMPLETE (lands on the cued word); [f0, f1] methods run across that span. */
(function () {
  "use strict";
  const B = (window.Bobo = window.Bobo || {});
  const FPS = 30;
  const C = {
    canvas: "#FAFAF7", ink: "#111827", ink2: "#4B5563", rule: "#E5E7EB", order: "#FF6B3D", blue: "#0072CE",
    green: "#00A651", yellow: "#FFD100", red: "#E4002B", milk: "#C9A27E", matcha: "#7FB77E", white: "#FFFFFF",
  };
  const LINE = { order: C.order, photo: C.blue, blue: C.blue, second: C.blue, green: C.green, third: C.green,
    future: C.rule, rule: C.rule, ink: C.ink, ink2: C.ink2, red: C.red };
  const col = (k) => LINE[k] || C[k] || k;
  B.FPS = FPS; B.C = C; B.col = col;
  B._components = [];
  const reg = (name, fn) => { B[name] = fn; B._components.push(name); };
  B._reg = reg;

  // ---------------------------------------------------------------- math
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const EASE = {
    none: (u) => u,
    in2: (u) => u * u,
    out2: (u) => 1 - (1 - u) * (1 - u),
    inOut2: (u) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2),
    in3: (u) => u * u * u,
    out3: (u) => 1 - Math.pow(1 - u, 3),
    inOut3: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
    expo: (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u)),
    sine: (u) => -(Math.cos(Math.PI * u) - 1) / 2,
    back: (u) => { const s = 1.5; return 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2); },
  };
  // constant speed with eased start and stop (trapezoid velocity), a = ramp share
  function trap(u, a) {
    a = a || 0.25; u = clamp01(u);
    const v = 1 / (1 - a);
    if (u < a) return (v * u * u) / (2 * a);
    if (u <= 1 - a) return v * (a / 2 + (u - a));
    return 1 - (v * (1 - u) * (1 - u)) / (2 * a);
  }
  EASE.trap = (u) => trap(u, 0.25);
  const ease = (e) => (typeof e === "function" ? e : EASE[e] || EASE.inOut2);
  function rng(seed) { // mulberry32
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0; let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  Object.assign(B, { clamp01, lerp, EASE, ease, trap, rng });

  // ---------------------------------------------------------------- DOM helpers
  const NS = "http://www.w3.org/2000/svg";
  function mk(tag, cls, parent, style) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (style) Object.assign(e.style, style);
    if (parent) parent.appendChild(e);
    return e;
  }
  function sv(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function frag(parent, html) { // insert markup, return first element
    const t = document.createElement("template");
    t.innerHTML = html.trim();
    const e = t.content.firstElementChild;
    parent.appendChild(t.content);
    return e;
  }
  function svgFrag(parent, markup) { // SVG markup parsed in the SVG namespace, appended to an <svg>/<g>
    const t = document.createElement("template");
    t.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg">' + markup + "</svg>";
    const s = t.content.firstElementChild, first = s.firstElementChild;
    while (s.firstChild) parent.appendChild(s.firstChild);
    return first;
  }
  // a standalone <svg> holding markup drawn in viewBox vb, sized w×h, at (x, y) inside parent
  function svgBox(parent, markup, vb, w, h, x, y, cls) {
    const s = sv("svg", { class: "bb-svg" + (cls ? " " + cls : ""), width: w, height: h, viewBox: vb }, parent);
    s.style.left = (x || 0) + "px"; s.style.top = (y || 0) + "px";
    svgFrag(s, markup);
    return s;
  }
  const px = (v) => (typeof v === "number" ? v.toFixed(2) + "px" : v);
  Object.assign(B, { mk, sv, frag, svgFrag, svgBox, px });

  // ---------------------------------------------------------------- transit geometry
  // 45/90-degree polyline with rounded bends: SVG d, length L, point+tangent at arc length s.
  function path(pts, r) {
    r = r == null ? 60 : r;
    const segs = [];
    let d = "M " + pts[0][0] + " " + pts[0][1];
    let cur = pts[0];
    const add = (q) => { q.s0 = segs.length ? segs[segs.length - 1].s1 : 0; q.s1 = q.s0 + q.len; segs.push(q); };
    const line = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1e-6; return { k: "L", a, b, len, ux: dx / len, uy: dy / len }; };
    for (let i = 1; i < pts.length; i++) {
      const p = pts[i];
      if (i === pts.length - 1) { add(line(cur, p)); d += " L " + p[0] + " " + p[1]; break; }
      const n = pts[i + 1], prev = pts[i - 1];
      const l1 = Math.hypot(p[0] - prev[0], p[1] - prev[1]), l2 = Math.hypot(n[0] - p[0], n[1] - p[1]);
      const u1 = [(p[0] - prev[0]) / l1, (p[1] - prev[1]) / l1], u2 = [(n[0] - p[0]) / l2, (n[1] - p[1]) / l2];
      const cross = u1[0] * u2[1] - u1[1] * u2[0];
      const th = Math.acos(Math.max(-1, Math.min(1, u1[0] * u2[0] + u1[1] * u2[1])));
      if (th < 1e-4) { add(line(cur, p)); d += " L " + p[0] + " " + p[1]; cur = p; continue; }
      const rr = Math.min(r, (Math.min(l1, l2) * 0.49) / Math.tan(th / 2));
      const tt = rr * Math.tan(th / 2);
      const a = [p[0] - u1[0] * tt, p[1] - u1[1] * tt], b = [p[0] + u2[0] * tt, p[1] + u2[1] * tt];
      add(line(cur, a));
      d += " L " + a[0].toFixed(2) + " " + a[1].toFixed(2);
      const nrm = cross > 0 ? [-u1[1], u1[0]] : [u1[1], -u1[0]];
      const c = [a[0] + nrm[0] * rr, a[1] + nrm[1] * rr];
      const sweep = cross > 0 ? 1 : -1;
      add({ k: "A", c, r: rr, a0: Math.atan2(a[1] - c[1], a[0] - c[0]), sweep, len: rr * th });
      d += " A " + rr.toFixed(2) + " " + rr.toFixed(2) + " 0 0 " + (cross > 0 ? 1 : 0) + " " + b[0].toFixed(2) + " " + b[1].toFixed(2);
      cur = b;
    }
    const L = segs[segs.length - 1].s1;
    function at(s) {
      s = Math.max(0, Math.min(L, s));
      let g = segs[segs.length - 1];
      for (const q of segs) { if (s <= q.s1) { g = q; break; } }
      const f = s - g.s0;
      if (g.k === "L") return { x: g.a[0] + g.ux * f, y: g.a[1] + g.uy * f, tx: g.ux, ty: g.uy };
      const ang = g.a0 + g.sweep * (f / g.r);
      return { x: g.c[0] + g.r * Math.cos(ang), y: g.c[1] + g.r * Math.sin(ang), tx: -Math.sin(ang) * g.sweep, ty: Math.cos(ang) * g.sweep };
    }
    function sOf(pt) { // arc length of a point on a straight run (null if not on the line)
      let best = null, bd = 1.5;
      for (const q of segs) {
        if (q.k !== "L") continue;
        const f = (pt[0] - q.a[0]) * q.ux + (pt[1] - q.a[1]) * q.uy;
        if (f < -0.5 || f > q.len + 0.5) continue;
        const dd = Math.hypot(q.a[0] + q.ux * f - pt[0], q.a[1] + q.uy * f - pt[1]);
        if (dd < bd) { bd = dd; best = q.s0 + Math.max(0, Math.min(q.len, f)); }
      }
      return best;
    }
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    return { d, L, at, sOf, pts, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] };
  }
  B.path = path;

  // ---------------------------------------------------------------- scene + camera
  // S = Bobo.scene("s01", tl, {dur: 590, cam: {cx, cy, z}}). The scene file writes the skeleton
  // (#<id>-stage > #<id>-screen > #<id>-cam, #<id>-top, #<id>-hud); components fill it.
  B.scene = function (id, tl, o) {
    o = o || {};
    const $ = (s) => document.getElementById(id + "-" + s);
    const S = { id, tl, fps: FPS, dur: o.dur || 30, stage: $("stage"), screen: $("screen"), world: $("cam"), top: $("top"), hud: $("hud") };
    let n = 0;
    S.uid = (p) => id + "-" + (p || "e") + ++n;
    S.T = (f) => f / FPS;
    const renders = [], finishers = [];
    S.each = (fn) => renders.push(fn);
    S.later = (fn) => finishers.push(fn);
    // tweens in frames; GSAP owns element properties, the clock owns procedural state
    S.tween = (el, f0, f1, from, to, e) =>
      tl.fromTo(el, from, Object.assign({}, to, { duration: Math.max(0.001, (f1 - f0) / FPS), ease: e || "none", immediateRender: false }), Math.max(0, f0) / FPS);
    S.to = (el, f0, f1, to, e) => tl.to(el, Object.assign({}, to, { duration: Math.max(0.001, (f1 - f0) / FPS), ease: e || "power2.inOut" }), Math.max(0, f0) / FPS);
    S.set = (el, f, vals) => tl.set(el, vals, Math.max(0, f - 0.02) / FPS); // visible ON frame f, not before
    S.init = (el, vals) => gsap.set(el, vals);
    S.under = mk("div", "bb-abs", S.stage, { width: "1920px", height: "1080px", zIndex: "15" });
    S.parent = (opt) => (opt && opt.hud ? S.hud : opt && opt.under ? S.under : opt && opt.top ? S.top : (opt && opt.parent) || S.world);
    S.beats = [];
    // camera
    S.cam = camera(S, o.cam || {});
    const fx = sv("svg", { class: "bb-fx", width: 0, height: 0, "aria-hidden": "true" }, S.stage);
    const filt = sv("filter", { id: id + "-mb", x: "-5%", y: "-5%", width: "110%", height: "110%", "color-interpolation-filters": "sRGB" }, fx);
    const gb = sv("feGaussianBlur", { stdDeviation: "0 0" }, filt);
    S.now = { cx: 960, cy: 540, z: 1, tx: 0, ty: 0 };
    S.toScreen = (x, y) => ({ x: S.now.tx + S.now.z * x, y: S.now.ty + S.now.z * y });
    function render(f) {
      const k = S.cam.at(f);
      const sh = S.cam.shakeAt(f);
      const tx = 960 - k.z * k.cx + sh[0], ty = 540 - k.z * k.cy + sh[1];
      S.now = { cx: k.cx, cy: k.cy, z: k.z, tx, ty };
      if (S.world) S.world.style.transform = "translate(" + tx.toFixed(2) + "px," + ty.toFixed(2) + "px) scale(" + k.z.toFixed(5) + ")";
      const bl = S.cam.blurAt(f);
      S.now.blur = bl[0] + bl[1]; // the top layer (小單) is never blurred; riders draw their line's head sharp while this is on
      gb.setAttribute("stdDeviation", bl[0].toFixed(2) + " " + bl[1].toFixed(2));
      if (S.screen) S.screen.style.filter = bl[0] + bl[1] > 0.6 ? "url(#" + id + "-mb)" : "none";
      for (const fn of renders) fn(f);
    }
    S.render = render;
    S.finish = function () {
      for (const fn of finishers) fn();
      const D = S.dur / FPS;
      const clock = { _t: 0, get t() { return this._t; }, set t(v) { this._t = v; render(v * FPS + 1e-4); } };
      tl.fromTo(clock, { t: 0 }, { t: D, duration: D, ease: "none", immediateRender: false }, 0);
      render(0);
      return tl;
    };
    for (const k of B._components) S[k] = (...a) => B[k](S, ...a);
    return S;
  };

  // Camera: moves are sequential, never overlapping. move(f0, f1, {cx, cy, z | zMul}, {ease, blur});
  // follow(target, f0, f1, {dx, dy, z, lag, lockY, blend}); punch(f, {z}); shake(f, {amp, dur}); cut(f, {..}).
  function camera(S, start) {
    const st0 = { cx: start.cx == null ? 960 : start.cx, cy: start.cy == null ? 540 : start.cy, z: start.z || 1 };
    const moves = [], shakes = [];
    let sorted = null;
    const C = {
      move(f0, f1, to, o) { moves.push({ k: "move", f0, f1, to, ease: (o && o.ease) || "inOut2", blur: !!(o && o.blur) }); sorted = null; return C; },
      cut(f, to) { moves.push({ k: "move", f0: f - 0.02, f1: f - 0.01, to, ease: "none" }); sorted = null; return C; },
      punch(f, o) { o = o || {}; moves.push({ k: "move", f0: f - (o.dur || 6), f1: f, to: { zMul: o.z || 1.06 }, ease: "expo" }); sorted = null; return C; },
      follow(target, f0, f1, o) {
        o = o || {};
        moves.push({ k: "follow", f0, f1, target, dx: o.dx || 0, dy: o.dy || 0, z: o.z, lag: o.lag == null ? 8 : o.lag, blend: o.blend || 14, lockY: !!o.lockY, lockX: !!o.lockX, blur: o.blur !== false, cy1: o.cy1, z1: o.z1, dx1: o.dx1, dy1: o.dy1, ease: o.ease || "sine" });
        sorted = null; return C;
      },
      shake(f, o) { shakes.push({ f, amp: (o && o.amp) || 12, dur: (o && o.dur) || 12 }); return C; },
    };
    const goal = (m, from) => {
      const t = m.to;
      return { cx: t.cx == null ? from.cx : t.cx, cy: t.cy == null ? from.cy : t.cy, z: t.z != null ? t.z : t.zMul ? from.z * t.zMul : from.z };
    };
    const tgt = (m, from, f) => {
      const p = m.target.pos(f - m.lag), u = ease(m.ease)(clamp01((f - m.f0) / Math.max(1, m.f1 - m.f0)));
      const dx = m.dx1 == null ? m.dx : lerp(m.dx, m.dx1, u), dy = m.dy1 == null ? m.dy : lerp(m.dy, m.dy1, u);
      return { cx: m.lockX ? from.cx : p.x + dx, cy: m.lockY ? from.cy : p.y + dy, z: m.z == null ? from.z : m.z };
    };
    const mix = (a, b, u) => ({ cx: lerp(a.cx, b.cx, u), cy: lerp(a.cy, b.cy, u), z: lerp(a.z, b.z, u) });
    function walk(f) { // returns [state, activeMove]
      if (!sorted) sorted = moves.slice().sort((a, b) => a.f0 - b.f0);
      let c = st0;
      for (const m of sorted) {
        if (f < m.f0) break;
        if (m.k === "move") {
          const g = goal(m, c);
          if (f <= m.f1) return [mix(c, g, ease(m.ease)(clamp01((f - m.f0) / Math.max(1e-6, m.f1 - m.f0)))), m];
          c = g;
        } else {
          const ff = Math.min(f, m.f1);
          const span = ease(m.ease)(clamp01((ff - m.f0) / Math.max(1, m.f1 - m.f0)));
          let zIn = m.z == null ? c.z : lerp(c.z, m.z, EASE.inOut2(clamp01((ff - m.f0) / m.blend)));
          if (m.z1 != null) zIn = lerp(c.z, m.z1, span);
          const g = tgt(m, c, ff); g.z = zIn;
          if (m.cy1 != null) g.cy = lerp(c.cy, m.cy1, span);
          const u = EASE.inOut2(clamp01((ff - m.f0) / m.blend));
          const s = mix(c, g, u); s.z = zIn;
          if (f <= m.f1) return [s, m];
          c = s;
        }
      }
      return [c, null];
    }
    C.at = (f) => walk(f)[0];
    C.blurAt = (f) => {
      const [a, m] = walk(f);
      if (!m || !m.blur) return [0, 0];
      const b = walk(f - 1)[0];
      const bx = Math.abs(a.cx - b.cx) * b.z * 0.22, by = Math.abs(a.cy - b.cy) * b.z * 0.22;
      return bx >= by ? [bx, 0] : [0, by]; // streak along the dominant direction only (a diagonal pan reads as motion, not softness)
    };
    C.shakeAt = (f) => {
      let x = 0, y = 0;
      for (const s of shakes) {
        const u = (f - s.f) / s.dur;
        if (u < 0 || u > 1) continue;
        const k = Math.pow(1 - u, 2) * s.amp;
        x += k * Math.sin(u * Math.PI * 7); y += 0.6 * k * Math.sin(u * Math.PI * 9 + 1);
      }
      return [x, y];
    };
    return C;
  }

  // ---------------------------------------------------------------- arrivals and exits
  // Arrivals land ON frame f: oversize | flip | flipUp | left | right | top | bottom | drop | mask | maskUp | swing | cut.
  // Nothing fades up, nothing grows from 0. Exits (out) are ~55 % as long and end ON frame f.
  const EDGE = { left: 1, right: 1, top: 1, bottom: 1, drop: 1 };
  // Mask reveals on a wrapper with no box of its own (a station, a group div at 0×0) cannot use
  // percentage insets (they clip everything): measure the real box of what it contains and use px.
  // Elements with a real box keep the percentage insets (their output is unchanged).
  function maskBox(el) {
    const r0 = el.getBoundingClientRect();
    if (r0.width > 0.5 && r0.height > 0.5) return null;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, s = 0;
    el.querySelectorAll("*").forEach((d) => {
      const r = d.getBoundingClientRect();
      if (r.width < 0.5 || r.height < 0.5) return;
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
      if (!s) {
        if (d.offsetWidth > 0) s = r.width / d.offsetWidth;
        else if (d.width && d.width.baseVal && d.width.baseVal.value > 0) s = r.width / d.width.baseVal.value;
      }
    });
    if (!isFinite(x0)) return null;
    s = s || 1;
    const pad = 40;
    return { L: (x0 - r0.left) / s - pad, R: (x1 - r0.left) / s + pad, T: (y0 - r0.top) / s - pad, B: (y1 - r0.top) / s + pad };
  }
  const ins = (t, r, b, l) => "inset(" + t.toFixed(1) + "px " + r.toFixed(1) + "px " + b.toFixed(1) + "px " + l.toFixed(1) + "px)";
  B.maskBox = maskBox;
  const DUR = { oversize: 10, flip: 9, flipUp: 9, left: 14, right: 14, top: 14, bottom: 14, drop: 11, mask: 10, maskUp: 10, maskDown: 10, swing: 14, cut: 0, pop: 8 };
  B.DUR = DUR;
  function arrive(S, el, f, how, o) {
    o = o || {};
    how = how || "oversize";
    const d = o.dur != null ? o.dur : DUR[how] == null ? 10 : DUR[how];
    const f0 = f - d;
    S.init(el, { opacity: 0 });
    if (how === "cut") { S.set(el, f, { opacity: 1 }); return f; }
    S.set(el, f0, { opacity: 1 });
    const dist = o.dist || 1400;
    if (EDGE[how]) el.setAttribute("data-layout-allow-overflow", ""); // entrance travel from outside the frame
    switch (how) {
      case "oversize": S.tween(el, f0, f, { scale: o.from || 1.6 }, { scale: 1 }, "expo.out"); break;
      case "pop": S.tween(el, f0, f, { scale: o.from || 1.8 }, { scale: 1 }, "expo.out"); break;
      case "flip": S.tween(el, f0, f, { rotationX: -95, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: 0 }, "back.out(1.6)"); break;
      case "flipUp": S.tween(el, f0, f, { rotationX: 95, transformPerspective: 900, transformOrigin: "50% 100%" }, { rotationX: 0 }, "back.out(1.6)"); break;
      case "left": S.tween(el, f0, f, { x: -dist }, { x: 0 }, "expo.out"); break;
      case "right": S.tween(el, f0, f, { x: dist }, { x: 0 }, "expo.out"); break;
      case "top": S.tween(el, f0, f, { y: -dist }, { y: 0 }, "expo.out"); break;
      case "bottom": S.tween(el, f0, f, { y: dist }, { y: 0 }, "expo.out"); break;
      case "drop": S.tween(el, f0, f, { y: -(o.dist || 200) }, { y: 0 }, "back.out(1.3)"); break;
      case "mask": case "maskUp": case "maskDown": {
        const m = maskBox(el);
        if (m) { // zero-size wrapper: px insets from the real box (element size 0 → right/bottom insets are -R/-B)
          const full = ins(m.T, -m.R, -m.B, m.L);
          const from = how === "mask" ? ins(m.T, -m.L, -m.B, m.L) : how === "maskUp" ? ins(m.B, -m.R, -m.B, m.L) : ins(m.T, -m.R, -m.T, m.L);
          S.tween(el, f0, f, { clipPath: from }, { clipPath: full }, "power3.out");
        } else if (how === "mask") S.tween(el, f0, f, { clipPath: "inset(-30% 100% -30% -30%)" }, { clipPath: "inset(-30% -30% -30% -30%)" }, "power3.out");
        else if (how === "maskUp") S.tween(el, f0, f, { clipPath: "inset(100% -30% -30% -30%)" }, { clipPath: "inset(-30% -30% -30% -30%)" }, "power3.out");
        else S.tween(el, f0, f, { clipPath: "inset(-30% -30% 100% -30%)" }, { clipPath: "inset(-30% -30% -30% -30%)" }, "power3.out");
        break;
      }
      case "swing": S.tween(el, f0, f, { rotation: o.from || -50, transformOrigin: o.origin || "50% 0%" }, { rotation: 0 }, "back.out(1.4)"); break;
      default: break;
    }
    return f0;
  }
  function leave(S, el, f, how, o) {
    o = o || {};
    how = how || "right";
    const d = o.dur != null ? o.dur : Math.max(3, Math.round((DUR[how] || 10) * 0.55));
    const f0 = f - d, dist = o.dist || 1400;
    if (EDGE[how]) el.setAttribute("data-layout-allow-overflow", ""); // exit travel out of the frame
    switch (how) {
      case "cut": break;
      case "left": S.tween(el, f0, f, { x: 0 }, { x: -dist }, "power3.in"); break;
      case "right": S.tween(el, f0, f, { x: 0 }, { x: dist }, "power3.in"); break;
      case "top": S.tween(el, f0, f, { y: 0 }, { y: -dist }, "power3.in"); break;
      case "bottom": S.tween(el, f0, f, { y: 0 }, { y: dist }, "power3.in"); break;
      case "flip": S.tween(el, f0, f, { rotationX: 0, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in"); break;
      case "mask": case "maskUp": {
        const m = maskBox(el);
        if (m) S.tween(el, f0, f, { clipPath: ins(m.T, -m.R, -m.B, m.L) }, { clipPath: how === "mask" ? ins(m.T, -m.R, -m.B, m.R) : ins(m.T, -m.R, -m.T, m.L) }, "power3.in");
        else if (how === "mask") S.tween(el, f0, f, { clipPath: "inset(-30% -30% -30% -30%)" }, { clipPath: "inset(-30% -30% -30% 100%)" }, "power3.in");
        else S.tween(el, f0, f, { clipPath: "inset(-30% -30% -30% -30%)" }, { clipPath: "inset(-30% -30% 100% -30%)" }, "power3.in");
        break;
      }
      default: break;
    }
    S.set(el, f, { opacity: 0 });
    return f0;
  }
  B.arrive = arrive; B.leave = leave;
  // A handle wraps one element: in / out / to / set / hide / show / pulse / at.
  function handle(S, el, extra) {
    const H = { el, S };
    H.in = (f, how, o) => { arrive(S, el, f, how, o); return H; };
    H.out = (f, how, o) => { leave(S, el, f, how, o); return H; };
    H.to = (f0, f1, props, e) => { S.to(el, f0, f1, props, e); return H; };
    H.set = (f, props) => { S.set(el, f, props); return H; };
    H.show = (f) => { if (f == null) S.init(el, { opacity: 1 }); else S.set(el, f, { opacity: 1 }); return H; };
    H.hide = (f) => { if (f == null) S.init(el, { opacity: 0 }); else S.set(el, f, { opacity: 0 }); return H; };
    H.pulse = (f, o) => { // a beat of attention that peaks ON f
      o = o || {};
      S.tween(el, f - 4, f, { scale: 1 }, { scale: o.s || 1.08 }, "power2.out");
      S.tween(el, f, f + 8, { scale: o.s || 1.08 }, { scale: 1 }, "power2.inOut");
      return H;
    };
    return Object.assign(H, extra || {});
  }
  B.handle = handle;
  const place = (el, o) => {
    el.style.left = px(o.x || 0); el.style.top = px(o.y || 0);
    if (o.z != null) el.style.zIndex = String(o.z);
  };
  // centre/right anchoring through GSAP percent offsets (never a CSS translate on a tweened node)
  const anchor = (S, el, a) => {
    if (a === "center") S.init(el, { xPercent: -50, yPercent: -50 });
    else if (a === "right") S.init(el, { xPercent: -100 });
    else if (a === "top") S.init(el, { xPercent: -50 });
    else if (a === "bottom") S.init(el, { xPercent: -50, yPercent: -100 });
    else if (a === "midleft") S.init(el, { yPercent: -50 });
  };
  B._place = place; B._anchor = anchor;

  // ---------------------------------------------------------------- lines
  // S.line({pts, r, color, w, dotted, gap, z, parent}) → .draw(f0, f1, {s1, ease}) .full(f)
  // .slow(f, {s0, s1}) .normal(f) .fail(f, {from}) .recolour(f, color)   (status grammar)
  reg("line", function (S, o) {
    const P = path(o.pts, o.r);
    const w = o.w || 24, c = col(o.color || "order");
    const pad = w + 40;
    const [x0, y0, x1, y1] = P.box;
    const W = x1 - x0 + 2 * pad, Hh = y1 - y0 + 2 * pad;
    const svgEl = sv("svg", { class: "bb-svg bb-line", width: W, height: Hh, viewBox: x0 - pad + " " + (y0 - pad) + " " + W + " " + Hh }, S.parent(o));
    svgEl.style.left = px(x0 - pad); svgEl.style.top = px(y0 - pad); svgEl.style.zIndex = String(o.z == null ? 2 : o.z);
    svgEl.setAttribute("data-layout-allow-overflow", "");
    if (o.clipRight != null) svgEl.style.clipPath = "inset(-10px " + Math.max(0, W - (o.clipRight - (x0 - pad))).toFixed(1) + "px -10px -10px)"; // the line enters a building
    const main = sv("path", { d: P.d, stroke: c, "stroke-width": w }, svgEl);
    const grey = sv("path", { d: P.d, stroke: C.rule, "stroke-width": w + 1, opacity: 0 }, svgEl);
    const cut = sv("path", { d: P.d, stroke: o.bg || C.canvas, "stroke-width": w + 4, opacity: 0 }, svgEl);
    cut.style.strokeLinecap = "butt";
    const gap = o.gap || w * 2.2;
    const H = { P, L: P.L, el: svgEl, path: main, w, draws: [], at: P.at, sOf: P.sOf };
    H.draw = (f0, f1, q) => {
      q = q || {};
      const s0 = q.s0 != null ? q.s0 : H.draws.length ? H.draws[H.draws.length - 1].s1 : 0;
      H.draws.push({ f0, f1, s0, s1: q.s1 != null ? q.s1 : P.L, ease: q.ease || "trap" });
      return H;
    };
    H.full = (f) => H.draw(f - 0.02, f - 0.01, { s0: P.L, s1: P.L });
    H.drawnAt = (f) => {
      let d = 0;
      for (const q of H.draws) {
        if (f < q.f0) continue;
        const v = f >= q.f1 ? q.s1 : lerp(q.s0, q.s1, ease(q.ease)(clamp01((f - q.f0) / Math.max(1e-6, q.f1 - q.f0))));
        d = Math.max(d, v);
      }
      return d;
    };
    const dots = (len) => { // dotted route: round dots every `gap` up to len
      const nd = Math.floor(len / gap) + 1;
      let s = "";
      for (let i = 0; i < nd; i++) s += "0 " + gap.toFixed(2) + " ";
      return s + "0 100000";
    };
    const slows = [], fails = [], recols = [];
    H.slow = (f, q) => { q = q || {}; slows.push({ f, s0: q.s0 || 0, s1: q.s1 == null ? P.L : q.s1, end: Infinity }); return H; };
    H.normal = (f) => { for (const s of slows) if (s.end === Infinity && s.f < f) s.end = f; for (const s of fails) if (s.end === Infinity && s.f < f) s.end = f; return H; };
    H.fail = (f, q) => { q = q || {}; fails.push({ f, from: q.from || 0, end: Infinity }); return H; };
    H.recolour = (f, cc) => { recols.push({ f, c: col(cc) }); recols.sort((a, b) => a.f - b.f); return H; };
    S.each((f) => {
      const d = H.drawnAt(f);
      svgEl.style.opacity = d > 0.5 ? "1" : "0";
      main.setAttribute("stroke-dasharray", o.dotted ? dots(d) : d.toFixed(2) + " 100000");
      let cc = c;
      for (const r of recols) if (f >= r.f) cc = r.c;
      main.setAttribute("stroke", cc);
      // slow: gaps cut into the solid line, progressing along the segment over 8 frames ending ON f
      let cutStr = null;
      for (const s of slows) {
        if (f < s.f - 8 || f >= s.end) continue;
        const u = clamp01((f - (s.f - 8)) / 8), e1 = lerp(s.s0, s.s1, u);
        let str = "", pos = s.s0 + 22;
        while (pos + 20 < e1) { str += "20 24 "; pos += 44; }
        cutStr = [str + "0 100000", -(s.s0 + 22)];
      }
      cut.setAttribute("opacity", cutStr ? "1" : "0");
      if (cutStr) { cut.setAttribute("stroke-dasharray", cutStr[0]); cut.setAttribute("stroke-dashoffset", cutStr[1].toFixed(1)); }
      // failed: greyed beyond the break, spreading from it over 10 frames ending ON f
      let g = null;
      for (const s of fails) {
        if (f < s.f - 10 || f >= s.end) continue;
        const len = (Math.min(d, P.L) - s.from) * EASE.out2(clamp01((f - (s.f - 10)) / 10));
        g = Math.max(0.01, len).toFixed(1) + " 100000";
      }
      grey.setAttribute("opacity", g ? "1" : "0");
      if (g) { grey.setAttribute("stroke-dasharray", g); grey.setAttribute("stroke-dashoffset", (-fails[fails.length - 1].from).toFixed(1)); }
    });
    return H;
  });

  // Future network: faint lines and unnamed stations behind the story map (seeded, deterministic).
  // S.future({x0, y0, x1, y1, seed, n, step, lines:[pts…] (optional explicit), stations:[[x,y]…]})
  reg("future", function (S, o) {
    const R = rng(o.seed || 7), step = o.step || 120;
    const lines = (o.lines || []).slice();
    const n = o.n == null ? 6 : o.n;
    for (let i = 0; i < n; i++) {
      const pts = [];
      let x = o.x0 + Math.floor(R() * ((o.x1 - o.x0) / step)) * step, y = o.y0 + Math.floor(R() * ((o.y1 - o.y0) / step)) * step;
      if (R() < 0.5) x = o.x0 - step; else y = o.y0 - step;
      pts.push([x, y]);
      let dir = R() < 0.5 ? [1, 0] : [1, R() < 0.5 ? 1 : -1];
      if (y === o.y0 - step) dir = R() < 0.5 ? [0, 1] : [1, 1];
      for (let k = 0; k < 6; k++) {
        const len = (2 + Math.floor(R() * 4)) * step;
        x += dir[0] * len; y += dir[1] * len;
        pts.push([x, y]);
        if (x > o.x1 + step || y > o.y1 + step || y < o.y0 - step) break;
        const opts = dir[1] === 0 ? [[1, 1], [1, -1], [0, 1]] : [[1, 0], [1, 0], [0, 1]];
        dir = opts[Math.floor(R() * opts.length)];
      }
      if (pts.length > 1) lines.push(pts);
    }
    const g = { el: null, lines, paths: [] };
    const allx = lines.flat().map((p) => p[0]).concat([o.x0, o.x1]), ally = lines.flat().map((p) => p[1]).concat([o.y0, o.y1]);
    const bx0 = Math.min(...allx) - 60, by0 = Math.min(...ally) - 60, bw = Math.max(...allx) - bx0 + 60, bh = Math.max(...ally) - by0 + 60;
    const s = sv("svg", { class: "bb-svg", width: bw, height: bh, viewBox: bx0 + " " + by0 + " " + bw + " " + bh }, S.parent(o));
    s.style.left = px(bx0); s.style.top = px(by0); s.style.zIndex = String(o.z == null ? 0 : o.z);
    s.setAttribute("data-layout-ignore", "");
    const w = o.w || 16;
    lines.forEach((pts) => {
      const P = path(pts, 60);
      g.paths.push(sv("path", { d: P.d, fill: "none", stroke: C.rule, "stroke-width": w, "stroke-linecap": "round", "stroke-linejoin": "round" }, s));
    });
    const stations = (o.stations || []).slice();
    if (!o.stations) lines.forEach((pts) => { for (let k = 1; k < pts.length - 1; k++) if (R() < 0.6) stations.push(pts[k]); });
    stations.forEach((p) => sv("circle", { cx: p[0], cy: p[1], r: w * 1.1, fill: C.canvas, stroke: C.rule, "stroke-width": w * 0.55 }, s));
    g.el = s;
    g.recolour = (i, f, cc) => { S.set(g.paths[i], f, { attr: { stroke: col(cc) } }); return g; };
    return g;
  });

  // ---------------------------------------------------------------- small components
  // Text chip: S.chip({text, x, y, kind: ink|outline|order, size, anchor, hud, z, glyph}) — no yellow: yellow is the flap highlight and 慢 only
  reg("chip", function (S, o) {
    const el = mk("div", "bb-chip " + (o.kind || "ink"), S.parent(o));
    const size = o.size || 44;
    el.style.fontSize = px(size); el.style.padding = px(size * 0.34) + " " + px(size * 0.62);
    el.innerHTML = (o.glyph ? o.glyph : "") + "<span>" + o.text + "</span>";
    if (o.id) el.id = o.id;
    place(el, o); anchor(S, el, o.anchor);
    return handle(S, el);
  });
  // Plain text (body/poster roles): S.text({text, x, y, size, weight, color, anchor, hud})
  reg("text", function (S, o) {
    const el = mk("div", "bb-text", S.parent(o));
    el.style.fontSize = px(o.size || 44); el.style.fontWeight = String(o.weight || 700); el.style.color = col(o.color || "ink");
    el.textContent = o.text;
    place(el, o); anchor(S, el, o.anchor);
    return handle(S, el);
  });
  // Ink sign plate with a coloured left band (station names, labels, the display label):
  B.plateEl = function (parent, text, size, band, extra) {
    const el = mk("div", "bb-plate", parent);
    el.style.fontSize = px(size); el.style.height = px(size * 1.5); el.style.paddingRight = px(size * 0.5);
    const b = mk("i", "bb-band", el, { width: px(Math.max(10, size * 0.24)), marginRight: px(size * 0.42), background: col(band || "order") });
    const t = mk("b", "", el); t.textContent = text;
    if (extra) frag(el, extra);
    el._band = b;
    return el;
  };
  // Display label from oversize: S.label({text, x, y, size: 150, band, anchor, hud})
  reg("label", function (S, o) {
    const el = B.plateEl(S.parent(o), o.text, o.size || 150, o.band || "order");
    place(el, o); anchor(S, el, o.anchor);
    return handle(S, el);
  });
  // Step badge ①–⑥: S.step({n, x, y, size}) .drop(f); once placed it stays
  reg("step", function (S, o) {
    const size = o.size || 92;
    const el = mk("div", "bb-step", S.parent(o), { width: px(size), height: px(size), fontSize: px(size * 0.56) });
    el.textContent = String(o.n);
    place(el, { x: o.x - size / 2, y: o.y - size / 2, z: o.z == null ? 8 : o.z });
    const H = handle(S, el);
    H.drop = (f) => H.in(f, "drop", { dist: 160 });
    return H;
  });
  // 示意 badge, top-left of the screen: S.demo({text}) .in(f)
  reg("demo", function (S, o) {
    o = o || {};
    const el = mk("div", "bb-demo", S.hud);
    el.textContent = o.text || "示意";
    return handle(S, el);
  });
  // Hanging tag on a string: S.tag({text, x, y (pin), size, len}) .in(f) swings in
  reg("tag", function (S, o) {
    const size = o.size || 40, len = o.len == null ? 46 : o.len;
    const wrap = mk("div", "bb-abs", S.parent(o));
    place(wrap, { x: o.x, y: o.y, z: o.z == null ? 9 : o.z });
    const s = sv("svg", { class: "bb-svg", width: 20, height: len + 10, viewBox: "-10 -6 20 " + (len + 10) }, wrap);
    s.style.left = "-10px"; s.style.top = "-6px";
    sv("circle", { cx: 0, cy: 0, r: 5, fill: C.ink }, s);
    sv("path", { d: "M 0 0 L 0 " + len, stroke: C.ink, "stroke-width": 3 }, s);
    const t = mk("div", "bb-tag", wrap, { fontSize: px(size), padding: px(size * 0.28) + " " + px(size * 0.42), top: px(len) });
    t.textContent = o.text;
    S.init(t, { xPercent: -50 });
    const H = handle(S, wrap, { tagEl: t });
    H.in = (f, how, q) => { arrive(S, wrap, f, how || "swing", Object.assign({ origin: "0px 0px", from: -55 }, q)); return H; };
    return H;
  });
  // Speech bubble: S.bubble({text, x, y, size, tail: [dx, dy] relative to the box's bottom-left}) .pop(f) .sag(f0, f1)
  reg("bubble", function (S, o) {
    const size = o.size || 44;
    const wrap = mk("div", "bb-abs", S.parent(o));
    place(wrap, { x: o.x, y: o.y, z: o.z == null ? 10 : o.z });
    const box = mk("div", "bb-bubble", wrap, { fontSize: px(size), padding: px(size * 0.42) + " " + px(size * 0.6) });
    box.innerHTML = o.html || o.text;
    const tail = o.tail || [40, 50];
    const s = sv("svg", { class: "bb-svg", width: 120, height: 120, viewBox: "0 0 120 120" }, wrap);
    const hb = size * 1.84 + 8;
    s.style.left = px(14); s.style.top = px(hb - 6); s.style.zIndex = "2";
    sv("path", { d: "M 10 0 L " + (10 + tail[0]) + " " + tail[1] + " L 46 0", fill: C.white, stroke: C.ink, "stroke-width": 4, "stroke-linejoin": "round" }, s);
    sv("path", { d: "M 12 -1 L 44 -1", stroke: C.white, "stroke-width": 6 }, s);
    const H = handle(S, wrap, { box });
    H.pop = (f) => H.in(f, "oversize", { from: 1.4 });
    H.sag = (f0, f1) => { S.tween(wrap, f0, f1, { rotation: 0, y: 0 }, { rotation: 6, y: 26, transformOrigin: "0% 100%" }, "power2.in"); return H; };
    return H;
  });
  // Rubber stamp, a hard hit ON f: S.stamp({text, x, y, size, color: ink|order|red, rot}) .hit(f)
  reg("stamp", function (S, o) {
    const el = mk("div", "bb-stamp", S.parent(o), { fontSize: px(o.size || 64), padding: px((o.size || 64) * 0.18) + " " + px((o.size || 64) * 0.36), color: col(o.color || "ink") });
    el.textContent = o.text;
    place(el, { x: o.x, y: o.y, z: o.z == null ? 12 : o.z }); anchor(S, el, "center");
    S.init(el, { rotation: o.rot == null ? -10 : o.rot, opacity: 0 });
    const H = handle(S, el);
    H.hit = (f, q) => { S.set(el, f, { opacity: 1 }); S.tween(el, f, f + 5, { scale: 1.22 }, { scale: 1 }, "power3.out"); if (!q || q.shake !== false) S.cam.shake(f, { amp: 10, dur: 10 }); return H; };
    return H;
  });
  // Red strike (failed / struck out), a hard hit ON f: S.strike({x0, y0, x1, y1, w}) .hit(f)
  reg("strike", function (S, o) {
    const w = o.w || 12, minx = Math.min(o.x0, o.x1) - w, miny = Math.min(o.y0, o.y1) - w;
    const s = sv("svg", { class: "bb-svg", width: Math.abs(o.x1 - o.x0) + 2 * w, height: Math.abs(o.y1 - o.y0) + 2 * w }, S.parent(o));
    s.setAttribute("viewBox", minx + " " + miny + " " + (Math.abs(o.x1 - o.x0) + 2 * w) + " " + (Math.abs(o.y1 - o.y0) + 2 * w));
    s.style.left = px(minx); s.style.top = px(miny); s.style.zIndex = String(o.z == null ? 13 : o.z);
    sv("path", { d: "M " + o.x0 + " " + o.y0 + " L " + o.x1 + " " + o.y1, stroke: C.red, "stroke-width": w, "stroke-linecap": "round" }, s);
    const H = handle(S, s);
    S.init(s, { opacity: 0 });
    H.hit = (f) => { S.set(s, f, { opacity: 1 }); return H; };
    return H;
  });
  // Check mark drawn in 6 frames, complete ON f: S.tick({x, y, size, color}) .draw(f)
  reg("tick", function (S, o) {
    const size = o.size || 64;
    const s = sv("svg", { class: "bb-svg", width: size, height: size, viewBox: "-32 -32 64 64" }, S.parent(o));
    s.style.left = px(o.x - size / 2); s.style.top = px(o.y - size / 2); s.style.zIndex = String(o.z == null ? 9 : o.z);
    if (o.disc !== false) sv("circle", { r: 29, fill: o.disc === "order" ? C.order : C.white, stroke: C.ink, "stroke-width": 4 }, s);
    const p = sv("path", { d: "M -14 1 L -4 11 L 15 -10", fill: "none", stroke: col(o.color || "ink"), "stroke-width": 7, "stroke-linecap": "round", "stroke-linejoin": "round", pathLength: 100, "stroke-dasharray": "100 200", "stroke-dashoffset": 100 }, s);
    S.init(s, { opacity: 0 });
    const H = handle(S, s);
    H.draw = (f) => { S.set(s, f - 7, { opacity: 1 }); S.tween(s, f - 7, f - 3, { scale: 1.4 }, { scale: 1 }, "expo.out"); S.tween(p, f - 5, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.out"); return H; };
    // show = the finished tick (drawn), not the empty disc
    H.show = (f) => { if (f == null) { S.init(s, { opacity: 1 }); S.init(p, { attr: { "stroke-dashoffset": 0 } }); } else { S.set(s, f, { opacity: 1 }); S.set(p, f, { attr: { "stroke-dashoffset": 0 } }); } return H; };
    return H;
  });
  // Spreading ring (tap feedback), starts ON f: S.ring({x, y, r0, r1, color, w}) .spread(f)
  reg("ring", function (S, o) {
    const r1 = o.r1 || 150, w = o.w || 10;
    const s = sv("svg", { class: "bb-svg", width: 2 * r1 + 2 * w, height: 2 * r1 + 2 * w, viewBox: -(r1 + w) + " " + -(r1 + w) + " " + (2 * r1 + 2 * w) + " " + (2 * r1 + 2 * w) }, S.parent(o));
    s.style.left = px(o.x - r1 - w); s.style.top = px(o.y - r1 - w); s.style.zIndex = String(o.z == null ? 11 : o.z);
    s.setAttribute("data-layout-ignore", "");
    const c = sv("circle", { r: o.r0 || 30, fill: "none", stroke: col(o.color || "order"), "stroke-width": w }, s);
    S.init(s, { opacity: 0 });
    const H = handle(S, s);
    H.spread = (f) => {
      S.set(s, f, { opacity: 1 });
      S.tween(c, f, f + 14, { attr: { r: o.r0 || 30, "stroke-width": w } }, { attr: { r: r1, "stroke-width": 1 } }, "power2.out");
      S.set(s, f + 14, { opacity: 0 });
      return H;
    };
    return H;
  });
  // The finger that taps, tip ON (x, y) at frame f: S.finger({hud}) .tap(f, {x, y, angle, hold})
  reg("finger", function (S, o) {
    o = o || {};
    const el = mk("div", "bb-finger", S.parent(o));
    mk("div", "fg-body", el); mk("div", "fg-nail", el);
    const fs = o.scale || 1;
    el.style.zIndex = String(o.z == null ? 15 : o.z);
    el.setAttribute("data-layout-allow-overflow", "");
    S.init(el, { opacity: 0, transformOrigin: "48px 48px" });
    const H = handle(S, el);
    H.tap = (f, q) => {
      const ang = q.angle == null ? -32 : q.angle, rad = (ang * Math.PI) / 180;
      el.style.left = px(q.x - 48); el.style.top = px(q.y - 48);
      const ax = -Math.sin(rad), ay = Math.cos(rad); // finger axis, tip → base
      const far = (q.far || 760) * fs, near = 26 * fs;
      S.set(el, f - 16, { opacity: 1 });
      S.init(el, { rotation: ang, scale: fs });
      S.tween(el, f - 16, f - 4, { x: ax * far, y: ay * far }, { x: ax * near, y: ay * near }, "expo.out");
      S.tween(el, f - 4, f, { x: ax * near, y: ay * near }, { x: 0, y: 0 }, "power2.in");
      const up = f + (q.hold || 3);
      S.tween(el, up, up + 4, { x: 0, y: 0 }, { x: ax * near, y: ay * near }, "power2.out");
      S.tween(el, up + 4, up + 12, { x: ax * near, y: ay * near }, { x: ax * far, y: ay * far }, "power3.in");
      S.set(el, up + 12, { opacity: 0 });
      return H;
    };
    return H;
  });

  // ---------------------------------------------------------------- the split-flap board
  // S.board({x, y, cols, rows, g (glyph px), band, idle: ["Vortex 茶鋪"], hang, badge, hud, z})
  // .flip(f, ["訂單成立"], {hl: "all" | [[r, c]…], stagger, at: [f…], align: "left" | "center"}) — the first tile
  // lands ON f, the rest cascade left→right, top→bottom (or each changed tile lands on its own frame in `at`,
  // e.g. the spoken characters). The board is never blank: idle text is its rest state, centred on the row.
  // Tiles: one CJK character (or digit, symbol, single letter) per tile; a run of 2+ Latin letters packs two
  // letters per tile as two half-width tiles, and a space touching the run is dropped, so "Vortex 茶鋪" is
  // Vo · rt · ex · 茶 · 鋪 = five tile-widths (cols defaults to the idle text's width, at least 4).
  const FLAP = { n: { bg: C.ink2, fg: C.white }, hl: { bg: C.yellow, fg: C.ink } };
  B.FLAP = FLAP;
  // the Vortex by VIVOTEK lockups (official files, shipped by hfgroup into assets/bobo; drawn with <img> only)
  B.LOGO = { canvas: "assets/bobo/vortexcloud-logo.svg", white: "assets/bobo/vortexcloud-logo-white.svg", canvasRatio: 921 / 176, whiteRatio: 281 / 55 };
  B.boardRow = (txt) => { // a row's text → the face of each tile slot, left to right
    const a = Array.from(txt || ""), out = [];
    for (let i = 0; i < a.length;) {
      let j = i;
      while (j < a.length && /[A-Za-z]/.test(a[j])) j++;
      if (j - i >= 2) {
        if (out.length && out[out.length - 1] === " ") out.pop();
        for (let k = i; k < j; k += 2) out.push(a[k] + (k + 1 < j ? a[k + 1] : " "));
        i = j; if (a[i] === " ") i++;
      } else { out.push(a[i]); i++; }
    }
    return out;
  };
  // tiles: [{el, seq:[[glyph, colours]] then [f, glyph, colours]…}] — builds half layers + flips. A two-letter
  // glyph ("Vo") is drawn as two half-width tiles with the board's gap between them.
  B.flapTiles = function (S, tiles, tw, th, g, gap) {
    const gp = gap == null ? Math.round(g * 0.13) : gap, pw = (tw - gp) / 2, rad = px(g * 0.1);
    tiles.forEach((T) => {
      const tops = [], bots = [];
      T.seq.forEach((st, k) => {
        const glyph = k === 0 ? st[0] : st[1], cc = k === 0 ? st[1] : st[2];
        const pair = Array.from(glyph);
        const half = (cls, z) => {
          const r0 = cls === "top" ? rad + " " + rad + " 0 0" : "0 0 " + rad + " " + rad;
          const split = pair.length === 2;
          const h = mk("div", "half " + cls, T.el, { width: px(tw), height: px(th / 2), top: cls === "top" ? "0px" : px(th / 2), background: split ? "transparent" : cc.bg, zIndex: String(z),
            borderRadius: r0 });
          h.setAttribute("data-layout-ignore", ""); // clipped half-glyph layers: not auditable as text
          if (split) pair.forEach((ch, j) => {
            const hp = mk("div", "hp", h, { left: px(j ? tw - pw : 0), width: px(pw), height: px(th / 2), background: cc.bg, borderRadius: r0 });
            const sp = mk("span", "", hp, { width: px(pw), height: px(th), lineHeight: px(th), fontSize: px(Math.round(g * 0.8)), top: cls === "top" ? "0px" : px(-th / 2), color: cc.fg });
            sp.textContent = ch === " " ? "" : ch;
          });
          else {
            const sp = mk("span", "", h, { width: px(tw), height: px(th), lineHeight: px(th), fontSize: px(g), top: cls === "top" ? "0px" : px(-th / 2), color: cc.fg });
            sp.textContent = glyph;
          }
          if (k > 0) S.init(h, { opacity: 0 });
          return h;
        };
        tops.push(half("top", 100 - k)); bots.push(half("bot", k + 1));
      });
      mk("i", "hinge", T.el, { top: px(th / 2 - 1), width: px(tw) });
      for (let k = 1; k < T.seq.length; k++) {
        const f = T.seq[k][0]; // landing frame
        const f0 = f - 6;
        S.set([tops[k], bots[k]], f0, { opacity: 1 });
        S.tween(tops[k - 1], f0, f0 + 2.4, { rotationX: 0, transformOrigin: "50% 100%", transformPerspective: 520 }, { rotationX: -90 }, "power1.in");
        S.tween(bots[k], f0 + 2.4, f, { rotationX: 90, transformOrigin: "50% 0%", transformPerspective: 520 }, { rotationX: 0 }, "back.out(1.8)");
        S.set(tops[k - 1], f0 + 2.6, { opacity: 0 });
        S.set(bots[k - 1], f + 0.2, { opacity: 0 });
      }
    });
  };
  reg("board", function (S, o) {
    const idle = o.idle || ["Vortex 茶鋪"];
    const cols = o.cols || Math.max(4, ...idle.map((t) => B.boardRow(t).length)), rows = o.rows || 1, g = o.g || 96;
    const tw = Math.round(g * 1.28), th = Math.round(g * 1.72), gap = Math.round(g * 0.13), pad = Math.round(g * 0.3), band = Math.round(g * 0.1);
    const badgeW = o.badge === false ? 0 : Math.round(th * 0.62);
    const W = pad + (badgeW ? badgeW + pad : 0) + cols * tw + (cols - 1) * gap + pad, Hh = band + pad + rows * th + (rows - 1) * gap + pad;
    const el = mk("div", "bb-board", S.parent(o), { width: px(W), height: px(Hh) });
    place(el, { x: o.x, y: o.y, z: o.z == null ? 6 : o.z });
    if (o.hang !== false) [0.22, 0.78].forEach((u) => mk("i", "bd-hang", el, { left: px(W * u), top: px(-(o.hangLen || 1400)), height: px(o.hangLen || 1400) }));
    const plate = mk("div", "bd-plate", el);
    mk("i", "bd-band", plate, { height: px(band), background: col(o.band || "order") });
    if (badgeW) {
      const bs = sv("svg", { class: "bb-svg", width: badgeW, height: badgeW, viewBox: "-50 -50 100 100" }, plate);
      bs.style.left = px(pad); bs.style.top = px(band + pad + (rows * th + (rows - 1) * gap - badgeW) / 2);
      sv("circle", { r: 48, fill: C.order }, bs);
      svgFrag(bs, '<g transform="scale(0.5) translate(0 76)">' + B.danMini() + "</g>");
    }
    const x0 = pad + (badgeW ? badgeW + pad : 0);
    const tiles = [];
    // the face of slot c in row r: idle text is centred on the row (whole tiles), flips are left-aligned
    // unless {align: "center"}
    const glyphAt = (rowsTxt, r, c, center) => {
      const t = B.boardRow(rowsTxt[r] || ""), off = center && t.length < cols ? Math.floor((cols - t.length) / 2) : 0;
      return t[c - off] || " ";
    };
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const t = mk("div", "bb-tile", plate, { left: px(x0 + c * (tw + gap)), top: px(band + pad + r * (th + gap)), width: px(tw), height: px(th) });
      tiles.push({ el: t, r, c, seq: [[glyphAt(idle, r, c, true), FLAP.n]] });
    }
    const H = handle(S, el, { tiles, W, H: Hh, tw, th });
    H.flip = (f, txt, q) => {
      q = q || {};
      const stg = q.stagger == null ? 2 : q.stagger;
      const isHl = (r, c) => q.hl === "all" || (Array.isArray(q.hl) && q.hl.some((p) => p[0] === r && p[1] === c));
      let k = 0;
      tiles.forEach((T) => {
        const last = T.seq[T.seq.length - 1];
        const lastG = T.seq.length === 1 ? last[0] : last[1], lastC = T.seq.length === 1 ? last[1] : last[2];
        const ng = glyphAt(txt, T.r, T.c, (q.align || o.align) === "center"), nc = isHl(T.r, T.c) ? FLAP.hl : FLAP.n;
        if (ng === lastG && nc === lastC) return;
        T.seq.push([q.at ? q.at[Math.min(k, q.at.length - 1)] : f + k * stg, ng, nc]); k++;
      });
      return H;
    };
    S.later(() => B.flapTiles(S, tiles, tw, th, g, gap));
    return H;
  });
})();
