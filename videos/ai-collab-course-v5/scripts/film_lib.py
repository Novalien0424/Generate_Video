"""Generator library: chapter context, anchor timing, camera math, transitions, chat, deck flips.

Every time handed to GSAP is chapter-local seconds. Anchors resolve a spoken phrase to the time its
first character is voiced (ElevenLabs alignment), so visual beats land on the words.
"""
import html
import json
import random
import re

FPS = 30
W, H = 1920, 1080
VIEW_CY = 455          # vertical centre of the picture area (captions own y >= 935)
DECK_PAGES = {"V1": 12, "V2": 12, "V3": 12, "V4": 16, "V5": 12, "V6": 12, "V7": 13}
SLIDE_W, SLIDE_H = 1440, 810
FULL_RECT = None  # Focus.cam(t, FULL_RECT) resets the camera


def esc(s):
    return html.escape(s, quote=True)


def js(v):
    return json.dumps(v, ensure_ascii=False)


def slide_src(key):  # "V1-04" -> assets path
    deck, n = key.split("-")
    return f"assets/slides/Slides_{deck}-{int(n):02d}.png"


class Ctx:
    """One chapter being generated."""

    def __init__(self, chapter, sections):
        self.n = chapter["n"]
        self.cid = f"ch{self.n:02d}"
        self.t0 = chapter["start_f"] / FPS
        self.dur = chapter["dur_f"] / FPS
        self.sections = sections            # id -> timeline item
        self.html, self.code, self.sfx, self.slides = [], [], [], set()
        self.typed = {}
        self.ids = 0

    # ---- timing
    def ls(self, sid):
        return self.sections[sid]["start"] - self.t0

    def le(self, sid):
        s = self.sections[sid]
        return s["start"] + s["dur"] - self.t0

    def at(self, sid, phrase, nth=0, end=False):
        s = self.sections[sid]
        text, times = s["clean_text"], s["char_times"]
        i = -1
        for _ in range(nth + 1):
            i = text.find(phrase, i + 1)
            if i < 0:
                raise KeyError(f"{sid}: anchor {phrase!r} not in narration")
        if end:
            j = i + len(phrase) - 1
            return round(times[j] + 0.2 - self.t0, 3)
        return round(times[i] - self.t0, 3)

    def voice_end(self, sid):
        return self.sections[sid]["voice"]["speech_end"] - self.t0

    # ---- emit
    def uid(self, prefix):
        self.ids += 1
        return f"{self.cid}-{prefix}{self.ids}"

    def tw(self, sel, frm, to, t):
        if frm is None:
            self.code.append(f"tl.to({js(sel)},{js(to)},{t:.3f});")
        else:
            self.code.append(f"tl.fromTo({js(sel)},{js(frm)},{js(to)},{t:.3f});")

    def set(self, sel, props, t):
        self.code.append(f"tl.set({js(sel)},{js(props)},{max(t, 0):.3f});")

    def fx(self, kind, t, gain=0.0):
        self.sfx.append({"kind": kind, "t": round(self.t0 + t, 3), "gain": gain})

    def use(self, key):
        self.slides.add(key)
        return slide_src(key)


# ------------------------------------------------------------------ scene shell & transitions

ENTER = {
    "push": ({"x": 1920}, {"x": 0, "duration": 0.62, "ease": "expo.out"}),
    "rise": ({"y": 1080}, {"y": 0, "duration": 0.6, "ease": "expo.out"}),
    "zoom": ({"scale": 0.9, "opacity": 0}, {"scale": 1, "opacity": 1, "duration": 0.5, "ease": "expo.out"}),
    "fade": ({"opacity": 0}, {"opacity": 1, "duration": 0.35, "ease": "power2.out"}),
}
EXIT = {
    "push": {"x": -520, "opacity": 0.35, "duration": 0.42, "ease": "power3.in"},
    "rise": {"y": -260, "opacity": 0.35, "duration": 0.42, "ease": "power3.in"},
    "zoom": {"scale": 1.18, "opacity": 0, "duration": 0.28, "ease": "power3.in"},
    "fade": {"opacity": 0, "duration": 0.3, "ease": "power2.in"},
}
OVERLAP = 0.45
DRIFT_TYPES = {"title", "focus", "diagram", "compare", "grid", "recap"}  # held scenes (chat has its own push)
DRIFT_RATE, DRIFT_MAX = 0.0015, 1.035  # scale per second: the same perceived speed in short and long holds


