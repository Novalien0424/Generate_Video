/* bkit.js — group B helpers for ch01 S04–S07 (the bar, the ledger, the stockroom, the machine hall).
   Source file: build.py copies it to assets/bkit.js and loads it after bobo-cast.js. Same rules as the
   shared runtime: every visual is a pure function of the frame; seeded randomness only; no clock.
   No on-screen words live here: scene files pass every string in (font subsetting reads them there). */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C;
  const { mk, svgFrag, svgBox, px, clamp01, lerp } = B;
  const K = (window.BK = {});
  const INK = C.ink, W = C.white, MILK = C.milk, MAT = C.matcha, RULE = C.rule, INK2 = C.ink2;
  const ST = 'stroke="' + INK + '" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';

  // ---------------------------------------------------------------- time helpers
  // keyframes [[f, v, ease], …] → f ⇒ v (numbers or arrays); the ease shapes the segment ending at that key
  K.kf = (keys) => (f) => {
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
  // damped wobble that peaks right after f0: amp·e^(−t/τ)·sin
  K.wob = (f, f0, amp, tau, w) => (f < f0 ? 0 : amp * Math.exp(-(f - f0) / (tau || 8)) * Math.sin((f - f0) * (w || 0.9)));

  // ---------------------------------------------------------------- screen-layer elements at world points
  // el lives in S.top or S.hud; fn(f) → {x, y (world), s (scale), r (deg), o} or null (hidden)
  K.pin = (S, el, fn) => {
    el.style.transformOrigin = "0px 0px";
    el.setAttribute("data-layout-allow-overflow", "");
    S.each((f) => {
      const q = fn(f);
      if (!q || q.o === 0) { el.style.opacity = "0"; return; }
      const p = S.toScreen(q.x, q.y), z = S.now.z * (q.s == null ? 1 : q.s);
      el.style.opacity = q.o == null ? "1" : String(q.o);
      el.style.transform = "translate(" + p.x.toFixed(2) + "px," + p.y.toFixed(2) + "px) scale(" + z.toFixed(4) + ") rotate(" + (q.r || 0).toFixed(2) + "deg)";
    });
  };
  // world element driven per frame (never also tweened by GSAP): fn(f) → {x, y, s, r, o}
  K.drive = (S, el, fn) => {
    el.style.transformOrigin = "0px 0px";
    S.each((f) => {
      const q = fn(f) || {};
      el.style.opacity = q.o == null ? "1" : String(q.o);
      const s = q.s == null ? 1 : q.s, sx = s * (q.sx == null ? 1 : q.sx), sy = s * (q.sy == null ? 1 : q.sy);
      el.style.transform = "translate(" + (q.x || 0).toFixed(2) + "px," + (q.y || 0).toFixed(2) + "px) rotate(" + (q.r || 0).toFixed(2) + "deg) scale(" + sx.toFixed(4) + "," + sy.toFixed(4) + ")";
    });
  };
  // a tab hanging from the bottom edge of a sign plate (white, ink rim, open at the top where it meets the plate)
  K.tab = (S, o) => {
    const e = mk("div", "bb-abs", o.parent || S.world, { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 11 : o.z), background: W, color: INK,
      border: "4px solid " + INK, borderTop: "none", borderRadius: "0 0 14px 14px", fontSize: px(o.size), fontWeight: "900", lineHeight: "1",
      whiteSpace: "nowrap", padding: px(o.size * 0.24) + " " + px(o.size * 0.4) });
    e.textContent = o.text;
    return e;
  };
  K.svg = (parent, markup, vb, w, h, x, y, z) => { const s = svgBox(parent, markup, vb, w, h, x, y); if (z != null) s.style.zIndex = String(z); return s; };
  K.div = (parent, style, html) => { const e = mk("div", "bb-abs", parent, style); if (html) e.innerHTML = html; return e; };

  // ---------------------------------------------------------------- 小單 extras (drawn inside its own SVG)
  K.danAdd = (D, markup) => svgFrag(D.el.querySelector(".d-body"), markup);
  K.danPart = (D, sel) => D.el.querySelector(sel);
  // 小單 drawn g times its size (about its feet) — g(f) a function of the frame
  K.danGrow = (S, D, g) => {
    const s = D.el.querySelector("svg");
    s.style.transformOrigin = "100px 190px";
    S.each((f) => { s.style.transform = "scale(" + g(f).toFixed(4) + ")"; });
  };
  // 小單's squash and stretch of effort, about its feet: fn(f) → [sx, sy, dx (world px shake)]
  K.danStretch = (S, D, fn) => {
    const s = D.el.querySelector("svg");
    s.style.transformOrigin = "100px 190px";
    S.each((f) => { const q = fn(f), u = 150 / D.h; s.style.transform = "translate(" + (q[2] * u).toFixed(2) + "px,0px) scale(" + q[0].toFixed(4) + "," + q[1].toFixed(4) + ")"; });
  };
  // dangling legs (while something holds 小單 up): runs after 小單's own pose, so it must be added after S.dan
  K.danDangle = (S, D, on) => {
    const lL = D.el.querySelector(".d-legL"), lR = D.el.querySelector(".d-legR");
    S.each((f) => {
      const a = on(f);
      if (!a) return;
      lL.setAttribute("transform", "rotate(" + (a * Math.sin(f * 0.27)).toFixed(2) + " -15 -24)");
      lR.setAttribute("transform", "rotate(" + (a * Math.sin(f * 0.27 + 1.9)).toFixed(2) + " 15 -24)");
    });
  };

  // ---------------------------------------------------------------- the clerk's arms: sleeve + cuff + glove, reaching in from the top edge
  // In screen space (S.top), so the sleeve always runs off the top of the frame however the camera moves.
  // fn(f) → {x, y: world grip point (fingertip), kind: "point" | "mitt", side: −1 left / 1 right hand,
  //          tilt: shoulder dx per px of height (− = from the upper left), r: extra wrist turn (deg), s: size} or null (gone)
  K.arm = (S, z, fn) => {
    const svg = svgBox(S.top, A.arm(), "0 0 1920 1080", 1920, 1080, 0, 0);
    svg.style.zIndex = String(z == null ? 7 : z);
    svg.style.overflow = "visible";
    const q = (c) => svg.querySelector("." + c);
    const so = q("a-so"), si = q("a-si"), hand = q("a-hand"), pt = q("a-point"), mt = q("a-mitt");
    S.each((f) => {
      const o = fn(f);
      if (!o) { svg.style.opacity = "0"; return; }
      const p = S.toScreen(o.x, o.y), zs = S.now.z * (o.s || 1), tilt = o.tilt || 0;
      // the glove points from its fingertip towards the shoulder, which sits above the frame
      const dx = tilt * (p.y + 40), dy = -(p.y + 40), L = Math.hypot(dx, dy) || 1;
      const th = (Math.atan2(dx / L, -dy / L) * 180) / Math.PI + (o.r || 0), rad = (th * Math.PI) / 180;
      if (p.y < -16) { svg.style.opacity = "0"; return; } // the fingertip is its lowest point: wholly above the frame
      svg.style.opacity = "1";
      const wx = p.x + Math.sin(rad) * 128 * zs, wy = p.y - Math.cos(rad) * 128 * zs; // the wrist (sleeve end, under the cuff)
      const hw = 44 * zs, ts = tilt / Math.sqrt(1 + tilt * tilt), ty = -10 - hw * Math.abs(ts), tx = wx + tilt * (wy - ty);
      const d = wy > ty ? "M" + wx.toFixed(1) + " " + wy.toFixed(1) + " L" + tx.toFixed(1) + " " + ty.toFixed(1) : "M0 0";
      so.setAttribute("d", d); si.setAttribute("d", d);
      so.setAttribute("stroke-width", (88 * zs).toFixed(2)); si.setAttribute("stroke-width", (80 * zs).toFixed(2));
      const flip = o.side === 1 ? -1 : 1; // thumbs on the inner side
      hand.setAttribute("transform", "translate(" + p.x.toFixed(1) + " " + p.y.toFixed(1) + ") rotate(" + th.toFixed(2) + ") scale(" + (flip * zs).toFixed(4) + " " + zs.toFixed(4) + ")");
      pt.style.display = o.kind === "point" ? "" : "none";
      mt.style.display = o.kind === "point" ? "none" : "";
    });
    return svg;
  };

  // ---------------------------------------------------------------- an already-open station panel (continuity frames)
  K.panel = (S, o) => {
    const wrap = mk("div", "bb-abs", o.parent || S.world, { zIndex: String(o.z == null ? 5 : o.z) });
    const P = mk("div", "bb-panel", wrap, { left: px(o.x), top: px(o.y), width: px(o.w), height: px(o.h), zIndex: "8" });
    const inner = mk("div", "bb-panel-in", P, { width: px(o.w), height: px(o.h), left: "0px", top: "0px" });
    if (o.html) inner.innerHTML = o.html;
    return { wrap, el: P, inner, box: { x: o.x, y: o.y, w: o.w, h: o.h } };
  };
  // close a panel back to a rect (the station picture), cropping like station.open does in reverse
  K.closePanel = (S, Pn, f, to, d) => {
    d = d || 9;
    const b = Pn.box;
    S.tween(Pn.el, f - d, f, { left: b.x, top: b.y, width: b.w, height: b.h }, { left: to.x, top: to.y, width: to.w, height: to.h }, "power3.in");
    S.tween(Pn.inner, f - d, f, { left: 0, top: 0 }, { left: b.x - to.x, top: b.y - to.y }, "power3.in");
    return Pn;
  };
  // a station picture card (same look as station.pop's picture) at a rect, for rebuilt maps
  K.picCard = (S, kind, r, parent, z) => {
    const pic = mk("div", "bb-pic", parent || S.world, { left: px(r.x), top: px(r.y), width: px(r.w), height: px(r.h), zIndex: String(z == null ? 5 : z) });
    svgBox(pic, B.pic(kind), "0 0 300 220", r.w - 6, r.h - 6, 0, 0);
    return pic;
  };

  // ---------------------------------------------------------------- the phone (S03's outlines, a price swap)
  K.phoneOutlines = (ph, parts) => {
    const BOX = { "menu.menu": [14, 146, 392, 476], "menu.cart": [14, 620, 392, 74], "menu.button": [24, 708, 372, 100] };
    const ov = Array.from(ph.el.querySelectorAll(".ph-scr > svg")).find((s) => s.style.zIndex === "5");
    parts.forEach((p) => { const b = BOX[p]; B.sv("rect", { x: b[0] - 6, y: b[1] - 6, width: b[2] + 12, height: b[3] + 12, rx: 22, fill: "none", stroke: C.order, "stroke-width": 7 }, ov); });
  };
  // a list entry in the phone's 訂單紀錄 (phone px; it replaces row0 so the text reads at body size): name + price on a white card
  K.entryEl = (parent, name, price) => {
    const e = mk("div", "bb-abs", parent, { width: "372px", height: "108px", background: W, border: "4px solid " + INK, borderRadius: "16px", overflow: "hidden", boxSizing: "border-box", zIndex: "2" });
    mk("i", "bb-abs", e, { width: "18px", height: "100%", background: C.order });
    const a = mk("div", "bb-abs", e, { left: "38px", top: "25px", fontSize: "51px", fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: INK }); a.textContent = name;
    const b = mk("div", "bb-abs", e, { left: "auto", right: "22px", top: "25px", fontSize: "51px", fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", color: INK }); b.textContent = price;
    return e;
  };
  K.phoneEntry = (ph, name, price) => {
    const r0 = ph.part("orders.row0"); if (r0) r0.style.visibility = "hidden";
    const e = K.entryEl(ph.pages.orders, name, price); e.style.left = "24px"; e.style.top = "110px";
    return e;
  };
  // a blinking caret after the last character K.type has put on screen (frames of each char), until f1
  K.caret = (S, textEl, frames, f1, h) => {
    const c = mk("i", "bb-abs", textEl, { width: "7px", height: px(h), background: INK, top: "0px" });
    const spans = Array.from(textEl.children).filter((x) => x.tagName === "SPAN");
    S.each((f) => {
      if (f < frames[0] - 0.02 || f > f1) { c.style.opacity = "0"; return; }
      let k = 0; for (let i = 0; i < spans.length; i++) if (f >= frames[Math.min(i, frames.length - 1)] - 0.02) k = i;
      c.style.left = px(spans[k].offsetLeft + spans[k].offsetWidth + 6);
      c.style.opacity = Math.floor(f / 8) % 2 === 0 ? "1" : "0";
    });
    return c;
  };
  K.phoneText = (ph, page, text) => Array.from(ph.pages[page].querySelectorAll(".ph-t")).find((e) => e.textContent === text);

  // ---------------------------------------------------------------- typing (spans keep their place: text never shifts)
  K.type = (S, el, text, frames) => {
    el.textContent = "";
    return Array.from(text).map((ch, i) => {
      const s = mk("span", "", el); s.textContent = ch;
      if (ch === " ") s.style.whiteSpace = "pre";
      S.init(s, { opacity: 0 }); S.set(s, frames[Math.min(i, frames.length - 1)], { opacity: 1 });
      return s;
    });
  };

  // ---------------------------------------------------------------- art (markup; 4 px ink line, flat fills)
  const A = (K.art = {});
  // a mitten hand + forearm, palm centre at (0, 0), forearm going down; side = -1 left hand, 1 right hand
  A.hand = (side) =>
    '<g ' + ST + '><rect x="-25" y="34" width="50" height="320" rx="20" fill="' + W + '"/>' +
    '<rect x="-30" y="30" width="60" height="18" rx="6" fill="' + INK + '"/>' +
    '<ellipse cx="' + (side * 36) + '" cy="-4" rx="13" ry="21" fill="' + W + '" transform="rotate(' + (side * -18) + ' ' + (side * 36) + ' -4)"/>' +
    '<rect x="-34" y="-46" width="68" height="82" rx="30" fill="' + W + '"/>' +
    '<path d="M-12 -40 V-18 M8 -40 V-18" fill="none" stroke-width="3"/></g>';
  // the clerk's arm (screen-space markup for K.arm): milk-tea sleeve (two strokes: ink rim, fill), then the hand —
  // glove frame: fingertip at 0,0, the arm going up (−y); matcha glove, white cuff at the wrist
  A.arm = () =>
    '<path class="a-so" fill="none" stroke="' + INK + '" stroke-linecap="butt"/><path class="a-si" fill="none" stroke="' + MILK + '" stroke-linecap="butt"/>' +
    '<g class="a-hand"><g ' + ST + '>' +
    '<g class="a-mitt"><rect x="-34" y="-126" width="68" height="122" rx="30" fill="' + MAT + '"/>' +
    '<ellipse cx="34" cy="-46" rx="12" ry="22" fill="' + MAT + '" transform="rotate(-20 34 -46)"/>' +
    '<path d="M-12 -24 V-8 M8 -24 V-8" fill="none" stroke-width="3"/></g>' +
    '<g class="a-point"><rect x="-34" y="-122" width="66" height="74" rx="24" fill="' + MAT + '"/>' +
    '<rect x="-10" y="-64" width="22" height="64" rx="11" fill="' + MAT + '"/>' +
    '<ellipse cx="-32" cy="-82" rx="12" ry="20" fill="' + MAT + '" transform="rotate(18 -32 -82)"/>' +
    '<path d="M14 -54 Q30 -56 30 -74" fill="none" stroke-width="3"/></g>' +
    '<rect x="-40" y="-150" width="80" height="32" rx="9" fill="' + W + '"/></g></g>';
  // a rubber stamp seen from the camera side as it slams down (176 × 176, centred): wooden block, bevel, dark knob
  A.stampBlock = () =>
    '<g stroke="' + INK + '" stroke-linejoin="round"><rect x="-88" y="-88" width="176" height="176" rx="18" fill="' + MILK + '" stroke-width="7"/>' +
    '<rect x="-68" y="-68" width="136" height="136" rx="12" fill="none" stroke-width="4"/>' +
    '<circle r="46" fill="' + INK + '" stroke-width="6"/><circle r="25" fill="none" stroke="' + MILK + '" stroke-width="6"/></g>';
  // a paper order slip lying in the pile (no face: only 小單 has one), centred, w × h
  A.slip = (w, h) => {
    const x0 = -w / 2, y0 = -h / 2, n = 8, tw = w / n;
    let teeth = "";
    for (let i = n; i >= 0; i--) teeth += " L" + (x0 + i * tw).toFixed(1) + " " + (y0 + h - (i % 2 ? 0 : 7)).toFixed(1);
    return '<g ' + ST.replace('stroke-width="4"', 'stroke-width="3"') + '><path d="M' + x0 + " " + y0 + " H" + (x0 + w) + " V" + (y0 + h - 7) + teeth + ' Z" fill="' + W + '"/>' +
      '<path d="M' + x0 + " " + y0 + " H" + (x0 + w) + " V" + (y0 + 12) + " H" + x0 + ' Z" fill="' + C.order + '"/>' +
      '<path d="M' + (x0 + 14) + " " + (y0 + 30) + " H" + (x0 + w - 18) + " M" + (x0 + 14) + " " + (y0 + 46) + " H" + (x0 + w * 0.55) + '" fill="none" stroke="' + INK2 + '" stroke-width="4"/></g>';
  };
  // a server (the remote computer), w × h at 0,0
  A.machine = (w, h) => {
    let s = '<g ' + ST + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="16" fill="' + W + '"/>';
    const bays = 3, bh = (h - 60) / bays;
    for (let i = 0; i < bays; i++) {
      const y = 24 + i * bh;
      s += '<rect x="26" y="' + y + '" width="' + (w - 52) + '" height="' + (bh - 14) + '" rx="8" fill="' + C.canvas + '"/>';
      for (let k = 0; k < 7; k++) s += '<path d="M' + (52 + k * 22) + " " + (y + 16) + " V" + (y + bh - 30) + '" fill="none" stroke="' + INK2 + '" stroke-width="5"/>';
      s += '<circle cx="' + (w - 70) + '" cy="' + (y + (bh - 14) / 2) + '" r="9" fill="' + MAT + '"/><circle cx="' + (w - 104) + '" cy="' + (y + (bh - 14) / 2) + '" r="9" fill="' + (i === 1 ? MILK : W) + '"/>';
      s += '<path d="M' + (w * 0.42) + " " + (y + (bh - 14) / 2) + " H" + (w * 0.66) + '" fill="none" stroke-width="5"/>';
    }
    return s + '<rect x="40" y="' + (h - 4) + '" width="70" height="14" rx="4" fill="' + INK + '"/><rect x="' + (w - 110) + '" y="' + (h - 4) + '" width="70" height="14" rx="4" fill="' + INK + '"/></g>';
  };
  // the three big files of S06: 0 photo (the drink photo off the menu), 1 video, 2 invoice — markup for a w × h box
  A.item = (n, w, h) => {
    if (n === 0)
      return '<div class="bb-abs" style="width:' + w + 'px;height:' + h + 'px;background:#FFFFFF;border:5px solid ' + INK + ';border-radius:14px;overflow:hidden">' +
        '<i class="bb-abs" style="top:' + (h * 0.7) + 'px;width:' + w + 'px;height:' + (h * 0.3) + 'px;background:' + MAT + ';border-top:4px solid ' + INK + '"></i></div>' +
        '<svg class="bb-svg" width="' + w + '" height="' + h + '" viewBox="-75 -70 150 136" style="left:0;top:0">' + B.drink(MILK, null, true) + "</svg>";
    if (n === 1) return '<svg class="bb-svg" width="' + w + '" height="' + h + '" viewBox="-31 -25 62 50" style="left:0;top:0">' + B.glyphSvg("video") + "</svg>";
    return '<svg class="bb-svg" width="' + w + '" height="' + h + '" viewBox="-23 -31 46 64" style="left:0;top:0">' + B.glyphSvg("invoice") + "</svg>";
  };
  // a rack (server cabinet), w × h at 0,0; LEDs carry class rk-led (blinked by the scene)
  A.rack = (w, h) => {
    let s = '<g ' + ST + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="12" fill="' + W + '"/><rect x="2" y="2" width="' + (w - 4) + '" height="26" rx="10" fill="' + INK + '"/>';
    const n = Math.floor((h - 70) / 40);
    for (let i = 0; i < n; i++) {
      const y = 40 + i * 40;
      s += '<rect x="20" y="' + y + '" width="' + (w - 40) + '" height="30" rx="5" fill="' + C.canvas + '"/>';
      s += '<path d="M34 ' + (y + 15) + ' H' + (w * 0.5) + '" fill="none" stroke="' + INK2 + '" stroke-width="5"/>';
      s += '<circle class="rk-led" cx="' + (w - 40) + '" cy="' + (y + 15) + '" r="7" fill="' + MAT + '"/>';
    }
    return s + '<rect x="24" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + INK + '"/><rect x="' + (w - 74) + '" y="' + (h - 2) + '" width="50" height="14" rx="4" fill="' + INK + '"/></g>';
  };
  // puffy flat cloud: circles [[cx, cy, r]…] — an ink rim drawn under a white union, flat underside band
  A.cloudArcs = (arcs) => arcs.map((q) => '<path d="M' + (q[0] - q[2]) + " " + q[1] + " A" + q[2] + " " + q[2] + " 0 0 1 " + (q[0] + q[2]) + " " + q[1] + '" fill="none" stroke="' + RULE + '" stroke-width="9" stroke-linecap="round"/>').join("");
  A.cloud = (cs, rim, band) => {
    let s = "";
    cs.forEach((c) => (s += '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + (c[2] + rim) + '" fill="' + INK + '"/>'));
    cs.forEach((c) => (s += '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + c[2] + '" fill="' + W + '"/>'));
    if (band) cs.forEach((c) => { if (c[1] > band[0]) s += '<path d="M' + (c[0] - c[2] * 0.8) + " " + (c[1] + c[2] * 0.55) + " Q" + c[0] + " " + (c[1] + c[2] * 0.95) + " " + (c[0] + c[2] * 0.8) + " " + (c[1] + c[2] * 0.55) + '" fill="none" stroke="' + RULE + '" stroke-width="' + band[1] + '" stroke-linecap="round"/>'; });
    return s;
  };
  // an air conditioner (w × h)
  A.ac = (w, h) => '<g ' + ST + '><rect x="2" y="2" width="' + (w - 4) + '" height="' + (h - 4) + '" rx="14" fill="' + W + '"/>' +
    '<path d="M24 ' + (h - 30) + ' H' + (w - 24) + ' M24 ' + (h - 18) + ' H' + (w - 24) + '" fill="none" stroke-width="4"/>' +
    '<rect x="' + (w - 70) + '" y="20" width="44" height="20" rx="4" fill="' + MAT + '"/></g>';
  // a usage gauge, centre 0,0, radius r; the needle is .gauge-n (rotate it from −70° to 70°)
  A.gauge = (r) => {
    let s = '<g ' + ST + '><circle r="' + r + '" fill="' + W + '" stroke-width="5"/>';
    for (let i = 0; i <= 6; i++) { const a = (-70 + i * (140 / 6)) * Math.PI / 180; s += '<path d="M' + (Math.sin(a) * r * 0.62).toFixed(1) + " " + (-Math.cos(a) * r * 0.62).toFixed(1) + " L" + (Math.sin(a) * r * 0.8).toFixed(1) + " " + (-Math.cos(a) * r * 0.8).toFixed(1) + '" fill="none" stroke-width="5"/>'; }
    return s + '<g class="gauge-n"><path d="M0 0 L0 ' + (-r * 0.7) + '" fill="none" stroke-width="8"/></g><circle r="10" fill="' + INK + '"/></g>';
  };
  // a magnifying lens: ring centred at 0,0, handle to the lower right
  A.lens = (r) =>
    '<g ' + ST + '><rect x="' + (r * 0.62) + '" y="-13" width="' + (r * 1.25) + '" height="26" rx="12" fill="' + MILK + '" transform="rotate(45)"/>' +
    '<circle r="' + r + '" fill="none" stroke-width="12"/><path d="M' + (-r * 0.55) + " " + (-r * 0.2) + " A" + (r * 0.6) + " " + (r * 0.6) + " 0 0 1 " + (-r * 0.15) + " " + (-r * 0.58) + '" fill="none" stroke="' + RULE + '" stroke-width="8"/></g>';
})();
