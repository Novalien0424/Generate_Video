#!/usr/bin/env python3
"""Voice QA for ElevenLabs narration takes, by measurement (nobody listens in this workflow).

A take is <name>.mp3 plus the <name>.json that `el.py tts` wrote; a copy such as
<name>.with-tail-noise.mp3 falls back to <name>.json. Per take: ASR text and English-term check
(faster-whisper large-v3, plain and --hint passes), tags read aloud, timing, stray sound after the
last spoken character, per-sentence prosody with FLAT / OVERDONE / RATE flags, and --against an
earlier take. Local only; never modifies a take. Exit 0 no take flagged, 1 flagged, 2 bad input.

ASR backend (--asr, or env VOICE_QA_ASR): `auto` (default) runs Whisper large-v3 on the Apple GPU
through mlx-whisper when this is an Apple Silicon Mac, an mlx-whisper interpreter is found (env
VOICE_QA_MLX_PYTHON, else the shebang of `mlx_whisper` on PATH, e.g. a `uv tool install mlx-whisper`)
and mlx-community/whisper-large-v3-mlx is in the local Hugging Face cache; otherwise, or when MLX
fails, faster-whisper on the CPU (int8). `mlx` fails instead of falling back; `cpu` forces the CPU.
MLX runs in one helper process (voice_qa_mlx.py) under that interpreter, so this script's Python needs
no MLX packages. Both are offline only and decode the same way (language, initial_prompt for the
hinted pass, word timestamps, condition_on_previous_text=False) except that mlx-whisper 0.4.3 has no
beam search (its decoder raises NotImplementedError for beam_size): MLX decodes greedily with the
usual temperature fallback, the CPU path with beam_size=5; MLX runs fp16 weights, the CPU int8.
Only one ASR phase runs at a time on the machine: an advisory lock on ~/.cache/voice_qa/asr.lock,
held around the ASR phase only (--no-lock skips it).

  voice_qa.py takes/ch04-S04.mp3 takes/ch04-S06.mp3 --hint "secret, Secrets Manager, cache" \\
      --peak "誰拿到映像檔，誰就拿到密碼。" --against takes/ch04-S04.take1.mp3 \\
      --against takes/ch04-S06.take1.mp3 --out qa/
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import itertools
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# Thresholds from the ch03/ch04 voice QA rounds (2026-11) unless marked new.
FLAT_RANGE_ST = 2.0    # round 3: sentence pitch medians spanning under 2 st was the monotone line
PEAK_LIFT_ST = 1.5     # round 3: a peak within 1.5 st and 3 dB of the take does not stand out
PEAK_LIFT_DB = 3.0
OVERDONE_ST = 8.0      # round 3: the largest accepted peak was +5.7 st; +8 st or +12 dB is theatrical
OVERDONE_DB = 12.0
RATE_OFF = 0.40        # rounds 3-5: a sentence 40 % off the take's median rate sounds rushed or dragged
STRAY_DBFS = -40.0     # round 5: clean tails sit near -87 dBFS; the S06 tail burst reached -38
SILENCE_DBFS = -45.0   # round 5: a 10 ms frame under this inside speech counts as silence
GAP_S = 1.0            # pauses between characters longer than this are listed
TERM_PAD_S = 0.3       # round 5: ASR words within 0.3 s of a term's timing are compared with it
VARIED_ST = 1.0        # new: --against pitch-range change counted as measurable
VARIED_DB = 1.0        # new: --against level-range change counted as measurable

SR, HOP = 16000, 160   # every measure runs on 16 kHz mono in 10 ms frames
ASR_MODEL = "large-v3"  # faster-whisper, CPU
MLX_MODEL = "mlx-community/whisper-large-v3-mlx"  # not -turbo: product terms matter more than speed
MLX_HELPER = Path(__file__).with_name("voice_qa_mlx.py")
SENT_END, CLAUSE_END, QUOTES = "。？！?!", "，、；：,;:", "「」『』"
TAG = re.compile(r"\[([^\[\]]{1,80})\]")  # el.py's audio-tag syntax
TAG_WORDS = ("warm playful curious confident optimistic thoughtful serious sad excited laugh "
             "whisper 溫暖 俏皮 好奇 自信 樂觀 沉思 嚴肅 情緒 [ ]").split()
VARIANTS = str.maketrans("啓爲裏着衆綫", "啟為裡著眾線")  # Hans-Hant glyphs that differ from Taiwan's
SWIFT_T2H = """import Foundation
while let l = readLine() {
    print(l.applyingTransform(StringTransform(rawValue: "Hans-Hant"), reverse: false) ?? l) }
