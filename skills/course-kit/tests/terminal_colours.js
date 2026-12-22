// Browserless check of S.terminal's lit runs (desk-extra.js): loads the library against a recording stub of Desk and
// the scene, replays its sets and tweens frame by frame (GSAP's power2 eases), and prints one JSON report:
// every frame on which a letter's colour disagrees with what lies under its middle (ink on the amber band, its own
// colour on the ink glass), and the frames each band tween starts and ends on.
//   node terminal_colours.js <desk-extra.js | desk-s2.js> [--follow]
const fs = require("fs"), vm = require("vm");
const file = process.argv[2], follow = process.argv.includes("--follow");
const C = { ink: "#161616", paper: "#FFF6E0", amber: "#FFB000", teal: "#9FD3C7", grey: "#B8C2BC", tealDk: "#5F978B", shadow: "#143532" };
const recs = [];
const mk = (tag, cls, parent, style, html) => { const el = { tag, style: Object.assign({}, style), children: [], html }; if (parent) parent.children.push(el); return el; };
const base = { C, FPS: 30, _comp: [], def: (n, fn) => { base[n] = fn; }, mk, esc: (s) => s, tw: (t, size) => [...String(t)].length * 0.6 * size,
  handle: () => ({}) };
const Desk = new Proxy(base, { get: (t, k) => (k in t ? t[k] : () => ({})) });
vm.runInNewContext(fs.readFileSync(file, "utf8"), { window: { Desk }, console });
const root = mk("div");
const S = { parent: () => root, init: (el, v) => recs.push({ el, t: -1e9, v }), set: (el, f, v) => recs.push({ el, t: f - 0.02, v }),
  to: (el, f0, f1, v, ease) => recs.push({ el, t: f0, f1, v, ease }) };
const T = base.terminal(S, { x: 0, y: 0, w: 1240, rows: 5, follow });
const Ls = ['"finish_reason": "length",', '"output_tokens": 512', "status: ok  retries: 0", "done in 3.2 s"].map((t, k) => T.line(t, 6 + 3 * k));
const EV = [["light", 40], ["relight", 70], ["relight", 100], ["unlight", 130], ["light", 160], ["clear", 190]];
T.light(Ls[0], 40, { word: '"finish_reason"' }); T.light(Ls[1], 70); T.light(Ls[2], 100, { word: "retries: 0" });
T.unlight(130); T.light(Ls[3], 160); T.clear(190);
const EASE = { "power2.out": (p) => 1 - (1 - p) ** 3, "power2.in": (p) => p ** 3, none: (p) => p };
const val = (el, k, n, dflt) => {   // the value of style k of el on frame n
  let v = dflt;
  for (const r of recs.filter((r) => r.el === el && k in r.v).sort((a, b) => a.t - b.t)) {
    if (r.t > n) break;
    if (r.f1 == null) v = r.v[k];
    else v = v + (r.v[k] - v) * (EASE[r.ease] || EASE.none)(Math.min(1, (n - r.t) / (r.f1 - r.t)));
  }
  return v;
};
const wrong = [];
for (let n = 20; n < 200; n++) {
  for (const L of T.all) {
    if (val(L.el, "autoAlpha", n, 1) === 0) continue;   // the line is gone
    const on = val(L.band, "autoAlpha", n, 0) > 0, left = val(L.band, "left", n, -10) + 10;
    const right = left - 10 + val(L.band, "width", n, 10) * val(L.band, "scaleX", n, 0);
    [...L.text].forEach((ch, i) => {
      if (ch === " ") return;
      const mid = 0.6 * 40 * (i + 0.5), covered = on && mid > left - 10 && mid < right;
      const col = val(L.chars[i], "color", n, L.base[i]);
      if ((col === C.ink) !== covered) wrong.push({ frame: n, line: L.i, ch, i, color: col, band: covered });
    });
  }
}
const tweens = recs.filter((r) => r.f1 != null && "scaleX" in r.v).map((r) => [r.t, r.f1, r.v.scaleX]);
console.log(JSON.stringify({ follow, events: EV, wrong, tweens }));
