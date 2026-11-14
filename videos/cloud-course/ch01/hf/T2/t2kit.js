/* t2kit.js — ch01 group T2 (研發術語 S07T–S07U) helpers on the shared Bobo runtime.
   build.py copies this file to assets/t2kit.js and loads it after the library (G.add_script).
   Same rules as the library: every visual is a pure function of the frame (scene-local frames; procedural
   motion uses the group frame f + S.g0 so a scene that rebuilds the previous one's last picture continues it
   exactly); seeded or closed-form motion only; no clock. No on-screen words live here: the scene files pass
   every string in. Drawings: the look's ink line (3 px, 4 px on large insides) with flat fills. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C;
  const { mk, svgBox, px, clamp01, lerp } = B;
  const T = (window.T2 = {});
  const INK = C.ink, W = C.white, MILK = C.milk, MAT = C.matcha, RULE = C.rule, INK2 = C.ink2, CAN = C.canvas, ORD = C.order;
  const st = (w) => 'stroke="' + INK + '" stroke-width="' + w + '" stroke-linejoin="round" stroke-linecap="round"';

  // ---------------------------------------------------------------- time helpers
  // keyframes [[f, v, ease], …] → f ⇒ v (number or array); the ease shapes the segment ending at that key
  T.kf = (keys) => (f) => {
    if (f <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      const k = keys[i];
      if (f <= k[0]) {
        const p = keys[i - 1], u = B.ease(k[2] || "inOut2")(clamp01((f - p[0]) / Math.max(1e-6, k[0] - p[0])));
        return Array.isArray(p[1]) ? p[1].map((a, j) => lerp(a, k[1][j], u)) : lerp(p[1], k[1], u);
      }
    }
    return keys[keys.length - 1][1];
  };
  T.wob = (f, f0, amp, tau, w) => (f < f0 ? 0 : amp * Math.exp(-(f - f0) / (tau || 8)) * Math.sin((f - f0) * (w || 0.9)));
  // an element driven per frame (never also tweened by GSAP): fn(f) → {x, y, r, s, sx, sy, o} (translate, then rotate, then scale)
  T.drive = (S, el, fn, origin) => {
    el.style.transformOrigin = origin || "0px 0px";
    S.each((f) => {
      const q = fn(f) || {};
      el.style.opacity = q.o == null ? "1" : String(q.o);
      const s = q.s == null ? 1 : q.s, sx = s * (q.sx == null ? 1 : q.sx), sy = s * (q.sy == null ? 1 : q.sy);
      el.style.transform = "translate(" + (q.x || 0).toFixed(2) + "px," + (q.y || 0).toFixed(2) + "px) rotate(" + (q.r || 0).toFixed(2) + "deg) scale(" + sx.toFixed(4) + "," + sy.toFixed(4) + ")";
    });
    return el;
  };
  T.svg = (parent, markup, vb, w, h, x, y, z) => { const s = svgBox(parent, markup, vb, w, h, x, y); if (z != null) s.style.zIndex = String(z); return s; };
  T.div = (parent, style, html) => { const e = mk("div", "bb-abs", parent, style); if (html) e.innerHTML = html; return e; };
  // show from frame a (inclusive) to frame b (exclusive), as opacity sets (never a fade)
  T.span = (S, el, a, b) => { S.init(el, { opacity: a <= 0 ? 1 : 0 }); if (a > 0) S.set(el, a, { opacity: 1 }); if (b != null) S.set(el, b, { opacity: 0 }); return el; };

  // ---------------------------------------------------------------- procedural motion (group frame g = f + S.g0, so it continues across scenes)
  // the treadmill's belt runs from group frame a: its two dash rows scroll in opposite directions
  T.belt = (S, svg, a) => {
    const d1 = svg.querySelector(".tm-d"), d2 = svg.querySelector(".tm-d2");
    S.each((f) => { const t = Math.max(0, f + S.g0 - a) * 3.2; d1.setAttribute("stroke-dashoffset", t.toFixed(1)); d2.setAttribute("stroke-dashoffset", (-t).toFixed(1)); });
  };
  // a box jogging on the belt from group frame a: a small bob and two legs that swing in turn
  T.jog = (S, bob, legs, a, ph) => {
    const la = legs.querySelector(".lg-a"), lb = legs.querySelector(".lg-b"), xa = +la.dataset.x, xb = +lb.dataset.x;
    S.each((f) => {
      const g = f + S.g0, on = g >= a, t = (g - a) * 0.55 + (ph || 0);
      bob.style.transform = "translateY(" + (on ? -4 * Math.abs(Math.sin(t)) : 0).toFixed(2) + "px)";
      la.setAttribute("transform", "rotate(" + (on ? 24 * Math.sin(t) : 0).toFixed(1) + " " + xa + " 0)");
      lb.setAttribute("transform", "rotate(" + (on ? -24 * Math.sin(t) : 0).toFixed(1) + " " + xb + " 0)");
    });
  };
  // a container box (lid, front with a round window, two short legs) in a wrapper at (x, y) of parent; returns parts
  T.box = (S, parent, x, y, z) => {
    const w = T.div(parent, { left: px(x), top: px(y), width: "92px", height: "114px", zIndex: String(z || 3) });
    const bob = T.div(w, { left: "0px", top: "0px", width: "92px", height: "114px" });
    const legs = T.svg(bob, '<g ' + st(3) + '><path class="lg-a" data-x="30" d="M30 0 V12 H22" fill="none"/><path class="lg-b" data-x="62" d="M62 0 V12 H70" fill="none"/></g>', "0 0 92 16", 92, 16, 0, 98);
    const fr = T.svg(bob, A.boxFront(92, 80), "0 0 92 80", 92, 80, 0, 18);
    const lid = T.svg(bob, A.boxLid(92), "0 0 92 20", 92, 20, 0, 0);
    return { w, bob, legs, fr, lid };
  };

  // ---------------------------------------------------------------- the Lambda worker on its stool (seat top centre at x, y of parent)
  // P = scene frames {wake, down, run, back, home, up, sleep, dx}: asleep until wake; hops down onto the bar (by down), runs dx to the
  // right (by run), turns and runs back (back → home), hops up onto the stool (by up), sleeps again from sleep. P null = asleep throughout.
  // .pos(f) = where its hand is (parent px), for whatever it carries
  T.worker = (S, parent, x, y, P) => {
    const wrap = T.div(parent, { left: px(x), top: px(y), zIndex: "4" });
    T.svg(wrap, A.stool(), "-50 -2 100 108", 100, 108, -50, -2);
    const man = T.div(wrap, { left: "0px", top: "0px" });
    const sv = T.svg(man, A.worker(), "-70 -150 140 220", 140, 220, -70, -150);
    const q = (c) => sv.querySelector("." + c);
    const E = { sit: q("wk-sit"), stand: q("wk-stand"), l: q("wk-l"), r: q("wk-r"), open: q("wk-open"), shut: q("wk-shut"), head: q("wk-head"), m: q("wk-m") };
    const k = (P && P.k) || 1, FL = 104 - 64 * k, ease = B.EASE.inOut2;
    // asleep, the head sinks slowly and bobs back up (a doze), a closed 84-frame loop on the group frame
    const nod = (g) => { const p = (((g % 84) + 84) % 84) / 84; return p < 0.8 ? 8 + 16 * B.EASE.inOut2(p / 0.8) : 24 - 16 * B.EASE.out2((p - 0.8) / 0.2); };
    const at = (f) => { // {dx, dy, mode, awake, run, face}
      if (!P || f < P.wake) return { dx: 0, dy: 0, mode: "sit", awake: false };
      if (f < P.down) { const u = clamp01((f - P.wake - 2) / (P.down - P.wake - 2)); return { dx: 40 * ease(u), dy: FL * u - 34 * 4 * u * (1 - u), mode: u > 0.5 ? "stand" : "sit", awake: true }; }
      if (f < P.run) { const u = clamp01((f - P.down) / (P.run - P.down)); return { dx: 40 + P.dx * ease(u), dy: FL, mode: "stand", awake: true, run: 1 }; }
      if (f < P.back) return { dx: 40 + P.dx, dy: FL, mode: "stand", awake: true, face: f > P.back - 4 ? -1 : 1 };
      if (f < P.home) { const u = clamp01((f - P.back) / (P.home - P.back)); return { dx: 40 + P.dx * (1 - ease(u)), dy: FL, mode: "stand", awake: true, run: 1, face: -1 }; }
      if (f < P.up) { const u = clamp01((f - P.home) / (P.up - P.home)); return { dx: 40 * (1 - ease(u)), dy: FL * (1 - u) - 34 * 4 * u * (1 - u), mode: u > 0.5 ? "sit" : "stand", awake: true, face: -1 }; }
      return { dx: 0, dy: 0, mode: "sit", awake: f < P.sleep };
    };
    S.each((f) => {
      const g = f + S.g0, s = at(f), run = s.run ? 1 : 0, ph = g * 0.95;
      const breath = s.awake ? 0 : 0.025 * Math.sin(g * 0.13);
      const bob = run ? -4 * Math.abs(Math.sin(ph)) : 0;
      man.style.transform = "translate(" + s.dx.toFixed(2) + "px," + (s.dy + bob).toFixed(2) + "px) scale(" + ((s.face === -1 ? -1 : 1) * k).toFixed(3) + "," + (k * (1 + breath)).toFixed(4) + ")";
      E.sit.style.opacity = s.mode === "sit" ? "1" : "0";
      E.stand.style.opacity = s.mode === "sit" ? "0" : "1";
      E.l.setAttribute("transform", "rotate(" + (run ? 32 * Math.sin(ph) : 0).toFixed(1) + " -8 0)");
      E.r.setAttribute("transform", "rotate(" + (run ? -32 * Math.sin(ph) : 0).toFixed(1) + " 8 0)");
      E.open.style.opacity = s.awake ? "1" : "0";
      E.shut.style.opacity = s.awake ? "0" : "1";
      E.head.setAttribute("transform", s.awake ? "" : "rotate(" + nod(g).toFixed(2) + " 0 -70)");
    });
    return { wrap, man, pos: (f) => { const s = at(f); return { x: x + s.dx + (s.face === -1 ? -28 : 28) * k, y: y + s.dy - 14 * k }; }, at };
  };

  // ---------------------------------------------------------------- a white inside panel that opens from a picture's rect
  // T2.panel(S, {src, dst, parent, z, html}) → {el, inner, open(f, d), close(f, d), shown(f)}; inner content is laid out in dst
  // px (left/top 0 = dst corner) and stays still while the frame grows around it (station.open's reveal, z above the card)
  T.panel = (S, o) => {
    const P = mk("div", "bb-panel", o.parent || S.world, { zIndex: String(o.z == null ? 11 : o.z) });
    const inner = mk("div", "bb-panel-in", P, { width: px(o.dst.w), height: px(o.dst.h) });
    if (o.html) inner.innerHTML = o.html;
    const s = o.src, d = o.dst;
    const H = { el: P, inner, box: d };
    S.init(P, { opacity: 0, left: s.x, top: s.y, width: s.w, height: s.h });
    S.init(inner, { left: d.x - s.x, top: d.y - s.y });
    H.open = (f, dur) => {
      const n = dur || 14, f0 = f - n;
      S.set(P, f0, { opacity: 1 });
      S.tween(P, f0, f, { left: s.x, top: s.y, width: s.w, height: s.h }, { left: d.x, top: d.y, width: d.w, height: d.h }, "expo.out");
      S.tween(inner, f0, f, { left: d.x - s.x, top: d.y - s.y }, { left: 0, top: 0 }, "expo.out");
      return H;
    };
    H.shown = (f) => { S.init(P, { left: d.x, top: d.y, width: d.w, height: d.h }); S.init(inner, { left: 0, top: 0 }); if (f == null) S.init(P, { opacity: 1 }); else S.set(P, f, { opacity: 1 }); return H; };
    H.close = (f, dur) => {
      const n = dur || 8, f0 = f - n;
      S.tween(P, f0, f, { left: d.x, top: d.y, width: d.w, height: d.h }, { left: s.x, top: s.y, width: s.w, height: s.h }, "power3.in");
      S.tween(inner, f0, f, { left: 0, top: 0 }, { left: d.x - s.x, top: d.y - s.y }, "power3.in");
      S.set(P, f, { opacity: 0 });
      return H;
    };
    return H;
  };

  // ---------------------------------------------------------------- an inside panel in front of the term card's lower band
  // The card's column headers under a panel are hidden only while the panel covers them completely (no pixel changes), and the
  // panel carries data-layout-allow-occlusion only while it grows or shrinks over them (the kit's rule for a tile in flight).
  // spans: [[covered from, covered until]], moves: [[f0, f1]] (the open and close animations), keys: the covered columns
  T.cover = (S, K, P, keys, spans, moves) => {
    if (!S._cov) { // one registry per scene: a header is hidden while any panel covers it completely
      const reg = (S._cov = new Map());
      S.each((f) => reg.forEach((sp, el) => (el.style.visibility = sp.some((s) => f >= s[0] && f < s[1]) ? "hidden" : "")));
    }
    keys.forEach((k) => { const el = K.heads[k].el; S._cov.set(el, (S._cov.get(el) || []).concat(spans)); });
    S.each((f) => {
      const mv = moves.some((m) => f >= m[0] && f <= m[1]);
      if (mv) P.el.setAttribute("data-layout-allow-occlusion", ""); else P.el.removeAttribute("data-layout-allow-occlusion");
    });
  };
  // the term card is texture while it is small on screen (camera zoom × card scale under 0.75: the kit's own rule)
  T.texture = (S, K) => S.each((f) => { const m = S.now.z * (parseFloat((K.outer.style.transform.match(/scale\(([\d.]+)\)/) || [0, 1])[1]) || 1); if (m < 0.75) K.outer.setAttribute("data-layout-ignore", ""); else K.outer.removeAttribute("data-layout-ignore"); });
  // a station's sign plate swings away about its top (ON f) and later swings back (ON g); its post goes and comes with it
  T.signAway = (S, st, f, g) => {
    const pb = st.plateBox, post = st.el.querySelector(".bb-post");
    S.tween(pb, f - 5, f, { rotationX: 0, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in");
    S.set([pb, post], f, { opacity: 0 });
    if (g != null) { S.set([pb, post], g - 9, { opacity: 1 }); S.tween(pb, g - 9, g, { rotationX: -95, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: 0 }, "back.out(1.6)"); }
  };

  // ---------------------------------------------------------------- art (markup)
  const A = (T.art = {});
  // a rack (server cabinet), w × h at 0,0 (group B's S07 rack, smaller); LEDs carry class rk-led
  A.rack = (w, h) => {
    let s = '<g ' + st(3) + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="8" fill="' + W + '"/><rect x="2" y="2" width="' + (w - 4) + '" height="14" rx="6" fill="' + INK + '"/>';
    const n = Math.floor((h - 34) / 20);
    for (let i = 0; i < n; i++) {
      const y = 22 + i * 20;
      s += '<rect x="9" y="' + y + '" width="' + (w - 18) + '" height="14" rx="3" fill="' + CAN + '"/><path d="M15 ' + (y + 7) + ' H' + (w * 0.5).toFixed(1) + '" fill="none" stroke="' + INK2 + '" stroke-width="3"/>';
      s += '<circle class="rk-led" cx="' + (w - 16) + '" cy="' + (y + 7) + '" r="3.6" fill="' + MAT + '"/>';
    }
    return s + "</g>";
  };
  // a machine-room facade w × h with a doorway dw × dh at the bottom centre (a hole: the room shows through), a roof band,
  // a window strip of racks (n racks); grey = the stepped-back look (rule fill, ink-2 line)
  A.room = (w, h, dw, dh, n, grey) => {
    const L = grey ? INK2 : INK, F = grey ? RULE : W, s3 = 'stroke="' + L + '" stroke-width="4" stroke-linejoin="round"';
    const dx = (w - dw) / 2, dy = h - dh;
    let s = '<path d="M4 34 H' + (w - 4) + ' V' + h + ' H' + (dx + dw) + ' V' + dy + ' H' + dx + ' V' + h + ' H4 Z" fill="' + F + '" ' + s3 + '/>';
    s += '<rect x="0" y="6" width="' + w + '" height="34" rx="8" fill="' + L + '"/>';
    const wx = 36, wy = 70, ww = w - 72, wh = 118;
    s += '<rect x="' + wx + '" y="' + wy + '" width="' + ww + '" height="' + wh + '" rx="10" fill="' + (grey ? RULE : CAN) + '" ' + s3 + '/>';
    const rw = 52, gap = (ww - 24 - n * rw) / Math.max(1, n - 1);
    for (let i = 0; i < n; i++) s += '<g transform="translate(' + (wx + 12 + i * (rw + gap)).toFixed(1) + ' ' + (wy + 14) + ')"' + (grey ? ' opacity="0.45"' : "") + ">" + A.rack(rw, wh - 14) + "</g>";
    s += '<rect x="' + (dx - 10) + '" y="' + (dy - 14) + '" width="' + (dw + 20) + '" height="18" rx="6" fill="' + L + '"/>';
    s += '<path d="M' + (dx - 1) + ' ' + h + ' V' + (dy + 2) + ' M' + (dx + dw + 1) + ' ' + h + ' V' + (dy + 2) + '" fill="none" stroke="' + L + '" stroke-width="7"/>';
    return s;
  };
  // the roll-up shutter for a dw × dh doorway (slats, milk-tea; grey version on the rule field)
  A.shutter = (dw, dh, grey) => {
    const L = grey ? INK2 : INK, F = grey ? RULE : MILK;
    let s = '<rect x="0" y="0" width="' + dw + '" height="' + dh + '" fill="' + F + '"/>';
    for (let y = 26; y < dh; y += 26) s += '<path d="M0 ' + y + ' H' + dw + '" stroke="' + L + '" stroke-width="3"/>';
    s += '<rect x="' + (dw / 2 - 40) + '" y="' + (dh - 22) + '" width="80" height="12" rx="6" fill="' + (grey ? W : INK) + '"/>';
    return s;
  };
  // the program slip: a finished program (paper, ink outline, torn foot, indented code lines), 0,0 = foot centre; 70 × 92
  A.prog = () =>
    '<g ' + st(3) + '><path d="M-33 -90 H33 V-10 L27.5 -4 L22 -10 L16.5 -4 L11 -10 L5.5 -4 L0 -10 L-5.5 -4 L-11 -10 L-16.5 -4 L-22 -10 L-27.5 -4 L-33 -10 Z" fill="' + W + '"/>' +
    '<path d="M-22 -74 H6 M-14 -61 H18 M-14 -48 H12 M-6 -35 H20 M-22 -22 H0" fill="none" stroke="' + INK2 + '" stroke-width="5"/></g>';
  // the container: front panel w × h of a milk-tea crate with a round window showing code lines (0,0 = top-left)
  A.boxFront = (w, h) =>
    '<g ' + st(3) + '><rect x="1.5" y="1.5" width="' + (w - 3) + '" height="' + (h - 3) + '" rx="6" fill="' + MILK + '"/>' +
    '<path d="M1.5 ' + (h * 0.3).toFixed(1) + ' H' + (w - 1.5) + '" fill="none"/>' +
    '<circle cx="' + (w / 2) + '" cy="' + (h * 0.63).toFixed(1) + '" r="' + (h * 0.24).toFixed(1) + '" fill="' + W + '"/>' +
    '<path d="M' + (w / 2 - h * 0.13).toFixed(1) + ' ' + (h * 0.58).toFixed(1) + ' H' + (w / 2 + h * 0.1).toFixed(1) + ' M' + (w / 2 - h * 0.08).toFixed(1) + ' ' + (h * 0.68).toFixed(1) + ' H' + (w / 2 + h * 0.14).toFixed(1) + '" fill="none" stroke="' + INK2 + '" stroke-width="4"/></g>';
  A.boxLid = (w) => '<g ' + st(3) + '><rect x="1.5" y="1.5" width="' + (w - 3) + '" height="17" rx="5" fill="' + MILK + '"/><path d="M' + (w / 2) + ' 2 V18" fill="none"/></g>';
  // the treadmill (w wide): belt (dashes on top scroll: class tm-d), rollers, base and a post with a small screen; 0,0 = belt top-left
  A.treadmill = (w) =>
    '<g ' + st(3) + '><path d="M10 52 L4 78 M' + (w - 10) + ' 52 L' + (w - 4) + ' 78" fill="none" stroke-width="5"/>' +
    '<path d="M' + (w - 18) + ' 20 L' + (w + 18) + ' -74" fill="none" stroke-width="6"/><rect x="' + (w + 2) + '" y="-96" width="46" height="30" rx="6" fill="' + INK + '"/><rect x="' + (w + 9) + '" y="-90" width="32" height="18" rx="3" fill="' + MAT + '" stroke="none"/>' +
    '<rect x="1.5" y="1.5" width="' + (w - 3) + '" height="36" rx="18" fill="' + W + '"/>' +
    '<circle cx="19.5" cy="19.5" r="10" fill="' + MILK + '"/><circle cx="' + (w - 19.5) + '" cy="19.5" r="10" fill="' + MILK + '"/>' +
    '<path class="tm-d" d="M22 7 H' + (w - 22) + '" fill="none" stroke="' + INK2 + '" stroke-width="5" stroke-dasharray="14 16"/>' +
    '<path class="tm-d2" d="M22 32 H' + (w - 22) + '" fill="none" stroke="' + INK2 + '" stroke-width="5" stroke-dasharray="14 16"/></g>';
  // the stool, 0,0 = seat centre top; seat 92 wide, legs to y 104
  A.stool = () =>
    '<g ' + st(3) + '><path d="M-34 14 L-46 104 M34 14 L46 104 M0 16 V104 M-40 66 H40" fill="none" stroke-width="5"/><rect x="-48" y="0" width="96" height="18" rx="8" fill="' + MILK + '"/></g>';
  // the Lambda worker: a simple flat character (round head, white shirt, matcha apron, matcha cap), parts toggled by class:
  // .wk-sit (legs folded on a stool) / .wk-stand (legs down, class wk-l / wk-r swing), eyes .wk-open / .wk-shut, head .wk-head.
  // 0,0 = the seat point (sitting) or the hip (standing); feet at y 64 standing
  A.worker = () =>
    '<g ' + st(3) + '>' +
    '<g class="wk-stand"><path class="wk-l" d="M-8 0 V60 H2" fill="none" stroke-width="7"/><path class="wk-r" d="M8 0 V60 H18" fill="none" stroke-width="7"/></g>' +
    '<g class="wk-sit"><path d="M-8 0 H22 V44 H32 M8 0 H30 V44 H40" fill="none" stroke-width="7"/></g>' +
    '<g class="wk-body"><path d="M-22 4 V-50 Q-22 -62 -10 -62 H10 Q22 -62 22 -50 V4 Z" fill="' + W + '"/>' +
    '<path d="M-16 4 V-36 H16 V4 Z" fill="' + MAT + '"/><path d="M-10 -36 V-50 M10 -36 V-50" fill="none"/>' +
    '<path class="wk-arm" d="M18 -48 Q34 -30 26 -14" fill="none" stroke-width="6"/>' +
    '<g class="wk-head"><circle cx="0" cy="-86" r="23" fill="' + W + '"/><path d="M-24 -92 Q-22 -114 0 -114 Q22 -114 24 -92 Z" fill="' + MAT + '"/><path d="M14 -96 H32" fill="none" stroke-width="5"/>' +
    '<g class="wk-open"><circle cx="-8" cy="-84" r="3.6" fill="' + INK + '" stroke="none"/><circle cx="9" cy="-84" r="3.6" fill="' + INK + '" stroke="none"/></g>' +
    '<g class="wk-shut"><path d="M-13 -83 Q-8 -79 -3 -83 M4 -83 Q9 -79 14 -83" fill="none"/></g>' +
    '<path class="wk-m" d="M-5 -72 H5" fill="none"/></g></g></g>';
  // a mini order slip (the token): white slip, tangerine cap, torn foot; 0,0 = foot centre; 40 × 52
  A.token = () =>
    '<g ' + st(3) + '><path d="M-20 -52 H20 V-8 L15 -3 L10 -8 L5 -3 L0 -8 L-5 -3 L-10 -8 L-15 -3 L-20 -8 Z" fill="' + W + '"/>' +
    '<path d="M-20 -52 H20 V-42 H-20 Z" fill="' + ORD + '"/><path d="M-12 -30 H12 M-12 -20 H4" fill="none" stroke="' + INK2 + '" stroke-width="3.5"/></g>';
  // a shelf of three jars (inside the bar), 0,0 = shelf left end, top of the plank at y 0
  A.jars = () =>
    '<g ' + st(3) + '><rect x="0" y="0" width="230" height="12" rx="4" fill="' + MILK + '"/>' +
    '<rect x="14" y="-52" width="42" height="52" rx="9" fill="' + MAT + '"/><rect x="10" y="-62" width="50" height="12" rx="4" fill="' + W + '"/>' +
    '<rect x="76" y="-44" width="38" height="44" rx="9" fill="' + MILK + '"/><rect x="72" y="-54" width="46" height="12" rx="4" fill="' + W + '"/>' +
    '<rect x="136" y="-48" width="48" height="48" rx="9" fill="' + W + '"/><rect x="132" y="-58" width="56" height="12" rx="4" fill="' + W + '"/>' +
    '<g fill="' + INK + '" stroke="none"><circle cx="150" cy="-12" r="4.5"/><circle cx="162" cy="-14" r="4.5"/><circle cx="174" cy="-12" r="4.5"/><circle cx="156" cy="-24" r="4.5"/><circle cx="168" cy="-25" r="4.5"/></g></g>';
  // the bar top inside the panel: white top band + milk-tea front (w wide), 0,0 = top-left of the bar top
  A.barTop = (w) =>
    '<g ' + st(4) + '><rect x="2" y="2" width="' + (w - 4) + '" height="26" rx="6" fill="' + W + '"/><rect x="12" y="28" width="' + (w - 24) + '" height="70" fill="' + MILK + '"/><rect x="12" y="28" width="' + (w - 24) + '" height="14" fill="' + MAT + '"/></g>';
  // handwriting texture rows for a ledger page: [x0, x1] columns, one bar per column (seeded lengths)
  A.bars = (seed, cols, y, h) => {
    const R = B.rng(seed);
    let s = "";
    cols.forEach(([x0, x1]) => { const L = (x1 - x0 - 34) * (0.45 + 0.45 * R()); s += '<path d="M' + (x0 + 16) + " " + y + " H" + (x0 + 16 + L).toFixed(0) + '" stroke="' + INK2 + '" stroke-width="' + (h || 8) + '" stroke-linecap="round"/>'; });
    return s;
  };
  // an open crate (NoSQL box) w × h, open top, front panel only (cards go behind the front); 0,0 = top-left
  A.crate = (w, h, open) =>
    '<g ' + st(4) + '>' + (open ? '<path d="M8 2 L-10 -22 M' + (w - 8) + ' 2 L' + (w + 10) + ' -22" fill="none"/>' : "") +
    '<rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="8" fill="' + MILK + '"/><path d="M2 ' + (h * 0.38).toFixed(0) + ' H' + (w - 2) + '" fill="none"/>' +
    '<rect x="' + (w / 2 - 30) + '" y="' + (h * 0.55).toFixed(0) + '" width="60" height="16" rx="5" fill="' + W + '"/></g>';
  // a loose record card w × h with n texture lines (white, ink outline)
  A.card = (w, h, n) => {
    let s = '<g ' + st(3) + '><rect x="1.5" y="1.5" width="' + (w - 3) + '" height="' + (h - 3) + '" rx="6" fill="' + W + '"/>';
    for (let i = 0; i < n; i++) s += '<path d="M12 ' + (16 + i * 14) + " H" + (w - 14 - (i % 2) * 18) + '" fill="none" stroke="' + INK2 + '" stroke-width="5"/>';
    return s + "</g>";
  };
  // the tea photo (the drink photo off the menu, as in S06), w × h: frame, matcha floor, the drink
  A.photo = (w, h) =>
    '<g ' + st(4) + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="10" fill="' + W + '"/><path d="M4 ' + (h * 0.72).toFixed(0) + ' H' + (w - 4) + ' V' + (h - 10) + ' Q' + (w - 4) + ' ' + (h - 4) + ' ' + (w - 10) + ' ' + (h - 4) + ' H10 Q4 ' + (h - 4) + ' 4 ' + (h - 10) + ' Z" fill="' + MAT + '"/></g>' +
    '<g transform="translate(' + (w / 2) + ' ' + (h * 0.52).toFixed(1) + ') scale(' + (h / 170).toFixed(3) + ')">' + B.drink(MILK, null, true) + "</g>";
  // shelves inside the stockroom (w × h): posts, planks; planks' top y given by ys
  A.shelves = (w, h, ys) => {
    let s = '<g ' + st(4) + ">";
    ys.forEach((y) => (s += '<rect x="10" y="' + y + '" width="' + (w - 20) + '" height="16" rx="4" fill="' + MILK + '"/>'));
    [10, w - 32].forEach((x) => (s += '<rect x="' + x + '" y="6" width="22" height="' + (h - 6) + '" rx="5" fill="' + MILK + '"/>'));
    return s + "</g>";
  };
  // a closed carton in stock (w × h, base at y 0): white or milk-tea; tape when milk-tea
  A.carton = (x, w, h, fill) => '<rect x="' + x + '" y="' + -h + '" width="' + w + '" height="' + h + '" rx="6" fill="' + fill + '"/>' +
    (fill === MILK ? '<path d="M' + (x + w / 2 - 10) + " " + -h + " V" + (-h + h * 0.4).toFixed(0) + " H" + (x + w / 2 + 10) + " V" + -h + '" fill="' + W + '"/>' : "");
  // a crate holding a big file (kind: "photo" | "video"), w × h, 0,0 = top-left
  A.fileCrate = (w, h, kind) =>
    '<g ' + st(4) + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="8" fill="' + W + '"/></g>' +
    '<g transform="translate(' + (w / 2) + " " + (h / 2) + ") scale(" + ((h * 0.62) / 48).toFixed(3) + ')">' + B.glyphSvg(kind) + "</g>";
  // the wrapping paper of the parcel: two flaps (left / right halves) that fold over the photo, w × h each half
  A.paper = (w, h) => '<g ' + st(4) + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="6" fill="' + MILK + '"/></g>';
  A.string = (w, h) => '<path d="M' + (w / 2) + ' 0 V' + h + ' M0 ' + (h / 2) + ' H' + w + '" fill="none" stroke="' + INK + '" stroke-width="5"/>';
  // the bracket that ties a column's tiles to a sign: a "]" over [y0, y1] at x, a stem from its middle (path in world px)
  T.bracketPath = (x, y0, y1, stem) => {
    const m = (y0 + y1) / 2;
    let d = "M" + (x - 18) + " " + y0 + " H" + x + " V" + y1 + " H" + (x - 18) + " M" + x + " " + m + " H" + stem[0][0];
    stem.forEach((p) => (d += " L" + p[0] + " " + p[1]));
    return d;
  };
})();