"""
np = None  # numpy, imported in run() so --help works without it
LANG = "zh"  # --lang; "en" compares words, splits sentences at ". " and skips the Hans-Hant step


class InputError(Exception):
    """Unusable arguments or input: exit 2."""


def spoken(c):
    return c.isalnum()  # CJK characters, Latin letters and digits; not punctuation or spaces


def fmt(x, spec="+.1f"):
    return "n/a" if x is None else format(x, spec)


def bare(s):
    return re.sub(rf"[\s{QUOTES}]", "", s)


def syllables(text):
    """One per CJK character, digit or acronym letter; Latin words by vowel groups."""
    n = len(re.findall(r"[㐀-䶿一-鿿0-9]", text))
    for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", text):
        v = len(re.findall(r"[aeiouy]+", w.lower()))
        n += len(w) if w.isupper() else max(1, v - (v > 1 and w.endswith("e") and not w.endswith("le")))
    return n


def dbfs(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2, axis=-1)) + 1e-9)


# ---------------------------------------------------------------- input

def load_take(mp3):
    if not mp3.is_file():
        raise InputError(f"not found: {mp3}")
    stem = mp3.stem
    while not mp3.with_name(stem + ".json").is_file():  # x.with-tail-noise.mp3 -> x.json
        if "." not in stem:
            raise InputError(f"no timing JSON beside {mp3}")
        stem = stem.rsplit(".", 1)[0]
    jp = mp3.with_name(stem + ".json")
    try:
        d = json.loads(jp.read_text())
        ct, txt = d["clean_timing"], d["clean_text"]
        assert ct and any(spoken(c) for c in txt) and "".join(c["char"] for c in ct) == txt
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as e:
        raise InputError(f"{jp}: not an el.py take (clean_timing must spell clean_text) {e!r}")
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "f32le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        raise InputError(f"ffmpeg could not decode {mp3}: {e}")
    if len(raw) < SR * 4 // 10:
        raise InputError(f"{mp3}: under 0.1 s of audio")
    return {"name": mp3.stem, "mp3": mp3, "json": jp, "text": txt, "timing": ct,
            "synth": d.get("synthesis_text", ""), "audio": np.frombuffer(raw, dtype=np.float32)}


# ---------------------------------------------------------------- ASR, text, terms, tags

def run_asr(takes, hint, lang="zh"):
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(ASR_MODEL, device="cpu", compute_type="int8", local_files_only=True)
    except Exception as e:  # missing package or model not cached; never download
        raise InputError(f"whisper {ASR_MODEL} not available offline ({e}); use --skip-asr")
    for t in takes:
        t0, t["asr"] = time.time(), {}
        for name, prompt in [("plain", None)] + ([("hint", hint)] if hint else []):
            segs, _ = model.transcribe(t["audio"], language=lang, initial_prompt=prompt, beam_size=5,
                                       word_timestamps=True, condition_on_previous_text=False)
            segs = list(segs)
            t["asr"][name] = {"text": "".join(s.text for s in segs).strip(),
                              "words": [[w.word, round(w.start, 2), round(w.end, 2)]
                                        for s in segs for w in s.words]}
        t["asr_s"] = round(time.time() - t0, 1)
        print(f"voice_qa: {t['name']} ASR {t['asr_s']:.0f} s", file=sys.stderr, flush=True)


class AsrError(Exception):
    """The MLX helper failed at run time: fall back to the CPU in auto mode."""


def apple_silicon():
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def hf_snapshot(repo):
    """Local snapshot directory of a Hugging Face model repo, or None; never downloads."""
    home = os.environ.get("HF_HOME") or Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache", "huggingface")
    d = Path(os.environ.get("HF_HUB_CACHE") or Path(home, "hub"), "models--" + repo.replace("/", "--"))
    ref = d / "refs" / "main"
    snaps = ([d / "snapshots" / ref.read_text().strip()] if ref.is_file() else []) + sorted(d.glob("snapshots/*"))
    return next((s for s in snaps if (s / "config.json").is_file()
                 and any((s / w).is_file() for w in ("weights.npz", "weights.safetensors"))), None)


def mlx_python():
    """mlx-whisper's interpreter: $VOICE_QA_MLX_PYTHON, else the shebang of `mlx_whisper` on PATH."""
    py = os.environ.get("VOICE_QA_MLX_PYTHON")
    if not py and (exe := shutil.which("mlx_whisper")):
        try:
            with open(exe, "rb") as f:
                first = f.readline().decode("utf-8", "replace").strip()
        except OSError:
            first = ""
        py = shlex.split(first[2:])[0] if first.startswith("#!") and first[2:].strip() else None
    return py if py and os.path.isabs(py) and os.access(py, os.X_OK) else None


