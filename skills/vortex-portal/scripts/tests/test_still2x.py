import base64
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "still2x.py"


def png(width: int, height: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    raw = b"".join(b"\x00" + b"\x00" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


class Still2xTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def save(self, width: int, height: int, quoted: bool = True) -> Path:
        text = base64.b64encode(png(width, height)).decode()
        path = self.tmp / "shot.b64"
        path.write_text(json.dumps(text) if quoted else text)
        return path

    def test_snippet_carries_the_viewport(self):
        out = run("--snippet", "--viewport", "1280x800").stdout
        self.assertIn("width: 1280, height: 800, scale: 2", out)

    def test_writes_png_and_removes_text(self):
        for quoted in (True, False):
            src, out = self.save(64, 40, quoted), self.tmp / f"out-{quoted}.png"
            res = run("--b64", str(src), "--out", str(out), "--viewport", "32x20")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            self.assertFalse(src.exists())

    def test_wrong_size_writes_nothing(self):
        src, out = self.save(32, 20), self.tmp / "out.png"
        res = run("--b64", str(src), "--out", str(out), "--viewport", "32x20")
        self.assertEqual(res.returncode, 1)
        self.assertFalse(out.exists())
        self.assertTrue(src.exists())

    def test_existing_output_is_kept(self):
        src, out = self.save(64, 40), self.tmp / "out.png"
        out.write_bytes(b"keep")
        self.assertEqual(run("--b64", str(src), "--out", str(out), "--viewport", "32x20").returncode, 1)
        self.assertEqual(out.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
