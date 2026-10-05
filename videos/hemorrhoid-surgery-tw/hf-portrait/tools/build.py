"""Build the portrait film: src/sNN.html -> compositions/sNN.html, plus index.html.

Scene sources use three kinds of placeholders:
  <!--@ peach("s01-p", w=420, eyes="worried") -->   sticker SVG from tools/chars.py
  /*@CUE*/                                          per-scene cue object (cues.json + WORDS below)
  /*@HELPERS*/ and <!--@STYLE-->                    shared timeline helpers and shared CSS
The voice clock lives in ../work/cues.json (written by ../hf/tools/make_cues.py from the recording);
WORDS adds extra word-level cues found in ../work/transcript.json. Re-run after any re-voicing, then
tools/subset_fonts.sh, then `npx hyperframes check`.
"""
import json
import re
import sys
from pathlib import Path

HF = Path(__file__).resolve().parent.parent
WORK = HF.parent / "work"
sys.path.insert(0, str(HF / "tools"))
import chars  # noqa: E402

W, H = 1080, 1920
cues = json.loads((WORK / "cues.json").read_text())
words = json.loads((WORK / "transcript.json").read_text())["words"]
VARIANTS = str.maketrans("周衝松裏", "週沖鬆裡")
stream = "".join(c["word"] for c in words).translate(VARIANTS)
TOTAL = round(cues["total"], 3)
TR = cues["transition"]

# Extra word cues (slot-local), found in order inside each scene's span.
WORDS = {
    "S01": {"blood": "又是血", "years": "好幾年"},
    "S02": {"xue": "血管", "soft": "軟組織"},
    "S03": {},
    "S04": {"keep2": "正常黏膜"},
    "S05": {"kong": "空腹"},
    "S06": {"flush": "溫水沖洗"},
    "S07": {},
    "S08": {},
}


def word_cues(scene):
    sid = scene["id"]
    slot0 = scene["slot_start"]
    lo = next(k for k, c in enumerate(words) if c["start"] >= scene["span_start"] - 0.05)
    hi = max(k for k, c in enumerate(words) if c["start"] < scene["span_end"]) + 1
    out = {}
    for name, phrase in WORDS.get(sid, {}).items():
        j = stream.find(phrase, lo, hi)
        if j < 0:
            raise SystemExit(f"{sid}: word {phrase!r} not found")
        out[name] = round(words[j]["start"] - slot0, 3)
    return out


FONT_CSS = "\n".join(
    f'@font-face {{ font-family: "{fam}"; font-weight: {wt}; src: url("assets/fonts/{f}.woff2") format("woff2"); }}'
    for fam, wt, f in [("Noto Sans CJK TC", 400, "sans-400"), ("Noto Sans CJK TC", 500, "sans-500"),
                       ("Noto Sans CJK TC", 700, "sans-700"), ("Noto Serif CJK TC", 600, "serif-600"),
                       ("Noto Serif CJK TC", 700, "serif-700"), ("Huninn", 400, "huninn-400")])

STYLE = FONT_CSS + """
.stk { display: block; overflow: visible; }
.abs { position: absolute; }
.hl { font-family: "Noto Serif CJK TC", serif; font-weight: 700; color: #230c33; letter-spacing: 0.03em; line-height: 1.22; }
.hl em { font-style: normal; color: #d55c62; }
.lbl { font-family: "Noto Sans CJK TC", sans-serif; font-weight: 700; color: #230c33; letter-spacing: 0.04em; line-height: 1.3; }
.sub { font-family: "Noto Sans CJK TC", sans-serif; font-weight: 500; color: #5b4a66; letter-spacing: 0.04em; line-height: 1.4; }
.fun { font-family: "Huninn", sans-serif; font-weight: 400; color: #230c33; letter-spacing: 0.02em; line-height: 1.1;
  -webkit-text-stroke: 12px #fcfaf9; paint-order: stroke fill; }
.fun.coral { color: #e05a61; } .fun.teal { color: #096b72; }
.chapter { position: absolute; left: 64px; top: 278px; display: flex; align-items: center; gap: 14px; padding: 10px 26px 12px 14px;
  border-radius: 999px; background: #fffdfc; border: 3px solid #ebc9cc; box-shadow: 0 12px 30px rgba(35,12,51,0.08);
  font-family: "Noto Sans CJK TC", sans-serif; font-weight: 700; font-size: 34px; letter-spacing: 0.08em; color: #096b72; }
.chapter b { display: inline-flex; align-items: center; justify-content: center; width: 52px; height: 52px; border-radius: 50%;
  background: #eb666c; color: #fff; font-family: "Noto Serif CJK TC", serif; font-size: 28px; letter-spacing: 0; }
.card { position: absolute; border-radius: 40px; background: #fffdfc; border: 3px solid #ebc9cc;
  box-shadow: 0 30px 70px rgba(35,12,51,0.10); }
.chip { display: inline-flex; align-items: center; gap: 12px; padding: 14px 30px 16px; border-radius: 999px; background: #fffdfc;
  border: 3px solid #ebc9cc; box-shadow: 0 14px 34px rgba(35,12,51,0.08); font-family: "Noto Sans CJK TC", sans-serif;
  font-weight: 700; font-size: 48px; letter-spacing: 0.04em; color: #230c33; white-space: nowrap; }
.chip.teal { background: #096b72; border-color: #096b72; color: #fff; }
.chip.coral { background: #eb666c; border-color: #eb666c; color: #fff; }
.chip.mint { background: #ddf1ec; border-color: #92d1c3; color: #0b5c62; }
.bubble { position: absolute; padding: 18px 34px 22px; border-radius: 48px; background: #fffdfc; border: 4px solid #230c33;
  font-family: "Huninn", sans-serif; font-size: 58px; color: #230c33; white-space: nowrap; box-shadow: 0 14px 30px rgba(35,12,51,0.10); }
.photo { position: absolute; overflow: hidden; border-radius: 44px; border: 8px solid #fffdfc; box-shadow: 0 30px 70px rgba(35,12,51,0.16); background: #fbefF0; }
.photo img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
.ul-draw { position: absolute; display: block; }
"""