def choose_asr(mode):
    """(backend, interpreter, model dir, reason MLX was not chosen) for --asr auto|mlx|cpu."""
    if mode == "cpu":
        return "cpu", None, None, "--asr cpu"
    why, py, model = None, None, None
    if not apple_silicon():
        why = "not an Apple Silicon Mac"
    elif not (py := mlx_python()):
        why = "no mlx-whisper interpreter (set VOICE_QA_MLX_PYTHON, or uv tool install mlx-whisper)"
    elif not (model := hf_snapshot(MLX_MODEL)):
        why = f"{MLX_MODEL} is not in the local Hugging Face cache"
    if why is None:
        return "mlx", py, model, None
    if mode == "mlx":
        raise InputError(f"--asr mlx unavailable: {why}")
    return "cpu", None, None, why


def run_asr_mlx(takes, hint, lang, py, model):
    """All takes in one helper process (the model loads once); fills t["asr"] only if every take succeeds."""
    with tempfile.TemporaryDirectory(prefix="voice_qa_mlx.") as tmp:
        job = {"model": str(model), "language": lang, "takes": []}
        for i, t in enumerate(takes):
            Path(tmp, f"{i}.f32").write_bytes(t["audio"].tobytes())  # the same 16 kHz float32 the CPU path hears
            job["takes"].append({"audio": str(Path(tmp, f"{i}.f32")),
                                 "passes": [["plain", None]] + ([["hint", hint]] if hint else [])})
        Path(tmp, "job.json").write_text(json.dumps(job), encoding="utf-8")
        env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
        try:
            p = subprocess.Popen([py, str(MLX_HELPER), str(Path(tmp, "job.json"))], stdout=subprocess.PIPE,
                                 stdin=subprocess.DEVNULL, text=True, encoding="utf-8", env=env)
        except OSError as e:
            raise AsrError(f"cannot start {py}: {e}")
        done = {}
        with p:
            for line in p.stdout:
                try:
                    r = json.loads(line)
                    t, _, _ = takes[r["i"]], r["asr"]["plain"], float(r["asr_s"])
                    done[r["i"]] = r
                except (ValueError, KeyError, IndexError, TypeError):
                    print(f"voice_qa: mlx: {line.rstrip()}", file=sys.stderr, flush=True)
                    continue
                print(f"voice_qa: {t['name']} ASR {r['asr_s']:.0f} s", file=sys.stderr, flush=True)
        if p.returncode or len(done) != len(takes):
            raise AsrError(f"helper exited {p.returncode} after {len(done)} of {len(takes)} takes")
    for i, t in enumerate(takes):
        t["asr"], t["asr_s"] = done[i]["asr"], done[i]["asr_s"]


def lock_path():
    return Path.home() / ".cache" / "voice_qa" / "asr.lock"


@contextlib.contextmanager
def asr_lock(enabled=True):
    """One ASR phase at a time on this machine (advisory flock); says so on stderr while waiting."""
    if not enabled:
        yield
        return
    import fcntl
    path = lock_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        f = open(path, "a+")
    except OSError as e:
        print(f"voice_qa: cannot open lock {path} ({e}); ASR runs unlocked", file=sys.stderr, flush=True)
        yield
        return
    with f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            f.seek(0)
            holder = f.read().strip() or "another run"
            print(f"voice_qa: waiting for another ASR run to finish ({holder}; lock {path}; --no-lock skips)",
                  file=sys.stderr, flush=True)
            t0 = time.time()
            fcntl.flock(f, fcntl.LOCK_EX)
            print(f"voice_qa: ASR lock acquired after {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
        f.seek(0)
        f.truncate()
        f.write(f"pid {os.getpid()}\n")
        f.flush()
        try:
            yield
        finally:
            f.seek(0)
            f.truncate()
            fcntl.flock(f, fcntl.LOCK_UN)


def asr_phase(takes, hint, lang, mode, lock=True):
    """Run ASR on every take under the lock; returns the backend that ran ("mlx" or "cpu")."""
    backend, py, model, why = choose_asr(mode)
    with asr_lock(lock):
        if backend == "mlx":
            print(f"voice_qa: ASR backend mlx ({MLX_MODEL}, Apple GPU)", file=sys.stderr, flush=True)
            try:
                run_asr_mlx(takes, hint, lang, py, model)
                return "mlx"
            except AsrError as e:
                if mode == "mlx":
                    raise InputError(f"--asr mlx failed: {e}")
                why = f"MLX failed: {e}"
                print(f"voice_qa: {why}; falling back to the CPU", file=sys.stderr, flush=True)
        print(f"voice_qa: ASR backend cpu (faster-whisper {ASR_MODEL} int8; {why})", file=sys.stderr, flush=True)
        run_asr(takes, hint, lang)
        return "cpu"


def to_traditional(lines):
    """macOS Hans-Hant transform through swift; returns (lines, note)."""
    if not shutil.which("swift"):
        return lines, "swift not found: ASR text compared unconverted (Simplified)"
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "t2h.swift").write_text(SWIFT_T2H)
        try:
            p = subprocess.run(["swift", str(Path(tmp, "t2h.swift"))], capture_output=True, text=True,
                               input="".join(s.replace("\n", " ") + "\n" for s in lines), timeout=300)
        except (OSError, subprocess.TimeoutExpired) as e:
            return lines, f"swift failed ({e}): ASR text compared unconverted"
    out = p.stdout.split("\n")
    if p.returncode or len(out) < len(lines):
        return lines, "swift conversion failed: ASR text compared unconverted"
    return out[: len(lines)], "ASR text converted to Traditional (Hans-Hant via swift)"


