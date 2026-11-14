/* ch03 group A helpers (S01-S03), drawn in the station-picture language (3 px ink line, flat tea-tone fills).
   Copied to assets/grpA.js by build.py and loaded after the shared library (bobo-terms.js, bobo-props.js).
   ASCII only: every word on screen is passed in from the scene files. Frames are scene-local. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, mk = B.mk, px = B.px, svgBox = B.svgBox;
  const A = (window.GA = {});
  const INK = C.ink, W = C.white, MILK = C.milk, MATCHA = C.matcha;
  const S3 = 'stroke="' + INK + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';

  // keep an element's top-left on a moving point (a pin on a prop): fn(f) -> {x, y}
  A.follow = (S, el, fn) => S.each((f) => { const p = fn(f); el.style.transform = "translate(" + p.x.toFixed(2) + "px," + p.y.toFixed(2) + "px)"; });

  // a speech mark's text, typed on: one character per frame of `at`
  A.typeOn = (S, box, text, at) => {
    box.textContent = "";
    return Array.from(text).map((ch, i) => {
      const s = mk("span", "", box); s.textContent = ch;
      S.init(s, { opacity: 0 }); S.set(s, at[Math.min(i, at.length - 1)], { opacity: 1 });
      return s;
    });
  };

  // a speech mark of several lines (S.speech's look: white, 4 px ink border, a tail from the bottom edge), every character
  // its own span so it can be typed on. o = {lines, x, y (top-left), size, tailAt (0..1 along the bottom), len, lean, parent, z}
  A.speech2 = (S, o) => {
    const size = o.size, lines = o.lines, padX = Math.round(size * 0.6), padY = Math.round(size * 0.42), lh = Math.round(size * 1.18);
    const tw = Math.max(...lines.map((t) => B.textW(t, size, 900, 0)));
    const w = Math.round(tw + 2 * padX + 8), h = Math.round(lines.length * lh + 2 * padY + 8);
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 10 : o.z) });
    const box = mk("div", "bb-abs", wrap, { width: px(w), height: px(h), background: W, border: "4px solid " + INK, borderRadius: "26px", boxSizing: "border-box", zIndex: "1" });
    const chars = [];
    lines.forEach((t, i) => {
      const l = mk("div", "bb-abs", box, { left: px(padX), top: px(padY + i * lh + (lh - size) / 2 - 4), fontSize: px(size), fontWeight: "900", lineHeight: "1", whiteSpace: "nowrap", color: INK });
      Array.from(t).forEach((ch) => { const sp = mk("span", "", l); sp.textContent = ch; chars.push(sp); });
    });
    const tx = Math.round((o.tailAt == null ? 0.4 : o.tailAt) * w), half = 22, len = o.len || 44, lean = o.lean || 0;
    const x0 = tx - half - 12 + Math.min(0, lean), y0 = h - 12, ww = 2 * half + 24 + Math.abs(lean), hh = len + 24;
    const tl = B.sv("svg", { class: "bb-svg", width: ww, height: hh, viewBox: x0 + " " + y0 + " " + ww + " " + hh }, wrap);
    tl.style.left = px(x0); tl.style.top = px(y0); tl.style.zIndex = "2";
    B.sv("path", { d: "M " + (tx - half) + " " + (h - 2) + " L " + (tx + lean) + " " + (h + len) + " L " + (tx + half) + " " + (h - 2), fill: W, stroke: INK, "stroke-width": 4, "stroke-linejoin": "round" }, tl);
    B.sv("path", { d: "M " + (tx - half + 3) + " " + (h - 4) + " L " + (tx + half - 3) + " " + (h - 4), stroke: W, "stroke-width": 6 }, tl);   // opens the border under the tail
    return B.handle(S, wrap, { box, chars, w, h });
  };

  // three ink dots (someone is about to speak), bobbing one after another, visible [f0, f1)
  A.dots = (S, parent, cx, cy, r, f0, f1) => {
    const s = svgBox(parent, [0, 1, 2].map((i) => '<circle cx="' + (i - 1) * r * 3.4 + '" cy="0" r="' + r + '" fill="' + INK + '"/>').join(""),
      (-r * 5) + " " + (-r * 2.5) + " " + r * 10 + " " + r * 5, r * 10, r * 5, cx - r * 5, cy - r * 2.5);
    s.setAttribute("data-layout-ignore", "");
    const ds = Array.from(s.querySelectorAll("circle"));
    S.each((f) => {
      const on = f >= f0 && f < f1;
      s.style.opacity = on ? "1" : "0";
      if (!on) return;
      ds.forEach((d, i) => { const u = Math.max(0, Math.sin((f - f0) * 0.24 - i * 0.95)); d.setAttribute("cy", (-u * r * 0.9).toFixed(2)); });
    });
    return s;
  };

  // a plank (a shelf board in the station language): top-left (x, y), w x 18
  A.plank = (S, parent, x, y, w, z) => mk("div", "bb-abs", parent, { left: px(x), top: px(y), width: px(w), height: "18px", background: MILK,
    border: "3px solid " + INK, borderRadius: "6px", boxSizing: "border-box", zIndex: String(z == null ? 5 : z) });

  // an ink sign plate hanging under the line on a post: plate top-centre at (x, y), post from y0 down to the plate
  A.plate = (S, parent, text, x, y, y0, size, z) => {
    const wrap = mk("div", "bb-abs", parent, { left: px(x), top: px(y), zIndex: String(z == null ? 5 : z) });
    const pl = B.plateEl(wrap, text, size || 56, "order"); pl.style.position = "relative";
    S.init(wrap, { xPercent: -50 });
    const post = mk("i", "bb-post", parent, { left: px(x - 1.5), top: px(y0), height: px(y - y0), zIndex: String(z == null ? 5 : z) });
    return { wrap, post, plate: pl };
  };

  // ------------------------------------------------------------ the tea analogy (S02-S03), viewBox units = px
  // the four needs of one cup; each drawn about its foot centre (0, 0), about 120 wide
  A.TEA = {
    tea: () => '<g ' + S3 + '><path d="M-44 0 V-70 Q-44 -84 -30 -84 H30 Q44 -84 44 -70 V0 Z" fill="' + W + '"/><rect x="-48" y="-104" width="96" height="22" rx="6" fill="' + MILK + '"/>' +
      '<path d="M-24 -30 Q-8 -54 14 -46 Q8 -22 -24 -30 Z M4 -20 Q22 -38 34 -24 Q22 -8 4 -20 Z M-30 -56 Q-14 -72 4 -64 Q-4 -46 -30 -56 Z" fill="' + MATCHA + '"/></g>',
    pearls: () => '<g ' + S3 + '><path d="M-44 0 V-70 Q-44 -84 -30 -84 H30 Q44 -84 44 -70 V0 Z" fill="' + W + '"/><rect x="-48" y="-104" width="96" height="22" rx="6" fill="' + MILK + '"/>' +
      '<g fill="' + INK + '" stroke="none">' + [[-22, -18], [0, -16], [22, -18], [-12, -36], [12, -36], [-26, -50], [0, -52], [24, -50], [-12, -66], [12, -66]].map((p) => '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="8"/>').join("") + "</g></g>",
    sugar: () => '<g ' + S3 + '><path d="M-44 0 V-70 Q-44 -84 -30 -84 H30 Q44 -84 44 -70 V0 Z" fill="' + W + '"/><rect x="-48" y="-104" width="96" height="22" rx="6" fill="' + MILK + '"/>' +
      '<g fill="' + W + '">' + [[-30, -26], [-2, -26], [26, -26], [-16, -50], [12, -50]].map((p) => '<rect x="' + (p[0] - 1) + '" y="' + p[1] + '" width="24" height="22" rx="4"/>').join("") + "</g></g>",
    cup: () => '<g ' + S3 + '><path d="M-38 -92 L-30 0 H30 L38 -92 Z" fill="' + W + '"/><path d="M-46 -92 H46" stroke-width="8"/><path d="M14 -92 L28 -134" stroke-width="7" fill="none"/></g>',
  };
  // the finished drink (full = with pearls); grey = the wrong cup (ink-2 line, rule fill)
  A.drink = (grey, pearls) => {
    const ln = grey ? C.ink2 : INK, fill = grey ? C.rule : MILK, st = 'stroke="' + ln + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';
    return '<g ' + st + '><path d="M-46 -112 L-36 0 H36 L46 -112 Z" fill="' + W + '"/><path d="M-43 -80 L-36 0 H36 L43 -80 Z" fill="' + fill + '"/>' +
      '<path d="M-54 -112 H54" stroke-width="9"/><path d="M16 -112 L32 -160" stroke-width="8" fill="none"/>' +
      (pearls ? '<g fill="' + INK + '" stroke="none"><circle cx="-16" cy="-16" r="8"/><circle cx="4" cy="-14" r="8"/><circle cx="20" cy="-20" r="8"/><circle cx="-8" cy="-34" r="8"/><circle cx="12" cy="-36" r="8"/></g>' : "") + "</g>";
  };
  // one drawn thing in its own box: foot centre (x, y) in parent px, art(...) drawn in a w x h box above the foot
  A.thing = (S, parent, art, x, y, w, h, z) => {
    const el = mk("div", "bb-abs", parent, { left: px(x - w / 2), top: px(y - h), width: px(w), height: px(h), zIndex: String(z == null ? 6 : z) });
    svgBox(el, art, (-w / 2) + " " + (-h + 4) + " " + w + " " + h, w, h, 0, 0);
    return el;
  };

  // the tea-shop counter top the needs line up on (milk front, white top), top-left (x, y), w wide
  A.counter = (S, parent, x, y, w, z) => {
    const el = mk("div", "bb-abs", parent, { left: px(x), top: px(y), width: px(w), height: "150px", zIndex: String(z == null ? 4 : z) });
    let s = '<g ' + S3 + '><rect x="1.5" y="1.5" width="' + (w - 3) + '" height="24" rx="6" fill="' + W + '"/><rect x="14" y="25.5" width="' + (w - 28) + '" height="122" fill="' + MILK + '"/>';
    for (let i = 1; i < 6; i++) s += '<path d="M' + (14 + ((w - 28) * i) / 6).toFixed(1) + ' 26 V146" fill="none"/>';
    s += '<rect x="14" y="25.5" width="' + (w - 28) + '" height="22" fill="' + MATCHA + '"/></g>';
    svgBox(el, s, "0 0 " + w + " 150", w, 150, 0, 0);
    return el;
  };

  // the order line as a plain rounded bar (the frame check does not count a div as off-frame media)
  A.bar = (S, parent, x0, x1, y, z) => mk("i", "bb-abs", parent, { left: px(x0 - 12), top: px(y - 12), width: px(x1 - x0 + 24), height: "24px",
    borderRadius: "12px", background: C.order, zIndex: String(z == null ? 2 : z) });
  // a group that can turn about a vertical axis (the rack shelf <-> the counter)
  const turnGroup = (S, pivot, z) => { const g = mk("div", "bb-abs", S.world, { zIndex: String(z == null ? 5 : z) }); S.init(g, { transformOrigin: pivot[0] + "px " + pivot[1] + "px", transformPerspective: 1800 }); return g; };
  A.turnOut = (S, g, f) => { S.tween(g, f - 6, f, { rotationY: 0 }, { rotationY: 90 }, "power2.in"); S.set(g, f, { opacity: 0 }); };
  A.turnIn = (S, g, f, d) => { d = d || 7; S.init(g, { opacity: 0 }); S.set(g, f - d, { opacity: 1 }); S.tween(g, f - d, f, { rotationY: -90 }, { rotationY: 0 }, "back.out(1.3)"); };

  // the 正式環境 rack with its shelf: slip on a still belt, three need slots (language chip, packages, tools), the plate under the line.
  // G = the scene's GEO (SH, LY); o = {plate, chip, chips, labs: [packages, tools], z, alone}
  // alone: just the shelf (a plank on two brackets) with the program and its needs: no rack body, no plate (not a machine)
  A.shelf = (S, G, o) => {
    const SH = G.SH, GY = G.LY - 12, R = SH.rack, g = turnGroup(S, SH.pivot, o.z);
    const top = GY - R.h - 14 + 2, pt = top - 16, H = { g, pt };
    if (o.alone) H.plank = S.shelf({ x: SH.plank.x, y: pt, w: SH.plank.w, parent: g, z: 5 });
    else {
      H.rack = S.rack({ x: R.x, y: GY, w: R.w, h: R.h, parent: g, z: 4 });
      H.plank = A.plank(S, g, SH.plank.x, pt, SH.plank.w, 5);
      H.plate = A.plate(S, g, o.plate, R.x, G.LY + 54, G.LY + 12, 56, 5);
    }
    H.belt = S.treadmill({ x: SH.belt.x, y: pt + 20, w: SH.belt.w, post: false, legs: false, parent: g, z: 6 });
    H.beltY = H.belt.beltY(0) + 2;
    H.slip = S.progSlip({ x: SH.slipX, y: H.beltY, h: 110, parent: g, z: 7 });
    H.lots = SH.slots.map((x, i) => S.lot({ x, y: pt, w: SH.slotWs[i], h: SH.slotH, parent: g, z: 5 }));
    H.chip = S.flapPlate({ x: SH.slots[0], y: pt - SH.slotH / 2, text: o.chip, texts: o.chips, size: SH.chipSize, kind: "w", parent: g, z: 7 });
    H.blocks = S.blocks({ x: SH.slots[1], y: pt - 74, b: SH.blockB, parent: g, z: 7 });
    H.blab = S.text({ text: o.labs[0], x: SH.slots[1], y: pt - 64, size: SH.labSize, weight: 900, anchor: "top", parent: g, z: 7 });
    H.tool = S.toolbox({ x: SH.slots[2], y: pt - 74, w: SH.toolW, parent: g, z: 7 });
    H.tlab = S.text({ text: o.labs[1], x: SH.slots[2], y: pt - 64, size: SH.labSize, weight: 900, anchor: "top", parent: g, z: 7 });
    return H;
  };

  // the tea counter: four needs on the counter top with ink chips on its front, the drink at the right end (full, or grey + struck)
  A.counterG = (S, G, o) => {
    const T = G.CTR, GY = G.LY - 12, g = turnGroup(S, G.SH.pivot, o.z), h = GY - T.top + 2, w = T.w;
    const H = { g };
    const box = mk("div", "bb-abs", g, { left: px(T.x), top: px(T.top), width: px(w), height: px(h), zIndex: "4" });
    let s = '<g ' + S3 + '><rect x="1.5" y="1.5" width="' + (w - 3) + '" height="24" rx="6" fill="' + W + '"/><rect x="14" y="25.5" width="' + (w - 28) + '" height="' + (h - 27) + '" fill="' + MILK + '"/>' +
      '<rect x="14" y="25.5" width="' + (w - 28) + '" height="20" fill="' + MATCHA + '"/>';
    for (let i = 1; i < 6; i++) s += '<path d="M' + (14 + ((w - 28) * i) / 6).toFixed(1) + ' 46 V' + (h - 1.5) + '" fill="none"/>';
    svgBox(box, s + "</g>", "0 0 " + w + " " + h, w, h, 0, 0);
    H.box = box;
    H.needs = ["tea", "pearls", "sugar", "cup"].map((k, i) => A.thing(S, g, A.TEA[k](), T.needs[i], T.top + 2, 120, 140, 6));
    H.chips = o.texts.map((t, i) => S.chip({ text: t, kind: "ink", size: 48, x: T.needs[i], y: T.chipY, anchor: "center", parent: g, z: 7 }));
    H.lot = S.lot({ x: T.needs[1], y: T.top + 2, w: 112, h: 118, parent: g, z: 5 });
    H.drink = A.thing(S, g, A.drink(false, true), T.drink, T.top + 2, 130, 180, 6);
    H.grey = A.thing(S, g, A.drink(true, false), T.drink, T.top + 2, 130, 180, 6);
    H.strike = S.strike({ x0: T.drink - 74, y0: T.top - 16, x1: T.drink + 74, y1: T.top - 176, w: 14, parent: g, z: 8 });
    return H;
  };

  // a rope from a pulled prop to the one who pulls it (both have pos(f)), visible [f0, f1)
  A.rope = (S, a, adx, ady, b, bdx, bdy, f0, f1) => {
    const s = B.sv("svg", { class: "bb-svg", width: 10, height: 10, viewBox: "0 0 10 10" }, S.world);
    s.style.left = "0px"; s.style.top = "0px"; s.style.zIndex = "7"; s.setAttribute("data-layout-ignore", "");
    const p = B.sv("path", { d: "M0 0", fill: "none", stroke: INK, "stroke-width": 5, "stroke-linecap": "round" }, s);
    S.each((f) => {
      const on = f >= f0 && f < f1; s.style.opacity = on ? "1" : "0"; if (!on) return;
      const P = a.pos(f), Q = b.pos(f), x0 = P.x + adx, y0 = P.y + ady, x1 = Q.x + bdx, y1 = Q.y + bdy, sag = 18;
      const mx = Math.min(x0, x1) - 20, my = Math.min(y0, y1) - 20, ww = Math.abs(x1 - x0) + 40, hh = Math.abs(y1 - y0) + 60;
      s.setAttribute("width", ww.toFixed(1)); s.setAttribute("height", hh.toFixed(1)); s.setAttribute("viewBox", mx.toFixed(1) + " " + my.toFixed(1) + " " + ww.toFixed(1) + " " + hh.toFixed(1));
      s.style.left = mx.toFixed(1) + "px"; s.style.top = my.toFixed(1) + "px";
      p.setAttribute("d", "M" + x0.toFixed(1) + " " + y0.toFixed(1) + " Q" + ((x0 + x1) / 2).toFixed(1) + " " + (Math.max(y0, y1) + sag).toFixed(1) + " " + x1.toFixed(1) + " " + y1.toFixed(1));
    });
    return s;
  };

  // the kit's contents shown large (S03 b05): each lifts out of the pouch's window, shows itself, and drops back in.
  // art about the centre (0, 0), about 140 units across
  A.KIT = {
    tea: () => '<g ' + S3 + '><path d="M-58 22 Q-46 -46 10 -40 Q2 20 -58 22 Z M-6 44 Q30 -10 64 6 Q44 52 -6 44 Z M-30 -30 Q-8 -70 34 -58 Q16 -26 -30 -30 Z" fill="' + MATCHA + '"/>' +
      '<path d="M-52 16 Q-22 -12 4 -34 M0 38 Q28 16 56 8 M-24 -32 Q4 -46 28 -54" fill="none" stroke-width="2.4"/></g>',
    pearls: () => '<g fill="' + INK + '">' + [[-34, 22], [0, 28], [34, 22], [-17, -6], [17, -6], [-34, -32], [0, -34], [34, -32]].map((q) => '<circle cx="' + q[0] + '" cy="' + q[1] + '" r="16"/>').join("") + "</g>",
    sugar: () => '<g ' + S3 + ' fill="' + W + '"><rect x="-62" y="2" width="56" height="52" rx="7"/><rect x="6" y="2" width="56" height="52" rx="7"/><rect x="-28" y="-56" width="56" height="52" rx="7"/></g>',
    card: () => '<g ' + S3 + '><rect x="-66" y="-50" width="132" height="100" rx="8" fill="' + W + '"/><rect x="-66" y="-50" width="132" height="22" rx="8" fill="' + MILK + '"/>' +
      '<path d="M-46 -2 H44 M-46 18 H30 M-46 36 H38" fill="none" stroke="' + C.ink2 + '" stroke-width="6"/></g>',
  };
  // one kit item: shown at spot {x, y} (centre, parent px), coming out of the window point win {x, y}; up ON fUp, back in by fIn + 6
  A.kitItem = (S, parent, kind, spot, win, fUp, fIn, inner, z) => {
    const el = mk("div", "bb-abs", parent, { left: px(spot.x - 100), top: px(spot.y - 100), width: "200px", height: "200px", zIndex: String(z == null ? 9 : z) });
    svgBox(el, A.KIT[kind](), "-80 -80 160 160", 200, 200, 0, 0);   // drawn 1.25x: about 160 px across in the world
    const off = { x: win.x - spot.x, y: win.y - spot.y, scale: 0.25 };
    S.init(el, { opacity: 0 }); S.set(el, fUp - 9, { opacity: 1 });
    S.tween(el, fUp - 9, fUp, off, { x: 0, y: 0, scale: 1 }, "back.out(1.4)");
    S.tween(el, fIn, fIn + 6, { x: 0, y: 0, scale: 1 }, off, "power2.in");
    S.set(el, fIn + 6, { opacity: 0 });
    if (inner) { S.set(inner, fUp - 9, { opacity: 0 }); S.set(inner, fIn + 6, { opacity: 1 }); }   // the one in the window is the one that lifted out
    return el;
  };

  // the sealed tea-kit pouch (S03): a milk pouch with a crimped top, a window showing leaves, pearls, sugar and a recipe card
  A.pouch = () => '<g ' + S3 + '>' +
    '<path d="M-110 0 V-232 H110 V0 Z" fill="' + MILK + '"/>' +
    '<path d="M-110 -232 V-258 H110 V-232" fill="' + W + '"/><path d="M-96 -258 V-232 M-72 -258 V-232 M-48 -258 V-232 M-24 -258 V-232 M0 -258 V-232 M24 -258 V-232 M48 -258 V-232 M72 -258 V-232 M96 -258 V-232" fill="none" stroke-width="2.4"/>' +
    '<rect x="-84" y="-206" width="168" height="150" rx="14" fill="' + W + '"/>' +
    '<g class="pp-tea"><path d="M-66 -96 Q-50 -122 -30 -112 Q-36 -88 -66 -96 Z M-58 -130 Q-42 -150 -24 -142 Q-32 -122 -58 -130 Z" fill="' + MATCHA + '"/></g>' +
    '<g class="pp-pearls" fill="' + INK + '" stroke="none"><circle cx="-6" cy="-80" r="7"/><circle cx="12" cy="-78" r="7"/><circle cx="2" cy="-94" r="7"/><circle cx="20" cy="-94" r="7"/><circle cx="-12" cy="-96" r="7"/></g>' +
    '<g class="pp-sugar" fill="' + W + '"><rect x="36" y="-92" width="20" height="18" rx="3"/><rect x="58" y="-92" width="20" height="18" rx="3"/><rect x="47" y="-112" width="20" height="18" rx="3"/></g>' +
    '<g class="pp-card"><g transform="translate(18 -150) rotate(-8)"><rect x="-26" y="-34" width="64" height="44" rx="4" fill="' + W + '"/><path d="M-16 -20 H28 M-16 -8 H18" fill="none" stroke="' + C.ink2 + '"/></g></g>' +
    '<path d="M-110 -30 H110" fill="none" stroke-width="2.4"/>' +
    "</g>";
})();
