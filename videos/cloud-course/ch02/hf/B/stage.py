"""Unit 2 props and the demo stage (S06, continued by group C in S07–S09).

Two things live here, both returned as JavaScript for a scene file (each scene file is its own
composition, so every file that uses them includes them):

    import stage
    js = stage.props_js()                 # const K = {...}: the unit's props (no stage)
    js = stage.stage_js(state)            # K + the S06 demo stage, built in the state you name

props_js() defines `K` (call with the scene's `S`):
    K.svc(S, {kind, name, x, y, line, band, rep, pw, sign, plateSide, hidden, z})
        a service station of this unit: node on the line, picture above (rep > 1 = replica copies
        stacked behind + "×N" on the plate), ink sign plate below the node, and the data store
        (Bobo.pic("ledger"), 96 px) centred under the plate on a 3 px ink connector.
        .pop(f) .show(f) .slow(f) (yellow 慢 tab; f = null: already on) .curtain(f) (inside hidden)
        .sag(f0, f1) .unsag(f0, f1) .lean(f0, f1, a0, a1) .beat(f, s) (picture bounce peaking on f)
    K.booth(S, {x, base, plate, open, clock, limit, hand0, limitSize, z})
        the service window (API) of 付款服務: facade 220 × 248 standing on the line at `base`,
        roller shutter, sill, `API` plate on top, waiting clock on its top-left corner (10 s per turn),
        limit marker `5 秒`. .open(f) .close(f) .plateIn(f) .clockIn(f) .limitIn(f)
        .hand(f0, f1, s0, s1, ease) (clock hand in seconds; hold after) · .open0 {x0,x1,y0,y1} · .sillY
    K.card(S, {x, y, w, h, post, lines, size}) the rule card on its post: .in(f) .type(i, f0, f1) .full()
    K.note(S, {x, y, text, size}) the message slip (green band): .write(f0, f1)
    K.noteTok(Q, size) turns the queue token just added (S.queue) into a message slip
    K.stampOn(S, D, f, text) a stamp that lands ON 小單 at f and travels with it
    K.page(S, ph, name, html) an extra phone page; K.BUSY = the 付款忙碌中，請稍後再試 page
    K.reopen(S, ph, f) the menu page slides in afresh, landing on f
    K.chipBlue(S, o) a chip on the menu path's blue · K.job(S, {x, y}) 通知服務's job (a notification)

stage_js(state, props=True) builds the S06 stage in world px (2560 × 1440; the whole stage is
CAMS["whole"]) and binds `const ST = {...}`:
    ST.ph.L (下單, ink) · ST.ph.R (菜單, blue) · ST.svc.menu/spike/till/bell · ST.booth · ST.desk
    ST.Q (S.queue on the green line, head at 通知服務) · ST.ln.order/blue/green · ST.cnt.d/s (counter
    tiles left of 下單) · ST.board (HUD split-flap, or null) · ST.badge (示意) · ST.P (geometry below)
    ST.one (the blue `1 秒` chip) · ST.tick (the tick on the menu path) · ST.slowOrder(f) (order path
    訂單→付款 turns dashed, landing on f; S06 beat 6) · ST.s (arc lengths on ST.ln.order: spike, stack (front of the waiting stack), till) · ST.slot(k)
    (feet of the k-th waiting 小單 at the window, k = 0 front) · ST.danY (feet y on the order line)
state keys (all optional; defaults = S06's first settled frame):
    cam        camera at frame 0: a CAMS name or {cx, cy, z}                       default "whole"
    assemble   frame A on which the stage finishes assembling (lines draw by A - 14, stations pop
               from A - 24, their plates land A - 3 … A + 6, phones and desk arrive on A);
               None = everything already there at frame 0                         default None
    sliders    {menu|spike|till|bell: [at 0..1, "N 秒"]}                         default all [0.12, "1 秒"]
    slow       services carrying the yellow 慢 tab, e.g. ["till"]                  default []
    dashed     path stretches drawn slow (dashed): "order" (訂單→付款), "green" (訂單→通知),
               "greenTail" (only head of the queue → 通知服務)                       default []
    queue      cups waiting on the green line                                     default 3
    left       下單 phone: "cart" | "spin" (spinner on 送出訂單) | "busy" | "confirm" default "cart"
    right      菜單 phone page: "menu" | "confirm"                                 default "menu"
    counter    None, or the digit the counter tiles show ("8")                    default None
    clock      the waiting clock is on the window                                 default False
    limit      the `5 秒` limit marker is on the clock                            default False
    hand       clock hand in seconds at frame 0                                    default 0
    board      None, or the text on the HUD board ("逾時", "Vortex 茶鋪")         default None
    tabLeft    services whose 慢 tab hangs at the left of the sign (keeps it out of the
               bottom-right corner reserved for the brand mark), e.g. ["bell"]      default []
    demo       the 示意 badge is on (top-left)                                     default True
    window     "open" | "closed" (付款服務's shutter)                               default "open"
    menuTick   the tick on the menu path (S06 beat 6)                              default False
    chip1s     the blue `1 秒` chip beside the 菜單 phone is on (ST.one)            default False
    limitSize  type size of the `5 秒` limit marker, world px (S06 on uses 52: ≥ 38 px in
               whole-stage shots)                                                  default 36
    fold       frame on which 訂單服務's and 付款服務's ×3 copies fold into the front picture and
               the ×3 leaves their plates (S06's opening: the stage starts from S05's ×3)  default None
    off        scene-local frame of this file's frame 0 (procedural motion stays continuous across
               files of one scene)                                                default 0
"""
import json

