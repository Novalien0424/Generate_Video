"""Synthetic filing tests for research-browser screenshots and recordings."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[2] / "vortex-portal/scripts/capture.py"
SPEC = importlib.util.spec_from_file_location("capture_filing", SCRIPT)
capture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(capture)


class CaptureFilingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.modern = self.root / "modern"
        self.legacy = self.root / "legacy"
        self.modern.mkdir()
        self.legacy.mkdir()
        self.caps = self.project / "shared/vortex/captures"
        self.index = self.caps.parent / "captures.jsonl"
        self.url = "https://example.invalid/test"
        self.note = "Synthetic capture 測試"

    def command(self, filename, *flags):
        return [str(SCRIPT), "--project", str(self.project), "--file", str(filename),
                "--url", self.url, "--note", self.note, *flags]

    def run_default(self, filename, *flags):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (patch.object(capture, "OUT", self.legacy), patch.object(capture, "BROWSER_ROOT", self.modern),
              patch.object(sys, "argv", self.command(filename, *flags)), redirect_stdout(stdout), redirect_stderr(stderr)):
            code = capture.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def run_cli(self, filename, *flags):
        result = subprocess.run([sys.executable, *self.command(filename, *flags)], text=True,
                                capture_output=True, timeout=10)
        return result.returncode, result.stdout, result.stderr

    def rows(self):
        return [json.loads(line) for line in self.index.read_text().splitlines()]

    def test_reserved_recording_is_not_evidence(self):
        pending = self.modern / "pending.webm"
        pending.touch()
        code, stdout, stderr = self.run_cli(pending)
        self.assertEqual((code, stdout), (1, ""))
        self.assertIn("empty capture", stderr)
        self.assertFalse(self.index.exists())
        self.assertFalse(self.caps.exists())

    def test_filing_rejects_redirected_storage(self):
        source = self.modern / "shot.png"
        source.write_bytes(b"sample pixels")
        self.caps.parent.mkdir(parents=True)
        for path, target in ((self.caps, self.legacy), (self.index, self.legacy / "outside.jsonl")):
            with self.subTest(path=path.name):
                path.symlink_to(target)
                self.assertEqual(self.run_cli(source)[0], 1)
                self.assertFalse(list(self.legacy.iterdir()))
                path.unlink()

    def test_broken_or_duplicate_index_fails_before_copy(self):
        source = self.modern / "shot.png"
        source.write_bytes(b"pixels")
        self.assertEqual(self.run_cli(source)[0], 0)
        original = self.index.read_text()
        for bad in (original * 2, original + '{"id":null}\n'):
            self.index.write_text(bad)
            self.assertEqual(self.run_cli(source)[0], 1)
            self.assertEqual(self.index.read_text(), bad)
            self.assertEqual(len(list(self.caps.iterdir())), 1)

    def test_legacy_cli_out_dir_and_verified_duplicate(self):
        source = self.legacy / "sample.png"
        source.write_bytes(b"synthetic screenshot")
        code, stdout, stderr = self.run_cli("./sample.png", "--out-dir", str(self.legacy))
        self.assertEqual(code, 0, stderr)
        row, = self.rows()
        self.assertRegex(row["id"], r"^V[0-9]{8}-01$")
        self.assertEqual(set(row), {"id", "captured", "url", "file", "bytes", "sha256", "note"})
        self.assertEqual(row["url"], self.url)
        self.assertEqual(row["note"], self.note)
        self.assertEqual(row["bytes"], len(source.read_bytes()))
        self.assertEqual(row["sha256"], hashlib.sha256(source.read_bytes()).hexdigest())
        filed = self.project / row["file"]
        self.assertEqual(filed.read_bytes(), source.read_bytes())
        self.assertEqual(stdout.strip(), f"{row['id']}  {filed}")
        before = self.index.read_bytes()
        code, stdout, stderr = self.run_cli(source, "--out-dir", str(self.modern))
        self.assertEqual(code, 0, stderr)
        self.assertEqual(stdout.strip(), f"already filed as {row['id']}: {row['file']}")
        self.assertEqual(self.index.read_bytes(), before)
        self.assertEqual(list(self.caps.iterdir()), [filed])

    def test_default_roots_and_explicit_root(self):
        (self.modern / "modern.webm").write_bytes(b"modern recording")
        (self.legacy / "old.png").write_bytes(b"legacy screenshot")
        self.assertEqual(self.run_default("./modern.webm")[0], 0)
        self.assertEqual(self.run_default("old.png")[0], 0)
        before = self.index.read_bytes()
        code, _, stderr = self.run_default("old.png", "--out-dir", str(self.modern))
        self.assertEqual(code, 1)
        self.assertIn("not found", stderr)
        self.assertEqual(self.index.read_bytes(), before)
        self.assertEqual([Path(row["file"]).name.split("-", 2)[-1] for row in self.rows()],
                         ["modern.webm", "old.png"])

    def test_ambiguous_default_name_requires_explicit_path(self):
        for folder in (self.modern, self.legacy):
            (folder / "same.webm").write_bytes(b"same bytes")
        code, _, stderr = self.run_default("same.webm")
        self.assertEqual(code, 1)
        self.assertIn("ambiguous filename", stderr)
        self.assertIn("absolute --file path", stderr)
        self.assertFalse(self.index.exists())
        self.assertEqual(self.run_default("same.webm", "--out-dir", str(self.modern))[0], 0)
        self.assertEqual(self.run_default(self.legacy / "same.webm")[0], 0)
        self.assertEqual(len(self.rows()), 1)

    def test_multichunk_recording_is_hashed_without_read_bytes(self):
        source = self.modern / "large.webm"
        data = b"0123456789abcdef" * (200 * 1024)
        source.write_bytes(data)
        expected = (len(data), hashlib.sha256(data).hexdigest())
        with patch.object(Path, "read_bytes", side_effect=AssertionError("must stream media hashes")):
            code, _, stderr = self.run_default(source.name)
            self.assertEqual(code, 0, stderr)
            self.assertEqual(self.run_default(source.name)[0], 0)
        row, = self.rows()
        self.assertEqual((row["bytes"], row["sha256"]), expected)
        self.assertEqual(capture.fingerprint(self.project / row["file"]), expected)

    def test_duplicate_missing_or_tampered_file_fails(self):
        source = self.legacy / "recording.webm"
        source.write_bytes(b"original data")
        self.assertEqual(self.run_default(source.name)[0], 0)
        row, = self.rows()
        filed = self.project / row["file"]
        before = self.index.read_bytes()
        filed.unlink()
        code, _, stderr = self.run_default(source.name)
        self.assertEqual(code, 1)
        self.assertIn("indexed duplicate", stderr)
        self.assertIn("missing", stderr)
        self.assertFalse(filed.exists())
        for replacement in (b"tampered data", b"larger tampered data"):
            filed.write_bytes(replacement)
            code, _, stderr = self.run_default(source.name)
            self.assertEqual(code, 1)
            self.assertIn("does not match", stderr)
            self.assertEqual(filed.read_bytes(), replacement)
            self.assertEqual(self.index.read_bytes(), before)
            self.assertEqual(len(list(self.caps.iterdir())), 1)

    def test_id_gaps_and_orphan_files_never_reuse_full_ids(self):
        self.caps.mkdir(parents=True)
        day = capture.datetime.datetime.now().astimezone().strftime("%Y%m%d")
        rows = []
        for count in (2, 100, 105):
            cid = f"V{day}-{count:02d}"
            filed = self.caps / f"{cid}-existing.webm"
            filed.write_bytes(cid.encode())
            size, sha256 = capture.fingerprint(filed)
            rows.append({"id": cid, "file": str(filed.relative_to(self.project)), "bytes": size, "sha256": sha256})
        # A hand-edited index may have lost the final newline.
        self.index.write_text("\n".join(json.dumps(row) for row in rows))
        (self.modern / "new.webm").write_bytes(b"new clip")
        code, stdout, stderr = self.run_default("new.webm")
        self.assertEqual(code, 0, stderr)
        self.assertTrue(stdout.startswith(f"V{day}-106  "))
        self.assertEqual(self.rows()[-1]["id"], f"V{day}-106")
        orphan = self.caps / f"V{day}-108-interrupted.webm"
        orphan.write_bytes(b"orphaned bytes")
        (self.modern / "next.webm").write_bytes(b"next clip")
        code, stdout, stderr = self.run_default("next.webm")
        self.assertEqual(code, 0, stderr)
        self.assertTrue(stdout.startswith(f"V{day}-109  "))
        self.assertEqual(self.rows()[-1]["id"], f"V{day}-109")
        self.assertEqual(len({row["id"] for row in self.rows()}), 5)
        self.assertEqual(orphan.read_bytes(), b"orphaned bytes")

    def test_failed_copy_is_removed_and_not_indexed(self):
        source = self.modern / "copy.webm"
        source.write_bytes(b"expected recording")
        with patch.object(capture.shutil, "copyfileobj", side_effect=lambda src, dest, **kw: dest.write(b"incorrect")):
            code, _, stderr = self.run_default(source.name)
        self.assertEqual(code, 1)
        self.assertIn("copy did not match its source", stderr)
        self.assertFalse(self.index.exists())
        self.assertEqual(list(self.caps.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
