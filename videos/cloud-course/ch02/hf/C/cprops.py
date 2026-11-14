"""Group C props (S07–S09), returned as JavaScript defining `KC`. Same line language as group B's
props (ch02/hf/B/stage.py): 3 px ink, flat fills, no shading. Call with the scene's `S`.

    KC.banner(S, phone, text)        a notification banner inside a phone screen (48 px type): .drop(f)
    KC.lateTag(S, {x, y, text, size}) a yellow status tab (the 慢 language) in world px: .in(f, "flip")
    KC.priceTag(S, {x, y, w, h, header, rows})   the 代價 tag (HUD): .unroll(f) .fill(i, f) .roll(f)
    KC.lens(S, {r})                  the lens (unit 1's look: white glass, heavy ink ring, ink handle)
                                     with a mini 小單 inside: .track(segs) .pos(f) (for S.cam.follow)
    KC.deploy(S, {x, y})             a 上線 control with its small dashboard: .el .btn .dash .bars
    KC.machine(S, {x, y, w})         a machine (server box with a tray): .el
    KC.team(S, {x, y})               three tea-shop staff figures standing on a ground line
    KC.laptop(S, {x, y}) / KC.server(S, {x, y})   .tick(f) (flourish) .shine(f) / .cross(f)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B"))
import stage  # noqa: E402

KC = r"""
const KC = (function () {
const B = Bobo, C = B.C, mk = B.mk, px = B.px;
const KC = {};
KC.banner = function (S, ph, text) {
  const scr = ph.pages.cart.parentNode;
  const bn = mk("div", "bb-abs", scr, {left: "14px", top: "22px", width: "392px", height: "122px", background: "#FFFFFF", border: "4px solid " + C.ink, borderRadius: "26px", zIndex: "7"});
  B.svgBox(bn, B.glyphSvg("bell"), "-32 -32 64 64", 70, 70, 14, 22);
  const t = mk("div", "ph-t", bn, {left: "98px", top: "34px", fontSize: "48px", fontWeight: "900", color: C.ink}); t.textContent = text;
  S.init(bn, {opacity: 0});
  const H = B.handle(S, bn);
  H.drop = function (f) { B.arrive(S, bn, f, "top", {dist: 220, dur: 12}); return H; };
  return H;
};
KC.lateTag = function (S, o) {
  const size = o.size || 52;
  const el = mk("div", "bb-tab", S.parent(o), {left: px(o.x), top: px(o.y), padding: px(size * 0.14) + " " + px(size * 0.3), fontSize: px(size), borderRadius: "10px", whiteSpace: "nowrap", zIndex: String(o.z == null ? 9 : o.z)});
  el.textContent = o.text;
  return B.handle(S, el);
};
KC.priceTag = function (S, o) {
  const w = o.w, h = o.h;
  const wrap = mk("div", "bb-abs", S.hud, {left: px(o.x), top: px(o.y), width: px(w), height: px(h), zIndex: "35"});
  const str = mk("i", "bb-abs", S.hud, {left: px(o.x + w / 2 - 1.5), top: "0px", width: "3px", height: px(o.y + 64), background: C.ink, zIndex: "34"});
  B.svgBox(wrap, '<path d="M14 92 L' + (w / 2) + ' 6 L' + (w - 14) + ' 92 V' + (h - 18) + ' Q' + (w - 14) + ' ' + (h - 4) + ' ' + (w - 28) + ' ' + (h - 4) + ' H28 Q14 ' + (h - 4) + ' 14 ' + (h - 18) + ' Z" fill="#FFFFFF" stroke="#111827" stroke-width="4" stroke-linejoin="round"/>' +
    '<circle cx="' + (w / 2) + '" cy="64" r="15" fill="#FAFAF7" stroke="#111827" stroke-width="4"/>', "0 0 " + w + " " + h, w, h, 0, 0);
  const band = mk("div", "bb-abs", wrap, {left: "14px", top: "110px", width: px(w - 28), height: "150px", background: C.ink});
  const hd = mk("div", "bb-abs", wrap, {left: "0px", top: "128px", width: px(w), textAlign: "center", fontSize: "104px", fontWeight: "900", lineHeight: "1", color: "#FFFFFF", whiteSpace: "nowrap"});
  hd.textContent = o.header;
  const rows = o.rows.map(function (t, i) {
    const y = 310 + i * 230;
    const bd = mk("div", "bb-step", wrap, {left: "34px", top: px(y + 10), width: "76px", height: "76px", fontSize: "42px"}); bd.textContent = String(i + 1);
    mk("i", "bb-abs", wrap, {left: "128px", top: px(y + 104), width: px(w - 160), height: "4px", background: C.ink2, borderRadius: "2px"});
    const l = mk("div", "bb-abs", wrap, {left: "130px", top: px(y + 4), fontSize: "92px", fontWeight: "900", lineHeight: "1", color: C.ink, whiteSpace: "nowrap"});
    const sp = Array.from(t).map(function (ch) { const s = mk("span", "", l); s.textContent = ch; s.style.display = "inline-block"; return s; });
    S.init(sp, {opacity: 0});
    return {badge: bd, spans: sp};
  });
  const H = B.handle(S, wrap, {rows: rows, string: str});
  H.unroll = function (f) {
    B.arrive(S, str, f - 8, "maskDown", {dur: 8});
    S.init(wrap, {opacity: 0}); S.set(wrap, f - 14, {opacity: 1});
    S.tween(wrap, f - 14, f, {clipPath: "inset(0px 0px 100% 0px)"}, {clipPath: "inset(0px 0px 0% 0px)"}, "power3.out");
    S.init(hd, {opacity: 0}); B.arrive(S, hd, f + 4, "flip", {dur: 9});
    rows.forEach(function (r, i) { B.arrive(S, r.badge, f + 8 + 4 * i, "drop", {dist: 60}); });
    return H;
  };
  // rides sideways (dx < 0: mostly off the left edge, its row text still in frame), string and all
  H.aside = function (f0, f1, dx) { S.tween([wrap, str], f0, f1, {x: 0}, {x: dx}, "power2.inOut"); return H; };
  // slides sideways, string and all, from x0 to x1 (x1 = -440: wholly out of the frame at the left)
  H.slide = function (f0, f1, x0, x1) { S.tween([wrap, str], f0, f1, {x: x0}, {x: x1}, "power2.inOut"); return H; };
  H.fill = function (i, f) { rows[i].spans.forEach(function (s, j) { B.arrive(S, s, f + j * 3, "flip", {dur: 9}); }); return H; };
  H.roll = function (f) {
    S.tween(wrap, f - 9, f, {clipPath: "inset(0px 0px 0% 0px)"}, {clipPath: "inset(0px 0px 100% 0px)"}, "power3.in");
    S.set(wrap, f, {opacity: 0});
    S.tween(str, f - 4, f + 2, {scaleY: 1, transformOrigin: "50% 0%"}, {scaleY: 0}, "power3.in"); S.set(str, f + 2, {opacity: 0});
    return H;
  };
  return H;
};
KC.lens = function (S, o) {
  const r = o.r || 84, R = r + 14;
  const w = mk("div", "bb-abs", S.world, {zIndex: "11"});
  const g = mk("div", "bb-abs", w, {left: px(-R), top: px(-R)});
  B.svgBox(g, '<circle r="' + r + '" fill="#FFFFFF"/><g transform="translate(0 ' + (r * 0.52) + ') scale(' + (r / 190).toFixed(3) + ')">' + B.danMini().replace(/fill="#111827"\/><path d="M-50/, 'fill="#FF6B3D"/><path d="M-50') + '</g>' +
    '<path d="M ' + (r * 0.72) + ' ' + (r * 0.72) + ' L ' + (r * 1.45) + ' ' + (r * 1.45) + '" stroke="#111827" stroke-width="' + (r * 0.3) + '" stroke-linecap="round"/>' +
    '<circle r="' + r + '" fill="none" stroke="#111827" stroke-width="' + (r * 0.17) + '"/>', (-R) + " " + (-R) + " " + (2 * R + r) + " " + (2 * R + r), 2 * R + r, 2 * R + r, 0, 0);
  S.init(w, {opacity: 0});
  const segs = [];
  const H = B.handle(S, w, {r: r});
  H.track = function (list) { list.forEach(function (q) { segs.push(q); }); segs.sort(function (a, b) { return a.f0 - b.f0; }); return H; };
  H.pos = function (f) {
    let p = null;
    for (const q of segs) {
      if (f < q.f0) { if (!p) p = q.line.at(q.s0); break; }
      const u = B.clamp01((f - q.f0) / Math.max(1, q.f1 - q.f0)), s = B.lerp(q.s0, q.s1, B.EASE.inOut2(u));
      p = q.line.at(s);
    }
    return p ? {x: p.x, y: p.y} : {x: 0, y: 0};
  };
  S.each(function (f) { const p = H.pos(f); w.style.transform = "translate(" + p.x.toFixed(1) + "px," + p.y.toFixed(1) + "px)"; });
  return H;
};
KC.deploy = function (S, o) {
  // a dashboard 240 × 150 with the 上線 button sitting on its top edge (240 × 212 in all)
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), width: "240px", height: "212px", zIndex: String(o.z == null ? 9 : o.z)});
  const dash = mk("div", "bb-abs", el, {left: "0px", top: "62px", width: "240px", height: "150px", borderRadius: "18px", background: C.ink});
  const btn = mk("div", "bb-abs", el, {left: "0px", top: "0px", width: "170px", height: "72px", borderRadius: "36px", background: C.order, border: "4px solid " + C.ink, color: C.ink, fontSize: "46px", fontWeight: "900", lineHeight: "64px", textAlign: "center", letterSpacing: "0.06em"});
  btn.textContent = "上線";
  S.init(dash, {transformOrigin: "50% 100%"});
  const bars = [0, 1, 2].map(function (i) {
    mk("i", "bb-abs", dash, {left: px(26 + i * 70), top: "26px", width: "48px", height: "104px", borderRadius: "7px", background: C.ink2});
    const b = mk("i", "bb-abs", dash, {left: px(26 + i * 70), top: "26px", width: "48px", height: "104px", borderRadius: "7px", background: [C.matcha, C.milk, "#FFFFFF"][i]});
    S.init(b, {scaleY: 0.5 + 0.2 * i, transformOrigin: "50% 100%"});
    return b;
  });
  S.init(dash, {opacity: 0});
  return B.handle(S, el, {btn: btn, dash: dash, bars: bars});
};
KC.machine = function (S, o) {
  const w = o.w || 230, h = Math.round(w * 0.95);
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x - w / 2), top: px(o.y), zIndex: String(o.z == null ? 4 : o.z)});
  B.svgBox(el, '<g stroke="#111827" stroke-width="4" stroke-linejoin="round">' +
    '<rect x="2" y="30" width="' + (w - 4) + '" height="' + (h - 32) + '" rx="14" fill="#FFFFFF"/>' +
    '<path d="M' + (w * 0.3) + ' 30 V8 H' + (w * 0.7) + ' V30" fill="#C9A27E"/>' +
    [0, 1, 2].map(function (i) { const y = 62 + i * ((h - 90) / 3); return '<rect x="22" y="' + y.toFixed(0) + '" width="' + (w - 44) + '" height="' + ((h - 110) / 3).toFixed(0) + '" rx="6" fill="#E5E7EB"/><circle cx="' + (w - 46) + '" cy="' + (y + (h - 110) / 6).toFixed(0) + '" r="7" fill="#111827" stroke="none"/>'; }).join("") +
    '</g>', "0 0 " + w + " " + h, w, h, 0, 0);
  return B.handle(S, el, {w: w, h: h});
};
KC.team = function (S, o) {
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y - 250), zIndex: String(o.z == null ? 6 : o.z)});
  const fig = function (x, hgt, apron, wave) {
    const top = 250 - hgt;
    return '<g stroke="#111827" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">' +
      '<path d="M' + (x - 34) + ' 250 V' + (top + 92) + ' Q' + (x - 34) + ' ' + (top + 62) + ' ' + x + ' ' + (top + 62) + ' Q' + (x + 34) + ' ' + (top + 62) + ' ' + (x + 34) + ' ' + (top + 92) + ' V250 Z" fill="#FFFFFF"/>' +
      '<path d="M' + (x - 22) + ' ' + (top + 116) + ' H' + (x + 22) + ' V' + (top + hgt - 20) + ' H' + (x - 22) + ' Z" fill="' + apron + '"/>' +
      (wave ? '<path d="M' + (x + 34) + ' ' + (top + 100) + ' L' + (x + 62) + ' ' + (top + 58) + '" fill="none"/>' : "") +
      '<circle cx="' + x + '" cy="' + (top + 30) + '" r="28" fill="#FFFFFF"/>' +
      '<ellipse cx="' + (x - 8) + '" cy="' + (top + 27) + '" rx="3.6" ry="5" fill="#111827" stroke="none"/><ellipse cx="' + (x + 8) + '" cy="' + (top + 27) + '" rx="3.6" ry="5" fill="#111827" stroke="none"/>' +
      '<path d="M' + (x - 4) + ' ' + (top + 40) + ' Q' + x + ' ' + (top + 43) + ' ' + (x + 4) + ' ' + (top + 40) + '" fill="none" stroke-width="3"/></g>';
  };
  const figs = [[50, 200, "#C9A27E", false], [140, 230, "#7FB77E", true], [230, 190, "#C9A27E", false]].map(function (d, i) {
    const g = mk("div", "bb-abs", el, {left: "0px", top: "0px"});
    B.svgBox(g, fig(d[0], d[1], d[2], d[3]), "0 0 290 256", 290, 256, 0, 0);
    return g;
  });
  return B.handle(S, el, {figs: figs});
};
KC.laptop = function (S, o) {
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), width: "480px", height: "330px", zIndex: String(o.z == null ? 6 : o.z)});
  B.svgBox(el, '<g stroke="#111827" stroke-width="4" stroke-linejoin="round">' +
    '<rect x="50" y="4" width="380" height="250" rx="18" fill="#111827"/><rect x="66" y="20" width="348" height="210" rx="8" fill="#FFFFFF"/>' +
    '<path d="M20 270 H460 L476 302 Q478 312 466 312 H14 Q2 312 4 302 Z" fill="#C9A27E"/><path d="M200 292 H280" stroke-width="5"/></g>', "0 0 480 330", 480, 330, 0, 0);
  const tk = B.svgBox(el, '<path class="lp-tick" d="M156 132 L212 186 L318 80" fill="none" stroke="#111827" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/>', "0 0 480 330", 480, 330, 0, 0);
  const sh = B.svgBox(el, '<path d="M440 -14 L466 -40 M462 26 L500 18 M404 -30 L410 -66" stroke="#111827" stroke-width="7" stroke-linecap="round"/>', "0 0 480 330", 480, 330, 0, 0);
  S.init(sh, {opacity: 0});
  const H = B.handle(S, el, {tickSvg: tk, shineSvg: sh});
  H.tick = function (f, d) { d = d || 14; S.tween(tk.querySelector(".lp-tick"), f - d, f, {attr: {"stroke-dashoffset": 100}}, {attr: {"stroke-dashoffset": 0}}, "power2.inOut"); return H; };
  H.shine = function (f) { B.arrive(S, sh, f, "oversize", {dur: 6, from: 1.4}); return H; };
  return H;
};
KC.server = function (S, o) {
  const el = mk("div", "bb-abs", S.parent(o), {left: px(o.x), top: px(o.y), width: "300px", height: "420px", zIndex: String(o.z == null ? 6 : o.z)});
  B.svgBox(el, '<g stroke="#111827" stroke-width="4" stroke-linejoin="round">' +
    '<rect x="20" y="4" width="260" height="398" rx="16" fill="#FFFFFF"/>' +
    [0, 1, 2, 3].map(function (i) { const y = 34 + i * 90; return '<rect x="44" y="' + y + '" width="212" height="66" rx="8" fill="#E5E7EB"/><path d="M68 ' + (y + 33) + ' H170" stroke-width="6"/><circle cx="222" cy="' + (y + 33) + '" r="9" fill="#111827" stroke="none"/>'; }).join("") +
    '<path d="M60 402 V416 M240 402 V416" stroke-width="6"/></g>', "0 0 300 420", 300, 420, 0, 0);
  const cr = B.svgBox(el, '<path class="sv-a" d="M80 120 L220 280" stroke="#E4002B" stroke-width="26" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/><path class="sv-b" d="M220 120 L80 280" stroke="#E4002B" stroke-width="26" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="100"/>', "0 0 300 420", 300, 420, 0, 0);
  const H = B.handle(S, el);
  H.cross = function (f) {
    S.tween(cr.querySelector(".sv-a"), f - 8, f - 4, {attr: {"stroke-dashoffset": 100}}, {attr: {"stroke-dashoffset": 0}}, "power2.out");
    S.tween(cr.querySelector(".sv-b"), f - 4, f, {attr: {"stroke-dashoffset": 100}}, {attr: {"stroke-dashoffset": 0}}, "power2.out");
    return H;
  };
  return H;
};
return KC;
})();
"""


def kc_js():
    return stage.compact(KC)
