import argparse
import html
import json
import re
from pathlib import Path

from produce import FPS, PROJECT, WORK, DOCS, REVISION, normalize, read_json, save_json, word_character_times


ASSETS = PROJECT / "input/delta-work-skill/assets"


def escape(value):
    return html.escape(str(value))


def image_tag(path, class_name="", style=""):
    return f'<img class="{class_name}" src="{path.resolve().as_uri()}" style="{style}">'


def slide_path(version, page):
    return PROJECT / "work" / f"slides-hd/Slides_V{version}-{page:02}.png"


def slide(version, page, headline, note="", cue=None):
    return {"kind": "slide", "version": version, "page": page, "headline": headline, "note": note, "cue": cue}


def diagram(headline, items, note="", kind="flow", cue=None):
    return {"kind": kind, "headline": headline, "items": items, "note": note, "cue": cue}


def compare(left, right, headline, note="", cue=None):
    return {"kind": "compare", "left": left, "right": right, "headline": headline, "note": note, "cue": cue}


def grid(version, headline, note="", pages=None):
    return {"kind": "grid", "version": version, "headline": headline, "note": note, "pages": pages}


PLAN = {
    1: [{"kind": "cover", "headline": "你也用 AI\n做投影片嗎？", "look": "image"},
        diagram("AI 已經走進日常工作", ["整理會議紀錄", "產出投影片"], "課程要再往前一步：一起釐清內容。", "quotes", "就算你"),
        diagram("七個版本，一步步想清楚", ["V1\n初稿", "V2\n背景", "V3\n決策", "V4\n行動", "V5\n順序", "V6\n品牌", "V7\n檢核"], "不是一次生成，而是持續追問、比較和修正。", "recap", "這份剪報"),
        diagram("不是直接交稿，而是一起想清楚", ["補背景", "問決策", "理結構", "修表達", "做視覺"], cue="今天我們會"),
        diagram("本課程的工作環境", ["Microsoft 365 Copilot"], "原對話含其他平台的客製功能；請以公司實際開放項目為準。", "tool", cue="我們使用的工具")],
    3: [slide(1, 1, "一句要求，AI 已排出完整提案", "但誰要看、要決定什麼，還沒有交代。"),
        slide(1, 4, "先辨認：這是「假設案例」", "面積、用電量與占比，不是本棟的資料。"),
        slide(1, 8, "300 萬／2.7 年", "原頁已標示示範假設。不能直接拿來決定預算。", "請留意第八頁"),
        slide(1, 10, "一年時程從哪裡來？", "還沒交代期限，AI 就先補了安排。", "再往後看"),
        diagram("別把假設當成答案", ["辨認幻覺", "補工作背景", "繼續協作思考"], "內容看似完整，不代表你能回答每個問題。", "thesis", "這非常容易")],
    7: [slide(2, 6, "限制開始變成具體安排", "不影響效率：施工與運轉必須配合辦公需求。"),
        slide(2, 7, "員工回饋也要比較", "不影響滿意度：不能只看電費。"),
        compare([1, 10], [2, 8], "一年 → 三個月", "補上期限，整個執行安排跟著改變。", "第八頁"),
        diagram("下一輪還缺兩個答案", ["希望核准什麼？", "資料和做法有哪些？"], kind="thesis", cue="還有兩件事")],
    8: [slide(2, 3, "有條件，還沒有決策目的", "改善邊界變清楚了。"), slide(2, 11, "讀起來仍像工作紀錄", "聽眾還不知道這場會議要決定什麼。")],
    12: [slide(3, 3, "這場會議要爭取什麼？", "短期投入原則與後續審議方式。"),
         slide(3, 5, "管理室：設備與場域協調"), slide(3, 6, "公司主管：員工與用電協作"),
         slide(3, 7, "效益仍需要資料支持", "成本、節省與回收，都要有估算依據。", "我的原話")],
    13: [grid(3, "每頁都在「請支持」", "請求變明確，理由與做法卻失去重點。"),
         diagram("先讓聽眾理解，再提出請求", ["要完成什麼", "遇到什麼問題", "為何值得投入"], kind="thesis", cue="這次修改")],
    18: [diagram("裝好監測設備，接下來呢？", ["看資料", "查異常", "確認能否調整", "比較前後"], "先確認使用需求、設備介面與操作權限。"),
         slide(4, 8, "量測要連到使用情境", "分區用電與時間，對照設備運轉和空間使用。"),
         slide(4, 10, "找到原因，再安排調整", "別人的研究，不能直接證明本棟的節能成果。")],
    19: [diagram("這是製作說明，不是提案內容", ["AI 尚未收到實際數據", "目前只定義欄位，不填入假數據"], "聽眾需要知道資料狀態，而不是 AI 的工作過程。", "quotes")],
    21: [{"kind": "rewrite", "headline": "保留資料限制，換成聽眾需要的說法", "pairs": [
        ["使用者已確認資料可取得，AI 尚未收到實際數據", "已確認電費單、使用時段與人流資料可取得；待彙整核對"]]},
        {"kind": "rewrite", "headline": "講資料狀態，不講 AI 的製作過程", "pairs": [
        ["目前只定義欄位，不填入假數據；每區或公司各留一筆完整紀錄", "各區域與公司採用同一套紀錄欄位，量測後填入實際數據"]]}],
    23: [{"kind": "rewrite", "headline": "標題更白話，必要內容仍保留", "pairs": [
        ["三個月建議里程碑與交付物", "三個月工作安排"],
        ["量測、調整與驗證的工作架構", "裝好監測設備，還要有人跟進調整"]]},
        slide(4, 13, "短標題，不等於刪掉必要內容", "各階段做什麼、完成後留下什麼，仍要說明。")],
    24: [grid(4, "V4：先看完整結構", "16 頁｜目標 → 理由 → 現況 → 工作 → 核准"),
         slide(4, 16, "最後才集中提出核准事項")],
    25: [slide(4, 10, "問題 → 做法 → 效果", "先確認會議與加班需求，再調整排程。"),
         slide(4, 15, "最初的限制，要接回驗收", "影響作業或回饋變差：暫停調整，或恢復原設定。", "第十五頁")],
    26: [grid(4, "逐頁看懂，不代表整份順暢", "檢查重複內容，以及開場的先後。"),
         compare([4, 2], [4, 3], "先談目標，聽眾理解理由了嗎？", "這次人類檢核，決定把理由提前。", "封面之後")],
    29: [compare([5, 2], [5, 3], "先說理由，再接三個月目標", "V4 的 16 頁，收斂成 V5 的 12 頁。"),
         slide(5, 5, "把相關措施放在一起", "運轉時間與設備異常，集中回答。"),
         slide(5, 9, "用量、節省估算與帳單一起追蹤", "原本分散的內容，現在回答同一個問題。", "例如用電歸屬"),
         slide(5, 11, "補上三個月以後的安排", "持續追蹤，後續投資另行審議。", "第十一頁")],
    30: [grid(5, "視覺變精緻，重要條件還在嗎？", "深綠與暖白｜此時尚未套 Delta 範本"),
         slide(5, 3, "目標是否一眼看懂？"), slide(5, 8, "時程是否容易閱讀？")],
    32: [compare([5, 1], [6, 1], "換品牌樣式，不換內容決定", "V5 → V6｜維持 12 頁與原先內容順序")],
    33: [slide(6, 2, "情境圖片，幫助理解背景", "情境示意，不是本棟的現場紀錄。"),
         slide(6, 7, "協作畫面，說明分工情境"),
         slide(6, 6, "預算必須精確閱讀", "數字、假設與報價項目，不交給情境圖表達。", "預算"),
         slide(6, 8, "時程保留可讀文字"), slide(6, 9, "比較方法保持清楚"), slide(6, 10, "驗收條件不能被裝飾取代")],
    34: [slide(6, 2, "套版完成，還要重新檢查", "標題與資訊位置，仍可再精簡。"),
         compare([5, 3], [6, 3], "目標與範圍仍混在同一頁", "問題在 V5 就已存在，套版並不會自動修好。", "原本第三頁")],
    36: [slide(7, 2, "V7：加入 Agenda，共 13 頁"),
         compare([6, 2], [7, 3], "為電價調整做好準備 → 節能計畫緣起", "短標題辨認主題，理由和做法留在正文。", "看標題"),
         diagram("注意新版頁碼", ["原第 3 頁", "加 Agenda", "新版第 4 頁"], "接著比較新版第 4、5 頁。", cue="加入 Agenda")],
    37: [slide(7, 4, "掌握現況 → 改善行動 → 衡量結果", "三個步驟必須有前後依據。"),
         diagram("不是先調整，才找理由", ["對照紀錄", "確認原因", "留下設定", "比較結果"], "同時檢查使用上有沒有受到影響。", cue="這三個步驟"),
         slide(7, 5, "範圍與資料，回到現況頁", "第 4 頁講推進方式；第 5 頁講需要掌握的資料。", "場域範圍")],
    38: [slide(7, 10, "帳單，同時受用量與費率影響", "把原因說清楚，讀者才知道為什麼這樣比較。"),
         diagram("成效分三層看", ["用量", "節省估算", "實際帳單"], "不必每頁印「為什麼／怎麼做」，但內容要接得起來。", "layers", cue="再展開")],
    39: [slide(7, 2, "沿著 Agenda，檢查每個問題"),
         grid(7, "理由 → 目標 → 現況與改善", "先讓聽眾知道為什麼做、要做什麼。", [3, 4, 5, 6]),
         grid(7, "預算 → 分工 → 時程", "說清楚資源、責任與安排。", [7, 8, 9]),
         grid(7, "成效 → 驗收 → 長期管理 → 核准", "回到最初的問題與本次決定。", [10, 11, 12, 13])],
    40: [slide(7, 4, "三個月目標還在嗎？"), slide(7, 11, "效率與滿意度，有沒有接到驗收？"),
         slide(7, 8, "雙方知道要提供什麼支持嗎？"), slide(7, 13, "本次要核准什麼？"),
         slide(7, 7, "精簡時，不能刪掉待決事項", "5% 的期間與範圍、現場報價、可完成的區域，都要確認。", "還有幾項"),
         diagram("這是一份能討論的提案", ["實際省多少電？", "回收需要多久？"], "仍要靠後續資料與量測回答。", "thesis", "我們現在得到")],
    41: [diagram("把方法，用回自己的報告", ["背景", "決策", "結構", "行動", "表達", "視覺"], kind="recap"),
         {"kind": "versions", "headline": "每次進步，都有一個具體原因", "note": "保留版本，才能看見每次判斷帶來的變化。", "cue": "回頭看"},
         diagram("下一輪，先處理哪一個問題？", ["背景不夠？", "決策不清？", "內容沒接起來？"], "把問題說具體，再檢查下一版是否真的改善。", "thesis", "下次拿到"),
         {"kind": "closing", "headline": "AI 協助你，\n判斷仍在你。", "note": "Smarter. Greener. Together.", "cue": "AI 可以協助"}],
}