def open_scene(ctx, sid, enter, exit_, last_in_chapter, clear=False):
    """Clip window = [start, end + overlap]. The next scene enters on top during the overlap."""
    start, end = ctx.ls(sid), ctx.le(sid)
    dur = (end - start) + (0 if last_in_chapter else OVERLAP)
    inner = f"{ctx.cid}-{sid}-in"
    hidden = ' style="opacity:0"' if enter in ("zoom", "fade") and start > 0.01 else ""
    ctx.html.append(f'<section class="clip scene" id="{ctx.cid}-{sid}" data-start="{start:.4f}" '
                    f'data-duration="{dur:.4f}" data-track-index="{1 + len(ctx.html) % 2}">'
                    f'<div class="inner{" clear" if clear else ""}" id="{inner}"{hidden}><div class="drift" id="{inner}-d">')
    if ctx.sections[sid]["type"] in DRIFT_TYPES:
        # a slow linear push-in keeps held frames alive while the voice runs (no 3 s+ picture freezes)
        origin = "46% 46%" if sum(map(ord, sid)) % 2 else "54% 46%"
        ctx.tw(f"#{inner}-d", {"scale": 1, "transformOrigin": origin},
               {"scale": round(min(DRIFT_MAX, 1 + DRIFT_RATE * dur), 4), "duration": round(dur, 3), "ease": "none"}, start)
    if enter and enter in ENTER and start > 0.01:
        frm, to = ENTER[enter]
        ctx.tw(f"#{inner}", frm, to, start)
        ctx.fx("whoosh", start + 0.02, -3)
    if last_in_chapter:
        pass  # hold to the chapter cut; the next chapter opens on a complete frame (hard cut, no blank stage)
    elif exit_:
        ctx.tw(f"#{inner}", None, EXIT[exit_], end)
    return inner


def close_scene(ctx):
    ctx.html.append("</div></div></section>")


# ------------------------------------------------------------------ camera

def cam_fit(rect, max_scale=1.75, pad=0.92, cy=VIEW_CY, view_h=820):
    """transform (x, y, scale) that maps world rect (x,y,w,h) into the picture area."""
    x, y, w, h = rect
    s = min(W * pad / w, view_h * pad / h, max_scale)
    return {"x": round(W / 2 - s * (x + w / 2), 2), "y": round(cy - s * (y + h / 2), 2), "scale": round(s, 4)}


def region(slide_rect, frac):
    """world rect of a fractional region (x0,y0,x1,y1) inside a slide placed at slide_rect."""
    sx, sy, sw, sh = slide_rect
    x0, y0, x1, y1 = frac
    return (sx + x0 * sw, sy + y0 * sh, (x1 - x0) * sw, (y1 - y0) * sh)


def union(*rects):
    x0 = min(r[0] for r in rects); y0 = min(r[1] for r in rects)
    x1 = max(r[0] + r[2] for r in rects); y1 = max(r[1] + r[3] for r in rects)
    return (x0, y0, x1 - x0, y1 - y0)


def move_cam(ctx, world_id, rect, t, dur=0.85, max_scale=1.75, ease="power2.inOut"):
    tr = cam_fit(rect, max_scale=max_scale)
    ctx.tw(f"#{world_id}", None, dict(tr, duration=dur, ease=ease, transformOrigin="0 0"), t)
    return tr["scale"]


def place_slide(ctx, key, rect, extra="", cls="slide"):
    x, y, w, h = rect
    sid = ctx.uid("sl")
    ctx.html.append(f'<div class="{cls}" id="{sid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">'
                    f'<img src="{ctx.use(key)}" alt=""></div>')
    return sid


def mark(ctx, rect, t, kind="box", color="", scale=1.0, hold=None, pad=10):
    """Hand-drawn style annotation (stroke draws on) around a world rect."""
    x, y, w, h = rect
    x -= pad; y -= pad; w += 2 * pad; h += 2 * pad
    mid = ctx.uid("mk")
    sw = 6 / scale
    if kind == "underline":
        d = f"M 0 {h} C {w*0.3} {h-4} {w*0.7} {h+4} {w} {h-2}"
        body = f'<path d="{d}" style="stroke-width:{sw}"/>'
        length = w * 1.05
    else:
        r = min(18, h / 3)
        body = f'<rect x="0" y="0" width="{w}" height="{h}" rx="{r}" style="stroke-width:{sw}" pathLength="1000"/>'
        length = 1000
    ctx.html.append(f'<svg class="mark {color}" id="{mid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h+8}px" '
                    f'viewBox="0 0 {w} {h+8}">{body}</svg>')
    el = f"#{mid} {'path' if kind == 'underline' else 'rect'}"
    ctx.tw(el, {"strokeDasharray": length, "strokeDashoffset": length},
           {"strokeDashoffset": 0, "duration": 0.55, "ease": "power2.out"}, t)
    ctx.set(f"#{mid}", {"opacity": 1}, t)
    ctx.fx("marker", t + 0.05, -8)
    if hold is not None:
        ctx.tw(f"#{mid}", None, {"opacity": 0, "duration": 0.25}, t + hold)
    return mid


