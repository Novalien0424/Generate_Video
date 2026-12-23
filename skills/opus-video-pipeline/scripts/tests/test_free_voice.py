"""Offline tests of free_voice.py: times for every character, the choice of voice, and takes that are never lost."""
import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import free_voice as fv  # noqa: E402

TEXT = "風是空氣在走。HyperFrames 有 25 個例子，對嗎？"


class FreeVoiceTest(unittest.TestCase):
    def good(self, text, times):
        self.assertEqual("".join(c for c, _, _ in times), text)
        for (_, a, b), (_, c, _) in zip(times, times[1:]):
            self.assertLessEqual(a, b)
            self.assertLessEqual(b, c + 1e-9)

    def test_times_from_words(self):
        words = [(0.1, 0.5, "風是"), (0.6, 1.2, "空氣"), (1.2, 1.6, "在走"), (2.0, 2.8, "HyperFrames"), (2.9, 3.0, "有"),
                 (3.1, 3.5, "二十五"), (3.5, 3.6, "個"), (3.6, 4.0, "例子"), (4.2, 4.6, "對嗎")]   # 25 is said in words
        t = fv.from_words(TEXT, words)
        self.good(TEXT, t)
        self.assertEqual(t[TEXT.index("H")][1], 2.0)
        self.assertGreater(t[TEXT.index("5")][2], t[TEXT.index("2")][1])
        self.good("只有一句", fv.from_words("只有一句", [(0.1, 0.9, "別的")]))

    def test_sentences_join_back(self):
        for text in (TEXT, "「好嗎？」他問。", "One is 3.5 m. Two? Yes!", "…。", "無標點"):
            parts = fv.sentences(text)
            self.assertEqual("".join(parts), text)
        self.assertEqual(len(fv.sentences("One is 3.5 m. Two? Yes!")), 3)

    def test_choice(self):
        up = {"say", "kokoro"}
        with mock.patch.object(fv, "available", lambda e, v, l: None if e in up else "off"), \
                mock.patch.object(fv, "say_voice", lambda l, w=None: w or "V"):
            self.assertEqual(fv.choose("zh-TW")[0], "say")
            self.assertEqual(fv.choose("en")[0], "kokoro")
            up.add("edge-tts")
            self.assertEqual(fv.choose("zh-TW"), ("edge-tts", "zh-TW-HsiaoChenNeural"))
            up.discard("edge-tts")
            with self.assertRaises(fv.VoiceError):      # a voice asked for by name is never replaced
                fv.choose("zh-TW", "edge-tts:zh-TW-YunJheNeural")
            with self.assertRaises(fv.VoiceError):
                fv.choose("en", "elevenlabs")

    def test_a_take_of_the_paid_service_is_left_alone(self):
        with tempfile.TemporaryDirectory() as td:
            batch, out = Path(td) / "batch.json", Path(td) / "takes"
            batch.write_text(json.dumps({"segments": [{"id": "a", "text": "[warm] 好。"}]}))
            out.mkdir()
            (out / "a.mp3").write_bytes(b"paid")
            (out / "a.json").write_text('{"request_id": "x"}')
            with self.assertRaises(fv.VoiceError):
                fv.cmd_takes(Namespace(batch=str(batch), out_dir=str(out), only=None, lang="zh-TW", voice=None))
            self.assertEqual((out / "a.mp3").read_bytes(), b"paid")

    def test_clean(self):
        self.assertEqual(fv.clean("[warm] 看。 [curious] 是什麼？ NASA 說 [slow] 好。"), "看。是什麼？ NASA 說好。")


if __name__ == "__main__":
    unittest.main()
