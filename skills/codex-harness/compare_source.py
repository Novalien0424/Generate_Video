"""Compare a filmed detail in an export with the same detail in two source takes."""

import argparse
from io import BytesIO
from pathlib import Path
import subprocess

from PIL import Image, ImageChops, ImageStat


def read_region(video, index, box):
    if index < 0:
        raise ValueError("Frame index must be nonnegative")
    command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
               "-i", str(video.resolve()), "-map", "0:v:0", "-vf", f"select=eq(n\\,{index})",
               "-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "-"]
    raw = subprocess.check_output(command)
    if not raw:
        raise ValueError(f"Missing frame {index} in {video.name}")
    with Image.open(BytesIO(raw)) as frame:
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) < 1 or x+w > frame.width or y+h > frame.height:
            raise ValueError(f"Rectangle outside frame {index} in {video.name}")
        return frame.crop((x, y, x+w, y+h)).convert("RGB")


def difference(candidate, output):
    scaled = candidate.resize(output.size, Image.Resampling.LANCZOS)
    return sum(ImageStat.Stat(ImageChops.difference(scaled, output)).mean) / 3


def main():
    p = argparse.ArgumentParser(description=__doc__, epilog="Use an unchanged textured area. Boxes are x y width height; frame numbers are zero-based. The two sources must share coordinates and timing.")
    for name in ("capture", "alternate", "output"):
        p.add_argument(f"--{name}", type=Path, required=True)
    for name in ("source", "output"):
        p.add_argument(f"--{name}-frame", type=int, required=True)
        p.add_argument(f"--{name}-box", nargs=4, type=int, required=True)
    p.add_argument("--min-margin", type=float, default=0, help="Required advantage in 8-bit RGB mean absolute error, strictly greater than this value")
    a = p.parse_args()
    try:
        if not 0 <= a.min_margin < 255:
            raise ValueError("Margin must be in [0, 255)")
        patch = read_region(a.output, a.output_frame, a.output_box)
        scores = [difference(read_region(v, a.source_frame, a.source_box), patch)
                  for v in (a.capture, a.alternate)]
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        p.exit(2, f"{e}\n")
    margin = scores[1] - scores[0]
    print(f"Capture MAE {scores[0]:.3f} | alternate MAE {scores[1]:.3f} | advantage {margin:.3f}")
    return 0 if margin > a.min_margin else 1


if __name__ == "__main__":
    raise SystemExit(main())