CSS = """
@font-face{font-family:DeltaTC;src:url('FONT_URL');font-weight:400}
@font-face{font-family:DeltaTC;src:url('BOLD_URL');font-weight:700}
*{box-sizing:border-box}html,body{margin:0;width:1920px;height:1080px;overflow:hidden}
body{font-family:Arial,DeltaTC,sans-serif;color:#183747;background:#fff;font-synthesis:none}
.frame{width:1920px;height:1080px;position:relative;background:#fff;overflow:hidden}
.brandline{position:absolute;left:88px;top:83px;display:flex;width:160px;height:8px}
.brandline i:nth-child(1){background:#0087DC;flex:6}.brandline i:nth-child(2){background:#64D7D7;flex:3}.brandline i:nth-child(3){background:#B9EB5F;flex:1}
.eyebrow{position:absolute;left:274px;top:60px;font-size:28px;color:#49616f;letter-spacing:1px}
.logo{position:absolute;right:88px;top:60px;width:184px;height:auto}
.cover.image~.logo{background:white;outline:18px solid white}
.cover.blue~.foot,.cover.blue~.count{color:white}
.heading{position:absolute;left:88px;top:121px;width:1744px;font-size:60px;font-weight:700;line-height:1.3;color:#0075bd}
.content{position:absolute;left:88px;top:222px;width:1744px;height:638px}
.foot{position:absolute;left:88px;bottom:166px;font-size:24px;color:#546977}
.count{position:absolute;right:88px;bottom:166px;font-size:23px;color:#546977}
.caption-zone{position:absolute;bottom:0;height:150px;width:1920px;background:#f5f8fa;border-top:1px solid #d9e6ec}
.rail{position:absolute;bottom:151px;left:88px;display:flex;gap:14px;width:1744px}
.rail span{height:4px;background:#d8e6ed;flex:1}.rail span.active{background:#0087DC}
.deck-layout{display:grid;grid-template-columns:1190px 1fr;gap:48px;align-items:center;height:638px}
.slide-image{width:1190px;height:669px;object-fit:contain;border:1px solid #d7e2e8;box-shadow:0 12px 34px #17344712;max-height:638px}
.annotation{padding:24px 0 24px 30px;border-left:7px solid #64D7D7}
.version{font-size:27px;color:#0075bd;margin-bottom:28px;font-weight:700;letter-spacing:2px}
.takeaway{font-size:48px;line-height:1.4;font-weight:700;overflow-wrap:anywhere}
.note{font-size:33px;line-height:1.6;color:#48616f;margin-top:28px;white-space:pre-line}
.compare{display:grid;grid-template-columns:1fr 1fr;gap:36px;padding-top:8px}
.compare img{width:854px;height:480px;object-fit:contain;border:1px solid #cfdee7}
.compare .label{font-size:29px;color:#0075bd;margin-bottom:18px;font-weight:700}
.compare.timeline .label{font-size:64px}.compare.timeline img{height:425px}
.comparison-note{font-size:36px;line-height:1.5;margin-top:30px;border-left:6px solid #64D7D7;padding-left:22px}
.flow{height:100%;display:flex;flex-direction:column;justify-content:center}
.flow-items{display:flex;align-items:stretch;gap:24px;width:100%}
.flow-item{flex:1;padding:30px 12px 35px 0;border-top:8px solid #0087DC;font-size:41px;line-height:1.6;position:relative}
.flow-item:nth-child(even){border-color:#64D7D7}.flow-item:last-child{border-color:#B9EB5F}
.step{font-family:Arial,sans-serif;font-size:32px;color:#0075bd;margin-bottom:26px}
.flow-note{font-size:37px;line-height:1.5;margin-top:60px;color:#48616f}
.checklist .flow-items{display:grid;grid-template-columns:1fr 1fr;gap:35px}
.checklist .flow-item{font-size:64px;padding:15px 24px;border-top:0;border-left:8px solid #0087DC;background:#f4f8fa}
.checklist .step{font-size:35px;margin-bottom:10px}.checklist .flow-note{font-size:44px;margin-top:40px}
.layers .flow-items{flex-direction:column;gap:18px}.layers .flow-item{display:flex;align-items:center;font-size:64px;padding:18px 32px;border-top:0;border-left:8px solid #0087DC;background:#f4f8fa}
.layers .step{font-size:44px;margin:0;width:100px}.layers .flow-note{font-size:44px;margin-top:32px}
.thesis{padding:25px 60px}.thesis .flow-items{display:block}
.thesis .flow-item{font-size:52px;border:0;border-left:7px solid #64D7D7;padding:18px 0 18px 34px;margin:18px 0}
.thesis .step{display:none}.thesis .flow-note{margin-top:25px;font-size:35px}
.quotes .flow-item{font-size:44px;background:#f0f6f9;padding:42px;line-height:1.6}
.tool .flow-item{font-size:82px;padding:50px 0;font-family:Arial,DeltaTC,sans-serif}.tool .step{display:none}
.rewrite{display:grid;grid-template-columns:1fr 1fr;gap:36px 60px}
.rewrite .label{font-size:28px;color:#526b78}.rewrite .label.after{color:#0075bd}
.rewrite .before,.rewrite .after-copy{font-size:38px;line-height:1.6;padding:28px 32px;min-height:220px;border-top:6px solid #ccdbe3}
.rewrite .before{background:#f2f5f7}.rewrite .after-copy{border-color:#64D7D7;background:#f1fbfc}
.rewrite.focus .before,.rewrite.focus .after-copy{font-size:64px;line-height:1.4;text-wrap:balance;min-height:420px}
.grid-layout{display:grid;grid-template-columns:1160px 1fr;gap:42px;height:638px;align-items:center}
.thumb-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:15px}
.thumb-grid.few{grid-template-columns:repeat(2,1fr)}.thumb-grid.many{grid-template-columns:repeat(5,1fr);gap:10px}
.thumb img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;border:1px solid #d6e1e7}
.thumb-label{font-size:20px;color:#526b78;margin-top:5px}.few .thumb-label{font-size:25px;margin-top:10px}
.few .thumb img{height:250px;aspect-ratio:auto}
.many .thumb img{height:112px;aspect-ratio:auto}
.browser{border:1px solid #d8e0e5;border-radius:22px;overflow:hidden;height:638px;background:#fff;box-shadow:0 12px 30px #1837470b;display:grid;grid-template-columns:180px 1fr}
.sidebar{background:#f6f7f8;border-right:1px solid #e1e3e6;padding:28px 15px;font-size:23px;color:#3b4650}
.copilot-word{font:700 33px Arial;margin-bottom:32px;color:#24292d}.nav{padding:15px 18px;margin:8px 0}.nav.active{background:#e8e9eb;border-radius:14px;color:#23272b}
.work-account{font-size:22px;line-height:1.6;color:#5c6b72;border-top:1px solid #dde3e6;margin-top:30px;padding-top:25px}
.chat-main{padding:25px 32px;position:relative}.chat-top{font-size:24px;color:#4a565d;display:flex;justify-content:space-between;padding-bottom:19px;border-bottom:1px solid #edf0f2}
.simulation{color:#546a77;font-size:23px}.chat-role{font-size:27px;color:#0075bd;font-weight:700;margin:26px 0 17px}
.dialogue{font-size:64px;line-height:1.35;white-space:pre-wrap;text-wrap:balance;overflow-wrap:anywhere;padding:18px 24px;background:#f4f7fa;border-radius:18px;max-height:420px;overflow:hidden}
.dialogue.ai{background:white;border-left:5px solid #64D7D7;border-radius:0}.dialogue.short{padding:30px 24px}
.chat-bottom{position:absolute;bottom:22px;left:38px;right:38px;font-size:23px;display:flex;justify-content:space-between;color:#61727b}
.cover{position:absolute;inset:0;background:#fff}.cover-photo{position:absolute;right:0;top:0;width:980px;height:930px;object-fit:cover;object-position:100% center}
.cover-panel{position:absolute;left:88px;top:230px;width:945px;background:white;padding:55px 48px 55px 0}
.cover-title{font-size:98px;line-height:1.3;font-weight:700;white-space:pre-line;color:#183747;letter-spacing:-2px}
.cover-sub{font-size:36px;line-height:1.55;color:#0075bd;margin-top:35px}.cover-tag{font-size:26px;letter-spacing:3px;color:#456171;margin-bottom:30px}
.concept-label{position:absolute;right:95px;bottom:240px;font-size:28px;background:#ffffffed;padding:8px 16px;color:#425c6a}
.cover.blue{background:#0087DC}.cover.blue .cover-title,.cover.blue .cover-sub,.cover.blue .cover-tag{color:white}.cover.blue .cover-panel{background:transparent;width:1500px}
.cover.white .cover-panel{width:1500px}.cover.white .cover-title{font-size:105px}.cover.white:after{content:'';position:absolute;right:110px;top:280px;width:18px;height:420px;background:#64D7D7}
.cover.baseline .cover-title{font-size:72px;font-weight:400}.cover.baseline .cover-sub{color:#183747}
.versions{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;width:1400px;margin:0 auto}.versions img{width:100%;aspect-ratio:16/9;object-fit:contain;border:1px solid #d5e0e6}.versions .label{font-size:28px;margin-top:8px;color:#0075bd}
.closing .cover-panel{top:180px;width:1100px}.closing .cover-title{font-size:98px}.closing .cover-sub{font-size:40px;margin-top:55px;color:#183747}
.recap .flow-item{font-size:37px;white-space:pre-line}.recap .step{font-size:27px}
"""


