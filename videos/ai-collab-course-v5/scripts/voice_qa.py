"""Decode takes to 48 kHz WAV, transcribe each, flag mismatches / spoken tags / odd silences."""
import json, re, difflib, subprocess, sys
from pathlib import Path
import numpy as np, librosa, soundfile as sf
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parents[1]
TAKES = ROOT / "work/voice/takes"; WAV = ROOT / "work/voice/wav"; WAV.mkdir(exist_ok=True)
plan = json.loads((ROOT / "work/voice/plan-main.json").read_text())
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
NUM = str.maketrans("0123456789", "〇一二三四五六七八九")

def norm(s):
    s = s.lower().translate(NUM)
    return re.sub(r"[\W_]+", "", s)

only = set(sys.argv[1:])  # optional section ids: re-check just these, keep the other rows
QA = ROOT / "work/voice/voice-qa.json"
rows = [r for r in json.loads(QA.read_text()) if r["id"] not in only] if only and QA.exists() else []
for seg in plan["segments"]:
    sid = seg["id"]
    if only and sid not in only:
        continue
    wav = WAV / f"{sid}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(TAKES / f"{sid}.mp3"), "-ac", "1", "-ar", "48000",
                    "-c:a", "pcm_s24le", str(wav)], check=True)
    y, sr = sf.read(wav)
    rec = json.loads((TAKES / f"{sid}.json").read_text())
    timed = rec["clean_timing"]
    a16 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    segs, _ = model.transcribe(a16, language="zh", initial_prompt="以下是繁體中文的教學旁白。")
    hyp = "".join(s.text for s in segs)
    ref = rec["clean_text"]
    sm = difflib.SequenceMatcher(None, norm(ref), norm(hyp), autojunk=False)
    cer = 1 - sum(b.size for b in sm.get_matching_blocks()) / max(1, len(norm(ref)))
    spoken_tags = re.findall(r"warm|playful|curious|thoughtful|serious|confident|optimistic|excited|pause", hyp, re.I)
    env = librosa.feature.rms(y=y, frame_length=2048, hop_length=480)[0]
    db = 20 * np.log10(env + 1e-9)
    loud = np.where(db > db.max() - 40)[0]
    head, tail = loud[0] * 0.01, (len(db) - loud[-1]) * 0.01
    peak = float(np.max(np.abs(y)))
    rows.append({"id": sid, "dur": round(len(y) / sr, 3), "last_char_end": timed[-1]["end"],
                 "head_sil": round(head, 2), "tail_sil": round(tail, 2), "peak": round(peak, 3),
                 "cer": round(cer, 3), "spoken_tags": spoken_tags, "asr": hyp})
    flag = "  <-- CHECK" if cer > 0.08 or spoken_tags or peak > 0.99 else ""
    print(f"{sid:5} dur {len(y)/sr:6.2f}s cer {cer:.3f} tags {spoken_tags}{flag}", flush=True)
order = [s["id"] for s in plan["segments"]]
rows.sort(key=lambda r: order.index(r["id"]))
QA.write_text(json.dumps(rows, ensure_ascii=False, indent=1))
print("total", round(sum(r["dur"] for r in rows), 1), "s")
