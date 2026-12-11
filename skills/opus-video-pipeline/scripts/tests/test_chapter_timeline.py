#!/usr/bin/env python3
"""chapter_timeline.py: the parts that need no video (layout, timestamps, marker file) and one drawn frame."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import chapter_timeline as ct

CH = [{"title": "Meet the portal", "start": 0.0}, {"title": "End User", "start": 86.2333},
      {"title": "Activate service", "start": 185.5333}, {"title": "License", "start": 256.9}]
DUR = 337.0


class Layout(unittest.TestCase):
    def test_segments_follow_time_and_leave_gaps(self):
        seg = ct.segments(CH, DUR, 1920, 48, 6)
        self.assertEqual(len(seg), 4)
        self.assertAlmostEqual(seg[0][0], 48)                       # no gap before the first
        self.assertAlmostEqual(seg[-1][1], 1920 - 48)               # nor after the last
        for (a0, a1), (b0, b1), c in zip(seg, seg[1:], CH[1:]):
            self.assertAlmostEqual(b0 - a1, 6)                      # the gap
            self.assertAlmostEqual((a1 + b0) / 2, 48 + c["start"] / DUR * 1824)   # centred on the boundary

    def test_stamp_never_lands_before_the_chapter(self):
        self.assertEqual(ct.stamp(0), "0:00")
        self.assertEqual(ct.stamp(86.2333), "1:27")                 # 1:26 would show the last frames of chapter 1
        self.assertEqual(ct.stamp(337.0), "5:37")
        self.assertEqual(ct.stamp(337.04), "5:37")
        self.assertEqual(ct.stamp(3725.5), "1:02:06")

    def test_youtube_list_and_its_rules(self):
        lines, problems = ct.youtube_list(CH, DUR)
        self.assertEqual(lines[0], "0:00 Meet the portal")
        self.assertEqual(lines[2], "3:06 Activate service")
        self.assertEqual(problems, [])
        _, problems = ct.youtube_list(CH[:2], 90.0)
        self.assertEqual(len(problems), 2)                          # fewer than 3, and one under 10 s

    def test_marker_file(self):
        m = ct.ffmeta(CH, DUR, "A film; part=1")
        self.assertTrue(m.startswith(";FFMETADATA1\n"))
        self.assertEqual(m.count("[CHAPTER]"), 4)
        self.assertIn("START=86233\nEND=185533\ntitle=End User", m)
        self.assertIn("END=337000", m)


class Frame(unittest.TestCase):
    def setUp(self):
        try:
            import numpy, PIL  # noqa: F401
        except ImportError:
            self.skipTest("numpy / Pillow not installed")
        if not Path(ct.STYLE["font"]).expanduser().exists():
            self.skipTest("label font not installed")

    def px(self, bar, f):
        import numpy as np
        return np.frombuffer(bar.frame(f), np.uint8).reshape(bar.H, 1920, 4)

    def test_the_line_fills_and_names_show_only_as_a_chapter_begins(self):
        import numpy as np
        bar = ct.Bar(CH, dict(ct.STYLE), 1920, 1080, 30, round(DUR * 30))
        self.assertEqual((bar.H, bar.y, bar.th), (78, 1002, 4))
        third = round(CH[2]["start"] * 30)
        self.assertEqual(bar.names(0), 1.0)                          # the film opens with the names up
        self.assertEqual(bar.names(third + 40), 1.0)
        self.assertEqual(bar.names(third + 300), 0.0)                # 10 s into the chapter: the line alone
        self.assertTrue(0 < bar.names(third + 3) < 1)                # fading in, not popping
        early, begun, later = self.px(bar, 30), self.px(bar, third + 40), self.px(bar, third + 300)
        row = bar.ty + bar.th // 2
        fill = np.array([0x19, 0xc2, 0xff])
        is_fill = lambda a: (np.abs(a[row, :, :3].astype(int) - fill).sum(-1) < 12)
        self.assertLess(is_fill(early).sum(), 30)
        self.assertGreater(is_fill(later).sum(), 1000)
        self.assertEqual(early[0, 0, 3], 0)                          # clear at the top of the band
        self.assertEqual(early[-1, 0, 3], 255)                       # solid under the names
        self.assertLess(later[-1, 0, 3], 140)                        # only a soft shade behind the bare line
        self.assertEqual(later[bar.ty - 20, 100, 3], 0)              # and nothing where the names were
        lab = slice(bar.ty - 40, bar.ty - 6)
        bright = lambda a, s: ((a[lab, int(s[0]):int(s[1]), :3].min(-1) > 215) & (a[lab, int(s[0]):int(s[1]), 3] > 200)).sum()
        self.assertGreater(bright(early, bar.seg[0]), bright(early, bar.seg[2]))    # chapter 1 lit at the start
        self.assertGreater(bright(begun, bar.seg[2]), bright(begun, bar.seg[0]))    # chapter 3 lit as it begins

    def test_names_always_or_never(self):
        always = ct.Bar(CH, {**ct.STYLE, "labels": "always"}, 1920, 1080, 30, round(DUR * 30))
        never = ct.Bar(CH, {**ct.STYLE, "labels": "none"}, 1920, 1080, 30, round(DUR * 30))
        self.assertEqual((always.names(5000), never.names(0)), (1.0, 0.0))
        self.assertEqual(len(never.frame(0)), never.H * 1920 * 4)
        with self.assertRaises(SystemExit):
            ct.Bar(CH, {**ct.STYLE, "labels": "sometimes"}, 1920, 1080, 30, 100)

    def test_a_title_that_cannot_fit_is_refused(self):
        ch = [dict(c) for c in CH]
        ch[3]["title"] = "A very long chapter title that cannot fit its segment"
        with self.assertRaises(SystemExit):
            ct.Bar(ch, dict(ct.STYLE), 1920, 1080, 30, round(DUR * 30))


if __name__ == "__main__":
    unittest.main()
