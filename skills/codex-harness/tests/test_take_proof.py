"""Synthetic CLI tests for the Vortex capture proof handoff."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "take_proof.py"
COLORS = ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (0, 255, 255), (255, 0, 255))
ID = "V20261218-100"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class TakeProofTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = self.root / "project"
        self.caps = self.project / "shared/vortex/captures"
        self.caps.mkdir(parents=True)
        self.index = self.caps.parent / "captures.jsonl"
        self.source = self.caps / f"{ID}-take.mkv"
        self.out = self.root / "proof"
        self.make_clip("-vf", "setpts=N*N", "-fps_mode", "vfr", "-output_ts_offset", "2")
        self.original = self.source.read_bytes()
        self.entry = self.record(self.source)
        self.write_index(self.entry)

    def make_clip(self, *options):
        frames = b"".join(bytes(rgb) * (32 * 24) for rgb in COLORS)
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "32x24", "-framerate", "10", "-i", "pipe:0", *options,
            "-c:v", "ffv1", str(self.source),
        ], input=frames, check=True, capture_output=True)

    def record(self, source, capture_id=ID):
        return {
            "id": capture_id, "file": str(source.relative_to(self.project)),
            "bytes": source.stat().st_size, "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "url": "https://private.invalid/signed-token", "note": "private research notes",
            "captured": "private-index-timestamp",
        }

    def write_index(self, *entries):
        self.index.write_text("\n".join(json.dumps(entry) for entry in entries) + "\n", encoding="utf-8")

    def proof(self, *marks, capture_id=ID):
        command = [sys.executable, str(SCRIPT), "--project", str(self.project), "--id", capture_id,
                   "--out", str(self.out)]
        for mark in marks:
            command.extend(("--mark", mark))
        return subprocess.run(command, text=True, capture_output=True)

    def assert_failure(self, result, phrase):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(phrase, result.stderr)
        self.assertFalse(self.out.exists())
        self.assertNotIn("private research notes", result.stderr)
        self.assertFalse(list(self.root.glob(".take-proof-*")))

    def test_exact_id_vfr_shifted_pts_and_sheet_pixels(self):
        decoy = dict(self.entry, id="V20261218-10", sha256="0" * 64)
        self.write_index(decoy, self.entry)
        before = self.index.read_bytes()
        result = self.proof("before=0", "action=0.399999", "pending=2/5", "settled=0.88", "playback=0.9")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(path.name for path in self.out.iterdir()), ["proof.json", "sheet.png"])
        report_text = (self.out / "proof.json").read_text()
        for private in (self.entry["url"], self.entry["note"], self.entry["captured"], str(self.project)):
            self.assertNotIn(private, report_text)
        report = json.loads(report_text)
        self.assertEqual(report["source"], {key: self.entry[key] for key in ("id", "file", "bytes", "sha256")})
        self.assertEqual(report["source_clock"]["origin_pts_s"], "2")
        self.assertEqual(report["source_clock"]["time_base"], "1/1000")
        self.assertEqual([mark["frame_index"] for mark in report["marks"]], [0, 1, 2, 2, 3])
        self.assertEqual([mark["frame_pts"] for mark in report["marks"]], [2000, 2100, 2400, 2400, 2900])
        self.assertEqual([mark["requested_s"] for mark in report["marks"]],
                         ["0", "399999/1000000", "2/5", "22/25", "9/10"])
        self.assertEqual([mark["frame_s"] for mark in report["marks"]], ["0", "1/10", "2/5", "2/5", "9/10"])
        sheet = self.out / "sheet.png"
        self.assertEqual(report["sheet"]["sha256"], hashlib.sha256(sheet.read_bytes()).hexdigest())
        with Image.open(sheet) as picture:
            for mark in report["marks"]:
                x0, y0, x1, y1 = mark["sheet_frame_box_px"]
                sample = picture.getpixel(((x0 + x1) // 2, (y0 + y1) // 2))
                self.assertEqual(sample, COLORS[mark["frame_index"]])
        self.assertEqual(self.source.read_bytes(), self.original)
        self.assertEqual(self.index.read_bytes(), before)

    def test_missing_partial_duplicate_and_malformed_index(self):
        self.assert_failure(self.proof("before=0", capture_id="V20261218-10"), "missing in the index")
        self.assert_failure(self.proof("before=0", capture_id="V20261218"), "full capture ID")
        self.write_index(self.entry, self.entry)
        self.assert_failure(self.proof("before=0"), "duplicated")
        self.index.write_text('{"note":"private research notes"')
        self.assert_failure(self.proof("before=0"), "invalid captures.jsonl record")
        self.index.unlink()
        self.assert_failure(self.proof("before=0"), "index is missing")

    def test_missing_hash_size_or_recording(self):
        self.write_index(dict(self.entry, sha256=None))
        self.assert_failure(self.proof("before=0"), "valid file, byte count or SHA-256")
        self.write_index(dict(self.entry, bytes=True))
        self.assert_failure(self.proof("before=0"), "valid file, byte count or SHA-256")
        self.write_index(self.entry)
        self.source.unlink()
        self.assert_failure(self.proof("before=0"), "indexed source is missing")

    def test_original_size_and_hash_are_enforced_before_decode(self):
        self.source.write_bytes(self.original + b"tampered")
        self.assert_failure(self.proof("before=0"), "source size differs")
        self.source.write_bytes(b"\x00" + self.original[1:])
        self.assert_failure(self.proof("before=0"), "SHA-256 differs")

    def test_rejects_escaped_and_symlinked_source(self):
        outside = self.project / "other.mkv"
        outside.write_bytes(self.original)
        self.write_index(self.record(outside))
        self.assert_failure(self.proof("before=0"), "indexed source must be in")
        self.write_index(dict(self.entry, file="shared/vortex/captures/../../../other.mkv"))
        self.assert_failure(self.proof("before=0"), "indexed source must be in")
        self.source.unlink()
        self.source.symlink_to(outside)
        self.write_index(self.entry)
        self.assert_failure(self.proof("before=0"), "resolves outside")

    def test_marks_validation_and_range(self):
        for marks, reason in (
            (("before=0", "before=0.1"), "duplicate mark labels"),
            (("before=0.1", "action=0"), "strictly increasing"),
            (("before=0.1", "action=0.1"), "strictly increasing"),
            (("bad=NaN",), "nonnegative seconds"),
            (("negative=-0.1",), "nonnegative seconds"),
            (("long after=0",), "short ASCII label"),
            (("after=2.6",), "at or after the video end"),
        ):
            with self.subTest(marks=marks):
                self.assert_failure(self.proof(*marks), reason)

    def test_out_before_video_when_audio_starts_earlier(self):
        self.make_clip("-f", "lavfi", "-i", "anullsrc=d=1", "-map", "0:v:0", "-map", "1:a:0",
                       "-vf", "setpts=PTS+2")
        self.write_index(self.record(self.source))
        self.assert_failure(self.proof("before=0.199999"), "precedes the first video frame")
        self.assertEqual(self.proof("first=0.2").returncode, 0)

    def test_refuses_existing_output_directory(self):
        self.out.mkdir()
        keep = self.out / "proof.json"
        keep.write_bytes(b"original proof")
        result = self.proof("before=0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("output directory already exists", result.stderr)
        self.assertEqual(keep.read_bytes(), b"original proof")
        self.assertFalse((self.out / "sheet.png").exists())

    def test_non_video_capture_fails_without_output(self):
        self.source.write_bytes(b"this isn't a recording")
        self.write_index(self.record(self.source))
        self.assert_failure(self.proof("before=0"), "decoded video timeline")


if __name__ == "__main__":
    unittest.main()
