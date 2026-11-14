/* t1.js — ch01 group T1 (S03T 研發術語：前端), built on the shared Bobo runtime + the 研發術語 kit.
   build.py copies this file to assets/t1.js with the geometry prepended (window.T1_G) and passes the frame
   table F (every frame comes from cues.json or the narration's character times; see build.py). Same rules as
   the library: scene-local frames, a single frame names where a move lands, no clock, no Math.random.
   One-off pictures here (blank web page + pen, the framework skeleton, two phone outlines) use the station
   pictures' language: 3-4 px ink line, flat fills (white, canvas, rule, ink-2; tangerine only on a button). */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, reg = B._reg, G = window.T1_G;
  const { mk, svgBox, px, clamp01, lerp, EASE, arrive, leave, handle } = B;
  const INK = C.ink, INK2 = C.ink2, RULE = C.rule, CANVAS = C.canvas, W = C.white, ORDER = C.order;

  // ---------------------------------------------------------------- pictures
  const S4 = 'stroke="' + INK + '" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';
  // the blank web page (560 x 370): window, top bar with three dots and an address pill, one wobbly line
  const pageSvg = () =>
    '<g ' + S4 + '><rect x="2" y="2" width="556" height="366" rx="18" fill="' + W + '"/><path d="M2 58 H558" fill="none"/>' +
    [32, 60, 88].map((x) => '<circle cx="' + x + '" cy="30" r="8" fill="' + RULE + '" stroke-width="3"/>').join("") +
    '<rect x="120" y="17" width="300" height="26" rx="13" fill="' + CANVAS + '" stroke="' + RULE + '" stroke-width="3"/></g>' +
    '<path class="t1-wob" d="M 70 150 C 96 126, 122 178, 152 148 S 208 122, 238 156 S 298 180, 332 142 S 404 120, 442 156 S 488 174, 506 150" ' +
    'fill="none" stroke="' + INK2 + '" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100"/>';
  // the pen, tip at (0, 0): drawn in viewBox -70 -120 120 130
  const penSvg = () =>
    '<g transform="rotate(32)"><path d="M -11 -96 L 11 -96 L 11 -22 L 0 0 L -11 -22 Z" fill="' + W + '" ' + S4 + '/>' +
    '<path d="M -11 -22 L 11 -22" ' + S4 + ' fill="none"/><path d="M -5 -11 L 0 0 L 5 -11 Z" fill="' + INK + '"/>' +
    '<rect x="-11" y="-112" width="22" height="18" rx="4" fill="' + INK2 + '" ' + S4 + '/></g>';
  // a cup in outline (ink-2, no fill): the photo slots of the menu wireframe, viewBox -60 -70 120 140
  const cupLine = '<g fill="none" stroke="' + INK2 + '" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">' +
    '<path d="M-30 -36 L-24 56 H24 L30 -36 Z"/><path d="M-36 -36 H36"/><path d="M12 -36 L22 -62"/></g>';
  // the ready-made framework (548 x 302): header bar, menu column, three photo slots (the Vortex 茶鋪 menu as a
  // wireframe), caption bars and a tangerine button
  const skelSvg = () => {
    let s = '<rect x="0" y="0" width="548" height="302" rx="10" fill="' + W + '"/>' +
      '<rect x="18" y="14" width="512" height="40" rx="8" fill="' + INK2 + '"/>' +
      '<rect x="18" y="70" width="122" height="216" rx="10" fill="none" stroke="' + RULE + '" stroke-width="4"/>';
    for (let i = 0; i < 4; i++) s += '<rect x="34" y="' + (88 + i * 48) + '" width="90" height="16" rx="8" fill="' + RULE + '"/>';
    for (let i = 0; i < 3; i++) {
      const x = 158 + i * 126;
      s += '<rect x="' + x + '" y="70" width="112" height="132" rx="10" fill="' + CANVAS + '" stroke="' + INK + '" stroke-width="3"/>' +
        '<svg x="' + (x + 22) + '" y="80" width="68" height="112" viewBox="-60 -70 120 140">' + cupLine + "</svg>" +
        '<rect x="' + x + '" y="214" width="92" height="14" rx="7" fill="' + RULE + '"/><rect x="' + x + '" y="236" width="52" height="12" rx="6" fill="' + RULE + '"/>';
    }
    return s + '<rect x="158" y="258" width="364" height="30" rx="15" fill="' + ORDER + '" stroke="' + INK + '" stroke-width="3"/>';
  };
  // a phone outline (130 x 240): iOS (round corners, notch, home bar) or Android (camera dot, three nav marks)
  const phoneSvg = (kind) => {
    const ios = kind === "ios";
    let s = '<rect x="3" y="3" width="124" height="234" rx="' + (ios ? 30 : 16) + '" fill="' + W + '" stroke="' + INK + '" stroke-width="6"/>' +
      '<rect x="18" y="40" width="94" height="14" rx="4" fill="' + INK2 + '"/>';
    for (let i = 0; i < 4; i++) s += '<rect x="' + (18 + (i % 2) * 50) + '" y="' + (64 + Math.floor(i / 2) * 50) + '" width="44" height="44" rx="6" fill="' + RULE + '"/>';
    s += '<rect x="18" y="170" width="94" height="20" rx="10" fill="' + ORDER + '" stroke="' + INK + '" stroke-width="3"/>';
    if (ios) s += '<rect x="45" y="13" width="40" height="11" rx="5.5" fill="' + INK + '"/><rect x="43" y="219" width="44" height="6" rx="3" fill="' + INK + '"/>';
    else s += '<circle cx="65" cy="19" r="6" fill="' + INK + '"/><path d="M38 222 L47 216 L47 228 Z" fill="' + INK2 + '"/>' +
      '<circle cx="65" cy="222" r="5.5" fill="none" stroke="' + INK2 + '" stroke-width="3"/><rect x="83" y="216.5" width="11" height="11" rx="2" fill="none" stroke="' + INK2 + '" stroke-width="3"/>';
    return s;
  };

  // characters of an element appear one by one, the last ON fLast
  function typeOn(S, el, fLast, step) {
    const txt = el.textContent;
    el.textContent = "";
    const sp = Array.from(txt).map((ch) => { const s = mk("span", "", el); s.textContent = ch; return s; });
    sp.forEach((s, i) => { S.init(s, { opacity: 0 }); S.set(s, fLast - (sp.length - 1 - i) * step, { opacity: 1 }); });
  }

  reg("t1Scene", function (S, CUE, F) {
    const YO = G.yO, DY = YO - 12; // 小單 stands on the line (24 px wide)

    // the world: future network, the order line across the lower third (already there when the canvas opens)
    S.future({ x0: -500, y0: -300, x1: 2500, y1: 1400, seed: 33, n: 14 });
    const CUT = S.cutaway({ before: "assets/plates/before.png", after: "assets/plates/after.png" });
    CUT.open(F.open); // the story frame holds as a plate, the flap wipe opens ON F.open, tag 研發術語 ON F.open + 6
    // the order line: a long run for the wide framings and a shorter, identical run (its ends outside the frame) for
    // the page framing, swapped while the camera holds it, so no line SVG reaches more than 120 px past the frame there
    const LA = S.line({ pts: [[-260, YO], [2240, YO]], z: 2 }).full(0);
    const LB = S.line({ pts: [[-6, YO], [1460, YO]], z: 2 }).full(0);
    S.each((f) => { const b = f >= F.cam2b + 2 && f < F.b08 - 22; LA.el.style.visibility = b ? "hidden" : ""; LB.el.style.visibility = b ? "" : "hidden"; });

    // ---- b01 小單 walks in on the line with a blank plate on its head
    S.cam.cut(0, G.cams.open);
    const D = S.dan({ x: -150, y: DY, h: G.danH, seed: 7 });
    D.walk(F.walk0, F.walk1, { x: G.danX, y: DY });
    D.pose(F.lookUp, "curious").look(F.lookUp, 3, -9, 8);
    D.pose(F.hop0 - 8, "neutral").look(F.hop0 - 8, 0, 0, 6);
    D.hop(F.hop0, F.hop1, { x: G.danX, y: DY }, { peak: 40 });
    D.look(F.plant, 10, -3, 6);

    const carrier = mk("div", "bb-abs", S.world, { zIndex: "8" });
    const sg = S.termSign({ zh: "前端", en: "Front end", x: 0, y: 0, size: G.signSize, state: "blank", parent: carrier });
    const W1 = sg.W2, H1 = sg.H2; // a blank plate already has the two-line size
    carrier.style.transformOrigin = px(W1 / 2) + " " + px(H1);
    const dAll = D.el.querySelector(".d-all");
    const RE = /rotate\(([-\d.]+)\) scale\(([-\d.]+) ([-\d.]+)\)/;
    // the top of 小單's cap this frame (its body transform is already set: 小單's renderer runs first)
    const head = (f) => {
      const p = D.pos(f), m = RE.exec(dAll.getAttribute("transform") || "");
      const th = m ? +m[1] : 0, r = G.danH * (m ? +m[3] : 1), a = (th * Math.PI) / 180;
      return { x: p.x + r * Math.sin(a), y: p.y - r * Math.cos(a), th };
    };
    // where the plate leaves the head: top of the hop (hop pose: stretched ×1.1, leaning 6°)
    const p0 = (() => { const p = D.pos(F.toss0), a = (6 * Math.PI) / 180, r = G.danH * 1.1; return { x: p.x + r * Math.sin(a) - W1 / 2, y: p.y - r * Math.cos(a) - 20 - H1, th: 3.6 }; })();
    S.each((f) => {
      let x, y, r;
      if (f < F.toss0) { const h = head(f); x = h.x - W1 / 2; y = h.y - 20 - H1; r = 0.6 * h.th; }
      else if (f < F.plant) {
        const u = (f - F.toss0) / (F.plant - F.toss0);
        x = lerp(p0.x, G.signX, EASE.inOut2(u)); y = lerp(p0.y, G.signY, u) - 150 * 4 * u * (1 - u); r = lerp(p0.th, 0, u) - 16 * Math.sin(Math.PI * u);
      } else { x = G.signX; y = G.signY - 9 * Math.sin(Math.PI * clamp01((f - F.plant) / 7)) * (f < F.plant + 7 ? 1 : 0); r = 0; }
      carrier.style.transform = "translate(" + x.toFixed(2) + "px," + y.toFixed(2) + "px) rotate(" + r.toFixed(2) + "deg)";
    });
    // the station it lands on: node pops on the line, the post draws up
    const node = svgBox(S.world, '<circle r="24" fill="#FFFFFF" stroke="' + ORDER + '" stroke-width="8"/>', "-36 -36 72 72", 72, 72, G.nodeX - 36, YO - 36);
    node.style.zIndex = "5";
    arrive(S, node, F.nodePop, "pop", { dur: 8 });
    S.line({ pts: [[G.nodeX, YO - 24], [G.nodeX, G.signY + H1 - 14]], color: "ink", w: 4, z: 4 }).draw(F.post0, F.post1);

    // ---- b02 the plate flips to the two-line station sign 前端 / Front end; push to the sign
    S.cam.move(F.push0, F.flip, G.cams.sign);
    sg.flip(F.flip, "two");
    D.pose(F.flip, "happy").lean(F.flip, 6, 8).look(F.flip, 9, -4, 6);
    D.pose(F.fe + 18, "neutral").lean(F.fe + 18, 0, 10);

    // ---- b03 a blank web page from the right edge; a pen starts one wobbly line and stops
    S.cam.move(F.cam2a, F.cam2b, G.cams.page);
    const page = mk("div", "bb-abs", S.world, { left: px(G.pageX), top: px(G.pageY), width: px(560 * G.pageK), height: px(370 * G.pageK), zIndex: "6" });
    const pg = mk("div", "bb-abs", page, { width: "560px", height: "370px", transformOrigin: "0px 0px", transform: "scale(" + G.pageK + ")" });
    svgBox(pg, pageSvg(), "0 0 560 370", 560, 370, 0, 0);
    arrive(S, page, F.page, "right", { dist: 1500 });
    const wob = page.querySelector(".t1-wob"), wobL = wob.getTotalLength();
    const pen = svgBox(pg, penSvg(), "-70 -120 120 130", 120, 130, 0, 0);
    pen.style.zIndex = "3";
    const P0 = wob.getPointAtLength(0);
    S.each((f) => {
      const u = B.trap(clamp01((f - (F.page + 1)) / (F.penStop - F.page - 1)), 0.25), drawn = 47 * u;
      wob.setAttribute("stroke-dashoffset", (100 - drawn).toFixed(2));
      wob.style.opacity = f >= F.skel ? "0" : "1";
      const p = drawn > 0.01 ? wob.getPointAtLength((wobL * drawn) / 100) : P0;
      const lift = EASE.inOut2(clamp01((f - F.penLift) / 6));
      pen.style.transform = "translate(" + (p.x - 70 + 6 * lift).toFixed(2) + "px," + (p.y - 120 - 18 * lift).toFixed(2) + "px) rotate(" + (-10 * lift).toFixed(2) + "deg)";
      pen.style.opacity = f < F.skel - 3 ? "1" : "0";
    });
    D.pose(F.page, "curious").look(F.page, 10, -6, 6).lean(F.page, 5, 8);
    D.pose(F.penLift, "squeezed").lean(F.penLift, -3, 6); // a wince: nobody writes it from zero

    // ---- b04 the ready-made framework drops onto the page in one piece; row label 常見的框架
    const skel = mk("div", "bb-abs", pg, { left: "6px", top: "62px", width: "548px", height: "302px", zIndex: "4" });
    svgBox(skel, skelSvg(), "0 0 548 302", 548, 302, 0, 0);
    arrive(S, skel, F.skel, "drop", { dist: 240 });
    D.pose(F.skel + 1, "happy").lean(F.skel, 4, 6).hop(F.skel + 2, F.skel + 14, { x: G.danX, y: DY }, { peak: 26 });
    const ch = S.choices({ x: G.chX, y: G.chY, label: "常見的框架", items: ["React", "Vue", "Angular"], size: 48, labelSize: 44, z: 7 });
    ch.label(F.label);

    // ---- b05–b07 React, Vue, Angular, each on its spoken word; 小單 leans in, is curious at Vue, winces at Angular
    D.pose(F.lean, "curious").lean(F.lean, 9, 10).look(F.lean, 9, -5, 8);
    ch.pop(0, F.react).pop(1, F.vue).pop(2, F.angular);
    D.look(F.react, 11, -4, 5).look(F.vue, 12, -3, 5).lean(F.vue, 13, 6);
    D.pose(F.angular, "squeezed").lean(F.angular, -2, 5).pose(F.angular + 22, "neutral").lean(F.angular + 22, 3, 8);

    // ---- b08 the page leaves, the chips row slides up, two phones rise from the bottom edge onto the line; widen
    leave(S, page, F.b08 - 4, "top", { dist: 900 });
    ch.to(F.b08 - 16, F.b08 + 2, { x: G.chUpX - G.chX, y: G.chUp - G.chY }, "power3.inOut");
    S.cam.move(F.b08 - 20, F.b08 + 6, G.cams.wide);
    const phoneStation = (x, name, kind, f) => {
      const grp = mk("div", "bb-abs", S.world, { zIndex: "6" });
      const st = S.station({ name, x, y: YO, line: "order", sign: 48, pic: false, parent: grp, hidden: false });
      const ph = svgBox(grp, phoneSvg(kind), "0 0 130 240", 130, 240, x - 65, YO - 24 - 10 - 240);
      arrive(S, grp, f, "bottom", { dist: 760 });
      return { st, ph: handle(S, ph), plate: handle(S, st.plate) };
    };
    const IOS = phoneStation(G.iosX, "iOS", "ios", F.b08);
    const AND = phoneStation(G.andX, "Android", "android", F.b08 + 5);
    D.pose(F.b08 + 2, "alarmed").pose(F.b08 + 20, "neutral").lean(F.b08 + 20, 2, 8);
    [[IOS, F.ios], [AND, F.android]].forEach(([P, f]) => { P.st.light(f); P.ph.pulse(f, { s: 1.06 }); P.plate.pulse(f + 3, { s: 1.06 }); });
    D.look(F.ios, 9, 1, 5).look(F.android, 11, 1, 5);

    // ---- b09–b11 Vortex 參考 docks at the right; 網頁版 and 手機 App tiles (names typed on); Browser & App
    const vp = S.vortexPlate({ layout: "stack", size: 52, logo: 40, x: G.vpX, y: G.vpY });
    vp.in(F.vp, "right");
    D.look(F.vp, 12, -4, 6).lean(F.vp, 6, 8);
    D.pose(F.vortex, "happy").hop(F.vortex + 2, F.vortex + 14, { x: G.danX, y: DY }, { peak: 22 });
    const t1 = S.awsTile({ icons: ["res-client"], name: "網頁版", size: 56, x: G.vpX, y: G.t1Y });
    t1.snap(F.t1 - 8, { from: "right" });
    typeOn(S, t1.el.querySelector("b"), F.t1, 2);
    const t2 = S.awsTile({ icons: ["res-mobile"], name: "手機 App", size: 56, x: G.vpX, y: G.t2Y });
    t2.snap(F.t2 - 9, { from: "right" });
    typeOn(S, t2.el.querySelector("b"), F.t2, 1.4);
    S.each((f) => { const h = f >= F.cam2b + 2 && f < F.b08 - 22; [vp.el, t1.el, t2.el].forEach((e) => { e.style.visibility = h ? "hidden" : ""; }); });
    S.text({ text: "Browser & App", x: G.vpX, y: G.capY, size: 48, weight: 900, color: "ink" }).in(F.cap, "mask");
    D.look(F.t1, 12, 0, 5).look(F.t2, 12, 2, 5).pose(F.cap, "neutral").lean(F.cap, 2, 8);
    D.pose(F.suoyi, "curious").look(F.suoyi, 8, -7, 8).lean(F.suoyi, 6, 10);

    // ---- b12 研發 says 這個要改 React: the speech mark drops from the top edge, React lights, a line ties it to 前端
    const bub = S.bubble({ html: '<span style="display:inline-block;background:' + INK + ";color:" + W + ';border-radius:8px;padding:3px 14px 5px;margin-right:18px;font-size:44px">研發</span>這個要改 React',
      x: G.bubX, y: G.bubY, size: 48, tail: [-22, 48], z: 10 });
    const tail = bub.el.querySelector("svg"); // the kit draws the tail under the box: turn it to point up at the chip
    tail.style.top = "3px"; tail.style.transformOrigin = "0px 0px"; tail.style.transform = "scaleY(-1)";
    bub.in(F.bub, "top", { dist: 640 });
    ch.light(0, F.light);
    S.line({ pts: G.tie, color: "ink", w: 6, r: 28, z: 6 }).draw(F.tie0, F.tie1);
    D.look(F.bub, 9, -8, 6);

    // ---- b13 小單 points at the sign, happy; the term card peeks in at the bottom, 前端 lit (Browser & App); pull back
    D.pose(F.b13 - 4, "happy").lean(F.b13 - 4, 14, 8).look(F.b13 - 4, 11, -2, 6);
    D.hop(F.b13 + 2, F.b13 + 14, { x: G.danX, y: DY }, { peak: 30 });
    D.blink(F.blink).lean(F.blink + 8, 4, 12);
    S.cam.move(F.pull0, F.pull1, G.cams.end);
    const K = S.termCard({ filled: ["browser-app"], hud: true });
    K.peek(F.b13, { s: 0.5, x: 120 }).light("前端", F.lit);

    // ---- b14 (pad) the flap wipe closes onto the story's next frame, whole ON the last frame
    CUT.close(F.close);
  });
})();
