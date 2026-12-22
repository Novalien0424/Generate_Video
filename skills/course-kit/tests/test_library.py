"""Library checks that run without a browser: the picture library's JavaScript loaded in Node against a recording
stub (tests/terminal_colours.js). Skipped when node is not on PATH."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
HARNESS = KIT / "tests/terminal_colours.js"


def terminal_report(*flags):
    r = subprocess.run(["node", str(HARNESS), str(KIT / "lib/desk-extra.js"), *flags], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


@unittest.skipUnless(shutil.which("node"), "node not on PATH")
class TerminalLitRuns(unittest.TestCase):
    def test_no_follow_letters_match_the_band_on_every_frame(self):
        # light, two relights, unlight and clear: each letter is ink exactly while the amber band covers its middle
        # (until 2026-12-22 every letter switched on f - 2: paper on amber, or ink on the ink glass, for 1-2 frames)
        j = terminal_report()
        self.assertEqual(j["wrong"], [], j["wrong"][:6])

    def test_band_tweens_keep_their_frames(self):
        # a light grows over f - 4 .. f; an unlight shrinks over f - 3 .. f (a relight unlights on f - 4)
        expect = [[36, 40, 1], [63, 66, 0], [66, 70, 1], [93, 96, 0], [96, 100, 1], [127, 130, 0], [156, 160, 1], [187, 190, 0]]
        for flags in ((), ("--follow",)):
            got = [[round(a), b, s] for a, b, s in terminal_report(*flags)["tweens"]]
            self.assertEqual(got, expect, flags)


if __name__ == "__main__":
    unittest.main()
