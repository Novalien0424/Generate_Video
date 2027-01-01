"""Tests for timeline.py: quote matching, frame rounding, split groups, insert scenes, moved boundaries, and the
files a build writes (narration.wav, captions, transcript). Synthetic takes only.

    python -m unittest discover -s skills/course-kit/tests -p test_timeline.py
"""
import json
import shutil
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import timeline as T  # noqa: E402

FPS = 30


def scene(beats, text="你好，我們來看雲端。雲端很大，按下「送出訂單」。再見。", start_f=300, dur_f=600, group_start_f=0):
    """A synthetic scene: character i starts at scene start + 0.5 + 0.1·i and lasts 0.1 s."""
    at = start_f / FPS + 0.5
    starts = [at + 0.1 * i for i in range(len(text))]
    spoken = [i for i, ch in enumerate(text) if not T.is_punct(ch)]
    return {"id": "S03", "clean_text": text, "group": "A", "start_f": start_f, "dur_f": dur_f,
            "group_start_f": group_start_f, "char_start": starts, "char_end": [t + 0.1 for t in starts],
            "speech_end": starts[spoken[-1]] + 0.1,
            "beats": [{"n": i + 1, **b} for i, b in enumerate(beats)]}


def q(cue):
    return {"kind": "quote", "cue": cue}


PAD = {"kind": "pad", "cue": None}


def test_frames():
    assert T.ceil_frames(0.5, FPS) == 15
    assert T.ceil_frames(2.2, FPS) == 66            # 2.2·30 = 66.00000000000001 in floats
    assert T.ceil_frames(16.96, FPS) == 509         # 508.8 -> up
    assert T.ceil_frames(1 / 30, FPS) == 1
    assert T.ceil_frames(0.30001, FPS) == 10        # 9.0003 -> up
    assert T.ceil_frames(0.0, FPS) == 0
    assert T.floor_frame(0.7, FPS) == 21            # 20.999999999999996 in floats
    assert T.floor_frame(1.1, FPS) == 33
    assert T.floor_frame(0.0333, FPS) == 0
    assert T.floor_frame(0.0334, FPS) == 1
    assert T.floor_frame(10.0, FPS) == 300
    # scene length: max(take, last char end + 0.2) + pad (+ 0.3 lead on scene 1), rounded up
    assert T.scene_frames(16.96, 16.96, 2.2, 0.3, FPS) == 590    # 19.66 s = 589.8 f
    assert T.scene_frames(16.32, 16.40, 0.5, 0.0, FPS) == 513    # 17.1 s: char end + 0.2 wins
    assert T.scene_frames(30.00, 29.00, 0.5, 0.0, FPS) == 915    # 30.5 s: take length wins


def test_unique_quote():
    s = scene([q("我們來看"), q("很大")])
    cues, errors = T.resolve_scene_cues(s, FPS)
    assert errors == [], errors
    a, b = cues
    assert a["id"] == "S03-b01" and a["char"] == 3 and a["kind"] == "quote"
    assert abs(a["t"] - (10.5 + 0.3)) < 1e-9                     # scene at 10 s, char 3
    assert a["t_end"] == round(10.5 + 0.7, 3)                    # end of 看 (char 6)
    assert a["frame"] == T.floor_frame(a["t"], FPS) == 324
    assert a["frame_local"] == 24 and a["t_local"] == 0.8
    assert a["frame_group"] == 324 and a["t_group"] == a["t"]
    assert b["char"] == 12


def test_nested_quote_marks():
    s = scene([q("按下「送出訂單」")])
    cues, errors = T.resolve_scene_cues(s, FPS)
    assert errors == [] and cues[0]["char"] == 15


def test_missing():
    _, errors = T.resolve_scene_cues(scene([q("不存在的話")]), FPS)
    assert len(errors) == 1 and "S03 beat 1" in errors[0] and "not found" in errors[0]


