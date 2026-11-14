"""Group B's flat illustrations (the inside of the bar, the ledger, the stockroom, the machine hall, the cloud).
Station language from TREATMENT.md: 4 px ink line, flat tea-tone and white fills, no shading, no perspective.
Every function returns markup; on-screen words are passed in from build.py (exactly the storyboard's code text).
"""
INK, INK2, RULE, CANVAS, W = "#111827", "#4B5563", "#E5E7EB", "#FAFAF7", "#FFFFFF"
MILK, MAT, ORDER, BLUE, RED = "#C9A27E", "#7FB77E", "#FF6B3D", "#0072CE", "#E4002B"
ST = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
TXT = "position:absolute;white-space:nowrap;line-height:1;color:#111827;font-weight:900"


def svg(w, h, body, extra=""):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;{extra}">{body}</svg>'


def hand(side):
    """A mitten hand, palm centre at (0, 0), forearm going down; side -1 = left hand."""
    return (f'<g {ST}><rect x="-25" y="34" width="50" height="330" rx="20" fill="{W}"/>'
            f'<rect x="-30" y="30" width="60" height="18" rx="6" fill="{INK}"/>'
            f'<ellipse cx="{side * 36}" cy="-4" rx="13" ry="21" fill="{W}" transform="rotate({side * -18} {side * 36} -4)"/>'
            f'<rect x="-34" y="-46" width="68" height="82" rx="30" fill="{W}"/>'
            f'<path d="M-12 -40 V-20 M8 -40 V-20" fill="none" stroke-width="3"/></g>')


def cup(x, fill, base=400):
    return (f'<path d="M{x + 6} {base} L{x} {base - 56} H{x + 42} L{x + 36} {base} Z" fill="{W}"/>'
            f'<path d="M{x + 2.7} {base - 30} L{x + 6} {base} H{x + 36} L{x + 39.3} {base - 30} Z" fill="{fill}"/>'
            f'<path d="M{x - 6} {base - 56} H{x + 48}" stroke-width="7" fill="none"/>')


