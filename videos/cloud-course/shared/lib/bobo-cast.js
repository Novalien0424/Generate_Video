/* bobo-cast.js — 波波線 shared runtime, part 2: 小單, the phone, stations (+ status grammar, going
   inside), the storefront, field cards, glyphs, the queue and the control desk.
   Same rules as bobo-core.js: scene-local frames; a single frame names where the move LANDS. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, reg = B._reg;
  const { mk, sv, svgFrag, svgBox, px, clamp01, lerp, EASE, trap, col, handle, arrive, leave } = B;
  const place = B._place, anchor = B._anchor;

  // ================================================================ 小單
  // S.dan({x, y, h: 170, pose, hidden, parcel: "請求", seed}) — feet at (x, y) in world px, h = world height.
  // Moves: place(f, x, y) · ride(f0, f1, line, s0, s1, {lay}) · hop(f0, f1, {x, y} | {line, s}, {peak})
  //        walk(f0, f1, {x, y}) · slide(f0, f1, {x, y}, {ease}) · emerge(f0, f1, {from, to, clipY})
  //        write(f0, f1) (drawn line by line, wakes at f1) · show(f) · hide(f) · clip(f0, f1, {below | above | right | left})
  // Face:  pose(f, neutral|curious|waiting|squeezed|alarmed|happy|wrapped|asleep) · look(f, dx, dy) · blink(f)
  // Body:  lean(f, deg, dur) — a held full-body lean (degrees, about the feet) that lands on f + dur
  //        size(f0, f1, h1) — its world height eases to h1 over f0–f1 (best done while it is out of sight)
  const POSE = {
    neutral: { eyes: "open", mouth: "smile", tilt: 0 },
    curious: { eyes: "open", mouth: "o", tilt: 9 },
    waiting: { eyes: "open", mouth: "flat", tilt: 0, tap: true },
    squeezed: { eyes: "squeeze", mouth: "wavy", tilt: 0, sx: 1.16, sy: 0.8 },
    alarmed: { eyes: "wide", mouth: "o", tilt: -4 },
    happy: { eyes: "happy", mouth: "big", tilt: 0 },
    wrapped: { eyes: "open", mouth: "smile", tilt: 0, parcel: true },
    asleep: { eyes: "shut", mouth: "flat", tilt: 0 },
  };
  B.POSES = Object.keys(POSE);
  reg("dan", function (S, o) {
    o = o || {};
    const h = o.h || 170, INK = C.ink;
    const el = mk("div", "bb-dan", S.top);
    el.style.zIndex = String(o.z == null ? 5 : o.z);
    el.setAttribute("data-layout-allow-orbit", ""); // it leans about its feet while it travels: its box centre is meant to move
    const st = (w) => 'stroke="' + INK + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"';
    const svgEl = svgBox(el, "", "-100 -190 200 220", 200, 220, 0, 0);
    svgFrag(svgEl,
      '<g class="d-all">' +
      '<line class="d-legL" x1="-15" y1="-24" x2="-15" y2="0" ' + st(8) + "/>" +
      '<line class="d-legR" x1="15" y1="-24" x2="15" y2="0" ' + st(8) + "/>" +
      '<g class="d-body">' +
      '<path class="d-fill" d="' + B.SLIP + '" fill="#FFFFFF"/>' +
      '<path class="d-cap" d="' + B.CAP + '" fill="' + C.order + '"/>' +
      '<path class="d-lines" d="M-30 -50 H30 M-30 -36 H10" fill="none" stroke="' + C.ink2 + '" stroke-width="5" stroke-linecap="round" pathLength="100"/>' +
      '<path class="d-out" d="' + B.SLIP + '" fill="none" ' + st(5) + ' pathLength="100"/>' +
      '<g class="d-face">' +
      '<g class="e-open"><ellipse cx="-18" cy="-96" rx="7" ry="10" fill="' + INK + '"/><ellipse cx="18" cy="-96" rx="7" ry="10" fill="' + INK + '"/></g>' +
      '<g class="e-wide"><circle cx="-18" cy="-97" r="12" fill="#FFFFFF" ' + st(4) + '/><circle cx="18" cy="-97" r="12" fill="#FFFFFF" ' + st(4) + '/><circle cx="-18" cy="-97" r="5.5" fill="' + INK + '"/><circle cx="18" cy="-97" r="5.5" fill="' + INK + '"/></g>' +
      '<path class="e-happy" d="M-27 -92 Q-18 -106 -9 -92 M9 -92 Q18 -106 27 -92" fill="none" ' + st(5) + "/>" +
      '<path class="e-shut" d="M-26 -95 H-10 M10 -95 H26" fill="none" ' + st(5) + "/>" +
      '<path class="e-squeeze" d="M-27 -103 L-12 -96 L-27 -89 M27 -103 L12 -96 L27 -89" fill="none" ' + st(5) + "/>" +
      '<path class="m-smile" d="M-11 -77 Q0 -67 11 -77" fill="none" ' + st(5) + "/>" +
      '<path class="m-big" d="M-15 -79 Q0 -58 15 -79 Z" fill="' + INK + '" ' + st(4) + "/>" +
      '<path class="m-flat" d="M-9 -74 H9" fill="none" ' + st(5) + "/>" +
      '<ellipse class="m-o" cx="0" cy="-73" rx="6.5" ry="8.5" fill="' + INK + '"/>' +
      '<path class="m-wavy" d="M-13 -73 Q-6.5 -80 0 -73 Q6.5 -66 13 -73" fill="none" ' + st(5) + "/>" +
      "</g>" +
      '<g class="d-parcel"><rect x="-60" y="-84" width="120" height="66" rx="6" fill="' + C.milk + '" ' + st(4) + "/>" +
      '<path d="M-60 -51 H-42 M42 -51 H60 M0 -84 V-75 M0 -27 V-18" fill="none" ' + st(5) + "/>" +
      '<rect x="-42" y="-75" width="84" height="48" rx="5" fill="#FFFFFF" ' + st(3) + "/>" +
      '<text x="0" y="-38" text-anchor="middle" font-size="32" font-weight="900" fill="' + INK + '">' + (o.parcel || "請求") + "</text></g>" +
      "</g></g>");
    const q = (c) => svgEl.querySelector("." + c);
    const E = { all: q("d-all"), legL: q("d-legL"), legR: q("d-legR"), fill: q("d-fill"), cap: q("d-cap"), lines: q("d-lines"), out: q("d-out"), face: q("d-face"), parcel: q("d-parcel"),
      eyes: { open: q("e-open"), wide: q("e-wide"), happy: q("e-happy"), shut: q("e-shut"), squeeze: q("e-squeeze") },
      mouth: { smile: q("m-smile"), big: q("m-big"), flat: q("m-flat"), o: q("m-o"), wavy: q("m-wavy") } };
    const acts = [], poses = [[-1e9, o.pose || "neutral"]], looks = [[-1e9, 0, 0, 1]], leans = [[-1e9, 0, 1]], blinks = [], vis = [[-1e9, o.hidden ? 0 : 1]], clips = [];
    let sorted = null;
    const D = { el, h };
    const push = (a) => { acts.push(a); sorted = null; return D; };
    const srt = (l) => l.sort((a, b) => a[0] - b[0]);
    D.place = (f, x, y) => push({ k: "place", f0: f, f1: f, to: { x, y } });
    D.ride = (f0, f1, line, s0, s1, qq) => { if (qq && qq.lay) line.draw(f0, f1, { s0, s1, ease: "trap" }); return push({ k: "ride", f0, f1, line, s0, s1, lay: !!(qq && qq.lay) }); };
    // while the camera streaks the world, the head of the line a rider is laying is redrawn sharp on the
    // top layer under its feet (the tracked subject and its line cap stay crisp; the map streaks)
    const stubSvg = sv("svg", { class: "bb-svg", width: 1920, height: 1080, viewBox: "0 0 1920 1080" }, S.top);
    stubSvg.style.left = "0px"; stubSvg.style.top = "0px"; stubSvg.style.zIndex = String((o.z == null ? 5 : o.z) - 1);
    stubSvg.setAttribute("data-layout-ignore", "");
    const stub = sv("path", { d: "M0 0", fill: "none", "stroke-linecap": "round", "stroke-linejoin": "round", opacity: 0 }, stubSvg);
    D.hop = (f0, f1, to, qq) => push({ k: "hop", f0, f1, to, peak: (qq && qq.peak) || 120 });
    D.walk = (f0, f1, to) => push({ k: "walk", f0, f1, to });
    D.slide = (f0, f1, to, qq) => push({ k: "slide", f0, f1, to, ease: (qq && qq.ease) || "inOut2" });
    D.emerge = (f0, f1, qq) => { clips.push({ f0: -1e9, f1, below: qq.clipY }); vis.push([f0, 1]); srt(vis); return push({ k: "emerge", f0, f1, from: qq.from, to: qq.to }); };
    D.write = (f0, f1) => { vis.push([f0, 1]); srt(vis); D.writeSpan = [f0, f1]; poses.push([f0, "asleep"]); poses.push([f1, o.wakePose || "neutral"]); srt(poses); return D; };
    D.show = (f) => { vis.push([f, 1]); srt(vis); return D; };
    D.hide = (f) => { vis.push([f, 0]); srt(vis); return D; };
    D.clip = (f0, f1, c) => { clips.push(Object.assign({ f0, f1 }, c)); return D; };
    D.pose = (f, name) => { poses.push([f, name]); poses.sort((a, b) => a[0] - b[0]); return D; };
    D.look = (f, dx, dy, dur) => { looks.push([f, dx, dy, dur || 5]); looks.sort((a, b) => a[0] - b[0]); return D; };
    D.blink = (f) => { blinks.push(f); return D; };
    D.lean = (f, deg, dur) => { leans.push([f, deg, dur || 8]); leans.sort((a, b) => a[0] - b[0]); return D; };
    const sizes = [];
    D.size = (f0, f1, h1) => { sizes.push([f0, f1, h1]); sizes.sort((a, b) => a[0] - b[0]); return D; };
    const hAt = (f) => { let v = h; for (const [f0, f1, h1] of sizes) { if (f < f0) break; v = lerp(v, h1, EASE.inOut2(clamp01((f - f0) / Math.max(1, f1 - f0)))); } return v; };
    const footOn = (line, s) => { const p = line.at(s); return { x: p.x, y: p.y - line.w / 2 / Math.max(Math.abs(p.tx), 0.6), tx: p.tx }; };
    const endOf = (a, from) => {
      if (a.k === "ride") return footOn(a.line, a.s1);
      if (a.k === "emerge") return a.to;
      if (a.to && a.to.line) return footOn(a.to.line, a.to.s);
      return a.to || from;
    };
    function where(f) { // {x, y, a (active act), u, last, lastEnd}
      if (!sorted) sorted = acts.slice().sort((p, q2) => p.f0 - q2.f0);
      let cur = { x: o.x, y: o.y }, last = null;
      for (const a of sorted) {
        if (f < a.f0) return { x: cur.x, y: cur.y, a: null, last, next: a };
        const end = endOf(a, cur);
        if (f <= a.f1 && a.f1 > a.f0) {
          const u = clamp01((f - a.f0) / (a.f1 - a.f0));
          let p;
          if (a.k === "ride") { p = footOn(a.line, lerp(a.s0, a.s1, trap(u, 0.25))); p.dir = Math.sign((a.s1 - a.s0) * a.line.at(lerp(a.s0, a.s1, trap(u, 0.25))).tx) || 1; }
          else if (a.k === "walk") { const v = trap(u, 0.25); p = { x: lerp(cur.x, end.x, v), y: lerp(cur.y, end.y, v), dir: Math.sign(end.x - cur.x) || 1 }; }
          else if (a.k === "hop") { const v = EASE.inOut2(u); p = { x: lerp(cur.x, end.x, v), y: lerp(cur.y, end.y, u) - a.peak * 4 * u * (1 - u), dir: Math.sign(end.x - cur.x) || 1 }; }
          else if (a.k === "emerge") { const v = EASE.out3(u); p = { x: lerp(a.from.x, a.to.x, v), y: lerp(a.from.y, a.to.y, v), dir: 1 }; }
          else { const v = B.ease(a.ease)(u); p = { x: lerp(cur.x, end.x, v), y: lerp(cur.y, end.y, v), dir: Math.sign(end.x - cur.x) || 1 }; }
          return Object.assign(p, { a, u, last });
        }
        cur = end; last = a;
      }
      return { x: cur.x, y: cur.y, a: null, last };
    }
    D.pos = (f) => { const w = where(f); return { x: w.x, y: w.y }; };
    const valAt = (list, f) => { let v = list[0][1]; for (const e of list) if (f >= e[0]) v = e[1]; return v; };
    const R = B.rng(o.seed || 11);
    const autoBlinks = [];
    for (let f = 40 + Math.floor(R() * 40); f < S.dur; f += 70 + Math.floor(R() * 60)) autoBlinks.push(f);
    function lookAt(f) {
      let x = 0, y = 0;
      for (let i = 0; i < looks.length; i++) {
        const [f0, dx, dy, d] = looks[i];
        if (f < f0) break;
        const u = EASE.inOut2(clamp01((f - f0) / d));
        x = lerp(x, dx, u); y = lerp(y, dy, u);
      }
      return [x, y];
    }
    S.each((f) => {
      const v = valAt(vis, f);
      el.style.opacity = v ? "1" : "0";
      if (!v) return;
      const w = where(f);
      const pname = valAt(poses, f), P = POSE[pname] || POSE.neutral;
      let sx = P.sx || 1, sy = P.sy || 1, lean = 0, lL = 0, lR = 0;
      const t = f / B.FPS;
      if (w.a && (w.a.k === "ride" || w.a.k === "walk")) {
        const u = w.u, A = 0.25, env = Math.min(1, u / 0.08, (1 - u) / 0.08);
        lean = w.dir * (u < A ? 9 * (u / A) : u <= 1 - A ? 7 : lerp(7, -4, (u - (1 - A)) / A));
        const ph = Math.sin(2 * Math.PI * 4.2 * t);
        lL = 30 * env * ph * w.dir; lR = -30 * env * ph * w.dir;
        sy *= 1 - 0.035 * Math.abs(ph) * env;
        if (u < 0.12) { sy *= 1.06; sx *= 0.96; } // stretch on the start
      } else if (w.a && w.a.k === "hop") {
        sy *= w.u < 0.5 ? 1.1 : lerp(1.1, 0.98, (w.u - 0.5) * 2); sx *= 0.93; lean = 6 * w.dir; lL = -18; lR = 14;
      } else if (w.a && (w.a.k === "slide" || w.a.k === "emerge")) {
        lean = 3 * (w.dir || 1);
      } else {
        if (w.next && (w.next.k === "ride" || w.next.k === "walk" || w.next.k === "hop") && f > w.next.f0 - 5) { // crouch before a start
          const k = EASE.out2(clamp01((f - (w.next.f0 - 5)) / 5)); sy *= lerp(1, 0.86, k); sx *= lerp(1, 1.1, k);
        }
        if (w.last && w.last.k !== "place" && f - w.last.f1 < 12) { // squash on the stop, settle
          const tau = f - w.last.f1, k = EASE.out2(clamp01(tau / 7));
          sy *= lerp(0.86, 1, k); sx *= lerp(1.1, 1, k);
          lean += -5 * Math.exp(-tau / 3.5) * Math.cos(tau * 0.75);
        }
        if (P.tap) lR = -16 * Math.max(0, Math.sin(2 * Math.PI * 2.2 * t));
      }
      lean += P.tilt || 0;
      { let lv = 0; for (const [f0, dg, d] of leans) { if (f < f0) break; lv = lerp(lv, dg, EASE.inOut2(clamp01((f - f0) / d))); } lean += lv; }
      // writing: outline draws, fill lands, lines write, then it wakes
      let wr = 1;
      if (D.writeSpan) { const [a, b] = D.writeSpan; wr = clamp01((f - a) / Math.max(1, b - a)); }
      E.out.setAttribute("stroke-dashoffset", (100 * (1 - clamp01(wr / 0.45))).toFixed(2));
      E.out.setAttribute("stroke-dasharray", wr < 1 ? "100 100" : "none");
      E.fill.style.opacity = wr >= 0.45 ? "1" : "0";
      E.cap.style.opacity = wr >= 0.5 ? "1" : "0";
      E.lines.setAttribute("stroke-dasharray", "100 100");
      E.lines.setAttribute("stroke-dashoffset", (100 * (1 - clamp01((wr - 0.5) / 0.3))).toFixed(2));
      E.face.style.opacity = wr >= 0.82 ? "1" : "0";
      const legsOn = wr >= 0.95;
      E.legL.style.opacity = E.legR.style.opacity = legsOn ? "1" : "0";
      // pose: eyes, mouth, parcel; blinks close the open eyes for 4 frames
      let eyes = P.eyes;
      if (wr < 1 && wr >= 0.82) eyes = "shut";
      const bl = blinks.concat(eyes === "open" ? autoBlinks : []).some((b) => f >= b && f < b + 4);
      for (const k in E.eyes) E.eyes[k].style.opacity = k === eyes && !(bl && k === "open") ? "1" : "0";
      if (bl && eyes === "open") E.eyes.shut.style.opacity = "1";
      for (const k in E.mouth) E.mouth[k].style.opacity = k === P.mouth ? "1" : "0";
      E.parcel.style.opacity = P.parcel ? "1" : "0";
      const [lx, ly] = lookAt(f);
      E.face.setAttribute("transform", "translate(" + lx.toFixed(2) + " " + ly.toFixed(2) + ")");
      E.all.setAttribute("transform", "rotate(" + lean.toFixed(2) + ") scale(" + sx.toFixed(3) + " " + sy.toFixed(3) + ")");
      E.legL.setAttribute("transform", "rotate(" + lL.toFixed(2) + " -15 -24)");
      E.legR.setAttribute("transform", "rotate(" + lR.toFixed(2) + " 15 -24)");
      const hN = hAt(f), k = (hN / 150) * S.now.z, p = S.toScreen(w.x, w.y);
      el.style.transform = "translate(" + (p.x - 100).toFixed(2) + "px," + (p.y - 190).toFixed(2) + "px) scale(" + k.toFixed(4) + ")";
      // leaving the frame: once less than a fifth of it is inside, it is gone (nothing lingers off-canvas)
      const hw = 60 * k, inX = Math.min(1920, p.x + hw) - Math.max(0, p.x - hw), inY = Math.min(1080, p.y) - Math.max(0, p.y - 160 * k);
      if (inX < 0.2 * 2 * hw || inY < 0.2 * 160 * k) el.style.opacity = "0";
      // clipping (behind an edge): world lines converted to this box's local units
      let cp = "none";
      for (const c of clips) {
        if (f < c.f0 || f > c.f1) continue;
        const u = 150 / hN;
        if (c.below != null) cp = "inset(-200px -200px " + Math.max(0, 220 - (190 + (c.below - w.y) * u)).toFixed(2) + "px -200px)";
        if (c.above != null) cp = "inset(" + Math.max(0, 190 + (c.above - w.y) * u).toFixed(2) + "px -200px -200px -200px)";
        if (c.right != null) cp = "inset(-200px " + Math.max(0, 200 - (100 + (c.right - w.x) * u)).toFixed(2) + "px -200px -200px)";
        if (c.left != null) cp = "inset(-200px -200px -200px " + Math.max(0, 100 + (c.left - w.x) * u).toFixed(2) + "px)";
      }
      el.style.clipPath = cp;
      // the sharp line head (only while the camera blur is on and this rider is laying its line)
      const lay = w.a && w.a.k === "ride" && w.a.lay && (S.now.blur || 0) > 0.6;
      stub.setAttribute("opacity", lay ? "1" : "0");
      if (lay) {
        const L = w.a.line, sNow = lerp(w.a.s0, w.a.s1, trap(w.u, 0.25)), sBack = Math.max(Math.min(w.a.s0, w.a.s1), sNow - 160 * Math.sign(w.a.s1 - w.a.s0 || 1));
        let d = "";
        for (let k = 0; k <= 8; k++) { const q2 = L.at(lerp(sBack, sNow, k / 8)), sp = S.toScreen(q2.x, q2.y); d += (k ? " L " : "M ") + sp.x.toFixed(1) + " " + sp.y.toFixed(1); }
        stub.setAttribute("d", d);
        stub.setAttribute("stroke", L.path.getAttribute("stroke"));
        stub.setAttribute("stroke-width", (L.w * S.now.z).toFixed(2));
      }
    });
    return D;
  });

  // ================================================================ the phone (Vortex 茶鋪 app)
  // S.phone({x, y, h: 900, body: "ink" | "blue", screen: "cart" | "confirm" | "menu" | "orders", orderNo, orders: [{name, price, note}]})
  // .show(name, f, "cut" | "slide") .bump(f) .press(f) .outline(part, f) .spin(f0, f1, page) .grey(f) .banner(f, text)
  // .btnText(f, text, page) .box(part) (world rect) .pt(part) (world centre) .part(name) (DOM)
  const NW = 460, NH = 960;
  reg("phone", function (S, o) {
    o = o || {};
    const k = (o.h || 900) / NH;
    const el = mk("div", "bb-phone", S.parent(o), { width: NW + "px", height: NH + "px" });
    place(el, { x: o.x, y: o.y, z: o.z == null ? 4 : o.z });
    el.setAttribute("data-layout-ignore", ""); // UI texture: judged by eye at phone width (kit + review sheets)
    S.init(el, { scale: k, transformOrigin: "0px 0px" });
    mk("div", "ph-body", el, { background: o.body === "blue" ? C.blue : C.ink });
    const scr = mk("div", "ph-scr", el, { left: "20px", top: "20px", width: "420px", height: "920px" });
    const T = (parent, text, x, y, size, weight, extra) => {
      const t = mk("div", "ph-t", parent, Object.assign({ left: px(x), top: px(y), fontSize: px(size), fontWeight: String(weight), color: C.ink }, extra || {}));
      t.textContent = text; return t;
    };
    // header + tabs (all pages): the shop name at full header size (46 px) from the left margin; the cup icon
    // that stood before the old 4-character name is gone so "Vortex 茶鋪" fits clear of the cart
    T(scr, "Vortex 茶鋪", 28, 56, 46, 900);
    const cartIcon = '<path d="M4 10 H12 L18 40 H44 L50 18 H15" fill="none" stroke="' + C.ink + '" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="22" cy="48" r="4" fill="' + C.ink + '"/><circle cx="40" cy="48" r="4" fill="' + C.ink + '"/>';
    svgBox(scr, cartIcon, "0 0 56 56", 56, 56, 330, 52);
    const badge = mk("div", "ph-t", scr, { left: "362px", top: "38px", width: "42px", height: "42px", borderRadius: "21px", background: C.order, color: C.ink, fontSize: "30px", fontWeight: "900", textAlign: "center", lineHeight: "42px" });
    badge.textContent = o.count == null ? "1" : String(o.count);
    mk("i", "bb-abs", scr, { left: "26px", top: "134px", width: "368px", height: "3px", background: C.rule });
    const tabs = '<g fill="none" stroke="' + C.ink + '" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M42 44 L62 26 L82 44 M48 38 V62 H76 V38"/><path d="M142 32 L146 64 H166 L170 32 Z M137 32 H175 M159 32 L164 18"/><path d="M332 62 Q332 46 350 46 Q368 46 368 62"/><circle cx="350" cy="32" r="9"/></g><path d="M240 20 H272 V60 L266 55 L261 60 L256 55 L251 60 L246 55 L240 60 Z" fill="none" stroke="' + C.order + '" stroke-width="4.5" stroke-linejoin="round"/>';
    mk("i", "bb-abs", scr, { left: "0px", top: "812px", width: "420px", height: "3px", background: C.rule });
    svgBox(scr, tabs, "0 0 420 84", 420, 84, 0, 806);
    mk("i", "bb-abs", el, { left: "180px", top: "34px", width: "100px", height: "22px", borderRadius: "11px", background: C.ink });
    mk("i", "bb-abs", el, { left: "170px", top: "922px", width: "120px", height: "8px", borderRadius: "4px", background: C.ink });
    // pages
    const pages = {}, parts = { badge };
    const page = (name) => { const p = mk("div", "ph-page", scr, { top: "140px", width: "420px", height: "670px" }); pages[name] = p; S.init(p, { opacity: name === (o.screen || "cart") ? 1 : 0 }); return p; };
    const btn = (p, x, y, w, hh, size, name) => {
      const b = mk("div", "ph-btn", p, { left: px(x), top: px(y), width: px(w), height: px(hh), fontSize: px(size) });
      const lab = mk("span", "", b); lab.textContent = "送出訂單";
      const sp = svgBox(b, '<circle r="20" fill="none" stroke="' + C.ink + '" stroke-width="7" stroke-dasharray="80 200" stroke-linecap="round"/>', "-28 -28 56 56", 56, 56, w / 2 - 28, hh / 2 - 28);
      sp.style.opacity = "0";
      parts[name + ".button"] = b; parts[name + ".label"] = lab; parts[name + ".spinner"] = sp;
      return b;
    };
    const drinkTile = (p, x, y, w, hh, d, name) => {
      const t = mk("div", "bb-abs", p, { left: px(x), top: px(y), width: px(w), height: px(hh), borderRadius: "20px", background: C.canvas, border: "3px solid " + C.rule });
      const dw = Math.min(w, hh) * 0.62;
      const s = svgBox(t, B.drink(d[0], d[1], d[2]), "-60 -70 120 140", dw, dw * 140 / 120, (w - 6 - dw) / 2, (hh - 6 - dw * 140 / 120) / 2);
      parts[name] = t; parts[name + ".art"] = s;
      return t;
    };
    // cart: one drink, its name, qty, price and 送出訂單
    const pc = page("cart");
    drinkTile(pc, 24, 16, 372, 290, B.DRINKS[0], "cart.photo");
    T(pc, "珍珠奶茶", 28, 336, 52, 700); T(pc, "$55", 0, 336, 52, 900, { left: "auto", right: "28px" });
    T(pc, "×1", 30, 406, 38, 500, { color: C.ink2 });
    btn(pc, 24, 476, 372, 116, 50, "cart");
    // confirm: 訂單成立
    const pf = page("confirm");
    svgBox(pf, '<circle r="84" fill="' + C.order + '"/><path d="M-38 2 L-12 28 L40 -26" fill="none" stroke="' + C.ink + '" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>', "-90 -90 180 180", 180, 180, 120, 34);
    T(pf, "訂單成立", 0, 252, 76, 900, { width: "420px", textAlign: "center" });
    mk("i", "bb-abs", pf, { left: "26px", top: "370px", width: "368px", height: "3px", background: C.rule });
    svgBox(pf, B.drink(B.DRINKS[0][0], null, true), "-60 -70 120 140", 54, 63, 34, 396);
    T(pf, "珍珠奶茶 ×1", 104, 412, 38, 500);
    if (o.orderNo) T(pf, o.orderNo, 0, 500, 40, 700, { width: "420px", textAlign: "center", color: C.ink });
    // menu: four drink photos with prices, the cart row and 送出訂單
    const pm = page("menu");
    const prices = o.prices || ["$55", "$60", "$50", "$65"];
    for (let i = 0; i < 4; i++) {
      const x = 24 + (i % 2) * 192, y = 12 + Math.floor(i / 2) * 232;
      drinkTile(pm, x, y, 180, 176, B.DRINKS[i], "menu.photo" + i);
      parts["menu.price" + i] = T(pm, prices[i], x + 6, y + 188, 32, 500, { color: C.ink2 });
    }
    svgBox(pm, cartIcon, "0 0 56 56", 52, 52, 26, 488);
    T(pm, "珍珠奶茶 ×1", 92, 498, 36, 500);
    btn(pm, 24, 568, 372, 100, 46, "menu");
    // orders: 訂單紀錄
    const po = page("orders");
    T(po, "訂單紀錄", 28, 24, 54, 900);
    (o.orders || []).forEach((r, i) => {
      const row = mk("div", "bb-abs", po, { left: "24px", top: px(110 + i * 124), width: "372px", height: "108px", borderBottom: "3px solid " + C.rule });
      svgBox(row, B.drink(B.DRINKS[0][0], null, true), "-60 -70 120 140", 60, 70, 4, 16);
      T(row, r.name, 82, 18, 40, 700); T(row, r.price || "", 0, 18, 40, 900, { left: "auto", right: "8px" });
      if (r.note) T(row, r.note, 84, 68, 30, 500, { color: C.ink2 });
      parts["orders.row" + i] = row;
    });
    // overlay: outlines + notification banner
    const ov = sv("svg", { class: "bb-svg", width: 420, height: 920, viewBox: "0 0 420 920" }, scr);
    ov.style.left = "0px"; ov.style.top = "0px"; ov.style.zIndex = "5";
    const BOX = { "cart.button": [24, 616, 372, 116], "cart.photo": [24, 156, 372, 290], cart: [326, 36, 84, 80],
      "menu.menu": [14, 146, 392, 476], "menu.cart": [14, 620, 392, 74], "menu.button": [24, 708, 372, 100], header: [14, 40, 392, 86],
      "menu.photo0": [24, 152, 180, 176], "menu.photo1": [216, 152, 180, 176], "menu.photo2": [24, 384, 180, 176], "menu.photo3": [216, 384, 180, 176] };
    const boxOf = (part) => BOX[(cur0 === "menu" && !part.includes(".") ? "menu." : "") + part] || BOX[part] || BOX["cart." + part];
    let cur0 = o.screen || "cart";
    const H = handle(S, el, { pages, parts, k });
    H.box = (part) => { const b = boxOf(part); return { x: o.x + k * (20 + b[0]), y: o.y + k * (20 + b[1]), w: k * b[2], h: k * b[3] }; };
    H.pt = (part) => { const b = H.box(part); return { x: b.x + b.w / 2, y: b.y + b.h / 2 }; };
    H.part = (name) => parts[name] || pages[name];
    H.show = (name, f, how) => {
      const prev = cur0; cur0 = name;
      if (how === "slide") {
        S.set(pages[name], f - 9, { opacity: 1 });
        S.tween(pages[name], f - 9, f, { x: 420 }, { x: 0 }, "power3.inOut");
        S.tween(pages[prev], f - 9, f, { x: 0 }, { x: -420 }, "power3.inOut");
        S.set(pages[prev], f, { opacity: 0 });
      } else { S.set(pages[prev], f, { opacity: 0 }); S.set(pages[name], f, { opacity: 1 }); }
      return H;
    };
    H.bump = (f) => { S.tween(badge, f - 5, f, { scale: 1 }, { scale: 1.5 }, "power2.out"); S.tween(badge, f, f + 9, { scale: 1.5 }, { scale: 1 }, "back.out(2)"); return H; };
    H.press = (f, qq) => {
      const page0 = (qq && qq.page) || cur0, b = parts[page0 + ".button"];
      S.tween(b, f - 3, f, { scale: 1 }, { scale: 0.94 }, "power2.in");
      S.tween(b, f, f + 8, { scale: 0.94 }, { scale: 1 }, "back.out(2)");
      if (!qq || qq.ring !== false) { const c = H.pt(page0 === "menu" ? "menu.button" : "cart.button"); S.ring({ x: c.x, y: c.y, r0: 60 * k, r1: 260 * k, w: 12 * k, z: (o.z || 4) + 1 }).spread(f); }
      return H;
    };
    H.outline = (part, f, qq) => {
      const b = boxOf(part), r = 22;
      const rect = sv("rect", { x: b[0] - 6, y: b[1] - 6, width: b[2] + 12, height: b[3] + 12, rx: r, fill: "none", stroke: col((qq && qq.color) || "order"), "stroke-width": 7, pathLength: 100, "stroke-dasharray": "100 100", "stroke-dashoffset": 100, opacity: 0 }, ov);
      parts["outline." + part] = rect;
      S.set(rect, f - 10, { attr: { opacity: 1 } });
      S.tween(rect, f - 10, f, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "power2.inOut");
      if (qq && qq.until != null) S.set(rect, qq.until, { attr: { opacity: 0 } });
      return H;
    };
    // a drawn outline thickens for a beat, peaking ON f (it must have been drawn with outline() first)
    H.pulseOutline = (part, f, qq) => {
      const r = parts["outline." + part]; if (!r) return H;
      const w1 = (qq && qq.w) || 15;
      S.tween(r, f - 5, f, { attr: { "stroke-width": 7 } }, { attr: { "stroke-width": w1 } }, "power2.out");
      S.tween(r, f, f + 12, { attr: { "stroke-width": w1 } }, { attr: { "stroke-width": 7 } }, "power2.inOut");
      return H;
    };
    H.spin = (f0, f1, pg) => {
      const p = pg || cur0, sp = parts[p + ".spinner"], lab = parts[p + ".label"];
      S.set(lab, f0, { opacity: 0 }); S.set(sp, f0, { opacity: 1 });
      S.set(lab, f1, { opacity: 1 }); S.set(sp, f1, { opacity: 0 });
      S.each((f) => { if (f >= f0 && f < f1) sp.style.transform = "rotate(" + (((f - f0) * 14) % 360).toFixed(1) + "deg)"; });
      return H;
    };
    H.btnText = (f, text, pg) => { const lab = parts[(pg || cur0) + ".label"]; const n = mk("span", "", lab.parentNode); n.textContent = text; S.init(n, { opacity: 0, position: "absolute" }); S.set(lab, f, { opacity: 0 }); S.set(n, f, { opacity: 1 }); return H; };
    H.grey = (f) => {
      for (let i = 0; i < 4; i++) { S.set(parts["menu.photo" + i + ".art"], f, { opacity: 0 }); S.set(parts["menu.photo" + i], f, { backgroundColor: C.rule }); }
      return H;
    };
    H.banner = (f, text) => {
      const bn = mk("div", "bb-abs", scr, { left: "16px", top: "22px", width: "388px", height: "110px", background: "#FFFFFF", border: "4px solid " + C.ink, borderRadius: "24px", zIndex: "6" });
      svgBox(bn, B.glyphSvg("bell"), "-32 -32 64 64", 64, 64, 18, 20);
      T(bn, text, 96, 34, 38, 700);
      S.init(bn, { opacity: 0 });
      arrive(S, bn, f, "top", { dist: 200 });
      return H;
    };
    return H;
  });

  // ================================================================ stations
  // S.station({kind, name, x, y (node centre), line, node: "small" | "big", sign: 56, plate: {dx, dy}, pic: {w, dx, dy} | false})
  // .pop(f) .show(f) .light(f) · status: .slow(f) .wait(f, until) .fail(f) .replica(f, {n, dy}) .normal(f)
  // going inside: .open(f, {x, y, w, h, html}) → panel {inner, close(f)}
  reg("station", function (S, o) {
    const lc = col(o.line || "order"), size = o.sign || 56, big = o.node === "big";
    const x = o.x, y = o.y, r = big ? 34 : 24;
    const wrap = mk("div", "bb-abs", S.parent(o));
    wrap.style.zIndex = String(o.z == null ? 5 : o.z);
    // picture (above the line)
    let pic = null, pr = null;
    if (o.pic !== false && o.kind) {
      const [vw, vh] = B.picSize(o.kind);
      const pw = (o.pic && o.pic.w) || (vw === 300 ? 300 : vw * 0.75), ph = (pw * vh) / vw;
      pr = { x: x - pw / 2 + ((o.pic && o.pic.dx) || 0), y: y - r - 34 - ph + ((o.pic && o.pic.dy) || 0), w: pw, h: ph };
      pic = mk("div", "bb-pic", wrap, { left: px(pr.x), top: px(pr.y), width: px(pw), height: px(ph) });
      svgBox(pic, B.pic(o.kind), "0 0 " + vw + " " + vh, pw - 6, ph - 6, 0, 0);
    }
    // node
    const ns = sv("svg", { class: "bb-svg", width: 2 * r + 24, height: 2 * r + 24, viewBox: -(r + 12) + " " + -(r + 12) + " " + (2 * r + 24) + " " + (2 * r + 24) }, wrap);
    ns.style.left = px(x - r - 12); ns.style.top = px(y - r - 12); ns.style.zIndex = "3";
    const node = sv("circle", { r, fill: "#FFFFFF", stroke: big ? C.ink : lc, "stroke-width": big ? 10 : 8 }, ns);
    if (o.node === false) ns.style.display = "none";
    // plate (below the line) + post
    const pdx = (o.plate && o.plate.dx) || 0, pdy = (o.plate && o.plate.dy) || 0, above = o.plate && o.plate.side === "above";
    const pH = size * 1.5, gapY = 30 + pdy;
    const pTop = above ? y - r - gapY - pH : y + r + gapY, pLeft = x - 8 + pdx;
    const post = mk("i", "bb-post", wrap, { left: px(x - 1.5), top: px(above ? y - r - gapY : y + r), height: px(gapY) });
    const pb = mk("div", "bb-abs", wrap, { left: px(pLeft), top: px(pTop) });
    const plate = B.plateEl(pb, o.name || "", size, o.band || o.line || "order");
    plate.style.position = "relative";
    if (!o.name) { pb.style.display = "none"; post.style.display = "none"; }
    const H = handle(S, wrap, { node, plate, pic, pr, x, y, r, plateBox: pb });
    const hideAll = () => { S.init([ns, pb, post], { opacity: 0 }); if (pic) S.init(pic, { opacity: 0 }); };
    if (o.hidden !== false) hideAll();
    H.pop = (f) => {
      arrive(S, ns, f, "pop", { dur: 8 });
      if (pic) arrive(S, pic, f + 4, "maskUp", { dur: 12 });
      S.set(post, f + 2, { opacity: 1 });
      arrive(S, pb, f + 9, above ? "flipUp" : "flip", { dur: 9 });
      return H;
    };
    H.unplate = (f) => { leave(S, pb, f, above ? "flip" : "flip", { dur: 5 }); S.set(post, f, { opacity: 0 }); return H; };
    H.show = (f) => { [ns, pb, post].concat(pic ? [pic] : []).forEach((e) => (f == null ? S.init(e, { opacity: 1 }) : S.set(e, f, { opacity: 1 }))); return H; };
    H.light = (f) => { S.set(node, f, { attr: { fill: lc } }); S.tween(ns, f, f + 10, { scale: 1.35 }, { scale: 1 }, "back.out(2)"); return H; };
    // status grammar
    const extras = [];
    H.slow = (f) => {
      const t = mk("div", "bb-tab", pb, { right: px(size * 0.3), top: "100%", padding: px(size * 0.12) + " " + px(size * 0.26), fontSize: px(size * 0.72) });
      t.textContent = "慢"; arrive(S, t, f, "flip", { dur: 8 }); extras.push(t); return H;
    };
    H.wait = (f, until) => {
      const cs = svgBox(pb, B.glyphSvg("clock"), "-32 -32 64 64", size * 1.2, size * 1.2, 0, 0);
      cs.style.left = "calc(100% + " + px(size * 0.24) + ")"; cs.style.top = px(size * 0.15);
      const hand = cs.querySelector(".g-hand");
      arrive(S, cs, f, "pop", { dur: 8 }); extras.push(cs);
      S.each((ff) => { const tt = Math.min(ff, until == null ? 1e9 : until) - f; hand.setAttribute("transform", "rotate(" + (Math.max(0, tt) * 12).toFixed(1) + ")"); });
      return H;
    };
    H.fail = (f, qq) => {
      const k = S.strike({ x0: x - r * 1.7, y0: y + r * 1.7, x1: x + r * 1.7, y1: y - r * 1.7, w: 14, parent: wrap, z: 6 });
      k.hit(f); extras.push(k.el);
      if (qq && qq.line) qq.line.fail(f, { from: qq.s == null ? 0 : qq.s });
      return H;
    };
    H.replica = (f, qq) => {
      qq = qq || {};
      const n = qq.n || 3, dy = qq.dy || -150, len = qq.len || 300;
      for (let i = 1; i < n; i++) {
        const g = mk("div", "bb-abs", wrap, { zIndex: "1" });
        const tr = sv("svg", { class: "bb-svg", width: len + 40, height: 40, viewBox: "0 0 " + (len + 40) + " 40" }, g);
        tr.style.left = px(x - len / 2 - 20); tr.style.top = px(y - 20);
        sv("path", { d: "M 20 20 H " + (len + 20), stroke: lc, "stroke-width": 24, "stroke-linecap": "round" }, tr);
        const cn = ns.cloneNode(true); cn.style.opacity = "1"; cn.style.transform = "none"; g.appendChild(cn);
        if (pic) { const cp = pic.cloneNode(true); cp.style.opacity = "1"; cp.style.clipPath = "none"; cp.style.transform = "none"; g.appendChild(cp); }
        S.init(g, { opacity: 0 });
        S.set(g, f - 12, { opacity: 1 });
        S.tween(g, f - 12, f, { y: 0 }, { y: i * dy }, "expo.out");
        extras.push(g);
      }
      const xn = mk("span", "bb-xn", plate); xn.textContent = "×" + n;
      S.init(xn, { opacity: 0 }); S.set(xn, f, { opacity: 1 });
      return H;
    };
    H.normal = (f) => { extras.forEach((e) => S.set(e, f, { opacity: 0 })); return H; };
    H.open = (f, qq) => {
      const d = qq.dur || 14, f0 = f - d, src = pr || { x: x - 60, y: y - 60, w: 120, h: 120 };
      const P = mk("div", "bb-panel", wrap, { zIndex: "8" });
      const inner = mk("div", "bb-panel-in", P, { width: px(qq.w), height: px(qq.h) });
      if (qq.html) inner.innerHTML = qq.html;
      S.init(P, { opacity: 0, left: src.x, top: src.y, width: src.w, height: src.h });
      S.init(inner, { left: qq.x - src.x, top: qq.y - src.y });
      S.set(P, f0, { opacity: 1 });
      if (pic) S.set(pic, f0, { opacity: 0 });
      S.tween(P, f0, f, { left: src.x, top: src.y, width: src.w, height: src.h }, { left: qq.x, top: qq.y, width: qq.w, height: qq.h }, "expo.out");
      S.tween(inner, f0, f, { left: qq.x - src.x, top: qq.y - src.y }, { left: 0, top: 0 }, "expo.out");
      const Pn = { el: P, inner, box: { x: qq.x, y: qq.y, w: qq.w, h: qq.h } };
      Pn.close = (fc) => {
        const dc = Math.round(d * 0.55), c0 = fc - dc;
        S.tween(P, c0, fc, { left: qq.x, top: qq.y, width: qq.w, height: qq.h }, { left: src.x, top: src.y, width: src.w, height: src.h }, "power3.in");
        S.tween(inner, c0, fc, { left: 0, top: 0 }, { left: qq.x - src.x, top: qq.y - src.y }, "power3.in");
        S.set(P, fc, { opacity: 0 });
        if (pic) S.set(pic, fc, { opacity: 1 });
        return Pn;
      };
      return Pn;
    };
    return H;
  });

  // ================================================================ the storefront (Vortex 茶鋪)
  // S.storefront({x, y, w: 640, sign: "Vortex 茶鋪"}) .build(f0, f1) .sign(f) .xray(f, {blocks}) → [block els] .box()
  reg("storefront", function (S, o) {
    const w = o.w || 640, k = w / 640, hh = 560 * k;
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(hh), zIndex: String(o.z == null ? 3 : o.z) });
    const art = svgBox(wrap, B.storefrontArt(), "0 0 640 560", w, hh, 0, 0);
    const piece = (n) => art.querySelector(".p-" + n);
    const signBox = mk("div", "bb-abs", wrap, { left: px(w / 2), top: px(24 * k) });
    const sg = B.plateEl(signBox, o.sign || "Vortex 茶鋪", o.signSize || 64, "order");
    sg.style.position = "relative";
    S.init(signBox, { xPercent: -50 });
    const posts = svgBox(wrap, '<path d="M250 108 V128 M390 108 V128" stroke="' + C.ink + '" stroke-width="5"/>', "0 0 640 560", w, hh, 0, 0);
    const H = handle(S, wrap, { art, sign: signBox, signEl: signBox, w, h: hh }); // H.sign becomes the method below; H.signEl is the plate box
    const order = ["ground", "wall", "roof", "window", "door", "awning", "deco"];
    const hows = { ground: "mask", wall: "maskUp", roof: "drop", window: "pop", door: "pop", awning: "drop", deco: "pop" };
    H.hideAll = () => { order.forEach((n) => S.init(piece(n), { opacity: 0 })); S.init([signBox, posts], { opacity: 0 }); return H; };
    H.build = (f0, f1) => {
      H.hideAll();
      order.forEach((n, i) => {
        const fl = Math.round(lerp(f0 + 8, f1, i / (order.length - 1)));
        arrive(S, piece(n), fl, hows[n], { dur: 8, dist: 120, from: 1.15 });
      });
      return H;
    };
    H.sign = (f) => { S.set(posts, f - 9, { opacity: 1 }); arrive(S, signBox, f, "flip", { dur: 9 }); return H; };
    H.xray = (f, qq) => {
      qq = qq || {};
      const blocks = qq.blocks || [[110, 300, 130, 90], [300, 300, 130, 90], [110, 430, 130, 80], [300, 430, 130, 80], [470, 360, 100, 110]];
      // the see-through panel covers the whole facade, plants included (nothing half-hidden pokes out);
      // ground line and wall outline are redrawn on top with the roof and awning
      // options (defaults unchanged): blocks, links (path d), stroke / strokeWidth (blocks), linkStroke / linkWidth
      // links: null = no connectors; awning: false = the facade (awning included) is cut away between roof and ground;
      // silColor / silWidth / boldWidth: the silhouettes' line (default ink-2, 7 picture units) and the lit picture's line
      const links = qq.links === null ? null : qq.links || "M240 345 H300 M175 390 V430 M365 390 V430 M430 345 H470";
      let m = '<rect x="38" y="152" width="566" height="392" fill="' + C.canvas + '"/>';
      if (links) m += '<path class="xl" d="' + links + '" stroke="' + col(qq.linkStroke || "rule") + '" stroke-width="' + (qq.linkWidth || 12) + '" stroke-linecap="round" fill="none"/>';
      blocks.forEach((b, i) => { m += '<rect class="xb xb' + i + '" x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '" rx="12" fill="#FFFFFF" stroke="' + col(qq.stroke || "rule") + '" stroke-width="' + (qq.strokeWidth || 6) + '"/>'; });
      // pics: [kind…] a faint silhouette of that station picture inside each block (ink-2 line, no fill), with a
      // full-colour copy hidden for lightBlock(i, f); frames: the window and door outlines stay on the see-through front
      const fit = (b) => { const s0 = Math.min((b[2] - 16) / 300, (b[3] - 16) / 220); return "translate(" + (b[0] + (b[2] - 300 * s0) / 2).toFixed(1) + " " + (b[1] + (b[3] - 220 * s0) / 2).toFixed(1) + ") scale(" + s0.toFixed(4) + ")"; };
      if (qq.frames) m += '<g class="bb-silf"><rect x="76" y="296" width="304" height="210" rx="10"/><rect x="420" y="296" width="140" height="244" rx="10"/><circle cx="536" cy="470" r="7"/></g>';
      const silStyle = (qq.silColor ? "--silc:" + col(qq.silColor) + ";" : "") + (qq.silWidth ? "--silw:" + qq.silWidth + "px;" : "");
      const boldStyle = qq.boldWidth ? "--boldw:" + qq.boldWidth + "px;" : "";
      if (qq.pics) qq.pics.forEach((k, i) => { if (!k || !blocks[i]) return; const t = fit(blocks[i]);
        m += '<g class="bb-sil xs' + i + '" style="' + silStyle + '" transform="' + t + '">' + B.pic(k) + '</g><g class="bb-picbold xf' + i + '" style="' + boldStyle + '" opacity="0" transform="' + t + '">' + B.pic(k) + "</g>"; });
      const xs = svgBox(wrap, m, "0 0 640 560", w, hh, 0, 0);
      xs.style.zIndex = "1";
      H.lightBlock = (i, f) => { // the block lights: tangerine edge, its picture in full line and colour
        S.set(xs.querySelector(".xb" + i), f, { attr: { stroke: C.order, "stroke-width": 6 } });
        const sil = xs.querySelector(".xs" + i), full = xs.querySelector(".xf" + i);
        if (sil) S.set(sil, f, { attr: { opacity: 0 } });
        if (full) S.set(full, f, { attr: { opacity: 1 } });
        return H;
      };
      arrive(S, xs, f, "mask", { dur: 14 });
      // awning, roof and sign stay on top of the x-ray
      const top = svgBox(wrap, '<g stroke="' + C.ink + '" stroke-width="3" stroke-linejoin="round">' + '<rect x="40" y="150" width="560" height="390" fill="none"/>' +
        (qq.awning === false ? "" : piece("awning").innerHTML) + piece("roof").innerHTML + piece("ground").innerHTML + "</g>", "0 0 640 560", w, hh, 0, 0);
      top.style.zIndex = "2"; S.init(top, { opacity: 0 }); S.set(top, f - 14, { opacity: 1 });
      signBox.style.zIndex = "3"; posts.style.zIndex = "3";
      return blocks.map((b, i) => xs.querySelector(".xb" + i));
    };
    return H;
  });

  // ================================================================ field cards (full-bleed ink posters, in the HUD)
  const card = (S, o, logoH) => {
    const el = mk("div", "bb-card", o.under ? S.under : S.hud, { zIndex: String(o.z == null ? 40 : o.z) });
    if (o.hold) el.setAttribute("data-hold", ""); // a deliberate hold (the map's "hold" column)
    // the ink field is the card's own background: text sits on it by design; during mask reveals
    // a half-clipped glyph lets the audit hit the field, which is not an occlusion
    mk("div", "cd-field", el).setAttribute("data-layout-allow-occlusion", "");
    // the white Vortex lockup, bottom-right on the card's ink (40 px from both edges): it is part of the card,
    // so it arrives and leaves with the card's own wipe, mask or turn, never on its own. brand: false = none
    if (o.brand !== false) {
      const lg = mk("img", "cd-logo", el, { width: px(logoH * B.LOGO.whiteRatio), height: px(logoH) });
      lg.setAttribute("src", B.LOGO.white); lg.setAttribute("alt", "Vortex by VIVOTEK");
    }
    return el;
  };
  const charLine = (parent, text, x, y, size) => {
    const l = mk("div", "cd-line", parent, { left: px(x), top: px(y), fontSize: px(size) });
    const spans = Array.from(text).map((ch) => { const s = mk("span", "", l); s.textContent = ch; if (ch === " ") s.style.width = "0.3em"; return s; });
    return { el: l, spans };
  };
  const flipChars = (S, spans, f, step) => spans.forEach((s, i) => arrive(S, s, f + i * (step == null ? 1.2 : step), "flip", { dur: 9 }));
  // Title: S.titleCard({ep, lines: [l1, l2], course, lineY: 800, size: 150}) .in(f) (from the line) .show(f) .out(f) (closes onto the line)
  reg("titleCard", function (S, o) {
    const el = card(S, o, 64), ly = o.lineY == null ? 800 : o.lineY, size = o.size || 150;
    const lineS = svgBox(el, '<path d="M-40 ' + ly + ' H1960" stroke="' + C.order + '" stroke-width="24"/>', "0 0 1920 1080", 1920, 1080, 0, 0);
    lineS.setAttribute("data-layout-allow-overflow", "");
    const hy = o.headY == null ? 120 : o.headY, ty = o.titleY == null ? 360 : o.titleY;
    const course = mk("div", "cd-course", el, { left: "150px", top: px(hy) }); course.textContent = o.course;
    const rule = mk("i", "cd-rule", el, { left: "150px", top: px(hy + 66), width: "720px" });
    const ep = mk("div", "cd-ep", el, { left: "150px", top: px(hy + 106) }); ep.textContent = o.ep;
    const L = (o.lines || []).map((t, i) => charLine(el, t, 140, ty + i * (size * 1.18), size));
    const H = handle(S, el, { lines: L });
    const all = [course, rule, ep].concat(...L.map((l) => l.spans));
    H.show = (f) => { S.init(el, { opacity: 0 }); S.set(el, f == null ? 0 : f, { opacity: 1 }); return H; };
    H.in = (f) => {
      S.init(el, { opacity: 0 }); S.init(all, { opacity: 0 });
      S.set(el, f - 10, { opacity: 1 });
      S.tween(el, f - 10, f, { clipPath: "inset(" + (ly - 12) + "px 0px " + (1080 - ly - 12) + "px 0px)" }, { clipPath: "inset(0px 0px 0px 0px)" }, "expo.out");
      arrive(S, course, f + 8, "mask", { dur: 10 });
      S.set(rule, f, { opacity: 1 }); S.tween(rule, f, f + 12, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1 }, "power2.out");
      arrive(S, ep, f + 10, "flip");
      L.forEach((l, i) => flipChars(S, l.spans, f + 12 + i * 8));
      return H;
    };
    H.out = (f, qq) => { // the ink closes onto the line: top and bottom meet the line in d frames
      const d = (qq && qq.dur) || 4;
      S.tween(el, f - d, f, { clipPath: "inset(0px 0px 0px 0px)" }, { clipPath: "inset(" + (ly - 12) + "px 0px " + (1080 - ly - 12) + "px 0px)" }, "power3.in");
      S.set(el, f, { opacity: 0 });
      return H;
    };
    return H;
  });
  // ---- shared by the loud cards: em-width estimate, the order line across a card, a station node on it
  const emw = (ch) => {
    const c = ch.codePointAt(0);
    if (ch === " ") return 0.3;
    if (c >= 0x2e80 || (c >= 0xff00 && c <= 0xffef)) return 1;
    if (ch >= "0" && ch <= "9") return 0.56;
    return 0.62;
  };
  const ems = (t) => Array.from(t).reduce((a, ch) => a + emw(ch), 0);
  // the tangerine order line across a card at y (drawn left → right by draw(f0, f1)); an optional
  // white-ringed station node at nodeX that pops as the line reaches it. pt = feet point for 小單.
  const cardLine = (S, el, q, defX) => {
    const y = q.y, x0 = -40, x1 = 1960;
    const ls = svgBox(el, '<path d="M' + x0 + " " + y + " H" + x1 + '" stroke="' + col(q.color || "order") + '" stroke-width="24" fill="none" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100"/>', "0 0 1920 1080", 1920, 1080, 0, 0);
    ls.setAttribute("data-layout-allow-overflow", ""); // runs off both edges by design
    const path = ls.querySelector("path");
    let node = null;
    if (q.node != null) {
      node = svgBox(el, '<circle cx="0" cy="0" r="26" fill="' + C.ink + '" stroke="#FFFFFF" stroke-width="9"/>', "-40 -40 80 80", 80, 80, q.node - 40, y - 40);
      S.init(node, { opacity: 0 });
    }
    const R = { el: ls, node, y, pt: { x: q.x == null ? defX : q.x, y: y - 12 }, nodePt: q.node == null ? null : { x: q.node, y } };
    R.draw = (f0, f1) => {
      S.tween(path, f0, f1, { attr: { "stroke-dashoffset": 100 } }, { attr: { "stroke-dashoffset": 0 } }, "sine.inOut");
      if (node) arrive(S, node, Math.round(f0 + ((q.node - x0) / (x1 - x0)) * (f1 - f0)) + 4, "pop", { dur: 8 });
      return R;
    };
    return R;
  };
  const lineOpt = (o, y) => (o.line ? Object.assign({ y }, o.line === true ? {} : o.line) : null);
  // 帶走三句話: S.takeawayCard({ep, header, rows: [..3], marks: [html…], g: 66, margin: 120}) .in(f) .row(i, f)
  // Tiles are never smaller than 64 px glyphs: a row longer than the safe width wraps onto a second line
  // of tiles at a natural break (after ：，、。？ or a space) instead of shrinking.
  reg("takeawayCard", function (S, o) {
    const el = card(S, o, 40), M = o.margin == null ? 120 : o.margin, W = 1920 - 2 * M;
    const ep = mk("div", "cd-ep", el, { left: px(M), top: "86px" }); ep.textContent = o.ep;
    const hd = charLine(el, o.header || "帶走三句話", M - 4, 196, 120);
    const pitch = (g) => Math.round(g * 1.28) + Math.round(g * 0.1);
    const units = (a) => a.reduce((n, ch) => n + (ch === " " ? 0.5 : 1), 0); // a space is a half-tile gap, not a blank tile
    const fits = (g, n) => n * pitch(g) - Math.round(g * 0.1) <= W;
    const longest = Math.max(...o.rows.map((r) => units(Array.from(r))));
    let g = o.g || 66;
    while (g > 64 && !fits(g, longest)) g -= 1; // shrink only down to 64, then wrap
    const tw = Math.round(g * 1.28), th = Math.round(g * 1.6), gap = Math.round(g * 0.1), per = Math.floor((W + gap) / (tw + gap));
    const breakable = (ch) => "：，、。？！；） ".includes(ch);
    const wrap = (chars) => { // → arrays of chars per line
      const out = [];
      let rest = chars.slice();
      while (units(rest) > per) {
        let cap = 0; // how many chars fit in one line of `per` tile units
        while (cap < rest.length && units(rest.slice(0, cap + 1)) <= per) cap++;
        let cut = -1;
        for (let k = cap; k >= Math.ceil(cap * 0.4); k--) if (breakable(rest[k - 1])) { cut = k; break; }
        if (cut < 0) cut = cap;
        out.push(rest.slice(0, cut)); rest = rest.slice(cut);
        while (rest[0] === " ") rest = rest.slice(1);
      }
      out.push(rest);
      return out;
    };
    const lines = o.rows.map((txt) => wrap(Array.from(txt)));
    const nLines = lines.reduce((a, l) => a + l.length, 0);
    const lineGap = o.lineGap == null ? Math.round(g * 0.22) : o.lineGap;
    const free = 1000 - 380 - nLines * th - (nLines - o.rows.length) * lineGap;
    const rowGap = Math.max(36, Math.min(64, Math.floor(free / Math.max(1, o.rows.length - 1))));
    let y = 380;
    const rows = lines.map((ls, i) => {
      const tiles = [];
      ls.forEach((chars, li) => {
        let x = M;
        chars.forEach((ch) => {
          if (ch === " ") { x += (tw + gap) / 2; return; }
          const t = mk("div", "bb-tile", el, { left: px(x), top: px(y), width: px(tw), height: px(th), background: B.FLAP.n.bg, borderRadius: px(g * 0.12) });
          x += tw + gap;
          mk("i", "hinge", t, { top: px(th / 2 - 1), width: px(tw), zIndex: "0" }); // under the glyph: a line over text is an occlusion
          const sp = mk("span", "", t, { position: "absolute", left: "0px", top: "0px", width: px(tw), height: px(th), lineHeight: px(th), textAlign: "center", fontSize: px(g), fontWeight: "900", color: "#FFFFFF", zIndex: "1" });
          sp.textContent = ch;
          S.init(t, { opacity: 0 });
          tiles.push(t);
        });
        if (li === ls.length - 1 && o.marks && o.marks[i]) { const m = B.frag(el, o.marks[i]); m.style.left = px(x + 20); m.style.top = px(y); tiles.push(m); S.init(m, { opacity: 0 }); }
        y += th + (li < ls.length - 1 ? lineGap : rowGap);
      });
      return tiles;
    });
    const H = handle(S, el, { rows, g, tw, th });
    H.in = (f, how) => {
      S.init(el, { opacity: 0 }); S.init([ep].concat(hd.spans), { opacity: 0 });
      arrive(S, el, f, how || "mask", { dur: 12 });
      arrive(S, ep, f + 6, "flip");
      flipChars(S, hd.spans, f + 4);
      return H;
    };
    H.row = (i, f) => { rows[i].forEach((t, j) => arrive(S, t, f + j * 1.4, "flip", { dur: 7 })); return H; };
    return H;
  });
  // 問研發的一句話: S.questionCard({header, lines: [q1, q2], size: 120, margin: 96, fit: "card" | "line", line: true | {y, x}})
  // .in(f, "turn") .type(i, f0, f1). Questions at poster scale: each line is fitted to one line inside the
  // safe margins (16 full-width characters → 108 px); fit "card" gives both lines the same size.
  // line: the order line across the lower third (y 860); H.pt = the point on it where a builder stands
  // 小單 (screen px). With a line the card sits under 小單 (S.under) unless `under: false`.
  reg("questionCard", function (S, o) {
    const lo = lineOpt(o, 860);
    if (lo && o.under == null) o = Object.assign({}, o, { under: true });
    const el = card(S, o, 40), M = o.margin == null ? 96 : o.margin, W = 1920 - 2 * M, size0 = o.size || 120;
    const fitted = (o.lines || []).map((t) => Math.min(size0, Math.floor(W / ems(t))));
    const sizes = o.fit === "line" ? fitted : fitted.map(() => Math.min(...fitted));
    // optional episode badge (ep: "第 1 集"), the tangerine badge of the title and takeaway cards; off by default
    const dy = o.ep ? 88 : 0;
    const epEl = o.ep ? mk("div", "cd-ep", el, { left: px(M), top: "64px" }) : null;
    if (epEl) epEl.textContent = o.ep;
    const hd = charLine(el, o.header || "問研發的一句話", M - 4, 96 + dy, 76);
    mk("i", "bb-abs", el, { left: px(M), top: px(198 + dy), width: "180px", height: "14px", background: C.order });
    let yy = 300 + dy;
    const L = (o.lines || []).map((t, i) => { const l = charLine(el, t, M - 4, yy, sizes[i]); yy += sizes[i] * 1.36; return l; });
    const caret = mk("i", "cd-caret", el, { width: "12px", height: px(Math.max(...sizes, 60) * 1.05) });
    S.init(caret, { opacity: 0 });
    const Lc = lo ? cardLine(S, el, lo, 1560) : null;
    const H = handle(S, el, { lines: L, sizes, pt: Lc ? Lc.pt : null, line: Lc });
    H.in = (f, how) => {
      S.init(hd.spans, { opacity: 0 }); L.forEach((l) => S.init(l.spans, { opacity: 0 }));
      // turns in like a page: the free edge swings in from behind the screen plane (never toward the viewer)
      if (how === "turn" || !how) { S.init(el, { opacity: 0 }); S.set(el, f - 12, { opacity: 1 }); S.tween(el, f - 12, f, { rotationY: 80, transformPerspective: 2400, transformOrigin: "0% 50%" }, { rotationY: 0 }, "expo.out"); }
      else arrive(S, el, f, how);
      if (epEl) arrive(S, epEl, f + 4, "mask", { dur: 8 });
      flipChars(S, hd.spans, f + 2);
      if (Lc && !(lo.auto === false)) Lc.draw(f + 2, f + 26);
      return H;
    };
    // the caret is a pure function of the frame: hidden before the first typed line, then after the last
    // character on screen of the line being typed; it stays at the end of a finished line until the next
    // line starts (or `caretHold` frames after typing, then it hides)
    const typed = [];
    let caretOn = false;
    H.type = (i, f0, f1) => {
      const sp = L[i].spans, n = sp.length;
      const at = sp.map((s, j) => Math.round(lerp(f0, f1, j / Math.max(1, n - 1))));
      sp.forEach((s, j) => S.set(s, at[j], { opacity: 1 }));
      typed.push({ i, f0, f1, at, sp });
      typed.sort((a, b) => a.f0 - b.f0);
      if (!caretOn) {
        caretOn = true;
        S.each((f) => {
          let cur = null;
          for (const t of typed) if (f >= t.f0 - 0.02) cur = t;
          const hold = o.caretHold == null ? Infinity : o.caretHold;
          if (!cur || f > cur.f1 + hold) { caret.style.opacity = "0"; return; }
          let j = 0;
          for (let k = 0; k < cur.at.length; k++) if (f >= cur.at[k] - 0.02) j = k;
          const s = cur.sp[j];
          caret.style.opacity = "1";
          caret.style.height = px(sizes[cur.i] * 1.05);
          caret.style.left = px(s.offsetLeft + L[cur.i].el.offsetLeft + s.offsetWidth + 8);
          caret.style.top = px(L[cur.i].el.offsetTop - 2);
        });
      }
      return H;
    };
    return H;
  });
  // 下一集: S.nextCard({label: "下一集", title, size, margin: 96, split: "auto" | true | false, line: true | {y, node, x, auto},
  // reveal: "mask" | "cut" | "flip"}) .in(f, "wipe"). Characters are revealed by a mask (default) or a cut, never
  // grown: "flip" is the old per-character flip, opt-in only.
  // Without line: title at 120 px (one line when it fits at ≥ 110 px, else split at ｜: the bar becomes the
  // line break). With line: the poster layout — episode line and title line at up to 150 px (both the same
  // size, fitted inside the margins), the order line at two-thirds of the height (y 720) entering from the
  // left, passing one white-ringed station node (x 1480) and running off the right edge; H.pt = a point on
  // the line for 小單 (260 px before the node; keep 小單 ≤ 140 px tall there), H.nodePt = the node.
  reg("nextCard", function (S, o) {
    const withLine = !!o.line;
    const lo = lineOpt(o, 720);
    if (lo && lo.node == null) lo.node = 1480;
    if (o.under == null && lo) o = Object.assign({}, o, { under: true });
    const el = card(S, o, 64), M = o.margin == null ? 96 : o.margin, W = 1920 - 2 * M, size0 = o.size || (withLine ? 150 : 120);
    const one = Math.min(size0, Math.floor(W / ems(o.title)));
    const parts = o.title.split("｜");
    const split = parts.length === 2 && (o.split === true || ((o.split == null || o.split === "auto") && (withLine || one < 110)));
    const lb = mk("div", "cd-ep", el, { left: px(M), top: withLine ? "110px" : "120px", fontSize: "60px", height: "96px", lineHeight: "96px", borderRadius: "48px" }); lb.textContent = o.label || "下一集";
    let lines;
    if (split && withLine) {
      const sz = Math.min(size0, Math.floor(W / ems(parts[0].trim())), Math.floor(W / ems(parts[1].trim())));
      lines = [charLine(el, parts[0].trim(), M - 4, 236, sz), charLine(el, parts[1].trim(), M - 4, 236 + sz * 1.22, sz)];
    } else if (split) {
      const sz = Math.min(size0, Math.floor(W / ems(parts[1])));
      lines = [charLine(el, parts[0].trim(), M - 4, 290, sz), charLine(el, parts[1].trim(), M - 4, 290 + sz * 1.3, sz)];
    } else lines = [charLine(el, o.title, M - 4, withLine ? 280 : 300, one)];
    const tl1 = lines[0];
    const Lc = lo ? cardLine(S, el, lo, lo.node - 260) : null;
    const H = handle(S, el, { title: tl1, lines, split, pt: Lc ? Lc.pt : null, nodePt: Lc ? Lc.nodePt : null, line: Lc });
    H.in = (f, how) => {
      const rv = o.reveal || "mask";
      arrive(S, el, f, how === "wipe" || !how ? "mask" : how, { dur: 12 });
      if (rv === "flip") {
        S.init([lb].concat(...lines.map((l) => l.spans)), { opacity: 0 });
        arrive(S, lb, f + 5, "flip");
        lines.forEach((l, i) => flipChars(S, l.spans, f + 8 + i * 8));
      } else if (rv === "cut") {
        arrive(S, lb, f + 5, "cut");
        lines.forEach((l, i) => arrive(S, l.el, f + 8 + i * 8, "cut"));
      } else {
        arrive(S, lb, f + 8, "mask", { dur: 8 });
        lines.forEach((l, i) => arrive(S, l.el, f + 14 + i * 8, "mask", { dur: 12 }));
      }
      if (Lc && !(lo.auto === false)) Lc.draw(f + 4, f + 30);
      return H;
    };
    return H;
  });

  // ================================================================ glyphs, queue, desk
  // S.glyph(kind, {x, y, size, z, hud}) — x, y = centre. kinds: Object.keys(Bobo.GLYPH)
  reg("glyph", function (S, kind, o) {
    const size = o.size || 96;
    const wrap = mk("div", "bb-abs", S.parent(o), { left: px(o.x - size / 2), top: px(o.y - size / 2), width: px(size), height: px(size), zIndex: String(o.z == null ? 9 : o.z) });
    svgBox(wrap, B.glyphSvg(kind), "-32 -32 64 64", size, size, 0, 0);
    return handle(S, wrap);
  });
  // Queue: tokens (cups) lined up behind a head point on a line. S.queue({line, s, gap, dir: -1, size})
  // .add(f) (a token slides in and lands ON f) .take(f) (the head leaves ON f, the rest close up)
  reg("queue", function (S, o) {
    const line = o.line, gap = o.gap || 80, dir = o.dir || -1, size = o.size || 72;
    const toks = [];
    const Q = { toks };
    Q.add = (f) => {
      const w = mk("div", "bb-abs", S.parent(o), { width: px(size), height: px(size), zIndex: "7" });
      svgBox(w, B.glyphSvg(o.kind || "cup"), "-32 -32 64 64", size, size, 0, 0);
      toks.push({ el: w, add: f, take: Infinity });
      return Q;
    };
    Q.take = (f) => { const t = toks.find((q) => q.take === Infinity && q.add < f); if (t) t.take = f; return Q; };
    S.each((f) => {
      toks.forEach((t) => {
        if (f < t.add - 10 || f >= t.take) { t.el.style.opacity = "0"; return; }
        let slot = 0; // tokens still ahead of this one (closing up smoothly when one is taken)
        toks.forEach((q) => { if (q !== t && q.add < t.add) slot += f < q.take ? 1 : 1 - clamp01((f - q.take) / 8); });
        let s = f > t.take - 8 ? o.s - dir * gap * EASE.in2((f - (t.take - 8)) / 8) * 1.5 : o.s + dir * gap * slot;
        if (f < t.add) s += dir * gap * 4 * (1 - EASE.expo((f - (t.add - 10)) / 10));
        const p = line.at(s);
        t.el.style.opacity = "1";
        t.el.style.transform = "translate(" + (p.x - size / 2).toFixed(1) + "px," + (p.y - size * 0.92).toFixed(1) + "px)";
      });
    });
    return Q;
  });
  // Control desk (departure-board sliders): S.desk({x, y, w, rows: [{name, val, at: 0..1}]}) .slide(i, f0, f1, {at, val})
  reg("desk", function (S, o) {
    const w = o.w || 760, rowH = 120, hh = 40 + o.rows.length * rowH;
    const el = mk("div", "bb-desk", S.parent(o), { left: px(o.x), top: px(o.y), width: px(w), height: px(hh), zIndex: String(o.z == null ? 6 : o.z) });
    const tx0 = 300, tx1 = w - 190;
    const rows = o.rows.map((r, i) => {
      const y = 40 + i * rowH;
      const nm = mk("div", "dk-name", el, { left: "36px", top: px(y + 28), fontSize: "44px" }); nm.textContent = r.name;
      mk("i", "dk-track", el, { left: px(tx0), top: px(y + 45), width: px(tx1 - tx0) });
      const knob = mk("i", "dk-knob", el, { left: px(tx0 - 26), top: px(y + 24), width: "52px", height: "52px" });
      S.init(knob, { x: (r.at || 0) * (tx1 - tx0) });
      const val = mk("div", "dk-val", el, { left: px(tx1 + 30), top: px(y + 28), fontSize: "44px" }); val.textContent = r.val;
      return { knob, val, at: r.at || 0, vals: [val] };
    });
    const H = handle(S, el, { rows });
    H.slide = (i, f0, f1, q) => {
      const R = rows[i];
      S.tween(R.knob, f0, f1, { x: R.at * (tx1 - tx0) }, { x: q.at * (tx1 - tx0) }, "power2.inOut");
      R.at = q.at;
      if (q.val) { const nv = R.val.cloneNode(false); nv.textContent = q.val; el.appendChild(nv); S.init(nv, { opacity: 0 }); const prev = R.vals[R.vals.length - 1]; S.set(prev, f1 - 6, { opacity: 0 }); arrive(S, nv, f1, "flip", { dur: 6 }); R.vals.push(nv); } // old value gone before the new one flips in
      return H;
    };
    return H;
  });
})();
