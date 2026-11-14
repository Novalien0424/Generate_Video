/* ch02 group A helpers (S01–S03), drawn in the 波波線 station language (3 px ink line, flat fills).
   Copied to assets/grpA.js by build.py and loaded by index.html after the shared library.
   No CJK text lives here (the font subset only scans compositions + assets/bobo): callers pass words.
   Frames are scene-local, like every Bobo call. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C;
  const { mk, svgBox, px } = B;
  const A = (window.GA = {});
  const INK = C.ink, W = C.white, MILK = C.milk;
  const S3 = 'stroke="' + INK + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';

  // the menu-board picture with a real first line of text (t = [first, typo, fixed]); viewBox 0 0 300 220
  A.menuArt = function (t, fixed) {
    return '<g ' + S3 + '>' +
      '<path d="M8 202 H292" fill="none"/>' +
      '<path d="M104 202 L130 140 M196 202 L170 140 M150 202 V150" fill="none" stroke-width="5"/>' +
      '<rect x="66" y="16" width="168" height="134" rx="8" fill="' + INK + '" stroke="' + MILK + '" stroke-width="8"/>' +
      '<g stroke="' + W + '" fill="none"><path d="M88 34 L91 60 H105 L108 34 Z"/><path d="M88 74 L91 100 H105 L108 74 Z"/><path d="M88 114 L91 136 H105 L108 114 Z"/></g>' +
      '<path d="M122 88 H198 M122 126 H206" stroke="' + W + '" stroke-width="5" fill="none"/>' +
      '<path class="ga-bar" d="M122 48 H210" stroke="' + W + '" stroke-width="5" fill="none" opacity="0"/>' +
      '</g>' +
      '<g class="ga-txt" data-layout-ignore="" opacity="1" font-weight="900" font-size="36" fill="' + W + '" stroke="none">' +
      '<text x="120" y="62">' + t[0] + '</text>' +
      '<text class="ga-typo" x="157" y="62" opacity="' + (fixed ? 0 : 1) + '">' + t[1] + '</text>' +
      '<text class="ga-fix" x="157" y="62" opacity="' + (fixed ? 1 : 0) + '">' + t[2] + '</text>' +
      '<rect class="ga-caret" x="194" y="32" width="5" height="36" fill="' + C.order + '" opacity="0"/></g>';
  };
  A.art = (kind, t, fixed) => (kind === "menu" && t ? A.menuArt(t, fixed) : B.pic(kind));

  // a compartment box: same look as a station picture (.bb-pic), picture svg placed at pr inside it
  // r = {x, y, w, h} (world), pr = {x, y, w, h} (inside the box)
  A.bay = function (S, parent, kind, r, pr, o) {
    o = o || {};
    const el = mk("div", "bb-pic", parent, { left: px(r.x), top: px(r.y), width: px(r.w), height: px(r.h), zIndex: String(o.z || 6) });
    const svg = svgBox(el, A.art(kind, o.text, o.fixed), "0 0 300 220", pr.w, pr.h, pr.x, pr.y);
    svg.style.width = px(pr.w); svg.style.height = px(pr.h);
    return { el, svg, kind };
  };

  // spinner: white disc, ink ring, ink arc turning while f in [f0, f1)
  A.spinner = function (S, parent, x, y, r, o) {
    o = o || {};
    const s = svgBox(parent, '<circle r="' + r + '" fill="#FFFFFF" stroke="' + INK + '" stroke-width="' + Math.max(3, r * 0.09) + '"/>' +
      '<circle class="ga-arc" r="' + r * 0.55 + '" fill="none" stroke="' + (o.color || INK) + '" stroke-width="' + r * 0.16 + '" stroke-dasharray="' + r * 1.7 + ' 400" style="stroke-linecap:round"/>',
      (-r - 4) + " " + (-r - 4) + " " + (2 * r + 8) + " " + (2 * r + 8), 2 * r + 8, 2 * r + 8, x - r - 4, y - r - 4);
    s.style.zIndex = String(o.z || 8);
    const arc = s.querySelector(".ga-arc");
    S.init(s, { opacity: 0 });
    const H = { el: s };
    H.run = (f0, f1) => { S.each((f) => { if (f >= f0 && f < f1) arc.setAttribute("transform", "rotate(" + (((f - f0) * 15) % 360).toFixed(1) + ")"); }); return H; };
    return H;
  };

  // a roll-down shutter inside a box (dark = restarting): down lands ON fd, up lands ON fu
  A.shutter = function (S, box, fd, fu, o) {
    o = o || {};
    const sh = mk("div", "bb-abs", box, { left: "0px", top: "0px", width: "100%", height: "100%", background: INK, zIndex: "9" });
    S.init(sh, { opacity: 0 });
    S.set(sh, fd - 8, { opacity: 1 });
    S.tween(sh, fd - 8, fd, { clipPath: "inset(0% 0% 100% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)" }, "power3.out");
    const r = o.r || 34, w = o.w || 200, h = o.h || 150;
    const sp = A.spinner(S, sh, w / 2, h / 2, r, { color: C.order, z: 2 });
    S.set(sp.el, fd, { opacity: 1 }); sp.run(fd, fu);
    S.tween(sh, fu - 6, fu, { clipPath: "inset(0% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 100% 0%)" }, "power3.in");
    S.set(sh, fu, { opacity: 0 });
    return { el: sh, sp };
  };

  // the arrow cursor (a hand on the code): tip at (x, y) in its parent, rotation deg
  A.cursor = function (S, parent, x, y, rot, size, z) {
    const k = (size || 110) / 80;
    const wrap = mk("div", "bb-abs", parent, { left: px(x), top: px(y), zIndex: String(z || 12) });
    const s = svgBox(wrap, '<path d="M0 0 L0 66 L17 51 L29 78 L42 72 L30 46 L52 45 Z" fill="#FFFFFF" stroke="' + INK + '" stroke-width="5" style="stroke-linejoin:round"/>',
      "-6 -6 64 92", 64 * k, 92 * k, -6 * k, -6 * k);
    wrap.setAttribute("data-layout-allow-overflow", "");
    S.init(wrap, { rotation: rot, transformOrigin: "0px 0px" });
    return { el: wrap, svg: s };
  };

  // a finger swipe up a screen: tip from (x, y0) to (x, y1) across [f0, f1]
  A.swipe = function (S, fg, f0, f1, x, y0, y1, k) {
    k = k || 1;
    const el = fg.el;
    el.style.left = px(x - 48); el.style.top = px(y0 - 48);
    S.init(el, { rotation: -24, scale: k });
    const rad = (-24 * Math.PI) / 180, ax = -Math.sin(rad), ay = Math.cos(rad), far = 700 * k; // finger axis, tip → base
    S.set(el, f0 - 10, { opacity: 1 });
    S.tween(el, f0 - 10, f0, { x: ax * far, y: ay * far }, { x: 0, y: 0 }, "expo.out");
    S.tween(el, f0, f1, { x: 0, y: 0 }, { x: 0, y: y1 - y0 }, "power2.inOut");
    S.tween(el, f1 + 2, f1 + 11, { x: 0, y: y1 - y0 }, { x: ax * far, y: y1 - y0 + ay * far }, "power3.in");
    S.set(el, f1 + 11, { opacity: 0 });
  };

  // a drink tile like the phone's menu photos (180 x 176 at x, y inside the page) + a price
  A.tile = function (parent, x, y, d, price) {
    const t = mk("div", "bb-abs", parent, { left: px(x), top: px(y), width: "180px", height: "176px", borderRadius: "20px", background: C.canvas, border: "3px solid " + C.rule });
    const dw = 176 * 0.62;
    const art = svgBox(t, B.drink(d[0], d[1], d[2]), "-60 -70 120 140", dw, (dw * 140) / 120, (174 - dw) / 2, (170 - (dw * 140) / 120) / 2);
    const p = mk("div", "ph-t", parent, { left: px(x + 6), top: px(y + 188), fontSize: "32px", fontWeight: "500", color: C.ink2 });
    p.textContent = price;
    return { t, art, p };
  };

  // hairline crack drawn ON f (pts in parent px); draws over 6 frames
  A.crack = function (S, parent, pts, z) {
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.min(...xs) - 8, y0 = Math.min(...ys) - 8, w = Math.max(...xs) - x0 + 8, h = Math.max(...ys) - y0 + 8;
    const d = "M " + pts.map((p) => p[0] + " " + p[1]).join(" L ");
    const s = svgBox(parent, '<path d="' + d + '" fill="none" stroke="' + INK + '" stroke-width="3" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100" style="stroke-linejoin:round;stroke-linecap:round"/>',
      x0 + " " + y0 + " " + w + " " + h, w, h, x0, y0);
    s.style.zIndex = String(z || 10);
    const p = s.querySelector("path");
    const H = { el: s, path: p };
    H.draw = (f) => { S.tween(p, f - 6, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.out"); return H; };
    H.erase = (f0, f1) => { S.tween(p, f0, f1, { attr: { "stroke-dashoffset": 0 } }, { attr: { "stroke-dashoffset": -100 } }, "power2.in"); S.set(s, f1, { opacity: 0 }); return H; };
    return H;
  };
})();