def bar_html(cid, card, rows_y, texts, done=False):
    """後端 = the bar, opened: shelf of jars (the pearl jar has a level), the rule card, the bar top 小單 stands on
    (panel-inner px 1092 × 632; bar top at y 400–432). The clerk's arms are drawn by BK.arm in the screen layer."""
    s = f'<g {ST}>'
    s += f'<path d="M0 316 H1092" stroke="{RULE}" stroke-width="10" fill="none"/>'
    # shelf of jars, upper left
    s += f'<rect x="30" y="176" width="380" height="16" rx="4" fill="{MILK}"/><path d="M70 192 V216 L94 192 M370 192 V216 L346 192" fill="none"/>'
    s += f'<rect x="48" y="100" width="64" height="76" rx="12" fill="{MAT}"/><rect x="42" y="88" width="76" height="16" rx="4" fill="{W}"/>'
    s += f'<rect x="128" y="112" width="58" height="64" rx="12" fill="{MILK}"/><rect x="122" y="100" width="70" height="16" rx="4" fill="{W}"/>'
    pearls = "".join(f'<circle cx="{236 + c * 22 + (11 if r % 2 else 0)}" cy="{162 - r * 17}" r="9.5"/>'
                     for r in range(6) for c in range(6 if r % 2 == 0 else 5))
    jl = 'y="86" height="104"' if done else 'y="150" height="20"'
    s += (f'<g id="{cid}-jar"><defs><clipPath id="{cid}-jc"><rect id="{cid}-jl" x="222" {jl} width="136"/></clipPath></defs>'
          f'<rect x="218" y="50" width="144" height="126" rx="18" fill="{W}"/>'
          f'<g clip-path="url(#{cid}-jc)" fill="{INK}" stroke="none">{pearls}</g>'
          f'<rect x="218" y="50" width="144" height="126" rx="18" fill="none"/>'
          f'<rect x="206" y="32" width="168" height="22" rx="6" fill="{MILK}"/>'
          f'<path d="M366 82 H384 M366 112 H378 M366 142 H384" fill="none" stroke-width="4"/></g>')
    # bar top + front
    s += f'<rect x="16" y="400" width="1060" height="32" rx="6" fill="{W}"/>'
    s += f'<rect x="30" y="432" width="1032" height="200" fill="{MILK}"/><rect x="30" y="432" width="1032" height="14" fill="{MAT}"/>'
    s += '<path d="' + " ".join(f"M{30 + i * 103.2:.1f} 446 V632" for i in range(1, 10)) + '" fill="none"/>'
    # things on the bar top: shaker, two cups
    s += f'<path d="M98 400 L92 338 H132 L126 400 Z" fill="{W}"/><rect x="86" y="320" width="52" height="20" rx="6" fill="{W}"/><rect x="104" y="306" width="16" height="16" rx="3" fill="{INK}"/><path d="M100 368 H124" fill="none"/>'
    s += cup(166, MILK) + cup(226, MAT)
    s += "</g>"
    html = svg(1092, 632, s)
    # the rule card (HTML text: the checker can read it), hinged at its top
    cw, ch = card["w"], card["h"]
    c = (f'<div id="{cid}-card" style="position:absolute;left:{card["x"]}px;top:{card["y"]}px;width:{cw}px;height:{ch}px;'
         f'background:#FFFFFF;border:4px solid #111827;border-radius:14px;z-index:2">'
         f'<i style="position:absolute;left:{cw / 2 - 54}px;top:-24px;width:100px;height:30px;border-radius:8px;background:#111827"></i>')
    for i, (y, t) in enumerate(zip(rows_y, texts)):
        c += (f'<i style="position:absolute;left:23px;top:{y - 29}px;width:58px;height:58px;border:4px solid #111827;border-radius:50%;box-sizing:border-box"></i>'
              f'<div id="{cid}-r{i}" style="{TXT};left:100px;top:{y - 28}px;font-size:54px">{t}</div>' + (tick_svg(52, y) if done else ""))
        if i < len(rows_y) - 1:
            c += f'<i style="position:absolute;left:22px;right:22px;top:{(y + rows_y[i + 1]) / 2 - 2}px;height:4px;background:#E5E7EB"></i>'
    return html + c + "</div>"


def dan_tag(t_ok, t_bad, stamp):
    """Added inside 小單's SVG body (local units: slip x −50…50, y −150…−16): a price tag on a string from
    the cap's corner (text centre 93, −83), the struck amount, and the 重算 impression (hidden until stamped)."""
    tag = (f'<g class="bt-tag" data-layout-ignore=""><path d="M46 -140 Q60 -128 64 -100" fill="none" stroke="{INK}" stroke-width="3"/>'
           f'<g transform="rotate(4 64 -100)"><path d="M60 -104 H126 Q130 -104 130 -100 V-62 Q130 -58 126 -58 H60 L52 -70 V-92 Z" fill="{MILK}" {ST.replace("4", "3", 1)}/>'
           f'<circle cx="62" cy="-81" r="4" fill="{W}" stroke="{INK}" stroke-width="2.5"/>'
           f'<g class="bt-55"><text x="96" y="-72" text-anchor="middle" font-size="27" font-weight="900" fill="{INK}">{t_ok}</text></g>'
           f'<g class="bt-1"><text x="96" y="-72" text-anchor="middle" font-size="27" font-weight="900" fill="{INK}">{t_bad}</text></g>'
           f'<path class="bt-x" d="M72 -66 L120 -97" stroke="{RED}" stroke-width="7" stroke-linecap="round"/></g></g>')
    # the 重算 impression the stamp block leaves: a bold ink stamp mark across the lower body
    st = (f'<g class="bt-stamp" data-layout-ignore="" transform="translate(0 -45) rotate(-6)"><g class="bt-stampin">'
          f'<rect x="-47" y="-23" width="94" height="46" rx="6" fill="{W}" stroke="{INK}" stroke-width="5"/>'
          f'<text x="0" y="11" text-anchor="middle" font-size="31" font-weight="900" fill="{INK}" letter-spacing="1">{stamp}</text></g></g>')
    return tag + st


