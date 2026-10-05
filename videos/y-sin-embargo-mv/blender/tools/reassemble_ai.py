"""Rebuild the music video from AI-restyled shot clips, frame-exact on the song.

For each shot Sxx, the first file that exists is used:
  ai_shots/Sxx/Sxx_restyled.mp4   (your FAL / Higgsfield output for that shot; any resolution / fps)
  ai_shots/Sxx/Sxx.mp4            (the original Blender render, as a fallback)
Each clip is conformed to 1920x1080, 24 fps and EXACTLY the shot's frame count (trimmed, or its last frame
held if the model returned a shorter clip), then all shots are cut together in order with a 1.25 s fade
from black at the start and a 1.5 s fade to black at the end, and the song is laid under it.

Usage:  python reassemble_ai.py --shots <deliverables>/ai_shots --song <song.wav|mp3> --out MV_restyled.mp4
Needs only ffmpeg.
"""
import argparse, csv, os, subprocess, tempfile

FPS = 24


def frames(start, end):
    return int(round(end * FPS)) - int(round(start * FPS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--song", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(a.shots, "SHOTS.csv"))))
    tmp = tempfile.mkdtemp(prefix="reassemble_")
    parts = []
    for r in rows:
        sid = r["id"]
        n = frames(float(r["start_s"]), float(r["end_s"]))
        d = os.path.join(a.shots, sid)
        src = next(p for p in (os.path.join(d, f"{sid}_restyled.mp4"), os.path.join(d, f"{sid}.mp4")) if os.path.exists(p))
        out = os.path.join(tmp, f"{sid}.mp4")
        vf = (f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration=10,trim=end_frame={n},setpts=PTS-STARTPTS")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-an", "-vf", vf, "-c:v", "libx264",
                        "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", out], check=True)
        parts.append(out)
        print(f"{sid}: {'RESTYLED' if src.endswith('_restyled.mp4') else 'original'} -> {n} frames")
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    total = sum(frames(float(r["start_s"]), float(r["end_s"])) for r in rows) / FPS
    vf = f"fade=t=in:st=0:d=1.25,fade=t=out:st={total - 1.5:.3f}:d=1.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", a.song,
                    "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", a.out],
                   check=True)
    print("DONE", a.out, f"{total:.2f} s")


if __name__ == "__main__":
    main()
