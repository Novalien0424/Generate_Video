/* bobo-terms.js — 波波線 shared runtime, part 4: the 研發術語 kit (TREATMENT.md ## 研發術語).
   Loaded after bobo-core.js / bobo-art.js / bobo-cast.js; a group opts in with terms.use(G) (shared/py/terms.py),
   which adds <script src="assets/bobo/bobo-terms.js"> and copies the official AWS icons into assets/aws/.
   Same contract as the rest of the library: every visual is a pure function of scene-local frames; a method
   given one frame names the frame where the move is COMPLETE; nothing fades up and nothing grows from 0.
   Parts: S.cutaway (plate → flap wipe → canvas, and back) · S.termTag (研發術語) · S.termSign (bilingual station
   sign) · S.choices (row label + text chips) · S.awsTile (official icon on a white tile) · S.vortexPlate /
   S.vortexMark (Vortex 參考) · S.termCard (the board of AWS names that fills through the course). */
(function () {
  "use strict";
  const B = window.Bobo;
  const C = B.C, mk = B.mk, sv = B.sv, px = B.px, col = B.col, clamp01 = B.clamp01, lerp = B.lerp;
  const handle = B.handle, arrive = B.arrive, leave = B.leave, place = B._place, anchor = B._anchor, reg = B._reg;

  // ---------------------------------------------------------------- styles (one sheet, injected once)
  const CSS = `
.bt-wipe { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; }
.bt-wipe > .bt-full { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; max-width: none; }
.bt-wipe > .bt-grid { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
.bt-half { position: absolute; overflow: hidden; backface-visibility: hidden; }
.bt-half > img { position: absolute; width: 1920px; height: 1080px; max-width: none; }
.bt-hinge { position: absolute; height: 3px; background: var(--bb-ink); visibility: hidden; }
.bt-half > .bt-edge { position: absolute; left: 0; top: 0; right: 0; bottom: 0; border: 3px solid var(--bb-ink); visibility: hidden; }
.bt-sign { position: absolute; }
.bt-face { position: absolute; left: 0; top: 0; background: var(--bb-ink); color: var(--bb-white); border-radius: 10px; overflow: hidden;
  backface-visibility: hidden; font-weight: 900; line-height: 1; letter-spacing: 0.02em; white-space: nowrap; }
.bt-face > i { position: absolute; left: 0; top: 0; bottom: 0; display: block; }
.bt-face > b, .bt-face > s { position: absolute; font-weight: 900; text-decoration: none; white-space: nowrap; }
.bt-face > s > span { display: inline-block; }
.bt-choices { position: absolute; }
.bt-rowlabel { position: absolute; left: 0; font-weight: 700; color: var(--bb-ink2); line-height: 1; white-space: nowrap; }
.bt-tile { position: absolute; background: var(--bb-white); border: 3px solid var(--bb-ink); border-radius: 14px; backface-visibility: hidden; }
.bt-tile > img { position: absolute; max-width: none; }
.bt-tile > b { position: absolute; font-weight: 900; color: var(--bb-ink); line-height: 1; white-space: nowrap; }
.bt-tile > em { position: absolute; font-style: normal; font-weight: 700; color: var(--bb-ink2); line-height: 1; white-space: nowrap; }
.bt-ring { position: absolute; border: 5px solid var(--bb-order); border-radius: 20px; pointer-events: none; }
.bt-vplate { position: absolute; background: var(--bb-canvas); border: 3px solid var(--bb-ink); border-radius: 14px; }
.bt-vplate > b { position: absolute; font-weight: 900; color: var(--bb-ink); line-height: 1; white-space: nowrap; letter-spacing: 0.02em; }
.bt-vplate > img { position: absolute; max-width: none; }
.bt-vmark { position: absolute; background: var(--bb-canvas); border: 3px solid var(--bb-ink); border-radius: 10px; color: var(--bb-ink);
  font-weight: 900; line-height: 1; white-space: nowrap; letter-spacing: 0.02em; }
.bt-card { position: absolute; left: 0; top: 0; transform-origin: 0 0; }
.bt-card-in { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
.bt-body { position: absolute; background: var(--bb-canvas); border: 3px solid var(--bb-ink); border-radius: 24px; }
.bt-slot { position: absolute; border: 3px solid var(--bb-rule); border-radius: 14px; }
.bt-head { position: absolute; background: var(--bb-ink); color: var(--bb-white); border-radius: 10px; overflow: hidden; backface-visibility: hidden;
  font-weight: 900; line-height: 1; white-space: nowrap; letter-spacing: 0.02em; }
.bt-head > i { position: absolute; left: 0; top: 0; bottom: 0; display: block; }
.bt-head > b { position: absolute; font-weight: 900; }
.bt-small { position: absolute; font-weight: 700; color: var(--bb-ink2); line-height: 1; white-space: nowrap; }
.bt-trail { position: absolute; overflow: visible; }
`;
  if (!document.getElementById("bobo-terms-css")) {
    const st = document.createElement("style");
    st.id = "bobo-terms-css"; st.textContent = CSS;
    document.head.appendChild(st);
  }

  // ---------------------------------------------------------------- text widths without measuring
  // Layout must not depend on when the subset fonts finish loading, so widths come from the fonts' own advance
  // widths (Noto Sans CJK TC Black / Bold, 1/1000 em) for " "…"~" and a few full-width marks; CJK = 1 em.
  const ADV = {
    900: "0229039706310609060909860773035104000400052906090351038303510385060906090609060906090609060906090609060903510351060906090609053610410660069506670729063006040733077403500586070805980877076407860687078607080639064007630643093506570608061904000385040006090572063706060658053706580596039806160658032103230634033209850658063706580658046405100445065406070897059806040532040003110400060910001000100010001000100010001000",
    700: "0227037005740590059009630740032503780378050705900325037003250387059005900590059005900590059005900590059003250325059005900590051410070641068106560714061505850717075703300568068605780853074907700667077006820624062507480619091506270580061303780387037805900567062605910644052706440581037205970640030403060604031509640641062606440644043604950421063705760863056205740511037802960378059010001000100010001000100010001000",
  };
  const EXTRA = "・／＆、，。：？";
  B.textW = function (text, size, weight, spacing) {
    const t = ADV[(weight || 900) >= 800 ? 900 : 700];
    let w = 0, n = 0;
    for (const ch of Array.from(String(text || ""))) {
      const c = ch.codePointAt(0);
      let a = 1000;
      if (c >= 32 && c < 127) a = +t.substr((c - 32) * 4, 4);
      else { const k = EXTRA.indexOf(ch); if (k >= 0) a = +t.substr((95 + k) * 4, 4); }
      w += a; n++;
    }
    return (w / 1000) * size + n * size * (spacing || 0);
  };

  // ---------------------------------------------------------------- AWS names (official icon files, byte-identical in assets/aws/)
  // short name as written on the Vortex diagram; icons = file stems in brand/aws/icons (copied by terms.use)
  B.AWS_DIR = "assets/aws/";
  const AWS = {
    "browser-app": { name: "Browser & App", icons: ["res-client", "res-mobile"] },
    cloudfront: { name: "CloudFront" }, waf: { name: "WAF" }, "api-gateway": { name: "API Gateway" }, elb: { name: "ELB" },
    eks: { name: "EKS" }, ecs: { name: "ECS" }, lambda: { name: "Lambda" },
    aurora: { name: "Aurora" }, dynamodb: { name: "DynamoDB" }, s3: { name: "S3" }, cognito: { name: "Cognito" },
    sqs: { name: "SQS" }, sns: { name: "SNS" }, ses: { name: "SES" }, kinesis: { name: "Kinesis" }, "amazon-mq": { name: "Amazon MQ" },
  };
  B.AWS = AWS;
  // added for units 3-4 (and stand-alone tiles such as EC2); kept apart from Bobo.AWS so code that walks Bobo.AWS
  // (the unit 1-2 tile set) sees exactly the same keys as before
  const AWS_MORE = {
    ecr: { name: "ECR" }, route53: { name: "Route 53" }, documentdb: { name: "DocumentDB" },
    valkey: { name: "Valkey", icons: ["elasticache"] }, // the package has no Valkey icon: ElastiCache (brand/aws/SOURCES.md)
    "parameter-store": { name: "Parameter Store" }, // the AWS Systems Manager service icon (SOURCES.md: substitution)
    "secrets-manager": { name: "Secrets Manager" }, ec2: { name: "EC2" },
  };
  B.AWS_MORE = AWS_MORE;
  const awsOf = (id) => {
    const a = AWS[id] || AWS_MORE[id] || {};
    return { name: a.name || id, icons: a.icons || [id] };
  };

  // ---------------------------------------------------------------- 研發術語 tag (same family as 示意: ink tag, top-left, screen space)
  // S.termTag({text, z}) → handle; .in(f, "left") lands ON f; .out(f, "left") has left ON f (8 frames); in / out may
  // repeat (the tag comes and goes inside a scene) · .show() = on from frame 0 (a scene that continues a cutaway)
  // z: stacking order inside the HUD (cards sit at 40: z 50 keeps the tag above a HUD card); default: unset, as before
  reg("termTag", function (S, o) {
    o = o || {};
    const el = mk("div", "bb-demo", S.hud);
    el.textContent = o.text || "研發術語";
    if (o.z != null) el.style.zIndex = String(o.z);
    const H = handle(S, el);
    H.in = (f, how, q) => { arrive(S, el, f, how || "left", Object.assign({ dist: 420 }, q)); return H; };
    H.out = (f, how, q) => { leave(S, el, f, how || "left", Object.assign({ dist: 420 }, q)); return H; };
    return H;
  });

  // ---------------------------------------------------------------- the cutaway: plate → flap wipe → canvas, and back onto a plate
  // S.cutaway({before, after, cols: 8, rows: 3, dur: 8}) → .open(f, {tag}) .close(f) .tag (the 研發術語 handle)
  // open(f): the before plate is the whole frame up to f − dur (so frame 0 is the story's last frame, pixel for pixel),
  //   then the board's flap cascade sweeps the frame (top-left → bottom-right) and the scene underneath is fully open
  //   ON f; the tag lands ON f + 6 (tag: frame | false). Default f = dur + 1.
  // close(f): the same wipe brings the after plate down over the scene; the plate is whole ON f (default: the
  //   scene's last frame) and stays whole after it. The plate layer sits above everything (z 60), so the scene's own
  //   corner mark and HUD are covered while a plate shows: the plate's own corner mark is the one on screen.
  // Each tile flips like a board tile: on the way in the plate's top half falls forward about the hinge while its
  // bottom half is covered by the falling leaf; on the way out the plate's top half is uncovered from the top edge and
  // its bottom half falls into place (back.out, one overshoot). Content may already be in the scene when it opens.
  reg("cutaway", function (S, o) {
    o = o || {};
    const cols = o.cols || 8, rows = o.rows || 3, tw = 1920 / cols, th = 1080 / rows, hh = th / 2;
    const D = o.dur || 8, FL = Math.min(D, o.flip || 5), A = FL * 0.42, SP = D - FL, kmax = cols - 1 + rows - 1;
    const layer = mk("div", "bt-wipe", S.stage, { zIndex: String(o.z || 60) });
    layer.setAttribute("data-layout-ignore", ""); // a transition layer of picture pieces, not content
    layer.setAttribute("data-layout-allow-occlusion", ""); // a plate covers the whole scene by design
    const H = { el: layer, tag: S.termTag({ text: o.text, z: o.tagZ }), wipes: [] };
    const backOut = (u, s) => 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2);
    const fullImg = (src) => {
      const im = mk("img", "bt-full", layer);
      im.setAttribute("src", src); im.setAttribute("alt", "");
      im.style.opacity = "0";
      return im;
    };
    const grid = (src) => {
      const g = mk("div", "bt-grid", layer);
      const tiles = [];
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
        const x = c * tw, y = r * th;
        const half = (top) => {
          const y0 = top ? y : y + hh;
          const h = mk("div", "bt-half", g, { left: px(x), top: px(y0), width: px(tw), height: px(hh), transformOrigin: top ? "50% 100%" : "50% 0%" });
          const im = mk("img", "", h, { left: px(-x), top: px(-y0) });
          im.setAttribute("src", src); im.setAttribute("alt", "");
          h._edge = mk("i", "bt-edge", h); // the leaf's ink edge, shown only while that half moves
          return h;
        };
        const top = half(true), bot = half(false);
        const hinge = mk("i", "bt-hinge", g, { left: px(x), top: px(y + hh - 1.5), width: px(tw) });
        tiles.push({ k: c + r, x, y, top, bot, hinge });
      }
      g.style.display = "none";
      return { g, tiles };
    };
    H.open = (f, q) => {
      q = q || {};
      f = f == null ? D + 1 : f;
      H.wipes.push({ kind: "open", f0: f - D, f1: f, img: fullImg(o.before), G: grid(o.before) });
      if (q.tag !== false) H.tag.in(q.tag == null ? f + 6 : q.tag, "left");
      H.openEnd = f;
      return H;
    };
    H.close = (f) => {
      f = f == null ? S.dur - 1 : f;
      H.wipes.push({ kind: "close", f0: f - D, f1: f, img: fullImg(o.after), G: grid(o.after) });
      H.closeStart = f - D;
      return H;
    };
    const tileAt = (w, t, f) => {
      const t0 = w.f0 + SP * (t.k / kmax);
      const ua = clamp01((f - t0) / A), ub = clamp01((f - t0 - A) / (FL - A));
      const s = t.top.style, b = t.bot.style;
      let leaf = false; // the hinge shows only while a real plate leaf turns on it
      if (w.kind === "open") {
        // the plate's top half falls toward the viewer (power1.in), its bottom half is covered by the leaf (h·cos θ)
        s.visibility = ua < 1 ? "inherit" : "hidden";
        s.transform = ua > 0 ? "perspective(900px) rotateX(" + (-90 * ua * ua).toFixed(2) + "deg)" : "none";
        leaf = ua > 0 && ua < 1;
        t.top._edge.style.visibility = leaf ? "inherit" : "hidden";
        const cover = ub <= 0 ? 0 : hh * Math.cos((Math.PI / 2) * (1 - backOut(ub, 1.8)));
        b.visibility = ub < 1 ? "inherit" : "hidden";
        b.clipPath = cover > 0.2 ? "inset(" + cover.toFixed(1) + "px 0px 0px 0px)" : "none";
        t.bot._edge.style.visibility = "hidden";
      } else {
        // the old leaf falls away and uncovers the plate's top half from the top edge; then its bottom half falls in
        const rest = ua >= 1 ? 0 : hh * Math.cos((Math.PI / 2) * ua * ua);
        s.visibility = ua > 0 ? "inherit" : "hidden";
        s.clipPath = rest > 0.2 ? "inset(0px 0px " + rest.toFixed(1) + "px 0px)" : "none";
        t.top._edge.style.visibility = "hidden";
        b.visibility = ub > 0 ? "inherit" : "hidden";
        b.transform = ub > 0 && ub < 1 ? "perspective(900px) rotateX(" + (90 * (1 - backOut(ub, 1.8))).toFixed(2) + "deg)" : "none";
        leaf = ub > 0 && ub < 1;
        t.bot._edge.style.visibility = leaf ? "inherit" : "hidden";
      }
      t.hinge.style.visibility = leaf ? "inherit" : "hidden";
    };
    // while a plate is the whole frame the scene under it is hidden (no pixel changes: the plate covers all of it), so
    // the audits do not read covered text as visible and the scene's corner mark is never doubled with the plate's
    const scene = () => [S.screen, S.under, S.top, S.hud, S.stage.querySelector(".bb-brand")].filter(Boolean);
    S.each((f) => {
      const whole = H.wipes.some((w) => (w.kind === "open" && f <= w.f0) || (w.kind === "close" && f >= w.f1));
      for (const e of scene()) e.style.visibility = whole ? "hidden" : "";
      for (const w of H.wipes) {
        const before = f <= w.f0, after = f >= w.f1;
        w.img.style.opacity = (w.kind === "open" && before) || (w.kind === "close" && after) ? "1" : "0";
        const on = !before && !after;
        w.G.g.style.display = on ? "block" : "none";
        if (on) for (const t of w.G.tiles) tileAt(w, t, f);
      }
    });
    return H;
  });

  // ---------------------------------------------------------------- bilingual station sign
  // S.termSign({zh, en, x, y, size: 64, enSize, band: "order", state: "two" | "one" | "blank", anchor, hud, parent, z})
  // S.termSign({station: st, en}) — the sign of an existing S.station: it sits in the station's plate box (arrives with
  //   st.pop) and flip() turns the station's own one-line plate into the two-line face.
  // .flip(f, "two" | "one") the face turns over about its top edge (old face swings back, new face swings down, back.out),
  //   landing ON f · .second(f, {step: 1.5}) one-line → two-line: the plate grows down and the English line is typed on,
  //   its last letter ON f · .in / .out / .to / .pulse as every handle (the whole sign)
  // Chinese in sign type (Black, size), English under it (Black, ≥ 44 px), white on ink with a coloured left band.
  reg("termSign", function (S, o) {
    let parent = S.parent(o), size = o.size || 64, zh = o.zh || "", bandC = col(o.band || "order"), base = null;
    if (o.station) {
      const st = o.station;
      parent = st.plateBox; base = st.plate;
      size = parseFloat(st.plate.style.fontSize) || 56;
      zh = o.zh || (st.plate.querySelector("b") || {}).textContent || "";
      bandC = o.band ? col(o.band) : st.plate._band.style.background;
    }
    const en = o.en || "", es = o.enSize || Math.max(44, Math.round(size * 0.72));
    const bw = Math.max(10, size * 0.24), ml = size * 0.42, pr = size * 0.5;
    const wz = B.textW(zh, size, 900, 0.02), we = B.textW(en, es, 900, 0.02);
    const top1 = size * 0.25, gap = size * 0.16;
    const G = { H1: size * 1.5, H2: top1 + size + gap + es + size * 0.3, W1: bw + ml + wz + pr, W2: bw + ml + Math.max(wz, we) + pr };
    const wrap = mk("div", "bt-sign", parent);
    if (o.station) { wrap.style.left = "0px"; wrap.style.top = "0px"; } else place(wrap, { x: o.x, y: o.y, z: o.z == null ? 7 : o.z });
    const faces = {};
    const face = (kind) => {
      if (faces[kind]) return faces[kind];
      const two = kind !== "one" && en, w = kind === "one" ? G.W1 : two ? G.W2 : G.W1, h = two ? G.H2 : G.H1;
      const el = mk("div", "bt-face", wrap, { width: px(w), height: px(h) });
      mk("i", "", el, { width: px(bw), background: bandC });
      if (kind !== "blank") {
        const z = mk("b", "", el, { left: px(bw + ml), top: px(top1 - 0.04 * size), fontSize: px(size) });
        z.textContent = zh;
      }
      if (two && kind !== "blank") {
        const e = mk("s", "", el, { left: px(bw + ml), top: px(top1 + size + gap - 0.04 * es), fontSize: px(es) });
        if (kind === "twoT") el._chars = Array.from(en).map((ch) => { const sp = mk("span", "", e); sp.textContent = ch; if (ch === " ") sp.style.width = "0.3em"; return sp; }); // typed on
        else e.textContent = en;
      }
      el._w = w; el._h = h;
      faces[kind] = el;
      return el;
    };
    let cur = o.station ? "base" : o.state || (en ? "two" : "one");
    if (o.station) { faces.base = base; } else face(cur);
    wrap.style.width = px(o.station ? G.W1 : faces[cur]._w); wrap.style.height = px(o.station ? G.H1 : faces[cur]._h);
    if (!o.station) anchor(S, wrap, o.anchor);
    const H = handle(S, wrap, { w: G.W1, h: G.H1, W2: G.W2, H2: G.H2, faces });
    // the size of a state's face: blank is the size of the sign it turns into (two-line when en is given)
    H.size = (state) => { const st = state || cur, two = st !== "one" && st !== "base" && !!en; return { w: two ? G.W2 : G.W1, h: two ? G.H2 : G.H1 }; };
    H.flip = (f, to) => {
      to = to || "two";
      const a = faces[cur], b = face(to);
      const dIn = 9, dOut = 4;
      S.tween(a, f - dIn - dOut, f - dIn, { rotationX: 0, transformPerspective: 900, transformOrigin: "50% 0%" }, { rotationX: -95 }, "power3.in");
      S.set(a, f - dIn, { opacity: 0 });
      arrive(S, b, f, "flip", { dur: dIn });
      cur = to;
      return H;
    };
    H.second = (f, q) => {
      q = q || {};
      const one = faces[cur], two = face("twoT");
      const chars = two._chars || [], step = q.step == null ? 1.5 : q.step;
      const t0 = f - (chars.length - 1) * step, g1 = t0 - 2, g0 = g1 - 6;
      const dw = Math.max(0, G.W2 - G.W1), dh = G.H2 - G.H1;
      S.init(two, { opacity: 0 });
      S.set(two, g0, { opacity: 1 }); S.set(one, g0, { opacity: 0 });
      S.tween(two, g0, g1, { clipPath: "inset(0px " + dw.toFixed(1) + "px " + dh.toFixed(1) + "px 0px round 10px)" }, { clipPath: "inset(0px 0px 0px 0px round 10px)" }, "expo.out");
      chars.forEach((sp, i) => { S.init(sp, { opacity: 0 }); S.set(sp, t0 + i * step, { opacity: 1 }); });
      cur = "twoT";
      return H;
    };
    return H;
  });

  // ---------------------------------------------------------------- common choices: a row label and text-only chips
  // S.choices({x, y, label, items: ["React", "Vue", "Angular"], size: 44, labelSize: 40, gap: 20, anchor, hud, parent, z})
  // .label(f, how = "mask") the row label (ink-2, body type) · .pop(i, f) chip i pops (from oversize) ON f ·
  // .pops([f…]) one chip per frame · .light(i, f, {color: "order" | "ink"}) the chip fills (text stays ink on tangerine,
  // white on ink) with a pulse · .chip(i) handle of chip i · .w / .h (estimated size) · in/out/to on the whole row.
  // Chips are text only (ink outline, body type): never a third-party logo.
  reg("choices", function (S, o) {
    const size = o.size || 44, ls = o.labelSize || 40, gap = o.gap == null ? 20 : o.gap;
    const wrap = mk("div", "bt-choices", S.parent(o));
    place(wrap, { x: o.x, y: o.y, z: o.z == null ? 7 : o.z });
    let lab = null, y0 = 0;
    if (o.label) {
      lab = mk("div", "bt-rowlabel", wrap, { fontSize: px(ls), top: px(-0.04 * ls) });
      lab.textContent = o.label;
      y0 = ls + Math.round(size * 0.4);
    }
    const ch = Math.round(size + size * 0.68 + 6);
    let x = 0;
    const chips = (o.items || []).map((t) => {
      const el = mk("div", "bb-chip outline", wrap, { fontSize: px(size), padding: px(size * 0.34) + " " + px(size * 0.62), left: px(x), top: px(y0) });
      el.innerHTML = "<span></span>"; el.firstChild.textContent = t;
      const w = B.textW(t, size, 700) + size * 1.24 + 6;
      x += w + gap;
      return handle(S, el, { w });
    });
    const W = Math.max(x - gap, lab ? B.textW(o.label, ls, 700) : 0), Hh = y0 + ch;
    wrap.style.width = px(W); wrap.style.height = px(Hh);
    anchor(S, wrap, o.anchor);
    const H = handle(S, wrap, { w: W, h: Hh, labelEl: lab, chips: chips.map((c) => c.el) });
    chips.forEach((c) => S.init(c.el, { opacity: 0 }));
    if (lab) S.init(lab, { opacity: 0 });
    H.label = (f, how) => { if (lab) arrive(S, lab, f, how || "mask", { dur: 10 }); return H; };
    H.pop = (i, f) => { arrive(S, chips[i].el, f, "pop", { dur: 8, from: 1.3 }); return H; };
    H.pops = (frames) => { frames.forEach((f, i) => H.pop(i, f)); return H; };
    H.show = (f) => { [lab].concat(chips.map((c) => c.el)).forEach((e) => e && (f == null ? S.init(e, { opacity: 1 }) : S.set(e, f, { opacity: 1 }))); S.init(wrap, { opacity: 1 }); return H; };
    H.light = (i, f, q) => {
      const ink = q && q.color === "ink", el = chips[i].el;
      S.set(el, f - 4, ink ? { backgroundColor: C.ink, color: C.white } : { backgroundColor: C.order });
      chips[i].pulse(f);
      return H;
    };
    H.chip = (i) => chips[i];
    return H;
  });

  // ---------------------------------------------------------------- the AWS tile
  // Official AWS Architecture Icon (assets/aws/<file>.svg, byte-identical, drawn whole with <img>: never redrawn,
  // recoloured, cropped, rotated or animated in pieces) on a white tile with a 3 px ink outline, the short name in sign
  // type beside (layout "side") or under it ("under"), an optional second line of at most six characters (ink-2).
  // geometry only: {w, h, items: [[kind, x, y, extra]]} in tile px (inside the 3 px border)
  function tileGeom(id, q) {
    const a = awsOf(id), icons = q.icons || a.icons, name = q.name != null ? q.name : a.name;
    const ic = q.icon || 96, ns = q.size || 56, ss = q.secondSize || 40, sec = q.second || "";
    const ig = Math.round(ic * 0.08), iw = icons.length * ic + (icons.length - 1) * ig;
    const nw = B.textW(name, ns, 900) + 2, sw = sec ? B.textW(sec, ss, 700) + 2 : 0;
    const padX = q.padX != null ? q.padX : Math.round(ic * 0.15);
    let w, h;
    const it = [];
    if ((q.layout || "side") === "under") {
      const padT = q.padT != null ? q.padT : padX, gap = q.gap != null ? q.gap : 8, padB = q.padB != null ? q.padB : padX + 4;
      w = Math.max(iw, nw, sw) + 2 * padX;
      h = padT + ic + gap + ns + (sec ? 6 + ss : 0) + padB;
      icons.forEach((f, i) => it.push(["img", (w - iw) / 2 + i * (ic + ig), padT, f]));
      it.push(["name", 0, padT + ic + gap - 0.04 * ns, w]);
      if (sec) it.push(["second", 0, padT + ic + gap + ns + 6 - 0.04 * ss, w]);
    } else {
      const gs = Math.round(ic * 0.17), th = ns + (sec ? 8 + ss : 0);
      h = Math.max(ic, th) + 2 * padX;
      w = padX + iw + gs + Math.max(nw, sw) + padX;
      icons.forEach((f, i) => it.push(["img", padX + i * (ic + ig), (h - ic) / 2, f]));
      const ty = (h - th) / 2;
      it.push(["name", padX + iw + gs, ty - 0.04 * ns, 0]);
      if (sec) it.push(["second", padX + iw + gs, ty + ns + 8 - 0.04 * ss, 0]);
    }
    return { w: w + 6, h: h + 6, iw: w, ih: h, items: it, name, sec, ic, ns, ss };
  }
  function tileEl(parent, id, q) {
    const g = tileGeom(id, q);
    const el = mk("div", "bt-tile", parent, { width: px(g.w), height: px(g.h) });
    g.items.forEach(([k, x, y, e]) => {
      if (k === "img") {
        const im = mk("img", "", el, { left: px(x), top: px(y), width: px(g.ic), height: px(g.ic) });
        im.setAttribute("src", B.AWS_DIR + e + ".svg"); im.setAttribute("alt", e); im.setAttribute("width", String(g.ic)); im.setAttribute("height", String(g.ic));
      } else {
        const t = mk(k === "name" ? "b" : "em", "", el, { left: px(x), top: px(y), fontSize: px(k === "name" ? g.ns : g.ss) });
        if (e) { t.style.width = px(e); t.style.textAlign = "center"; }
        t.textContent = k === "name" ? g.name : g.sec;
      }
    });
    return { el, g };
  }
  B.tileGeom = tileGeom;
  // S.awsTile({id, x, y, icon: 96, size: 56, second, layout: "side" | "under", name, icons, anchor, hud, under, parent, z})
  // .snap(f, {from: "left" | "right" | "top" | "bottom" | [dx, dy], dist, dur: 12}) arrives whole and snaps into place
  // ON f (back.out, one overshoot) · .light(f) / .unlight(f) a tangerine ring · .box = {x, y, w, h} (parent px) ·
  // every handle method (in / out / to / pulse …). id = a key of Bobo.AWS, or any icon file stem (e.g. "res-client").
  reg("awsTile", function (S, o) {
    const T = tileEl(S.parent(o), o.id, o);
    place(T.el, { x: o.x, y: o.y, z: o.z == null ? 7 : o.z });
    anchor(S, T.el, o.anchor);
    const ax = o.anchor === "center" || o.anchor === "top" || o.anchor === "bottom" ? 0.5 : o.anchor === "right" ? 1 : 0;
    const ay = o.anchor === "center" || o.anchor === "midleft" ? 0.5 : o.anchor === "bottom" ? 1 : 0;
    const H = handle(S, T.el, { w: T.g.w, h: T.g.h, box: { x: o.x - ax * T.g.w, y: o.y - ay * T.g.h, w: T.g.w, h: T.g.h } });
    H.snap = (f, q) => {
      q = q || {};
      const d = q.dur || 12, dist = q.dist || 700, fr = q.from || "right";
      const off = Array.isArray(fr) ? fr : { left: [-dist, 0], right: [dist, 0], top: [0, -dist], bottom: [0, dist] }[fr] || [dist, 0];
      S.init(T.el, { opacity: 0 });
      S.set(T.el, f - d, { opacity: 1 });
      if (!Array.isArray(fr)) T.el.setAttribute("data-layout-allow-overflow", ""); // travel from the frame edge
      S.tween(T.el, f - d, f, { x: off[0], y: off[1] }, { x: 0, y: 0 }, "back.out(1.4)");
      return H;
    };
    let ring = null;
    H.light = (f) => {
      if (!ring) { ring = mk("div", "bt-ring", T.el, { left: "-11px", top: "-11px", width: px(T.g.w + 16), height: px(T.g.h + 16) }); S.init(ring, { opacity: 0 }); }
      S.set(ring, f, { opacity: 1 }); H.pulse(f, { s: 1.05 });
      return H;
    };
    H.unlight = (f) => { if (ring) S.set(ring, f, { opacity: 0 }); return H; };
    return H;
  });

  // ---------------------------------------------------------------- Vortex 參考
  // S.vortexPlate({x, y, text: "Vortex 參考", size: 48, logo: 40, anchor, hud, parent, z}) — a canvas plate with a 3 px ink
  // outline: the text beside the official Vortex by VIVOTEK lockup (canvas file, <img>, uniform size ≥ 32 px high, clear
  // space = the lockup's height on every side, inside the outline). Marks every statement about the real product; never
  // the tea shop. Arrives and leaves whole (edge, flip, mask, cut), never by scale: use .in(f, "right").
  // layout: "row" (default: text, then the lockup) | "stack" (text over the lockup: a narrow plate beside a card column)
  reg("vortexPlate", function (S, o) {
    o = o || {};
    const size = o.size || (o.layout === "stack" ? 44 : 48), lh = Math.max(32, o.logo || (o.layout === "stack" ? 36 : 40)), lw = lh * B.LOGO.canvasRatio, pad = lh;
    const text = o.text || "Vortex 參考", tw = B.textW(text, size, 900, 0.02), stack = o.layout === "stack";
    const iw = stack ? pad + Math.max(tw, lw) + pad : pad + tw + pad + lw + pad, ih = stack ? pad + size + pad + lh + pad : 2 * pad + Math.max(size, lh);
    const el = mk("div", "bt-vplate", S.parent(o), { width: px(iw + 6), height: px(ih + 6) });
    place(el, { x: o.x, y: o.y, z: o.z == null ? 8 : o.z });
    const t = mk("b", "", el, { left: px(pad), top: px((stack ? pad : (ih - size) / 2) - 0.04 * size), fontSize: px(size) });
    t.textContent = text;
    const im = mk("img", "", el, stack ? { left: px(pad), top: px(pad + size + pad), width: px(lw), height: px(lh) } : { left: px(pad + tw + pad), top: px((ih - lh) / 2), width: px(lw), height: px(lh) });
    im.setAttribute("src", B.LOGO.canvas); im.setAttribute("alt", "Vortex by VIVOTEK");
    anchor(S, el, o.anchor);
    return handle(S, el, { w: iw + 6, h: ih + 6, logo: im });
  });
  // S.vortexMark({x, y, text: "Vortex 參考", size: 40, anchor, hud, parent, z}) — the small text-only mark beside a tile
  reg("vortexMark", function (S, o) {
    o = o || {};
    const size = o.size || 40, text = o.text || "Vortex 參考";
    const el = mk("div", "bt-vmark", S.parent(o), { fontSize: px(size), padding: px(size * 0.26) + " " + px(size * 0.4) + " " + px(size * 0.3) });
    el.textContent = text;
    place(el, { x: o.x, y: o.y, z: o.z == null ? 8 : o.z });
    anchor(S, el, o.anchor);
    return handle(S, el, { w: B.textW(text, size, 900, 0.02) + size * 0.8 + 6, h: size * 1.56 + 6 });
  });

  // ---------------------------------------------------------------- speech mark with its tail on any side (S.bubble's look)
  // S.speech({text, x, y, size: 44, side: "bottom" | "top" | "left" | "right", at: 0.3, len: 56, lean: 0, hud, under, parent, z})
  // x, y = the box's top-left (as S.bubble); the tail leaves the box from `side`, `at` of the way along it, and its tip
  // is `len` px out, shifted `lean` px along the side. .pop(f) (from oversize, ON f) · .sag(f0, f1) · .tip = {x, y}
  // (parent px) · .w .h (estimated box size). S.bubble itself is unchanged (its tail can only point down).
  reg("speech", function (S, o) {
    const size = o.size || 44, side = o.side || "bottom", len = o.len == null ? 56 : o.len, lean = o.lean || 0;
    const w = B.textW(o.text, size, 900) + size * 1.2 + 8, h = size + size * 0.84 + 8;
    const wrap = mk("div", "bb-abs", S.parent(o));
    place(wrap, { x: o.x, y: o.y, z: o.z == null ? 10 : o.z });
    const box = mk("div", "bb-bubble", wrap, { fontSize: px(size), padding: px(size * 0.42) + " " + px(size * 0.6) });
    box.textContent = o.text;
    const vert = side === "top" || side === "bottom", L = vert ? w : h, half = 18;
    const c = Math.max(22 + half, Math.min(L - 22 - half, (o.at == null ? 0.3 : o.at) * L)); // base centre along the side
    let b0, b1, tip;
    if (side === "bottom") { b0 = [c - half, h - 2]; b1 = [c + half, h - 2]; tip = [c + lean, h + len]; }
    else if (side === "top") { b0 = [c - half, 2]; b1 = [c + half, 2]; tip = [c + lean, -len]; }
    else if (side === "left") { b0 = [2, c - half]; b1 = [2, c + half]; tip = [-len, c + lean]; }
    else { b0 = [w - 2, c - half]; b1 = [w - 2, c + half]; tip = [w + len, c + lean]; }
    const xs = [b0[0], b1[0], tip[0]], ys = [b0[1], b1[1], tip[1]], mx = Math.min(...xs) - 8, my = Math.min(...ys) - 8;
    const sw = Math.max(...xs) - mx + 8, shh = Math.max(...ys) - my + 8;
    const s = sv("svg", { class: "bb-svg", width: sw, height: shh, viewBox: mx + " " + my + " " + sw + " " + shh }, wrap);
    s.style.left = px(mx); s.style.top = px(my); s.style.zIndex = "2";
    sv("path", { d: "M " + b0.join(" ") + " L " + tip.join(" ") + " L " + b1.join(" "), fill: C.white, stroke: C.ink, "stroke-width": 4, "stroke-linejoin": "round" }, s);
    const inset = vert ? [[b0[0] + 2, b0[1] + (side === "bottom" ? -1 : 1)], [b1[0] - 2, b1[1] + (side === "bottom" ? -1 : 1)]] : [[b0[0] + (side === "right" ? -1 : 1), b0[1] + 2], [b1[0] + (side === "right" ? -1 : 1), b1[1] - 2]];
    sv("path", { d: "M " + inset[0].join(" ") + " L " + inset[1].join(" "), stroke: C.white, "stroke-width": 6 }, s); // opens the box's border under the tail
    const H = handle(S, wrap, { box, w, h, tip: { x: o.x + tip[0], y: o.y + tip[1] } });
    H.pop = (f) => H.in(f, "oversize", { from: 1.4 });
    H.sag = (f0, f1) => { S.tween(wrap, f0, f1, { rotation: 0, y: 0 }, { rotation: 6, y: 26, transformOrigin: "0% 100%" }, "power2.in"); return H; };
    return H;
  });

  // ---------------------------------------------------------------- the term card
  // The columns are data: later units append columns or slots (a slot is an AWS id, or null = an unassigned empty slot).
  B.TERM_COLUMNS = [
    { key: "前端", en: "Front end", slots: ["browser-app", null] },
    { key: "入口", en: "Entry", slots: ["cloudfront", "waf", "api-gateway", "elb", null] },
    { key: "後端", en: "Compute", slots: ["eks", "ecs", "lambda"] },
    { key: "資料庫", en: "Database", slots: ["aurora", "dynamodb", null, null, null] },
    { key: "儲存", en: "Storage", slots: ["s3"] },
    { key: "登入", en: "Auth", slots: ["cognito"] },
    { key: "訊息", en: "Messaging", slots: ["sqs", "amazon-mq", "sns", "ses", "kinesis"] },
  ];
  B.TERM_UNIT1 = ["browser-app", "cloudfront", "waf", "eks", "ecs", "lambda", "aurora", "dynamodb", "s3", "cognito"];
  B.TERM_UNIT2 = B.TERM_UNIT1.concat(["api-gateway", "elb", "sqs", "amazon-mq", "sns", "ses", "kinesis"]);
  // Layout (card px; at {x: 0, y: 0, s: 1} the card is laid out for the whole 1920 x 1080 frame): a column = an ink
  // header rail (Chinese over English) over one row of slots; columns pack left → right into bands no wider than maxW,
  // so the seven columns sit in three bands: 前端 入口 / 後端 資料庫 / 儲存 登入 訊息. Tiles: icon 96 px, name 40 px under it.
  const CARD = { icon: 96, name: 40, padX: 14, padT: 8, gap: 6, padB: 8, slotGap: 12, colGap: 36, headH: 106, headGap: 12,
    bandGap: 18, bodyX: 24, bodyY: 124, bodyPad: 17, inX: 24, titleX: 290, titleY: 26, titleSize: 56, maxW: 1520 };
  B.TERM_CARD = CARD;
  // Card contents by course stage, chosen with S.termCard({layout: "course2"}) (a string; an object still overrides
  // the geometry as before). course2 (units 3 on): nine columns in four bands, ordered by role: the way in /
  // compute and what it pulls (images, settings) / what it keeps (data, files, who you are) / messages.
  B.TERM_LAYOUTS = {
    course1: { columns: B.TERM_COLUMNS },
    course2: {
      columns: [
        { key: "前端", en: "Front end", slots: ["browser-app", null] },
        { key: "入口", en: "Entry", slots: ["cloudfront", "waf", "api-gateway", "elb", "route53"] },
        { key: "後端", en: "Compute", slots: ["eks", "ecs", "lambda"] },
        { key: "\u6620\u50cf\u5009\u5eab", en: "Registry", slots: ["ecr"] },
        { key: "資料庫", en: "Database", slots: ["aurora", "dynamodb", "documentdb", "valkey", null] },
        { key: "儲存", en: "Storage", slots: ["s3"] },
        { key: "\u8a2d\u5b9a", en: "Config", slots: ["parameter-store", "secrets-manager"] },
        { key: "登入", en: "Auth", slots: ["cognito"] },
        { key: "訊息", en: "Messaging", slots: ["sqs", "amazon-mq", "sns", "ses", "kinesis"] },
      ],
      bands: [["前端", "入口"], ["後端", "\u6620\u50cf\u5009\u5eab", "\u8a2d\u5b9a"], ["資料庫", "儲存", "登入"], ["訊息"]],
    },
  };
  B.TERM_UNIT3 = B.TERM_UNIT2.concat(["ecr"]);
  B.TERM_UNIT4 = B.TERM_UNIT3.concat(["route53", "parameter-store", "secrets-manager", "valkey", "documentdb"]);
  const FILLED = () => ({ unit1: B.TERM_UNIT1, unit2: B.TERM_UNIT2, unit3: B.TERM_UNIT3, unit4: B.TERM_UNIT4 });
  // a string layout → {columns, options}; anything else → the call's own options, untouched
  const preset = (o) => {
    const P = typeof o.layout === "string" ? B.TERM_LAYOUTS[o.layout] : null;
    if (!P) return { columns: o.columns || B.TERM_COLUMNS, o };
    return { columns: o.columns || P.columns, o: Object.assign({}, o, { layout: P.layout || {}, bands: o.bands || P.bands }) };
  };
  function cardLayout(columns, o) {
    const K = Object.assign({}, CARD, o.layout || {}, o.maxW ? { maxW: o.maxW } : {});
    const tq = { layout: "under", icon: K.icon, size: K.name, padX: K.padX, padT: K.padT, gap: K.gap, padB: K.padB };
    const emptyW = K.icon + 2 * K.padX + 6;
    const tileH = tileGeom("s3", tq).h;
    const cols = columns.map((c) => {
      const slots = c.slots.map((id, i) => ({ id, i, col: c.key, w: id ? tileGeom(id, tq).w : emptyW, h: tileH }));
      const tilesW = slots.reduce((a, s) => a + s.w, 0) + K.slotGap * Math.max(0, slots.length - 1);
      const hb = Math.max(10, 44 * 0.24), headMin = hb + 44 * 0.42 + Math.max(B.textW(c.key, 44, 900, 0.02), B.textW(c.en || "", 40, 900, 0.02)) + 22;
      return { key: c.key, en: c.en || "", slots, w: Math.max(tilesW, headMin) };
    });
    let bands = [];
    if (o.bands) bands = o.bands.map((b) => b.map((k) => cols.find((c) => c.key === k)));
    else {
      let cur = [], cw = 0;
      cols.forEach((c) => {
        const nw = cw + (cur.length ? K.colGap : 0) + c.w;
        if (cur.length && nw > K.maxW) { bands.push(cur); cur = [c]; cw = c.w; } else { cur.push(c); cw = nw; }
      });
      if (cur.length) bands.push(cur);
    }
    const bandH = K.headH + K.headGap + tileH;
    const x0 = K.bodyX + K.inX, y0 = K.bodyY + K.bodyPad;
    let maxBW = 0;
    bands.forEach((band, bi) => {
      let x = x0;
      const y = y0 + bi * (bandH + K.bandGap);
      band.forEach((c) => {
        c.x = x; c.y = y; c.band = bi;
        let sx = x;
        c.slots.forEach((s) => { s.x = sx; s.y = y + K.headH + K.headGap; sx += s.w + K.slotGap; });
        x += c.w + K.colGap;
      });
      maxBW = Math.max(maxBW, x - K.colGap - x0);
    });
    const body = { x: K.bodyX, y: K.bodyY, w: maxBW + 2 * K.inX, h: bands.length * bandH + (bands.length - 1) * K.bandGap + 2 * K.bodyPad };
    return { K, tq, cols, bands, body, tileH, bandH };
  }
  B.termCardLayout = (o) => { const P = preset(o || {}); return cardLayout(P.columns, P.o); };
  // S.termCard({columns, bands, filled: [ids] | "unit1" | "unit2", lit: [keys], title: true, x: 0, y: 0, s: 1, maxW, hud, under, parent, z})
  // .fill(id, f, {from, dur, line}) the tile arrives whole and snaps into its slot ON f; from = "snap" (default: in its
  //   slot from slightly oversize, 8 frames, crosses no label) | "top" | "bottom" | "left" | "right" (from beyond the card)
  //   | {x, y} (a point in the card's parent px) | an S.awsTile handle (that tile is hidden as the card's copy leaves from
  //   its place, so it reads as the same tile travelling; 12 frames); line: true draws a dotted ink-2 guide from the start
  //   point to the slot during the flight · .fillAll(ids, f, {stagger: 3, from}) a cascade, one tile every 3 frames
  // .light(key, f) / .unlight(key, f) a column lights: header band tangerine + a tangerine ring round the column
  // .title(f) the title plate flips down (簡化的雲端架構圖 + small line Vortex 參考・AWS) · .pulseEmpty(f, {keys}) the empty
  //   slots pulse once in faint grey · .tile(id) handle of a tile (light / unlight / pulse)
  // placement (the card's own wrapper; the camera is untouched): .place(f0, f1, {x, y, s}, ease) · .cut(f, {x, y, s}) ·
  //   .peek(f, {s: 0.5, x: 120, dur: 14}) rises from the bottom edge until the first band shows (texture) ·
  //   .rise(f0, f1) to full size {x: 0, y: 0, s: 1}
  // geometry (card px → parent px at frame f): .slotAt(id | [key, i], f) .colAt(key, f) .headAt(key, f) = {x, y, w, h}
  // Under 0.75 scale the card is texture (data-layout-ignore is on while it is that small).
  reg("termCard", function (S, o) {
    o = o || {};
    const PR = preset(o), L = cardLayout(PR.columns, PR.o), K = L.K;
    const filled0 = new Set(typeof o.filled === "string" ? FILLED()[o.filled] || [] : o.filled || []);
    const outer = mk("div", "bt-card", S.parent(o), { zIndex: String(o.z == null ? 9 : o.z), width: "1920px", height: "1080px" });
    const el = mk("div", "bt-card-in", outer);
    // placement keyframes, evaluated per frame (pure function of f)
    const pl0 = { x: o.x || 0, y: o.y || 0, s: o.s || 1 }, moves = [];
    const stateAt = (f) => {
      let c = pl0;
      for (const m of moves) {
        if (f < m.f0) break;
        const u = f >= m.f1 ? 1 : B.ease(m.ease)(clamp01((f - m.f0) / Math.max(1e-6, m.f1 - m.f0)));
        const g = { x: m.to.x == null ? c.x : m.to.x, y: m.to.y == null ? c.y : m.to.y, s: m.to.s == null ? c.s : m.to.s };
        const st = m.from ? Object.assign({}, c, m.from) : c;
        if (f <= m.f1) return { x: lerp(st.x, g.x, u), y: lerp(st.y, g.y, u), s: lerp(st.s, g.s, u) };
        c = g;
      }
      return c;
    };
    let texture = null;
    S.each((f) => {
      const p = stateAt(f);
      // a card whose first move rises from below (peek) waits out of sight until that move starts
      const waiting = moves.length && moves[0].from && f < moves[0].f0;
      outer.style.visibility = waiting ? "hidden" : ""; // never "visible": it would escape a hidden ancestor
      outer.style.transform = "translate(" + p.x.toFixed(2) + "px," + p.y.toFixed(2) + "px) scale(" + p.s.toFixed(5) + ")";
      const eff = o.textureZoom && S.world && S.world.contains(outer) ? p.s * S.now.z : p.s; // textureZoom: count the camera
      const sm = eff < (o.texture == null ? 0.75 : o.texture);
      if (sm !== texture) { texture = sm; if (sm) outer.setAttribute("data-layout-ignore", ""); else outer.removeAttribute("data-layout-ignore"); }
    });
    const addMove = (m) => { moves.push(m); moves.sort((a, b) => a.f0 - b.f0); };
    // body, headers, slots, tiles
    mk("div", "bt-body", el, { left: px(L.body.x), top: px(L.body.y), width: px(L.body.w), height: px(L.body.h) });
    const heads = {}, slots = {}, tiles = {}, rings = {};
    const hb = Math.max(10, 44 * 0.24);
    L.cols.forEach((c) => {
      const h = mk("div", "bt-head", el, { left: px(c.x), top: px(c.y), width: px(c.w), height: px(K.headH), zIndex: "3" });
      const band = mk("i", "", h, { width: px(hb), background: C.ink2 });
      const z = mk("b", "", h, { left: px(hb + 44 * 0.42), top: px(8 - 0.04 * 44), fontSize: "44px" }); z.textContent = c.key;
      const e = mk("b", "", h, { left: px(hb + 44 * 0.42), top: px(8 + 44 + 4 - 0.04 * 40), fontSize: "40px" }); e.textContent = c.en;
      heads[c.key] = { el: h, band, c };
      c.slots.forEach((s) => {
        const sl = mk("div", "bt-slot", el, { left: px(s.x), top: px(s.y), width: px(s.w), height: px(s.h), zIndex: "1" });
        s.el = sl;
        const key = s.id || c.key + "." + s.i;
        slots[key] = s;
        if (s.id) {
          const T = tileEl(el, s.id, L.tq);
          place(T.el, { x: s.x, y: s.y, z: 2 });
          const th = handle(S, T.el, { slot: s });
          let ring = null;
          th.light = (f) => {
            if (!ring) { ring = mk("div", "bt-ring", T.el, { left: "-11px", top: "-11px", width: px(s.w + 16), height: px(s.h + 16) }); S.init(ring, { opacity: 0 }); }
            S.set(ring, f, { opacity: 1 }); th.pulse(f, { s: 1.05 });
            return th;
          };
          th.unlight = (f) => { if (ring) S.set(ring, f, { opacity: 0 }); return th; };
          tiles[s.id] = th;
          s.filled = filled0.has(s.id) ? -1e9 : Infinity;
          if (!filled0.has(s.id)) S.init(T.el, { opacity: 0 });
        } else s.filled = Infinity;
      });
    });
    const H = handle(S, el, { outer, layout: L, heads, slots, tiles });
    H.tile = (id) => tiles[id];
    const slotOf = (id) => (Array.isArray(id) ? slots[id[0] + "." + id[1]] || slots[id[0]] : slots[id]);
    const toCard = (pt, f) => { const p = stateAt(f); return { x: (pt.x - p.x) / p.s, y: (pt.y - p.y) / p.s, s: p.s }; };
    const toParent = (b, f) => { const p = stateAt(f); return { x: p.x + b.x * p.s, y: p.y + b.y * p.s, w: b.w * p.s, h: b.h * p.s }; };
    H.slotAt = (id, f) => { const s = slotOf(id); return toParent({ x: s.x, y: s.y, w: s.w, h: s.h }, f || 0); };
    H.headAt = (key, f) => { const c = heads[key].c; return toParent({ x: c.x, y: c.y, w: c.w, h: K.headH }, f || 0); };
    H.colAt = (key, f) => { const c = heads[key].c; return toParent({ x: c.x, y: c.y, w: c.w, h: K.headH + K.headGap + L.tileH }, f || 0); };
    const flying = []; // [tile el, f0, f1]: a tile in flight may pass over labels; the audits read that as layering
    S.each((f) => { for (const [e, f0, f1] of flying) { if (f >= f0 && f < f1) e.setAttribute("data-layout-allow-occlusion", ""); else e.removeAttribute("data-layout-allow-occlusion"); } });
    H.fill = (id, f, q) => {
      q = q || {};
      const s = slotOf(id), T = tiles[s.id], fr = q.from || "snap";
      const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
      S.init(T.el, { opacity: 0 });
      s.filled = f;
      if (fr === "snap") { // arrives whole in its slot from slightly oversize and snaps down into place
        const d = q.dur || 8;
        S.set(T.el, f - d, { opacity: 1 });
        S.tween(T.el, f - d, f, { scale: 1.1, y: -8 }, { scale: 1, y: 0 }, "back.out(1.6)");
        return H;
      }
      const d = q.dur || 12, f0 = f - d;
      let dx = 0, dy = -140, sc = 1;
      if (fr.el && fr.box) { // an S.awsTile in the scene: leave from its centre, at its size
        let b = fr.box;
        if (q.space === "auto") { // the tile's box in the card's parent space (world <-> screen through the camera at f0)
          const tw = S.world && S.world.contains(fr.el), cw = S.world && S.world.contains(outer);
          if (tw && !cw) b = B.termScreenBox(S, b, f0); else if (!tw && cw) b = B.termWorldBox(S, b, f0);
        }
        const p = toCard({ x: b.x + b.w / 2, y: b.y + b.h / 2 }, f0);
        dx = p.x - cx; dy = p.y - cy; sc = Math.max(0.5, Math.min(2.5, b.h / (s.h * p.s)));
        S.set(fr.el, f0, { opacity: 0 });
      } else if (fr.x != null) { const p = toCard(fr, f0); dx = p.x - cx; dy = p.y - cy; }
      else if (fr === "top") dy = -(s.y + s.h + 60);
      else if (fr === "bottom") dy = 1080 - s.y + 60;
      else if (fr === "left") dx = -(s.x + s.w + 60);
      else if (fr === "right") dx = 1920 - s.x + 60;
      S.set(T.el, f0, { opacity: 1, zIndex: 5 });
      S.set(T.el, f, { zIndex: 2 });
      S.tween(T.el, f0, f, { x: dx, y: dy, scale: sc }, { x: 0, y: 0, scale: 1 }, "back.out(1.3)");
      flying.push([T.el, f0, f]);
      if (q.line) {
        const x0 = cx + dx, y0 = cy + dy, minx = Math.min(x0, cx) - 10, miny = Math.min(y0, cy) - 10;
        const w = Math.abs(cx - x0) + 20, h = Math.abs(cy - y0) + 20;
        const ln = sv("svg", { class: "bt-trail", width: w, height: h, viewBox: minx + " " + miny + " " + w + " " + h }, el);
        ln.style.left = px(minx); ln.style.top = px(miny); ln.style.zIndex = "4";
        const p = sv("path", { d: "M " + x0.toFixed(1) + " " + y0.toFixed(1) + " L " + cx.toFixed(1) + " " + cy.toFixed(1), fill: "none", stroke: C.ink2, "stroke-width": 6, "stroke-dasharray": "0 16", pathLength: "1000" }, ln);
        p.style.strokeLinecap = "round";
        S.init(ln, { opacity: 0 }); S.set(ln, f0, { opacity: 1 }); S.set(ln, f, { opacity: 0 });
      }
      return H;
    };
    H.fillAll = (ids, f, q) => { q = q || {}; ids.forEach((id, i) => H.fill(id, f + i * (q.stagger == null ? 3 : q.stagger), q)); return H; };
    const ringOf = (key) => {
      const c = heads[key].c;
      if (!rings[key]) {
        rings[key] = mk("div", "bt-ring", el, { left: px(c.x - 10), top: px(c.y - 10), width: px(c.w + 20), height: px(K.headH + K.headGap + L.tileH + 20), zIndex: "4" });
        S.init(rings[key], { opacity: 0 });
      }
      return rings[key];
    };
    H.light = (key, f) => {
      const hd = heads[key];
      S.set(hd.band, f - 3, { backgroundColor: C.order });
      S.tween(hd.el, f - 4, f, { scale: 1 }, { scale: 1.04, transformOrigin: "0% 50%" }, "power2.out");
      S.tween(hd.el, f, f + 8, { scale: 1.04 }, { scale: 1 }, "power2.inOut");
      arrive(S, ringOf(key), f, "mask", { dur: 8 });
      return H;
    };
    H.unlight = (key, f) => {
      const hd = heads[key];
      S.set(hd.band, f, { backgroundColor: C.ink2 });
      if (rings[key]) S.set(rings[key], f, { opacity: 0 });
      return H;
    };
    (o.lit || []).forEach((k) => { S.init(heads[k].band, { backgroundColor: C.order }); S.init(ringOf(k), { opacity: 1 }); }); // lit from frame 0, no move
    // title plate (an ink sign over the card) + small line
    const tp = B.plateEl(el, o.titleText || "簡化的雲端架構圖", K.titleSize, "order");
    place(tp, { x: K.titleX, y: K.titleY, z: 6 });
    const tpw = Math.max(10, K.titleSize * 0.24) + K.titleSize * 0.42 + B.textW(o.titleText || "簡化的雲端架構圖", K.titleSize, 900, 0.02) + K.titleSize * 0.5;
    const small = mk("div", "bt-small", el, { left: px(K.titleX + tpw + 24), top: px(K.titleY + (K.titleSize * 1.5 - 40) / 2 - 1.6), fontSize: "40px", zIndex: "6" });
    small.textContent = o.titleSmall || "Vortex 參考・AWS";
    if (!o.title) S.init([tp, small], { opacity: 0 });
    let titled = !!o.title;
    H.title = (f) => { titled = true; arrive(S, tp, f, "flip", { dur: 9 }); arrive(S, small, f + 6, "mask", { dur: 8 }); return H; };
    H.pulseEmpty = (f, q) => {
      const keys = q && q.keys;
      Object.values(slots).forEach((s) => {
        if (s.filled <= f || (keys && keys.indexOf(s.col) < 0)) return;
        S.tween(s.el, f - 5, f, { borderWidth: 3 }, { borderWidth: 9 }, "power2.out");
        S.tween(s.el, f, f + 9, { borderWidth: 9 }, { borderWidth: 3 }, "power2.inOut");
      });
      return H;
    };
    // placement
    H.place = (f0, f1, to, e) => { addMove({ f0, f1, to, ease: e || "inOut2" }); return H; };
    H.cut = (f, to) => { addMove({ f0: f - 0.02, f1: f - 0.01, to, ease: "none" }); return H; };
    H.peek = (f, q) => {
      q = q || {};
      const s = q.s || 0.5, d = q.dur || 14, x = q.x == null ? 120 : q.x;
      const band1 = L.body.y + K.bodyPad + L.bandH + (q.edge == null ? K.bodyPad : q.edge);
      const y = 1080 - band1 * s;
      outer.setAttribute("data-layout-allow-overflow", ""); // rises from below the frame edge
      let from = { x, y: 1080 - L.body.y * s + 24, s }, to = { x, y, s };
      if (q.cam) { from = worldOf(S, from, f - d); to = worldOf(S, to, f); } // screen placement → the world, at those frames
      addMove({ f0: f - d, f1: f, from, to, ease: "expo" });
      return H;
    };
    H.rise = (f0, f1, to) => H.place(f0, f1, to || { x: 0, y: 0, s: 1 }, "inOut2");
    // ---- framing (units 3 on): a placement {x, y, s, ok} that shows a target whole and readable, with every other slot,
    // header and title either whole on screen or wholly off it (no half-cut tile in a settled frame), nothing to read
    // in the tag's corner (top-left 300 x 124) or the brand corner (bottom-right 290 x 120).
    // target: "all" | "band:N" (1-based) | a column key (e.g. the Config column) | an AWS id (its column) | [keys…]
    // q: {s (band 1, column 1.25, all: fit), minS: 1, maxS: 1.6, cx: 960, cy: 560 (where the target's centre goes),
    //     tag: true (keep the tag corner clear), cam: false (the card is in the world: convert at the frame), f}
    const items = () => {
      const it = [];
      L.cols.forEach((c) => {
        it.push({ col: c.key, band: c.band, r: { x: c.x, y: c.y, w: c.w, h: K.headH } });
        c.slots.forEach((sl) => it.push({ col: c.key, band: c.band, r: { x: sl.x, y: sl.y, w: sl.w, h: sl.h } }));
      });
      if (titled) {
        it.push({ title: true, r: { x: K.titleX, y: K.titleY, w: tpw, h: K.titleSize * 1.5 } });
        it.push({ title: true, r: { x: K.titleX + tpw + 24, y: K.titleY + (K.titleSize * 1.5 - 40) / 2, w: B.textW(small.textContent, 40, 700), h: 40 } });
      }
      return it;
    };
    const colOf = (t) => { if (heads[t]) return t; const sl = slots[t]; return sl ? sl.col : null; };
    H.frameAt = (target, q) => {
      q = q || {};
      const all = items(), keys = Array.isArray(target) ? target.map(colOf) : null;
      const band = typeof target === "string" && target.indexOf("band:") === 0 ? +target.slice(5) - 1 : null;
      const isT = (i) => target === "all" || (band != null ? i.band === band : keys ? keys.indexOf(i.col) >= 0 : !i.title && i.col === colOf(target));
      const T = all.filter(isT), O = all.filter((i) => !isT(i));
      if (!T.length) throw new Error("termCard.frameAt: no such target " + target);
      const bx0 = Math.min(...T.map((i) => i.r.x)) - 12, by0 = Math.min(...T.map((i) => i.r.y)) - 12;
      const bx1 = Math.max(...T.map((i) => i.r.x + i.r.w)) + 12, by1 = Math.max(...T.map((i) => i.r.y + i.r.h)) + 12; // + ring
      const SAFE = { x0: 40, y0: 24, x1: 1880, y1: 1056 }, FRAME = { x0: 0, y0: 0, x1: 1920, y1: 1080 }, FR = { x0: 6, y0: 6, x1: 1914, y1: 1074 };
      const NO = [{ x0: 1630, y0: 960, x1: 1920, y1: 1080 }].concat(q.tag === false ? [] : [{ x0: 0, y0: 0, x1: 300, y1: 124 }]);
      const fit = Math.min((SAFE.x1 - SAFE.x0) / (bx1 - bx0), (SAFE.y1 - SAFE.y0 - (q.tag === false ? 0 : 100)) / (by1 - by0));
      const s0 = q.s || (target === "all" ? fit : band != null ? 1 : 1.25), minS = target === "all" ? Math.min(fit, s0) : q.minS || 1;
      const maxS = target === "all" ? fit : Math.min(q.maxS || 1.6, fit);
      const sc = [Math.max(minS, Math.min(maxS, s0))];
      for (let k = 1; k <= 12; k++) [s0 + 0.05 * k, s0 - 0.05 * k].forEach((v) => { if (v >= minS - 1e-9 && v <= maxS + 1e-9) sc.push(v); });
      const inside = (R, A) => R.x0 >= A.x0 && R.y0 >= A.y0 && R.x1 <= A.x1 && R.y1 <= A.y1;
      const hits = (R, A) => R.x0 < A.x1 && R.x1 > A.x0 && R.y0 < A.y1 && R.y1 > A.y0;
      const cx = (bx0 + bx1) / 2, cy = (by0 + by1) / 2;
      const ok = (s, X, Y) => {
        const R = (r) => ({ x0: X + s * r.x, y0: Y + s * r.y, x1: X + s * (r.x + r.w), y1: Y + s * (r.y + r.h) });
        for (const i of T) { const r = R(i.r); if (NO.some((n) => hits(r, n))) return false; }
        for (const i of O) { const r = R(i.r); if (hits(r, FRAME) && (!inside(r, FR) || NO.some((n) => hits(r, n)))) return false; } // whole and clear, or off screen
        return true;
      };
      const EX = [FRAME.x0 - 1, FRAME.x1 + 1, FR.x0, FR.x1, SAFE.x0, SAFE.x1, 300, 1630], EY = [FRAME.y0 - 1, FRAME.y1 + 1, FR.y0, FR.y1, SAFE.y0, SAFE.y1, 124, 960];
      const boxes = all.map((i) => i.r).concat([{ x: bx0, y: by0, w: bx1 - bx0, h: by1 - by0 }]);
      // offsets where an edge of some item meets a boundary (inside the range the target allows), nearest the goal first
      const crit = (lo, hi, pref, E, k0, kw, s) => {
        const v = [pref];
        for (const r of boxes) for (const e of E) { v.push(e - s * r[k0], e - s * (r[k0] + r[kw])); }
        const u = Array.from(new Set(v.filter((t) => t >= lo - 1e-6 && t <= hi + 1e-6).map((t) => Math.round(t * 2) / 2)));
        return u.sort((a, b) => Math.abs(a - pref) - Math.abs(b - pref) || a - b);
      };
      for (const s of sc) {
        const Xlo = SAFE.x0 - s * bx0, Xhi = SAFE.x1 - s * bx1, Ylo = SAFE.y0 - s * by0, Yhi = SAFE.y1 - s * by1;
        if (Xlo > Xhi || Ylo > Yhi) continue;
        // where the target's centre should go: centred (bands, columns) or near the left edge (the whole card)
        const gx = q.cx != null ? q.cx : target === "all" ? 72 + s * (cx - bx0) : 960, gy = q.cy == null ? 560 : q.cy;
        const Xp = Math.max(Xlo, Math.min(Xhi, gx - s * cx)), Yp = Math.max(Ylo, Math.min(Yhi, gy - s * cy));
        const Xs = crit(Xlo, Xhi, Xp, EX, "x", "w", s), Ys = crit(Ylo, Yhi, Yp, EY, "y", "h", s);
        let best = null, bestD = Infinity;
        for (const Y of Ys) {
          const dy = Math.abs(Y - Yp);
          if (dy >= bestD) break;
          // items cut by the top or bottom edge at this Y must be off screen sideways: the X range that allows it
          let a = Xlo, b = Xhi, dead = false;
          for (const i of O) {
            const y0 = Y + s * i.r.y, y1 = Y + s * (i.r.y + i.r.h);
            if (!(y0 < FRAME.y1 && y1 > FRAME.y0) || (y0 >= FR.y0 && y1 <= FR.y1)) continue;
            const offL = -s * (i.r.x + i.r.w), offR = FRAME.x1 - s * i.r.x; // X ≤ offL or X ≥ offR
            if (offL >= b) continue; if (offR <= a) continue;
            if (offL < a && offR > b) { dead = true; break; }
            if (offL >= a && offR > b) b = offL; else if (offR <= b && offL < a) a = offR; else { dead = true; break; }
          }
          if (dead || a > b) continue;
          for (const X of Xs) {
            if (X < a - 1e-6 || X > b + 1e-6) continue;
            const d = dy + Math.abs(X - Xp);
            if (d >= bestD) break;
            if (ok(s, X, Y)) { best = { X, Y }; bestD = d; break; }
          }
        }
        if (best) return conv({ x: best.X, y: best.Y, s, ok: true }, q);
      }
      const gx0 = q.cx == null ? 960 : q.cx, gy0 = q.cy == null ? 560 : q.cy;
      return conv({ x: gx0 - s0 * cx, y: gy0 - s0 * cy, s: s0, ok: false }, q); // nothing clean: centred, flagged
    };
    const conv = (p, q) => (q.cam ? Object.assign(worldOf(S, p, q.f || 0), { ok: p.ok }) : p);
    H.frame = (f0, f1, target, q) => H.place(f0, f1, H.frameAt(target, Object.assign({ f: f1 }, q)), (q && q.ease) || "inOut2");
    H.frameCut = (f, target, q) => H.cut(f, H.frameAt(target, Object.assign({ f }, q)));
    return H;
  });
  // screen <-> world through the camera at frame f (shake ignored): boxes {x, y, w, h} and placements {x, y, s}
  const camAt = (S, f) => { const k = S.cam.at(f); return { z: k.z, tx: 960 - k.z * k.cx, ty: 540 - k.z * k.cy }; };
  B.termScreenBox = (S, b, f) => { const c = camAt(S, f); return { x: c.tx + c.z * b.x, y: c.ty + c.z * b.y, w: b.w * c.z, h: b.h * c.z }; };
  B.termWorldBox = (S, b, f) => { const c = camAt(S, f); return { x: (b.x - c.tx) / c.z, y: (b.y - c.ty) / c.z, w: b.w / c.z, h: b.h / c.z }; };
  const worldOf = (S, p, f) => { const c = camAt(S, f); return { x: (p.x - c.tx) / c.z, y: (p.y - c.ty) / c.z, s: p.s / c.z }; };
})();
