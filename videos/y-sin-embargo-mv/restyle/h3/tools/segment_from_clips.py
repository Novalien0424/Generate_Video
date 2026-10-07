"""Cut-to-edit segment with the song from finished clips (any size, e.g. the 1080p upscales).

  python3 restyle/h3/tools/segment_from_clips.py --out seg.mp4 N04=clips/a.mp4 N05=clips/b.mp4 ...
Each clip holds the shot's full generated window; frames pre..pre+n-1 (refsets/<ID>.json) are the cut, and each
shot gets its own stretch of work/master.wav (renders/meta/<ID>.json g0), so the shots need not be contiguous.
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

H3 = Path(__file__).resolve().parent.parent
PROJ = H3.parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs", nargs="+", help="SHOT=clip.mp4, in edit order")
    ap.add_argument("--out", required=True)
    ap.add_argument("--crf", default="16")
    args = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="seg_"))
    parts, trims = [], []
    for pair in args.pairs:
        sid, clip = pair.split("=", 1)
        w = json.loads((H3 / "refsets" / f"{sid}.json").read_text())["window"]
        g0 = json.loads((PROJ / f"renders/meta/{sid}.json").read_text())["g0"]
        out = tmp / f"{sid}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-vf",
                        f"select='between(n\\,{w['pre']}\\,{w['pre'] + w['n'] - 1})',setpts=N/24/TB",
                        "-frames:v", str(w["n"]), "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf",
                        args.crf, str(out)], check=True)
        parts.append(out)
        trims.append((g0 / 24, w["n"] / 24))
    (tmp / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    af = "".join(f"[1:a]atrim=start={t0:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS[a{i}];"
                 for i, (t0, d) in enumerate(trims))
    af += "".join(f"[a{i}]" for i in range(len(trims))) + f"concat=n={len(trims)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-i", str(PROJ / "work/master.wav"), "-filter_complex", af, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", args.out], check=True)
    shutil.rmtree(tmp)   # cleanup rule
    print(args.out)


if __name__ == "__main__":
    main()
