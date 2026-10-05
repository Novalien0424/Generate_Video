"""Sticker character + prop library for the portrait film (SVG strings).

Every function returns one inline <svg> sized by `w` (px) with its viewBox aspect kept. Expression and
accessory layers are sibling groups toggled by opacity from the scene timeline (see HELPERS in build.py):
    eyes-*  : normal happy worried shock sleep squeeze dizzy wink cry
    mouth-* : smile grin wavy o flat zip open chew
    acc-*   : sweat tint blushbig mask mustache bowtie suitcase sunglasses ...
Ids are per instance (gradients too) so several stickers can share one assembled page.
"""

INK = "#230c33"
TEAL = "#096b72"
MINT = "#92d1c3"
CORAL = "#eb666c"
CREAM = "#fcfaf9"
BUTTER = "#f2b04b"
DROP = "#9bd3e8"


def _svg(id_, vb_w, vb_h, w, body, cls="stk", style=""):
    h = round(w * vb_h / vb_w, 1)
    st = f' style="{style}"' if style else ""
    return (f'<svg id="{id_}" class="{cls}" viewBox="0 0 {vb_w} {vb_h}" width="{w}" height="{h}"{st} '
            f'aria-hidden="true" overflow="visible">{body}</svg>')


def _hide(on):
    return "" if on else ' opacity="0"'


# --------------------------------------------------------------------------------------------- 小桃
PEACH_BODY = "M130 80 C152 46 238 50 238 146 C238 212 190 252 136 268 Q130 271 124 268 C70 252 22 212 22 146 C22 50 108 46 130 80 Z"