def text_diffs(intended, heard):
    if LANG != "zh":  # word by word; digits and letters only, case ignored
        words = lambda s: re.findall(r"[a-z0-9]+(?:'[a-z]+)?", s.lower())
        a, b = words(intended), words(heard)
        return [{"op": op, "heard": " ".join(b[j1:j2]),
                 "context": f"{' '.join(a[max(0, i1 - 3):i1])} [{' '.join(a[i1:i2])}] {' '.join(a[i2:i2 + 3])}"}
                for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                if op != "equal"]
    cjk = lambda s: re.sub(r"[^一-鿿0-9]", "", re.sub(r"[A-Za-z]+", "", s))
    a, b = cjk(intended), cjk(heard.translate(VARIANTS))
    return [{"op": op, "heard": b[j1:j2], "context": f"{a[max(0, i1 - 3):i1]}[{a[i1:i2]}]{a[i2:i2 + 3]}"}
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            if op != "equal"]


def term_table(t, hint_terms):
    """English terms in clean_text, each checked against the ASR words heard at its time."""
    if hint_terms:  # hint terms keep multi-word names together; other words stand alone
        alt = "|".join(re.escape(h).replace(r"\ ", r"\s+") for h in hint_terms)
        pat = rf"(?<![A-Za-z0-9])(?i:{alt})(?![A-Za-z0-9])|[A-Za-z0-9]+"
    else:
        pat = r"[A-Za-z0-9]+(?: [A-Za-z0-9]+)*"
    if LANG != "zh":  # every word is English: the word diff covers the text, the table only the hint terms
        if not hint_terms:
            return []
        pat = rf"(?<![A-Za-z0-9])(?i:{alt})(?![A-Za-z0-9])"
    key = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    rows = []
    for m in re.finditer(pat, t["text"]):
        if not re.search("[A-Za-z]", m.group()):
            continue
        st, en = t["timing"][m.start()]["start"], t["timing"][m.end() - 1]["end"]
        row = {"term": m.group(), "at": round(st, 2)}
        for name, r in t["asr"].items():
            heard = "".join(w[0] for w in r["words"] if w[2] > st - TERM_PAD_S and w[1] < en + TERM_PAD_S)
            row[name] = {"heard": heard.strip(), "ok": key(m.group()) in key(heard)}
        plain, hint = row["plain"]["ok"], row.get("hint", {}).get("ok")
        row["verdict"] = {(True, True): "ok", (True, None): "ok",
                          (False, True): "ASR limit (the hint fixes it)",
                          (True, False): "hint pass only; plain heard it",
                          (False, False): "CHECK: wrong in every pass",
                          (False, None): "CHECK: no hint pass"}[plain, hint]
        rows.append(row)
    return rows


def tags_heard(t):
    words = set(TAG_WORDS)
    for m in TAG.finditer(t["synth"]):
        words.update(w for w in re.split(r"[\s,]+", m.group(1)) if len(w) >= 3 or not w.isascii())
    clean = t["text"].lower()
    return sorted({f"{w} ({name})" for name, r in t["asr"].items() for w in words
                   if r["text_t"].lower().count(w.lower()) > clean.count(w.lower())})


# ---------------------------------------------------------------- timing and tail

