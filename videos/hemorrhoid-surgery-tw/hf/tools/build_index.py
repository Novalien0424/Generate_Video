"""Generate index.html (root orchestrator) from ../work/cues.json + ../work/lyrics.json.

Root = shared background + brand mark + 7 scene slots (blur crossfades on span
boundaries) + one caption track + the narration. Re-run after re-voicing.
"""
import json
import re
from pathlib import Path

HF = Path(__file__).resolve().parent.parent
WORK = HF.parent / "work"
cues = json.loads((WORK / "cues.json").read_text())
lines = json.loads((WORK / "lyrics.json").read_text())["lines"]
TOTAL = round(cues["total"], 3)
TR = cues["transition"]
FONTS = (WORK / "fonts.css.txt").read_text()

# ---- captions: one layer, phrase-level, aligned to the voice ----
DISPLAY = {"零二　二七五五　零零七七，": "(02) 2755-0077"}
caps = []
for i, l in enumerate(lines):
    text = DISPLAY.get(l["text"], l["text"])
    text = re.sub(r"[。；：，]$", "", text).replace("，", "　")
    st = l["start"] - 0.08
    nxt = lines[i + 1] if i + 1 < len(lines) else None
    if nxt and nxt.get("section") == l.get("section") and nxt["start"] - l["end"] < 1.0:
        en = nxt["start"] - 0.06
    else:
        en = l["end"] + 0.35
    caps.append((round(st, 3), round(en - st, 3), text))
# Burned-in captions are OFF: the client wants no subtitles under the picture (2026-10-03).
CAPTIONS = False
cap_html = '      <div id="cap" class="cap"><span class="cap-pill" id="cap-pill"></span></div>' if CAPTIONS else ""
cap_seq = json.dumps([[st, round(st + du, 3), t] for st, du, t in caps], ensure_ascii=False)
cap_js = f"""      // Captions: one element; text + fade are a pure function of time (discrete-text-sequence).
      const CAPS = {cap_seq};
      const pill = document.getElementById("cap-pill");
      const capClock = {{ t: 0 }};
      let shown = -2;
      function renderCap() {{
        const t = capClock.t;
        let k = -1;
        for (let i = 0; i < CAPS.length; i++) {{ if (t >= CAPS[i][0] && t < CAPS[i][1]) {{ k = i; break; }} }}
        if (k !== shown) {{ pill.textContent = k >= 0 ? CAPS[k][2] : ""; shown = k; }}
        if (k < 0) {{ pill.style.opacity = "0"; return; }}
        const a = Math.min(1, (t - CAPS[k][0]) / 0.18);
        pill.style.opacity = String(a);
        pill.style.transform = `translateY(${{(1 - a) * 10}}px)`;
      }}
      tl.to(capClock, {{ t: TOTAL, duration: TOTAL, ease: "none", onUpdate: renderCap }}, 0);

""" if CAPTIONS else ""

# ---- scene slots ----
slot_html = []
bounds = []
for i, s in enumerate(cues["scenes"]):
    sid = s["id"].lower()
    style = "" if i == 0 else ' style="opacity:0"'
    slot_html.append(
        f'      <div id="el-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{s["slot_start"]}" data-duration="{s["slot_dur"]}" data-track-index="{1 + i % 2}" '
        f'data-width="1920" data-height="1080"{style}></div>'
    )
    if i > 0:
        bounds.append([f"#el-{cues['scenes'][i-1]['id'].lower()}", f"#el-{sid}", round(s["slot_start"], 3)])
slot_html = "\n".join(slot_html)
s02 = cues["scenes"][1]["span_start"]
s07 = cues["scenes"][6]["span_start"]
brand_start, brand_dur = round(s02, 3), round(s07 - s02, 3)

# ---- bokeh: deterministic soft dots in the background ----
def prng(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) % 2147483648
        yield x / 2147483648
r = prng(7)
cols = ["rgba(235,102,108,0.22)", "rgba(146,209,195,0.30)", "rgba(242,176,75,0.22)", "rgba(235,102,108,0.16)"]
bokeh = []
bokeh_html = []
for i in range(14):
    size = int(14 + next(r) * 34)
    left = int(next(r) * 1880)
    top = 1100
    bokeh.append({"v": round(14 + next(r) * 16, 2), "o": round(next(r) * 1300, 1), "w": round(0.2 + next(r) * 0.4, 3)})
    bokeh_html.append(f'        <div class="bokeh" id="bk-{i}" style="left:{left}px; top:{top}px; width:{size}px; height:{size}px; background:{cols[i % 4]}"></div>')
BOKEH_HTML = "\n".join(bokeh_html)
BOKEH_JS = json.dumps(bokeh)