# ----------------------------------------------------------------------------- geometry (world px)
P = {
    "W": 2560, "H": 1440,
    "rowY": 380,                        # order line (tangerine): 下單 → 訂單服務 → 付款服務
    "phL": [300, 500], "phR": [620, 500], "phH": 600, "phW": 287.5,   # phones: top-left corners, height, width
    "spike": [1150, 380], "till": [2160, 380], "bell": [1640, 920], "menu": [1150, 1180],
    "boothX": 1640,                     # booth (window) left edge; base on the order line
    "greenY": 920, "greenX": 1030,      # green: 訂單服務 → down → along y 920 → 通知服務
    "blueX": 764, "blueY": 1180,        # blue: 菜單 phone bottom → down → right → 菜單服務
    "desk": [2720, 140], "deskW": 700,  # control desk top-left (700 × 520), right of 付款服務 (outside the whole-stage shot)
    "cntX": 100, "cntY": [520, 740],    # counter tiles (digit, 秒) left of the 下單 phone
    "danH": 160,
    "sign": 66,                         # station plates (type px): ≥ 48 px on screen in the whole-stage shot
}
# every framing keeps each station, sign, ledger, tag and node whole or wholly out of frame
CAMS = {
    "whole": {"cx": 1385, "cy": 742, "z": 0.73},      # x 70–2700: the whole stage, the desk just outside
    "panel": {"cx": 2774, "cy": 400, "z": 1.29},      # the desk and 付款服務 side by side (the drag and its effect)
    "left": {"cx": 957, "cy": 626, "z": 0.9},         # phones … 通知服務 (right edge between 通知服務 and 付款服務)
    "right": {"cx": 560, "cy": 933, "z": 1.0},        # the 菜單 phone and its path
    "window": {"cx": 1838, "cy": 490, "z": 1.16},     # 訂單服務 … the window … 付款服務, the queue whole
    "leftEnd": {"cx": 793, "cy": 737, "z": 1.36},     # the 下單 phone at 76 % of frame height, its message 56 px
}
SVC = [("menu", "菜單服務", "blue", 1), ("spike", "訂單服務", "order", 1), ("till", "付款服務", "order", 1), ("bell", "通知服務", "green", 1)]


def compact(js):
    """Strip comment lines and join: keeps each scene file under the lint's line cap."""
    out = []
    for ln in js.splitlines():
        s = ln.strip()
        if not s or s.startswith("//"):
            continue
        out.append(s)
    return " ".join(out)


