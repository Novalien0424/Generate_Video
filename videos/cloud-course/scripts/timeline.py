"""Narration is the clock: turn one unit's finished ElevenLabs takes into the film's timing layer.

Usage (repo root):
    .venv-mv/bin/python videos/cloud-course/scripts/timeline.py ch01

Reads  <unit>/STORYBOARD.md   fps, groups, one `## Scene Sxx — title` per scene (group, pad_after,
                              beat table whose second column is the cue quote 「…」 or `(pad)`)
       <unit>/SCRIPT.md       unit title, scene ids and NARRATION (cross-checked, never edited)
       <unit>/work/voice/takes/<unit>-Sxx.{mp3,json}   one take per scene (clean_text, clean_timing)
Writes <unit>/work/narration.wav     48 kHz 16-bit stereo (dual mono) master, takes placed unstretched
       <unit>/work/timeline.json     frames, groups, scenes, speech span, per-character times
       <unit>/work/cues.json         one entry per storyboard beat, resolved from the quoted words
       <unit>/work/captions.json|srt clause-level soft subtitles from the character times
       <unit>/TRANSCRIPT.txt         title, scene titles and narration, film length

Timing rules (PROGRESS.md): scene 1 starts at frame 0 with its take placed LEAD s in; every later
take sits on its scene's first frame. Scene length = max(take duration, last character end + TAIL)
+ pad_after (+ LEAD for scene 1), rounded up to a whole frame. Scenes follow with no gap; a group's
span is the sum of its scenes. Audio is never stretched or trimmed.

A cue that is missing, ambiguous or out of order stops the unit before anything is written.
"""
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]  # videos/cloud-course
SR = 48000
LEAD = 0.3      # film start -> first take
TAIL = 0.2      # after the last character's end, before pad_after
PAD_CUE = 0.3   # a (pad) beat lands this long after speech_end
EPS = 1e-6      # float slack when converting seconds to frames

# captions
CAP_SOFT_AT = 8      # break at ，；： once a line has this many spoken characters
CAP_MAX = 20         # displayed characters per line
CAP_LEAD, CAP_LINGER, CAP_GAP, CAP_MIN = 0.08, 0.25, 0.02, 0.8
HARD, SOFT = "。！？", "，；："
OPEN, CLOSE = "「『（", "」』）"
BREAK_AFTER = "，、；：。！？"
PUNCT_RE = re.compile(r"[\s，。、；：！？「」『』（）…—,.!?;:\"'“”‘’]")

# jieba's bundled dictionary is simplified Chinese and splits Traditional terms (後/端, 資料/庫);
# these course words must stay whole when a long line is split.
VOCAB = """前端 後端 資料庫 儲存空間 物件儲存 雲端 雲端產品 雲端廠商 機房 機器 電腦 遠端 網路 冷氣
波波茶舖 茶舖 珍珠奶茶 手搖飲店 點餐 菜單 按鈕 購物車 瀏覽器 櫃檯 吧台 店員 帳本 倉庫 照片 影片 發票 檔案
訂單 訂單編號 訂單成立 送出訂單 下單 結帳 付款 扣款 通知 價錢 總金額 營業 庫存 重算 一塊錢 珍珠
研發 請求 回覆 路徑 方塊 分工 步驟 轉圈圈 格子 灰色 狀況 示範 隔天 登入
微服務 服務 單體式架構 同步呼叫 非同步 訊息佇列 佇列 逾時 部署 維運 上線 程式 功能 小組 錯字 成績單
團隊 人手 窗口 規則 買一送一 時間上限 上限 生意 麻煩 手機 畫面 資料 這一集 下一集""".split()


class TimelineError(Exception):
    pass


# ---------------------------------------------------------------- frames

def ceil_frames(seconds, fps):
    """Whole frames that cover `seconds` (rounded up, tolerant of float noise: 2.2 s -> 66)."""
    return math.ceil(seconds * fps - EPS)


def floor_frame(t, fps):
    """The frame a time falls in (0.7 s at 30 fps -> 21, not 20)."""
    return math.floor(t * fps + EPS)


