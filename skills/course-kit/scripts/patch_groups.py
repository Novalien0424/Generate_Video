"""Replace one or more groups of a finished film that carries a burned chapter line.

    python patch_groups.py [--course PATH] u02 C E [--keep NAME]

A final with a chapter line is the joined picture re-encoded once with the line, so a group render cannot be
stream-copied into it (splice_tail.py is for a film without one). Here the film is encoded once more (crf 15,
preset slow): the old film's frames everywhere except the named groups; there, the new group render
(renders/groups/<G>.mp4) with the old film's bottom band (the chapter line and its names) laid back over it. Sound
and the chapter markers come from the old film; both caption tracks are written again from the unit's
work/captions.srt and work/captions.en.srt. The old film is kept as <unit>-final.<NAME>.mp4 (default
before-patch). Stops without replacing anything when a check fails. The picture comparison is printed for the
caller to read.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import coursekit  # noqa: E402
sys.path.append(str(coursekit.skill_file("opus-video-pipeline", "scripts")))   # after the kit: its deliver.py wins
import deliver as D  # noqa: E402
import chapter_timeline as CT  # noqa: E402
from splice_tail import even_pts, stream_md5, run  # noqa: E402


def band_height(unit, height=1080):
    _, st = CT.load(D.COURSE / unit / "work" / "chapters.json")
    k = height / 1080
    h = (int(round(CT.FADE * k)) + int(round(st["font_size"] * k * 1.4)) + int(round(CT.LABEL_GAP * k))
         + max(2, int(round(st["track_h"] * k))) + int(round(st["bottom"] * k)))
    return h + h % 2


def cues(mp4, i):
    """Caption track i as (time line, text) pairs."""
    r = run(["ffmpeg", "-v", "error", "-i", mp4, "-map", f"0:s:{i}", "-f", "srt", "-"], capture_output=True, text=True)
    out = []
    for b in r.stdout.strip().split("\n\n"):
        L = b.split("\n")
        k = [j for j, l in enumerate(L) if "-->" in l]
        if k:
            out.append((L[k[0]].strip(), "\n".join(L[k[0] + 1:]).strip()))
    return out


def main(unit, gids, keep_name="before-patch"):
    tl = D.timeline(unit)
    total, fps = tl["total_f"], D.FPS
    groups = sorted((g for g in tl["groups"] if g["id"] in gids), key=lambda g: g["start_f"])
    if len(groups) != len(gids) or any(len(g["segments"]) != 1 for g in groups):
        sys.exit(f"{unit}: groups {gids} must each be one segment of the film")
    rd = D.COURSE / unit / "renders"
    final, keep = rd / f"{unit}-final.mp4", rd / f"{unit}-final.{keep_name}.mp4"
    old = keep if keep.exists() else final
    if D.nb_frames(old) != total:
        sys.exit(f"{unit}: {old.name} has {D.nb_frames(old)} frames, the timeline {total}")
    for g in groups:
        f = rd / "groups" / f"{g['id']}.mp4"
        if D.frames_of(f) != g["dur_f"]:
            sys.exit(f"{unit}: {f} has {D.frames_of(f)} frames, the timeline {g['dur_f']}")
    H = band_height(unit)

    # pieces in film order; every piece of the old film is its own input, sought to its first frame (half a frame
    # early, so the frame itself is never dropped) and cut by frame count in the filter
    ins, chains, labels, pos = [], [], [], 0
    n_in = 0
    def add_old(start, n):
        nonlocal n_in
        ins.extend((["-ss", f"{(start - 0.5) / fps:.6f}"] if start else []) + ["-i", str(old)])
        i = n_in; n_in += 1
        return i
    def add_new(path):
        nonlocal n_in
        ins.extend(["-i", str(path)])
        i = n_in; n_in += 1
        return i
    for g in groups + [None]:
        start = g["start_f"] if g else total
        if start > pos:                                   # old film between the replaced groups
            i = add_old(pos, start - pos)
            chains.append(f"[{i}:v]trim=end_frame={start - pos},setpts=PTS-STARTPTS[p{len(labels)}]")
            labels.append(f"[p{len(labels)}]")
        if g:
            a, b = add_new(rd / "groups" / f"{g['id']}.mp4"), add_old(start, g["dur_f"])
            chains.append(f"[{b}:v]trim=end_frame={g['dur_f']},setpts=PTS-STARTPTS,crop=iw:{H}:0:ih-{H}[b{b}];"
                          f"[{a}:v]setpts=PTS-STARTPTS[n{a}];[n{a}][b{b}]overlay=0:H-{H}:eof_action=pass:format=yuv420"
                          f"[p{len(labels)}]")
            labels.append(f"[p{len(labels)}]")
            pos = start + g["dur_f"]
    fc = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[v]"
    pic = rd / "patched.picture.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-an",
           "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
           "-r", str(fps), "-video_track_timescale", "15360", str(pic)]
    if run(cmd).returncode or D.frames_of(pic) != total:
        sys.exit(f"{unit}: encode failed or {pic.name} has {D.frames_of(pic)} frames (want {total})")

    new = rd / f"{unit}-final.new.mp4"
    # captions are written again from the unit's .srt files: copying the caption tracks of a film re-encoded with its
    # chapter line let their times drift (1 ms at the start, 17 ms after 12 s), while a stream-copied film's copy
    # bit for bit
    caps = [D.COURSE / unit / "work" / name for name in ("captions.srt", "captions.en.srt")]
    T0, T1 = D.CFG["captions"]["tracks"][:2]
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", old, "-i", caps[0], "-i", caps[1],
           "-map", "0:v:0", "-map", "1:a:0", "-map", "2:0", "-map", "3:0",
           "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text", "-map_metadata", "1", "-map_chapters", "-1",
           "-metadata:s:s:0", f"language={T0['lang']}", "-metadata:s:s:0", f"title={T0['title']}",
           "-metadata:s:s:1", f"language={T1['lang']}", "-metadata:s:s:1", f"title={T1['title']}",
           "-disposition:s:0", "default", "-disposition:s:1", "0", "-movflags", "+faststart", new]
    # chapter markers by the pipeline's own tool: copied with -map_chapters the QuickTime chapter track comes out
    # broken ("Referenced QT chapter track not found"); mark puts the captions on a 1/1000 clock and checks the track
    if run(cmd).returncode or run([sys.executable, D.PIPE / "chapter_timeline.py",
                                   "mark", "--video", new, "--chapters", D.COURSE / unit / "work" / "chapters.json"]).returncode:
        sys.exit(f"{unit}: mux or chapter markers failed")

    # how the new picture differs from the old, frame by frame
    log = rd / "patch-psnr.log"
    run(["ffmpeg", "-v", "error", "-i", new, "-i", old, "-lavfi", f"[0:v][1:v]psnr=stats_file={log}", "-f", "null", "-"])
    v = [999.0 if m == "inf" else float(m) for m in re.findall(r"psnr_avg:(\S+)", log.read_text())]
    inside = lambda i: any(g["start_f"] <= i < g["start_f"] + g["dur_f"] for g in groups)
    out_low = [i for i, x in enumerate(v) if x < 42 and not inside(i)]
    runs = []
    for i in (i for i, x in enumerate(v) if x < 40 and inside(i)):
        if runs and i - runs[-1][1] <= 30:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    chap = lambda f: run(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", f], capture_output=True, text=True).stdout
    checks = {
        "frames": D.frames_of(new) == total and len(v) == total,
        "even_times": even_pts(new, total),
        "audio_same": stream_md5(new, "0:a:0") == stream_md5(old, "0:a:0"),
        "subs_same": all(cues(new, i) == cues(old, i) and len(cues(new, i)) > 10 for i in (0, 1)),
        "chapters_same": [(c["start_time"], c["tags"].get("title")) for c in json.loads(chap(new))["chapters"]]
                         == [(c["start_time"], c["tags"].get("title")) for c in json.loads(chap(old))["chapters"]],
        "chapter_track_ok": "chapter track not found" not in run(["ffprobe", "-v", "warning", "-show_chapters", new],
                                                                  capture_output=True, text=True).stderr,
        "outside_unchanged": not out_low,
    }
    print(unit, json.dumps(checks))
    print(f"{unit}: outside the groups the lowest frame is {min((x for i, x in enumerate(v) if not inside(i)), default=0):.1f} dB"
          f" ({len(out_low)} under 42 dB{': first ' + str(out_low[:5]) if out_low else ''}); inside, runs under 40 dB (film frames, lowest dB): "
          f"{[(a, b, round(min(v[a:b + 1]), 1)) for a, b in runs]}")
    if not all(checks.values()):
        sys.exit(f"{unit}: a check failed; {new.name} left for inspection, the film is unchanged")
    if not keep.exists():
        final.rename(keep)
    new.replace(final)
    pic.unlink()
    print(f"{unit}: {final.name} carries the new {'+'.join(g['id'] for g in groups)}; the old film is {keep.name}")


if __name__ == "__main__":
    course, argv = coursekit.pop_course(sys.argv[1:])
    keep_name = next((argv[i + 1] for i, x in enumerate(argv[:-1]) if x == "--keep"), "before-patch")
    a = [x for x in argv if not x.startswith("--") and x != keep_name]
    if len(a) < 2:
        sys.exit(__doc__)
    D.COURSE = coursekit.find_course(course)
    D.CFG = coursekit.load(D.COURSE)
    main(a[0], a[1:], keep_name)