def timing_and_tail(t):
    a, ct = t["audio"], t["timing"]
    sp, n = [c for c in ct if spoken(c["char"])], len(a) // HOP
    env, last, dur = dbfs(a[: n * HOP].reshape(n, HOP)), sp[-1]["end"], len(a) / SR
    pauses = [(p["end"], q["start"] - p["end"]) for p, q in zip(ct, ct[1:])]
    run, longest, at = 0, 0, None  # longest audio silence between first and last spoken character
    for i in range(int(sp[0]["start"] * 100), min(int(last * 100), n)):
        run = run + 1 if env[i] < SILENCE_DBFS else 0
        if run > longest:
            longest, at = run, (i - run + 1) / 100
    i0 = int(last * 100)
    stray = [(round(i / 100, 2), round(float(env[i]), 1)) for i in range(i0, n) if env[i] > STRAY_DBFS]
    floor = env[i0 + 15:]  # from 150 ms after the last character, past its release
    tm = {"dur": dur, "first": sp[0]["start"], "last_char": sp[-1]["char"], "last_end": last,
          "trailing": dur - last, "gaps": [(round(s, 2), round(g, 2)) for s, g in pauses if g > GAP_S],
          "max_gap": max((g for _, g in pauses), default=0.0), "char_s": len(sp) / max(last - sp[0]["start"], 0.05),
          "head_dbfs": float(dbfs(a[:800])), "silence": longest / 100, "silence_at": at, "stray": stray,
          "floor_dbfs": float(np.median(floor)) if len(floor) >= 3 else None}
    if stray:  # a 100 ms fade ending 200 ms after the last character, or 50 ms before the stray
        end = max(last + 0.05, min(last + 0.20, stray[0][0] - 0.05))
        st, dst = max(last, end - 0.10), t["mp3"].with_name(t["name"] + ".faded.mp3")
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                "stream=bit_rate", "-of", "csv=p=0", str(t["mp3"])], capture_output=True, text=True)
        kbps = int(probe.stdout.strip()) // 1000 if probe.stdout.strip().isdigit() else 128
        tm["fix"] = (f'ffmpeg -i {shlex.quote(str(t["mp3"]))} -af "afade=t=out:st={st:.2f}:d={end - st:.2f}" '
                     f"-c:a libmp3lame -b:a {kbps}k {shlex.quote(str(dst))}")
    return tm


# ---------------------------------------------------------------- prosody

def prosody(t, phrases):
    import librosa
    a, ct, cs = t["audio"], t["timing"], t["text"]
    f0, vflag, vprob = librosa.pyin(a, fmin=65, fmax=450, sr=SR, frame_length=1024, hop_length=HOP)
    tf = np.arange(len(f0)) * HOP / SR + 512 / SR  # round 5's frame-time convention
    rms = librosa.feature.rms(y=a, frame_length=640, hop_length=HOP, center=True)[0][: len(f0)]
    active = 20 * np.log10(rms + 1e-9) > 20 * np.log10(rms.max() + 1e-9) - 40  # speech, not silence
    voiced = vflag & ~np.isnan(f0) & (vprob > 0.5)
    if voiced.sum() < 5:
        raise InputError(f"{t['mp3']}: no voiced speech found")
    med, ref = float(np.median(f0[voiced])), 10 * np.log10(np.mean(rms[active] ** 2))

    def measure(i, j):
        # Span over all non-space characters, punctuation included: ElevenLabs ends a sentence's last
        # character early and the voiced tail falls in the punctuation (ch04-S04: 8.85 st vs 5.22).
        sub = [c for c in ct[i:j] if not c["char"].isspace()]
        if not any(spoken(c["char"]) for c in sub):
            return None
        s, e = sub[0]["start"], sub[-1]["end"]
        pm, lm = voiced & (tf >= s) & (tf < e), active & (tf >= s) & (tf < e)
        return {"a": i, "b": j, "text": cs[i:j].strip(), "s": s, "e": e, "voiced": int(pm.sum()),
                "pitch": float(12 * np.log2(np.median(f0[pm]) / med)) if pm.sum() >= 5 else None,
                "level": float(10 * np.log10(np.mean(rms[lm] ** 2)) - ref) if lm.sum() >= 3 else None,
                "rate": syllables(cs[i:j]) / max(e - s, 0.05)}

    bounds, start, k = [], 0, 0
    while k < len(cs):
        if cs[k] in SENT_END or (LANG != "zh" and cs[k] == "." and (k + 1 == len(cs) or cs[k + 1] in ' "\n')):
            while k + 1 < len(cs) and cs[k + 1] in "」』）" + ('"' if LANG != "zh" else ""):  # a closing quote stays with its sentence
                k += 1
            bounds.append((start, k + 1))
            start = k + 1
        k += 1
    rows = [r for r in (measure(i, j) for i, j in bounds + [(start, len(cs))]) if r]
    med_rate = float(np.median([r["rate"] for r in rows]))
    for r in rows:
        r["rate_rel"] = r["rate"] / med_rate - 1
    ps, lv = [r["pitch"] for r in rows if r["pitch"] is not None], [r["level"] for r in rows if r["level"] is not None]
    out = {"median_hz": med, "rows": rows, "median_rate": med_rate, "peaks": [],
           "pitch_range": max(ps) - min(ps) if len(ps) > 1 else None, "pitch_std": float(np.std(ps)) if ps else None,
           "level_range": max(lv) - min(lv) if len(lv) > 1 else None}
    flat = [i for i, c in enumerate(cs) if not c.isspace() and c not in QUOTES]
    for ph in phrases:
        j = "".join(cs[i] for i in flat).find(bare(ph)) if bare(ph) else -1
        pk = measure(flat[j], flat[j + len(bare(ph)) - 1] + 1) if j >= 0 else None
        if pk is None:
            out["peaks"].append({"phrase": ph, "error": "not in clean_text"})
            continue
        pk.update(phrase=ph, rate_rel=pk["rate"] / med_rate - 1)
        prev = [r for r in rows if r["b"] <= pk["a"]]
        # previous clause inside the same sentence: back over 「， etc., then to the clause start
        s0 = end = pk["a"]
        while s0 > 0 and cs[s0 - 1] not in SENT_END:
            s0 -= 1
        while end > s0 and cs[end - 1] in CLAUSE_END + "「 ":
            end -= 1
        beg = end
        while beg > s0 and cs[beg - 1] not in CLAUSE_END:
            beg -= 1
        for tag, other in (("prev", prev[-1] if prev else None), ("clause", measure(beg, end) if beg < end else None)):
            pk[tag + "_text"] = other["text"] if other else None
            for m in ("pitch", "level"):
                ok = other and pk[m] is not None and other[m] is not None
                pk[f"d{m}_{tag}"] = pk[m] - other[m] if ok else None
        out["peaks"].append(pk)
    return out


