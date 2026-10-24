"""TRANSCRIPT.txt: timestamped narration by chapter plus the on-screen Copilot dialogue (verbatim V11)."""
import json
from script_io import ROOT

CHAT = {"S02": [("02", 0)], "S04": [("04", 0)], "S05": [("05", 0)], "S06": [("06", 0)], "S09": [("09", 0)],
        "S10": [("10", 0)], "S11": [("11", 0)], "S14": [("14", 0)], "S15": [("15", 0)], "S16": [("16", 0)],
        "S17": [("17", 0)], "S20": [("20", 0)], "S22": [("22", 0)], "S27": [("27", 0)], "S28": [("28", 0)],
        "S31": [("31", 0)], "S35": [("35", 0), ("35", 1)]}
ROLE = {"AI 提問": "Copilot", }
# on-screen notes worth keeping in the transcript (links, availability caveats)
NOTES = {"S22": ["＊說人話、子代理為自訂技能，請依公司 Copilot 實際開放的功能操作",
                 "＊說人話 Skill：https://github.com/Raymondhou0917/speak-human-tw（這邊細節不多說，請大家可以自行研究）"],
         "S30": ["01 交給 Copilot：台達投影片範本 .pptx ＋「請整理成一個技能」",
                 "02 新增技能：＋ → 選擇技能 → 管理技能 → 新增技能",
                 "03 @ 叫出來：@Delta Visual Explainer",
                 "＊技能存在自己的 OneDrive「技能」資料夾，僅供個人使用；能否使用依公司 Copilot 授權與設定而定"]}


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def main():
    tl = json.loads((ROOT / "work/timeline.json").read_text())
    dlg = json.loads((ROOT / "work/dialogue-v11.json").read_text())
    out = ["用 AI 協作投影片：從一句要求，到能開會的提案（V5 動態版）", "逐字稿（旁白＋畫面上的 Copilot 對話原文）",
           f"片長 {mmss(tl['total'])}　旁白：ElevenLabs Eleven v4（Yu，台灣華語）", ""]
    for s in tl["sections"]:
        if s["id"].startswith("R"):
            out += ["", f"【{s['title']}】", ""]
            continue
        if s["type"] == "flip":
            out.append(f"[{mmss(s['start'])}] （翻閱 Slides_{s['deck']}.pptx，共 {s['pages']} 頁，每頁 2 秒）")
            out += [f"    第 {r['page']} 頁：{r['text']}" for r in s["remarks"]]
            continue
        out.append(f"[{mmss(s['start'])}] {s['clean_text']}")
        for screen, i in CHAT.get(s["id"], []):
            block = dlg[screen][i]
            who = "Copilot" if "AI" in block["label"] else "我"
            text = block["text"].replace("**", "").replace("\n", "\n        ")
            out.append(f"    〔畫面・{who}〕{text}")
        out += [f"    〔畫面註記〕{n}" for n in NOTES.get(s["id"], [])]
    (ROOT / "TRANSCRIPT.txt").write_text("\n".join(out) + "\n")
    print(len(out), "lines")


if __name__ == "__main__":
    main()
