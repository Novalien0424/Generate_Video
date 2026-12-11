"""narrate.py caption splitting: `python3 skills/opus-video-pipeline/scripts/tests/test_narrate.py`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import narrate  # noqa: E402


class SplitSentences(unittest.TestCase):
    def test_long_english_sentence_keeps_the_space_after_a_comma(self):
        text = ("The portal, also called the License Portal, is built for system integrators and distributors, "
                "and it moves licenses down the channel from the maker, through distributors, to you.")
        parts = narrate.split_sentences(text)
        self.assertGreater(len(parts), 1)                     # long enough to be split at commas
        joined = " ".join(parts)
        self.assertNotRegex(joined, r",[A-Za-z]")             # no "Portal,also"
        self.assertEqual(joined, text)

    def test_cjk_sentence_gains_no_spaces(self):
        text = "這個入口網站，也叫授權入口，是給系統整合商和經銷商用的，它把授權一路往下送，從原廠，經過經銷商，再到你手上，最後到客戶的裝置。"
        parts = narrate.split_sentences(text)
        self.assertEqual("".join(parts), text)
        self.assertNotIn(" ", "".join(parts))


if __name__ == "__main__":
    unittest.main()
