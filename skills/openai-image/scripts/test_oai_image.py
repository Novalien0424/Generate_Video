"""Offline tests of the stand-in pictures oai_image.py writes when there is no key. Nothing is ever sent.

    python -m unittest discover -s skills/openai-image/scripts
"""
import contextlib
import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oai_image as oai  # noqa: E402


class NoKeyTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)

    def cli(self, *args, key=""):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["oai_image.py", *map(str, args)]), mock.patch.object(oai, "find_key", lambda: key), \
                mock.patch.object(oai, "LEDGER", self.dir / "ledger.jsonl"), contextlib.redirect_stdout(out):
            oai.main()
        return out.getvalue()

    def test_a_picture_of_the_asked_size_with_a_note(self):
        pic = self.dir / "a.png"
        said = self.cli("gen", "--prompt", "a quiet harbour", "--size", "320x176", "--out", pic)
        self.assertIn("STAND-IN", said)
        self.assertEqual(struct.unpack(">II", pic.read_bytes()[16:24]), (320, 176))
        self.assertIn("a quiet harbour", oai.note_of(pic).read_text())
        self.assertFalse((self.dir / "ledger.jsonl").exists())

    def test_never_over_a_real_picture(self):
        pic = self.dir / "a.png"
        pic.write_bytes(b"real")
        self.assertIn("kept", self.cli("gen", "--prompt", "x", "--out", pic))
        self.assertEqual(pic.read_bytes(), b"real")

    def test_a_picture_put_in_the_place_of_a_stand_in_is_kept(self):
        spec = self.dir / "spec.json"
        spec.write_text(json.dumps({"base_id": "b", "base_prompt": "room", "edit_prefix": "", "size": "64x64", "scenes": {"b": ""}}))
        single = ("gen", "--prompt", "x", "--size", "64x64", "--out", self.dir / "a.png")
        for cmd, pic in ((single, self.dir / "a.png"), (("batch", spec), self.dir / "out/b.png")):
            self.cli(*cmd)
            self.assertTrue(oai.is_stand_in(pic))
            self.assertIn("STAND-IN", self.cli(*cmd))                    # a stand-in may be made again
            pic.write_bytes(b"my own picture")
            for key in ("", "test"):
                with mock.patch.object(oai, "request", side_effect=AssertionError("a paid call")):
                    self.assertIn("kept", self.cli(*cmd, key=key))
                self.assertEqual(pic.read_bytes(), b"my own picture")

    def test_a_batch_replaces_its_stand_ins_once_there_is_a_key(self):
        spec = self.dir / "spec.json"
        spec.write_text(json.dumps({"base_id": "b", "base_prompt": "room", "edit_prefix": "same room,", "size": "64x64",
                                    "scenes": {"b": "", "s1": "at night"}}))
        self.assertEqual(self.cli("batch", spec).count("STAND-IN"), 2)
        real = {"data": [{"b64_json": "cmVhbA=="}], "usage": {}}
        with mock.patch.object(oai, "request", lambda *a, **k: real):
            self.cli("batch", spec, key="test")
        self.assertEqual([(self.dir / "out" / f"{n}.png").read_bytes() for n in ("b", "s1")], [b"real", b"real"])
        self.assertEqual(list((self.dir / "out").glob("*.placeholder.txt")), [])
        self.assertIn("exists, kept", self.cli("batch", spec))


if __name__ == "__main__":
    unittest.main()