def scene_frames(take_dur, last_end, pad_after, lead, fps):
    return ceil_frames(max(take_dur, last_end + TAIL) + pad_after + lead, fps)


# ---------------------------------------------------------------- parsing

SCENE_RE = re.compile(r"^## Scene (S\w+)\s+[—–-]+\s+(.+?)\s*$")
GROUP_RE = re.compile(r"\b([A-Z][A-Za-z0-9]*)\s*=\s*(S\d+[A-Za-z]?)(?:\s*[–—-]\s*(S\d+[A-Za-z]?))?")


def parse_cue_cell(cell):
    """`「…」` -> ('quote', inner text, outer quotes removed, inner 「」 kept); `(pad)` -> ('pad', None)."""
    cell = cell.strip()
    if cell == "(pad)":
        return "pad", None
    if len(cell) >= 3 and cell[0] == "「" and cell[-1] == "」":
        return "quote", cell[1:-1]
    raise TimelineError(f"cue cell is neither a 「…」 quote nor (pad): {cell!r}")


def parse_storyboard(text):
    """-> {fps, groups: [(gid, [sid…])], scenes: [{id, title, group, pad_after, beats}]}.
    Each beat: {n, kind, cue}. Raises TimelineError listing every format problem."""
    errors = []
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise TimelineError("STORYBOARD.md has no frontmatter")
    front = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            front[k.strip()] = v.strip()
    try:
        fps = int(front["fps"])
    except (KeyError, ValueError):
        raise TimelineError("frontmatter needs an integer fps")

    scenes, cur = [], None
    for ln, line in enumerate(text.splitlines(), 1):
        sm = SCENE_RE.match(line)
        if sm:
            cur = {"id": sm.group(1), "title": sm.group(2), "group": None, "pad_after": None, "beats": []}
            scenes.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("## ") or line.startswith("# "):
            cur = None
            continue
        bm = re.match(r"^- (group|pad_after):\s*(.*?)\s*$", line)
        if bm:
            key, val = bm.groups()
            if key == "group":
                cur["group"] = val
            else:
                try:
                    cur["pad_after"] = float(val)
                except ValueError:
                    errors.append(f"{cur['id']}: pad_after is not a number: {val!r}")
            continue
        if line.startswith("|"):
            if re.fullmatch(r"[\s|:\-]+", line.strip()):
                continue  # separator row
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] == "#" and cells[1].startswith("cue"):
                continue  # header row: | # | cue … |
            if len(cells) < 2 or not cells[0].isdigit():
                errors.append(f"{cur['id']} line {ln}: beat row has no beat number: {line!r}")
                continue
            n = int(cells[0])
            try:
                kind, cue = parse_cue_cell(cells[1])
            except TimelineError as e:
                errors.append(f"{cur['id']} beat {n}: {e}")
                continue
            if any(b["n"] == n for b in cur["beats"]):
                errors.append(f"{cur['id']} beat {n}: duplicate beat number")
            cur["beats"].append({"n": n, "kind": kind, "cue": cue})

    ids = [s["id"] for s in scenes]
    if len(set(ids)) != len(ids):
        errors.append(f"duplicate scene ids: {ids}")
    for s in scenes:
        if s["group"] is None:
            errors.append(f"{s['id']}: missing `- group:`")
        if s["pad_after"] is None:
            errors.append(f"{s['id']}: missing `- pad_after:`")
        if not s["beats"]:
            errors.append(f"{s['id']}: no beat rows")

    # groups: frontmatter ranges, which must agree with each scene's `- group:` and be contiguous
    groups = []
    for gid, a, b in GROUP_RE.findall(front.get("groups", "")):
        b = b or a
        if a not in ids or b not in ids or ids.index(b) < ids.index(a):
            errors.append(f"group {gid}: range {a}–{b} does not match the scene list")
            continue
        groups.append((gid, ids[ids.index(a):ids.index(b) + 1]))
    if not groups:
        groups = []
        for s in scenes:
            if not groups or groups[-1][0] != s["group"]:
                groups.append((s["group"], []))
            groups[-1][1].append(s["id"])
    covered = [sid for _, g in groups for sid in g]
    if covered != ids:
        errors.append(f"groups {[(g, s) for g, s in groups]} do not cover the scenes {ids} in order")
    by_id = {s["id"]: s for s in scenes}
    for gid, members in groups:
        for sid in members:
            if sid in by_id and by_id[sid]["group"] not in (None, gid):
                errors.append(f"{sid}: `- group: {by_id[sid]['group']}` but frontmatter puts it in {gid}")
    if [g for g, _ in groups] != list(dict.fromkeys(g for g, _ in groups)):
        errors.append("a group id appears twice in the frontmatter")
    if errors:
        raise TimelineError("\n".join(errors))
    return {"fps": fps, "groups": groups, "scenes": scenes}


