"""Tests for shelve_units.py on fake units in a temp folder: what it lists, removes, converts and keeps, the way back
for the narration, and when it refuses. Offline, standard library only; the narration cases need ffmpeg.

    python -m unittest discover -s skills/course-kit/tests -p test_shelve_units.py
"""
import array
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "scripts/shelve_units.py"
GOES = ["work/bed.wav", "work/sfx.wav", "work/render-logs/A.log", "renders/{u}-final.mix.wav", "renders/raw.mp4",
        "renders/{u}-final.before-splice.mp4", "renders/groups/A.mp4", "renders/groups/parts/A-1.mp4",
        "renders/qa/contact_sheet.jpg", "hf/A/build.py", "hf/A/index.html", "hf/A/.hyperframes/history-id"]
STAYS = ["SCRIPT.md", "STORYBOARD.md", "FACTS.md", "{u}.zh.srt", "work/bed-map.json", "work/timeline.json",
         "work/cues.json", "work/captions.srt", "work/sfx-events-A.json", "work/voice/takes/{u}-S01.mp3",
         "renders/{u}-final.mp4", "renders/{u}-final.compose.json"]
WAV, FLAC = "work/narration.wav", "work/narration.flac"
needs_ffmpeg = unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg is not on PATH")


def write_wav(path, width=2, hz=220):
    """One second of a stereo tone, 48 kHz. At 24 bits the low byte is never silent, so a 16-bit copy differs."""
    top = 1 << (8 * width - 2)
    tone = [int(top * math.sin(2 * math.pi * hz * i / 48000)) | 1 for i in range(48000)]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(width)
        w.setframerate(48000)
        if width == 2:
            w.writeframes(array.array("h", [s for t in tone for s in (t, t)]).tobytes())
        else:
            w.writeframes(b"".join(t.to_bytes(width, "little", signed=True) * 2 for t in tone))


def frames(path):
    with wave.open(str(path)) as w:
        return w.getparams()[:3], w.readframes(w.getnframes())


def samples(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "md5", "-"],
                       capture_output=True, text=True, check=True)
    return r.stdout


class ShelveTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve() / "c"
        self.root.mkdir()
        (self.root / "course.json").write_text("{}")
        for u in ("u01", "u02"):
            for rel in GOES + STAYS:
                p = self.root / u / rel.format(u=u)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"x" * 1000)

    def tearDown(self):
        self.tmp.cleanup()

    def files(self, u=None):
        base = self.root / u if u else self.root
        return {str(p.relative_to(base)) for p in base.rglob("*") if p.is_file()}

    def stays(self, u, *more):
        return {s.format(u=u) for s in STAYS} | set(more)

    def shelve(self, *args, env=None):
        return subprocess.run([sys.executable, str(TOOL), str(self.root), *map(str, args)], capture_output=True, text=True,
                              env=env)

    def applied(self, *args):
        r = self.shelve(*args, "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def refused(self, *args, why, env=None):
        before = self.files()
        r = self.shelve(*args, "--apply", env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("REFUSED, nothing removed", r.stderr)
        self.assertIn(why, r.stderr)
        self.assertEqual(self.files(), before)

    def manifest(self, doc):
        p = self.root / "publish/course.json"
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(doc))
        return p

    def test_dry_run_lists_and_apply_removes_only_what_it_listed(self):
        before = self.files()
        r = self.shelve("u01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.files(), before)
        self.assertLess(r.stdout.index("This cannot be undone"), r.stdout.index("u01/hf/ (3 files)"))
        self.assertIn("dry run, --apply would free 12 KB", r.stdout)
        a = self.applied("u01")
        self.assertEqual(self.files("u01"), self.stays("u01"))
        self.assertFalse((self.root / "u01/hf").exists())
        self.assertEqual(r.stdout.splitlines()[:-1], a.stdout.splitlines()[:-1])       # the list was the truth
        self.assertIn("hf/A/build.py", self.files("u02"))                               # not named, not touched
        self.assertIn("freed 0 bytes", self.applied("u01").stdout)
        self.assertEqual(self.files("u01"), self.stays("u01"))

    @needs_ffmpeg
    def test_narration_round_trip(self):
        for width in (2, 3):
            with self.subTest(bits=8 * width):
                wav, flac = self.root / "u01" / WAV, self.root / "u01" / FLAC
                write_wav(wav, width)
                os.utime(wav, (1_700_000_000, 1_700_000_000))
                md5, original = samples(wav), frames(wav)
                self.assertIn("becomes narration.flac", self.shelve("u01").stdout)
                self.assertTrue(wav.exists())
                self.applied("u01")
                self.assertEqual(self.files("u01"), self.stays("u01", FLAC))
                self.assertEqual(samples(flac), md5)
                packed = flac.read_bytes()
                self.applied("u01")                                                     # twice is harmless
                self.assertEqual(flac.read_bytes(), packed)
                self.assertIn("would write", self.shelve("u01", "--restore-narration").stdout)
                self.assertFalse(wav.exists())
                self.applied("u01", "--restore-narration")
                self.assertEqual(self.files("u01"), self.stays("u01", FLAC, WAV))
                self.assertEqual((samples(wav), frames(wav)), (md5, original))
                self.assertEqual(int(wav.stat().st_mtime), 1_700_000_000)
                self.assertIn("left alone", self.applied("u01", "--restore-narration").stdout)

    @needs_ffmpeg
    def test_a_revised_narration_replaces_the_old_flac_and_is_never_overwritten(self):
        wav, flac = self.root / "u01" / WAV, self.root / "u01" / FLAC
        write_wav(wav)
        self.applied("u01")
        write_wav(wav, hz=330)
        new = samples(wav)
        self.applied("u01", "--restore-narration")
        self.assertEqual(samples(wav), new)
        self.applied("u01")
        self.assertEqual(samples(flac), new)

    @needs_ffmpeg
    def test_a_narration_that_cannot_be_converted_stays(self):
        wav = self.root / "u01" / WAV
        wav.write_bytes(b"not a wav" * 100)
        write_wav(self.root / "u02" / WAV)
        r = self.shelve("u01", "u02", "--apply")
        self.assertEqual(r.returncode, 1)
        self.assertIn("PROBLEM u01: ffmpeg", r.stderr)
        self.assertEqual(self.files("u01"), self.stays("u01", WAV))                     # no .part, no flac
        self.assertEqual(self.files("u02"), self.stays("u02", FLAC))                    # the others are still done

    @needs_ffmpeg
    def test_a_flac_that_differs_is_thrown_away(self):
        """An ffmpeg that changes the sound while it converts: the wav stays."""
        shim = Path(self.tmp.name) / "bin"
        shim.mkdir()
        real = shutil.which("ffmpeg")
        (shim / "ffmpeg").write_text(f"""#!{sys.executable}
import subprocess, sys
a = sys.argv[1:]
if "flac" in a:
    a[a.index("-c:a"):a.index("-c:a")] = ["-af", "volume=0.5"]
sys.exit(subprocess.run([{real!r}, *a]).returncode)
""")
        (shim / "ffmpeg").chmod(0o755)
        write_wav(self.root / "u01" / WAV)
        r = self.shelve("u01", "--apply", env={**os.environ, "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("does not decode to the samples", r.stderr)
        self.assertEqual(self.files("u01"), self.stays("u01", WAV))

    def test_without_ffmpeg_a_unit_with_a_wav_refuses(self):
        write_wav(self.root / "u02" / WAV)
        env = {**os.environ, "PATH": "/bin"}                                            # ps is there, ffmpeg is not
        if shutil.which("ffmpeg", path="/bin"):
            self.skipTest("ffmpeg is in /bin")
        self.refused("u01", "u02", why="ffmpeg not found", env=env)

    def test_restore_with_nothing_to_restore_is_a_problem(self):
        r = self.shelve("u01", "u09", "--restore-narration")
        self.assertEqual(r.returncode, 1)
        self.assertIn("u01: no work/narration.flac", r.stderr)
        self.assertIn("u09: no such unit", r.stderr)

    def test_a_unit_without_a_final_film_is_skipped(self):
        (self.root / "u02/renders/u02-final.mp4").unlink()
        before = self.files("u02")
        self.assertIn("u02: skipped, no renders/u02-final.mp4", self.applied("u02").stdout)
        self.assertNotIn("u02", self.applied("--all-finished").stdout)
        self.assertEqual(self.files("u01"), self.stays("u01"))
        (self.root / "u02/renders/u02-final.mp4").touch()                               # an empty file is no film
        self.assertIn("u02: skipped", self.applied("u02").stdout)
        self.assertEqual(self.files("u02"), before | {"renders/u02-final.mp4"})

    def test_another_spelling_of_the_unit_does_not_open_it(self):
        before = self.files("u01")
        self.assertIn("U01: skipped, no such unit", self.applied("U01").stdout)
        self.assertEqual(self.files("u01"), before)

    def test_a_path_the_manifest_names_refuses(self):
        for named in ("../u02/renders/raw.mp4", "u02/hf/A/index.html", str(self.root / "u02/work/render-logs")):
            with self.subTest(named=named):
                m = self.manifest({"films": [{"id": "u02", "files": {"video": named}}]})
                self.refused("u01", "u02", "--protect-manifest", m, why="protected manifest")   # u01 waits too
        # a protected path reached through a link that lies in the folder to remove
        (self.root / "u02/hf/link").symlink_to(self.root / "u01")
        m = self.manifest(["u02/hf/link/SCRIPT.md"])
        self.refused("u02", "--protect-manifest", m, why="u02/hf is, or holds")

    def test_a_manifest_of_kept_files_lets_the_rest_go(self):
        m = self.manifest({"note": "", "films": [{"id": "u01", "video": "../u01/renders/u01-final.mp4",
                                                  "srt": "u01/work/captions.srt", "page": "https://example.com/u01"}]})
        r = self.applied("u01", "--protect-manifest", m)
        self.assertIn("manifest paths missing afterwards: 0", r.stdout)
        self.assertEqual(self.files("u01"), self.stays("u01"))

    def test_a_manifest_that_cannot_be_read_refuses(self):
        self.refused("u01", "--protect-manifest", self.root / "none.json", why="cannot be read")

    def test_an_open_claim_refuses(self):
        (self.root / "work/finish-claims/u02").mkdir(parents=True)
        self.refused("u01", why="u02 is claimed")

    def test_a_running_delivery_of_this_course_refuses(self):
        stub = Path(self.tmp.name) / "deliver.py"
        stub.write_text("import time\nprint('up', flush=True)\ntime.sleep(60)\n")
        p = subprocess.Popen([sys.executable, str(stub), "--course", str(self.root), "u02", "all"], stdout=subprocess.PIPE)
        try:
            p.stdout.readline()
            self.refused("u01", why=f"process {p.pid} is running")
        finally:
            p.kill()
            p.communicate()

    def test_symlinks_and_paths_out_of_the_unit(self):
        away = Path(self.tmp.name) / "away"
        away.mkdir()
        (away / "keep.mp4").write_bytes(b"x")
        self.refused("u01", "../away", why="is not a unit name")
        inner = self.root / "u01/hf/A/shared"
        inner.symlink_to(away)                                                          # inside hf/: only the link goes
        self.applied("u01")
        self.assertTrue((away / "keep.mp4").exists())
        for rel in ("hf", "renders"):
            with self.subTest(link=rel):
                p = self.root / "u02" / rel
                p.rename(away / rel)
                p.symlink_to(away / rel)
                self.refused("u02", why=f"{rel} is a symlink")
                p.unlink()
                (away / rel).rename(p)

    def test_usage(self):
        self.assertEqual(self.shelve().returncode, 2)
        self.assertEqual(self.shelve("u01", "--all-finished").returncode, 2)


if __name__ == "__main__":
    unittest.main()