def body_html(shot):
    kind = shot["kind"]
    if kind in {"cover", "closing"}:
        look = shot.get("look", "white")
        photo = image_tag(ASSETS / "generated/engineering-lab.png", "cover-photo") if look == "image" else ""
        return f'<div class="cover {look} {kind}">{photo}<div class="cover-panel"><div class="cover-tag">AI 協作思考 · 全體同仁課程</div><div class="cover-title">{escape(shot["headline"])}</div><div class="cover-sub">{escape(shot.get("note", "從一句要求，到能開會的提案"))}</div></div>{"<div class=concept-label>情境示意</div>" if photo else ""}</div>'
    if kind == "slide":
        return f'<div class="deck-layout">{image_tag(slide_path(shot["version"], shot["page"]), "slide-image")}<div class="annotation"><div class="version">V{shot["version"]} · 第 {shot["page"]} 頁</div><div class="takeaway">{escape(shot["headline"])}</div><div class="note">{escape(shot["note"])}</div></div></div>'
    if kind == "compare":
        panels = []
        is_timeline = shot.get("scene") == "S07"
        for index, (version, page) in enumerate([shot["left"], shot["right"]]):
            label = ["一年（V1）", "三個月（V2）"][index] if is_timeline else f"V{version} · 第 {page} 頁"
            panels.append(f'<div><div class="label">{label}</div>{image_tag(slide_path(version, page))}</div>')
        return f'<div class="compare {"timeline" if is_timeline else ""}">' + "".join(panels) + f'</div><div class="comparison-note">{escape(shot["note"])}</div>'
    if kind == "grid":
        pages = shot.get("pages") or list(range(1, 17 if shot["version"] == 4 else 14 if shot["version"] == 7 else 13))
        thumbs = "".join(f'<div class="thumb">{image_tag(slide_path(shot["version"], page))}<div class="thumb-label">V{shot["version"]} · {page:02}</div></div>' for page in pages)
        return f'<div class="grid-layout"><div class="thumb-grid {"few" if len(pages) <= 4 else "many" if len(pages) > 12 else ""}">{thumbs}</div><div class="annotation"><div class="version">V{shot["version"]} · 整體檢視</div><div class="takeaway">{escape(shot["headline"])}</div><div class="note">{escape(shot["note"])}</div></div></div>'
    if kind == "chat":
        text = escape(re.sub(r"\n\s*\n", "\n", shot["text"])).replace("**", "")
        if shot.get("scene") == "S35":
            text = text.replace("會議室", '<span style="white-space:nowrap">會議室</span>')
        if REVISION == "v2":
            phrases = ["三個月", "員工滿意度", "辦公效率", "假設", "核准", "支持", "不知道", "不同區域", "資料", "結構", "現況", "說人話", "內容保持", "為什麼", "名字"]
            phrase = next((value for value in phrases if value in text), None)
            if phrase:
                text = text.replace(phrase, f"<mark>{phrase}</mark>", 1)
        qualifier = "模型、範本與工具依公司設定"
        if shot.get("scene") in {"S22", "S27"}:
            qualifier = "客製技能／子代理並非所有 Copilot 帳號的內建功能"
        if shot.get("scene") in {"S31", "S35"}:
            qualifier = "Delta 範本來自 ChatGPT Work；此處保留原指令"
        custom_example = shot.get("scene") in {"S22", "S27", "S31", "S35"}
        sidebar = '<div class="copilot-word">原始對話</div><div class="nav active">原文保留</div><div class="nav">客製功能</div><div class="work-account">實際操作請用<br>公司核准工具</div>' if custom_example else '<div class="copilot-word">Copilot</div><div class="nav active">首頁</div><div class="nav">＋ 新對話</div><div class="nav">搜尋</div><div class="nav">資料庫</div><div class="nav">外掛程式</div><div class="work-account">Microsoft 365<br>公司工作環境</div>'
        focus = f' <span class="chat-focus">｜{escape(shot["headline"])}</span>' if REVISION == "v2" and shot.get("screen_title") else ""
        top = "原指令存錄 · 非 Copilot 功能演示" if custom_example else "Work IQ　 Auto ⌄"
        return f'<div class="browser"><aside class="sidebar">{sidebar}</aside><div class="chat-main"><div class="chat-top"><span>{top}</span><span class="simulation">教學模擬 · 非公司帳號實錄</span></div><div class="chat-role">{escape(shot["role"])}{focus}</div><div data-fit="dialogue" class="dialogue {"ai" if "AI" in shot["role"] else ""} {"short" if len(shot["text"]) < 55 else ""}">{text}</div><div class="chat-bottom"><span>{qualifier}</span><span>{shot["part"]} · 可暫停閱讀</span></div></div></div>'
    if kind == "rewrite":
        rows = ['<div class="label">修訂前</div><div class="label after">修訂後</div>']
        for before, after in shot["pairs"]:
            rows.extend([f'<div class="before">{escape(before)}</div>', f'<div class="after-copy">{escape(after)}</div>'])
        return f'<div class="rewrite {"focus" if shot.get("scene") == "S21" else ""}">' + "".join(rows) + '</div>'
    if kind == "versions":
        labels = ["V1 辨認假設", "V2 補背景", "V3 說決策", "V4 補行動／修文字", "V6 套品牌", "V7 再檢查"]
        slides = [[1, 8], [2, 8], [3, 3], [4, 10], [6, 1], [7, 4]]
        return '<div class="versions">' + "".join(f'<div>{image_tag(slide_path(*reference))}<div class="label">{label}</div></div>' for reference, label in zip(slides, labels)) + '</div>'
    items = "".join(f'<div class="flow-item"><div class="step">{index:02}</div>{escape(item)}</div>' for index, item in enumerate(shot["items"], 1))
    return f'<div class="flow {kind}"><div class="flow-items">{items}</div><div class="flow-note">{escape(shot["note"])}</div></div>'


