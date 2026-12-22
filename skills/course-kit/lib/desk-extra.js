/* desk-extra.js — the extra desk parts (2026-12-15): the code card, the terminal, the ledger 帳本, the case set 題庫 and
   the replay strip 回放帶. OPT-IN, after the library: G.add_script("assets/desk/desk-extra.js"). Additions only: it
   changes no existing component. Doc: references/library.md; kit scene k16 (kit/build.py).

     S.codeCard({file, lines, x, y, cols, room})       light(n, f) · unlight(f) · swap(n, text, f) · print(f) · lineBox(n)
     S.terminal({x, y, w, rows: 9, lines})             prompt(cmd, f) · line(text, f) · lines(list, f0, step) · light(L, f, {word})
                                                       unlight(f) · tag(L, text, f) · clear(f) · lineBox(L)
     S.ledger({x, y, rows, fill, form: "open" | "closed"})  choice · guess(r, …, f) · measure(r, …, f) · lift(r, f0, f1) · close(f)
     S.ledgerStrip({row, x, y})                        the lifted row on its own (an ending without the book)
     S.caseSet({x, y, n, scale})                       add(n, f0, step) · deal(f0, {cases}) · grade(i, kind, f) · gradeAll
                                                       tally({…}) · versus([…], f) · move(f0, f1, {x, y, scale})
     S.tally({label: "通過", pass, total, tag})        count(n, f) · run(f0, f1, a, b)
     S.replay({frames, form: "full" | "compact", show}) next(f) · reveal(i, f) · advance(f, k) · goTo(i, f) · light(i, f)
                                                       firstWrong(i, f) · status(i, kind, f) · bracket(i0, i1, label, f) · frameBox(i)
   Added later:
     S.docPlate({tab, gloss, quote, x, y, w})          glossIn(i, f, {upTo}) · quoteIn(f, {lines}) · mark(word, f) · toTab(f, {x, y})
     S.barPair({x, y, max, w: 420, rows: [{label, n}]}) ink(f0, f1) · xAt(n) · barBox(i)
     S.cameraOutline({x, y}) · S.cloudOutline({x, y})  a film route-map outlines (a film's notes A.routeMap), taped 示意
     S.chatThread({tablet, items: [{kind, text, thumb, bars}]})  → {items: handles}: system field, bubbles, tool chips, a print
   The ledger's 模型・日期 cell takes two lines: model: "模型名稱\n2026-12-15".
   Added later:
     S.ruleCard({tag, lines, falsifier, x, y, w})       lineIn(k, f, {upTo}) · falsify(f, {upTo}) · tap(f) · mark(word, f, kind)   (needs desk-slip.js)
     S.stageTable({heads, rows: [{label, sub}], x, y}) rowIn(r, f) · cell(r, c, lines, f) · cellNext · blink(f0, step) · cellBox · colBox
     S.tallyRow({items, xs, y, tapes})                 four tallies with header tapes; dim(f) · undim(f) · .tallies
     S.cloudOutline({w, h}): the outline at another size (defaults unchanged)
   Added later:
     S.fork({x, y, size: 40, stem, branches})          a small rail that forks (on a card): tap · tapBranch · run · shake · branchBox · forkBox
     S.barFork({x, y, stem, branches: [{dy, bars, tag}]}) an answer slip of grey bars that forks: fork(f) · tag · hollowBar · tap · run
     S.tileRow({texts, x, y, size: 48, pitch: 130})    in · sort(f0, f1) · insert(text, f) · tap · tapRun · ring · amber · plain · tileBox
     S.stepDot({boxes})                                the teal dot stepping over pieces: run(f0, f1) · at(i, f)
     S.answerSlot({text: "＿＿", size, cx, y})          the hollow answer slot: in(f) (dashes draw) · cursor(f0, f1) · fill(word, f)
     S.barPair rows' part: {n, label, rest}: a hatched part of a bar, hatch(i, f), partBox, restBox (defaults unchanged)
     elsewhere: W.resize / W.tick / W.rim and R.fork (desk-table.js), S.sentence pieces (desk-paper.js), the plain
     guess card's marks (desk-paper.js), S.slip pieceBoxes and S.runCells perRow / word cells (desk-slip.js)
   Added later:
     S.stageTable({..., lineLabels, lineLabelW: 140, lineTypes: [{size, face}], cellPad: 14})   typed cell lines;
       lineBox · ghost(r, c, k, text, f) · ring(r, c, f, {color}) · dim(cells, f) · undim · underline(kind, idx, f) · tap · labelBox · headTextBox
     S.slipStack({x, y, w: 760, tab, slips: [{lines, edge}]})   swap(f0, f1) · edge · tap · slipBox
     S.ringTimer({cx, cy, plate: true, full: false})            the guess card's ring alone: run(f0, f1) · full(f) · empty(f)
     docPlate: sketch("slope", box, f) · mark(word, f, {kind: "amber"});  terminal: {follow: true} · dim(f) · undim(f)
     ledger: {rowH} · cellBox · cellEls;  tileRow: sort(f0, f1, {lanes: true});  fork / barFork: in/out "print" wipe
     elsewhere: S.sentence({pill}), guess card {ringSize: "small", ringFull} · ringFull(f), chip underline (desk-paper.js);
     S.rail({hidden}) · R.in / R.out · R.cursorBox, B.swapRows · B.slotOf (desk-table.js)
   Added later:
     S.listSheet({x, y, w, h, heading, sub, rows, rowX, rowY, pitch, slots, rowSlots})   a sheet of rows (the 說法,
       timeline and recall sheets): rowIn · rowsIn · amber · mark · subIn · slot · fillSlot · bullet · cell · cellBox · rowBox
     caseSet: figRow(values, {y, size: 48, tab}, f);  terminal: rows {text, color: "mute"} · {ligatures: false}
     elsewhere: S.chip / S.tape {h, tone} (chip {edge: "amber"}) · flip(text, f) · underline (desk-paper.js);
     the sorting guess card's lineTab(k, text, f) (desk-paper.js)
   Added later:
     barPair: inkRow(i, f, {dur}) · empty(i);  docPlate: mark(word, f, {now: true});  answerSlot: {filled} · fill(word, f, {now: true});
     tallyRow: out(f, "lift") (through S.groupOut);  elsewhere: S.runStrip {empty} · fillTile · tap, S.slip tap · edge · printTo
     (desk-slip.js); S.groupOut(…, "lift") (desk-core.js); guess cards' qMark {now: true}, small-ring warnings (desk-paper.js);
     the blotter counter {sep: true} (desk-room.js)
   Added later:
     S.timeline({x, y, w: 1600, t0: 0, t1: 10, span: [a, b]})   a clip's seconds as a bar: draw · span · spanTag · ticks(…, f) →
       slide / kind / catches / tap · zoom(a, b, f0, f1, {y}) · bracket(ta, tb, label, f) · xAt(t, f)
     S.ladder({x, y, labels, rungs: [{src, rect, zoom}], print, lens})   rows of word cells and count tiles beside one print
       cut rung to rung, its lens re-pointed: fill(r, words, tile, f) · cut(r, f) · tap · tile · rowBox · cellBox · tileBox
     S.eyeChart({x, y, sizes, h})                     a drawn eye chart (strokes, not text), taped 示意: rowIn · rowsIn · rowBox
     S.cameraIcon({x, y, w: 170, onPaper})            a generic home camera, line drawing, taped 示意: port(side)
     ledgerStrip: {heads: [names…], rows: 2, cells, room} · cell(r, c, text, f) · rowIn · tap · cellBox · headBox;
     elsewhere: S.runCells word cells {kind: "amber"} (desk-slip.js); S.bracket({face}), S.bubble({onPaper}) (desk-paper.js)
   Added later:
     S.stageStrip({x: 160, y, h: 150, boxes: [{text, sub}, {text, sub}], dir: "forward" | "back", slots})   two paper boxes
       and an ink arrow: in · boxIn(i, f) · arrowIn(f) · slotIn(i, f) · fill(i, words, f) · cursor · strike(f) · backArrow(f0, f1)
       · arrowPulse · pulse · edge(i, color, f) · underline(i, word, f) · move(f0, f1, {y, slotY}) · boxBox · slotBox · arrowBox
     stageTable: edge(r, c | "row", color, f, {until});  answerSlot: {empty: true} · fill(word, f, {whole: true});
     elsewhere: S.chip({edge: "teal" | "red"}) · chip edge(color, f) (desk-paper.js); S.numTile({label, labelLater}) ·
     labelIn (desk-table.js)
   Added later:
     S.thumbWall({srcs, x: 63, y: 330, cols: 20})     the wall of bare thumbnails (texture): deal · dim · undim · dots · rings ·
       edges · clear · tape · cellBox (per-cell states in runs at a set rate)
     S.resultRow({x, y, labelW, label, label2, prints, col | result})   a label cell, five prints with #1…#5 feet, a tally and
       a chip (or a result cell): labelIn · label2In · light · labelMark · deal · mark(k, "tick" | "cross") · marks · foot ·
       grey · dim · undim · amber · pulseRun · tally · chip · result · printBox;  S.resultTable({rows, ys}) the rows as one
     elsewhere: S.thresholdRuler({min, max, every}) the numeric scale with drop · step · model · hangPin · ticks (desk-photo.js);
     S.numTile({caption}) · count · tap · grey (desk-table.js); S.nextCard lines' mark · tap · tapRun · wordBox (desk-paper.js)
   Added later:
     S.greyTab({text, x, y})                          the page plate's grey source tab on its own (Bold 40, 60 tall, text + 44): snap
     S.tabColumn({rows: [{tab, chip}], x: 60, y: 500, pitch: 76})   the parked tabs with their place chips as one piece:
       in / out whole · tap(k, f) · tapRun(f0, step) · chipsIn(f0, step) ({hideChips}) · {tabs: false} · tabBox · chipBox
     docPlate: toTab(f ≤ 0 | {now: true}, {x, y}) — already folded on frame 0;  stageTable: underline(…, {color: "amber" | "pencil"})
     elsewhere: S.nextCard lines' ring(k, word, f, {color: "pencil"}) · dim(k, word, f) · undim (desk-paper.js)
   Time arguments are scene-local frames; a single frame names the frame the move is complete on. Text is never set
   under 40 px (code under 44): a line that does not fit logs a console warning, which fails the check. */
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const warn = (m) => console.warn("desk-extra: " + m);
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });
  const colW = (size) => D.tw("0", size, "mono");
  const flex = { display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", lineHeight: 1 };

  // a pen wipe left → right on the text element itself, complete on f (n frames); hidden until f − n
  const write = (S, el, f, n) => {
    n = n || 8;
    if (f <= 0) { S.init(el, { autoAlpha: 1 }); return; }
    S.init(el, { autoAlpha: 0 });
    S.set(el, f - n, { autoAlpha: 1, clipPath: "inset(-30% 100% -30% -2%)" });
    S.to(el, f - n, f, { clipPath: "inset(-30% -4% -30% -2%)" }, "none");
  };
  // a text that changes in whole steps on given frames (counters): set by S.each, a pure function of the frame
  const ticker = (S, el, first) => {
    const sched = [];
    let shown = null;
    const val = (f) => { let t = String(first); for (const s of sched) if (f >= s[0] - 0.05) t = s[1]; return t; };
    S.each((f) => { const t = val(f); if (t !== shown) { el.textContent = t; shown = t; } });
    el.textContent = String(first);
    return { at(f, text) { sched.push([f, String(text)]); sched.sort((a, b) => a[0] - b[0]); }, val };
  };
  // a rounded ring drawn round a box (parent px), 6 frames, complete on f
  const ring = (S, parent, g, color, f, o) => {
    o = o || {};
    const p = o.pad == null ? 8 : o.pad, sw = o.w || 5;
    const bx = g.x - p - sw, by = g.y - p - sw, bw = g.w + 2 * (p + sw), bh = g.h + 2 * (p + sw);
    const s = D.svgBox(parent, bx, by, bw, bh, o.z || 4);
    const rc = D.sv("rect", { x: sw / 2 + 1, y: sw / 2 + 1, width: bw - sw - 2, height: bh - sw - 2, rx: Math.min(24, bh / 2 - sw), pathLength: 1, style: `fill:none;stroke:${color};stroke-width:${sw};stroke-linecap:round;stroke-dasharray:1 1.2;stroke-dashoffset:${f > 0 ? 1 : 0}` }, s.svg);
    if (f > 0) S.to(rc, f - (o.dur || 6), f, { strokeDashoffset: 0 }, "power2.out");
    return s.box;
  };
  const RING = { amber: C.amber, red: C.red, teal: C.stampTeal, ink: C.ink };

  // ================================================================== 1. the code card
  // names this file adds; it refuses to replace one that exists (S.caseCard is desk-funnel's evidence card)
  ["codeCard", "terminal", "ledger", "ledgerStrip", "caseSet", "testCard", "tally", "replay",
    "docPlate", "barPair", "cameraOutline", "cloudOutline", "chatThread", "ruleCard", "stageTable", "tallyRow",
    "fork", "barFork", "tileRow", "stepDot", "answerSlot", "slipStack", "ringTimer", "timeline", "ladder", "eyeChart",
    "cameraIcon", "stageStrip"].forEach((n) => {
    if ((D._comp || []).includes(n)) console.warn(`desk-extra: S.${n} exists already`);
  });
  D.s2Limits = { code: { lines: 8, cols: 54, size: 44 }, terminal: { rows: 9, size: 40 }, ledger: { rows: 6 },
    caseSet: { large: 6, small: 30, edges: 30 }, replay: { full: 4, compact: 12 } };
  // the first comment marker outside a quoted string, or −1
  const commentAt = (t, mk) => {
    let q = null;
    for (let i = 0; i < t.length; i++) {
      const ch = t[i];
      if (q) { if (ch === "\\") i++; else if (ch === q) q = null; continue; }
      if (ch === '"' || ch === "'") { q = ch; continue; }
      if (t.startsWith(mk, i)) return i;
    }
    return -1;
  };
  // one listing line: three inline-block segments (before / changed / after) of ink and comment-grey runs
  const codeLine = (parent, text, o) => {
    const ci = o.grey ? 0 : commentAt(text, o.mk);
    const el = D.mk("div", "dk-txt dk-mono", parent, { left: o.x, top: o.y, fontSize: o.size, color: C.ink, whiteSpace: "pre", zIndex: 2 });
    const cut = o.split || [text.length, text.length];
    const segs = [[0, cut[0]], [cut[0], cut[1]], [cut[1], text.length]].map(([a, b]) => {
      const sp = D.mk("span", "", el, { display: "inline-block", whiteSpace: "pre" });
      let k = a;
      while (k < b) {
        const g = ci >= 0 && k >= ci;
        let e = k;
        while (e < b && (ci >= 0 && e >= ci) === g) e++;
        D.mk("span", "", sp, { color: g ? C.mute : C.ink }, D.esc(text.slice(k, e)));
        k = e;
      }
      return sp;
    });
    return { el, segs };
  };
  /* S.codeCard({file, lines: ["…", {text, comment: true}], x, y, cx, size: 44, comment: "#", cols, room: [texts],
     holes: true, w, parent, hidden, z: 20}) — listing paper: tractor-feed margins, the file-name tab (mono 40) across
     the top edge, grey line numbers, at most 8 lines of JetBrains Mono Bold ≥ 44 in two inks (code; comments from the
     comment marker on, outside strings, in comment grey). The card is as wide as its longest line (or `cols` columns,
     or the longest of `room`: lines a swap will bring). Limits: 8 lines; 54 columns at 44 px (a CJK character is
     1.67 columns): a longer line warns (the check fails) and is never shrunk. */
  D.def("codeCard", function (S, o) {
    o = o || {};
    if (o.size && o.size < 44) warn(`codeCard: size ${o.size} is under 44; set at 44`);
    const sz = Math.max(44, o.size || 44), pitch = o.pitch || Math.round(sz * 1.45), mk = o.comment || "#";
    const cw = colW(sz), maxCols = o.maxCols || 54;
    const cols = (t) => D.tw(t, sz, "mono") / cw;
    const L = (o.lines || []).map((l) => (typeof l === "string" ? { text: l } : Object.assign({}, l)));
    if (L.length > 8) warn(`codeCard: ${L.length} lines; a card holds 8 (split the listing over two cards)`);
    const tooLong = (t, what) => { if (cols(t) > maxCols + 0.01) warn(`codeCard: ${what} "${t.slice(0, 20)}…" is ${cols(t).toFixed(1)} columns; the card holds ${maxCols} at ${sz} px (the type never shrinks)`); };
    L.forEach((l, i) => tooLong(l.text, "line " + (i + 1)));
    (o.room || []).forEach((t) => tooLong(t, "room line"));
    const holes = o.holes === false ? 0 : 34, n = L.length, numW = Math.ceil(D.tw(String(Math.max(n, 1)), sz, "mono"));
    const padL = 24, gapN = 28, padR = 34, padTop = 26 + (o.file ? 14 : 0), padBot = 28;
    const textX = holes + padL + numW + gapN;
    const wCols = Math.max(o.cols || 0, ...L.map((l) => cols(l.text)), ...(o.room || []).map(cols));
    const W = Math.round(o.w || textX + wCols * cw + padR + holes + 6);
    const Hh = Math.round(padTop + (n - 1) * pitch + sz + padBot + 6);
    const x = o.cx != null ? Math.round(o.cx - W / 2) : o.x || 0, y = o.y || 0;
    if (W > 1840) warn(`codeCard: ${W} px wide; at most 1840 fit the frame with 40 px to spare`);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: o.z || 20 });
    const deco = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: "100%", height: "100%", overflow: "hidden", zIndex: 0 });
    if (holes) {
      [0, W - 6 - holes].forEach((hx, side) => {
        D.mk("i", "dk-abs", deco, { left: side ? hx : hx + holes - 3, top: 0, width: 0, height: Hh, borderLeft: `3px dashed ${C.grey}` });
        for (let hy = 20; hy + 18 < Hh - 6; hy += 48) D.mk("i", "dk-abs", deco, { left: hx + holes / 2 - 10, top: hy, width: 18, height: 18, borderRadius: "50%", background: C.mat, border: `2px solid ${C.ink}` });
      });
    }
    let tabEl = null;
    if (o.file) {
      const tw = Math.round(D.tw(o.file, 40, "mono") + 38);
      tabEl = D.mk("div", "dk-abs dk-mono", e, Object.assign({ left: holes + 12, top: -47, width: tw, height: 56, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "8px 8px 2px 2px", boxShadow: SH(4, 5), fontSize: 40, zIndex: 3 }, flex), D.esc(o.file));
    }
    const bandW = (t) => Math.max(cw * 2, D.tw(t, sz, "mono")) + 20;
    const rows = L.map((l, i) => {
      const top = padTop + i * pitch;
      const num = D.mk("div", "dk-txt dk-mono", e, { left: holes + padL, top, width: numW, textAlign: "right", fontSize: sz, color: C.mute, zIndex: 2 }, String(i + 1));
      const band = D.mk("i", "dk-abs", e, { left: textX - 10, top: top - 9, width: bandW(l.text), height: sz + 18, background: C.amber, borderRadius: "4px", zIndex: 1 });
      S.init(band, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" });
      return { i, top, num, band, cur: codeLine(e, l.text, { x: textX, y: top, size: sz, mk, grey: l.comment }), text: l.text, grey: !!l.comment, marks: [] };
    });
    const H = Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, rows, tabEl, size: sz, cols: Math.floor((W - textX - padR - holes - 6) / cw) });
    let lit = null;
    const row = (k) => { const r = rows[k - 1]; if (!r) warn(`codeCard: no line ${k}`); return r; };
    const unl = (r, f) => { S.to(r.band, f - 3, f, { scaleX: 0 }, "power2.in"); S.set(r.band, f, { autoAlpha: 0 }); S.to(r.num, f - 3, f, { color: C.mute }, "none"); };
    /** light(n, f) — line n (1-based) lit by the amber band, complete on f; the line lit before clears just ahead of it */
    H.light = (k, f) => {
      const r = row(k);
      if (!r) return H;
      if (lit && lit !== r) unl(lit, f - 4);
      if (lit !== r) { S.set(r.band, f - 4, { autoAlpha: 1 }); S.to(r.band, f - 4, f, { scaleX: 1 }, "power2.out"); S.to(r.num, f - 4, f, { color: C.ink }, "none"); }
      lit = r;
      return H;
    };
    /** unlight(f) — the lit line clears (complete on f) */
    H.unlight = (f) => { if (lit) unl(lit, f); lit = null; return H; };
    /** swap(n, text, f, {mark: true}) — line n's changed run (common start and end kept) is rubbed out right → left
        (f − 16 … f − 9) and the new run written left → right, complete on f; mark: an ink underline under it (5 px) */
    H.swap = (k, text, f, oo) => {
      oo = oo || {};
      const r = row(k);
      if (!r) return H;
      const a0 = r.text, b0 = String(text);
      tooLong(b0, "swap of line " + k);
      if (D.tw(b0, sz, "mono") > W - textX - padR - holes - 6 + 0.5) warn(`codeCard: the swap of line ${k} is wider than the card: pass room: ["${b0}"]`);
      let a = 0;
      while (a < a0.length && a < b0.length && a0[a] === b0[a]) a++;
      let s = 0;
      while (s < a0.length - a && s < b0.length - a && a0[a0.length - 1 - s] === b0[b0.length - 1 - s]) s++;
      // widen the changed run to whole tokens (max_tokens=000 → 0000 rubs out and writes the number, not one digit)
      const wd = /[A-Za-z0-9_.]/;
      while (a > 0 && wd.test(b0[a - 1])) a--;
      while (s > 0 && wd.test(b0[b0.length - s])) s--;
      const oldT = codeLine(e, a0, { x: textX, y: r.top, size: sz, mk, grey: r.grey, split: [a, a0.length - s] });
      const newT = codeLine(e, b0, { x: textX, y: r.top, size: sz, mk, grey: r.grey, split: [a, b0.length - s] });
      const fa = f - 16, fb = f - 9;
      S.init(oldT.el, { autoAlpha: 0 }); S.init(newT.el, { autoAlpha: 0 });
      S.init(oldT.segs[1], { clipPath: "inset(-30% -4% -30% 0%)" });
      S.init(newT.segs[1], { clipPath: "inset(-30% 100% -30% 0%)" });
      S.set(r.cur.el, fa, { autoAlpha: 0 }); S.set(oldT.el, fa, { autoAlpha: 1 });
      S.to(oldT.segs[1], fa, fb - 1, { clipPath: "inset(-30% 100% -30% 0%)" }, "none");
      S.set(oldT.el, fb, { autoAlpha: 0 }); S.set(newT.el, fb, { autoAlpha: 1 });
      S.to(newT.segs[1], fb, f, { clipPath: "inset(-30% -4% -30% 0%)" }, "none");
      r.marks.forEach((m) => S.set(m, fa, { autoAlpha: 0 }));
      r.marks = [];
      if (lit === r) S.to(r.band, fb, f, { width: bandW(b0) }, "power2.out"); else S.set(r.band, f, { width: bandW(b0) });
      const mid = b0.slice(a, b0.length - s);
      if (oo.mark !== false && mid.length) {
        const u = D.mk("i", "dk-abs", e, { left: textX + D.tw(b0.slice(0, a), sz, "mono"), top: r.top + sz + 4, width: D.tw(mid, sz, "mono"), height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
        S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" });
        S.set(u, f, { autoAlpha: 1 }); S.to(u, f, f + 4, { scaleX: 1 }, "power2.out");
        r.marks.push(u);
      }
      r.cur = newT; r.text = b0;
      return H;
    };
    /** print(f, dur) — the listing feeds out of the printer: the paper grows down and the lines appear whole, in order */
    H.print = (f, dur) => {
      const nf = dur || Math.max(10, 3 * n + 4), f0 = f - nf;
      S.init(e, { autoAlpha: 0 });
      S.set(e, f0, { autoAlpha: 1, height: padTop });
      let prev = f0;
      rows.forEach((r, i) => {
        const fi = Math.round(f0 + (nf * (i + 1)) / n);
        S.to(e, prev, fi, { height: Math.min(Hh, r.top + pitch) }, "none");
        [r.num, r.cur.el].forEach((el) => { S.init(el, { autoAlpha: 0 }); S.set(el, fi, { autoAlpha: 1 }); });
        prev = fi;
      });
      S.set(e, f, { height: Hh });
      return H;
    };
    /** lineBox(n) — line n's text box in the card's parent px */
    H.lineBox = (k) => { const r = row(k); return r && { x: x + 3 + textX, y: y + 3 + r.top, w: D.tw(r.text, sz, "mono"), h: sz }; };
    return H;
  });

  // ================================================================== 2. the terminal
  /* S.terminal({x, y, w: 1240, rows: 9, size: 40, lines: [preset lines], parent, hidden, z: 14}) — program output redrawn
     in the look: a flat panel lying on the desk (the monitor's pale-teal bezel, an ink glass), JetBrains Mono ≥ 40 in
     paper. Lines arrive whole, one per call; at most `rows` (≤ 9) show, and when a line would fall below the last row
     the older lines step up by whole lines (5 frames; a line leaving the top goes as the step starts) before it arrives.
     Columns: (w − 120) / (0.6 × size): 46 at w 1240, 34 at w 950, 71 at w 1840; a longer line warns. */
  D.def("terminal", function (S, o) {
    o = o || {};
    if (o.rows > 9) warn(`terminal: ${o.rows} rows; at most 9 show`);
    const sz = Math.max(40, o.size || 40), pitch = o.pitch || Math.round(sz * 1.5), rows = Math.min(9, o.rows || 9);
    const w = o.w || 1240, bz = 30, padX = 30, padY = 26;
    const gw = w - 2 * bz, gh = 2 * padY + (rows - 1) * pitch + sz, h = gh + 2 * bz;
    const cw = colW(sz), maxW = gw - 2 * padX, cols = Math.floor(maxW / cw);
    const x = o.x || 0, y = o.y || 0;
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, zIndex: o.z || 14 });
    D.mk("div", "dk-abs", g, { left: 0, top: 0, width: w, height: h, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "30px", boxShadow: SH(14, 16) });
    D.mk("i", "dk-abs", g, { left: w / 2 - 8, top: h - bz / 2 - 9, width: 16, height: 16, borderRadius: "50%", background: C.tealDk, border: `3px solid ${C.ink}`, zIndex: 2 });
    const glass = D.mk("div", "dk-abs", g, { left: bz, top: bz, width: gw, height: gh, background: C.ink, borderRadius: "10px", overflow: "hidden", zIndex: 3 });
    const scroller = D.mk("div", "dk-abs", glass, { left: 0, top: 0, width: gw, height: gh });
    const T = Object.assign(H0(S, g, x, y, w, h, o), { w, h, glass, rows, cols, size: sz, pitch, all: [] });
    let slot = 0, off = 0, lit = null;
    const all = T.all;
    const scrollTo = (k, fEnd) => {
      if (fEnd <= 0) S.init(scroller, { y: -k * pitch }); else S.to(scroller, fEnd - 5, fEnd, { y: -k * pitch }, "power2.inOut");
      // a line that leaves goes as the step starts: no line is ever cut by the glass's top edge
      all.forEach((L) => { if (!L.gone && L.slot < k) { if (fEnd <= 0) S.init(L.el, { autoAlpha: 0 }); else S.set(L.el, fEnd - 5, { autoAlpha: 0 }); L.gone = true; } });
      off = k;
    };
    const COL = { mute: C.grey, teal: C.teal, paper: C.paper, amber: C.amber };
    /** line(text, f, {prompt, color: "mute"}) → L — one line, whole, rising 8 px into place (3 frames), complete on f */
    T.line = (text, f, oo) => {
      oo = oo || {};
      const t = oo.prompt ? "$ " + text : String(text);
      const top = padY + slot * pitch;
      const ln = D.mk("div", "dk-abs", scroller, { left: padX, top, width: maxW, height: sz, zIndex: 1 });
      const band = D.mk("i", "dk-abs", ln, { left: -10, top: -9, width: 10, height: sz + 18, background: C.amber, borderRadius: "4px", zIndex: 0 });
      S.init(band, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" });
      const te = D.mk("div", "dk-txt dk-mono", ln, { left: 0, top: 0, fontSize: sz, whiteSpace: "pre", color: C.paper, zIndex: 1 });
      const base = [...t].map((ch, i) => (oo.prompt && i === 0 ? C.teal : COL[oo.color] || C.paper));
      const chars = [...t].map((ch, i) => D.mk("span", "", te, { color: base[i] }, D.esc(ch)));
      if (o.ligatures === false) noLig(te);   // a later film: `**`, `->`, `!=` read character for character
      const tw = D.tw(t, sz, "mono");
      if (tw > maxW + 0.5) warn(`terminal: "${t.slice(0, 24)}…" is ${Math.ceil(tw / cw)} columns; the glass holds ${cols} at ${sz} px`);
      const L = { i: all.length, slot, el: ln, te, band, chars, base, text: t, tw, top, gone: false };
      all.push(L);
      slot++;
      const need = L.slot - (rows - 1);
      if (need > off) scrollTo(need, f <= 0 ? 0 : f - 3);
      if (f > 0) { S.init(ln, { autoAlpha: 0 }); S.set(ln, f - 3, { autoAlpha: 1, y: 8 }); S.to(ln, f - 3, f, { y: 0 }, "power2.out"); }
      return L;
    };
    /** prompt(cmd, f) — the `$ cmd` line, whole (no typing) */
    T.prompt = (cmd, f) => T.line(cmd, f, { prompt: true });
    /** lines(list, f0, step = 12) — one line every step frames (strings, or [text, {opts}]) */
    // a row as an object {text, color, prompt} 
    const isRow = (t) => t && typeof t === "object" && !Array.isArray(t) && t.text != null;
    T.lines = (list, f0, step) => list.map((t, k) => (Array.isArray(t) ? T.line(t[0], f0 + k * (step || 12), t[1]) : isRow(t) ? T.line(t.text, f0 + k * (step || 12), t) : T.line(t, f0 + k * (step || 12))));
    const unl = (f) => {
      if (!lit) return;
      const { L, a, b } = lit;
      S.to(L.band, f - 3, f, { scaleX: 0 }, "power2.in"); S.set(L.band, f, { autoAlpha: 0 });
      if (lit.follow) {   // a later film: each letter goes back to paper on the first frame the shrinking band (power2.in) has left it whole
        const Wb = lit.wb;
        for (let i = a; i < b; i++) {
          let fr = f;
          for (let k = 0; k <= 3; k++) { const t = k / 3; if (Wb * (1 - t * t * t) <= lit.cs[i - a]) { fr = f - 3 + k; break; } }
          S.set(L.chars[i], fr, { color: L.base[i] });
        }
      } else {            // each letter goes back on the first frame the shrinking band has left its middle (until
        // 2026-12-22 all went back on f - 2, two frames of paper on amber)
        for (let i = a; i < b; i++) {
          let fr = f;
          for (let k = 1; k <= 3; k++) { const t = k / 3; if (lit.wb * (1 - t * t * t) <= lit.cm[i - a]) { fr = f - 3 + k; break; } }
          S.set(L.chars[i], fr, { color: L.base[i] });
        }
      }
      lit = null;
    };
    /** light(L | index, f, {word}) — the line (or the run `word` in it, e.g. '"finish_reason": "length"') on the amber
        band in ink, complete on f; one at a time */
    T.light = (L, f, oo) => {
      oo = oo || {};
      L = typeof L === "number" ? all[L] : L;
      if (!L) { warn("terminal: light: no such line"); return T; }
      let a = L.text.startsWith("$ ") ? 2 : 0, b = [...L.text].length;
      if (oo.word) {
        const k = L.text.indexOf(oo.word);
        if (k < 0) { warn(`terminal: "${oo.word}" is not on the line`); return T; }
        a = [...L.text.slice(0, k)].length; b = a + [...oo.word].length;
      }
      unl(f - 4);
      const x0 = D.tw([...L.text].slice(0, a).join(""), sz, "mono"), ww = D.tw([...L.text].slice(a, b).join(""), sz, "mono");
      S.set(L.band, f - 4, { autoAlpha: 1, left: x0 - 10, width: ww + 20 });
      S.to(L.band, f - 4, f, { scaleX: 1 }, "power2.out");
      const follow = oo.follow != null ? !!oo.follow : !!o.follow;
      const chs = [...L.text], wb = ww + 20, cs = [], cm = [];
      for (let i = a; i < b; i++) cs.push(10 + D.tw(chs.slice(a, i).join(""), sz, "mono"));   // each letter's left edge on the band
      for (let i = a; i < b; i++) cm.push(cs[i - a] + D.tw(chs[i], sz, "mono") / 2);   // each letter's middle on the band
      if (follow) {       // a later film: each letter turns ink on the first frame the growing band (power2.out) reaches it
        for (let i = a; i < b; i++) {
          let fr = f;
          for (let k = 0; k <= 4; k++) { const t = k / 4; if (wb * (1 - (1 - t) * (1 - t) * (1 - t)) > cs[i - a]) { fr = f - 4 + k; break; } }
          S.set(L.chars[i], fr, { color: C.ink });
        }
      } else {            // each letter turns ink on the first frame the growing band covers its middle (until 2026-12-22
        // all turned on f - 2, paper on a part-grown band)
        for (let i = a; i < b; i++) {
          let fr = f;
          for (let k = 1; k <= 4; k++) { const t = k / 4; if (wb * (1 - (1 - t) * (1 - t) * (1 - t)) > cm[i - a]) { fr = f - 4 + k; break; } }
          S.set(L.chars[i], fr, { color: C.ink });
        }
      }
      lit = { L, a, b, follow, wb, cs, cm };
      return T;
    };
    T.unlight = (f) => { unl(f); return T; };
    /** dim(f, {to: 0.45, dur: 6}) / undim(f, {dur: 6}) — the whole terminal steps back (not a reading state) and returns,
        complete on f  */
    // (on the terminal's parts, not its root, so the handle's own in/out keeps working on a dimmed terminal)
    T.dim = (f, oo) => { oo = oo || {}; const n = oo.dur || 6, v = oo.to != null ? oo.to : 0.45, els = Array.from(g.children); if (f <= 0) S.init(els, { opacity: v }); else S.to(els, f - n, f, { opacity: v }, "power1.inOut"); return T; };
    T.undim = (f, oo) => { const n = (oo && oo.dur) || 6; S.to(Array.from(g.children), f - n, f, { opacity: 1 }, "power1.inOut"); return T; };
    /** tag(L, text, f, {how: "drop"}) — a taped label (Black 40) 28 px right of the line's text, moving with the line */
    T.tag = (L, text, f, oo) => {
      oo = oo || {};
      L = typeof L === "number" ? all[L] : L;
      const th = Math.round(40 * 1.55);
      const tp = D.tape(S, { text, size: 40, face: "black", parent: L.el, x: Math.round(L.tw + 28), y: Math.round((sz - th) / 2), hidden: true, z: 3 });
      if (L.tw + 28 + tp.w > maxW + padX - 6) warn(`terminal: the tag "${text}" runs off the glass on line "${L.text.slice(0, 20)}…"`);
      tp.in(f, oo.how || "drop", { dur: 5, dist: 24 });
      L.tagH = tp;
      return tp;
    };
    /** clear(f) — the glass clears on f; the next line starts at the top */
    T.clear = (f) => {
      all.forEach((L) => { if (!L.gone) { S.set(L.el, f, { autoAlpha: 0 }); L.gone = true; } });
      unl(f);
      S.set(scroller, f, { y: 0 });
      slot = 0; off = 0;
      return T;
    };
    /** lineBox(L) — the line's text box in the terminal's parent px (as the glass stands after the last call) */
    T.lineBox = (L) => { L = typeof L === "number" ? all[L] : L; return { x: x + bz + padX, y: y + bz + L.top - off * pitch, w: L.tw, h: sz }; };
    (o.lines || []).forEach((t) => (Array.isArray(t) ? T.line(t[0], 0, t[1]) : isRow(t) ? T.line(t.text, 0, t) : T.line(t, 0)));
    return T;
  });

  // ================================================================== 3. the ledger 帳本
  const LCOLS = [
    { key: "choice", head: "設計選擇", w: 590, face: "bold", size: 44 },
    { key: "guess", head: "我猜", w: 230, face: "mono", size: 48 },
    { key: "measured", head: "量到", w: 230, face: "mono", size: 48 },
    { key: "diff", head: "差多少", w: 230, face: "mono", size: 48 },
    { key: "model", head: "模型・日期", w: 360, face: "mono", size: 40 },
  ];
  const LX = [34, 624, 906, 1136, 1366];    // column left in spread px: left page 0–880, right page 880–1760
  const RH = 84, ROW0 = 92, PAGE = 880, RIM = 14;
  const SX = [20, 610, 840, 1070, 1300];    // the strip: the same columns without the gutter
  // a cell holds one line, or two lines split on "\n" at 40 px (模型・日期: the model over the date; added 2026-12-15)
  const cellLines = (text) => String(text).split("\n");
  const fits = (c, text) => {
    const L = cellLines(text);
    if (L.length > 2 || (L.length === 2 && c.size > 40)) warn(`ledger: "${L.join(" / ")}" has ${L.length} lines; only a 40 px cell (${LCOLS[4].head}) holds two`);
    L.forEach((t) => { const w = D.tw(t, c.size, c.face); if (w > c.w - 30) warn(`ledger: "${t}" (${Math.round(w)} px) does not fit the ${c.head} column (${c.w - 30} px at ${c.size} px)`); });
  };
  const cellText = (parent, c, text, x, top, color, rh) => {
    rh = rh || RH;   // a later film: a ledger with taller rows (rowH) centres its cells in them; 84 as before
    const L = cellLines(text);
    if (L.length < 2) return D.mk("div", "dk-txt dk-" + c.face, parent, { left: x + 16, top: top + Math.round((rh - c.size) / 2), fontSize: c.size, color: color || C.ink, zIndex: 3 }, D.esc(text));
    const lp = c.size + 2, h2 = (L.length - 1) * lp + c.size;
    return D.mk("div", "dk-txt dk-" + c.face, parent, { left: x + 16, top: top + Math.round((rh - h2) / 2), fontSize: c.size, lineHeight: lp + "px", color: color || C.ink, zIndex: 3 }, L.map(D.esc).join("<br>"));
  };

  /* the closed cover: pale-teal-dark board, ink spine, metal corners, a paper label `帳本` (Black 120) and an optional
     mono 40 line under it */
  const cover = (S, o) => {
    const w = o.w || 560, h = o.h || 620, x = o.x || 0, y = o.y || 0;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, background: C.tealDk, border: `3px solid ${C.ink}`, borderRadius: "12px", boxShadow: SH(12, 14), zIndex: o.z || 16 });
    D.mk("i", "dk-abs", e, { left: 0, top: 0, width: 56, height: h - 6, background: C.ink, borderRadius: "9px 0 0 9px" });
    [18, 32].forEach((sx) => D.mk("i", "dk-abs", e, { left: sx, top: 0, width: 4, height: h - 6, background: C.tealDk }));
    [[w - 6 - 70, 0, "0 9px 0 0", "polygon(0 0, 100% 0, 100% 100%)"], [w - 6 - 70, h - 6 - 70, "0 0 9px 0", "polygon(100% 0, 100% 100%, 0 100%)"]].forEach(([cx, cy, br, cp]) => D.mk("i", "dk-abs", e, { left: cx, top: cy, width: 70, height: 70, background: C.metal, borderRadius: br, clipPath: cp }));
    const label = o.label || "帳本", lw = Math.round(D.tw(label, 120, "black") + 110), lh = o.sub ? 236 : 184;
    const pl = D.mk("div", "dk-abs", e, { left: Math.round(28 + (w - 6 - 28 - lw) / 2), top: Math.round(h * 0.16), width: lw, height: lh, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(5, 6) });
    D.mk("div", "dk-abs dk-black", pl, Object.assign({ left: 0, top: 26, width: lw - 6, height: 120, fontSize: 120 }, flex), D.esc(label));
    if (o.sub) D.mk("div", "dk-abs dk-mono", pl, Object.assign({ left: 0, top: 166, width: lw - 6, height: 40, fontSize: 40 }, flex), D.esc(o.sub));
    if (lw > w - 40) warn(`ledger: the cover label "${label}" is wider than the cover`);
    return Object.assign(H0(S, e, x, y, w, h, o), { w, h });
  };

  /* S.ledger({x: 66, y: 140, rows: 6, fill: [rows done at frame 0], label: true, form: "open" | "closed", parent,
     hidden, z: 16}) — the open bound ledger: two pages ruled in five columns 設計選擇｜我猜｜量到｜差多少｜模型・日期
     (header Black 44, double ink rule, rows 84 apart), the spine stitched, a pale-teal-dark cover round them; 1788 ×
     (92 + 84 rows + 58). form "closed" (x, y, w: 560, h: 620, label: "帳本", sub): the cover alone. A row is
     {choice, guess, measured, diff, ring: "amber" | "red" (or close: true | false), model}. */
  D.def("ledger", function (S, o) {
    o = o || {};
    if (o.form === "closed") return cover(S, o);
    const n = Math.min(6, o.rows || 6), RH = o.rowH || 84;   // rowH : taller rows, e.g. 96 for two-line 模型・日期 cells
    if (o.rows > 6) warn(`ledger: ${o.rows} rows; the book holds 6 at reading size`);
    const PH = ROW0 + n * RH + 30, W = 2 * PAGE + 2 * RIM, Hh = PH + 2 * RIM;
    const x = o.x != null ? o.x : 66, y = o.y != null ? o.y : 140;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 16 });
    D.mk("div", "dk-abs", e, { left: 0, top: 0, width: W, height: Hh, background: C.tealDk, border: `3px solid ${C.ink}`, borderRadius: "12px", boxShadow: SH(12, 14) });
    const sp = D.mk("div", "dk-abs", e, { left: RIM, top: RIM, width: 2 * PAGE, height: PH, zIndex: 2 });
    [0, PAGE].forEach((px) => D.mk("div", "dk-abs", sp, { left: px, top: 0, width: PAGE, height: PH, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: px ? "0 6px 6px 0" : "6px 0 0 6px" }));
    D.mk("i", "dk-abs", sp, { left: PAGE - 2, top: 0, width: 4, height: PH, background: C.ink, zIndex: 2 });
    D.mk("i", "dk-abs", sp, { left: PAGE - 12, top: 10, width: 0, height: PH - 20, borderLeft: `3px dashed ${C.grey}`, zIndex: 2 });
    D.mk("i", "dk-abs", sp, { left: PAGE + 9, top: 10, width: 0, height: PH - 20, borderLeft: `3px dashed ${C.grey}`, zIndex: 2 });
    // header and rules
    LCOLS.forEach((c, i) => D.mk("div", "dk-txt dk-black", sp, { left: LX[i] + 16, top: 24, fontSize: 44, zIndex: 3 }, D.esc(c.head)));
    [[34, PAGE - 26], [PAGE + 26, 2 * PAGE - 34]].forEach(([a, b]) => {
      D.mk("i", "dk-abs", sp, { left: a, top: ROW0 - 12, width: b - a, height: 3, background: C.ink, zIndex: 2 });
      D.mk("i", "dk-abs", sp, { left: a, top: ROW0 - 5, width: b - a, height: 2, background: C.ink, zIndex: 2 });
      for (let r = 1; r <= n; r++) D.mk("i", "dk-abs", sp, { left: a, top: ROW0 + r * RH - 2, width: b - a, height: 2, background: C.teal, zIndex: 1 });
    });
    [LX[1], LX[3], LX[4]].forEach((cx) => D.mk("i", "dk-abs", sp, { left: cx, top: 16, width: 2, height: ROW0 + n * RH - 16, background: C.teal, zIndex: 1 }));
    const L = Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, rows: n, spread: sp });
    if (o.label !== false) L.tapeH = D.tape(S, { text: typeof o.label === "string" ? o.label : "帳本", size: 44, x: 40, y: -78, parent: e, z: 3 });   // above the top edge, moving with the book
    const rowTop = (r) => ROW0 + r * RH;
    const cells = Array.from({ length: n }, () => ({}));
    const cellOf = (r, key, text, color) => {
      const i = LCOLS.findIndex((c) => c.key === key), c = LCOLS[i];
      if (r >= n || r < 0) { warn(`ledger: no row ${r}`); return null; }
      fits(c, text);
      const el = cellText(sp, c, text, LX[i], rowTop(r), color, RH);
      (cells[r][key] = cells[r][key] || []).push(el);
      return el;
    };
    const ringOf = (r, color, f) => {
      const d = cells[r].diff && cells[r].diff[cells[r].diff.length - 1];
      if (!d) { warn(`ledger: row ${r} has no difference to ring`); return null; }
      const tw = D.tw(d.textContent, 48, "mono");
      const rb = ring(S, sp, { x: LX[3] + 16, y: rowTop(r) + Math.round((RH - 48) / 2), w: tw, h: 48 }, RING[color] || color, f, { pad: 8, w: 5, z: 4 });
      (cells[r].ring = cells[r].ring || []).push(rb);
      cells[r].ringColor = color;
      return rb;
    };
    const ringColor = (d) => d.ring || (d.close === true ? "amber" : d.close === false ? "red" : null);
    /** choice(r, text, f) — the design choice written in ink (8 frames), complete on f */
    L.choice = (r, text, f) => { write(S, cellOf(r, "choice", text), f, 10); cells[r].data = Object.assign(cells[r].data || {}, { choice: text }); return L; };
    /** guess(r, {choice, guess} | text, f) — step 1: the choice (if given, done 10 frames before) and the guess in pencil
        grey, complete on f */
    L.guess = (r, d, f) => {
      d = typeof d === "string" ? { guess: d } : d;
      if (d.choice) L.choice(r, d.choice, f - 10);
      write(S, cellOf(r, "guess", d.guess, C.mute), f, 8);
      cells[r].data = Object.assign(cells[r].data || {}, { guess: d.guess });
      return L;
    };
    /** measure(r, {measured, diff, ring | close, model}, f, {diffAt: f + 10, ringAt: diffAt + 8, modelAt: ringAt + 8}) —
        step 2: the measured figure in ink (complete on f), then the difference, then its ring (amber when close, red
        when far: the caller says which), then the model and date */
    L.measure = (r, d, f, oo) => {
      oo = oo || {};
      const fd = oo.diffAt != null ? oo.diffAt : f + 10, fr = oo.ringAt != null ? oo.ringAt : fd + 8, fm = oo.modelAt != null ? oo.modelAt : fr + 8;
      if (d.measured != null) write(S, cellOf(r, "measured", d.measured), f, 8);
      if (d.diff != null) write(S, cellOf(r, "diff", d.diff), fd, 8);
      const rc = ringColor(d);
      if (d.diff != null && rc) ringOf(r, rc, fr);
      if (d.model != null) write(S, cellOf(r, "model", d.model), fm, 10);
      cells[r].data = Object.assign(cells[r].data || {}, d);
      return L;
    };
    /** ring(r, "amber" | "red", f) — ring the row's difference on its own */
    L.ring = (r, color, f) => { ringOf(r, color, f); cells[r].data = Object.assign(cells[r].data || {}, { ring: color }); return L; };
    (o.fill || []).forEach((d, r) => {
      if (d.choice) L.choice(r, d.choice, 0);
      if (d.guess != null) L.guess(r, { guess: d.guess }, 0);
      L.measure(r, d, 0, { diffAt: 0, ringAt: 0, modelAt: 0 });
    });
    /** rowBox(r) — the row's box in the ledger's parent px */
    L.rowBox = (r) => ({ x: x + RIM + 34, y: y + RIM + rowTop(r), w: 2 * PAGE - 68, h: RH });
    /** cellBox(r, key) — the cell's world box (key: choice | guess | measured | diff | model; a later film); cellEls(r, key) —
        the text elements written there (a later write of the same cell adds one); .cells[r][key] the same lists */
    L.cellBox = (r, key) => { const i = LCOLS.findIndex((c) => c.key === key); return i < 0 ? null : { x: x + RIM + LX[i], y: y + RIM + rowTop(r), w: LCOLS[i].w, h: RH }; };
    L.cellEls = (r, key) => (cells[r] && cells[r][key]) || [];
    L.cells = cells;
    /** lift(r, f0, f1, {x, y, keep}) → the strip handle — the row's words go from the page on f0 and the row rises as a
        strip (f0 … f0 + 4: 14 px up, × 1.03), travels in a straight line and lands at (x, y) on f1 (power2.inOut); its
        column heads print after it lands (f1 + 6 …). It passes over whatever lies on its way: lift a row with only
        empty rows between it and the target (the last row written, to a place below the book) */
    L.lift = (r, f0, f1, oo) => {
      oo = oo || {};
      const d = Object.assign({}, cells[r].data || {});
      const ST = D.ledgerStrip(S, { row: d, x: oo.x != null ? oo.x : 117, y: oo.y != null ? oo.y : 740, parent: S.parent(o), z: (o.z || 16) + 6, hidden: true });
      const dx = x + RIM + LX[0] - (ST.box.x + 3 + SX[0]), dy = y + RIM + rowTop(r) + Math.round((RH - 84) / 2) - (ST.box.y + 3 + ST.rowTop);
      if (!oo.keep) Object.keys(cells[r]).forEach((k) => { if (Array.isArray(cells[r][k])) cells[r][k].forEach((el) => S.set(el, f0, { autoAlpha: 0 })); });
      S.init(ST.el, { autoAlpha: 0, transformOrigin: "50% 50%" });
      S.set(ST.el, f0, { autoAlpha: 1, x: dx, y: dy, scale: 1 });
      S.to(ST.el, f0, f0 + 4, { y: dy - 14, scale: 1.03 }, "power2.out");
      S.to(ST.el, f0 + 4, f1, { x: 0, y: 0, scale: 1 }, "power2.inOut");
      ST.headEls.forEach((h, k) => write(S, h, f1 + 6 + 2 * k, 6));   // the heads print once it has landed (they would cover the row above)
      return ST;
    };
    /** close(f, {x, y, w, h, sub}) → the cover handle — the spread lifts off (gone on f − 2) and the closed cover is set
        down from oversize (complete on f + 6), centred where the spread was unless x / y are given; cover.open(f) reverses */
    L.close = (f, oo) => {
      oo = oo || {};
      const cw = oo.w || 560, ch = oo.h || 620;
      const CV = cover(S, { x: oo.x != null ? oo.x : Math.round(x + (W - cw) / 2), y: oo.y != null ? oo.y : Math.round(y + (Hh - ch) / 2), w: cw, h: ch, sub: oo.sub, label: oo.label, parent: S.parent(o), z: o.z || 16, hidden: true });
      L.out(f - 2, "lift");
      CV.in(f + 6, "oversize");
      CV.open = (f2) => { CV.out(f2 - 2, "lift"); L.in(f2 + 6, "oversize"); return L; };
      return CV;
    };
    return L;
  });

  /* a later film: S.ledgerStrip({heads: [names…], rows: 2, x: 117, y: 740, w: 1686, cols: [widths], cells: [[…], …], room:
     [[…]], size: 44, headSize: 40, rowH: 84, pencil: [column indices], parent, hidden, z: 22}) — with `heads` as a list
     the strip carries those heads (Bold 40 grey, ASCII in mono) over `rows` rows (1–4, rowH apart, teal rules between):
     paper, 3 px ink, the old strip's look. A cell's text is ASCII in mono, the rest Bold, `size` px, ink; the columns in
     `pencil` (default: the one headed 我猜) write in pencil grey. Column widths: `cols`, or each column's widest text
     (head, `cells`, `room` = texts written later, sizing only) + 32, the strip's spare width shared out evenly.
     Height 54 + rows × rowH + 6 (2 rows: 228). Methods: cell(r, c, text, f, {dur: 8, color: "pencil" | "ink"}) (a pen
     wipe, complete on f; f ≤ 0 from frame 0) · rowIn(r, texts, f, {step: 6}) (left → right, the last complete on f; a
     null skips a cell) · tap(c, f) (the head beats) · cellBox(r, c) · headBox(c); .cols .lefts .headEls .cells.
     heads: true / false and the one-row strip are unchanged. */
  const namedStrip = (S, o) => {
    const heads = o.heads.map(String), nc = heads.length, nr = Math.max(1, Math.min(4, o.rows || 1));
    if ((o.rows || 1) > 4) warn(`ledgerStrip: ${o.rows} rows; a strip holds 4`);
    const sz = o.size || 44, hs = o.headSize || 40, RHn = o.rowH || 84, W = o.w || 1686;
    if (sz < 40 || hs < 40) warn(`ledgerStrip: cells ${sz} px, heads ${hs} px (40 at least)`);
    const x = o.x != null ? o.x : 117, y = o.y != null ? o.y : 740;
    const HT = 6, RULE = 50, ROW0 = 54, Hh = ROW0 + nr * RHn + 6;
    const pencil = o.pencil || heads.map((t, i) => (t === "我猜" ? i : -1)).filter((i) => i >= 0);
    const sample = [].concat(o.cells || [], o.room || []);
    let cols;
    if (Array.isArray(o.cols) && o.cols.length === nc) cols = o.cols.slice();
    else {
      const nat = heads.map((t, i) => Math.ceil(Math.max(mixW(t, hs), ...sample.map((r) => (r && r[i] != null ? mixW(String(r[i]), sz) : 0))) + 32));
      const spare = W - 6 - 40 - nat.reduce((a, b) => a + b, 0);
      if (spare < 0) warn(`ledgerStrip: the columns need ${W - spare} px; the strip is ${W}`);
      cols = nat.map((v) => v + Math.max(0, Math.floor(spare / nc)));
    }
    const lefts = cols.reduce((a, c, i) => (a.push(i ? a[i - 1] + cols[i - 1] : 20), a), []);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: o.z || 22 });
    const headEls = heads.map((t, i) => { const el = mixRuns(D.mk("div", "dk-txt", e, { left: lefts[i] + 16, top: HT, fontSize: hs, color: C.mute, zIndex: 2 }), t); S.init(el, { transformOrigin: "0% 50%" }); if (mixW(t, hs) > cols[i] - 24) warn(`ledgerStrip: the head "${t}" does not fit its ${cols[i]} px column`); return el; });
    D.mk("i", "dk-abs", e, { left: 16, top: RULE, width: W - 38, height: 2, background: C.teal });
    lefts.forEach((lx, i) => { if (i) D.mk("i", "dk-abs", e, { left: lx, top: 10, width: 2, height: Hh - 26, background: C.teal }); });
    for (let r = 1; r < nr; r++) D.mk("i", "dk-abs", e, { left: 16, top: ROW0 + r * RHn - 1, width: W - 38, height: 2, background: C.teal });
    if (x + W > 1880 || x < 40) warn(`ledgerStrip: at x ${x} the ${W} px strip leaves the 40 px margin`);
    if (inWorld(S, o) && y + Hh > 900) warn(`ledgerStrip: y ${y}–${y + Hh} reaches the caption band (y 900)`);
    const cells = Array.from({ length: nr }, () => []);
    const ST = Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, cols, lefts, headEls, rowTop: ROW0, cells, named: true });
    ST.cell = (r, c, text, f, oo) => {
      oo = oo || {};
      if (r < 0 || r >= nr || c < 0 || c >= nc) { warn(`ledgerStrip: no cell (${r}, ${c})`); return null; }
      const t = String(text), color = oo.color === "pencil" || oo.color === "mute" ? C.mute : oo.color === "ink" ? C.ink : pencil.includes(c) ? C.mute : C.ink;
      if (mixW(t, sz) > cols[c] - 24) warn(`ledgerStrip: "${t}" (${Math.round(mixW(t, sz))} px) does not fit its ${cols[c]} px column`);
      const el = mixRuns(D.mk("div", "dk-txt", e, { left: lefts[c] + 16, top: ROW0 + r * RHn + Math.round((RHn - sz) / 2), fontSize: sz, color, zIndex: 3 }), t);
      write(S, el, f, oo.dur || 8);
      cells[r].push({ c, el, text: t });
      return el;
    };
    ST.rowIn = (r, texts, f, oo) => {
      oo = oo || {};
      const st = oo.step == null ? 6 : oo.step, last = texts.length - 1;
      texts.forEach((t, c) => { if (t != null) ST.cell(r, c, t, f - (last - c) * st, oo); });
      return ST;
    };
    ST.tap = (c, f, oo) => { const el = headEls[c]; if (el) S.keys(el, f - 3, [{ f, scale: (oo && oo.k) || 1.15, ease: "power2.out" }, { f: f + 5, scale: 1, ease: "power2.inOut" }]); return ST; };
    ST.cellBox = (r, c) => ({ x: x + 3 + lefts[c], y: y + 3 + ROW0 + r * RHn, w: cols[c], h: RHn });
    ST.headBox = (c) => ({ x: x + 3 + lefts[c] + 16, y: y + 3 + HT, w: Math.ceil(mixW(heads[c], hs)), h: hs });
    (o.cells || []).forEach((row, r) => (row || []).forEach((t, c) => { if (t != null) ST.cell(r, c, t, 0); }));
    return ST;
  };
  /* S.ledgerStrip({row: {choice, guess, measured, diff, ring, model}, x: 117, y: 740, heads: true, parent, hidden, z})
     — one ledger row on its own paper strip, 1686 × 154: the column heads (Bold 40, grey) above the row's cells at the
     ledger's sizes; the guess stays pencil grey, the difference keeps its ring. A film's ending. */
  D.def("ledgerStrip", function (S, o) {
    o = o || {};
    if (Array.isArray(o.heads)) return namedStrip(S, o);   // a later film: named heads over several rows (above)
    const d = o.row || {}, heads = o.heads !== false;
    const rowTop = heads ? 60 : 8, W = SX[4] + LCOLS[4].w + 20 + 6, Hh = rowTop + RH + 10 + 6;
    const x = o.x != null ? o.x : 117, y = o.y != null ? o.y : 740;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: o.z || 22 });
    const headEls = [];
    LCOLS.forEach((c, i) => {
      if (heads) headEls.push(D.mk("div", "dk-txt dk-bold", e, { left: SX[i] + 16, top: 14, fontSize: 40, color: C.mute, zIndex: 2 }, D.esc(c.head)));
      if (i) D.mk("i", "dk-abs", e, { left: SX[i], top: 10, width: 2, height: Hh - 26, background: C.teal });
      const v = d[c.key];
      if (v != null) { fits(c, String(v)); cellText(e, c, String(v), SX[i], rowTop, c.key === "guess" ? C.mute : C.ink); }
    });
    if (heads) D.mk("i", "dk-abs", e, { left: 16, top: rowTop - 4, width: W - 38, height: 2, background: C.teal });
    const rc = d.ring || (d.close === true ? "amber" : d.close === false ? "red" : null);
    if (rc && d.diff != null) ring(S, e, { x: SX[3] + 16, y: rowTop + 18, w: D.tw(String(d.diff), 48, "mono"), h: 48 }, RING[rc] || rc, 0, { pad: 8, w: 5, z: 4 });
    if (x + W > 1880 || x < 40) warn(`ledgerStrip: at x ${x} the ${W} px strip leaves the 40 px margin`);
    return Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, rowTop, headEls });
  });

  // ================================================================== 4. the case set 題庫 and the tally
  const BOX = { w: 560, h: 460, well: [26, 26, 508, 306], plateY: 352, plateSize: 52 };
  /* the case card: large 540 × 300 (id mono 44, a one-line input Bold 44 or a 16:9 thumbnail slot, 答案：… Bold 44, a
     grade stamp at the top right) or small 156 × 120 (id mono 40, the stamp under it) */
  const caseCard = (S, c, o) => {
    const big = o.large, w = big ? 540 : 156, h = big ? 300 : 120;
    const e = D.mk("div", "dk-abs", o.parent, { left: o.x, top: o.y, width: w, height: h, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "6px", boxShadow: SH(6, 7), zIndex: o.z || 22 });
    D.mk("div", "dk-txt dk-mono", e, { left: big ? 24 : 14, top: big ? 18 : 12, fontSize: big ? 44 : 40 }, D.esc(c.id || ""));
    if (!big && D.tw(c.id || "", 40, "mono") > w - 34) warn(`caseSet: the id "${c.id}" is too wide for a small card`);
    if (big) {
      D.mk("i", "dk-abs", e, { left: 18, top: 76, width: w - 42, height: 2, background: C.teal });
      if (c.thumb) {
        if (typeof c.thumb === "string") { const im = D.mk("img", "dk-abs", e, { left: 24, top: 90, width: 224, height: 126, objectFit: "cover", border: `3px solid ${C.ink}`, borderRadius: "4px" }); im.alt = ""; im.src = c.thumb; }
        else D.mk("i", "dk-abs", e, { left: 24, top: 90, width: 224, height: 126, border: `3px dashed ${C.ink}`, borderRadius: "4px" });
      } else if (c.input) {
        if (D.tw(c.input, 44, "bold") > w - 54) warn(`caseSet: the input "${c.input}" is wider than a card line (${w - 54} px)`);
        D.mk("div", "dk-txt dk-bold", e, { left: 24, top: 120, fontSize: 44 }, D.esc(c.input));
      }
      const ans = "答案：" + (c.answer == null ? "—" : c.answer);
      if (D.tw(ans, 44, "bold") > w - 54) warn(`caseSet: "${ans}" is wider than a card line`);
      D.mk("div", "dk-txt dk-bold", e, { left: 24, top: h - 6 - 24 - 44, fontSize: 44 }, D.esc(ans));
    }
    S.init(e, { transformOrigin: "50% 50%" });
    const K = Object.assign(H0(S, e, o.x, o.y, w, h, { hidden: true }), { w, h, large: big, spec: c, stampH: null });
    /** grade("right" | "wrong", f) — the teal 對 (with its tick) or the red 錯 hits the card on f; a second grade
        replaces the first (the old impression goes 2 frames before) */
    K.grade = (kind, f, oo) => {
      const ok = kind === "right", sz = big ? 60 : 40;
      const ST = D.stamp(S, { text: ok ? "對" : "錯", color: ok ? "teal" : "red", tick: ok, size: sz, x: big ? w - 6 - 24 - 84 : Math.round((w - 6) / 2), y: big ? 64 : 82, parent: e, z: 5 });
      if (K.stampH) K.stampH.hide(f - 2);
      ST.hit(f, oo);
      K.stampH = ST; K.graded = kind;
      return K;
    };
    return K;
  };
  /* S.testCard({id, input | thumb, answer, x, y, size: "large" | "small", parent, z: 22}) — one case card on its own
     (hidden until in()); grade("right" | "wrong", f) as on a dealt card */
  D.def("testCard", function (S, o) {
    o = o || {};
    const K = caseCard(S, o, { x: o.x || 0, y: o.y || 0, large: o.size !== "small", parent: S.parent(o), z: o.z });
    return K;
  });
  /* S.caseSet({x, y, n: 0, scale: 1, label: "題庫", parent, hidden, z: 16}) — the index-card file box from above: a
     metal box 560 × 460, a dark well with three teal dividers (tabs) and the cards' top edges (one per case, up to 30),
     the counter plate `題庫：N 題` on its front (Black / mono 52: keep scale ≥ 0.77 so it reads ≥ 40 px). */
  D.def("caseSet", function (S, o) {
    o = o || {};
    const x = o.x || 0, y = o.y || 0, s0 = o.scale || 1, label = o.label || "題庫";
    if (s0 * BOX.plateSize < 40) warn(`caseSet: at scale ${s0} the counter reads ${Math.round(s0 * BOX.plateSize)} px (under 40)`);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: BOX.w, height: BOX.h, zIndex: o.z || 16 });
    S.init(e, { transformOrigin: "0 0", scale: s0 });
    D.mk("div", "dk-abs", e, { left: 0, top: 0, width: BOX.w, height: BOX.h, background: C.metal, border: `3px solid ${C.ink}`, borderRadius: "16px", boxShadow: SH(12, 14) });
    const [wx, wy, ww, wh] = BOX.well;
    const well = D.mk("div", "dk-abs", e, { left: wx, top: wy, width: ww, height: wh, background: C.shadow, border: `3px solid ${C.ink}`, borderRadius: "8px", zIndex: 1 });
    const edgeY = (k) => 14 + Math.floor(k / 10) * 96 + 14 + (k % 10) * 8;
    for (let b = 0; b < 3; b++) {
      const dy = 14 + b * 96;
      D.mk("i", "dk-abs", well, { left: 16, top: dy, width: ww - 38, height: 8, background: C.teal, border: `2px solid ${C.ink}`, borderRadius: "2px", zIndex: 2 });
      D.mk("i", "dk-abs", well, { left: 40 + b * 150, top: dy - 12, width: 96, height: 14, background: C.teal, border: `2px solid ${C.ink}`, borderRadius: "4px 4px 0 0", zIndex: 2 });
    }
    const edges = Array.from({ length: 30 }, (v, k) => D.mk("i", "dk-abs", well, { left: 26, top: edgeY(k), width: ww - 58, height: 6, background: C.paper, borderBottom: `2px solid ${C.ink}`, zIndex: 1 }));
    // the counter plate: 題庫： N 題 (the number in mono, fixed width so the plate never shifts)
    const ps = BOX.plateSize, digits = Math.max(2, String(o.max || 30).length);
    const a = label + "：", nw = Math.ceil(D.tw("0".repeat(digits), ps, "mono")), pw = Math.round(D.tw(a, ps, "black") + nw + D.tw(" 題", ps, "black") + 48);
    const plate = D.mk("div", "dk-abs", e, Object.assign({ left: Math.round((BOX.w - pw) / 2), top: BOX.plateY, width: pw, height: 80, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "6px", boxShadow: SH(3, 4), zIndex: 2, fontSize: ps }, flex));
    D.mk("span", "dk-black", plate, null, D.esc(a));
    const num = D.mk("span", "dk-mono", plate, { display: "inline-block", width: nw, textAlign: "center" });
    D.mk("span", "dk-black", plate, { whiteSpace: "pre" }, " 題");
    let count = o.n || 0;
    const tick = ticker(S, num, count);
    edges.forEach((el, k) => S.init(el, { autoAlpha: k < count ? 1 : 0 }));
    const CS = Object.assign(H0(S, e, x, y, BOX.w * s0, BOX.h * s0, o), { edges, cards: [], plate });
    let pos = { x, y, s: s0 };
    /** add(n, f0, step = 4) — n cards go into the box: card k's edge drops in on f0 + k·step and the counter ticks up
        by one on the same frame (whole numbers); edges stop at 30, the counter does not */
    CS.add = (k, f0, step) => {
      step = step || 4;
      for (let i = 0; i < k; i++) {
        const f = f0 + i * step, idx = count;
        if (idx < 30) { S.set(edges[idx], f - 3, { autoAlpha: 1, y: -14 }); S.to(edges[idx], f - 3, f, { y: 0 }, "power2.in"); }
        count++;
        tick.at(f, count);
      }
      return CS;
    };
    /** set(n, f) — the counter shows n on f (edges follow, up to 30) */
    CS.count = (k, f) => { edges.forEach((el, i) => { if ((i < k) !== (i < count)) S.set(el, f, { autoAlpha: i < k ? 1 : 0 }); }); count = k; tick.at(f, k); return CS; };
    /** move(f0, f1, {x, y, scale}) — the box slides (and scales from its top-left) */
    CS.move = (f0, f1, v) => {
      const to = { x: v.x != null ? v.x : pos.x, y: v.y != null ? v.y : pos.y, s: v.scale != null ? v.scale : pos.s };
      if (to.s * BOX.plateSize < 40) warn(`caseSet: at scale ${to.s} the counter reads under 40 px`);
      S.to(e, f0, f1, { x: to.x - x, y: to.y - y, scale: to.s }, "power2.inOut");
      pos = to; CS.box = { x: to.x, y: to.y, w: BOX.w * to.s, h: BOX.h * to.s };
      return CS;
    };
    /** deal(f0, {cases: [{id, input | thumb, answer}], form: "large" | "small", x, y, cols, step, from}) → card handles
        — the cards fly out of the well to a grid (10 frames each, card k landing on f0 + k·step): large ≤ 6 (540 × 300,
        3 a row, 36 apart: 1692 wide), small ≤ 30 (156 × 120, 10 a row, 14 apart: 1686 wide). Centred, top y 120, unless
        x / y are given. A card in flight passes over what lies between the well and its place, so the grid must not
        cover the box; when it would (a full grid always does), take the box out first and pass from: "bottom": each
        card slides up from below the frame in its own column (9 frames), the rows in reading order. */
    CS.deal = (f0, oo) => {
      oo = oo || {};
      const cases = oo.cases || [];
      const big = oo.form ? oo.form === "large" : cases.length <= 6;
      if (big && cases.length > 6) warn(`caseSet: ${cases.length} large cards; 6 fit at reading size (form: "small" for up to 30)`);
      if (!big && cases.length > 30) warn(`caseSet: ${cases.length} small cards; 30 fit`);
      const cw = big ? 540 : 156, ch = big ? 300 : 120, gp = big ? 36 : 14;
      const cols = oo.cols || Math.min(big ? 3 : 10, cases.length), nr = Math.ceil(cases.length / cols);
      const GW = cols * cw + (cols - 1) * gp, GH = nr * ch + (nr - 1) * gp;
      const gx = oo.x != null ? oo.x : Math.round((1920 - GW) / 2), gy = oo.y != null ? oo.y : 120;
      if (gy + GH > 900) warn(`caseSet: the dealt grid reaches y ${gy + GH} (the caption band starts at 900)`);
      const step = oo.step || (big ? 6 : 2), dur = oo.from === "bottom" ? 9 : 10;
      const sx = pos.x + pos.s * (wx + ww / 2), sy = pos.y + pos.s * (wy + wh / 2);
      const out = cases.map((c, i) => {
        const cx = gx + (i % cols) * (cw + gp), cy = gy + Math.floor(i / cols) * (ch + gp), f = f0 + i * step;
        const K = caseCard(S, c, { x: cx, y: cy, large: big, parent: S.parent(o), z: (o.z || 16) + 6 + i % 3 });
        if (oo.from === "bottom") S.set(K.el, f - dur, { autoAlpha: 1, y: 1080 - cy + 90 });   // up from below, in its own column
        else S.set(K.el, f - dur, { autoAlpha: 1, x: sx - cx - cw / 2, y: sy - cy - ch / 2, scale: 0.3 });
        S.to(K.el, f - dur, f, { x: 0, y: 0, scale: 1 }, "power3.out");
        return K;
      });
      CS.cards.push(...out);
      CS.dealt = out;
      return out;
    };
    /** grade(i, "right" | "wrong", f) — card i of the last deal takes its stamp; gradeAll(list, f0, step = 3) */
    CS.grade = (i, kind, f, oo) => { const K = CS.dealt && CS.dealt[i]; if (K) K.grade(kind, f, oo); return CS; };
    CS.gradeAll = (list, f0, step) => { list.forEach((k, i) => { if (k) CS.grade(i, k, f0 + i * (step || 3)); }); return CS; };
    /** tally({pass, total, tag, x, y, size}) → S.tally; versus([{tag, pass, total}, …], f0, {x, y, gap: 40, step: 20}) */
    CS.tally = (oo) => D.tally(S, Object.assign({ parent: S.parent(o) }, oo));
    CS.versus = (list, f0, oo) => {
      oo = oo || {};
      let tx = oo.x != null ? oo.x : 60;
      return list.map((t, k) => {
        const TY = D.tally(S, Object.assign({ x: tx, y: oo.y != null ? oo.y : 760, size: oo.size, parent: S.parent(o), hidden: true }, t));
        tx += TY.w + (oo.gap || 40);
        TY.in(f0 + k * (oo.step || 20), "drop");
        if (t.count !== false && t.pass != null) TY.run(f0 + k * (oo.step || 20) + 2, f0 + k * (oo.step || 20) + 2 + Math.min(30, 2 * t.pass), 0, t.pass);
        if (tx - (oo.gap || 40) > 1880) warn(`caseSet: the tallies run to x ${Math.round(tx - (oo.gap || 40))} (past the 40 px margin)`);
        return TY;
      });
    };
    /** figRow(values, {y, size: 48, tab, tabX: 40, step: 4, tile: true}, f) → {tiles, tab, handles, box, out(f, how)}
         — one figure per card of the last deal, centred over the card, its top at y: a number tile (mono `size`,
        ligatures off; 48: 72 tall) or, with tile: false, paper mono text. The row tab (S.tape, Bold 40, grey, 62 tall)
        drops in at x tabX, centred on the row, complete on f; figure i prints (4 frames) complete on f + (i + 1)·step.
        A figure left out (null) leaves its card bare. Warns when the count differs from the cards, the tab reaches the
        first figure, or the row passes y 900. Several rows leave together with S.groupOut(row.handles, f, how). */
    CS.figRow = (values, oo, f) => {
      oo = oo || {};
      const cards = CS.dealt || [], sz = Math.max(40, oo.size || 48), step = oo.step || 4, par = S.parent(o), y0 = oo.y || 0;
      if (values.length !== cards.length) warn(`caseSet: figRow has ${values.length} figures for ${cards.length} dealt cards`);
      const th = Math.round(sz * 1.5), z = (o.z || 16) + 12;
      const tiles = values.map((v, i) => {
        const K = cards[i];
        if (!K || v == null) return null;
        const t = String(v), cx = K.box.x + K.box.w / 2;
        let el, w, h;
        if (oo.tile === false) { w = Math.round(D.tw(t, sz, "mono")); h = sz; el = D.mk("div", "dk-txt dk-mono", par, { left: Math.round(cx - w / 2), top: y0, fontSize: sz, color: C.paper, zIndex: z }, D.esc(t)); }
        else { w = Math.round(D.tw(t, sz, "mono") + sz * 0.9); h = th; el = D.numTileEl(par, { text: t, size: sz, x: Math.round(cx - w / 2), y: y0, z }).el; }
        noLig(el);
        const H = Object.assign(D.handle(S, el, { x: Math.round(cx - w / 2), y: y0, w, h }, { hidden: true }), { w, h, text: t });
        if (f <= 0) H.show(0); else H.in(f + (i + 1) * step, "print", { dur: 4 });
        return H;
      });
      const rowH = oo.tile === false ? sz : th;
      let tab = null;
      if (oo.tab) {
        tab = D.tape(S, { text: oo.tab, size: 40, face: "bold", tone: "grey", x: oo.tabX != null ? oo.tabX : 40, y: Math.round(y0 + (rowH - 62) / 2), parent: par, z, hidden: f > 0 });
        if (f > 0) tab.in(f, "drop", { dur: 5, dist: 24 });
        const t0 = tiles.find((x) => x);
        if (t0 && tab.box.x + tab.w > t0.box.x - 12) warn(`caseSet: the figure row's tab "${oo.tab}" reaches its first figure`);
      }
      const handles = tiles.filter((x) => x).concat(tab ? [tab] : []);
      if (!o.parent && y0 + rowH > 900) warn(`caseSet: the figure row reaches y ${y0 + rowH} (the caption band starts at 900)`);
      const xs = handles.map((h) => h.box.x), xe = handles.map((h) => h.box.x + h.box.w);
      const box = { x: Math.min(...xs), y: Math.min(y0, ...handles.map((h) => h.box.y)), w: Math.max(...xe) - Math.min(...xs), h: Math.max(rowH, ...handles.map((h) => h.box.y + h.box.h - y0)) };
      return { tiles, tab, handles, box, out: (fo, how, oo2) => { handles.forEach((h) => h.out(fo, how, oo2)); return null; } };
    };
    return CS;
  });

  /* S.tally({label: "通過", pass, total, tag, sep: " ／ ", size: 72, x, y, parent, hidden, z: 24}) — a film tally:
     an optional version chip (Black 44), the label (Black 48) and a number tile `pass ／ total` (mono, 72), the tile as
     wide as `total ／ total` so it never shifts. count(n, f) sets the pass figure on f (a 3-frame tap); run(f0, f1, a,
     b) counts a → b in whole numbers across f0 … f1. */
  D.def("tally", function (S, o) {
    o = o || {};
    const sz = o.size || 72, sep = o.sep || " ／ ", total = o.total, fmt = (v) => `${v == null ? "—" : v}${sep}${total}`;
    const x = o.x || 0, y = o.y || 0, th = Math.round(sz * 1.5);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: 10, height: th, zIndex: o.z || 24 });
    let cx = 0, tagEl = null;
    if (o.tag) {
      const tw = Math.round(D.tw(o.tag, 44, "black") + 48);
      tagEl = D.mk("div", "dk-chip dk-black", e, { left: 0, top: Math.round((th - 70) / 2), width: tw, height: 70, fontSize: 44 }, D.esc(o.tag));
      cx = tw + 18;
    }
    const lab = o.label == null ? "通過" : o.label;
    if (lab) { D.mk("div", "dk-txt dk-black", e, { left: cx, top: Math.round((th - 48) / 2) - 2, fontSize: 48, color: o.onPaper ? C.ink : C.paper }, D.esc(lab)); cx += Math.round(D.tw(lab, 48, "black") + 18); }
    const tileW = Math.round(D.tw(fmt(total), sz, "mono") + sz * 0.9);
    const N = D.numTileEl(e, { text: fmt(o.pass), size: sz, x: cx, y: 0, w: tileW, h: th });
    const W = cx + tileW;
    e.style.width = D.px(W);
    const tk = ticker(S, N.el, fmt(o.pass));
    const TY = Object.assign(H0(S, e, x, y, W, th, o), { w: W, h: th, tile: N.el, tagEl });
    TY.count = (v, f) => { tk.at(f, fmt(v)); S.keys(N.el, f - 1, [{ f: f + 1, scale: 1.06, ease: "power2.out" }, { f: f + 4, scale: 1, ease: "power2.inOut" }]); return TY; };
    TY.run = (f0, f1, a, b) => { const n = Math.abs(b - a); for (let k = 0; k <= n; k++) tk.at(Math.round(f0 + (n ? ((f1 - f0) * k) / n : 0)), fmt(a + Math.sign(b - a) * k)); return TY; };
    return TY;
  });

  // ================================================================== 5. the replay strip 回放帶
  const WHO = { 模型: { bg: C.metal, fg: C.ink, r: "6px" }, 程式: { bg: C.ink, fg: C.paper, r: "6px" }, 人: { bg: C.paper, fg: C.ink, r: "999px" } };
  const mark = (parent, kind, x, y) => {   // status: ok (teal tick) · wrong (red cross) · skip (grey dash), 48 px
    const s = D.svgBox(parent, x, y, 48, 48, 3);
    const st = (c) => `fill:none;stroke:${c};stroke-width:7;stroke-linecap:round;stroke-linejoin:round`;
    if (kind === "ok") D.sv("path", { d: "M 8 26 L 20 38 L 41 11", style: st(C.stampTeal) }, s.svg);
    else if (kind === "wrong") D.sv("path", { d: "M 10 10 L 38 38 M 38 10 L 10 38", style: st(C.red) }, s.svg);
    else if (kind === "skip") D.sv("path", { d: "M 10 24 L 38 24", style: st(C.mute) }, s.svg);
    return s.box;
  };
  const marker = (parent, who, x, y) => {
    const k = WHO[who];
    if (!k) warn(`replay: who must be 模型, 程式 or 人 (got "${who}")`);
    const st = k || WHO.人, w = Math.max(68, Math.round(D.tw(who, 40, "black") + 28));
    D.mk("div", "dk-abs dk-black", parent, Object.assign({ left: x, top: y, width: w, height: 60, background: st.bg, color: st.fg, border: `3px solid ${C.ink}`, borderRadius: st.r, fontSize: 40 }, flex), D.esc(who));
    return w;
  };
  const pad2 = (v) => (typeof v === "number" && v < 10 ? "0" + v : String(v));
  /* S.replay({frames: [{n, who: "模型" | "程式" | "人", what: "…\n…", tin, tout, stop, model, foot, status: "ok" | "wrong" |
     "skip"}], form: "full" | "compact", show: 4 | 12, x, y: 260, revealed: 0, first: 0, parent, hidden, z: 18}) — the
     season-1 rail over time: a paper tape with punched edges running under two metal clamps; between them a window of
     `show` frames. Full frame 440 × 340: step number (number tile), who acted, what happened (Bold 44, ≤ 2 lines of
     ≤ 404 px), a dashed rule and up to two mono 40 foot lines (in/out tokens; stop reason · model). Compact frame
     140 × 232: number, who, status. Frames past the window wait off the tape's visible part; the tape advances by
     whole frames between reads. */
  D.def("replay", function (S, o) {
    o = o || {};
    const compact = o.form === "compact";
    const FW = compact ? 140 : 440, FH = compact ? 232 : 340, BAND = 34, CL = 40;
    const show = o.show || (compact ? 12 : 4);
    if (!compact && show > 4) warn(`replay: ${show} full frames; 4 fit at reading size (form: "compact" for up to 12)`);
    if (compact && show > 12) warn(`replay: ${show} compact frames; 12 fit`);
    const frames = o.frames || [], winW = show * FW, TH = FH + 2 * BAND;
    const wx = o.x != null ? o.x + CL : Math.round((1920 - winW) / 2), y = o.y != null ? o.y : 260;
    if (wx - CL < 40 || wx + winW + CL > 1880) warn(`replay: the clamps reach x ${wx - CL}–${wx + winW + CL} (40 px margin)`);
    const root = D.mk("div", "dk-abs", S.parent(o), { left: wx, top: y, width: winW, height: TH, zIndex: o.z || 18 });
    // the tape runs off both frame edges (on purpose); its punched edges move with it
    const tl0 = o.tail != null ? -CL - o.tail : -wx - 60, tw0 = o.tail != null ? winW + 2 * (CL + o.tail) : 1920 + 120;
    const tape = D.mk("div", "dk-abs", root, { left: tl0, top: 0, width: tw0, height: TH, background: C.paper, borderTop: `3px solid ${C.ink}`, borderBottom: `3px solid ${C.ink}`, boxShadow: SH(0, 10), zIndex: 0 });
    D.allow(tape, "allow-overflow");
    const hole = `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='36' height='${BAND - 3}'><rect x='10' y='${(BAND - 3 - 12) / 2}' width='16' height='12' rx='3' fill='${C.mat}' stroke='${C.ink}' stroke-width='2'/></svg>`)}")`;
    const bands = [0, TH - BAND - 3].map((by) => D.mk("i", "dk-abs", tape, { left: 0, top: by, width: "100%", height: BAND - 3, backgroundImage: hole, backgroundRepeat: "repeat-x" }));
    const win = D.mk("div", "dk-abs", root, { left: 0, top: BAND, width: winW, height: FH, overflow: "hidden", zIndex: 1 });
    const content = D.mk("div", "dk-abs", win, { left: 0, top: 0, width: FW * Math.max(frames.length, show), height: FH });
    [-CL, winW].forEach((cx) => {
      const c = D.mk("div", "dk-abs", root, { left: cx, top: -18, width: CL, height: TH + 36, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "10px", boxShadow: SH(6, 8), zIndex: 3 });
      [10, TH + 36 - 6 - 30].forEach((sy) => D.mk("i", "dk-screw", c, { left: 7, top: sy, width: 20, height: 20 }));
    });
    const F = frames.map((fr, i) => {
      const el = D.mk("div", "dk-abs", content, { left: i * FW, top: 0, width: FW, height: FH, borderRight: `3px dashed ${C.grey}` });
      const inner = D.mk("div", "dk-abs", el, { left: 0, top: 0, width: FW, height: FH });
      const amb = D.mk("i", "dk-abs", el, { left: 4, top: 4, width: FW - 11, height: FH - 8, border: `6px solid ${C.amber}`, borderRadius: "6px", zIndex: 4 });
      S.init(amb, { autoAlpha: 0 });
      const num = pad2(fr.n != null ? fr.n : i + 1);
      const tile = D.numTileEl(inner, { text: num, size: 40, x: compact ? Math.round((FW - 84) / 2) : 18, y: compact ? 16 : 18, w: 84, h: 60, z: 2 });
      const mw = Math.max(68, Math.round(D.tw(fr.who || "", 40, "black") + 28));
      marker(inner, fr.who, compact ? Math.round((FW - mw) / 2) : 18 + tile.w + 12, compact ? 90 : 18);
      const stBox = { x: compact ? Math.round((FW - 48) / 2) : FW - 18 - 48, y: compact ? 166 : 24 };
      let st = fr.status ? mark(inner, fr.status, stBox.x, stBox.y) : null;
      if (!compact) {
        const what = Array.isArray(fr.what) ? fr.what : String(fr.what || "").split("\n").filter((t) => t !== "");
        if (what.length > 2) warn(`replay: frame ${num} says ${what.length} lines; 2 fit`);
        what.slice(0, 2).forEach((t, k) => {
          if (D.tw(t, 44, "bold") > FW - 36) warn(`replay: frame ${num}: "${t}" is wider than ${FW - 36} px at 44 px`);
          D.mk("div", "dk-txt dk-bold", inner, { left: 18, top: 100 + 56 * k, fontSize: 44, zIndex: 2 }, D.esc(t));
        });
        const ft = fr.foot || [[fr.tin != null ? "in " + fr.tin : null, fr.tout != null ? "out " + fr.tout : null].filter(Boolean).join(" · "), [fr.stop, fr.model].filter((v) => v != null && v !== "").join(" · ")].filter(Boolean);
        if (ft.length) D.mk("i", "dk-abs", inner, { left: 18, top: 222, width: FW - 39, height: 0, borderTop: `3px dashed ${C.grey}` });
        ft.slice(0, 2).forEach((t, k) => {
          if (D.tw(t, 40, "mono") > FW - 36) warn(`replay: frame ${num}: the foot "${t}" is wider than ${FW - 36} px at 40 px`);
          D.mk("div", "dk-txt dk-mono", inner, { left: 18, top: 238 + 48 * k, fontSize: 40, zIndex: 2 }, D.esc(t));
        });
      }
      return { el, inner, amb, st, stBox, i, revealed: false };
    });
    const R = Object.assign(H0(S, root, wx - CL, y - 18, winW + 2 * CL, TH + 36, o), { frames: F, FW, FH, show, win, tapeTop: y });
    // the tape's place: a pure function of the frame (S.each), so frames outside the window are hidden when it rests
    let first = o.first || 0, revealed = 0;
    const off0 = first, moves = [];
    const ease = gsap.parseEase("power2.inOut");
    const offAt = (f) => { let v = off0; for (const m of moves) { if (f >= m.f1) { v = m.b; continue; } if (f > m.f0) return D.lerp(m.a, m.b, ease((f - m.f0) / (m.f1 - m.f0))); break; } return v; };
    const vis = F.map(() => null);
    S.each((f) => {
      const off = offAt(f) * FW;
      content.style.transform = `translateX(${-off}px)`;
      bands.forEach((b) => (b.style.backgroundPosition = `${-((off % 36) + 36) % 36}px 0`));
      F.forEach((fr, i) => { const l = i * FW - off, v = l < winW - 0.5 && l + FW > 0.5; if (v !== vis[i]) { fr.el.style.visibility = v ? "visible" : "hidden"; vis[i] = v; } });
    });
    const prepared = (k) => { const fr = F[k]; if (!fr) { warn(`replay: no frame ${k}`); return null; } return fr; };
    F.forEach((fr, k) => { if (k < (o.revealed || 0)) { fr.revealed = true; fr.at = 0; revealed = k + 1; } else S.init(fr.inner, { autoAlpha: 0 }); });
    /** reveal(i, f) — frame i is set onto the tape (drops 16 px into place, 5 frames), complete on f */
    R.reveal = (i, f) => {
      const fr = prepared(i);
      if (!fr) return R;
      S.set(fr.inner, f - 5, { autoAlpha: 1, y: -16 });
      S.to(fr.inner, f - 5, f, { y: 0 }, "power2.in");
      fr.revealed = true; fr.at = f; revealed = Math.max(revealed, i + 1);
      return R;
    };
    /** advance(f, k = 1, dur = 8) — the tape moves k whole frames to the left (power2.inOut), at rest on f. A frame that
        leaves the window goes blank as the move starts and one that comes back into it fills again as it ends, so no
        words are ever cut by the window's edge (the clamps) */
    R.advance = (f, k, dur) => {
      k = k == null ? 1 : k; dur = dur || 8;
      const f0 = f - dur, a = first, b = first + k, inWin = (i, s) => i >= s && i < s + show;
      F.forEach((fr, i) => {
        if (!fr.revealed || fr.at > f0) return;
        if (inWin(i, a) && !inWin(i, b)) S.set(fr.inner, f0, { autoAlpha: 0 });
        else if (!inWin(i, a) && inWin(i, b)) { S.set(fr.inner, f0, { autoAlpha: 0 }); S.set(fr.inner, f, { autoAlpha: 1 }); }
        else if (inWin(i, a) && inWin(i, b)) return;
      });
      moves.push({ f0, f1: f, a, b });
      first = b;
      return R;
    };
    /** goTo(i, f) — advance (or go back) so frame i is the first in the window */
    R.goTo = (i, f, dur) => R.advance(f, i - first, dur);
    /** next(f) — the next frame prints (complete on f); when it would fall past the window, the tape first advances one
        frame (at rest on f − 6) */
    R.next = (f) => {
      const i = revealed;
      if (i >= F.length) { warn("replay: next: no frames left"); return R; }
      if (i >= first + show) R.advance(f - 6, i - show + 1 - first);
      return R.reveal(i, f);
    };
    /** play(f0, step = 8) — every remaining frame in turn */
    R.play = (f0, step) => { const n = F.length - revealed; for (let k = 0; k < n; k++) R.next(f0 + k * (step || 8)); return R; };
    let lit = null;
    /** light(i, f) — frame i takes the amber edge (the one under discussion); unlight(f) */
    R.light = (i, f) => { const fr = prepared(i); if (!fr) return R; if (lit && lit !== fr) S.set(lit.amb, f - 2, { autoAlpha: 0 }); S.set(fr.amb, f - 2, { autoAlpha: 1, scale: 1.04, transformOrigin: "50% 50%" }); S.to(fr.amb, f - 2, f, { scale: 1 }, "power2.out"); lit = fr; return R; };
    R.unlight = (f) => { if (lit) S.set(lit.amb, f, { autoAlpha: 0 }); lit = null; return R; };
    /** status(i, "ok" | "wrong" | "skip", f) — the frame's status mark changes on f */
    R.status = (i, kind, f) => {
      const fr = prepared(i);
      if (!fr) return R;
      if (fr.st) S.set(fr.st, f, { autoAlpha: 0 });
      const m = mark(fr.inner, kind, fr.stBox.x, fr.stBox.y);
      S.init(m, { autoAlpha: 0 }); S.set(m, f, { autoAlpha: 1 });
      fr.st = m;
      return R;
    };
    /** firstWrong(i, f, {shake, text: "第一個錯"}) — the red stamp hits on f: full frames in the header's right end (over
        the status mark, which goes); compact frames under the tape below that frame (as the tape stands on f), and
        the frame's mark turns to the red cross */
    R.firstWrong = (i, f, oo) => {
      oo = oo || {};
      const fr = prepared(i);
      if (!fr) return R;
      const text = oo.text || "第一個錯";
      if (!compact) {
        const sw = Math.round(D.tw(text, 40, "black") + 28);
        const ST = D.stamp(S, { text, size: 40, color: "red", x: FW - 20 - sw / 2, y: 48, parent: fr.inner, z: 6 });
        if (fr.st) S.set(fr.st, f - 2, { autoAlpha: 0 });
        ST.hit(f, oo);
        fr.stampH = ST;
      } else {
        R.status(i, "wrong", f - 2);
        const sw = Math.round(D.tw(text, 44, "black") + 31), cx = D.clamp(wx + (i - first) * FW + FW / 2, wx + sw / 2, wx + winW - sw / 2);
        const ST = D.stamp(S, { text, size: 44, color: "red", x: Math.round(cx), y: y + TH + 58, parent: S.parent(o), z: (o.z || 18) + 4 });
        if (y + TH + 58 + 32 > 900) warn("replay: the compact first-wrong stamp reaches the caption band: raise the strip");
        ST.hit(f, oo);
        fr.stampH = ST;
      }
      return R;
    };
    /** bracket(i0, i1, label, f, {until, size: 44}) → S.bracket — a bracket over frames i0…i1 above the tape (as the
        tape stands on f) with its tape label; until: it retracts on that frame (before the tape advances again) */
    R.bracket = (i0, i1, label, f, oo) => {
      oo = oo || {};
      const x0 = wx + (i0 - first) * FW + 14, x1 = wx + (i1 - first + 1) * FW - 14;
      const B = D.bracket(S, { x0, x1, y: y - 34, label, size: oo.size || 44, parent: S.parent(o), z: (o.z || 18) + 4 });
      B.draw(f);
      if (oo.until) B.retract(oo.until);
      return B;
    };
    /** frameBox(i) — frame i's box in the strip's parent px, as the tape stands after the last call */
    R.frameBox = (i) => ({ x: wx + (i - first) * FW, y: y + BAND, w: FW, h: FH });
    return R;
  });

  // ================================================================== 6. the page plate, bars to scale, the outlines, the chat thread
  // (added 2026-12-15 for a later film "Library needs" 1–4; nothing above changes)
  const inWorld = (S, o) => !o.parent || o.hud;     // a part laid on the mat or the HUD (not inside another object)
  // mixed runs: ASCII in JetBrains Mono, everything else in Noto Bold (as desk-slip does)
  const runsOf = (t) => { const out = []; for (const ch of String(t)) { const m = ch.codePointAt(0) < 0x2000; const l = out[out.length - 1]; if (l && l.m === m) l.t += ch; else out.push({ t: ch, m }); } return out; };
  const mixW = (t, sz) => runsOf(t).reduce((a, r) => a + D.tw(r.t, sz, r.m ? "mono" : "bold"), 0);
  const mixEl = (parent, t, sz, x, y) => { const el = D.mk("div", "dk-txt", parent, { left: x, top: y, fontSize: sz, color: C.ink, whiteSpace: "pre", zIndex: 2 }); runsOf(t).forEach((r) => D.mk("span", r.m ? "dk-mono" : "dk-bold", el, null, D.esc(r.t))); return el; };

  /* S.docPlate({tab, gloss: [lines], quote: [lines], x, y, w, glossSize: 48, quoteSize: 40, quoteFace: "bold", h, parent,
     hud, hidden, z: 26}) — a page plate (a film source plate, a film's notes A.plate and groups D/E's Plate, as a part):
     cream paper, 3 px ink, shadow 8/10; the grey source tab (Bold 40, 60 tall, text + 44 wide) straddling its top edge
     28 px in; gloss lines Bold 48 (pitch 1.3×) from y 43; the quote lines Bold 40 (pitch 54) 30 px under the gloss (y 121
     with one gloss line; 43 with none). Lines are given as they will stand (the quote with its 「」); nothing wraps, a
     line wider than the plate warns. (x, y) is the paper's top-left; the tab stands 30 px above y. Lines are hidden
     until printed:
       glossIn(i, f, {upTo, dur: 8}) — gloss line i prints left → right, complete on f; upTo: "…" prints only up to and
         including that text (the next glossIn(i, …) prints the rest). f ≤ 0: there from frame 0.
       quoteIn(f, {lines, dur}) — the next `lines` quote lines (default: all not yet printed) print in turn, complete on f.
       mark(word, f, {line, gloss: false}) — a 5 px ink underline under the word (the first quote line holding it, or
         line `line`; gloss: true searches the gloss), drawn in 4 frames, complete on f.
       toTab(f, {x, y}) — the words print out (f − 14 … f − 9), the paper folds up into the tab (f − 8 … f) and the tab
         alone stays, or travels to world (x, y) (its top-left); P.box becomes the tab's box (out(…) takes it away).
     lineBox("gloss" | "quote", i) — a line's world box; .tabW, .w, .h */
  D.def("docPlate", function (S, o) {
    o = o || {};
    const gs = o.glossSize || 48, qs = o.quoteSize || 40, qf = o.quoteFace || "bold", PX = 29;
    if (gs < 40 || qs < 40) warn(`docPlate: text under 40 px (gloss ${gs}, quote ${qs})`);
    const G = (o.gloss || []).map((l) => (typeof l === "string" ? { text: l } : Object.assign({}, l)));
    const Q = (o.quote || []).map(String);
    const gp = Math.round(gs * 1.3), qp = Math.round(qs * 1.35);
    const gTop = (k) => 43 + k * gp, qy0 = G.length ? gTop(G.length - 1) + gs + 30 : 43, qTop = (k) => qy0 + k * qp;
    const tab = o.tab || "", tabW = tab ? Math.round(D.tw(tab, 40, "bold") + 44) : 0;
    const gW = G.map((l) => D.tw(l.text, gs, l.face || "bold")), qW = Q.map((t) => D.tw(t, qs, qf));
    const W = Math.round(o.w || Math.max(tabW + 28 + 40, ...gW.map((v) => v + 2 * PX + 6), ...qW.map((v) => v + 2 * PX + 6)));
    const last = Q.length ? qTop(Q.length - 1) + qs : G.length ? gTop(G.length - 1) + gs : 43;
    const Hh = Math.round(o.h || last + 30 + 6);
    const x = o.x || 0, y = o.y || 0, top = tab ? 30 : 0;
    [...G.map((l, k) => [l.text, gW[k]]), ...Q.map((t, k) => [t, qW[k]])].forEach(([t, v]) => {
      if (v + 2 * PX + 6 > W + 0.5) warn(`docPlate: "${t.slice(0, 24)}…" (${Math.round(v)} px) is wider than the plate (${W - 2 * PX - 6} px inside)`);
    });
    if (tabW + 28 > W - 20) warn(`docPlate: the tab "${tab.slice(0, 20)}…" (${tabW} px) is wider than the plate`);
    if (inWorld(S, o) && (y + Hh > 900 || x + W > 1880 || x < 40)) warn(`docPlate: x ${x}–${x + W}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 26 });
    const body = D.mk("div", "dk-paper", g, { left: 0, top: 0, width: W, height: Hh, zIndex: 1 });
    let tabEl = null;
    if (tab) {
      tabEl = D.mk("div", "dk-abs", g, { left: 28, top: -30, width: tabW, height: 60, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(4, 5), zIndex: 3 });
      D.mk("div", "dk-txt dk-bold", tabEl, { left: 19, top: 7, fontSize: 40, zIndex: 2 }, D.esc(tab));
    }
    const line = (text, tp, size, face, w) => {
      const el = D.mk("div", "dk-txt dk-" + face, body, { left: PX, top: tp, fontSize: size, whiteSpace: "pre", zIndex: 2 }, D.esc(text));
      S.init(el, { autoAlpha: 0 });
      return { el, text, size, face, w, top: tp, done: 0 };
    };
    const gl = G.map((l, k) => line(l.text, gTop(k), gs, l.face || "bold", gW[k]));
    const ql = Q.map((t, k) => line(t, qTop(k), qs, qf, qW[k]));
    const marks = [];
    const P = Object.assign(H0(S, g, x, y - top, W, Hh + top, o), { w: W, h: Hh, body, tabEl, tabW, gloss: gl, quote: ql });
    const IN = (r) => `inset(-30% ${r}px -30% -2%)`;
    const rOf = (L, v) => (v >= L.w - 0.5 ? -12 : Math.round(L.w - v));
    const wipeTo = (L, v, f, n) => {
      if (f <= 0) { S.init(L.el, { autoAlpha: 1, clipPath: IN(rOf(L, v)) }); L.done = v; return; }
      if (L.done <= 0) S.set(L.el, f - n, { autoAlpha: 1, clipPath: IN(rOf(L, 0)) });
      S.to(L.el, f - n, f, { clipPath: IN(rOf(L, v)) }, "none");
      L.done = v;
    };
    P.glossIn = (i, f, oo) => {
      oo = oo || {};
      const L = gl[i];
      if (!L) { warn(`docPlate: no gloss line ${i}`); return P; }
      let v = L.w;
      if (oo.upTo != null) {
        const k = L.text.indexOf(oo.upTo);
        if (k < 0) warn(`docPlate: "${oo.upTo}" is not in gloss line ${i}`); else v = D.tw(L.text.slice(0, k + oo.upTo.length), L.size, L.face);
      }
      wipeTo(L, v, f, oo.dur || 8);
      return P;
    };
    P.quoteIn = (f, oo) => {
      oo = oo || {};
      const todo = ql.filter((L) => L.done <= 0).slice(0, oo.lines || ql.length);
      if (!todo.length) { warn("docPlate: quoteIn: no quote lines left"); return P; }
      const tot = todo.reduce((a, L) => a + L.w, 0), n = oo.dur || Math.max(8, Math.round(tot / 70));
      if (f <= 0) { todo.forEach((L) => wipeTo(L, L.w, 0)); return P; }
      let fa = f - n;
      todo.forEach((L, k) => { const fb = k === todo.length - 1 ? f : Math.round(fa + (n * L.w) / tot); wipeTo(L, L.w, fb, Math.max(3, fb - fa)); fa = fb; });
      return P;
    };
    P.mark = (word, f, oo) => {
      oo = oo || {};
      const set = oo.gloss ? gl : ql, L = oo.line != null ? set[oo.line] : set.find((l) => l.text.includes(word));
      const k = L ? L.text.indexOf(word) : -1;
      if (k < 0) { warn(`docPlate: "${word}" is not on the plate`); return P; }
      const x0 = PX + D.tw(L.text.slice(0, k), L.size, L.face), ww = D.tw(word, L.size, L.face);
      // kind "amber" : the highlighter behind the word, under its letters (3 frames); default: the ink underline
      const amb = oo.kind === "amber";
      const u = amb
        ? D.mk("i", "dk-abs", body, { left: x0 - 4, top: L.top - 6, width: ww + 8, height: L.size + 12, background: C.amber, borderRadius: "4px", zIndex: 1 })
        : D.mk("i", "dk-abs", body, { left: x0, top: L.top + L.size + 5, width: ww, height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
      const n = amb ? 3 : 4;
      // a later film: {now: true} — settled from frame 0, whatever f is (a frame carried over a cut); without it as before
      if (oo.now) S.init(u, { autoAlpha: 1, scaleX: 1, transformOrigin: "0 50%" });
      else {
        S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" });
        S.set(u, f - n, { autoAlpha: 1 }); S.to(u, f - n, f, { scaleX: 1 }, "power2.out");
      }
      if (oo.until != null) S.set(u, oo.until, { autoAlpha: 0 });
      marks.push(u);
      return P;
    };
    /** sketch("slope", {x, y, w: 300, h: 70}, f, {dur: 10}) — a small ink drawing inside the plate :
        "slope" is a line that falls gently left → right (a gradient, not a cliff), no axes, no numbers, 6 px ink, drawn
        left → right in dur frames, complete on f (f ≤ 0: there from frame 0). (x, y) are world px at the plate's
        resting place (as lineBox gives them); it moves with the plate and goes with toTab. Warns when it leaves the
        paper or crosses a line of text. Returns the drawing's element. */
    P.sketch = (kind, bx, f, oo) => {
      oo = oo || {}; bx = bx || {};
      if ((kind || "slope") !== "slope") warn(`docPlate: sketch "${kind}" is not drawn (only "slope")`);
      const sw = 6, w = bx.w || 300, h = bx.h || 70, lx = (bx.x != null ? bx.x : x + 40) - x - 3, ly = (bx.y != null ? bx.y : y + Hh - h - 30) - y - 3;
      if (lx < 6 || ly < 6 || lx + w > W - 12 || ly + h > Hh - 12) warn(`docPlate: the sketch (${Math.round(lx)}, ${Math.round(ly)}, ${w} × ${h}) leaves the paper (${W - 6} × ${Hh - 6} inside)`);
      [...gl, ...ql].forEach((Ln) => { if (ly < Ln.top + Ln.size + 6 && ly + h > Ln.top - 6 && lx < PX + Ln.w && lx + w > PX) warn(`docPlate: the sketch crosses the line "${Ln.text.slice(0, 20)}…"`); });
      const sb = D.svgBox(body, lx - sw, ly - sw, w + 2 * sw, h + 2 * sw, 2);
      const X = (v) => sw + v * w, Y = (v) => sw + v * h;
      const pth = D.sv("path", { d: `M ${X(0)} ${Y(0.12)} C ${X(0.3)} ${Y(0.16)} ${X(0.62)} ${Y(0.5)} ${X(1)} ${Y(0.88)}`, pathLength: 1, style: `fill:none;stroke:${C.ink};stroke-width:${sw};stroke-linecap:round;stroke-dasharray:1 1.1;stroke-dashoffset:${f > 0 ? 1.05 : 0}` }, sb.svg);
      if (f > 0) S.to(pth, f - (oo.dur || 10), f, { strokeDashoffset: 0 }, "none");
      marks.push(sb.box);
      return sb.box;
    };
    P.toTab = (f, oo) => {
      oo = oo || {};
      // a later film: f ≤ 0 or {now: true} — the plate is already folded on frame 0 (a group that rebuilds a column parked in an
      // earlier group): the paper, its words and marks hidden, the tab at (x, y), exactly as the fold leaves them. No call
      // made before a later film passes f ≤ 0 (each folds on a cue); with f > 0 and no `now` the fold below is unchanged.
      if (f <= 0 || oo.now) {
        const px = oo.x != null ? oo.x : x + 28, py = oo.y != null ? oo.y : y - 30;
        [...gl, ...ql].forEach((L) => S.init(L.el, { autoAlpha: 0 }));
        marks.forEach((u) => S.init(u, { autoAlpha: 0 }));
        S.init(body, { transformOrigin: "50% 0%", scaleY: 0, autoAlpha: 0 });
        if (tabEl && (px !== x + 28 || py !== y - 30)) S.init(tabEl, { x: px - (x + 28), y: py - (y - 30) });
        P.box = { x: px, y: py, w: tabW, h: 60 };
        if (inWorld(S, o) && (px < 40 || px + tabW > 1880 || py < 0)) warn(`docPlate: the parked tab (x ${px}–${px + tabW}) leaves the 40 px margin`);
        return P;
      }
      [...gl, ...ql].forEach((L) => { if (L.done > 0) { S.to(L.el, f - 14, f - 9, { clipPath: IN(Math.round(L.w)) }, "none"); S.set(L.el, f - 9, { autoAlpha: 0 }); } });
      marks.forEach((u) => S.set(u, f - 9, { autoAlpha: 0 }));
      S.init(body, { transformOrigin: "50% 0%" });
      S.to(body, f - 8, f, { scaleY: 0 }, "power2.in"); S.set(body, f, { autoAlpha: 0 });
      const tx = oo.x != null ? oo.x : x + 28, ty = oo.y != null ? oo.y : y - 30;
      if (tabEl && (tx !== x + 28 || ty !== y - 30)) S.to(tabEl, f - 8, f, { x: tx - (x + 28), y: ty - (y - 30) }, "power3.inOut");
      P.box = { x: tx, y: ty, w: tabW, h: 60 };
      if (inWorld(S, o) && (tx < 40 || tx + tabW > 1880 || ty < 0)) warn(`docPlate: the parked tab (x ${tx}–${tx + tabW}) leaves the 40 px margin`);
      return P;
    };
    P.lineBox = (kind, i) => { const L = (kind === "gloss" ? gl : ql)[i]; return L && { x: x + 3 + PX, y: y + 3 + L.top, w: L.w, h: L.size }; };
    return P;
  });

  /* S.barPair({x, y, max, w: 420, rows: [{label, n, fig}], labels: "above" | "left", size: 44, tileSize: 44, card: true,
     onPaper, parent, hidden, z: 24}) — bars drawn to scale: each row a label (Bold 44; above its bar, or in a column at
     the left), an ink bar n / max × w px long (40 tall) and a number tile (mono 44, its figure `fig` or n) just past the
     bar's end. Above: about w + 200 px wide and 310 tall for two rows (S05's right area, x 1090: 617 × 310 with w 420).
     On a paper card (24 px padding) unless card: false (then the bars and
     labels are paper on the mat; onPaper: ink, for a sheet). max defaults to the largest n. Visible inked from frame 0
     unless ink(f0, f1): the bars ink left → right at one speed (so the longest finishes on f1 − 4 and a shorter one
     sooner, drawn to scale while they grow); each tile prints as its bar finishes (4 frames). xAt(n) — the world x of
     the value n on the bars (for a bracket over the part of one bar that runs past another); barBox(i), rowBox(i). */
  D.def("barPair", function (S, o) {
    o = o || {};
    const rows = o.rows || [], ls = o.size || 44, ts = o.tileSize || 44, w = o.w || 420;
    if (ls < 40 || ts < 40) warn(`barPair: text under 40 px (labels ${ls}, tiles ${ts})`);
    const max = o.max || Math.max(1, ...rows.map((r) => r.n));
    rows.forEach((r) => { if (r.n > max) warn(`barPair: ${r.label} ${r.n} is over max ${max}`); });
    const card = o.card !== false, ink = card || o.onPaper, pad = card ? 24 : 0, bw = card ? 3 : 0, above = o.labels !== "left";
    const lw = Math.ceil(Math.max(0, ...rows.map((r) => D.tw(r.label, ls, "bold"))));
    const th = Math.round(ts * 1.5), gapY = 16, bh = 40, bx = above ? pad : pad + lw + 24, lab0 = above ? ls + 10 : 0, rh = lab0 + th;
    const figs = rows.map((r) => String(r.fig != null ? r.fig : r.n));
    const tws = figs.map((t) => Math.round(D.tw(t, ts, "mono") + ts * 0.9));
    const len = rows.map((r) => Math.max(4, Math.round((w * r.n) / max)));
    const W = Math.round(Math.max(bx + w, above ? pad + lw : 0, ...rows.map((r, i) => bx + len[i] + 16 + tws[i])) + pad + 2 * bw);
    const Hh = 2 * pad + rows.length * rh + (rows.length - 1) * gapY + 2 * bw;
    const x = o.x || 0, y = o.y || 0;
    if (inWorld(S, o) && (y + Hh > 900 || x + W > 1880 || x < 40)) warn(`barPair: x ${x}–${x + W}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const e = D.mk("div", card ? "dk-paper" : "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 24 });
    const R = rows.map((r, i) => {
      const rt = pad + i * (rh + gapY), top = rt + lab0;   // the row's top; the bar's line (tile height) under its label
      const lab = D.mk("div", "dk-txt dk-bold", e, { left: pad, top: above ? rt - 2 : top + Math.round((th - ls) / 2) - 2, fontSize: ls, color: ink ? C.ink : C.paper, zIndex: 2 }, D.esc(r.label));
      const bar = D.mk("i", "dk-abs", e, { left: bx, top: top + Math.round((th - bh) / 2), width: len[i], height: bh, background: ink ? C.ink : C.paper, borderRadius: "3px", zIndex: 2 });
      const tile = D.numTileEl(e, { text: figs[i], size: ts, x: bx + len[i] + 16, y: top, w: tws[i], h: th, z: 3 }).el;
      return { lab, bar, tile, len: len[i], top, rt, part: r.part ? partOf(r, i, top) : null };
    });
    const H = Object.assign(H0(S, e, x, y, W, Hh, o), { w: W, h: Hh, rows: R, max, scale: w });
    // a later film: a hatched part of a bar (rows[i].part = {n, label, rest}) and its two tags; without part nothing changes
    function partOf(r, i, top) {
      const p = r.part, pw = Math.min(len[i], Math.max(4, Math.round((w * p.n) / max))), barTop = top + Math.round((th - bh) / 2);
      if (!above && (p.label || p.rest)) warn("barPair: a part's tags need labels above");
      const hat = D.mk("i", "dk-abs", e, { left: bx, top: barTop, width: pw, height: bh, background: `repeating-linear-gradient(135deg, ${C.ink} 0px, ${C.ink} 7px, ${C.grey} 7px, ${C.grey} 15px)`, borderRadius: "3px 0 0 3px", zIndex: 2 });
      const tag = (text, cxx, minL) => {
        const tw = Math.round(D.tw(text, 40, "bold") + 32 + 6), lft = Math.max(minL, Math.round(cxx - tw / 2));
        const el = D.mk("div", "dk-abs dk-bold", e, Object.assign({ left: lft, top: barTop - 58, width: tw, height: 52, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(3, 4), fontSize: 40, zIndex: 4 }, flex), D.esc(text));
        if (lft + tw > W - 2 * bw - pad) warn(`barPair: the tag "${text}" runs past the card`);
        return { el, x: lft, w: tw };
      };
      const lw0 = above ? pad + Math.ceil(D.tw(r.label, ls, "bold")) + 24 : 0;
      const t1 = p.label ? tag(p.label, bx + pw / 2, lw0) : null;
      const t2 = p.rest ? tag(p.rest, bx + (pw + len[i]) / 2, t1 ? t1.x + t1.w + 16 : lw0) : null;
      return { hat, w: pw, tags: [t1, t2].filter(Boolean).map((t) => t.el), barTop };
    }
    /** hatch(i, f, {dur: 8}) — row i's part hatches left → right (complete on f), its tag snaps on 2 frames later and the
        rest's tag 6 frames after that. Without a hatch() call a part is there from frame 0. */
    H.hatch = (i, f, oo) => {
      const P = R[i] && R[i].part, n = (oo && oo.dur) || 8;
      if (!P) return H;
      S.init(P.hat, { autoAlpha: 0 }); S.set(P.hat, f - n, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" }); S.to(P.hat, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      P.tags.forEach((t, k) => { const ft = f + 2 + 6 * k; S.init(t, { autoAlpha: 0 }); S.set(t, ft - 4, { autoAlpha: 1, y: -16 }); S.to(t, ft - 4, ft, { y: 0 }, "power3.out"); });
      return H;
    };
    /** partBox(i) · restBox(i) — world boxes of the hatched part and of the rest of bar i */
    H.partBox = (i) => { const P = R[i].part; return { x: x + bw + bx, y: y + bw + P.barTop, w: P.w, h: bh }; };
    H.restBox = (i) => { const P = R[i].part; return { x: x + bw + bx + P.w, y: y + bw + P.barTop, w: R[i].len - P.w, h: bh }; };
    H.ink = (f0, f1) => {
      const L = Math.max(...R.map((r) => r.len)), span = Math.max(4, f1 - 4 - f0);
      R.forEach((r) => {
        const fe = Math.round(f0 + (span * r.len) / L);
        S.init(r.bar, { scaleX: 0, transformOrigin: "0 50%" });
        S.to(r.bar, f0, fe, { scaleX: 1 }, "none");
        S.init(r.tile, { autoAlpha: 0 });
        S.set(r.tile, fe, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
        S.to(r.tile, fe, fe + 4, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      });
      return H;
    };
    /** a later film: inkRow(i, f, {dur}) — row i alone: its bar inks left → right (power2.out, dur frames, default
        round(len / 40) clamped to 6 … 20) to its length, and its tile prints in the last 4 frames, complete on f
        (f ≤ 0: inked from frame 0). A row not yet inked shows its label only, from frame 0, so the card can arrive
        with empty bars; ink(f0, f1) is unchanged. */
    H.inkRow = (i, f, oo) => {
      const r = R[i];
      if (!r) { warn(`barPair: no row ${i}`); return H; }
      if (!r.rowInk) { S.init(r.bar, { scaleX: 0, transformOrigin: "0 50%" }); S.init(r.tile, { autoAlpha: 0 }); r.rowInk = true; }
      if (!(f > 0)) { S.init(r.bar, { scaleX: 1 }); S.init(r.tile, { autoAlpha: 1 }); return H; }
      const n = (oo && oo.dur) || Math.max(6, Math.min(20, Math.round(r.len / 40)));
      S.to(r.bar, f - 4 - n, f - 4, { scaleX: 1 }, "power2.out");
      S.set(r.tile, f - 4, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
      S.to(r.tile, f - 4, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      return H;
    };
    /** a later film: empty(i | null) — row i (null: every row) starts with an empty bar and no tile, from frame 0 (what inkRow
        does on its first call; for a row inked later in another scene, or never) */
    H.empty = (i) => { (i == null ? R.map((r, k) => k) : [i]).forEach((k) => { const r = R[k]; if (r && !r.rowInk) { S.init(r.bar, { scaleX: 0, transformOrigin: "0 50%" }); S.init(r.tile, { autoAlpha: 0 }); r.rowInk = true; } }); return H; };
    H.xAt = (n) => x + bw + bx + (w * n) / max;
    H.barBox = (i) => ({ x: x + bw + bx, y: y + bw + R[i].top + Math.round((th - bh) / 2), w: R[i].len, h: bh });
    H.rowBox = (i) => ({ x: x + bw + pad, y: y + bw + R[i].rt, w: W - 2 * pad - 2 * bw, h: rh });
    return H;
  });

  /* S.cameraOutline({x: 60, y: 259, tape: "示意", onPaper, parent, hidden, z: 9}) — a film/11's camera, exactly as
     A.routeMap drew it: the outline (viewBox 300 × 190) drawn 270 × 171, paper strokes 6 px (ink on paper with
     onPaper), the body filled with the mat; tape 示意 (Bold 40) at (117, 119). Box 270 × 182. .port = world point where
     a line to the cloud leaves (an early film dotted line ran from (340, 335) with the camera at (60, 259)).
     S.cloudOutline({x: 1397, y: 109, label: "雲端", tape: "示意", onPaper, parent, hidden, z: 4}) — the cloud: a pale-teal
     rounded outline 460 × 490 (r 80, 6 px) from y + 28, its label Black 52 at (35, 47), tape 示意 at (301, 0). Box 466 ×
     524. .port = the world point where the line arrives (1390, 335 at an early film place); .inner = a world box clear of the
     label and tape for what is set down inside (a model box). */
  D.def("cameraOutline", function (S, o) {
    o = o || {};
    const x = o.x != null ? o.x : 60, y = o.y != null ? o.y : 259, st = o.onPaper ? C.ink : C.paper, fill = o.onPaper ? C.paper : C.mat;
    const cg = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: 270, height: 182, zIndex: o.z || 9 });
    D.mk("div", "dk-abs", cg, { left: 0, top: 0, width: 270, height: 171 },
      `<svg width="270" height="171" viewBox="0 0 300 190"><g style="fill:none;stroke:${st};stroke-width:6.67;stroke-linecap:round;stroke-linejoin:round"><rect x="4" y="60" width="34" height="110" rx="6"/><path d="M 38 116 H 84 L 116 104"/><rect x="96" y="46" width="168" height="76" rx="14" style="fill:${fill}"/><path d="M 88 40 H 282"/><rect x="264" y="56" width="30" height="56" rx="6" style="fill:${fill}"/></g></svg>`);
    const tp = o.tape === false ? null : D.tape(S, { text: o.tape || "示意", size: 40, face: "bold", parent: cg, x: 117, y: 119, z: 20 });
    return Object.assign(H0(S, cg, x, y, 270, 182, o), { w: 270, h: 182, tapeH: tp, port: { x: x + 280, y: y + 76 } });
  });
  // w, h (added 2026-12-16 for a later film S15): the outline at another size (box w × h, the rect (w − 6) × (h − 34) from
  // y + 28); the label stays at (35, 47) and its size; the tape sits right-aligned 33 px in from the right edge (at the
  // default size that is x 301, as before); .port's y and .inner scale with the box. Without w and h: exactly as before.
  D.def("cloudOutline", function (S, o) {
    o = o || {};
    const x = o.x != null ? o.x : 1397, y = o.y != null ? o.y : 109;
    const sized = o.w != null || o.h != null, W = o.w || 466, Hh = o.h || 524;
    if (sized && (W < 300 || Hh < 260)) warn(`cloudOutline: ${W} × ${Hh} is too small for its label and tape (at least 300 × 260)`);
    const clg = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 4 });
    const cs = D.svgBox(clg, 0, 28, W, Hh - 28, 1);
    D.sv("rect", { x: 3, y: 3, width: W - 6, height: Hh - 34, rx: 80, style: `fill:none;stroke:${o.onPaper ? C.ink : C.teal};stroke-width:6` }, cs.svg);
    const lab = o.label === false ? null : D.mk("div", "dk-txt dk-black", clg, { left: 35, top: 47, fontSize: 52, zIndex: 3, color: o.onPaper ? C.ink : C.paper }, D.esc(o.label || "雲端"));
    const tText = o.tape || "示意", tW = Math.round(D.tw(tText, 40, "bold") + 52);
    const tp = o.tape === false ? null : D.tape(S, { text: tText, size: 40, face: "bold", parent: clg, x: sized ? W - 33 - tW : 301, y: 0, z: 20 });
    if (sized && tp && W - 33 - tW < 35 + D.tw(o.label || "雲端", 52, "black") + 20) warn("cloudOutline: the tape runs into the label");
    if (sized && inWorld(S, o) && (x < 40 || x + W > 1880 || y + Hh > 900)) warn(`cloudOutline: x ${x}–${x + W}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const port = sized ? { x: x - 7, y: y + Math.round((226 * Hh) / 524) } : { x: x - 7, y: y + 226 };
    const inner = sized ? { x: x + 40, y: y + 124, w: W - 80, h: Hh - 164 } : { x: x + 40, y: y + 124, w: 386, h: 360 };
    return Object.assign(H0(S, clg, x, y, W, Hh, o), { w: W, h: Hh, labelEl: lab, tapeH: tp, port, inner });
  });

  /* S.chatThread({tablet: T, items: [{kind: "system" | "user" | "assistant" | "tool" | "image", text, thumb, bars, label,
     side, w, x, y, gap, size, hidden}], size: 44, margin: 40, gap: 22, maxW, top, hidden}) → {items: [handles], bottom}
     — a chat laid on a S.tablet's screen, top to bottom (each item `gap` under the one before, or at its own local x / y):
       system    — the grey field: an ink label tab (`label`, default 系統提示, Bold 40) over a grey box with the text
                   (Bold 44, wrapped), as wide as the glass less the margins. H.tab(text, f, {face: "mono"}) clicks a
                   second paper tab on beside the label (S01 b15's `system prompt`).
       user      — a paper bubble at the right (assistant: at the left), text Bold 44 wrapped to maxW (0.66 × the glass);
       assistant   thumb: {src, id, w: 220, label} (or a src) puts a photo print (S.print, its taped label) at the top
                   inside the bubble (H.thumb is the print; H.thumbBox() its world box); bars: n draws n grey placeholder
                   lines instead of (or after) text (示意 chats).
       tool      — a tool chip: paper, 3 px ink, a pale-teal band at its left, text 40 px (ASCII in JetBrains Mono, the
                   rest in Noto Bold), at the left.
       image     — a print alone (thumb), at the right unless side: "left".
     Every item is a handle (in / out / show / hide; world box) with amber(f) / plain(f) (an amber edge round it, one at a
     time is the caller's rule), .kind .w .h .lx .ly (screen px). Items are visible from frame 0 unless hidden (per item
     or for the thread). An item that runs past the glass warns. */
  D.def("chatThread", function (S, o) {
    o = o || {};
    const T = o.tablet;
    if (!T || !T.screen) { warn("chatThread: needs {tablet: S.tablet(…)}"); return { items: [] }; }
    const sz0 = o.size || 44, M = o.margin != null ? o.margin : 40, gap0 = o.gap != null ? o.gap : 22;
    const maxW = o.maxW || Math.round(T.sw * 0.66), pad = 24;
    let cy = o.top != null ? o.top : M;
    const items = (o.items || []).map((it, i) => {
      const kind = it.kind || "user", sz = it.size || (kind === "tool" ? 40 : sz0), lh = Math.round(sz * 1.3);
      if (sz < 40) warn(`chatThread: item ${i + 1} at ${sz} px (under 40)`);
      let el, w, h, side = it.side || (kind === "user" || kind === "image" ? "right" : "left"), thumbP = null, thumbAt = null;
      const printOf = (th, parent) => {
        const spec = typeof th === "string" ? { src: th } : th;
        const P = D.print(S, { src: spec.src, id: spec.id, w: spec.w || 220, label: spec.label == null ? true : spec.label, parent, x: 0, y: 0, z: 3 });
        const tl = P.tape ? Math.min(0, P.tape.box.x) : 0, tt = P.tape ? Math.min(0, P.tape.box.y) : 0;
        const tr = Math.max(P.w, P.tape ? P.tape.box.x + P.tape.w : 0);
        return { P, ox: -tl, oy: -tt, w: tr - tl, h: P.h - tt };
      };
      if (kind === "system") {
        const label = it.label || "系統提示", lw = Math.round(D.tw(label, 40, "bold") + 40), lH = 60;
        w = it.w || T.sw - 2 * M;
        const lines = D.wrap(it.text || "", sz, "bold", w - 2 * pad - 6);
        const bh = lines.length * lh - (lh - sz) + 2 * pad + 6;
        h = lH + bh;
        el = D.mk("div", "dk-abs", T.screen, { width: w, height: h, zIndex: 4 });
        D.mk("div", "dk-abs dk-bold", el, { left: 0, top: 0, width: lw, height: lH, background: C.ink, color: C.paper, fontSize: 40, lineHeight: lH + "px", textAlign: "center", borderRadius: "8px 8px 0 0", whiteSpace: "nowrap", zIndex: 2 }, D.esc(label));
        const box = D.mk("div", "dk-abs", el, { left: 0, top: lH, width: w, height: bh, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: "0 10px 10px 10px", boxShadow: SH(6, 7), zIndex: 1 });
        lines.forEach((l, k) => D.mk("div", "dk-txt dk-bold", box, { left: pad, top: pad + k * lh - 2, fontSize: sz, zIndex: 2 }, D.esc(l)));
        side = "left";
        el._tabX = lw + 10;
      } else if (kind === "tool") {
        const tw = mixW(it.text || "", sz), band = 14;
        w = it.w || Math.round(tw + band + 3 + 2 * 18 + 6);
        h = Math.round(sz * 1.6);
        if (w > T.sw - 2 * M) warn(`chatThread: the tool chip "${String(it.text).slice(0, 20)}…" (${w} px) is wider than the glass`);
        el = D.mk("div", "dk-abs", T.screen, { width: w, height: h, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "12px", boxShadow: SH(5, 6), zIndex: 4 });
        D.mk("i", "dk-abs", el, { left: 0, top: 0, width: band, height: h - 6, background: C.teal, borderRight: `3px solid ${C.ink}`, borderRadius: "9px 0 0 9px" });
        mixEl(el, it.text || "", sz, band + 3 + 18, Math.round((h - 6 - sz) / 2) - 1);
      } else if (kind === "image") {
        el = D.mk("div", "dk-abs", T.screen, { zIndex: 4 });
        const tb = printOf(it.thumb, el);
        w = tb.w; h = tb.h; el.style.width = D.px(w); el.style.height = D.px(h);
        tb.P.el.style.left = D.px(tb.ox); tb.P.el.style.top = D.px(tb.oy);
        thumbP = tb.P; thumbAt = { x: tb.ox, y: tb.oy };
      } else {
        const right = side === "right", inner = (it.w || maxW) - 2 * pad - 6;
        const lines = it.text ? D.wrap(it.text, sz, "bold", inner) : [];
        const textW = lines.length ? Math.max(...lines.map((l) => D.tw(l, sz, "bold"))) : 0;
        const nb = it.bars || 0, barW = nb ? (it.w ? inner : Math.round(maxW * 0.8)) : 0;
        el = D.mk("div", "dk-bubble" + (right ? "" : " left"), T.screen, { zIndex: 4 });
        let tb = null;
        if (it.thumb) tb = printOf(it.thumb, el);
        const cw = Math.max(textW, barW, tb ? tb.w : 0);
        w = it.w || Math.round(cw + 2 * pad + 6);
        let ty = pad;
        if (tb) { tb.P.el.style.left = D.px(pad + tb.ox); tb.P.el.style.top = D.px(pad + tb.oy); thumbP = tb.P; thumbAt = { x: pad + tb.ox, y: pad + tb.oy }; ty += tb.h + (lines.length || nb ? 20 : 0); }
        lines.forEach((l, k) => D.mk("div", "dk-txt dk-bold", el, { left: pad, top: ty + k * lh - 2, fontSize: sz, zIndex: 2 }, D.esc(l)));
        if (lines.length) ty += lines.length * lh - (lh - sz) + (nb ? 22 : 0);
        const BW = [1, 0.72, 0.88, 0.6];
        for (let k = 0; k < nb; k++) D.mk("i", "dk-abs", el, { left: pad, top: ty + k * 42, width: Math.round(barW * BW[k % 4]), height: 20, background: C.grey, borderRadius: "10px", zIndex: 2 });
        if (nb) ty += (nb - 1) * 42 + 20;
        h = Math.round(ty + pad + 6);
        el.style.width = D.px(w); el.style.height = D.px(h);
      }
      const lx = it.x != null ? it.x : side === "right" ? T.sw - M - w : M, ly = it.y != null ? it.y : cy;
      el.style.left = D.px(lx); el.style.top = D.px(ly);
      if (it.y == null) cy = ly + h + (it.gap != null ? it.gap : gap0);
      if (ly + h > T.sh - 12 || lx < 0 || lx + w > T.sw) warn(`chatThread: item ${i + 1} (${kind}) runs past the glass (x ${lx}–${lx + w}, y ${ly}–${ly + h} of ${T.sw} × ${T.sh})`);
      const ed = D.mk("i", "dk-abs", el, { left: -13, top: -13, width: w + 20, height: h + 20, border: `6px solid ${C.amber}`, borderRadius: kind === "tool" ? "18px" : kind === "image" ? "10px" : "30px", zIndex: 0 });
      S.init(ed, { autoAlpha: 0 });
      const H = Object.assign(D.handle(S, el, { x: T.sx + lx, y: T.sy + ly, w, h }, { hidden: it.hidden != null ? it.hidden : o.hidden }), { kind, w, h, lx, ly, thumb: thumbP, edgeEl: ed });
      H.amber = (f) => { S.set(ed, f - 3, { autoAlpha: 1, scale: 1.04, transformOrigin: "50% 50%" }); S.to(ed, f - 3, f, { scale: 1 }, "power2.out"); return H; };
      H.plain = (f) => { S.set(ed, f, { autoAlpha: 0 }); return H; };
      if (thumbP) H.thumbBox = () => ({ x: T.sx + lx + thumbAt.x, y: T.sy + ly + thumbAt.y, w: thumbP.w, h: thumbP.h });
      if (kind === "system") {
        let tx = el._tabX;
        H.tab = (text, f, oo) => {
          oo = oo || {};
          const face = oo.face || "mono", tw = Math.round(D.tw(text, 40, face) + 40);
          const t = D.mk("div", "dk-abs dk-" + face, el, { left: tx, top: 0, width: tw, height: 60, background: C.paper, border: `3px solid ${C.ink}`, borderBottom: "none", borderRadius: "8px 8px 0 0", fontSize: 40, lineHeight: "57px", textAlign: "center", whiteSpace: "nowrap", zIndex: 2 }, D.esc(text));
          if (tx + tw > w) warn(`chatThread: the tab "${text}" runs past the field`);
          const TB = D.handle(S, t, { x: T.sx + lx + tx, y: T.sy + ly, w: tw, h: 60 }, { hidden: true });
          S.set(t, f - 4, { autoAlpha: 1, y: 24 }); S.to(t, f - 4, f, { y: 0 }, "power3.out");
          tx += tw + 10;
          return TB;
        };
      }
      return H;
    });
    return { items, tablet: T, bottom: cy };
  });

  // ================================================================== 7. Added later: the rule card, the
  // stage table, a row of tallies (nothing above changes). Mono text in these parts is set with ligatures off.
  const noLig = (el) => { el.style.fontVariantLigatures = "none"; el.style.fontFeatureSettings = '"liga" 0, "calt" 0'; return el; };
  // a progressive wipe over several text lines: reveal up to a character index of the joined text, complete on f
  const progressive = (S, L, f, upTo, dur, joined) => {
    // L: [{el, text, w, size, face, done: px}]; upTo: text the reveal ends with (default: everything)
    let target = { li: L.length - 1, px: L[L.length - 1].w };
    if (upTo != null) {
      const k = joined.indexOf(upTo);
      if (k < 0) { warn(`"${upTo}" is not in the text`); return; }
      let end = k + upTo.length, acc = 0;
      for (let i = 0; i < L.length; i++) {
        if (end <= acc + L[i].text.length) { target = { li: i, px: D.tw(L[i].text.slice(0, end - acc), L[i].size, L[i].face) }; break; }
        acc += L[i].text.length;
      }
    }
    const IN = (l, v) => `inset(-30% ${v >= l.w - 0.5 ? -12 : Math.round(l.w - v)}px -30% -2%)`;
    const todo = [];
    for (let i = 0; i <= target.li; i++) {
      const v = i < target.li ? L[i].w : target.px;
      if (v > L[i].done + 0.5) todo.push({ l: L[i], v });
    }
    if (!todo.length) return;
    const tot = todo.reduce((a, t) => a + (t.v - t.l.done), 0);
    let fa = f - dur;
    todo.forEach((t, k) => {
      const fb = k === todo.length - 1 ? f : Math.round(fa + (dur * (t.v - t.l.done)) / tot);
      if (f <= 0) S.init(t.l.el, { autoAlpha: 1, clipPath: IN(t.l, t.v) });
      else {
        if (t.l.done <= 0) S.set(t.l.el, fa, { autoAlpha: 1, clipPath: IN(t.l, 0) });
        S.to(t.l.el, fa, Math.max(fa + 2, fb), { clipPath: IN(t.l, t.v) }, "none");
      }
      t.l.done = t.v; fa = fb;
    });
  };

  /* S.ruleCard({tag: "【不變】", lines: ["…", "…"], falsifier: "什麼會推翻它：…" | ["line 1", "line 2"], x, y, w, cx,
     size: 56, pitch, fSize: 40, gap: 14, falsifierAt: "left" | "center", parent, hidden, z: 30}) → H — the rule card
     as a later film published it (C's S06 card, F's rule cards): a task-kind S.slip (paper, 3 px ink, shadow 8/10) with the
     rule in Noto Black (`size`, pitch 1.25 ×, padding 40), its tag on an ink chip (Black 44,
     70 tall) straddling the top edge 24 px from the left (40 px above y), and under it, `gap` px below the card, the
     falsifier on a paper tape (Bold `fSize`, one line per entry, pitch 1.25 ×, 26 px side padding). Width: `w`, or the
     widest line + 86. Lines show with the card unless lineIn is called for them; the tape is off until falsify.
       lineIn(k, f, {upTo, dur: 8}) — rule line k prints left → right, complete on f (upTo: only up to that text; the
         next lineIn(k, …) prints on from there).
       falsify(f, {upTo, dur: 8}) — the first call slaps the tape on (from oversize, 5 frames, complete on f) with the
         text up to `upTo` (default all) already on it; each later call prints on to its `upTo` (across lines), complete
         on f. tap(f) — the tag chip beats once (12 %) with a hard settle. mark(word, f, kind) — S.slip's mark on the
         rule lines (kind "amber": the highlighter). lineBox(k) — a rule line's world box.
     Parts: .card (the slip), .tagH (the chip), .tapeEl, .w, .h (card), .fullH (card + gap + tape). The handle is the
     card with its tape: in(f, "oversize") by default, out(…) takes both. */
  D.def("ruleCard", function (S, o) {
    o = o || {};
    const sz = o.size || 56, pitch = o.pitch || Math.round(sz * 1.25), fs = o.fSize || 40, gap = o.gap != null ? o.gap : 14;
    if (sz < 40 || fs < 40) warn(`ruleCard: text under 40 px (rule ${sz}, falsifier ${fs})`);
    const lines = (o.lines || []).map(String), F = o.falsifier == null ? [] : Array.isArray(o.falsifier) ? o.falsifier.map(String) : [String(o.falsifier)];
    if (!D.slip) { warn("ruleCard needs desk-slip.js (G.add_script(\"assets/desk/desk-slip.js\"))"); return null; }
    const padY = 40, padX = 40;
    const lw = lines.map((t) => D.tw(t, sz, "black"));
    const tagW = o.tag ? Math.round(D.tw(o.tag, 44, "black") + 44 * 1.1) : 0;
    const W = Math.round(o.w || (lines.length ? Math.max(...lw) + 2 * padX + 6 : 600));
    const cardW = Math.round(Math.max(W, tagW + 72));
    const cardH = Math.round(6 + 2 * padY + (Math.max(1, lines.length) - 1) * pitch + sz);
    const fw = F.map((t) => D.tw(t, fs, "bold")), fp = Math.round(fs * 1.25), tW = F.length ? Math.round(Math.max(...fw) + fs * 1.3) : 0;
    const tH = F.length ? Math.round(2 * Math.round(fs * 0.275) + fs + (F.length - 1) * fp) : 0;
    const x = o.cx != null ? Math.round(o.cx - cardW / 2) : o.x || 0, y = o.y || 0;
    const fx = o.falsifierAt === "center" ? Math.round((cardW - tW) / 2) : 0;
    const fullH = cardH + (F.length ? gap + tH : 0);
    lines.forEach((t, k) => { if (lw[k] + 2 * padX + 6 > cardW + 0.5) warn(`ruleCard: "${t}" (${Math.round(lw[k])} px) is wider than the card (${cardW - 2 * padX - 6} px inside)`); });
    if (inWorld(S, o) && (x < 40 || x + Math.max(cardW, fx + tW) > 1880 || y + fullH > 900 || y - 40 < 0)) warn(`ruleCard: x ${x}–${x + Math.max(cardW, fx + tW)}, y ${y - 40} to ${y + fullH}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: Math.max(cardW, fx + tW), height: fullH, zIndex: o.z || 30 });
    const K = D.slip(S, { kind: "task", lines: lines.map((t) => ({ text: t, face: "black", size: sz })), size: sz, pitch, pad: [padY, padX], w: cardW, x: 0, y: 0, parent: g, z: 2 });
    if (K.h !== cardH) warn(`ruleCard: card height ${K.h} ≠ ${cardH}`);
    // the first line stands 6 px lower than the slip puts it (46 from the top, 34 at the foot): clear of the tag chip
    K.lines.forEach((l) => { l.top += 6; l.el.style.top = D.px(l.top); });
    const tagH = o.tag ? D.chip(S, { text: o.tag, size: 44, face: "black", kind: "ink", parent: K.el, x: 24, y: -40, z: 6 }) : null;
    let tapeEl = null;
    const FL = [];
    if (F.length) {
      tapeEl = D.mk("div", "dk-tape dk-bold", g, { left: fx, top: cardH + gap, width: tW, height: tH, display: "block", zIndex: 3 });
      F.forEach((t, k) => {
        const el = D.mk("div", "dk-txt dk-bold", tapeEl, { left: Math.round(fs * 0.65), top: Math.round(fs * 0.275) + k * fp, fontSize: fs, zIndex: 2 }, D.esc(t));
        S.init(el, { autoAlpha: 0 });
        FL.push({ el, text: t, w: fw[k], size: fs, face: "bold", done: 0 });
      });
      S.init(tapeEl, { autoAlpha: 0, transformOrigin: "50% 50%" });
    }
    const H = Object.assign(H0(S, g, x, y, Math.max(cardW, fx + tW), fullH, o), { card: K, tagH, tapeEl, w: cardW, h: cardH, fullH, tapeW: tW, tapeH: tH });
    H.in = ((orig) => (f, how, oo) => orig(f, how || "oversize", oo))(H.in);
    // rule lines: hidden only once lineIn is called for them
    const RL = K.lines.map((l) => ({ el: l.el, text: l.text, w: l.w, size: sz, face: "black", done: -1 }));
    H.lineIn = (k, f, oo) => {
      oo = oo || {};
      const L = RL[k];
      if (!L) { warn(`ruleCard: no line ${k}`); return H; }
      if (L.done < 0) { S.init(L.el, { autoAlpha: 0 }); L.done = 0; }
      progressive(S, [L], f, oo.upTo, oo.dur || 8, L.text);
      return H;
    };
    let slapped = false;
    H.falsify = (f, oo) => {
      oo = oo || {};
      if (!FL.length) { warn("ruleCard: no falsifier"); return H; }
      const joined = FL.map((l) => l.text).join("");
      if (!slapped) {
        // the text it arrives with is on it as it lands (no wipe): set from frame 0 inside the tape, which is off until f − 5
        progressive(S, FL, 0, oo.upTo, 1, joined);
        if (f > 0) { S.set(tapeEl, f - 5, { autoAlpha: 1, scale: 1.1 }); S.to(tapeEl, f - 5, f - 1, { scale: 0.99 }, "power2.in"); S.to(tapeEl, f - 1, f, { scale: 1 }, "power2.out"); }
        else S.init(tapeEl, { autoAlpha: 1 });
        slapped = true;
      } else progressive(S, FL, f, oo.upTo, oo.dur || 8, joined);
      return H;
    };
    H.tap = (f) => { if (tagH) { S.to(tagH.el, f - 3, f, { scale: 1.12 }, "power2.out"); S.to(tagH.el, f, f + 3, { scale: 1 }, "power3.out"); } return H; };
    H.mark = (word, f, kind, oo) => K.mark(word, f, kind, oo);
    H.lineBox = (k) => { const l = K.lines[k]; return l && { x: x + 3 + padX, y: y + 3 + l.top, w: l.w, h: sz }; };
    return H;
  });

  /* S.stageTable({heads: ["①預訓練", "②後訓練：學對話", "③後訓練：練推理"], rows: [{label, sub}], x: 50, y: 130,
     labelW: 720, colW: 360, rowH: 140, rowGap: 10, headSize: 40, labelSize: 44, subSize: 40, size: 40, linePitch: 46,
     parent, hidden, z: 20}) → T — the training strip as a table (a later film S13–S14): the heads (Bold 40, paper on the mat,
     centred over their columns, a paper rule under them) start at (x + labelW + 20, y); the label column (x, labelW
     wide) holds each row's label card; rows start 80 px under y, `rowH` tall, rowH + rowGap apart. Every cell starts as
     a dashed hollow box (colW − 12 wide). Row label cards (label Bold 44 over sub Bold 40) are off until rowIn.
       rowIn(r, f) — row r's label card prints (paper wipe, then its words), complete on f (f ≤ 0: there from frame 0).
       cell(r, c, lines, f, {lines: n}) — the cell turns paper and prints its lines (Bold 40, pitch 46 — 44 for three lines in a
         140 row —, 14 px in, centred for all
         of `lines`; a line {text, color: "mute"} is pencil grey); n: only the first n print now, cellNext prints more.
         "—" alone: a grey dash (no step). cellNext(r, c, f, {lines: n}) — the next line(s) print, complete on f.
       blink(f0, step = 3, {cells}) — every hollow cell blinks once (off 3 frames), row by row, one every `step` frames
         (cells filled by a cell() call made before blink() are skipped).
       cellBox(r, c) · colBox(c) (heads to the last row) · rowBox(r) · headBox(c): world boxes. */
  D.def("stageTable", function (S, o) {
    o = o || {};
    const heads = o.heads || [], rows = o.rows || [], x = o.x != null ? o.x : 50, y = o.y != null ? o.y : 130;
    const lw = o.labelW || 720, cw = o.colW || 360, rh = o.rowH || 140, rg = o.rowGap != null ? o.rowGap : 10;
    const hs = o.headSize || 40, ls = o.labelSize || 44, ss = o.subSize || 40, cs = o.size || 40, lp = o.linePitch || 46;
    if (Math.min(hs, ls, ss, cs) < 40) warn("stageTable: text under 40 px");
    // a later film: lineLabels (a narrow grey column naming each cell line once per row), lineTypes (the cells' lines' own
    // size and face), cellPad (cell text inset; 14 as before)
    const LLs = o.lineLabels || null, llw = LLs ? (o.lineLabelW || 140) : 0, cpad = o.cellPad != null ? o.cellPad : 14;
    const LT = o.lineTypes ? o.lineTypes.map((t) => Object.assign({ size: cs, face: "bold" }, t)) : null;
    const cx0 = lw + 20 + llw, r0 = 80, nC = heads.length, W = cx0 + nC * cw, Hh = r0 + rows.length * (rh + rg) - rg;
    if (inWorld(S, o) && (x < 40 || x + W > 1880 || y + Hh > 900)) warn(`stageTable: x ${x}–${x + W}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 20 });
    noLig(g);
    const headEls = heads.map((t, c) => {
      const tw = D.tw(t, hs, "bold");
      if (tw > cw - 12) warn(`stageTable: the head "${t}" (${Math.round(tw)} px) is wider than its column`);
      return D.mk("div", "dk-txt dk-bold", g, { left: Math.round(cx0 + c * cw + (cw - tw) / 2), top: 0, fontSize: hs, color: C.paper, zIndex: 2 }, D.esc(t));
    });
    D.mk("i", "dk-abs", g, { left: cx0 + 6, top: hs + 18, width: nC * cw - 12, height: 3, background: C.paper, borderRadius: "2px" });
    const rowY = (r) => r0 + r * (rh + rg), cellX = (c) => cx0 + c * cw + 6, CW = cw - 12;
    // typed lines : each line its own size; the gap after a line is a quarter of its size; the block centred
    const typedTops = (L) => {
      const blk = L.reduce((a, l, k) => a + l.size + (k < L.length - 1 ? Math.round(0.25 * l.size) : 0), 0);
      let t = Math.round((rh - 6 - blk) / 2);
      return L.map((l) => { const v = t; t += l.size + Math.round(0.25 * l.size); return v; });
    };
    const llEls = rows.map((rw, r) => {
      if (!LLs) return [];
      const L = LT || LLs.map(() => ({ size: cs, face: "bold" })), tops = typedTops(L.slice(0, LLs.length));
      return LLs.map((t, k) => {
        const tw = D.tw(t, 40, "bold");
        if (tw > llw - 16) warn(`stageTable: the line label "${t}" (${Math.round(tw)} px) is wider than its column (${llw - 16} px)`);
        const el = D.mk("div", "dk-txt dk-bold", g, { left: Math.round(cx0 - 12 - tw), top: rowY(r) + 3 + tops[k] + Math.round(((L[k] || {}).size - 40) / 2), fontSize: 40, color: C.grey, zIndex: 2 }, D.esc(t));
        S.init(el, { autoAlpha: 0 });
        return el;
      });
    });
    // label cards
    const R = rows.map((rw, r) => {
      const e = D.mk("div", "dk-paper", g, { left: 0, top: rowY(r), width: lw, height: rh, zIndex: 3 });
      const has2 = rw.sub != null && rw.sub !== "", blk = has2 ? ls + 14 + ss : ls, t0 = Math.round((rh - 6 - blk) / 2);
      const els = [D.mk("div", "dk-txt dk-bold", e, { left: 24, top: t0, fontSize: ls, zIndex: 2 }, D.esc(rw.label || ""))];
      if (has2) els.push(D.mk("div", "dk-txt dk-bold", e, { left: 24, top: t0 + ls + 14, fontSize: ss, zIndex: 2 }, D.esc(rw.sub)));
      [[rw.label, ls], [rw.sub, ss]].forEach(([t, s]) => { if (t && D.tw(t, s, "bold") > lw - 54) warn(`stageTable: "${t}" (${Math.round(D.tw(t, s, "bold"))} px) is wider than the label card (${lw - 54} px inside at labelW ${lw})`); });
      S.init(e, { autoAlpha: 0 });
      return { e, els, t0, has2, rw };
    });
    // cells: a dashed hollow box and, laid over it, the paper card that replaces it
    const cells = rows.map((rw, r) => heads.map((h, c) => {
      const hollow = D.mk("div", "dk-paper hollow", g, { left: cellX(c), top: rowY(r), width: CW, height: rh, zIndex: 2 });
      return { hollow, paper: null, lines: [], next: 0, r, c };
    }));
    const T = Object.assign(H0(S, g, x, y, W, Hh, o), { w: W, h: Hh, heads: headEls, labels: R, cells });
    const wipeIn = (S2, el, f0, f1) => { S2.set(el, f0, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% -2%)" }); S2.to(el, f0, f1, { clipPath: "inset(-20% -4% -20% -2%)" }, "none"); S2.set(el, f1, { clipPath: "none" }); };
    T.rowIn = (r, f) => {
      const L = R[r];
      if (!L) { warn(`stageTable: no row ${r}`); return T; }
      if (f <= 0) { S.init(L.e, { autoAlpha: 1 }); llEls[r].forEach((el) => S.init(el, { autoAlpha: 1 })); return T; }
      L.els.forEach((el) => S.init(el, { autoAlpha: 0 }));
      wipeIn(S, L.e, f - 12, f - 6);
      L.els.forEach((el, k) => wipeIn(S, el, f - 6 + k * 2, f - 2 + k * 2 > f ? f : f - 2 + k * 2));
      llEls[r].forEach((el, k) => wipeIn(S, el, f - 5 + k, f));
      return T;
    };
    const mixLine = (parent, t, left, top, color) => {
      const el = D.mk("div", "dk-txt dk-bold", parent, { left, top, fontSize: cs, color: color || C.ink, zIndex: 2 }, D.esc(t));
      return el;
    };
    T.cell = (r, c, lines, f, oo) => {
      oo = oo || {};
      const K = cells[r] && cells[r][c];
      if (!K) { warn(`stageTable: no cell ${r}, ${c}`); return T; }
      if (K.paper) { warn(`stageTable: cell ${r}, ${c} is filled already (cellNext prints more)`); return T; }
      const L = (Array.isArray(lines) ? lines : [lines]).map((l) => (typeof l === "string" ? { text: l } : l));
      const e = D.mk("div", "dk-paper", g, { left: cellX(c), top: rowY(r), width: CW, height: rh, zIndex: 3 });
      K.paper = e;
      const dash = L.length === 1 && L[0].text === "—";
      if (LT && !dash) L.forEach((l, k) => { if (LT[k]) { if (l.size == null) l.size = LT[k].size; if (l.face == null) l.face = LT[k].face; } });
      if (!dash && L.some((l) => l.size != null || l.face != null)) {
        // typed lines : {text, size, face: "bold" | "mono" | "black", color: "mute"}; pitch from the sizes
        L.forEach((l) => { l.size = l.size || cs; l.face = l.face || "bold"; if (l.size < 40) warn(`stageTable: "${l.text}" under 40 px`); });
        const tops = typedTops(L);
        if (tops[0] < 6 || tops[L.length - 1] + L[L.length - 1].size > rh - 12) warn(`stageTable: ${L.length} lines (${L.map((l) => l.size).join(" + ")} px) do not fit a ${rh}-px row`);
        if (LLs && LT && L.some((l, k) => LT[k] && (LT[k].size !== l.size))) warn(`stageTable: cell ${r}, ${c}'s line sizes differ from lineTypes, so its lines are not level with the line labels`);
        K.typed = L.map((l, k) => ({ size: l.size, face: l.face, top: tops[k], w: D.tw(l.text, l.size, l.face) }));
        K.lines = L.map((l, k) => {
          const tw = K.typed[k].w;
          if (tw > CW - 6 - 2 * cpad) warn(`stageTable: "${l.text}" (${Math.round(tw)} px at ${l.size}) is wider than a cell (${CW - 6 - 2 * cpad} px)`);
          return D.mk("div", "dk-txt dk-" + l.face, e, { left: cpad, top: tops[k], fontSize: l.size, color: l.color === "mute" ? C.mute : C.ink, zIndex: 2 }, D.esc(l.text));
        });
      } else {
      // pitch 46 (linePitch), closer when the lines would not fit the row with 3 px to spare (three lines in 140: 44)
      const pit = L.length > 1 ? Math.min(lp, Math.floor((rh - 6 - 6 - cs) / (L.length - 1))) : lp;
      const blk = (L.length - 1) * pit + cs, t0 = Math.round((rh - 6 - blk) / 2);
      K.lines = L.map((l, k) => {
        const tw = D.tw(l.text, cs, "bold");
        if (tw > CW - 6 - 28) warn(`stageTable: "${l.text}" (${Math.round(tw)} px) is wider than a cell (${CW - 34} px)`);
        return mixLine(e, l.text, dash ? Math.round((CW - 6 - tw) / 2) : cpad, t0 + k * pit, dash || l.color === "mute" ? C.mute : C.ink);
      });
      if (pit < cs + 3) warn(`stageTable: ${L.length} lines do not fit a ${rh}-px row`);
      K.typed = K.lines.map((el, k) => ({ size: cs, face: "bold", top: t0 + k * pit, w: D.tw(L[k].text, cs, "bold") }));
      }
      const n = oo.lines != null ? oo.lines : L.length;
      K.next = n;
      if (f <= 0) { S.init(K.hollow, { autoAlpha: 0 }); K.lines.slice(n).forEach((el) => S.init(el, { autoAlpha: 0 })); return T; }
      S.init(e, { autoAlpha: 0 });
      K.lines.forEach((el) => S.init(el, { autoAlpha: 0 }));
      S.set(K.hollow, f - 10, { autoAlpha: 0 });
      wipeIn(S, e, f - 10, f - 5);
      K.lines.slice(0, n).forEach((el, k) => wipeIn(S, el, Math.min(f - 5 + 2 * k, f - 2), f));
      return T;
    };
    T.cellNext = (r, c, f, oo) => {
      const K = cells[r] && cells[r][c];
      if (!K || !K.paper) { warn(`stageTable: cell ${r}, ${c} is not filled`); return T; }
      const n = (oo && oo.lines) || 1;
      K.lines.slice(K.next, K.next + n).forEach((el, k) => wipeIn(S, el, Math.min(f - 6 + 2 * k, f - 2), f));
      K.next += n;
      return T;
    };
    T.blink = (f0, step, oo) => {
      let k = 0;
      cells.forEach((row) => row.forEach((K) => {
        if (K.paper || (oo && oo.cells && !oo.cells.some(([a, b]) => a === K.r && b === K.c))) return;   // filled cells do not blink
        const fb = f0 + k * (step || 3);
        S.set(K.hollow, fb, { opacity: 0 }); S.set(K.hollow, fb + 3, { opacity: 1 });
        k++;
      }));
      return T;
    };
    T.cellBox = (r, c) => ({ x: x + cellX(c), y: y + rowY(r), w: CW, h: rh });
    T.colBox = (c) => ({ x: x + cellX(c), y, w: CW, h: Hh });
    T.rowBox = (r) => ({ x, y: y + rowY(r), w: W, h: rh });
    T.headBox = (c) => ({ x: x + cx0 + c * cw, y, w: cw, h: hs });
    // ---- Added later (S08's 2 × 2 table): line boxes, ghosts, rings, dimming
    const cellK = (r, c, what) => { const K = cells[r] && cells[r][c]; if (!K) warn(`stageTable: ${what}: no cell ${r}, ${c}`); return K; };
    /** lineBox(r, c, k) — the world box of cell (r, c)'s line k (for arrow ends and underlines); null before cell() */
    T.lineBox = (r, c, k) => {
      const K = cellK(r, c, "lineBox");
      if (!K || !K.typed || !K.typed[k]) return null;
      const t = K.typed[k];
      return { x: x + cellX(c) + 3 + cpad, y: y + rowY(r) + 3 + t.top, w: Math.round(t.w), h: t.size };
    };
    /** ghost(r, c, k, text, f, {gap: 24}) — grey Bold 40 (mute) printed just past line k's end in that cell, level
        with it (8 frames, complete on f); it dims with its cell. Warns if it leaves the cell. Returns the element. */
    T.ghost = (r, c, k, text, f, oo) => {
      oo = oo || {};
      const K = cellK(r, c, "ghost");
      if (!K || !K.paper || !K.typed || !K.typed[k]) { warn(`stageTable: ghost: cell ${r}, ${c} has no line ${k}`); return null; }
      const t = K.typed[k], gx = Math.round(cpad + t.w + (oo.gap != null ? oo.gap : 24)), tw = D.tw(text, 40, "bold");
      if (gx + tw > CW - 6 - 8) warn(`stageTable: the ghost "${text}" (to ${Math.round(gx + tw)} px) leaves cell ${r}, ${c} (${CW - 6 - 8} px inside)`);
      const el = D.mk("div", "dk-txt dk-bold", K.paper, { left: gx, top: t.top + Math.round((t.size - 40) / 2), fontSize: 40, color: C.mute, zIndex: 2 }, D.esc(text));
      (K.ghosts = K.ghosts || []).push(el);
      (K.ghostGeo = K.ghostGeo || []).push({ x: gx, top: t.top + Math.round((t.size - 40) / 2), w: tw, text });
      if (f <= 0) return el;
      S.init(el, { autoAlpha: 0 });
      wipeIn(S, el, f - 8, f);
      return el;
    };
    /** ring(r, c, f, {color: "ink" | "red", w: 8, pad: 10, dur: 10}) — a rounded outline pad px outside the cell, drawn
        round in dur frames, complete on f; it dims with its cell. Returns its box element. */
    T.ring = (r, c, f, oo) => {
      oo = oo || {};
      const K = cellK(r, c, "ring");
      if (!K) return null;
      const col = oo.color || "ink", pad = oo.pad != null ? oo.pad : 10, sw = oo.w || 8, box = { x: cellX(c), y: rowY(r), w: CW, h: rh };
      // an ink ring lies on the mat round the cell: drawn over a paper band 4 px wider each side so it reads there
      if (col === "ink") (K.rings = K.rings || []).push(ring(S, g, box, C.paper, f, { pad: pad - 4, w: sw + 8, dur: oo.dur || 10, z: 6 }));
      const el = ring(S, g, box, RING[col] || col, f, { pad, w: sw, dur: oo.dur || 10, z: 7 });
      (K.rings = K.rings || []).push(el);
      return el;
    };
    const dimEls = (list) => {
      const out = [];
      (list || cells.flat().map((K) => [K.r, K.c])).forEach(([r, c]) => { const K = cellK(r, c, "dim"); if (K) out.push(K.paper || K.hollow, ...(K.rings || [])); });
      return out;
    };
    /** dim(cells, f, {to: 0.45, dur: 6}) / undim(cells, f, {dur: 6}) — cells [[r, c], …] (null: all) step back to 45 %
        and return, complete on f (with their ghosts and rings) */
    T.dim = (list, f, oo) => { oo = oo || {}; const els = dimEls(list), n = oo.dur || 6, v = oo.to != null ? oo.to : 0.45; if (f <= 0) S.init(els, { opacity: v }); else S.to(els, f - n, f, { opacity: v }, "power1.inOut"); return T; };
    T.undim = (list, f, oo) => { const n = (oo && oo.dur) || 6; S.to(dimEls(list), f - n, f, { opacity: 1 }, "power1.inOut"); return T; };
    /** underline(kind, idx, f, {word, nth}) — a 5 px underline drawn in 4 frames, complete on f, under: "line" [r, c, k]
        (a cell line), "ghost" [r, c, i] (cell (r, c)'s i-th ghost), "label" r (the row label; {sub: true} its sub
        line), "head" c (a column head: paper on the mat); word: only that part. Returns the element. */
    T.underline = (kind, idx, f, oo) => {
      oo = oo || {};
      let parent, text, size, face, x0, top, color = C.ink;
      if (kind === "line" || kind === "ghost") {
        const [r, c, k] = idx, K = cellK(r, c, "underline");
        const q = K && (kind === "line" ? K.typed && K.typed[k] && Object.assign({ x: cpad, text: K.lines[k].textContent }, K.typed[k]) : K.ghostGeo && K.ghostGeo[k] && Object.assign({ size: 40, face: "bold" }, K.ghostGeo[k]));
        if (!q || !K.paper) { warn(`stageTable: underline: no ${kind} ${idx}`); return null; }
        parent = K.paper; text = q.text; size = q.size; face = q.face; x0 = q.x; top = q.top;
      } else if (kind === "label") {
        const Lr = R[idx];
        if (!Lr) { warn(`stageTable: underline: no row ${idx}`); return null; }
        const sub = !!oo.sub && Lr.has2;
        parent = Lr.e; text = sub ? Lr.rw.sub : Lr.rw.label || ""; size = sub ? ss : ls; face = "bold"; x0 = 24; top = Lr.t0 + (sub ? ls + 14 : 0);
      } else if (kind === "head") {
        const tx = heads[idx];
        if (tx == null) { warn(`stageTable: underline: no head ${idx}`); return null; }
        parent = g; text = tx; size = hs; face = "bold"; x0 = Math.round(cx0 + idx * cw + (cw - D.tw(tx, hs, "bold")) / 2); top = 0; color = C.paper;
      } else { warn(`stageTable: underline: kind "${kind}"`); return null; }
      // a later film: {color: "amber" | "pencil" | "teal" | "ink" | "paper" | "red" or a CSS colour} and {gap} (px between the text's
      // em box and the rule, 6 as before: a second line in a 112 row needs gap 2 to clear the cell's bottom edge); without them as before
      const ugap = oo.gap != null ? oo.gap : 6;
      if (oo.color) color = { amber: C.amber, pencil: C.mute, mute: C.mute, teal: C.stampTeal, ink: C.ink, paper: C.paper, red: C.red }[oo.color] || oo.color;
      let a = 0, wd = text;
      if (oo.word != null) {
        let i = -1;
        for (let n = 0; n <= (oo.nth || 0); n++) { i = text.indexOf(oo.word, i + 1); if (i < 0) break; }
        if (i < 0) { warn(`stageTable: underline: "${oo.word}" is not in "${text}"`); return null; }
        a = i; wd = oo.word;
      }
      const ux = Math.round(x0 + D.tw(text.slice(0, a), size, face)), uw = Math.round(D.tw(wd, size, face));
      const u = D.mk("i", "dk-abs", parent, { left: ux, top: top + size + ugap, width: uw, height: 5, background: color, borderRadius: "2px", zIndex: 4 });
      if (f > 0) { S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(u, f - 4, { autoAlpha: 1 }); S.to(u, f - 4, f, { scaleX: 1 }, "power2.out"); }
      if ((oo.color || oo.gap != null) && (kind === "line" || kind === "ghost") && parent.offsetHeight && top + size + ugap + 5 > parent.clientHeight - 2) warn(`stageTable: underline under ${kind} ${idx} reaches the cell's bottom edge (pass {gap: 2})`);
      return u;
    };
    /** labelBox(r), headTextBox(c) — world boxes of a row label's text and a head's text (pulses, arrows) */
    T.labelBox = (r) => { const Lr = R[r]; return Lr && { x: x + 3 + 24, y: y + rowY(r) + 3 + Lr.t0, w: Math.round(D.tw(Lr.rw.label || "", ls, "bold")), h: ls }; };
    T.headTextBox = (c) => { const tw = D.tw(heads[c] || "", hs, "bold"); return { x: x + Math.round(cx0 + c * cw + (cw - tw) / 2), y, w: Math.round(tw), h: hs }; };
    /** tap(kind, idx, f, {k: 1.1}) — one beat (3 + 5 frames), peaking on f: "line" [r, c, k], "label" r (the label
        card), "head" c, "ghost" [r, c, i] */
    T.tap = (kind, idx, f, oo) => {
      let el = null;
      if (kind === "line" || kind === "ghost") { const K = cellK(idx[0], idx[1], "tap"); el = K && (kind === "line" ? K.lines[idx[2]] : (K.ghosts || [])[idx[2]]); }
      else if (kind === "label") el = R[idx] && R[idx].e;
      else if (kind === "head") el = headEls[idx];
      if (!el) { warn(`stageTable: tap: no ${kind} ${idx}`); return T; }
      S.to(el, f - 3, f, { scale: (oo && oo.k) || 1.1 }, "power2.out"); S.to(el, f, f + 5, { scale: 1 }, "power2.inOut");
      return T;
    };
    // ---- Added later: a coloured edge on a cell or on a whole row
    /** edge(r, c | "row", color, f, {until, w: 5}) — a w-px edge ("amber" | "teal" | "red" | "ink", or a CSS colour) laid
        over the paper's own 3 px ink edge of cell (r, c), or with "row" of the row's label card and every cell of the
        row (each its own edge: an outline round the whole row would lie on the mat between them). Set down from 1.04×
        over 4 frames, complete on f (f ≤ 0: there from frame 0); a cell's edge dims with its cell. until: gone on that
        frame (to move an edge, end the old one on the frame the new one starts: until = f_new − 4). Returns the
        elements. */
    T.edge = (r, c, color, f, oo) => {
      oo = oo || {};
      const col = RING[color] || color, sw = oo.w || 5;
      if (!R[r]) { warn(`stageTable: edge: no row ${r}`); return []; }
      const list = c === "row" ? [[null, { x: 0, y: rowY(r), w: lw, h: rh }]].concat(heads.map((h0, k) => [k, { x: cellX(k), y: rowY(r), w: CW, h: rh }]))
        : cellK(r, c, "edge") ? [[c, { x: cellX(c), y: rowY(r), w: CW, h: rh }]] : [];
      const els = list.map(([k, b]) => {
        const el = D.mk("i", "dk-abs", g, { left: b.x, top: b.y, width: b.w, height: b.h, border: `${sw}px solid ${col}`, borderRadius: "8px", boxSizing: "border-box", zIndex: 6 });
        if (k != null) { const K = cells[r][k]; (K.rings = K.rings || []).push(el); }
        return el;
      });
      if (!els.length) return els;
      if (!(f > 0)) S.init(els, { autoAlpha: 1 });
      else { S.init(els, { autoAlpha: 0, transformOrigin: "50% 50%" }); S.set(els, f - 4, { autoAlpha: 1, scale: 1.04 }); S.to(els, f - 4, f, { scale: 1 }, "power3.out"); }
      if (oo.until != null) S.set(els, oo.until, { autoAlpha: 0 });
      return els;
    };
    T.lineLabels = llEls;
    return T;
  });

  /* S.tallyRow({items: [{label: "第一輪", pass, total}], xs: [x, …] | x, gap: 20, y, size: 48, tapes: [{text, over: [i0,
     i1], y}], tapeSize: 40, dim, parent, hidden, z: 24}) → H — tallies side by side as S.tally (no tag chip; each about
     426 × 72 at size 48 with a `第一輪` label), at the given xs or packed from x; optional header tapes (Black 40),
     each centred over items i0…i1, its bottom 6 px above the tallies (or at its own y). dim: [indices] (or true) dims
     those from frame 0. dim(f, [i]) / undim(f, [i]) (4 frames; no index: all) — a dimmed tally is 45 % opacity, not a
     reading state: brighten it before its figure is read. .tallies (S.tally handles: count, run), .tapes. */
  D.def("tallyRow", function (S, o) {
    o = o || {};
    const sz = o.size || 48, y = o.y || 0, parent = S.parent(o), z = o.z || 24;
    let px = o.x || 0;
    const tallies = (o.items || []).map((it, i) => {
      const tx = o.xs ? o.xs[i] : px;
      const TY = D.tally(S, Object.assign({ size: sz, parent, z }, it, { x: tx, y, tag: it.tag || null, hidden: o.hidden }));
      noLig(TY.el);
      px = tx + TY.w + (o.gap != null ? o.gap : 20);
      return TY;
    });
    tallies.forEach((t, i) => {
      if (i && t.box.x < tallies[i - 1].box.x + tallies[i - 1].w + 8) warn(`tallyRow: tally ${i + 1} overlaps the one before`);
      if (inWorld(S, o) && (t.box.x < 40 || t.box.x + t.w > 1880 || y + t.h > 900)) warn(`tallyRow: tally ${i + 1} (x ${t.box.x}–${t.box.x + t.w}) leaves the 40 px margin`);
    });
    const ts = o.tapeSize || 40;
    const tapes = (o.tapes || []).map((tp) => {
      const [a, b] = tp.over || [0, tallies.length - 1], x0 = tallies[a].box.x, x1 = tallies[b].box.x + tallies[b].w;
      const tw = Math.round(D.tw(tp.text, ts, "black") + ts * 1.3), th = Math.round(ts * 1.55);
      return D.tape(S, { text: tp.text, size: ts, x: Math.round((x0 + x1 - tw) / 2), y: tp.y != null ? tp.y : y - th - 6, parent, z, hidden: o.hidden });
    });
    const all = [...tallies, ...tapes];
    const H = { tallies, tapes, el: all.map((h) => h.el), box: { x: Math.min(...all.map((h) => h.box.x)), y: Math.min(...all.map((h) => h.box.y)), w: 0, h: 0 } };
    const pick = (idx) => (idx == null ? tallies : idx.map((i) => tallies[i]));
    H.dim = (f, idx) => { pick(idx).forEach((t) => (f <= 0 ? S.init(t.el, { opacity: 0.45 }) : S.to(t.el, f - 4, f, { opacity: 0.45 }, "none"))); return H; };
    H.undim = (f, idx) => { pick(idx).forEach((t) => S.to(t.el, f - 4, f, { opacity: 1 }, "none")); return H; };
    H.in = (f, how) => { all.forEach((h) => h.in(f, how || "drop")); return H; };
    H.out = (f, how, oo) => { S.groupOut(all, f, how || "bottom", oo); return H; };   // a later film: "lift" works (S.groupOut), oo passed on
    if (o.dim) H.dim(0, o.dim === true ? null : o.dim);
    return H;
  });

  // ================================================================== 8. Added later
  // the fork's handle methods, the same on S.fork and S.barFork (R.fork on a rail returns its own, with the same names)
  const forkBox = (bs) => {
    const x0 = Math.min(...bs.map((q) => q.x)), y0 = Math.min(...bs.map((q) => q.y));
    return { x: x0, y: y0, w: Math.max(...bs.map((q) => q.x + q.w)) - x0, h: Math.max(...bs.map((q) => q.y + q.h)) - y0 };
  };
  /* "print" on a part drawn inside a 1 × 1 px wrapper (S.fork, S.barFork): the handle's own print wipe clips the
     wrapper's box, so nothing showed (a later film, LEFTOVERS). This one wipes over the part's box (parent px, 24 px of air
     for shadows), left → right, complete on f; out(f, "print") wipes it away the same way. Every other kind is the
     handle's own. No published call used "print" on these parts (it drew nothing). */
  const printBox = (S, H, wrap, bx) => {
    const pad = 24, L = bx.x - pad, T = bx.y - pad, R = bx.x + bx.w + pad, B = bx.y + bx.h + pad;
    const clip = (l, r) => `inset(${T}px ${Math.round((1 - r) * 100) / 100}px ${1 - B}px ${Math.round(l * 100) / 100}px)`;
    const hin = H.in, hout = H.out;
    H.in = (f, how, oo) => {
      if (how !== "print") return hin(f, how, oo);
      const n = (oo && oo.dur) || 8;
      hin(f - n, "cut");
      S.set(wrap, f - n, { clipPath: clip(L, L) });
      S.to(wrap, f - n, f, { clipPath: clip(L, R) }, "none");
      S.set(wrap, f, { clipPath: "none" });
      return H;
    };
    H.out = (f, how, oo) => {
      if (how !== "print") return hout(f, how, oo);
      const n = (oo && oo.dur) || 6;
      S.set(wrap, f - n, { clipPath: clip(L, R) });
      S.to(wrap, f - n, f, { clipPath: clip(R, R) }, "none");
      hout(f, "cut");
      S.set(wrap, f, { clipPath: "none" });
      return H;
    };
    return H;
  };
  const shakeEl = (S, el, t, amp, times) => {
    const k = [];
    for (let i = 0; i < (times || 2); i++) k.push({ f: t + 4 * i + 2, x: amp || 4, ease: "power2.out" }, { f: t + 4 * i + 4, x: 0, ease: "power2.inOut" });
    S.keys(el, t, k);
  };

  /* S.fork({x, y, size: 40, face: "black", stem: ["店", "長"], branches: [{dy | y, pieces, tile}], len, parent, hidden,
     z: 22}) — a small rail that forks, drawn whole from frame 0 (on a card: parent the card; x, y = the rail bar's
     top-left in the parent's px): S.rail with the stem's pieces and no slot, then R.fork after its last piece. The rail,
     the joints and the branches are the rail fork's own (D.forkLinks), so a card's fork matches the rail's. Default
     places: branches centred on the stem, one slip and bar apart (size 40: dy −52 and +52). Returns a handle (in/out
     move the whole fork) with branches, tap(b, k, f) (b "stem"), tapBranch(b, f), run(f0, step), shake(f, {amp: 4,
     times: 2}), branchBox(b), forkBox() (parent px), .rail, .w, .h. */
  D.def("fork", function (S, o) {
    o = o || {};
    const wrap = D.mk("div", "dk-abs", S.parent(o), { left: 0, top: 0, width: 1, height: 1, zIndex: o.z || 22 });
    const R = D.rail(S, { x: o.x || 0, y: o.y || 0, size: o.size || 40, face: o.face, pieces: o.stem || [], slot: false, blink: false, parent: wrap });
    const F = R.fork((o.stem || []).length - 1, o.branches || [], 0, { len: o.len });
    const b = F.box();
    if (inWorld(S, o) && (b.x < 40 || b.x + b.w > 1880 || b.y + b.h > 900)) warn(`fork: x ${Math.round(b.x)}–${Math.round(b.x + b.w)}, y to ${Math.round(b.y + b.h)}: keep 40 px from the sides and above y 900`);
    const H = Object.assign(H0(S, wrap, b.x, b.y, b.w, b.h, o), { rail: R, branches: F.branches, w: b.w, h: b.h });
    H.tap = (bi, k, f) => { F.tap(bi, k, f); return H; };
    H.tapBranch = (bi, f) => { F.tapBranch(bi, f); return H; };
    H.run = (f0, st) => { F.run(f0, st); return H; };
    H.shake = (f, oo) => { F.shake(f, oo); return H; };
    H.branchBox = F.branchBox;
    H.forkBox = F.box;
    return printBox(S, H, wrap, b);
  });

  /* S.barFork({x, y, h: 56, stem: [220], branches: [{dy | y, bars: [180, 120, 200], tag}], len, gap: 14, forked: false,
     parent, hidden, z: 24}) — an answer slip of grey bars (no words) that forks after its stem: paper strips
     (3 px ink, radius 6, h tall) holding grey bars (round(0.36·h) tall, gap apart, 18 px in from the ends), the stem
     at (x, y), each branch strip `len` px further right (default max(60, 0.9 × the widest dy)) at its own y (dy:
     relative to the stem's top), joined by the fork's paper joints (D.forkLinks); a branch's `tag` (paper, Bold 40, 56
     tall) sits 16 px past its strip's right end. The stem is there with the handle; the branches arrive with
     fork(f, {dur: 8}) (joints draw, strips wipe on, complete on f; tags snap on 4 frames later, 6 apart) — forked:
     true has them from frame 0. Methods: fork, tag(b, text, f), hollowBar(b, i, f) (bar i of branch b turns into a
     dashed outline), tap(b, i, f) (b "stem"), tapBranch(b, f), run(f0, step), shake(f), branchBox(b), stemBox(),
     forkBox() (parent px); .branches [{el, bars, tag}], .stem. */
  D.def("barFork", function (S, o) {
    o = o || {};
    const h = o.h || 56, bh = Math.round(h * 0.36), padX = 18, gapB = o.gap || 14, x = o.x || 0, y = o.y || 0;
    const wrap = D.mk("div", "dk-abs", S.parent(o), { left: 0, top: 0, width: 1, height: 1, zIndex: o.z || 24 });
    const strip = (sx, sy, bars) => {
      const W = Math.round(padX * 2 + bars.reduce((a, v) => a + v, 0) + gapB * Math.max(0, bars.length - 1) + 6);
      const el = D.mk("div", "dk-paper", wrap, { left: sx, top: sy, width: W, height: h, borderRadius: "6px", boxShadow: SH(5, 6), zIndex: 3 });
      let cx = padX;
      const bs = bars.map((bw) => { const b = D.mk("i", "dk-abs", el, { left: cx, top: Math.round((h - 6 - bh) / 2), width: bw, height: bh, background: C.grey, borderRadius: D.px(bh / 2), zIndex: 2 }); cx += bw + gapB; return b; });
      return { el, bars: bs, x: sx, y: sy, w: W, h };
    };
    const ST = strip(x, y, o.stem || [Math.round(h * 3)]);
    const brs = o.branches || [];
    const dys = brs.map((b, i) => (b.dy != null ? b.dy : b.y != null ? b.y - y : (i - (brs.length - 1) / 2) * (h + 44)));
    const L = o.len != null ? o.len : Math.max(60, Math.round(0.9 * Math.max(...dys.map(Math.abs))));
    const xB = ST.x + ST.w + L;
    const links = D.forkLinks(wrap, { from: [ST.x + ST.w, y + h / 2], to: dys.map((dy) => [xB, y + dy + h / 2]), w: h, look: "paper", z: 4, zShadow: 1 });
    const tagEl = (B, text) => {
      const tw = Math.round(D.tw(text, 40, "bold") + 32 + 6);
      const el = D.mk("div", "dk-abs dk-bold", wrap, Object.assign({ left: B.x + B.w + 16, top: Math.round(B.y + (h - 56) / 2), width: tw, height: 56, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(3, 4), fontSize: 40, zIndex: 5 }, flex), D.esc(text));
      return { el, x: B.x + B.w + 16, w: tw };
    };
    const out = brs.map((b, i) => { const B = strip(xB, y + dys[i], b.bars || [Math.round(h * 3)]); B.tag = b.tag ? tagEl(B, b.tag) : null; return B; });
    const all = [ST, ...out];
    const boxOf = (B) => ({ x: B.x, y: B.y, w: B.w + (B.tag ? 16 + B.tag.w : 0), h: B.h });
    const fb = forkBox(all.map(boxOf).concat([{ x: links.x, y: links.y, w: links.w, h: links.h }]));
    if (inWorld(S, o) && (fb.x < 40 || fb.x + fb.w > 1880 || fb.y + fb.h > 900)) warn(`barFork: x ${fb.x}–${fb.x + fb.w}, y to ${fb.y + fb.h}: keep 40 px from the sides and above y 900`);
    const later = [links.box, links.shadow, ...out.map((B) => B.el), ...out.filter((B) => B.tag).map((B) => B.tag.el)];
    if (!o.forked) later.forEach((el) => S.init(el, { autoAlpha: 0 }));
    const H = Object.assign(H0(S, wrap, fb.x, fb.y, fb.w, fb.h, o), { stem: ST, branches: out, w: fb.w, h: fb.h });
    H.fork = (f, oo) => {
      const n = (oo && oo.dur) || 8;
      [links.box, links.shadow].forEach((el) => { S.set(el, f - n + 2, { autoAlpha: 1, clipPath: "inset(-10% 100% -10% 0%)" }); S.to(el, f - n + 2, f - 2, { clipPath: "inset(-10% 0% -10% 0%)" }, "power2.inOut"); });
      out.forEach((B, i) => {
        S.set(B.el, f - 4, { autoAlpha: 1, clipPath: "inset(-20% 100% -40% 0%)" }); S.to(B.el, f - 4, f, { clipPath: "inset(-20% 0% -40% 0%)" }, "power2.out"); S.set(B.el, f, { clipPath: "none" });
        if (B.tag) { const ft = f + 4 + 6 * i; S.set(B.tag.el, ft - 4, { autoAlpha: 1, x: 18 }); S.to(B.tag.el, ft - 4, ft, { x: 0 }, "power3.out"); }
      });
      return H;
    };
    H.tag = (bi, text, f) => {
      const B = out[bi];
      if (!B) return null;
      const T = tagEl(B, text);
      if (f > 0) { S.init(T.el, { autoAlpha: 0 }); S.set(T.el, f - 4, { autoAlpha: 1, x: 18 }); S.to(T.el, f - 4, f, { x: 0 }, "power3.out"); }
      return T.el;
    };
    H.hollowBar = (bi, i, f) => {
      const b = bi === "stem" ? ST.bars[i] : out[bi] && out[bi].bars[i];
      if (b) S.set(b, f, { backgroundColor: "rgba(0,0,0,0)", border: `3px dashed ${C.ink}` });
      return H;
    };
    const pul = (el, t) => { if (el) { S.to(el, t - 3, t, { scale: 1.1 }, "power2.out"); S.to(el, t, t + 5, { scale: 1 }, "power2.inOut"); } };
    H.tap = (bi, i, t) => { pul(bi === "stem" ? ST.bars[i] : out[bi] && out[bi].bars[i], t); return H; };
    H.tapBranch = (bi, t) => { pul(bi === "stem" ? ST.el : out[bi] && out[bi].el, t); return H; };
    H.run = (f0, st) => { st = st == null ? 3 : st; all.reduce((acc, B) => acc.concat(B.bars), []).forEach((b, k) => pul(b, f0 + k * st)); return H; };
    H.shake = (t, oo) => { shakeEl(S, wrap, t, (oo && oo.amp) || 4, oo && oo.times); return H; };
    H.branchBox = (bi) => boxOf(out[bi]);
    H.stemBox = () => boxOf(ST);
    H.forkBox = () => Object.assign({}, fb);
    return printBox(S, H, wrap, fb);
  });

  /* S.tileRow({texts: ["20", "75", …], x, y, size: 48, pitch: 130, hidden, parent, z: 30}) — a row of number tiles
     (S.numTile, ink, mono) at a fixed pitch from x; tile i = the i-th text given (inserted tiles count on: 10, 11, …);
     a method's tile may also be named by its text ("75"; nth: the first). The row keeps an order of places:
       in(f0, {step: 3, how: "drop"}) — the tiles arrive left → right, one every `step` frames, the last on f0 + step·(n−1)
       sort(f0, f1) — the tiles re-sort in place, smallest first (equal values keep their order): each slides to its
                      new place, those going right hop half a tile + 6 up (42 px at size 48), those going left as
                      far down, so they pass clear
       insert(text, f, {at, kind: "amber", how: "drop"}) → handle — a new tile into place `at` (default: where its
                      value sorts): the tiles from there slide one place right (complete on f − 2) and it lands on f
       tap(i, f) · tapRun(f0, step = 3) · ring(i, f, {color: "ink"}) (drawn round the tile at its place then) ·
       amber(i, f) · plain(i, f) (back to ink) · out(f, how = "lift") · tile(i) (its handle) · tileBox(i) (world, at
       its present place) · .tiles · .order (tile indices by place) */
  D.def("tileRow", function (S, o) {
    o = o || {};
    const sz = o.size || 48, pitch = o.pitch || 130, x = o.x || 0, y = o.y || 0, P = S.parent(o);
    const tiles = [], order = [];
    const mkTile = (text, slot, hidden, kind) => {
      const t = D.numTileEl(P, { text, size: sz, x: x + slot * pitch, y, z: o.z || 30 });
      noLig(t.el);
      if (kind === "amber") Object.assign(t.el.style, { background: C.amber, color: C.ink });
      const T = Object.assign(D.handle(S, t.el, { x: x + slot * pitch, y, w: t.w, h: t.h }, { hidden }), { w: t.w, h: t.h, text: String(text), i: tiles.length, home: slot, slot, dx: 0 });
      if (t.w > pitch - 12) warn(`tileRow: the tile "${text}" (${t.w} px) is wider than the pitch ${pitch} − 12`);
      tiles.push(T);
      return T;
    };
    (o.texts || []).forEach((t, k) => { mkTile(t, k, o.hidden); order.push(k); });
    const val = (T) => parseFloat(String(T.text).replace(/[^0-9.\-]/g, ""));
    const pick = (i, nth) => { if (typeof i === "number") return tiles[i]; let c = nth || 0; return tiles.find((T) => T.text === String(i) && c-- === 0); };
    const end = () => x + Math.max(0, order.length - 1) * pitch + Math.max(...tiles.map((T) => T.w));
    if (inWorld(S, o) && (end() > 1880 || x < 40 || y + Math.round(sz * 1.5) > 900)) warn(`tileRow: x ${x}–${end()}, y to ${y + Math.round(sz * 1.5)}: keep 40 px from the sides and above y 900`);
    const H = Object.assign(D.handle(S, D.mk("i", "dk-abs", P, { left: x, top: y, width: 1, height: 1 }), { x, y, w: end() - x, h: Math.round(sz * 1.5) }, {}), { tiles, order });
    const moveTo = (T, slot, f0, f1, hop) => {
      const dx = (slot - T.home) * pitch;
      if (dx === T.dx) { T.slot = slot; return; }
      S.to(T.el, f0, f1, { x: dx }, "power2.inOut");
      if (hop) S.keys(T.el, f0, [{ f: Math.round((f0 + f1) / 2), y: hop, ease: "power2.out" }, { f: f1, y: 0, ease: "power2.in" }]);
      T.dx = dx; T.slot = slot;
    };
    H.in = (f0, oo) => { oo = oo || {}; const st = oo.step == null ? 3 : oo.step; order.forEach((ti, k) => tiles[ti].in(f0 + k * st, oo.how || "drop", oo.dur ? { dur: oo.dur } : undefined)); return H; };
    H.sort = (f0, f1, so) => {
      const now = order.slice(), next = now.slice().sort((a, b) => val(tiles[a]) - val(tiles[b]) || now.indexOf(a) - now.indexOf(b));
      if (so && so.lanes) {
        /* lanes : tiles whose paths cross go in different lanes (greedy piles of
           increasing targets, as many lanes as the longest decreasing run); lane k rises k × lane px (default tile
           height + 12: 84 at size 48) over f0 … f0 + 6, slides across f0 + 6 … f1 − 6 and drops back by f1; lane 0
           slides along the row. No tile ever passes over another. */
        const ln = so.lane || Math.round(Math.max(...tiles.map((T) => T.h)) + 12), piles = [];
        now.forEach((ti) => {
          const t = next.indexOf(ti);
          let k = piles.findIndex((q) => q.last < t);
          if (k < 0) { piles.push({ last: -1 }); k = piles.length - 1; }
          piles[k].last = t;
          const T = tiles[ti], dx = (t - T.home) * pitch, dy = -ln * k;
          if (dx !== T.dx) {
            if (dy) S.keys(T.el, f0, [{ f: f0 + 6, y: dy, ease: "power2.out" }, { f: f1 - 6, y: dy, ease: "none" }, { f: f1, y: 0, ease: "power2.in" }]);
            S.to(T.el, f0 + 6, f1 - 6, { x: dx }, "power2.inOut");
          }
          T.dx = dx; T.slot = t;
        });
        H.lanes = piles.length;
        if (inWorld(S, o) && y - ln * (piles.length - 1) < 40) warn(`tileRow: sort lanes rise to y ${y - ln * (piles.length - 1)} (above the 40 px margin)`);
        order.splice(0, order.length, ...next);
        return H;
      }
      next.forEach((ti, s) => { const T = tiles[ti], d = s - T.slot, hop = Math.round(T.h / 2 + 6); moveTo(T, s, f0, f1, d > 0 ? -hop : d < 0 ? hop : 0); });
      order.splice(0, order.length, ...next);
      return H;
    };
    H.insert = (text, f, oo) => {
      oo = oo || {};
      const v = parseFloat(String(text).replace(/[^0-9.\-]/g, ""));
      let at = oo.at;
      if (at == null) { at = order.findIndex((ti) => val(tiles[ti]) > v); if (at < 0) at = order.length; }
      order.slice(at).forEach((ti, k) => moveTo(tiles[ti], at + k + 1, f - 8, f - 2, 0));
      const T = mkTile(text, at, true, oo.kind == null ? "amber" : oo.kind);
      order.splice(at, 0, T.i);
      T.in(f, oo.how || "drop");
      if (end() > 1880 && inWorld(S, o)) warn(`tileRow: the row now ends at x ${end()}`);
      return T;
    };
    const tapT = (T, f) => { if (T) { S.to(T.el, f - 3, f, { scale: 1.12 }, "power2.out"); S.to(T.el, f, f + 5, { scale: 1 }, "power2.inOut"); } };
    H.tap = (i, f, oo) => { tapT(pick(i, oo && oo.nth), f); return H; };
    H.tapRun = (f0, st) => { order.forEach((ti, k) => tapT(tiles[ti], f0 + k * (st == null ? 3 : st))); return H; };
    H.tileBox = (i, oo) => { const T = pick(i, oo && oo.nth); return T && { x: x + T.slot * pitch, y, w: T.w, h: T.h }; };
    H.ring = (i, f, oo) => { oo = oo || {}; const b = H.tileBox(i, oo); return b ? ring(S, P, b, RING[oo.color] || oo.color || C.ink, f, { z: (o.z || 30) + 2 }) : null; };
    H.amber = (i, f, oo) => { const T = pick(i, oo && oo.nth); if (T) S.to(T.el, f - 2, f, { backgroundColor: C.amber, color: C.ink }, "none"); return H; };
    H.plain = (i, f, oo) => { const T = pick(i, oo && oo.nth); if (T) S.to(T.el, f - 2, f, { backgroundColor: C.ink, color: C.paper }, "none"); return H; };
    H.tile = (i, oo) => pick(i, oo && oo.nth);
    H.out = (f, how) => { tiles.forEach((T) => T.out(f, how || "lift")); return H; };
    return H;
  });

  /* S.stepDot({boxes: [{x, y, w, h}], size: 20, gap: 10, side: "above" | "below", y, parent, hidden, z: 40}) — the teal
     read dot (teal, 3 px ink edge) that steps over pieces: one place per box, centred over it (`gap` px above the box, or
     below; y: one fixed top for every place). Boxes from S.sentence's pieceBoxes(pieces) or S.slip's pieceBoxes(line,
     pieces), in the same parent's px. run(f0, f1, {from: 0, to: last, keep}) — it appears on box `from` on f0 and jumps
     box to box (whole steps, no glide) to reach `to` on f1; gone 6 frames later unless keep. at(i, f) — a jump to box i
     on f. out(f) — it goes. .places */
  D.def("stepDot", function (S, o) {
    o = o || {};
    const d = o.size || 20, gap = o.gap == null ? 10 : o.gap, B = o.boxes || [];
    const pos = B.map((b) => ({ x: Math.round(b.x + b.w / 2 - d / 2), y: o.y != null ? o.y : o.side === "below" ? Math.round(b.y + b.h + gap) : Math.round(b.y - gap - d) }));
    if (!pos.length) { warn("stepDot: no boxes"); pos.push({ x: 0, y: 0 }); }
    const el = D.mk("div", "dk-abs", S.parent(o), { left: 0, top: 0, width: d, height: d, borderRadius: "50%", background: C.teal, border: `3px solid ${C.ink}`, zIndex: o.z || 40 });
    S.init(el, { x: pos[0].x, y: pos[0].y });
    const bx = forkBox(pos.map((p) => ({ x: p.x, y: p.y, w: d, h: d })));
    const H = Object.assign(H0(S, el, bx.x, bx.y, bx.w, bx.h, { hidden: o.hidden !== false }), { places: pos, size: d });
    H.at = (i, f) => { const p = pos[i]; if (p) S.set(el, f, { x: p.x, y: p.y }); return H; };
    H.run = (f0, f1, oo) => {
      oo = oo || {};
      const a = oo.from || 0, b = oo.to == null ? pos.length - 1 : oo.to, n = Math.max(1, b - a);
      S.set(el, f0, { autoAlpha: 1, x: pos[a].x, y: pos[a].y });
      for (let k = a + 1; k <= b; k++) H.at(k, Math.round(f0 + ((f1 - f0) * (k - a)) / n));
      if (!oo.keep) S.set(el, f1 + 6, { autoAlpha: 0 });
      return H;
    };
    return H;
  });

  /* S.answerSlot({text: "＿＿", blank: "＿＿", size: 104, face: "black", x | cx, y, w, h, onPaper, parent, hidden, z: 26})
     — the hollow answer slot under a guess card: a dashed outline (4 px, no fill; paper on the mat, ink with onPaper)
     round the text (paper on the mat) with its blank. w defaults to the text + 0.8·size, h to 1.5·size. in(f, {dur: 10})
     — the dashes draw round from the top-left corner (complete on f), the text with them; cursor(f0, f1, {keep}) — the
     amber cursor blinks in the blank; fill(word, f, {dur: 8}) — the slot turns paper (ink edge, still dashed) and the
     blank's place prints `word` in ink, the rest of the text with it (complete on f); out(f, how). .w .h
     a later film: {empty: true} — the text never shows (in() draws the dashes only: a slot that fills as it arrives);
     fill(word, f, {whole: true}) — word replaces the whole text, not only the blank. */
  D.def("answerSlot", function (S, o) {
    o = o || {};
    const sz = o.size || 104, face = o.face || "black", text = String(o.text || "＿＿"), blank = o.blank || "＿＿";
    const tw = D.tw(text, sz, face), w = o.w || Math.round(tw + 0.8 * sz), h = o.h || Math.round(sz * 1.5);
    const x = o.cx != null ? Math.round(o.cx - w / 2) : o.x || 0, y = o.y || 0, line = o.onPaper ? C.ink : C.paper;
    if (inWorld(S, o) && (x < 40 || x + w > 1880 || y + h > 900)) warn(`answerSlot: x ${x}–${x + w}, y to ${y + h}: keep 40 px from the sides and above y 900`);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, borderRadius: "12px", zIndex: o.z || 26 });
    const s = D.svgBox(e, 0, 0, w, h, 2);
    const mid = S.uid("slotmask");
    const mask = D.sv("mask", { id: mid, maskUnits: "userSpaceOnUse", x: -10, y: -10, width: w + 20, height: h + 20 }, D.sv("defs", {}, s.svg));
    const mr = D.sv("rect", { x: 2, y: 2, width: w - 4, height: h - 4, rx: 12, pathLength: 1, style: "fill:none;stroke:#fff;stroke-width:10;stroke-dasharray:1 1;stroke-dashoffset:0" }, mask);
    const dsh = D.sv("rect", { x: 2, y: 2, width: w - 4, height: h - 4, rx: 12, mask: `url(#${mid})`, style: `fill:none;stroke:${line};stroke-width:4;stroke-dasharray:18 12` }, s.svg);
    const tx = Math.round((w - tw) / 2), ty = Math.round((h - sz) / 2) - 2;
    const t1 = D.mk("div", "dk-txt dk-" + face, e, { left: tx, top: ty, fontSize: sz, color: line, zIndex: 3 }, D.esc(text));
    if (o.empty) S.init(t1, { autoAlpha: 0 });   // a later film: {empty: true} — only the dashes (a slot that fills as it arrives)
    const bi = text.indexOf(blank), bx = bi < 0 ? tx : tx + D.tw(text.slice(0, bi), sz, face), bwd = bi < 0 ? tw : D.tw(blank, sz, face);
    const H = Object.assign(H0(S, e, x, y, w, h, o), { w, h });
    H.in = ((orig) => (f, how, oo) => {
      if (how && how !== "draw") return orig(f, how, oo);
      const n = (oo && oo.dur) || 10;
      orig(f - n, "cut");
      S.init(mr, { strokeDashoffset: 1 }); S.to(mr, f - n, f, { strokeDashoffset: 0 }, "power2.inOut");
      S.init(t1, { autoAlpha: 0 });
      if (!o.empty) { S.set(t1, f - n + 2, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% 0%)" }); S.to(t1, f - n + 2, f, { clipPath: "inset(-20% 0% -20% 0%)" }, "none"); }
      return H;
    })(H.in);
    H.cursor = (f0, f1, oo) => {
      oo = oo || {};
      const cw = Math.max(10, Math.round(sz * 0.13));
      const cu = D.mk("i", "dk-cursor", e, { left: Math.round(bx + bwd / 2 - cw / 2), top: ty + Math.round(sz * 0.08), width: cw, height: Math.round(sz * 0.9), zIndex: 4 });
      S.init(cu, { autoAlpha: 0 }); S.set(cu, f0, { autoAlpha: 1 }); S.blink(cu, f0, f1, oo.period || 30);
      if (!oo.keep) S.set(cu, f1, { autoAlpha: 0 });
      H.cursorEl = cu;
      return cu;
    };
    H.fill = (word, f, oo) => {
      // a later film: {whole: true} — word replaces the whole text (not only the blank)
      const n = (oo && oo.dur) || 8, full = bi < 0 || (oo && oo.whole) ? String(word) : text.slice(0, bi) + word + text.slice(bi + blank.length);
      const w2 = D.tw(full, sz, face);
      const t2 = D.mk("div", "dk-txt dk-" + face, e, { left: Math.round((w - w2) / 2), top: ty, fontSize: sz, color: C.ink, zIndex: 3 }, D.esc(full));
      if (w2 > w - 0.3 * sz) warn(`answerSlot: "${full}" is wider than the slot`);
      // a later film: {now: true} — filled from frame 0 (a frame carried over a cut; option filled: word does this)
      if (oo && oo.now) { S.init(e, { backgroundColor: C.paper }); S.init(dsh, { stroke: C.ink }); S.init(t1, { autoAlpha: 0 }); H.filledEl = t2; return H; }
      S.init(t2, { autoAlpha: 0 });
      S.set(e, f - n, { backgroundColor: C.paper });
      S.set(dsh, f - n, { stroke: C.ink });
      S.set(t1, f - n, { autoAlpha: 0 });
      if (H.cursorEl) S.set(H.cursorEl, f - n, { autoAlpha: 0 });
      S.set(t2, f - n, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% 0%)" }); S.to(t2, f - n, f, { clipPath: "inset(-20% 0% -20% 0%)" }, "none");
      return H;
    };
    if (o.filled != null) H.fill(o.filled, 0, { now: true });   // a later film: shown filled from frame 0 (arrive by an edge, oversize or cut, not "draw")
    return H;
  });
  // ================================================================== 9. Added later
  /* S.slipStack({x, y, w: 760, tab, tabSize: 40, slips: [{lines: ["…"], edge: "ink" | "amber" | "red"}], size: 40, face:
     "bold" | "mixed", pitch, gap: 8, parent, hidden, z: 24}) → H — two (or more) paper slips stacked `gap` px apart under
     a tab (S.tape, Black tabSize) on the stack's top edge (24 px in; the first slip's top 52 px under y, the tab's
     bottom 10 px over the slip's edge and clear of its text). A slip: paper, 3 px edge (5 px amber or red with `edge`),
     radius 4, flat shadow 5/6, Bold `size` lines (face "mixed": ASCII in JetBrains Mono, ligatures off) 22 px in;
     one line at 40 is 72 tall, each further line adds round(1.3 × size). (x, y) = the stack's top-left (the tab's top).
       swap(f0, f1, {i: 0, j: 1, aside: 42}) — slips i and j trade places across [f0, f1] (14 frames in S08): the lower
         one is lifted (z over the other, shadow 9/11), steps `aside` px left (f0 … f0 + 4), rises to the upper place
         (f0 + 2 … f1 − 2, power2.inOut) and steps back on f1; the upper one slides down under it (f0 … f1); both
         carry allow-occlusion (the pass covers the other slip for a few frames). Later
         calls use the new order. edge(i, kind, f) — slip i's edge changes on f. tap(i, f). slipBox(i) — slip i's world
         box at its place now. .slips [{el, h, lines}], .order (slip indices top → bottom), .tabH, .w, .h. */
  D.def("slipStack", function (S, o) {
    o = o || {};
    const x = o.x || 0, y = o.y || 0, w = o.w || 760, sz = o.size || 40, gap = o.gap != null ? o.gap : 8, P = S.parent(o);
    const pitch = o.pitch || Math.round(sz * 1.3), padX = 22, top0 = o.tab ? 52 : 0;
    if (sz < 40) warn("slipStack: text under 40 px");
    const EDGE = { ink: [3, C.ink], amber: [5, C.amber], red: [5, C.red] };
    const g = D.mk("div", "dk-abs", P, { left: x, top: y, width: w, height: 10, zIndex: o.z || 24 });
    noLig(g);
    const hOf = (n) => Math.round(32 + sz + (n - 1) * pitch);
    const slips = (o.slips || []).map((sp, i) => {
      const lines = (sp.lines || []).map(String), h = hOf(Math.max(1, lines.length));
      const [bw, bc] = EDGE[sp.edge || "ink"] || EDGE.ink;
      const el = D.mk("div", "dk-abs", g, { left: 0, top: 0, width: w, height: h, background: C.paper, border: `${bw}px solid ${bc}`, borderRadius: "4px", boxShadow: SH(5, 6), boxSizing: "border-box", zIndex: 2 + i });
      lines.forEach((t, k) => {
        const lt = Math.round((h - sz - (lines.length - 1) * pitch) / 2) - bw + k * pitch;
        const tw = o.face === "mixed" ? mixW(t, sz) : D.tw(t, sz, "bold");
        if (tw > w - 2 * padX - 6) warn(`slipStack: "${t.slice(0, 20)}…" (${Math.round(tw)} px) is wider than the slip (${w - 2 * padX - 6} px inside)`);
        if (o.face === "mixed") { const m = mixEl(el, t, sz, padX - bw, lt); m.style.zIndex = 2; }
        else D.mk("div", "dk-txt dk-bold", el, { left: padX - bw, top: lt, fontSize: sz, whiteSpace: "pre", zIndex: 2 }, D.esc(t));
      });
      return { el, h, lines, i, bw, edge: sp.edge || "ink", dy: 0 };
    });
    const order = slips.map((q, i) => i);
    const placeY = (k) => top0 + order.slice(0, k).reduce((a, i) => a + slips[i].h + gap, 0);
    const home = slips.map((q, i) => placeY(i));
    slips.forEach((q, i) => { q.el.style.top = home[i] + "px"; });
    const Hh = placeY(order.length) - (order.length ? gap : 0);
    g.style.height = Hh + "px";
    const tabH = o.tab ? D.tape(S, { text: o.tab, size: o.tabSize || 40, face: "black", x: 24, y: 0, parent: g, z: 20 }) : null;
    if (tabH && 24 + tabH.w > w - 20) warn(`slipStack: the tab "${o.tab}" is wider than the stack`);
    if (inWorld(S, o) && (x < 40 || x + w > 1880 || y + Hh > 900)) warn(`slipStack: x ${x}–${x + w}, y to ${y + Hh}: keep 40 px from the sides and above y 900`);
    const H = Object.assign(H0(S, g, x, y, w, Hh, o), { w, h: Hh, slips, order, tabH });
    H.swap = (f0, f1, oo) => {
      oo = oo || {};
      const ki = order.indexOf(oo.i != null ? oo.i : order[0]), kj = order.indexOf(oo.j != null ? oo.j : order[1]);
      if (ki < 0 || kj < 0 || ki === kj) { warn("slipStack: swap needs two slips of the stack"); return H; }
      const up = slips[order[Math.max(ki, kj)]], dn = slips[order[Math.min(ki, kj)]];
      const a = Math.min(ki, kj), b = Math.max(ki, kj);
      [order[a], order[b]] = [order[b], order[a]];
      const ny = (q) => placeY(order.indexOf(q.i)) - home[q.i];
      const aside = oo.aside != null ? oo.aside : 42, mid = Math.round((f0 + f1) / 2);
      // the two slips must cross: the lifted one covers the other for a few frames (deliberate, like B.swapRows)
      [up.el, dn.el].forEach((e) => { D.allow(e, "allow-occlusion"); e.querySelectorAll("*").forEach((c) => D.allow(c, "allow-occlusion")); });
      S.set(up.el, f0, { zIndex: 12 });
      S.keys(up.el, f0, [{ f: f0 + 4, x: -aside, boxShadow: SH(9, 11), ease: "power2.out" }, { f: f1 - 3, x: -aside, ease: "none" }, { f: f1, x: 0, boxShadow: SH(5, 6), ease: "power2.in" }]);
      S.to(up.el, f0 + 2, f1 - 2, { y: ny(up) }, "power2.inOut");
      S.to(dn.el, f0, f1, { y: ny(dn) }, "power2.inOut");
      S.set(up.el, f1, { zIndex: 2 + up.i });
      up.dy = ny(up); dn.dy = ny(dn);
      void mid;
      return H;
    };
    H.edge = (i, kind, f) => { const q = slips[i], e = EDGE[kind] || EDGE.ink; if (q) S.set(q.el, f, { borderColor: e[1] }); return H; };
    H.tap = (i, f) => { const q = slips[i]; if (q) { S.to(q.el, f - 3, f, { scale: 1.04 }, "power2.out"); S.to(q.el, f, f + 5, { scale: 1 }, "power2.inOut"); } return H; };
    H.slipBox = (i) => { const q = slips[i]; return q && { x, y: y + home[i] + q.dy, w, h: q.h }; };
    return H;
  });

  /* S.ringTimer({cx, cy, r: 87, band: 40, plate: true, full: false, parent, hud, hidden, z: 30}) → H — the guess card's
     ring timer as a part of its own, for a guess row or a slot with no card: a tint band 40 wide at r 87, inked round
     clockwise from the top, its ink outline at r + band / 2 + 3 (110), on a small paper disc (r 124, 3 px ink, flat
     shadow 6/7) unless plate: false (on a card: parent it there). 248 px across with its disc (228 without). Hidden
     until in(f, "oversize") when hidden: true.
       run(f0, f1) — the band inks round in exactly f1 − f0 frames (90 = 3.0 s), linear, as the card's ring(f0, f1)
       full(f) — full from f (f ≤ 0: from frame 0; S12's opening frame); empty(f) — back to empty on f
       .ringEl (the drawing), .fillEl (the inked circle), .w, .h */
  D.def("ringTimer", function (S, o) {
    o = o || {};
    const r = o.r || 87, band = o.band || 40, ro = r + band / 2 + 3, plate = o.plate !== false, R = plate ? ro + 14 : ro + 4;
    const cx = o.cx != null ? o.cx : 0, cy = o.cy != null ? o.cy : 0, x = cx - R, y = cy - R, d = 2 * R;
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: d, height: d, zIndex: o.z || 30 });
    if (plate) D.mk("div", "dk-abs", g, { left: 0, top: 0, width: d, height: d, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "50%", boxShadow: SH(6, 7), boxSizing: "border-box", zIndex: 1 });
    const sb = D.svgBox(g, 0, 0, d, d, 2);
    D.sv("circle", { cx: R, cy: R, r, style: `fill:none;stroke:${C.tint};stroke-width:${band}` }, sb.svg);
    const fill = D.sv("circle", { cx: R, cy: R, r, pathLength: 1, transform: `rotate(-90 ${R} ${R})`, style: `fill:none;stroke:${C.ink};stroke-width:${band};stroke-dasharray:1 1;stroke-dashoffset:${o.full ? 0 : 1}` }, sb.svg);
    D.sv("circle", { cx: R, cy: R, r: ro, style: `fill:none;stroke:${C.ink};stroke-width:4` }, sb.svg);
    if (inWorld(S, o) && !o.hud && (x < 40 || x + d > 1880 || y + d > 900 || y < 0)) warn(`ringTimer: x ${x}–${x + d}, y ${y}–${y + d}: keep 40 px from the sides and above y 900`);
    const H = Object.assign(H0(S, g, x, y, d, d, o), { w: d, h: d, ringEl: sb.box, fillEl: fill });
    H.in = ((orig) => (f, how, oo) => orig(f, how || "oversize", oo))(H.in);
    H.run = (f0, f1) => { S.to(fill, f0, f1, { strokeDashoffset: 0 }, "none"); return H; };
    H.full = (f) => { if (f <= 0) S.init(fill, { strokeDashoffset: 0 }); else S.set(fill, f, { strokeDashoffset: 0 }); return H; };
    H.empty = (f) => { S.set(fill, f, { strokeDashoffset: 1 }); return H; };
    return H;
  });

  // ================================================================== 10. Added later: a sheet of rows
  /* S.listSheet({x, y, w: 1600, h: 750, heading, headSize: 56, headFace: "black", headX, headY, sub, subSize: 40, subX,
     subY, rows, size: 44, face: "bold", rowX, rowY, pitch, bullet: "・", slots, rowSlots, chipH, printed: false, parent,
     hud, hidden, z: 10}) → LS — a sheet (S.sheet: paper, 3 px ink, shadow 8/10) carrying a heading (Black 56), an
     optional sub line (Bold 40) and rows of text at a fixed pitch, every place given in world px as a storyboard gives
     it (parent px with `parent`). The 說法 sheet of a later film (S01, S06), and the timeline (S04) and recall (S14) sheets.
     - rows: strings or {text, text2, x, cells, bullet: false}. A row's text starting with `bullet` (default "・") sets
       the bullet apart (bullet(k, …) can turn it into a square); `text2` is a second line under the text (pitch px
       lower, same x). cells: [{text, as: "text" | "chip" | "tape", x | gap: 20, size, face, kind, tone, edge, h}] after
       the text: at a fixed column x, or `gap` px after the cell before it (the first after the text's first line);
       text cells (size: the row's, face: the row's; "mono" sets ligatures off) sit centred on the line; chips (S.chip,
       Black 40) and tapes (S.tape, Bold 40) are `chipH` tall (default min(pitch − 8, 64): 50 at a pitch of 58, 48 at 56,
       52 at 60), centred on the line, and keep their handles' methods (flip, underline, light, pulse).
     - Rows are hidden until rowIn unless printed: true (or a list of row indices). rowSlots: true | {x0, x1, h} draws a
       dashed ink slot round each row's place (default from 14 px left of its first item to 24 px inside the sheet's right
       edge, pitch − 6 tall, a line more per extra line) that goes as the row prints; slots: {x0, x1, h} a dashed ink slot
       right of every row (h default pitch − 6), drawn from the first frame, that fillSlot fills with a grey tab.
     Methods (frames are complete-on frames; call them in time order):
       rowIn(k, f, {dur: 8, amber}) — row k prints left → right (its row slot goes as it starts); amber: true lights it
         on the same frames. rowsIn(list, f0, step = 6, {dur, amber}) — list[i] complete on f0 + i·step.
       amber(k, f, {dur: 4}) — the amber band behind row k's text (bullet, lines, text cells; not its chips) wipes on;
         the band lit before shrinks away just ahead (f − dur − 3 … f − dur). amber(null, f) clears it.
       mark(k | "head" | "sub", word, f, {line: 0, kind: "ink" | "amber", until, nth}) — a 5 px ink underline under the
         word (6 px under the text), or the amber highlighter behind it, in 4 frames. Returns the element.
       subIn(f, {upTo, dur: 8}) — the sub prints (to and including `upTo`; the next call prints on); hidden until the
         first call, if there is one.
       slot(k) → {el, box} — row k's right-hand slot. fillSlot(k, text, f, {dur: 8, tone: "grey"}) → tab handle — the
         dashes go and a tab (Bold 40, slot h − 2 tall, text + 40 wide, 3 px ink, radius 8, grey) prints in place from
         the slot's left; tab.underline(f, {word}) (5 px, inside the tab's foot). f ≤ 0: filled from the first frame.
       bullet(k, f, {shape: "square", color: "ink" | "teal" | "grey" | "amber", size: 20}) → handle — the row's bullet
         swaps for a square (3 px ink edge) of that colour, set down from 1.5× in 3 frames, complete on f.
       cell(k, i) → the handle of row k's cell i; cellBox(k, i), lineBox(k, line), rowBox(k), slotBox(k) (world).
     Parts: .heading, .subEl, .rows, .tabs, .w, .h. Warns: text under 40 px, a row past the sheet's right edge or into
     its slot, rows below the sheet, the sheet past the 40 px margins or y 900 (on the mat). */
  D.def("listSheet", function (S, o) {
    o = o || {};
    const x = o.x || 0, y = o.y || 0, w = o.w || 1600, h = o.h || 750, onMat = !o.parent && !o.hud;
    const sz = o.size || 44, face = o.face || "bold", pitch = o.pitch || Math.round(sz * 1.32);
    const rowX = o.rowX != null ? o.rowX : x + 40, rowY = o.rowY != null ? o.rowY : y + 90;
    const chipH = o.chipH || Math.min(pitch - 8, 64), bul = o.bullet === false ? null : o.bullet || "・";
    if (sz < 40) warn(`listSheet: rows at ${sz} px (under 40)`);
    if (onMat && (x < 40 || x + w > 1880 || y + h > 900)) warn(`listSheet: x ${x}–${x + w}, y to ${y + h}: keep 40 px from the sides and above y 900`);
    const LS = D.sheet(S, { x, y, w, h, parent: o.parent, hud: o.hud, hidden: o.hidden, z: o.z || 10 });
    const e = LS.el, lx = (v) => Math.round(v - x - 3), ly = (v) => Math.round(v - y - 3);
    const txt = (t, X, Y, fs, fc, z) => { const el = D.mk("div", "dk-txt dk-" + fc, e, { left: lx(X), top: ly(Y), fontSize: fs, color: C.ink, zIndex: z || 3 }, D.esc(t)); if (fc === "mono") noLig(el); return el; };
    const dashed = (X, Y, W, Hh) => {
      const s = D.svgBox(e, lx(X), ly(Y), W, Hh, 2);
      D.sv("rect", { x: 1.5, y: 1.5, width: W - 3, height: Hh - 3, rx: 8, style: `fill:none;stroke:${C.ink};stroke-width:3;stroke-dasharray:12 9` }, s.svg);
      return s.box;
    };
    // heading and sub
    const hs = o.headSize || 56, hf = o.headFace || "black", hx = o.headX != null ? o.headX : x + 40, hy = o.headY != null ? o.headY : y + 20;
    const heading = o.heading ? txt(o.heading, hx, hy, hs, hf) : null;
    const ss = o.subSize || 40, sx = o.subX != null ? o.subX : hx, sy = o.subY != null ? o.subY : hy + hs + 14;
    const subEl = o.sub ? txt(o.sub, sx, sy, ss, "bold") : null;
    const subL = o.sub ? [{ el: subEl, text: String(o.sub), w: D.tw(o.sub, ss, "bold"), size: ss, face: "bold", done: 0 }] : null;
    // rows
    let line = 0;
    const printed = (k) => o.printed === true || (Array.isArray(o.printed) && o.printed.includes(k));
    const rows = (o.rows || []).map((r0, k) => {
      const r = typeof r0 === "string" ? { text: r0 } : r0, top = rowY + line * pitch, nl = r.text2 != null ? 2 : 1;
      line += nl;
      const R = { k, top, nl, cy: top + sz / 2, items: [], texts: [], lines: [], cells: [], band: null, bulletEl: null };
      let tx = r.x != null ? r.x : rowX, t = String(r.text == null ? "" : r.text);
      if (bul && r.bullet !== false && t.startsWith(bul)) {
        const bw = D.tw(bul, sz, face);
        R.bulletEl = txt(bul, tx, top, sz, face);
        R.bulletBox = { x: tx, y: top, w: bw, h: sz };
        R.items.push({ el: R.bulletEl, a: tx, b: tx + bw }); R.texts.push({ a: tx, b: tx + bw });
        tx += bw; t = t.slice(bul.length);
      }
      [t].concat(r.text2 != null ? [String(r.text2)] : []).forEach((s, i) => {
        const ly0 = top + i * pitch, tw = D.tw(s, sz, face), el = txt(s, tx, ly0, sz, face);
        R.lines.push({ el, text: s, x: tx, y: ly0, w: tw });
        R.items.push({ el, a: tx, b: tx + tw }); R.texts.push({ a: tx, b: tx + tw });
      });
      let cx = tx + R.lines[0].w;
      (r.cells || []).forEach((c0) => {
        const c = typeof c0 === "string" ? { text: c0 } : c0, as = c.as || "text", ct = String(c.text);
        const cs = c.size || (as === "text" ? sz : 40), cf = c.face || (as === "text" ? face : as === "chip" ? "black" : "bold");
        if (cs < 40) warn(`listSheet: row ${k + 1}: "${ct}" at ${cs} px (under 40)`);
        const X = c.x != null ? c.x : Math.round(cx + (c.gap != null ? c.gap : 20));
        let H;
        if (as === "text") {
          const cw = D.tw(ct, cs, cf), Y = Math.round(R.cy - cs / 2), el = txt(ct, X, Y, cs, cf);
          H = Object.assign(D.handle(S, el, { x: X, y: Y, w: cw, h: cs }), { w: cw, h: cs, text: ct });
          R.texts.push({ a: X, b: X + cw });
        } else {
          const ch = c.h || chipH, Y = Math.round(R.cy - ch / 2);
          H = (as === "tape" ? D.tape : D.chip)(S, { text: ct, size: cs, face: cf, h: ch, kind: c.kind, tone: c.tone, edge: c.edge, onPaper: true, parent: e, x: lx(X), y: ly(Y), z: 4 });
          H.box = { x: X, y: Y, w: H.w, h: H.h };
        }
        R.cells.push(H);
        R.items.push({ el: H.el, a: X, b: X + H.w });
        cx = X + H.w;
      });
      R.x0 = Math.min(...R.items.map((i) => i.a)); R.x1 = Math.max(...R.items.map((i) => i.b));
      const bottom = top + (nl - 1) * pitch + sz;
      if (R.x1 > x + w - 12) warn(`listSheet: row ${k + 1} runs to x ${Math.round(R.x1)}, past the sheet's right edge`);
      if (bottom > y + h - 12) warn(`listSheet: row ${k + 1} ends at y ${bottom}, below the sheet`);
      // the amber band behind the row's text (not its chips)
      const ta = Math.min(...R.texts.map((i) => i.a)), tb = Math.max(...R.texts.map((i) => i.b));
      R.band = D.mk("i", "dk-abs", e, { left: lx(ta - 8), top: ly(top - 6), width: Math.round(tb - ta + 16), height: bottom - top + 12, background: C.amber, borderRadius: "4px", zIndex: 1 });
      S.init(R.band, { autoAlpha: 0, scaleX: 0, transformOrigin: "0% 50%" });
      // a dashed slot round the row's place until it prints
      if (o.rowSlots) {
        const rs = o.rowSlots === true ? {} : o.rowSlots, sh = (rs.h || pitch - 6) + (nl - 1) * pitch;
        const sx0 = rs.x0 != null ? rs.x0 : R.x0 - 14, sx1 = rs.x1 != null ? rs.x1 : x + w - 24;
        R.rowSlot = dashed(sx0, Math.round((top + bottom) / 2 - sh / 2), Math.round(sx1 - sx0), sh);
      }
      // the right-hand slot
      if (o.slots) {
        const s = o.slots, sh = s.h || pitch - 6, sY = Math.round(R.cy - sh / 2);
        R.slotBox = { x: s.x0, y: sY, w: s.x1 - s.x0, h: sh };
        R.slotEl = dashed(s.x0, sY, s.x1 - s.x0, sh);
        if (Math.max(...R.texts.map((i) => i.b)) > s.x0 - 8) warn(`listSheet: row ${k + 1}'s text runs into its slot (x ${s.x0})`);
      }
      if (printed(k)) { if (R.rowSlot) S.init(R.rowSlot, { autoAlpha: 0 }); }
      else R.items.forEach((i) => S.init(i.el, { autoAlpha: 0 }));
      return R;
    });
    const tabs = [];
    let lit = null;
    Object.assign(LS, { heading, subEl, rows, tabs, w, h });
    // a sweep left → right over a row's items, complete on f
    const sweepRow = (R, f0, f1) => {
      const A = R.x0, B = R.x1, T = (v) => Math.round(f0 + ((f1 - f0) * (v - A)) / Math.max(1, B - A));
      R.items.forEach((it) => {
        if (f1 <= 0) { S.init(it.el, { autoAlpha: 1 }); return; }
        const s = Math.min(T(it.a), f1 - 2), en = Math.max(s + 2, T(it.b));
        S.set(it.el, s, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% -2%)" });
        S.to(it.el, s, en, { clipPath: "inset(-20% -4% -20% -2%)" }, "none");
        S.set(it.el, en, { clipPath: "none" });
      });
    };
    LS.amber = (k, f, oo) => {
      const n = (oo && oo.dur) || 4, R = k == null ? null : rows[k];
      if (lit && lit !== R) {
        const b = lit.band, f0 = k == null ? f - 3 : f - n - 3, f1 = k == null ? f : f - n;
        if (f1 <= 0) S.init(b, { autoAlpha: 0 });
        else { S.set(b, f0, { transformOrigin: "100% 50%" }); S.to(b, f0, f1, { scaleX: 0 }, "power2.in"); S.set(b, f1, { autoAlpha: 0 }); }
      }
      if (R && lit !== R) {
        if (f <= 0) S.init(R.band, { autoAlpha: 1, scaleX: 1 });
        else { S.set(R.band, f - n, { autoAlpha: 1, scaleX: 0, transformOrigin: "0% 50%" }); S.to(R.band, f - n, f, { scaleX: 1 }, "power2.out"); }
      }
      lit = R;
      return LS;
    };
    LS.rowIn = (k, f, oo) => {
      oo = oo || {};
      const R = rows[k], n = oo.dur || 8;
      if (!R) { warn(`listSheet: no row ${k + 1}`); return LS; }
      if (R.rowSlot) { if (f <= 0) S.init(R.rowSlot, { autoAlpha: 0 }); else S.set(R.rowSlot, f - n, { autoAlpha: 0 }); }
      sweepRow(R, f - n, f);
      if (oo.amber) LS.amber(k, f, { dur: n });
      return LS;
    };
    LS.rowsIn = (list, f0, step, oo) => { list.forEach((k, i) => LS.rowIn(k, f0 + i * (step || 6), oo)); return LS; };
    LS.subIn = (f, oo) => {
      oo = oo || {};
      if (!subL) { warn("listSheet: subIn: the sheet has no sub"); return LS; }
      if (!subL.started) { subL.started = true; if (f > 0) S.init(subEl, { autoAlpha: 0 }); }
      progressive(S, subL, f, oo.upTo, oo.dur || 8, String(o.sub));
      return LS;
    };
    LS.mark = (k, word, f, oo) => {
      oo = oo || {};
      let L;
      if (k === "head") L = heading && { el: heading, text: String(o.heading), x: hx, y: hy, size: hs, face: hf };
      else if (k === "sub") L = subEl && { el: subEl, text: String(o.sub), x: sx, y: sy, size: ss, face: "bold" };
      else { const R = rows[k], l = R && R.lines[oo.line || 0]; L = l && { text: l.text, x: l.x, y: l.y, size: sz, face }; }
      if (!L) { warn(`listSheet: mark: no such line (${k})`); return null; }
      let i = -1;
      for (let m = 0; m <= (oo.nth || 0); m++) i = L.text.indexOf(word, i + 1);
      if (i < 0) { warn(`listSheet: "${word}" is not in "${L.text}"`); return null; }
      const x0 = L.x + D.tw(L.text.slice(0, i), L.size, L.face), ww = D.tw(word, L.size, L.face), amb = oo.kind === "amber";
      const m = amb ? D.mk("i", "dk-abs", e, { left: lx(x0 - 4), top: ly(L.y - 6), width: Math.round(ww + 8), height: L.size + 12, background: C.amber, borderRadius: "4px", zIndex: 2 })
        : D.mk("i", "dk-abs", e, { left: lx(x0), top: ly(L.y + L.size + 6), width: Math.round(ww), height: 5, background: C.ink, borderRadius: "2px", zIndex: 4 });
      if (f <= 0) S.init(m, { autoAlpha: 1 });
      else { S.init(m, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(m, f - 4, { autoAlpha: 1 }); S.to(m, f - 4, f, { scaleX: 1 }, "power2.out"); }
      if (oo.until != null) S.set(m, oo.until, { autoAlpha: 0 });
      return m;
    };
    LS.slot = (k) => { const R = rows[k]; return R && R.slotEl ? { el: R.slotEl, box: R.slotBox } : null; };
    LS.slotBox = (k) => { const R = rows[k]; return R && R.slotBox; };
    LS.fillSlot = (k, text, f, oo) => {
      oo = oo || {};
      const R = rows[k];
      if (!R || !R.slotEl) { warn(`listSheet: fillSlot: row ${k + 1} has no slot`); return null; }
      const b = R.slotBox, th = b.h - 2, ts = 40, tw = Math.round(D.tw(text, ts, "bold") + 40), inner = th - 6, pb = Math.min(8, Math.max(0, inner - ts + 2));   // the text 1 px high: room for the underline
      if (tw > b.w - 2) warn(`listSheet: the tab "${text}" (${tw} px) is wider than its slot (${b.w})`);
      const bg = oo.tone === "paper" ? C.paper : oo.tone === "teal" ? C.teal : C.grey;
      const te = D.mk("div", "dk-abs dk-bold", e, Object.assign({ left: lx(b.x + 1), top: ly(b.y + 1), width: tw, height: th, background: bg, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(3, 4), fontSize: ts, paddingBottom: pb, zIndex: 4 }, flex), D.esc(text));
      const TB = Object.assign(D.handle(S, te, { x: b.x + 1, y: b.y + 1, w: tw, h: th }), { w: tw, h: th, text: String(text) });
      const n = oo.dur || 8;
      if (f <= 0) S.init(R.slotEl, { autoAlpha: 0 }); else S.set(R.slotEl, f - n, { autoAlpha: 0 });
      write(S, te, f, n);
      TB.underline = (fu, uo) => {
        uo = uo || {};
        const t = TB.text, i = uo.word != null ? t.indexOf(uo.word) : 0;
        if (i < 0) { warn(`listSheet: "${uo.word}" is not on the tab "${t}"`); return null; }
        const full = D.tw(t, ts, "bold"), ww = D.tw(uo.word != null ? uo.word : t, ts, "bold");
        const u = D.mk("i", "dk-abs", te, { left: Math.round((tw - 6 - full) / 2 + D.tw(t.slice(0, i), ts, "bold")), top: inner - 4, width: Math.round(ww), height: 5, background: C.ink, borderRadius: "2px", zIndex: 2 });
        if (fu <= 0) S.init(u, { autoAlpha: 1 });
        else { S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(u, fu - 4, { autoAlpha: 1 }); S.to(u, fu - 4, fu, { scaleX: 1 }, "power2.out"); }
        return u;
      };
      tabs[k] = TB;
      return TB;
    };
    LS.bullet = (k, f, oo) => {
      oo = oo || {};
      const R = rows[k];
      if (!R || !R.bulletEl) { warn(`listSheet: bullet: row ${k + 1} has no bullet`); return null; }
      if (oo.shape && oo.shape !== "square") warn(`listSheet: bullet shape "${oo.shape}": only "square" is drawn`);
      const q = oo.size || 20, bb = R.bulletBox, qx = Math.round(bb.x + bb.w / 2 - q / 2), qy = Math.round(R.cy - q / 2);
      const col = { ink: C.ink, teal: C.teal, grey: C.grey, amber: C.amber }[oo.color || "ink"] || C.ink;
      const el = D.mk("i", "dk-abs", e, { left: lx(qx), top: ly(qy), width: q, height: q, background: col, border: `3px solid ${C.ink}`, borderRadius: "2px", zIndex: 4 });
      const QH = Object.assign(D.handle(S, el, { x: qx, y: qy, w: q, h: q }), { w: q, h: q });
      if (f <= 0) S.init(R.bulletEl, { autoAlpha: 0 });
      else {
        S.init(el, { autoAlpha: 0 });
        S.set(R.bulletEl, f - 3, { autoAlpha: 0 });
        S.set(el, f - 3, { autoAlpha: 1, scale: 1.5 }); S.to(el, f - 3, f, { scale: 1 }, "power2.out");
      }
      R.square = QH;
      return QH;
    };
    LS.cell = (k, i) => rows[k] && rows[k].cells[i];
    LS.cellBox = (k, i) => { const c = LS.cell(k, i); return c && Object.assign({}, c.box); };
    LS.lineBox = (k, li) => { const l = rows[k] && rows[k].lines[li || 0]; return l && { x: l.x, y: l.y, w: l.w, h: sz }; };
    LS.rowBox = (k) => { const R = rows[k]; return R && { x: R.x0, y: R.top, w: R.x1 - R.x0, h: (R.nl - 1) * pitch + sz }; };
    return LS;
  });

  // ================================================================== Added later
  // a storyboard "Library needs" 1, 2, 4, 5 (need 3 is S.runCells' amber kind in desk-slip.js; need 6 is
  // S.ledgerStrip's named heads above). Every text is 40 px or more and warns below that; mono has ligatures off.
  const mixRuns = (el, t) => { runsOf(t).forEach((r) => D.mk("span", r.m ? "dk-mono" : "dk-bold", el, null, D.esc(r.t))); return noLig(el); };

  /* S.timeline({x: 160, y: 760, w: 1600, h: 30, t0: 0, t1: 10, labels: true | [s…] | false, unit: " s", span: [a, b],
     spanOn: false, onPaper, labelSize: 40, parent, hidden, z: 24}) → TL — a clip's seconds as a bar: paper, 3 px ink edge
     (x, y = the bar's top-left; w px for t0 … t1), thin grey second marks across it and 12 px below, mono 40 labels
     (`0 s` … `10 s`) 10 px under it (paper on the mat, ink with onPaper), and the span [a, b] in amber inside the bar.
     Everything placed by time lives in a track clipped 10 px past the bar's ends, so a slide or a zoom never runs past
     them. Methods (scene frames; a single frame is the one the move is complete on):
       draw(f, {dur: 12})          the bar wipes on left → right, each mark and label appearing as it is passed
       span(f, {dur: 6})           the span wipes on in amber (f ≤ 0 or spanOn: there from frame 0); spanPulse(f)
       spanTag(text, f, {side: "below" | "above", kind: "amber" | "paper", size: 40})   a tape centred on the span (below:
                                   under the bar, or under the labels if it would touch one; above: clear of the ticks)
       ticks({rate: 1, from: t0, n, times, skip: [t…], kind: "ink" | "guess" | "teal", short}, f, {step: 2})  → G:
                                   ticks dropping onto the bar at from + k / rate (t < t1), tick k complete on f + k·step;
                                   ink (8 px, 32 px taller than the bar), teal (pale teal, 3 px ink edge, 8 px wider and 12 px taller; short: 6 and 8), guess (pencil-grey
                                   dashed); short: 6 px, 12 px taller. G.slide(dt, f0, f1, {back: true}) · G.kind(i, kind, f)
                                   · G.catches(f, {step: 0}) (every tick inside the span turns teal; returns their indices)
                                   · G.tap(i, f) · G.out(f, how) · .times .els
       zoom(a, b, f0, f1, {y, ease: "power2.inOut"})   the bar now spans [a, b]: everything placed by time moves to its new
                                   place; what falls outside goes (labels lift off as the zoom starts); {y}: the bar's new
                                   world top
       bracket(ta, tb, label, f, {y, size: 40, face: "bold", until}) → S.bracket under the bar from ta to tb (world y: under
                                   the labels unless given), its label tape Bold 40
       xAt(t, f) world x of time t (on frame f; default after every zoom so far) · yAt(f) the bar's world top ·
       barBox(f) · labelBox(s) */
  D.def("timeline", function (S, o) {
    o = o || {};
    const x = o.x != null ? o.x : 160, y = o.y != null ? o.y : 760, w = o.w || 1600, h = o.h || 30;
    const t0 = o.t0 != null ? o.t0 : 0, t1 = o.t1 != null ? o.t1 : 10, unit = o.unit != null ? o.unit : " s";
    const onP = !!o.onPaper, line = onP ? C.ink : C.paper, markC = onP ? C.mute : C.grey, ls = o.labelSize || 40, LG = 10;
    if (ls < 40) warn(`timeline: labels at ${ls} px (40 at least)`);
    const PADX = 10, TUP = 64, TDN = 26;   // the track: 10 px past the bar's ends, 64 above (a tick's drop), 26 below
    const secs = []; for (let s = Math.ceil(t0 - 1e-9); s <= t1 + 1e-9; s++) secs.push(s);
    const labSecs = o.labels === false ? [] : Array.isArray(o.labels) ? o.labels : secs;
    const lab = (s) => String(Math.round(s * 100) / 100) + unit;
    let win = { a: t0, b: t1 };
    const wins = [], ykeys = [];
    const rx = (t, W) => ((t - W.a) / (W.b - W.a)) * w;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, zIndex: o.z || 24 });
    const bar = D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w, height: h, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: onP ? "none" : SH(5, 6), zIndex: 1 });
    const track = D.mk("div", "dk-abs", e, { left: -PADX, top: -TUP, width: w + 2 * PADX, height: h + TUP + TDN, overflow: "hidden", zIndex: 3 });
    const placed = [];
    const place = (el, t, hw, kind, extra) => { const p = Object.assign({ el, t, hw, kind }, extra || {}); S.init(el, { x: rx(t, win) - hw }); placed.push(p); return p; };
    // the span (amber, inside the bar's edge)
    const sp = o.span || null;
    let spanEl = null;
    if (sp) {
      spanEl = D.mk("i", "dk-abs", track, { left: PADX, top: TUP + 3, width: Math.max(2, rx(sp[1], win) - rx(sp[0], win)), height: h - 6, background: C.amber, zIndex: 1 });
      placed.push({ el: spanEl, t: sp[0], t2: sp[1], hw: 0, kind: "span" });
      S.init(spanEl, { x: rx(sp[0], win) });
      if (!o.spanOn) S.init(spanEl, { autoAlpha: 0 });
    }
    // second marks: 3 px, from inside the bar's top edge to 12 px under it
    const marks = secs.map((s) => place(D.mk("i", "dk-abs", track, { left: PADX, top: TUP + 3, width: 3, height: h - 3 + 12, background: markC, zIndex: 2 }), s, 1.5, "mark"));
    // labels (not clipped: they sit under the bar)
    const labels = labSecs.map((s) => {
      const t = lab(s), tw = D.tw(t, ls, "mono");
      const el = noLig(D.mk("div", "dk-txt dk-mono", e, { left: 0, top: h + LG, fontSize: ls, color: line, zIndex: 2 }, D.esc(t)));
      return place(el, s, tw / 2, "label", { tw, s });
    });
    const lw0 = labels.length ? labels[0].tw / 2 : 0, lw1 = labels.length ? labels[labels.length - 1].tw / 2 : 0;
    const bx = x - Math.max(PADX, labels.length && labels[0].s === t0 ? lw0 : 0), bxr = x + w + Math.max(PADX, labels.length && labels[labels.length - 1].s === t1 ? lw1 : 0);
    const bottom = labels.length ? h + LG + ls : h + 16;
    const TL = Object.assign(H0(S, e, bx, y - 16, bxr - bx, bottom + 16, o), { w, h, bar, track, labels, marks, spanEl });
    if (inWorld(S, o) && (bx < 40 || bxr > 1880 || y + bottom > 900)) warn(`timeline: x ${Math.round(bx)}–${Math.round(bxr)}, to y ${y + bottom}: keep 40 px from the sides and above y 900`);
    // where things are on frame f (zoom keys: every element moves from its place to its new place with the same ease)
    const keyAt = (keys, f) => { for (const k of keys) { if (f >= k.f1) continue; if (f > k.f0) return { k, u: gsap.parseEase(k.ease)((f - k.f0) / (k.f1 - k.f0)) }; return { k, u: 0 }; } return null; };
    TL.xAt = (t, f) => {
      if (f == null) return x + rx(t, win);
      const m = keyAt(wins, f);
      if (!m) return x + rx(t, wins.length ? wins[wins.length - 1].to : win);
      return x + D.lerp(rx(t, m.k.from), rx(t, m.k.to), m.u);
    };
    TL.yAt = (f) => {
      if (f == null) return ykeys.length ? ykeys[ykeys.length - 1].to : y;
      const m = keyAt(ykeys, f);
      if (!m) return ykeys.length ? ykeys[ykeys.length - 1].to : y;
      return D.lerp(m.k.from, m.k.to, m.u);
    };
    TL.barBox = (f) => ({ x, y: TL.yAt(f), w, h });
    TL.labelBox = (s, f) => { const L = labels.find((p) => Math.abs(p.s - s) < 1e-6); return L && { x: TL.xAt(s, f) - L.tw / 2, y: TL.yAt(f) + h + LG, w: L.tw, h: ls }; };
    TL.draw = (f, oo) => {
      oo = oo || {};
      const n = Math.max(4, oo.dur || 12), f0 = f - n;
      TL.show(f0);
      S.set(bar, f0, { clipPath: "inset(-24px 100% -24px -2px)" });
      S.to(bar, f0, f - 2, { clipPath: "inset(-24px -24px -24px -2px)" }, "power1.inOut");
      S.set(bar, f, { clipPath: "none" });
      const at = (t) => Math.round(f0 + (rx(t, win) / w) * (n - 2));
      marks.forEach((p) => { S.init(p.el, { autoAlpha: 0 }); S.set(p.el, at(p.t), { autoAlpha: 1 }); });
      labels.forEach((p) => write(S, p.el, Math.min(f + 2, at(p.t) + 4), 4));
      return TL;
    };
    TL.span = (f, oo) => {
      oo = oo || {};
      if (!spanEl) { warn("timeline: span(): no span given"); return TL; }
      const n = oo.dur || 6;
      if (f <= 0) { S.init(spanEl, { autoAlpha: 1 }); return TL; }
      S.set(spanEl, f - n, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
      S.to(spanEl, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "power2.out");
      return TL;
    };
    TL.spanPulse = (f) => { if (spanEl) S.keys(spanEl, f - 3, [{ f, scaleY: 1.45, ease: "power2.out" }, { f: f + 6, scaleY: 1, ease: "power2.inOut" }]); return TL; };
    TL.spanTag = (text, f, oo) => {
      oo = oo || {};
      if (!sp) { warn("timeline: spanTag(): no span given"); return null; }
      const size = oo.size || 40, T = D.tape(S, { text, size, face: oo.face || "bold", parent: e, x: 0, y: 0, z: 6, hidden: true });
      if (oo.kind !== "paper") T.el.style.background = C.amber;
      const cx = (TL.xAt(sp[0], f) + TL.xAt(sp[1], f)) / 2 - x;
      let ty;
      if (oo.side === "above") ty = -16 - 10 - T.h;
      else {
        ty = h + LG;
        // the window on frame f (before a zoom: its start; after every zoom: the last); mid-zoom: no labels counted
        const m = keyAt(wins, f), Wf = m ? (m.u === 0 ? m.k.from : null) : wins.length ? wins[wins.length - 1].to : { a: t0, b: t1 };
        const hit = !!Wf && labels.some((p) => p.s >= Wf.a - 1e-6 && p.s <= Wf.b + 1e-6 && Math.abs(TL.xAt(p.s, f) - x - cx) < (T.w + p.tw) / 2 + 8);
        if (hit) ty = h + LG + ls + 10;
      }
      const tx = Math.round(cx - T.w / 2);
      T.el.style.left = D.px(tx); T.el.style.top = D.px(Math.round(ty));
      T.box = { x: x + tx, y: TL.yAt(f) + Math.round(ty), w: T.w, h: T.h };
      if (size < 40) warn(`timeline: spanTag at ${size} px (40 at least)`);
      if (f > 0) T.in(f, "oversize"); else T.show(0);   // set down in place: a drop would cross the labels
      return T;
    };
    const groups = [];
    TL.ticks = (spec, f, oo) => {
      spec = spec || {}; oo = oo || {};
      const step = oo.step == null ? 2 : oo.step, kind = spec.kind || "ink", short = !!spec.short;
      let times = spec.times ? spec.times.slice() : [];
      if (!spec.times) {
        const rate = spec.rate || 1, from = spec.from != null ? spec.from : t0;
        for (let k = 0; ; k++) { const t = from + k / rate; if (t >= t1 - 1e-9 || (spec.n != null && k >= spec.n)) break; times.push(Math.round(t * 1e6) / 1e6); }
      }
      if (spec.skip) times = times.filter((t) => !spec.skip.some((s) => Math.abs(s - t) < 1e-6));
      const gEl = D.mk("div", "dk-abs", track, { left: 0, top: 0, width: w + 2 * PADX, height: h + TUP + TDN, zIndex: 4 });
      const tw = short ? 6 : 8, th = short ? h + 12 : h + 32, tt = TUP + (h - th) / 2;
      const G = Object.assign(D.handle(S, gEl, { x: x - PADX, y: y - TUP, w: w + 2 * PADX, h: h + TUP + TDN }), { times, els: [], kinds: [], dt: 0, el: gEl });
      times.forEach((t, k) => {
        const wr = D.mk("div", "dk-abs", gEl, { left: PADX, top: tt, width: tw, height: th, zIndex: 2 });
        const ink = D.mk("i", "dk-abs", wr, { left: 0, top: 0, width: tw, height: th, background: C.ink, borderRadius: "3px" });
        const tx2 = short ? 3 : 4, ty2 = short ? 4 : 6;   // a caught tick is wider and taller (a short one stays above the labels)
        const teal = D.mk("i", "dk-abs", wr, { left: -tx2, top: -ty2, width: tw + 2 * tx2, height: th + 2 * ty2, background: C.teal, border: `3px solid ${C.ink}`, borderRadius: "4px" });
        const gs = D.svgBox(wr, 0, 0, tw, th, 1);
        D.sv("line", { x1: tw / 2, y1: 2, x2: tw / 2, y2: th - 2, style: `stroke:${C.mute};stroke-width:${tw};stroke-dasharray:9 6;stroke-linecap:butt` }, gs.svg);
        const v = { ink, teal, guess: gs.box };
        Object.keys(v).forEach((kk) => { if (kk !== kind) S.init(v[kk], { autoAlpha: 0 }); });
        S.init(wr, { transformOrigin: "50% 50%" });
        place(wr, t, tw / 2, "tick", { grp: G });
        const fk = f + k * step;
        if (fk <= 0) S.init(wr, { autoAlpha: 1 });
        else { S.init(wr, { autoAlpha: 0 }); S.set(wr, fk - 4, { autoAlpha: 1, y: -24 }); S.to(wr, fk - 4, fk, { y: 0 }, "power2.in"); }
        G.els.push({ el: wr, v, t }); G.kinds.push(kind);
      });
      G.kind = (i, kk, f2) => {
        const T = G.els[i];
        if (!T || !T.v[kk]) { warn(`timeline: no tick ${i} or kind "${kk}"`); return G; }
        Object.keys(T.v).forEach((q) => S.set(T.v[q], f2, { autoAlpha: q === kk ? 1 : 0 }));
        S.keys(T.el, f2 - 2, [{ f: f2, scale: 1.3, ease: "power2.out" }, { f: f2 + 5, scale: 1, ease: "power2.inOut" }]);
        G.kinds[i] = kk;
        return G;
      };
      G.catches = (f2, o2) => {
        o2 = o2 || {};
        const s2 = o2.span || sp, st = o2.step || 0, idx = [];
        if (!s2) { warn("timeline: catches(): no span"); return idx; }
        G.els.forEach((T, i) => { const tt2 = T.t + G.dt; if (tt2 >= s2[0] - 1e-6 && tt2 <= s2[1] + 1e-6) idx.push(i); });
        idx.forEach((i, j) => G.kind(i, o2.kind || "teal", f2 + j * st));
        return idx;
      };
      G.tap = (i, f2) => { const T = G.els[i]; if (T) S.keys(T.el, f2 - 3, [{ f: f2, scale: 1.35, ease: "power2.out" }, { f: f2 + 5, scale: 1, ease: "power2.inOut" }]); return G; };
      G.slide = (dt, f0, f1, o2) => {
        o2 = o2 || {};
        const px = (dt * w) / (win.b - win.a), base = (G.dt * w) / (win.b - win.a);
        if (o2.back === false) { S.to(gEl, f0, f1, { x: base + px }, "power2.inOut"); G.dt += dt; }
        else { const mid = Math.round((f0 + f1) / 2); S.keys(gEl, f0, [{ f: mid, x: base + px, ease: "power2.inOut" }, { f: f1, x: base, ease: "power2.inOut" }]); }
        return G;
      };
      groups.push(G);
      return G;
    };
    TL.zoom = (a, b, f0, f1, oo) => {
      oo = oo || {};
      const ease = oo.ease || "power2.inOut", from = Object.assign({}, win), to = { a, b };
      wins.push({ f0, f1, from, to, ease });
      win = to;
      const inW = (t) => t >= a - 1e-6 && t <= b + 1e-6;
      placed.forEach((p) => {
        if (p.kind === "span") { S.to(p.el, f0, f1, { x: rx(p.t, to), width: Math.max(2, rx(p.t2, to) - rx(p.t, to)) }, ease); return; }
        const t = p.t + (p.grp ? p.grp.dt : 0);
        if (p.kind === "label" && !inW(t)) { S.to(p.el, f0, f0 + 6, { y: -24, autoAlpha: 0 }, "power2.in"); return; }
        S.to(p.el, f0, f1, { x: rx(t, to) - p.hw }, ease);
        if (!inW(t)) S.set(p.el, f1, { autoAlpha: 0 });
      });
      groups.forEach((G) => { if (G.dt) { S.to(G.el, f0, f1, { x: 0 }, ease); } });
      if (oo.y != null) { const y0 = TL.yAt(); ykeys.push({ f0, f1, from: y0, to: oo.y, ease }); S.to(e, f0, f1, { y: oo.y - y }, ease); }
      return TL;
    };
    TL.bracket = (ta, tb, label, f, oo) => {
      oo = oo || {};
      const by = oo.y != null ? oo.y : TL.yAt(f) + (labels.length ? h + LG + ls + 50 : h + 46);
      const B = D.bracket(S, { x0: TL.xAt(ta, f), x1: TL.xAt(tb, f), y: by, side: "below", label, size: oo.size || 40, face: oo.face || "bold", on: onP ? "paper" : undefined, parent: S.parent(o), z: (o.z || 24) + 2 });
      B.draw(f);
      if (oo.until) B.retract(oo.until);
      return B;
    };
    return TL;
  });

  /* S.ladder({x: 860, y: 170, labels: [..], pitch: 64, labelW: 210, labelSize: 44, n: 10, size: 48, gap: 6, tileW: 172,
     tileH: 60, tileSize: 40, w, onPaper, rungs: [{src, id, rect: [x0, y0, x1, y1], zoom}], print: {x: 60, y, w: 680,
     label, id, labelSize}, lens: {r: 110, x, y, label, handle: false} | false, parent, hidden, z: 20}) → LD — S05's
     ladder: one row per rung, `pitch` apart: the label (ASCII in mono, the rest Bold; paper on the mat) in a `labelW`
     column, n word cells (S.runCells: dashed outlines until filled) and, right-aligned to x + w, the row's count tile
     (mono 40, tileW × tileH) once filled. w defaults to labelW + the cells + 50 + tileW (966 at the defaults).
     With `rungs` (one per row, in row order) it also makes the print beside it (S.print, every rung's picture stacked
     in it: one shows at a time) and, unless lens: false, the lens on it (S.magnifier with `on`: needs desk-exam.js),
     each rung's own rect and zoom stacked in the lens (zoom left out: the rect's larger side fills 70 % of the lens).
     Methods: fill(r, words, tile, f, {step: 2, tileAt, cut: true}) — the row's cells fill left → right (cell k on
     f + k·step; a word is "有" or {text: "沒", kind: "grey"}), then its tile drops (tileAt: default 4 frames after the
     last cell); with rungs the print and lens cut to rung r on f − 2 (cut: false keeps them) · tile(r, text, f) ·
     cut(r, f) (calls in time order) · tap(r, f) (the label) · rowBox(r) · labelBox(r) · cellBox(r, k) · tileBox(r);
     .printH (the print's handle: in / out it), .lensH (the lens's), .cells[r] (S.runCells), .tiles[r]. */
  D.def("ladder", function (S, o) {
    o = o || {};
    const labels = (o.labels || []).map(String), nR = labels.length || o.rows || 11;
    const x = o.x != null ? o.x : 860, y = o.y != null ? o.y : 170, pitch = o.pitch || 64, lW = o.labelW || 210, ls = o.labelSize || 44;
    const n = o.n || 10, cs = o.size || 48, gap = o.gap == null ? 6 : o.gap, cW = n * cs + (n - 1) * gap;
    const tW = o.tileW || 172, tH = o.tileH || 60, tS = o.tileSize || 40, W = o.w || lW + cW + 50 + tW;
    const onP = !!o.onPaper, line = onP ? C.ink : C.paper;
    if (!D.runCells) { warn("ladder: needs desk-slip.js (S.runCells) loaded before desk-extra.js"); return null; }
    if (ls < 40 || tS < 40) warn(`ladder: labels ${ls} px, tiles ${tS} px (40 at least)`);
    if (lW + cW + 16 + tW > W) warn(`ladder: ${W} px is too narrow for the label column, ${n} cells and the tile`);
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: nR * pitch, zIndex: o.z || 20 });
    const top = (r) => r * pitch;
    const labEls = [], cellsA = [], tiles = [];
    for (let r = 0; r < nR; r++) {
      const t = labels[r] || "";
      const el = mixRuns(D.mk("div", "dk-txt", e, { left: 0, top: top(r) + Math.round((pitch - ls) / 2), fontSize: ls, color: line, zIndex: 2 }), t);
      S.init(el, { transformOrigin: "0% 50%" });
      if (mixW(t, ls) > lW - 4) warn(`ladder: the label "${t}" (${Math.round(mixW(t, ls))} px) does not fit its ${lW} px column`);
      labEls.push(el);
      cellsA.push(D.runCells(S, { x: lW, y: top(r) + Math.round((pitch - cs) / 2), n, size: cs, gap, onPaper: onP, parent: e }));
    }
    if (inWorld(S, o) && (x < 40 || x + W > 1880 || y + nR * pitch > 900)) warn(`ladder: x ${x}–${x + W}, y ${y}–${y + nR * pitch}: keep 40 px from the sides and above y 900`);
    const LD = Object.assign(H0(S, e, x, y, W, nR * pitch, o), { w: W, h: nR * pitch, cells: cellsA, tiles, labelEls: labEls, printH: null, lensH: null });
    LD.rowBox = (r) => ({ x, y: y + top(r), w: W, h: pitch });
    LD.labelBox = (r) => ({ x, y: y + top(r) + Math.round((pitch - ls) / 2), w: Math.ceil(mixW(labels[r] || "", ls)), h: ls });
    LD.cellBox = (r, k) => { const b = cellsA[r].cellBox(k); return { x: x + b.x, y: y + b.y, w: b.w, h: b.h }; };
    LD.tileBox = (r) => ({ x: x + W - tW, y: y + top(r) + Math.round((pitch - tH) / 2), w: tW, h: tH });
    LD.tap = (r, f) => { if (labEls[r]) S.keys(labEls[r], f - 3, [{ f, scale: 1.12, ease: "power2.out" }, { f: f + 5, scale: 1, ease: "power2.inOut" }]); return LD; };
    LD.tile = (r, text, f) => {
      const b = LD.tileBox(r), t = String(text);
      if (D.tw(t, tS, "mono") > tW - 20) warn(`ladder: the tile "${t}" is wider than ${tW - 20} px at ${tS} px`);
      const T = D.numTileEl(e, { text: t, size: tS, x: b.x - x, y: b.y - y, w: tW, h: tH, z: 4 });
      noLig(T.el);
      const TH = Object.assign(D.handle(S, T.el, b, { hidden: f > 0 }), { w: tW, h: tH });
      if (f > 0) TH.in(f, "print");   // in place: a drop would pass over the tile above
      tiles[r] = TH;
      return TH;
    };
    // the print and the lens, one rung at a time
    const rungs = o.rungs || [];
    let cur = 0;
    const pImgs = [], lImgs = [], idEls = [];
    if (rungs.length) {
      if (rungs.length !== nR) warn(`ladder: ${rungs.length} rungs for ${nR} rows (rung r belongs to row r)`);
      const po = o.print || {}, perId = po.id == null && rungs.some((g) => g.id != null && g.id !== rungs[0].id);
      const P = D.print(S, { src: rungs[0].src, id: po.id != null ? po.id : rungs[0].id, x: po.x != null ? po.x : 60, y: po.y != null ? po.y : y, w: po.w || 680, px: po.px, label: po.label, labelSize: po.labelSize, parent: S.parent(o), z: po.z, hidden: true });
      LD.printH = P;
      const ph = P.photo;
      pImgs.push(ph.img);
      rungs.slice(1).forEach((g) => {
        const im = D.mk("img", "dk-abs", ph.el, { left: ph.ox, top: ph.oy, width: ph.px[0] * ph.k, height: ph.px[1] * ph.k, objectFit: "fill", zIndex: 1 });
        im.alt = ""; im.src = g.src; S.init(im, { autoAlpha: 0 }); pImgs.push(im);
      });
      if (perId && P.idEl) {
        idEls.push(P.idEl);
        rungs.slice(1).forEach((g) => { const el = P.idEl.cloneNode(false); el.textContent = g.id != null ? String(g.id) : ""; P.el.appendChild(el); S.init(el, { autoAlpha: 0 }); idEls.push(el); });
      }
      if (o.lens !== false) {
        const lo = o.lens || {}, r = lo.r || 110;
        const zoomOf = (g) => {
          if (!g.rect) { warn("ladder: a rung has no rect for the lens"); return 2; }
          return g.zoom || (1.4 * r) / (Math.max(g.rect[2] - g.rect[0], g.rect[3] - g.rect[1]) * ph.k);
        };
        const M = D.magnifier(S, { on: P, rect: rungs[0].rect || [0, 0, ph.px[0], ph.px[1]], zoom: zoomOf(rungs[0]), r, x: lo.x, y: lo.y, label: lo.label, labelSize: lo.labelSize, handle: lo.handle != null ? lo.handle : false, parent: S.parent(o), z: lo.z, hidden: true });
        LD.lensH = M;
        if (!M.lens) warn('ladder: the lens needs desk-exam.js (G.add_script("assets/desk/desk-exam.js"))');
        else {
          lImgs.push(M.img);
          rungs.slice(1).forEach((g) => {
            const rc = g.rect || [0, 0, ph.px[0], ph.px[1]], kk = ph.k * zoomOf(g), cx = (rc[0] + rc[2]) / 2, cy = (rc[1] + rc[3]) / 2;
            const im = D.mk("img", "dk-abs", M.lens, { left: r - cx * kk, top: r - cy * kk, width: ph.px[0] * kk, height: ph.px[1] * kk, objectFit: "fill" });
            im.alt = ""; im.src = g.src; S.init(im, { autoAlpha: 0 }); lImgs.push(im);
          });
        }
      }
    }
    LD.cut = (r, f) => {
      if (!rungs.length || r === cur || r < 0 || r >= rungs.length) return LD;
      [pImgs, lImgs, idEls].forEach((L) => { if (L[cur]) S.set(L[cur], f, { autoAlpha: 0 }); if (L[r]) S.set(L[r], f, { autoAlpha: 1 }); });
      cur = r;
      return LD;
    };
    LD.fill = (r, words, tile, f, oo) => {
      oo = oo || {};
      const st = oo.step == null ? 2 : oo.step, list = (words || []).map((v) => (typeof v === "string" ? { text: v } : v));
      if (!cellsA[r]) { warn(`ladder: no row ${r}`); return LD; }
      if (list.length > n) warn(`ladder: ${list.length} words for ${n} cells`);
      if (rungs.length && oo.cut !== false) LD.cut(r, f - 2);
      list.slice(0, n).forEach((g, k) => cellsA[r].fill(k, g, f + k * st));
      if (tile != null) LD.tile(r, tile, oo.tileAt != null ? oo.tileAt : f + (Math.min(n, list.length) - 1) * st + 4);
      return LD;
    };
    return LD;
  });

  // the eye chart's letters as strokes on a 5 × 5 grid (stroke 1): a drawing of print, never text
  const EYE = {
    E: "M 5 0.5 H 0.5 V 4.5 H 5 M 0.5 2.5 H 4.2", F: "M 5 0.5 H 0.5 V 5 M 0.5 2.5 H 4.2", L: "M 0.5 0 V 4.5 H 5",
    T: "M 0 0.5 H 5 M 2.5 0.5 V 5", H: "M 0.5 0 V 5 M 4.5 0 V 5 M 0.5 2.5 H 4.5",
    O: "M 0.5 2.5 A 2 2 0 1 0 4.5 2.5 A 2 2 0 1 0 0.5 2.5 Z", C: "M 3.914 1.086 A 2 2 0 1 0 3.914 3.914",
    Z: "M 0 0.5 H 4.4 L 0.6 4.5 H 5", N: "M 0.5 5 V 0.7 L 4.5 4.3 V 0", V: "M 0.2 0 L 2.5 4.6 L 4.8 0",
    D: "M 0.5 0.5 H 2.5 A 2 2 0 0 1 2.5 4.5 H 0.5 Z", P: "M 0.5 5 V 0.5 H 3.2 A 1.3 1.3 0 0 1 3.2 3.1 H 0.5",
    K: "M 0.5 0 V 5 M 4.6 0 L 0.5 3 M 1.9 2 L 4.6 5", R: "M 0.5 5 V 0.5 H 3.2 A 1.3 1.3 0 0 1 3.2 3.1 H 0.5 M 2.6 3.1 L 4.6 5",
  };
  /* S.eyeChart({x, y, sizes: [140, 101, 73, 53, 38, 28], counts: [1, 2, 3, 4, 5, 6], letters: ["E", "FP", …], seed: 7,
     gap: 0.18, h, w, scale, cx (centre x, instead of x), onPaper: true, tape: "示意" | false, tapeAt: "right" | "below" | "tr", printed: false, parent,
     hidden, z: 30}) → EC — a drawn eye chart: rows of block letters drawn as strokes (no text element: nothing to
     read), each row centred, `sizes` px tall (a letter is as wide as it is tall, 0.6 × size apart), gap × the next
     row's size between rows; letters from `letters` or seeded (Desk.rng(seed); the top row is "E"). Ink on paper
     (onPaper: false: paper on the mat). `h` / `w` fit the whole drawing into that box (every size × the same factor;
     `scale` sets it directly); the 示意 tape stays Bold 40 (right of the drawing, top-aligned; "below"; "tr" over its
     top-right corner). Rows are blank until printed: rowIn(k, f, {dur: 5}) (a wipe left → right, complete on f; the
     tape drops on with the first), rowsIn(f0, step = 4, {from: 1, to}) (row k on f0 + (k − from)·step);
     printed: true shows every row (and the tape) from frame 0. rowBox(k) (world) · .sizes (px drawn) · .w .h (the
     drawing) · .tapeH. */
  D.def("eyeChart", function (S, o) {
    o = o || {};
    const sizes0 = o.sizes || [140, 101, 73, 53, 38, 28], counts = o.counts || sizes0.map((s, i) => i + 1), gapK = o.gap != null ? o.gap : 0.18;
    const rng = D.rng(o.seed != null ? o.seed : 7), pool = Object.keys(EYE);
    const rowsL = sizes0.map((s, i) => {
      if (o.letters && o.letters[i]) return String(o.letters[i]).split("").filter((c) => EYE[c]);
      if (i === 0 && counts[0] === 1) return ["E"];
      const out = [];
      while (out.length < counts[i]) { const c = pool[Math.floor(rng() * pool.length)]; if (c !== out[out.length - 1]) out.push(c); }
      return out;
    });
    const rowW = (s, m) => m * s + (m - 1) * 0.6 * s;
    const Wn = Math.max(...sizes0.map((s, i) => rowW(s, rowsL[i].length))), Hn = sizes0.reduce((a, s) => a + s, 0) + gapK * sizes0.slice(1).reduce((a, s) => a + s, 0);
    const k = o.scale || Math.min(o.h ? o.h / Hn : Infinity, o.w ? o.w / Wn : Infinity, Infinity) || 1;
    if (!isFinite(k) || !(k > 0) || !isFinite(o.y || 0)) warn(`eyeChart: scale ${k}, y ${o.y}: give h / w / scale and y as numbers`);
    const kk = isFinite(k) && k > 0 ? k : 1, sizes = sizes0.map((s) => s * kk), cw = Math.ceil(Wn * kk), chh = Math.ceil(Hn * kk);
    const x = o.cx != null ? Math.round(o.cx - cw / 2) : o.x || 0, y = o.y || 0, onP = o.onPaper !== false, col = onP ? C.ink : C.paper;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: cw, height: chh, zIndex: o.z || 30 });
    const rowEls = [], rowBoxes = [];
    let ty = 0;
    sizes.forEach((s, i) => {
      const m = rowsL[i].length, rw = rowW(s, m), rx0 = (cw - rw) / 2;
      const rEl = D.mk("div", "dk-abs", e, { left: Math.round(rx0 * 100) / 100, top: Math.round(ty * 100) / 100, width: Math.ceil(rw), height: Math.ceil(s), zIndex: 2 });
      const sv = D.sv("svg", { width: Math.ceil(rw), height: Math.ceil(s), viewBox: `0 0 ${Math.ceil(rw)} ${Math.ceil(s)}`, class: "dk-svg" }, rEl);
      rowsL[i].forEach((c, j) => D.sv("path", { d: EYE[c], transform: `translate(${(j * 1.6 * s).toFixed(2)} 0) scale(${(s / 5).toFixed(4)})`, style: `fill:none;stroke:${col};stroke-width:1;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:2.5` }, sv));
      if (!o.printed) S.init(rEl, { autoAlpha: 0 });
      rowEls.push(rEl); rowBoxes.push({ x: x + rx0, y: y + ty, w: rw, h: s });
      ty += s + (i < sizes.length - 1 ? gapK * sizes[i + 1] : 0);
    });
    let tp = null, tb = { x: 0, y: 0, w: 0, h: 0 };
    if (o.tape !== false) {
      tp = D.tape(S, { text: o.tape || "示意", size: 40, face: "bold", tone: onP ? "grey" : undefined, parent: e, x: 0, y: 0, z: 6, hidden: !o.printed });
      const at = o.tapeAt || "right", tx = at === "below" ? 0 : at === "tr" ? cw - tp.w + 12 : cw + 16, tyy = at === "below" ? chh + 12 : at === "tr" ? -Math.round(tp.h / 2) : 0;
      tp.el.style.left = D.px(tx); tp.el.style.top = D.px(tyy);
      tb = { x: tx, y: tyy, w: tp.w, h: tp.h };
      tp.box = { x: x + tx, y: y + tyy, w: tp.w, h: tp.h };
    }
    const bx0 = Math.min(0, tb.x), by0 = Math.min(0, tb.y), bx1 = Math.max(cw, tb.x + tb.w), by1 = Math.max(chh, tb.y + tb.h);
    const EC = Object.assign(H0(S, e, x + bx0, y + by0, bx1 - bx0, by1 - by0, o), { w: cw, h: chh, sizes, letters: rowsL, tapeH: tp, rowEls });
    if (inWorld(S, o) && (x + bx0 < 40 || x + bx1 > 1880 || y + by1 > 900)) warn(`eyeChart: x ${x + bx0}–${x + bx1}, to y ${y + by1}: keep 40 px from the sides and above y 900`);
    let tapeShown = !!o.printed;
    EC.rowIn = (i, f, oo) => {
      oo = oo || {};
      const el = rowEls[i], n = oo.dur || 5;
      if (!el) { warn(`eyeChart: no row ${i}`); return EC; }
      if (f <= 0) S.init(el, { autoAlpha: 1 });
      else { S.set(el, f - n, { autoAlpha: 1, clipPath: "inset(-6% 100% -6% -2%)" }); S.to(el, f - n, f, { clipPath: "inset(-6% -2% -6% -2%)" }, "none"); }
      if (tp && !tapeShown) { tapeShown = true; if (f > 0) tp.in(f + 2, "drop", { dur: 4 }); else tp.show(0); }
      return EC;
    };
    EC.rowsIn = (f0, step, oo) => {
      oo = oo || {};
      const st = step == null ? 4 : step, a = oo.from != null ? oo.from : 1, b = oo.to != null ? oo.to : rowEls.length - 1;
      for (let i = a; i <= b; i++) EC.rowIn(i, f0 + (i - a) * st, oo);
      return EC;
    };
    EC.rowBox = (i) => rowBoxes[i] && Object.assign({}, rowBoxes[i]);
    return EC;
  });

  /* S.cameraIcon({x, y, w: 170, onPaper, tape: "示意" | false, tapeAt: "below" | "right", parent, hidden, z: 30}) → CI —
     a generic home camera as a small line drawing (not S.cameraOutline, the product's bullet camera): a rounded body
     with a large round lens, a lamp and two slots, on a short stand and foot; viewBox 170 × 115 drawn w wide (6 px
     strokes at 170), paper strokes on the mat filled with the mat (onPaper: ink strokes, paper fill). The 示意 tape
     (Bold 40) sits under it, left-aligned (tapeAt "right": beside it, centred). port(side) — the world point at the
     middle of that side of the body ("right" | "left" | "top" | "bottom": a dotted line's start). .w .h (the drawing) ·
     .tapeH */
  D.def("cameraIcon", function (S, o) {
    o = o || {};
    const x = o.x || 0, y = o.y || 0, w = o.w || 170, k = w / 170, h = Math.round(115 * k);
    const st = o.onPaper ? C.ink : C.paper, fill = o.onPaper ? C.paper : C.mat;
    const e = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, zIndex: o.z || 30 });
    D.mk("div", "dk-abs", e, { left: 0, top: 0, width: w, height: h },
      `<svg width="${w}" height="${h}" viewBox="0 0 170 115"><g style="fill:none;stroke:${st};stroke-width:6;stroke-linecap:round;stroke-linejoin:round">` +
      `<path d="M 85 80 V 97"/><rect x="50" y="97" width="70" height="13" rx="6.5" style="fill:${fill}"/>` +
      `<rect x="22" y="6" width="126" height="74" rx="22" style="fill:${fill}"/><circle cx="68" cy="43" r="26" style="fill:${fill}"/>` +
      `<circle cx="68" cy="43" r="11"/><path d="M 108 52 H 130 M 108 64 H 130" style="stroke-width:5"/></g>` +
      `<circle cx="122" cy="26" r="6" style="fill:${st}"/></svg>`);
    let tp = null, tb = { x: 0, y: 0, w: 0, h: 0 };
    if (o.tape !== false) {
      tp = D.tape(S, { text: o.tape || "示意", size: 40, face: "bold", tone: o.onPaper ? "grey" : undefined, parent: e, x: 0, y: 0, z: 6 });
      const tx = o.tapeAt === "right" ? w + 14 : 0, ty = o.tapeAt === "right" ? Math.round((h - tp.h) / 2) : h + 10;
      tp.el.style.left = D.px(tx); tp.el.style.top = D.px(ty);
      tb = { x: tx, y: ty, w: tp.w, h: tp.h };
      tp.box = { x: x + tx, y: y + ty, w: tp.w, h: tp.h };
    }
    const bw = Math.max(w, tb.x + tb.w), bh = Math.max(h, tb.y + tb.h);
    const CI = Object.assign(H0(S, e, x, y, bw, bh, o), { w, h, tapeH: tp });
    if (inWorld(S, o) && (x < 40 || x + bw > 1880 || y + bh > 900)) warn(`cameraIcon: x ${x}–${x + bw}, to y ${y + bh}: keep 40 px from the sides and above y 900`);
    CI.port = (side) => {
      const s = side || "right";
      if (s === "left") return { x: x + 22 * k - 3, y: y + 43 * k };
      if (s === "top") return { x: x + 85 * k, y: y + 6 * k - 3 };
      if (s === "bottom") return { x: x + 85 * k, y: y + 110 * k + 3 };
      return { x: x + 148 * k + 3, y: y + 43 * k };
    };
    return CI;
  });

  // ================================================================== 13. Added later: the two-stage strip
  /* S.stageStrip({x: 160, y: 520, w: 1600, h: 150, gap: 80, boxes: [{text, sub, mono}, {text, sub, mono}], dir: "forward" |
     "back", size: 44, subSize: 40, mono: false, slots: false | true | {text: "＿＿" | [t0, t1], blank, size: 44, face:
     "bold", h: 90, gap: 30, empty}, parent, hidden, z: 22}) → SS — two paper boxes and an ink arrow between them . Each box is the task card's look (S.slip kind "task": paper, 3 px ink, radius 4, flat
     shadow 8/10, text 28 px in): `text` Bold 44 (`mono` / a box's mono: ASCII runs in JetBrains Mono, ligatures off) and
     an optional `sub` line in mute grey Bold 40 under it (18 px between the lines, the block centred; one line alone is
     centred). Boxes (w − gap) / 2 wide: full x 160–920 and 1,000–1,760 at the defaults. The arrow (6 px ink over a 14 px
     paper band, so it reads on the mat) runs across the gap at the boxes' middle: forward left → right, dir "back" right
     → left (its head at the left box). Slots: an S.answerSlot under each box (dashed, Bold 44, box-wide, `h` tall, `gap`
     px under the boxes; `text` per slot or one for both; no text: {empty} dashes only, for a slot that fills as it
     arrives). (x, y) = the left box's top-left. hidden: true — boxes, arrow and slots off until their own entrance.
       in(f, how = "bottom") — the whole strip (boxes and arrow; not the slots) arrives by an edge, "drop", "oversize" or
         "cut"; out(f, how) / outBy / S.groupOut take the strip with its slots (one group).
       boxIn(i, f, how = "bottom") · arrowIn(f, {dur: 6}) (the arrow draws, its head on f) · slotIn(i, f, {dur: 10}) (dashes
         draw) · fill(i, words, f, {whole: true, dur: 8}) (the slot turns paper and prints words, replacing its whole
         text; whole: false replaces only its blank; a slot not yet in draws first, its dashes complete on f − dur) ·
         cursor(i, f0, f1, {keep}) (the amber cursor in slot i's blank)
       strike(f, {color: "red", w: 8}) — a red line struck across the arrow (3 frames, as S.strike)
       backArrow(f0, f1, {from: 1, to: 0, top: 15, depth: 50}) — a second ink arrow under the boxes, a curve from the
         middle of box `from`'s bottom edge back to box `to`'s (y h + top … about h + depth); drawn f0 → f1
       arrowPulse(f) — the arrow nudges 10 px in its direction and back, peaking on f (the reading "left → right")
       pulse(i, f, k) · edge(i, color, f, {w: 6}) (a coloured edge over box i's ink edge, set down from 1.04×; null takes it
         away; another colour changes it on f) · underline(i, word, f, {line: 0 | 1, color, nth}) (5 px under the word)
       move(f0, f1, {x, y, slotY, ease}) — the strip slides to (x, y) (its slots with it, or to their own top slotY)
       boxBox(i) · lineBox(i, k) · slotBox(i) · arrowBox() — world boxes after the calls made so far
       .boxes (handles) · .slots (S.answerSlot handles) · .w .h .boxW */
  D.def("stageStrip", function (S, o) {
    o = o || {};
    const x = o.x != null ? o.x : 160, y = o.y != null ? o.y : 520, w = o.w || 1600, h = o.h || 150, gap = o.gap != null ? o.gap : 80;
    const bw = Math.round((w - gap) / 2), sz = o.size || 44, ssz = o.subSize || 40, back = o.dir === "back", PAD = 28;
    if (Math.min(sz, ssz) < 40) warn("stageStrip: text under 40 px");
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: w, height: h, zIndex: o.z || 22 });
    noLig(g);
    const bx = (i) => i * (bw + gap);
    const faceRuns = (t, mono) => (mono ? runsOf(t).map((r) => ({ t: r.t, f: r.m ? "mono" : "bold" })) : [{ t: String(t), f: "bold" }]);
    const runW = (runs, s) => runs.reduce((a, r) => a + D.tw(r.t, s, r.f), 0);
    // ---- the boxes
    const B = (o.boxes || []).slice(0, 2).map((bo, i) => {
      bo = typeof bo === "string" ? { text: bo } : bo || {};
      const mono = bo.mono != null ? bo.mono : !!o.mono;
      const el = D.mk("div", "dk-abs", g, { left: bx(i), top: 0, width: bw, height: h, background: C.paper, border: `3px solid ${C.ink}`, borderRadius: "4px", boxShadow: SH(8, 10), zIndex: 2 });
      const L = [{ text: String(bo.text || ""), size: sz, color: C.ink }];
      if (bo.sub != null && bo.sub !== "") L.push({ text: String(bo.sub), size: ssz, color: C.mute });
      const inner = h - 6;
      let lg = Math.round(sz * 0.4);
      if (L.length > 1 && inner - (sz + lg + ssz) < 24) {
        lg = Math.max(8, inner - 24 - sz - ssz);
        warn(`stageStrip: box ${i}'s two lines are tight in a ${h}-px box (${lg} px between them; 150 gives 18)`);
      }
      const blk = L.length > 1 ? sz + lg + ssz : sz;
      let top = Math.round((inner - blk) / 2);
      L.forEach((l) => {
        l.runs = faceRuns(l.text, mono); l.w = runW(l.runs, l.size); l.top = top; top += l.size + lg;
        if (l.w > bw - 6 - 2 * PAD) warn(`stageStrip: "${l.text}" (${Math.round(l.w)} px) is wider than box ${i} (${bw - 6 - 2 * PAD} px inside)`);
        l.el = D.mk("div", "dk-txt", el, { left: PAD, top: l.top, fontSize: l.size, color: l.color, whiteSpace: "pre", zIndex: 2 });
        l.runs.forEach((r) => D.mk("span", "dk-" + r.f, l.el, null, D.esc(r.t)));
      });
      const H = Object.assign(D.handle(S, el, { x: x + bx(i), y, w: bw, h }, { hidden: o.hidden }), { lines: L, w: bw, h });
      return H;
    });
    // ---- the arrow: ink over a paper band; its own box so that it can nudge
    const midY = Math.round(h / 2), e0 = bx(0) + bw + 6, e1 = bx(1) - 6;   // tail and tip 6 px off the boxes' edges
    const aBox = D.svgBox(g, e0 - 20, midY - 40, e1 - e0 + 40, 80, 3);
    aBox.box.style.overflow = "visible";
    const A = (back ? [[e1, midY], [e0, midY]] : [[e0, midY], [e1, midY]]).map(([px, py]) => [px - (e0 - 20), py - (midY - 40)]);
    const arrowParts = (svg, pts, d) => {
      const a = pts[pts.length - 1], ang = d.ang, k = 22;
      const head = `M ${a[0] - k * Math.cos(ang - 0.5)} ${a[1] - k * Math.sin(ang - 0.5)} L ${a[0]} ${a[1]} L ${a[0] - k * Math.cos(ang + 0.5)} ${a[1] - k * Math.sin(ang + 0.5)}`;
      const mk = (col, sw) => ({
        line: D.sv("path", { d: d.path, pathLength: 1, style: `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1.2;stroke-dashoffset:0` }, svg),
        head: D.sv("path", { d: head, style: `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:round;stroke-linejoin:round` }, svg),
      });
      return [mk(C.paper, 14), mk(C.ink, 6)];
    };
    const AP = arrowParts(aBox.svg, A, { path: `M ${A[0][0]} ${A[0][1]} L ${A[1][0]} ${A[1][1]}`, ang: back ? Math.PI : 0 });
    const lines = (P) => P.map((p) => p.line), headsOf = (P) => P.map((p) => p.head);
    let arrowEntered = false;
    const drawArrow = (P, f0, f1) => {
      S.init(lines(P), { strokeDashoffset: 1 }); S.init(headsOf(P), { opacity: 0 });
      S.to(lines(P), f0, f1, { strokeDashoffset: 0 }, "power1.inOut"); S.set(headsOf(P), f1, { opacity: 1 });
    };
    if (o.hidden) { S.init(lines(AP), { strokeDashoffset: 1 }); S.init(headsOf(AP), { opacity: 0 }); }
    // ---- the slots
    const SO = o.slots ? (o.slots === true ? {} : o.slots) : null;
    const sh = SO ? SO.h || 90 : 0, sg = SO ? (SO.gap != null ? SO.gap : 30) : 0;
    const slots = SO ? [0, 1].map((i) => {
      const t = Array.isArray(SO.text) ? SO.text[i] : SO.text;
      return S.answerSlot({ text: t != null ? t : "＿＿", blank: SO.blank, size: SO.size || 44, face: SO.face || "bold", x: bx(i), y: h + sg, w: bw, h: sh, empty: SO.empty != null ? SO.empty : t == null, parent: g, hidden: o.hidden, z: 4 });
    }) : [];
    const slotIn = slots.map(() => false);
    const totH = h + (SO ? sg + sh : 0);
    if (inWorld(S, o) && (x < 40 || x + w > 1880 || y + totH > 900)) warn(`stageStrip: x ${x}–${x + w}, y ${y}–${y + totH}: keep 40 px from the sides and above y 900`);
    // ---- the handle (the whole strip is one group)
    const SS = Object.assign(H0(S, g, x, y, w, totH, {}), { boxes: B, slots, w, h, boxW: bw, arrowEl: aBox.box });
    let dx = 0, dy = 0, sdy = 0;
    SS.in = ((orig) => (f, how, oo) => {
      how = how || "bottom";
      const n = (oo && oo.dur) || (how === "oversize" ? 8 : how === "drop" ? 5 : how === "cut" ? 0 : 9);
      B.forEach((b) => b.in(f - n, "cut"));
      if (!arrowEntered) { S.init(lines(AP), { strokeDashoffset: 1 }); S.init(headsOf(AP), { opacity: 0 }); S.set(lines(AP), f - n, { strokeDashoffset: 0 }); S.set(headsOf(AP), f - n, { opacity: 1 }); arrowEntered = true; }
      return orig(f, how, oo);
    })(SS.in);
    SS.boxIn = (i, f, how, oo) => { if (B[i]) B[i].in(f, how || "bottom", oo); return SS; };
    SS.arrowIn = (f, oo) => { arrowEntered = true; drawArrow(AP, f - ((oo && oo.dur) || 6), f); return SS; };
    SS.slotIn = (i, f, oo) => { if (!slots[i]) { warn(`stageStrip: no slot ${i} (pass slots)`); return SS; } slotIn[i] = true; slots[i].in(f, "draw", oo); return SS; };
    SS.fill = (i, words, f, oo) => {
      oo = oo || {};
      if (!slots[i]) { warn(`stageStrip: no slot ${i} (pass slots)`); return SS; }
      const n = oo.dur || 8;
      if (!slotIn[i]) SS.slotIn(i, f - n);
      slots[i].fill(words, f, { dur: n, whole: oo.whole !== false });
      return SS;
    };
    SS.cursor = (i, f0, f1, oo) => (slots[i] ? slots[i].cursor(f0, f1, oo) : null);
    SS.strike = (f, oo) => {
      oo = oo || {};
      const sw = oo.w || 8, x0 = bx(0) + bw + 10, x1 = bx(1) - 10, y0 = midY + 34, y1 = midY - 34;
      const s = D.svgBox(g, x0 - 10, y1 - 10, x1 - x0 + 20, y0 - y1 + 20, 5);
      const p = D.sv("path", { d: `M 10 ${y0 - y1 + 10} L ${x1 - x0 + 10} 10`, pathLength: 1, style: `fill:none;stroke:${oo.color === "ink" ? C.ink : C.red};stroke-width:${sw};stroke-linecap:round;stroke-dasharray:1 1.2;stroke-dashoffset:${f > 0 ? 1 : 0}` }, s.svg);
      if (f > 0) S.to(p, f - 3, f, { strokeDashoffset: 0 }, "power2.out");
      return s.box;
    };
    SS.backArrow = (f0, f1, oo) => {
      oo = oo || {};
      const fr = oo.from != null ? oo.from : 1, to = oo.to != null ? oo.to : 0, t0 = oo.top != null ? oo.top : 15, dp = oo.depth || 50;
      const xa = bx(fr) + Math.round(bw / 2), xb = bx(to) + Math.round(bw / 2), c = h + t0 + Math.round((dp - t0) * 4 / 3);
      const L0 = Math.min(xa, xb) - 30, T0 = h - 10;
      const s = D.svgBox(g, L0, T0, Math.abs(xa - xb) + 60, c - T0 + 30, 3);
      s.box.style.overflow = "visible";
      const P = [[xa - L0, h + t0 - T0], [xb - L0, h + t0 - T0]];
      const path = `M ${P[0][0]} ${P[0][1]} C ${P[0][0]} ${c - T0} ${P[1][0]} ${c - T0} ${P[1][0]} ${P[1][1]}`;
      const parts = arrowParts(s.svg, P, { path, ang: -Math.PI / 2 });
      drawArrow(parts, f0, f1);
      if (inWorld(S, o) && y + c > 900) warn(`stageStrip: the back arrow reaches y ${y + c}`);
      return s.box;
    };
    SS.arrowPulse = (f) => {
      S.init(aBox.box, { transformOrigin: back ? "100% 50%" : "0% 50%" });
      S.to(aBox.box, f - 3, f, { x: back ? -10 : 10, scaleX: 1.08 }, "power2.out"); S.to(aBox.box, f, f + 5, { x: 0, scaleX: 1 }, "power2.inOut");
      return SS;
    };
    SS.pulse = (i, f, k) => { if (B[i]) B[i].pulse(f, k); return SS; };
    SS.edge = (i, color, f, oo) => {
      oo = oo || {};
      const b = B[i];
      if (!b) return null;
      const c = RING[color] || color, ew = oo.w || 6;
      if (!b.edgeEl) {
        b.edgeEl = D.mk("i", "dk-abs", b.el, { left: -3, top: -3, width: bw, height: h, border: `${ew}px solid ${c || C.ink}`, borderRadius: "4px", boxSizing: "border-box", zIndex: 5 });
        S.init(b.edgeEl, { autoAlpha: 0, transformOrigin: "50% 50%" });
        if (color == null) return b.edgeEl;
        if (!(f > 0)) S.init(b.edgeEl, { autoAlpha: 1 });
        else { S.set(b.edgeEl, f - 4, { autoAlpha: 1, scale: 1.04 }); S.to(b.edgeEl, f - 4, f, { scale: 1 }, "power3.out"); }
      } else if (color == null) S.set(b.edgeEl, f, { autoAlpha: 0 });
      else S.set(b.edgeEl, f, { autoAlpha: 1, borderColor: c });
      return b.edgeEl;
    };
    SS.underline = (i, word, f, oo) => {
      oo = oo || {};
      const b = B[i], l = b && b.lines[oo.line || 0];
      if (!l) { warn(`stageStrip: underline: no line ${oo.line || 0} in box ${i}`); return null; }
      let k = -1;
      for (let n = 0; n <= (oo.nth || 0); n++) { k = l.text.indexOf(word, k + 1); if (k < 0) break; }
      if (k < 0) { warn(`stageStrip: underline: "${word}" is not in "${l.text}"`); return null; }
      const mono = l.runs.length > 1 || (l.runs[0] && l.runs[0].f === "mono");
      const wOf = (t) => runW(mono ? faceRuns(t, true) : [{ t, f: "bold" }], l.size);
      const u = D.mk("i", "dk-abs", b.el, { left: Math.round(PAD + wOf(l.text.slice(0, k))), top: l.top + l.size + 6, width: Math.round(wOf(word)), height: 5, background: oo.color === "red" ? C.red : oo.color === "teal" ? C.stampTeal : C.ink, borderRadius: "2px", zIndex: 3 });
      if (f > 0) { S.init(u, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(u, f - 4, { autoAlpha: 1 }); S.to(u, f - 4, f, { scaleX: 1 }, "power2.out"); }
      return u;
    };
    SS.move = (f0, f1, oo) => {
      oo = oo || {};
      const nx = (oo.x != null ? oo.x : x + dx) - x, ny = (oo.y != null ? oo.y : y + dy) - y;
      S.to(g, f0, f1, { x: nx, y: ny }, oo.ease || "power2.inOut");
      if (oo.slotY != null && slots.length) {
        const ns = oo.slotY - (y + h + sg) - ny;
        slots.forEach((q) => S.to(q.el, f0, f1, { y: ns }, oo.ease || "power2.inOut"));
        sdy = ns;
      }
      dx = nx; dy = ny;
      SS.box = { x: x + dx, y: y + dy, w, h: SO ? Math.max(h, h + sg + sh + sdy) : h };
      return SS;
    };
    SS.boxBox = (i) => ({ x: x + dx + bx(i), y: y + dy, w: bw, h });
    SS.lineBox = (i, k) => { const l = B[i] && B[i].lines[k || 0]; return l && { x: x + dx + bx(i) + 3 + PAD, y: y + dy + 3 + l.top, w: Math.round(l.w), h: l.size }; };
    SS.slotBox = (i) => slots[i] && { x: x + dx + bx(i), y: y + dy + h + sg + sdy, w: bw, h: sh };
    SS.arrowBox = () => ({ x: x + dx + bx(0) + bw, y: y + dy + midY - 14, w: gap, h: 28 });
    return SS;
  });
})();

// ================================================================== 14. Added later: the wall of
// thumbnails and the result rows (a storyboard "Library needs" 1 and 4). Nothing above changes. Every text is 40 px
// or more and warns below that; mono text has ligatures off.
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const warn = (m) => console.warn("desk-extra: " + m);
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });
  const inWorld = (S, o) => !o.parent || o.hud;
  const ligOff = (el) => { el.style.fontVariantLigatures = "none"; el.style.fontFeatureSettings = '"liga" 0, "calt" 0'; return el; };
  // the k-th member of a run lands on f0 + floor(k / rate) (rate: so many a frame) or f0 + k · step; neither: all on f0
  const runAt = (f0, k, oo) => (oo && oo.step ? f0 + k * oo.step : oo && oo.rate ? f0 + Math.floor(k / oo.rate) : f0);
  // a pen wipe left → right on the text element itself, complete on f (n frames); hidden until f − n; f ≤ 0: there
  const write = (S, el, f, n) => {
    if (f <= 0) { S.init(el, { autoAlpha: 1 }); return; }
    S.init(el, { autoAlpha: 0 });
    S.set(el, f - n, { autoAlpha: 1, clipPath: "inset(-30% 100% -30% -2%)" });
    S.to(el, f - n, f, { clipPath: "inset(-30% -4% -30% -2%)" }, "none");
  };
  // a paper card wiped on over a dashed hollow box (the stage table's cells), complete on f
  const cardIn = (S, card, hollow, f, n) => {
    if (f <= 0) { S.init(card, { autoAlpha: 1 }); if (hollow) S.init(hollow, { autoAlpha: 0 }); return; }
    S.set(card, f - n, { autoAlpha: 1, clipPath: "inset(-20% 100% -20% -2%)" });
    S.to(card, f - n, f, { clipPath: "inset(-20% -4% -20% -2%)" }, "none");
    S.set(card, f, { clipPath: "none" });
    if (hollow) S.set(hollow, f, { autoAlpha: 0 });
  };
  // a coloured edge laid over a box's own edge, set down from k× in 4 frames (f ≤ 0: from frame 0); until: gone then
  const edgeOn = (S, el, f, until, k) => {
    S.init(el, { autoAlpha: 0, transformOrigin: "50% 50%" });
    if (f <= 0) S.init(el, { autoAlpha: 1 });
    else { S.set(el, f - 4, { autoAlpha: 1, scale: k || 1.04 }); S.to(el, f - 4, f, { scale: 1 }, "power3.out"); }
    if (until != null) S.set(el, until, { autoAlpha: 0 });
    return el;
  };

  // ------------------------------------------------------------------ the wall of thumbnails
  /* S.thumbWall({srcs, x: 63, y: 330, cols: 20, rows, cw: 84, ch: 47, gap: 6, dotSize: 18, parent, hidden, z: 12}) → W —
     every test frame as a bare thumbnail (cw × ch, cover-cropped, no border, a flat 3/4 shadow), in reading order, cols
     a row, gap px apart: 200 at the defaults is 20 × 10, x 63–1,857, y 330–854. Texture, nothing to read. srcs: one
     picture per cell (G.photos(ids, src_dir=…, width=168) in the build: 168 px wide is twice the cell). Visible from
     frame 0 unless hidden; in / out move the whole wall (in(f, "bottom"): it rises from the bottom edge).
     Per-cell states (cells: an index, a list of indices, or null = all; a run: {rate: n} n a frame, or {step: s}
     s frames apart, in list order; neither: all on f):
       deal(f0, {step: 2, dur: 3, dist: 12}) — rows drop in top to bottom, row r complete on f0 + r·step (every row is
         hidden until then)
       dim(cells, f, {to: 0.4, dur: 6, rate, step}) · undim(cells, f, {dur}) — the picture (with its dot) to `to`
       dots(cells, f, {color: "teal" | "red" | "grey" | "amber", rate, step}) — a dot (dotSize, 3 px ink edge) at the
         top right, set down from 1.6× in 2 frames; it dims with its picture. A cell's second dot changes colour.
       rings(cells, f, {color: "amber", rate, step}) — a 4 px ring on the cell's edge (3 px outside it), set down
         from 1.25× in 3 frames; it does not dim (a dimmed frame stays marked)
       edges(cells, f, {color: "teal", rate, step}) — a 4 px pale-teal edge inside the cell with a 2 px ink keyline
       clear("dots" | "rings" | "edges", cells, f) — takes those marks off on f
       tape(text, f, {how: "oversize", size: 40, face: "bold", h: 52, x, y}) → S.tape on the wall's top-left edge (its
         top 30 px above the wall, x the wall's left; it covers row 1's top 22 px under it), part of the wall (it leaves with it)
       cellBox(i) (world, at rest) · .cells [{cell, pic, dot, ring, edge}] · .rowEls · .n · .w · .h */
  D.def("thumbWall", function (S, o) {
    o = o || {};
    const srcs = o.srcs || [], cols = o.cols || 20, cw = o.cw || 84, ch = o.ch || 47, gap = o.gap != null ? o.gap : 6;
    const n = o.n || srcs.length || cols * (o.rows || 10), rows = o.rows || Math.ceil(n / cols), ds = o.dotSize || 18;
    const x = o.x != null ? o.x : 63, y = o.y != null ? o.y : 330;
    const W = cols * cw + (cols - 1) * gap, Hh = rows * ch + (rows - 1) * gap;
    if (n > cols * rows) warn(`thumbWall: ${n} pictures do not fit ${cols} × ${rows}`);
    if (srcs.length && srcs.length < n) warn(`thumbWall: ${srcs.length} pictures for ${n} cells`);
    if (inWorld(S, o) && (x < 40 || x + W > 1880 || y < 0 || y + Hh > 900)) warn(`thumbWall: x ${x}–${x + W}, y ${y}–${y + Hh}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: Hh, zIndex: o.z || 12 });
    const rowEls = [...Array(rows)].map((_, r) => D.mk("div", "dk-abs", g, { left: 0, top: r * (ch + gap), width: W, height: ch }));
    const cells = [...Array(n)].map((_, i) => {
      const r = Math.floor(i / cols), c = i % cols;
      const cell = D.mk("div", "dk-abs", rowEls[r], { left: c * (cw + gap), top: 0, width: cw, height: ch });
      const pic = D.mk("div", "dk-abs", cell, { left: 0, top: 0, width: cw, height: ch, background: C.ink, borderRadius: "2px", boxShadow: SH(3, 4), overflow: "hidden", zIndex: 1 });
      if (srcs[i]) { const im = D.mk("img", "dk-abs", pic, { left: 0, top: 0, width: cw, height: ch, objectFit: "cover" }); im.alt = ""; im.src = srcs[i]; }
      return { cell, pic, r, c, dot: null, ring: null, edge: null };
    });
    const Wl = Object.assign(H0(S, g, x, y, W, Hh, o), { w: W, h: Hh, n, cols, rows, cells, rowEls });
    const sel = (v) => (v == null ? [...Array(n).keys()] : Array.isArray(v) ? v : [v]).filter((i) => (cells[i] ? true : (warn(`thumbWall: no cell ${i}`), false)));
    Wl.cellBox = (i) => { const K = cells[i]; return K && { x: x + K.c * (cw + gap), y: y + K.r * (ch + gap), w: cw, h: ch }; };
    Wl.deal = (f0, oo) => {
      oo = oo || {};
      const step = oo.step || 2, dur = oo.dur || 3, dist = oo.dist == null ? 12 : oo.dist;
      rowEls.forEach((el, r) => {
        const f = f0 + r * step;
        if (f <= 0) return;
        S.init(el, { autoAlpha: 0 });
        S.set(el, f - dur, { autoAlpha: 1, y: -dist });
        S.to(el, f - dur, f, { y: 0 }, "power2.in");
      });
      return Wl;
    };
    Wl.dim = (which, f, oo) => {
      oo = oo || {};
      const to = oo.to == null ? 0.4 : oo.to, dur = oo.dur == null ? (oo.rate || oo.step ? 2 : 6) : oo.dur;
      sel(which).forEach((i, k) => {
        const fe = runAt(f, k, oo), el = cells[i].pic;
        if (fe <= 0) S.init(el, { opacity: to });
        else if (dur <= 0) S.set(el, fe, { opacity: to });
        else S.to(el, fe - dur, fe, { opacity: to }, "power1.out");
      });
      return Wl;
    };
    Wl.undim = (which, f, oo) => Wl.dim(which, f, Object.assign({}, oo, { to: 1 }));
    const COL = { teal: C.teal, red: C.red, grey: C.grey, amber: C.amber, ink: C.ink };
    // one mark element per cell and kind, made on its first call; later calls change its colour on f
    const marks = (key, make, k0, dur) => (which, f0, oo) => {
      oo = oo || {};
      const col = COL[oo.color] || oo.color || COL[make.color];
      sel(which).forEach((i, k) => {
        const K = cells[i], f = runAt(f0, k, oo);
        if (!K[key]) {
          K[key] = make(K, col);
          S.init(K[key], { autoAlpha: 0, transformOrigin: "50% 50%" });
          if (f <= 0) S.init(K[key], { autoAlpha: 1 });
          else { S.set(K[key], f - dur, { autoAlpha: 1, scale: k0 }); S.to(K[key], f - dur, f, { scale: 1 }, "power3.out"); }
        } else S.set(K[key], Math.max(0, f), Object.assign({ autoAlpha: 1 }, key === "dot" ? { backgroundColor: col } : { borderColor: col }));
      });
      return Wl;
    };
    const dotMk = (K, col) => D.mk("i", "dk-abs", K.pic, { left: cw - ds - 4, top: 4, width: ds, height: ds, borderRadius: "50%", border: `3px solid ${C.ink}`, boxSizing: "border-box", background: col, zIndex: 3 });
    dotMk.color = "teal";
    const ringMk = (K, col) => D.mk("i", "dk-abs", K.cell, { left: -3, top: -3, width: cw + 6, height: ch + 6, border: `4px solid ${col}`, borderRadius: "5px", boxSizing: "border-box", zIndex: 4 });
    ringMk.color = "amber";
    const edgeMk = (K, col) => D.mk("i", "dk-abs", K.cell, { left: 0, top: 0, width: cw, height: ch, border: `4px solid ${col}`, borderRadius: "2px", boxShadow: `0 0 0 2px ${C.ink}`, boxSizing: "border-box", zIndex: 5 });
    edgeMk.color = "teal";
    Wl.dots = marks("dot", dotMk, 1.6, 2);
    Wl.rings = marks("ring", ringMk, 1.25, 3);
    Wl.edges = marks("edge", edgeMk, 1.15, 3);
    Wl.clear = (kind, which, f) => {
      const key = { dots: "dot", rings: "ring", edges: "edge", dot: "dot", ring: "ring", edge: "edge" }[kind];
      if (!key) { warn(`thumbWall: clear("${kind}")`); return Wl; }
      sel(which).forEach((i) => { const el = cells[i][key]; if (el) S.set(el, Math.max(0, f), { autoAlpha: 0 }); });
      return Wl;
    };
    Wl.tape = (text, f, oo) => {
      oo = oo || {};
      const T = D.tape(S, { text, size: oo.size || 40, face: oo.face || "bold", h: oo.h || 52, tone: oo.tone, parent: g, x: oo.x != null ? oo.x - x : 0, y: oo.y != null ? oo.y - y : -30, z: 8, hidden: true });
      if ((oo.size || 40) < 40) warn("thumbWall: the tape is under 40 px");
      T.in(f, oo.how || "oversize");
      return T;
    };
    return Wl;
  });

  // ------------------------------------------------------------------ result rows: a label cell, five prints, a tally and a chip
  const RR_XS = [700, 896, 1092, 1288, 1484];
  // the row's geometry from its options (shared by S.resultRow and S.resultTable)
  const rrGeom = (o) => {
    const pw = o.pw || 150, np = o.n || (o.prints ? o.prints.length : 0) || 5;
    const xs = o.xs || (o.x0 != null ? [...Array(np)].map((_, k) => o.x0 + k * (o.pitch || pw + 46)) : RR_XS.slice(0, np));
    const ph = Math.round((pw * 864) / 1536), PW = pw + 34, PH = ph + 14 + 58 + 6;
    const x = o.x != null ? o.x : 50, lw = o.labelW || 630;
    const col = o.col === false || o.result ? null : Object.assign({ x: 1690, w: 190 }, typeof o.col === "object" ? o.col : {});
    const res = o.result ? Object.assign({ x: 1380, w: 480 }, typeof o.result === "object" ? o.result : {}) : null;
    const right = Math.max(x + lw, ...xs.map((v) => v + PW), col ? col.x + col.w : 0, res ? res.x + res.w : 0);
    return { pw, np, xs, PW, PH, x, lw, col, res, W: right - x };
  };
  /* S.resultRow({x: 50, y, labelW: 630, label, label2, labelSize: 44, label2Size: 40, prints: [{src, id}], pw: 150,
     xs: [700, 896, 1092, 1288, 1484] (or x0 + pitch), col: {x: 1690, w: 190} | false, result: {x: 1380, w: 480} | false,
     parent, hidden, z: 20}) → RR — one row of a search's top five: a label cell, five prints S.print({w: pw, label:
     false}) whose foot carries `#1`…`#5` (mono 40; prints[k].id overrides), and either the tally / chip column
     (tally mono 44 on top, chip Black 44 under it, both centred in the column) or a result cell (S11's re-check
     table: `result`). Every cell starts as a dashed hollow outline; the row is as tall as a print (w 150: 184 × 162;
     w 110: 144 × 140). (x, y) is the label cell's top-left (world px; a parent's px with parent). Give `label2` (even
     "") when a second line will print later: the label then sits where two lines are centred from the start.
     Methods (f ≤ 0: that state from frame 0, so a row can open "as an earlier scene left it"):
       labelIn(f, {text, dur: 12}) — the label cell turns paper and the label prints, complete on f
       label2In(f, {text, dur: 8}) — the second line (Bold 40, pencil grey) prints
       light(f, {until}) / unlight(f) — a 6 px amber edge on the label cell (the row under discussion)
       labelMark(word, f, {kind: "amber" | "ink", line: 0 | 1, until, nth}) — the highlighter behind a word of the
         label, or a 5 px ink underline under it
       deal(f0, {step: 3, how}) — print k is set down in its slot from 1.1× (6 frames), complete on f0 + k·step (the
         dashed slot goes as it lands; f0 ≤ 0: all five there from frame 0); 1.1× keeps clear of the next row's feet (a 36 px drop covered them)
       mark(k, "tick" | "cross", f) — a 40 px mark at print k's top right: a paper disc (3 px ink) with a stamp-teal
         tick or a red cross, hitting from 1.4× in 2 frames; a second mark replaces the first.
         marks(kinds, f0, step = 2) — one per print, left to right (null skips)
       foot(k, text, f, {mode: "after" | "replace", dur}) — the foot prints `text` after the rank (`#1 A`; mono when
         ASCII, else Bold 40) when it fits, else in place of it, centred (the rank goes on f − dur)
       grey(k, f, {to: 0.3}) — print k's picture greys (grayscale, opacity to) in 4 frames; its foot stays ink
       dim(ks, f, {to: 0.4, dur: 6}) · undim(ks, f, {dur: 6}) — whole prints step back and return (ks: k, list, null)
       amber(k, f) · plain(k, f) — the print's amber edge; pulse(k, f, k) · pulseRun(f0, step = 3)
       tally(text, f, {dur: 6}) — the tally tile prints (mono 44, 66 tall, text + 40 wide); tallyTap(f)
       chip(text, f, {edge, kind, tone, how: "oversize"}) → the chip (Black 44, 70 tall, text + 48 wide)
       result(text, f, {dur: 12}) — the result cell turns paper and prints `text` (Bold 44)
       labelBox() · printBox(k) · tallyBox() · chipBox() · resultBox() (world) · .prints (S.print handles) · .w .h */
  const MARK = { tick: [C.stampTeal, "M 9 21 L 17 29 L 31 11"], cross: [C.red, "M 11 11 L 29 29 M 29 11 L 11 29"] };
  const resultRow = (S, o, ox, oy) => {
    const G = rrGeom(o), { pw, np, xs, PW, PH, x, lw, col, res, W } = G, h = PH;
    const y = o.y || 0, ls = o.labelSize || 44, l2s = o.label2Size || 40;
    if (ls < 40 || l2s < 40) warn(`resultRow: text under 40 px (label ${ls}, line 2 ${l2s})`);
    if (inWorld(S, o) && (x < 40 || x + W > 1880 || y + h > 900)) warn(`resultRow: x ${x}–${x + W}, y to ${y + h}: keep 40 px from the sides and above y 900`);
    const g = ligOff(D.mk("div", "dk-abs", S.parent(o), { left: x, top: y, width: W, height: h, zIndex: o.z || 20 }));
    const RR = Object.assign(H0(S, g, x + ox, y + oy, W, h, o), { w: W, h, geom: G });
    const wx = (lx) => x + ox + lx, wy = y + oy;
    // the label cell
    const two = o.label2 !== undefined, blk = two ? ls + 14 + l2s : ls, t0 = Math.round((h - 6 - blk) / 2);
    const lHollow = D.mk("div", "dk-paper hollow", g, { left: 0, top: 0, width: lw, height: h, zIndex: 2 });
    const lCard = D.mk("div", "dk-paper", g, { left: 0, top: 0, width: lw, height: h, zIndex: 3 });
    S.init(lCard, { autoAlpha: 0 });
    const L1 = D.mk("div", "dk-txt dk-bold", lCard, { left: 24, top: t0, fontSize: ls, zIndex: 2 }, D.esc(o.label || ""));
    const L2 = two ? D.mk("div", "dk-txt dk-bold", lCard, { left: 24, top: t0 + ls + 14, fontSize: l2s, color: C.mute, zIndex: 2 }, D.esc(o.label2 || "")) : null;
    if (L2) S.init(L2, { autoAlpha: 0 });
    const fitL = (t, s) => { if (D.tw(t, s, "bold") > lw - 54) warn(`resultRow: "${t}" (${Math.round(D.tw(t, s, "bold"))} px at ${s}) is wider than the label cell (${lw - 54} px inside at labelW ${lw})`); };
    if (o.label) fitL(o.label, ls);
    if (o.label2) fitL(o.label2, l2s);
    RR.labelIn = (f, oo) => {
      oo = oo || {};
      if (oo.text != null) { L1.textContent = String(oo.text); fitL(String(oo.text), ls); }
      const n = oo.dur || 12;
      if (f <= 0) { cardIn(S, lCard, lHollow, 0); S.init(L1, { autoAlpha: 1 }); return RR; }
      cardIn(S, lCard, lHollow, f - Math.round(n / 2), Math.round(n / 2));
      write(S, L1, f, Math.round(n / 2));
      return RR;
    };
    RR.label2In = (f, oo) => {
      oo = oo || {};
      if (!L2) { warn("resultRow: label2In needs the label2 option (\"\" will do) when the row is made"); return RR; }
      if (oo.text != null) { L2.textContent = String(oo.text); fitL(String(oo.text), l2s); }
      write(S, L2, f, oo.dur || 8);
      return RR;
    };
    let lEdge = null;
    RR.light = (f, oo) => {
      oo = oo || {};
      if (!lEdge) lEdge = D.mk("i", "dk-abs", lCard, { left: -3, top: -3, width: lw, height: h, border: `6px solid ${C.amber}`, borderRadius: "8px", boxSizing: "border-box", zIndex: 5 });
      edgeOn(S, lEdge, f, oo.until);
      return RR;
    };
    RR.unlight = (f) => { if (lEdge) S.set(lEdge, f, { autoAlpha: 0 }); return RR; };
    RR.labelMark = (word, f, oo) => {
      oo = oo || {};
      const ln = oo.line || 0, el = ln ? L2 : L1, s = ln ? l2s : ls, t = el ? el.textContent : "";
      let i = -1;
      for (let c = 0; c <= (oo.nth || 0); c++) { i = t.indexOf(word, i + 1); if (i < 0) break; }
      if (i < 0) { warn(`resultRow: labelMark: "${word}" is not in "${t}"`); return null; }
      const x0 = 24 + D.tw(t.slice(0, i), s, "bold"), ww = D.tw(word, s, "bold"), y0 = t0 + (ln ? ls + 14 : 0);
      const m = (oo.kind || "amber") === "amber"
        ? D.mk("i", "dk-abs", lCard, { left: Math.round(x0 - 4), top: y0 - 6, width: Math.round(ww + 8), height: s + 12, background: C.amber, borderRadius: "4px", zIndex: 1 })
        : D.mk("i", "dk-abs", lCard, { left: Math.round(x0), top: y0 + s + 6, width: Math.round(ww), height: 5, background: C.ink, borderRadius: "2px", zIndex: 3 });
      if (f > 0) { S.init(m, { autoAlpha: 0, scaleX: 0, transformOrigin: "0 50%" }); S.set(m, f - 3, { autoAlpha: 1 }); S.to(m, f - 3, f, { scaleX: 1 }, "power2.out"); }
      if (oo.until != null) S.set(m, oo.until, { autoAlpha: 0 });
      return m;
    };
    // the prints and their slots
    const P = [...Array(np)].map((_, k) => {
      const it = (o.prints || [])[k] || {};
      const lx = xs[k] - x;
      const slot = D.mk("div", "dk-paper hollow", g, { left: lx, top: 0, width: PW, height: h, zIndex: 2 });
      if (!it.src) warn(`resultRow: print ${k} has no src`);
      const p = it.src ? D.print(S, { parent: g, src: it.src, px: it.px, id: it.id != null ? it.id : `#${k + 1}`, x: lx, y: 0, w: pw, label: false, hidden: true, z: 4 }) : null;
      if (p && p.h !== h) warn(`resultRow: print ${k} is ${p.h} tall, the row ${h}`);
      return { slot, p, lx, mark: null };
    });
    if (xs.some((v, k) => k && v < xs[k - 1] + PW + 8)) warn("resultRow: prints closer than 8 px");
    if (xs[0] < x + lw + 12) warn(`resultRow: the first print (x ${xs[0]}) runs into the label cell (to x ${x + lw})`);
    RR.prints = P.map((q) => q.p);
    const each = (ks, fn) => (ks == null ? P.map((_, k) => k) : Array.isArray(ks) ? ks : [ks]).forEach((k) => { if (P[k] && P[k].p) fn(P[k], k); else warn(`resultRow: no print ${k}`); });
    RR.deal = (f0, oo) => {
      oo = oo || {};
      const step = oo.step == null ? 3 : oo.step;
      P.forEach((q, k) => {
        if (!q.p) return;
        const f = f0 <= 0 ? 0 : f0 + k * step;   // f0 ≤ 0: every print there from frame 0
        if (f <= 0) { q.p.show(0); S.init(q.slot, { autoAlpha: 0 }); return; }
        if (oo.how && oo.how !== "oversize") q.p.in(f, oo.how); else q.p.in(f, "oversize", { dur: 6, scale: 1.1 });
        S.set(q.slot, f, { autoAlpha: 0 });
      });
      return RR;
    };
    RR.mark = (k, kind, f) => {
      each(k, (q) => {
        const [c, d] = MARK[kind] || MARK.tick, inner = PW - 6;
        if (q.mark) S.set(q.mark, Math.max(0, f), { autoAlpha: 0 });
        const el = D.mk("div", "dk-abs", q.p.el, { left: inner - 44, top: 4, width: 40, height: 40, borderRadius: "50%", background: C.paper, border: `3px solid ${C.ink}`, boxSizing: "border-box", boxShadow: SH(2, 3), zIndex: 9 },
          `<svg width="34" height="34" viewBox="0 0 40 40" style="position:absolute;left:0;top:0"><path d="${d}" fill="none" stroke="${c}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
        S.init(el, { autoAlpha: 0, transformOrigin: "50% 50%" });
        if (f <= 0) S.init(el, { autoAlpha: 1 });
        else { S.set(el, f - 2, { autoAlpha: 1, scale: 1.4 }); S.to(el, f - 2, f, { scale: 1 }, "power3.out"); }
        q.mark = el;
      });
      return RR;
    };
    RR.marks = (kinds, f0, step) => { (kinds || []).forEach((kd, k) => { if (kd) RR.mark(k, kd, f0 + k * (step == null ? 2 : step)); }); return RR; };
    RR.foot = (k, text, f, oo) => {
      oo = oo || {};
      each(k, (q) => {
        const t = String(text), is = 40, ascii = /^[\x20-\x7e]+$/.test(t), face = oo.face || (ascii ? "mono" : "bold");
        const id = q.p.idEl ? q.p.idEl.textContent : "", idW = id ? D.tw(id, is, "mono") : 0, sp = id ? D.tw(" ", is, "mono") : 0;
        const tw = D.tw(t, is, face), inner = PW - 6, top = q.p.idBox ? q.p.idBox.y - 3 : PH - 6 - 49;
        const after = oo.mode ? oo.mode === "after" : 14 + idW + sp + tw <= inner - 8;
        const n = oo.dur || (after ? 4 : 8);
        let el;
        if (after) el = D.mk("div", "dk-txt dk-" + face, q.p.el, { left: Math.round(14 + idW + sp), top, fontSize: is, color: C.ink, zIndex: 3 }, D.esc(t));
        else {
          if (tw > inner - 8) warn(`resultRow: the foot "${t}" (${Math.round(tw)} px) is wider than the print (${inner - 8} px)`);
          el = D.mk("div", "dk-txt dk-" + face, q.p.el, { left: Math.round((inner - tw) / 2), top, fontSize: is, color: C.ink, zIndex: 3 }, D.esc(t));
          if (q.p.idEl) { if (f <= 0) S.init(q.p.idEl, { autoAlpha: 0 }); else S.set(q.p.idEl, f - n, { autoAlpha: 0 }); }
        }
        write(S, el, f, n);
      });
      return RR;
    };
    RR.grey = (k, f, oo) => {
      oo = oo || {};
      each(k, (q) => {
        const el = q.p.photo.el, v = { opacity: oo.to == null ? 0.3 : oo.to, filter: "grayscale(1)" };
        if (f <= 0) S.init(el, v); else S.to(el, f - 4, f, v, "power1.out");
      });
      return RR;
    };
    RR.dim = (ks, f, oo) => {
      oo = oo || {};
      const v = { opacity: oo.to == null ? 0.4 : oo.to }, n = oo.dur || 6;
      each(ks, (q) => { if (f <= 0) S.init(q.p.el, v); else S.to(q.p.el, f - n, f, v, "power1.out"); });
      return RR;
    };
    RR.undim = (ks, f, oo) => RR.dim(ks, f, Object.assign({}, oo, { to: 1 }));
    RR.amber = (k, f) => { each(k, (q) => q.p.amber(f)); return RR; };
    RR.plain = (k, f) => { each(k, (q) => q.p.plain(f)); return RR; };
    RR.pulse = (k, f, kk) => { each(k, (q) => q.p.pulse(f, kk || 1.06)); return RR; };
    RR.pulseRun = (f0, step) => { P.forEach((q, k) => { if (q.p) q.p.pulse(f0 + k * (step == null ? 3 : step), 1.06); }); return RR; };
    // the tally / chip column
    let tallyEl = null, tallyG = null, chipH = null;
    const th = 66, chH = 70, colTop = Math.round((h - (th + 12 + chH)) / 2);
    RR.tally = (text, f, oo) => {
      oo = oo || {};
      if (!col) { warn("resultRow: tally needs the column (col)"); return RR; }
      const t = String(text), tw = Math.round(D.tw(t, 44, "mono") + 44 * 0.9);
      if (tw > col.w) warn(`resultRow: the tally "${t}" (${tw} px) is wider than the column (${col.w})`);
      tallyG = { x: col.x + Math.round((col.w - tw) / 2), y: colTop, w: tw, h: th };
      tallyEl = D.numTileEl(g, { text: t, size: 44, x: tallyG.x - x, y: colTop, w: tw, h: th, z: 5 }).el;
      if (f <= 0) return RR;
      const n = oo.dur || 6;
      S.init(tallyEl, { autoAlpha: 0 });
      S.set(tallyEl, f - n, { autoAlpha: 1, clipPath: "inset(0% 100% 0% 0%)" });
      S.to(tallyEl, f - n, f, { clipPath: "inset(0% 0% 0% 0%)" }, "none");
      return RR;
    };
    RR.tallyTap = (f, k) => {
      if (!tallyEl) return RR;
      S.to(tallyEl, f - 3, f, { scale: k || 1.1 }, "power2.out"); S.to(tallyEl, f, f + 5, { scale: 1 }, "power2.inOut");
      return RR;
    };
    RR.chip = (text, f, oo) => {
      oo = oo || {};
      if (!col) { warn("resultRow: chip needs the column (col)"); return null; }
      const t = String(text), cw = Math.round(D.tw(t, 44, oo.face || "black") + 44 * 1.1);
      if (cw > col.w) warn(`resultRow: the chip "${t}" (${cw} px) is wider than the column (${col.w})`);
      const cx = col.x + Math.round((col.w - cw) / 2), cy = colTop + th + 12;
      chipH = D.chip(S, { text: t, size: 44, face: oo.face, kind: oo.kind, tone: oo.tone, edge: oo.edge, parent: g, x: cx - x, y: cy, z: 5, hidden: f > 0 });
      chipH.box = { x: cx + ox, y: cy + wy, w: chipH.w, h: chipH.h };
      if (f > 0) chipH.in(f, oo.how || "oversize");
      return chipH;
    };
    // the result cell (S11's re-check table)
    let rCard = null, rText = null;
    const rHollow = res ? D.mk("div", "dk-paper hollow", g, { left: res.x - x, top: 0, width: res.w, height: h, zIndex: 2 }) : null;
    RR.result = (text, f, oo) => {
      oo = oo || {};
      if (!res) { warn("resultRow: result needs the result cell (result)"); return RR; }
      const t = String(text), s = oo.size || 44;
      if (D.tw(t, s, "bold") > res.w - 54) warn(`resultRow: the result "${t}" is wider than its cell (${res.w - 54} px inside)`);
      rCard = D.mk("div", "dk-paper", g, { left: res.x - x, top: 0, width: res.w, height: h, zIndex: 3 });
      rText = D.mk("div", "dk-txt dk-bold", rCard, { left: 24, top: Math.round((h - 6 - s) / 2), fontSize: s, zIndex: 2 }, D.esc(t));
      S.init(rCard, { autoAlpha: 0 });
      const n = oo.dur || 12;
      if (f <= 0) { cardIn(S, rCard, rHollow, 0); S.init(rText, { autoAlpha: 1 }); return RR; }
      cardIn(S, rCard, rHollow, f - Math.round(n / 2), Math.round(n / 2));
      write(S, rText, f, Math.round(n / 2));
      return RR;
    };
    RR.labelBox = () => ({ x: wx(0), y: wy, w: lw, h });
    RR.printBox = (k) => P[k] && { x: wx(P[k].lx), y: wy, w: PW, h };
    RR.tallyBox = () => tallyG && { x: tallyG.x + ox, y: wy + tallyG.y, w: tallyG.w, h: tallyG.h };
    RR.chipBox = () => chipH && chipH.box;
    RR.resultBox = () => res && { x: res.x + ox, y: wy, w: res.w, h };
    return RR;
  };
  D.def("resultRow", function (S, o) { return resultRow(S, o || {}, 0, 0); });
  /* S.resultTable({rows: [{label, label2, prints, …}], ys: [200, 375, 550, 725] | y + r · pitch (175), …the row options
     for all rows}) → T — rows of S.resultRow in one holder, so the table arrives and leaves as one (in(f, "top"),
     out(f, how), S.groupOut). A row's own options win over the shared ones. .rows (the rows' handles), row(r), .w .h */
  D.def("resultTable", function (S, o) {
    o = o || {};
    const rws = o.rows || [], pitch = o.pitch || 175;
    const ys = o.ys || rws.map((_, r) => (o.y || 200) + r * pitch);
    const geos = rws.map((rw) => rrGeom(Object.assign({}, o, rw)));
    const X0 = Math.min(...geos.map((q) => q.x)), Y0 = Math.min(...ys);
    const X1 = Math.max(...geos.map((q) => q.x + q.W)), Y1 = Math.max(...ys.map((v, r) => v + geos[r].PH));
    if (inWorld(S, o) && (X0 < 40 || X1 > 1880 || Y1 > 900)) warn(`resultTable: x ${X0}–${X1}, y to ${Y1}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: X0, top: Y0, width: X1 - X0, height: Y1 - Y0, zIndex: o.z || 20 });
    const shared = Object.assign({}, o);
    delete shared.rows; delete shared.ys; delete shared.hidden; delete shared.parent; delete shared.z; delete shared.y;
    const rows = rws.map((rw, r) => {
      const q = Object.assign({}, shared, rw);
      const lx = (q.x != null ? q.x : 50) - X0, xs = rrGeom(q).xs.map((v) => v - X0);
      return resultRow(S, Object.assign(q, { x: lx, xs, y: ys[r] - Y0, parent: g, col: q.col === false || q.result ? q.col : Object.assign({ x: 1690, w: 190 }, typeof q.col === "object" ? q.col : {}, { x: (q.col && q.col.x != null ? q.col.x : 1690) - X0 }), result: q.result ? Object.assign({ x: 1380, w: 480 }, typeof q.result === "object" ? q.result : {}, { x: ((q.result && q.result.x) != null ? q.result.x : 1380) - X0 }) : q.result }), X0, Y0);
    });
    const T = Object.assign(H0(S, g, X0, Y0, X1 - X0, Y1 - Y0, o), { rows, w: X1 - X0, h: Y1 - Y0 });
    T.row = (r) => rows[r];
    return T;
  });
})();

// ================================================================== 15. Added later: the grey source tab
// on its own and the column of parked tabs with their place chips (a storyboard "Library needs" 2 and 9). Nothing
// above changes. Every text is 40 px or more.
(function () {
  const D = window.Desk, C = D.C;
  const SH = (dx, dy) => `${dx}px ${dy}px 0 ${C.shadow}`;
  const warn = (m) => console.warn("desk-extra: " + m);
  const H0 = (S, el, x, y, w, h, o) => D.handle(S, el, { x, y, w, h }, { hidden: o && o.hidden });
  const inWorld = (S, o) => !o.parent || o.hud;
  ["greyTab", "tabColumn"].forEach((n) => { if ((D._comp || []).includes(n)) console.warn(`desk-extra: S.${n} exists already`); });
  // the page plate's grey source tab, the same box and text place as S.docPlate's own tab: Bold 40, 60 tall, text + 44
  const tabW = (t) => Math.round(D.tw(t, 40, "bold") + 44);
  const tabEl = (parent, left, top, t, z) => {
    const el = D.mk("div", "dk-abs", parent, { left, top, width: tabW(t), height: 60, background: C.grey, border: `3px solid ${C.ink}`, borderRadius: "8px", boxShadow: SH(4, 5), zIndex: z });
    D.mk("div", "dk-txt dk-bold", el, { left: 19, top: 7, fontSize: 40, zIndex: 2 }, D.esc(t));
    return el;
  };
  // one beat on an element (3 + 5 frames), peaking on f, as the stage table's tap
  const pulse = (S, el, f, k) => { S.to(el, f - 3, f, { scale: k || 1.1 }, "power2.out"); S.to(el, f, f + 5, { scale: 1 }, "power2.inOut"); };

  /* S.greyTab({text, x, y, parent, hud, hidden, z: 26}) → handle — the page plate's grey source tab on its own (a title
     tab, a closed 【數字】 tab, a tab on a code card's corner): grey ground (C.grey), 3 px ink edge, radius 8, shadow 4/5,
     Bold 40 ink text 22 px in; text + 44 wide, 60 tall, exactly the tab S.docPlate draws and toTab parks. (x, y) is its
     top-left. Arrives and leaves like any handle; snap(f) clicks it on (3 frames from 1.22×, as S.tag's snap). .w .h .text.
     Warns past the 40 px side margins or below y 900 on the mat. */
  D.def("greyTab", function (S, o) {
    o = o || {};
    const t = String(o.text || ""), w = tabW(t), x = o.x || 0, y = o.y || 0;
    if (inWorld(S, o) && !o.hud && (x < 40 || x + w > 1880 || y + 60 > 900)) warn(`greyTab: "${t.slice(0, 20)}…" at x ${x}–${x + w}, y to ${y + 60}: keep 40 px from the sides and above y 900`);
    const el = tabEl(S.parent(o), x, y, t, o.z || 26);
    const H = Object.assign(H0(S, el, x, y, w, 60, o), { w, h: 60, text: t });
    H.snap = (f) => { H.in(f, "oversize", { dur: 3, scale: 1.22 }); return H; };
    return H;
  });

  /* S.tabColumn({rows: [{tab, chip}], x: 60, y: 500, pitch: 76, gap: 16, chipTone: "teal", tabs: true, hideChips: false,
     parent, hidden, z: 26}) → handle — page plates parked as their grey source tabs in a column (S01's five, folded by
     toTab to (x, y + k · pitch)), each with a place chip (S.chip Black 40, 64 tall; chipTone "teal" pale teal, "grey",
     or null for paper) `gap` px past the tab's right end, centred on it (chip top = tab top − 2). One element, so
     in(f, "bottom") and out(f, "bottom") move the whole column rigidly (as S.groupOut would). tabs: false draws only the
     chips (a group whose tabs come from its own plates' toTab puts its chips at the same places).
       tap(k, f, {k: 1.1}) — chip k pulses (3 + 5 frames, peaking on f); tapRun(f0, step = 4) — every chip, top to bottom.
       chipsIn(f0, step = 4, {how: "oversize"}) — with hideChips: true the chips are hidden until they set down in turn,
         chip k complete on f0 + k · step.
     tabBox(k), chipBox(k) — world boxes at rest; .tabs (elements) .chips (S.chip handles) .w .h */
  D.def("tabColumn", function (S, o) {
    o = o || {};
    const rows = (o.rows || []).map((r) => (typeof r === "string" ? { tab: r } : r));
    const x = o.x == null ? 60 : o.x, y = o.y == null ? 500 : o.y, pitch = o.pitch || 76, gap = o.gap == null ? 16 : o.gap;
    const tone = o.chipTone === undefined ? "teal" : o.chipTone, showTabs = o.tabs !== false;
    if (pitch < 66) warn(`tabColumn: pitch ${pitch} leaves the 64 px chips touching`);
    const tws = rows.map((r) => tabW(r.tab || "")), cws = rows.map((r) => (r.chip ? Math.round(D.tw(r.chip, 40, "black") + 44) : 0));
    const W = Math.max(0, ...rows.map((r, k) => tws[k] + (r.chip ? gap + cws[k] : 0))), Hh = rows.length ? (rows.length - 1) * pitch + 64 : 0;
    if (inWorld(S, o) && (x < 40 || x + W > 1880 || y - 2 + Hh > 900)) warn(`tabColumn: x ${x}–${x + W}, y ${y - 2}–${y - 2 + Hh}: keep 40 px from the sides and above y 900`);
    const g = D.mk("div", "dk-abs", S.parent(o), { left: x, top: y - 2, width: W, height: Hh, zIndex: o.z || 26 });
    const tabs = rows.map((r, k) => (showTabs ? tabEl(g, 0, 2 + k * pitch, r.tab || "", 3) : null));
    const chips = rows.map((r, k) => (r.chip ? D.chip(S, { text: r.chip, x: tws[k] + gap, y: k * pitch, size: 40, face: "black", tone: tone || undefined, parent: g, hidden: !!o.hideChips, z: 4 }) : null));
    const C2 = Object.assign(H0(S, g, x, y - 2, W, Hh, o), { w: W, h: Hh, tabs, chips });
    C2.tap = (k, f, oo) => { const c = chips[k]; if (!c) { warn(`tabColumn: tap: row ${k} has no chip`); return C2; } pulse(S, c.el, f, oo && oo.k); return C2; };
    C2.tapRun = (f0, step) => { chips.forEach((c, k) => { if (c) pulse(S, c.el, f0 + k * (step == null ? 4 : step)); }); return C2; };
    C2.chipsIn = (f0, step, oo) => { oo = oo || {}; chips.forEach((c, k) => { if (c) c.in(f0 + k * (step == null ? 4 : step), oo.how || "oversize"); }); return C2; };
    C2.tabBox = (k) => rows[k] && { x, y: y + k * pitch, w: tws[k], h: 60 };
    C2.chipBox = (k) => rows[k] && rows[k].chip && { x: x + tws[k] + gap, y: y - 2 + k * pitch, w: cws[k], h: 64 };
    return C2;
  });
})();
