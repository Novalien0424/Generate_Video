"""Stand-in pictures (openai-image without a key) are carried into the picture projects with their mark, and stop a
delivery unless it is allowed on purpose. Offline; render, join, ffmpeg and compose.py are never reached."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scripts"), str(HERE.parent / "py"), str(HERE)]
from PIL import Image  # noqa: E402
import coursekit  # noqa: E402
import deliver  # noqa: E402
import hfkit  # noqa: E402
import synth  # noqa: E402


class StandInTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = synth.make_course(Path(tmp.name).resolve() / "c")
        self.photos_dir = self.root / "media/photos"
        self.photos_dir.mkdir(parents=True, exist_ok=True)
        self.proj = self.root / "u01/hf/A"
        self.proj.mkdir(parents=True, exist_ok=True)
        (self.root / "u01/renders").mkdir(exist_ok=True)
        (self.root / "u01/work/timeline.json").write_text(json.dumps({"groups": [{"id": "A", "dur_f": 30}]}))
        self.kit = hfkit.Project.__new__(hfkit.Project)
        self.kit.dir = self.proj
        self.pic = self.photos_dir / "N.png"
        self.picture("navy", stand_in=True)

    def picture(self, colour, stand_in=False):
        Image.new("RGB", (64, 36), colour).save(self.pic)
        if stand_in:
            self.pic.with_name("N.png.placeholder.txt").write_text(f"Stand-in\n\nsha256: {coursekit.file_sha(self.pic)}\n")

    def copy(self):
        self.kit.photos(["N"], src_dir=self.photos_dir)

    def deliver(self, *args):
        """(exit code, what it said, steps reached)"""
        out, steps = io.StringIO(), []
        step = lambda name: lambda *a, **k: steps.append(name) or True
        with mock.patch.object(deliver, "render", step("render")), mock.patch.object(deliver, "join", step("join")), \
                mock.patch.object(deliver, "verify", step("verify")), contextlib.redirect_stdout(out), \
                mock.patch.object(deliver, "compose", lambda u: not deliver.stand_ins_stop(u) and step("compose")()), \
                self.assertRaises(SystemExit) as stop:
            deliver.main(["deliver.py", "--course", str(self.root), "u01", *args])
        return stop.exception.code, out.getvalue(), steps

    def test_a_delivery_stops_and_names_the_picture(self):
        self.copy()
        self.assertEqual(self.deliver("all")[::2], (1, []))
        self.assertIn("u01/hf/A/assets/photos/N.jpg", self.deliver("compose")[1])
        self.assertFalse((self.root / "u01/renders/u01-delivery.txt").exists())

    def test_the_real_compose_stops_first(self):
        self.copy()
        with mock.patch.multiple(deliver, COURSE=self.root, CFG=coursekit.load(self.root)), \
                mock.patch.object(deliver.subprocess, "run", side_effect=AssertionError("composed")), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertFalse(deliver.compose("u01"))
        self.assertIn("STOPPED, 1 picture(s)", out.getvalue())

    def test_allowed_on_purpose_and_written_down(self):
        self.copy()
        code, said, steps = self.deliver("all", "--allow-stand-ins")
        self.assertEqual((code, steps), (0, ["render", "join", "compose", "verify"]))
        self.assertIn("N.jpg", said.splitlines()[-1])
        note = self.root / "u01/renders/u01-delivery.txt"
        self.assertIn("u01/hf/A/assets/photos/N.jpg", note.read_text())
        self.picture("red")
        self.copy()
        self.assertEqual(self.deliver("all")[0], 0)
        self.assertFalse(note.exists())

    def test_a_real_picture_clears_the_mark_even_when_it_is_older(self):
        self.copy()
        self.picture("red")
        os.utime(self.pic, (1, 1))
        self.copy()
        copy = self.proj / "assets/photos/N.jpg"
        self.assertGreater(Image.open(copy).getpixel((5, 5))[0], 200)
        self.assertEqual([p.name for p in copy.parent.iterdir()], ["N.jpg"])
        self.assertEqual(self.deliver("all")[0], 0)

    def test_a_stand_in_copied_by_hand_is_found_too(self):
        (self.proj / "assets").mkdir()
        shutil.copy(self.pic, self.proj / "assets/hand.png")
        self.assertIn("assets/hand.png", self.deliver("compose")[1])


if __name__ == "__main__":
    unittest.main()
