"""Offline tests: text layers, alignment mapping, captions, plan validation, 429 backoff (no network)."""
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


# ---------------------------------------------------------------- HTTP 429 backoff (stub HTTP layer, no network)

import base64, email.message, io, urllib.error  # noqa: E402

REFUSED = b'{"detail":{"type":"rate_limit_error","code":"concurrent_limit_exceeded","message":"busy"}}'


class StubOpener:
    """Stands in for urllib's opener: answers from a script, records every request it was sent."""

    def __init__(self, replies):
        self.replies, self.sent = list(replies), []

    def __call__(self, *handlers):  # build_opener(NoRedirect())
        return self

    def open(self, request, timeout=None):
        self.sent.append(request)
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]  # the last one repeats
        code, body, headers = reply
        if code != 200:
            msg = email.message.Message()
            for k, v in headers.items():
                msg[k] = v
            raise urllib.error.HTTPError(request.full_url, code, "refused", msg, io.BytesIO(body))
        return argparse.Namespace(read=lambda: body, headers=headers)


def refused(retry_after=None):
    return (429, REFUSED, {"Retry-After": retry_after} if retry_after else {})


def tts_ok(text):
    body = json.dumps({"audio_base64": base64.b64encode(b"audio").decode(), "alignment": fake_alignment(text)})
    return (200, body.encode(), {"request-id": "req-1", "character-cost": str(len(text))})


@pytest.fixture
def stub(monkeypatch, tmp_path):
    """Patch the network, the key, sleep and jitter; return a runner for one-segment `tts` runs."""
    monkeypatch.setenv(el.KEY_NAME, "test-key-not-real")
    sleeps = []
    monkeypatch.setattr(el, "sleep", sleeps.append)
    monkeypatch.setattr(el, "jitter", lambda low, high: high)  # the top of each backoff step
    Path(tmp_path, "b.json").write_text(json.dumps({"voice_id": "v", "model_id": "eleven_v4",
                                                    "segments": [{"id": "S1", "text": "你好。"}]}))
    el.cmd_plan(argparse.Namespace(batch=f"{tmp_path}/b.json", out=f"{tmp_path}/p.json", rate=None, rate_date=None))

    def run(replies, wait_429=600):
        opener = StubOpener(replies)
        monkeypatch.setattr(el.urllib.request, "build_opener", opener)
        args = argparse.Namespace(plan=f"{tmp_path}/p.json", out_dir=f"{tmp_path}/takes", max_usd="1",
                                  authorized_by="test", only=None, retake=False, no_stitch_ids=False,
                                  env_file=None, wait_429=wait_429)
        try:
            el.cmd_tts(args)
        finally:
            run.opener, run.sleeps = opener, sleeps
            ledger = Path(tmp_path, "takes", "ledger.json")
            run.ledger = json.loads(ledger.read_text()) if ledger.exists() else None
    run.out = Path(tmp_path, "takes")
    return run


def test_429_twice_then_ok_records_one_take(stub, capsys):
    stub([refused(), refused(), tts_ok("你好。")])
    assert len(stub.opener.sent) == 3 and stub.sleeps == [5.0, 10.0]
    waits = [line for line in capsys.readouterr().err.splitlines() if "HTTP 429" in line]
    assert len(waits) == 2 and "concurrent_limit_exceeded" in waits[0] and "attempt 1 refused" in waits[0]
    assert "before attempt 3" in waits[1]
    entries = stub.ledger["entries"]
    assert list(entries) == ["S1"] and entries["S1"]["status"] == "complete" and entries["S1"]["take"] == 1
    assert entries["S1"]["request_id"] == "req-1"
    assert stub.ledger["spent_estimate_usd"] == entries["S1"]["estimated_usd"]  # counted once
    assert len(stub.ledger["authorizations"]) == 1
    assert (stub.out / "S1.mp3").read_bytes() == b"audio" and not (stub.out / "S1.take1.mp3").exists()


def test_429_forever_stops_after_the_total_wait(stub):
    with pytest.raises(SystemExit) as stop:
        stub([refused()], wait_429=600)
    assert isinstance(stop.value.code, str)  # exit status 1, as for every other API error
    assert str(stop.value).startswith("HTTP 429 on POST /v1/text-to-speech/v/with-timestamps: still refused")
    assert "--wait-429 600" in str(stop.value) and "concurrent_limit_exceeded" in str(stop.value)
    assert stub.sleeps[:5] == [5.0, 10.0, 20.0, 40.0, 60.0] and max(stub.sleeps) == 60.0
    assert sum(stub.sleeps) == pytest.approx(600)
    assert len(stub.opener.sent) == len(stub.sleeps) + 1
    # ledger as before a 429 today: the segment stays "submitted", its estimate counted once
    assert stub.ledger["entries"]["S1"]["status"] == "submitted"
    assert stub.ledger["spent_estimate_usd"] == stub.ledger["entries"]["S1"]["estimated_usd"]


def test_wait_429_zero_fails_at_once(stub):
    with pytest.raises(SystemExit) as stop:
        stub([refused(), tts_ok("你好。")], wait_429=0)
    assert str(stop.value) == "HTTP 429 on POST /v1/text-to-speech/v/with-timestamps: " + REFUSED.decode()
    assert len(stub.opener.sent) == 1 and stub.sleeps == []


def test_retry_after_is_honoured(stub, capsys):
    stub([refused("17"), tts_ok("你好。")])
    assert stub.sleeps == [17.0] and "as Retry-After asks" in capsys.readouterr().err
    assert stub.ledger["entries"]["S1"]["status"] == "complete"


def test_retry_after_past_the_budget_gives_up(stub):
    with pytest.raises(SystemExit, match="Retry-After asks 900 s"):
        stub([refused("900"), tts_ok("你好。")], wait_429=600)
    assert stub.sleeps == [] and len(stub.opener.sent) == 1


def test_retry_after_http_date():
    assert el.retry_after("Wed, 21 Oct 2015 07:28:00 GMT") == 0.0  # in the past
    assert el.retry_after("12") == 12.0 and el.retry_after("soon") is None and el.retry_after(None) is None


def test_5xx_is_never_retried(stub):
    with pytest.raises(SystemExit, match="^HTTP 503 on POST"):
        stub([(503, b"busy", {}), tts_ok("你好。")])
    assert len(stub.opener.sent) == 1 and stub.sleeps == []
    assert stub.ledger["entries"]["S1"]["status"] == "submitted"


def test_sfx_retries_429_too(stub, monkeypatch, tmp_path):  # `stub` patches key, sleep and jitter
    opener = StubOpener([refused(), (200, b"sfx-audio", {"request-id": "r"})])
    monkeypatch.setattr(el.urllib.request, "build_opener", opener)
    el.cmd_sfx(argparse.Namespace(duration=2.0, max_usd="1", env_file=None, prompt="door", influence=0.3,
                                  loop=False, model="eleven_text_to_sound_v3", format="mp3_44100_128",
                                  out=str(tmp_path / "door.mp3"), authorized_by="test", wait_429=600))
    assert (tmp_path / "door.mp3").read_bytes() == b"sfx-audio" and len(opener.sent) == 2


def test_paid_commands_take_wait_429():
    for cmd in ("tts", "sfx", "music", "forced-align"):
        shown = subprocess.run([sys.executable, el.__file__, cmd, "--help"], capture_output=True, text=True,
                               check=True).stdout
        assert "--wait-429" in shown, cmd
