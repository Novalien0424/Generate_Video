"""Before/after review video: two runs of the same shots side by side, cut to the edit, each shot with its own song.

  python3 restyle/h3/tools/ab_video.py --out review.mp4 N04:acc8_end1:acc8_1344 N05:acc8_end1:acc8_1024 [--slow 2]
Sources are the exported Drive clips (clips/YSE_H3_<shot>_<tag>__*.mp4), so it works after cleanup.
Labels come from the clip names (resolution). --slow 2 = half speed, no song.
"""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

H3 = Path(__file__).resolve().parent.parent
PROJ = H3.parent.parent
CLIPS = (Path.home() / "Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video"
         / "Y_sin_embargo_MV_動畫音樂影片/H3_local_restyle_tests/clips")
FONT = Path.home() / "Library/Fonts/Inter-SemiBold.otf"
W, H, BAR = 960, 540, 56
# drawtext needs ffmpeg-full; non-login shells find the plain Homebrew ffmpeg first
FF = next((f for f in ("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg",) if Path(f).exists()), "ffmpeg")


def clip(sid, tag):
    c = sorted(CLIPS.glob(f"YSE_H3_{sid}_{tag}__*.mp4"))
    if not c:
        raise SystemExit(f"no exported clip for {sid}_{tag}")
    return c[0]


def label(path, side):
    size = re.search(r"_(\d+x\d+)_\d+f\.mp4$", path.name).group(1)
    return f"{side}  {size}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="+", help="SHOT:tagBefore:tagAfter")
    ap.add_argument("--out", required=True)
    ap.add_argument("--slow", type=float, default=1.0)
    args = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="ab_"))
    parts, trims = [], []
    for spec in args.specs:
        sid, ta, tb = spec.split(":")
        w = json.loads((H3 / "refsets" / f"{sid}.json").read_text())["window"]
        g0 = json.loads((PROJ / f"renders/meta/{sid}.json").read_text())["g0"]
        a, b = clip(sid, ta), clip(sid, tb)
        sel = f"select='between(n\\,{w['pre']}\\,{w['pre'] + w['n'] - 1})',setpts=N/24/TB"
        txt = (f"drawtext=fontfile={FONT}:fontsize=30:fontcolor=white:x=16:y=13:text='{{}}'")
        fc = (f"[0:v]{sel},scale={W}:{H}:flags=lanczos,pad={W}:{H + BAR}:0:{BAR}:black,"
              f"{txt.format(sid + '   ' + label(a, 'BEFORE'))}[l];"
              f"[1:v]{sel},scale={W}:{H}:flags=lanczos,pad={W}:{H + BAR}:0:{BAR}:black,"
              f"{txt.format(sid + '   ' + label(b, 'AFTER'))}[r];"
              f"[l][r]hstack=inputs=2,setpts={args.slow}*PTS[v]")
        out = tmp / f"{sid}.mp4"
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(a), "-i", str(b), "-filter_complex", fc,
                        "-map", "[v]", "-r", "24", "-frames:v", str(int(w["n"] * args.slow)), "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "17", str(out)], check=True)
        parts.append(out)
        trims.append((g0 / 24, w["n"] / 24))
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    if args.slow == 1.0:
        af = "".join(f"[1:a]atrim=start={t0:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS[a{i}];"
                     for i, (t0, d) in enumerate(trims))
        af += "".join(f"[a{i}]" for i in range(len(trims))) + f"concat=n={len(trims)}:v=0:a=1[a]"
        cmd = ["-i", str(PROJ / "work/master.wav"), "-filter_complex", af, "-map", "0:v", "-map", "[a]",
               "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd = ["-map", "0:v"]
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *cmd,
                    "-c:v", "copy", args.out], check=True)
    shutil.rmtree(tmp)   # cleanup rule
    print(args.out)


if __name__ == "__main__":
    main()