def peach(id_, w=260, eyes="normal", mouth="smile", acc=(), arms=True, feet=True, shadow=True, tone=0):
    """小桃: peach-shaped butt sticker (leaf, cleft, cheeks). viewBox 260x290, face centre (130,170)."""
    g = f"{id_}-g"
    tones = [("#f58f92", "#ffb8a8", "#ffdcb8"), ("#f28a86", "#ffb39b", "#ffd6a8"),
             ("#f490a0", "#fdbac2", "#ffe0cc"), ("#f6a072", "#ffc690", "#ffe6b3")]
    c0, c1, c2 = tones[tone % len(tones)]
    E = {
        "normal": f'<circle cx="100" cy="168" r="9.5" fill="{INK}"/><circle cx="160" cy="168" r="9.5" fill="{INK}"/>'
                  f'<circle cx="103.5" cy="164" r="3.2" fill="#fff"/><circle cx="163.5" cy="164" r="3.2" fill="#fff"/>',
        "happy": f'<path d="M89 172 Q100 157 111 172 M149 172 Q160 157 171 172" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>',
        "worried": f'<circle cx="100" cy="170" r="8.5" fill="{INK}"/><circle cx="160" cy="170" r="8.5" fill="{INK}"/>'
                   f'<circle cx="103" cy="166.5" r="2.8" fill="#fff"/><circle cx="163" cy="166.5" r="2.8" fill="#fff"/>'
                   f'<path d="M85 152 L111 142 M175 152 L149 142" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
        "shock": f'<circle cx="100" cy="166" r="16" fill="#fff" stroke="{INK}" stroke-width="4"/>'
                 f'<circle cx="160" cy="166" r="16" fill="#fff" stroke="{INK}" stroke-width="4"/>'
                 f'<circle cx="100" cy="168" r="4.5" fill="{INK}"/><circle cx="160" cy="168" r="4.5" fill="{INK}"/>',
        "sleep": f'<path d="M89 168 Q100 177 111 168 M149 168 Q160 177 171 168" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>',
        "squeeze": f'<path d="M88 158 L108 168 L88 178 M172 158 L152 168 L172 178" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>',
        "dizzy": "".join(f'<path d="M{x} 168 m-1 0 a1.5 1.5 0 1 1 3 0 a4.5 4.5 0 1 1 -9 0 a7.5 7.5 0 1 1 15 0 a10.5 10.5 0 1 1 -21 0" fill="none" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>' for x in (100, 160)),
        "wink": f'<circle cx="100" cy="168" r="9.5" fill="{INK}"/><circle cx="103.5" cy="164" r="3.2" fill="#fff"/>'
                f'<path d="M149 172 Q160 157 171 172" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>',
        "cry": f'<path d="M89 170 Q100 162 111 170 M149 170 Q160 162 171 170" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
               + "".join(f'<path d="M{x} 178 C{x-5} 191 {x-5} 198 {x} 201 C{x+5} 198 {x+5} 191 {x} 178 Z" fill="{DROP}" stroke="{INK}" stroke-width="2.5"/>' for x in (98, 162)),
    }
    M = {
        "smile": f'<path d="M117 192 Q130 205 143 192" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
        "grin": f'<path d="M111 189 Q130 222 149 189 Z" fill="{INK}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
                f'<path d="M121 205 Q130 199 139 205 Q135 212 130 212 Q125 212 121 205 Z" fill="#f7838a"/>',
        "wavy": f'<path d="M111 199 Q117 192 123 199 Q129 206 135 199 Q141 192 149 199" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>',
        "o": f'<ellipse cx="130" cy="200" rx="8" ry="10.5" fill="{INK}"/>',
        "flat": f'<path d="M116 198 L144 198" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
        "zip": f'<path d="M106 198 L154 198" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
               + "".join(f'<path d="M{x} 192 L{x} 204" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>' for x in range(112, 152, 7))
               + f'<rect x="152" y="191" width="10" height="15" rx="3" fill="{TEAL}" stroke="{INK}" stroke-width="2.5"/>',
        "open": f'<path d="M114 190 Q130 216 146 190 Q130 197 114 190 Z" fill="{INK}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>',
        "chew": f'<path d="M118 196 Q124 202 130 196 Q136 202 142 196" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>',
    }
    A = {
        "sweat": f'<path d="M214 104 C206 120 206 130 214 134 C222 130 222 120 214 104 Z" fill="{DROP}" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M44 116 C38 128 38 136 44 139 C50 136 50 128 44 116 Z" fill="{DROP}" stroke="{INK}" stroke-width="3"/>',
        "tint": f'<path d="{PEACH_BODY}" fill="url(#{id_}-pale)"/>',
        "blushbig": f'<ellipse cx="74" cy="194" rx="25" ry="13" fill="#ef5b66" opacity="0.7"/><ellipse cx="186" cy="194" rx="25" ry="13" fill="#ef5b66" opacity="0.7"/>'
                    + "".join(f'<path d="M{x} 198 L{x+7} 186" stroke="#c2414a" stroke-width="3.2" stroke-linecap="round"/>' for x in (60, 70, 80, 172, 182, 192)),
        "mask": f'<path d="M22 158 Q130 136 238 158" fill="none" stroke="{TEAL}" stroke-width="8" stroke-linecap="round"/>'
                f'<path d="M76 150 Q100 140 130 152 Q160 140 184 150 Q194 168 182 185 Q158 194 130 181 Q102 194 78 185 Q66 168 76 150 Z" fill="{TEAL}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="M92 167 Q104 175 116 167 M144 167 Q156 175 168 167" fill="none" stroke="{CREAM}" stroke-width="4" stroke-linecap="round"/>',
        "maskup": f'<path d="M30 112 Q130 92 230 112" fill="none" stroke="{TEAL}" stroke-width="8" stroke-linecap="round"/>'
                  f'<path d="M80 98 Q102 90 130 100 Q158 90 180 98 Q188 112 178 124 Q156 130 130 121 Q104 130 82 124 Q72 112 80 98 Z" fill="{TEAL}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>',
        "mustache": f'<path d="M130 184 C119 173 97 175 89 190 C102 184 113 192 130 191 C147 192 158 184 171 190 C163 175 141 173 130 184 Z" fill="{INK}"/>',
        "bowtie": f'<path d="M130 242 L104 229 L104 255 Z M130 242 L156 229 L156 255 Z" fill="{TEAL}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
                  f'<circle cx="130" cy="242" r="7" fill="#0b8a93" stroke="{INK}" stroke-width="3"/>',
        "thermo": "",
    }
    acc = set(acc)
    eyes_html = "".join(f'<g class="eyes eyes-{k}"{_hide(k == eyes)}>{v}</g>' for k, v in E.items())
    mouth_html = "".join(f'<g class="mouth mouth-{k}"{_hide(k == mouth)}>{v}</g>' for k, v in M.items())
    acc_html = "".join(f'<g class="acc acc-{k}"{_hide(k in acc)}>{v}</g>' for k, v in A.items() if v)
    arms_html = (f'<g class="arm-l"><ellipse cx="30" cy="202" rx="13" ry="21" transform="rotate(32 30 202)" fill="{c1}" stroke="{INK}" stroke-width="4"/></g>'
                 f'<g class="arm-r"><ellipse cx="230" cy="202" rx="13" ry="21" transform="rotate(-32 230 202)" fill="{c1}" stroke="{INK}" stroke-width="4"/></g>') if arms else ""
    feet_html = (f'<g class="feet"><ellipse cx="100" cy="262" rx="24" ry="13" fill="#f6a294" stroke="{INK}" stroke-width="4"/>'
                 f'<ellipse cx="160" cy="262" rx="24" ry="13" fill="#f6a294" stroke="{INK}" stroke-width="4"/></g>') if feet else ""
    body = (
        f'<defs><linearGradient id="{id_}-fill" x1="0.3" y1="0.05" x2="0.6" y2="1">'
        f'<stop offset="0" stop-color="{c0}"/><stop offset="0.5" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
        f'<radialGradient id="{id_}-shine" cx="0.32" cy="0.3" r="0.55"><stop offset="0" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{id_}-pale" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fb4e6" stop-opacity="0.85"/>'
        f'<stop offset="0.55" stop-color="#b9d3f2" stop-opacity="0.35"/><stop offset="0.8" stop-color="#b9d3f2" stop-opacity="0"/></linearGradient></defs>'
        + (f'<ellipse class="shadow" cx="130" cy="279" rx="92" ry="11" fill="{INK}" opacity="0.12"/>' if shadow else "")
        + f'<g class="bob" id="{g}">'
        + f'<path class="body" d="{PEACH_BODY}" fill="url(#{id_}-fill)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="{PEACH_BODY}" fill="url(#{id_}-shine)"/>'
        + f'<path d="M127 86 C115 104 109 124 108 146" fill="none" stroke="#e0716f" stroke-width="5" stroke-linecap="round" opacity="0.55"/>'
        + f'<ellipse cx="70" cy="112" rx="20" ry="12" transform="rotate(-35 70 112)" fill="#fff" opacity="0.6"/><circle cx="94" cy="94" r="5" fill="#fff" opacity="0.6"/>'
        + f'<g class="leaf"><path d="M130 82 Q127 70 131 57" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
        + f'<path d="M131 62 C146 30 190 24 212 36 C200 66 160 78 131 62 Z" fill="{MINT}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        + f'<path d="M138 60 Q172 46 204 38" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/></g>'
        + feet_html + arms_html
        + f'<g class="blush"><ellipse cx="76" cy="193" rx="17" ry="9.5" fill="#f57f87" opacity="0.5"/><ellipse cx="184" cy="193" rx="17" ry="9.5" fill="#f57f87" opacity="0.5"/></g>'
        + eyes_html + mouth_html + acc_html
        + "</g>"
    )
    return _svg(id_, 260, 290, w, body, cls="stk peach")


