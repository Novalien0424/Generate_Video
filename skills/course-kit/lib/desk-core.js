/* desk-core.js — the 值班桌 library core: palette, text metrics, DOM helpers, the scene clock (frames), the camera
   and the handle every component returns. Pure functions of the timeline: no timers, no clocks, no randomness
   (Desk.rng(seed) for anything that must look irregular). Every time argument is a SCENE-LOCAL FRAME.
   Read references/library.md for the API; components live in desk-table.js, desk-paper.js, desk-hardware.js and
   desk-photo.js. */
(function () {
  const FPS = 30;
  const C = {
    mat: "#1F4E4A", paper: "#FFF6E0", ink: "#161616", shadow: "#143532", amber: "#FFB000", teal: "#9FD3C7",
    grey: "#B8C2BC", red: "#E4002B", tint: "#CFE6D8", tealDk: "#5F978B", mute: "#6F7B76", screen: "#DFF0EA",
    metal: "#C9E4DC", stampTeal: "#2F8F7C",
  };
  const D = (window.Desk = { FPS, C, _comp: [] });
  D.def = (name, fn) => { D[name] = fn; D._comp.push(name); };
  const px = (v) => (typeof v === "number" ? v.toFixed(2).replace(/\.?0+$/, "") + "px" : v);
  D.px = px;
  D.clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  D.lerp = (a, b, u) => a + (b - a) * u;

  // ------------------------------------------------------------------ text metrics
  // window.DeskMetrics (assets/fonts/metrics.js, written by hfgroup.py sync from the subset fonts) holds the real
  // advance width of every character on screen, in em, per face: black, bold, medium (Noto Sans CJK TC), mono (JetBrains
  // Mono; characters it lacks fall back to Noto Bold, as the CSS stack does). The fallback below is for a first
  // build before sync has run; layouts may then be a few px off, never wrong in kind.
  function adv(ch, face) {
    const M = window.DeskMetrics;
    if (M) {
      if (face === "mono") { if (M.mono && M.mono[ch] != null) return M.mono[ch]; if (M.bold && M.bold[ch] != null) return M.bold[ch]; }
      else if (M[face] && M[face][ch] != null) return M[face][ch];
      else if (face === "medium" && M.bold && M.bold[ch] != null) return M.bold[ch];   // a sync before Medium existed
    }
    const c = ch.codePointAt(0);
    if (face === "mono" && c < 0x2000) return 0.6;
    if (c >= 0x2e80 || c === 0x2260 || c === 0x2192 || c === 0x2026 || c === 0x25cb) return 1.0;
    if (c === 32) return 0.23;
    if (c >= 48 && c <= 57) return 0.56;
    if (c >= 65 && c <= 90) return 0.68;
    if (c >= 97 && c <= 122) return 0.55;
    return 0.42;
  }
  /** Width in px of `text` set at `size` px in face "black" | "bold" | "medium" | "mono". */
  D.tw = function (text, size, face) {
    let w = 0;
    for (const ch of String(text)) w += adv(ch, face || "black");
    return w * size;
  };
  /** Split text into lines no wider than maxW (CJK breaks anywhere except before closing punctuation). */
  D.wrap = function (text, size, face, maxW) {
    const lines = [];
    let cur = "";
    const noStart = "，。、：；！？）」』》％%";
    for (const ch of String(text)) {
      if (cur && D.tw(cur + ch, size, face) > maxW && !noStart.includes(ch)) { lines.push(cur); cur = ch; }
      else cur += ch;
    }
    if (cur) lines.push(cur);
    return lines;
  };

  // ------------------------------------------------------------------ DOM helpers
  D.mk = function (tag, cls, parent, style, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (style) for (const k in style) e.style[k] = typeof style[k] === "number" && !/zIndex|opacity|fontWeight|lineHeight|flex/.test(k) ? px(style[k]) : style[k];
    if (html != null) e.innerHTML = html;
    if (parent) parent.appendChild(e);
    return e;
  };
  const NS = "http://www.w3.org/2000/svg";
  D.sv = function (tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  /** An absolutely placed <svg> box at (x, y) of w × h in its parent, drawn in its own px. */
  D.svgBox = function (parent, x, y, w, h, z) {
    const box = D.mk("div", "dk-abs", parent, { left: x, top: y, width: w, height: h, zIndex: z || 1 });
    const s = D.sv("svg", { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: "dk-svg" }, box);
    return { box, svg: s };
  };
  D.esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  /** Seeded generator (mulberry32): the only randomness allowed. */
  D.rng = function (seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };
  /** Mark an element with an opt-out attribute (legitimate uses only; see README "Opt-out attributes"). */
  D.allow = function (el, what) { el.setAttribute("data-layout-" + what, ""); return el; };

  // ------------------------------------------------------------------ scene
  /* S = Desk.scene("s01", tl, {dur}). hfkit writes the skeleton: #<id>-stage > #<id>-shake > #<id>-world (camera;
     holds #<id>-mat) and #<id>-hud (screen space). Components draw into S.world unless given {hud: true}. */
  D.scene = function (id, tl, o) {
    o = o || {};
    const $ = (s) => document.getElementById(id + "-" + s);
    const S = { id, tl, fps: FPS, dur: o.dur || 30, stage: $("stage"), shakeEl: $("shake"), world: $("world"), hud: $("hud") };
    let n = 0;
    S.uid = (p) => id + "-" + (p || "e") + ++n;
    S.T = (f) => f / FPS;
    const at = (f) => Math.max(0, f) / FPS;
    /** tween to `vars` across [f0, f1] (default ease power3.out: arrivals) */
    S.to = (el, f0, f1, vars, ease) =>
      tl.to(el, Object.assign({}, vars, { duration: Math.max(0.001, (f1 - f0) / FPS), ease: ease || "power3.out" }), at(f0));
    S.fromTo = (el, f0, f1, from, to, ease) =>
      tl.fromTo(el, from, Object.assign({}, to, { duration: Math.max(0.001, (f1 - f0) / FPS), ease: ease || "power3.out", immediateRender: false }), at(f0));
    /** instant change, visible ON frame f (not before) */
    S.set = (el, f, vars) => (f <= 0 ? gsap.set(el, vars) : tl.set(el, vars, (f - 0.02) / FPS));
    S.init = (el, vars) => gsap.set(el, vars);
    S.keys = (el, f0, frames) => { // frames: [{f, ...vars, ease}] absolute frame ends, run in order from f0
      let t = f0;
      for (const k of frames) { const v = Object.assign({}, k); delete v.f; S.to(el, t, k.f, v, k.ease || "power2.inOut"); t = k.f; }
    };
    /** cursor/lamp blink on the scene's fixed grid (on for half a period, off for half), across [f0, f1); on at f1 */
    S.blink = function (el, f0, f1, period) {
      period = period || 30;
      const h = period / 2;
      let k = Math.ceil(f0 / h);
      S.set(el, f0, { opacity: 1 });
      for (let f = k * h; f < f1; f += h) { if (f > f0) S.set(el, f, { opacity: Math.round(f / h) % 2 === 0 ? 1 : 0 }); }
      S.set(el, f1, { opacity: 1 });
    };
    S.parent = (opt) => (opt && opt.hud ? S.hud : (opt && opt.parent) || S.world);
    // procedural state driven by one clock tween (for anything GSAP cannot tween directly)
    const renders = [];
    S.each = (fn) => renders.push(fn);
    // camera: the world's transform; screen = (p − c)·z + (960, 540). Calls in time order.
    const world = S.world;
    gsap.set(world, { transformOrigin: "0 0" });
    const cam = { cx: 960, cy: 540, z: 1 };
    const camVars = (c) => ({ x: 960 - c.z * c.cx, y: 540 - c.z * c.cy, scale: c.z });
    // every camera call is also kept as a key (world transform from → to across [f0, f1], its ease), so the camera
    // at any frame can be computed exactly (S.cam.at / view; edge entrances with S.cam.edges())
    let cam0 = camVars(cam);
    const camKeys = [];
    const camKey = (f0, f1, from, to, ease) => camKeys.push({ f0, f1, from: camVars(from), to: camVars(to), ease });
    const camT = (f) => {
      let T = cam0;
      for (const k of camKeys) {
        if (f >= k.f1) { T = k.to; continue; }
        if (f > k.f0) {
          const u = gsap.parseEase(k.ease)((f - k.f0) / (k.f1 - k.f0));
          return { x: D.lerp(k.from.x, k.to.x, u), y: D.lerp(k.from.y, k.to.y, u), scale: D.lerp(k.from.scale, k.to.scale, u) };
        }
        break;
      }
      return T;
    };
    let edgesOn = false;
    S.cam = {
      get state() { return Object.assign({}, cam); },
      /** where the camera starts (frame 0) */
      start(c) { Object.assign(cam, c); gsap.set(world, camVars(cam)); cam0 = camVars(cam); return S.cam; },
      /** a move across [f0, f1] (power2.inOut): between reads only, never while new text is read */
      move(f0, f1, c, ease) { const a = Object.assign({}, cam); Object.assign(cam, c); camKey(f0, f1, a, cam, ease || "power2.inOut"); S.to(world, f0, f1, camVars(cam), ease || "power2.inOut"); return S.cam; },
      /** a hard change on frame f */
      cut(f, c) { const a = Object.assign({}, cam); Object.assign(cam, c); camKey(f, f, a, cam, "none"); S.set(world, f, camVars(cam)); return S.cam; },
      /** a small punch-in on frame f (z × k, eased in over 4 frames), easing back over `back` frames (0 = stay) */
      punch(f, k, back) {
        k = k || 1.04; back = back == null ? 14 : back;
        const base = Object.assign({}, cam), up = Object.assign({}, cam, { z: cam.z * k });
        S.to(world, f - 4, f, camVars(up), "power2.out");
        camKey(f - 4, f, base, up, "power2.out");
        if (back) { S.to(world, f + 2, f + 2 + back, camVars(base), "power2.inOut"); camKey(f + 2, f + 2 + back, up, base, "power2.inOut"); }
        else Object.assign(cam, up);
        return S.cam;
      },
      /** world point → screen point under the camera as it is at the end of the last call */
      toScreen(x, y) { return { x: (x - cam.cx) * cam.z + 960, y: (y - cam.cy) * cam.z + 540 }; },
      /** the camera {cx, cy, z} on frame f, from every camera call made so far (calls in time order) */
      at(f) { const T = camT(f); return { cx: (960 - T.x) / T.scale, cy: (540 - T.y) / T.scale, z: T.scale }; },
      /** the part of the world the frame shows on frame f: {x, y, w, h, z} in world px */
      view(f) { const T = camT(f); return { x: -T.x / T.scale, y: -T.y / T.scale, w: 1920 / T.scale, h: 1080 / T.scale, z: T.scale }; },
      /** from here on, edge entrances and exits (in/out "left" | "right" | "top" | "bottom") of world elements start
          and end beyond the frame edge as the camera has it on that frame (opt-in: the default keeps the unmoved-camera
          distances every delivered episode was built with). Evaluated when the timeline first plays, so the camera
          calls may come later in the script. */
      edges(on) { edgesOn = on !== false; return S.cam; },
      get edgesOn() { return edgesOn; },
    };
    /** the desk takes a knock (a stamp, a heavy landing): the whole picture jolts `amp` px for 4 frames */
    S.shake = function (f, amp) {
      amp = amp || 6;
      S.keys(S.shakeEl, f, [{ f: f + 1, x: amp * 0.6, y: amp, ease: "none" }, { f: f + 2, x: -amp * 0.4, y: -amp * 0.5, ease: "none" }, { f: f + 4, x: 0, y: 0, ease: "power2.out" }]);
    };
    // the rough edge of stamp impressions (deterministic turbulence)
    const fx = D.sv("svg", { width: 0, height: 0, style: "position:absolute", "aria-hidden": "true" }, S.stage);
    const filt = D.sv("filter", { id: id + "-rough", x: "-5%", y: "-5%", width: "110%", height: "110%" }, fx);
    D.sv("feTurbulence", { type: "fractalNoise", baseFrequency: "0.9", numOctaves: "1", seed: "7", result: "n" }, filt);
    D.sv("feDisplacementMap", { in: "SourceGraphic", in2: "n", scale: "3.5" }, filt);
    S.rough = "url(#" + id + "-rough)";
    S.finish = function () {
      const Dsec = S.dur / FPS;
      if (renders.length) {
        const clock = { _t: 0, get t() { return this._t; }, set t(v) { this._t = v; const f = v * FPS + 1e-4; for (const fn of renders) fn(f); } };
        tl.fromTo(clock, { t: 0 }, { t: Dsec, duration: Dsec, ease: "none", immediateRender: false }, 0);
        for (const fn of renders) fn(0);
      }
      tl.set({}, {}, Dsec);
      return tl;
    };
    for (const k of D._comp) S[k] = (...a) => D[k](S, ...a);
    return S;
  };

  // ------------------------------------------------------------------ the handle
  /* Every component returns a handle built here: H.el, H.box = {x, y, w, h} in its parent's px, and
       in(f, how, o)  arrival complete ON f: "left" | "right" | "top" | "bottom" (slide from that frame edge, 9 frames,
                      power3.out) · "oversize" (set down from 1.14×, hard settle, 8 frames) · "drop" (falls 36 px,
                      5 frames) · "print" (uncovers left to right on itself, 8 frames) · "cut" (on f). o: {dur, dist}
       out(f, how, o) leave, gone ON f: edges (7 frames, power2.in) · "lift" (rises 60 px from wherever it is now,
                      grows 8 % of its current scale, and goes; 6 frames; o.dist) · "cut"
       outBy(f, {x, y}, o) leave by a given move (S.groupOut gives each member the same one)
       show(f) / hide(f) / set(f, vars) / to(f0, f1, vars, ease) / pulse(f) (one 6 % beat peaking on f)
     Before its first in()/show() a handle is hidden only if it was made with {hidden: true}, or if in()/show() is
     called before any out()/hide(); components that arrive later are made hidden by passing hidden: true (in() does
     it for you when called). Re-entry: in()/show() after an out() first puts back what that out() left (edge
     position, the lift's rise and growth, the print's clip), so the element is visible from its entrance to the
     out, gone until the next entrance, and enters again from its home state. */
  // re-entries and frame-0 decisions the library took differently before 2026-12-10 (fix 7): tests and the
  // compatibility scan read this list; it changes nothing on screen
  D._compat = [];
  D._compatEls = [];
  const note = (S, kind, el, info) => { const e = Array.isArray(el) ? el[0] : el; D._compatEls.push({ el: e, scene: S.id, kind }); D._compat.push(Object.assign({ scene: S.id, kind, el: e.id || e.className, text: (e.textContent || "").slice(0, 24) }, info || {})); };
  const inHud = (S, el) => { const e = Array.isArray(el) ? el[0] : el; return !!(S.hud && e && S.hud.contains(e)); };
  /** offset from home that puts box b beyond the frame edge `how` (+ dist): with the camera unmoved (the default)
      or, when cam is true, as the camera has it on frame f (S.cam.view) */
  D.edgeOffset = function (S, b, how, dist, f, cam) {
    const d = dist || 0;
    if (!cam) {
      if (how === "left") return { x: -(b.x + b.w + 90 + d) };
      if (how === "right") return { x: 1920 - b.x + 90 + d };
      if (how === "top") return { y: -(b.y + b.h + 90 + d) };
      if (how === "bottom") return { y: 1080 - b.y + 90 + d };
      return null;
    }
    const v = S.cam.view(f), m = (90 + d) / v.z;
    if (how === "left") return { x: v.x - (b.x + b.w) - m };
    if (how === "right") return { x: v.x + v.w - b.x + m };
    if (how === "top") return { y: v.y - (b.y + b.h) - m };
    if (how === "bottom") return { y: v.y + v.h - b.y + m };
    return null;
  };
  const EDGES = { left: 1, right: 1, top: 1, bottom: 1 };
  D.handle = function (S, el, box, o) {
    o = o || {};
    const H = { el, box: box || { x: 0, y: 0, w: 0, h: 0 }, S };
    let hidden = false;
    // decided: an out()/hide() has already said when the element goes, so it was visible before that (a handle
    // made without hidden: true) and a later in()/show() must not hide it from frame 0
    let decided = false;
    // undo: what the last out() left on the element (an edge position, the lift's rise and growth, the print's
    // clip), put back as the next in()/show() begins, so a re-entry starts from the element's home state
    let undo = null, clipHome = "none";
    const hide0 = () => {
      if (hidden) return;
      hidden = true;
      if (decided) { note(S, "kept-visible-before-out", el); return; }
      S.init(el, { autoAlpha: 0 });
    };
    if (o.hidden) hide0();
    // the first set of an entrance: what the last out() left is put back unless the entrance sets it itself
    // (skip: properties the entrance's own tween brings home); only a put-back that is not overridden is noted
    const start = (f, how, own, skip) => {
      const u = Object.assign({}, undo || {});
      undo = null;
      for (const k of Object.keys(u)) if (k in own || (skip && skip.includes(k))) delete u[k];
      if (Object.keys(u).length) note(S, "re-entry", el, { f, how, put: JSON.stringify(u) });
      return Object.assign({ autoAlpha: 1 }, u, own);
    };
    // edge offsets: numbers as always; with S.cam.edges() on (world elements only) a function GSAP evaluates when
    // the timeline first plays, after every camera call of the scene has been made
    const edge = (how, dist, f) => {
      if (!EDGES[how]) return null;
      if (!(S.cam && S.cam.edgesOn) || inHud(S, el)) return D.edgeOffset(S, H.box, how, dist, f, false);
      const k = how === "left" || how === "right" ? "x" : "y";
      return { [k]: () => D.edgeOffset(S, H.box, how, dist, f, true)[k] };
    };
    H.in = function (f, how, oo) {
      oo = oo || {};
      how = how || "left";
      hide0();
      if (EDGES[how]) {
        const n = oo.dur || 9, e = edge(how, oo.dist, f - n);
        S.set(el, f - n, start(f, how, e, ["x", "y"]));   // the slide itself ends at home (x 0, y 0)
        S.to(el, f - n, f, { x: 0, y: 0 }, "power3.out");
      } else if (how === "oversize") {
        // a later film: {keepScale: true} — set down to the scale the element was made at (a case box at 0.77), not to 1;
        // without it k = 1 and every number is as before
        const n = oo.dur || 8, s = oo.scale || 1.14, k = oo.keepScale ? Number(gsap.getProperty(el, "scale")) || 1 : 1;
        S.set(el, f - n, start(f, how, { scale: s * k }));
        S.to(el, f - n, f - 2, { scale: 0.985 * k }, "power2.in");
        S.to(el, f - 2, f, { scale: 1 * k }, "power2.out");
      } else if (how === "drop") {
        const n = oo.dur || 5;
        S.set(el, f - n, start(f, how, { y: -(oo.dist || 36) }));
        S.to(el, f - n, f, { y: 0 }, "power2.in");
      } else if (how === "print") {
        const n = oo.dur || 8;
        S.set(el, f - n, start(f, how, { clipPath: "inset(0% 100% 0% 0%)" }));
        S.to(el, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
        clipHome = "inset(0% 0% 0% 0%)";
      } else S.set(el, f, start(f, how, {}));
      return H;
    };
    H.out = function (f, how, oo) {
      oo = oo || {};
      how = how || "left";
      if (EDGES[how]) { const n = oo.dur || 7; S.to(el, f - n, f, edge(how, oo.dist, f), "power2.in"); undo = how === "left" || how === "right" ? { x: 0 } : { y: 0 }; }
      // lift is relative to where the element is when the lift starts (a tween or H.to may have moved or scaled it):
      // GSAP reads the start values when the tween first renders, after every earlier tween on the element
      // a later film: {shift: {x, y}} — the lift also moves by (x, y) px (S.groupOut's rigid lift: members grow about the group's
      // centre, not each about its own); without shift exactly as before
      else if (how === "lift" && oo.shift) {
        const n = oo.dur || 6, d = oo.dist || 60, sx = Math.round(oo.shift.x || 0), sy = Math.round(oo.shift.y || 0) - d;
        const by = (v) => (v < 0 ? "-=" : "+=") + Math.abs(v);
        S.to(el, f - n, f, { scale: "*=1.08", x: by(sx), y: by(sy) }, "power2.in"); undo = { scale: "*=" + 1 / 1.08, x: by(-sx), y: by(-sy) };
      }
      else if (how === "lift") { const n = oo.dur || 6, d = oo.dist || 60; S.to(el, f - n, f, { scale: "*=1.08", y: "-=" + d }, "power2.in"); undo = { scale: "*=" + 1 / 1.08, y: "+=" + d }; }
      else if (how === "print") { const n = oo.dur || 6; S.to(el, f - n, f, { clipPath: "inset(0% 0% 0% 100%)" }, "none"); undo = { clipPath: clipHome }; }
      S.set(el, f, { autoAlpha: 0 });
      decided = true;
      return H;
    };
    /** outBy(f, {x, y}, {dur: 7}) — leaves by moving (x, y) px from wherever it is (7 frames, power2.in), gone ON f;
        the move a rigid group exit (S.groupOut) gives each of its members */
    H.outBy = function (f, v, oo) {
      oo = oo || {};
      const n = oo.dur || 7, rel = (d) => (typeof d === "function" ? () => { const x = d(); return (x < 0 ? "-=" : "+=") + Math.abs(x); } : (d < 0 ? "-=" : "+=") + Math.abs(d));
      const vars = {};
      if (v.x) vars.x = rel(v.x);
      if (v.y) vars.y = rel(v.y);
      S.to(el, f - n, f, vars, "power2.in");
      S.set(el, f, { autoAlpha: 0 });
      undo = {}; if (v.x) undo.x = 0; if (v.y) undo.y = 0; decided = true;
      return H;
    };
    H.show = (f) => { hide0(); S.set(el, f, start(f, "show", {})); return H; };
    H.hide = (f) => { S.set(el, f, { autoAlpha: 0 }); decided = true; return H; };
    H.set = (f, vars) => { S.set(el, f, vars); return H; };
    H.to = (f0, f1, vars, ease) => { S.to(el, f0, f1, vars, ease); return H; };
    H.pulse = (f, k) => { S.to(el, f - 3, f, { scale: k || 1.06 }, "power2.out"); S.to(el, f, f + 5, { scale: 1 }, "power2.inOut"); return H; };
    return H;
  };

  /* S.groupOut([H1, H2, …], f, "left" | "right" | "top" | "bottom", {dur: 7, dist}) — a rigid group exit: every member
     moves by the same vector (7 frames, power2.in, gone ON f), far enough for the whole group's box (the union of
     the members' home boxes, H.box) to clear that frame edge by 90 px + dist, as the camera has it on frame f (the
     camera is always taken into account here). A single H.out(f, "left") moves each element by its own distance, so
     members leaving together that way overlap on the way out. Members are world (or HUD) handles whose box is in
     world px; mixed parents with their own transforms are not supported. Returns the vector's function {x, y}. */
  D.def("groupOut", function (S, hs, f, how, oo) {
    oo = oo || {};
    hs = (hs || []).filter((H) => H && H.el && H.box);
    // a later film: "lift" — the group lifts as one: every member rises dist px (60) and the group grows 8 % about the centre
    // of the members' home boxes (each member's own lift plus the shift that keeps the gaps in proportion), gone on f
    if (how === "lift") {
      if (!hs.length) return null;
      const U = hs.reduce((u, H) => ({ x0: Math.min(u.x0, H.box.x), y0: Math.min(u.y0, H.box.y), x1: Math.max(u.x1, H.box.x + H.box.w), y1: Math.max(u.y1, H.box.y + H.box.h) }), { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
      const gx = (U.x0 + U.x1) / 2, gy = (U.y0 + U.y1) / 2;
      hs.forEach((H) => {
        const el0 = Array.isArray(H.el) ? H.el[0] : H.el, to = String(getComputedStyle(el0).transformOrigin || "0 0").split(" ").map(parseFloat);
        const shift = { x: 0.08 * (H.box.x + (to[0] || 0) - gx), y: 0.08 * (H.box.y + (to[1] || 0) - gy) };
        (H.out ? H : D.handle(S, H.el, H.box)).out(f, "lift", Object.assign({}, oo, { shift }));
      });
      return { x: 0, y: -(oo.dist || 60) };
    }
    if (!hs.length || !EDGES[how]) return null;
    const U = hs.reduce((u, H) => {
      const b = H.box;
      return { x0: Math.min(u.x0, b.x), y0: Math.min(u.y0, b.y), x1: Math.max(u.x1, b.x + b.w), y1: Math.max(u.y1, b.y + b.h) };
    }, { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
    const ub = { x: U.x0, y: U.y0, w: U.x1 - U.x0, h: U.y1 - U.y0 };
    const hud = hs.every((H) => inHud(S, H.el));
    const k = how === "left" || how === "right" ? "x" : "y";
    let memo = null;
    const d = () => (memo == null ? (memo = D.edgeOffset(S, ub, how, oo.dist, f, !hud)[k]) : memo);
    const v = { [k]: d };
    hs.forEach((H) => (H.outBy ? H.outBy(f, v, oo) : D.handle(S, H.el, H.box).outBy(f, v, oo)));
    return v;
  });
})();
