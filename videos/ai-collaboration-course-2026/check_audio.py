import argparse
import json
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

from produce import WORK, read_json, save_json


def main(selected=None):
    import soundfile

    selections = [("S01", 0, 19), ("S03", -30, None), ("S17", 0, 24),
                  ("S22", -20, None), ("S31", 0, None), ("S40", -22, None), ("S41", -24, None)]
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=3,
                         num_workers=1, local_files_only=True)
    results = [sample for sample in read_json(WORK / "audio-asr.json")["samples"]
               if sample["scene"] not in selected] if selected and (WORK / "audio-asr.json").exists() else []
    for scene_id, start, end in selections:
        if selected and scene_id not in selected:
            continue
        audio, rate = soundfile.read(WORK / "vo" / f"{scene_id}.wav")
        import scipy.signal

        audio = scipy.signal.resample_poly(audio, 1, 3).astype(np.float32)
        start = max(0, len(audio) / 16000 + start) if start < 0 else start
        words = read_json(WORK / "vo" / f"{scene_id}.json")["words"]
        speech_end = (words[-1]["offset"] + words[-1]["duration"]) / 1e7 + 0.08
        stop = min(len(audio), round(speech_end * 16000)) if end is None else round(end * 16000)
        sample = audio[round(start * 16000):stop]
        segments, info = model.transcribe(sample, language="zh", beam_size=3, vad_filter=True,
                                          condition_on_previous_text=False, temperature=0)
        text = "".join(segment.text for segment in segments)
        result = {"scene": scene_id, "source_offset": start, "sample_seconds": len(sample) / 16000, "asr": text}
        results.append(result)
        save_json(WORK / "audio-asr.json", {"model": "cached faster-whisper large-v3 int8 cpu", "not_perceptual_listening": True, "samples": results})
        print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", action="append")
    arguments = parser.parse_args()
    main(arguments.scene)