def prosody_flags(p):
    flags, peaks = [], [k for k in p["peaks"] if "error" not in k]
    lifted = [k for k in peaks if abs(k["pitch"] or 0) > PEAK_LIFT_ST or abs(k["level"] or 0) > PEAK_LIFT_DB]
    if p["pitch_range"] is not None and p["pitch_range"] < FLAT_RANGE_ST and not lifted:
        flags.append("FLAT")
    if any((k["pitch"] or 0) > OVERDONE_ST or (k["level"] or 0) > OVERDONE_DB for k in peaks):
        flags.append("OVERDONE")
    if any(abs(r["rate_rel"]) > RATE_OFF for r in p["rows"]):
        flags.append("RATE")
    return flags


def varied(new, old):
    if None in (new["pitch_range"], old["pitch_range"], new["level_range"], old["level_range"]):
        return "not comparable (fewer than two measured sentences)"
    dr, dl = new["pitch_range"] - old["pitch_range"], new["level_range"] - old["level_range"]
    more, less = dr >= VARIED_ST or dl >= VARIED_DB, dr <= -VARIED_ST or dl <= -VARIED_DB
    word = "mixed" if more and less else "yes" if more else "no, less varied" if less else "no measurable difference"
    return (f"{word} (pitch range {dr:+.2f} st, std {new['pitch_std'] - old['pitch_std']:+.2f} st, "
            f"level range {dl:+.1f} dB; measurable = {VARIED_ST:g} st or {VARIED_DB:g} dB)")


# ---------------------------------------------------------------- report

def peak_line(k, label=""):
    if "error" in k:
        return f"PEAK{label} {k['phrase']}: {k['error']}"
    return (f"PEAK{label} {k['phrase'][:16]} {k['s']:.2f}-{k['e']:.2f}: pitch {fmt(k['pitch'])} st, "
            f"level {fmt(k['level'])} dB, rate {k['rate_rel'] * 100:+.0f}% | vs previous sentence "
            f"{fmt(k['dpitch_prev'])} st {fmt(k['dlevel_prev'])} dB | vs previous clause "
            f"({k['clause_text'] or '-'}) {fmt(k['dpitch_clause'])} st {fmt(k['dlevel_clause'])} dB")


