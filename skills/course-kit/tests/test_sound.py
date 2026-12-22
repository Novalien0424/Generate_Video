"""Tests for sound.py on a synthetic 30 s unit: stem length, determinism, out / re-entry, resolve,
step pitches, flap thinning, variant rotation, unknown kinds and missing groups, events files named by
the timeline's groups, and re-timing events files after insert scenes (sfx-basis.json).

    python -m unittest discover -s skills/course-kit/tests -p test_sound.py
"""
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sound as S  # noqa: E402

UNIT = "chT"
FPS = 30
TOTAL_F = 900                      # 30 s
SR = S.SR
CUES = {"X-b01": 2.0, "X-b02": 9.0, "X-b03": 13.35, "X-b04": 18.0, "X-b05": 22.0, "X-b06": 26.1}
BED_MAP = {"start": "out", "changes": [
    {"cue": "X-b01", "state": "normal"},
    {"cue": "X-b02", "state": "out"},       # out span 9.0 -> 13.35 (4.35 s)
    {"cue": "X-b03", "state": "sparse"},    # re-entry: downbeat exactly here
    {"cue": "X-b04", "state": "drive"},
    {"cue": "X-b05", "state": "normal"},
    {"cue": "X-b06", "state": "resolve"},
]}
EVENTS_A = (
    [{"t": 3.0 + i * 2 / FPS, "kind": "flap", "scene": "S1"} for i in range(6)]       # 2 frames apart
    + [{"t": t, "kind": "step", "scene": "S1", "note": f"{c} lands"} for t, c in ((5.0, "①"), (6.5, "②"), (8.0, "③"))]
    + [{"t": 9.0, "kind": "step", "scene": "S1", "note": "小單 sets off"}]               # unpitched
    + [{"t": 10.0, "kind": "step", "scene": "S2", "note": "第1步"}, {"t": 12.0, "kind": "boing", "scene": "S2"}]
    + [{"t": 4.0 + i, "kind": k, "scene": "S1"} for i, k in enumerate(
        ("chime", "tap", "tick", "stamp", "pop", "whoosh", "confirm", "delay", "strike", "slide", "write"))]
    + [{"t": 31.0, "kind": "pop", "scene": "S3"}]                                     # past the end
)


