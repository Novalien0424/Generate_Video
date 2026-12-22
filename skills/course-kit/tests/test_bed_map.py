"""Tests for draft_bed_map.py: the title card brings the bed in, a guess goes sparse and the next scene back to
normal, resolve near the end, pads and unresolved rows map to their scene's last cue, every id comes from cues.json,
the template may be replaced and a map of the director's may not. Synthetic units; offline.

    python -m unittest discover -s skills/course-kit/tests -p test_bed_map.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "scripts"))
import draft_bed_map as D  # noqa: E402

PY = sys.executable
TOTAL = 60.0
# (id, t, kind): S01 opens, S02 is a guess with a guess card, S03 answers, S04 is a guess whose card row is a beat
# the timeline has not resolved, S05 closes.
CUES = [
    ("S01-b01", 0.5, "quote"), ("S01-b02", 3.0, "quote"), ("S01-b03", 6.0, "pad"),
    ("S02-b01", 7.0, "quote"), ("S02-b02", 10.0, "quote"), ("S02-b03", 13.0, "pad"),
    ("S03-b01", 15.0, "quote"), ("S03-b02", 20.0, "quote"), ("S03-b03", 24.0, "quote"),
    ("S04-b01", 26.0, "quote"), ("S04-b02", 30.0, "pad"),
    ("S05-b01", 33.0, "quote"), ("S05-b02", 40.0, "quote"), ("S05-b03", 50.0, "quote"), ("S05-b04", 55.0, "pad"),
]
TABLE = "| # | cue | element | does | arrives / leaves | camera |\n|---|---|---|---|---|---|\n"
STORYBOARD = """---
fps: 30
groups: A = S01–S05
---

# Sample - storyboard

## Scene S01 — Open
- group: A
- pad_after: 0.5

{T}| 1 | 「one」 | mat | the bare mat | — | — |
| 2 | 「two」 | title card | S.titleCard `Sample` | from oversize | — |
| 3 | (pad) | title card | holds | — | — |

## Scene S02 — Guess
- group: A
- pad_after: 3.0

{T}| 1 | 「one」 | tablet | lands | in | — |
| 2 | 「two」 | guess card | S.guessCard `Which one?` | from oversize | — |
| 3 | (pad) | ring | fills over the pad | — | — |

## Scene S03 — Answer
- group: A
- pad_after: 0.5

{T}| 1 | 「one」 | guess card | leaves; the chip stays | to the left | — |
| 2 | 「two」 | term card | `Term` | from oversize | — |
| 3 | 「three」 | slip | prints | prints | — |

## Scene S04 — Second guess
- group: A
- pad_after: 3.0

{T}| 1 | 「one」 | board | lands | in | — |
| 9 | 「late」 | guess card | S.guessCard `And this one?` | from oversize | — |

## Scene S05 — Close
- group: A
- pad_after: 1.2

{T}| 1 | 「one」 | board | lands | in | — |
| 2 | 「two」 | slip | prints | prints | — |
| 3 | 「three」 | slip | the rule to take away | — | — |
| 4 | (pad) | slip | settles | — | — |
""".replace("{T}", TABLE)
SCRIPT = """# Sample

## S01 | Open
NARRATION:
one two
VISUAL:
-

## S02 | Guess
GUESS: Which one?
NARRATION:
one two?
VISUAL:
-

## S03 | Answer
NARRATION:
one two three
VISUAL:
-

## S04 | Second guess
GUESS: And this one?
NARRATION:
one late?
VISUAL:
-