def parse_script(text):
    """-> (unit title, {sid: {title, narration}}) in file order."""
    m = re.search(r"^# (.+?)\s*$", text, re.M)
    title = m.group(1) if m else ""
    sections, cur, mode = {}, None, None
    for line in text.splitlines():
        hm = re.match(r"^## (S\w+)\s*\|\s*(.+?)\s*$", line)
        if hm:
            cur = sections.setdefault(hm.group(1), {"title": hm.group(2), "narration": ""})
            mode = None
            continue
        if cur is None:
            continue
        km = re.match(r"^([A-Z]+):\s*(.*)$", line)
        if km:
            mode = km.group(1)
            if mode == "NARRATION" and km.group(2):
                cur["narration"] += km.group(2).strip()
            continue
        if mode == "NARRATION" and line.strip():
            cur["narration"] += line.strip()
    return title, sections


# ---------------------------------------------------------------- cues

def is_punct(ch):
    return bool(PUNCT_RE.fullmatch(ch))


def find_all(text, sub):
    """Every start index of sub in text, overlapping matches included."""
    out, i = [], text.find(sub)
    while i >= 0:
        out.append(i)
        i = text.find(sub, i + 1)
    return out


def _strip_marks(s):
    keep = [(i, ch) for i, ch in enumerate(s) if not is_punct(ch)]
    return "".join(ch for _, ch in keep), [i for i, _ in keep]


def spelling_hint(text, cue):
    """If the cue only matches once quote marks/punctuation are ignored, show how the text spells it."""
    norm_text, index = _strip_marks(text)
    norm_cue, _ = _strip_marks(cue)
    if not norm_cue:
        return ""
    hits = find_all(norm_text, norm_cue)
    if not hits:
        return ""
    spelled = []
    for h in hits[:3]:
        a, b = index[h], index[h + len(norm_cue) - 1] + 1
        quotes = OPEN + CLOSE + "\"'“”‘’"
        while cue[0] in quotes and a > 0 and text[a - 1] in quotes:
            a -= 1
        while cue[-1] in quotes and b < len(text) and text[b] in quotes:
            b += 1
        spelled.append("「" + text[a:b] + "」")
    return f"; ignoring punctuation it matches {' / '.join(spelled)} — fix the quote in STORYBOARD.md"