# --------------------------------------------------------------------------------------------- 痔痔
def blob(id_, w=170, eyes="normal", mouth="smirk", acc=(), shadow=True, scale_body=1.0):
    """痔痔: the hemorrhoid, a cheeky coral blob. viewBox 190x160, face centre (85,88)."""
    E = {
        "normal": f'<circle cx="66" cy="80" r="7" fill="{INK}"/><circle cx="104" cy="80" r="7" fill="{INK}"/>'
                  f'<circle cx="68.5" cy="77" r="2.4" fill="#fff"/><circle cx="106.5" cy="77" r="2.4" fill="#fff"/>',
        "happy": f'<path d="M57 83 Q66 71 75 83 M95 83 Q104 71 113 83" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>',
        "smug": f'<path d="M56 80 Q66 74 76 80 M94 80 Q104 74 114 80" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
                f'<circle cx="68" cy="83" r="4" fill="{INK}"/><circle cx="106" cy="83" r="4" fill="{INK}"/>',
        "shock": f'<circle cx="66" cy="78" r="12" fill="#fff" stroke="{INK}" stroke-width="3.5"/><circle cx="104" cy="78" r="12" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
                 f'<circle cx="66" cy="80" r="3.6" fill="{INK}"/><circle cx="104" cy="80" r="3.6" fill="{INK}"/>',
        "cry": f'<path d="M57 81 Q66 74 75 81 M95 81 Q104 74 113 81" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
               + "".join(f'<path d="M{x} 88 C{x-4} 99 {x-4} 105 {x} 108 C{x+4} 105 {x+4} 99 {x} 88 Z" fill="{DROP}" stroke="{INK}" stroke-width="2.2"/>' for x in (64, 106)),
        "squeeze": f'<path d="M57 72 L73 80 L57 88 M113 72 L97 80 L113 88" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    M = {
        "smirk": f'<path d="M70 100 Q88 112 102 98" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>',
        "grin": f'<path d="M70 97 Q85 121 100 97 Z" fill="{INK}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>',
        "o": f'<ellipse cx="85" cy="104" rx="6.5" ry="8.5" fill="{INK}"/>',
        "wavy": f'<path d="M69 104 Q74 98 79 104 Q84 110 89 104 Q94 98 101 104" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>',
        "flat": f'<path d="M74 103 L96 103" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>',
    }
    A = {
        "suitcase": f'<g><path d="M150 112 Q160 98 170 112" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
                    f'<rect x="136" y="110" width="48" height="36" rx="7" fill="{BUTTER}" stroke="{INK}" stroke-width="4"/>'
                    f'<path d="M136 124 L184 124" stroke="{INK}" stroke-width="3"/><rect x="154" y="119" width="12" height="9" rx="2" fill="{TEAL}"/></g>',
        "sweat": f'<path d="M140 40 C134 52 134 59 140 62 C146 59 146 52 140 40 Z" fill="{DROP}" stroke="{INK}" stroke-width="2.6"/>',
        "hat": f'<path d="M50 34 Q85 8 120 34 Z" fill="{BUTTER}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
               f'<path d="M36 36 Q85 26 134 36" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>',
    }
    acc = set(acc)
    body = (
        f'<defs><radialGradient id="{id_}-fill" cx="0.36" cy="0.3" r="0.8"><stop offset="0" stop-color="#fbb0b4"/>'
        f'<stop offset="0.55" stop-color="{CORAL}"/><stop offset="1" stop-color="#d4505a"/></radialGradient></defs>'
        + (f'<ellipse class="shadow" cx="85" cy="152" rx="54" ry="7" fill="{INK}" opacity="0.12"/>' if shadow else "")
        + f'<g class="bob">'
        + f'<g class="arm-l"><ellipse cx="25" cy="100" rx="10" ry="16" transform="rotate(38 25 100)" fill="#e75c64" stroke="{INK}" stroke-width="3.5"/></g>'
        + f'<g class="arm-r"><ellipse cx="145" cy="100" rx="10" ry="16" transform="rotate(-38 145 100)" fill="#e75c64" stroke="{INK}" stroke-width="3.5"/></g>'
        + f'<path class="body" d="M85 20 C125 16 152 50 148 88 C144 126 114 144 84 142 C50 140 20 120 22 84 C24 46 48 22 85 20 Z" fill="url(#{id_}-fill)" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<ellipse cx="57" cy="50" rx="15" ry="9" transform="rotate(-35 57 50)" fill="#fff" opacity="0.55"/>'
        + f'<g class="blush"><ellipse cx="52" cy="97" rx="11" ry="6" fill="#ffc8cb" opacity="0.85"/><ellipse cx="118" cy="97" rx="11" ry="6" fill="#ffc8cb" opacity="0.85"/></g>'
        + "".join(f'<g class="eyes eyes-{k}"{_hide(k == eyes)}>{v}</g>' for k, v in E.items())
        + "".join(f'<g class="mouth mouth-{k}"{_hide(k == mouth)}>{v}</g>' for k, v in M.items())
        + "".join(f'<g class="acc acc-{k}"{_hide(k in acc)}>{v}</g>' for k, v in A.items())
        + "</g>"
    )
    return _svg(id_, 190, 160, w, body, cls="stk blob")


# --------------------------------------------------------------------------------------------- buddies
def _buddy_face(cx, cy, eyes="normal", mouth="smile", s=1.0):
    ex = 11 * s
    E = {
        "normal": f'<circle cx="{cx-ex}" cy="{cy}" r="{5*s}" fill="{INK}"/><circle cx="{cx+ex}" cy="{cy}" r="{5*s}" fill="{INK}"/>',
        "happy": f'<path d="M{cx-ex-6*s} {cy+2*s} Q{cx-ex} {cy-6*s} {cx-ex+6*s} {cy+2*s} M{cx+ex-6*s} {cy+2*s} Q{cx+ex} {cy-6*s} {cx+ex+6*s} {cy+2*s}" fill="none" stroke="{INK}" stroke-width="{4*s}" stroke-linecap="round"/>',
        "tired": f'<path d="M{cx-ex-6*s} {cy} L{cx-ex+6*s} {cy} M{cx+ex-6*s} {cy} L{cx+ex+6*s} {cy}" stroke="{INK}" stroke-width="{4*s}" stroke-linecap="round"/>'
                 f'<path d="M{cx-ex-6*s} {cy-7*s} L{cx-ex+5*s} {cy-4*s} M{cx+ex+6*s} {cy-7*s} L{cx+ex-5*s} {cy-4*s}" stroke="{INK}" stroke-width="{3*s}" stroke-linecap="round"/>',
    }
    M = {
        "smile": f'<path d="M{cx-6*s} {cy+9*s} Q{cx} {cy+15*s} {cx+6*s} {cy+9*s}" fill="none" stroke="{INK}" stroke-width="{3.6*s}" stroke-linecap="round"/>',
        "grin": f'<path d="M{cx-8*s} {cy+8*s} Q{cx} {cy+22*s} {cx+8*s} {cy+8*s} Z" fill="{INK}"/>',
        "flat": f'<path d="M{cx-6*s} {cy+12*s} L{cx+6*s} {cy+12*s}" stroke="{INK}" stroke-width="{3.6*s}" stroke-linecap="round"/>',
        "wavy": f'<path d="M{cx-9*s} {cy+12*s} Q{cx-4.5*s} {cy+8*s} {cx} {cy+12*s} Q{cx+4.5*s} {cy+16*s} {cx+9*s} {cy+12*s}" fill="none" stroke="{INK}" stroke-width="{3.4*s}" stroke-linecap="round"/>',
    }
    return ("".join(f'<g class="eyes eyes-{k}"{_hide(k == eyes)}>{v}</g>' for k, v in E.items())
            + "".join(f'<g class="mouth mouth-{k}"{_hide(k == mouth)}>{v}</g>' for k, v in M.items()))