def report(t, asr_note):
    tm, p, old, out = t["tm"], t["prosody"], t.get("old"), [f"== {t['name']}  (timing {t['json'].name})"]
    if "asr" in t:
        out.append("TEXT   " + ", ".join(f"{n} {len(r['diffs'])} diffs" for n, r in t["asr"].items())
                   + f"  [{asr_note}]")
        out += [f"       {n:5} {d['op']:7} {d['context']}  heard [{d['heard']}]"
                for n, r in t["asr"].items() for d in r["diffs"]]
        bad = [r for r in t["terms"] if r["verdict"] != "ok"]
        out.append(f"TERMS  {len(t['terms'])} found, {len(bad)} not heard in every pass")
        out += [f"       {r['term']} @{r['at']:.2f}  " + "  ".join(
            f"{n} {'OK' if r[n]['ok'] else 'DIFF'} {r[n]['heard']!r}" for n in t["asr"]) + f"  -> {r['verdict']}"
            for r in bad]
        out.append("TAGS   " + ("READ ALOUD: " + ", ".join(t["tags"]) if t["tags"] else "none read aloud"))
    out.append(f"TIMING dur {tm['dur']:.2f} s | first {tm['first']:.2f} s | trailing {tm['trailing']:.2f} s after "
               f"'{tm['last_char']}' | gaps>{GAP_S:g}s {tm['gaps'] or 'none'} (max {tm['max_gap']:.2f})"
               f" | {tm['char_s']:.2f} char/s | head 0-50 ms {tm['head_dbfs']:.1f} dBFS"
               f" | longest silence {tm['silence']:.2f} s @{fmt(tm['silence_at'], '.2f')}")
    if tm["stray"]:
        hits = " ".join(f"{s:.2f}s {d:+.1f}" for s, d in tm["stray"][:8]) + (" ..." if len(tm["stray"]) > 8 else "")
        out += [f"TAIL   STRAY SOUND after {tm['last_end']:.2f} s (dBFS): {hits}", f"       fix: {tm['fix']}"]
    else:
        out.append(f"TAIL   clean: nothing above {STRAY_DBFS:g} dBFS after {tm['last_end']:.2f} s"
                   f" (floor {fmt(tm['floor_dbfs'], '.0f')} dBFS)")
    out.append(f"PROSODY median {p['median_hz']:.0f} Hz | pitch range {fmt(p['pitch_range'], '.2f')} st, "
               f"std {fmt(p['pitch_std'], '.2f')} | level range {fmt(p['level_range'], '.1f')} dB"
               f" | median {p['median_rate']:.2f} syl/s")
    rows, orows = p["rows"], old["prosody"]["rows"] if old else []
    cell = lambda x: f"{fmt(x['pitch']):>6} {fmt(x['level']):>6} {x['rate_rel'] * 100:+5.0f}%" if x else " " * 20
    out.append("   #  span           pitch  level   rate" + ("  | old pitch  level   rate" if old else "") + "  text")
    pairs = [(i, None) for i in range(len(rows))]
    if old:  # pair sentences by text, so a reworded or extra sentence does not shift the rest
        sm = difflib.SequenceMatcher(None, [r["text"] for r in rows], [o["text"] for o in orows], autojunk=False)
        pairs = [ij for _, i1, i2, j1, j2 in sm.get_opcodes()
                 for ij in itertools.zip_longest(range(i1, i2), range(j1, j2))]
    for i, j in pairs:
        r, o = (rows[i] if i is not None else None), (orows[j] if j is not None else None)
        line = (f"  {i + 1:2d}  {r['s']:6.2f}-{r['e']:6.2f}" if r else "   -" + " " * 15) + "  " + cell(r)
        if old:
            line += "  |   " + cell(o) + ("  (old text differs)" if r and o and r["text"] != o["text"] else "")
        out.append(line + "  " + (r or o)["text"][:24])
    for i, k in enumerate(p["peaks"]):
        out += [peak_line(k)] + ([peak_line(old["prosody"]["peaks"][i], " old")] if old else [])
    if old:
        op = old["prosody"]
        out.append(f"AGAINST {old['name']}: pitch range {fmt(p['pitch_range'], '.2f')} vs "
                   f"{fmt(op['pitch_range'], '.2f')} st, std {fmt(p['pitch_std'], '.2f')} vs "
                   f"{fmt(op['pitch_std'], '.2f')}, level range {fmt(p['level_range'], '.1f')} vs "
                   f"{fmt(op['level_range'], '.1f')} dB, median rate {p['median_rate']:.2f} vs {op['median_rate']:.2f}")
        out.append(f"       more varied than {old['name']}? {t['varied']}")
    return out + [f"FLAGS  {' '.join(t['flags']) or 'none'}", ""]