def write_unit(root):
    work = root / UNIT / "work"
    work.mkdir(parents=True)
    (work / "timeline.json").write_text(json.dumps({"fps": FPS, "total_f": TOTAL_F, "scenes": []}))
    (work / "cues.json").write_text(json.dumps([{"id": k, "t": v} for k, v in CUES.items()]))
    (work / "bed-map.json").write_text(json.dumps(BED_MAP))
    (work / "sfx-events-A.json").write_text(json.dumps(EVENTS_A))


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.roots = []
        for name in ("run1", "run2"):
            root = Path(cls.tmp.name) / name
            write_unit(root)
            S.build(UNIT, root=root, quiet=True)
            cls.roots.append(root)
        cls.work = cls.roots[0] / UNIT / "work"
        cls.bed, _ = sf.read(str(cls.work / "bed.wav"), always_2d=True)
        cls.report = json.loads((cls.work / "sound-report.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def window_db(self, a, b):
        x = self.bed[int(round(a * SR)):int(round(b * SR))]
        r = float(np.sqrt(np.mean(x ** 2)))
        return 20 * math.log10(r) if r > 0 else -math.inf

    def test_stems_have_the_exact_film_length(self):
        for name in ("bed.wav", "sfx.wav"):
            info = sf.info(str(self.work / name))
            self.assertEqual(info.frames, TOTAL_F * SR // FPS, name)
            self.assertEqual((info.samplerate, info.channels, info.subtype), (SR, 2, "PCM_24"), name)

    def test_two_runs_are_byte_identical(self):
        for name in ("bed.wav", "sfx.wav", "sound-report.json"):
            a, b = (r / UNIT / "work" / name for r in self.roots)
            self.assertEqual(a.read_bytes(), b.read_bytes(), name)

    def test_bed_is_silent_in_the_middle_of_an_out_span(self):
        a, b = CUES["X-b02"], CUES["X-b03"]
        self.assertGreater(b - a, 2.0)
        mid = (a + b) / 2
        self.assertLess(self.window_db(mid - 0.5, mid + 0.5), -60)
        self.assertLess(self.window_db(0.0, CUES["X-b01"]), -60)          # start state out

    def test_reentry_after_out_has_energy_within_100_ms(self):
        for cue in ("X-b01", "X-b03"):
            t = CUES[cue]
            self.assertLess(self.window_db(t - 0.3, t - 0.001), -60, cue)  # nothing before the cue
            self.assertGreater(self.window_db(t, t + 0.1), -40, cue)

    def test_out_fades_from_the_cue(self):
        t = CUES["X-b02"]
        self.assertGreater(self.window_db(t - 0.2, t), -45)
        self.assertLess(self.window_db(t + S.FADE_OUT + 0.01, t + 1.0), -60)

    def test_resolve_chord_lands_on_a_beat_of_the_grid(self):
        run = self.report["bed"]["runs"][-1]
        chord = run["resolve_chord_at"]
        beats = (chord - run["downbeat_grid_from"]) / S.BEAT
        self.assertGreaterEqual(chord, CUES["X-b06"])
        self.assertLess(chord - CUES["X-b06"], S.BEAT + 1e-3)
        self.assertAlmostEqual(beats, round(beats), places=2)
        self.assertGreater(self.window_db(chord, chord + 0.3), -40)
        self.assertLess(self.window_db(TOTAL_F / FPS - 0.05, TOTAL_F / FPS), -50)  # faded out at the end

    def test_bed_peak_level(self):
        self.assertAlmostEqual(self.report["bed"]["peak_dbfs"], S.BED_PEAK_DB, delta=0.2)

    def test_unknown_kinds_and_missing_groups_are_reported(self):
        sfx = self.report["sfx"]
        self.assertEqual(sfx["unknown_kinds"], {"boing": 1})
        self.assertEqual(sfx["counts"]["boing"], 1)
        self.assertEqual(self.report["missing_groups"], ["B", "C"])
        self.assertEqual([e["t"] for e in sfx["out_of_range"]], [31.0])
        self.assertTrue(sfx["built"])
        self.assertLessEqual(sfx["peak_dbfs"], -8.0)


def steps(events, total=120.0):
    return S.plan_sfx(events, total)[1]["steps"]


def marker(t, scene, n=1):
    """A numbered step marker (pitched)."""
    return {"t": t, "kind": "step", "scene": scene, "note": f"step {n} lands"}


class StepTest(unittest.TestCase):
    def test_only_numbered_steps_are_pitched(self):
        pitched = ["① lands (note 1)", "⑨ lands", "replay: step 3 fires", "Step 2", "fast note 4", "第三步",
                   "第 3 步", "lens at ⑥ (quiet step)", "Lens past 後端"]
        unpitched = ["小單 sets off along the route", "slip 2 of 14 pours in (rising rush of paper)",
                     "the lens reaches the next stretch", "小單 takes two more steps toward the next stop",
                     "a slip goes into the 後端", "⑩ lands", "stepped 3 times", ""]
        events = [{"t": 1.0 + i, "kind": "step", "scene": "S1", "note": n} for i, n in enumerate(pitched + unpitched)]
        events.append({"t": 30.0, "kind": "step", "scene": "S1"})                 # no note at all
        placed, info = S.plan_sfx(events, 60.0)
        kinds = [p["kind"] for p in placed]
        self.assertEqual(kinds, ["step"] * len(pitched) + ["footstep"] * (len(unpitched) + 1))
        self.assertEqual(info["step_classes"], {"pitched": 9, "of_which_lens": 2, "unpitched_footstep": 9})
        self.assertEqual([s["note"] for s in info["steps"]], pitched)
        self.assertEqual(info["counts"], {"step": 18})                            # counted as written

    def test_unpitched_steps_are_soft_footsteps_that_rotate_and_thin(self):
        rush = [{"t": 4.5 + 0.1 * i, "kind": "step", "scene": "S1", "note": f"slip {i + 1} of 13 pours in"}
                for i in range(13)]
        rush.append({"t": 9.0, "kind": "step", "scene": "S1", "note": "小單 hops"})
        placed, info = S.plan_sfx(rush + [{"t": 12.0, "kind": "pop"}], 20.0)
        feet = [p for p in placed if p["kind"] == "footstep"]
        self.assertEqual(len(feet), 14)
        self.assertEqual(info["steps"], [])                                      # nothing pitched
        self.assertTrue(all("midi" not in p for p in feet))
        variants = [p["v"] for p in feet]
        self.assertTrue(all(a != b for a, b in zip(variants, variants[1:])), variants)
        self.assertEqual([p["thin_db"] for p in feet[:5]], [0.0, 3.0, 6.0, 9.0, 9.0])
        self.assertEqual(feet[-1]["thin_db"], 0.0)                               # recovers after the gap
        self.assertEqual(info["thinned"], {"footstep": 12})
        self.assertLess(S.KIND_DB["footstep"], S.KIND_DB["pop"])                 # quieter than a pop
        self.assertLessEqual(feet[0]["gain_db"], S.KIND_DB["pop"] - 1.0)
        for v in range(3):                                                       # short and low
            x = S.sfx_variant("footstep", v)
            self.assertLessEqual(len(x) / SR, 0.1)
            spec = np.abs(np.fft.rfft(x)) ** 2
            freqs = np.fft.rfftfreq(len(x), 1 / SR)
            self.assertLess(float(np.sum(freqs * spec) / np.sum(spec)), 600.0)

    def test_step_pitches_rise_within_a_scene_and_restart_on_a_new_scene(self):
        got = steps([marker(t, "S1") for t in (5.0, 7.0, 9.5, 11.0)] + [marker(t, "S2") for t in (13.0, 15.0)])
        s1 = [s["midi"] for s in got if s["scene"] == "S1"]
        s2 = [s["midi"] for s in got if s["scene"] == "S2"]
        self.assertEqual(s1[0], S.TONIC)
        self.assertTrue(all(b > a for a, b in zip(s1, s1[1:])), s1)
        self.assertEqual(s1, [S.scale_midi(d) for d in range(4)])        # one scale degree each
        self.assertEqual(s2, [S.TONIC, S.scale_midi(1)])

    def test_steps_restart_after_a_long_gap(self):
        got = steps([marker(t, "S1") for t in (5.0, 7.0, 7.0 + S.STEP_RESET + 0.5)])
        self.assertEqual([s["degree"] for s in got], [0, 1, 0])

    def test_fast_replay_is_shorter_and_still_rises(self):
        slow = [marker(t, "S8", i + 1) for i, t in enumerate((10.0, 14.0, 18.0, 22.0, 26.0, 30.0))]
        fast = [marker(34.0 + 0.5 * i, "S8", i + 1) for i in range(6)]
        got = steps(slow + fast)
        self.assertEqual([s["fast"] for s in got], [False] * 6 + [True] * 6)
        self.assertEqual([s["degree"] for s in got], list(range(6)) * 2)
        replay = [s["midi"] for s in got[6:]]
        self.assertTrue(all(b > a for a, b in zip(replay, replay[1:])), replay)
        long_note = S.step_tone(S.TONIC, 0, False)
        short_note = S.step_tone(S.TONIC, 0, True)
        self.assertLess(len(short_note), len(long_note))

    def test_fast_replay_is_not_thinned(self):
        fast = [marker(2.0 + 0.1 * i, "S8", i + 1) for i in range(6)]                   # 100 ms apart
        placed, info = S.plan_sfx(fast, 10.0)
        self.assertTrue(all(p["fast"] for p in placed))
        self.assertEqual([p["thin_db"] for p in placed], [0.0] * 6)
        self.assertNotIn("step", info["thinned"])

    def test_lens_steps_walk_down_from_the_sixth_degree_and_are_quieter(self):
        events = ([marker(1.0, "S9", 1)]
                  + [{"t": 3.0 + 0.6 * i, "kind": "step", "scene": "S9", "note": note}
                     for i, note in enumerate(("lens at ⑥ (quiet step)", "lens at ⑤", "Lens past 後端"))]
                  + [marker(6.0, "S9", 2)])
        placed, info = S.plan_sfx(events, 20.0)
        lens = [p for p in placed if p["lens"]]
        plain = [p for p in placed if not p["lens"]]
        self.assertEqual([p["degree"] for p in lens], [5, 4, 3])
        self.assertEqual([p["midi"] for p in lens], [S.scale_midi(d) for d in (5, 4, 3)])
        self.assertTrue(all(b < a for a, b in zip([p["midi"] for p in lens], [p["midi"] for p in lens][1:])))
        self.assertEqual([p["degree"] for p in plain], [0, 1])        # the rising run is not interrupted
        for p in lens:                                                 # 6 dB under a step, +-1 dB jitter
            self.assertLessEqual(p["gain_db"], S.KIND_DB["step"] - S.LENS_DB + 1.0)
            self.assertGreaterEqual(p["gain_db"], S.KIND_DB["step"] - S.LENS_DB - 1.0)
        self.assertEqual([s["lens"] for s in info["steps"]], [False, True, True, True, False])


class SfxPlanTest(unittest.TestCase):
    def test_flap_cascade_is_thinned_and_variants_rotate(self):
        events = [{"t": 1.0 + i * 2 / FPS, "kind": "flap", "scene": "S1"} for i in range(8)]
        placed, info = S.plan_sfx(events + [{"t": 5.0, "kind": "flap", "scene": "S1"}], 10.0)
        self.assertEqual(info["thinned"], {"flap": 7})
        first, rest, lone = placed[0], placed[1:8], placed[8]
        self.assertEqual(first["thin_db"], 0.0)
        self.assertEqual(lone["thin_db"], 0.0)
        # 67 ms apart: the 80 ms rule gives 4 dB on the first follower (stricter than 3), then 6, then 9
        self.assertAlmostEqual(rest[0]["thin_db"], 4.0, places=1)
        self.assertEqual([p["thin_db"] for p in rest[1:]], [6.0] + [9.0] * 5)
        variants = [p["v"] for p in placed]
        self.assertTrue(all(a != b for a, b in zip(variants, variants[1:])), variants)

    def test_same_kind_runs_step_down_and_recover_after_a_gap(self):
        pops = [{"t": 1.0 + 0.1 * i, "kind": "pop"} for i in range(6)] + [{"t": 3.0, "kind": "pop"}]
        writes = [{"t": 5.0 + 0.2 * i, "kind": "write"} for i in range(3)]       # 200 ms: < 250 ms
        whooshes = [{"t": 8.0 + 0.2 * i, "kind": "whoosh"} for i in range(2)]    # 200 ms: >= 150 ms
        placed, info = S.plan_sfx(pops + writes + whooshes, 10.0)
        by = {k: [p for p in placed if p["kind"] == k] for k in ("pop", "write", "whoosh")}
        self.assertEqual([p["thin_db"] for p in by["pop"]], [0.0, 3.0, 6.0, 9.0, 9.0, 9.0, 0.0])
        self.assertEqual([p["thin_db"] for p in by["write"]], [0.0, 3.0, 6.0])
        self.assertEqual([p["thin_db"] for p in by["whoosh"]], [0.0, 0.0])
        self.assertEqual(info["thinned"], {"pop": 5, "write": 2})

    def test_a_run_of_pops_climbs_in_pitch(self):
        pops = [{"t": 1.0 + 0.1 * i, "kind": "pop"} for i in range(5)] + [{"t": 3.0, "kind": "pop"}]
        placed, _ = S.plan_sfx(pops, 10.0)
        run = placed[:5]
        self.assertEqual([p["semis"] for p in run], [0.0, 1.0, 2.0, 3.0, 4.0])
        self.assertEqual(len({p["v"] for p in run}), 1)                 # the leader's sound, climbing
        self.assertEqual(placed[5]["semis"], 0.0)
        waves = [S.event_wave(p) for p in run]
        self.assertFalse(any(np.allclose(a, b) for a, b in zip(waves, waves[1:])))

    def test_busy_windows_are_reported(self):
        events = [{"t": 1.0 + 0.2 * i, "kind": "tap"} for i in range(10)] + [{"t": 9.0, "kind": "tap"}]
        _, info = S.plan_sfx(events, 12.0)
        self.assertEqual(len(info["busy_windows"]), 1)
        w = info["busy_windows"][0]
        self.assertEqual((w["start"], w["end"], w["max_in_window"]), (1.0, 2.8, 10))

    def test_unknown_kind_gets_a_click_and_is_listed(self):
        placed, info = S.plan_sfx([{"t": 1.0, "kind": "kazoo"}, {"t": 2.0, "kind": "pop"}], 10.0)
        self.assertEqual(info["unknown_kinds"], {"kazoo": 1})
        self.assertEqual(placed[0]["kind"], "click")
        self.assertEqual(placed[1]["kind"], "pop")

    def test_effects_over_speech_are_trimmed_and_pauses_are_not(self):
        placed, _ = S.plan_sfx([{"t": 5.5, "kind": "whoosh"}, {"t": 9.0, "kind": "whoosh"},
                                marker(6.0, "S1")], 12.0)
        voice = np.zeros(12 * SR, np.float32)
        voice[5 * SR:7 * SR] = 10 ** (-50 / 10)        # speech-band power of a quiet voice, 5-7 s
        info = S.trim_for_speech(placed, voice)
        whoosh, step, late = placed
        self.assertTrue(info["narration"])
        self.assertGreater(whoosh["trim_db"], 0.0)
        self.assertLessEqual(whoosh["trim_db"], S.SPEECH_MAX_TRIM_DB)
        self.assertEqual(late["trim_db"], 0.0)                 # pause: no trim
        self.assertEqual(step["trim_db"], 0.0)                 # pitched step notes keep their line
        self.assertEqual([e["t"] for e in info["events"]], [5.5])
        self.assertFalse(S.trim_for_speech(placed, None)["narration"])

    def test_a_panned_event_never_exceeds_its_level(self):
        placed, _ = S.plan_sfx([{"t": 1.0 + i, "kind": "stamp"} for i in range(6)], 10.0)
        for p in placed:
            x = S.event_wave(p)
            self.assertLessEqual(float(np.max(np.abs(x))), 10 ** (p["gain_db"] / 20) * (1 + 1e-9))
            self.assertLessEqual(p["gain_db"], S.KIND_DB["stamp"] + 1.0)

    def test_half_written_or_bad_event_files_do_not_stop_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "sfx-events-A.json").write_text(json.dumps([{"t": 1.0, "kind": "pop"}, {"kind": "pop"},
                                                                {"t": "soon", "kind": "tap"}]))
            (work / "sfx-events-B.json").write_text('[{"t": 2.0, "kind": "fl')          # mid-write
            events, found, missing, problems = S.load_events(work)
        self.assertEqual([e["t"] for e in events], [1.0])
        self.assertEqual(found, ["A"])
        self.assertEqual(missing, ["B", "C"])
        self.assertEqual([p["group"] for p in problems], ["A", "B"])

    def test_events_files_follow_the_timeline_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_unit(root)
            work = root / UNIT / "work"
            tl = json.loads((work / "timeline.json").read_text())
            tl["groups"] = [{"id": g} for g in ("A", "T1", "B")]
            (work / "timeline.json").write_text(json.dumps(tl))
            (work / "sfx-events-C.json").write_text(json.dumps([{"t": 1.0, "kind": "pop"}]))   # not a group any more
            rep = S.build(UNIT, root=root, quiet=True)
        self.assertEqual(rep["sfx"]["groups_found"], ["A"])
        self.assertEqual(rep["missing_groups"], ["T1", "B"])
        self.assertEqual(rep["sfx"]["ignored_event_files"], ["sfx-events-C.json"])
        self.assertEqual(rep["sfx"]["retime"]["groups"]["A"]["status"], "no basis")

    def test_every_known_kind_has_three_distinct_variants(self):
        for kind in S.KINDS:
            if kind == "step":
                continue
            vs = [S.sfx_variant(kind, v) for v in range(3)]
            for x in vs:
                self.assertAlmostEqual(float(np.max(np.abs(x))), 1.0, places=3, msg=kind)
            self.assertFalse(len(vs[0]) == len(vs[1]) and np.allclose(vs[0], vs[1]), kind)


class RetimeTest(unittest.TestCase):
    """Events files written before an insert are moved by their scene's shift; files written on the
    current timeline are not; a second run re-times from the same basis (no double shift)."""
    BEFORE = [{"id": "S1", "group": "A", "start_f": 0, "dur_f": 300}, {"id": "S2", "group": "B", "start_f": 300, "dur_f": 300},
              {"id": "S3", "group": "B", "start_f": 600, "dur_f": 300}]
    # after: S1T (93 f, group T1) between S1 and S2, S2T (60 f, group T2) inside B: B splits
    AFTER = [{"id": "S1", "group": "A", "start_f": 0, "dur_f": 300}, {"id": "S1T", "group": "T1", "start_f": 300, "dur_f": 93},
             {"id": "S2", "group": "B", "start_f": 393, "dur_f": 300}, {"id": "S2T", "group": "T2", "start_f": 693, "dur_f": 60},
             {"id": "S3", "group": "B", "start_f": 753, "dur_f": 300}]
    GROUPS = [{"id": "A", "segments": [{"film_start_f": 0, "src_start_f": 0, "dur_f": 300}]},
              {"id": "T1", "segments": [{"film_start_f": 300, "src_start_f": 0, "dur_f": 93}]},
              {"id": "B", "segments": [{"film_start_f": 393, "src_start_f": 0, "dur_f": 300},
                                       {"film_start_f": 753, "src_start_f": 300, "dur_f": 300}]},
              {"id": "T2", "segments": [{"film_start_f": 693, "src_start_f": 0, "dur_f": 60}]}]
    # the same, with S3 `lead_in: 1.0`: the S2|S3 boundary in B's render moves 30 frames earlier (render 270)
    AFTER_LEAD = [dict(s) for s in AFTER]
    AFTER_LEAD[2]["dur_f"], AFTER_LEAD[3]["start_f"] = 270, 663
    AFTER_LEAD[4].update(start_f=723, dur_f=330)
    GROUPS_LEAD = [dict(g) for g in GROUPS]
    GROUPS_LEAD[2] = {"id": "B", "segments": [{"film_start_f": 393, "src_start_f": 0, "dur_f": 270},
                                              {"film_start_f": 723, "src_start_f": 270, "dur_f": 330}]}
    GROUPS_LEAD[3] = {"id": "T2", "segments": [{"film_start_f": 663, "src_start_f": 0, "dur_f": 60}]}
    EV_A = [{"t": 2.0, "kind": "pop", "scene": "S1"}, {"t": 9.5, "kind": "tap", "scene": "S1"}]
    EV_B = [{"t": 10.5, "kind": "whoosh", "scene": "S2"}, {"t": 19.9, "kind": "tick", "scene": "S2"},
            {"t": 20.0, "kind": "stamp", "scene": "S3"}, {"t": 29.0, "kind": "chime", "scene": "S3"}]
    EV_T1 = [{"t": 10.4, "kind": "pop", "scene": "S1T"}]          # written on the new timeline: S1T starts at 10 s

    def unit(self, root, after=None, groups=None):
        work = root / UNIT / "work"
        work.mkdir(parents=True)
        timeline = {"fps": FPS, "total_f": 900, "scenes": self.BEFORE, "groups": [{"id": "A"}, {"id": "B"}]}
        (work / "timeline.json").write_text(json.dumps(timeline))
        (work / "cues.json").write_text(json.dumps([{"id": "X-b01", "t": 2.0}]))
        (work / "bed-map.json").write_text(json.dumps({"start": "out", "changes": [{"cue": "X-b01", "state": "sparse"}]}))
        (work / "sfx-events-A.json").write_text(json.dumps(self.EV_A))
        (work / "sfx-events-B.json").write_text(json.dumps(self.EV_B))
        basis, outside = S.make_basis(UNIT, root=root)
        self.assertEqual(outside, {})
        self.assertEqual(set(basis["files"]), {"A", "B"})
        with self.assertRaises(S.SoundError):                     # written once
            S.make_basis(UNIT, root=root)
        timeline.update(total_f=1053, scenes=after or self.AFTER, groups=groups or self.GROUPS)
        (work / "timeline.json").write_text(json.dumps(timeline))
        (work / "sfx-events-T1.json").write_text(json.dumps(self.EV_T1))
        return work

    def placed_times(self, work):
        tl = json.loads((work / "timeline.json").read_text())
        dig = {}
        events, *_ = S.load_events(work, S.timeline_groups(tl), dig)
        info = S.retime_events(events, dig, json.loads((work / S.BASIS).read_text()), tl)
        return {(e["group"], e["kind"]): e["t"] for e in events}, info

    def test_basis_files_move_by_their_scene_shift_and_new_files_do_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = self.unit(Path(tmp))
            got, info = self.placed_times(work)
        self.assertEqual(got[("A", "pop")], 2.0)
        self.assertEqual(got[("A", "tap")], 9.5)
        self.assertAlmostEqual(got[("B", "whoosh")], 10.5 + 93 / FPS, places=9)      # S2: + S1T
        self.assertAlmostEqual(got[("B", "tick")], 19.9 + 93 / FPS, places=9)
        self.assertAlmostEqual(got[("B", "stamp")], 20.0 + 153 / FPS, places=9)      # S3: + S1T + S2T
        self.assertAlmostEqual(got[("B", "chime")], 29.0 + 153 / FPS, places=9)
        self.assertEqual(got[("T1", "pop")], 10.4)                                   # new file: as written
        g = info["groups"]
        self.assertEqual({k: v["status"] for k, v in g.items()}, {"A": "basis", "T1": "new", "B": "basis"})
        self.assertEqual((g["A"]["shifted"], g["B"]["shifted"], g["T1"]["shifted"]), (0, 4, 0))
        self.assertEqual(g["B"]["scenes"]["S3"], {"events": 2, "delta_f": {"153": 2}})
        self.assertEqual(info["outside_own_scene"], {})

    def test_events_follow_their_render_frame_when_a_boundary_moves(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = self.unit(Path(tmp), self.AFTER_LEAD, self.GROUPS_LEAD)
            got, info = self.placed_times(work)
        # B render frames 0..269 → film 393.., 270..599 → film 723.. (the event's scene label does not decide)
        self.assertAlmostEqual(got[("B", "whoosh")], (393 + 15) / FPS, places=9)    # S2, render 15
        self.assertAlmostEqual(got[("B", "tick")], (723 + 27) / FPS, places=9)      # S2, render 297: after the cut
        self.assertAlmostEqual(got[("B", "stamp")], (723 + 30) / FPS, places=9)     # S3, render 300: same film time
        self.assertAlmostEqual(got[("B", "chime")], (723 + 300) / FPS, places=9)    # as without the moved boundary
        self.assertEqual(got[("A", "pop")], 2.0)
        self.assertEqual(info["groups"]["B"]["scenes"]["S2"]["delta_f"], {"93": 1, "153": 1})
        self.assertEqual(info["outside_own_scene"], {})

    def test_a_rewritten_file_is_current_and_a_second_run_is_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = self.unit(Path(tmp))
            reports = []
            for _ in range(2):
                S.build(UNIT, root=Path(tmp), quiet=True)
                reports.append({n: (work / n).read_bytes() for n in ("bed.wav", "sfx.wav", "sound-report.json")})
            self.assertEqual(reports[0], reports[1])
            rep = json.loads(reports[0]["sound-report.json"])
            self.assertEqual(rep["sfx"]["retime"]["groups"]["B"]["shifted"], 4)
            # group B rebuilt on the current timeline (as hfkit writes it): used as written, not shifted again
            rebuilt = [dict(e, t=round(e["t"] + (93 if e["scene"] == "S2" else 153) / FPS, 3)) for e in self.EV_B]
            (work / "sfx-events-B.json").write_text(json.dumps(rebuilt))
            got, info = self.placed_times(work)
            self.assertEqual(info["groups"]["B"]["status"], "rewritten")
            self.assertEqual(got[("B", "stamp")], round(20.0 + 153 / FPS, 3))
            self.assertEqual(info["outside_own_scene"], {})
            # a basis-era file read as current lands in the wrong scene: the report says so
            (work / "sfx-events-B.json").write_text(json.dumps(self.EV_B, indent=1))
            _, info = self.placed_times(work)
            self.assertEqual(info["groups"]["B"]["status"], "rewritten")
            self.assertGreater(info["outside_own_scene"]["B"]["count"], 0)


if __name__ == "__main__":
    unittest.main()