def resolve_scene_cues(scene, fps):
    """Resolve one scene's beats to film times.

    scene: {id, clean_text, char_start, char_end (film s per character), speech_end, start_f, dur_f,
            group, group_start_f, beats: [{n, kind, cue}]}
    -> (cues, errors). A quote must occur exactly once in clean_text; beats must not go backwards.
    """
    sid, text = scene["id"], scene["clean_text"]
    start_s, group_s = scene["start_f"] / fps, scene["group_start_f"] / fps
    end_f = scene["start_f"] + scene["dur_f"]
    cues, errors, prev = [], [], None
    for b in scene["beats"]:
        label = f"{sid} beat {b['n']}"
        if b["kind"] == "pad":
            pos, t = len(text), scene["speech_end"] + PAD_CUE
            t_end = t
        else:
            hits = find_all(text, b["cue"])
            if not hits:
                errors.append(f"{label}: 「{b['cue']}」 not found in clean_text"
                              + spelling_hint(text, b["cue"]))
                continue
            if len(hits) > 1:
                errors.append(f"{label}: 「{b['cue']}」 occurs {len(hits)} times in clean_text "
                              f"(chars {hits}); quote more words to make it unique")
                continue
            pos = hits[0]
            t = scene["char_start"][pos]
            t_end = scene["char_end"][pos + len(b["cue"]) - 1]
        t, t_end = round(t, 3), round(t_end, 3)
        if prev is not None and pos < prev[1]:
            errors.append(f"{label}: 「{b['cue'] or '(pad)'}」 is out of order: it starts at char {pos} "
                          f"(t={t:.3f}) before beat {prev[0]} (char {prev[1]}, t={prev[2]:.3f})")
            continue
        frame = floor_frame(t, fps)
        if not scene["start_f"] <= frame < end_f:
            errors.append(f"{label}: resolves to frame {frame}, outside the scene "
                          f"[{scene['start_f']}, {end_f})")
            continue
        prev = (b["n"], pos, t)
        cues.append({
            "id": f"{sid}-b{b['n']:02d}", "scene": sid, "group": scene["group"], "beat": b["n"],
            "kind": b["kind"], "cue": b["cue"] if b["kind"] == "quote" else "(pad)",
            "char": pos if b["kind"] == "quote" else None,
            "t": t, "frame": frame, "t_end": t_end,
            "t_local": round(t - start_s, 3), "frame_local": frame - scene["start_f"],
            "t_group": round(t - group_s, 3), "frame_group": frame - scene["group_start_f"],
        })
    return cues, errors


# ---------------------------------------------------------------- captions

_JIEBA = None


def _jieba():
    """jieba with the course vocabulary, or False when it is not installed."""
    global _JIEBA
    if _JIEBA is None:
        try:
            import jieba
        except ImportError:
            print("WARNING: jieba is not installed in this Python; captions break at punctuation only",
                  file=sys.stderr)
            _JIEBA = False
        else:
            jieba.setLogLevel(60)
            for w in VOCAB:
                jieba.add_word(w)
            _JIEBA = jieba
    return _JIEBA


def break_positions(text):
    """Offsets b where a line may break between text[b-1] and text[b]: after punctuation, and at
    jieba word edges; never inside 「」/『』/（）, inside an ASCII word, or before punctuation."""
    cand = {i + 1 for i, ch in enumerate(text) if ch in BREAK_AFTER}
    jb = _jieba()
    if jb:
        pos = 0
        for w in jb.cut(text, HMM=True):
            pos += len(w)
            cand.add(pos)
    depth, bad = 0, set()
    for i, ch in enumerate(text):
        depth += (ch in OPEN) - (ch in CLOSE)
        if depth > 0:
            bad.add(i + 1)
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if nxt and re.match(r"[A-Za-z0-9]", ch) and re.match(r"[A-Za-z0-9]", nxt):
            bad.add(i + 1)
        if nxt and (nxt in BREAK_AFTER or nxt in CLOSE):
            bad.add(i + 1)
    return sorted(b for b in cand - bad if 0 < b < len(text))


def display(text, lo, hi):
    """The caption line for text[lo:hi]: leading/trailing punctuation dropped (？！ and closing
    quotes kept at the end)."""
    s = re.sub(r"^[\s，。、；：！？」』）]+", "", text[lo:hi])
    s = re.sub(r"[\s，。、；：]+$", "", s)
    return re.sub(r"[，。、；：](?=[」』）]$)", "", s)


def short_tail(text, start, i):
    """True when the clause after the soft break at i has ≤ 3 spoken characters and still fits on
    this line (keeps 「…繼續的，就要等；」 together instead of opening the next line with 就要等).
    Never across ：, which introduces what follows it."""
    if text[i] == "：":
        return False
    j = next((k for k in range(i + 1, len(text)) if text[k] in SOFT + HARD), None)
    if j is None:
        return False
    tail = sum(not is_punct(c) for c in text[i + 1:j])
    return 0 < tail <= 3 and len(display(text, start, j + 1)) <= CAP_MAX


