"""Voice-clocked cue sheet: real narration timings → per-scene CUE objects.

Reads ../work/lyrics.json (caption lines aligned to the recording) and ../work/transcript.json
(per-character times). Scene spans tile 0 → total with boundaries at the midpoint of the gap
between scenes. Each named cue is the start time of a spoken phrase, slot-local. Writes
../work/cues.json and injects `const CUE = {...}` + data-duration into compositions/sNN.html.
Re-run after any re-recording; nothing in the scenes hardcodes speech times.
"""
import json
import re
from pathlib import Path

HF = Path(__file__).resolve().parent.parent
WORK = HF.parent / "work"
TR = 0.8
lines = json.loads((WORK / "lyrics.json").read_text())["lines"]
chars = json.loads((WORK / "transcript.json").read_text())["words"]
TOTAL = round(float(__import__("subprocess").check_output(
    ["soxi", "-D", str(WORK / "narration.wav")]).decode().strip()), 3)

SPEC = {
    "S01": ["提心吊膽", "衛生紙", "肛門口還腫", "很多人", "怕痛", "怕開刀", "不好意思", "痔瘡是肛門最常見", "最常見", "來看醫生"],
    "S02": ["痔瘡是肛門的血管", "排便", "懷孕", "年紀", "鬆弛", "依脫出", "第一級", "第二級", "但是會自己", "第三級", "第四級", "怎麼推"],
    "S03": ["第一二級", "飲食", "多喝水", "用藥", "如果已經", "常常出血", "脫出", "腫痛", "保守治療", "評估手術", "長期出血",
            "需要醫師", "要不要開刀", "最後由醫師", "一起做決定"],
    "S04": ["我們的微創", "小傷口", "細細地分離", "避免控制", "盡量保留", "平整地貼回", "內痔", "必要時"],
    "S05": ["手術前兩天", "前一晚", "術前八小時", "手術當天", "麻醉專科醫師會", "你會像做", "睡著", "鍾醫師再加上",
            "手術大約一小時", "醒來", "從到院", "不需要住院"],
    "S06": ["回家後", "坐", "站", "走路", "正常地排便", "頭一週", "按時吃", "多半就能緩解", "上完廁所", "擦藥膏", "不用換藥",
            "不用坐浴", "建議你休息", "兩週內", "之後保持"],
    "S07": ["鍾醫師有", "五年以上", "做過近萬例", "她和全女性", "麻醉", "從術前準備", "恢復室", "每一步", "痔瘡不用再忍",
            "先來門診", "再一起決定", "然後記得", "男病人"],
    "S08": ["如一聯合", "零二", "二七五五", "零零七七", "空空七七", "記得來電"],
}
KEY = {  # readable cue names (same order as SPEC)
    "S01": ["chip1", "chip2", "chip3", "b", "w1", "w2", "w3", "c", "ul", "sub"],
    "S02": ["a", "cause1", "cause2", "cause3", "sag", "b", "g1", "g2", "back", "g3", "g4", "g4b"],
    "S03": ["a", "con1", "con2", "con3", "right", "k1", "k2", "k3", "k4", "stamp", "note", "n2", "doc", "d2", "together"],
    "S04": ["h", "cut", "lift", "safe", "keep", "flat", "p1", "p2"],
    "S05": ["p1", "p2", "p3", "day", "st1", "st2", "zzz", "st3", "op", "wake", "total", "badge"],
    "S06": ["a", "q1", "q2", "q3", "q4", "b", "meds", "relief", "c", "ointment", "nochange", "nositz", "d1", "d2", "note"],
    "S07": ["a", "count", "st2", "team", "c2", "rooms", "r3", "with", "end", "e2", "e3", "men", "menB"],
    "S08": ["name", "n1", "n2", "n3", "kk", "call"],
}

ids = [f"S0{i}" for i in range(1, 9)]
first = {s: min(l["start"] for l in lines if l["section"] == s) for s in ids}
last = {s: max(l["end"] for l in lines if l["section"] == s) for s in ids}
bounds = [0.0] + [round((last[ids[i - 1]] + first[ids[i]]) / 2, 3) for i in range(1, len(ids))] + [TOTAL]

VARIANTS = str.maketrans("周衝松裏", "週沖鬆裡")
stream = "".join(c["word"] for c in chars).translate(VARIANTS)
scenes = []
for i, sid in enumerate(ids):
    span0, span1 = bounds[i], bounds[i + 1]
    slot0 = span0 - (TR / 2 if i > 0 else 0)
    slot1 = span1 + (TR / 2 if i < len(ids) - 1 else 0)
    # character window for this scene
    lo = next(k for k, c in enumerate(chars) if c["start"] >= span0 - 0.05)
    hi = max(k for k, c in enumerate(chars) if c["start"] < span1) + 1
    pos = lo
    cue = {}
    for name, phrase in zip(KEY[sid], SPEC[sid]):
        j = stream.find(phrase, pos, hi)
        if j < 0:
            raise SystemExit(f"{sid}: phrase {phrase!r} not found after char {pos}")
        cue[name] = round(chars[j]["start"] - slot0, 3)
        pos = j + 1
    cue["lines"] = [[round(l["start"] - slot0, 3), round(l["end"] - slot0, 3)] for l in lines if l["section"] == sid]
    cue["speechEnd"] = round(last[sid] - slot0, 3)
    dur = round(slot1 - slot0, 3)
    cue["dur"] = dur
    scenes.append({"id": sid, "slot_start": round(slot0, 3), "slot_dur": dur, "span_start": span0, "span_end": span1, "cue": cue})

    comp = HF / "compositions" / f"{sid.lower()}.html"
    if comp.exists():
        src = comp.read_text()
        src = re.sub(r"const CUE = /\*CUE\*/.*?/\*END-CUE\*/;", "const CUE = /*CUE*/" + json.dumps(cue) + "/*END-CUE*/;", src, flags=re.S)
        src = re.sub(r'(data-composition-id="' + sid.lower() + r'" data-width="1920" data-height="1080" data-duration=")[0-9.]+(")',
                     r"\g<1>" + str(dur) + r"\g<2>", src)
        comp.write_text(src)

(WORK / "cues.json").write_text(json.dumps({"transition": TR, "total": TOTAL, "scenes": scenes}, ensure_ascii=False, indent=1))
for s in scenes:
    print(f"{s['id']} span {s['span_start']:7.2f}-{s['span_end']:7.2f}  slot {s['slot_start']:7.2f}+{s['slot_dur']:6.2f}  "
          + " ".join(f"{k}={v}" for k, v in s["cue"].items() if k not in ("lines", "dur", "speechEnd")))