def broccoli(id_, w=170, eyes="normal", mouth="smile", acc=()):
    """Broccoli buddy (fibre). viewBox 170x210."""
    pts = [(50, 82, 30), (85, 58, 34), (121, 82, 30), (64, 110, 27), (106, 110, 27), (85, 90, 30), (34, 104, 20), (136, 104, 20)]
    outline = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}" stroke="{INK}" stroke-width="9"/>' for x, y, r in pts)
    fill = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#6bbf8e"/>' for x, y, r in pts)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#4fa477"/>' for x, y, r in
                   [(44, 74, 6), (78, 48, 7), (100, 64, 5), (124, 76, 6), (62, 98, 5), (110, 100, 6), (86, 84, 5), (138, 100, 4)])
    acc = set(acc)
    A = {
        "sunglasses": f'<path d="M58 132 h24 v8 a10 9 0 0 1 -24 0 Z M88 132 h24 v8 a10 9 0 0 1 -24 0 Z" fill="{INK}"/>'
                      f'<path d="M82 135 L88 135 M58 134 L48 130 M112 134 L122 130" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>',
        "suitcase": f'<path d="M134 156 Q143 144 152 156" fill="none" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>'
                    f'<rect x="122" y="154" width="42" height="32" rx="6" fill="{BUTTER}" stroke="{INK}" stroke-width="3.6"/>'
                    f'<path d="M122 166 L164 166" stroke="{INK}" stroke-width="3"/>',
    }
    body = (
        f'<ellipse class="shadow" cx="85" cy="200" rx="46" ry="7" fill="{INK}" opacity="0.12"/><g class="bob">'
        + f'<g class="arm-l"><path d="M62 150 Q44 140 38 124" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/><circle cx="38" cy="122" r="7" fill="#cde8b5" stroke="{INK}" stroke-width="3.5"/></g>'
        + f'<g class="arm-r"><path d="M108 150 Q126 140 132 124" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/><circle cx="132" cy="122" r="7" fill="#cde8b5" stroke="{INK}" stroke-width="3.5"/></g>'
        + f'<path d="M62 108 L57 186 Q85 199 113 186 L108 108 Z" fill="#cde8b5" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + outline + fill + dots
        + _buddy_face(85, 140, eyes, mouth)
        + "".join(f'<g class="acc acc-{k}"{_hide(k in acc)}>{v}</g>' for k, v in A.items())
        + "</g>"
    )
    return _svg(id_, 170, 210, w, body, cls="stk buddy")


def water(id_, w=140, eyes="normal", mouth="smile"):
    """Water-glass buddy. viewBox 140x210. .water is the liquid (scaleY from the bottom)."""
    body = (
        f'<ellipse class="shadow" cx="70" cy="200" rx="44" ry="7" fill="{INK}" opacity="0.12"/><g class="bob">'
        + f'<path d="M92 6 L82 74" stroke="{INK}" stroke-width="11" stroke-linecap="round"/><path d="M92 6 L82 74" stroke="{CORAL}" stroke-width="6" stroke-linecap="round"/>'
        + f'<path d="M22 30 L118 30 L107 186 Q70 196 33 186 Z" fill="#ffffff" fill-opacity="0.9" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<path class="water" d="M27 78 Q48 70 70 78 Q92 86 113 78 L106 182 Q70 191 34 182 Z" fill="{DROP}"/>'
        + f'<path d="M34 46 L38 166" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'
        + _buddy_face(70, 124, eyes, mouth)
        + "</g>"
    )
    return _svg(id_, 140, 210, w, body, cls="stk buddy")


def tube(id_, w=120, eyes="normal", mouth="smile", label="藥膏"):
    """Ointment-tube buddy. viewBox 120x220."""
    body = (
        f'<ellipse class="shadow" cx="60" cy="212" rx="40" ry="6" fill="{INK}" opacity="0.12"/><g class="bob">'
        + f'<rect x="44" y="12" width="32" height="34" rx="6" fill="{TEAL}" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M50 20 L50 40 M60 20 L60 40 M70 20 L70 40" stroke="#0b8a93" stroke-width="3"/>'
        + f'<path d="M30 46 L90 46 L98 182 L22 182 Z" fill="#ffffff" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<rect x="18" y="180" width="84" height="20" rx="4" fill="{MINT}" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M30 186 L30 196 M42 186 L42 196 M54 186 L54 196 M66 186 L66 196 M78 186 L78 196 M90 186 L90 196" stroke="{INK}" stroke-width="2.5"/>'
        + f'<rect x="27" y="64" width="66" height="30" rx="8" fill="#c2414a"/>'
        + f'<text x="60" y="87" text-anchor="middle" font-family="Noto Sans CJK TC" font-weight="700" font-size="20" fill="#fff">{label}</text>'
        + _buddy_face(60, 124, eyes, mouth)
        + "</g>"
    )
    return _svg(id_, 120, 220, w, body, cls="stk buddy")


def capsule(id_, w=170, eyes="normal", mouth="smile"):
    """Capsule pill buddy (止痛藥). viewBox 170x100."""
    body = (
        f'<g class="bob"><g transform="rotate(-12 85 50)">'
        + f'<path d="M85 18 L50 18 A32 32 0 0 0 50 82 L85 82 Z" fill="{CORAL}" stroke="{INK}" stroke-width="4.5"/>'
        + f'<path d="M85 18 L120 18 A32 32 0 0 1 120 82 L85 82 Z" fill="#fff6f2" stroke="{INK}" stroke-width="4.5"/>'
        + f'<path d="M40 32 Q48 26 60 26" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity="0.7"/>'
        + _buddy_face(85, 46, eyes, mouth, s=0.9)
        + "</g></g>"
    )
    return _svg(id_, 170, 100, w, body, cls="stk buddy")