def label(ctx, text, xy, t, cls="chip coral", scale=1.0, size=30, hold=None, sfx="pop", rot=0):
    lid = ctx.uid("lb")
    x, y = xy
    ctx.html.append(f'<div class="{cls}" id="{lid}" style="left:{x}px;top:{y}px;font-size:{size/scale:.1f}px;'
                    f'padding:{10/scale:.1f}px {22/scale:.1f}px;opacity:0">{esc(text)}</div>')
    ctx.tw(f"#{lid}", {"opacity": 0, "scale": 0.6, "rotation": rot - 6},
           {"opacity": 1, "scale": 1, "rotation": rot, "duration": 0.5, "ease": "back.out(2.2)"}, t)
    if sfx:
        ctx.fx(sfx, t + 0.03, -6)
    if hold is not None:
        ctx.tw(f"#{lid}", None, {"opacity": 0, "duration": 0.25}, t + hold)
    return lid


def stamp(ctx, text, xy, t, scale=1.0, rot=-8, cls="stamp", size=44, attrs=""):
    sid = ctx.uid("st")
    x, y = xy
    ctx.html.append(f'<div class="{cls}" id="{sid}"{attrs} style="left:{x}px;top:{y}px;font-size:{size/scale:.1f}px;'
                    f'border-width:{5/scale:.1f}px;padding:{8/scale:.1f}px {22/scale:.1f}px;opacity:0">{esc(text)}</div>')
    ctx.tw(f"#{sid}", {"opacity": 0, "scale": 2.2, "rotation": rot + 10},
           {"opacity": 1, "scale": 1, "rotation": rot, "duration": 0.32, "ease": "power4.in"}, t)
    ctx.fx("stamp", t + 0.3, -3)
    return sid


# ------------------------------------------------------------------ chat (Copilot recreation)

def chunk_text(text, rng, ranges):
    """Split text into display chunks of 1–4 characters that never cross a styled range edge."""
    edges = {0, len(text)}
    for a, b, _ in ranges:
        edges |= {a, b}
    chunks, i = [], 0
    while i < len(text):
        step = rng.choice([1, 2, 2, 3, 3, 4])
        j = min(len(text), i + step)
        nxt = min(e for e in edges if e > i)
        j = min(j, nxt)
        chunks.append((i, j))
        i = j
    return chunks


def render_text(text, ranges, chunks, cid):
    """HTML for a message: chunk spans, wrapped by styled range spans."""
    out, open_r = [], None
    rmap = {a: (a, b, cls, rid) for a, b, cls, rid in ranges}
    for n, (a, b) in enumerate(chunks):
        if open_r is None and a in rmap:
            open_r = rmap[a]
            out.append(f'<span class="{open_r[2]}" id="{open_r[3]}">')
        out.append(f'<span class="k" id="{cid}k{n}">{esc(text[a:b])}</span>')
        if open_r and b == open_r[1]:
            out.append("</span>")
            open_r = None
    return "".join(out)


