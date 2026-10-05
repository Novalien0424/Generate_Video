"""Re-listen to doubtful spots: transcribe short clips with a script-biased prompt.

If the biased pass returns the intended word, the speaker said it clearly enough and the
first pass was an ASR slip; if it still returns something else, flag it for a human ear.
"""
import whisperx

device = "cpu"
model = whisperx.load_model("large-v3", device, compute_type="int8", language="zh",
                            asr_options={"initial_prompt": "以下是繁體中文的痔瘡手術衛教旁白：軟組織、止痛藥、軟便劑、坐浴、鍾醫師、括約肌、恢復室、低渣飲食、內痔外痔、脫出、麻醉專科醫師、如一聯合診所。"})
audio = whisperx.load_audio("narration_raw.wav")
phone = whisperx.load_audio("phone_raw.wav")
SR = 16000
spots = [
    ("軟組織", 19.6, 24.0), ("脫出的程度", 26.9, 30.0), ("括約肌", 72.0, 76.5), ("內痔外痔", 78.8, 81.5),
    ("低渣", 85.3, 88.5), ("鍾醫師再加上", 98.5, 101.5), ("止痛藥", 117.8, 121.5), ("坐浴", 125.5, 129.5),
    ("鍾醫師有", 138.3, 141.5), ("麻醉科專科", 144.0, 148.0), ("恢復室", 148.0, 151.5), ("男病人", 158.0, 161.5),
]
for name, a, b in spots:
    seg = audio[int(a * SR):int(b * SR)]
    r = model.transcribe(seg, batch_size=4, language="zh")
    print(f"{name:8s} {a:6.1f}-{b:6.1f}  →  {''.join(s['text'] for s in r['segments'])}")
r = model.transcribe(phone, batch_size=4, language="zh")
print(f"{'電話':8s}  →  {''.join(s['text'] for s in r['segments'])}")
