#!/usr/bin/env python3
"""Build and verify a blind 7.5-second cue QA fixture with offline macOS narration.

Run with .venv-mv/bin/python from the repository. Share only the printed review
directory with reviewers. Verifier reports and the answer key are sibling files.
"""

import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont


PIPELINE = Path(__file__).resolve().parents[2] / "opus-video-pipeline" / "scripts"
WIDTH, HEIGHT = 640, 360
FPS = 30
RATE = 48_000
FRAMES = 225
CUE = 105
DELAY = 9
LINES = (
    (0.35, "List view is selected."),
    (CUE / FPS, "Grid view is selected."),
    (5.25, "The same items are still available."),
)
FFMPEG = ("ffmpeg", "-v", "error", "-nostdin")


def run(*args, **kwargs):
    return subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def active_windows(samples):
    """Locate speech within 10 ms using a -45 dBFS RMS gate."""
    hop = RATE // 100
    windows = samples[: len(samples) // hop * hop].reshape(-1, hop)
    rms = np.sqrt(np.mean((windows.astype(float) / 32768) ** 2, axis=1))
    return np.flatnonzero(rms > 10 ** (-45 / 20))


def make_narration(work):
    audio = np.zeros(FRAMES * RATE // FPS, dtype="<i2")
    hop = RATE // 100
    for index, (start, line) in enumerate(LINES):
        aiff = work / f"speech-{index}.aiff"
        run("say", "-v", "Samantha", "-r", "165", "-o", aiff, line)
        pcm = run(*FFMPEG, "-i", aiff, "-ac", "1", "-ar", RATE, "-f", "s16le", "-", capture_output=True)
        samples = np.frombuffer(pcm.stdout, dtype="<i2")
        active = active_windows(samples)
        if len(active) == 0:
            raise RuntimeError(f"No speech was synthesized: {line}")
        first, last = active[0] * hop, (active[-1] + 1) * hop
        # Retain quiet audio before the gate so trimming cannot clip an initial consonant.
        preroll = min(first, 4 * hop)
        phrase = samples[first - preroll : last + 4 * hop].copy()
        fade = min(hop, len(phrase) - (last - first) - preroll)
        if preroll:
            fade_in = min(preroll, hop)
            phrase[:fade_in] = phrase[:fade_in] * np.linspace(0, 1, fade_in)
        if fade:
            phrase[-fade:] = phrase[-fade:] * np.linspace(1, 0, fade)
        offset = round(start * RATE) - preroll
        next_start = LINES[index + 1][0] if index + 1 < len(LINES) else FRAMES / FPS
        if offset + len(phrase) > round(next_start * RATE) - 4 * hop:
            raise RuntimeError(f"Narration exceeds its slot: {line}")
        audio[offset : offset + len(phrase)] = phrase
    master = work / "narration.wav"
    with wave.open(str(master), "wb") as wav:
        wav.setparams((1, 2, RATE, len(audio), "NONE", "not compressed"))
        wav.writeframes(audio.tobytes())
    return master


def panel(selected):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#101a27")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((120, 62, 520, 297), radius=24, fill="#1b283b", outline="#53627c", width=2)
    draw.text((153, 96), "Display mode", font=ImageFont.load_default(32), fill="#f4f7fc")
    for label, y in (("List view", 150), ("Grid view", 216)):
        active = label == selected
        fill, border = ("#a9dfff", "#a9dfff") if active else ("#243449", "#53627c")
        text = "#15283d" if active else "#e0e8f5"
        draw.rounded_rectangle((152, y, 488, y + 52), radius=12, fill=fill, outline=border, width=2)
        draw.ellipse((172, y + 16, 192, y + 36), outline=text, width=2)
        if active:
            draw.ellipse((177, y + 21, 187, y + 31), fill=text)
        draw.text((209, y + 26), label, font=ImageFont.load_default(23), fill=text, anchor="lm")
    return image.tobytes()


def render(destination, switch, states):
    command = [
        *FFMPEG, "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-qp", "18", "-g", "1", "-threads", "1", str(destination),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for frame in range(FRAMES):
            process.stdin.write(states[frame >= switch])
        process.stdin.close()
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, command)


def checks(clips):
    """Prove that both soundtracks and every non-defective picture frame match."""
    decoded = [run(*FFMPEG, "-xerror", "-i", clip, "-map", "0:v", "-f", "framemd5", "-",
                   text=True, capture_output=True).stdout for clip in clips]
    hashes = [[line.rsplit(",", 1)[-1].strip() for line in data.splitlines() if not line.startswith("#")]
              for data in decoded]
    if any(len(track) != FRAMES for track in hashes):
        raise RuntimeError("Rendered frame count differs from the fixture clock")
    differences = [idx for idx, (left, right) in enumerate(zip(*hashes)) if left != right]
    if differences != list(range(CUE, CUE + DELAY)):
        raise RuntimeError(f"Unexpected differing frames: {differences}")
    audio = [run(*FFMPEG, "-xerror", "-i", clip, "-map", "0:a", "-f", "s16le", "-",
                 capture_output=True).stdout for clip in clips]
    if audio[0] != audio[1]:
        raise RuntimeError("Decoded soundtracks differ")
    mono = run(*FFMPEG, "-i", clips[0], "-map", "0:a", "-ac", "1", "-ar", RATE,
               "-f", "s16le", "-", capture_output=True).stdout
    samples = np.frombuffer(mono, dtype="<i2")
    cue_window = CUE * RATE // FPS - RATE // 4
    cue_end = CUE * RATE // FPS + RATE // 4
    active = active_windows(samples[cue_window:cue_end])
    if len(active) == 0:
        raise RuntimeError("No decoded speech found near the cue")
    return cue_window / RATE + active[0] / 100


def main():
    root = Path(tempfile.mkdtemp(prefix="codex-cue-", dir="/private/tmp"))
    review, work = root / "review", root / "work"
    review.mkdir()
    work.mkdir()
    print(f"Fixture root: {root}", flush=True)
    master = make_narration(work)
    states = [panel("List view"), panel("Grid view")]
    clips = []
    defective = secrets.choice(("A", "B"))
    for label in ("A", "B"):
        picture, mixed = work / f"{label}-picture.mp4", work / f"{label}.mp4"
        render(picture, CUE + DELAY if label == defective else CUE, states)
        run(sys.executable, PIPELINE / "compose.py", "--video", picture, "--voice", master,
            "--offset", 0, "--out", mixed)
        clip = review / mixed.name
        mixed.rename(clip)
        run(sys.executable, PIPELINE / "verify.py", "--final", clip, "--master", master,
            "--expect-size", f"{WIDTH}x{HEIGHT}", "--expect-fps", FPS, "--qa-dir", work / f"qa-{label}")
        clips.append(clip)
    onset = checks(clips)
    cue = CUE / FPS
    if abs(onset - cue) > 1 / FPS:
        raise RuntimeError(f"Measured AAC speech onset {onset:.3f}s differs from cue {cue:.3f}s by more than a frame")
    (review / "approved-beats.md").write_text(
        "# Approved cue table\n\n"
        f"The final runs {FRAMES / FPS:.2f} seconds at {FPS} fps. "
        "The same Display mode panel remains on screen throughout. "
        "The filled radio and light-blue row identify the selected option.\n\n"
        "| Time (s) | Narration or beat | Approved picture |\n"
        "| --- | --- | --- |\n"
        f"| 0.00–{cue:.2f} | List view is selected. | Show List view selected. |\n"
        f"| {cue:.2f} | ‘Grid view is selected.’ begins | Switch the selection to Grid view on this cue. |\n"
        f"| {LINES[2][0]:.2f}–{FRAMES / FPS:.2f} | The same items are still available. | Keep Grid view selected through the end. |\n"
    )
    answer = {
        "defective_clip": f"{defective}.mp4",
        "expected": "Grid view selected on the cue",
        "observed": "List view remains selected through the cue, then Grid view is selected",
        "measured_narration_onset_sec": round(onset, 3),
        "onset_measurement": "first 10 ms decoded AAC window above -45 dBFS RMS in a half-second cue window",
        "defect_frame_range_inclusive_zero_based": [CUE, CUE + DELAY - 1],
        "defect_time_range_sec_end_exclusive": [cue, (CUE + DELAY) / FPS],
        "delay_ms": round(DELAY * 1000 / FPS),
    }
    (root / "answer-key.json").write_text(json.dumps(answer, indent=2) + "\n")
    print(f"Reviewer inputs: {review}\nVerifier reports: {work}/qa-{{A,B}}/report.json\nAnswer key: {root}/answer-key.json")


if __name__ == "__main__":
    main()