def chat_scene(ctx, sid, messages, last_in_chapter=False, enter="push", exit_="push", context=None,
               notes=()):
    """messages: dicts {role:user|ai|file, text, at:(t), mode:type|paste|stream, hls:[(phrase, t, cls)],
    deck, pages}. context: optional earlier message shown faded at the top."""
    inner = open_scene(ctx, sid, enter, exit_, last_in_chapter)
    start = ctx.ls(sid)
    rng = random.Random(f"{ctx.cid}-{sid}")
    pre = f"{ctx.cid}-{sid}"
    rail = "".join(f'<i style="top:{40 + k * 64}px"></i>' for k in range(7))
    ctx.html.append(f'<div class="cp" id="{pre}-cp"><div class="cp-rail">{rail}</div>'
                    f'<div class="cp-head"><div class="cp-logo"></div><div class="cp-name">Microsoft 365 Copilot</div>'
                    f'<div class="cp-pill">工作</div><div class="cp-pill">最新模型</div>'
                    f'<div class="cp-demo">教學示意畫面</div></div>'
                    f'<div class="cp-thread"><div class="cp-scroll" id="{pre}-scroll">')
    if context:
        ctx.html.append(context_html(context))
    scroll_steps = []
    for mi, m in enumerate(messages):
        mid = f"{pre}-m{mi}"
        t = m.get("at", start)
        if m["role"] == "file":
            thumbs = "".join(f'<img src="{ctx.use(f"{m["deck"]}-{p:02d}")}" alt="">' for p in (1, 2, 3))
            ctx.html.append(f'<div class="msg ai" id="{mid}" style="opacity:0"><div class="who"><div class="cp-logo"></div>Copilot</div>'
                            f'<div class="think" id="{mid}-th"><b></b><b></b><b></b>正在產生投影片</div>'
                            f'<div class="fcard" id="{mid}-card" style="opacity:0"><div class="ppt">P</div><div><div class="fn">Slides_{m["deck"]}.pptx</div>'
                            f'<div class="fm">PowerPoint 簡報 · {m["pages"]} 張投影片</div></div><div class="thumbs">{thumbs}</div></div></div>')
            ctx.set(f"#{mid}", {"opacity": 1}, t)
            think_dots(ctx, f"#{mid}-th", t, 0.9)
            ctx.set(f"#{mid}-th", {"display": "none"}, t + 0.9)
            ctx.tw(f"#{mid}-card", {"opacity": 0, "y": 24, "scale": 0.96},
                   {"opacity": 1, "y": 0, "scale": 1, "duration": 0.5, "ease": "expo.out"}, t + 0.9)
            ctx.fx("ding", t + 0.95, -6)
            scroll_steps.append((t + 0.05, mid))
            continue
        text = m["text"]
        ranges, hl_times = [], []
        bold = [(mm.start(), mm.end() - 4, "b") for mm in re.finditer(r"\*\*(.+?)\*\*", text)]
        text = text.replace("**", "")
        for k, (phrase, ht, *cls) in enumerate(m.get("hls", [])):
            a = text.find(phrase)
            assert a >= 0, (sid, phrase)
            rid = f"{mid}-h{k}"
            ranges.append((a, a + len(phrase), "hl" + (" " + cls[0] if cls else ""), rid))
            hl_times.append((rid, ht))
        for a, b, _ in bold:
            if not any(a < rb and ra < b for ra, rb, _, _ in ranges):
                ranges.append((a, b, "bold-r", f"{mid}-b{a}"))
        ranges.sort()
        chunks = chunk_text(text, rng, [(a, b, c) for a, b, c, _ in ranges])
        body = render_text(text, ranges, chunks, mid)
        body = body.replace('class="bold-r"', 'class="bold-r" style="font-weight:900"')
        if m.get("present"):
            long_cls = " long" if len(text) > 150 else ""
            ctx.html.append(f'<div class="msg {m["role"]}{long_cls}" id="{mid}"><div class="{"bub" if m["role"] == "user" else "txt"}">{body}</div></div>')
            ctx.set(f"#{mid} .k", {"opacity": 1}, start)
            scroll_steps.append((start, mid))
        elif m["role"] == "user":
            long_cls = " long" if len(text) > 150 else ""
            ctx.html.append(f'<div class="msg user{long_cls}" id="{mid}" style="opacity:0"><div class="bub">{body}</div></div>')
            send = t + (0.25 + len(text) / 18 if m.get("mode") == "type" else 0.55)
            m["sent"] = send
            ctx.set(f"#{mid} .k", {"opacity": 1}, send)
            ctx.tw(f"#{mid}", {"opacity": 0, "y": 70}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, send)
            ctx.fx("send", send, -4)
            scroll_steps.append((send, mid))
            input_typing(ctx, pre, text, t, send, m.get("mode", "paste"), rng)
        else:
            long_cls = " long" if len(text) > 150 else ""
            ctx.html.append(f'<div class="msg ai{long_cls}" id="{mid}" style="opacity:0"><div class="who"><div class="cp-logo"></div>Copilot</div>'
                            f'<div class="think" id="{mid}-th"><b></b><b></b><b></b>思考中</div>'
                            f'<div class="txt" id="{mid}-txt" style="display:none">{body}</div></div>')
            ctx.set(f"#{mid}", {"opacity": 1}, t)
            think_dots(ctx, f"#{mid}-th", t, 0.7)
            ctx.set(f"#{mid}-th", {"display": "none"}, t + 0.7)
            ctx.set(f"#{mid}-txt", {"display": "block"}, t + 0.7)
            tt = t + 0.7
            for n, (a, b) in enumerate(chunks):  # token bursts, uneven rhythm
                ctx.set(f"#{mid}k{n}", {"opacity": 1}, tt)
                tt += (b - a) / 70 + rng.choice([0.0, 0.0, 0.02, 0.05, 0.09])
            m["done"] = tt
            ctx.fx("stream", t + 0.7, -14)
            scroll_steps.append((t + 0.7, mid))
            scroll_steps.append((tt, mid))
        for rid, ht in hl_times:
            ctx.tw(f"#{rid}", {"backgroundSize": "0% 88%"}, {"backgroundSize": "100% 88%", "duration": 0.45, "ease": "power2.out"}, ht)
            ctx.fx("marker", ht + 0.03, -12)
    ctx.html.append('</div></div>')
    ctx.html.append(f'<div class="cp-input" id="{pre}-in"><span class="plus">＋</span><span class="ph" id="{pre}-ph">傳送訊息給 Copilot</span>'
                    f'<span class="typed" id="{pre}-typed">{"".join(ctx.typed.get(pre, []))}</span><span class="cp-send" id="{pre}-send"></span></div>')
    long_text = any(len(m.get("text", "")) > 150 for m in messages)
    if long_text:
        ctx.html.append('<div class="pause-hint">⏸ 全文可暫停閱讀</div>')
    ctx.html.append("</div>")
    for text, xy, t, cls, *size in notes:
        label(ctx, text, xy, t, cls=cls, size=size[0] if size else 30, sfx="pop" if not size else None)
    close_scene(ctx)
    ctx.tw(f"#{pre}-cp", {"scale": 0.965}, {"scale": 1, "duration": 0.7, "ease": "expo.out"}, start)
    span = ctx.le(sid) - start
    if span > 4:
        ctx.tw(f"#{pre}-cp", None, {"scale": 1.03, "duration": span - 0.8, "ease": "sine.inOut"}, start + 0.7)
    # thread scroll keeps the newest message in view (heights measured at init)
    ctx.code.append(f"Film.scroll(tl,{js('#' + pre + '-scroll')},{js([[round(t, 3), '#' + m] for t, m in scroll_steps])});")
    return pre