def clauses(text):
    """Break at 。！？ and at ，；： once the line has CAP_SOFT_AT spoken characters (outside quotes)."""
    out, start, visible, depth = [], 0, 0, 0
    for i, ch in enumerate(text):
        if not is_punct(ch):
            visible += 1
        depth += (ch in OPEN) - (ch in CLOSE)
        closes_sentence = ch in CLOSE and depth <= 0 and i > 0 and text[i - 1] in HARD
        soft = ch in SOFT and visible >= CAP_SOFT_AT and not short_tail(text, start, i)
        if closes_sentence or (depth <= 0 and (ch in HARD or soft)):
            out.append((start, i + 1))
            start, visible = i + 1, 0
    if start < len(text):
        out.append((start, len(text)))
    return out


def split_long(text, lo, hi, bounds, max_chars=CAP_MAX):
    """Split [lo, hi) at the allowed break nearest its middle (a punctuation break is preferred)
    until every line fits max_chars."""
    if len(display(text, lo, hi)) <= max_chars:
        return [(lo, hi)]
    mid = (lo + hi) / 2
    options = [b for b in bounds if lo + 4 <= b <= hi - 4]
    if not options:
        return [(lo, hi)]
    cut = min(options, key=lambda b: abs(b - mid) - (5 if text[b - 1] in BREAK_AFTER else 0))
    return split_long(text, lo, cut, bounds, max_chars) + split_long(text, cut, hi, bounds, max_chars)


def scene_captions(sid, text, char_start, char_end):
    bounds = break_positions(text)
    caps = []
    for lo, hi in clauses(text):
        for a, b in split_long(text, lo, hi, bounds):
            body = [i for i in range(a, b) if not is_punct(text[i])]
            line = display(text, a, b)
            if not body or not line:
                continue
            caps.append({"scene": sid, "text": line,
                         "start": char_start[body[0]] - CAP_LEAD,
                         "end": char_end[body[-1]] + CAP_LINGER,
                         "break": "punct" if text[b - 1] in BREAK_AFTER + CLOSE or b == len(text) else "word"})
    return caps


def settle_captions(caps, total):
    """Sort, remove overlaps, then stretch short cues toward CAP_MIN into the free time around them."""
    caps.sort(key=lambda c: c["start"])
    for i, c in enumerate(caps):
        c["start"] = max(0.0, c["start"])
        nxt = caps[i + 1]["start"] if i + 1 < len(caps) else total
        c["end"] = min(c["end"], nxt - CAP_GAP, total)
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["start"] if i + 1 < len(caps) else total
        prev_end = caps[i - 1]["end"] if i else 0.0
        if c["end"] - c["start"] < CAP_MIN:
            c["end"] = min(c["start"] + CAP_MIN, nxt - CAP_GAP, total)
        if c["end"] - c["start"] < CAP_MIN:
            c["start"] = max(c["end"] - CAP_MIN, prev_end + CAP_GAP, 0.0)
        c["start"], c["end"] = round(c["start"], 3), round(c["end"], 3)
        assert c["end"] > c["start"], c
    return caps


def srt(caps):
    def ts(t):
        ms = max(0, round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n"
                     for i, c in enumerate(caps, 1))


# ---------------------------------------------------------------- audio