def tablet(id_, w=110, eyes="normal", mouth="smile"):
    """Round tablet buddy (軟便劑). viewBox 110x110."""
    body = (
        f'<g class="bob"><circle cx="55" cy="55" r="44" fill="{MINT}" stroke="{INK}" stroke-width="4.5"/>'
        + f'<path d="M30 30 Q40 22 52 21" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity="0.7"/>'
        + _buddy_face(55, 52, eyes, mouth, s=0.9)
        + "</g>"
    )
    return _svg(id_, 110, 110, w, body, cls="stk buddy")


def milk(id_, w=110, eyes="normal", mouth="smile", acc=()):
    """Milk-carton buddy. viewBox 110x180."""
    acc = set(acc)
    A = {"sunglasses": f'<path d="M24 98 h24 v7 a10 8 0 0 1 -24 0 Z M54 98 h24 v7 a10 8 0 0 1 -24 0 Z" fill="{INK}"/><path d="M48 100 L54 100" stroke="{INK}" stroke-width="3.5"/>'}
    body = (
        f'<ellipse class="shadow" cx="55" cy="172" rx="40" ry="6" fill="{INK}" opacity="0.12"/><g class="bob">'
        + f'<path d="M18 60 L36 24 L74 24 L92 60 Z" fill="{MINT}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<rect x="34" y="12" width="42" height="14" rx="3" fill="#fff" stroke="{INK}" stroke-width="4"/>'
        + f'<rect x="18" y="58" width="74" height="106" rx="6" fill="#fff" stroke="{INK}" stroke-width="4.5"/>'
        + f'<rect x="18" y="66" width="74" height="22" fill="#096b72"/>'
        + f'<text x="55" y="84" text-anchor="middle" font-family="Noto Sans CJK TC" font-weight="700" font-size="17" fill="#fff">牛奶</text>'
        + _buddy_face(55, 112, eyes, mouth, s=0.9)
        + "".join(f'<g class="acc acc-{k}"{_hide(k in acc)}>{v}</g>' for k, v in A.items())
        + "</g>"
    )
    return _svg(id_, 110, 180, w, body, cls="stk buddy")


# --------------------------------------------------------------------------------------------- props
def toilet_back(id_, w=340):
    """Toilet tank + lid (behind the sitter). viewBox 340x380, seat top at y≈200."""
    body = (
        f'<defs><linearGradient id="{id_}-p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ece6ec"/></linearGradient></defs>'
        + f'<rect x="72" y="18" width="196" height="128" rx="26" fill="url(#{id_}-p)" stroke="{INK}" stroke-width="5"/>'
        + f'<rect x="60" y="8" width="220" height="30" rx="14" fill="#fff" stroke="{INK}" stroke-width="5"/>'
        + f'<circle cx="236" cy="66" r="11" fill="{TEAL}" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M98 140 Q170 120 242 140 L248 196 L92 196 Z" fill="url(#{id_}-p)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M96 60 L96 120" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity="0.9"/>'
    )
    return _svg(id_, 340, 380, w, body, cls="stk prop")