HELPERS = r"""
      // ---- shared sticker helpers (all seek-safe: everything is placed on the paused timeline) ----
      const H = {
        mood(tl, sel, t, eyes, mouth) {
          if (eyes) { tl.set(sel + " .eyes", { opacity: 0 }, t); tl.set(sel + " .eyes-" + eyes, { opacity: 1 }, t); }
          if (mouth) { tl.set(sel + " .mouth", { opacity: 0 }, t); tl.set(sel + " .mouth-" + mouth, { opacity: 1 }, t); }
        },
        acc(tl, sel, t, name, on, d) {
          if (d) tl.to(sel + " .acc-" + name, { opacity: on ? 1 : 0, duration: d, ease: "power1.inOut" }, t);
          else tl.set(sel + " .acc-" + name, { opacity: on ? 1 : 0 }, t);
        },
        blink(tl, sel, t, origin) {
          tl.fromTo(sel + " .eyes-normal, " + sel + " .eyes-worried", { scaleY: 1 }, { scaleY: 0.1, svgOrigin: origin || "130 168", duration: 0.07, yoyo: true, repeat: 1, ease: "power1.inOut", immediateRender: false }, t);
        },
        bob(tl, sel, t0, t1, amp, per) {
          amp = amp || 7; per = per || 0.85;
          let n = Math.floor((t1 - t0) / per);
          if (n % 2) n -= 1;
          if (n < 2) return;
          tl.fromTo(sel + " .bob", { y: 0 }, { y: -amp, duration: per, ease: "sine.inOut", yoyo: true, repeat: n - 1, immediateRender: false }, t0);
        },
        squash(tl, sel, t, k) {
          k = k || 0.12;
          tl.fromTo(sel, { scaleX: 1, scaleY: 1 }, { keyframes: [
            { scaleX: 1 + k, scaleY: 1 - k, duration: 0.09, ease: "power2.out" },
            { scaleX: 1 - k * 0.6, scaleY: 1 + k * 0.6, duration: 0.12, ease: "power2.inOut" },
            { scaleX: 1, scaleY: 1, duration: 0.22, ease: "back.out(2)" } ], transformOrigin: "50% 100%", immediateRender: false }, t);
        },
        pop(tl, sel, t, from, d, ease) {
          tl.fromTo(sel, Object.assign({ opacity: 0, scale: 0.3 }, from || {}),
            { opacity: 1, scale: 1, x: 0, y: 0, rotation: (from && from.toRot) || 0, duration: d || 0.55, ease: ease || "back.out(2.2)", immediateRender: true }, t);
        },
        rise(tl, sel, t, dy, d) {
          tl.fromTo(sel, { opacity: 0, y: dy == null ? 40 : dy }, { opacity: 1, y: 0, duration: d || 0.7, ease: "power3.out" }, t);
        },
        fade(tl, sel, t, to, d) {
          tl.to(sel, { opacity: to, duration: d || 0.4, ease: "power1.inOut" }, t);
        },
        shake(tl, sel, t, dur, amp) {
          amp = amp || 8; const steps = Math.max(2, Math.round((dur || 0.5) / 0.05));
          const kf = []; for (let i = 0; i < steps; i++) kf.push({ x: (i % 2 ? -1 : 1) * amp * (1 - i / steps), duration: 0.05, ease: "none" });
          kf.push({ x: 0, duration: 0.05 });
          tl.to(sel, { keyframes: kf, immediateRender: false }, t);
        },
        wave(tl, sel, t, n, origin, ang) {
          n = n || 2; ang = ang || 28;
          tl.fromTo(sel, { rotation: 0 }, { rotation: -ang, svgOrigin: origin, duration: 0.18, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1, immediateRender: false }, t);
        },
        draw(tl, sel, t, d, ease) {
          document.querySelectorAll(sel).forEach((p) => { const L = p.getTotalLength() + 2; p.style.strokeDasharray = L + " " + L; p.style.strokeDashoffset = L; });
          tl.to(sel, { strokeDashoffset: 0, duration: d || 0.6, ease: ease || "power2.out" }, t);
        },
        drift(tl, sel, t0, t1, dx, dy, rot) {
          tl.fromTo(sel, { x: 0, y: 0, rotation: 0 }, { x: dx || 0, y: dy || 0, rotation: rot || 0, duration: Math.max(0.1, t1 - t0), ease: "sine.inOut", immediateRender: false }, t0);
        },
      };
"""


