"""Look B — 封膜海報 (bold flat poster), 20 s look test for the cloud course.

Writes index.html (root: three scene hosts) and compositions/s1.html, s2.html, s3.html (one scene
each, one paused timeline each), plus work/font-chars.txt for subsetting (see fonts.sh).
Geometry is computed here so every element is static markup and every tween is a literal.
Times below are global seconds; each scene file gets them converted to its local clock.

    ../../../../.venv-mv/bin/python build.py && sh fonts.sh
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1920, 1080
YEL, INK, BER, TARO, MILK, MINT = "#FFD23F", "#1B1B1B", "#FF4F5E", "#8E7CC3", "#FFF8EC", "#2EC4A6"

texts = []                    # every string drawn, for font subsetting
CUR = {"js": [], "t0": 0.0}   # the scene being written: its timeline lines and its global start


def begin(t0):
    CUR["js"], CUR["t0"] = [], t0


def r1(v):
    return round(v, 2)


def T(t):
    return f"{max(t - CUR['t0'], 0):.3f}"


def emit(line):
    CUR["js"].append(line)


def fromTo(sel, frm, to, t, first=False):
    to = dict(to)
    if not first:
        to["immediateRender"] = False
    emit(f'tl.fromTo("{sel}",{json.dumps(frm)},{json.dumps(to)},{T(t)});')


def set_(sel, v, t):
    emit(f'tl.set("{sel}",{json.dumps(v)},{T(t)});')


def txt(s):
    texts.append(s)
    return s


def slam(sel, t, s0=1.35, dur=0.3, rot=0, ease="expo.out"):
    """Arrive from oversize: a hard cut-in plus a scale-down. Never from 0, never a fade."""
    set_(sel, {"opacity": 1}, t)
    frm, to = {"scale": s0}, {"scale": 1, "duration": dur, "ease": ease}
    if rot:
        frm["rotation"], to["rotation"] = rot, 0
    fromTo(sel, frm, to, t)


def mask_in(sel, t, dur=0.3):
    """Type arrives by a left-to-right mask wipe; it is still once landed."""
    fromTo(sel, {"clipPath": "inset(-30px 100% -30px -30px)"},
           {"clipPath": "inset(-30px -30px -30px -30px)", "duration": dur, "ease": "power3.out"}, t)


# ---------------------------------------------------------------- shared drawing
SLIP_SIL = ("M0 14 Q0 0 14 0 H86 Q100 0 100 14 V116 L91.67 128 L83.33 116 L75 128 L66.67 116 "
            "L58.33 128 L50 116 L41.67 128 L33.33 116 L25 128 L16.67 116 L8.33 128 L0 116 Z")
SLIP_AR = 1.28


def slip(pid, w):
    """小單: an order slip — strawberry header and torn strawberry edge, milk window, two eyes,
    two printed lines. One hard ink offset shadow."""
    return (f'<svg viewBox="0 0 100 128" width="{w}" height="{r1(w * SLIP_AR)}" overflow="visible" style="display:block">'
            f'<path d="{SLIP_SIL}" fill="{INK}" transform="translate(6 6)"/>'
            f'<path d="{SLIP_SIL}" fill="{BER}"/>'
            f'<rect x="0" y="27" width="100" height="80" fill="{MILK}"/>'
            f'<g id="{pid}-eyes"><ellipse cx="34" cy="55" rx="6.5" ry="9" fill="{INK}"/>'
            f'<ellipse cx="66" cy="55" rx="6.5" ry="9" fill="{INK}"/></g>'
            f'<rect x="22" y="77" width="56" height="7" rx="3.5" fill="{INK}"/>'
            f'<rect x="22" y="90" width="34" height="7" rx="3.5" fill="{INK}"/></svg>')


def pearl(pid, r=19):
    return (f'<g id="{pid}" class="pearl"><circle r="{r}" fill="{INK}"/>'
            f'<circle cx="{r1(-r*0.36)}" cy="{r1(-r*0.38)}" r="{r1(r*0.24)}" fill="{MILK}"/></g>')


def straw_svg(sid, w, h):
    """A fat strawberry straw, cut on the diagonal at its lower end, one milk stripe."""
    cut = w * 0.42
    return (f'<svg id="{sid}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block">'
            f'<polygon points="0,0 {w},0 {w},{r1(h - cut)} 0,{h}" fill="{BER}"/>'
            f'<rect x="{r1(w*0.2)}" y="0" width="{r1(w*0.13)}" height="{r1(h - cut - w*0.3)}" fill="{MILK}"/></svg>')


def disc(left, top, d, color, extra=""):
    return f'<div class="abs disc" {extra} style="left:{left}px;top:{top}px;width:{d}px;height:{d}px;background:{color}"></div>'


def seal_disc(d, ring, seal_color, shadow):
    """A cup lid seen from above: hard offset ink shadow, ink rim, flat seal film."""
    return (disc(shadow, shadow, d, INK) + disc(0, 0, d, INK) +
            disc(ring, ring, d - 2 * ring, seal_color))


FONT_CSS = '''
@font-face { font-family:"NotoTC"; font-weight:500; font-display:block; src:url("assets/fonts/NotoTC-Medium.otf") format("opentype"); }
@font-face { font-family:"NotoTC"; font-weight:700; font-display:block; src:url("assets/fonts/NotoTC-Bold.otf") format("opentype"); }
@font-face { font-family:"NotoTC"; font-weight:900; font-display:block; src:url("assets/fonts/NotoTC-Black.otf") format("opentype"); }'''

SCENE_CSS = FONT_CSS + f'''
#root {{ position:absolute; inset:0; overflow:hidden; font-family:"NotoTC", sans-serif; color:{INK}; -webkit-font-smoothing:antialiased; text-autospace:normal; }}
#root .fill {{ position:absolute; inset:0; }}
#root .abs {{ position:absolute; }}
#root .disc {{ border-radius:50%; }}
#root .center {{ display:flex; align-items:center; justify-content:center; }}
#root .col {{ flex-direction:column; }}
#root .row-base {{ display:flex; align-items:baseline; }}
#root .row-mid {{ display:flex; align-items:center; }}
#root .stack {{ display:grid; }}
#root .stack > div {{ grid-area:1 / 1; text-align:center; font-variant-numeric:tabular-nums; }}
#root .t500 {{ font-weight:500; }} #root .t700 {{ font-weight:700; }} #root .t900 {{ font-weight:900; }}
#root .beat {{ position:absolute; left:0; top:0; width:1px; height:1px; }}
'''


def scene_file(cid, extra_css, body):
    js = "\n".join(CUR["js"])
    return f'''<template>
<style>{SCENE_CSS}{extra_css}
</style>
<div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
(function () {{
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["{cid}"] = tl;
}})();
</script>
</template>
'''


# ================================================================ SCENE 1  (0 – 6.55, yellow field)
S1_START, S1_END = 0.0, 6.55
PH = dict(x=280, y=110, w=560, h=1080)          # phone body (bleeds 110 px off the bottom edge)
SC = dict(w=516, h=1036)                        # screen (inset 22)
BTN = dict(x=28, y=588, w=460, h=128)           # screen-local key
SEAL = dict(cx=1420, cy=540, d=780, ring=32)    # the giant seal film
TAP = 1.50
T_WIPE, T_C1, T_C2, T_C3 = 1.85, 2.05, 3.05, 4.05
T_CONF = 4.62
T_SLIP1 = 5.50
T_PUNCH1 = 6.15
STRAW1_H = 640
begin(S1_START)

cup = (f'<svg viewBox="0 0 150 260" width="150" height="260" style="display:block">'
       f'<rect x="84" y="-6" width="26" height="120" rx="5" fill="{BER}" transform="rotate(14 97 60)"/>'
       f'<path d="M18 74 L132 74 L117 250 Q116 260 106 260 L44 260 Q34 260 33 250 Z" fill="{MILK}"/>'
       f'<rect x="6" y="58" width="138" height="24" rx="12" fill="{INK}"/>'
       + "".join(f'<circle cx="{x}" cy="{y}" r="12.5" fill="{INK}"/>' for x, y in
                 [(52, 234), (77, 238), (102, 234), (64, 211), (90, 211), (77, 188)])
       + '</svg>')
bx, by = BTN['x'] + BTN['w'] / 2, BTN['y'] + BTN['h'] / 2
sd = SEAL['d'] - 2 * SEAL['ring']

s1_body = f'''
  <div class="fill" style="background:{YEL}"></div>
  <div id="s1-slip" class="abs" style="left:870px;top:606px;width:130px;height:{r1(130*SLIP_AR)}px">{slip("s1-slip", 130)}</div>
  <div id="s1-phone" class="abs" data-layout-allow-overflow style="left:{PH['x']}px;top:{PH['y']}px;width:{PH['w']}px;height:{PH['h']}px;border-radius:84px;background:{INK}">
    <div id="s1-screen" class="abs" style="left:22px;top:22px;width:{SC['w']}px;height:{SC['h']}px;border-radius:62px;background:{MILK};overflow:hidden">
      <div id="s1-cart" class="fill">
        {disc(40, 88, 48, BER)}{disc(56, 104, 16, INK)}
        <div id="s1-app" class="abs t700" style="left:104px;top:84px;font-size:38px;line-height:56px">{txt("波波茶舖")}</div>
        <div id="s1-card" class="abs" style="left:28px;top:178px;width:460px;height:320px;border-radius:36px;background:{YEL}">
          <div class="abs" style="left:24px;top:30px">{cup}</div>
          <div id="s1-item" class="abs t700" style="left:200px;top:46px;font-size:50px;line-height:64px">{txt("珍珠奶茶")}</div>
          <div id="s1-qty" class="abs t500" style="left:202px;top:126px;font-size:36px;line-height:48px">{txt("× 1")}</div>
          <div id="s1-price" class="abs t900" style="left:200px;top:196px;font-size:62px;line-height:76px;letter-spacing:-0.02em">{txt("$60")}</div>
        </div>
        <div class="abs" style="left:{BTN['x']}px;top:{BTN['y'] + 14}px;width:{BTN['w']}px;height:{BTN['h']}px;border-radius:64px;background:{INK}"></div>
        <div id="s1-btn" class="abs" style="left:{BTN['x']}px;top:{BTN['y']}px;width:{BTN['w']}px;height:{BTN['h']}px;border-radius:64px;background:{BER}">
          <div id="s1-btn-t" class="abs t900 center" style="inset:0;font-size:58px;letter-spacing:0.02em">{txt("送出訂單")}</div>
          <svg class="abs" style="left:0;top:0" width="{BTN['w']}" height="{BTN['h']}" overflow="visible">
            {"".join(f'<circle id="s1-dot{i}" cx="{BTN["w"]/2 + (i-1)*52}" cy="{BTN["h"]/2}" r="15" fill="{INK}" opacity="0"/>' for i in range(3))}
          </svg>
        </div>
      </div>
      <div id="s1-conf" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:{SC['w']}px;height:{SC['h']}px;background:{MINT};clip-path:circle(0px at {bx}px {by}px)">
        <div id="s1-okdisc" class="abs disc" style="left:128px;top:150px;width:260px;height:260px;background:{MILK};opacity:0">
          <svg class="abs" style="left:0;top:0" width="260" height="260"><path id="s1-check" d="M72 134 L114 176 L190 96" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="200 220" stroke-dashoffset="200"/></svg>
        </div>
        <div id="s1-ok" class="abs t900 center" style="left:0;top:452px;width:{SC['w']}px;height:110px;font-size:90px;letter-spacing:-0.02em;clip-path:inset(-30px 100% -30px -30px)">{txt("訂單成立")}</div>
      </div>
    </div>
    <div class="abs" style="left:205px;top:20px;width:150px;height:34px;border-radius:17px;background:{INK}"></div>
  </div>
  <div class="abs" data-layout-allow-overflow style="left:672px;top:806px;width:128px;height:800px;transform:rotate(-16deg);transform-origin:64px 0">
    <div id="s1-finger" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:128px;height:800px;opacity:0">
      <div class="abs" style="left:0;top:0;width:128px;height:800px;border-radius:64px;background:{INK}"></div>
      <div class="abs" style="left:28px;top:18px;width:72px;height:86px;border-radius:30px 30px 22px 22px;background:{MILK}"></div>
    </div>
  </div>
  <div id="s1-seal" class="abs" style="left:{SEAL['cx']-SEAL['d']//2}px;top:{SEAL['cy']-SEAL['d']//2}px;width:{SEAL['d']}px;height:{SEAL['d']}px">
    {seal_disc(SEAL['d'], SEAL['ring'], MILK, 18)}
    <div id="s1-brand" class="abs t900 center col" style="inset:0;font-size:206px;line-height:1.0;letter-spacing:-0.04em"><div>{txt("波波")}</div><div>{txt("茶舖")}</div></div>
    <div id="s1-fill" class="abs disc" data-layout-allow-occlusion style="left:{SEAL['ring']}px;top:{SEAL['ring']}px;width:{sd}px;height:{sd}px;background:{BER};clip-path:circle(0px at 50% 50%)"></div>
    <div class="abs center" data-layout-allow-overlap style="inset:0">
      <div class="row-base" style="margin-top:-10px">
        <div class="stack t900" style="font-size:460px;line-height:1;letter-spacing:-0.04em">
          <div id="s1-n1" style="opacity:0">{txt("1")}</div><div id="s1-n2" style="opacity:0">{txt("2")}</div><div id="s1-n3" style="opacity:0">{txt("3")}</div>
        </div>
        <div id="s1-sec" class="t900" style="font-size:132px;line-height:1;margin-left:18px;opacity:0">{txt("秒")}</div>
      </div>
    </div>
  </div>
  <div class="abs" data-layout-allow-overflow style="left:{SEAL['cx']-50}px;top:{SEAL['cy']+28-STRAW1_H}px;width:100px;height:{STRAW1_H}px">
    <div id="s1-straw-w" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:100px;height:{STRAW1_H}px;opacity:0">{straw_svg("s1-straw", 100, STRAW1_H)}</div>
  </div>
  <i id="s1-beat-tap" class="clip beat" data-beat="tap" data-start="1.3" data-duration="0.4"></i>
  <i id="s1-beat-count" class="clip beat" data-beat="counter" data-start="3.4" data-duration="0.4"></i>
  <i id="s1-beat-ok" class="clip beat" data-beat="confirmed" data-start="4.9" data-duration="0.4"></i>'''

# finger: rises, hovers, presses, leaves (it moves along its own axis)
set_("#s1-finger", {"y": 900}, 0)
set_("#s1-finger", {"opacity": 1}, 0.40)
fromTo("#s1-finger", {"y": 900}, {"y": 70, "duration": 0.55, "ease": "expo.out"}, 0.40)
fromTo("#s1-finger", {"y": 70}, {"y": 0, "duration": 0.12, "ease": "power3.in"}, TAP - 0.12)
fromTo("#s1-finger", {"y": 0}, {"y": 900, "duration": 0.32, "ease": "power3.in"}, TAP + 0.10)
set_("#s1-finger", {"opacity": 0}, TAP + 0.42)
# the key sinks into its own hard shadow, then comes back up in the busy state
fromTo("#s1-btn", {"y": 0}, {"y": 12, "duration": 0.07, "ease": "power2.out"}, TAP, first=True)
fromTo("#s1-btn", {"y": 12}, {"y": 0, "duration": 0.14, "ease": "power2.out"}, TAP + 0.18)
set_("#s1-btn-t", {"opacity": 0}, TAP + 0.20)
for i in range(3):
    set_(f"#s1-dot{i}", {"opacity": 1}, TAP + 0.20)
    emit(f'tl.fromTo("#s1-dot{i}",{{"y":0}},{{"y":-16,"duration":0.2,"ease":"sine.inOut","repeat":13,"yoyo":true,"immediateRender":false}},{T(TAP + 0.22 + i*0.1)});')
# seal: strawberry wipe from the centre, then the count slams 1 → 2 → 3
fromTo("#s1-fill", {"clipPath": "circle(0px at 50% 50%)"}, {"clipPath": "circle(360px at 50% 50%)", "duration": 0.32, "ease": "power3.out"}, T_WIPE)
set_("#s1-brand", {"opacity": 0}, T_C1)
slam("#s1-n1", T_C1, 1.5, 0.3, -8)
slam("#s1-sec", T_C1, 1.3, 0.3)
set_("#s1-n1", {"opacity": 0}, T_C2)
slam("#s1-n2", T_C2, 1.5, 0.3, 8)
set_("#s1-n2", {"opacity": 0}, T_C3)
slam("#s1-n3", T_C3, 1.5, 0.3, -8)
# confirmation: mint iris from the pressed key — the film's one mint moment
fromTo("#s1-conf", {"clipPath": f"circle(0px at {bx}px {by}px)"},
       {"clipPath": f"circle(760px at {bx}px {by}px)", "duration": 0.34, "ease": "power2.in"}, T_CONF)
set_("#s1-cart", {"opacity": 0}, T_CONF + 0.36)
slam("#s1-okdisc", T_CONF + 0.20, 1.3, 0.3)
fromTo("#s1-check", {"attr": {"stroke-dashoffset": 200}}, {"attr": {"stroke-dashoffset": 0}, "duration": 0.2, "ease": "power2.out"}, T_CONF + 0.28)
mask_in("#s1-ok", T_CONF + 0.26, 0.28)
# 小單 slides out from behind the phone, toward the seal; flinches at the punch
set_("#s1-slip", {"x": -210}, 0)
fromTo("#s1-slip", {"x": -210}, {"x": 0, "duration": 0.38, "ease": "expo.out"}, T_SLIP1)
fromTo("#s1-slip", {"y": 0}, {"y": -26, "duration": 0.12, "ease": "power2.out"}, T_PUNCH1, first=True)
fromTo("#s1-slip", {"y": -26}, {"y": 0, "duration": 0.14, "ease": "power2.in"}, T_PUNCH1 + 0.12)
# the signature: the straw punches the seal film
set_("#s1-straw-w", {"y": -(STRAW1_H + 80)}, 0)
set_("#s1-straw-w", {"opacity": 1}, T_PUNCH1 - 0.2)
fromTo("#s1-straw-w", {"y": -(STRAW1_H + 80)}, {"y": 0, "duration": 0.2, "ease": "power3.in"}, T_PUNCH1 - 0.2)
fromTo("#s1-seal", {"scale": 1}, {"scale": 0.975, "duration": 0.06, "ease": "power2.out"}, T_PUNCH1, first=True)
fromTo("#s1-seal", {"scale": 0.975}, {"scale": 1, "duration": 0.14, "ease": "power2.out"}, T_PUNCH1 + 0.06)
S1_FILE = scene_file("s1", "", s1_body)

# ================================================================ SCENE 2  (6.15 – 13.95, milk white)
S2_START, S2_END = T_PUNCH1, 13.95
begin(S2_START)
R, RING = 190, 28
LIDS = {"F": (690, 330, "前端", YEL), "B": (1170, 750, "後端", YEL),
        "D": (1590, 330, "資料庫", YEL), "S": (330, 780, "儲存空間", TARO)}
K1 = dict(x=40, y=-120, scale=2.0)      # 前端 close: the lid lands where the seal was punched
K2 = dict(x=-420, y=-280, scale=1.4)    # 前端 + 後端
K4 = dict(x=0, y=-10, scale=1.0)        # the whole map
SLIP_W = 100
SLIP_H = SLIP_W * SLIP_AR
STRAW2_H = 860


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return dx / L, dy / L, L


def P(name):
    return LIDS[name][:2]


def rim(a, b, which):
    """Point on lid a's rim toward b ('out'), or on lid b's rim coming from a ('in')."""
    ux, uy, _ = unit(P(a), P(b))
    if which == "out":
        return P(a)[0] + R * ux, P(a)[1] + R * uy
    return P(b)[0] - R * ux, P(b)[1] - R * uy


PIPES = {"p0": ((-220, 330), P("F")), "p1": (P("F"), P("B")), "p2": (P("B"), P("D")), "p3": (P("F"), P("S"))}
PIPE_W, STRIPE_W = 64, 9


def pipe_svg(pid):
    a, b = PIPES[pid]
    ux, uy, L = unit(a, b)
    nx, ny = uy, -ux
    if ny > 0:
        nx, ny = -nx, -ny
    off = 17
    da = f'{r1(L)} {r1(L + 50)}'
    return (f'<line id="{pid}" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{BER}" stroke-width="{PIPE_W}" '
            f'stroke-dasharray="{da}" stroke-dashoffset="{r1(L)}"/>'
            f'<line id="{pid}s" x1="{r1(a[0]+nx*off)}" y1="{r1(a[1]+ny*off)}" x2="{r1(b[0]+nx*off)}" y2="{r1(b[1]+ny*off)}" '
            f'stroke="{MILK}" stroke-width="{STRIPE_W}" stroke-dasharray="{da}" stroke-dashoffset="{r1(L)}"/>')


def pipe_reveal(pid, s0, s1_, t, dur, ease):
    L = unit(*PIPES[pid])[2]
    for sel in (f"#{pid}", f"#{pid}s"):
        fromTo(sel, {"attr": {"stroke-dashoffset": r1(L * (1 - s0))}},
               {"attr": {"stroke-dashoffset": r1(L * (1 - s1_))}, "duration": dur, "ease": ease}, t)


def s_of(pid, pt):
    a, b = PIPES[pid]
    ux, uy, L = unit(a, b)
    return ((pt[0] - a[0]) * ux + (pt[1] - a[1]) * uy) / L


def pt_of(pid, s):
    a, b = PIPES[pid]
    return a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s


PEARLS = {}


def plan_pearls(pid, s_from, s_to, spacing=54):
    L = unit(*PIPES[pid])[2]
    n = int((s_to - s_from) * L // spacing) + 1
    PEARLS[pid] = [(f"{pid}-q{k}", s_to - k * spacing / L) for k in range(n)]


F_IN = (500, 330)
F_OUT_B, B_IN = rim("F", "B", "out"), rim("F", "B", "in")
B_OUT_D, D_IN = rim("B", "D", "out"), rim("B", "D", "in")
F_OUT_S, S_IN = rim("F", "S", "out"), rim("F", "S", "in")
plan_pearls("p0", s_of("p0", (-20, 330)), s_of("p0", (F_IN[0] - 62, 330)))
plan_pearls("p1", s_of("p1", F_OUT_B) + 0.07, s_of("p1", B_IN) - 0.2)
plan_pearls("p2", s_of("p2", B_OUT_D) + 0.08, s_of("p2", D_IN) - 0.2)
plan_pearls("p3", s_of("p3", F_OUT_S) + 0.08, s_of("p3", S_IN) - 0.2)


def roll_pearls(pid, t0, dur, s_start, lag=0.055):
    for k, (qid, s) in enumerate(PEARLS[pid]):
        x0, y0 = pt_of(pid, s_start)
        x1, y1 = pt_of(pid, s)
        ts = t0 + 0.04 + k * lag
        set_(f"#{qid}", {"opacity": 1}, ts)
        fromTo(f"#{qid}", {"x": r1(x0), "y": r1(y0)}, {"x": r1(x1), "y": r1(y1), "duration": dur, "ease": "power3.out"}, ts)


def lid_html(k):
    cx, cy, name, col = LIDS[k]
    return (f'<div id="lid-{k}" class="abs" style="left:{cx-R}px;top:{cy-R}px;width:{2*R}px;height:{2*R}px;opacity:0">'
            + seal_disc(2 * R, RING, col, 12) +
            f'<div id="lid-{k}-t" class="abs t700 center" style="inset:0;font-size:64px;letter-spacing:0.02em">{txt(name)}</div></div>')


def slip_xy(pt):
    return {"x": r1(pt[0] - SLIP_W / 2), "y": r1(pt[1] - SLIP_H / 2)}


def move(sel, a, b, t, dur, ease, first=False):
    fromTo(sel, slip_xy(a), dict(slip_xy(b), duration=round(dur, 3), ease=ease), t, first=first)


def hop(sel, a, b, t, dur, lift=60):
    """Arc from a to b over a lid: x eases through, y rises then falls."""
    peak = min(a[1], b[1]) - lift
    fromTo(sel, {"x": r1(a[0] - SLIP_W / 2)}, {"x": r1(b[0] - SLIP_W / 2), "duration": dur, "ease": "power1.inOut"}, t)
    fromTo(sel, {"y": r1(a[1] - SLIP_H / 2)}, {"y": r1(peak - SLIP_H / 2), "duration": dur / 2, "ease": "power2.out"}, t)
    fromTo(sel, {"y": r1(peak - SLIP_H / 2)}, {"y": r1(b[1] - SLIP_H / 2), "duration": dur / 2, "ease": "power2.in"}, t + dur / 2)
    fromTo(f"{sel}-in", {"scaleY": 0.86, "scaleX": 1.06}, {"scaleY": 1, "scaleX": 1, "duration": 0.16, "ease": "power2.out"}, t)


def crouch(sel, t):
    fromTo(f"{sel}-in", {"scaleY": 1, "scaleX": 1}, {"scaleY": 0.86, "scaleX": 1.06, "duration": 0.08, "ease": "power2.out"}, t)


def land(sel, t):
    fromTo(f"{sel}-in", {"scaleY": 0.9, "scaleX": 1.04}, {"scaleY": 1, "scaleX": 1, "duration": 0.18, "ease": "power2.out"}, t)


S2_IRIS_C = (SEAL['cx'], SEAL['cy'])
S2_PUNCH_C = (330, 780 + K4["y"])
s2_body = f'''
  <div id="s2-iris" class="fill" data-layout-allow-occlusion style="clip-path:circle(50px at {S2_IRIS_C[0]}px {S2_IRIS_C[1]}px)">
    <div class="fill" style="background:{MILK}"></div>
    <div id="s2-world" class="abs" data-layout-allow-overflow style="left:0;top:0;width:{W}px;height:{H}px">
      <svg class="abs" style="left:0;top:0" width="{W}" height="{H}" overflow="visible">
        {"".join(pipe_svg(p) for p in PIPES)}
        {"".join(pearl(qid) for pid in PEARLS for qid, _ in PEARLS[pid])}
      </svg>
      {"".join(lid_html(k) for k in "FBDS")}
      <div id="s2-slip" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:{SLIP_W}px;height:{r1(SLIP_H)}px">
        <div id="s2-slip-in" class="abs" style="left:0;top:0;width:{SLIP_W}px;height:{r1(SLIP_H)}px">{slip("s2-slip", SLIP_W)}</div>
      </div>
    </div>
    <div class="abs" data-layout-allow-overflow style="left:{S2_IRIS_C[0]-50}px;top:{S2_IRIS_C[1]+28-STRAW1_H}px;width:100px;height:{STRAW1_H}px">
      <div id="s2-straw-w" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:100px;height:{STRAW1_H}px">{straw_svg("s2-straw", 100, STRAW1_H)}</div>
    </div>
  </div>
  <div class="abs" data-layout-allow-overflow style="left:{S2_PUNCH_C[0]-36}px;top:{S2_PUNCH_C[1]+18-STRAW2_H}px;width:72px;height:{STRAW2_H}px">
    <div id="s2-straw2-w" class="abs" data-layout-allow-occlusion style="left:0;top:0;width:72px;height:{STRAW2_H}px;opacity:0">{straw_svg("s2-straw2", 72, STRAW2_H)}</div>
  </div>
  <i id="s2-beat-front" class="clip beat" data-beat="front" data-start="{r1(7.2 - S2_START)}" data-duration="0.4"></i>
  <i id="s2-beat-back" class="clip beat" data-beat="back" data-start="{r1(9.2 - S2_START)}" data-duration="0.4"></i>
  <i id="s2-beat-db" class="clip beat" data-beat="database" data-start="{r1(10.3 - S2_START)}" data-duration="0.4"></i>
  <i id="s2-beat-store" class="clip beat" data-beat="storage" data-start="{r1(11.7 - S2_START)}" data-duration="0.4"></i>
  <i id="s2-beat-map" class="clip beat" data-beat="map" data-start="{r1(12.9 - S2_START)}" data-duration="0.4"></i>'''

T_IN, T_F = 6.45, 7.00
T_HOP1, T_SLIDE1, T_B = 8.03, 8.39, 8.75
T_CUT2 = 8.50
T_HOP2, T_SLIDE2, T_D = 9.52, 9.86, 10.16
T_CUT4 = 9.95
T_ZIP, T_S = 10.75, 11.75
T_PUNCH2 = 13.45

fromTo("#s2-iris", {"clipPath": f"circle(50px at {S2_IRIS_C[0]}px {S2_IRIS_C[1]}px)"},
       {"clipPath": f"circle(1650px at {S2_IRIS_C[0]}px {S2_IRIS_C[1]}px)", "duration": 0.35, "ease": "power2.in"}, S2_START, first=True)
fromTo("#s2-straw-w", {"y": 0}, {"y": -(STRAW1_H + 80), "duration": 0.25, "ease": "power3.in"}, 6.45, first=True)
set_("#s2-straw-w", {"opacity": 0}, 6.71)
# camera: three framings, hard cuts on motion
set_("#s2-world", dict(K1, transformOrigin="0 0"), S2_START)
set_("#s2-world", K2, T_CUT2)
set_("#s2-world", K4, T_CUT4)
for pid in PEARLS:                      # pearls start hidden and parked
    for qid, _ in PEARLS[pid]:
        set_(f"#{qid}", {"opacity": 0, "x": -300, "y": -300}, S2_START)

SL = "#s2-slip"
set_(SL, slip_xy((-80, 330)), S2_START)
set_(f"{SL}-in", {"transformOrigin": "50% 100%"}, S2_START)
# entry: from the phone side into 前端
move(SL, (-80, 330), F_IN, T_IN, 0.55, "power3.out", first=True)
pipe_reveal("p0", 0, s_of("p0", F_IN), T_IN, 0.55, "power3.out")
roll_pearls("p0", T_IN, 0.6, s_of("p0", (-60, 330)), lag=0.035)
slam("#lid-F", T_F, 1.3, 0.3)
land(SL, T_F - 0.02)
# 前端 → 後端 (cut wider on the slide)
crouch(SL, T_HOP1 - 0.08)
hop(SL, F_IN, F_OUT_B, T_HOP1, T_SLIDE1 - T_HOP1, lift=130)
move(SL, F_OUT_B, B_IN, T_SLIDE1, T_B - T_SLIDE1, "power2.out")
pipe_reveal("p1", s_of("p1", F_OUT_B), s_of("p1", B_IN), T_SLIDE1, T_B - T_SLIDE1, "power2.out")
roll_pearls("p1", T_SLIDE1, 0.5, s_of("p1", F_OUT_B) - 0.1)
slam("#lid-B", T_B, 1.3, 0.3)
land(SL, T_B - 0.02)
# 後端 → 資料庫 (cut to the whole map)
crouch(SL, T_HOP2 - 0.08)
hop(SL, B_IN, B_OUT_D, T_HOP2, T_SLIDE2 - T_HOP2)
move(SL, B_OUT_D, D_IN, T_SLIDE2, T_D - T_SLIDE2, "power2.out")
pipe_reveal("p2", s_of("p2", B_OUT_D), s_of("p2", D_IN), T_SLIDE2, T_D - T_SLIDE2, "power2.out")
roll_pearls("p2", T_SLIDE2, 0.45, s_of("p2", B_OUT_D) - 0.1)
slam("#lid-D", T_D, 1.3, 0.3)
land(SL, T_D - 0.02)
# the reply: zip back along the straws to 前端, then the side trip to 儲存空間
segs = [(D_IN, P("B")), (P("B"), P("F")), (P("F"), S_IN)]
Ls = [math.dist(a, b) for a, b in segs]
v = (2 * Ls[0] + Ls[1] + 2 * Ls[2]) / (T_S - T_ZIP)     # speeds match across the joins
t = T_ZIP
crouch(SL, T_ZIP - 0.08)
fromTo(f"{SL}-in", {"scaleY": 0.86, "scaleX": 1.06}, {"scaleY": 1, "scaleX": 1, "duration": 0.16, "ease": "power2.out"}, T_ZIP)
for (a, b), L, ease in zip(segs, Ls, ["power1.in", "none", "power1.out"]):
    dur = (2 * L if ease != "none" else L) / v
    move(SL, a, b, t, dur, ease)
    if ease == "power1.out":
        pipe_reveal("p3", 0, s_of("p3", S_IN), t, round(dur, 3), ease)
        roll_pearls("p3", t, 0.45, s_of("p3", F_OUT_S) - 0.12, lag=0.06)
    t += dur
fromTo(SL, {"filter": "blur(0px)"}, {"filter": "blur(3px)", "duration": 0.35, "ease": "power1.in"}, T_ZIP + 0.1, first=True)
fromTo(SL, {"filter": "blur(3px)"}, {"filter": "blur(0px)", "duration": 0.4, "ease": "power1.out"}, T_ZIP + 0.5)
slam("#lid-S", T_S, 1.3, 0.3)
land(SL, T_S - 0.02)
# the signature again: the straw punches 儲存空間, which opens onto the title
set_("#s2-straw2-w", {"y": -(STRAW2_H + 80)}, S2_START)
set_("#s2-straw2-w", {"opacity": 1}, T_PUNCH2 - 0.2)
fromTo("#s2-straw2-w", {"y": -(STRAW2_H + 80)}, {"y": 0, "duration": 0.2, "ease": "power3.in"}, T_PUNCH2 - 0.2)
fromTo("#lid-S", {"scale": 1}, {"scale": 0.97, "duration": 0.06, "ease": "power2.out"}, T_PUNCH2)
S2_FILE = scene_file("s2", "", s2_body)

# ================================================================ SCENE 3  (13.45 – 20, yellow)
S3_START = T_PUNCH2
begin(S3_START)
S3_IRIS_C = S2_PUNCH_C
TS = dict(cx=1540, cy=380, d=560, ring=30)       # title seal
RULE_Y, RULE_W = 930, 72
SLIP3_W = 140
SLIP3_H = SLIP3_W * SLIP_AR
SL3_END = (1475, RULE_Y - SLIP3_H / 2 + 8)
SL3_DROP = (449, RULE_Y - SLIP3_H / 2 + 8)
SL3_START = (S_IN[0], S_IN[1] + K4["y"])          # exactly where scene 2 leaves 小單 on screen
RULE_X0, RULE_X1 = -120, 1440
T3_IRIS_END = 13.90
T3_DROP, T3_SLIDE, T3_LAND = 13.72, 13.92, 14.42
T3_SEAL, T3_L1, T3_L2, T3_KICK = 14.30, 14.55, 14.70, 14.95
T3_BLINK = 16.60
T3_STRAW = 18.30
STRAW3 = dict(w=84, h=380, tip=(1690, 255), rot=18)

rule_L = RULE_X1 - RULE_X0
rule_pearls = [(f"rq{k}", 60 + 96 * k) for k in range(14)]

s3_css = '''
#root .title { font-size:140px; line-height:165px; letter-spacing:-0.03em; white-space:nowrap; font-feature-settings:"halt"; }'''
s3_body = f'''
  <div id="s3-iris" class="fill" data-layout-allow-occlusion style="clip-path:circle(40px at {S3_IRIS_C[0]}px {S3_IRIS_C[1]}px)">
    <div id="s3-ground" class="fill" data-layout-allow-occlusion style="background:{YEL}"></div>
    <svg class="abs" data-layout-allow-overflow style="left:0;top:0" width="{W}" height="{H}" overflow="visible">
      <line id="rule" x1="{RULE_X0}" y1="{RULE_Y}" x2="{RULE_X1}" y2="{RULE_Y}" stroke="{BER}" stroke-width="{RULE_W}" stroke-dasharray="{rule_L} {rule_L+50}" stroke-dashoffset="{rule_L}"/>
      <line id="rules" x1="{RULE_X0}" y1="{RULE_Y-19}" x2="{RULE_X1}" y2="{RULE_Y-19}" stroke="{MILK}" stroke-width="10" stroke-dasharray="{rule_L} {rule_L+50}" stroke-dashoffset="{rule_L}"/>
      {"".join(pearl(qid, 22) for qid, _ in rule_pearls)}
    </svg>
    <div id="s3-seal" class="abs" style="left:{TS['cx']-TS['d']//2}px;top:{TS['cy']-TS['d']//2}px;width:{TS['d']}px;height:{TS['d']}px;opacity:0">
      {seal_disc(TS['d'], TS['ring'], MILK, 16)}
      <div class="abs center" style="inset:0">
        <div class="row-mid t900" style="margin-top:-34px">
          <span style="font-size:92px;line-height:1;margin-top:40px">{txt("第")}</span><span style="font-size:350px;line-height:1;color:{BER};margin:0 20px;letter-spacing:-0.04em">{txt("1")}</span><span style="font-size:92px;line-height:1;margin-top:40px">{txt("集")}</span>
        </div>
      </div>
    </div>
    <div id="s3-kick" class="abs t700" style="left:240px;top:420px;font-size:50px;line-height:64px;letter-spacing:0.04em;white-space:nowrap;clip-path:inset(-30px 100% -30px -30px)">{txt("雲端產品是怎麼跑起來的")}</div>
    <div id="s3-l1" class="abs t900 title" style="left:232px;top:500px;clip-path:inset(-30px 100% -30px -30px)">{txt("一個雲端產品，")}</div>
    <div id="s3-l2" class="abs t900 title" style="left:232px;top:665px;clip-path:inset(-30px 100% -30px -30px)">{txt("實際由什麼組成？")}</div>
  </div>
  <div class="abs" data-layout-allow-overflow style="left:{STRAW3['tip'][0]-STRAW3['w']//2}px;top:{STRAW3['tip'][1]-STRAW3['h']}px;width:{STRAW3['w']}px;height:{STRAW3['h']}px;transform:rotate({STRAW3['rot']}deg);transform-origin:{STRAW3['w']//2}px {STRAW3['h']}px">
    <div id="s3-straw-w" class="abs" style="left:0;top:0;width:{STRAW3['w']}px;height:{STRAW3['h']}px;opacity:0">{straw_svg("s3-straw", STRAW3['w'], STRAW3['h'])}</div>
  </div>
  <div id="s3-slip" class="abs" style="left:0;top:0;width:{SLIP3_W}px;height:{r1(SLIP3_H)}px">
    <div id="s3-slip-in" class="abs" style="left:0;top:0;width:{SLIP3_W}px;height:{r1(SLIP3_H)}px">{slip("s3-slip", SLIP3_W)}</div>
  </div>
  <i id="s3-beat-title" class="clip beat" data-beat="title" data-start="{r1(15.2 - S3_START)}" data-duration="0.4"></i>
  <i id="s3-beat-end" class="clip beat" data-beat="end" data-start="{r1(19.2 - S3_START)}" data-duration="0.4"></i>'''

fromTo("#s3-iris", {"clipPath": f"circle(40px at {S3_IRIS_C[0]}px {S3_IRIS_C[1]}px)"},
       {"clipPath": f"circle(2050px at {S3_IRIS_C[0]}px {S3_IRIS_C[1]}px)", "duration": T3_IRIS_END - S3_START, "ease": "power2.in"}, S3_START, first=True)
k0 = 1 / 1.4
S3 = "#s3-slip"


def s3xy(pt):
    return {"x": r1(pt[0] - SLIP3_W / 2), "y": r1(pt[1] - SLIP3_H / 2)}


set_(S3, dict(s3xy(SL3_START), scale=k0, transformOrigin="50% 50%"), S3_START)
set_(f"{S3}-in", {"transformOrigin": "50% 100%"}, S3_START)
fromTo(S3, s3xy(SL3_START), dict(s3xy((SL3_START[0], SL3_START[1] - 24)), duration=0.12, ease="power2.out"), S3_START, first=True)
fromTo(S3, dict(s3xy((SL3_START[0], SL3_START[1] - 24)), scale=k0), dict(s3xy(SL3_DROP), scale=1, duration=T3_SLIDE - T3_DROP, ease="power2.in"), T3_DROP)
fromTo(S3, s3xy(SL3_DROP), dict(s3xy(SL3_END), duration=T3_LAND - T3_SLIDE, ease="power3.out"), T3_SLIDE)
fromTo(f"{S3}-in", {"scaleY": 0.88, "scaleX": 1.05}, {"scaleY": 1, "scaleX": 1, "duration": 0.18, "ease": "power2.out"}, T3_SLIDE, first=True)
land(S3, T3_LAND)


def rule_to(x):
    return r1(rule_L - (x - RULE_X0))


for sel in ("#rule", "#rules"):
    fromTo(sel, {"attr": {"stroke-dashoffset": rule_L}}, {"attr": {"stroke-dashoffset": rule_to(SL3_DROP[0])}, "duration": T3_SLIDE - T3_DROP, "ease": "power2.in"}, T3_DROP)
    fromTo(sel, {"attr": {"stroke-dashoffset": rule_to(SL3_DROP[0])}}, {"attr": {"stroke-dashoffset": rule_to(SL3_END[0] + 10)}, "duration": T3_LAND - T3_SLIDE, "ease": "power3.out"}, T3_SLIDE)
for qid, _ in rule_pearls:
    set_(f"#{qid}", {"opacity": 0, "x": -60, "y": RULE_Y}, S3_START)
for k, (qid, x) in enumerate(reversed(rule_pearls)):
    ts = T3_DROP + 0.12 + k * 0.035
    set_(f"#{qid}", {"opacity": 1}, ts)
    fromTo(f"#{qid}", {"x": -60, "y": RULE_Y}, {"x": x, "y": RULE_Y, "duration": 0.7, "ease": "power3.out"}, ts)
slam("#s3-seal", T3_SEAL, 1.3, 0.34, -10)
for sel, t3 in (("#s3-l1", T3_L1), ("#s3-l2", T3_L2), ("#s3-kick", T3_KICK)):
    mask_in(sel, t3)
fromTo("#s3-slip-eyes", {"scaleY": 1}, {"scaleY": 0.12, "duration": 0.07, "ease": "power2.in", "transformOrigin": "50% 50%"}, T3_BLINK, first=True)
fromTo("#s3-slip-eyes", {"scaleY": 0.12}, {"scaleY": 1, "duration": 0.1, "ease": "power2.out", "transformOrigin": "50% 50%"}, T3_BLINK + 0.07)
set_("#s3-straw-w", {"y": -(STRAW3['h'] + 260)}, S3_START)
set_("#s3-straw-w", {"opacity": 1}, T3_STRAW)
fromTo("#s3-straw-w", {"y": -(STRAW3['h'] + 260)}, {"y": 0, "duration": 0.2, "ease": "power3.in"}, T3_STRAW)
end_y = s3xy(SL3_END)["y"]
fromTo(S3, {"y": end_y}, {"y": end_y - 22, "duration": 0.12, "ease": "power2.out"}, T3_STRAW + 0.2)
fromTo(S3, {"y": end_y - 22}, {"y": end_y, "duration": 0.14, "ease": "power2.in"}, T3_STRAW + 0.32)
S3_FILE = scene_file("s3", s3_css, s3_body)

# ================================================================ root
index = f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>Look B — 封膜海報</title>
<script src="assets/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{YEL}; }}
#root {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; background:{YEL}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="20" data-width="{W}" data-height="{H}">
  <div id="s1" data-composition-id="s1" data-composition-src="compositions/s1.html" data-start="{S1_START}" data-duration="{S1_END - S1_START}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>
  <div id="s2" data-composition-id="s2" data-composition-src="compositions/s2.html" data-start="{S2_START}" data-duration="{r1(S2_END - S2_START)}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>
  <div id="s3" data-composition-id="s3" data-composition-src="compositions/s3.html" data-start="{S3_START}" data-duration="{r1(20 - S3_START)}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
'''

(HERE / "compositions").mkdir(exist_ok=True)
(HERE / "index.html").write_text(index)
for name, body in (("s1", S1_FILE), ("s2", S2_FILE), ("s3", S3_FILE)):
    (HERE / f"compositions/{name}.html").write_text(body)
chars = set("".join(texts)) | set("0123456789$×秒 ")
(HERE / "work").mkdir(exist_ok=True)
(HERE / "work/font-chars.txt").write_text("".join(sorted(chars)))
print(f"written: index.html + 3 scenes, {len(chars)} glyphs")