def context_html(c):
    if c["role"] == "file":
        return (f'<div class="msg ai ctx"><div class="who"><div class="cp-logo"></div>Copilot</div><div class="fcard"><div class="ppt">P</div>'
                f'<div><div class="fn">Slides_{c["deck"]}.pptx</div><div class="fm">PowerPoint 簡報 · {c["pages"]} 張投影片</div></div></div></div>')
    cls = "user" if c["role"] == "user" else "ai"
    txt = esc(c["text"].replace("**", ""))
    if cls == "user":
        return f'<div class="msg user ctx"><div class="bub">{txt}</div></div>'
    return f'<div class="msg ai ctx"><div class="who"><div class="cp-logo"></div>Copilot</div><div class="txt">{txt}</div></div>'


def think_dots(ctx, sel, t, dur):
    for k in range(3):
        ctx.tw(f"{sel} b:nth-child({k+1})", {"opacity": 0.25}, {"opacity": 1, "duration": 0.18, "repeat": max(1, int(dur / 0.36)) , "yoyo": True}, t + k * 0.1)


def input_typing(ctx, pre, text, t, send, mode, rng):
    """Prompt appears in the input (typed in bursts, or pasted), then clears on send."""
    first = text.split("\n")[0]
    shown = first if len(first) <= 34 else first[:33] + "…"
    spans, n = [], 0
    if mode == "type":
        i = 0
        while i < len(shown):
            j = min(len(shown), i + rng.choice([1, 2, 2, 3, 4]))
            spans.append((shown[i:j], t + 0.25 + i / 18))
            i = j
    else:
        spans.append((shown, t + 0.1))
    html_parts = []
    base = len(ctx.typed.get(pre, []))
    for k, (piece, st) in enumerate(spans):
        kid = f"{pre}-ty{base + k}"
        html_parts.append(f'<span id="{kid}" style="opacity:0">{esc(piece)}</span>')
        ctx.set(f"#{kid}", {"opacity": 1}, st)
        if mode == "type" and k % 2 == 0:
            ctx.fx("key", st, -16)
    ctx.typed.setdefault(pre, []).extend(html_parts)
    ctx.set(f"#{pre}-ph", {"opacity": 0}, t + 0.1)
    ctx.set(f"#{pre}-send", {"backgroundColor": "#0f6cbd"}, t + 0.1)
    ctx.set(f"#{pre}-typed", {"opacity": 0}, send)
    ctx.set(f"#{pre}-send", {"backgroundColor": "#c9cbd2"}, send + 0.05)
    ctx.set(f"#{pre}-ph", {"opacity": 1}, send + 0.1)
    ctx.set(f"#{pre}-typed", {"opacity": 1}, send + 0.12)
    for k in range(len(spans)):
        ctx.set(f"#{pre}-ty{base + k}", {"opacity": 0}, send + 0.1)