def test_punctuation_spelled_differently_is_an_error():
    for cue in ("按下“送出訂單”", "按下送出訂單", "雲端很大。按下"):
        cues, errors = T.resolve_scene_cues(scene([q(cue)]), FPS)
        assert cues == [] and len(errors) == 1 and "not found" in errors[0], (cue, errors)
        assert "ignoring punctuation it matches" in errors[0], errors  # names the text's spelling


def test_ambiguous():
    _, errors = T.resolve_scene_cues(scene([q("雲端")]), FPS)
    assert len(errors) == 1 and "occurs 2 times" in errors[0] and "beat 1" in errors[0]


def test_out_of_order():
    cues, errors = T.resolve_scene_cues(scene([q("再見"), q("你好")]), FPS)
    assert len(cues) == 1 and len(errors) == 1
    assert "S03 beat 2" in errors[0] and "out of order" in errors[0]
    # the same start twice is allowed (non-decreasing)
    cues, errors = T.resolve_scene_cues(scene([q("我們"), q("我們來看")]), FPS)
    assert errors == [] and cues[0]["t"] == cues[1]["t"]


def test_pad():
    s = scene([q("再見"), PAD])
    cues, errors = T.resolve_scene_cues(s, FPS)
    assert errors == [], errors
    pad = cues[1]
    assert pad["kind"] == "pad" and pad["cue"] == "(pad)" and pad["char"] is None
    assert pad["t"] == round(s["speech_end"] + 0.3, 3) == pad["t_end"]
    assert pad["frame"] == T.floor_frame(pad["t"], FPS)
    # a (pad) before a quote is out of order
    _, errors = T.resolve_scene_cues(scene([PAD, q("再見")]), FPS)
    assert len(errors) == 1 and "out of order" in errors[0]
    # a (pad) that lands past the scene end is an error
    _, errors = T.resolve_scene_cues(scene([PAD], dur_f=89), FPS)
    assert len(errors) == 1 and "outside the scene" in errors[0]


def test_cue_cells_and_storyboard_table():
    assert T.parse_cue_cell("「按下「送出訂單」」") == ("quote", "按下「送出訂單」")
    assert T.parse_cue_cell(" (pad) ") == ("pad", None)
    for bad in ("按下", "「未閉合", "pad"):
        try:
            T.parse_cue_cell(bad)
        except T.TimelineError:
            pass
        else:
            raise AssertionError(bad)
    md = "\n".join([
        "---", "fps: 30", "groups: A = S01–S02 · B = S03 (one project per group)", "---", "",
        "## Scene S01 — 一", "- group: A", "- pad_after: 2.2", "",
        "| # | cue | element |", "|---|---|---|", "| 1 | 「你好」 | x |", "| 2 | (pad) | title |", "",
        "## Scene S02 — 二", "- group: A", "- pad_after: 0.5", "", "| # | cue | e |", "|---|---|---|",
        "| 1 | 「我們｜來看」 | `a` |", "",
        "## Scene S03 — 三", "- group: B", "- pad_after: 0.6", "", "| # | cue | e |", "|---|---|---|",
        "| 1 | 「再見」 | y |", ""])
    sb = T.parse_storyboard(md)
    assert sb["fps"] == 30
    assert sb["groups"] == [("A", ["S01", "S02"]), ("B", ["S03"])]
    s1 = sb["scenes"][0]
    assert (s1["id"], s1["title"], s1["group"], s1["pad_after"]) == ("S01", "一", "A", 2.2)
    assert [b["kind"] for b in s1["beats"]] == ["quote", "pad"]
    assert sb["scenes"][1]["beats"][0]["cue"] == "我們｜來看"
    try:
        T.parse_storyboard(md.replace("- group: B", "- group: A"))
    except T.TimelineError as e:
        assert "S03" in str(e)
    else:
        raise AssertionError("group mismatch not caught")


