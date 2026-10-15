"""Local FFmpeg integration tests; synthetic signals, no providers or production assets."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf

SCRIPT = Path(__file__).resolve().parents[1] / "compose.py"
spec = importlib.util.spec_from_file_location("compose", SCRIPT)
compose = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compose)


class ComposeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="video-compose-test-")
        cls.root = Path(cls.temp.name).resolve()
        cls.rate = 48000
        t = np.arange(4 * cls.rate) / cls.rate
        env = np.zeros_like(t)
        for start, end in [(0.1, 0.4), (0.7, 1.1), (1.4, 1.65), (2.1, 2.45), (3.0, 3.7)]:
            env[(t >= start) & (t < end)] = 0.15
        sf.write(cls.root / "master.wav", env * np.sin(2 * np.pi * 440 * t), cls.rate)
        s = np.arange(int(1.2 * cls.rate)) / cls.rate
        sf.write(cls.root / "sfx.wav", 0.1 * ((s >= 0.6) & (s < 0.9)) * np.sin(2 * np.pi * 997 * s), cls.rate)
        sf.write(cls.root / "sfx-long.wav", 0.07 * np.sin(2 * np.pi * 1601 * np.arange(6 * cls.rate) / cls.rate), cls.rate)
        sf.write(cls.root / "bed.wav", 0.03 * np.sin(2 * np.pi * 220 * t[:cls.rate]), cls.rate)
        cls.run_cmd(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                     "testsrc2=size=320x180:rate=30:duration=4", "-i", str(cls.root / "master.wav"),
                     "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                     str(cls.root / "raw.mp4")])

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @staticmethod
    def run_cmd(command):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode:
            raise AssertionError(result.stderr + result.stdout)
        return result

    def render(self, name, *extra, voice=False, normalize=False):
        output = self.root / f"{name}.mp4"
        command = [sys.executable, str(SCRIPT), "--video", str(self.root / "raw.mp4"),
                   "--voice" if voice else "--audio", str(self.root / "master.wav"),
                   "--out", str(output), "--preset", "ultrafast"]
        if not normalize:
            command.append("--no-normalize")
        self.run_cmd(command + list(extra))
        self.run_cmd(["ffmpeg", "-v", "error", "-xerror", "-i", str(output), "-f", "null", "-"])
        return output, json.loads(output.with_suffix(".compose.json").read_text())

    def signal(self, path):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0",
                              "-ac", "1", "-ar", str(self.rate), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, dtype=np.float32)

    def amplitude(self, signal, frequency, start, end):
        chunk = signal[round(start * self.rate):round(end * self.rate)]
        t = np.arange(len(chunk)) / self.rate
        return 2 * abs(np.mean(chunk * np.exp(-2j * np.pi * frequency * t)))

    def test_default_does_not_double_engine_audio(self):
        out, report = self.render("baseline", "--offset", "0")
        signal = self.signal(out)
        self.assertAlmostEqual(self.amplitude(signal, 440, 0.2, 0.35), 0.15, delta=0.01)
        self.assertLess(self.amplitude(signal, 997, 0.62, 0.68), 0.002)
        self.assertEqual(report["sfx"], [])
        self.assertEqual(Path(report["audio_of_record"]), self.root / "master.wav")

    def test_reencoded_picture_is_tagged_bt709(self):
        vertical = self.root / "vertical.mp4"
        _, report = self.render("tagged", "--offset", "0", "--vertical", str(vertical))
        self.assertIn("video stream-copied (no re-encode)", report["actions"])  # main output untouched
        tags = self.run_cmd(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                             "stream=color_primaries,color_transfer,color_space", "-of", "csv=p=0",
                             str(vertical)]).stdout.strip()
        self.assertEqual(tags, "bt709,bt709,bt709")

    def test_multiple_stems_gain_padding_trimming_and_auto_sync(self):
        out, report = self.render("effects", "--sfx", str(self.root / "sfx.wav"),
                                  "--sfx", str(self.root / "sfx-long.wav"), "--sfx-db", "-6")
        signal = self.signal(out)
        self.assertAlmostEqual(self.amplitude(signal, 997, 0.62, 0.68), 0.05, delta=0.005)
        self.assertLess(self.amplitude(signal, 997, 1.82, 1.88), 0.002)  # not looped
        self.assertAlmostEqual(self.amplitude(signal, 1601, 3.8, 3.9), 0.035, delta=0.005)
        self.assertAlmostEqual(compose.probe(out)["duration"], 4, delta=0.06)
        self.assertEqual(report["applied_offset_sec"], 0)
        self.assertTrue(report["offset_detection"]["confident"])
        self.assertEqual(len(report["sfx"]), 2)
        self.assertEqual(Path(report["audio_of_record"]), out.with_suffix(".mix.wav"))

    def test_offsets_shift_effects_with_master(self):
        for lag in (0.2, -0.2):
            with self.subTest(lag=lag):
                out, report = self.render(f"offset{lag}", "--sfx", str(self.root / "sfx.wav"), "--offset", str(lag))
                signal = self.signal(out)
                self.assertGreater(self.amplitude(signal, 997, 0.62 + lag, 0.68 + lag), 0.09)
                self.assertLess(self.amplitude(signal, 997, 0.42 + lag, 0.48 + lag), 0.002)
                self.assertAlmostEqual(compose.probe(out)["duration"], 4 + lag, delta=0.06)
                self.assertEqual(report["applied_offset_sec"], lag)

    def test_voice_bed_effects_normalization_and_verifier(self):
        out, report = self.render("voice", "--music", str(self.root / "bed.wav"),
                                  "--sfx", str(self.root / "sfx.wav"), "--offset", "0", voice=True, normalize=True)
        mix = self.signal(Path(report["audio_of_record"]))
        self.assertGreater(self.amplitude(mix, 997, 0.62, 0.68), 0.09)
        self.assertGreater(self.amplitude(mix, 220, 1.8, 1.9), 0.00005)
        self.assertLessEqual(compose.measure_tp(out), -0.95)
        self.run_cmd([sys.executable, str(SCRIPT.with_name("verify.py")), "--final", str(out)])
        self.assertTrue((self.root / "qa/contact_sheet.jpg").is_file())

    def test_short_audio_offset_detection(self):
        short = self.root / "short.wav"
        for samples in (48, 480, 24000):
            with self.subTest(samples=samples):
                sf.write(short, np.zeros(samples), self.rate)
                self.assertFalse(compose.detect_offset(short, short)["confident"])

    def test_rejects_input_overwrite(self):
        master = self.root / "master.wav"
        before = master.read_bytes()
        result = subprocess.run([sys.executable, str(SCRIPT), "--video", str(self.root / "raw.mp4"),
                                 "--audio", str(master), "--out", str(master)], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(master.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