def run(args):
    global np
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise InputError("ffmpeg/ffprobe not found")
    try:
        import numpy as np
        import librosa  # noqa: F401  fail before the slow ASR pass
    except ImportError as e:
        raise InputError(f"{e.name} is not installed (use the repo's .venv-mv python)")
    if args.against and len(args.against) != len(args.takes):
        raise InputError(f"give --against once per take, in order ({len(args.takes)} takes, "
                         f"{len(args.against)} --against)")
    try:
        peak_map = json.loads(args.peaks.read_text()) if args.peaks else {}
        assert isinstance(peak_map, dict) and all(
            isinstance(v, list) and all(isinstance(s, str) for s in v) for v in peak_map.values())
    except (OSError, ValueError, AssertionError) as e:
        raise InputError(f"--peaks {args.peaks}: needs a JSON object of take name -> list of phrases {e!r}")
    hint = [h.strip() for h in args.hint.split(",") if h.strip()]
    hint_terms = sorted(hint, key=len, reverse=True)  # longest first for term matching only
    takes, olds = [load_take(p) for p in args.takes], [load_take(p) for p in args.against]
    asr_note, backend = "--skip-asr", None
    if not args.skip_asr:
        # the prompt keeps the given order: order changes what Whisper hears
        backend = asr_phase(takes, ", ".join(hint), LANG, args.asr, lock=not args.no_lock)
        texts = [r["text"] for t in takes for r in t["asr"].values()]
        conv, asr_note = to_traditional(texts) if LANG == "zh" else (texts, f"ASR language {LANG}")
        for (t, r), text_t in zip([(t, r) for t in takes for r in t["asr"].values()], conv):
            r["text_t"], r["diffs"] = text_t, text_diffs(t["text"], text_t)
        for t in takes:
            t["terms"], t["tags"] = term_table(t, hint_terms), tags_heard(t)
    for i, t in enumerate(takes):
        t0 = time.time()
        phrases = [ph for ph in args.peak if bare(ph) in bare(t["text"])]
        phrases += peak_map.get(t["name"], peak_map.get(t["json"].stem, []))
        t["tm"], t["prosody"] = timing_and_tail(t), prosody(t, phrases)
        t["flags"] = ["TAG"] * bool(t.get("tags")) + ["TAIL"] * bool(t["tm"]["stray"]) + prosody_flags(t["prosody"])
        if olds:
            t["old"], olds[i]["prosody"] = olds[i], prosody(olds[i], phrases)
            t["varied"] = varied(t["prosody"], olds[i]["prosody"])
        t["audio_s"] = round(time.time() - t0, 1)
        print(f"voice_qa: {t['name']} audio checks {t['audio_s']:.0f} s", file=sys.stderr, flush=True)
    for t in takes:
        print("\n".join(report(t, asr_note)))
    unused = [ph for ph in args.peak if not any(bare(ph) in bare(t["text"]) for t in takes)]
    if unused:
        print(f"note: --peak not found in any take: {', '.join(unused)}\n")
    print(f"{'take':28} {'dur':>6} {'pitch rng':>9} {'lvl rng':>7} {'diffs':>6} {'CHECK terms':>11}  flags")
    for t in takes:
        p, asr = t["prosody"], "asr" in t
        diffs = "/".join(str(len(r["diffs"])) for r in t["asr"].values()) if asr else "-"
        terms = str(sum(r["verdict"].startswith("CHECK") for r in t["terms"])) if asr else "-"
        print(f"{t['name']:28} {t['tm']['dur']:6.1f} {fmt(p['pitch_range'], '.2f'):>9} "
              f"{fmt(p['level_range'], '.1f'):>7} {diffs:>6} {terms:>11}  {' '.join(t['flags']) or '-'}")
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        keep = lambda t: {k: v for k, v in t.items() if k not in ("audio", "timing", "old")}
        doc = {"hint": hint, "asr": {None: None, "cpu": ASR_MODEL, "mlx": MLX_MODEL}[backend],
               "asr_backend": backend, "asr_note": asr_note,
               "takes": [dict(keep(t), old=keep(t["old"]) if "old" in t else None) for t in takes]}
        (args.out / "voice_qa.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1, default=str) + "\n")
    return 1 if any(t["flags"] for t in takes) else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("takes", nargs="+", type=Path, metavar="TAKE.mp3")
    ap.add_argument("--hint", default="", help='comma-separated terms for the hinted ASR pass: "Redis, Valkey"')
    ap.add_argument("--peak", action="append", default=[], metavar="PHRASE",
                    help="phrase meant to stand out; repeatable, measured in every take containing it")
    ap.add_argument("--peaks", type=Path, metavar="FILE.json", help='per-take peaks: {"ch04-S04": ["phrase"]}')
    ap.add_argument("--against", action="append", default=[], type=Path, metavar="OLD.mp3",
                    help="earlier take of the same text, for prosody side by side; once per take, in order")
    ap.add_argument("--lang", default="zh", help="take language for ASR and text comparison: zh (default) or en")
    ap.add_argument("--skip-asr", action="store_true", help="audio-only checks (no text, term or tag check)")
    ap.add_argument("--asr", choices=("auto", "mlx", "cpu"), default=os.environ.get("VOICE_QA_ASR") or "auto",
                    help="ASR backend: auto (MLX on Apple Silicon when ready, else CPU), mlx, cpu; env VOICE_QA_ASR")
    ap.add_argument("--no-lock", action="store_true", help="do not wait for other voice_qa ASR runs on this machine")
    ap.add_argument("--out", type=Path, metavar="DIR", help="also write DIR/voice_qa.json with every measurement")
    args = ap.parse_args(argv)
    if args.asr not in ("auto", "mlx", "cpu"):
        ap.error(f"VOICE_QA_ASR={args.asr!r}: use auto, mlx or cpu")
    global LANG
    LANG = args.lang
    try:
        return run(args)
    except InputError as e:
        print(f"voice_qa: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