def expand(src: str) -> str:
    def call(m):
        return str(eval(m.group(1).strip(), {"__builtins__": {}, "range": range}, chars.NAMES))
    return re.sub(r"<!--@(?!STYLE)(.*?)-->", call, src, flags=re.S)


def build_scenes():
    for s in cues["scenes"]:
        sid = s["id"].lower()
        src_p = HF / "src" / f"{sid}.html"
        if not src_p.exists():
            print(f"{sid}: no source yet (placeholder)")
            (HF / "compositions" / f"{sid}.html").write_text(
                f'<!doctype html><html><head><meta charset="UTF-8" /></head><body><template id="{sid}-template">'
                f'<div id="{sid}-root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-duration="{s["slot_dur"]}"></div>'
                f'<script>(function(){{ const tl = gsap.timeline({{ paused: true }}); window.__timelines["{sid}"] = tl; }})();</script>'
                f'</template></body></html>')
            continue
        cue = dict(s["cue"])
        cue.update(word_cues(s))
        src = src_p.read_text()
        root_css = (f"#{sid}-root {{ position: absolute; inset: 0; overflow: hidden; color: #230c33; "
                    f'font-family: "Noto Sans CJK TC", sans-serif; }}')
        src = src.replace(f'id="{sid}-root" class="scene" ', f'id="{sid}-root" ')
        src = src.replace("<!--@STYLE-->", f"<style>\n{STYLE}\n{root_css}\n</style>")
        src = expand(src)
        src = src.replace("/*@CUE*/", "const CUE = " + json.dumps(cue) + ";")
        src = src.replace("/*@HELPERS*/", HELPERS)
        src = src.replace("{{DUR}}", str(s["slot_dur"]))
        (HF / "compositions" / f"{sid}.html").write_text(src)
        print(f"{sid}: slot {s['slot_start']} + {s['slot_dur']}  words {word_cues(s)}")


