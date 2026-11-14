"""Plain-assert tests for timeline.py: quote matching and frame rounding.

    .venv-mv/bin/python videos/cloud-course/scripts/test_timeline.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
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


def test_real_storyboards_parse():
    for unit, rows in (("ch01", 105), ("ch02", 96)):
        sb = T.parse_storyboard((T.ROOT / unit / "STORYBOARD.md").read_text(encoding="utf-8"))
        assert sum(len(s["beats"]) for s in sb["scenes"]) == rows, unit
    sb = T.parse_storyboard((T.ROOT / "ch02/STORYBOARD.md").read_text(encoding="utf-8"))
    assert [b["kind"] for b in sb["scenes"][0]["beats"]].count("pad") == 1


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for name, fn in tests:
        fn()
        print(f"ok  {name}")
    print(f"{len(tests)} tests passed")
