/* desk-funnel.js — a sorting chute (the funnel: four gates a case passes, a picture a course can carry from film
   to film) and the case card (a detective thread of four rows), drawn once here so that every group that shows them
   draws them the same. OPT-IN: not in hfkit.LIB. hfgroup copies it to assets/desk/ with the rest of the kit's lib/;
   a build that wants it calls G.add_script("assets/desk/desk-funnel.js") (loaded after the library, before any scene).
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. Gates, plates and
   case-card rows are numbered 1–4 as on screen (1 拍到 · 2 挑出來 · 3 存起來 · 4 挑幾張).
   On-screen words default to the first course's wording; pass options wherever your storyboard says otherwise.

   The funnel is drawn in its own px, 1000 × 780 at scale 1 (an early film S05's layout box: mouth at the top, plates 1 and 2
   on the trunk, the split below plate 2, plate 3 on the left exit over the search box, plate 4 on the right exit over
   the generic model box). Past that box: the tray (right of the model box) and the general tag (on the right exit,
   reaching to about x 1270). Plate names are Noto Black 68 px, numbers JetBrains Mono 84 px, labels 46 px, the model
   plate 46 px, print ids 46 px, the tray label 52 px, the general tag 48 px: at scale s each reads s × that on screen
   (labels, model plate and ids reach 40 px at s ≥ 0.87; the strip's default scale is 0.88). */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const DARK = "#2c6660", FLOOR = "#346f68";   // the metal of the model box (desk.css .dk-metal.dark and its panel)
  const LABEL = () => D.photoLabel || "AI 生成的測試畫面";

  // ------------------------------------------------------------------ geometry (funnel px)
  const G = {
    W: 1000, H: 780, CW: 170, TX: 360, LX: 175, RX: 665, JY: 372, SY: 452,
    P: { 1: 140, 2: 290, 3: 520, 4: 520 }, PH: 110, LY: 624, BOX: 668, BH: 112,
  };
  G.PX = { 1: G.TX, 2: G.TX, 3: G.LX, 4: G.RX };
  const STRIP = { x: 270, y: 280, w: 1120, h: 500 };   // what the strip / exit view keeps (right exit, box, tray, tag)
  // a print in the funnel: picture 110 px, id 46 px (S.print; 40 px on screen in the strip at 0.88)
  const IP = 110, IDS = 46, IW = IP + 34, IH = Math.round((IP * 864) / 1536) + 14 + Math.round(IDS * 1.45) + 6;
  const TRAY = { x: 1015, y: 560, step: 90 };
  const NAMES = { 1: "拍到", 2: "挑出來", 3: "存起來", 4: "挑幾張" };
  const LABELS = { 1: "現場 → 錄影", 2: "錄影 → 框和事件", 3: "→ 搜尋查得到", 4: "→ 判斷模型" };
  const MODEL = "會看畫面的模型｜又慢又貴", TRAYTEXT = "交給模型的", TAG = "一般做法｜示意";

  /** a polyline with arc length: at(d) → {x, y}, len, dAtY(y) (on the last segment that spans y) */
  function poly(pts) {
    const segs = [];
    let len = 0;
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], l = Math.hypot(x1 - x0, y1 - y0);
      segs.push({ x0, y0, x1, y1, l, d0: len });
      len += l;
    }
    const at = (d) => {
      d = D.clamp(d, 0, len);
      const s = segs.find((g) => d <= g.d0 + g.l) || segs[segs.length - 1], u = s.l ? (d - s.d0) / s.l : 0;
      return { x: s.x0 + (s.x1 - s.x0) * u, y: s.y0 + (s.y1 - s.y0) * u };
    };
    const dAtY = (y) => {
      for (let i = segs.length - 1; i >= 0; i--) {
        const s = segs[i];
        if ((y - s.y0) * (y - s.y1) <= 0 && s.y1 !== s.y0) return s.d0 + (s.l * (y - s.y0)) / (s.y1 - s.y0);
      }
      return y < segs[0].y0 ? 0 : len;
    };
    return { pts, len, at, dAtY };
  }
  const path = (pts) => "M " + pts.map((p) => p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" L ");
  const hit = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;

  // ------------------------------------------------------------------ the gate plate
  /* plateEl(S, parent, {n, name, cx, y, size: 68, numSize: 84, state, z, wn}) — a pale-teal metal plate screwed across
     the chute: the number large (mono), the name in Noto Black. States: "hollow" (a dashed outline: a gate not named
     yet), "numbers" (a narrow plate with its number only), "full". (cx, y) = its centre x and top, in parent px. */
  function plateEl(S, parent, o) {
    const ns = o.numSize || 84, sz = o.size || 68, num = String(o.n), name = o.name == null ? NAMES[o.n] || "" : o.name;
    const nw = D.tw(num, ns, "mono"), mw = D.tw(name, sz, "black"), pad = 32, gap = 18, ph = o.h || Math.round(sz * 1.62);
    const Wn = Math.max(o.wn || G.CW + 50, Math.round(nw + 2 * pad)), Wf = Math.max(Wn, Math.round(pad + nw + gap + mw + pad));
    const el = D.mk("div", "dk-abs", parent, { left: o.cx - Wf / 2, top: o.y, width: Wf, height: ph, zIndex: o.z || 10 });
    const hollow = D.mk("i", "dk-abs", el, { left: (Wf - Wn) / 2, top: 0, width: Wn, height: ph, border: `4px dashed ${C.paper}`, borderRadius: "10px" });
    const full = o.state !== "hollow" && o.state !== "numbers";
    const bg = D.mk("div", "dk-plate", el, { left: full ? 0 : (Wf - Wn) / 2, top: 0, width: full ? Wf : Wn, height: ph, background: C.teal, zIndex: 1 });
    const edge = D.mk("i", "dk-abs", bg, { left: -11, top: -11, width: "calc(100% + 22px)", height: "calc(100% + 22px)", border: `8px solid ${C.amber}`, borderRadius: "16px", zIndex: -1 });
    D.mk("i", "dk-screw", bg, { left: 9, top: (ph - 6) / 2 - 8, width: 16, height: 16 });
    D.mk("i", "dk-screw", bg, { right: 9, top: (ph - 6) / 2 - 8, width: 16, height: 16 });
    const numEl = D.mk("div", "dk-txt dk-mono", bg, { left: full ? pad - 3 : (Wn - 6 - nw) / 2, top: Math.round((ph - 6 - ns) / 2), fontSize: ns, color: C.ink }, D.esc(num));
    const nameEl = D.mk("div", "dk-txt dk-black", bg, { left: pad - 3 + nw + gap, top: Math.round((ph - 6 - sz) / 2) - 2, fontSize: sz, color: C.ink }, D.esc(name));
    S.init(edge, { autoAlpha: 0 });
    if (o.state === "hollow") S.init(bg, { autoAlpha: 0 }); else S.init(hollow, { autoAlpha: 0 });
    if (!full) S.init(nameEl, { autoAlpha: 0 });
    let base = C.teal;
    const P = { el, bg, numEl, nameEl, edgeEl: edge, hollowEl: hollow, w: Wf, h: ph, wn: Wn, cx: o.cx, y: o.y, n: o.n };
    /** firm(f): the dashed gate becomes a plate with its number, set down from oversize (8 frames) */
    P.firm = (f) => {
      S.set(hollow, f - 8, { autoAlpha: 0 });
      S.set(bg, f - 8, { autoAlpha: 1, scale: 1.14 });
      S.to(bg, f - 8, f - 2, { scale: 0.985 }, "power2.in");
      S.to(bg, f - 2, f, { scale: 1 }, "power2.out");
      return P;
    };
    /** name(f): the plate widens and its name is set down on it (complete on f) */
    P.name = (f) => {
      S.to(bg, f - 7, f - 2, { left: 0, width: Wf }, "power2.out");
      S.to(numEl, f - 7, f - 2, { left: pad - 3 }, "power2.out");
      S.set(nameEl, f - 5, { autoAlpha: 1, y: -30 });
      S.to(nameEl, f - 5, f, { y: 0 }, "power2.in");
      return P;
    };
    /** tap(f): one press, the plate flashing paper (lit) and back */
    P.tap = (f) => {
      S.to(bg, f - 3, f, { scale: 0.94, backgroundColor: C.paper }, "power2.out");
      S.to(bg, f, f + 6, { scale: 1 }, "power2.inOut");
      S.to(bg, f + 4, f + 12, { backgroundColor: base }, "none");
      return P;
    };
    P.amber = (f) => { S.set(edge, f - 2, { autoAlpha: 1, scale: 1.06 }); S.to(edge, f - 2, f, { scale: 1 }, "power2.out"); S.to(bg, f - 3, f, { backgroundColor: (base = C.teal) }, "none"); return P; };
    P.grey = (f) => { S.set(edge, f, { autoAlpha: 0 }); S.to(bg, f - 3, f, { backgroundColor: (base = C.grey) }, "none"); return P; };
    P.plain = (f) => { S.set(edge, f, { autoAlpha: 0 }); S.to(bg, f - 3, f, { backgroundColor: (base = C.teal) }, "none"); return P; };
    P.tint = (f, back) => { S.to(bg, f - 2, f, { backgroundColor: C.tint }, "none"); S.to(bg, back - 4, back, { backgroundColor: base }, "none"); return P; };
    return P;
  }

  /* S.gatePlate({n: 1, name: "拍到", x, y, size: 68, numSize: 84, state: "full" | "numbers" | "hollow", hidden, z}) — one
     of the funnel's plates on its own on the desk (an early film S07 b14 brings plate 1 back with its chips; S12 b2 sets it
     beside the monitor). (x, y) = top-left. Handle (in/out as any) + firm(f), name(f), tap(f), amber(f), grey(f),
     plain(f) and hang(text, f, {how: "left", size: 44, side: "left" | "right"}) — a chip hung off the plate (stacked
     down its side; returns the S.chip handle: light(f), out(f, how)) · unhang(f, how). .w .h */
  D.def("gatePlate", function (S, o) {
    const p = plateEl(S, S.parent(o), Object.assign({}, o, { cx: 0, y: o.y, z: o.z || 24 }));
    p.el.style.left = D.px(o.x);
    const H = Object.assign(D.handle(S, p.el, { x: o.x, y: o.y, w: p.w, h: p.h }, { hidden: o.hidden }), { w: p.w, h: p.h, plate: p });
    ["firm", "name", "tap", "amber", "grey", "plain"].forEach((k) => (H[k] = (f) => { p[k](f); return H; }));
    const hung = [];
    H.hang = (text, f, oo) => {
      oo = oo || {};
      const sz = oo.size || 44, cw = Math.round(D.tw(text, sz, "black") + sz * 1.1), ch = Math.round(sz * 1.6);
      const y = o.y + hung.length * (ch + 8), x = oo.side === "right" ? o.x + p.w + 16 : o.x - 16 - cw;
      const c = D.chip(S, { text, x, y, size: sz, parent: S.parent(o), z: (o.z || 24) + 1, hidden: true });
      c.in(f, oo.how || "left");
      hung.push(c);
      return c;
    };
    H.unhang = (f, how) => { hung.forEach((c) => c.out(f, how || "left")); hung.length = 0; return H; };
    return H;
  });

  /* S.searchBox({x, y, w: 290, h: 112, hidden, z}) — the search box at the foot of the left exit: a paper search field
     with a magnifier and an empty line (no words: the label beside it says what it is). grey(f) — it greys out
     (an early film S11 b3, 搜尋不走這裡) · plain(f). */
  function searchEl(S, parent, o) {
    const w = o.w || 290, h = o.h || G.BH;
    const el = D.mk("div", "dk-abs", parent, { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 7 });
    const body = D.mk("div", "dk-paper", el, { left: 0, top: 0, width: w, height: h, borderRadius: Math.round(h / 2) + "px", boxShadow: SH(8, 10) });
    const r = Math.round(h * 0.2), cx = Math.round(h * 0.45), cy = Math.round(h / 2) - 6;
    const ic = D.svgBox(body, 0, 0, w, h, 2);
    const glass = D.sv("g", { style: `fill:none;stroke:${C.ink};stroke-width:8;stroke-linecap:round` }, ic.svg);
    D.sv("circle", { cx, cy, r }, glass);
    D.sv("path", { d: `M ${cx + r * 0.72} ${cy + r * 0.72} L ${cx + r * 1.6} ${cy + r * 1.6}` }, glass);
    const line = D.mk("i", "dk-abs", body, { left: cx + r * 2.2, top: h / 2 - 6, width: w - cx - r * 2.2 - h * 0.4, height: 0, borderTop: `5px dashed ${C.mute}` });
    return {
      el, w, h,
      grey: (f) => { S.to(body, f - 3, f, { backgroundColor: C.grey }, "none"); S.to([glass, line], f - 3, f, { opacity: 0.45 }, "none"); },
      plain: (f) => { S.to(body, f - 3, f, { backgroundColor: C.paper }, "none"); S.to([glass, line], f - 3, f, { opacity: 1 }, "none"); },
    };
  }
  D.def("searchBox", function (S, o) {
    const s = searchEl(S, S.parent(o), Object.assign({ z: 22 }, o));
    const H = Object.assign(D.handle(S, s.el, { x: o.x, y: o.y, w: s.w, h: s.h }, { hidden: o.hidden }), { w: s.w, h: s.h });
    H.grey = (f) => { s.grey(f); return H; };
    H.plain = (f) => { s.plain(f); return H; };
    return H;
  });

  // ------------------------------------------------------------------ the funnel
  /* S.funnel({x, y, scale: 1, view: "full" | "exit", state: "full" | "numbers" | "hollow", names, labels, search,
     mouth: "現場", model: "會看畫面的模型｜又慢又貴", tray: false, trayText: "交給模型的", tag: false, tagText, amber,
     names: {1: "拍到", …}, labelText: {1: "現場 → 錄影", …}, hidden, z}) — the sorting chute, flat metal screwed to
     the mat, seen from above. (x, y) = the top-left of its 1000 × 780 box at `scale` (view "exit": the top-left of the
     strip it keeps, STRIP 1120 × 500 funnel px: the right exit from the split, plate 4, the model box, the tray, the
     tag; an early film S11's first frame).
       state "hollow" — one chute, mouth to the model box, three dashed gates (plates 1, 2, 4), no numbers, no left
         exit (an early film S04 b11 – S05's first frame); "numbers" — split, four plates with numbers only; "full" (default).
       names / labels / search — override what shows from frame 0 (labels: true or [1, 3]); tray / tag: true shows them
         from frame 0; amber: k — plate k has the amber edge from frame 0 (the others grey).
     Methods (all return the funnel):
       split(f) — the left exit is laid from the chute under plate 2 (10 frames), never from the 事件 slip
       firm(f0, step: 6, order: [1, 2, 4, 3]) — the dashed gates firm up into numbered plates, set down in turn (plate
         order[i] complete on f0 + i·step); plate 3 arrives on the left exit
       name(k, f) — plate k widens and its name is set down · label(k, f) — its in → out label prints beside it
       search(f) — the search box is set down at the foot of the left exit · searchGrey(f) · searchPlain(f)
       mouth(text, f) — the mouth's tape changes (2,592,000 張／天 → 現場) · model(text, f) — the model plate changes
       modelLight(f) — the model box lights (its panel and plate) · modelDim(f)
       tap(k, f) — plate k presses once, flashing paper · tapAll(f0, step) — 1, 2, 3, 4 in turn
       amber(k, f, {grey: true}) — plate k gets the amber edge and the others grey · plain(f)
       exit("left" | "right", f) — that exit lights: a paper line runs down it (8 frames) · exitOff(side, f)
       read(f0, f1, {exit: "right"}) — a read head runs down the chute from the mouth to the box; plates tint as it
         passes under them
       stream(f0, f1, {seed, gap: 3, speed: 26, pass: [0.6, 0.5, 0.4], exits}) — frames run down the chute and thin
         at each gate (a frame that does not pass stops at the gate and slides off the chute); frames enter the mouth
         from f0 to f1, one every `gap` frames; the last is through about 35 frames after f1 (exits: "both" once split)
       pass(spec, f0, f1, {gate: 4, to: "tray" | "box" | "search"}) — a print (spec {src, id}) or a hollow outline
         ({hollow: true}) drops onto the chute above the gate, runs through it (under the plate) and lands on f1;
         "tray" lands it in the tray's next place. Returns {el}
       stop(spec, f0, f1, {gate, aside, side: "left", dist}) — a print runs down and stops against gate `gate` on f1
         (the plate jolts); on frame `aside` it has been set aside off the chute, greyed. Returns {el}
       queue(specs, f0, {gate: 4, step: 4}) — prints or outlines lying on the chute above a gate, dropped in turn
         (an early film S11 b1). Returns their handles
       tray(f, how: "right") — the tray (label 交給模型的) arrives beside the model box · trayAdd(spec, f) — a print
         drops straight into the tray · trayTo(f0, f1, {x, y}) — the tray slides along the desk to world (x, y) (its
         top-left) · trayLift(f, dist: 6) — what is in it lifts · trayTake(i, f0, f1, {x, y}) — item i travels to
         world (x, y) (its centre) and is gone on f1 (into a model's slot)
       tag(f, {text, size: 48, x, y}) — the general tag is taped on the right exit
       hang(k, text, f, {size: 44, how: "left", y}) — a chip hung off plate k's left side, stacked down it (plate 1's
         column starts at the funnel's top edge; returns the S.chip handle: light(f)) · unhang(k, f, how)
       strip(f0, f1, {x, y, scale: 0.88}) — the funnel shrinks to the strip that still shows plate 4, the model box,
         the tray and the tag (what is above and left of it goes, 8 frames), the strip's top-left at world (x, y)
       move(f0, f1, {x, y, scale}) — the whole funnel slides (its box's top-left to world x, y)
       in / out / show / hide — as any handle (the whole funnel)
     Parts and positions (world px, from the calls made so far): .plates[k] (plate parts), plateBox(k), boxOf("model" |
     "search" | "tray" | "mouth" | "strip" | "all"), toWorld(x, y) (funnel px → world), .scale */
  D.def("funnel", function (S, o) {
    o = o || {};
    const view = o.view || "full", state = o.state || "full", s0 = o.scale || (view === "exit" ? 0.88 : 1);
    const st = { bx: 0, by: 0, s: s0, stripped: view === "exit" };
    if (view === "exit") { st.bx = -STRIP.x * s0; st.by = -STRIP.y * s0; }
    const wrap = D.mk("div", "dk-abs", S.parent(o), { left: 0, top: 0, width: 0, height: 0, zIndex: o.z || 16 });
    D.allow(wrap, "allow-overflow");
    const body = D.mk("div", "dk-abs", wrap, { left: o.x, top: o.y, width: G.W, height: G.H });
    S.init(body, { transformOrigin: "0 0", x: st.bx, y: st.by, scale: st.s });
    const toW = (x, y) => ({ x: o.x + st.bx + x * st.s, y: o.y + st.by + y * st.s });
    const toWB = (b) => { const p = toW(b.x, b.y); return { x: p.x, y: p.y, w: b.w * st.s, h: b.h * st.s }; };
    const upper = [];   // everything the strip leaves behind

    // the local handle: edge entrances from the frame edge, in funnel px (the body is scaled)
    const localize = (H, lb) => {
      const base = { in: H.in, out: H.out };
      const off = (how, dist) => {
        const w = toWB(lb), d = dist || 0;
        if (how === "left") return { x: -(w.x + w.w + 90 + d) / st.s };
        if (how === "right") return { x: (1920 - w.x + 90 + d) / st.s };
        if (how === "top") return { y: -(w.y + w.h + 90 + d) / st.s };
        if (how === "bottom") return { y: (1080 - w.y + 90 + d) / st.s };
        return null;
      };
      H.in = (f, how, oo) => {
        oo = oo || {};
        const e = off(how, oo.dist);
        if (!e) return base.in(f, how, oo);
        const n = oo.dur || 9;
        base.in(f, "cut"); S.set(H.el, f - n, Object.assign({ autoAlpha: 1 }, e)); S.to(H.el, f - n, f, { x: 0, y: 0 }, "power3.out");
        return H;
      };
      H.out = (f, how, oo) => {
        oo = oo || {};
        const e = off(how, oo.dist);
        if (!e) return base.out(f, how, oo);
        S.to(H.el, f - (oo.dur || 7), f, e, "power2.in"); base.out(f, "cut");   // = autoAlpha 0 on f, and the handle knows it left
        return H;
      };
      return H;
    };

    // ---- the chute: one svg, every part drawn in layers (ink edge, teal rails, dark floor, groove), so the split
    // joins cleanly; the parts are trunk (with the mouth), left and right
    const pts = {
      trunk: [[G.TX, 100], [G.TX, G.JY]],   // its round cap stays under the mouth
      left: [[G.TX, G.JY], [G.LX, G.SY], [G.LX, G.BOX + 30]],
      right: [[G.TX, G.JY], [G.RX, G.SY], [G.RX, G.BOX + 30]],
    };
    const sv = D.svgBox(body, 0, 0, G.W, G.H, 2);
    D.allow(sv.box, "allow-overflow");
    // layers: ink edge, teal rails, dark floor, dashed groove; the left exit's first three can be drawn on (split)
    const LAYERS = [[G.CW + 6, C.ink], [G.CW, C.teal], [G.CW - 30, DARK], [5, C.tealDk, "stroke-dasharray:22 16;"]];
    const parts = { trunk: [], left: [], right: [] };
    LAYERS.forEach(([w, col, extra]) => ["trunk", "left", "right"].forEach((k) => {
      const drawn = k === "left" && !extra, a = { d: path(pts[k]) };
      if (drawn) a.pathLength = 1;
      a.style = `fill:none;stroke:${col};stroke-width:${w};stroke-linecap:round;stroke-linejoin:round;${extra || ""}${drawn ? "stroke-dasharray:1 1.2;stroke-dashoffset:0;" : ""}`;
      parts[k].push(D.sv("path", a, sv.svg));
    }));
    // the mouth: a wide hopper over the trunk's top
    const mw = 440, mt = 76;
    const hop = [[G.TX - mw / 2, 0], [G.TX + mw / 2, 0], [G.TX + G.CW / 2, mt], [G.TX - G.CW / 2, mt]];
    const mouthG = D.sv("g", {}, sv.svg);
    D.sv("path", { d: path(hop) + " Z", style: `fill:${C.teal};stroke:${C.ink};stroke-width:3;stroke-linejoin:round` }, mouthG);
    D.sv("path", { d: path([[G.TX - mw / 2 + 22, 10], [G.TX + mw / 2 - 22, 10], [G.TX + G.CW / 2 - 15, mt + 2], [G.TX - G.CW / 2 + 15, mt + 2]]) + " Z", style: `fill:${DARK}` }, mouthG);
    // the exits' light lines (paper, drawn down the groove)
    const lit = {};
    ["left", "right"].forEach((k) => {
      lit[k] = D.sv("path", { d: path(pts[k].slice(0, 2).concat([[pts[k][2][0], G.BOX - 4]])), pathLength: 1, style: `fill:none;stroke:${C.paper};stroke-width:12;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1.2;stroke-dashoffset:1` }, sv.svg);
      S.init(lit[k], { autoAlpha: 0 });
    });
    upper.push(...parts.trunk, ...parts.left, mouthG, lit.left);
    if (state === "hollow") parts.left.forEach((p) => S.init(p, { autoAlpha: 0 }));

    // ---- the mouth's tape
    const mouthTape = (text, hidden) => {
      const face = /[0-9]/.test(text) ? "mono" : "black", sz = 44;
      const T = D.tape(S, { text, size: sz, face, parent: body, x: 0, y: 0, z: 12, hidden });
      T.el.style.left = D.px(Math.round(G.TX - T.w / 2)); T.el.style.top = D.px(Math.round(mt / 2 - T.h / 2));
      T.box = { x: Math.round(G.TX - T.w / 2), y: Math.round(mt / 2 - T.h / 2), w: T.w, h: T.h };
      upper.push(T.el);
      return localize(T, T.box);
    };
    let mouthH = mouthTape(o.mouth == null ? "現場" : o.mouth, false);

    // ---- plates
    const nm = Object.assign({}, NAMES, o.names && typeof o.names === "object" ? o.names : {});
    const pState = (k) => (state === "hollow" ? (k === 3 ? "numbers" : "hollow") : state === "numbers" ? "numbers" : o.names === false ? "numbers" : "full");
    const plates = {};
    [1, 2, 3, 4].forEach((k) => {
      plates[k] = plateEl(S, body, { n: k, name: nm[k], cx: G.PX[k], y: G.P[k] - G.PH / 2, h: G.PH, state: pState(k), z: 10 });
      if (k !== 4) upper.push(plates[k].el);
    });
    if (state === "hollow") S.init(plates[3].el, { autoAlpha: 0 });

    // ---- the boxes at the foot
    const sb = searchEl(S, body, { x: G.LX - 145, y: G.BOX, w: 290, h: G.BH, z: 7 });
    upper.push(sb.el);
    const showSearch = o.search != null ? o.search : state === "full";
    if (!showSearch) S.init(sb.el, { autoAlpha: 0 });
    const searchH = localize(D.handle(S, sb.el, { x: G.LX - 145, y: G.BOX, w: 290, h: G.BH }), { x: G.LX - 145, y: G.BOX, w: 290, h: G.BH });
    const mbw = 660, mbx = G.RX - mbw / 2;
    const mb = D.mk("div", "dk-metal dark", body, { left: mbx, top: G.BOX, width: mbw, height: G.BH, zIndex: 7 });
    const panel = D.mk("i", "dk-abs", mb, { left: 12, top: 12, width: mbw - 30, height: G.BH - 30, border: `3px solid ${C.ink}`, borderRadius: "8px", background: FLOOR });
    [[22, 22], [mbw - 42, 22], [22, G.BH - 42], [mbw - 42, G.BH - 42]].forEach(([x, y]) => D.mk("i", "dk-screw", mb, { left: x, top: y, width: 14, height: 14 }));
    const mplate = (t) => {
      const sz = 46, pw = Math.round(D.tw(t, sz, "black") + sz * 1.1), ph = Math.round(sz * 1.6);
      return D.mk("div", "dk-plate dk-black", mb, { left: (mbw - pw) / 2 - 2, top: (G.BH - ph) / 2 - 2, width: pw, height: ph, fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", zIndex: 2 }, D.esc(t));
    };
    let mp = mplate(o.model == null ? MODEL : o.model);

    // ---- in → out labels
    const lt = Object.assign({}, LABELS, o.labelText || {});
    const labels = {};
    const showLab = (k) => o.labels === true || (Array.isArray(o.labels) && o.labels.includes(k));
    [1, 2, 3, 4].forEach((k) => {
      const T = D.tape(S, { text: lt[k], size: 46, face: "bold", parent: body, x: 0, y: 0, z: 14, hidden: !showLab(k) });
      const p = plates[k], x = k <= 2 ? Math.round(p.cx + p.w / 2 + 24) : Math.round(G.PX[k] - T.w / 2), y = k <= 2 ? Math.round(G.P[k] - T.h / 2) : G.LY - Math.round(T.h / 2);
      T.el.style.left = D.px(x); T.el.style.top = D.px(y); T.box = { x, y, w: T.w, h: T.h };
      labels[k] = localize(T, T.box);
      if (k !== 4) upper.push(T.el);
    });

    // ---- the tray
    const slots = o.traySlots || 3, tw = 48 + IW + (slots - 1) * TRAY.step;
    const tT = D.tape(S, { text: o.trayText || TRAYTEXT, size: 52, face: "black", parent: body, x: 0, y: 0, z: 2 });
    const th = tT.h + 10 + IH + 18;
    const trayEl = D.mk("div", "dk-abs", body, { left: TRAY.x, top: TRAY.y, width: tw, height: th, zIndex: 12 });
    const trayBody = D.mk("div", "dk-metal", trayEl, { left: 0, top: Math.round(tT.h / 2), width: tw, height: th - Math.round(tT.h / 2), background: C.teal });
    D.mk("i", "dk-abs", trayBody, { left: 12, top: 12, width: tw - 30, height: th - Math.round(tT.h / 2) - 30, background: DARK, border: `3px solid ${C.ink}`, borderRadius: "8px" });
    trayEl.appendChild(tT.el);
    tT.el.style.left = D.px(20); tT.el.style.top = D.px(0); tT.el.style.zIndex = 5;
    const trayBox = { x: TRAY.x, y: TRAY.y, w: tw, h: th };
    const trayH = localize(D.handle(S, trayEl, trayBox, { hidden: !o.tray }), trayBox);
    const trayOff = { x: 0, y: 0 }, trayItems = [];
    const slotXY = (i) => ({ x: 24 + i * TRAY.step, y: tT.h + 10 });

    // ---- items: a print (S.print, 110 px picture, id 40 px) or a hollow outline, IW × IH
    const mkItem = (spec, parent, x, y, z) => {
      if (spec && spec.hollow) {
        const el = D.mk("div", "dk-abs", parent, { left: x, top: y, width: IW, height: IH, border: `4px dashed ${C.paper}`, borderRadius: "4px", zIndex: z });
        return { el, idEl: null };
      }
      const P = D.print(S, { parent, src: spec.src, id: spec.id, px: spec.px, x, y, w: IP, label: false, idSize: IDS, z });
      return { el: P.el, idEl: P.idEl, print: P };
    };
    // the rectangles an id must not sit under (plates, labels, boxes)
    const covers = () => [1, 2, 3, 4].map((k) => ({ x: plates[k].cx - plates[k].w / 2, y: plates[k].y, w: plates[k].w, h: plates[k].h }))
      .concat([3, 4].map((k) => labels[k].box), [{ x: mbx, y: G.BOX, w: mbw, h: G.BH }, { x: G.LX - 145, y: G.BOX, w: 290, h: G.BH }]);
    // drives one travelling item, frame by frame (a pure function of f): it drops onto the route's start (5 frames
    // before f0), runs along it to f1 (ease), then rests where after(f) says (or is gone on f1 without `after`). Its id
    // shows only while it rests and is not under a plate, a label or a box (the check reads hidden text as an error).
    const drive = (it, route, f0, f1, ease, after) => {
      const E = gsap.parseEase(ease || "power1.in"), cv = covers();
      S.each((f) => {
        const vis = f >= f0 - 5 && (after ? true : f < f1);
        it.el.style.visibility = vis ? "visible" : "hidden";
        if (!vis) return;
        let x, y, dy = 0, z = 6;
        if (f < f0) { const p = route.at(0); x = p.x; y = p.y; dy = -36 * Math.min(1, (f0 - f) / 5); }
        else if (f <= f1) { const p = route.at(route.len * E(D.clamp((f - f0) / Math.max(1, f1 - f0), 0, 1))); x = p.x; y = p.y; }
        else { const r = after(f); x = r.x; y = r.y; z = r.z || z; }
        if (it.raise != null && f <= f1 && y > it.raise) z = 11;
        it.el.style.zIndex = z;
        it.el.style.transform = `translate(${(x - IW / 2).toFixed(1)}px, ${(y - IH / 2 + dy).toFixed(1)}px)`;
        if (it.grey) it.grey.style.opacity = (it.greyAt ? D.clamp((f - it.greyAt[0]) / (it.greyAt[1] - it.greyAt[0]), 0, 1) * 0.55 : 0).toFixed(3);
        if (it.idEl) {
          const ib = { x: x - IW / 2 + 17, y: y - IH / 2 + IH - IDS - 16 + dy, w: 70, h: IDS + 4 };
          // moving, an id is not read (the check flags a word on screen for 0.2 s): it shows once the print rests
          it.idEl.style.visibility = after && f > f1 && !cv.some((c) => hit(ib, c)) ? "inherit" : "hidden";
        }
      });
    };
    // the first part of a route, up to arc length d
    const sub = (r, d) => {
      const out = [r.pts[0]];
      let acc = 0;
      for (let i = 1; i < r.pts.length; i++) {
        const a = r.pts[i - 1], b = r.pts[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (acc + l >= d) { const p = r.at(d); out.push([p.x, p.y]); break; }
        out.push(b); acc += l;
      }
      return poly(out);
    };

    const F = Object.assign(D.handle(S, wrap, toWB({ x: 0, y: 0, w: G.W, h: G.H }), { hidden: o.hidden }), { plates, body, scale: st.s, labels, trayH, mouthH, searchH, trayItems });
    if (view === "exit") F.box = toWB(STRIP);
    const baseIn = F.in;
    F.in = (f, how, oo) => {
      if (how === "oversize") { const b = F.box; S.init(wrap, { transformOrigin: `${(b.x + b.w / 2).toFixed(1)}px ${(b.y + b.h / 2).toFixed(1)}px` }); }
      return baseIn(f, how, oo);
    };
    if (view === "exit") upper.forEach((e) => S.init(e, { autoAlpha: 0 }));

    F.toWorld = (x, y) => toW(x, y);
    F.plateBox = (k) => { const p = plates[k]; return toWB({ x: p.cx - p.w / 2, y: p.y, w: p.w, h: p.h }); };
    F.boxOf = (what) => {
      if (what === "model") return toWB({ x: mbx, y: G.BOX, w: mbw, h: G.BH });
      if (what === "search") return toWB({ x: G.LX - 145, y: G.BOX, w: 290, h: G.BH });
      if (what === "tray") return toWB({ x: TRAY.x + trayOff.x, y: TRAY.y + trayOff.y, w: tw, h: th });
      if (what === "mouth") return toWB({ x: G.TX - mw / 2, y: 0, w: mw, h: mt });
      if (what === "strip") return toWB(STRIP);
      return toWB({ x: 0, y: 0, w: G.W, h: G.H });
    };

    // ---- the gates
    F.split = (f) => {
      parts.left.forEach((p, i) => {
        if (i === 3) { S.set(p, f, { autoAlpha: 1 }); return; }
        S.set(p, f - 10, { autoAlpha: 1, strokeDashoffset: 1 });
        S.to(p, f - 10, f, { strokeDashoffset: 0 }, "power2.out");
      });
      return F;
    };
    F.firm = (f0, step, order) => {
      step = step == null ? 6 : step;
      (order || [1, 2, 4, 3]).forEach((k, i) => {
        const f = f0 + i * step;
        if (k === 3 && state === "hollow") { S.set(plates[3].el, f - 8, { autoAlpha: 1 }); S.set(plates[3].bg, f - 8, { scale: 1.14 }); S.to(plates[3].bg, f - 8, f - 2, { scale: 0.985 }, "power2.in"); S.to(plates[3].bg, f - 2, f, { scale: 1 }, "power2.out"); }
        else plates[k].firm(f);
      });
      return F;
    };
    F.name = (k, f) => { plates[k].name(f); return F; };
    F.label = (k, f) => { labels[k].in(f, "print"); return F; };
    F.search = (f) => { searchH.in(f, "oversize"); return F; };
    F.searchGrey = (f) => { sb.grey(f); return F; };
    F.searchPlain = (f) => { sb.plain(f); return F; };
    F.mouth = (text, f) => { const old = mouthH; mouthH = mouthTape(text, true); old.out(f - 4, "lift", { dur: 4, dist: 30 }); mouthH.in(f, "print", { dur: 6 }); F.mouthH = mouthH; return F; };
    F.model = (text, f) => {
      const np = mplate(text);
      S.init(np, { autoAlpha: 0 });
      S.set(mp, f - 6, { autoAlpha: 0 });
      S.set(np, f - 6, { autoAlpha: 1, scale: 1.14 });
      S.to(np, f - 6, f, { scale: 1 }, "power3.out");
      mp = np;
      return F;
    };
    F.modelLight = (f) => { S.to(panel, f - 4, f, { backgroundColor: C.tealDk }, "none"); S.to(mp, f - 4, f, { backgroundColor: C.paper }, "none"); S.to(mb, f - 3, f, { scale: 1.03 }, "power2.out"); S.to(mb, f, f + 6, { scale: 1 }, "power2.inOut"); return F; };
    F.modelDim = (f) => { S.to(panel, f - 4, f, { backgroundColor: FLOOR }, "none"); S.to(mp, f - 4, f, { backgroundColor: C.metal }, "none"); return F; };
    F.tap = (k, f) => { plates[k].tap(f); return F; };
    F.tapAll = (f0, step) => { [1, 2, 3, 4].forEach((k, i) => plates[k].tap(f0 + i * (step || 8))); return F; };
    F.amber = (k, f, oo) => {
      const grey = !oo || oo.grey !== false;
      [1, 2, 3, 4].forEach((j) => (j === k ? plates[j].amber(f) : grey ? plates[j].grey(f) : plates[j].plain(f)));
      return F;
    };
    F.plain = (f) => { [1, 2, 3, 4].forEach((j) => plates[j].plain(f)); return F; };
    F.exit = (side, f) => { S.set(lit[side], f - 8, { autoAlpha: 1 }); S.to(lit[side], f - 8, f, { strokeDashoffset: 0 }, "power2.out"); return F; };
    F.exitOff = (side, f) => { S.to(lit[side], f - 5, f, { strokeDashoffset: -1.1 }, "power2.in"); return F; };

    // ---- the read head: under the plates, so each plate tints as it passes under it
    F.read = (f0, f1, oo) => {
      oo = oo || {};
      const side = oo.exit === "left" ? "left" : "right", r = poly([[G.TX, 30]].concat(pts[side].slice(0, 2), [[pts[side][2][0], G.BOX - 10]]));
      const hs = 64, head = D.mk("div", "dk-abs", body, { left: 0, top: 0, width: hs, height: hs, zIndex: 9 },
        `<svg width="${hs}" height="${hs}" viewBox="0 0 46 46" style="overflow:visible;display:block"><circle cx="23" cy="19" r="19" fill="${C.teal}" stroke="${C.ink}" stroke-width="4"/><circle cx="23" cy="19" r="6" fill="${C.ink}"/><path d="M 13 34 L 23 46 L 33 34 Z" fill="${C.ink}"/></svg>`);
      S.each((f) => {
        const vis = f >= f0 - 3 && f <= f1 + 3;
        head.style.visibility = vis ? "visible" : "hidden";
        if (!vis) return;
        const p = r.at(r.len * D.clamp((f - f0) / Math.max(1, f1 - f0), 0, 1));
        head.style.transform = `translate(${(p.x - hs / 2).toFixed(1)}px, ${(p.y - hs / 2).toFixed(1)}px)`;
      });
      S.init(head, { visibility: "hidden" });
      [1, 2, side === "left" ? 3 : 4].forEach((k) => {
        const fk = Math.round(f0 + ((r.dAtY(G.P[k]) / r.len) * (f1 - f0)));
        plates[k].tint(fk, fk + 12);
      });
      upper.push(head);
      return F;
    };

    // ---- the stream: frames running down the chute, thinning at each gate (procedural, a pure function of f)
    F.stream = (f0, f1, oo) => {
      oo = oo || {};
      const rnd = D.rng(oo.seed == null ? 7 : oo.seed), gap = oo.gap || 3, sp = oo.speed || 26, pass = oo.pass || [0.6, 0.5, 0.4];
      const both = oo.exits ? oo.exits === "both" : state !== "hollow";
      const rR = poly([[G.TX, 20]].concat(pts.right.slice(0, 2), [[G.RX, G.BOX + 10]])), rL = poly([[G.TX, 20]].concat(pts.left.slice(0, 2), [[G.LX, G.BOX + 10]]));
      const cw = 64, ch = 40, n = Math.max(1, Math.floor((f1 - f0) / gap) + 1), cells = [];
      for (let i = 0; i < n; i++) {
        const route = both && rnd() < 0.5 ? rL : rR, gates = [1, 2, route === rL ? 3 : 4];
        let stopD = null;
        for (let g = 0; g < 3 && stopD == null; g++) if (rnd() > pass[g]) stopD = route.dAtY(G.P[gates[g]] - G.PH / 2 - ch / 2 - 4);
        const el = D.mk("i", "dk-abs", body, { left: -cw / 2, top: -ch / 2, width: cw, height: ch, background: C.screen, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(3, 4), zIndex: 5 });
        D.mk("i", "dk-abs", el, { left: 8, top: 8, width: cw - 22, height: ch - 22, background: C.tealDk });
        cells.push({ el, born: f0 + i * gap, route, stopD, side: rnd() < 0.5 ? -1 : 1 });
      }
      S.each((f) => {
        for (const c of cells) {
          const t = f - c.born;
          let vis = t >= 0, x = 0, y = 0, op = 1;
          if (vis) {
            const d = t * sp;
            if (c.stopD != null && d >= c.stopD) {
              const dt = t - c.stopD / sp, p = c.route.at(c.stopD);
              x = p.x + c.side * dt * 9; y = p.y; op = 1 - dt / 8;
              if (op <= 0) vis = false;
            } else if (d >= c.route.len) vis = false;
            else { const p = c.route.at(d); x = p.x; y = p.y; }
          }
          c.el.style.visibility = vis ? "visible" : "hidden";
          if (vis) { c.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; c.el.style.opacity = op.toFixed(3); }
        }
      });
      cells.forEach((c) => S.init(c.el, { visibility: "hidden" }));
      return F;
    };

    // ---- prints through the gates
    const startPts = (gate, from) => {
      if (gate <= 2 || from === "mouth" || (from == null && !st.stripped)) return [[G.TX, 20]];
      return [[G.TX + 20, G.JY]];
    };
    F.pass = (spec, f0, f1, oo) => {
      oo = oo || {};
      const gate = oo.gate || 4, to = oo.to || "box", side = gate === 3 || to === "search" ? "left" : "right";
      const bx = side === "left" ? G.LX : G.RX, below = G.P[side === "left" ? 3 : 4] + G.PH / 2 + IH / 2 + 8;
      let route = startPts(gate, oo.from);
      if (route[0][1] < G.JY) route.push([G.TX, G.JY]);
      route.push(pts[side][1], [bx, below]);
      let land = null;
      if (to === "tray") {
        const i = trayItems.length, sl = slotXY(i), tx = TRAY.x + trayOff.x + sl.x + IW / 2, ty = TRAY.y + trayOff.y + sl.y + IH / 2;
        route = route.concat([[bx + 160, below - 40], [tx, ty]]);
        land = mkItem(spec, trayEl, sl.x, sl.y, 3 + i);
        S.init(land.el, { autoAlpha: 0 });
        S.set(land.el, f1, { autoAlpha: 1 });
        trayItems.push(land);
      } else route = route.concat([[bx, G.BOX + 60]]);
      const it = mkItem(spec, body, 0, 0, 6);
      it.raise = to === "tray" ? below - 10 : null;
      S.init(it.el, { visibility: "hidden" });
      drive(it, poly(route), f0, f1, "power1.in");
      return land || it;
    };
    F.stop = (spec, f0, f1, oo) => {
      oo = oo || {};
      const gate = oo.gate || 4, side = gate === 3 ? "left" : "right";
      const route = startPts(gate, oo.from);
      if (gate >= 3) { if (route[0][1] < G.JY) route.push([G.TX, G.JY]); route.push(pts[side][1], [pts[side][2][0], G.BOX]); }
      else route.push([G.TX, G.JY]);
      const r = poly(route), rs = sub(r, r.dAtY(G.P[gate] - G.PH / 2 - IH / 2 - 4));
      // off the chute: the exits run on a slant, so a print set aside from gate 3 or 4 moves further
      const it = mkItem(spec, body, 0, 0, 6), p = rs.at(rs.len), sd = oo.side === "right" ? 1 : -1, dist = oo.dist || (gate >= 3 ? 300 : G.CW / 2 + IW / 2 + 24);
      if (!spec.hollow) { it.grey = D.mk("i", "dk-abs", it.el, { left: -3, top: -3, width: IW, height: IH, background: C.grey, borderRadius: "4px", zIndex: 9 }); it.grey.style.opacity = 0; }
      const fa = oo.aside == null ? null : oo.aside;
      if (fa != null) it.greyAt = [fa - 8, fa];
      S.init(it.el, { visibility: "hidden" });
      drive(it, rs, f0, f1, "power1.in", (f) => {
        if (fa == null || f < fa - 8) return { x: p.x, y: p.y };
        const u = gsap.parseEase("power2.inOut")(D.clamp((f - (fa - 8)) / 8, 0, 1));
        return { x: p.x + sd * dist * u, y: p.y - 14 * Math.sin(Math.PI * u), z: 11 };
      });
      plates[gate].tap(f1 + 2);
      return it;
    };
    F.queue = (specs, f0, oo) => {
      oo = oo || {};
      const gate = oo.gate || 4, side = gate === 3 ? "left" : "right", r = poly(gate >= 3 ? pts[side].slice(0, 2).concat([[pts[side][2][0], G.BOX]]) : pts.trunk);
      const d0 = r.dAtY(G.P[gate] - G.PH / 2 - IH / 2 - 4), step = oo.step || 4;
      return specs.map((sp, i) => {
        const p = r.at(d0 - i * (oo.gap || 56)), it = mkItem(sp, body, Math.round(p.x - IW / 2), Math.round(p.y - IH / 2), 6 - i);
        const H = localize(D.handle(S, it.el, { x: p.x - IW / 2, y: p.y - IH / 2, w: IW, h: IH }, { hidden: true }), { x: p.x - IW / 2, y: p.y - IH / 2, w: IW, h: IH });
        H.in(f0 + i * step, "drop");
        return H;
      });
    };

    // ---- the tray
    F.tray = (f, how) => { trayH.in(f, how || "right"); return F; };
    F.trayAdd = (spec, f) => {
      const i = trayItems.length, sl = slotXY(i), it = mkItem(spec, trayEl, sl.x, sl.y, 3 + i);
      D.handle(S, it.el, { x: sl.x, y: sl.y, w: IW, h: IH }, { hidden: true }).in(f, "drop");
      trayItems.push(it);
      return it;
    };
    F.trayTo = (f0, f1, w) => {
      const now = toW(TRAY.x + trayOff.x, TRAY.y + trayOff.y);
      trayOff.x += (w.x - now.x) / st.s; trayOff.y += (w.y - now.y) / st.s;
      S.to(trayEl, f0, f1, { x: trayOff.x, y: trayOff.y }, "power2.inOut");
      return F;
    };
    F.trayLift = (f, dist) => { S.to(trayItems.map((t) => t.el), f - 4, f, { y: -(dist || 6) }, "power2.out"); return F; };
    F.trayTake = (i, f0, f1, w) => {
      const it = trayItems[i], sl = slotXY(i), now = toW(TRAY.x + trayOff.x + sl.x + IW / 2, TRAY.y + trayOff.y + sl.y + IH / 2);
      S.set(it.el, f0, { zIndex: 20 });
      if (it.idEl) S.set(it.idEl, Math.round((f0 + f1) / 2), { autoAlpha: 0 });   // going into a slot: not read
      S.to(it.el, f0, f1 - 2, { x: (w.x - now.x) / st.s, y: (w.y - now.y) / st.s, scale: 0.8 }, "power2.inOut");
      S.set(it.el, f1, { autoAlpha: 0 });
      return F;
    };

    // ---- the general tag, taped on the right exit
    let tagH = null;
    F.tag = (f, oo) => {
      oo = oo || {};
      const T = D.tape(S, { text: oo.text || o.tagText || TAG, size: oo.size || 48, face: "bold", parent: body, x: 0, y: 0, z: 16, hidden: true });
      const x = oo.x == null ? 470 : oo.x, y = oo.y == null ? Math.round((G.P[2] + G.PH / 2 + G.P[4] - G.PH / 2) / 2 - T.h / 2) : oo.y;
      T.el.style.left = D.px(x); T.el.style.top = D.px(y); T.box = { x, y, w: T.w, h: T.h };
      tagH = localize(T, T.box);
      if (f <= 0) tagH.show(0); else tagH.in(f, "drop");
      F.tagH = tagH;
      return F;
    };
    if (o.tag) F.tag(0);

    // ---- chips hung off a plate's left side
    const hung = { 1: [], 2: [], 3: [], 4: [] };
    F.hang = (k, text, f, oo) => {
      oo = oo || {};
      const p = plates[k], sz = oo.size || 44, cw = Math.round(D.tw(text, sz, "black") + sz * 1.1), ch = Math.round(sz * 1.6);
      // plate 1's column starts at the funnel's top edge, so three chips end above plate 2's row (S05 b4–b11)
      const y = (oo.y != null ? oo.y : k === 1 ? 2 : p.y) + hung[k].length * (ch + 8);
      let right = p.cx - p.w / 2 - 16;
      const others = [1, 2, 3, 4].filter((j) => j !== k).map((j) => ({ x: plates[j].cx - plates[j].w / 2, y: plates[j].y, h: plates[j].h, cx: plates[j].cx }))
        .concat([{ x: G.TX - mw / 2, y: 0, h: mt, cx: G.TX }]);
      others.forEach((q) => { if (y < q.y + q.h && y + ch > q.y && q.cx < p.cx + 1) right = Math.min(right, q.x - 16); });
      const c = D.chip(S, { text, x: right - cw, y, size: sz, parent: body, z: 15, hidden: true });
      localize(c, { x: right - cw, y, w: cw, h: ch }).in(f, oo.how || "left");
      hung[k].push(c);
      upper.push(c.el);
      return c;
    };
    F.unhang = (k, f, how) => { hung[k].forEach((c) => c.out(f, how || "left")); hung[k] = []; return F; };

    // ---- strip and move
    F.strip = (f0, f1, w) => {
      w = w || {};
      const s = w.scale || 0.88;
      upper.forEach((e) => S.to(e, f0, f0 + 8, { autoAlpha: 0 }, "power2.in"));
      st.bx = w.x - o.x - STRIP.x * s; st.by = w.y - o.y - STRIP.y * s; st.s = s; st.stripped = true;
      S.to(body, f0, f1, { x: st.bx, y: st.by, scale: s }, "power2.inOut");
      F.box = toWB(STRIP); F.scale = s;
      return F;
    };
    F.move = (f0, f1, w) => {
      const s = w.scale || st.s;
      st.bx = (w.x == null ? o.x + st.bx : w.x) - o.x; st.by = (w.y == null ? o.y + st.by : w.y) - o.y; st.s = s;
      if (st.stripped) { st.bx -= STRIP.x * s; st.by -= STRIP.y * s; }
      S.to(body, f0, f1, { x: st.bx, y: st.by, scale: s }, "power2.inOut");
      F.box = toWB(st.stripped ? STRIP : { x: 0, y: 0, w: G.W, h: G.H }); F.scale = s;
      return F;
    };
    if (o.amber) F.amber(o.amber, 0);
    return F;
  });

  // ------------------------------------------------------------------ the case card
  const VERDICTS = [
    { text: "✓（不是暗）", color: "teal", mark: "✓" }, { text: "✓", color: "teal", mark: "✓" },
    { text: "✗（存整張）", color: "red", mark: "✗" }, { text: "不是搜尋的關卡", color: "grey", mark: "—" },
  ];
  const INK = { teal: C.stampTeal, red: C.red, grey: C.mute };
  /** an icon (✓ or ✗) drawn as a path, size px, in colour col (the fonts are not trusted with ✓ ✗) */
  const icon = (sz, col, kind) => `<svg width="${sz}" height="${sz}" viewBox="0 0 100 100" style="display:block;flex:none"><path d="${kind === "✗" ? "M 20 20 L 80 80 M 80 20 L 20 80" : "M 10 55 L 40 82 L 92 18"}" style="fill:none;stroke:${col};stroke-width:16;stroke-linecap:round;stroke-linejoin:round"/></svg>`;
  /** a verdict's content: a leading ✓ / ✗ becomes an icon, the rest is text */
  const verdictHTML = (text, sz, col) => {
    const t = String(text), m = /^([✓✗])(.*)$/u.exec(t);
    const rest = m ? m[2] : t;
    return (m ? icon(Math.round(sz * 0.95), col, m[1]) : "") + (rest ? `<span style="margin-left:${m ? Math.round(sz * 0.06) : 0}px">${D.esc(rest)}</span>` : "");
  };
  const verdictW = (text, sz) => { const m = /^([✓✗])(.*)$/u.exec(String(text)); return (m ? sz * 1.01 : 0) + D.tw(m ? m[2] : text, sz, "black"); };

  /* S.caseCard({x, y, state: "large" | "small", large: {x, y}, small: {x: 40, y: 40}, print: {src, id}, rows:
     [{n: 1, name: "拍到"}, …], verdicts: [{text, color: "teal" | "red" | "grey", mark}], earned: [1, 2], amber: k,
     photoW: 360, hidden, z}) — the detective thread for picture N (an early film S05–S11): an index card with four rows `1 拍到`
     `2 挑出来` … each with a stamp box. Large (720 wide): print N at the top with one taped label 「AI 生成的測試畫面」
     across the card's top edge, the four rows (44 px) with their verdicts stamped in full. Small (420 × 300): the four
     rows only (40 px), each with its mark as it is earned (✓ ✓ ✗ —). Rows are numbered 1–4 as on screen. Default
     verdicts: 1 `✓（不是暗）` teal · 2 `✓` teal · 3 `✗（存整張）` stamp red · 4 `不是搜尋的關卡` grey. earned: rows whose
     verdict shows from frame 0 (a group that starts mid-thread); amber: the row amber from frame 0. (x, y) = the
     position of the starting state (default large: centred above the caption band; small: 40, 40).
       in(f, how) / out(f, how) — the card in its current state (large default "oversize", small default "left");
         in() brings it to its home place
       amber(k, f) — row k turns amber (the row under investigation; the row lit before goes back to paper) · plain(f)
       pulse(k, f) — row k beats once (an early film S07 b10)
       stamp(k, f, {shake}) — row k's verdict: on the large card the stamp hits its box (2 frames, leaves ink); on the
         small card its mark arrives on the same frame (a stamp while small shows only the mark)
       forward(f0, f1, {x, y}) — small → large: the card comes forward, growing out of the small card's place, to
         (x, y) (default its large home), complete on f1 · back(f0, f1) — large → small (top left again); on f1 it is
         the small card (a short settle)
     Parts: .large, .small (elements), .rowBox(k) (world box of row k in the current state), .state (at call time),
     .print (the large card's S.print) */
  D.def("caseCard", function (S, o) {
    o = o || {};
    const rows = o.rows || [1, 2, 3, 4].map((n) => ({ n, name: NAMES[n] }));
    const vs = rows.map((r, i) => Object.assign({}, VERDICTS[i] || {}, (o.verdicts || [])[i] || {}));
    const earned = new Set(o.earned || []);
    const parent = S.parent(o), z = o.z || 40;
    // large
    const LS = 44, LW = 720, pw = o.photoW || 360, LP = o.print ? Math.round((pw * 864) / 1536) + 14 + 58 + 6 : 0;
    const rowH = 74, r0 = o.print ? 40 + LP + 24 : 40, LH = r0 + rows.length * rowH + 26;
    const SS = 40, SW = 420, srowH = 64, SHh = 22 + rows.length * srowH + 22;
    const st0 = o.state || "large";
    const lh = o.large || (st0 === "large" && o.x != null ? { x: o.x, y: o.y } : { x: Math.round((1920 - LW) / 2), y: Math.max(40, Math.round((900 - LH) / 2)) });
    const sh = o.small || (st0 === "small" && o.x != null ? { x: o.x, y: o.y } : { x: 40, y: 40 });
    const L = D.mk("div", "dk-paper", parent, { left: lh.x, top: lh.y, width: LW, height: LH, zIndex: z, boxShadow: SH(10, 12) });
    const Sm = D.mk("div", "dk-paper", parent, { left: sh.x, top: sh.y, width: SW, height: SHh, zIndex: z, boxShadow: SH(8, 10) });
    [L, Sm].forEach((e, j) => D.mk("i", "dk-abs", e, { left: 0, top: j ? 14 : 20, width: (j ? SW : LW) - 6, height: 5, background: C.teal }));
    let print = null;
    if (o.print) {
      print = D.print(S, { parent: L, src: o.print.src, id: o.print.id, px: o.print.px, x: Math.round((LW - 6 - (pw + 34)) / 2), y: 40, w: pw, label: false, z: 2 });
      const T = D.tape(S, { text: LABEL(), size: 40, face: "bold", parent: L, x: 0, y: 0, z: 8 });
      T.el.style.left = D.px(LW - 3 - 26 - T.w); T.el.style.top = D.px(-3 - Math.round(T.h / 2));
    }
    const mkRows = (card, w, top, rh, sz, large) => rows.map((r, i) => {
      const y = top + i * rh, row = D.mk("div", "dk-abs", card, { left: 18, top: y, width: w - 42, height: rh - 8, borderRadius: "8px", zIndex: 3 });
      const nw = D.tw(String(r.n), sz, "mono");
      D.mk("div", "dk-txt dk-mono", row, { left: 18, top: Math.round((rh - 8 - sz) / 2), fontSize: sz, color: C.ink }, D.esc(String(r.n)));
      D.mk("div", "dk-txt dk-black", row, { left: 18 + nw + 14, top: Math.round((rh - 8 - sz) / 2) - 2, fontSize: sz, color: C.ink }, D.esc(r.name));
      const v = vs[i], col = INK[v.color] || C.ink;
      const bw = large ? 400 : 76, bh = rh - 18, bx = w - 42 - 12 - bw;
      D.mk("i", "dk-abs", row, { left: bx, top: 5, width: bw, height: bh, border: `3px dashed ${C.mute}`, borderRadius: "8px" });
      let mark;
      if (large) {
        const vw = Math.round(verdictW(v.text, sz) + sz * 0.6);
        mark = D.mk("div", "dk-abs dk-black", row, { left: bx + Math.round((bw - vw) / 2), top: 5 + 2, width: vw, height: bh - 4, fontSize: sz, lineHeight: 1, color: col, border: `4px solid ${col}`, borderRadius: "8px", background: C.paper, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", zIndex: 2 }, verdictHTML(v.text, sz, col));
        mark.style.filter = S.rough;
      } else {
        const mk = v.mark || "—", isIcon = mk === "✓" || mk === "✗";
        mark = D.mk("div", "dk-abs dk-black", row, { left: bx, top: 5, width: bw, height: bh, fontSize: sz, lineHeight: 1, color: col, display: "flex", alignItems: "center", justifyContent: "center", zIndex: 2 }, isIcon ? icon(Math.round(sz * 1.05), col, mk) : D.esc(mk));
      }
      if (!earned.has(r.n)) S.init(mark, { autoAlpha: 0 });
      return { row, mark };
    });
    const LR = mkRows(L, LW, r0, rowH, LS, true), SR = mkRows(Sm, SW, 22, srowH, SS, false);
    const lH = D.handle(S, L, { x: lh.x, y: lh.y, w: LW, h: LH }), sH = D.handle(S, Sm, { x: sh.x, y: sh.y, w: SW, h: SHh });
    let state = st0;
    if (o.hidden) { S.init(L, { autoAlpha: 0 }); S.init(Sm, { autoAlpha: 0 }); }
    else S.init(state === "large" ? Sm : L, { autoAlpha: 0 });
    const cur = () => (state === "large" ? lH : sH);
    const Cc = { el: L, large: L, small: Sm, print, box: cur().box, w: LW, h: LH, S };
    Object.defineProperty(Cc, "state", { get: () => state });
    Cc.in = (f, how, oo) => { cur().in(f, how || (state === "large" ? "oversize" : "left"), oo); return Cc; };
    Cc.out = (f, how, oo) => { cur().out(f, how || "left", oo); return Cc; };
    Cc.show = (f) => { cur().show(f); return Cc; };
    Cc.hide = (f) => { cur().hide(f); return Cc; };
    let lit = null;
    const idx = (k) => rows.findIndex((r) => r.n === k);
    Cc.amber = (k, f) => {
      const i = idx(k);
      if (lit != null && lit !== i) S.to([LR[lit].row, SR[lit].row], f - 2, f, { backgroundColor: "rgba(255,176,0,0)" }, "none");
      S.to([LR[i].row, SR[i].row], f - 2, f, { backgroundColor: C.amber }, "none");
      lit = i;
      return Cc;
    };
    Cc.plain = (f) => { if (lit != null) S.to([LR[lit].row, SR[lit].row], f - 2, f, { backgroundColor: "rgba(255,176,0,0)" }, "none"); lit = null; return Cc; };
    Cc.pulse = (k, f) => { const i = idx(k); S.to([LR[i].row, SR[i].row], f - 3, f, { scale: 1.05 }, "power2.out"); S.to([LR[i].row, SR[i].row], f, f + 5, { scale: 1 }, "power2.inOut"); return Cc; };
    Cc.stamp = (k, f, oo) => {
      const i = idx(k);
      S.set(LR[i].mark, f - 2, { autoAlpha: 1, scale: 1.18 });
      S.to(LR[i].mark, f - 2, f, { scale: 1 }, "power3.in");
      S.set(SR[i].mark, f - 2, { autoAlpha: 1, scale: 1.25 });
      S.to(SR[i].mark, f - 2, f, { scale: 1 }, "power3.in");
      if (oo && oo.shake) S.shake(f, oo.amp || 6);
      return Cc;
    };
    // the large card scaled to the small card's width, its top-left on the small card's (centre origin)
    const k = SW / LW, atSmall = () => ({ x: sh.x + SW / 2 - (lh.x + LW / 2), y: sh.y + (LH * k) / 2 - (lh.y + LH / 2), scale: k });
    let off = { x: 0, y: 0 };
    Cc.forward = (f0, f1, w) => {
      w = w || {};
      off = { x: (w.x == null ? lh.x : w.x) - lh.x, y: (w.y == null ? lh.y : w.y) - lh.y };
      S.set(Sm, f0, { autoAlpha: 0 });
      S.set(L, f0, Object.assign({ autoAlpha: 1 }, atSmall()));
      S.to(L, f0, f1 - 2, { x: off.x, y: off.y, scale: 1.015 }, "power3.out");
      S.to(L, f1 - 2, f1, { scale: 1 }, "power2.out");
      state = "large";
      lH.box = { x: lh.x + off.x, y: lh.y + off.y, w: LW, h: LH }; Cc.box = lH.box;
      return Cc;
    };
    Cc.back = (f0, f1) => {
      S.to(L, f0, f1, atSmall(), "power2.inOut");
      S.set(L, f1, { autoAlpha: 0 });
      S.set(Sm, f1, { autoAlpha: 1, scale: 1.04, x: 0, y: 0 });
      S.to(Sm, f1, f1 + 3, { scale: 1 }, "power2.out");
      state = "small"; Cc.box = sH.box;
      return Cc;
    };
    Cc.rowBox = (kk) => {
      const i = idx(kk);
      if (state === "large") return { x: lh.x + off.x + 18, y: lh.y + off.y + r0 + i * rowH, w: LW - 42, h: rowH - 8 };
      return { x: sh.x + 18, y: sh.y + 22 + i * srowH, w: SW - 42, h: srowH - 8 };
    };
    if (o.amber) Cc.amber(o.amber, 0);
    return Cc;
  });
})();
