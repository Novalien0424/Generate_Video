"""Storyboard as code: one function per section. Visual beats land on spoken phrases (ctx.at)."""
import json

from film_lib import (Focus, chat_scene, close_scene, esc, flip_scene, full_slide_rect, grid_rects, js, label,
                      mark, open_scene, round_card, stamp, thumbs, union)
from script_io import ROOT

DLG = json.loads((ROOT / "work/dialogue-v11.json").read_text())


def dlg(screen, i=0):
    return DLG[screen][i]["text"]


FULL = full_slide_rect()
LEFT = (40, 170, 900, 506)
RIGHT = (980, 170, 900, 506)


def kt(ctx, text_html, xy, size, t, ident=None, frm=None, dur=0.6, ease="expo.out", extra=""):
    """Kinetic line. A centred line (extra contains translateX(-50%)) is centred with GSAP xPercent,
    never a CSS transform, so tweens cannot wipe the centring."""
    kid = ident or ctx.uid("kt")
    x, y = xy
    centred = "translateX(-50%)" in extra
    extra = extra.replace("transform:translateX(-50%);", "").replace("transform:translateX(-50%)", "")
    ctx.html.append(f'<div class="kt" id="{kid}" style="left:{x}px;top:{y}px;font-size:{size}px;opacity:0;{extra}">{text_html}</div>')
    frm = dict(frm or {"opacity": 0, "y": 60})
    to = {"opacity": 1, "y": 0, "duration": dur, "ease": ease}
    if "scale" in frm:
        to["scale"] = 1
    if "x" in frm:
        to["x"] = 0
    if centred:
        frm["xPercent"] = -50
        to["xPercent"] = -50
    ctx.tw(f"#{kid}", frm, to, t)
    return kid


def bar(ctx, xy, w, t):
    bid = ctx.uid("bar")
    ctx.html.append(f'<div class="bar3" id="{bid}" style="left:{xy[0]}px;top:{xy[1]}px;width:{w}px"><i></i><i></i><i></i></div>')
    ctx.tw(f"#{bid}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.7, "ease": "expo.out"}, t)
    return bid


def chip(ctx, text, xy, t, cls="chip", size=30, hold=None, sfx="pop"):
    return label(ctx, text, xy, t, cls=cls, size=size, hold=hold, sfx=sfx)


def fade_out(ctx, sel, t, d=0.3):
    ctx.tw(sel, None, {"opacity": 0, "duration": d, "ease": "power2.in"}, t)


# =================================================================== chapter 1 · opening

def S01(ctx, last):
    a = ctx.at
    open_scene(ctx, "S01", None, "push", last)
    s = ctx.ls("S01")
    t1 = kt(ctx, '用 <span class="ac">AI</span> 協作投影片', (960, 300), 128, s,
            extra="transform:translateX(-50%)", frm={"opacity": 1, "y": 0, "scale": 1.14}, dur=0.7)
    b1 = bar(ctx, (560, 470), 800, s + 0.25)
    for k, (x, y, r, key) in enumerate(((70, 70, -9, "V1-04"), (1530, 60, 8, "V1-08"), (90, 690, 7, "V1-10"), (1520, 680, -6, "V1-03"))):
        cid = ctx.uid("cc")
        ctx.html.append(f'<div class="thumb" id="{cid}" style="left:{x}px;top:{y}px;width:320px;height:180px;opacity:0"><img src="{ctx.use(key)}" alt=""></div>')
        dx = -500 if x < 960 else 500
        ctx.tw(f"#{cid}", {"opacity": 0, "x": dx, "rotation": r * 3}, {"opacity": 1, "x": 0, "rotation": r, "duration": 0.6, "ease": "expo.out"}, s + 0.35 + k * 0.32)
        ctx.tw(f"#{cid}", None, {"opacity": 0, "x": dx * 0.6, "duration": 0.35, "ease": "power3.in"}, a("S01", "你也用AI了嗎") - 0.45)
        ctx.fx("whoosh", s + 0.35 + k * 0.32, -10)
    # many colleagues already do this: a row of people tokens on 「非常多的同仁」
    tp = a("S01", "非常多的同仁")
    for k in range(9):
        pid = ctx.uid("ppl")
        ctx.html.append(f'<div class="abs" id="{pid}" style="left:{600 + k * 84}px;top:560px;width:64px;height:64px;border-radius:50%;'
                        f'background:{["var(--blue)", "var(--cyan)", "var(--lime)"][k % 3]};opacity:0"></div>')
        ctx.tw(f"#{pid}", {"opacity": 0, "y": 40, "scale": 0.5}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.4, "ease": "back.out(2)"}, tp + k * 0.06)
        ctx.tw(f"#{pid}", None, {"opacity": 0, "y": 80, "duration": 0.3, "ease": "power3.in"}, a("S01", "就算你不願意承認") + k * 0.02)
    ctx.fx("pop", tp, -8)
    ctx.tw(f"#{t1}", None, {"y": -150, "scale": 0.55, "opacity": 0.0, "duration": 0.5, "ease": "power3.in"}, a("S01", "你也用AI了嗎") - 0.35)
    fade_out(ctx, f"#{b1}", a("S01", "你也用AI了嗎") - 0.3)
    q = kt(ctx, '你也用 <span class="ac">AI</span> 了嗎？', (960, 250), 168, a("S01", "你也用AI了嗎"),
           extra="transform:translateX(-50%)", frm={"opacity": 0, "scale": 0.6}, ease="back.out(1.8)")
    ctx.fx("hit", a("S01", "你也用AI了嗎"), -4)
    # meeting notes card
    nid = ctx.uid("notes")
    lines = "".join(f'<i style="display:block;height:14px;margin:18px 0;border-radius:7px;background:#dfe6ee;width:{w}%"></i>'
                    for w in (92, 78, 86, 64, 80))
    ctx.html.append(f'<div class="abs" id="{nid}" style="left:300px;top:560px;width:520px;height:300px;border-radius:22px;background:#fff;'
                    f'box-shadow:0 18px 40px rgba(11,27,43,.14);padding:34px 40px;opacity:0"><div style="font-weight:900;font-size:40px">會議紀錄</div>{lines}</div>')
    ctx.tw(f"#{nid}", {"opacity": 0, "x": -200, "rotation": -6}, {"opacity": 1, "x": 0, "rotation": -3, "duration": 0.6, "ease": "expo.out"},
           a("S01", "可是你是不是"))
    ctx.tw(f"#{q}", None, {"scale": 1.07, "duration": 0.18, "ease": "power2.out", "yoyo": True, "repeat": 1}, a("S01", "不願意承認"))
    chip(ctx, "AI 整理 ✓", (640, 530), a("S01", "整理會議紀錄") + 0.35, cls="chip blue")
    # a fan of generated slides
    for i in range(6):
        fid = ctx.uid("fan")
        ctx.html.append(f'<div class="thumb" id="{fid}" style="left:1180px;top:600px;width:400px;height:225px;opacity:0;transform-origin:50% 120%">'
                        f'<img src="{ctx.use(f"V1-{i+1:02d}")}" alt=""></div>')
        ctx.tw(f"#{fid}", {"opacity": 0, "rotation": 0, "y": 120, "scale": 0.7},
               {"opacity": 1, "rotation": -22 + i * 8.5, "y": 0, "scale": 1, "duration": 0.55, "ease": "back.out(1.6)"},
               a("S01", "整個投影片生出來") + i * 0.07)
    ctx.fx("fan", a("S01", "整個投影片生出來"), -6)
    close_scene(ctx)