# ----------------------------------------------------------------------------- props (K)
PROPS = r"""
const K = (function () {
const B = Bobo, C = B.C, mk = B.mk, px = B.px, sv = B.sv;
const K = {};
const PH = 220 / 300;
K.store = function (S, pb, w) {
  w = w || 96; const h = Math.round(w * PH), gap = 20;
  const cn = mk("i", "bb-abs", pb, {left: "50%", top: "100%", width: "3px", height: gap + "px", marginLeft: "-1.5px", background: C.ink});
  const box = mk("div", "bb-pic", pb, {left: "50%", top: "calc(100% + " + gap + "px)", width: px(w), height: px(h), borderRadius: "12px"});
  S.init(box, {xPercent: -50});
  B.svgBox(box, B.pic("ledger"), "0 0 300 220", w - 6, h - 6, 0, 0);
  return {cn: cn, box: box};
};
K.svc = function (S, o) {
  const x = o.x, y = o.y, pw = o.pw || 220, ph = Math.round(pw * PH), r = 24, size = o.sign || 56, n = o.rep || 1, lc = B.col(o.line || "order");
  const wrap = mk("div", "bb-abs", S.parent(o), {zIndex: String(o.z == null ? 5 : o.z)});
  const pg = mk("div", "bb-abs", wrap);
  const pics = [];
  for (let i = n - 1; i >= 0; i--) {
    const p = mk("div", "bb-pic", pg, {left: px(x - pw / 2 + i * 14), top: px(y - r - 34 - ph - i * 14), width: px(pw), height: px(ph)});
    B.svgBox(p, B.pic(o.kind), "0 0 300 220", pw - 6, ph - 6, 0, 0);
    pics.unshift(p);
  }
  S.init(pg, {transformOrigin: x + "px " + (y - r - 34) + "px"});
  const ns = sv("svg", {class: "bb-svg", width: 2 * r + 24, height: 2 * r + 24, viewBox: -(r + 12) + " " + -(r + 12) + " " + (2 * r + 24) + " " + (2 * r + 24)}, wrap);
  ns.style.left = px(x - r - 12); ns.style.top = px(y - r - 12); ns.style.zIndex = "3";
  const node = sv("circle", {r: r, fill: "#FFFFFF", stroke: lc, "stroke-width": 8}, ns);
  const post = mk("i", "bb-post", wrap, {left: px(x - 1.5), top: px(y + r), height: "30px"});
  const left = o.plateSide === "left";
  const pb = mk("div", "bb-abs", wrap, {left: px(left ? x + 8 : x - 8), top: px(y + r + 30)});
  const plate = B.plateEl(pb, o.name, size, o.band || o.line || "order");
  plate.style.position = "relative";
  let xn = null;
  if (n > 1) { xn = mk("span", "bb-xn", plate); xn.textContent = "×" + n; }
  const store = K.store(S, pb, o.storeW);
  S.init(pb, left ? {xPercent: -100, transformOrigin: "50% 0%"} : {transformOrigin: "50% 0%"});
  const H = B.handle(S, wrap, {pics: pics, pg: pg, ns: ns, node: node, post: post, pb: pb, plate: plate, xn: xn, store: store, x: x, y: y, pw: pw, ph: ph, r: r, size: size});
  const parts = [ns, post, pb].concat(pics);
  if (o.hidden) S.init(parts, {opacity: 0});
  H.pop = function (f, pd) {
    B.arrive(S, ns, f, "pop", {dur: 8});
    pics.forEach(function (p, i) { B.arrive(S, p, f + 4 + 2 * (pics.length - 1 - i), "maskUp", {dur: 12}); });
    S.set(post, f + 2, {opacity: 1});
    B.arrive(S, pb, f + (pd || 10), "flip", {dur: 9});
    return H;
  };
  H.show = function (f) { S.set(parts, f, {opacity: 1}); return H; };
  H.slow = function (f) {
    const t = mk("div", "bb-tab", pb, {right: px(-size * 0.5), top: "100%", padding: px(size * 0.1) + " " + px(size * 0.24), fontSize: px(size)});
    t.textContent = "慢";
    if (f != null) B.arrive(S, t, f, "flip", {dur: 8});
    H.tab = t; return H;
  };
  H.fold = function (f, d) {
    d = d || 12;
    pics.forEach(function (p, i) { if (!i) return; S.tween(p, f - d, f, {x: 0, y: 0}, {x: -14 * i, y: 14 * i}, "power3.in"); S.set(p, f, {opacity: 0}); });
    if (xn) {
      S.init(xn, {display: "inline-block", overflow: "hidden", whiteSpace: "nowrap", verticalAlign: "top", maxWidth: px(size * 2), marginLeft: px(size * 0.35)});
      S.tween(xn, f - d, f - d / 2, {rotationX: 0}, {rotationX: 90}, "power2.in");
      S.tween(xn, f - d / 2, f, {maxWidth: px(size * 2), marginLeft: px(size * 0.35)}, {maxWidth: "0px", marginLeft: "0px"}, "power3.inOut");
    }
    return H;
  };
  H.beat = function (f, s) {
    S.tween(pg, f - 4, f, {scale: 1}, {scale: s || 1.06}, "power2.out");
    S.tween(pg, f, f + 9, {scale: s || 1.06}, {scale: 1}, "back.out(2)");
    return H;
  };
  H.sag = function (f0, f1) {
    S.tween(pg, f0, f1, {rotation: 0, scaleY: 1, scaleX: 1}, {rotation: -7, scaleY: 0.82, scaleX: 1.07}, "power2.inOut");
    S.tween(pb, f0, f1, {rotation: 0, y: 0}, {rotation: 5, y: 12}, "power2.inOut");
    return H;
  };
  H.unsag = function (f0, f1) {
    S.tween(pg, f0, f1, {rotation: -7, scaleY: 0.82, scaleX: 1.07}, {rotation: 0, scaleY: 1, scaleX: 1}, "back.out(1.7)");
    S.tween(pb, f0, f1, {rotation: 5, y: 12}, {rotation: 0, y: 0}, "back.out(1.7)");
    return H;
  };
  H.lean = function (f0, f1, a0, a1, e) { S.tween(pg, f0, f1, {rotation: a0}, {rotation: a1}, e || "power2.inOut"); return H; };
  H.curtain = function (f) {
    const drape = '<path d="M1.5 0 H110.5 V146 Q97 158 83 146 Q69 158 56 146 Q42 158 28 146 Q15 158 1.5 146 Z" fill="#C9A27E" stroke="#111827" stroke-width="3" stroke-linejoin="round"/><path d="M28 2 Q22 74 28 146 M56 2 Q61 74 56 146 M83 2 Q77 74 83 146" fill="none" stroke="#111827" stroke-width="3"/>';
    const panel = function (c, left) { const d = mk("div", "bb-abs", c, {left: left, top: "0px", width: "51%", height: "100%"}); const s = B.svgBox(d, drape, "0 0 112 160", 112, 160, 0, 0); s.setAttribute("preserveAspectRatio", "none"); s.style.width = "100%"; s.style.height = "100%"; return d; };
    pics.forEach(function (p) {
      const c = mk("div", "bb-abs", p, {left: "0px", top: "0px", width: "100%", height: "100%", zIndex: "3"});
      const L = panel(c, "0px"), R = panel(c, "49%");
      const v = mk("div", "bb-abs", c, {left: "0px", top: "0px", width: "100%", height: "18px", background: C.ink});
      if (f == null) return;
      S.init([L, R, v], {opacity: 0});
      S.set([L, R, v], f - 12, {opacity: 1});
      S.tween(L, f - 12, f, {xPercent: -100}, {xPercent: 0}, "power3.out");
      S.tween(R, f - 12, f, {xPercent: 100}, {xPercent: 0}, "power3.out");
      S.tween(v, f - 12, f - 5, {yPercent: -100}, {yPercent: 0}, "power3.out");
    });
    return H;
  };
  return H;
};
K.booth = function (S, o) {
  const x = o.x, base = o.base, w = 220, top = base - 260;
  const wrap = mk("div", "bb-abs", S.parent(o), {zIndex: String(o.z == null ? 6 : o.z)});
  const H = B.handle(S, wrap, {x: x, base: base, w: w, top: top});
  H.open0 = {x0: x + 40, x1: x + 180, y0: top + 60, y1: top + 210};
  H.sillY = top + 210;
  B.svgBox(wrap, '<rect x="1.5" y="1.5" width="217" height="245" rx="14" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' +
    '<rect x="40" y="60" width="140" height="150" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' +
    '<rect x="41.5" y="168" width="137" height="40.5" fill="#C9A27E"/><path d="M41.5 168 H178.5" stroke="#111827" stroke-width="3"/>' +
    '<path d="M62 168 L66 132 H84 L88 168 Z M134 168 L137 140 H153 L156 168 Z" fill="#FFFFFF" stroke="#111827" stroke-width="3" stroke-linejoin="round"/>' +
    '<rect x="14" y="210" width="192" height="14" rx="4" fill="#C9A27E" stroke="#111827" stroke-width="3"/>' +
    '<path d="M30 236 H190" stroke="#E5E7EB" stroke-width="6" stroke-linecap="round"/>', "0 0 220 248", 220, 248, x, top);
  const clip = mk("div", "bb-abs", wrap, {left: px(x + 41.5), top: px(top + 61.5), width: "137px", height: "147px", overflow: "hidden"});
  const sh = mk("div", "bb-abs", clip, {left: "0px", top: "0px", width: "137px", height: "147px", background: "#FFFFFF"});
  B.svgBox(sh, '<path d="M0 21 H137 M0 42 H137 M0 63 H137 M0 84 H137 M0 105 H137 M0 126 H137" stroke="#111827" stroke-width="3"/><rect x="48" y="132" width="41" height="9" rx="4" fill="#111827"/>', "0 0 137 147", 137, 147, 0, 0);
  mk("div", "bb-abs", wrap, {left: px(x + 30), top: px(top + 40), width: "160px", height: "21px", background: C.ink, borderRadius: "6px"});
  H.shutter = sh;
  if (o.open) S.init(sh, {yPercent: -100});
  H.open = function (f, d) { d = d || 16; S.tween(sh, f - d, f, {yPercent: 0}, {yPercent: -100}, "power2.inOut"); return H; };
  H.close = function (f, d) { d = d || 9; S.tween(sh, f - d, f, {yPercent: -100}, {yPercent: 0}, "power3.in"); return H; };
  const pbx = mk("div", "bb-abs", wrap, {left: px(x + w / 2), top: px(top - 84)});
  const pl = B.plateEl(pbx, "API", 56, "order"); pl.style.position = "relative";
  S.init(pbx, {xPercent: -50, opacity: o.plate ? 1 : 0});
  H.plate = pbx;
  H.plateIn = function (f) { B.arrive(S, pbx, f, "flip", {dur: 9}); return H; };
  H.plateShow = function (f) { S.set(pbx, f, {opacity: 1}); return H; };
  const cx = x - 34, cy = top - 30;
  H.cpt = {x: cx, y: cy};
  let ticks = "";
  for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, r0 = i % 5 ? 36 : 29; ticks += '<path d="M' + (Math.sin(a) * r0).toFixed(1) + " " + (-Math.cos(a) * r0).toFixed(1) + " L" + (Math.sin(a) * 41).toFixed(1) + " " + (-Math.cos(a) * 41).toFixed(1) + '" stroke="#111827" stroke-width="' + (i % 5 ? 3 : 5) + '" stroke-linecap="round"/>'; }
  const ck = B.svgBox(wrap, '<rect x="-8" y="-58" width="16" height="12" rx="3" fill="#111827"/><circle r="46" fill="#FFFFFF" stroke="#111827" stroke-width="3"/>' + ticks +
    '<path class="k-hand" d="M0 6 V-33" stroke="#111827" stroke-width="6" stroke-linecap="round"/><circle r="6" fill="#FFD100" stroke="#111827" stroke-width="3"/>', "-60 -60 120 120", 120, 120, cx - 60, cy - 60);
  ck.style.zIndex = "2";
  const hand = ck.querySelector(".k-hand");
  S.init(ck, {opacity: o.clock ? 1 : 0, transformOrigin: "60px 60px"});
  H.clock = ck;
  H.clockIn = function (f) { B.arrive(S, ck, f, "pop", {dur: 8}); return H; };
  H.clockBeat = function (f) { S.tween(ck, f - 3, f, {scale: 1}, {scale: 1.12}, "power2.out"); S.tween(ck, f, f + 8, {scale: 1.12}, {scale: 1}, "back.out(2)"); return H; };
  const segs = [];
  H.hand = function (f0, f1, s0, s1, e) { segs.push([f0, f1, s0, s1, e || "none"]); segs.sort(function (a, b) { return a[0] - b[0]; }); return H; };
  S.each(function (f) {
    let s = o.hand0 || 0;
    for (const g of segs) { if (f < g[0]) break; s = f >= g[1] ? g[3] : B.lerp(g[2], g[3], B.ease(g[4])((f - g[0]) / Math.max(1, g[1] - g[0]))); }
    hand.setAttribute("transform", "rotate(" + (s * 36).toFixed(2) + ")");
  });
  const lm = mk("div", "bb-abs", wrap, {left: px(cx), top: px(cy + 30), zIndex: "3"});
  B.svgBox(lm, '<path d="M0 0 L11 19 L-11 19 Z" fill="#111827"/><path d="M0 18 V30" stroke="#111827" stroke-width="3"/>', "-12 0 24 32", 24, 32, -12, 0);
  const ls = o.limitSize || 36;
  const tg = mk("div", "bb-tag", lm, {left: "0px", top: "30px", fontSize: px(ls), padding: px(ls * 7 / 36) + " " + px(ls / 3)});
  tg.textContent = "5 秒";
  S.init(tg, {xPercent: -50});
  S.init(lm, {opacity: o.limit ? 1 : 0});
  H.limit = lm;
  H.limitIn = function (f) { B.arrive(S, lm, f, "drop", {dist: 110}); return H; };
  return H;
};
K.card = function (S, o) {
  const size = o.size || 30, w = o.w, h = o.h;
  const wrap = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), zIndex: String(o.z == null ? 6 : o.z)});
  const post = mk("i", "bb-abs", wrap, {left: px(w / 2 - 5), top: px(h - 6), width: "10px", height: px(o.post + 6), background: C.ink, borderRadius: "3px"});
  const card = mk("div", "bb-abs", wrap, {left: "0px", top: "0px", width: px(w), height: px(h), background: "#FFFFFF", border: "3px solid " + C.ink, borderRadius: "14px"});
  [16, w - 26].forEach(function (cx) { mk("i", "bb-abs", card, {left: px(cx), top: "10px", width: "10px", height: "10px", borderRadius: "5px", background: C.ink}); });
  const L = o.lines.map(function (t, i) {
    const l = mk("div", "bb-abs", card, {left: "22px", top: px(36 + i * size * 1.7), fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: C.ink});
    return Array.from(t).map(function (ch, j) { const s = mk("span", "", l); s.textContent = ch; if (j < 3) s.style.fontWeight = "900"; return s; });
  });
  const H = B.handle(S, wrap, {card: card, post: post, lines: L});
  H.in = function (f) { B.arrive(S, post, f - 5, "maskUp", {dur: 7}); B.arrive(S, card, f, "flipUp", {dur: 10}); return H; };
  H.type = function (i, f0, f1) { const sp = L[i]; S.init(sp, {opacity: 0}); sp.forEach(function (s, j) { S.set(s, Math.round(B.lerp(f0, f1, j / Math.max(1, sp.length - 1))), {opacity: 1}); }); return H; };
  return H;
};
K.note = function (S, o) {
  const size = o.size || 34;
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), padding: px(size * 0.75) + " " + px(size * 0.5) + " " + px(size * 0.45), background: "#FFFFFF", border: "3px solid " + C.ink, borderRadius: "8px", overflow: "hidden", fontSize: px(size), fontWeight: "700", lineHeight: "1", whiteSpace: "nowrap", color: C.ink, zIndex: String(o.z == null ? 9 : o.z)});
  mk("i", "bb-abs", el, {left: "0px", top: "0px", width: "100%", height: px(size * 0.36), background: B.col(o.band || "green"), borderBottom: "3px solid " + C.ink});
  const sp = Array.from(o.text).map(function (ch) { const s = mk("span", "", el); s.textContent = ch; return s; });
  const H = B.handle(S, el, {spans: sp});
  H.write = function (f0, f1) { B.arrive(S, el, f0 + 6, "maskDown", {dur: 6}); S.init(sp, {opacity: 0}); sp.forEach(function (s, j) { S.set(s, Math.round(B.lerp(f0 + 7, f1, j / Math.max(1, sp.length - 1))), {opacity: 1}); }); return H; };
  return H;
};
K.NOTE = '<g stroke="#111827" stroke-width="3" stroke-linejoin="round"><rect x="-24" y="-24" width="48" height="52" rx="5" fill="#FFFFFF"/><path d="M-24 -19 Q-24 -24 -19 -24 H19 Q24 -24 24 -19 V-12 H-24 Z" fill="#00A651"/><path d="M-14 2 H14 M-14 14 H6" fill="none"/></g>';
K.noteTok = function (Q, size) { const t = Q.toks[Q.toks.length - 1]; t.el.innerHTML = ""; B.svgBox(t.el, K.NOTE, "-32 -32 64 64", size || 72, size || 72, 0, 0); return t; };
K.stampOn = function (S, D, f, text, still) {
  const el = mk("div", "bb-stamp", D.el, {left: "100px", top: "118px", fontSize: "36px", padding: "5px 9px", color: C.ink, zIndex: "4", background: "#FFFFFF"});
  el.textContent = text;
  S.init(el, {xPercent: -50, yPercent: -50, rotation: -12, opacity: 0});
  if (still) { S.init(el, {opacity: 1}); return el; }
  S.set(el, f, {opacity: 1});
  S.tween(el, f, f + 5, {scale: 1.3}, {scale: 1}, "power3.out");
  return el;
};
K.page = function (S, ph, name, html) {
  const scr = ph.pages.cart.parentNode;
  const p = mk("div", "ph-page", scr, {top: "140px", width: "420px", height: "670px"});
  p.innerHTML = html; S.init(p, {opacity: 0}); ph.pages[name] = p; return p;
};
K.BUSY = '<svg style="position:absolute;left:130px;top:60px" width="160" height="160" viewBox="-32 -32 64 64">' + B.glyphSvg("clock") + '</svg>' +
  '<div class="ph-t" style="left:0px;top:256px;width:420px;text-align:center;font-size:66px;font-weight:900;color:#111827">付款忙碌中，</div>' +
  '<div class="ph-t" style="left:0px;top:346px;width:420px;text-align:center;font-size:66px;font-weight:900;color:#111827">請稍後再試</div>';
K.reopen = function (S, ph, f, d) {
  d = d || 9;
  const src = ph.pages.menu, p = src.cloneNode(true), under = ph.menuTop || src;
  src.parentNode.appendChild(p);
  S.init(p, {opacity: 0, x: 0});
  S.set(p, f - d, {opacity: 1});
  S.tween(p, f - d, f, {x: 420}, {x: 0}, "power3.out");
  // once the fresh page covers it, the old one goes (stacked copies would thicken the type)
  S.set(under, f, {opacity: 0});
  ph.menuTop = p;
  return p;
};
K.chipBlue = function (S, o) { const c = S.chip(Object.assign({kind: "ink"}, o)); c.el.style.background = C.blue; c.el.style.color = "#FFFFFF"; return c; };
K.job = function (S, o) {
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), width: "176px", height: "70px", background: "#FFFFFF", border: "3px solid " + C.ink, borderRadius: "16px", zIndex: String(o.z == null ? 7 : o.z)});
  B.svgBox(el, B.glyphSvg("bell"), "-32 -32 64 64", 52, 52, 10, 6);
  mk("i", "bb-abs", el, {left: "74px", top: "18px", width: "80px", height: "9px", borderRadius: "5px", background: C.ink});
  mk("i", "bb-abs", el, {left: "74px", top: "38px", width: "56px", height: "9px", borderRadius: "5px", background: C.rule});
  return B.handle(S, el);
};
return K;
})();
"""


