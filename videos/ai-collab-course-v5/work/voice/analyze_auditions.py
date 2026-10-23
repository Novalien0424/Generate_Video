import json, sys, re, numpy as np, librosa
from faster_whisper import WhisperModel
names = sys.argv[1:]
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
def cer(ref, hyp):
    import difflib
    r = re.sub(r"[\W_]+", "", ref.lower()); h = re.sub(r"[\W_]+", "", hyp.lower())
    sm = difflib.SequenceMatcher(None, r, h); return 1 - sum(b.size for b in sm.get_matching_blocks()) / max(1, len(r))
out = {}
for n in names:
    d = json.load(open(f"aud-{n}.json")); clean = d["clean_text"]
    a16, _ = librosa.load(f"aud-{n}.mp3", sr=16000); segs, _ = model.transcribe(a16, language="zh", initial_prompt="以下是繁體中文。")
    hyp = "".join(s.text for s in segs)
    y, sr = librosa.load(f"aud-{n}.mp3", sr=22050)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=500, sr=sr, frame_length=1024)
    t = librosa.times_like(f0, sr=sr, hop_length=256)
    timed = d["clean_timing"]
    # sentence spans by punctuation
    sents, cur = [], []
    for c in timed:
        cur.append(c)
        if c["char"] in "。！？":
            sents.append(cur); cur = []
    rows = []
    for s in sents:
        a, b = s[0]["start"], s[-1]["end"]
        m = (t >= a) & (t <= b) & vf
        semis = 12 * np.log2(f0[m] / 100.0) if m.any() else np.array([np.nan])
        seg = y[int(a * sr):int(b * sr)]
        rows.append({"text": "".join(c["char"] for c in s)[:14], "f0_med_st": round(float(np.nanmedian(semis)), 1),
                     "f0_sd_st": round(float(np.nanstd(semis)), 2), "rms_db": round(float(20*np.log10(np.sqrt(np.mean(seg**2))+1e-9)), 1),
                     "cps": round(len(re.findall(r"[一-鿿]", "".join(c["char"] for c in s))) / max(0.1, b - a), 2)})
    voiced = f0[vf]; st = 12*np.log2(voiced/100.0)
    out[n] = {"cer": round(cer(clean, hyp), 3), "asr": hyp, "dur": round(len(y)/sr, 2), "f0_range_st(p5-p95)": round(float(np.percentile(st,95)-np.percentile(st,5)),1),
              "sentences": rows,
              "peak_vs_thoughtful_st": round(rows[2]["f0_med_st"] - rows[3]["f0_med_st"], 1) if len(rows) > 3 else None,
              "peak_vs_thoughtful_db": round(rows[2]["rms_db"] - rows[3]["rms_db"], 1) if len(rows) > 3 else None}
json.dump(out, open("../audition-metrics.json", "w"), ensure_ascii=False, indent=1)
for n, v in out.items():
    print(f"== {n}: CER {v['cer']}  dur {v['dur']}s  F0 range {v['f0_range_st(p5-p95)']} st  peak-vs-thoughtful {v['peak_vs_thoughtful_st']} st / {v['peak_vs_thoughtful_db']} dB")
    print("   ASR:", v["asr"])
    for r in v["sentences"]: print("   ", r)