def tick_svg(x, y):
    """S.tick's finished state (disc + check), for rebuilt frames; (x, y) = centre in the parent's px."""
    return (f'<svg width="64" height="64" viewBox="-32 -32 64 64" style="position:absolute;left:{x - 32}px;top:{y - 32}px;overflow:visible">'
            f'<circle r="29" fill="{W}" stroke="{INK}" stroke-width="4"/><path d="M -14 1 L -4 11 L 15 -10" fill="none" stroke="{INK}" '
            f'stroke-width="7" style="stroke-linecap:round;stroke-linejoin:round"/></svg>')


# ------------------------------------------------------------------ 資料庫 = the ledger, opened (panel-inner 1192 × 692)
LED = {"w": 1192, "h": 692, "head": (80, 146), "row0": 146, "rowh": 32, "nrows": 9, "me": (434, 512),
       "cols": [(70, 250), (250, 520), (520, 860), (860, 1110)]}


def _bars(seed, cols, y, h=8):
    """Handwriting texture for one ledger row: one ink2 bar per column, seeded lengths."""
    import random
    r = random.Random(seed)
    s = ""
    for (x0, x1) in cols:
        L = (x1 - x0 - 50) * r.uniform(0.45, 0.9)
        s += f'<path d="M{x0 + 22} {y} H{x0 + 22 + L:.0f}" stroke="{INK2}" stroke-width="{h}" stroke-linecap="round"/>'
    return s


def ledger_html(cid, headers, cells, rows_done=0, me_done=False, cells_done=0, headers_done=0, marks=False, extra=""):
    """The register: ring binding on top, milk-tea header band (誰 門市 品項 金額), nine texture rows written by the
    slips (ids {cid}-row0..8, each its own block so it can land crooked), 小單's row (id {cid}-me) outlined with a
    tangerine band, its four cells ({cid}-c0..3); the rest of the page ruled and empty."""
    w, h = LED["w"], LED["h"]
    hy0, hy1 = LED["head"]
    cols = LED["cols"]
    s = f'<g {ST}>'
    s += f'<rect x="0" y="0" width="{w}" height="58" fill="{INK}" stroke="none"/>'
    s += "".join(f'<rect x="{60 + i * 120}" y="20" width="44" height="18" rx="9" fill="{CANVAS}" stroke="none"/>' for i in range(10))
    s += f'<path d="M40 {hy0} V{h}" stroke="{MILK}" stroke-width="4" fill="none"/>'
    s += "".join(f'<path d="M30 {y} H{w - 30}" stroke="{RULE}" stroke-width="3" fill="none"/>' for y in range(560, h, 44))
    s += f'<rect x="30" y="{hy0}" width="{w - 60}" height="{hy1 - hy0}" fill="{MILK}"/>'
    s += "".join(f'<path d="M{x1} {hy1} V{LED["me"][1]}" stroke="{RULE}" stroke-width="3" fill="none"/>' for (_, x1) in cols[:-1])
    s += f'<path d="M1150 58 V330 L1136 314 L1122 330 V58" fill="{MAT}"/>'
    s += "</g>"
    html = svg(w, h, s)
    for i, (t, (x0, x1)) in enumerate(zip(headers, cols)):
        vis = "" if i < headers_done else ";opacity:0"
        html += f'<div id="{cid}-h{i}" style="{TXT};left:{x0 + 22}px;top:{(hy0 + hy1) / 2 - 26}px;font-size:52px{vis}">{t}</div>'
    for i in range(LED["nrows"]):
        y0 = LED["row0"] + i * LED["rowh"]
        vis = "" if i < rows_done else ";opacity:0"
        html += (f'<div id="{cid}-row{i}" style="position:absolute;left:30px;top:{y0}px;width:{w - 60}px;height:{LED["rowh"]}px;'
                 f'border-bottom:3px solid {RULE};box-sizing:border-box{vis}">'
                 f'<svg width="{w - 60}" height="{LED["rowh"]}" viewBox="30 {y0} {w - 60} {LED["rowh"]}" style="position:absolute;left:0;top:0">'
                 f'{_bars(i * 7 + 3, cols, y0 + LED["rowh"] / 2)}</svg></div>')
    my0, my1 = LED["me"]
    vis = "" if me_done else ";opacity:0"
    html += (f'<div id="{cid}-me" style="position:absolute;left:30px;top:{my0}px;width:{w - 60}px;height:{my1 - my0}px;'
             f'border:4px solid {INK};border-radius:10px;background:{W};overflow:hidden{vis}">'
             f'<i style="position:absolute;left:0;top:0;width:16px;height:100%;background:{ORDER}"></i>')
    for i, (t, (x0, x1)) in enumerate(zip(cells, cols)):
        vis = "" if i < cells_done else ";opacity:0"
        html += f'<div id="{cid}-c{i}" style="{TXT};font-weight:700;left:{x0 - 30 + 22}px;top:{(my1 - my0) / 2 - 28}px;font-size:48px{vis}">{t}</div>'
    html += "</div>"
    return html + extra