def S01B(ctx, last):
    a = ctx.at
    open_scene(ctx, "S01B", "push", "zoom", last)
    s = ctx.ls("S01B")
    kt(ctx, '從一句要求，到<span class="ac">能開會的提案</span>', (150, 90), 70, s + 0.25)
    bar(ctx, (152, 190), 520, s + 0.5)
    # the three aims land big on their words, then fold into the chip row when the one-line request arrives
    t_ask = a("S01B", "一句很普通的要求")
    for k, (txt, ph) in enumerate((("釐清內容", "釐清內容"), ("邏輯清晰", "邏輯清晰"), ("沒有 AI 味", "AI味道"))):
        gid = ctx.uid("aim")
        ctx.html.append(f'<div class="abs" id="{gid}" style="left:{150 + k * 560}px;top:390px;width:500px;padding:34px 44px;border-radius:26px;'
                        f'background:#fff;box-shadow:0 14px 36px rgba(11,27,43,.12);opacity:0">'
                        f'<div style="font-size:30px;font-weight:900;color:var(--blue)">0{k + 1}</div>'
                        f'<div style="font-size:68px;font-weight:900;line-height:1.3;color:{"var(--ink)" if k == 2 else "var(--deep)"}">{esc(txt)}</div></div>')
        ctx.tw(f"#{gid}", {"opacity": 0, "y": 60, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.55, "ease": "back.out(1.6)"}, a("S01B", ph))
        ctx.fx("pop", a("S01B", ph), -6)
        ctx.tw(f"#{gid}", None, {"opacity": 0, "y": -120, "scale": 0.5, "duration": 0.4, "ease": "power3.in"}, t_ask - 0.55 + k * 0.05)
        chip(ctx, txt, (150 + k * 300, 240), t_ask - 0.2 + k * 0.06, cls="chip lime" if k < 2 else "chip ink", size=32, sfx=None)
    # the one-line request
    bid = ctx.uid("ask")
    ctx.html.append(f'<div class="abs" id="{bid}" style="left:150px;top:420px;width:470px;padding:24px 30px;border-radius:24px;'
                    f'background:#ececec;font-size:34px;font-weight:500;line-height:1.5;opacity:0">幫我做一份辦公大樓節能減碳簡報</div>')
    ctx.tw(f"#{bid}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.55, "ease": "expo.out"}, a("S01B", "一句很普通的要求"))
    ctx.fx("pop", a("S01B", "一句很普通的要求"), -6)
    # seven versions cascade
    xs = [640 + i * 150 for i in range(7)]
    t_v = a("S01B", "先看它得到什麼")
    vid = []
    for i, x in enumerate(xs):
        tid = ctx.uid("v")
        y = 470 - i * 34
        ctx.html.append(f'<div class="thumb" id="{tid}" style="left:{x}px;top:{y}px;width:300px;height:169px;opacity:0">'
                        f'<img src="{ctx.use(f"V{i+1}-01")}" alt=""></div>'
                        f'<div class="chip ink" id="{tid}l" style="left:{x+6}px;top:{y+180}px;font-size:24px;padding:4px 14px;opacity:0">V{i+1}</div>')
        beats = [a("S01B", "先看它得到什麼"), a("S01B", "工作背景補進去"), a("S01B", "跟AI討論"), a("S01B", "追問"),
                 a("S01B", "重複這個過程"), a("S01B", "重複這個過程") + 0.3, a("S01B", "重複這個過程") + 0.6]
        tt = beats[i]
        ctx.tw(f"#{tid}", {"opacity": 0, "x": -60, "scale": 0.8}, {"opacity": 1, "x": 0, "scale": 1, "duration": 0.5, "ease": "expo.out"}, tt)
        ctx.tw(f"#{tid}l", {"opacity": 0}, {"opacity": 1, "duration": 0.3}, tt + 0.15)
        ctx.fx("tick", tt, -10)
        vid.append(tid)
    chip(ctx, "討論・追問・再產出", (780, 760), a("S01B", "跟AI討論"), cls="chip blue", size=30)
    t_end = a("S01B", "真正報告給老闆")
    ctx.tw(f"#{vid[-1]}", None, {"scale": 1.25, "y": -30, "duration": 0.6, "ease": "back.out(1.6)",
                                 "boxShadow": "0 0 0 8px #b9eb5f, 0 24px 50px rgba(11,27,43,.25)"}, t_end)
    chip(ctx, "能開會的提案 ✓", (1400, 120), t_end + 0.2, cls="chip lime", size=34)
    close_scene(ctx)


def S01C(ctx, last):
    a = ctx.at
    open_scene(ctx, "S01C", "zoom", "zoom", last)
    s = ctx.ls("S01C")
    chip(ctx, "全程使用", (840, 200), s + 0.25, cls="chip blue", size=40)
    lid = ctx.uid("cpl")
    ctx.html.append(f'<div class="abs" id="{lid}" style="left:0;right:0;top:300px;display:flex;justify-content:center;align-items:center;gap:40px;opacity:0">'
                    f'<div class="cp-logo" style="width:130px;height:130px;border-radius:34px"></div>'
                    f'<div style="font-weight:900;font-size:120px;letter-spacing:-0.01em">Microsoft 365 Copilot</div></div>')
    ctx.tw(f"#{lid}", {"opacity": 0, "scale": 0.85}, {"opacity": 1, "scale": 1, "duration": 0.7, "ease": "expo.out"}, a("S01C", "Microsoft Copilot") - 0.2)
    ctx.fx("hit", a("S01C", "Microsoft Copilot"), -4)
    # model picker: always choose the newest
    mid = ctx.uid("model")
    opts = "".join(f'<div id="{mid}o{k}" style="padding:14px 26px;border-radius:12px;font-size:34px;font-weight:{900 if k == 0 else 500};'
                   f'color:{"#0b1b2b" if k == 0 else "#7d8a98"}">{t}</div>'
                   for k, t in enumerate(("最新模型　✓", "較早的模型", "較早的模型")))
    ctx.html.append(f'<div class="abs" id="{mid}" style="left:720px;top:560px;width:480px;border-radius:24px;background:#fff;'
                    f'box-shadow:0 20px 50px rgba(11,27,43,.16);padding:18px;opacity:0"><div style="font-size:24px;color:#7d8a98;'
                    f'font-weight:700;padding:6px 26px 10px">選擇模型</div>{opts}</div>')
    tm = a("S01C", "最新的模型")
    ctx.tw(f"#{mid}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, tm - 0.5)
    ctx.tw(f"#{mid}o0", {"backgroundColor": "rgba(185,235,95,0)"}, {"backgroundColor": "rgba(185,235,95,0.55)", "duration": 0.35}, tm)
    ctx.fx("tick", tm, -6)
    close_scene(ctx)


# =================================================================== chapter 2 · V1

def S02(ctx, last):
    a = ctx.at
    s = ctx.ls("S02")
    msgs = [{"role": "user", "text": dlg("02"), "at": s + 0.25, "mode": "type"},
            {"role": "file", "deck": "V1", "pages": 12, "at": ctx.voice_end("S02") + 0.25}]
    notes = [("對象？", (1300, 360), a("S02", "沒有對象"), "chip coral"),
             ("期限？", (1300, 440), a("S02", "沒有期限"), "chip coral"),
             ("資料？", (1300, 520), a("S02", "沒有任何資料"), "chip coral")]
    chat_scene(ctx, "S02", msgs, last, enter="push", exit_="zoom", notes=notes)


def F_marks(deck):
    return {
        "V1": {4: [((0.06, 0.33, 0.66, 0.82), "假設案例", "inside")], 8: [((0.04, 0.77, 0.55, 0.91), "回收約 2.7 年")],
               10: [((0.03, 0.04, 0.47, 0.16), "一年時程")]},
        "V2": {3: [((0.04, 0.44, 0.36, 0.72), "管理室・主管")], 6: [((0.04, 0.30, 0.66, 0.84), "辦公安排")],
               8: [((0.03, 0.04, 0.48, 0.16), "三個月")]},
        "V3": {3: [((0.02, 0.04, 0.69, 0.16), "請支持")], 5: [((0.02, 0.04, 0.82, 0.16), "請支持")],
               6: [((0.02, 0.04, 0.62, 0.16), "請支持")], 9: [((0.02, 0.04, 0.66, 0.16), "又是請支持")]},
        "V4": {2: [((0.02, 0.04, 0.52, 0.16), "三個月目標")], 7: [((0.02, 0.04, 0.66, 0.16), "有人跟進")],
               10: [((0.02, 0.22, 0.95, 0.70), "問題→做法→效果")], 13: [((0.02, 0.04, 0.40, 0.16), "工作安排")],
               16: [((0.02, 0.04, 0.42, 0.16), "最後才請核准")]},
        "V5": {2: [((0.02, 0.04, 0.38, 0.16), "先說為什麼")], 3: [((0.02, 0.04, 0.48, 0.16), "再說目標")],
               9: [((0.02, 0.04, 0.62, 0.16), "一起追蹤")], 11: [((0.02, 0.04, 0.56, 0.16), "長期管理")]},
        "V6": {2: [((0.48, 0.21, 0.96, 0.88), "情境配圖")], 6: [((0.02, 0.17, 0.70, 0.82), "預算")],
               8: [((0.02, 0.30, 0.99, 0.64), "時程")], 9: [((0.02, 0.16, 0.99, 0.74), "成效比較")],
               10: [((0.02, 0.16, 0.99, 0.80), "驗收")]},
        "V7": {2: [((0.02, 0.10, 0.42, 0.80), "Agenda")], 3: [((0.02, 0.04, 0.30, 0.16), "緣起")],
               4: [((0.02, 0.30, 0.97, 0.70), "三步驟")], 10: [((0.02, 0.15, 0.96, 0.80), "三層比較")],
               13: [((0.02, 0.03, 0.99, 0.71), "核准事項")]},
    }[deck]


def make_flip(sid, deck):
    def build(ctx, last):
        flip_scene(ctx, sid, marks=F_marks(deck), last_in_chapter=last, exit_="push")
    return build


def S03(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S03", enter="push", exit_="zoom", last=last)
    A = f.slide("V1-04", FULL)
    t = a("S03", "第四頁的大樓資料")
    r = A.r((0.03, 0.18, 0.70, 0.31))
    f.cam(t, r, cap=1.6)
    f.mark(t + 0.6, r)
    f.stamp("假設案例", (r[0] + r[2] - 240, r[1] + r[3] + 6), a("S03", "標的是假設案例"))
    t = a("S03", "第八頁的投資和回收")
    B = f.slide("V1-08", FULL, at=t - 0.3, frm="fade")
    r2 = B.r((0.02, 0.02, 0.60, 0.93))
    f.cam(t - 0.3, r2, cap=1.2)
    f.mark(t + 0.4, B.r((0.04, 0.20, 0.56, 0.29)))
    f.mark(t + 0.8, B.r((0.04, 0.78, 0.55, 0.90)))
    f.stamp("示範數字", (B.r((0, 0, 0.58, 0.6))[0] + B.r((0, 0, 0.58, 0.6))[2] - 120, B.r((0, 0.55, 1, 1))[1]), a("S03", "也是示範數字"))
    t = a("S03", "我沒給帳單")
    f.cam(t - 0.2, (210, 33, 1880, 844), cap=1.0)
    with f.screen():
        for k, (txt, ph) in enumerate((("帳單 ✗", "沒給帳單"), ("報價 ✗", "沒給報價"), ("對象 ✗", "給誰看"))):
            f.label(txt, (1590, 230 + k * 100), a("S03", ph), cls="chip coral", size=40)
        tt = a("S03", "這些方向，都來自")
        pid = ctx.uid("eq")
        ctx.html.append(f'<div class="abs" id="{pid}" style="left:360px;top:700px;width:1200px;padding:26px 0;border-radius:28px;background:#fff;'
                        f'box-shadow:0 18px 46px rgba(11,27,43,.18);text-align:center;font-weight:900;font-size:64px;opacity:0">'
                        f'方向來自 AI 補進去的<span style="color:var(--coral)">假設</span></div>')
        ctx.tw(f"#{pid}", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.55, "ease": "expo.out"}, tt)
        ctx.fx("hit", tt + 0.05, -6)
    f.done()


def S03B(ctx, last):
    a = ctx.at
    open_scene(ctx, "S03B", "zoom", "push", last)
    s = ctx.ls("S03B")
    rects = grid_rects(12, 4, x0=160, y0=60, w=1600, h=800, gap=26)
    ids = thumbs(ctx, "V1", rects, s, stagger=0.02)
    for i in ids:
        ctx.set(f"#{i}", {"filter": "blur(3px) saturate(0.6)"}, s)
    veil = ctx.uid("veil")
    ctx.html.append(f'<div class="abs" id="{veil}" style="inset:0;background:rgba(243,246,249,.72)"></div>')
    kt(ctx, '<span class="co">幻覺</span>滿滿的 AI 簡報', (960, 180), 120, a("S03B", "幻覺滿滿"),
       extra="transform:translateX(-50%)", frm={"opacity": 0, "scale": 1.3}, ease="power4.out")
    ctx.fx("hit", a("S03B", "幻覺滿滿"), -3)
    chip(ctx, "好報告 ✓", (300, 420), a("S03B", "讓你很好報告"), cls="chip lime", size=40)
    bub = ctx.uid("boss")
    ctx.html.append(f'<div class="abs" id="{bub}" style="left:980px;top:390px;padding:28px 40px;border-radius:30px;background:var(--ink);color:#fff;'
                    f'font-weight:900;font-size:56px;opacity:0">主管：「這個數字哪來的？」</div>')
    ctx.tw(f"#{bub}", {"opacity": 0, "y": 40, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.5, "ease": "back.out(1.8)"},
           a("S03B", "主管提問"))
    ctx.fx("pop", a("S03B", "主管提問"), -4)
    for k, (x, y, r) in enumerate(((1160, 560, -12), (1380, 600, 10), (1580, 540, -4))):
        qid = ctx.uid("q")
        ctx.html.append(f'<div class="kt co" id="{qid}" style="left:{x}px;top:{y}px;font-size:150px;color:var(--coral);opacity:0">？</div>')
        ctx.tw(f"#{qid}", {"opacity": 0, "scale": 0.3, "rotation": 0}, {"opacity": 1, "scale": 1, "rotation": r, "duration": 0.45, "ease": "back.out(2.4)"},
               a("S03B", "一問三不知") + k * 0.12)
    ctx.fx("pop", a("S03B", "一問三不知"), -6)
    stamp(ctx, "AI 腦補", (360, 600), a("S03B", "AI的腦補"), rot=-10, size=72)
    close_scene(ctx)


def S03C(ctx, last):
    a = ctx.at
    open_scene(ctx, "S03C", "push", "zoom", last)
    s = ctx.ls("S03C")
    q = kt(ctx, "那，正確的做法是？", (960, 330), 110, s + 0.2, extra="transform:translateX(-50%);color:var(--ink2)")
    t = a("S03C", "跟AI協作思考")
    ctx.tw(f"#{q}", None, {"opacity": 0, "y": -40, "duration": 0.3, "ease": "power3.in"}, t - 0.4)
    kt(ctx, '跟 AI <span class="ac">協作思考</span>', (960, 170), 150, t, extra="transform:translateX(-50%)",
       frm={"opacity": 0, "scale": 0.7}, ease="back.out(1.6)")
    ctx.fx("hit", t, -3)
    bar(ctx, (660, 360), 600, t + 0.25)
    steps = ["看成品", "找問題", "說清楚", "再產出"]
    t2 = a("S03C", "一邊改進你的簡報")
    for k, st in enumerate(steps):
        nid = ctx.uid("nd")
        x = 250 + k * 370
        ctx.html.append(f'<div class="node{" blue" if k == 3 else ""}" id="{nid}" style="left:{x}px;top:500px;width:300px;height:150px;font-size:50px;opacity:0">{st}</div>')
        ctx.tw(f"#{nid}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.45, "ease": "expo.out"}, t2 - 1.2 + k * 0.22)
        if k < 3:
            aid = ctx.uid("ar")
            ctx.html.append(f'<div class="kt" id="{aid}" style="left:{x+305}px;top:530px;font-size:60px;color:var(--blue);opacity:0">→</div>')
            ctx.tw(f"#{aid}", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0, "duration": 0.3}, t2 - 1.0 + k * 0.22)
    lid = ctx.uid("loop")
    ctx.html.append(f'<svg class="mark blue" id="{lid}" style="left:400px;top:650px;width:1120px;height:150px" viewBox="0 0 1120 150">'
                    f'<path d="M 1020 10 C 1020 140, 100 140, 100 10" pathLength="1000" style="stroke-width:7"/>'
                    f'<path d="M 80 40 L 100 8 L 122 40" style="stroke-width:7"/></svg>')
    ctx.tw(f"#{lid} path", {"strokeDasharray": 1000, "strokeDashoffset": 1000}, {"strokeDashoffset": 0, "duration": 0.8, "ease": "power2.out"}, t2 + 0.1)
    ctx.set(f"#{lid}", {"opacity": 1}, t2 + 0.1)
    chip(ctx, "重複，直到能開會", (760, 770), t2 + 0.6, cls="chip blue", size=34)
    close_scene(ctx)


# =================================================================== chapter 3 · round 1

def R(no, title, ver):
    def build(ctx, last, sid=None):
        round_card(ctx, sid, no, title, ver, last)
    return build


def S04(ctx, last):
    a = ctx.at
    s = ctx.ls("S04")
    msgs = [{"role": "user", "text": dlg("04"), "at": s + 0.15, "hls": [("現在應該問我什麼", a("S04", "請 AI 先問我問題"))]}]
    chat_scene(ctx, "S04", msgs, last, enter=None, exit_=None, context={"role": "file", "deck": "V1", "pages": 12})


def S05(ctx, last):
    a = ctx.at
    s = ctx.ls("S05")
    text = dlg("05")
    lines = text.split("\n")
    msgs = [{"role": "user", "text": dlg("04"), "present": True},
            {"role": "ai", "text": text, "at": s + 0.05,
             "hls": [(lines[0], a("S05", "誰要看")), (lines[1], a("S05", "為什麼現在做")), (lines[2], a("S05", "手上有哪些資料"))]}]
    t = a("S05", "先把內容想清楚")
    notes = [("① 先想內容", (1240, 720), t, "chip blue"), ("② 再修語氣", (1500, 720), a("S05", "再修語氣"), "chip")]
    chat_scene(ctx, "S05", msgs, last, enter=None, exit_=None, notes=notes)


def S06(ctx, last):
    a = ctx.at
    s = ctx.ls("S06")
    text = dlg("06")
    msgs = [{"role": "user", "text": text, "at": s + 0.15,
             "hls": [("辦公大樓的管理室 還有使用辦公大樓的公司主管", a("S06", "給管理室和公司主管看")),
                     ("我們要在三個月內完成改善", a("S06", "三個月內完成")),
                     ("不可以因為這樣影響辦公效率 ，不可以影響員工滿意度", a("S06", "不能影響辦公效率")),
                     ("目前怎麼做還不知道 我希望你給我建議", a("S06", "至於怎麼做"))]},
            {"role": "file", "deck": "V2", "pages": 12, "at": ctx.voice_end("S06") + 0.15}]
    chat_scene(ctx, "S06", msgs, last, enter=None, exit_="zoom",
               context={"role": "ai", "text": dlg("05")})


def S07(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S07", enter="push", exit_="push", last=last)
    A = f.slide("V2-06", LEFT)
    B = f.slide("V2-07", RIGHT)
    t = a("S07", "時程也從一年")
    with f.screen():
        f.label("第 6 頁", (40, 104), ctx.ls("S07") + 0.3, cls="chip ink", size=28, hold=t - 0.6 - ctx.ls("S07") - 0.3)
        f.label("第 7 頁", (980, 104), ctx.ls("S07") + 0.4, cls="chip ink", size=28, hold=t - 0.6 - ctx.ls("S07") - 0.4)
    f.mark(a("S07", "施工安排"), A.r((0.03, 0.29, 0.67, 0.85)), color="blue", hold=t - 0.6 - a("S07", "施工安排"))
    f.mark(a("S07", "員工回饋"), B.r((0.03, 0.29, 0.67, 0.85)), color="blue", hold=t - 0.6 - a("S07", "員工回饋"))
    f.hide(A, t - 0.6); f.hide(B, t - 0.6, to="right")
    C = f.slide("V1-10", LEFT, at=t - 0.3, frm="left")
    D = f.slide("V2-08", RIGHT, at=t - 0.3, frm="right")
    with f.screen():
        f.label("V1 第 10 頁", (40, 104), t - 0.1, cls="chip ink", size=28)
        f.label("V2 第 8 頁", (980, 104), t - 0.1, cls="chip ink", size=28)
    f.mark(a("S07", "從一年"), C.r((0.02, 0.03, 0.47, 0.17)))
    f.mark(a("S07", "改成了三個月"), D.r((0.02, 0.03, 0.49, 0.17)), color="blue")
    with f.screen():
        f.label("1 年", (420, 720), a("S07", "從一年") + 0.2, cls="chip coral", size=44)
        f.label("3 個月", (1340, 720), a("S07", "改成了三個月") + 0.2, cls="chip blue", size=44)
        f.label("條件 → 直接變成頁面上的安排", (640, 820), a("S07", "我給的條件"), cls="chip lime", size=38)
    f.done()


def S08(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S08", enter="push", exit_=None, last=last)
    A = f.slide("V2-03", (330, 170, 1260, 709))
    t = a("S08", "工作紀錄")
    f.hide(A, t - 0.9, to="fade")
    f.slide("V2-03", LEFT, at=t - 0.8, frm="fade")
    f.slide("V2-11", RIGHT, at=t - 0.7, frm="right")
    with f.screen():
        f.label("這場會議，要聽眾核准什麼？", (560, 70), a("S08", "要聽眾核准什麼"), cls="chip coral", size=48)
        f.stamp("像一份工作紀錄", (640, 720), t, rot=-6, size=60)
    f.done()


# =================================================================== chapter 4 · round 2

def S09(ctx, last):
    a = ctx.at
    s = ctx.ls("S09")
    msgs = [{"role": "user", "text": dlg("09"), "at": s + 0.15,
             "hls": [("請針對我的受眾，做成直接面對這些受眾的報告。", a("S09", "直接對這兩類聽眾說話")),
                     ("你要問我 希望這些受眾核准或是具體支持什麼?", a("S09", "核准或支持什麼"))]}]
    chat_scene(ctx, "S09", msgs, last, enter=None, exit_=None, context={"role": "file", "deck": "V2", "pages": 12})


def S10(ctx, last):
    a = ctx.at
    s = ctx.ls("S10")
    msgs = [{"role": "user", "text": dlg("09"), "present": True},
            {"role": "ai", "text": dlg("10"), "at": s + 0.05,
             "hls": [("「管理室」", a("S10", "管理室要協調")), ("「進駐公司的主管」", a("S10", "主管可能要核准經費"))]}]
    notes = [("主管 → 核准經費", (1150, 560), a("S10", "主管可能要核准經費") + 0.3, "chip blue"),
             ("管理室 → 協調設備與施工", (1150, 640), a("S10", "管理室要協調") + 0.3, "chip ink")]
    chat_scene(ctx, "S10", msgs, last, enter=None, exit_=None, notes=notes)


def S11(ctx, last):
    a = ctx.at
    s = ctx.ls("S11")
    msgs = [{"role": "user", "text": dlg("11"), "at": s + 0.15,
             "hls": [("支持 這些節能減碳的短期經費支出", a("S11", "支持短期經費")),
                     ("公司與管理室 願意協作", a("S11", "一起推動")),
                     ("公司更符合ESG合規 且提升公司形象", a("S11", "ESG"))]},
            {"role": "file", "deck": "V3", "pages": 12, "at": ctx.voice_end("S11") + 0.15}]
    chat_scene(ctx, "S11", msgs, last, enter=None, exit_="zoom", context={"role": "ai", "text": dlg("10")})


def S12(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S12", enter="push", exit_="zoom", last=last)
    A = f.slide("V3-05", LEFT)
    B = f.slide("V3-06", RIGHT)
    t0 = ctx.ls("S12") + 0.4
    t_sw = a("S12", "我說長期") - 0.5
    f.mark(t0, A.r((0.02, 0.04, 0.82, 0.16)), color="blue", hold=t_sw - t0)
    f.mark(t0 + 0.3, B.r((0.02, 0.04, 0.62, 0.16)), color="blue", hold=t_sw - t0 - 0.3)
    t = a("S12", "我說長期")
    with f.screen():
        f.label("管理室：協調設備與場域", (60, 720), t0 + 0.3, cls="chip ink", size=32, hold=t - 0.5 - t0 - 0.3)
        f.label("主管：支持員工參與", (980, 720), t0 + 0.6, cls="chip ink", size=32, hold=t - 0.5 - t0 - 0.6)
    f.hide(A, t - 0.5); f.hide(B, t - 0.5, to="right")
    C = f.slide("V3-07", FULL, at=t - 0.3, frm="up")
    r = C.r((0.04, 0.29, 0.97, 0.82))
    f.cam(t + 0.2, C.r((0.02, 0.0, 0.98, 0.86)), cap=1.15)
    f.mark(a("S12", "保留了成本和回收估算"), r, color="blue")
    f.label("先估算，不先保證", (r[0] + r[2] - 420, r[1] - 70), a("S12", "效益需要資料支持"), cls="chip lime", size=34)
    f.done()


def S13(ctx, last):
    a = ctx.at
    open_scene(ctx, "S13", "zoom", None, last)
    s = ctx.ls("S13")
    rects = grid_rects(12, 4, x0=150, y0=36, w=1620, h=840, gap=26)
    ids = thumbs(ctx, "V3", rects, s + 0.1, stagger=0.035)
    t = a("S13", "幾乎每一頁都在說")
    asks = [1, 3, 4, 5, 6, 7, 8, 9, 10, 12]
    for k, p in enumerate(asks):
        x, y, w, h = rects[p - 1]
        stamp(ctx, "請支持", (x + w * 0.42, y + h * 0.30), t + k * 0.16, rot=-10 + (k % 3) * 6, size=38)
    t2 = a("S13", "理由、現況")
    ctx.tw(f"[id^='{ctx.cid}-st']", None, {"opacity": 0, "duration": 0.3}, t2 - 0.25)
    for i in ids:
        ctx.tw(f"#{i}", None, {"opacity": 0.25, "duration": 0.4}, t2 - 0.2)
    slots = []
    for k, (txt, ph) in enumerate((("理由？", "理由"), ("現況？", "現況"), ("目標？", "到底要完成什麼"))):
        did = ctx.uid("slot")
        slots.append(did)
        ctx.html.append(f'<div class="abs" id="{did}" data-layout-allow-occlusion="true" data-layout-allow-overlap="true" style="left:{260 + k * 480}px;top:350px;width:420px;height:200px;border:6px dashed var(--blue);'
                        f'border-radius:26px;background:rgba(255,255,255,.92);display:grid;place-items:center;font-weight:900;font-size:64px;color:var(--blue);opacity:0">{txt}</div>')
        ctx.tw(f"#{did}", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1, "duration": 0.45, "ease": "back.out(1.8)"}, a("S13", ph))
        ctx.fx("pop", a("S13", ph), -6)
    for did in slots:  # 「反而看不到」: the answers fade out of their slots
        ctx.tw(f"#{did}", None, {"opacity": 0.35, "scale": 0.96, "duration": 0.4, "ease": "power2.out"}, a("S13", "反而看不到"))
    stamp(ctx, "請支持", (750, 372), a("S13", "請求被放大"), rot=-8, size=120,  # the request blown up over the dimmed slots
          attrs=' data-layout-allow-occlusion="true"')
    chip(ctx, "下一輪：重排整份順序", (690, 640), a("S13", "下一輪"), cls="chip blue", size=40)
    close_scene(ctx)


# =================================================================== chapter 5 · round 3

def S14(ctx, last):
    a = ctx.at
    s = ctx.ls("S14")
    text = dlg("14")
    msgs = [{"role": "user", "text": text, "at": s + 0.15,
             "hls": [("我們的目標是什麼-> 為什麼我們要做這個 -> 我們的現況 -> 需要投入支持的部分 ->收尾", a("S14", "第一是順序")),
                     ("裡面有很多東西淪為口號 沒有實際的內容", a("S14", "第二是口號太多")),
                     ("請AI 把相關問題跟我問清楚", a("S14", "把問題問清楚"))]}]
    t = a("S14", "目標、理由、現況")
    words = ["目標", "理由", "現況", "投入與支持", "收尾"]
    notes, x = [], 300
    for k, w in enumerate(words):
        notes.append((w, (x, 690), t + k * 0.32, "chip blue" if k == 0 else "chip"))
        x += 90 + len(w) * 34
    chat_scene(ctx, "S14", msgs, last, enter=None, exit_=None, context={"role": "file", "deck": "V3", "pages": 12}, notes=notes)


def S15(ctx, last):
    a = ctx.at
    s = ctx.ls("S15")
    msgs = [{"role": "user", "text": dlg("14"), "present": True},
            {"role": "ai", "text": dlg("15"), "at": s + 0.05,
             "hls": [("公共區域的空調或照明、公司辦公區的設備用電", a("S15", "公共空調和公司的設備")),
                     ("還沒盤點也可以回答「不知道」", a("S15", "不知道的"))]}]
    notes = [(f"{n} {w}", (1590, 250 + k * 84), a("S15", w), "chip blue" if k == 0 else "chip")
             for k, (n, w) in enumerate((("①", "範圍"), ("②", "資料"), ("③", "經費"), ("④", "成果")))]
    chat_scene(ctx, "S15", msgs, last, enter=None, exit_=None, notes=notes)


def S16(ctx, last):
    a = ctx.at
    s = ctx.ls("S16")
    msgs = [{"role": "user", "text": dlg("16"), "at": s + 0.15,
             "hls": [("全部包含", a("S16", "全棟都納入")), ("都可以取得", a("S16", "資料都拿得到")),
                     ("先假設大樓管理費的5%", a("S16", "百分之五")),
                     ("我希望可以看到不同區域/公司 直接的電費改善以及其他能源帳單的下降", a("S16", "最後一項最重要"))]}]
    notes = [("最重要：分區・分公司比較", (1120, 690), a("S16", "每個區域、每家公司"), "chip blue")]
    chat_scene(ctx, "S16", msgs, last, enter=None, exit_=None, context={"role": "ai", "text": dlg("15")[:60] + "……"}, notes=notes)


def S17(ctx, last):
    a = ctx.at
    s = ctx.ls("S17")
    t = a("S17", "先更正")
    msgs = [{"role": "user", "text": dlg("16"), "present": True, "hls": [("HEVC", a("S17", "打成了 HEVC"), "coral")]},
            {"role": "user", "text": dlg("17"), "at": t - 0.2,
             "hls": [("HEVC 確實是HVAC", t + 0.7), ("真正BA該看的東西", a("S17", "監測系統該看什麼"))]}]
    notes = [("HVAC＝空調系統", (1180, 640), t + 0.5, "chip blue"),
             ("BA＝樓宇自動化", (1180, 720), a("S17", "監測系統該看什麼") + 0.3, "chip blue")]
    chat_scene(ctx, "S17", msgs, last, enter=None, exit_="push", notes=notes)


def S18(ctx, last):
    a = ctx.at
    open_scene(ctx, "S18", "push", None, last)
    s = ctx.ls("S18")
    kt(ctx, '查核後，做法變成<span class="ac">能到現場檢查</span>', (150, 60), 60, s + 0.15)
    rows = [("裝監測設備後要看什麼？", "分區用電、功率與時間，對照空調運轉、設定值和空間使用。"),
            ("可以先查哪些浪費？", "運轉時程、未恢復的臨時設定、感測或設備異常、非辦公時段負載。"),
            ("找到異常後能否直接調整？", "先確認使用需求、設備介面與操作權限，再決定措施。"),
            ("怎麼知道調整有效？", "保留前後設定、用電與使用回饋，檢查比較條件。")]
    tid = ctx.uid("tbl")
    body = '<div class="row head"><div>要釐清的問題</div><div>納入提案的內容</div></div>'
    for k, (q, c) in enumerate(rows):
        c_html = esc(c)
        if k == 1:
            c_html = c_html.replace("運轉時程", f'<span class="hl" id="{tid}h1">運轉時程</span>').replace(
                "未恢復的臨時設定", f'<span class="hl" id="{tid}h2">未恢復的臨時設定</span>')
        body += f'<div class="row" id="{tid}r{k}" style="opacity:0"><div class="q">{esc(q)}</div><div>{c_html}</div></div>'
    ctx.html.append(f'<div class="tbl" id="{tid}" style="left:150px;top:170px;width:1620px">{body}</div>')
    times = [s + 0.5, a("S18", "太早開") - 0.3, a("S18", "臨時設定"), a("S18", "官方資料只給方向")]
    for k, tt in enumerate(times):
        ctx.tw(f"#{tid}r{k}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "expo.out"}, tt)
        ctx.fx("tick", tt, -10)
    for h, ph in (("h1", "太早開"), ("h2", "臨時設定")):
        ctx.tw(f"#{tid}{h}", {"backgroundSize": "0% 88%"}, {"backgroundSize": "100% 88%", "duration": 0.45}, a("S18", ph) + 0.2)
        ctx.fx("marker", a("S18", ph) + 0.2, -12)
    chip(ctx, "官方資料＝方向；本棟能省多少＝靠量測", (420, 800), a("S18", "這棟大樓能省多少"), cls="chip ink", size=36)
    ctx.html.append('<div class="note" style="left:150px;top:740px">內容後續收進 Slides_V4 第 8、10、11 頁</div>')
    close_scene(ctx)


# =================================================================== chapter 6 · round 4

def S19(ctx, last):
    a = ctx.at
    open_scene(ctx, "S19", None, None, last)
    s = ctx.ls("S19")
    qs = [("使用者已確認資料可取得，", "AI 尚未收到實際數據"), ("目前只定義欄位，不填入假數據；", "每區或公司各留一筆完整紀錄")]
    ids = []
    for k, (p1, p2) in enumerate(qs):
        cid = ctx.uid("qt")
        ctx.html.append(f'<div class="abs" id="{cid}" style="left:260px;top:{230 + k * 260}px;width:1400px;padding:40px 54px;border-radius:26px;background:#fff;'
                        f'box-shadow:0 14px 36px rgba(11,27,43,.12);font-size:46px;font-weight:700;line-height:1.45;opacity:0">'
                        f'「{esc(p1)}<span class="hl coral" id="{cid}h">{esc(p2)}</span>」</div>')
        ids.append(cid)
    kt(ctx, "再看文字", (260, 96), 56, s + 0.15)
    t = a("S19", "AI 尚未收到實際數據")
    for k, (cid, tc, th) in enumerate(((ids[0], a("S19", "這種句子") - 0.3, t), (ids[1], t + 0.9, t + 1.4))):
        ctx.tw(f"#{cid}", {"opacity": 0, "y": 50}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, tc)
        ctx.fx("pop", tc, -8)
        ctx.tw(f"#{cid}h", {"backgroundSize": "0% 88%"}, {"backgroundSize": "100% 88%", "duration": 0.5}, th)
        ctx.fx("marker", th, -10)
    stamp(ctx, "製作狀態", (1330, 150), a("S19", "製作狀態"), rot=-8, size=60)
    chip(ctx, "不是報告內容", (1360, 690), a("S19", "不是給主管看的內容"), cls="chip coral", size=40)
    close_scene(ctx)


def S20(ctx, last):
    a = ctx.at
    s = ctx.ls("S20")
    msgs = [{"role": "user", "text": dlg("20"), "at": s + 0.15,
             "hls": [("不該出現的AI製作過程", a("S20", "把製作過程拿掉")), ("自言自語", a("S20", "報告者面向聽眾"))]}]
    chat_scene(ctx, "S20", msgs, last, enter="push", exit_="push", context={"role": "file", "deck": "V3", "pages": 12})


def S21(ctx, last):
    a = ctx.at
    open_scene(ctx, "S21", "push", "push", last)
    s = ctx.ls("S21")
    rows = [("使用者已確認資料可取得，AI 尚未收到實際數據", "已確認電費單、使用時段與人流資料可取得；待彙整核對"),
            ("目前只定義欄位，不填入假數據；每區或公司各留一筆完整紀錄", "各區域與公司採用同一套紀錄欄位，量測後填入實際數據")]
    kt(ctx, '修訂前　→　<span class="ac">修訂後</span>', (150, 110), 60, s + 0.1)
    for k, (old, new) in enumerate(rows):
        y = 280 + k * 300
        oid, nid, lid = ctx.uid("old"), ctx.uid("new"), ctx.uid("ln")
        ctx.html.append(f'<div class="abs" id="{oid}" style="left:150px;top:{y}px;width:760px;font-size:38px;font-weight:500;line-height:1.5;color:var(--ink2)">{esc(old)}</div>'
                        f'<div class="abs" id="{lid}" style="left:150px;top:{y + 52}px;width:760px;height:6px;background:var(--coral);transform-origin:0 50%"></div>'
                        f'<div class="abs" id="{nid}" style="left:1000px;top:{y - 14}px;width:780px;padding:26px 34px;border-radius:22px;background:#fff;'
                        f'box-shadow:0 14px 34px rgba(11,27,43,.12);font-size:40px;font-weight:700;line-height:1.5;opacity:0">{esc(new)}</div>')
        ctx.tw(f"#{lid}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.45, "ease": "power2.out"}, s + 0.5 + k * 0.4)
        ctx.tw(f"#{oid}", None, {"opacity": 0.45, "duration": 0.3}, s + 0.6 + k * 0.4)
        tn = a("S21", "資料可取得") if k == 0 else a("S21", "聽眾馬上知道")
        ctx.tw(f"#{nid}", {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0, "duration": 0.55, "ease": "expo.out"}, tn)
        ctx.fx("pop", tn, -6)
    close_scene(ctx)


def S22(ctx, last):
    a = ctx.at
    s = ctx.ls("S22")
    text = dlg("22")
    msgs = [{"role": "user", "text": text, "at": s + 0.15,
             "hls": [('有明確標題 "明星大樓 節能環保計畫"', a("S22", "指定計畫名稱")),
                     ("去除所有不必要的副標題 以及喃喃自語 還有Version版本 標註 / Comment", a("S22", "拿掉多餘的副標題")),
                     ("套用說人話", a("S22", "說人話")),
                     ("subagent 才負責依照大綱產出", a("S22", "交給子代理"))]},
            {"role": "file", "deck": "V4", "pages": 16, "at": ctx.voice_end("S22") + 0.15}]
    tn = a("S22", "說人話")
    notes = [("＊說人話、子代理為自訂技能，請依公司 Copilot 實際開放的功能操作", (300, 600), tn + 0.3, "chip ghost"),
             ("＊說人話 Skill：github.com/Raymondhou0917/speak-human-tw", (300, 656), tn + 0.8, "chip ghost", 26),
             ("　這邊細節不多說，請大家可以自行研究", (300, 704), tn + 1.0, "chip ghost", 26)]
    chat_scene(ctx, "S22", msgs, last, enter="push", exit_="zoom", notes=notes)