def props_js():
    """JavaScript defining `K` (the unit's props). Include once per scene file."""
    return compact(PROPS)


# ----------------------------------------------------------------------------- the stage (ST)
STAGE = r"""
const ST = (function () {
const B = Bobo, P = @P@, X = @STATE@, A = X.assemble, OFF = X.off || 0;
const on = (f) => A == null ? null : f;
S.future({x0: -500, y0: -400, x1: 3100, y1: 1900, seed: 26, n: 17});
const ST = {P: P};
const R = P.rowY;
const ln = {
  order: S.line({pts: [[P.phL[0] + P.phW / 2, P.phL[1]], [P.phL[0] + P.phW / 2, R], [P.till[0], R]], r: 70, z: 2}),
  green: S.line({pts: [P.spike, [P.greenX, R + (P.spike[0] - P.greenX)], [P.greenX, P.greenY], P.bell], r: 70, color: "green", z: 2}),
  blue: S.line({pts: [[P.blueX, P.phR[1] + P.phH], [P.blueX, P.blueY], P.menu], r: 70, color: "blue", z: 2})
};
ST.ln = ln;
ST.s = {spike: ln.order.sOf(P.spike), till: ln.order.sOf(P.till), booth: ln.order.sOf([P.boothX, R])};
ST.danY = R - 12;
ST.slot = (k) => ({x: P.boothX - 52 - 66 * k, y: R - 12});
if (A == null) { ln.order.full(0); ln.green.full(0); ln.blue.full(0); }
else { ln.order.draw(A - 30, A - 14); ln.green.draw(A - 22, A - 6); ln.blue.draw(A - 26, A - 12); }
ST.slowOrder = (f) => ln.order.slow(f, {s0: ST.s.spike + 34, s1: ST.s.till - 34});
if (X.dashed.indexOf("order") >= 0) ST.slowOrder(0.01);
if (X.dashed.indexOf("green") >= 0) ln.green.slow(0.01, {s0: 30, s1: ln.green.L - 30});
// greenTail: only the stretch from the head of the queue to 通知服務 is slow (the hand-off itself is not)
ST.slowGreenTail = (f) => ln.green.slow(f, {s0: ln.green.L - 170, s1: ln.green.L - 26});
if (X.dashed.indexOf("greenTail") >= 0) ST.slowGreenTail(0.01);
const sv = {};
@SVC@.forEach(function (d, i) {
  const k = d[0];
  const folds = X.fold != null && (k === "spike" || k === "till");
  sv[k] = K.svc(S, {kind: k, name: d[1], x: P[k][0], y: P[k][1], line: d[2], rep: folds ? 3 : d[3], sign: P.sign, hidden: A != null, z: 5});
  if (A != null) sv[k].pop(A - 24 + 4 * i, 21 - i);
  if (folds) sv[k].fold(X.fold);
  if (X.slow.indexOf(k) >= 0) sv[k].slow(null);
  if ((X.tabLeft || []).indexOf(k) >= 0 && sv[k].tab) { sv[k].tab.style.right = "auto"; sv[k].tab.style.left = B.px(-60); }
});
ST.svc = sv;
const bo = K.booth(S, {x: P.boothX, base: R, plate: true, open: X.window !== "closed", clock: X.clock, limit: X.limit, hand0: X.hand, limitSize: X.limitSize, z: 6});
if (A != null) { S.init(bo.el, {opacity: 0}); S.set(bo.el, A - 12, {opacity: 1}); S.tween(bo.el, A - 12, A, {clipPath: "inset(" + R + "px -4000px -2000px -4000px)"}, {clipPath: "inset(-2000px -4000px -2000px -4000px)"}, "power3.out"); S.set(bo.el, A + 1, {clipPath: "none"}); }
ST.booth = bo;
const Q = S.queue({line: ln.green, s: ln.green.L - 210, gap: 78});
ST.qHead = ln.green.L - 210;
for (let i = 0; i < X.queue; i++) { Q.add(A == null ? -40 + i : A + 2 + 3 * i); }
ST.Q = Q;
const dk = S.desk({x: P.desk[0], y: P.desk[1], w: P.deskW, z: 6, rows: @SVC@.map(function (d) { const v = X.sliders[d[0]] || [0.12, "1 秒"]; return {name: d[1], val: v[1], at: v[0]}; })});
if (A != null) dk.in(A, "flipUp", {dur: 12});
ST.desk = dk;
const ph = {
  L: S.phone({x: P.phL[0], y: P.phL[1], h: P.phH, screen: X.left === "confirm" ? "confirm" : "cart", z: 7}),
  R: S.phone({x: P.phR[0], y: P.phR[1], h: P.phH, screen: X.right, body: "blue", z: 7})
};
K.page(S, ph.L, "busy", K.BUSY);
if (X.left === "busy") ph.L.show("busy", 0, "cut");
if (X.left === "spin") { const sp = ph.L.parts["cart.spinner"], lab = ph.L.parts["cart.label"]; S.init(lab, {opacity: 0}); S.init(sp, {opacity: 1}); S.each(function (f) { sp.style.transform = "rotate(" + (((f + OFF) * 12) % 360).toFixed(1) + "deg)"; }); }
if (A != null) { ph.L.in(A - 2, "bottom", {dist: 900, dur: 16}); ph.R.in(A + 2, "bottom", {dist: 900, dur: 16}); }
ST.ph = ph;
const cd = S.board({x: P.cntX, y: P.cntY[0], cols: 1, g: 84, idle: [X.counter || "1"], badge: false, hang: false, z: 6});
const cs = S.board({x: P.cntX, y: P.cntY[1], cols: 1, g: 84, idle: ["秒"], badge: false, hang: false, z: 6});
if (!X.counter) { cd.hide(); cs.hide(); }
ST.cnt = {d: cd, s: cs};
ST.tick = S.tick({x: (P.blueX + P.menu[0]) / 2, y: P.blueY, size: 76, z: 8});
if (X.menuTick) { ST.tick.show(); S.init(ST.tick.el.querySelector("path"), {attr: {"stroke-dashoffset": 0}}); } else ST.tick.hide();
ST.one = K.chipBlue(S, {text: "1 秒", x: 810, y: 990, size: 50, z: 9});
if (!X.chip1s) ST.one.hide();
ST.board = null;
if (X.board) ST.board = S.board({hud: true, x: 1100, y: 34, cols: 6, g: 72, idle: [X.board === "逾時" ? "  逾時  " : X.board], z: 8});
ST.badge = S.demo();
if (X.demo) { if (A != null) ST.badge.in(A, "flip"); else ST.badge.show(); } else ST.badge.hide();
return ST;
})();
"""


def stage_js(state=None, props=True):
    """JavaScript that builds the demo stage in `state` (see the module docstring) and binds ST.
    Put it at the top of a scene's JS; set the camera with S.cam.cut(0, CAMS[...]) or state["cam"]."""
    X = {"assemble": None, "sliders": {}, "slow": [], "dashed": [], "queue": 3, "left": "cart", "right": "menu",
         "counter": None, "clock": False, "limit": False, "hand": 0, "board": None, "demo": True, "window": "open",
         "menuTick": False, "chip1s": False, "limitSize": 36, "off": 0, "cam": "whole", "fold": None, "tabLeft": []}
    X.update(state or {})
    cam = CAMS[X["cam"]] if isinstance(X["cam"], str) else X["cam"]
    js = (STAGE.replace("@P@", json.dumps(P)).replace("@STATE@", json.dumps(X, ensure_ascii=False))
          .replace("@SVC@", json.dumps(SVC, ensure_ascii=False)))
    js += "S.cam.cut(0, " + json.dumps(cam) + ");\n"
    return (props_js() + "\n" if props else "") + compact(js)