def row_card(cid, cells, w=1132, h=78):
    """A copy of 小單's row that can leave the ledger (the lookup result)."""
    cols = LED["cols"]
    html = (f'<div id="{cid}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;border:5px solid {INK};border-radius:12px;'
            f'background:{W};overflow:hidden"><i style="position:absolute;left:0;top:0;width:16px;height:100%;background:{ORDER}"></i>')
    for t, (x0, _) in zip(cells, cols):
        html += f'<div style="{TXT};font-weight:700;left:{x0 - 30 + 22}px;top:{h / 2 - 30}px;font-size:48px">{t}</div>'
    return html + "</div>"


def new_row(cid, done_text=""):
    """S06: the one line the ledger keeps about the photo — blue band (the photo's line), typed text (66 px world)."""
    return (f'<div id="{cid}-new" style="position:absolute;left:30px;top:548px;width:1132px;height:96px;border:4px solid {INK};'
            f'border-radius:10px;background:{W};overflow:hidden{"" if done_text else ";opacity:0"}">'
            f'<i style="position:absolute;left:0;top:0;width:16px;height:100%;background:{BLUE}"></i>'
            f'<div id="{cid}-newt" style="{TXT};left:52px;top:14px;font-size:66px">{done_text}</div></div>')


# ------------------------------------------------------------------ 儲存空間 = the stockroom shelves, opened (inner 1292 × 552)
STOCK = {"w": 1292, "h": 552, "posts": [30, 446, 862, 1240], "planks": [160, 330, 500],
         "slots": {"photo": (655, 330), "video": (1050, 160), "invoice": (240, 500)}}


def _box(x, base, w, h, fill):
    tape = f'<path d="M{x + w / 2 - 12} {base - h} V{base - h + h * 0.45} H{x + w / 2 + 12} V{base - h}" fill="{W}"/>' if fill == MILK else ""
    return f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{tape}'


def stock_html():
    w, h = STOCK["w"], STOCK["h"]
    s = f'<g {ST}>'
    s += f'<path d="M0 120 H{w}" stroke="{RULE}" stroke-width="10" fill="none"/>'
    pl = STOCK["planks"]
    # boxes already in stock (the three empty slots are left for the photo, the video and the invoice)
    s += _box(70, pl[0], 120, 96, MILK) + _box(210, pl[0], 150, 120, W) + _box(490, pl[0], 160, 110, MILK) + _box(680, pl[0], 120, 80, W)
    s += _box(900, pl[1], 150, 120, MILK) + _box(1070, pl[1], 130, 90, W)
    s += _box(500, pl[2], 140, 100, W) + _box(670, pl[2], 160, 124, MILK) + _box(900, pl[2], 130, 90, MILK) + _box(1060, pl[2], 140, 116, W)
    s += _box(80, pl[1], 110, 70, W)
    for y in pl:
        s += f'<rect x="20" y="{y}" width="{w - 40}" height="16" rx="4" fill="{MILK}"/>'
    for x in STOCK["posts"]:
        s += f'<rect x="{x}" y="10" width="22" height="{h - 10}" rx="5" fill="{MILK}"/>'
    s += "</g>"
    return svg(w, h, s)