def render_html(shot):
    is_cover = shot["kind"] in {"cover", "closing"}
    title = "" if is_cover else f'<div class="heading" data-fit="heading">{escape(shot.get("screen_title", shot["headline"]))}</div>'
    content = body_html(shot)
    content = content if is_cover else f'<main class="content" data-fit="content">{content}</main>'
    logo = "delta-logo-white.png" if shot.get("look") == "blue" else "delta-logo-blue.png"
    rail = "".join(f'<span class="{"active" if index <= shot.get("chapter_index", 1) else ""}"></span>' for index in range(1, 10))
    eyebrow = escape(shot.get("chapter", "用 AI 協作投影片"))
    if shot.get("look") == "blue":
        eyebrow = f'<span style="color:white">{eyebrow}</span>'
    css = CSS.replace("FONT_URL", (ASSETS / "fonts/NotoSansTC-Regular.otf").as_uri()).replace(
        "BOLD_URL", (PROJECT / "input/references/NotoSansCJKtc-Bold.otf").as_uri())
    if REVISION in {"v2", "v4"}:
        css += "\n.caption-zone{background:transparent;border:0}.rail{display:none}.dialogue mark{color:inherit;background:transparent;text-decoration:underline;text-decoration-color:#0087dc;text-decoration-thickness:5px;text-underline-offset:8px}.chat-focus{font-size:26px;color:#0075bd}"
    rails = "" if REVISION in {"v2", "v4"} else f'<div class="rail">{rail}</div><div class="caption-zone"></div>'
    return f'<!doctype html><html lang="zh-Hant-TW"><meta charset="utf-8"><style>{css}</style><body><div class="frame">{content}<div class="brandline"><i></i><i></i><i></i></div><div class="eyebrow">{eyebrow}</div>{image_tag(ASSETS / "brand" / logo, "logo")}{title}<div class="foot">AI 協作思考 · V11</div><div class="count">{escape(shot.get("scene", "S01"))} / 41</div>{rails}</div></body></html>'


