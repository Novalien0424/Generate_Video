"""Offline tests: text layers, alignment mapping, captions, plan validation (no network)."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import el  # noqa: E402


def fake_alignment(text, step=0.2):
    chars = list(text)
    return {"characters": chars, "character_start_times_seconds": [i * step for i in range(len(chars))],
            "character_end_times_seconds": [(i + 1) * step for i in range(len(chars))]}


def test_clean_text_strips_tags_and_cjk_spaces():
    assert el.clean_text("[curious] 你也用 AI 了嗎？ [calm] 好。") == "你也用 AI 了嗎？好。"


def test_map_alignment_with_tags_present_in_arrays():
    synth = "[excited] 第一版，十二頁。[calm] 看看。"
    clean = el.clean_text(synth)
    timed = el.map_alignment(fake_alignment(synth), clean)
    assert "".join(t["char"] for t in timed) == clean
    assert timed[0]["coverage"] == 1.0
    assert timed[0]["start"] > 1.0  # skipped the tag's time span


def test_map_alignment_with_tags_absent_and_dropped_punct():
    clean = "先看結果，再找問題。"
    spoken = clean.replace("，", "")
    timed = el.map_alignment(fake_alignment(spoken), clean)
    assert len(timed) == len(clean) and timed[-1]["end"] > timed[0]["start"]
    assert all(a["start"] <= b["start"] + 1e-9 for a, b in zip(timed, timed[1:]))


def test_caption_cues_split_and_no_overlap():
    clean = "我一開始，只給了一句話。沒有對象、沒有期限，也沒有任何資料。"
    cues = el.caption_cues(el.map_alignment(fake_alignment(clean), clean), offset=10.0, max_chars=12)
    assert len(cues) >= 2 and cues[0]["start"] >= 9.9
    assert all(a["end"] <= b["start"] for a, b in zip(cues, cues[1:]))
    assert not any(c["text"].endswith("，") for c in cues)


def test_plan_rejects_style_on_v4_and_estimates():
    with tempfile.TemporaryDirectory() as d:
        batch = {"voice_id": "v", "model_id": "eleven_v4", "voice_settings": {"stability": 0.5, "style": 0.3},
                 "segments": [{"id": "S1", "text": "你好。"}]}
        Path(d, "b.json").write_text(json.dumps(batch))
        bad = subprocess.run([sys.executable, el.__file__, "plan", "--batch", f"{d}/b.json", "--out", f"{d}/p.json"],
                             capture_output=True, text=True)
        assert bad.returncode != 0 and "style" in bad.stderr
        batch["voice_settings"] = {"stability": 0.5, "similarity_boost": 0.75}
        batch["segments"] = [{"id": "S1", "text": "[warm] " + "好" * 993}]
        Path(d, "b.json").write_text(json.dumps(batch))
        ok = subprocess.run([sys.executable, el.__file__, "plan", "--batch", f"{d}/b.json", "--out", f"{d}/p.json"],
                            capture_output=True, text=True, check=True)
        plan = json.loads(Path(d, "p.json").read_text())
        assert plan["total_chars"] == 1000 and plan["estimated_usd"] == "0.0800"


def test_plan_request_limit_per_model():
    with tempfile.TemporaryDirectory() as d:
        def plan(model, n):
            Path(d, "b.json").write_text(json.dumps({"voice_id": "v", "model_id": model,
                                                     "segments": [{"id": "S1", "text": "好" * n}]}))
            el.cmd_plan(argparse.Namespace(batch=f"{d}/b.json", out=f"{d}/p.json", rate=None, rate_date=None))
            return json.loads(Path(d, "p.json").read_text())["total_chars"]
        assert plan("eleven_v4", 100_000) == 100_000  # 10,000 until 2026-11-23
        assert plan("eleven_v4_turbo", 100_000) == 100_000
        for model, n in [("eleven_v4", 100_001), ("eleven_v3", 5_001)]:
            with pytest.raises(SystemExit, match="request limit"):
                plan(model, n)


def test_tts_payload_prefers_ids():
    plan = {"model_id": "eleven_v4", "language_code": "zh", "voice_settings": {}, "stitch": True}
    p = el.tts_payload(plan, {"text": "x"}, ["a", "b", "c", "d"], [], "prev", "next")
    assert p["previous_request_ids"] == ["b", "c", "d"] and "previous_text" not in p
    p = el.tts_payload(plan, {"text": "x"}, [], [], "prev", "next")
    assert p["previous_text"] == "prev" and p["next_text"] == "next"


def test_second_retake_keeps_every_earlier_take():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        for name, body in [("S04.mp3", "first"), ("S04.json", "{}"), ("S04x.mp3", "other scene")]:
            (out / name).write_text(body)
        assert sorted(p.name for p in el.keep_old_take(out, "S04", 1)) == ["S04.take1.json", "S04.take1.mp3"]
        (out / "S04.mp3").write_text("second")
        (out / "S04.with-tail-noise.mp3").write_text("kept beside it")
        el.keep_old_take(out, "S04", 2)
        assert (out / "S04.take1.mp3").read_text() == "first"
        assert (out / "S04.take2.mp3").read_text() == "second"
        assert (out / "S04.with-tail-noise.mp3").exists() and (out / "S04x.mp3").exists()
        (out / "S04.mp3").write_text("third")
        try:  # a name that is already taken stops the run before any request
            el.keep_old_take(out, "S04", 2)
        except SystemExit as e:
            assert "S04.take2.mp3" in str(e)
        else:
            raise AssertionError("an existing take was overwritten")
        assert (out / "S04.mp3").read_text() == "third" and (out / "S04.take2.mp3").read_text() == "second"
