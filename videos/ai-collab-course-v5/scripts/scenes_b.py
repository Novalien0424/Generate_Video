"""Storyboard, second half (V4 results → closing) and the section → builder table."""
from film_lib import Focus, chat_scene, close_scene, esc, grid_rects, label, mark, open_scene, thumbs, FULL_RECT
from scenes import (FULL, LEFT, RIGHT, R, S01, S01B, S01C, S02, S03, S03B, S03C, S04, S05, S06, S07, S08, S09, S10,
                    S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, bar, chip, dlg, kt, make_flip, stamp)


def S23(ctx, last):
    a = ctx.at
    open_scene(ctx, "S23", "push", "push", last)
    s = ctx.ls("S23")
    old = kt(ctx, "三個月建議里程碑與交付物", (150, 120), 76, s + 0.1, extra="color:var(--ink2)")
    lid = ctx.uid("ln")
    ctx.html.append(f'<div class="abs" id="{lid}" style="left:150px;top:170px;width:930px;height:8px;background:var(--coral);transform-origin:0 50%"></div>')
    ctx.tw(f"#{lid}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.4, "ease": "power2.out"}, a("S23", "改成") - 0.1)
    ctx.tw(f"#{old}", None, {"opacity": 0.4, "duration": 0.3}, a("S23", "改成"))
    kt(ctx, '<span class="ac">三個月工作安排</span>', (150, 250), 120, a("S23", "「三個月工作安排」"), frm={"opacity": 0, "x": -80})
    ctx.fx("hit", a("S23", "「三個月工作安排」"), -4)
    pairs = [("量測、調整與驗證的工作架構", "裝好監測設備，還要有人跟進調整"),
             ("BA 量測點與控制能力", "能源監測要看哪些資料"),
             ("驗收同時檢查資料、改善與辦公使用", "節能驗收也要看辦公效率與滿意度")]
    t = a("S23", "好懂多了")
    for k, (o, n) in enumerate(pairs):
        rid = ctx.uid("pr")
        ctx.html.append(f'<div class="abs" id="{rid}" style="left:150px;top:{470 + k * 92}px;font-size:34px;font-weight:500;color:var(--ink2);opacity:0;white-space:nowrap">'
                        f'<span style="text-decoration:line-through;text-decoration-color:var(--coral)">{esc(o)}</span>'
                        f'<span style="color:var(--blue);font-weight:900;margin:0 22px">→</span><b style="color:var(--ink)">{esc(n)}</b></div>')
        ctx.tw(f"#{rid}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "expo.out"}, t + k * 0.25)
    pid = ctx.uid("pv")
    ctx.html.append(f'<div class="thumb" id="{pid}" style="left:1300px;top:120px;width:470px;height:264px;opacity:0"><img src="{ctx.use("V4-13")}" alt=""></div>')
    ctx.tw(f"#{pid}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, a("S23", "「三個月工作安排」") + 0.2)
    chip(ctx, "標題變短，內容不能少", (1180, 790), a("S23", "內容不能跟著被刪"), cls="chip coral", size=36)
    close_scene(ctx)


SECTIONS_V4 = [("目標", 1, 2, "var(--blue)"), ("理由", 3, 4, "var(--cyan)"), ("現況", 5, 6, "var(--mint)"),
               ("投入與支持", 7, 15, "var(--lime)"), ("收尾", 16, 16, "var(--deep)")]


def v4_grid(ctx, t_in):
    rects = grid_rects(16, 4, x0=420, y0=40, w=1380, h=840, gap=24)
    bands = {}
    for name, a_, b_, col in SECTIONS_V4:
        for p in range(a_, b_ + 1):
            x, y, w, h = rects[p - 1]
            bid = ctx.uid("bd")
            ctx.html.append(f'<div class="band" id="{bid}" style="left:{x-9}px;top:{y-9}px;width:{w+18}px;height:{h+18}px;background:{col};opacity:0"></div>')
            bands.setdefault(name, []).append(bid)
    ids = thumbs(ctx, "V4", rects, t_in, stagger=0.025)
    return rects, bands, ids


def S24(ctx, last):
    a = ctx.at
    open_scene(ctx, "S24", "push", "push", last)
    s = ctx.ls("S24")
    rects, bands, ids = v4_grid(ctx, s + 0.05)
    times = {"目標": a("S24", "先講目標"), "理由": a("S24", "理由"), "現況": a("S24", "現況"),
             "投入與支持": a("S24", "中間展開工作"), "收尾": a("S24", "最後才集中請核准")}
    for k, (name, a_, b_, col) in enumerate(SECTIONS_V4):
        for bid in bands[name]:
            ctx.tw(f"#{bid}", {"opacity": 0}, {"opacity": 1, "duration": 0.35}, times[name])
        lid = ctx.uid("lg")
        ctx.html.append(f'<div class="chip" id="{lid}" style="left:110px;top:{150 + k * 120}px;font-size:36px;opacity:0">'
                        f'<i style="display:inline-block;width:26px;height:26px;border-radius:7px;background:{col}"></i>{name}'
                        f'<span style="color:var(--mute);font-size:26px">p{a_}{"–" + str(b_) if b_ != a_ else ""}</span></div>')
        ctx.tw(f"#{lid}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.4, "ease": "expo.out"}, times[name])
        ctx.fx("tick", times[name], -8)
    close_scene(ctx)


def S25(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S25", enter="push", exit_=None, last=last)
    A = f.slide("V4-10", FULL)
    cols = [((0.02, 0.21, 0.35, 0.72), "要查的問題"), ((0.30, 0.21, 0.67, 0.72), "確認後的做法"), ((0.63, 0.21, 0.97, 0.72), "怎麼看效果")]
    f.cam(a("S25", "要查的問題") - 0.4, A.r((0.02, 0.20, 0.97, 0.74)), cap=1.25)
    for fr, ph in cols:
        f.mark(a("S25", ph), A.r(fr), color="blue")
    t = a("S25", "第十五頁")
    B = f.slide("V4-15", FULL, at=t - 0.3, frm="fade")
    f.cam(t - 0.3, B.r((0.02, 0.02, 0.98, 0.92)), cap=1.0)
    # keep the table header in frame; then the last row: the problem cell, then the response cell
    f.cam(a("S25", "作業受到影響") - 0.3, B.r((0.02, 0.02, 0.98, 0.95)), cap=1.1)  # whole page, title included
    f.mark(a("S25", "作業受到影響"), B.r((0.05, 0.64, 0.42, 0.82)), color="blue")
    f.mark(a("S25", "就暫停"), B.r((0.43, 0.64, 0.95, 0.82)), color="blue")
    with f.screen():
        f.label("不影響效率與滿意度 ✓", (560, 760), a("S25", "終於有了具體做法"), cls="chip lime", size=48)
    f.done()


# =================================================================== chapter 7 · round 5

def S26(ctx, last):
    a = ctx.at
    open_scene(ctx, "S26", None, "push", last)
    s = ctx.ls("S26")
    rects, bands, ids = v4_grid(ctx, s + 0.05)
    t = a("S26", "封面之後直接講目標")
    for p in (1, 2):
        mark(ctx, rects[p - 1], t + (p - 1) * 0.35, color="blue" if p == 1 else "")
    x, y, w, h = rects[1]
    label(ctx, "直接講目標", (x + w - 200, y - 50), t + 0.5, cls="chip coral", size=30)
    label(ctx, "為什麼要做？", (110, 420), a("S26", "為什麼要做"), cls="chip coral", size=44)
    close_scene(ctx)


def S27(ctx, last):
    a = ctx.at
    s = ctx.ls("S27")
    msgs = [{"role": "user", "text": dlg("27"), "at": s + 0.15,
             "hls": [("首頁之後需要補充一張 為什麼要做這件事", a("S27", "理由提前")),
                     ("請先做思考 將每一張的內容前後張相關聯的思考是否可以合併", a("S27", "能合併的頁面合併")),
                     ("理由->目標->怎麼做->怎麼觀測 ->長期安排以及收尾", a("S27", "三個月以後怎麼辦"))]}]
    chat_scene(ctx, "S27", msgs, last, enter="push", exit_=None, context={"role": "file", "deck": "V4", "pages": 16})
    # reorder board laid over the chat, after the prompt has had its reading time
    t = a("S27", "你看，這推翻了")
    t_in = a("S27", "三個月以後怎麼辦") + 0.6
    bid = ctx.uid("board")
    old = ["目標", "理由", "現況", "投入與支持", "收尾"]
    new = ["理由", "目標", "怎麼做", "怎麼觀測", "長期安排與收尾"]

    def row(items, y, cls):
        out, x = [], 70
        for k, w in enumerate(items):
            out.append(f'<div class="chip {cls if k < 2 else ""}" style="left:{x}px;top:{y}px;font-size:36px">{w}</div>')
            x += 100 + len(w) * 38
        return "".join(out)
    ctx.html.insert(len(ctx.html) - 1,
                    f'<div class="abs" id="{bid}" style="left:200px;top:290px;width:1520px;height:420px;border-radius:30px;background:#fff;'
                    f'box-shadow:0 24px 60px rgba(11,27,43,.2);opacity:0"><div class="abs" style="left:70px;top:40px;font-weight:900;font-size:34px;color:var(--mute)">原本的順序</div>'
                    f'{row(old, 95, "ghost")}<div class="abs" style="left:70px;top:210px;font-weight:900;font-size:34px;color:var(--blue)">看完整份後</div>'
                    f'{row(new, 265, "blue")}</div>'
                    f'<div class="stamp" id="{bid}s" style="left:1250px;top:330px;font-size:54px;opacity:0">推翻自己</div>')
    ctx.tw(f"#{bid}", {"opacity": 0, "y": 60, "scale": 0.96}, {"opacity": 1, "y": 0, "scale": 1, "duration": 0.55, "ease": "expo.out"}, t_in)
    ctx.tw(f"#{ctx.cid}-S27-scroll", None, {"opacity": 0.12, "duration": 0.4}, t_in)
    ctx.fx("whoosh", t_in, -8)
    ctx.tw(f"#{bid}s", {"opacity": 0, "scale": 2.2, "rotation": 2}, {"opacity": 1, "scale": 1, "rotation": -8, "duration": 0.32, "ease": "power4.in"}, t + 0.3)
    ctx.fx("stamp", t + 0.6, -3)


def S28(ctx, last):
    a = ctx.at
    s = ctx.ls("S28")
    msgs = [{"role": "user", "text": dlg("28"), "at": s + 0.1, "mode": "type", "hls": [("做的儘量精美", a("S28", "做得精美一點"))]},
            {"role": "file", "deck": "V5", "pages": 12, "at": ctx.voice_end("S28") + 0.1}]
    chat_scene(ctx, "S28", msgs, last, enter=None, exit_="zoom", context={"role": "file", "deck": "V4", "pages": 16})


def S29(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S29", enter="push", exit_=None, last=last)
    A = f.slide("V5-02", LEFT)
    B = f.slide("V5-03", RIGHT)
    t = a("S29", "第十一頁")
    with f.screen():
        f.label("① 為什麼", (40, 104), ctx.ls("S29") + 0.4, cls="chip coral", size=32, hold=t - 0.5 - ctx.ls("S29") - 0.4)
        f.label("② 三個月目標", (980, 104), ctx.ls("S29") + 0.7, cls="chip blue", size=32, hold=t - 0.5 - ctx.ls("S29") - 0.7)
    f.hide(A, t - 0.5); f.hide(B, t - 0.5, to="right")
    C = f.slide("V5-11", FULL, at=t - 0.3, frm="up")
    t2 = a("S29", "視覺換成深綠和暖白")
    f.mark(a("S29", "長期追蹤"), C.r((0.03, 0.38, 0.98, 0.92)), color="blue", hold=t2 - 0.4 - a("S29", "長期追蹤"))
    f.hide(C, t2 - 0.4, to="fade")
    f.slide("V5-08", (110, 120, 1180, 664), at=t2 - 0.2, frm="pop")
    with f.screen():
        for k, (col, nm) in enumerate((("#173f35", "深綠"), ("#f5f1e8", "暖白"))):
            sw = ctx.uid("sw")
            ctx.html.append(f'<div class="abs" id="{sw}" style="left:{1350 + k * 200}px;top:150px;width:150px;height:150px;border-radius:50%;background:{col};'
                            f'box-shadow:0 10px 30px rgba(11,27,43,.18);opacity:0"></div>'
                            f'<div class="abs" id="{sw}t" style="left:{1350 + k * 200}px;top:315px;width:150px;text-align:center;font-weight:900;font-size:34px;opacity:0">{nm}</div>')
            ctx.tw(f"#{sw}", {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1, "duration": 0.45, "ease": "back.out(2)"}, t2 + k * 0.15)
            ctx.tw(f"#{sw}t", {"opacity": 0}, {"opacity": 1, "duration": 0.3}, t2 + 0.2 + k * 0.15)
        for k, (txt, ph) in enumerate((("目標一眼看懂？", "目標一眼"), ("時程好讀？", "時程好不好讀"), ("重要條件沒被擠掉？", "重要條件"))):
            f.label(txt, (1340, 430 + k * 100), a("S29", ph), cls="chip blue" if k == 0 else "chip", size=36)
    f.done()


# =================================================================== chapter 8 · round 6

def S31(ctx, last):
    a = ctx.at
    s = ctx.ls("S31")
    msgs = [{"role": "user", "text": dlg("31"), "at": s + 0.15,
             "hls": [("@Delta Visual Explainer", a("S31", "Delta Visual Explainer")),
                     ("內容保持這個內容", a("S31", "「內容保持這個內容"))]},
            {"role": "file", "deck": "V6", "pages": 12, "at": ctx.voice_end("S31") + 0.15}]
    notes = [("最重要的一句", (1240, 660), a("S31", "最重要的是這句"), "chip blue")]
    chat_scene(ctx, "S31", msgs, last, enter=None, exit_="zoom", context={"role": "file", "deck": "V5", "pages": 12}, notes=notes)


def S32(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S32", enter="push", exit_="push", last=last)
    s = ctx.ls("S32")
    f.slide("V5-01", LEFT, at=s, frm="left")
    f.slide("V6-01", RIGHT, at=s + 0.25, frm="right")
    with f.screen():
        f.label("V5 封面", (40, 104), s + 0.3, cls="chip ink", size=32)
        f.label("V6 封面・Delta 範本", (980, 104), s + 0.5, cls="chip blue", size=32)
        f.label("12 頁・順序不變", (760, 760), a("S32", "頁數和順序"), cls="chip lime", size=40)
    f.done()


def S33(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S33", enter="push", exit_=None, last=last)
    s = ctx.ls("S33")
    A = f.slide("V6-02", FULL)
    r = A.r((0.47, 0.20, 0.97, 0.90))
    f.cam(s + 0.2, r, cap=1.5)
    t = a("S33", "預算、時程和驗收")
    f.label("帶入情境", (r[0] + 20, r[1] - 60), s + 0.6, cls="chip blue", size=30, hold=t - 0.6 - s - 0.6)
    f.cam(t - 0.5, FULL_RECT, cap=1.0)
    f.hide(A, t - 0.5, to="fade")
    B = f.slide("V6-06", FULL, at=t - 0.4, frm="fade")
    t2b = a("S33", "能精確閱讀")
    f.hide(B, t2b - 0.3, to="fade")
    f.slide("V6-10", FULL, at=t2b - 0.2, frm="fade")
    with f.screen():
        # top-right of the page, where these slides are empty (the titles sit top-left)
        f.label("預算", (1290, 60), t - 0.1, cls="chip ink", size=34, hold=t2b - 0.3 - t + 0.1)
        f.label("驗收：要能精確閱讀", (1290, 60), t2b, cls="chip ink", size=34)
    t2 = a("S33", "情境示意")
    E = f.slide("V6-07", FULL, at=t2 - 0.6, frm="fade")
    r2 = E.r((0.60, 0.20, 0.97, 0.82))
    f.cam(t2 - 0.6, r2, cap=1.6)
    f.mark(t2 + 0.2, E.r((0.84, 0.735, 0.92, 0.775)))
    f.label("不是現場照片", (r2[0] + 10, r2[1] - 64), t2 + 0.5, cls="chip coral", size=30)
    f.done()


def S30(ctx, last):
    """How the Delta Visual Explainer skill is made: template -> Copilot writes the skill -> add it -> @ it."""
    a = ctx.at
    open_scene(ctx, "S30", None, "push", last)  # the round card lifts away to uncover it
    s = ctx.ls("S30")
    kt(ctx, '小補充：<span class="ac">Delta Visual Explainer</span> 怎麼來的？', (120, 80), 60, s + 0.15)
    x0, top, w, h, gap = 120, 230, 540, 500, 30
    body = "margin-top:24px;font-size:28px;font-weight:700;color:var(--ink);line-height:1.4"
    cards = []
    for k, (n, title) in enumerate((("01", "交給 Copilot"), ("02", "新增技能"), ("03", "@ 叫出來"))):
        cid = ctx.uid("sk")
        cards.append(cid)
        if k == 0:
            inner = (f'<div id="{cid}a" style="{body};display:flex;align-items:center;gap:14px"><span class="ppt">P</span>台達投影片範本.pptx</div>'
                     f'<div id="{cid}b" style="margin-top:18px;display:inline-block;padding:12px 20px;border-radius:16px;background:#eef3f8;'
                     f'font-size:30px;font-weight:500;opacity:0">「請整理成一個技能」</div>'
                     f'<div id="{cid}c" style="{body};color:var(--blue);opacity:0">→ <span style="background:var(--ink);color:#fff;'
                     f'padding:6px 16px;border-radius:12px">SKILL.md</span></div>')
        elif k == 1:
            steps = "".join(f'<div id="{cid}s{j}" style="margin-top:12px;font-size:30px;font-weight:700;color:var(--ink);opacity:0">'
                            f'{"" if j == 0 else "→ "}<span style="padding:4px 14px;border:2px solid var(--blue);border-radius:12px">{esc(t)}</span></div>'
                            for j, t in enumerate(("＋", "選擇技能", "管理技能", "新增技能")))
            inner = (f'<div style="margin-top:18px">{steps}</div>'
                     f'<div id="{cid}o" style="margin-top:18px;font-size:24px;font-weight:500;color:var(--ink2);opacity:0">上傳後存進 OneDrive「技能」資料夾</div>')
        else:
            inner = (f'<div id="{cid}f" style="margin-top:34px;border:2px solid #cfd8e3;border-radius:18px;padding:18px 22px;background:#fff;'
                     f'font-size:32px;font-weight:700;color:var(--blue);white-space:nowrap;clip-path:inset(0 100% 0 0)">@Delta Visual Explainer</div>'
                     f'<div style="margin-top:16px;font-size:24px;font-weight:500;color:var(--ink2)">對話裡輸入 @，或從「選擇技能」點選</div>')
        ctx.html.append(f'<div class="qcard" id="{cid}" style="left:{x0 + k * (w + gap)}px;top:{top}px;width:{w}px;height:{h}px;opacity:0">'
                        f'<div class="n">{n}</div><div class="t" style="font-size:46px">{esc(title)}</div>{inner}</div>')
    pop = {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}
    c1, c2, c3 = cards
    t1 = a("S30", "投影片範本交給")
    ctx.tw(f"#{c1}", *pop, t1)
    ctx.fx("pop", t1, -6)
    ctx.tw(f"#{c1}b", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0, "duration": 0.4, "ease": "expo.out"}, a("S30", "請它把配色"))
    ctx.tw(f"#{c1}c", {"opacity": 0, "x": -20}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "back.out(1.8)"}, a("S30", "整理成一份技能檔"))
    ctx.fx("hit", a("S30", "整理成一份技能檔"), -6)
    t2 = a("S30", "按加號") - 0.5
    ctx.tw(f"#{c2}", *pop, t2)
    ctx.fx("pop", t2, -6)
    for j, ph in enumerate(("按加號", "選擇技能", "管理技能", "裡新增")):
        tj = a("S30", ph)
        ctx.tw(f"#{c2}s{j}", {"opacity": 0, "x": -24}, {"opacity": 1, "x": 0, "duration": 0.35, "ease": "expo.out"}, tj)
        ctx.fx("tick", tj, -10)
    ctx.tw(f"#{c2}o", {"opacity": 0}, {"opacity": 1, "duration": 0.4}, a("S30", "傳上去"))
    t3 = a("S30", "之後在對話裡")
    ctx.tw(f"#{c3}", *pop, t3)
    ctx.fx("pop", t3, -6)
    tm = a("S30", "小老鼠")
    ctx.tw(f"#{c3}f", {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)", "duration": 1.1, "ease": "none"}, tm)
    ctx.fx("key", tm, -10)
    tc = a("S30", "就能叫它出來")
    ctx.tw(f"#{c3}", None, {"y": -24, "boxShadow": "0 0 0 8px #0087dc, 0 30px 60px rgba(11,27,43,.22)", "duration": 0.45, "ease": "back.out(1.8)"}, tc)
    ctx.fx("ding", tc, -8)
    chip(ctx, "＊技能存在自己的 OneDrive「技能」資料夾，僅供個人使用；能否使用依公司 Copilot 授權與設定而定",
         (120, 772), a("S30", "傳上去"), cls="chip ghost", size=26, sfx=None)
    close_scene(ctx)


# =================================================================== chapter 9 · round 7

def S34(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S34", enter=None, exit_="push", last=last)
    A = f.slide("V6-03", FULL)
    t = a("S34", "第三頁把目標")
    f.cam(t - 0.3, A.r((0.0, 0.0, 1.0, 0.47)), cap=1.35)
    t2 = a("S34", "第五版就有了")
    f.mark(a("S34", "場域範圍"), A.r((0.02, 0.19, 0.70, 0.31)), hold=t2 - 0.6 - a("S34", "場域範圍"))
    lx, ly = A.r((0.40, 0.32, 0.70, 0.40))[:2]
    t_l = a("S34", "場域範圍") + 0.3
    f.label("範圍混進目標頁", (lx, ly), t_l, cls="chip coral", size=30, hold=t2 - 0.6 - t_l)  # gone before the side-by-side
    f.cam(t2 - 0.5, FULL_RECT, cap=1.0)
    f.hide(A, t2 - 0.5, to="fade")
    B = f.slide("V5-03", LEFT, at=t2 - 0.3, frm="left")
    C = f.slide("V6-03", RIGHT, at=t2 - 0.2, frm="right")
    f.mark(t2 + 0.3, B.r((0.02, 0.20, 0.42, 0.33)))
    f.mark(t2 + 0.6, C.r((0.02, 0.19, 0.70, 0.31)))
    with f.screen():
        f.label("V5 第 3 頁", (40, 104), t2, cls="chip ink", size=28)
        f.label("V6 第 3 頁", (980, 104), t2 + 0.1, cls="chip ink", size=28)
        f.stamp("問題還在", (780, 730), a("S34", "第三頁的問題還在"), rot=-6, size=64)
    f.done()


def S35(ctx, last):
    a = ctx.at
    s = ctx.ls("S35")
    t2 = a("S35", "檔名也要更新")
    msgs = [{"role": "user", "text": dlg("35", 0), "at": s + 0.15,
             "hls": [("加入Agenda 頁面", a("S35", "補上 Agenda")), ("真的是 headline", a("S35", "headline")),
                     ("每一頁 精確的有 為什麼->怎麼做", a("S35", "原因要接得上做法")),
                     ("subagent 只負責產出Slides", a("S35", "交給子代理產出")),
                     ("@Delta Visual Explainer", a("S35", "最後套上範本"))]},
            {"role": "user", "text": dlg("35", 1), "at": t2 - 0.6, "hls": [("更新檔案的檔案名字", t2 + 0.2)]},
            {"role": "file", "deck": "V7", "pages": 13, "at": ctx.voice_end("S35") + 0.2}]
    chat_scene(ctx, "S35", msgs, last, enter="push", exit_="zoom", context={"role": "file", "deck": "V6", "pages": 12})


def S36(ctx, last):
    a = ctx.at
    open_scene(ctx, "S36", "push", "push", last)
    s = ctx.ls("S36")
    old = kt(ctx, "為電價調整做好準備", (150, 110), 84, s + 0.1, extra="color:var(--ink2)")
    lid = ctx.uid("ln")
    ctx.html.append(f'<div class="abs" id="{lid}" style="left:150px;top:166px;width:760px;height:8px;background:var(--coral);transform-origin:0 50%"></div>')
    ctx.tw(f"#{lid}", {"scaleX": 0}, {"scaleX": 1, "duration": 0.4}, a("S36", "改成") - 0.1)
    ctx.tw(f"#{old}", None, {"opacity": 0.4, "duration": 0.3}, a("S36", "改成"))
    kt(ctx, '<span class="ac">節能計畫緣起</span>', (1010, 100), 120, a("S36", "「節能計畫緣起"), frm={"opacity": 0, "x": -60})
    ctx.fx("hit", a("S36", "「節能計畫緣起"), -4)
    for k, (key, x, lab) in enumerate((("V6-02", 150, "V6 第 2 頁"), ("V7-03", 1010, "V7 第 3 頁"))):
        tid = ctx.uid("t")
        ctx.html.append(f'<div class="thumb" id="{tid}" style="left:{x}px;top:330px;width:760px;height:428px;opacity:0"><img src="{ctx.use(key)}" alt=""></div>')
        ctx.tw(f"#{tid}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, s + 0.3 + k * 0.6)
        label(ctx, lab, (x, 780), s + 0.5 + k * 0.6, cls="chip ink", size=28, sfx=None)
    chip(ctx, "一眼認得出主題", (1300, 790), a("S36", "主題一眼就認得出來"), cls="chip lime", size=36)
    close_scene(ctx)


def S37(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S37", enter="push", exit_="push", last=last)
    A = f.slide("V7-04", FULL)
    f.cam(ctx.ls("S37") + 0.2, A.r((0.0, 0.26, 1.0, 0.74)), cap=1.3)
    for fr, ph in (((0.02, 0.29, 0.33, 0.70), "掌握現況"), ((0.33, 0.29, 0.64, 0.70), "改善行動"), ((0.64, 0.29, 0.97, 0.70), "衡量結果")):
        f.mark(a("S37", ph), A.r(fr), color="blue")
    t = a("S37", "場域範圍移到第五頁")
    B = f.slide("V7-05", FULL, at=t - 0.3, frm="fade")
    f.cam(t - 0.3, B.r((0.0, 0.14, 1.0, 0.62)), cap=1.25)
    f.mark(t + 0.6, B.r((0.02, 0.24, 0.66, 0.35)), color="blue")
    lx, ly = B.r((0.42, 0.355, 0.9, 0.4))[:2]
    f.label("範圍放在現況頁", (lx, ly), t + 0.9, cls="chip blue", size=28)
    f.done()


def S38(ctx, last):
    a = ctx.at
    f = Focus(ctx, "S38", enter="push", exit_=None, last=last)
    A = f.slide("V7-10", FULL)
    r = A.r((0.02, 0.17, 0.62, 0.27))
    f.cam(a("S38", "帳單受用量和費率影響") - 0.5, r, cap=1.6)
    f.mark(a("S38", "帳單受用量和費率影響"), r, kind="underline", color="blue")
    t = a("S38", "再分三層比較")
    f.cam(t - 0.3, A.r((0.02, 0.0, 0.96, 0.80)), cap=1.2)
    for k, fr in enumerate(((0.03, 0.34, 0.95, 0.50), (0.03, 0.50, 0.95, 0.64), (0.03, 0.64, 0.95, 0.78))):
        f.mark(t + 0.3 + k * 0.45, A.r(fr), color="blue")
    with f.screen():
        f.label("內容接得起來，就夠了", (620, 780), a("S38", "內容接得起來"), cls="chip lime", size=44)
    f.done()


# =================================================================== chapter 10 · closing

def S40(ctx, last):
    a = ctx.at
    open_scene(ctx, "S40", "fade", "push", last)
    s = ctx.ls("S40")
    kt(ctx, "拿最早的條件來核對", (150, 70), 72, s + 0.1)
    bar(ctx, (152, 172), 480, s + 0.3)
    left = [("三個月目標還在", "三個月目標還在", "第 4 頁"), ("效率與滿意度：有做法，也有驗收", "效率和滿意度", "第 11 頁"),
            ("雙方都知道要支持什麼", "雙方都知道", "第 8・13 頁")]
    right = [("管理費 5% 怎麼算", "管理費百分之五怎麼算", "第 7 頁"), ("現場報價", "現場報價", "第 7 頁"), ("能完成哪些區域", "能完成哪些區域", "第 13 頁")]
    kt(ctx, '<span style="color:var(--ink2)">最初的條件</span>', (150, 230), 52, s + 0.4)
    kt(ctx, '<span style="color:#a35400">執行前還要確認</span>', (1060, 230), 52, a("S40", "管理費百分之五怎麼算") - 0.4)
    for k, (txt, ph, pg) in enumerate(left):
        cid = ctx.uid("ck")
        ctx.html.append(f'<div class="check" id="{cid}" style="left:150px;top:{330 + k * 130}px;font-size:46px;opacity:0"><span class="box">✓</span>{esc(txt)} <span class="pg">{pg}</span></div>')
        ctx.tw(f"#{cid}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "expo.out"}, a("S40", ph))
        ctx.fx("ding", a("S40", ph) + 0.1, -8)
    for k, (txt, ph, pg) in enumerate(right):
        cid = ctx.uid("ck")
        ctx.html.append(f'<div class="check" id="{cid}" style="left:1060px;top:{330 + k * 130}px;font-size:46px;opacity:0"><span class="box warn">!</span>{esc(txt)} <span class="pg">{pg}</span></div>')
        ctx.tw(f"#{cid}", {"opacity": 0, "x": -40}, {"opacity": 1, "x": 0, "duration": 0.45, "ease": "expo.out"}, a("S40", ph))
        ctx.fx("tick", a("S40", ph), -8)
    chip(ctx, "精簡時不能刪", (1060, 712), a("S40", "精簡時不能刪"), cls="chip coral", size=38)
    chip(ctx, "＝ 一份可以進入討論的提案", (150, 790), a("S40", "這是一份可以進入討論的提案"), cls="chip blue", size=46)
    chip(ctx, "實際省多少 → 靠量測回答", (1060, 800), a("S40", "實際省多少"), cls="chip ink", size=40)
    close_scene(ctx)


LESSONS = ["AI 補假設", "補上背景", "說清楚要什麼", "結構＋行動", "理由提前", "套上範本", "標題＋連貫"]
RECAP_POS = [(110, 150), (540, 150), (970, 150), (1400, 150), (110, 520), (540, 520), (970, 520)]


def S41(ctx, last):
    a = ctx.at
    open_scene(ctx, "S41", None, "push", last)
    s = ctx.ls("S41")
    kt(ctx, "七份簡報，每一次進步都有原因", (110, 40), 64, s + 0.1)
    ids = []
    for i in range(7):
        x, y = RECAP_POS[i]
        tid, lid = ctx.uid("cv"), ctx.uid("ls")
        ctx.html.append(f'<div class="thumb" id="{tid}" style="left:{x}px;top:{y}px;width:400px;height:225px;opacity:0"><img src="{ctx.use(f"V{i+1}-01")}" alt=""></div>'
                        f'<div class="chip blue" id="{tid}v" style="left:{x + 12}px;top:{y + 12}px;font-size:30px;padding:4px 16px;opacity:0">V{i+1}</div>'
                        f'<div class="abs" id="{lid}" style="left:{x}px;top:{y + 238}px;width:400px;font-weight:900;font-size:38px;line-height:1.3;color:var(--ink);opacity:0">{LESSONS[i]}</div>')
        ctx.tw(f"#{tid}", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0, "duration": 0.45, "ease": "expo.out"}, s + 0.3 + i * 0.12)
        ctx.tw(f"#{tid}v", {"opacity": 0}, {"opacity": 1, "duration": 0.3}, s + 0.4 + i * 0.12)
        ids.append((tid, lid))
    groups = [([0], s + 0.9), ([1], a("S41", "補上背景")), ([2], a("S41", "說清楚要爭取什麼")), ([3], a("S41", "補上資料和做法")),
              ([4, 5, 6], a("S41", "整理順序和文字"))]
    for idx, tt in groups:
        for k, i in enumerate(idx):
            ctx.tw(f"#{ids[i][1]}", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": 0.4, "ease": "expo.out"}, tt + k * 0.2)
        ctx.fx("tick", tt, -10)
    t = a("S41", "改完又發現問題")
    for k, i in enumerate((2, 3, 5)):
        mark(ctx, (*RECAP_POS[i], 400, 225), t + k * 0.3)
    label(ctx, "改完又發現問題，再修", (1400, 560), t + 1.0, cls="chip coral", size=36)
    chip(ctx, "版本留下來，看得出變化", (1400, 660), a("S41", "把版本留下來"), cls="chip blue", size=36)
    close_scene(ctx)


def S42(ctx, last):
    a = ctx.at
    open_scene(ctx, "S42", "push", "push", last)
    s = ctx.ls("S42")
    kt(ctx, "下次拿到 AI 的初稿，先問自己", (120, 90), 68, s + 0.1)
    cards = [("01", "背景不夠？", "背景不夠"), ("02", "決策不清楚？", "決策不清楚"), ("03", "內容沒接起來？", "內容沒接起來")]
    ids = []
    for k, (n, txt, ph) in enumerate(cards):
        cid = ctx.uid("qc")
        ctx.html.append(f'<div class="qcard" id="{cid}" style="left:{120 + k * 580}px;top:250px;width:520px;height:330px;opacity:0"><div class="n">{n}</div><div class="t" style="font-size:62px">{txt}</div></div>')
        ctx.tw(f"#{cid}", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0, "duration": 0.5, "ease": "expo.out"}, a("S42", ph))
        ctx.fx("pop", a("S42", ph), -6)
        ids.append(cid)
    t = a("S42", "挑一項")
    for k, cid in enumerate(ids):
        if k == 1:
            ctx.tw(f"#{cid}", None, {"y": -36, "boxShadow": "0 0 0 8px #0087dc, 0 30px 60px rgba(11,27,43,.22)", "duration": 0.45, "ease": "back.out(1.8)"}, t)
        else:
            ctx.tw(f"#{cid}", None, {"opacity": 0.35, "duration": 0.4}, t)
    chip(ctx, "把問題說具體", (740, 650), a("S42", "把問題說具體"), cls="chip ink", size=44)
    chip(ctx, "下一版，真的變好了嗎？", (660, 760), a("S42", "下一版有沒有真的變好"), cls="chip lime", size=44)
    close_scene(ctx)


def S43(ctx, last):
    a = ctx.at
    open_scene(ctx, "S43", "push", None, last)
    s = ctx.ls("S43")
    head = kt(ctx, "AI 可以幫你", (150, 200), 90, s + 0.1)
    cids, x = [], 150
    for txt in ("整理", "追問", "查資料", "做投影片"):
        cids.append(chip(ctx, txt, (x, 380), a("S43", txt), cls="chip blue", size=60))
        x += 140 + len(txt) * 64
    t = a("S43", "但哪些內容值得放進去")
    for c in cids + [head]:
        ctx.tw(f"#{c}", None, {"opacity": 0, "y": -50, "duration": 0.35, "ease": "power3.in"}, t - 0.4)
    qs = [("哪些內容值得放進去？", "哪些內容值得放進去"), ("哪些條件不能犧牲？", "哪些條件不能犧牲"), ("這份報告夠不夠支持決定？", "這份報告夠不夠支持決定")]
    qids = [kt(ctx, esc(txt), (150, 180 + k * 150), 84, a("S43", ph), extra="color:var(--ink2)") for k, (txt, ph) in enumerate(qs)]
    t2 = a("S43", "還是要由你來判斷")
    for q in qids:
        ctx.tw(f"#{q}", None, {"opacity": 0.0, "y": -40, "duration": 0.35, "ease": "power3.in"}, t2 - 0.3)
    big = kt(ctx, '判斷，是<span class="ac">你</span>的。', (960, 300), 170, t2, extra="transform:translateX(-50%)",
             frm={"opacity": 0, "scale": 0.7}, ease="back.out(1.6)")
    ctx.fx("hit", t2, -2)
    bb = bar(ctx, (660, 520), 600, t2 + 0.3)
    te = ctx.voice_end("S43") + 0.7
    lid = ctx.uid("close")
    ctx.html.append(f'<div class="abs" id="{lid}" style="inset:0;background:var(--deep);clip-path:inset(100% 0 0 0)">'
                    f'<div class="bar3" style="left:160px;top:300px;width:600px"><i></i><i></i><i></i></div>'
                    f'<div class="abs" style="left:160px;top:350px;font-weight:900;font-size:96px;color:#fff;white-space:nowrap">用 AI 協作投影片</div>'
                    f'<div class="abs" style="left:160px;top:490px;font-weight:700;font-size:44px;color:rgba(255,255,255,.85);white-space:nowrap">從一句要求，到能開會的提案</div>'
                    f'<div class="abs" style="left:160px;top:580px;font-weight:500;font-size:34px;color:rgba(255,255,255,.75)">Microsoft 365 Copilot・協作思考</div>'
                    f'<img src="assets/delta-logo-white.png" style="position:absolute;right:160px;top:720px;width:330px" alt=""></div>')
    ctx.tw(f"#{lid}", {"clipPath": "inset(100% 0 0 0)"}, {"clipPath": "inset(0% 0 0 0)", "duration": 0.7, "ease": "power3.inOut"}, te)
    ctx.fx("bars", te, -4)
    ctx.tw(".capfloor", None, {"opacity": 0, "duration": 0.3}, te)  # the closing card owns the whole frame
    for el in (big, bb):  # covered by the closing card: fade underneath so nothing overlaps
        ctx.tw(f"#{el}", None, {"opacity": 0, "duration": 0.2}, te + 0.75)
    close_scene(ctx)


BUILDERS = {
    "S01": S01, "S01B": S01B, "S01C": S01C,
    "S02": S02, "F1": make_flip("F1", "V1"), "S03": S03, "S03B": S03B, "S03C": S03C,
    "R1": R("第 1 輪", "先讓 AI 問你", ("V1", "V2")), "S04": S04, "S05": S05, "S06": S06, "F2": make_flip("F2", "V2"),
    "S07": S07, "S08": S08,
    "R2": R("第 2 輪", "你要他們決定什麼？", ("V2", "V3")), "S09": S09, "S10": S10, "S11": S11, "F3": make_flip("F3", "V3"),
    "S12": S12, "S13": S13,
    "R3": R("第 3 輪", "排好順序，問到能做", ("V3", "V4")), "S14": S14, "S15": S15, "S16": S16, "S17": S17, "S18": S18,
    "R4": R("第 4 輪", "拿掉 AI 的自言自語", ("V4", "說人話")), "S19": S19, "S20": S20, "S21": S21, "S22": S22,
    "F4": make_flip("F4", "V4"), "S23": S23, "S24": S24, "S25": S25,
    "R5": R("第 5 輪", "整份從頭讀一遍", ("V4", "V5")), "S26": S26, "S27": S27, "S28": S28, "F5": make_flip("F5", "V5"), "S29": S29,
    "R6": R("第 6 輪", "套上 Delta 範本", ("V5", "V6")), "S30": S30, "S31": S31, "F6": make_flip("F6", "V6"), "S32": S32, "S33": S33,
    "R7": R("第 7 輪", "漂亮了，再讀一次", ("V6", "V7")), "S34": S34, "S35": S35, "F7": make_flip("F7", "V7"),
    "S36": S36, "S37": S37, "S38": S38,
    "S40": S40, "R8": R("最後", "回到你的報告", None), "S41": S41, "S42": S42, "S43": S43,
}
