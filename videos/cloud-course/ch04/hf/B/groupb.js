/* groupb.js - ch04 group B (S04-S06) scene parts that are not in the shared kits: a large station picture with
   3 px lines, the small cache board (the menu board's family, rows written one by one, a hook for its tag),
   request tokens, and frame-window visibility. ASCII only: every word on screen comes from build.py.
   Same contract as the library: frames are scene-local, every visual is a pure function of the frame. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, mk = B.mk, px = B.px;
  const GB = (window.GB = {});

  // show a list of elements only inside frame windows [[f0, f1], ...] (display none outside)
  GB.win = function (S, els, spans) {
    els = [].concat(els).filter(Boolean);
    S.each(function (f) {
      const on = spans.some(function (w) { return f >= w[0] && f < w[1]; });
      els.forEach(function (e) { e.style.display = on ? "" : "none"; });
    });
  };

  // a station picture (Bobo.pic kind) drawn large at world (x, y) top-left, width w; outlines stay 3 px
  GB.pic = function (S, kind, o) {
    const sz = B.picSize(kind), vw = sz[0], vh = sz[1], w = o.w, h = (w * vh) / vw, k = w / vw;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), zIndex: String(o.z == null ? 5 : o.z) });
    B.svgBox(el, '<g class="bb-picbold" style="--boldw: ' + (3 / k).toFixed(3) + 'px">' + B.pic(kind) + "</g>", "0 0 " + vw + " " + vh, w, h, 0, 0);
    return B.handle(S, el, { w: w, h: h, k: k });
  };

  // the small cache board: an ink board in a milk frame (the menu board's family) on a short post, three rows
  // (cup + line) written one by one, and a hook on its right for a hanging tag. o: {x, y (top-left), w, h, parent, z}
  GB.cacheBoard = function (S, o) {
    const w = o.w || 200, h = o.h || 140, hook = o.hook == null ? 92 : o.hook;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w + Math.max(0, hook)), height: px(h + 40), zIndex: String(o.z == null ? 6 : o.z) });
    const ink = C.ink, milk = C.milk;
    B.svgBox(el, '<path d="M' + (w / 2) + " " + h + " V" + (h + 34) + '" stroke="' + ink + '" stroke-width="5" stroke-linecap="round"/>' +
      (hook > 0 ? '<path d="M' + (w - 4) + " 22 H" + (w + hook - 8) + '" stroke="' + ink + '" stroke-width="5" stroke-linecap="round"/>' : "") +
      '<rect x="4" y="4" width="' + (w - 8) + '" height="' + (h - 8) + '" rx="10" fill="' + ink + '" stroke="' + milk + '" stroke-width="8"/>' +
      '<rect x="1.5" y="1.5" width="' + (w - 3) + '" height="' + (h - 3) + '" rx="12" fill="none" stroke="' + ink + '" stroke-width="3"/>',
      "0 0 " + (w + Math.max(0, hook)) + " " + (h + 40), w + Math.max(0, hook), h + 40, 0, 0);
    const rows = [0.3, 0.52, 0.74].map(function (u, i) {
      const ry = Math.round(h * u) - 13, len = [0.42, 0.34, 0.46][i] * w;
      const r = mk("div", "bb-abs", el, { left: "18px", top: px(ry), width: px(w - 36), height: "26px", zIndex: "2" });
      B.svgBox(r, '<path d="M2 4 L5 22 H17 L20 4 Z" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round"/>' +
        '<path d="M34 13 H' + (34 + len).toFixed(1) + '" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>', "0 0 " + (w - 36) + " 26", w - 36, 26, 0, 0);
      S.init(r, { opacity: 0 });
      return r;
    });
    const H = B.handle(S, el, { w: w, h: h, rows: rows, pin: { x: o.x + w + hook - 10, y: o.y + 22 } });
    H.write = function (i, f) { B.arrive(S, rows[i], f, "mask", { dur: 6 }); return H; };
    H.show = function (f) { if (f == null) { S.init(el, { opacity: 1 }); rows.forEach(function (r) { S.init(r, { opacity: 1 }); }); } else { S.set(el, f, { opacity: 1 }); S.set(rows, f, { opacity: 1 }); } return H; };
    return H;
  };

  // a small locked door (an ink frame round a white doorway; a milk-tea leaf with a knob and a padlock, hinged on the
  // left): o {x, y (top-left), w, h, parent, z}. .open(f) the leaf swings open about its hinge, complete ON f (6 frames)
  GB.door = function (S, o) {
    const w = o.w || 108, h = o.h || 130, lw = w - 12, lh = h - 12;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), zIndex: String(o.z == null ? 7 : o.z) });
    B.svgBox(el, '<rect x="1.5" y="1.5" width="' + (w - 3) + '" height="' + (h - 3) + '" rx="8" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' +
      '<path d="M' + (w * 0.5 - 12) + " " + (h * 0.5) + " l9 9 l16 -18" + '" fill="none" stroke="#111827" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>', "0 0 " + w + " " + h, w, h, 0, 0);
    const leaf = mk("div", "bb-abs", el, { left: "6px", top: "6px", width: px(lw), height: px(lh), zIndex: "2" });
    const cx = lw * 0.5, cy = lh * 0.46;
    B.svgBox(leaf, '<rect x="1.5" y="1.5" width="' + (lw - 3) + '" height="' + (lh - 3) + '" rx="6" fill="#C9A27E" stroke="#111827" stroke-width="3"/>' +
      '<circle cx="' + (lw - 14) + '" cy="' + (lh * 0.56) + '" r="5" fill="#111827"/>' +
      '<path d="M' + (cx - 9) + " " + (cy - 2) + " V" + (cy - 12) + " A9 9 0 0 1 " + (cx + 9) + " " + (cy - 12) + " V" + (cy - 2) + '" fill="none" stroke="#111827" stroke-width="4"/>' +
      '<rect x="' + (cx - 14) + '" y="' + (cy - 3) + '" width="28" height="24" rx="5" fill="#FFFFFF" stroke="#111827" stroke-width="3"/><circle cx="' + cx + '" cy="' + (cy + 8) + '" r="3.5" fill="#111827"/>',
      "0 0 " + lw + " " + lh, lw, lh, 0, 0);
    S.init(leaf, { transformOrigin: "0px 50%" });
    const H = B.handle(S, el, { w: w, h: h, leaf: leaf });
    H.open = function (f) { S.tween(leaf, f - 6, f, { scaleX: 1 }, { scaleX: -0.32 }, "power2.out"); return H; };
    return H;
  };

  // a door standing on the line: a milk-tea frame with a sill, a matcha leaf (two panels, a knob and a padlock on its left
  // side) hinged on the right, a tick in the doorway behind it. o {x, y (ground, foot centre), w: 170, h: 270, parent, z}.
  // .open(f) the leaf swings open about its right hinge, complete ON f (6 frames) ; .close(f) swings shut, ON f (6 frames)
  GB.bigDoor = function (S, o) {
    const w = o.w || 170, h = o.h || 270, t = 16, sill = 12, x0 = o.x - w / 2, y0 = o.y - h;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(x0 - 12), top: px(y0), width: px(w + 24), height: px(h + 2), zIndex: String(o.z == null ? 7 : o.z) });
    const ink = "#111827", ST = 'stroke="' + ink + '" stroke-width="3" stroke-linejoin="round"';
    const dw = w - 2 * t, dh = h - sill - t, tc = { x: 12 + w / 2, y: t + dh * 0.5 };
    B.svgBox(el, '<rect x="13.5" y="1.5" width="' + (w - 3) + '" height="' + (h - sill) + '" rx="6" fill="#C9A27E" ' + ST + '/>' +
      '<rect x="' + (12 + t) + '" y="' + t + '" width="' + dw + '" height="' + dh + '" fill="#FFFFFF" ' + ST + '/>' +
      '<path d="M' + (tc.x - 26) + " " + tc.y + " l18 18 l34 -38" + '" fill="none" stroke="' + ink + '" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<rect x="1.5" y="' + (h - sill) + '" width="' + (w + 21) + '" height="' + sill + '" rx="3" fill="' + ink + '"/>', "0 0 " + (w + 24) + " " + (h + 2), w + 24, h + 2, 0, 0);
    const leaf = mk("div", "bb-abs", el, { left: px(12 + t), top: px(t), width: px(dw), height: px(dh), zIndex: "2" });
    const ky = dh * 0.52, kx = 18;
    B.svgBox(leaf, '<rect x="1.5" y="1.5" width="' + (dw - 3) + '" height="' + (dh - 3) + '" rx="4" fill="#7FB77E" ' + ST + '/>' +
      '<rect x="' + (dw * 0.22) + '" y="' + (dh * 0.08) + '" width="' + (dw * 0.62) + '" height="' + (dh * 0.32) + '" rx="4" fill="none" stroke="' + ink + '" stroke-width="3"/>' +
      '<rect x="' + (dw * 0.22) + '" y="' + (dh * 0.6) + '" width="' + (dw * 0.62) + '" height="' + (dh * 0.32) + '" rx="4" fill="none" stroke="' + ink + '" stroke-width="3"/>' +
      '<circle cx="' + kx + '" cy="' + ky + '" r="8" fill="' + ink + '"/>' +
      '<path d="M' + (kx - 7) + " " + (ky - 22) + " V" + (ky - 32) + " A7 7 0 0 1 " + (kx + 7) + " " + (ky - 32) + " V" + (ky - 22) + '" fill="none" stroke="' + ink + '" stroke-width="4"/>' +
      '<rect x="' + (kx - 11) + '" y="' + (ky - 24) + '" width="22" height="18" rx="4" fill="#FFFFFF" ' + ST + '/>',
      "0 0 " + dw + " " + dh, dw, dh, 0, 0);
    S.init(leaf, { transformOrigin: "100% 50%" });
    const H = B.handle(S, el, { w: w, h: h, lock: { x: x0 + t + kx, y: y0 + t + ky } });
    H.open = function (f) { S.tween(leaf, f - 6, f, { scaleX: 1 }, { scaleX: -0.28 }, "power2.out"); return H; };
    H.close = function (f) { S.tween(leaf, f - 6, f, { scaleX: -0.28 }, { scaleX: 1 }, "power2.in"); return H; };
    return H;
  };

  // a request token: an order slip without a face or label, foot centre (x, y); hidden until shown
  GB.tok = function (S, o) { return S.orderSlip({ x: o.x, y: o.y, w: o.w || 44, h: o.h || 56, size: 40, hidden: o.hidden !== false, z: o.z == null ? 9 : o.z, parent: o.parent }); };
})();
