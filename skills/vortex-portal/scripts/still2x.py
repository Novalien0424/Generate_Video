#!/usr/bin/env python3
"""Turn the text file saved by the research browser into a 2x PNG still.

The browser reports device scale 1, so `browser_take_screenshot` gives one image pixel per CSS
pixel. A still that the film zooms into is taken through Chrome itself at twice that:

1. `browser_run_code_unsafe` with the code this script prints for `--snippet`
2. `browser_evaluate` with function `() => window.__still2x` and `filename: "<name>.b64"`
3. this script on the saved file (it lands in the research browser's folder; see the skill's LOCAL.md)

The text file is removed once the PNG is written and its size is as expected.
"""
from __future__ import annotations

import argparse
import base64
import json
import struct
import sys
from pathlib import Path

SNIPPET = """async (page) => {
  const cdp = await page.context().newCDPSession(page);
  const shot = await cdp.send('Page.captureScreenshot', { format: 'png',
    clip: { x: 0, y: 0, width: %(w)d, height: %(h)d, scale: 2 } });
  await cdp.detach();
  await page.evaluate(d => { window.__still2x = d; }, shot.data);
  const head = Buffer.from(shot.data.slice(0, 44), 'base64');
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
}"""


def png_size(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def decode(text: str) -> bytes:
    text = text.strip()
    if text.startswith('"'):
        text = json.loads(text)
    return base64.b64decode(text, validate=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snippet", action="store_true", help="print the browser code and exit")
    ap.add_argument("--viewport", default="1440x900", help="CSS size of the page, WxH (default 1440x900)")
    ap.add_argument("--b64", type=Path, help="text file saved by browser_evaluate")
    ap.add_argument("--out", type=Path, help="PNG to write")
    ap.add_argument("--keep", action="store_true", help="keep the text file")
    args = ap.parse_args()

    try:
        w, h = (int(v) for v in args.viewport.lower().split("x"))
    except ValueError:
        ap.error("--viewport must look like 1440x900")
    if args.snippet:
        print(SNIPPET % {"w": w, "h": h})
        return 0
    if not args.b64 or not args.out:
        ap.error("--b64 and --out are required unless --snippet is given")
    if args.out.exists():
        print(f"still2x: {args.out} exists; choose another name", file=sys.stderr)
        return 1

    try:
        data = decode(args.b64.read_text())
        got = png_size(data)
    except (OSError, ValueError) as exc:
        print(f"still2x: cannot read {args.b64} as a saved still ({exc}); nothing written", file=sys.stderr)
        return 1
    if got != (w * 2, h * 2):
        print(f"still2x: image is {got[0]}x{got[1]}, expected {w * 2}x{h * 2}; nothing written", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(data)
    if not args.keep:
        try:
            args.b64.unlink()
        except OSError as exc:
            print(f"still2x: wrote the PNG but could not remove {args.b64} ({exc}); delete it by hand",
                  file=sys.stderr)
    print(f"{args.out} {got[0]}x{got[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