html = f"""<!doctype html>
<html lang="zh-Hant-TW">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #fcfaf9; }}
      #root {{
        position: relative; width: 100%; height: 100%; overflow: hidden;
        background: #fcfaf9; color: #230c33;
        font-family: "Noto Sans CJK TC", sans-serif;
      }}
      [data-composition-id="root"] > div[data-composition-src] {{ position: absolute; inset: 0; z-index: 5; }}
      .bg {{ position: absolute; inset: 0; z-index: 0; overflow: hidden; }}
      .glow {{ position: absolute; border-radius: 50%; will-change: transform; }}
      #glow-a {{ width: 1500px; height: 1500px; right: -520px; top: -640px;
        background: radial-gradient(circle, rgba(251,214,217,0.95) 0%, rgba(251,226,227,0.55) 38%, rgba(251,239,240,0) 70%); }}
      #glow-b {{ width: 1300px; height: 1300px; left: -560px; bottom: -700px;
        background: radial-gradient(circle, rgba(235,102,108,0.20) 0%, rgba(235,102,108,0.08) 40%, rgba(235,102,108,0) 70%); }}
      #glow-c {{ width: 1000px; height: 1000px; left: -360px; top: -460px;
        background: radial-gradient(circle, rgba(146,209,195,0.26) 0%, rgba(146,209,195,0.08) 45%, rgba(146,209,195,0) 70%); }}
      #grain {{ position: absolute; inset: 0; background-image: url("assets/img/grain.png"); background-size: 400px 400px;
        opacity: 0.07; mix-blend-mode: multiply; }}
      #brand {{ position: absolute; top: 58px; right: 120px; z-index: 30; display: flex; align-items: center; gap: 14px; }}
      #brand-inner {{ display: flex; align-items: center; gap: 14px; opacity: 0; }}
      #brand .dot {{ display: block; width: 14px; height: 14px; border-radius: 50%; background: #eb666c; }}
      #brand .name {{ font-family: "Noto Serif CJK TC", serif; font-weight: 600; font-size: 28px; letter-spacing: 0.08em; color: #230c33; }}
      .cap {{ position: absolute; left: 0; right: 0; bottom: 64px; z-index: 40; display: flex; justify-content: center; }}
      .cap-pill {{
        display: inline-block; max-width: 1500px; padding: 14px 40px 16px; border-radius: 999px;
        background: rgba(255,253,252,0.92); border: 2px solid rgba(235,201,204,0.9);
        box-shadow: 0 14px 40px rgba(35,12,51,0.10);
        font-family: "Noto Sans CJK TC", sans-serif; font-weight: 500; font-size: 42px; line-height: 1.35;
        letter-spacing: 0.04em; color: #230c33; white-space: nowrap;
      }}
      .bokeh {{ position: absolute; border-radius: 50%; will-change: transform; }}
      #veil {{ position: absolute; inset: 0; z-index: 60; background: #fcfaf9; opacity: 0; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="root" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div class="bg" aria-hidden="true">
        <div class="glow" id="glow-a" data-layout-allow-overflow></div>
        <div class="glow" id="glow-b" data-layout-allow-overflow></div>
        <div class="glow" id="glow-c" data-layout-allow-overflow></div>
{BOKEH_HTML}
        <div id="grain"></div>
      </div>

{slot_html}

      <div id="brand"><div id="brand-inner"><span class="dot"></span><span class="name">鍾雲霓微創痔瘡診所</span></div></div>

{cap_html}

      <div id="veil"></div>
      <audio id="narration" src="assets/audio/narration.wav" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      const TOTAL = {TOTAL};
      const TR = {TR};

      // Ambient background: slow, low-amplitude drift (sine-wave-loop, phase-driven).
      const glows = ["#glow-a", "#glow-b", "#glow-c"].map((s) => document.querySelector(s));
      const amb = {{ p: 0 }};
      tl.to(amb, {{
        p: Math.PI * 2 * 7, duration: TOTAL, ease: "none",
        onUpdate: () => {{
          const p = amb.p;
          glows[0].style.transform = `translate(${{Math.sin(p) * 40}}px, ${{Math.cos(p * 0.8) * 26}}px) scale(${{1 + Math.sin(p * 0.6) * 0.04}})`;
          glows[1].style.transform = `translate(${{Math.cos(p * 0.7) * 36}}px, ${{Math.sin(p * 0.9) * 22}}px) scale(${{1 + Math.cos(p * 0.5) * 0.05}})`;
          glows[2].style.transform = `translate(${{Math.sin(p * 0.5 + 1) * 30}}px, ${{Math.cos(p * 0.6) * 24}}px)`;
        }},
      }}, 0);

      // Floating bokeh: tiny soft dots rising slowly (deterministic, index-seeded).
      const BOKEH = {BOKEH_JS};
      const bk = {{ t: 0 }};
      const bkEls = BOKEH.map((b, i) => document.getElementById("bk-" + i));
      tl.to(bk, {{
        t: TOTAL, duration: TOTAL, ease: "none",
        onUpdate: () => {{
          bkEls.forEach((el, i) => {{
            const b = BOKEH[i];
            const y = -((bk.t * b.v + b.o) % 1300);
            const x = Math.sin(bk.t * b.w + i) * 26;
            el.style.transform = `translate(${{x}}px, ${{y}}px)`;
          }});
        }},
      }}, 0);

      // Scene hand-offs: blur crossfade, centred on each span boundary (calm energy).
      const BOUNDS = {json.dumps(bounds)};
      BOUNDS.forEach(([outSel, inSel, t]) => {{
        tl.fromTo(outSel, {{ opacity: 1, filter: "blur(0px)" }}, {{ opacity: 0, filter: "blur(14px)", duration: TR, ease: "sine.inOut", immediateRender: false }}, t);
        tl.fromTo(inSel, {{ opacity: 0, filter: "blur(14px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: TR, ease: "sine.inOut", immediateRender: false }}, t);
      }});

      // Brand mark eases in after the opening, out before the end card.
      tl.fromTo("#brand-inner", {{ opacity: 0, x: 20 }}, {{ opacity: 1, x: 0, duration: 0.8, ease: "power3.out" }}, {brand_start} + 0.3);
      tl.to("#brand-inner", {{ opacity: 0, duration: 0.5, ease: "power1.in" }}, {brand_start} + {brand_dur} - 0.6);

{cap_js}      // Final exhale: fade the end card to the page colour over the last 0.7s.
      tl.fromTo("#veil", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.7, ease: "sine.inOut", immediateRender: false }}, TOTAL - 0.7);

      window.__timelines["root"] = tl;
    </script>
  </body>
</html>
"""
(HF / "index.html").write_text(html)
print(f"index.html: {len(caps)} captions, {len(cues['scenes'])} slots, total {TOTAL}s")
