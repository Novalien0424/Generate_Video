"""Package every shot for the AI video-to-video restyle (FAL / Higgsfield), from the FINAL renders.

deliverables/ai_shots/Sxx/
    Sxx.mp4            the shot's cut range, 1920x1080, 24 fps, H.264 high quality, no audio
    Sxx_handles.mp4    the same plus 0.5 s handles before/after (for re-cutting after restyle)
    Sxx_first.png / Sxx_mid.png / Sxx_last.png   anchor stills (use as reference/first-frame images)
    prompt.txt         the restyle prompt for this shot (identical character descriptors across shots)
deliverables/ai_shots/SHOTS.csv   id, start, end, duration, location, characters, prompt
"""
import csv, json, os, subprocess, shutil

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
OUT = os.path.join(PROJ, "deliverables", "ai_shots")
SHOTS = json.load(open(os.path.join(PROJ, "story", "SHOTLIST.json")))["shots"]
NEG = ("Avoid: text, captions, watermarks, logos, extra fingers, warped hands, face drift between frames, "
       "flicker, changing hairstyle or costume, cartoon outlines.")


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for s in SHOTS:
        sid = s["id"]
        m = json.load(open(os.path.join(PROJ, "renders", "meta", f"{sid}.json")))
        src = os.path.join(PROJ, "renders", "shots", sid, "f_%04d.png")
        d = os.path.join(OUT, sid)
        os.makedirs(d, exist_ok=True)
        enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "24"]
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-start_number", str(m["cut_first"]), "-i", src,
             "-frames:v", str(m["n"]), *enc, os.path.join(d, f"{sid}.mp4")])
        have = sorted(int(f[2:6]) for f in os.listdir(os.path.dirname(src)) if f.startswith("f_"))
        h0, h1 = have[0], have[-1]          # handles actually rendered (6 or 12 frames each side)
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-start_number", str(h0), "-i", src,
             "-frames:v", str(h1 - h0 + 1), *enc, os.path.join(d, f"{sid}_handles.mp4")])
        for tag, f in (("first", m["cut_first"]), ("mid", (m["cut_first"] + m["cut_last"]) // 2), ("last", m["cut_last"])):
            shutil.copy(src % f, os.path.join(d, f"{sid}_{tag}.png"))
        prompt = s["ai_prompt"]
        with open(os.path.join(d, "prompt.txt"), "w") as fh:
            neg = NEG if "NEVER GIVE UP" not in prompt else NEG.replace(  # the slip is the film's one text
                "Avoid: text,", "Avoid: any text except the card's three words NEVER GIVE UP,")
            fh.write(prompt + "\n\n" + neg + "\n")
            fh.write(f"\nTiming: {s['start']:.2f}-{s['end']:.2f} s of the song ({s['end'] - s['start']:.2f} s). "
                     f"Camera: {s['camera']['shot_size']}, {s['camera']['lens_mm']} mm, {s['camera']['move']}. "
                     f"Keep the motion and timing of the source clip exactly; restyle the look only.\n")
        rows.append([sid, f"{s['start']:.2f}", f"{s['end']:.2f}", f"{s['end'] - s['start']:.2f}", s["location"],
                     "+".join(s["characters"]), prompt])
        print("exported", sid)
    with open(os.path.join(OUT, "SHOTS.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "start_s", "end_s", "duration_s", "location", "characters", "ai_prompt"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