# ------------------------------------------------------------------ deck flip (every page exactly 2 s)

FLIP_KINDS = {"V1": "push", "V2": "flip3d", "V3": "drop", "V4": "push", "V5": "flip3d", "V6": "drop", "V7": "push"}


def flip_scene(ctx, sid, marks=None, last_in_chapter=False, enter=None, exit_="zoom"):
    sec = ctx.sections[sid]
    deck, pages, page_s, fin = sec["deck"], sec["pages"], sec["page_s"], sec["flip_in"]
    inner = open_scene(ctx, sid, enter, exit_, last_in_chapter, clear=True)  # chat zooms away beneath the growing deck
    start = ctx.ls(sid)
    pre = f"{ctx.cid}-{sid}"
    counter = "".join(f'<span id="{pre}-c{p}">{p:02d} <em>/ {pages:02d}</em></span>' for p in range(1, pages + 1))
    ctx.html.append(f'<div class="deck-bar" id="{pre}-bar"><div class="file"><span class="ppt">P</span>Slides_{deck}.pptx</div>'
                    f'<div class="counter">{counter}</div></div>')
    ctx.tw(f"#{pre}-bar", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, start + 0.4)
    ctx.html.append(f'<div class="deck-prog"><i id="{pre}-pf"></i></div>')  # fills linearly across the whole flip
    ctx.tw(f"#{pre}-pf", {"scaleX": 0}, {"scaleX": 1, "duration": round(pages * page_s, 3), "ease": "none"}, start + fin)
    kind = FLIP_KINDS[deck]
    persp = ' style="perspective:2400px"' if kind == "flip3d" else ""
    ctx.html.append(f'<div class="abs" style="inset:0"{persp}>')
    for p in range(1, pages + 1):
        key = f"{deck}-{p:02d}"
        ctx.html.append(f'<div class="page" id="{pre}-p{p}" style="opacity:0;z-index:{p}">'
                        f'<div class="slide"><img src="{ctx.use(key)}" alt=""></div>')
        for mk in (marks or {}).get(p, []):
            frac, text = mk[0], mk[1]
            where = mk[2] if len(mk) > 2 else "above"
            x0, y0, x1, y1 = frac
            r = (x0 * SLIDE_W, y0 * SLIDE_H, (x1 - x0) * SLIDE_W, (y1 - y0) * SLIDE_H)
            mk_t = start + fin + (p - 1) * page_s + 0.35
            mark(ctx, r, mk_t, pad=8)
            if text:
                if where == "inside":
                    pos = (r[0] + r[2] - 40 - 34 * len(text) - 44, r[1] + 16)
                else:
                    pos = (min(r[0] + r[2] - 40, SLIDE_W - 260), max(6, r[1] - 58))
                label(ctx, text, pos, mk_t + 0.25, cls="chip coral", size=28)
        ctx.html.append("</div>")
        t = start + fin + (p - 1) * page_s
        el = f"#{pre}-p{p}"
        if p == 1:
            ctx.tw(el, {"opacity": 0, "scale": 0.42, "y": 260}, {"opacity": 1, "scale": 1, "y": 0, "duration": fin, "ease": "expo.out"}, start)
        elif kind == "push":
            ctx.tw(el, {"opacity": 1, "x": 1500}, {"x": 0, "opacity": 1, "duration": 0.34, "ease": "expo.out", "immediateRender": False}, t - 0.17)
            ctx.tw(f"#{pre}-p{p-1}", None, {"x": -380, "opacity": 0, "duration": 0.3, "ease": "power3.in"}, t - 0.17)
        elif kind == "flip3d":
            ctx.tw(el, {"opacity": 1, "rotationY": 70, "x": 260, "transformOrigin": "0% 50%"},
                   {"rotationY": 0, "x": 0, "opacity": 1, "duration": 0.36, "ease": "power3.out", "immediateRender": False}, t - 0.18)
            ctx.tw(f"#{pre}-p{p-1}", None, {"rotationY": -60, "x": -300, "opacity": 0, "transformOrigin": "100% 50%", "duration": 0.32, "ease": "power3.in"}, t - 0.18)
        else:  # drop onto the stack
            ctx.tw(el, {"opacity": 0, "y": -90, "scale": 1.06}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.3, "ease": "power4.out", "immediateRender": False}, t - 0.15)
            ctx.tw(f"#{pre}-p{p-1}", None, {"opacity": 0, "scale": 0.97, "duration": 0.2, "ease": "power2.in"}, t + 0.05)
        ctx.set(f"#{pre}-c{p}", {"opacity": 1}, t - 0.15 if p > 1 else start + 0.2)
        if p > 1:
            ctx.set(f"#{pre}-c{p-1}", {"opacity": 0}, t - 0.15)
            ctx.fx("page", t - 0.16, -6)
    ctx.html.append("</div>")
    close_scene(ctx)


