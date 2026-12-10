/* desk-photo.js — photos and real footage on the desk (TREATMENT "Photos and real footage", 2026-12-09): the photo
   print, a picture filling the tablet, the contact sheet, detector boxes and the threshold ruler, the ranked column,
   the monitor that plays a blurred VORTEX recording, the store manager's phone, and S.markWord (a made-up word in a
   bubble turns red). Time arguments are scene-local
   frames; a single frame names the frame the move is complete on. A picture is drawn in its own px (px: [1536, 864],
   the course's test pictures): detector boxes are given in those px, are children of the picture, and stay on it
   when the print, the tablet or the camera moves. Nothing is drawn over a photo except boxes, rings and labels. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });
  const PX = [1536, 864], LABEL = "AI 生成的測試畫面";
  D.photoLabel = LABEL;
  /** zh names shown beside a detector's labels (pass zh to a box to use another; the episode's name wall decides) */
  D.cocoZh = { person: "人", refrigerator: "冰箱", skateboard: "滑板", pottedplant: "盆栽", bottle: "瓶子", bowl: "碗",
    backpack: "背包", handbag: "手提包", "cell phone": "手機", suitcase: "行李箱", chair: "椅子", car: "汽車", truck: "卡車" };

  /* D.photoEl(parent, {src, px: [1536, 864], x, y, w, h, fit: "cover" | "contain", z}) — a picture shown w × h (h: the
     picture's own aspect) with a layer for boxes over it; no timing. k = element px per picture px; at(x, y) maps a
     picture point into the element. "cover" fills w × h (trimmed evenly), "contain" letterboxes it on ink. */
  D.photoEl = function (parent, o) {
    const px = o.px || PX, w = o.w, h = o.h || Math.round((w * px[1]) / px[0]);
    const k = (o.fit === "contain" ? Math.min : Math.max)(w / px[0], h / px[1]);
    const iw = px[0] * k, ih = px[1] * k, ox = (w - iw) / 2, oy = (h - ih) / 2;
    const el = D.mk("div", "dk-abs", parent, { left: o.x || 0, top: o.y || 0, width: w, height: h, overflow: "hidden", background: C.ink, zIndex: o.z || 1 });
    const img = D.mk("img", "dk-abs", el, { left: ox, top: oy, width: iw, height: ih, objectFit: "fill" });
    img.alt = "";
    img.src = o.src;
    const layer = D.mk("div", "dk-abs", el, { left: 0, top: 0, width: w, height: h, zIndex: 2 });
    return { el, img, layer, w, h, k, ox, oy, px, at: (x, y) => ({ x: ox + x * k, y: oy + y * k }) };
  };

  /** Desk.wrap for short Chinese text, except that a run of Latin letters or digits is never split, a number keeps
      the character after it (its unit: 10點 | 14分), closing punctuation never starts a line, and the words in `keep`
      (marked words) stay whole. maxW: a width, or a function of the line's index (lines beside a thumbnail) */
  const reEsc = (t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  function wrapRuns(text, size, face, maxW, keep) {
    const W = typeof maxW === "function" ? maxW : () => maxW;
    const noStart = "，。、：；！？）」』》％%", lines = [], units = [];
    const kp = (keep || []).filter(Boolean).map(reEsc).join("|");
    const toks = String(text).match(new RegExp((kp ? kp + "|" : "") + "[A-Za-z0-9.:%'\\-/]+|[\\s\\S]", "gu")) || [];
    toks.forEach((t, i) => {
      const glue = units.length && (noStart.includes(t[0]) || (/^[0-9]/.test(toks[i - 1]) && /^[㐀-鿿]$/u.test(t)));
      if (glue) units[units.length - 1] += t; else units.push(t);
    });
    let cur = "";
    for (const u of units) {
      if (cur && D.tw(cur + u, size, face) > W(lines.length)) { lines.push(cur); cur = u === " " ? "" : u; }
      else cur += u;
    }
    if (cur) lines.push(cur);
    return lines;
  }

  /** a line's HTML with the marked words in stamp red over a red underline (TREATMENT: words the model made up),
      positioned inside the line element (dk-txt, size px, face) */
  function markedLine(line, marks, size, face) {
    const ws = (marks || []).map((m) => (typeof m === "string" ? m : m.word)).filter((w) => w && line.includes(w));
    if (!ws.length) return D.esc(line);
    let html = "", i = 0;
    const re = new RegExp(ws.map(reEsc).join("|"), "g");
    for (let m; (m = re.exec(line)); ) {
      html += D.esc(line.slice(i, m.index));
      const x = D.tw(line.slice(0, m.index), size, face), w = D.tw(m[0], size, face);
      html += `<span style="color:${C.red}">${D.esc(m[0])}</span><i class="dk-abs" style="left:${x.toFixed(1)}px;top:${size + 6}px;width:${w.toFixed(1)}px;height:5px;background:${C.red}"></i>`;
      i = m.index + m[0].length;
    }
    return html + D.esc(line.slice(i));
  }

  /* S.markWord(H, word, f) — a word the model made up turns stamp red on f, with a red underline drawn under it (3
     frames), in a handle whose text is laid out a character at a time (H.chars: S.bubble, so also while it types). The
     same look as sentence.mark(word, f, "red"); phone.land(..., {marks}) carries it onto the banner. Returns H. */
  D.def("markWord", function (S, H, word, f) {
    const cs = H.chars || [], want = [...word];
    let k = -1;
    for (let i = 0; i + want.length <= cs.length && k < 0; i++) if (want.every((ch, j) => cs[i + j].textContent === ch)) k = i;
    if (k < 0) throw new Error(`S.markWord: "${word}" is not in this handle's text`);
    const els = cs.slice(k, k + want.length), face = (/dk-(bold|black|mono)\b/.exec(H.el.className) || [0, "bold"])[1];
    const byLine = new Map();
    els.forEach((el) => { const ln = el.parentNode; if (!byLine.has(ln)) byLine.set(ln, []); byLine.get(ln).push(el); });
    byLine.forEach((group, ln) => {
      const size = parseFloat(ln.style.fontSize), kids = [...ln.children], i0 = kids.indexOf(group[0]);
      const pre = kids.slice(0, i0).reduce((a, c) => a + D.tw(c.textContent, size, face), 0);
      const w = group.reduce((a, c) => a + D.tw(c.textContent, size, face), 0);
      const ul = D.mk("i", "dk-abs", ln, { left: pre, top: size + 6, width: w, height: 5, background: C.red });
      S.init(ul, { scaleX: 0, transformOrigin: "0 50%" });
      S.to(ul, f - 3, f, { scaleX: 1 }, "power2.out");
    });
    S.to(els, f - 2, f, { color: C.red }, "none");
    return H;
  });

  /** the taped label 「AI 生成的測試畫面」 on `parent` (its own px): right end `inset` px left of x, centred on y */
  function tapeOn(S, parent, x, y, size, inset, hidden) {
    const T = D.tape(S, { text: LABEL, size, face: "bold", parent, x: 0, y: 0, z: 8, hidden });
    const tx = Math.round(x - inset - T.w), ty = Math.round(y - T.h / 2);
    T.el.style.left = D.px(tx);
    T.el.style.top = D.px(ty);
    T.box.x = tx; T.box.y = ty;
    return T;
  }

  // ------------------------------------------------------------------ the print
  /* S.print({src, id, x, y, w: 640, px, label: true, labelSize: 40, idSize: 40, hidden, z, parent, hud}) — a test
     picture as a photo print lying level on the desk: 3 px ink edge, 14 px cream border (deeper at the foot, where the
     id sits in mono), flat shadow, and the taped label 「AI 生成的測試畫面」 across its top edge (right; label: false
     for none). w = the picture's width; the print is w + 34 wide (P.w × P.h). Arrives and leaves like any handle.
     amber(f) / plain(f) — the amber edge (the print under discussion) on / off on f.
     box({box, label, score, zh, kind, …}) — a detector box on its picture (S.detectorBox with on: this print).
     Parts: .photo (D.photoEl: .k, .at), .tape (label handle or null), .idEl. */
  D.def("print", function (S, o) {
    const px = o.px || PX, b = 14, ln = 3, w = o.w || 640, ph = Math.round((w * px[1]) / px[0]);
    const is = o.idSize || 40, foot = Math.max(b, Math.round(is * 1.45));
    const W = w + 2 * (b + ln), Hh = ph + b + foot + 2 * ln;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: Hh, background: C.paper, border: `${ln}px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: o.z || 20 });
    const photo = D.photoEl(e, { src: o.src, px, x: b, y: b, w, h: ph });
    const idEl = o.id == null ? null : D.mk("div", "dk-txt dk-mono", e, { left: b, top: b + ph + Math.round((foot - is) / 2), fontSize: is, color: C.ink }, D.esc(o.id));
    // the amber edge: an 8 px band round the outside of the print, off until amber(f)
    const edge = D.mk("i", "dk-abs", e, { left: -ln - 8, top: -ln - 8, width: W + 16, height: Hh + 16, border: `8px solid ${C.amber}`, borderRadius: "10px", zIndex: 0 });
    S.init(edge, { autoAlpha: 0 });
    const P = Object.assign(H0(S, e, o.x, o.y, W, Hh, o), { w: W, h: Hh, pw: w, ph, photo, idEl, edgeEl: edge, tape: null });
    // the id's box in the print's own px (from its outer top-left corner): the contact sheet's lift reads it
    P.idBox = idEl && { x: ln + b, y: ln + b + ph + Math.round((foot - is) / 2), w: Math.ceil(D.tw(String(o.id), is, "mono")), h: is };
    if (o.label !== false) P.tape = tapeOn(S, e, W - ln, -ln, o.labelSize || 40, 26);
    P.amber = (f) => { S.set(edge, f, { autoAlpha: 1 }); return P; };
    P.plain = (f) => { S.set(edge, f, { autoAlpha: 0 }); return P; };
    // box() adds a detector box; it keeps the handle's x, y, w, h (H.box), which in() and out() read
    P.box = Object.assign((det) => D.detectorBox(S, Object.assign({ on: P }, det)), P.box);
    return P;
  });

  /* S.tabletPhoto({tablet: T, src, px, fit: "cover", label: true, labelSize: 40, hidden, z}) — a test picture filling
     the screen of a tablet made with S.tablet (it is laid into T.screen; the tablet itself is unchanged). The taped
     label sits across the screen's top edge (right) for as long as the picture shows. For an uncropped picture make
     the tablet at its aspect: h = (w − 68) × 864 / 1536 + 68 (default bezel 34). Handle: in/out/show/hide (the label
     follows) and box({...}) — a detector box on the picture. Parts: .photo, .tape, .tablet. */
  D.def("tabletPhoto", function (S, o) {
    const T = o.tablet, bz = T.sx - T.box.x;
    const photo = D.photoEl(T.screen, { src: o.src, px: o.px, w: T.sw, h: T.sh, fit: o.fit || "cover", z: o.z || 3 });
    const H = Object.assign(H0(S, photo.el, T.sx, T.sy, T.sw, T.sh, o), { photo, tablet: T, tape: null });
    if (o.label !== false) {
      const tp = (H.tape = tapeOn(S, T.el, T.w - bz, bz, o.labelSize || 40, 36, !!o.hidden));
      const base = { in: H.in, out: H.out, show: H.show, hide: H.hide };
      H.in = (f, how, oo) => { base.in(f, how, oo); tp.show(f); return H; };
      H.show = (f) => { base.show(f); tp.show(f); return H; };
      H.out = (f, how, oo) => { base.out(f, how, oo); tp.hide(how === "cut" ? f : f - ((oo && oo.dur) || 6)); return H; };
      H.hide = (f) => { base.hide(f); tp.hide(f); return H; };
    }
    H.box = Object.assign((det) => D.detectorBox(S, Object.assign({ on: H }, det)), H.box);   // keeps x, y, w, h
    return H;
  });

  /* S.contactSheet({prints: [{src, id}], cols: 5, x, y, w: 1800, gap: 28, colGap, rowGap, px, idSize: 40, label: true,
     hidden, z}) — test pictures as prints in a level grid (never rotated), reading order, ids in mono on their
     borders, one taped label for the whole sheet (top right). w = the grid's width; every print gets
     (w − (cols − 1)·colGap) / cols. gap sets both gaps; colGap / rowGap set one (each defaults to gap).
       deal(f0, step: 3) — the prints drop in reading order (5 frames each), the label with the last
       amber(i, f) / plain(i, f) — the amber edge on print i (amber clears the one lit before)
       lift(i, f0, f1, {x, y, w, label: true, amber: false}) — print i rises out of the grid (4 frames) and travels
         over the sheet, growing, until its picture is w wide with its top-left corner at world (x + 17, y + 17); on
         f1 it is swapped for a print made at that size (picture in the same place; border 14 px, ink edge 3 px and
         id 40 px again instead of scaled up), which gets its own label as it lands; its amber edge goes as it lands
         unless amber: true. An id (or the sheet's label) a print covers wholly is taken off on the frame it is
         covered, since the check reads text under an opaque print as hidden text, and comes back when it is clear;
         one the landed print covers in part stays and is reported: choose x, y, w so that it covers each id wholly
         or not at all. Returns the landed print (a S.print handle: put detector boxes on it with .box({...}), scale 1)
       back(i, f0, f1) — it returns to its place (the scaled print again); what it covered comes back on the frame
         it shows again
     Parts: .prints (print handles), .cell(i) → its world box {x, y, w, h}, .lifted(i) → the landed print, .w, .h */
  D.def("contactSheet", function (S, o) {
    const items = o.prints || [], cols = o.cols || 5, gap = o.gap == null ? 28 : o.gap, w = o.w || 1800, ls = o.labelSize || 40;
    const cg = o.colGap == null ? gap : o.colGap, rg = o.rowGap == null ? gap : o.rowGap;   // gap = both
    const PW = Math.floor((w - (cols - 1) * cg) / cols), rows = Math.ceil(items.length / cols);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: 10, zIndex: o.z || 20 });
    const cells = [], prints = items.map((it, i) => {
      const cx = (i % cols) * (PW + cg), P = D.print(S, { parent: g, src: it.src, id: it.id, px: it.px || o.px, x: cx, y: 0, w: PW - 34, label: false, idSize: o.idSize, z: 2 });
      const cy = Math.floor(i / cols) * (P.h + rg);
      P.el.style.top = D.px(cy); P.box.y = cy;
      cells.push({ x: cx, y: cy });
      return P;
    });
    const ph = prints.length ? prints[0].h : 0, h = rows * ph + (rows - 1) * rg;
    g.style.height = D.px(h);
    const G = Object.assign(H0(S, g, o.x, o.y, w, h, o), { prints, w, h, tape: null });
    if (o.label !== false) G.tape = tapeOn(S, g, w, 0, ls, 30);
    G.cell = (i) => ({ x: o.x + cells[i].x, y: o.y + cells[i].y, w: prints[i].w, h: prints[i].h });
    G.deal = (f0, step) => {
      step = step || 3;
      prints.forEach((P, i) => P.in(f0 + i * step, "drop", { dur: 5 }));
      if (G.tape) G.tape.in(f0 + (prints.length - 1) * step + 6, "drop", { dur: 4 });
      return G;
    };
    let lit = -1;
    G.amber = (i, f) => { if (lit >= 0 && lit !== i) prints[lit].plain(f); prints[i].amber(f); lit = i; return G; };
    G.plain = (i, f) => { prints[i].plain(f); if (lit === i) lit = -1; return G; };
    const lifted = {}, covered = {};
    // the texts print i could cover, as boxes in the sheet's px: the other prints' ids and the sheet's label
    const texts = (i) => {
      const out = [];
      prints.forEach((Q, j) => {
        if (j === i || !Q.idBox) return;
        const x = cells[j].x + Q.idBox.x, y = cells[j].y + Q.idBox.y;
        out.push({ el: Q.idEl, r: [x, y, x + Q.idBox.w, y + Q.idBox.h] });
      });
      if (G.tape) out.push({ el: G.tape.el, r: [G.tape.box.x, G.tape.box.y, G.tape.box.x + G.tape.w, G.tape.box.y + G.tape.h] });
      return out;
    };
    // print i's box in the sheet's px with its transform (x, y, scale about its centre)
    const boxOf = (i, x, y, s) => {
      const P = prints[i], cx = cells[i].x + P.w / 2 + x, cy = cells[i].y + P.h / 2 + y;
      return [cx - (P.w / 2) * s, cy - (P.h / 2) * s, cx + (P.w / 2) * s, cy + (P.h / 2) * s];
    };
    const holds = (a, r) => a[0] <= r[0] - 2 && a[1] <= r[1] - 2 && a[2] >= r[2] + 2 && a[3] >= r[3] + 2;
    const overlaps = (a, r) => a[0] < r[2] && a[2] > r[0] && a[1] < r[3] && a[3] > r[1];
    // the first frame of a tween over [fa, fb] (ease) on which test(eased progress) holds, or null
    const firstFrame = (fa, fb, ease, test) => {
      const E = gsap.parseEase(ease);
      for (let f = fa; f <= fb; f++) if (test(E((f - fa) / Math.max(1, fb - fa)))) return f;
      return null;
    };
    G.lift = (i, f0, f1, t) => {
      t = t || {};
      const P = prints[i], k = (t.w || P.pw) / P.pw, c = G.cell(i), bd = 17;   // 17 = 3 px edge + 14 px border
      // the scaled print's picture lands at world (t.x + 17, t.y + 17), where the landed print has its picture
      const dx = t.x + bd - bd * k + (P.w * k) / 2 - (c.x + P.w / 2), dy = t.y + bd - bd * k + (P.h * k) / 2 - (c.y + P.h / 2);
      S.set(P.el, f0, { zIndex: 40 });
      S.to(P.el, f0, f0 + 4, { y: -12, scale: 1.04 }, "power2.out");
      S.to(P.el, f0 + 4, f1, { x: dx, y: dy, scale: k }, "power2.inOut");
      const it = items[i], Q = D.print(S, { parent: g, src: it.src, id: it.id, px: it.px || o.px, x: t.x - o.x, y: t.y - o.y, w: P.pw * k, label: false, idSize: o.idSize, z: 41, hidden: true });
      S.set(P.el, f1, { autoAlpha: 0 });
      Q.show(f1);
      if (t.amber && lit === i) Q.amber(f1);
      const end = boxOf(i, dx, dy, k), qb = [Q.box.x, Q.box.y, Q.box.x + Q.w, Q.box.y + Q.h], cov = [];
      texts(i).forEach((tx) => {
        const underQ = holds(qb, tx.r);
        if (holds(end, tx.r)) {
          const f = firstFrame(f0 + 4, f1, "power2.inOut", (E) => holds(boxOf(i, dx * E, -12 + (dy + 12) * E, 1.04 + (k - 1.04) * E), tx.r));
          S.set(tx.el, f == null ? f1 : f, { autoAlpha: 0 });
          if (!underQ) S.set(tx.el, f1, { autoAlpha: 1 });   // the landed print is smaller than the scaled one
          cov.push(tx);
        }
        if (!underQ && overlaps(qb, tx.r)) console.warn("contactSheet.lift: print " + i + " covers a label in part; move or size the lift");
      });
      covered[i] = { cov, dx, dy, k };
      if (t.label !== false) {
        const tp = tapeOn(S, Q.el, Q.w - 3, -3, ls, 26, true);
        tp.in(f1 + 5, "drop", { dur: 4 });
        Q.tape = tp;
      }
      lifted[i] = Q;
      if (lit === i && !t.amber) G.plain(i, f1);   // lifted, it is the subject: the edge goes (amber: true keeps it)
      return Q;
    };
    G.lifted = (i) => lifted[i] || null;
    G.back = (i, f0, f1) => {
      if (lifted[i]) { lifted[i].hide(f0); S.set(prints[i].el, f0, { autoAlpha: 1 }); delete lifted[i]; }
      S.to(prints[i].el, f0, f1, { x: 0, y: 0, scale: 1 }, "power2.inOut");
      S.set(prints[i].el, f1, { zIndex: 2 });
      const L = covered[i];
      if (L) {
        L.cov.forEach((tx) => {
          S.set(tx.el, f0, { autoAlpha: 0 });   // under the scaled print again
          const f = firstFrame(f0, f1, "power2.inOut", (E) => !holds(boxOf(i, L.dx * (1 - E), L.dy * (1 - E), L.k + (1 - L.k) * E), tx.r));
          S.set(tx.el, f == null ? f1 : f, { autoAlpha: 1 });
        });
        delete covered[i];
      }
      return G;
    };
    return G;
  });

  // ------------------------------------------------------------------ detector boxes and the threshold
  const KIND = { right: C.teal, wrong: C.red, low: C.grey }, ON = { right: C.ink, wrong: C.paper, low: C.ink };
  /* S.detectorBox({on: print | tabletPhoto | D.photoEl, box: [x0, y0, x1, y1], label: "person", score: 0.9211, zh,
     kind: "right" | "wrong" | "low", base, digits: 2, fig, size: 40, scale: 1, tab: "auto" | "above" | "inside" |
     "below" | "above-right" | "inside-right" | "below-right", hidden, z}) — a detector's box on a picture, in the picture's own px (lab/ep01_detect.json boxes as they
     are): a 4 px outline over a thin ink keyline and a label tab `person 0.92` (JetBrains Mono Bold) with the zh name
     beside it (Noto Bold; default Desk.cocoZh[label]). Teal = a right label, stamp red = a wrong label, grey dashed =
     below the threshold. The figure is the score to `digits` places (or `fig` as given). Sizes are screen px when the
     picture is shown at `scale`: pass the SMALLEST camera z × print scale the box is seen at (a print lifted 2× or
     a camera at z 0.8 changes it), so the tab never reads under `size` px (≥ 40); the outline is 4 px.
     The tab sits on the box's top-left corner, outside it ("above"; inside when there is no room above); "inside" and
     "below" put it there, and the "-right" sides on the box's right corner (right edges aligned): pick sides so that
     no tab covers another box's outline or tab; it never leaves the picture (it slides left at the right edge). The box is a child of the picture: it moves with the print,
     the tablet and the camera.
       in(f) — snaps on: the tab at once, the outline locking on from 1.12× in 3 frames (in(f, how): another entrance)
       right(f) / wrong(f) / low(f) — changes its kind on f · up(f) — back to the kind it had before low()
     Parts: .score, .kind, .tabEl, .tabBox (in the picture element's px). */
  D.def("detectorBox", function (S, o) {
    const ph = o.on && o.on.photo ? o.on.photo : o.on;
    const sc = o.scale || 1, fs = (o.size || 40) / sc, lw = 4 / sc, kl = 1.5 / sc, bd = 3 / sc;
    const a = ph.at(o.box[0], o.box[1]), b = ph.at(o.box[2], o.box[3]), bw = b.x - a.x, bh = b.y - a.y;
    const g = D.mk("div", "dk-abs", ph.layer, { left: 0, top: 0, width: ph.w, height: ph.h, zIndex: o.z || 2 });
    const m = lw / 2 + kl + 2, s = D.svgBox(g, a.x - m, a.y - m, bw + 2 * m, bh + 2 * m, 1);
    const r = { x: m, y: m, width: bw, height: bh, fill: "none" }, dash = `${(16 / sc).toFixed(2)} ${(10 / sc).toFixed(2)}`;
    const k0 = o.kind || "right", solid = D.sv("g", {}, s.svg), dashed = D.sv("g", {}, s.svg);
    D.sv("rect", Object.assign({ stroke: C.ink, "stroke-width": lw + 2 * kl }, r), solid);
    const line = D.sv("rect", Object.assign({ stroke: KIND[k0 === "low" ? "wrong" : k0], "stroke-width": lw }, r), solid);
    D.sv("rect", Object.assign({ stroke: C.ink, "stroke-width": lw + 2 * kl, "stroke-dasharray": dash }, r), dashed);
    D.sv("rect", Object.assign({ stroke: C.grey, "stroke-width": lw, "stroke-dasharray": dash }, r), dashed);
    S.init(k0 === "low" ? solid : dashed, { autoAlpha: 0 });
    // the tab
    const fig = o.fig != null ? String(o.fig) : o.score != null ? Number(o.score).toFixed(o.digits == null ? 2 : o.digits) : "";
    const t1 = [o.label, fig].filter((v) => v != null && v !== "").join(" "), zh = o.zh != null ? o.zh : D.cocoZh[o.label] || "";
    const pad = Math.round(fs * 0.3), gp = zh ? Math.round(fs * 0.3) : 0;
    const tw = Math.round(D.tw(t1, fs, "mono") + gp + (zh ? D.tw(zh, fs, "bold") : 0) + 2 * pad + 2 * bd), th = Math.round(fs * 1.4);
    const want = o.tab || "auto", edge = lw / 2 + kl, side = want.replace(/-right$/, ""), atRight = side !== want;
    let tx = atRight ? b.x + edge - tw : a.x - edge, ty = side === "below" ? b.y + edge : side === "inside" ? a.y + edge : a.y - edge - th;
    if (side === "auto" && ty < 0) ty = a.y + edge;
    tx = D.clamp(tx, 0, ph.w - tw); ty = D.clamp(ty, 0, ph.h - th);
    const tab = D.mk("div", "dk-abs", g, { left: tx, top: ty, width: tw, height: th, background: KIND[k0], color: ON[k0], border: `${bd.toFixed(2)}px solid ${C.ink}`, borderRadius: (6 / sc).toFixed(2) + "px", display: "flex", alignItems: "center", paddingLeft: pad, whiteSpace: "nowrap", lineHeight: 1, zIndex: 3 });
    D.mk("span", "dk-mono", tab, { fontSize: fs }, D.esc(t1));
    if (zh) D.mk("span", "dk-bold", tab, { fontSize: fs, marginLeft: gp }, D.esc(zh));
    const B = Object.assign(H0(S, g, 0, 0, ph.w, ph.h, o), { tabEl: tab, score: o.score, label: o.label, kind: k0, tabBox: { x: tx, y: ty, w: tw, h: th } });
    S.init(g, { transformOrigin: `${(a.x + bw / 2).toFixed(1)}px ${(a.y + bh / 2).toFixed(1)}px` });
    const baseIn = B.in;
    B.in = (f, how, oo) => {   // the tab is there at once (it stays put: nothing above it gets covered); the outline locks on
      if (how && how !== "snap") return baseIn(f, how, oo);
      baseIn(f - 3, "cut");
      S.set(s.box, f - 3, { scale: 1.12 });
      S.to(s.box, f - 3, f, { scale: 1 }, "power3.out");
      return B;
    };
    let before = k0 === "low" ? o.base || "wrong" : k0;
    const paint = (k, f) => {
      S.set(solid, f, { autoAlpha: k === "low" ? 0 : 1 });
      S.set(dashed, f, { autoAlpha: k === "low" ? 1 : 0 });
      if (k !== "low") S.set(line, f, { attr: { stroke: KIND[k] } });
      S.set(tab, f, { backgroundColor: KIND[k], color: ON[k] });
      B.kind = k;
    };
    B.right = (f) => { paint("right", f); before = "right"; return B; };
    B.wrong = (f) => { paint("wrong", f); before = "wrong"; return B; };
    B.low = (f) => { if (B.kind !== "low") { before = B.kind; paint("low", f); } return B; };
    B.up = (f) => { if (B.kind === "low") paint(before, f); return B; };
    return B;
  });

  /* S.thresholdRuler({x, y, w: 900, at: 0.5, label: "門檻", size: 40, hidden, z}) — the detector's threshold: a ruler
     from 0 to 1 (a tick every 0.1; 0 and 1 in mono under its ends) with the amber mark at `at` and that figure on an
     amber flag above it; the label chip sits above the ruler's left end. Methods:
       apply(f, boxes) — every detector box scoring under the mark turns grey dashed (one every 2 frames from f);
         boxes at or over it keep, or get back, their colour
       move(f0, f1, at) — the mark slides to another threshold; the flag's figure changes on f1
       pin(score, f, {text}) — an ink pin under the ruler at a score, its figure on a chip below it (mono 40)
     Parts: .xAt(v) → world x of value v, .markEl, .at */
  D.def("thresholdRuler", function (S, o) {
    const w = o.w || 900, h = 110, sz = o.size || 40, x0 = 40, span = w - 80;
    const fmt = (v) => String(Number(v.toFixed(2)));
    const e = D.mk("div", "dk-metal", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 28 });
    const s = D.svgBox(e, 0, 0, w, h, 2);
    for (let k = 0; k <= 10; k++) D.sv("path", { d: `M ${x0 + (k * span) / 10} 0 V ${k % 5 === 0 ? 46 : 28}`, style: `stroke:${C.ink};stroke-width:4` }, s.svg);
    [["0", 0], ["1", 1]].forEach(([t, v]) => D.mk("div", "dk-txt dk-mono", e, { left: x0 + v * span - D.tw(t, sz, "mono") / 2, top: 54, fontSize: sz }, t));
    const mx = (v) => x0 + v * span;
    let at = o.at == null ? 0.5 : o.at;
    const at0 = at;
    const mark = D.mk("i", "dk-abs", e, { left: mx(at) - 8, top: -24, width: 16, height: h + 42, background: C.amber, border: `3px solid ${C.ink}`, borderRadius: "4px", zIndex: 4 });
    const flag = (v) => {
      const t = fmt(v), fw = Math.round(D.tw(t, sz, "mono") + sz * 0.8), fh = Math.round(sz * 1.4);
      return D.mk("div", "dk-abs dk-mono", e, { left: mx(v) - fw / 2, top: -24 - fh - 8, width: fw, height: fh, background: C.amber, border: `3px solid ${C.ink}`, borderRadius: "6px", boxShadow: SH(4, 5), fontSize: sz, lineHeight: 1, display: "flex", alignItems: "center", justifyContent: "center", zIndex: 5 }, t);
    };
    let fl = flag(at);
    const R = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h, markEl: mark, label: null });
    if (o.label) R.label = D.chip(S, { text: o.label, x: -3, y: -24 - Math.round(sz * 1.4) - 8 - 6, size: 48, parent: e });
    Object.defineProperty(R, "at", { get: () => at });
    R.xAt = (v) => o.x + 3 + mx(v);
    R.apply = (f, boxes) => {
      let k = 0;
      (boxes || []).forEach((B) => { if (B.score == null) return; if (B.score < at) { B.low(f + 2 * k); k++; } else B.up(f); });
      return R;
    };
    R.move = (f0, f1, v) => {
      const nf = flag(v);   // the new figure waits at the new place; the old flag rides with the mark
      S.init(nf, { autoAlpha: 0 });
      S.to(mark, f0, f1, { x: mx(v) - mx(at0) }, "power2.inOut");
      S.to(fl, f0, f1, { x: mx(v) - mx(at) }, "power2.inOut");
      S.set(fl, f1, { autoAlpha: 0 }); S.set(nf, f1, { autoAlpha: 1 });
      fl = nf; at = v;
      return R;
    };
    R.pin = (v, f, oo) => {
      oo = oo || {};
      const t = oo.text != null ? String(oo.text) : Number(v).toFixed(2), cw = Math.round(D.tw(t, 40, "mono") + 30), ch = 56;
      const p = D.mk("div", "dk-abs", e, { left: mx(v) - cw / 2, top: h + 2, width: cw, height: ch + 22, zIndex: 3 });
      D.mk("div", "dk-abs", p, { left: 0, top: 0, width: cw, height: 24 }, `<svg width="${cw}" height="24"><path d="M ${cw / 2 - 13} 22 L ${cw / 2} 2 L ${cw / 2 + 13} 22 Z" fill="${C.ink}"/></svg>`);
      D.mk("div", "dk-chip dk-mono", p, { left: 0, top: 22, width: cw, height: ch, fontSize: 40, borderRadius: "8px" }, D.esc(t));
      return D.handle(S, p, { x: o.x + mx(v) - cw / 2, y: o.y + h + 2, w: cw, h: ch + 22 }, { hidden: true }).in(f, "drop", { dur: 4, dist: 20 });
    };
    return R;
  });

  // ------------------------------------------------------------------ the ranked column
  /* S.rankedColumn({items: [{src, id, fig}], x, y, w: 380, rows: 3, gap: 24, from: 0, px, idSize: 40, rankSize: 48,
     figSize: 44, label: true, hidden, z}) — prints stacked in a column, each with its rank tag (a number tile `#1`,
     `#2` …, in list order) to its left and an optional figure (mono, paper) to its right. Only `rows` prints show at
     a time, item `from` at the top; w = each picture's width. One taped label for the column (top right).
       scrollTo(i, f0, f1, {slot: 0, ease: "power2.inOut"}) — the column runs so item i sits in visible row `slot`,
         complete on f1; prints outside the window show only while it runs (nothing is cut off at rest), and the ones
         that only pass through run blank, without rank tag, id or figure (too quick to read: the check would flag them)
       discuss(i, f) — the amber edge on print i (the print under discussion; the one before goes plain)
     Parts: .items [{row, tile, print, fig}], .rowH, .w, .h (the window) */
  D.def("rankedColumn", function (S, o) {
    const items = o.items || [], n = items.length, rows = Math.min(o.rows || 3, n), gap = o.gap == null ? 24 : o.gap;
    const pw = o.w || 380, px = o.px || PX, rs = o.rankSize || 48, fz = o.figSize || 44;
    const is = o.idSize || 40, PH = Math.round((pw * px[1]) / px[0]) + 14 + Math.max(14, Math.round(is * 1.45)) + 6, PWo = pw + 34;
    const tagW = Math.round(D.tw("#" + n, rs, "mono") + rs * 0.9), tagH = Math.round(rs * 1.5);
    const figW = Math.max(0, ...items.map((it) => (it.fig != null ? Math.ceil(D.tw(String(it.fig), fz, "mono")) : 0)));
    const W = tagW + 24 + PWo + (figW ? 28 + figW : 0), rowH = PH + gap, winH = rows * rowH - gap;
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: W, height: winH, zIndex: o.z || 20 });
    const win = D.mk("div", "dk-abs", g, { left: -14, top: -14, width: W + 44, height: winH + 40, overflow: "hidden" });
    const inner = D.mk("div", "dk-abs", win, { left: 14, top: 14, width: W, height: n * rowH });
    const its = items.map((it, i) => {
      const row = D.mk("div", "dk-abs", inner, { left: 0, top: i * rowH, width: W, height: PH });
      const tile = D.numTileEl(row, { text: "#" + (i + 1), size: rs, x: 0, y: Math.round((PH - tagH) / 2), w: tagW, h: tagH, z: 2 });
      const P = D.print(S, { parent: row, src: it.src, id: it.id, px: it.px || px, x: tagW + 24, y: 0, w: pw, label: false, idSize: is, z: 3 });
      const fig = it.fig == null ? null : D.mk("div", "dk-txt dk-mono", row, { left: tagW + 24 + PWo + 28, top: Math.round((PH - fz) / 2), fontSize: fz, color: C.paper }, D.esc(it.fig));
      return { row, tile: tile.el, print: P, fig };
    });
    let top = D.clamp(o.from || 0, 0, n - rows);
    S.init(inner, { y: -top * rowH });
    its.forEach((it, i) => { if (i < top || i >= top + rows) S.init(it.row, { autoAlpha: 0 }); });
    const G = Object.assign(H0(S, g, o.x, o.y, W, winH, o), { items: its, rowH, w: W, h: winH, tape: null });
    if (o.label !== false) G.tape = tapeOn(S, g, tagW + 24 + PWo, 0, o.labelSize || 40, 26);
    G.scrollTo = (i, f0, f1, oo) => {
      oo = oo || {};
      const slot = D.clamp(oo.slot || 0, 0, rows - 1), nt = D.clamp(i - slot, 0, n - rows);
      const a = Math.min(top, nt), z = Math.max(top, nt) + rows;
      const shown = (k, t) => k >= t && k < t + rows;
      for (let k = a; k < z; k++) {
        if (shown(k, top)) continue;
        S.set(its[k].row, f0, { autoAlpha: 1 });
        if (!shown(k, nt)) {   // passing through: blank while it runs, its texts back once it is off again
          const tx = [its[k].tile, its[k].print.idEl, its[k].fig].filter(Boolean);
          S.set(tx, f0, { autoAlpha: 0 });
          S.set(tx, f1, { autoAlpha: 1 });
        }
      }
      S.to(inner, f0, f1, { y: -nt * rowH }, oo.ease || "power2.inOut");
      for (let k = a; k < z; k++) if (!shown(k, nt)) S.set(its[k].row, f1, { autoAlpha: 0 });
      top = nt;
      return G;
    };
    let lit = -1;
    G.discuss = (i, f) => { if (lit >= 0 && lit !== i) its[lit].print.plain(f); its[i].print.amber(f); lit = i; return G; };
    return G;
  });

  // ------------------------------------------------------------------ the monitor (real footage)
  /* S.monitor({film: "film", x, y, w: 1400, bezel: 40, plate: "VORTEX 示範站｜錄製 2026-12-09", plateSize: 44,
     hidden, z}) — a real screen recording playing inside a monitor lying level on the desk: the tablet's frame in pale
     teal, larger, the glass at the footage's aspect, the product plate over its top edge, its foot on the bezel
     (plate: false for none).
     The footage is the <video> build.py writes into the scene file (write_comp(..., media=[P.clip("film", F, at)]),
     F = P.footage(...): the blurred recording's proxy, cropped and trimmed); the monitor takes it by name and lays it
     on its glass, with the clip's first frame shown before it plays and its last frame held after it (seek-safe:
     the engine decodes every frame). Nothing in the footage is redrawn.
     still: P.still(file, crop) instead of film — a blurred portal screenshot on the glass, no video (rings, focus,
     toGlass take the screenshot's px). One monitor shows one clip or one still: to change what the screen shows,
     make the next monitor `hidden` at the same x, y and swap by cut (out(f, "cut") / in(f, "cut")).
       ring(f, {x, y, w, h, pad: 14, seed, dur: 8, width: 7}) — a red ink ring drawn on the glass (over the footage,
         not in it) round a rectangle given in the RECORDING's px (before the crop, as film/README.md gives them): a
         squarish hand-drawn loop, a little over one turn, drawn in `dur` frames complete on f; returns {el, clear(f)}
         {z}: the camera zoom it is seen at (focus): width and pad stay screen px
       focus(f0, f1, {x, y, w, h}, {z, ease}) — the camera pushes in on a rectangle of the recording (recording px)
         so that its UI text can be read (the footage's text is about 9 px on the glass at w 1400; z ≈ 4.4 makes 14 px
         UI text about 40 px): between reads, never while new text is read. Default z fits the rectangle in 80 % of
         the frame. Returns z · unfocus(f0, f1) — back to the camera it had before (f1 = f0: a cut, e.g. with
         out(f, "cut") so the monitor leaves while pushed in)
       toGlass(x, y) — recording px → glass px · toWorld(x, y) — recording px → world px
     Parts: .video, .glass, .gw, .gh, .k (glass px per recording px), .at, .frames (the clip on the scene clock),
     .plateH (the plate's handle). */
  D.def("monitor", function (S, o) {
    const st = o.still || null, name = o.film || "film", v = st ? null : document.getElementById(S.id + "-" + name);
    if (!st && !v) throw new Error(`S.monitor: no clip "${name}" in ${S.id} (build.py: write_comp(..., media=[P.clip("${name}", F, at)]))`);
    const ds = v ? v.dataset : {}, crop = st ? st.crop.map(Number) : ds.dkCrop.split(",").map(Number), at = st ? 0 : +ds.dkAt, frames = st ? 0 : +ds.dkFrames;
    const w = o.w || 1400, bz = o.bezel || 40, gw = w - 2 * bz, k = gw / crop[2], gh = Math.round(crop[3] * k), h = gh + 2 * bz;
    const g = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 14 });
    D.mk("div", "dk-abs", g, { left: 0, top: 0, width: w, height: h, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "40px", boxShadow: SH(16, 18) });
    D.mk("i", "dk-abs", g, { left: w / 2 - 9, top: h - bz / 2 - 9, width: 18, height: 18, borderRadius: "50%", background: C.tealDk, border: `3px solid ${C.ink}`, zIndex: 2 });
    const glass = D.mk("div", "dk-abs", g, { left: bz, top: bz, width: gw, height: gh, background: C.ink, borderRadius: "10px", overflow: "hidden", zIndex: 3 });
    // stacking inside the glass is DOM order (no z-index): posters, the video, the frame the engine lays after it, the ink
    const poster = (src) => { const im = D.mk("img", "dk-abs", glass, { left: 0, top: 0, width: gw, height: gh, objectFit: "fill" }); im.alt = ""; im.src = src; return im; };
    if (st) poster(st.src);
    else {
      const first = poster(ds.dkFirst), last = poster(ds.dkLast);
      S.init(last, { autoAlpha: 0 });
      S.set(first, at + frames, { autoAlpha: 0 });
      S.set(last, at + frames, { autoAlpha: 1 });
      Object.assign(v.style, { position: "absolute", left: "0px", top: "0px", width: gw + "px", height: gh + "px", objectFit: "fill" });
      glass.appendChild(v);
    }
    const ink = D.svgBox(glass, 0, 0, gw, gh, 1);
    const M = Object.assign(H0(S, g, o.x, o.y, w, h, o), { w, h, video: v, glass, gw, gh, k, at, frames, plateH: null });
    if (o.plate !== false) {   // over the top edge, its foot on the bezel: it never covers the footage
      const P = (M.plateH = D.plate(S, { name: o.plate || "VORTEX 示範站｜錄製 2026-12-09", size: o.plateSize || 44, parent: g, x: 60, y: 0, z: 6 }));
      const py = bz - 3 - 4 - P.h;
      P.el.style.top = D.px(py); P.box.y = py;
    }
    M.toGlass = (x, y) => ({ x: (x - crop[0]) * k, y: (y - crop[1]) * k });
    M.toWorld = (x, y) => { const p = M.toGlass(x, y); return { x: o.x + bz + p.x, y: o.y + bz + p.y }; };
    M.ring = (f, r) => {
      const zz = r.z || 1, a = M.toGlass(r.x, r.y), b = M.toGlass(r.x + r.w, r.y + r.h), pad = (r.pad == null ? 14 : r.pad) / zz;
      const cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2, rx = (b.x - a.x) / 2 + pad, ry = (b.y - a.y) / 2 + pad;
      const rnd = D.rng(r.seed == null ? 11 : r.seed), a0 = -2.4 + rnd() * 0.5, ph = rnd() * 6.28, N = 120;
      const se = (c) => Math.sign(c) * Math.pow(Math.abs(c), 1 / 3);  // a squarish loop (superellipse, n = 6): it
      let d = "";                                                       // hugs a UI control, corners cut by 11 %
      for (let i = 0; i <= N; i++) {   // drawn by hand: a little over one turn, opening out slightly as it closes
        const t = i / N, ang = a0 + t * 2.15 * Math.PI, gr = 1 + 0.08 * t + 0.02 * Math.sin(3 * ang + ph);
        d += (i ? " L " : "M ") + (cx + rx * gr * se(Math.cos(ang))).toFixed(1) + " " + (cy + ry * gr * se(Math.sin(ang))).toFixed(1);
      }
      const p = D.sv("path", { d, pathLength: 1, style: `fill:none;stroke:${C.red};stroke-width:${((r.width || 7) / zz).toFixed(2)};stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1.2;stroke-dashoffset:1` }, ink.svg);
      S.to(p, f - (r.dur || 8), f, { strokeDashoffset: 0 }, "power1.inOut");
      return { el: p, clear: (f2) => { S.to(p, f2 - 5, f2, { strokeDashoffset: -1.1 }, "power2.in"); } };
    };
    let camBefore = null;
    M.focus = (f0, f1, r, oo) => {
      oo = oo || {};
      const c = M.toWorld(r.x + r.w / 2, r.y + r.h / 2);
      const z = oo.z || Math.min((1920 * 0.8) / (r.w * k), (1080 * 0.8) / (r.h * k));
      camBefore = S.cam.state;
      S.cam.move(f0, f1, { cx: c.x, cy: c.y, z }, oo.ease);
      return z;
    };
    M.unfocus = (f0, f1, oo) => {
      const c = camBefore || { cx: 960, cy: 540, z: 1 };
      if (f1 <= f0) S.cam.cut(f1, c); else S.cam.move(f0, f1, c, oo && oo.ease);
      return M;
    };
    return M;
  });

  // ------------------------------------------------------------------ the store manager's phone
  /* S.phone({x, y, w: 600, h, title: "後門", text: "有人進入", time: "22:14", thumb: src, size: 44, later: false,
     label, marks, hidden, z}) — the store manager's phone lying level on the desk (portrait, ink body, dark screen)
     with one notification banner at the top of the screen: title (Black) and time (mono) on its first row, the text
     (Bold, a sentence: 44 px; wrapping, a number kept with its unit and a marked word kept whole) beside a 16:9
     thumbnail of the picture, then the full width below it. later: true keeps the banner off until notify(f).
     label (default: true when there is a thumb, a generated picture) tapes 「AI 生成的測試畫面」 across its top edge.
     marks: ["推滑板"] or [{word}] — made-up words in stamp red with a red underline (setText / land take {marks} too).
       notify(f) — the banner slides down onto the screen (complete on f) · buzz(f) — the phone shakes level (8 frames)
       setText(text, f, {marks}) — the banner's text changes: the old lines go, the banner grows or shrinks to fit, the new
         lines print in (the first complete on f, one more every 3 frames)
       land(text, f, {from, marks}) — a generated sentence lands as the banner's text: the handle `from` (a sentence slip, a
         bubble) flies onto the banner (8 frames, over everything, shrinking to the text's width; the old text clears
         as it sets off) and becomes its text on f with a small knock; without `from` it is setText
     Parts: .banner, .screen, .textBox() → the world box of the banner's text, .lines (current line elements). */
  D.def("phone", function (S, o) {
    const w = o.w || 600, h = o.h || Math.round(w * 1.66), bz = 22, sw = w - 2 * bz, shh = h - 2 * bz, sz = o.size || 44;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: o.x, top: o.y, width: w, height: h, zIndex: o.z || 26 });
    const body = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w, height: h, background: C.ink, borderRadius: "64px", boxShadow: SH(14, 16) });
    const scr = D.mk("div", "dk-abs", body, { left: bz, top: bz, width: sw, height: shh, background: C.shadow, borderRadius: "46px", overflow: "hidden" });
    D.mk("i", "dk-abs", scr, { left: sw / 2 - 64, top: 16, width: 128, height: 36, borderRadius: "18px", background: C.ink, zIndex: 4 });
    D.mk("i", "dk-abs", scr, { left: sw / 2 - 90, top: shh - 26, width: 180, height: 8, borderRadius: "4px", background: "rgba(255, 246, 224, 0.5)" });
    // the banner (its children are placed inside its 3 px edge)
    const bx = 16, by = 72, bw = sw - 2 * bx, pad = 20, ic = 44, r1 = Math.max(ic, Math.round(sz * 1.25)), in3 = bw - 6;
    const thW = o.thumb ? Math.round(sz * 3.2) : 0, thH = Math.round((thW * 9) / 16), tgap = thW ? 16 : 0;
    const textW = in3 - 2 * pad - thW - tgap, lh = Math.round(sz * 1.3), r2y = pad + r1 + 12;
    const bh = (nl) => r2y + Math.max(nl * lh - (lh - sz), thH) + pad + 6;
    const banner = D.mk("div", "dk-abs", scr, { left: bx, top: by, width: bw, height: bh(1), background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "24px", boxShadow: "4px 5px 0 rgba(20, 53, 50, 0.45)", zIndex: 3 });
    const icon = D.mk("div", "dk-abs", banner, { left: pad, top: pad + (r1 - ic) / 2, width: ic, height: ic, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "12px" });
    D.mk("i", "dk-abs", icon, { left: 9, top: 9, width: 20, height: 20, borderRadius: "50%", background: C.ink });
    D.mk("div", "dk-txt dk-black", banner, { left: pad + ic + 14, top: pad + Math.round((r1 - sz) / 2) - 2, fontSize: sz }, D.esc(o.title || ""));
    if (o.time) D.mk("div", "dk-txt dk-mono", banner, { left: in3 - pad - D.tw(o.time, sz, "mono"), top: pad + Math.round((r1 - sz) / 2), fontSize: sz, color: C.ink }, D.esc(o.time));
    if (o.thumb) { const im = D.mk("img", "dk-abs", banner, { left: in3 - pad - thW, top: r2y, width: thW, height: thH, objectFit: "cover", border: `2px solid ${C.ink}`, borderRadius: "8px" }); im.alt = ""; im.src = o.thumb; }
    const lineW = (k) => (k * lh < thH ? textW : in3 - 2 * pad);   // beside the thumbnail, then the full width
    const words = (m) => (m || []).map((x) => (typeof x === "string" ? x : x.word));
    const mkLines = (text, hidden, marks) => wrapRuns(text, sz, "bold", lineW, words(marks)).map((t, k) => {
      const el = D.mk("div", "dk-txt dk-bold", banner, { left: pad, top: r2y + k * lh, fontSize: sz }, markedLine(t, marks, sz, "bold"));
      if (hidden) S.init(el, { autoAlpha: 0 });
      return el;
    });
    let lines = mkLines(o.text || "", false, o.marks);
    banner.style.height = D.px(bh(lines.length));
    if (o.later) S.init(banner, { autoAlpha: 0 });
    const P = Object.assign(H0(S, e, o.x, o.y, w, h, o), { w, h, banner, screen: scr, body, tape: null });
    Object.defineProperty(P, "lines", { get: () => lines });
    if (o.label != null ? o.label : !!o.thumb) P.tape = tapeOn(S, e, w, 0, o.labelSize || 40, 48);
    P.textBox = () => ({ x: o.x + bz + bx + 3 + pad, y: o.y + bz + by + 3 + r2y, w: textW, h: lines.length * lh });
    P.notify = (f) => {
      S.set(banner, f - 8, { autoAlpha: 1, y: -(by + bh(lines.length) + 24) });
      S.to(banner, f - 8, f, { y: 0 }, "power3.out");
      return P;
    };
    P.buzz = (f) => { const ks = []; for (let i = 1; i <= 8; i++) ks.push({ f: f - 8 + i, x: i === 8 ? 0 : i % 2 ? 6 : -6, ease: "none" }); S.keys(body, f - 8, ks); return P; };
    P.setText = (text, f, oo) => {
      const nl = mkLines(text, true, oo && oo.marks);
      S.set(lines, f - 5, { autoAlpha: 0 });
      S.to(banner, f - 5, f, { height: bh(nl.length) }, "power2.inOut");
      nl.forEach((el, k) => { const fk = f + 3 * k; S.set(el, fk - 5, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(el, fk - 5, fk, { clipPath: "inset(0% 0% 0% 0%)" }, "none"); });
      lines = nl;
      return P;
    };
    P.land = (text, f, oo) => {
      const F = oo && oo.from;
      if (!F) return P.setText(text, f, oo);
      const tb = P.textBox(), k = Math.min(1, tb.w / F.box.w);
      S.set(F.el, f - 10, { zIndex: 90 });
      S.to(F.el, f - 10, f - 2, { x: tb.x + (F.box.w * k) / 2 - (F.box.x + F.box.w / 2), y: tb.y + (F.box.h * k) / 2 - (F.box.y + F.box.h / 2), scale: k }, "power2.inOut");
      S.set(F.el, f - 1, { autoAlpha: 0 });
      const nl = mkLines(text, true, oo.marks);
      S.to(lines, f - 10, f - 6, { autoAlpha: 0 }, "power1.in");   // the old text clears before the slip is over it
      S.to(banner, f - 4, f, { height: bh(nl.length) }, "power2.out");
      S.set(nl, f - 1, { autoAlpha: 1 });
      S.keys(body, f - 1, [{ f, y: 5, ease: "power2.out" }, { f: f + 5, y: 0, ease: "power2.inOut" }]);
      lines = nl;
      return P;
    };
    return P;
  });
})();