def make_looks():
    folder = WORK / "plates"
    folder.mkdir(exist_ok=True)
    records = []
    for look in ["image", "white", "blue", "baseline"]:
        shot = {"id": f"look-{look}", "kind": "cover", "look": look, "headline": "你也用 AI\n做投影片嗎？", "frames": 600}
        (folder / f"{shot['id']}.html").write_text(render_html(shot))
        records.append(shot)
    save_json(WORK / "looks.json", records)


def plan_for(scene):
    import copy
    scene_shots = copy.deepcopy(PLAN.get(scene["number"]))
    if scene_shots is None:
        scene_shots = []
        for dialogue in scene["dialogues"]:
            for page_index, page in enumerate(dialogue["pages"], 1):
                scene_shots.append({"kind": "chat", "headline": scene["title"], "text": page,
                    "role": dialogue["role"], "part": f"{page_index}/{len(dialogue['pages'])}"})
        assert scene_shots, scene["id"]
    if scene["number"] == 14:
        scene_shots.append(diagram("結構排好，再補四項執行條件", ["能改哪些範圍", "拿得到的資料", "經費怎麼安排", "檢查什麼成果"],
            "五段結構：目標 → 理由 → 現況 → 投入與支持 → 收尾", "checklist", cue="AI 還需要知道"))
    if scene["number"] == 16:
        scene_shots.append(diagram("已有條件，仍有待決事項", ["5% 的計算期間？", "涵蓋哪些支出？", "資料彙整與核對？"],
            "資料可取得，不等於已經核對；規劃假設，不等於核准預算。", "thesis", "同時"))
    if scene["number"] == 17:
        scene_shots.extend([
            {"kind": "rewrite", "headline": "先確認名詞，再查做法", "pairs": [["HEVC（前一則對話的筆誤）", "HVAC（空調系統）"]], "cue": "前一段回答"},
            diagram("查資料，要問得夠具體", ["監測系統該看什麼？", "看到異常後能做什麼？"],
                "不只列「智慧監控、能源管理」的名稱。", "thesis", "查資料時")])
    if REVISION == "v2":
        from motion_v2 import revise_plan
        scene_shots = revise_plan(scene, scene_shots)
    return scene_shots