## S05 | Close
NARRATION:
one two three
VISUAL:
-
"""


def cues(rows=CUES):
    return [{"id": i, "scene": i.split("-")[0], "beat": int(i[-2:]), "kind": k, "t": t} for i, t, k in rows]


def run(*args):
    e = dict(os.environ)
    e.pop("COURSE_ROOT", None)
    return subprocess.run([PY, str(KIT / "scripts/draft_bed_map.py"), *args], env=e, capture_output=True, text=True)


class DraftTest(unittest.TestCase):
    def setUp(self):
        self.changes, self.notes = D.draft(D.storyboard_rows(STORYBOARD), D.guess_scenes(SCRIPT), cues(), TOTAL)
        self.by_cue = {c["cue"]: c["state"] for c in self.changes}

    def test_the_whole_draft(self):
        self.assertEqual([(c["cue"], c["state"]) for c in self.changes], [
            ("S01-b02", "normal"),     # the title card
            ("S02-b02", "sparse"),     # the guess card
            ("S03-b01", "normal"),     # the next scene's first cue
            ("S04-b02", "sparse"),     # the card row is beat 9, not in cues.json: the scene's last cue
            ("S05-b01", "normal"),
            ("S05-b03", "resolve"),    # 50 s: the last cue at least 7 s before the end of 60 s
        ])
        self.assertEqual(self.notes, [])
        self.assertTrue(all(c["why"] for c in self.changes))

    def test_every_cue_id_is_in_cues_json(self):
        ids = {c["id"] for c in cues()}
        self.assertTrue(all(c["cue"] in ids for c in self.changes))

    def test_guess_scenes_and_rows(self):
        self.assertEqual(D.guess_scenes(SCRIPT), ["S02", "S04"])
        rows = D.storyboard_rows(STORYBOARD)
        self.assertEqual(len(rows), 15)
        self.assertEqual(rows[1][:3], ("S01", 2, "title card"))

    def test_title_card_in_the_element_column_of_the_first_three_scenes_first(self):
        mention = STORYBOARD.replace("| the bare mat |", "| the bare mat, before the title card |")
        changes, _ = D.draft(D.storyboard_rows(mention), [], cues(), TOTAL)
        self.assertEqual(changes[0]["cue"], "S01-b02")           # not S01-b01, which only mentions it
        late_title = STORYBOARD.replace("| title card | S.titleCard", "| mat | S.titleCard") \
            .replace("| 3 | (pad) | title card |", "| 3 | (pad) | mat |") \
            .replace("| 2 | 「two」 | slip | prints |", "| 2 | 「two」 | title card | prints |")
        changes, _ = D.draft(D.storyboard_rows(late_title), [], cues(), TOTAL)
        self.assertEqual(changes[0]["cue"], "S05-b02")           # none in the first three scenes: any row
        self.assertEqual(changes[0]["state"], "normal")

    def test_no_title_card_is_noted(self):
        bare = STORYBOARD.replace("title card", "card")
        changes, notes = D.draft(D.storyboard_rows(bare), [], cues(), TOTAL)
        self.assertEqual([(c["cue"], c["state"]) for c in changes], [("S05-b03", "resolve")])
        self.assertTrue(any("no title card" in n for n in notes))

    def test_a_pad_beat_maps_to_its_scenes_last_cue(self):
        pad_title = STORYBOARD.replace("| 2 | 「two」 | title card | S.titleCard", "| 2 | 「two」 | mat | S.titleCard")
        changes, _ = D.draft(D.storyboard_rows(pad_title), [], cues(), TOTAL)
        self.assertEqual(changes[0]["cue"], "S01-b03")           # the (pad) row: S01's last cue

    def test_a_guess_without_a_card_row_goes_sparse_on_its_last_cue(self):
        no_card = STORYBOARD.replace("| 2 | 「two」 | guess card |", "| 2 | 「two」 | card |")
        changes, _ = D.draft(D.storyboard_rows(no_card), ["S02"], cues(), TOTAL)
        self.assertIn({"cue": "S02-b03", "state": "sparse"}, [{k: c[k] for k in ("cue", "state")} for c in changes])

    def test_no_resolve_too_close_to_the_last_change(self):
        changes, notes = D.draft(D.storyboard_rows(STORYBOARD), D.guess_scenes(SCRIPT), cues(), 39.0)
        self.assertNotIn("resolve", [c["state"] for c in changes])  # 32 s at most, but the last change is at 33 s
        self.assertTrue(any("no resolve" in n for n in notes))


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "c"
        (self.root / "u01/work").mkdir(parents=True)
        (self.root / "course.json").write_text('{"title": "t"}', encoding="utf-8")
        (self.root / "u01/STORYBOARD.md").write_text(STORYBOARD, encoding="utf-8")
        (self.root / "u01/SCRIPT.md").write_text(SCRIPT, encoding="utf-8")
        (self.root / "u01/work/cues.json").write_text(json.dumps(cues()), encoding="utf-8")
        (self.root / "u01/work/timeline.json").write_text(json.dumps({"total": TOTAL}), encoding="utf-8")
        self.map = self.root / "u01/work/bed-map.json"

    def tearDown(self):
        self.tmp.cleanup()

    def draft(self, *flags):
        return run("--course", str(self.root), "u01", *flags)

    def test_print_write_check_and_refuse(self):
        r = self.draft("--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("is missing", r.stdout)
        self.assertIn("draft_bed_map.py u01 --write", r.stdout)
        r = self.draft()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("S02-b02", r.stdout)
        self.assertIn("10.00 s", r.stdout)
        self.assertFalse(self.map.exists())                      # printing writes nothing
        self.assertEqual(self.draft("--write").returncode, 0)
        written = json.loads(self.map.read_text(encoding="utf-8"))
        self.assertEqual(written["start"], "out")
        self.assertEqual(written["changes"][-1]["state"], "resolve")
        self.assertEqual(self.draft("--check").returncode, 0)
        before = self.map.read_text(encoding="utf-8")
        r = self.draft("--write")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not overwritten", r.stderr)
        self.assertEqual(self.map.read_text(encoding="utf-8"), before)

    def test_the_untouched_template_is_replaced(self):
        self.map.write_text(D.TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
        r = self.draft("--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("still the template", r.stdout)
        r = self.draft("--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(self.map.read_text(encoding="utf-8"))["changes"][0]["cue"], "S01-b02")

    def test_missing_inputs_are_named(self):
        (self.root / "u01/work/cues.json").unlink()
        (self.root / "u01/work/timeline.json").unlink()
        r = self.draft()
        self.assertEqual(r.returncode, 1)
        self.assertIn("work/cues.json not found: run timeline.py u01 first", r.stderr)
        self.assertIn("work/timeline.json not found", r.stderr)
        self.assertFalse(self.map.exists())


if __name__ == "__main__":
    unittest.main()
