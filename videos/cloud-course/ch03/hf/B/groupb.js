/* groupb.js — ch03 group B's own drawings and helpers (loaded after the shared library as assets/groupb.js).
   Same contract as the library: everything is a pure function of scene-local frames; a single frame names where a
   move LANDS; nothing fades up from nothing and nothing grows from scale 0. Words on screen come from build.py. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, mk = B.mk, px = B.px;
  const GB = (window.GB = {});
  const ST = (w, c) => 'stroke="' + (c || C.ink) + '" stroke-width="' + w + '" stroke-linejoin="round" stroke-linecap="round"';

  // a box with a real size in world (or another parent) px: handle for in/out/flip/mask
  GB.box = (S, o) => {
    const el = mk("div", "bb-abs", o.parent || S.parent(o), { left: px(o.x), top: px(o.y), width: px(o.w), height: px(o.h), zIndex: String(o.z == null ? 5 : o.z) });
    return B.handle(S, el);
  };
  GB.svg = (parent, markup, vb, w, h, x, y, z) => { const s = B.svgBox(parent, markup, vb, w, h, x || 0, y || 0); if (z != null) s.style.zIndex = String(z); return s; };

  // ---------------------------------------------------------------- the empty cup outline (a kit is not a drink yet)
  // foot centre x, y; h = height. Dotted ink-2 line: a cup that has not been made.
  GB.cup = (S, o) => {
    const h = o.h || 150, k = h / 172;
    const H = GB.box(S, { x: o.x - 52 * k, y: o.y - 172 * k, w: 104 * k, h: 174 * k, z: o.z == null ? 5 : o.z, parent: o.parent });
    const d = "M-34 -110 L-26 -2 H26 L34 -110 Z M-44 -124 H44 V-110 H-44 Z M10 -124 L24 -168";
    GB.svg(H.el, '<path d="' + d + '" fill="none" stroke="' + C.ink2 + '" stroke-width="' + (6 / k).toFixed(2) + '" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0.1 ' + (13 / k).toFixed(2) + '"/>', "-52 -172 104 174", 104 * k, 174 * k);
    H.wobble = (f) => { S.tween(H.el, f - 4, f, { rotation: 0, transformOrigin: "50% 100%" }, { rotation: -7 }, "power2.out"); S.tween(H.el, f, f + 14, { rotation: -7 }, { rotation: 0 }, "back.out(3)"); return H; };
    return H;
  };

  // ---------------------------------------------------------------- a speech mark tagged 研發 (S.speech + a speaker tab)
  // typed: the text is split into characters for .type(f0, f1)
  GB.say = (S, o) => {
    const sp = S.speech({ text: o.text, x: o.x, y: o.y, size: o.size || 48, side: o.side || "bottom", at: o.at, len: o.len, lean: o.lean, z: o.z == null ? 12 : o.z, hud: o.hud });
    const tab = mk("div", "bb-abs", sp.el, { left: "-16px", top: "-34px", padding: "7px 14px 7px", background: C.ink, color: C.white, fontSize: "40px", fontWeight: "900", lineHeight: "1", borderRadius: "10px", zIndex: "3", whiteSpace: "nowrap" });
    tab.textContent = o.tag;
    if (o.typed) {
      const t = sp.box.textContent; sp.box.textContent = "";
      sp.chars = Array.from(t).map((ch) => { const s = mk("span", "", sp.box, { whiteSpace: "pre" }); s.textContent = ch; return s; });
    }
    sp.type = (f0, f1) => { sp.chars.forEach((s, j) => { S.init(s, { opacity: 0 }); S.set(s, Math.round(B.lerp(f0, f1, sp.chars.length > 1 ? j / (sp.chars.length - 1) : 1)), { opacity: 1 }); }); return sp; };
    return sp;
  };

  // ---------------------------------------------------------------- notification tokens along a line (bell discs)
  // spawns: frames a token leaves the line's start; it reaches the end `travel` frames later (inOut2)
  GB.flow = (S, line, o) => {
    const size = o.size || 54, T = o.travel || 25, toks = [];
    (o.spawns || []).forEach((f0) => {
      const w = mk("div", "bb-abs", S.parent(o), { width: px(size), height: px(size), zIndex: String(o.z == null ? 4 : o.z), borderRadius: "50%", background: C.white, border: "3px solid " + C.ink, boxSizing: "border-box" });
      w.setAttribute("data-layout-ignore", ""); // a token in transit: texture
      B.svgBox(w, B.glyphSvg("bell"), "-32 -32 64 64", size - 14, size - 14, 4, 4);
      toks.push({ el: w, f0 });
    });
    S.each((f) => toks.forEach((t) => {
      const u = (f - t.f0) / T;
      if (u < 0 || u > 1) { t.el.style.opacity = "0"; return; }
      const p = line.at(line.L * B.EASE.inOut2(u));
      t.el.style.opacity = "1";
      t.el.style.transform = "translate(" + (p.x - size / 2).toFixed(1) + "px," + (p.y - size / 2).toFixed(1) + "px)";
    }));
    return { toks, arrivals: toks.map((t) => t.f0 + T) };
  };

  // ---------------------------------------------------------------- a notification card (bell + one line, body type)
  GB.notice = (S, o) => {
    const size = o.size || 44, w = B.textW(o.text, size, 700) + size * 1.3 + 64, h = size * 1.9;
    const el = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(h), background: C.white, border: "4px solid " + C.ink, borderRadius: "22px", zIndex: String(o.z == null ? 9 : o.z), boxSizing: "border-box" });
    B.svgBox(el, B.glyphSvg("bell"), "-32 -32 64 64", size * 1.05, size * 1.05, size * 0.4, (h - 8 - size * 1.05) / 2);
    const t = mk("div", "bb-abs", el, { left: px(size * 1.6), top: px((h - 8 - size) / 2 - 0.04 * size), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: C.ink });
    t.textContent = o.text;
    return B.handle(S, el, { w, h });
  };

  // ---------------------------------------------------------------- a wall clock whose hand ticks (centre x, y; radius r)
  GB.clock = (S, o) => {
    const r = o.r || 40, H = GB.box(S, { x: o.x - r - 6, y: o.y - r - 6, w: 2 * r + 12, h: 2 * r + 12, z: o.z, parent: o.parent });
    const k = r / 40;
    GB.svg(H.el, '<g ' + ST(4 / k) + '><circle r="38" fill="' + C.white + '"/><path d="M0 -30 V-25 M30 0 H25 M0 30 V25 M-30 0 H-25" fill="none"/>' +
      '<path d="M0 0 L-12 6" fill="none" stroke-width="' + (5 / k).toFixed(2) + '"/></g>', "-46 -46 92 92", 2 * r + 12, 2 * r + 12);
    const hand = GB.svg(H.el, '<path d="M0 4 V-28" ' + ST(5 / k, C.order) + ' fill="none"/><circle r="4" fill="' + C.ink + '"/>', "-46 -46 92 92", 2 * r + 12, 2 * r + 12);
    const ticks = [];
    H.tick = (f0, f1, every) => { ticks.push([f0, f1, every || 12]); return H; };
    S.each((f) => {
      let a = 0;
      for (const [f0, f1, ev] of ticks) { if (f < f0) continue; const g = Math.min(f, f1) - f0, n = Math.floor(g / ev), u = Math.min(1, (g - n * ev) / 3); a += 30 * (n + (f < f1 ? B.EASE.back(u) : 0)); }
      hand.style.transform = "rotate(" + a.toFixed(2) + "deg)"; hand.style.transformOrigin = (r + 6) + "px " + (r + 6) + "px";
    });
    return H;
  };

  // ---------------------------------------------------------------- a station node on a line (white disc, ring in the line's colour)
  GB.node = (S, o) => {
    const r = o.r || 24, H = GB.box(S, { x: o.x - r - 8, y: o.y - r - 8, w: 2 * r + 16, h: 2 * r + 16, z: o.z == null ? 4 : o.z });
    GB.svg(H.el, '<circle r="' + r + '" fill="' + C.white + '" stroke="' + B.col(o.color || "order") + '" stroke-width="9"/>', (-r - 8) + " " + (-r - 8) + " " + (2 * r + 16) + " " + (2 * r + 16), 2 * r + 16, 2 * r + 16);
    H.pop = (f) => H.in(f, "oversize", { from: 1.8, dur: 8 });
    return H;
  };

  // ---------------------------------------------------------------- the analogy: three separate shops (own kitchen, own water, own power)
  // one shop in design units, foot centre 0,0, about 250 x 270
  const shopArt = () => '<g ' + ST(3) + '>' +
    '<path class="sk-pole" d="M-120 0 V-328 M-136 -312 H-104" fill="none" stroke-width="6"/>' +
    '<path d="M-120 -312 Q-102 -290 -92 -252" fill="none"/>' +
    '<rect x="-92" y="-270" width="184" height="270" fill="' + C.white + '"/>' +
    '<rect x="-106" y="-290" width="212" height="22" rx="6" fill="' + C.milk + '"/>' +
    '<path d="M-100 -238 H100 V-222 Q90 -208 80 -222 Q70 -208 60 -222 Q50 -208 40 -222 Q30 -208 20 -222 Q10 -208 0 -222 Q-10 -208 -20 -222 Q-30 -208 -40 -222 Q-50 -208 -60 -222 Q-70 -208 -80 -222 Q-90 -208 -100 -222 Z" fill="' + C.milk + '"/>' +
    '<rect class="sk-win" x="-78" y="-190" width="86" height="96" rx="6" fill="' + C.canvas + '"/>' +
    '<rect x="-70" y="-120" width="70" height="12" rx="3" fill="' + C.ink + '"/>' +
    '<rect x="-62" y="-148" width="52" height="28" rx="5" fill="' + C.milk + '"/><path d="M-68 -143 H-62 M-10 -143 H-4" fill="none"/>' +
    '<path d="M-48 -158 q-6 -8 0 -16 M-28 -158 q-6 -8 0 -16" fill="none" stroke="' + C.ink2 + '"/>' +
    '<rect x="22" y="-126" width="54" height="126" rx="6" fill="' + C.milk + '"/><circle cx="64" cy="-62" r="4" fill="' + C.ink + '"/>' +
    '<path d="M42 -290 V-302 M78 -290 V-302" fill="none"/>' +
    '<rect class="sk-tank" x="30" y="-346" width="60" height="44" rx="10" fill="' + C.white + '"/>' +
    '<path d="M60 -336 q-9 12 0 18 q9 -6 0 -18 Z" fill="' + C.white + '" stroke="' + C.ink2 + '"/>' +
    '<path class="sk-pipe" d="M90 -326 H110 V-52 H92" fill="none" stroke="' + C.ink2 + '" stroke-width="8"/>' +
    "</g>";
  // S.world px: x = left edge of the column, y = ground, w = column width. Three shops, evenly spaced.
  GB.shops = (S, o) => {
    const cw = o.w / 3, k = Math.min(1, cw / 270), top = 360 * k;
    const H = GB.box(S, { x: o.x, y: o.y - top, w: o.w, h: top + 4, z: o.z == null ? 5 : o.z });
    H.parts = [0, 1, 2].map((i) => {
      const cx = cw * (i + 0.5) + 6 * k;
      return GB.svg(H.el, shopArt(), "-140 -360 280 364", 280 * k, 364 * k, cx - 140 * k, 0);
    });
    // a pulse on every shop's own water tank / power pole / kitchen window (the duplication, shop by shop)
    const BASE = { tank: 3, win: 3, pipe: 8, pole: 6 };
    H.beat = (f, part, stagger) => { const w0 = BASE[part], w1 = w0 + 6; H.parts.forEach((s, i) => { const el = s.querySelector(".sk-" + part); const ff = f + i * (stagger || 4); S.tween(el, ff - 4, ff, { attr: { "stroke-width": w0 } }, { attr: { "stroke-width": w1 } }, "power2.out"); S.tween(el, ff, ff + 10, { attr: { "stroke-width": w1 } }, { attr: { "stroke-width": w0 } }, "power2.inOut"); }); return H; };
    return H;
  };

  // ---------------------------------------------------------------- the analogy: food-court stalls on one shared water-and-power line
  // design units: foot centre 0,0, 820 x 300. Stalls are the counter picture (前端) at stall size.
  const courtArt = () => {
    const stall = (cx) => '<g class="bb-picbold" style="--boldw: 3.8px" transform="translate(' + (cx - 120) + ' -194) scale(0.8)">' + B.pic("counter") + "</g>";
    return '<g ' + ST(3) + '>' +
      '<path d="M-400 0 V-338 M-416 -322 H-384" fill="none" stroke-width="6"/>' +
      '<path class="fc-power" d="M-400 -322 Q-384 -300 -376 -262" fill="none"/>' +
      '<rect x="-376" y="-280" width="752" height="280" fill="' + C.white + '"/>' +
      '<rect x="-390" y="-300" width="780" height="22" rx="6" fill="' + C.milk + '"/>' +
      '<path d="M-130 -278 V0 M130 -278 V0" fill="none"/>' +
      '<path d="M-20 -300 V-312 M20 -300 V-312" fill="none"/>' +
      '<rect class="fc-tank" x="-36" y="-356" width="72" height="44" rx="10" fill="' + C.white + '"/>' +
      '<path d="M0 -346 q-9 12 0 18 q9 -6 0 -18 Z" fill="' + C.white + '" stroke="' + C.ink2 + '"/>' +
      '<path class="fc-pipe" d="M36 -334 H56 V-250 M-260 -250 H260 M-260 -250 V-226 M0 -250 V-226 M260 -250 V-226" fill="none" stroke="' + C.ink2 + '" stroke-width="8"/>' +
      stall(-260) + stall(0) + stall(260) + "</g>";
  };
  GB.court = (S, o) => {
    const k = o.w / 820, top = 360 * k;
    const H = GB.box(S, { x: o.x, y: o.y - top, w: o.w, h: top + 4, z: o.z == null ? 5 : o.z });
    const s = GB.svg(H.el, courtArt(), "-410 -360 820 364", o.w, 364 * k, 0, 0);
    H.art = s;
    const BASE = { "fc-tank": 3, "fc-pipe": 8, "fc-power": 3 };
    H.beat = (f, cls) => { const el = s.querySelector("." + cls), w0 = BASE[cls], w1 = w0 + 6; S.tween(el, f - 4, f, { attr: { "stroke-width": w0 } }, { attr: { "stroke-width": w1 } }, "power2.out"); S.tween(el, f, f + 12, { attr: { "stroke-width": w1 } }, { attr: { "stroke-width": w0 } }, "power2.inOut"); return H; };
    return H;
  };

  // ---------------------------------------------------------------- the demonstration stage (S05), built in S04's world too
  // X0 = world x offset of the stage; P = layout from build.py. Returns the props in their opening state.
  GB.stage = (S, X0, P) => {
    const sh = S.shelf({ x: X0 + P.shelf[0], y: P.shelf[1], w: P.shelf[2] });
    const cr = S.crate({ x: X0 + P.crate[0], y: P.shelf[1], w: P.crate[1], sealed: true, lock: true, labels: ["v1.2"], nameAt: "front", nameSize: 52, z: 9 });   // above the boxes: an unfolding copy peels out from behind it
    cr.label(0, "", { how: "cut" }); // the blank label slot (the version flaps onto it)
    const bin = S.bin({ x: X0 + P.bin[0], y: P.G, w: P.bin[1], z: 5 });
    const opt = { y: P.G, bw: P.bw, empty: true, plateDy: P.plateDy, z: 4 };
    const t1 = S.runbox(Object.assign({ x: X0 + P.t1 }, opt, { xray: ["prog", "sheet", "sheet"] }));
    const t2 = S.runbox(Object.assign({ x: X0 + P.t2 }, opt, { phase: P.phase2 }));
    const ph = S.phone({ x: X0 + P.phone[0], y: P.phone[1], h: P.phone[2], screen: "confirm", z: 6 });
    return { sh, cr, bin, t1, t2, ph };
  };
})();