def test_split_group_frontmatter():
    md = "\n".join(["---", "fps: 30", "groups: A = S01–S02 · T1 = S02T · A = S03 · B = S04 · B = S05", "---", ""] + [
        line for sid, g in (("S01", "A"), ("S02", "A"), ("S02T", "T1"), ("S03", "A"), ("S04", "B"), ("S05", "B"))
        for line in (f"## Scene {sid} — x", f"- group: {g}", "- pad_after: 0.5", "", "| # | cue |", "|---|---|",
                     "| 1 | 「你好」 |", "")])
    sb = T.parse_storyboard(md)
    assert sb["groups"] == [("A", ["S01", "S02", "S03"]), ("T1", ["S02T"]), ("B", ["S04", "S05"])]
    assert sb["segments"] == [("A", ["S01", "S02"]), ("T1", ["S02T"]), ("A", ["S03"]), ("B", ["S04", "S05"])]
    assert T.is_insert("S02T") and T.is_insert("S09t") and not T.is_insert("S03") and not T.is_insert("S10")
    for bad, why in ((md.replace("- group: T1", "- group: A"), "S02T"),                     # scene vs frontmatter
                     (md.replace("A = S03 ·", "A = S02T–S03 ·"), "do not cover")):          # a scene in two ranges
        try:
            T.parse_storyboard(bad)
        except T.TimelineError as e:
            assert why in str(e), (why, str(e))
        else:
            raise AssertionError(why)


def test_shift_by_three_frames_keeps_group_relative_values():
    """The synthetic scene's characters start exactly on frame edges (0.1 s apart). Moving the scene by a
    multiple of 3 frames (0.1 s) keeps every scene-local / group-relative value; 1 or 2 frames does not."""
    beats = [q("你好"), q("我們來看"), q("很大"), q("按下「送出訂單」"), q("再見"), PAD]
    keys = ("frame_local", "t_local", "frame_group", "t_group")

    def rel(start_f):
        cues, errors = T.resolve_scene_cues(scene(beats, start_f=start_f, group_start_f=start_f - 120), FPS)
        assert errors == [], errors
        return [tuple(c[k] for k in keys) for c in cues], [c["frame"] - start_f for c in cues]

    for base in (300, 301, 302, 5317):
        ref, _ = rel(base)
        for k in (1, 2, 177, 628):
            assert rel(base + 3 * k)[0] == ref, (base, k)
        assert any(rel(base + d)[0] != ref for d in (1, 2)), base


