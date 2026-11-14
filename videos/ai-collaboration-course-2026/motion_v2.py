"""V2 editing decisions, anchored to the original speech clock."""
from produce import FPS, WORK, normalize, read_json, word_character_times


CUES = {
    3: [None, "第四頁", "請留意第八頁", "再往後看", "這非常容易"],
    7: [None, None, "第八頁", "還有兩件事"],
    8: [None, "聽眾知道"],
    12: [None, "管理室", "公司主管", "我的原話"],
    13: [None, "這次修改"],
    18: [None, "先對照", "再確認"],
    21: [None, "第二組"],
    23: [None, "各階段"],
    24: [None, "最後才"],
    25: [None, "第十五頁"],
    26: [None, "封面之後"],
    29: [None, "相關措施", "例如用電", "第十一頁"],
    30: [None, "看目標", "漂亮"],
    33: [None, "協作圖", "預算", "不要讓圖片"],
    34: [None, "原本第三頁"],
    36: [None, "看標題", "加入Agenda"],
    37: [None, "這三個步驟", "場域範圍"],
    38: [None, "再展開"],
    39: [None, "先交代", "再接", "最後看"],
    40: [None, None, None, None, "還有幾項", "我們現在得到"],
    41: [None, "回頭看", "下次拿到", "AI可以協助"],
}

FOCUS = {
    2: ["背景幾乎空白，AI 會怎麼補？"],
    4: ["先找缺口，再改版面"],
    5: ["先釐清決策與工作限制", "再看手上的資料與判斷"],
    6: ["工作背景改變判斷標準", "限制必須真的改變方案"],
    9: ["這次要改的是提案目的", "讓聽眾知道能提供什麼支持"],
    10: ["兩邊能做的決定不同"],
    11: ["期待效益，仍要有估算依據", "協作要涵蓋員工與場域"],
    14: ["人類檢核：先重排結構", "每頁請支持，還不是完整提案", "先理解，再決定", "執行條件讓內容不只剩口號"],
    15: ["範圍，要對得上資料", "先確認拿得到什麼", "經費，要對得上做法", "成果，要能檢查"],
    16: ["先確認範圍和可用資料", "量測要能分區比較", "改善結果要有比較依據"],
    17: ["先更正名詞，再查實際做法"],
    20: ["保留資料限制，換成報告者的語氣"],
    22: ["內容定下來，才整理文字", "先修、先檢查，再製作"],
    27: ["看完成品後，重新調整判斷", "理由提前，重新接好內容", "相關內容合併，前後相連", "產出以後，仍要由人檢查"],
    28: ["美化必須幫助理解"],
    31: ["換品牌，保留內容決定", "圖片也要服務內容"],
    35: ["補路線，讓標題聚焦", "讓原因接得上做法", "範圍和資料放回適合的位置", "先定內容，製作後再檢查", "檔名跟著版本一起更新"],
}


def revise_plan(scene, shots):
    n = scene["number"]
    if n == 21:
        for shot in shots:
            shot["minimum_seconds"] = 7.0
    if n == 33:
        # Keep all four precise-reading source pages visible together.
        shots = shots[:2] + [{"kind": "grid", "version": 6, "pages": [6, 8, 9, 10],
            "headline": "數字與條件，仍需要精確閱讀", "note": "預算、時程、成效、驗收"},
            {"kind": "thesis", "headline": "圖片幫助理解，條件保持清楚", "items": ["情境圖：說明背景", "數字與條件：精確閱讀"],
             "note": "情境示意不是實際現場紀錄。"}]
    if n in CUES:
        assert len(shots) == len(CUES[n]), (n, len(shots))
        for shot, cue in zip(shots, CUES[n]):
            shot["cue"] = cue
    chats = [shot for shot in shots if shot["kind"] == "chat"]
    if chats:
        assert len(chats) == len(FOCUS[n]), (n, len(chats))
        for shot, headline in zip(chats, FOCUS[n]):
            shot["headline"] = headline
    return shots


def minimum_seconds(shot):
    if "minimum_seconds" in shot:
        return shot["minimum_seconds"]
    if shot["kind"] == "chat":
        # An original record with a large takeaway, not a forced full-speed reading exercise.
        return max(4.2, min(7.0, len(normalize(shot["text"])) / 13))
    if shot["kind"] == "checklist":
        return 5.0
    return 2.5 if shot["kind"] in {"slide", "grid", "compare"} else 3.3


def cue_time(scene, phrase):
    if not phrase:
        return None
    index = normalize(scene["text"]).find(normalize(phrase))
    if index < 0:
        return None
    words = word_character_times(scene.get("timed_words") or read_json(WORK / "vo" / f"{scene['id']}.json")["words"])
    return scene["audio_start"] + words[index][0]


def allocate(scene, shots):
    start, end = scene["start_frame"], scene["end_frame"]
    floors = [round(minimum_seconds(shot) * FPS) for shot in shots]
    assert sum(floors) <= end - start, (scene["id"], sum(floors), end - start)
    weights = [max(1, len(normalize(shot.get("text", ""))) / 50) for shot in shots]
    spare = end - start - sum(floors)
    bounds = {0: start, len(shots): end}
    for i in range(1, len(shots)):
        target = cue_time(scene, shots[i].get("cue"))
        desired = round(target * FPS) if target is not None else round(start + sum(floors[:i]) + spare * sum(weights[:i]) / sum(weights))
        bounds[i] = max(bounds[i - 1] + floors[i - 1], min(end - sum(floors[i:]), desired))
        if target is not None:
            shots[i]["cue_offset_sec"] = round(bounds[i] / FPS - target, 3)
    return bounds


def events_for(shot, scene):
    kind = shot["kind"]
    duration = shot["frames"] / FPS
    start = shot["start_frame"] / FPS
    entries = []

    def add(selector, default, cue=None, effect="reveal"):
        actual = cue_time(scene, cue)
        at = actual - start if actual is not None and start <= actual < start + duration else default
        at = max(0, min(duration - 1.2, at))
        entries.append({"selector": selector, "at": round(at * FPS) / FPS,
                        "effect": effect, "cue": cue, "cue_matched": actual is not None and start <= actual < start + duration})

    if kind == "compare":
        add(".compare>div:nth-child(2)", min(1.2, duration * .3),
            "三個月" if scene["number"] == 7 else None)
        add(".comparison-note", duration * .60)
    elif kind == "rewrite":
        for i, pair in enumerate(shot["pairs"]):
            add(f".after-copy:nth-of-type({4 + i * 2})", .7 + .8 * i,
                "再看右邊" if scene["number"] == 21 and shot["id"].endswith("01") else None)
    elif kind in {"flow", "thesis", "quotes", "tool", "recap", "checklist", "layers"}:
        items = shot["items"]
        for i, item in enumerate(items):
            # First item is established immediately; subsequent concepts follow the voice.
            if i:
                cue = item.replace("？", "").split("\n")[-1]
                aliases = {"對照紀錄": "先找異常", "確認原因": "確認原因", "留下設定": "留下紀錄", "比較結果": "比較結果",
                           "用量": "用量怎麼變", "節省估算": "節省如何估算", "實際帳單": "實際付了多少"}
                add(f".flow-item:nth-child({i + 1})", duration * .65 * i / max(1, len(items)-1), aliases.get(cue, cue))
        if shot.get("note"):
            add(".flow-note", min(duration * .72, duration - 2))
    elif kind in {"slide", "grid"}:
        add(".annotation .takeaway", .3)
        if shot.get("note"):
            add(".annotation .note", min(1.5, duration * .45))
    # Chat originals and cover hook are stable and readable from frame zero.
    return entries