def make_shots():
    data = read_json(WORK / "scenes.json")
    chapters = list(dict.fromkeys(scene["chapter"] for scene in data["scenes"]))
    shots = []
    folder = WORK / "plates"
    folder.mkdir(exist_ok=True)
    for scene in data["scenes"]:
        scene_shots = plan_for(scene)
        if REVISION == "v2":
            from motion_v2 import allocate
            boundaries = allocate(scene, scene_shots)
        else:
            frame_start, frame_end = scene["start_frame"], scene["end_frame"]
            boundaries = {0: frame_start, len(scene_shots): frame_end}
            words = word_character_times(read_json(WORK / "vo" / f"{scene['id']}.json")["words"])
            for index, shot in enumerate(scene_shots):
                if index and shot.get("cue"):
                    position = normalize(scene["text"]).find(normalize(shot["cue"]))
                    if position >= 0:
                        boundaries[index] = round((scene["audio_start"] + words[position][0]) * FPS)
            anchors = sorted(boundaries)
            for first, last in zip(anchors, anchors[1:]):
                assert boundaries[last] > boundaries[first], (scene["id"], boundaries)
                weights = [max(25, len(normalize(shot.get("text", "")))) if shot["kind"] == "chat" else 1
                           for shot in scene_shots[first:last]]
                for index in range(first + 1, last):
                    boundaries[index] = round(boundaries[first] + (boundaries[last] - boundaries[first]) * sum(weights[:index - first]) / sum(weights))
        for index, shot in enumerate(scene_shots):
            shot.update({"id": f"{scene['id']}-{index + 1:02}", "scene": scene["id"], "chapter": scene["chapter"],
                "chapter_index": chapters.index(scene["chapter"]) + 1, "start_frame": boundaries[index],
                "end_frame": boundaries[index + 1], "frames": boundaries[index + 1] - boundaries[index]})
            if shot["kind"] in {"slide", "grid"}:
                shot["screen_title"] = scene["title"]
            if shot["kind"] == "chat" and scene["id"] in {"S22", "S27", "S31", "S35"}:
                shot["screen_title"] = "ChatGPT Work 範本｜原指令示例" if scene["id"] in {"S31", "S35"} else "客製功能原指令｜不代表 Copilot 內建"
            if shot["kind"] == "chat" and any(term in shot["text"] for term in ["電價", "能源價格"]):
                shot["screen_title"] = "案例假設｜電價與能源背景仍待查證"
            assert shot["frames"] >= 30, (shot["id"], shot["frames"])
            if REVISION == "v2":
                from motion_v2 import events_for
                shot["motion"] = events_for(shot, scene)
            (folder / f"{shot['id']}.html").write_text(render_html(shot))
            shots.append(shot)
    assert shots[0]["start_frame"] == 0
    assert all(left["end_frame"] == right["start_frame"] for left, right in zip(shots, shots[1:]))
    save_json(WORK / "shots.json", shots)
    rows = ["---", "mode: autonomous", "---", "# 聲音主導的鏡頭表", "", "所有原文閱讀段為有意停留；保留字幕區，不拉伸聲音。", "",
            "| 起點秒 | 鏡頭 | 具體畫面 | 目的 |", "| --- | --- | --- | --- |"]
    for shot in shots:
        object_name = f"Slides V{shot['version']} / {shot.get('page', '總覽')}" if "version" in shot else shot["kind"]
        rows.append(f"| {shot['start_frame'] / FPS:.2f} | {shot['id']} | {object_name} | {shot['headline'].replace(chr(10), ' ')} |")
    (DOCS / "STORYBOARD.md").write_text("\n".join(rows) + "\n")
    print(f"Prepared {len(shots)} shots", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["looks", "shots"])
    arguments = parser.parse_args()
    {"looks": make_looks, "shots": make_shots}[arguments.stage]()