def toilet_front(id_, w=340):
    """Toilet seat rim + bowl (in front of the sitter). Same viewBox as toilet_back."""
    body = (
        f'<defs><linearGradient id="{id_}-p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e6dee7"/></linearGradient></defs>'
        + f'<path d="M36 206 Q36 182 170 182 Q304 182 304 206 Q304 276 228 304 L220 366 L120 366 L112 304 Q36 276 36 206 Z" fill="url(#{id_}-p)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<ellipse cx="170" cy="202" rx="136" ry="22" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M60 230 Q70 270 120 290" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.9"/>'
        + f'<path d="M110 366 L230 366" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    )
    return _svg(id_, 340, 380, w, body, cls="stk prop")


def paper_roll(id_, w=220):
    """Wall toilet-paper holder with a hanging sheet. viewBox 220x460. .sheet unrolls (scaleY from y=86)."""
    perfs = "".join(f'<path d="M58 {y} L162 {y}" stroke="#d9cdd6" stroke-width="3" stroke-dasharray="7 7"/>' for y in (170, 260, 350))
    quilt = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#eadfe6"/>' for y in range(110, 430, 26) for x in range(72, 160, 22))
    body = (
        f'<rect x="10" y="40" width="22" height="64" rx="8" fill="#d8ccd6" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M24 58 L196 58" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
        + f'<g class="sheet"><rect x="56" y="80" width="108" height="360" rx="4" fill="#fffdfb" stroke="{INK}" stroke-width="4"/>{quilt}{perfs}'
        + f'<g class="drop" opacity="0"><path d="M110 296 C100 312 100 322 110 327 C120 322 120 312 110 296 Z" fill="{CORAL}" stroke="{INK}" stroke-width="3"/></g></g>'
        + f'<rect x="40" y="18" width="140" height="80" rx="38" fill="#fffdfb" stroke="{INK}" stroke-width="5"/>'
        + f'<ellipse cx="180" cy="58" rx="14" ry="38" fill="#efe6ec" stroke="{INK}" stroke-width="4"/>'
        + f'<ellipse cx="180" cy="58" rx="5" ry="13" fill="#cbbcc8"/>'
    )
    return _svg(id_, 220, 460, w, body, cls="stk prop")


def calendar(id_, w=250, years=(2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026)):
    """Wall calendar; each .page-N tears off. viewBox 250x290 (last year sits underneath)."""
    pages = []
    for i, y in enumerate(reversed(years)):
        k = len(years) - 1 - i
        pages.append(
            f'<g class="page page-{k}" data-layout-allow-overlap><rect x="16" y="44" width="218" height="232" rx="18" fill="#fffdfc" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="16" y="44" width="218" height="62" rx="18" fill="{CORAL}" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="19" y="84" width="212" height="22" fill="{CORAL}"/>'
            f'<circle cx="92" cy="76" r="6" fill="#fff"/><circle cx="125" cy="76" r="6" fill="#fff"/><circle cx="158" cy="76" r="6" fill="#fff"/>'
            f'<text x="125" y="215" text-anchor="middle" font-family="Noto Serif CJK TC" font-weight="700" font-size="96" fill="{INK}" data-layout-allow-overlap>忍</text></g>')
    rings = "".join(f'<rect x="{x}" y="28" width="12" height="34" rx="6" fill="#d8ccd6" stroke="{INK}" stroke-width="4"/>' for x in (66, 119, 172))
    return _svg(id_, 250, 290, w, "".join(pages) + rings, cls="stk prop")


def glove(id_, w=200):
    """Cartoon glove pushing upward (palm up). viewBox 160x200."""
    body = (
        f'<rect x="44" y="140" width="72" height="52" rx="12" fill="{TEAL}" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M40 142 L36 80 Q34 60 50 58 Q62 58 64 74 L64 40 Q64 22 80 22 Q96 22 96 40 L96 30 Q96 14 110 16 Q124 18 124 34 L124 80 Q140 70 148 80 Q154 90 142 104 L120 142 Z" '
          f'fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M64 74 L64 104 M96 40 L96 100" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
        + f'<path d="M52 126 Q80 134 116 124" fill="none" stroke="#e8dfe6" stroke-width="6" stroke-linecap="round"/>'
    )
    return _svg(id_, 160, 200, w, body, cls="stk prop")


def kettlebell(id_, w=200, label="排便用力"):
    """Weight with a label. viewBox 200x170."""
    body = (
        f'<path d="M64 52 Q64 14 100 14 Q136 14 136 52" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        + f'<path d="M64 52 Q64 14 100 14 Q136 14 136 52" fill="none" stroke="#7a6b85" stroke-width="7" stroke-linecap="round"/>'
        + f'<path d="M30 70 Q30 46 56 46 L144 46 Q170 46 170 70 L182 150 Q184 164 168 164 L32 164 Q16 164 18 150 Z" fill="#5b4a66" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M44 66 L40 120" stroke="#8a7a95" stroke-width="7" stroke-linecap="round"/>'
        + f'<text x="100" y="124" text-anchor="middle" font-family="Noto Sans CJK TC" font-weight="700" font-size="{30 if len(label) <= 4 else 26}" fill="#fff">{label}</text>'
    )
    return _svg(id_, 200, 170, w, body, cls="stk prop")


def cake(id_, w=220):
    """Birthday cake overloaded with candles (年紀). viewBox 220x210."""
    candles = ""
    for i, x in enumerate(range(44, 184, 18)):
        h = 40 + (i % 3) * 8
        candles += (f'<rect x="{x-4}" y="{86-h}" width="9" height="{h}" rx="3" fill="{["#7fb8e6", MINT, CORAL][i % 3]}" stroke="{INK}" stroke-width="2.5"/>'
                    f'<path class="flame" d="M{x} {80-h} C{x-7} {68-h} {x} {58-h} {x+1} {54-h} C{x+3} {62-h} {x+9} {68-h} {x} {80-h} Z" fill="{BUTTER}" stroke="{INK}" stroke-width="2"/>')
    body = (
        candles
        + f'<rect x="28" y="84" width="164" height="54" rx="14" fill="#fbe2e3" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M30 100 Q46 116 60 100 Q76 116 92 100 Q108 116 124 100 Q140 116 156 100 Q172 116 190 100" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
        + f'<rect x="14" y="134" width="192" height="62" rx="16" fill="#f7b9bd" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M16 152 Q34 168 52 152 Q70 168 88 152 Q106 168 124 152 Q142 168 160 152 Q178 168 204 152" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
    )
    return _svg(id_, 220, 210, w, body, cls="stk prop")


def battery(id_, w=230):
    """Battery; .level scales on x from the left, recolour by tweening its fill. viewBox 230x110."""
    body = (
        f'<rect x="8" y="8" width="192" height="94" rx="22" fill="#fff" stroke="{INK}" stroke-width="6"/>'
        + f'<rect x="200" y="36" width="18" height="38" rx="5" fill="{INK}"/>'
        + f'<rect class="level" x="22" y="22" width="164" height="66" rx="12" fill="{TEAL}"/>'
        + f'<path d="M98 26 L82 58 L104 58 L92 86" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>'
    )
    return _svg(id_, 230, 110, w, body, cls="stk prop")


def magnifier(id_, w=180):
    """Magnifying glass. viewBox 180x180."""
    body = (
        f'<path d="M108 108 L162 162" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
        + f'<path d="M110 110 L160 160" stroke="{TEAL}" stroke-width="12" stroke-linecap="round"/>'
        + f'<circle cx="70" cy="70" r="52" fill="#ddf1ec" fill-opacity="0.65" stroke="{INK}" stroke-width="10"/>'
        + f'<path d="M40 52 Q48 36 66 32" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
    )
    return _svg(id_, 180, 180, w, body, cls="stk prop")


def gut(id_, w=300):
    """Simple, friendly intestine squiggle. viewBox 300x260."""
    d = "M70 220 L70 60 Q70 36 94 36 L206 36 Q230 36 230 60 L230 220"
    s = "M110 190 Q110 160 140 160 Q170 160 170 130 Q170 100 140 100 Q110 100 110 130 M170 190 Q200 190 200 160"
    body = (
        f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>'
        + f'<path d="{d}" fill="none" stroke="#f4c6ca" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>'
        + f'<path d="{s}" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>'
        + f'<path d="{s}" fill="none" stroke="#f9d9db" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return _svg(id_, 300, 260, w, body, cls="stk prop")


def iv_bag(id_, w=150):
    """IV drip. viewBox 150x280; .drop falls inside the chamber."""
    body = (
        f'<path d="M75 6 L75 26" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
        + f'<path d="M30 30 Q75 18 120 30 L112 140 Q75 158 38 140 Z" fill="#eef8f5" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M36 80 Q75 72 116 80 L112 140 Q75 158 38 140 Z" fill="{MINT}" opacity="0.8"/>'
        + f'<path d="M66 100 L84 100 M75 91 L75 109" stroke="{TEAL}" stroke-width="5" stroke-linecap="round"/>'
        + f'<rect x="62" y="150" width="26" height="46" rx="8" fill="#fff" stroke="{INK}" stroke-width="4"/>'
        + f'<path class="drop" d="M75 158 C71 166 71 170 75 172 C79 170 79 166 75 158 Z" fill="{DROP}" stroke="{INK}" stroke-width="2"/>'
        + f'<path d="M75 196 Q75 240 110 272" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    )
    return _svg(id_, 150, 280, w, body, cls="stk prop")


def bed(id_, w=560):
    """Pillow + blanket; the sleeper sits between .pillow and .blanket layers (two svgs)."""
    return _svg(id_, 560, 280,
                w, f'<rect x="20" y="36" width="190" height="96" rx="48" fill="#fff" stroke="{INK}" stroke-width="5"/>'
                   f'<path d="M50 70 Q110 54 176 70" fill="none" stroke="#efe6ec" stroke-width="8" stroke-linecap="round"/>'
                   f'<path d="M6 250 L554 250" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>', cls="stk prop")


def blanket(id_, w=560):
    checks = "".join(f'<path d="M{x} 128 L{x-14} 246" stroke="#7cc3b5" stroke-width="6" opacity="0.7"/>' for x in range(150, 540, 44))
    return _svg(id_, 560, 280, w,
                f'<path d="M110 132 Q330 98 546 128 L546 242 Q330 262 110 242 Z" fill="#a8dcd1" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                f'{checks}<path d="M110 132 Q330 98 546 128" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity="0.8"/>', cls="stk prop")


def house(id_, w=260):
    """House with a door that can open (.door scales on x from its hinge). viewBox 260x250."""
    body = (
        f'<rect x="176" y="34" width="28" height="56" rx="4" fill="#d8ccd6" stroke="{INK}" stroke-width="5"/>'
        + f'<rect x="44" y="104" width="172" height="130" rx="10" fill="#fffdfc" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M18 116 L130 22 L242 116" fill="{CORAL}" stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>'
        + f'<rect x="64" y="132" width="44" height="40" rx="6" fill="#bfe3f0" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M86 132 L86 172 M64 152 L108 152" stroke="{INK}" stroke-width="3.5"/>'
        + f'<rect x="138" y="150" width="54" height="84" rx="6" fill="#2a1438"/>'
        + f'<g class="door"><rect x="138" y="150" width="54" height="84" rx="6" fill="{TEAL}" stroke="{INK}" stroke-width="5"/><circle cx="180" cy="194" r="4.5" fill="{BUTTER}"/></g>'
        + f'<path d="M30 234 L230 234" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    )
    return _svg(id_, 260, 250, w, body, cls="stk prop")


def bun(id_, w=110):
    """Steamed bun (醒來吃東西). viewBox 110x84."""
    body = (
        f'<path d="M10 66 Q8 22 55 16 Q102 22 100 66 Q55 78 10 66 Z" fill="#fff8ee" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<path d="M55 18 L48 34 M55 18 L62 34 M55 18 L38 30 M55 18 L72 30" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    )
    return _svg(id_, 110, 84, w, body, cls="stk prop")


def newspaper(id_, w=170):
    """Folded newspaper (relaxed reading). viewBox 170x130."""
    lines = "".join(f'<path d="M{x} {y} L{x+44} {y}" stroke="#b9adbf" stroke-width="5" stroke-linecap="round"/>' for x in (24, 96) for y in (64, 80, 96))
    body = (
        f'<path d="M10 14 L86 22 L160 14 L160 116 L86 124 L10 116 Z" fill="#fffdfa" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<path d="M86 22 L86 124" stroke="{INK}" stroke-width="3"/>'
        + f'<rect x="22" y="32" width="50" height="20" rx="3" fill="{CORAL}"/>' + lines
        + f'<rect x="96" y="32" width="50" height="20" rx="3" fill="{MINT}"/>'
    )
    return _svg(id_, 170, 130, w, body, cls="stk prop")


def dumbbell(id_, w=240):
    """Dumbbell. viewBox 240x110."""
    body = (
        f'<rect x="60" y="46" width="120" height="18" rx="9" fill="#cbbcc8" stroke="{INK}" stroke-width="4.5"/>'
        + "".join(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="10" fill="#5b4a66" stroke="{INK}" stroke-width="4.5"/>'
                  for x, y, ww, hh in [(20, 14, 26, 82), (44, 24, 22, 62), (194, 14, 26, 82), (174, 24, 22, 62)])
    )
    return _svg(id_, 240, 110, w, body, cls="stk prop")


def shower(id_, w=200):
    """Hand shower with droplets (.drops). viewBox 200x220."""
    drops = "".join(f'<path class="d" d="M{x} {y} C{x-6} {y+12} {x-6} {y+18} {x} {y+21} C{x+6} {y+18} {x+6} {y+12} {x} {y} Z" fill="{DROP}" stroke="{INK}" stroke-width="2.5"/>'
                    for x, y in [(60, 120), (88, 136), (116, 124), (74, 168), (102, 182), (130, 160), (48, 160)])
    body = (
        f'<path d="M170 20 Q186 60 150 76" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        + f'<path d="M170 20 Q186 60 150 76" fill="none" stroke="#e8dfe6" stroke-width="8" stroke-linecap="round"/>'
        + f'<path d="M40 96 Q60 50 112 58 Q150 66 150 96 Q120 108 40 96 Z" fill="#e8dfe6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M58 98 L130 98" stroke="{TEAL}" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 12"/>'
        + f'<g class="drops">{drops}</g>'
    )
    return _svg(id_, 200, 220, w, body, cls="stk prop")


def phone(id_, w=170):
    """Phone sticker with a smiling screen and ring arcs (.ring). viewBox 200x250."""
    body = (
        f'<g class="ring"><path d="M24 70 Q8 110 24 150 M44 84 Q34 110 44 136 M176 70 Q192 110 176 150 M156 84 Q166 110 156 136" fill="none" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/></g>'
        + f'<rect x="56" y="18" width="88" height="214" rx="22" fill="{INK}"/>'
        + f'<rect x="66" y="40" width="68" height="160" rx="10" fill="#ddf1ec"/>'
        + f'<circle cx="86" cy="104" r="6" fill="{INK}"/><circle cx="114" cy="104" r="6" fill="{INK}"/>'
        + f'<path d="M88 124 Q100 136 112 124" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
        + f'<ellipse cx="78" cy="120" rx="7" ry="4" fill="#f57f87" opacity="0.6"/><ellipse cx="122" cy="120" rx="7" ry="4" fill="#f57f87" opacity="0.6"/>'
        + f'<rect x="88" y="212" width="24" height="7" rx="3.5" fill="#5b4a66"/>'
    )
    return _svg(id_, 200, 250, w, body, cls="stk prop")


def shield(id_, w=120):
    """Teal shield with a check. viewBox 120x130."""
    body = (
        f'<path d="M60 8 L108 26 Q108 92 60 120 Q12 92 12 26 Z" fill="{TEAL}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M38 62 L54 78 L84 46" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return _svg(id_, 120, 130, w, body, cls="stk prop")


def stamp_handle(id_, w=170):
    """Rubber-stamp handle (the imprint is HTML). viewBox 170x200."""
    body = (
        f'<circle cx="85" cy="42" r="32" fill="{CORAL}" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M66 30 Q76 18 92 18" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="0.7"/>'
        + f'<path d="M70 72 L66 120 L104 120 L100 72 Z" fill="#c2414a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<rect x="18" y="118" width="134" height="40" rx="8" fill="{INK}"/>'
        + f'<rect x="26" y="158" width="118" height="20" rx="4" fill="{CORAL}" stroke="{INK}" stroke-width="4"/>'
    )
    return _svg(id_, 170, 200, w, body, cls="stk prop")


def clock(id_, w=120):
    body = (
        f'<circle cx="60" cy="60" r="50" fill="#fff" stroke="{INK}" stroke-width="6"/>'
        + f'<path class="hand" d="M60 60 L60 26" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
        + f'<path d="M60 60 L82 70" stroke="{CORAL}" stroke-width="6" stroke-linecap="round"/><circle cx="60" cy="60" r="6" fill="{INK}"/>'
    )
    return _svg(id_, 120, 120, w, body, cls="stk prop")


def moon(id_, w=110):
    body = (f'<path d="M70 12 Q30 22 30 60 Q30 100 74 106 Q42 112 22 92 Q2 70 10 42 Q20 14 52 8 Q62 8 70 12 Z" fill="{BUTTER}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<circle cx="86" cy="26" r="5" fill="{BUTTER}"/><circle cx="96" cy="58" r="3.5" fill="{BUTTER}"/>')
    return _svg(id_, 110, 115, w, body, cls="stk prop")


def plate(id_, w=200, food="porridge"):
    """Plate with a bowl of plain porridge (低渣). viewBox 200x130."""
    body = (
        f'<ellipse cx="100" cy="104" rx="92" ry="20" fill="#fff" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M34 62 Q100 54 166 62 Q160 110 100 112 Q40 110 34 62 Z" fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<ellipse cx="100" cy="62" rx="66" ry="12" fill="#fff6e6" stroke="{INK}" stroke-width="4"/>'
        + f'<path d="M80 40 Q74 28 82 18 M104 38 Q98 26 106 16 M126 40 Q120 28 128 18" fill="none" stroke="#cbbcc8" stroke-width="5" stroke-linecap="round"/>'
        + f'<path d="M112 58 Q120 52 128 58" fill="none" stroke="{TEAL}" stroke-width="4" stroke-linecap="round"/>'
    )
    return _svg(id_, 200, 130, w, body, cls="stk prop")


def sparkle(id_, w=60, color=BUTTER):
    return _svg(id_, 60, 60, w, f'<path d="M30 2 Q34 26 58 30 Q34 34 30 58 Q26 34 2 30 Q26 26 30 2 Z" fill="{color}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>', cls="stk spark")


def heart(id_, w=70, color=CORAL):
    return _svg(id_, 70, 64, w, f'<path d="M35 58 C10 40 4 26 8 16 C14 2 30 2 35 16 C40 2 56 2 62 16 C66 26 60 40 35 58 Z" fill="{color}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>', cls="stk heart")


def check(id_, w=56, color=TEAL):
    return _svg(id_, 56, 56, w, f'<circle cx="28" cy="28" r="25" fill="{color}"/><path d="M16 29 L25 38 L41 20" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>', cls="stk tick")


def mini_peach(id_, w=110, tone=0, blush=False, arm_up=False):
    """Light-weight crowd peach (no expression layers)."""
    tones = [("#f58f92", "#ffb8a8", "#ffdcb8"), ("#f28a86", "#ffb39b", "#ffd6a8"),
             ("#f490a0", "#fdbac2", "#ffe0cc"), ("#f6a072", "#ffc690", "#ffe6b3")]
    c0, c1, c2 = tones[tone % 4]
    bl = ('<ellipse cx="74" cy="194" rx="24" ry="13" fill="#ef5b66" opacity="0.7"/><ellipse cx="186" cy="194" rx="24" ry="13" fill="#ef5b66" opacity="0.7"/>'
          if blush else '<ellipse cx="76" cy="193" rx="17" ry="9.5" fill="#f57f87" opacity="0.5"/><ellipse cx="184" cy="193" rx="17" ry="9.5" fill="#f57f87" opacity="0.5"/>')
    arm = (f'<ellipse cx="232" cy="150" rx="13" ry="24" transform="rotate(20 232 150)" fill="{c1}" stroke="{INK}" stroke-width="5"/>' if arm_up else "")
    body = (
        f'<defs><linearGradient id="{id_}-f" x1="0.3" y1="0.05" x2="0.6" y2="1"><stop offset="0" stop-color="{c0}"/><stop offset="0.5" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
        + f'<g class="bob">{arm}<path d="{PEACH_BODY}" fill="url(#{id_}-f)" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        + f'<path d="M131 62 C146 30 190 24 212 36 C200 66 160 78 131 62 Z" fill="{MINT}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<ellipse cx="70" cy="112" rx="20" ry="12" transform="rotate(-35 70 112)" fill="#fff" opacity="0.6"/>{bl}'
        + f'<circle cx="100" cy="168" r="10" fill="{INK}"/><circle cx="160" cy="168" r="10" fill="{INK}"/>'
        + f'<path d="M117 192 Q130 205 143 192" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/></g>'
    )
    return _svg(id_, 260, 290, w, body, cls="stk mpeach")


NAMES = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_")}
