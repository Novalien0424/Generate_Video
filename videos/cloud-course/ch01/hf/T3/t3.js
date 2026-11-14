/* t3.js — ch01 group T3 (S09T 研發術語：路上的三個名字), built on the shared Bobo runtime + the 研發術語 kit.
   build.py copies this file to assets/t3.js with the geometry prepended (window.T3_G) and passes the frame
   table F (every frame comes from cues.json or the narration's character times; see build.py). Same rules as
   the library: scene-local frames, a single frame names where a move lands, no clock, no Math.random.
   One-off pictures (firewall gate, login booth, CDN depots, marked parcels, the return arrow) use the station
   pictures' language: 3-4 px ink line, flat fills; red only for the struck parcels. */
(function () {
  "use strict";
  const B = window.Bobo, C = B.C, reg = B._reg, G = window.T3_G;
  const { mk, sv, svgBox, px, clamp01, lerp, EASE, arrive, leave, handle } = B;
  const INK = C.ink, INK2 = C.ink2, RULE = C.rule, CANVAS = C.canvas, W = C.white, BLUE = C.blue, RED = C.red, MILK = C.milk;
  const S4 = 'stroke="' + INK + '" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"';

  // ---------------------------------------------------------------- pictures
  // the firewall gate (150 wide): a grille that can lift into its beam, between two posts
  const grilleSvg = (h) => {
    let s = '<g stroke="' + INK + '" stroke-width="6" stroke-linecap="round" fill="none">';
    [38, 57, 75, 93, 112].forEach((x) => { s += '<path d="M' + x + " 26 V" + (h - 16) + '"/>'; });
    [0.3, 0.62].forEach((k) => { s += '<path d="M24 ' + Math.round(h * k) + " H126" + '"/>'; });
    s += "</g>";
    [38, 57, 75, 93, 112].forEach((x) => { s += '<path d="M' + (x - 6) + " " + (h - 18) + " L" + x + " " + (h - 4) + " L" + (x + 6) + " " + (h - 18) + ' Z" fill="' + INK + '"/>'; });
    return s;
  };
  const gateFrameSvg = (h) => '<g ' + S4 + '><rect x="2" y="2" width="20" height="' + (h - 4) + '" rx="4" fill="' + INK2 + '"/>' +
    '<rect x="128" y="2" width="20" height="' + (h - 4) + '" rx="4" fill="' + INK2 + '"/><rect x="2" y="2" width="146" height="28" rx="5" fill="' + INK + '"/></g>';
  // the login booth (150 x 164): milk-tea roof, white body, a window and its ledge
  const boothSvg = () => '<g ' + S4 + '><path d="M4 34 L146 34 L134 6 L16 6 Z" fill="' + MILK + '"/>' +
    '<rect x="14" y="34" width="122" height="128" fill="' + W + '"/><rect x="30" y="52" width="90" height="56" rx="6" fill="' + CANVAS + '"/>' +
    '<rect x="22" y="108" width="106" height="12" rx="4" fill="' + MILK + '"/></g>' +
    '<path d="M40 136 H110 M40 150 H88" stroke="' + RULE + '" stroke-width="6" stroke-linecap="round" fill="none"/>';
  // a CDN depot on the photo line (92 x 92): a small box with the line's blue band and a shelf
  const depotSvg = '<path d="M4 16 Q4 4 16 4 H76 Q88 4 88 16 V24 H4 Z" fill="' + BLUE + '"/>' +
    '<rect x="4" y="4" width="84" height="84" rx="12" fill="none" ' + S4 + '/><path d="M14 76 H78" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>';
  // malicious traffic: a parcel struck with a red cross
  const parcelSvg = B.glyphSvg("parcel") + '<path d="M-17 -13 L17 21 M17 -13 L-17 21" stroke="' + RED + '" stroke-width="7" stroke-linecap="round"/>';
  // the return arrow (points along +x; rotated to the track's direction)
  const chevron = '<path d="M -14 -17 L 16 0 L -14 17 Z" fill="' + INK + '" stroke="' + W + '" stroke-width="4" stroke-linejoin="round"/>';

  // ---------------------------------------------------------------- helpers
  const hideFrom = (S, el, f) => S.each((ff) => { el.style.visibility = ff >= f ? "hidden" : ""; });
  // a bulge travels once along a line's whole length over [f0, f1]
  function pulseLine(S, L, f0, f1) {
    const p = sv("path", { d: L.path.getAttribute("d"), stroke: L.path.getAttribute("stroke"), "stroke-width": L.w + 18, fill: "none",
      "stroke-dasharray": "150 100000", "stroke-dashoffset": 150, opacity: 0 }, L.el);
    S.each((f) => {
      const on = f >= f0 && f <= f1;
      p.setAttribute("opacity", on ? "1" : "0");
      if (on) p.setAttribute("stroke-dashoffset", (150 - EASE.inOut2((f - f0) / (f1 - f0)) * (L.L + 150)).toFixed(1));
    });
  }
  // the characters of an element as spans (returns them, all visible)
  const charSpans = (el) => { const t = el.textContent; el.textContent = ""; return Array.from(t).map((ch) => { const s = mk("span", "", el); s.textContent = ch; if (ch === " ") s.style.width = "0.3em"; return s; }); };

  reg("t3Scene", function (S, CUE, F) {
    const CAM = G.cams, YO = G.yO, YR = G.yR, YB = G.yB, DY = YO - 12;
    S.cam.cut(0, CAM.wide);
    S.future({ x0: -800, y0: -500, x1: 3300, y1: 2400, seed: 41, n: 26 });
    const CUT = S.cutaway({ before: "assets/plates/before.png", after: "assets/plates/after.png" });
    CUT.open(F.open);

    // ---------------- b01 the schematic of the map just used (already drawn when the canvas opens)
    const OUT = S.line({ pts: [[G.XL, YO], [G.xDB, YO]], z: 3 }).full(0);
    const RET = S.line({ pts: [[G.xBE, YO], [G.xBE - 120, YR], [G.XL, YR]], z: 3 }).full(0);
    const BL = S.line({ pts: [[G.XL, YB], [G.xST, YB]], color: "photo", z: 3 }).full(0);
    const ph = S.phone({ x: G.ph.x, y: G.ph.y, h: G.ph.h, screen: "menu", z: 6 });
    for (let i = 0; i < 4; i++) S.init(ph.part("menu.photo" + i + ".art"), { opacity: 0 }); // photos not loaded yet
    const feW = mk("div", "bb-abs", S.world, { left: px(G.fe.x), top: px(G.fe.y), zIndex: "7" });
    B.plateEl(feW, "前端", 56, "order").style.position = "relative";
    mk("i", "bb-post", S.world, { left: px(G.fe.x + 14), top: px(G.ph.y + G.ph.h - 6), height: px(G.fe.y - G.ph.y - G.ph.h + 6), zIndex: "5" });
    const st = (o) => S.station(Object.assign({ sign: 56, z: 5, hidden: false, pic: { w: 300 } }, o));
    const BE = st({ kind: "bar", name: "後端", x: G.xBE, y: YO, line: "order" });
    const DB = st({ kind: "ledger", name: "資料庫", x: G.xDB, y: YO, line: "order", plate: { dx: -220 } });
    const STO = st({ kind: "stock", name: "儲存空間", x: G.xST, y: YB, line: "photo", pic: { w: 240, dy: -90 }, plate: { side: "above", dx: -277 } });
    const D = S.dan({ x: G.dan.x, y: DY, h: G.dan.h, pose: "wrapped", seed: 12 });
    D.hop(F.hi0, F.hi0 + 12, { x: G.dan.x, y: DY }, { peak: 26 });

    // camera: one move per beat that asks for it; never overlapping
    S.cam.move(F.cam1a, F.b02, CAM.phoneEnd);
    S.cam.move(F.cam2a, F.b03, CAM.resp);
    S.cam.move(F.cam3a, F.cam3b, CAM.wide);
    S.cam.move(F.cam4a, F.b05, CAM.photo);
    S.cam.move(F.cam5a, F.cam5b, CAM.wide);
    S.cam.move(F.cam6a, F.b09, CAM.cdn);
    S.cam.move(F.cam7a, F.cam7b, CAM.door, { blur: true });
    S.cam.move(F.cam8a, F.cam8b, CAM.booth);
    S.cam.move(F.cam9a, F.cam9b, CAM.both);
    S.cam.move(F.cam10a, F.cam10b, CAM.card);
    const post = (x, y0, y1, fa, fb, z) => S.line({ pts: [[x, y0], [x, y1]], color: "ink", w: 4, z: z == null ? 4 : z }).draw(fa, fb);

    // ---------------- b02 小單 (the 請求 parcel) gets its sign: 請求 / Request
    const rqPost = post(G.req.post, DY + 2, G.req.y + 160, F.post1a, F.post1b);
    const RQ = S.termSign({ zh: "請求", en: "Request", x: G.req.x, y: G.req.y, size: 74, state: "two" });
    RQ.in(F.b02, "flip");
    D.look(F.b02 - 6, -2, -9, 6).hop(F.req, F.req + 12, { x: G.dan.x, y: DY }, { peak: 30 });

    // ---------------- b03 on the return track: 回覆 / Response; an arrow runs back to the phone
    const rsPost = post(G.res.post, YR + 12, G.res.y + 8, F.post2a, F.post2b);
    const RS = S.termSign({ zh: "回覆", en: "Response", x: G.res.x, y: G.res.y, size: 74, state: "two" });
    RS.in(F.b03, "flip");
    const arrow = svgBox(S.world, chevron, "-26 -26 52 52", 52, 52, 0, 0);
    arrow.style.zIndex = "6";
    const sEnd = RET.L - (G.ph.x + 369 + 40 - G.XL);
    S.each((f) => {
      const s = 40 + B.trap(clamp01((f - F.arrow0) / (F.b03 - F.arrow0)), 0.25) * (sEnd - 40), p = RET.at(s);
      arrow.style.opacity = f >= F.arrow0 && f < F.signsOut ? "1" : "0";
      arrow.style.transform = "translate(" + (p.x - 26).toFixed(1) + "px," + (p.y - 26).toFixed(1) + "px) rotate(" + ((Math.atan2(p.ty, p.tx) * 180) / Math.PI).toFixed(1) + "deg)";
    });
    D.look(F.b03 - 4, 9, 4, 6);

    // ---------------- b04 both lines pulse once along their length; 小單 unwraps and looks down the line; pull back
    pulseLine(S, OUT, F.b04, F.pulse1); pulseLine(S, RET, F.b04 + 4, F.pulse1 + 4); pulseLine(S, BL, F.b04, F.pulse1);
    D.pose(F.b04, "neutral").hop(F.b04 + 2, F.b04 + 14, { x: G.dan.x, y: DY }, { peak: 34 }).look(F.b04 + 16, 11, 0, 6).lean(F.b04 + 16, 5, 8);
    D.pose(F.names, "curious").look(F.names, 4, -11, 8).lean(F.names, 0, 8);

    // ---------------- b05 the photo line lights, the order line dims; the two signs fold away; rise to the photo line
    const DIM = 0.5;
    S.each((f) => {
      const d = EASE.inOut2(clamp01((f - F.dim0) / (F.b05 - F.dim0))) * (1 - EASE.inOut2(clamp01((f - (F.b10 - 10)) / 10)));
      [OUT, RET].forEach((L) => L.path.setAttribute("opacity", (1 - (1 - DIM) * d).toFixed(3)));
    });
    pulseLine(S, BL, F.b05, F.pulse2);
    STO.light(F.b05);
    [BE, DB].forEach((stn) => {
      const pst = stn.el.querySelector(".bb-post");
      stn.unplate(F.cam4a);
      arrive(S, stn.plateBox, F.b10, "flip", { dur: 9 }); S.init(stn.plateBox, { opacity: 1 });
      S.set(pst, F.b10 - 7, { opacity: 1 });
    });
    RQ.out(F.signsOut, "flip"); RS.out(F.signsOut + 4, "flip");
    hideFrom(S, rqPost.el, F.signsOut); hideFrom(S, rsPost.el, F.signsOut + 4);

    // ---------------- b06 a stop pops on the photo line; its sign flips: CDN / 內容傳遞網路
    const CDN = S.station({ name: "CDN", x: G.cdn.x, y: YB, line: "photo", sign: 76, pic: false, plate: { side: "above", dy: 71 }, z: 6 });
    CDN.pop(F.cdnPop);
    const CS = S.termSign({ station: CDN, en: "內容傳遞網路" });
    CS.flip(F.b06);
    CDN.light(F.cdnWord);
    D.look(F.b06, 8, -10, 6);

    // ---------------- b07 the tea photo copies itself from the shelves to three depots along the line; widen
    const depots = G.depots.map((x, i) => {
      const el = svgBox(S.world, depotSvg, "0 0 92 92", 92, 92, x - 46, YB - 46);
      el.style.zIndex = "5";
      arrive(S, el, F.dep[i], "pop", { dur: 8 });
      return el;
    });
    const copies = G.depots.map((x, i) => {
      const el = svgBox(S.world, B.glyphSvg("photo"), "-32 -32 64 64", 64, 64, 0, 0);
      el.style.zIndex = "7";
      return { el, x, land: F.cpLand[i] };
    });
    const shelfY = YB - 150; // the storage picture's middle shelf
    S.each((f) => copies.forEach((c) => {
      c.el.style.opacity = f >= F.cp0 ? "1" : "0";
      let x, y, s;
      if (f < c.land) { const u = clamp01((f - F.cp0) / (c.land - F.cp0)); x = lerp(G.xST, c.x, u); y = lerp(shelfY, YB, EASE.out2(clamp01((f - F.cp0) / 6))); s = 1; }
      else { const t = f - c.land; x = c.x; y = YB - 2 - 10 * Math.exp(-t / 3) * Math.abs(Math.sin(t * 0.8)); s = 0.72; }
      c.el.style.transform = "translate(" + (x - 32).toFixed(1) + "px," + (y - 32).toFixed(1) + "px) scale(" + s + ")";
    }));
    D.pose(F.cp0, "curious").look(F.cp0, 6, -10, 6);

    // ---------------- b08 the menu photos fill at once from the nearest depot (a short hop)
    const hopEl = svgBox(S.world, B.glyphSvg("photo"), "-32 -32 64 64", 64, 64, 0, 0);
    hopEl.style.zIndex = "8";
    const tgt = ph.pt("menu.photo0");
    S.each((f) => {
      const on = f >= F.hop0 && f < F.b08;
      hopEl.style.opacity = on ? "1" : "0";
      if (!on) return;
      const u = (f - F.hop0) / (F.b08 - F.hop0);
      hopEl.style.transform = "translate(" + (lerp(G.depots[2], tgt.x, EASE.inOut2(u)) - 32).toFixed(1) + "px," + (lerp(YB, tgt.y, u) - 170 * 4 * u * (1 - u) - 32).toFixed(1) + "px) scale(" + lerp(0.72, 1.3, u).toFixed(3) + ")";
    });
    for (let i = 0; i < 4; i++) { S.set(ph.part("menu.photo" + i + ".art"), F.b08, { opacity: 1 }); handle(S, ph.part("menu.photo" + i)).pulse(F.b08 + 2 * i, { s: 1.08 }); }
    D.pose(F.b08 + 2, "happy").hop(F.b08 + 4, F.b08 + 16, { x: G.dan.x, y: DY }, { peak: 26 });

    // ---------------- b09 AWS calls its CDN CloudFront: the tile lands beside the CDN stop
    CS.pulse(F.cdnWord2, { s: 1.05 });
    const CF = S.awsTile({ id: "cloudfront", second: "CDN", x: G.cf.x, y: G.cf.y, z: 8 });
    CF.snap(F.b09, { from: "top", dist: 640 });

    // ---------------- b10 the order line lights again; two marked parcels come out beside 小單; pan to the door
    const parcels = G.parcels.map((x) => {
      const el = svgBox(S.world, parcelSvg, "-40 -40 80 80", 96, 96, 0, 0);
      el.style.zIndex = "5";
      el.setAttribute("data-layout-allow-orbit", ""); // it tumbles about its own centre while it falls away
      return { el, x };
    });
    const gx = G.gate.x, gface = gx - G.gate.w / 2 - 34;
    S.each((f) => parcels.forEach((p, i) => {
      const a = F.par0 + 4 * i, hit = i ? F.hit2 : F.b12, y0 = DY - 38;
      let x = 300, y = y0, r = 0, vis = f >= a && f < hit + 32;
      if (f < F.b10 + 4 * i) x = lerp(300, p.x, EASE.out3(clamp01((f - a) / 15)));
      else if (f < hit - 16) { x = p.x; y = y0 - 4 * Math.abs(Math.sin((f - a) * 0.35)); }
      else if (f < hit) { x = lerp(p.x, gface, EASE.in2((f - (hit - 16)) / 16)); }
      else if (f < hit + 12) { const u = (f - hit) / 12; x = lerp(gface, gface - 110, EASE.out2(u)); y = y0 - 70 * Math.sin(Math.PI * u * 0.6); r = -22 * u; }
      else { const u = (f - hit - 12) / 20; x = gface - 110 - 40 * u; y = y0 - 70 * Math.sin(Math.PI * 0.6) + 640 * u * u; r = -22 - 70 * u; }
      p.el.style.opacity = vis ? "1" : "0";
      p.el.style.transform = "translate(" + (x - 48).toFixed(1) + "px," + (y - 48).toFixed(1) + "px) rotate(" + r.toFixed(1) + "deg)";
    }));
    D.pose(F.b10 - 6, "curious").look(F.b10 - 6, 11, -2, 6).lean(F.b10 - 6, 4, 8);

    // ---------------- b11 the firewall gate drops across the line in front of 後端; its sign 防火牆 / Firewall
    const gh = G.gate.bot - G.gate.top;
    const gate = mk("div", "bb-abs", S.world, { left: px(gx - G.gate.w / 2), top: px(G.gate.top), width: px(G.gate.w), height: px(gh), zIndex: "6", overflow: "hidden" });
    const grille = mk("div", "bb-abs", gate, { width: px(G.gate.w), height: px(gh) });
    svgBox(grille, grilleSvg(gh), "0 0 150 " + gh, 150, gh, 0, 0);
    svgBox(gate, gateFrameSvg(gh), "0 0 150 " + gh, 150, gh, 0, 0);
    arrive(S, gate, F.b11, "top", { dist: 1100 });
    const gPost = post(gx, G.gate.bot - 6, G.gsign.y + 8, F.b11 + 1, F.b11 + 5, 2);
    const GS = S.termSign({ zh: "防火牆", en: "Firewall", x: G.gsign.x, y: G.gsign.y, size: 56, state: "two" });
    GS.in(F.gsign, "flip");
    D.pose(F.b11, "alarmed").pose(F.b11 + 16, "curious");

    // ---------------- b12 the marked parcels bounce off the gate; the gate lifts for 小單, who walks through
    D.pose(F.b12, "squeezed").pose(F.hit2 + 10, "neutral");
    S.tween(grille, F.lift0, F.lift1, { y: 0 }, { y: -(gh - 30) }, "power3.out");
    S.tween(grille, F.lower0, F.lower1, { y: -(gh - 30) }, { y: 0 }, "back.out(1.2)");
    D.walk(F.walk0, F.walk1, { x: G.danIn, y: DY }).pose(F.walk1 + 2, "happy").look(F.walk1 + 2, -9, -2, 6).lean(F.walk1 + 2, -4, 8);

    // ---------------- b13 the gate is called WAF on the Vortex diagram: tile + small Vortex 參考 mark
    const WF = S.awsTile({ id: "waf", second: "防火牆", x: G.waf.x, y: G.waf.y, z: 8 });
    WF.snap(F.b13, { from: "top", dist: 620 });
    const VM = S.vortexMark({ x: G.mark.x, y: G.mark.y });
    VM.in(F.mark, "mask"); VM.out(F.vpOut, "mask");
    D.look(F.b13, -10, -8, 6).pose(F.b13, "curious");

    // ---------------- b14 the gate sign's second line retypes: Firewall → Web Application Firewall (W, A, F light)
    const GS2 = S.termSign({ zh: "防火牆", en: "Web Application Firewall", x: G.gsign.x, y: G.gsign.y, size: 56, state: "two" });
    S.init(GS2.el, { opacity: 0 });
    const ea = charSpans(GS.faces.two.querySelector("s")), eb = charSpans(GS2.faces.two.querySelector("s"));
    ea.forEach((sp, i) => S.set(sp, F.erase0 + (ea.length - 1 - i), { opacity: 0 }));
    S.set(GS.el, F.ret1, { opacity: 0 }); S.set(GS2.el, F.ret1, { opacity: 1 });
    const dw = (GS2.W2 - GS.W2).toFixed(1);
    S.tween(GS2.faces.two, F.ret1, F.ret1 + 6, { clipPath: "inset(0px " + dw + "px 0px 0px round 10px)" }, { clipPath: "inset(0px 0px 0px 0px round 10px)" }, "expo.out");
    const step = (F.b14 - F.type0) / (eb.length - 1);
    eb.forEach((sp, i) => { S.init(sp, { opacity: 0 }); S.set(sp, F.type0 + i * step, { opacity: 1 }); if (i === 0 || i === 4 || i === 16) S.set(sp, F.type0 + i * step, { color: C.order }); });
    D.look(F.type0, -6, 9, 8).pose(F.b14 + 4, "happy").blink(F.b14 + 40);

    // ---------------- b15 a login booth pops just inside the gate; the gate sign folds away; push in
    GS2.out(F.gsOut, "flip"); hideFrom(S, gPost.el, F.gsOut);
    const by = DY - G.booth.h;
    const node = svgBox(S.world, '<circle r="24" fill="#FFFFFF" stroke="' + C.order + '" stroke-width="8"/>', "-36 -36 72 72", 72, 72, G.booth.x - 36, YO - 36);
    node.style.zIndex = "5";
    arrive(S, node, F.b15 - 4, "pop", { dur: 8 });
    const booth = mk("div", "bb-abs", S.world, { left: px(G.booth.x - G.booth.w / 2), top: px(by), width: px(G.booth.w), height: px(G.booth.h), zIndex: "6" });
    svgBox(booth, boothSvg(), "0 0 150 164", 150, 164, 0, 0);
    arrive(S, booth, F.b15, "pop", { dur: 9, from: 1.5 });
    D.pose(F.b15, "curious").look(F.b15, 10, -3, 6).lean(F.b15, 6, 8);

    // ---------------- b16 its sign: 登入 / 身分驗證 Authentication
    const bPost = post(G.booth.x, YO + 24, G.bsign.y + 8, F.bpost0, F.bpost1, 2);
    const BS = S.termSign({ zh: "登入", en: "身分驗證 Authentication", x: G.bsign.x, y: G.bsign.y, size: 56, state: "two" });
    BS.in(F.b16, "flip");
    D.look(F.look16, 9, 9, 8).pose(F.look16, "neutral");

    // ---------------- b17 the booth asks 你是誰？; step badge ② (on 第二步); 小單 holds up a pass
    S.step({ n: 2, x: G.badge.x, y: G.badge.y, size: 100, z: 9 }).drop(F.step2);
    const QB = S.bubble({ html: Array.from("你是誰？").map((ch) => "<span>" + ch + "</span>").join(""), x: G.bubble.x, y: G.bubble.y, size: 48, tail: [-64, 92], z: 10 });
    QB.pop(F.qBox);
    QB.box.querySelectorAll("span").forEach((sp, i) => { S.init(sp, { opacity: 0 }); S.set(sp, F.b17 - (3 - i) * 2, { opacity: 1 }); });
    QB.out(F.bubOut, "flip");
    const pass = mk("div", "bb-abs", S.world, { zIndex: "9" }), passIn = mk("div", "bb-abs", pass, { width: "92px", height: "92px" });
    svgBox(passIn, B.glyphSvg("card"), "-32 -32 64 64", 92, 92, 0, 0);
    arrive(S, passIn, F.b17, "flipUp", { dur: 9 });
    leave(S, passIn, F.b19 - 6, "flip");
    S.tick({ x: 70, y: 66, size: 48, disc: "order", parent: passIn, z: 2 }).draw(F.stamp);
    const win = { x: G.booth.x, y: by + 80 };
    S.each((f) => {
      const p = D.pos(f), hx = p.x, hy = p.y - G.dan.h - 58;
      let x = hx, y = hy, s = 1, vis = 1;
      if (f >= F.pass0 && f < F.b18) { const u = EASE.inOut2((f - F.pass0) / (F.b18 - F.pass0)); x = lerp(hx, win.x, u); y = lerp(hy, win.y, u) - 40 * Math.sin(Math.PI * u); s = lerp(1, 0.55, u); }
      else if (f >= F.b18 && f < F.pass2) vis = 0;
      else if (f >= F.pass2 && f < F.pass3) { const u = EASE.inOut2((f - F.pass2) / (F.pass3 - F.pass2)); x = lerp(win.x, hx, u); y = lerp(win.y, hy, u) - 40 * Math.sin(Math.PI * u); s = lerp(0.55, 1, u); }
      pass.style.visibility = vis ? "" : "hidden";
      pass.style.transform = "translate(" + (x - 46).toFixed(1) + "px," + (y - 46).toFixed(1) + "px) scale(" + s.toFixed(3) + ")";
    });
    D.pose(F.b17, "happy").look(F.b17, 0, -9, 6).lean(F.b17, 0, 6);
    D.pose(F.pass0, "waiting").look(F.pass0, 10, -2, 6).pose(F.stamp, "happy").hop(F.stamp + 2, F.stamp + 14, { x: G.danIn, y: DY }, { peak: 26 });

    // ---------------- b19 Vortex uses Cognito: the plate (on "Vortex"), then the tile lands on the booth
    const VP = S.vortexPlate({ x: G.vplate.x, y: G.vplate.y });
    VP.in(F.vortex, "right"); VP.out(F.vpOut, "right");
    const CG = S.awsTile({ id: "cognito", x: G.cog.x, y: G.cog.y, z: 8 });
    CG.snap(F.b19, { from: "right" });
    D.look(F.vortex, 10, -9, 6).pose(F.b19 + 2, "happy");
    BS.out(F.bsOut, "flip"); hideFrom(S, bPost.el, F.bsOut);

    // ---------------- b20 pull back: every tile of the episode flies from its place to its slot on the card
    const K = S.termCard({ x: G.card.x, y: G.card.y });
    S.each((f) => { K.outer.style.visibility = f < F.cam9a - 4 ? "hidden" : ""; });
    const PHC = { x: G.ph.x + 184, y: G.ph.y + G.ph.h / 2 }, BEP = { x: G.xBE, y: YO }, DBP = { x: G.xDB, y: YO }, STP = { x: G.xST, y: YB };
    const src = { "browser-app": PHC, cloudfront: CF, waf: WF, eks: BEP, ecs: BEP, lambda: BEP, aurora: DBP, dynamodb: DBP, s3: STP, cognito: CG };
    Object.keys(src).forEach((id, i) => {
      K.fill(id, F.fill[i], { from: src[id], dur: 14, line: true });
      const el = K.tile(id).el, f0 = F.fill[i] - 14; // in flight it crosses other names for 14 frames (as the kit's fill)
      S.each((f) => { if (f >= f0 && f < F.fill[i]) el.setAttribute("data-layout-allow-overlap", ""); else el.removeAttribute("data-layout-allow-overlap"); });
    });
    // while the camera is pulled back the card is texture, as the kit treats a card below 0.75 scale
    S.each((f) => { if (f >= F.cam9a && f < F.cam10b) K.outer.setAttribute("data-layout-ignore", ""); else K.outer.removeAttribute("data-layout-ignore"); });
    D.pose(F.hopC0 - 4, "happy").hop(F.hopC0, F.hopC1, { x: G.danCard.x, y: G.danCard.y - 12 }, { peak: 420 });
    const stub = S.line({ pts: [[G.card.x + 1610, G.danCard.y], [G.card.x + 2080, G.danCard.y]], z: 3 }).draw(F.stub0, F.stub1);

    // ---------------- b21 the title plate flips down: 簡化的雲端架構圖 + Vortex 參考・AWS
    K.title(F.b21);
    D.look(F.b21, -11, -6, 6).hop(F.b21 + 3, F.b21 + 15, { x: G.danCard.x, y: G.danCard.y - 12 }, { peak: 30 });

    // ---------------- b22 the empty slots pulse; tag 第 2 集 on the 訊息 column; push in on it
    K.pulseEmpty(F.b22);
    const hd = K.headAt("訊息", F.b22);
    S.tag({ text: "第 2 集", x: hd.x + hd.w - 170, y: hd.y + hd.h + 4, size: 44, len: 34, z: 12 }).in(F.tag, "flip");
    D.pose(F.b22, "curious").look(F.b22, -11, 4, 6).lean(F.b22, -6, 8);
    D.pose(F.bu, "happy").lean(F.bu, 0, 8).blink(F.bu + 20);

    // ---------------- while the camera holds the door framing (it holds the sampled midpoint frame), the long line runs
    // give way to identical shorter runs and the off-camera stations/depot are hidden: nothing visible changes, and no SVG
    // reaches more than 120 px past the frame there
    const OUTs = S.line({ pts: [[G.XL, YO], [1740, YO]], z: 3 }).full(0);
    const RETs = S.line({ pts: [[1740, YR], [G.XL, YR]], z: 3 }).full(0);
    const BLs = S.line({ pts: [[G.XL, YB], [1740, YB]], color: "photo", z: 3 }).full(0);
    const far = [BE.el, DB.el, STO.el, depots[0], copies[0].el, stub.el, CF.el];
    S.each((f) => {
      const g = f > F.cam7b && f < F.cam8a;
      [OUT, RET, BL].forEach((L) => { L.el.style.visibility = g ? "hidden" : ""; });
      [OUTs, RETs, BLs].forEach((L) => { L.el.style.visibility = g ? "" : "hidden"; });
      far.forEach((e) => { e.style.visibility = g ? "hidden" : ""; });
    });

    // ---------------- b23 (pad) the flap wipe closes onto the story's next frame
    CUT.close(F.close);
  });
})();
