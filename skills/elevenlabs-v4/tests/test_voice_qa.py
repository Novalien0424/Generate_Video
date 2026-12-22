"""Offline tests for voice_qa.py's ASR backend choice, lock and MLX fallback (stub helper; no model, no network)."""
import array, fcntl, os, stat, sys, threading, time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import voice_qa  # noqa: E402

STUB = """import json, sys
job = json.load(open(sys.argv[1], encoding="utf-8"))
mode = {mode!r}
for i, take in enumerate(job["takes"]):
    if mode == "die" and i == 1:
        sys.exit(3)
    n = len(open(take["audio"], "rb").read()) // 4
    asr = {{name: {{"text": f"{{name}} {{n}} {{job['language']}} {{prompt}}", "words": [["w", 0.0, 0.5]]}}
           for name, prompt in take["passes"]}}
    print(json.dumps({{"i": i, "asr": asr, "asr_s": 0.1}}), flush=True)
"""


def takes(n=2):
    return [{"name": f"t{i}", "audio": array.array("f", [0.0] * (100 + i))} for i in range(n)]


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Apple Silicon, a cached fake model, an mlx_whisper on PATH whose shebang is this Python, HOME in tmp."""
    snap = tmp_path / "hub" / "models--mlx-community--whisper-large-v3-mlx" / "snapshots" / "abc"
    snap.mkdir(parents=True)
    (snap / "config.json").write_text("{}")
    (snap / "weights.npz").write_bytes(b"")
    (snap.parents[1] / "refs").mkdir()
    (snap.parents[1] / "refs" / "main").write_text("abc")
    bindir = tmp_path / "bin"
    bindir.mkdir()
    exe = bindir / "mlx_whisper"
    exe.write_text(f"#!{sys.executable}\nprint('mlx_whisper')\n")
    exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "hub"))
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("VOICE_QA_MLX_PYTHON", raising=False)
    monkeypatch.setattr(voice_qa, "apple_silicon", lambda: True)
    return tmp_path


def stub(tmp_path, monkeypatch, mode="ok"):
    helper = tmp_path / f"stub_{mode}.py"
    helper.write_text(STUB.format(mode=mode))
    monkeypatch.setattr(voice_qa, "MLX_HELPER", helper)


def fake_cpu(monkeypatch):
    calls = []

    def run_asr(ts, hint, lang):
        calls.append([t["name"] for t in ts])
        for t in ts:
            t["asr"], t["asr_s"] = {"plain": {"text": "cpu", "words": []}}, 0.0
    monkeypatch.setattr(voice_qa, "run_asr", run_asr)
    return calls


# ---------------------------------------------------------------- backend choice

def test_auto_picks_mlx_from_shebang_and_cache(env):
    backend, py, model, why = voice_qa.choose_asr("auto")
    assert (backend, py, model.name, why) == ("mlx", sys.executable, "abc", None)


def test_env_interpreter_wins_over_path(env, monkeypatch):
    monkeypatch.setenv("VOICE_QA_MLX_PYTHON", "/bin/sh")
    assert voice_qa.choose_asr("auto")[1] == "/bin/sh"


@pytest.mark.parametrize("break_it, reason", [
    ("platform", "Apple Silicon"), ("interpreter", "interpreter"), ("model", "cache")])
def test_auto_falls_to_cpu_and_mlx_refuses(env, monkeypatch, break_it, reason):
    if break_it == "platform":
        monkeypatch.setattr(voice_qa, "apple_silicon", lambda: False)
    elif break_it == "interpreter":
        monkeypatch.setenv("PATH", "/nonexistent")
    else:
        monkeypatch.setenv("HF_HUB_CACHE", str(env / "empty"))
    backend, _, _, why = voice_qa.choose_asr("auto")
    assert backend == "cpu" and reason in why
    with pytest.raises(voice_qa.InputError, match=reason):
        voice_qa.choose_asr("mlx")


def test_cpu_forced(env):
    assert voice_qa.choose_asr("cpu")[0] == "cpu"


def test_env_var_sets_default_and_bad_value_exits(monkeypatch, capsys):
    monkeypatch.setenv("VOICE_QA_ASR", "gpu")
    with pytest.raises(SystemExit):
        voice_qa.main(["x.mp3"])
    assert "VOICE_QA_ASR" in capsys.readouterr().err


# ---------------------------------------------------------------- MLX helper and fallback

def test_mlx_fills_the_cpu_shape(env, monkeypatch, capsys):
    stub(env, monkeypatch)
    cpu = fake_cpu(monkeypatch)
    ts = takes()
    assert voice_qa.asr_phase(ts, "Redis, Valkey", "zh", "auto") == "mlx"
    assert cpu == []
    assert ts[0]["asr"]["plain"] == {"text": "plain 100 zh None", "words": [["w", 0.0, 0.5]]}
    assert ts[1]["asr"]["hint"]["text"] == "hint 101 zh Redis, Valkey" and ts[1]["asr_s"] == 0.1
    err = capsys.readouterr().err
    assert "ASR backend mlx" in err and "t1 ASR 0 s" in err


def test_no_hint_means_one_pass(env, monkeypatch):
    stub(env, monkeypatch)
    ts = takes(1)
    voice_qa.asr_phase(ts, "", "en", "mlx")
    assert list(ts[0]["asr"]) == ["plain"]


def test_auto_falls_back_to_cpu_when_helper_dies(env, monkeypatch, capsys):
    stub(env, monkeypatch, "die")
    cpu = fake_cpu(monkeypatch)
    ts = takes()
    assert voice_qa.asr_phase(ts, "x", "zh", "auto") == "cpu"
    assert cpu == [["t0", "t1"]] and all(t["asr"]["plain"]["text"] == "cpu" for t in ts)
    err = capsys.readouterr().err
    assert "after 1 of 2 takes" in err and "falling back" in err and "ASR backend cpu" in err


def test_mlx_mode_fails_clearly(env, monkeypatch):
    stub(env, monkeypatch, "die")
    cpu = fake_cpu(monkeypatch)
    with pytest.raises(voice_qa.InputError, match="--asr mlx failed"):
        voice_qa.asr_phase(takes(), "", "zh", "mlx")
    assert cpu == []


def test_auto_falls_back_when_interpreter_is_gone(env, monkeypatch, capsys):
    stub(env, monkeypatch)
    cpu = fake_cpu(monkeypatch)
    monkeypatch.setattr(voice_qa, "choose_asr", lambda mode: ("mlx", str(env / "gone" / "python"), env, None))
    assert voice_qa.asr_phase(takes(), "", "zh", "auto") == "cpu" and cpu
    assert "cannot start" in capsys.readouterr().err


# ---------------------------------------------------------------- lock

def test_lock_waits_for_holder(env, capsys):
    path = voice_qa.lock_path()
    path.parent.mkdir(parents=True)
    holder = open(path, "a+")
    fcntl.flock(holder, fcntl.LOCK_EX)
    holder.write("pid 999\n")
    holder.flush()
    threading.Timer(0.5, lambda: fcntl.flock(holder, fcntl.LOCK_UN)).start()
    t0 = time.time()
    with voice_qa.asr_lock():
        assert time.time() - t0 >= 0.4
        assert path.read_text() == f"pid {os.getpid()}\n"
    holder.close()
    err = capsys.readouterr().err
    assert "waiting for another ASR run" in err and "pid 999" in err and "lock acquired" in err
    with open(path) as f:  # released afterwards
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_no_lock_ignores_holder(env, capsys):
    path = voice_qa.lock_path()
    path.parent.mkdir(parents=True)
    with open(path, "a+") as holder:
        fcntl.flock(holder, fcntl.LOCK_EX)
        with voice_qa.asr_lock(enabled=False):
            pass
    assert "waiting" not in capsys.readouterr().err


def test_asr_phase_holds_the_lock(env, monkeypatch):
    seen = []

    def run_asr(ts, hint, lang):
        with open(voice_qa.lock_path()) as f:
            with pytest.raises(BlockingIOError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        seen.append(True)
        for t in ts:
            t["asr"] = {}
    monkeypatch.setattr(voice_qa, "run_asr", run_asr)
    voice_qa.asr_phase(takes(1), "", "zh", "cpu")
    assert seen