def decode(mp3):
    """Decode a take with ffmpeg to 48 kHz mono float."""
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(mp3), "-map", "0:a:0",
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-acodec", "pcm_f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def write_wav(path, mono):
    pcm = np.clip(np.round(mono * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())
    return int(np.max(np.abs(pcm.astype(np.int32)))) if len(pcm) else 0


def mmss(t):
    t = round(t, 1)
    m = int(t // 60)
    return f"{m}:{t - 60 * m:04.1f}"


# ---------------------------------------------------------------- build

def build(unit):
    udir = ROOT / unit
    work, takes = udir / "work", udir / "work/voice/takes"
    sb = parse_storyboard((udir / "STORYBOARD.md").read_text(encoding="utf-8"))
    fps = sb["fps"]
    title, script = parse_script((udir / "SCRIPT.md").read_text(encoding="utf-8"))
    errors, notes = [], []

    sb_ids = [s["id"] for s in sb["scenes"]]
    if list(script) != sb_ids:
        errors.append(f"SCRIPT.md scenes {list(script)} != STORYBOARD.md scenes {sb_ids}")
    for s in sb["scenes"]:
        if s["id"] in script and script[s["id"]]["title"] != s["title"]:
            notes.append(f"{s['id']} title: STORYBOARD 「{s['title']}」 vs SCRIPT 「{script[s['id']]['title']}」"
                         " (STORYBOARD used)")

    # load + decode every take, size every scene
    gid_of = {sid: gid for gid, members in sb["groups"] for sid in members}
    scenes, audio, cursor = [], [], 0
    for k, s in enumerate(sb["scenes"]):
        sid = s["id"]
        jp, mp = takes / f"{unit}-{sid}.json", takes / f"{unit}-{sid}.mp3"
        if not (jp.exists() and mp.exists()):
            errors.append(f"{sid}: take missing ({jp.name} / {mp.name})")
            continue
        rec = json.loads(jp.read_text(encoding="utf-8"))
        text, timing = rec["clean_text"], rec["clean_timing"]
        if "".join(c["char"] for c in timing) != text or not timing:
            errors.append(f"{sid}: clean_timing does not spell clean_text")
            continue
        if any(c.get("start") is None or c.get("end") is None for c in timing):
            errors.append(f"{sid}: clean_timing has characters without times")
            continue
        narr = script.get(sid, {}).get("narration")
        if narr is not None and narr != text:
            i = next((j for j, (x, y) in enumerate(zip(narr, text)) if x != y), min(len(narr), len(text)))
            notes.append(f"{sid}: SCRIPT.md NARRATION differs from the take's clean_text at char {i} "
                         f"(script …{narr[max(0, i - 6):i + 6]}… / take …{text[max(0, i - 6):i + 6]}…)")
        pcm = decode(mp)
        take_dur = len(pcm) / SR
        lead = LEAD if k == 0 else 0.0
        dur_f = scene_frames(take_dur, timing[-1]["end"], s["pad_after"], lead, fps)
        start = cursor / fps
        at = start + lead
        spoken = [i for i, c in enumerate(timing) if not is_punct(c["char"])]
        scenes.append({
            "id": sid, "title": s["title"], "group": gid_of[sid], "start_f": cursor, "dur_f": dur_f,
            "take": f"{unit}/work/voice/takes/{mp.name}", "take_at": at, "take_dur": take_dur,
            "pad_after": s["pad_after"], "clean_text": text,
            "char_start": [at + c["start"] for c in timing], "char_end": [at + c["end"] for c in timing],
            "speech_start": at + timing[spoken[0]]["start"], "speech_end": at + timing[spoken[-1]]["end"],
            "beats": s["beats"],
        })
        audio.append((round(at * SR), pcm))
        cursor += dur_f
    total_f = cursor

    groups, by_id = [], {s["id"]: s for s in scenes}
    for gid, members in sb["groups"]:
        ms = [by_id[m] for m in members if m in by_id]
        if not ms:
            continue
        groups.append({"id": gid, "scenes": members, "start_f": ms[0]["start_f"],
                       "dur_f": sum(m["dur_f"] for m in ms)})
    gstart = {g["id"]: g["start_f"] for g in groups}

    cues = []
    for s in scenes:
        s["group_start_f"] = gstart[s["group"]]
        c, e = resolve_scene_cues(s, fps)
        cues += c
        errors += e
    if errors:
        raise TimelineError("\n".join(errors))

    # ---- write: narration master
    work.mkdir(parents=True, exist_ok=True)
    n = total_f * SR // fps
    assert total_f * SR % fps == 0, "sample rate must be a whole number of samples per frame"
    mix = np.zeros(n, dtype=np.float64)
    for i0, pcm in audio:
        assert i0 + len(pcm) <= n, "take runs past the end of the film"
        assert not np.any(mix[i0:i0 + len(pcm)]), "takes overlap"
        mix[i0:i0 + len(pcm)] += pcm
    peak_float = float(np.max(np.abs(mix)))
    if peak_float >= 1.0:
        raise TimelineError(f"narration peaks at {peak_float:.3f} (≥ 0 dBFS); a take is clipped")
    peak = write_wav(work / "narration.wav", mix)

    # ---- timeline.json
    r3 = lambda xs: [round(x, 3) for x in xs]
    out_scenes = []
    for s in scenes:
        st = s["start_f"] / fps
        out_scenes.append({
            "id": s["id"], "title": s["title"], "group": s["group"],
            "start_f": s["start_f"], "dur_f": s["dur_f"], "start_f_in_group": s["start_f"] - s["group_start_f"],
            "start": round(st, 4), "dur": round(s["dur_f"] / fps, 4),
            "speech_start": round(s["speech_start"], 3), "speech_end": round(s["speech_end"], 3),
            "speech_start_local": round(s["speech_start"] - st, 3), "speech_end_local": round(s["speech_end"] - st, 3),
            "pad_after": s["pad_after"],
            "take": s["take"], "take_at": round(s["take_at"], 6), "take_at_local": round(s["take_at"] - st, 6),
            "take_dur": round(s["take_dur"], 4),
            "clean_text": s["clean_text"],
            "char_times": r3(s["char_start"]),
            "char_times_local": r3(x - st for x in s["char_start"]),
        })
    out_groups = [{**g, "start": round(g["start_f"] / fps, 4), "dur": round(g["dur_f"] / fps, 4)} for g in groups]
    timeline = {"unit": unit, "title": title, "fps": fps, "total_f": total_f, "total": round(total_f / fps, 4),
                "audio": f"{unit}/work/narration.wav", "lead": LEAD, "tail": TAIL,
                "groups": out_groups, "scenes": out_scenes}
    dump = lambda p, obj: p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    dump(work / "timeline.json", timeline)
    dump(work / "cues.json", cues)

    # ---- captions
    caps = []
    for s in scenes:
        caps += scene_captions(s["id"], s["clean_text"], s["char_start"], s["char_end"])
    caps = settle_captions(caps, total_f / fps)
    dump(work / "captions.json", [{k: c[k] for k in ("scene", "start", "end", "text")} for c in caps])
    (work / "captions.srt").write_text(srt(caps), encoding="utf-8")

    # ---- transcript
    lines = [title, ""]
    for s in scenes:
        lines += [s["title"], s["clean_text"], ""]
    lines.append(f"片長 {mmss(total_f / fps)}")
    (udir / "TRANSCRIPT.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {"unit": unit, "fps": fps, "timeline": timeline, "cues": cues, "captions": caps, "notes": notes,
            "peak": peak, "peak_float": peak_float,
            "beat_rows": sum(len(s["beats"]) for s in sb["scenes"])}


# ---------------------------------------------------------------- checks + report

def verify(res):
    """Read the outputs back and check the invariants. -> list of failure strings."""
    work = ROOT / res["unit"] / "work"
    tl = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
    cues = json.loads((work / "cues.json").read_text(encoding="utf-8"))
    caps = json.loads((work / "captions.json").read_text(encoding="utf-8"))
    fails, fps = [], tl["fps"]
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate,channels:format=duration",
         "-of", "json", str(work / "narration.wav")], capture_output=True, text=True, check=True).stdout)
    st, dur = probe["streams"][0], float(probe["format"]["duration"])
    if (st["codec_name"], int(st["sample_rate"]), st["channels"]) != ("pcm_s16le", SR, 2):
        fails.append(f"narration.wav format {st}")
    if abs(dur - tl["total_f"] / fps) > 1 / fps:
        fails.append(f"narration.wav lasts {dur:.4f} s, film is {tl['total_f'] / fps:.4f} s")
    res["wav_dur"] = dur
    cursor = 0
    for s in tl["scenes"]:
        if s["start_f"] != cursor:
            fails.append(f"{s['id']} starts at {s['start_f']}, expected {cursor} (gap or overlap)")
        cursor = s["start_f"] + s["dur_f"]
        if s["char_times"][0] < s["start"]:
            fails.append(f"{s['id']} first character {s['char_times'][0]} before scene start {s['start']}")
        if len(s["char_times"]) != len(s["clean_text"]):
            fails.append(f"{s['id']} char_times length {len(s['char_times'])} != clean_text {len(s['clean_text'])}")
    if cursor != tl["total_f"]:
        fails.append(f"scenes sum to {cursor} frames, total_f is {tl['total_f']}")
    sdur = {s["id"]: s for s in tl["scenes"]}
    for g in tl["groups"]:
        if g["dur_f"] != sum(sdur[x]["dur_f"] for x in g["scenes"]) or g["start_f"] != sdur[g["scenes"][0]]["start_f"]:
            fails.append(f"group {g['id']} span does not equal its scenes")
    for c in cues:
        s = sdur[c["scene"]]
        if not s["start_f"] <= c["frame"] < s["start_f"] + s["dur_f"]:
            fails.append(f"cue {c['id']} frame {c['frame']} outside {c['scene']}")
        if c["frame"] != floor_frame(c["t"], fps):
            fails.append(f"cue {c['id']} frame {c['frame']} != floor(t·fps)")
    if len(cues) != res["beat_rows"]:
        fails.append(f"{len(cues)} cues for {res['beat_rows']} beat rows")
    for a, b in zip(caps, caps[1:]):
        if a["end"] > b["start"]:
            fails.append(f"captions overlap: {a['text']} / {b['text']}")
    long_lines = [c["text"] for c in caps if len(c["text"]) > CAP_MAX]
    if long_lines:
        fails.append(f"caption lines over {CAP_MAX} characters: {long_lines}")
    return fails


