/* Look C (路線圖) shared rig: transit-line geometry, easing, the split-flap board and 小單.
   Everything is a pure function of timeline time t; nothing reads the clock or Math.random. */
window.LookC = (function () {
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const smooth = (u) => u * u * (3 - 2 * u);
  const easeOut2 = (u) => 1 - (1 - u) * (1 - u);
  const easeIn2 = (u) => u * u;
  const inOut2 = (u) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
  // constant speed with eased start and stop (trapezoid velocity profile)
  function trap(u, a) {
    const v = 1 / (1 - a);
    if (u < a) return (v * u * u) / (2 * a);
    if (u <= 1 - a) return v * (a / 2 + (u - a));
    return 1 - (v * (1 - u) * (1 - u)) / (2 * a);
  }
  // [t, [values]] keys, smoothstep between keys
  function keyed(t, keys) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) {
        const u = smooth((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
        return keys[i - 1][1].map((v, j) => lerp(v, keys[i][1][j], u));
      }
    }
    return keys[keys.length - 1][1];
  }
  const win = (t, a, b) => t >= a && t < b;

  // A transit line: 45/90-degree polyline with rounded bends. Returns the SVG d, its length,
  // the point/tangent at arc length s, and the arc length of a point on a straight run.
  function buildPath(pts, r) {
    const segs = [];
    let d = "M " + pts[0][0] + " " + pts[0][1];
    let cur = pts[0];
    const add = (s) => { s.s0 = segs.length ? segs[segs.length - 1].s1 : 0; s.s1 = s.s0 + s.len; segs.push(s); };
    const line = (a, b) => {
      const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
      return { k: "L", a, b, len, ux: dx / len, uy: dy / len };
    };
    for (let i = 1; i < pts.length; i++) {
      const p = pts[i];
      if (i === pts.length - 1) { add(line(cur, p)); d += " L " + p[0] + " " + p[1]; break; }
      const n = pts[i + 1], prev = pts[i - 1];
      const l1 = Math.hypot(p[0] - prev[0], p[1] - prev[1]), l2 = Math.hypot(n[0] - p[0], n[1] - p[1]);
      const u1 = [(p[0] - prev[0]) / l1, (p[1] - prev[1]) / l1], u2 = [(n[0] - p[0]) / l2, (n[1] - p[1]) / l2];
      const cross = u1[0] * u2[1] - u1[1] * u2[0];
      const th = Math.acos(Math.max(-1, Math.min(1, u1[0] * u2[0] + u1[1] * u2[1])));
      const tt = r * Math.tan(th / 2);
      const a = [p[0] - u1[0] * tt, p[1] - u1[1] * tt], b = [p[0] + u2[0] * tt, p[1] + u2[1] * tt];
      add(line(cur, a));
      d += " L " + a[0].toFixed(2) + " " + a[1].toFixed(2);
      const nrm = cross > 0 ? [-u1[1], u1[0]] : [u1[1], -u1[0]];
      const c = [a[0] + nrm[0] * r, a[1] + nrm[1] * r];
      const sweep = cross > 0 ? 1 : -1;
      add({ k: "A", c, r, a0: Math.atan2(a[1] - c[1], a[0] - c[0]), sweep, len: r * th });
      d += " A " + r + " " + r + " 0 0 " + (cross > 0 ? 1 : 0) + " " + b[0].toFixed(2) + " " + b[1].toFixed(2);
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
    function sOf(pt) {
      for (const q of segs) {
        if (q.k !== "L") continue;
        const f = (pt[0] - q.a[0]) * q.ux + (pt[1] - q.a[1]) * q.uy;
        if (f >= -0.5 && f <= q.len + 0.5 && Math.hypot(q.a[0] + q.ux * f - pt[0], q.a[1] + q.uy * f - pt[1]) < 0.5) return q.s0 + f;
      }
      return null;
    }
    return { d, L, at, sOf };
  }

  // Split-flap board. tiles[i] = [[glyph0, colours], [t, glyph, colours], ...]. Builds the half
  // layers inside #<prefix><i> and adds every flip to tl (old top falls, new bottom lands).
  function flapBoard(tl, prefix, tiles) {
    tiles.forEach((seq, ti) => {
      const el = document.getElementById(prefix + ti);
      const tops = [], bots = [];
      seq.forEach((stt, k) => {
        const g = k === 0 ? stt[0] : stt[1], c = k === 0 ? stt[1] : stt[2];
        const mk = (cls, z) => {
          const h = document.createElement("div");
          h.className = "half " + cls;
          h.id = prefix + ti + "-" + cls + k;
          h.style.background = c.bg;
          h.style.zIndex = String(z);
          if (k > 0) h.style.opacity = "0";
          // clipped half-glyph layers stacked by design: not auditable as text
          h.setAttribute("data-layout-ignore", "");
          h.innerHTML = "<span style=\"color:" + c.fg + "\">" + g + "</span>";
          el.appendChild(h);
          return h;
        };
        tops.push(mk("top", 100 - k));
        bots.push(mk("bot", k + 1));
      });
      const hinge = document.createElement("i");
      hinge.className = "hinge";
      el.appendChild(hinge);
      for (let k = 1; k < seq.length; k++) {
        const t = seq[k][0];
        tl.set([tops[k], bots[k]], { opacity: 1 }, t);
        tl.fromTo(tops[k - 1], { rotationX: 0 }, { rotationX: -90, duration: 0.08, ease: "power1.in", transformOrigin: "50% 100%", transformPerspective: 520 }, t);
        tl.fromTo(bots[k], { rotationX: 90 }, { rotationX: 0, duration: 0.12, ease: "back.out(1.8)", transformOrigin: "50% 0%", transformPerspective: 520 }, t + 0.08);
        tl.set(tops[k - 1], { opacity: 0 }, t + 0.085);
        tl.set(bots[k - 1], { opacity: 0 }, t + 0.205);
      }
    });
  }

  // 小單: an order slip with a face, standing on the line. cfg holds the schedule; draw(t) poses it.
  function ticket(cfg) {
    const $ = (id) => document.getElementById(id);
    const el = { tk: $("tk"), body: $("tk-body"), legL: $("tk-legL"), legR: $("tk-legR"), face: $("tk-face"),
      open: $("tk-eyes-open"), shut: $("tk-eyes-shut"), happy: $("tk-eyes-happy"), mouth: $("tk-mouth"), mouthO: $("tk-mouth-o") };
    const { PRINT, DROP, HOP, LEGS, FINAL_HOP, S_LAND, RED, HALF_LINE, SCALE } = cfg;
    const A = 0.28;

    function state(t) {
      const st = { vis: t >= PRINT.t0, x: HOP.x0, y: PRINT.y0, sx: 1, sy: 1, lean: 0, legL: 0, legR: 0, clip: -1 };
      if (t < PRINT.t0) return st;
      if (t < PRINT.t1) {   // printed out of the slot
        st.y = lerp(PRINT.y0, PRINT.y1, easeOut2((t - PRINT.t0) / (PRINT.t1 - PRINT.t0)));
        st.clip = 140 + (PRINT.slot + 5 - st.y) / SCALE;
        return st;
      }
      if (t < DROP.t0) { st.y = PRINT.y1; st.clip = 0; return st; }
      if (t < DROP.t1) { st.y = lerp(PRINT.y1, DROP.y1, easeIn2((t - DROP.t0) / (DROP.t1 - DROP.t0))); st.sy = 1.05; st.sx = 0.97; return st; }
      if (t < HOP.ta) {
        const k = easeOut2(clamp01((t - DROP.t1) / 0.16));
        st.y = DROP.y1; st.sy = lerp(0.86, 1, k); st.sx = lerp(1.12, 1, k);
        return st;
      }
      if (t < HOP.t0) {   // anticipation
        const k = easeOut2(clamp01((t - HOP.ta) / (HOP.t0 - HOP.ta)));
        st.y = DROP.y1; st.sy = lerp(1, 0.82, k); st.sx = lerp(1, 1.12, k); st.lean = 4 * k;
        return st;
      }
      if (t < HOP.t1) {   // the hop out of the phone onto the line
        const u = (t - HOP.t0) / (HOP.t1 - HOP.t0);
        st.x = lerp(HOP.x0, HOP.x1, inOut2(u));
        st.y = lerp(HOP.y0, HOP.y1, u) - HOP.peak * 4 * u * (1 - u);
        st.sy = u < 0.5 ? 1.08 : lerp(1.08, 0.98, (u - 0.5) * 2); st.sx = 0.95;
        st.lean = 10 * (1 - u) + 2; st.legL = -16; st.legR = -10;
        return st;
      }
      let leg = null;
      for (const L of LEGS) if (t >= L.t0) leg = L;
      let path = RED, s = S_LAND, arrive = HOP.t1, arriveLean = -4;
      if (leg && t <= leg.t1) {   // running: lean into it, legs cycling
        const u = (t - leg.t0) / (leg.t1 - leg.t0);
        path = leg.p; s = lerp(leg.s0, leg.s1, trap(u, A));
        const dir = Math.sign((leg.s1 - leg.s0) * path.at(s).tx) || 1;
        st.lean = dir * (u < A ? 10 * (u / A) : u <= 1 - A ? 7 : lerp(7, -5, (u - (1 - A)) / A));
        const env = Math.min(1, u / 0.08, (1 - u) / 0.08);
        const ph = Math.sin(2 * Math.PI * 4.4 * (t - leg.t0));
        st.legL = 28 * env * ph * dir; st.legR = -28 * env * ph * dir;
        st.sy = 1 - 0.03 * Math.abs(ph) * env;
      } else {                    // arrived: rock back and settle
        if (leg) { path = leg.p; s = leg.s1; arrive = leg.t1; arriveLean = -5 * (Math.sign((leg.s1 - leg.s0) * path.at(s).tx) || 1); }
        const tau = t - arrive, k = easeOut2(clamp01(tau / 0.18));
        st.lean = arriveLean * Math.exp(-tau * 9) * Math.cos(tau * 20);
        st.sy = lerp(0.9, 1, k); st.sx = lerp(1.07, 1, k);
      }
      const pt = path.at(s);
      st.x = pt.x; st.y = pt.y - HALF_LINE / Math.max(Math.abs(pt.tx), 0.6);
      if (t >= FINAL_HOP.ta) {    // the last little hop, toward the title
        if (t < FINAL_HOP.t0) { const k = easeOut2((t - FINAL_HOP.ta) / (FINAL_HOP.t0 - FINAL_HOP.ta)); st.sy = lerp(1, 0.86, k); st.sx = lerp(1, 1.08, k); }
        else if (t < FINAL_HOP.t1) { const u = (t - FINAL_HOP.t0) / (FINAL_HOP.t1 - FINAL_HOP.t0); st.y -= 34 * 4 * u * (1 - u); st.sy = 1.05; st.sx = 0.97; st.legL = -10; st.legR = 10; st.lean = -3; }
        else { const k = easeOut2(clamp01((t - FINAL_HOP.t1) / 0.16)); st.sy = lerp(0.9, 1, k); st.sx = lerp(1.07, 1, k); st.lean = 0; }
      }
      return st;
    }

    // cam = the world camera {x, y, scale}: 小單 lives on its own layer, so it stays sharp when the world blurs
    function draw(t, cam) {
      const st = state(t);
      const ks = SCALE * cfg.scaleAt(t) * cam.scale;
      const sx = cam.x + cam.scale * st.x, sy = cam.y + cam.scale * st.y;
      el.tk.style.opacity = st.vis ? "1" : "0";
      el.tk.style.transform = "translate(" + (sx - 60).toFixed(2) + "px," + (sy - 140).toFixed(2) + "px) scale(" + ks.toFixed(4) + ")";
      el.tk.style.clipPath = st.clip >= 0 ? "inset(" + Math.max(0, st.clip).toFixed(2) + "px -60px -60px -60px)" : "none";
      el.body.setAttribute("transform", "rotate(" + st.lean.toFixed(2) + ") scale(" + st.sx.toFixed(3) + " " + st.sy.toFixed(3) + ")");
      el.legL.setAttribute("transform", "rotate(" + st.legL.toFixed(2) + " -13 -16)");
      el.legR.setAttribute("transform", "rotate(" + st.legR.toFixed(2) + " 13 -16)");
      const look = keyed(t, cfg.LOOK);
      el.face.setAttribute("transform", "translate(" + look[0].toFixed(2) + " " + look[1].toFixed(2) + ")");
      const asleep = t < cfg.WAKE;
      const happy = cfg.HAPPY.some(([a, b]) => win(t, a, b));
      let open = asleep ? 0 : clamp01((t - cfg.WAKE) / 0.1);
      for (const b of cfg.BLINKS) if (win(t, b, b + 0.14)) open = Math.abs((t - b) / 0.07 - 1);
      el.open.setAttribute("transform", "translate(0 -78) scale(1 " + Math.max(0.12, open).toFixed(3) + ") translate(0 78)");
      el.open.style.opacity = happy || asleep ? "0" : "1";
      el.shut.style.opacity = asleep ? "1" : "0";
      el.happy.style.opacity = happy ? "1" : "0";
      const o = cfg.MOUTH_O.some(([a, b]) => win(t, a, b));
      el.mouth.style.opacity = o ? "0" : "1";
      el.mouthO.style.opacity = o ? "1" : "0";
      el.mouth.setAttribute("d", happy ? "M -11 -61 Q 0 -48 11 -61" : "M -9 -60 Q 0 -51 9 -60");
    }
    return { state, draw };
  }

  // Camera from keyframed moves [{t0, t1, to: {x, y, scale}, ease, blur}], plus a directional
  // shutter blur (180 degrees) for the pans flagged blur, measured from the exact velocity.
  function camera(start, moves) {
    function at(t) {
      let c = start;
      for (const m of moves) {
        if (t >= m.t1) { c = m.to; continue; }
        if (t <= m.t0) return c;
        const p = m.ease((t - m.t0) / (m.t1 - m.t0));
        return { x: lerp(c.x, m.to.x, p), y: lerp(c.y, m.to.y, p), scale: lerp(c.scale, m.to.scale, p) };
      }
      return c;
    }
    function blurAt(t, fps) {
      const m = moves.find((q) => q.blur && t > q.t0 && t < q.t1 + 1 / fps);
      if (!m) return [0, 0];
      const a = at(t), b = at(t - 1 / fps);
      return [Math.abs(a.x - b.x) * 0.22, Math.abs(a.y - b.y) * 0.22];
    }
    return { at, blurAt };
  }

  return { clamp01, lerp, smooth, easeOut2, easeIn2, inOut2, trap, keyed, win, buildPath, flapBoard, ticket, camera };
})();