def write_take(takes, unit, sid, text, dur=3.0):
    """A fake take: a quiet tone as WAV bytes under the .mp3 name (ffmpeg sniffs the content), one
    character per 0.1 s from 0.2 s, so character starts sit exactly on frame edges."""
    n = int(dur * T.SR)
    pcm = (0.1 * np.sin(2 * np.pi * 220 * np.arange(n) / T.SR) * 32767).astype("<i2")
    with wave.open(str(takes / f"{unit}-{sid}.mp3"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(T.SR)
        w.writeframes(pcm.tobytes())
    timing = [{"char": ch, "start": round(0.2 + 0.1 * i, 2), "end": round(0.3 + 0.1 * i, 2)} for i, ch in enumerate(text)]
    (takes / f"{unit}-{sid}.json").write_text(json.dumps({"clean_text": text, "clean_timing": timing}, ensure_ascii=False))


def write_unit(root, scenes, groups):
    """scenes: [(sid, group, text, pad_after, take seconds)]; each scene quotes 2 words of its text."""
    u = root / "chX"
    takes = u / "work/voice/takes"
    takes.mkdir(parents=True, exist_ok=True)
    sb = ["---", "fps: 30", f"groups: {groups}", "---", ""]
    sc = ["# 測試單元", ""]
    for sid, g, text, pad, dur, *lead_in in scenes:
        write_take(takes, "chX", sid, text, dur)
        sb += [f"## Scene {sid} — {sid}", f"- group: {g}", f"- pad_after: {pad}"] + [f"- lead_in: {x}" for x in lead_in] + [
               "", "| # | cue |", "|---|---|", f"| 1 | 「{text[1:3]}」 |", f"| 2 | 「{text[4:6]}」 |", ""]
        sc += [f"## {sid} | {sid}", "NARRATION:", text, ""]
    (u / "STORYBOARD.md").write_text("\n".join(sb), encoding="utf-8")
    (u / "SCRIPT.md").write_text("\n".join(sc), encoding="utf-8")


BASE = [("S01", "A", "甲乙丙丁戊己庚辛壬癸。", 1.2, 3.0), ("S02", "A", "子丑寅卯辰巳午未申酉。", 0.5, 3.0),
        ("S03", "B", "金木水火土日月星辰風。", 0.5, 3.0), ("S04", "B", "春夏秋冬東南西北中央。", 0.6, 3.0)]
# inserts: at the A|B seam and inside B (B splits); raw lengths 77 and 98 frames, neither a multiple of 3
INSERTS = {"S02T": ("S02T", "T1", "一二三四五六七八九十。", 0.55, 2.0), "S03T": ("S03T", "T2", "上下左右前後內外高低。", 0.55, 2.7)}


def build_unit(root, scenes, groups):
    write_unit(root, scenes, groups)
    res = T.build("chX")
    return res, T.verify(res)


def test_build_with_insert_scenes_keeps_every_group_relative_value():
    old_root = T.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        T.ROOT = Path(tmp)
        try:
            res0, fails0 = build_unit(T.ROOT, BASE, "A = S01–S02 · B = S03–S04")
            assert fails0 == [], fails0
            work = T.ROOT / "chX/work"
            shutil.copyfile(work / "timeline.json", work / T.BASIS_FILE)
            scenes = BASE[:2] + [INSERTS["S02T"], BASE[2], INSERTS["S03T"], BASE[3]]
            res1, fails1 = build_unit(T.ROOT, scenes, "A = S01–S02 · T1 = S02T · B = S03 · T2 = S03T · B = S04")
            assert fails1 == [], fails1
            tl0, tl1 = res0["timeline"], res1["timeline"]
            s0, s1 = ({s["id"]: s for s in tl["scenes"]} for tl in (tl0, tl1))
            assert (s1["S02T"]["dur_f"], s1["S03T"]["dur_f"]) == (78, 99)            # 77 → 78, 98 → 99
            g = {x["id"]: x for x in tl1["groups"]}
            assert [x["id"] for x in tl1["groups"]] == ["A", "T1", "B", "T2"]
            assert g["B"]["scenes"] == ["S03", "S04"] and g["B"]["dur_f"] == s0["S03"]["dur_f"] + s0["S04"]["dur_f"]
            assert g["B"]["start_f"] == s1["S03"]["start_f"]
            assert g["B"]["segments"] == [
                {"film_start_f": s1["S03"]["start_f"], "src_start_f": 0, "dur_f": s1["S03"]["dur_f"], "scenes": ["S03"]},
                {"film_start_f": s1["S04"]["start_f"], "src_start_f": s1["S03"]["dur_f"], "dur_f": s1["S04"]["dur_f"],
                 "scenes": ["S04"]}]
            assert g["T1"]["segments"] == [{"film_start_f": s1["S02T"]["start_f"], "src_start_f": 0, "dur_f": 78,
                                            "scenes": ["S02T"]}]
            assert tl1["total_f"] == tl0["total_f"] + 78 + 99
            shift = {"S01": 0, "S02": 0, "S03": 78, "S04": 177}
            for sid, d in shift.items():
                assert s1[sid]["start_f"] == s0[sid]["start_f"] + d, sid
                for k in ("start_f_in_group", "dur_f", "take_at_local", "char_times_local", "speech_end_local"):
                    assert s1[sid][k] == s0[sid][k], (sid, k)
            c0, c1 = ({c["id"]: c for c in r["cues"]} for r in (res0, res1))
            for cid, c in c0.items():
                for k in ("frame_local", "t_local", "frame_group", "t_group"):
                    assert c1[cid][k] == c[k], (cid, k)
                assert c1[cid]["frame"] == c["frame"] + shift[c["scene"]], cid
            assert c1["S04-b01"]["frame_group"] == s1["S03"]["dur_f"] + c1["S04-b01"]["frame_local"]
            b = res1["basis"]
            assert b["unchanged"] == ["S01", "S02", "S03", "S04"] and b["new"] == ["S02T", "S03T"] and not b["drift"]
            assert b["rerender"] == ["T1", "T2"]

            # control: inserts left at 77 / 98 frames move cues that start on a frame edge, and verify() says so
            snap, T.is_insert = T.is_insert, lambda sid: False
            try:
                res2, fails2 = build_unit(T.ROOT, scenes, "A = S01–S02 · T1 = S02T · B = S03 · T2 = S03T · B = S04")
            finally:
                T.is_insert = snap
            assert res2["basis"]["drift"] and any(T.BASIS_FILE in f for f in fails2), fails2
        finally:
            T.ROOT = old_root


def test_lead_in_moves_a_boundary_and_keeps_the_render():
    """S04 `lead_in: 1.5`: in B's render the S03|S04 boundary moves 45 frames earlier; S03 still holds its
    last spoken character (1.2 s), its take's tail runs on under the insert S03T; every cue's frame_group /
    t_group and every take's place stay; B's render stays valid."""
    groups = "A = S01–S02 · T1 = S02T · B = S03 · T2 = S03T · B = S04"
    scenes = BASE[:2] + [INSERTS["S02T"], BASE[2], INSERTS["S03T"], BASE[3]]
    old_root = T.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        T.ROOT = Path(tmp)
        try:
            res0, _ = build_unit(T.ROOT, BASE, "A = S01–S02 · B = S03–S04")
            work = T.ROOT / "chX/work"
            shutil.copyfile(work / "timeline.json", work / T.BASIS_FILE)
            res1, fails1 = build_unit(T.ROOT, scenes, groups)
            res2, fails2 = build_unit(T.ROOT, scenes[:5] + [BASE[3] + (1.5,)], groups)
            assert fails1 == [] and fails2 == [], (fails1, fails2)
            s1, s2 = ({s["id"]: s for s in r["timeline"]["scenes"]} for r in (res1, res2))
            assert res2["timeline"]["total_f"] == res1["timeline"]["total_f"]
            assert (s2["S03"]["dur_f"], s2["S04"]["dur_f"]) == (s1["S03"]["dur_f"] - 45, s1["S04"]["dur_f"] + 45)
            assert s2["S03T"]["start_f"] == s1["S03T"]["start_f"] - 45
            assert s2["S04"]["take_at"] == s1["S04"]["take_at"] and s2["S04"]["take_at_local"] == 1.5
            g = {x["id"]: x for x in res2["timeline"]["groups"]}["B"]
            assert [(x["src_start_f"], x["dur_f"]) for x in g["segments"]] == [(0, 60), (60, 153)], g["segments"]
            c1, c2 = ({c["id"]: c for c in r["cues"]} for r in (res1, res2))
            for cid, c in c1.items():
                assert (c2[cid]["frame_group"], c2[cid]["t_group"]) == (c["frame_group"], c["t_group"]), cid
                assert c2[cid]["frame"] == c["frame"] - (45 if c["scene"] == "S03T" else 0), cid
            assert c2["S04-b01"]["frame_local"] == c1["S04-b01"]["frame_local"] + 45
            b = res2["basis"]
            assert [x.split(":")[0] for x in b["boundary"]] == ["S03", "S04"] and not b["drift"], b
            assert b["rerender"] == ["T1", "T2"], b["rerender"]
            assert any("S03: its take runs 1.000 s past its scene end into S03T" in n for n in res2["notes"]), res2["notes"]
            for lead, why in ((2.4, "before its last spoken character"), (1.55, "whole multiple of 3 frames")):
                try:
                    build_unit(T.ROOT, scenes[:5] + [BASE[3] + (lead,)], groups)
                except T.TimelineError as e:
                    assert why in str(e), (lead, str(e))
                else:
                    raise AssertionError(lead)
            try:
                build_unit(T.ROOT, [BASE[0] + (0.3,)] + scenes[1:], groups)
            except T.TimelineError as e:
                assert "needs an earlier scene in group A" in str(e), str(e)
            else:
                raise AssertionError("lead_in on a group's first scene")
        finally:
            T.ROOT = old_root


def test_build_writes_the_timing_layer():
    old_root, old_vocab = T.ROOT, T.VOCAB
    with tempfile.TemporaryDirectory() as tmp:
        T.ROOT, T.VOCAB = Path(tmp), []
        try:
            res, fails = build_unit(T.ROOT, BASE, "A = S01–S02 · B = S03–S04")
            assert fails == [], fails
            work = T.ROOT / "chX/work"
            tl = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
            with wave.open(str(work / "narration.wav")) as w:
                assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (48000, 2, 2)
                assert w.getnframes() == round(tl["total_f"] / tl["fps"] * 48000)
            assert tl["scenes"][0]["start_f"] == 0 and tl["scenes"][0]["take_at"] == T.LEAD
            cues = json.loads((work / "cues.json").read_text(encoding="utf-8"))
            assert [c["id"] for c in cues] == [f"S0{i}-b0{j}" for i in range(1, 5) for j in (1, 2)]
            caps = json.loads((work / "captions.json").read_text(encoding="utf-8"))
            assert caps and all(c["end"] > c["start"] for c in caps)
            assert all(a["end"] <= b["start"] + 1e-9 for a, b in zip(caps, caps[1:]))
            assert "-->" in (work / "captions.srt").read_text(encoding="utf-8")
            assert "測試單元" in (T.ROOT / "chX/TRANSCRIPT.txt").read_text(encoding="utf-8")
        finally:
            T.ROOT, T.VOCAB = old_root, old_vocab


def test_a_vocab_name_of_several_words_is_never_split():
    old_vocab = T.VOCAB
    text = "八家裡面有 Eagle Eye Networks 也有 Cisco Meraki 兩家的文件都寫了版本怎麼換"
    try:
        T.VOCAB = []
        at = text.find("Eagle Eye Networks")
        inside = set(range(at + 1, at + len("Eagle Eye Networks")))
        assert inside & set(T.break_positions(text)), "the spaces inside the name are break points without vocab"
        T.VOCAB = ["Eagle Eye Networks", "Cisco Meraki", ""]
        breaks = set(T.break_positions(text))
        for name in ("Eagle Eye Networks", "Cisco Meraki"):
            at = text.find(name)
            assert not breaks & set(range(at + 1, at + len(name))), (name, sorted(breaks))
        assert at in breaks or at + len(name) in breaks, "the name's own edges stay break points"
    finally:
        T.VOCAB = old_vocab


def test_missing_cue_writes_nothing():
    old_root = T.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        T.ROOT = Path(tmp)
        try:
            write_unit(T.ROOT, BASE, "A = S01–S02 · B = S03–S04")
            sb = T.ROOT / "chX/STORYBOARD.md"
            sb.write_text(sb.read_text(encoding="utf-8").replace("「乙丙」", "「不在這裡」"), encoding="utf-8")
            try:
                T.build("chX")
            except T.TimelineError as e:
                assert "not found" in str(e), str(e)
            else:
                raise AssertionError("a missing cue was accepted")
            assert not (T.ROOT / "chX/work/timeline.json").exists()
        finally:
            T.ROOT = old_root


class TimelineTest(unittest.TestCase):
    pass


for _name, _fn in sorted(dict(globals()).items()):
    if _name.startswith("test_") and callable(_fn):
        setattr(TimelineTest, _name, (lambda f: lambda self: f())(_fn))


if __name__ == "__main__":
    unittest.main()