# ------------------------------------------------------------------ focus camera over slides

class Panel:
    def __init__(self, el, rect):
        self.el, self.rect = el, rect

    def r(self, frac):
        return region(self.rect, frac)

    @property
    def full(self):
        return self.rect


class Focus:
    """A world of placed slides seen through one camera (wrapper transform, never the clip)."""

    def __init__(self, ctx, sid, enter="push", exit_="push", last=False):
        self.ctx, self.sid = ctx, sid
        self.inner = open_scene(ctx, sid, enter, exit_, last)
        self.world = f"{ctx.cid}-{sid}-w"
        self.scale = 1.0
        self.post = []
        ctx.html.append(f'<div class="world" id="{self.world}">')

    def slide(self, key, rect, at=None, frm="right", flat=False):
        el = place_slide(self.ctx, key, rect, cls="slide flat" if flat else "slide")
        if at is not None:
            d = {"right": {"x": 700, "opacity": 0}, "left": {"x": -700, "opacity": 0},
                 "up": {"y": 500, "opacity": 0}, "fade": {"opacity": 0}, "pop": {"scale": 0.8, "opacity": 0}}[frm]
            self.ctx.tw(f"#{el}", d, {"x": 0, "y": 0, "scale": 1, "opacity": 1, "duration": 0.6, "ease": "expo.out"}, at)
        return Panel(el, rect)

    def hide(self, panel, t, to="left"):
        d = {"left": {"x": -700}, "right": {"x": 700}, "down": {"y": 500}, "fade": {}}[to]
        self.ctx.tw(f"#{panel.el}", None, dict(d, opacity=0, duration=0.4, ease="power3.in"), t)

    def cam(self, t, rect, cap=1.75, dur=0.85):
        if rect is None:  # back to the unzoomed layout
            self.ctx.tw(f"#{self.world}", None, {"x": 0, "y": 0, "scale": 1, "duration": dur, "ease": "power2.inOut",
                                                 "transformOrigin": "0 0"}, t)
            self.scale = 1.0
            return 1.0
        self.scale = move_cam(self.ctx, self.world, rect, t, dur=dur, max_scale=cap)
        return self.scale

    def mark(self, t, rect, kind="box", color="", hold=None):
        return mark(self.ctx, rect, t, kind=kind, color=color, scale=self.scale, hold=hold)

    def label(self, text, xy, t, cls="chip coral", size=30, hold=None, rot=0):
        return label(self.ctx, text, xy, t, cls=cls, scale=self.scale, size=size, hold=hold, rot=rot)

    def stamp(self, text, xy, t, rot=-8, cls="stamp", size=44):
        return stamp(self.ctx, text, xy, t, scale=self.scale, rot=rot, cls=cls, size=size)

    def raw(self, html_text):
        self.ctx.html.append(html_text)

    def screen(self):
        """Context manager: elements emitted inside are placed in screen space (outside the camera)."""
        focus = self

        class _S:
            def __enter__(self):
                focus._saved, focus.ctx.html = focus.ctx.html, focus.post
                focus._scale, focus.scale = focus.scale, 1.0

            def __exit__(self, *a):
                focus.ctx.html, focus.scale = focus._saved, focus._scale
        return _S()

    def done(self):
        self.ctx.html.append("</div>")
        self.ctx.html.extend(self.post)
        close_scene(self.ctx)