def report(res, fails):
    tl, fps = res["timeline"], res["fps"]
    print(f"{res['unit']}  {tl['title']}  ({fps} fps)")
    print(f"{'scene':<6}{'grp':<4}{'start_f':>8}{'dur_f':>7}{'start s':>10}{'dur s':>8}"
          f"{'take s':>8}{'speech s':>17}{'pad':>5}{'beats':>6}  title")
    nb = {}
    for c in res["cues"]:
        nb[c["scene"]] = nb.get(c["scene"], 0) + 1
    for s in tl["scenes"]:
        print(f"{s['id']:<6}{s['group']:<4}{s['start_f']:>8}{s['dur_f']:>7}{s['start']:>10.3f}{s['dur']:>8.3f}"
              f"{s['take_dur']:>8.2f}{s['speech_start']:>8.2f}–{s['speech_end']:<8.2f}{s['pad_after']:>5}"
              f"{nb.get(s['id'], 0):>6}  {s['title']}")
    for g in tl["groups"]:
        print(f"group {g['id']}: {' '.join(g['scenes'])}  start_f {g['start_f']}  dur_f {g['dur_f']}"
              f"  ({g['start']:.3f} s + {g['dur']:.3f} s)")
    caps = res["captions"]
    durs = [c["end"] - c["start"] for c in caps]
    word_breaks = [c["text"] for c in caps if c.get("break") == "word"]
    print(f"total {tl['total_f']} f = {tl['total']:.3f} s = {mmss(tl['total'])}")
    print(f"narration.wav  48 kHz 16-bit stereo, {res['wav_dur']:.4f} s, peak {res['peak']} "
          f"({20 * math.log10(max(res['peak'], 1) / 32767):.2f} dBFS)")
    print(f"cues {len(res['cues'])} (beat rows {res['beat_rows']})   captions {len(caps)} "
          f"(shortest {min(durs):.2f} s, under {CAP_MIN} s: {sum(d < CAP_MIN - 1e-9 for d in durs)}, "
          f"longest line {max(len(c['text']) for c in caps)} chars, split mid-clause at a word edge: "
          f"{len(word_breaks)})")
    for n in res["notes"]:
        print(f"note: {n}")
    print("checks: " + ("ok" if not fails else f"{len(fails)} FAILED"))
    for f in fails:
        print(f"  FAIL {f}")


def main(argv):
    if len(argv) != 2 or not (ROOT / argv[1] / "STORYBOARD.md").exists():
        print(f"usage: {Path(argv[0]).name} <unit>   (a folder under {ROOT} with STORYBOARD.md)", file=sys.stderr)
        return 2
    try:
        res = build(argv[1])
    except TimelineError as e:
        print(f"timeline {argv[1]}: stopped, nothing written\n{e}", file=sys.stderr)
        return 1
    fails = verify(res)
    report(res, fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