def build_index():
    scenes = cues["scenes"]
    slots, bounds = [], []
    for i, s in enumerate(scenes):
        sid = s["id"].lower()
        style = "" if i == 0 else ' style="opacity:0"'
        slots.append(f'      <div id="el-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{s["slot_start"]}" data-duration="{s["slot_dur"]}" data-track-index="{1 + i % 2}" '
                     f'data-width="{W}" data-height="{H}"{style}></div>')
        if i > 0:
            bounds.append([f"#el-{scenes[i-1]['id'].lower()}", f"#el-{sid}", round(s["slot_start"], 3)])
    # story-style progress: one segment per chapter S01..S07, filled across each span
    segs = [(s["span_start"], s["span_end"]) for s in scenes[:7]]
    seg_html = "\n".join(f'          <div class="seg"><div class="fill" id="pf-{i}"></div></div>' for i in range(7))
    end_card = scenes[7]["span_start"]
    brand_on, brand_off = scenes[1]["span_start"], scenes[6]["span_start"] + 13.5

    # deterministic ambient floaters
    def prng(seed):
        x = seed
        while True:
            x = (x * 1103515245 + 12345) % 2147483648
            yield x / 2147483648
    r = prng(11)
    kinds = ["dot", "ring", "spark", "dot", "heart", "ring", "dot", "spark"]
    cols = ["#eb666c", "#92d1c3", "#f2b04b", "#eb666c", "#096b72"]
    fl_html, fl = [], []
    for i in range(22):
        k = kinds[i % len(kinds)]
        size = int(16 + next(r) * 30)
        left = int(30 + next(r) * 1000)
        c = cols[i % len(cols)]
        op = round(0.22 + next(r) * 0.22, 2)
        if k == "dot":
            inner = f'<div style="width:100%;height:100%;border-radius:50%;background:{c}"></div>'
        elif k == "ring":
            inner = f'<div style="width:100%;height:100%;border-radius:50%;border:5px solid {c}"></div>'
        elif k == "spark":
            inner = f'<svg viewBox="0 0 60 60" width="{size}" height="{size}" style="display:block"><path d="M30 2 Q34 26 58 30 Q34 34 30 58 Q26 34 2 30 Q26 26 30 2 Z" fill="{c}"/></svg>'
        else:
            inner = f'<svg viewBox="0 0 70 64" width="{size}" height="{size}" style="display:block"><path d="M35 58 C10 40 4 26 8 16 C14 2 30 2 35 16 C40 2 56 2 62 16 C66 26 60 40 35 58 Z" fill="{c}"/></svg>'
        fl_html.append(f'        <div class="fl" id="fl-{i}" style="left:{left}px; top:1960px; width:{size}px; height:{size}px; opacity:{op}">{inner}</div>')
        fl.append({"v": round(16 + next(r) * 22, 2), "o": round(next(r) * 2100, 1), "w": round(0.25 + next(r) * 0.5, 3), "r": round((next(r) - 0.5) * 40, 1)})

    html = f"""<!doctype html>
<html lang="zh-Hant-TW">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{STYLE}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #fcfaf9; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #fcfaf9; color: #230c33;
        font-family: "Noto Sans CJK TC", sans-serif; }}
      [data-composition-id="root"] > div[data-composition-src] {{ position: absolute; inset: 0; z-index: 5; }}
      .bg {{ position: absolute; inset: 0; z-index: 0; overflow: hidden; }}
      .glow {{ position: absolute; border-radius: 50%; }}
      #glow-a {{ width: 1500px; height: 1500px; right: -700px; top: -520px;
        background: radial-gradient(circle, rgba(251,210,214,0.95) 0%, rgba(251,226,227,0.5) 40%, rgba(251,239,240,0) 70%); }}
      #glow-b {{ width: 1400px; height: 1400px; left: -760px; top: 760px;
        background: radial-gradient(circle, rgba(235,102,108,0.20) 0%, rgba(235,102,108,0.07) 42%, rgba(235,102,108,0) 70%); }}
      #glow-c {{ width: 1100px; height: 1100px; left: -420px; top: -360px;
        background: radial-gradient(circle, rgba(146,209,195,0.30) 0%, rgba(146,209,195,0.08) 45%, rgba(146,209,195,0) 70%); }}
      #floor {{ position: absolute; left: -60px; right: -60px; top: 1586px; height: 420px; border-radius: 50% 50% 0 0 / 70px 70px 0 0;
        background: #fbe7e8; border-top: 4px solid #f3d3d6; }}
      #floor-dots {{ position: absolute; inset: 0; background-image: radial-gradient(rgba(235,102,108,0.16) 4px, transparent 5px);
        background-size: 54px 54px; background-position: 10px 30px; }}
      #grain {{ position: absolute; inset: 0; background-image: url("assets/img/grain.png"); background-size: 400px 400px;
        opacity: 0.06; mix-blend-mode: multiply; }}
      .fl {{ position: absolute; }}
      #progress {{ position: absolute; left: 64px; right: 64px; top: 246px; height: 10px; z-index: 30; display: flex; gap: 10px; }}
      #progress .seg {{ flex: 1; height: 10px; border-radius: 6px; background: rgba(35,12,51,0.10); overflow: hidden; }}
      #progress .fill {{ display: block; width: 100%; height: 100%; border-radius: 6px; background: #eb666c; transform-origin: 0 50%; }}
      #brand {{ position: absolute; right: 64px; top: 290px; z-index: 30; }}
      #brand-inner {{ display: flex; align-items: center; gap: 12px; opacity: 0; }}
      #brand .dot {{ display: block; width: 14px; height: 14px; border-radius: 50%; background: #eb666c; }}
      #brand .name {{ font-family: "Noto Serif CJK TC", serif; font-weight: 700; font-size: 30px; letter-spacing: 0.06em; color: #230c33; }}
      #footer {{ position: absolute; left: 0; right: 0; top: 1780px; z-index: 2; text-align: center; font-family: "Noto Serif CJK TC", serif;
        font-weight: 600; font-size: 34px; letter-spacing: 0.12em; color: #5b4a66; }}
      #veil {{ position: absolute; inset: 0; z-index: 60; background: #fcfaf9; opacity: 0; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="root" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div class="bg" aria-hidden="true">
        <div class="glow" id="glow-a" data-layout-allow-overflow></div>
        <div class="glow" id="glow-b" data-layout-allow-overflow></div>
        <div class="glow" id="glow-c" data-layout-allow-overflow></div>
        <div id="floor" data-layout-allow-overflow><div id="floor-dots"></div></div>
{chr(10).join(fl_html)}
        <div id="grain"></div>
      </div>
      <div id="footer">鍾雲霓微創痔瘡診所</div>

{chr(10).join(slots)}

      <div id="progress" aria-hidden="true">
{seg_html}
      </div>
      <div id="brand"><div id="brand-inner"><span class="dot"></span><span class="name">鍾雲霓微創痔瘡診所</span></div></div>
      <div id="veil"></div>
      <audio id="narration" src="assets/audio/narration.wav" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      const TOTAL = {TOTAL};
      const TR = {TR};

      // ambient: glows breathe, floaters rise (deterministic, phase-driven)
      const glows = ["#glow-a", "#glow-b", "#glow-c"].map((s) => document.querySelector(s));
      const FL = {json.dumps(fl)};
      const flEls = FL.map((f, i) => document.getElementById("fl-" + i));
      const amb = {{ t: 0 }};
      tl.to(amb, {{ t: TOTAL, duration: TOTAL, ease: "none", onUpdate: () => {{
        const t = amb.t, p = t * 0.27;
        glows[0].style.transform = `translate(${{Math.sin(p) * 46}}px, ${{Math.cos(p * 0.8) * 34}}px) scale(${{1 + Math.sin(p * 0.6) * 0.05}})`;
        glows[1].style.transform = `translate(${{Math.cos(p * 0.7) * 40}}px, ${{Math.sin(p * 0.9) * 30}}px) scale(${{1 + Math.cos(p * 0.5) * 0.05}})`;
        glows[2].style.transform = `translate(${{Math.sin(p * 0.5 + 1) * 34}}px, ${{Math.cos(p * 0.6) * 28}}px)`;
        flEls.forEach((el, i) => {{
          const f = FL[i];
          const y = -((t * f.v + f.o) % 2100);
          el.style.transform = `translate(${{Math.sin(t * f.w + i) * 30}}px, ${{y}}px)`;
          el.firstElementChild.style.transform = `rotate(${{f.r + Math.sin(t * f.w) * 20}}deg)`;
        }});
      }} }}, 0);

      // scene seams: vertical push-up (outgoing rises and blurs away, incoming rises from below)
      const BOUNDS = {json.dumps(bounds)};
      BOUNDS.forEach(([o, n, t]) => {{
        tl.fromTo(o, {{ opacity: 1, y: 0, filter: "blur(0px)" }}, {{ opacity: 0, y: -260, filter: "blur(12px)", duration: TR, ease: "power2.inOut", immediateRender: false }}, t);
        tl.fromTo(n, {{ opacity: 0, y: 260, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: TR, ease: "power2.inOut", immediateRender: false }}, t);
      }});

      // story progress bar: segment k fills across chapter k's span; the bar leaves for the end card
      const SEGS = {json.dumps(segs)};
      SEGS.forEach(([a, b], i) => tl.fromTo("#pf-" + i, {{ scaleX: 0 }}, {{ scaleX: 1, duration: b - a, ease: "none", immediateRender: true }}, a));
      tl.to("#progress", {{ opacity: 0, y: -16, duration: 0.6, ease: "power2.in" }}, {end_card} - 0.5);
      tl.to("#footer", {{ opacity: 0, duration: 0.5 }}, {end_card} - 0.4);

      // brand mark (chapters 2-7, out before the end card's own lockup)
      tl.fromTo("#brand-inner", {{ opacity: 0, x: 16 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, {brand_on} + 0.3);
      tl.to("#brand-inner", {{ opacity: 0, duration: 0.5 }}, {brand_off});

      tl.fromTo("#veil", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.7, ease: "sine.inOut", immediateRender: false }}, TOTAL - 0.7);
      window.__timelines["root"] = tl;
    </script>
  </body>
</html>
"""
    (HF / "index.html").write_text(html)
    print(f"index.html: {len(scenes)} slots, total {TOTAL}s")


if __name__ == "__main__":
    build_scenes()
    build_index()
