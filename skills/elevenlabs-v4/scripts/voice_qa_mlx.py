#!/usr/bin/env python3
"""MLX (Apple GPU) speech recognition for voice_qa.py. Not run by hand: voice_qa.py starts it with
mlx-whisper's own interpreter, so the project's venv needs no MLX packages.

  voice_qa_mlx.py JOB.json

JOB: {"model": local model dir, "language": "zh", "takes": [{"audio": raw float32 16 kHz mono file,
"passes": [[pass name, initial prompt or null], ...]}, ...]}. Writes one JSON line per take to stdout,
in order: {"i": index, "asr": {pass: {"text", "words": [[word, start, end], ...]}}, "asr_s": seconds}.
The model loads once for the whole job. Offline only: never downloads.
"""

import json
import os
import sys
import time

os.environ["HF_HUB_OFFLINE"] = "1"

import numpy as np  # noqa: E402  (mlx-whisper depends on numpy)
import mlx_whisper  # noqa: E402


def main(job_path):
    with open(job_path, encoding="utf-8") as f:
        job = json.load(f)
    if not os.path.isdir(job["model"]):
        sys.exit(f"voice_qa_mlx: model directory not found: {job['model']}")
    for i, take in enumerate(job["takes"]):
        audio = np.fromfile(take["audio"], dtype=np.float32)
        t0, asr = time.time(), {}
        for name, prompt in take["passes"]:
            # Same choices as the CPU path where mlx-whisper has them; it has no beam search (greedy).
            r = mlx_whisper.transcribe(audio, path_or_hf_repo=job["model"], language=job["language"],
                                       initial_prompt=prompt, word_timestamps=True,
                                       condition_on_previous_text=False, verbose=None)
            segs = r["segments"]
            asr[name] = {"text": "".join(s["text"] for s in segs).strip(),
                         "words": [[w["word"], round(float(w["start"]), 2), round(float(w["end"]), 2)]
                                   for s in segs for w in s.get("words", [])]}
        print(json.dumps({"i": i, "asr": asr, "asr_s": round(time.time() - t0, 1)}), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