def full_slide_rect(cx=960, cy=VIEW_CY, w=1500):
    h = w * 9 / 16
    return (cx - w / 2, cy - h / 2, w, h)


# ------------------------------------------------------------------ round title cards

def round_card(ctx, sid, no, title, ver=None, last=False):
    start, end = ctx.ls(sid), ctx.le(sid)
    dur = end - start + (0 if last else OVERLAP)
    pre = f"{ctx.cid}-{sid}"
    ctx.html.append(f'<section class="clip scene" id="{pre}" data-start="{start:.4f}" data-duration="{dur:.4f}" data-track-index="3" style="z-index:5">'
                    f'<div class="inner clear" id="{pre}-in">'
                    f'<div class="card-bg" id="{pre}-bg"></div>'
                    f'<div class="wipe b1" id="{pre}-w1"></div><div class="wipe b2" id="{pre}-w2"></div><div class="wipe b3" id="{pre}-w3"></div>'
                    f'<div class="round-no" id="{pre}-no">{esc(no)}</div><div class="round-title" id="{pre}-t">{esc(title)}</div>')
    if ver:
        a, b = ver
        ctx.html.append(f'<div class="round-ver" id="{pre}-v"><b>{a}</b><span>→</span><b class="to">{b}</b></div>')
    ctx.html.append("</div></section>")
    ctx.set(f"#{pre}-bg", {"opacity": 1}, start)
    for k, delay in ((1, 0.0), (2, 0.06), (3, 0.12)):  # the brand bars sweep across the card as an accent
        ctx.tw(f"#{pre}-w{k}", {"x": 0}, {"x": 2400 + 1920, "duration": 0.7, "ease": "power3.inOut"}, start + delay)
    ctx.fx("bars", start, -2)
    # text arrives as the bars clear it (the last bar leaves the title area at ~+0.66 s): white never sits on lime/cyan
    ctx.tw(f"#{pre}-no", {"opacity": 0, "x": -60}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "expo.out"}, start + 0.4)
    ctx.tw(f"#{pre}-t", {"opacity": 0, "y": 70}, {"opacity": 1, "y": 0, "duration": 0.55, "ease": "expo.out"}, start + 0.48)
    if ver:
        ctx.tw(f"#{pre}-v", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.45, "ease": "expo.out"}, start + 0.62)
    # leave: the card itself slides up and away, uncovering the next scene underneath
    ctx.tw(f"#{pre}-in", None, {"y": -1080, "duration": 0.5, "ease": "power3.in"}, end - 0.08)
    ctx.fx("whoosh", end - 0.05, -4)


# ------------------------------------------------------------------ thumbnail grids

def grid_rects(n, cols, x0=150, y0=40, w=1620, h=860, gap=22):
    rows = (n + cols - 1) // cols
    tw = (w - gap * (cols - 1)) / cols
    th = tw * 9 / 16
    if rows * th + gap * (rows - 1) > h:
        th = (h - gap * (rows - 1)) / rows
        tw = th * 16 / 9
    total_w = cols * tw + gap * (cols - 1)
    total_h = rows * th + gap * (rows - 1)
    ox, oy = x0 + (w - total_w) / 2, y0 + (h - total_h) / 2
    return [(round(ox + (i % cols) * (tw + gap), 1), round(oy + (i // cols) * (th + gap), 1), round(tw, 1), round(th, 1))
            for i in range(n)]


def thumbs(ctx, deck, rects, t, stagger=0.04, frm="pop"):
    ids = []
    for i, r in enumerate(rects):
        tid = ctx.uid("th")
        x, y, w, h = r
        ctx.html.append(f'<div class="thumb" id="{tid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
                        f'<img src="{ctx.use(f"{deck}-{i+1:02d}")}" alt=""></div>')
        if t is not None:
            ctx.tw(f"#{tid}", {"opacity": 0, "scale": 0.85, "y": 30},
                   {"opacity": 1, "scale": 1, "y": 0, "duration": 0.45, "ease": "expo.out"}, t + i * stagger)
        ids.append(tid)
    return ids
