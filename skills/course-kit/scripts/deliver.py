"""Delivery pipeline for one unit of a course: render groups, join, compose, verify.

    python deliver.py [--course PATH] u01 render [A B C]   # delivery renders (skips up-to-date groups)
    python deliver.py [--course PATH] u01 join             # segments in film order → renders/raw.mp4
    python deliver.py [--course PATH] u01 compose          # voice + bed + sfx + soft subs → renders/<unit>-final.mp4
    python deliver.py [--course PATH] u01 verify           # verify.py (size, fps, sync, loudness, contact sheet)
    python deliver.py [--course PATH] u01 all [--allow-stand-ins]

all and compose stop when a picture of the film is still a stand-in (openai-image without a key), and list each one.
--allow-stand-ins delivers on purpose: the list is printed at the end and written to renders/<unit>-delivery.txt.

compose, verify and the chapter line use the repository's skills/opus-video-pipeline/scripts (compose.py,
verify.py, chapter_timeline.py), found beside this kit or in ~/.claude/skills. Caption track languages and titles,
the expected size and frame rate, and the bed and effects levels come from course.json ("captions.tracks",
"delivery").

Pinned engine only (course.json "engine", default hyperframes@0.10.21), fast capture off (macOS bug #5415 not
re-tested on 0.10.x), segmented capture with one resume attempt. Nothing here calls a paid service.
A group is re-rendered only when its sources (index.html, compositions, assets) are newer than its
render, or the render's frame count is not the group's dur_f (all its scenes, also for a group that
is split in the film).

Join. timeline.json gives each group's segments (runs of its scenes adjacent in the film). The join
walks every segment in film order: a group with one segment is used whole; a group with several is
cut frame-exactly from its renders/groups/<G>.mp4 into renders/groups/parts/<G>-<n>.mp4 (re-cut only
when the part is older than its source, has the wrong frame count, or was cut from another range;
parts/parts.json records each part's source range). A cut re-encodes (one keyframe per 3000 frames),
with the delivery renders' own x264 settings so the part's SPS/PPS are byte-identical to theirs, and
qpmax 12 so it is visually lossless. When every input then shares codec parameters (SPS/PPS bytes,
size, pixel format, frame rate, time base, colour tags) they are joined by stream copy, as before;
otherwise (a render made with other settings) the film is re-encoded once from the original group
renders, trimmed per segment, with the same settings. Either way renders/raw.mp4 must decode without
errors and have exactly total_f frames.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

COURSE = None                 # the course folder (main() sets it; a caller may set it before using the functions)
CFG = coursekit.DEFAULTS
PIPE = coursekit.skill_file("opus-video-pipeline", "scripts")
PIN = CFG["engine"]
FPS = 30
COMPOSE_EXTRA = []
ALLOW_STAND_INS = False
ENV = dict(os.environ, HYPERFRAMES_SKIP_SKILLS="1", HYPERFRAMES_NO_TELEMETRY="1", HF_SEGMENTED_CAPTURE="true")
# The delivery renders' own encoder settings (SEI of renders/groups/*.mp4 from hyperframes@0.9.41: libx264 core
# 165, preset medium, crf 15, no B-frames, ref 2, aq-mode 3), so a cut part carries the same SPS/PPS bytes and can be
# stream-copied next to them. qpmax=12 caps every macroblock's quantizer without touching the headers (the PPS takes
# its initial QP from the crf): on 300 frames of ch01 C it measured 61.6 dB mean / 58.2 dB minimum PSNR against the
# source, against 56.1 / 50.7 dB for a plain crf 12 (whose PPS differs, so it could not be stream-copied).
# (Measured on the first course built with these tools.)
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-x264-params",
        "ref=2:deblock=1,1:me=hex:subme=6:psy-rd=1.00,0.00:merange=16:trellis=1:8x8dct=1:fast-pskip=1:bframes=0:"
        "weightp=1:keyint=3000:min-keyint=911:scenecut=0:rc-lookahead=30:mbtree=1:qcomp=0.60:aq-mode=3:"
        "aq-strength=0.80:qpmax=12"]
SAME = ("codec_name", "profile", "level", "width", "height", "pix_fmt", "r_frame_rate", "time_base", "color_space",
        "color_transfer", "color_primaries", "color_range", "extradata")


def frames_of(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True)
    return int(r.stdout.strip() or -1)


def nb_frames(mp4):
    """Frame count from the container's index (fast; frames_of decodes and counts)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
                        "-of", "csv=p=0", str(mp4)], capture_output=True, text=True)
    v = r.stdout.strip()
    return int(v) if v.isdigit() else frames_of(mp4)


def vprobe(mp4):
    """The video stream's codec parameters, extradata (SPS/PPS) as a sha256."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=" + ",".join(SAME), "-show_data", "-of", "json", str(mp4)],
                       capture_output=True, text=True, check=True)
    st = json.loads(r.stdout)["streams"][0]
    st["extradata"] = hashlib.sha256(st.get("extradata", "").encode()).hexdigest()[:16]
    return {k: st.get(k) for k in SAME}


def timeline(unit):
    return json.loads((COURSE / unit / "work" / "timeline.json").read_text())


def group_frames(tl):
    """Each group's frame count: all its scenes, wherever they fall in the film."""
    return {g["id"]: g["dur_f"] for g in tl["groups"]}


def film_segments(tl):
    """Every group segment in film order: {group, n (1-based within the group), of, film_start_f,
    src_start_f, dur_f, scenes}. A timeline.json from before segments existed counts as one per group."""
    segs = []
    for g in tl["groups"]:
        own = g.get("segments") or [{"film_start_f": g["start_f"], "src_start_f": 0, "dur_f": g["dur_f"],
                                     "scenes": g["scenes"]}]
        segs += [{**s, "group": g["id"], "n": n, "of": len(own)} for n, s in enumerate(own, 1)]
    segs.sort(key=lambda s: s["film_start_f"])
    cursor = 0
    for s in segs:
        if s["film_start_f"] != cursor:
            raise SystemExit(f"timeline segments do not tile the film: {s['group']}-{s['n']} starts at "
                             f"{s['film_start_f']}, expected {cursor}")
        cursor += s["dur_f"]
    if cursor != tl["total_f"]:
        raise SystemExit(f"timeline segments end at {cursor}, total_f is {tl['total_f']}")
    return segs


def newest_source(proj):
    files = [proj / "index.html", *sorted((proj / "compositions").glob("*.html")), *sorted((proj / "assets").rglob("*"))]
    return max(f.stat().st_mtime for f in files if f.is_file())


def render(unit, groups):
    tl = timeline(unit)
    want = group_frames(tl)
    rd = COURSE / unit / "renders" / "groups"
    logs = COURSE / unit / "work" / "render-logs"
    rd.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    ok = True
    for g in groups or list(want):
        proj = COURSE / unit / "hf" / g
        out = rd / f"{g}.mp4"
        if g not in want or not (proj / "index.html").exists():
            print(f"{unit} {g}: FAIL " + ("not a group of the timeline" if g not in want else f"no project at {proj}"))
            ok = False
            continue
        if out.exists() and out.stat().st_mtime > newest_source(proj) and frames_of(out) == want[g]:
            print(f"{unit} {g}: up to date ({want[g]} frames)")
            continue
        base = ["caffeinate", "-i", "npx", "-y", PIN, "render", ".", "--quality", "delivery", "--fps", str(FPS),
                "--experimental-fast-capture=false", "--workers", "auto", "-o", os.path.relpath(out, proj)]
        t0 = time.time()
        with open(logs / f"{g}.log", "w") as log:
            r = subprocess.run(base, cwd=proj, env=ENV, stdout=log, stderr=subprocess.STDOUT)
        if r.returncode != 0:
            with open(logs / f"{g}.log", "a") as log:
                r = subprocess.run(base + ["--resume"], cwd=proj, env=ENV, stdout=log, stderr=subprocess.STDOUT)
        got = frames_of(out) if out.exists() else -1
        good = r.returncode == 0 and got == want[g]
        ok &= good
        print(f"{unit} {g}: {'OK' if good else 'FAIL'} exit {r.returncode}, {got} frames (want {want[g]}), "
              f"{time.time() - t0:.0f} s, log {logs / (g + '.log')}")
    return ok


def cut_part(src, dst, start, n):
    """Frames [start, start + n) of src → dst, frame-exact, re-encoded with X264 and src's pixel format,
    colour tags and time base (written to a temporary name first)."""
    vp = vprobe(src)
    tmp = dst.with_name(dst.stem + ".tmp.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-an",
           "-vf", f"trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS", "-fps_mode", "passthrough",
           *X264, "-pix_fmt", vp["pix_fmt"], "-video_track_timescale", vp["time_base"].split("/")[1],
           "-colorspace", vp["color_space"], "-color_primaries", vp["color_primaries"], "-color_trc", vp["color_transfer"],
           "-color_range", vp["color_range"], str(tmp)]
    r = subprocess.run(cmd)
    if r.returncode:
        tmp.unlink(missing_ok=True)
        return False
    tmp.replace(dst)
    return True


def join(unit):
    tl = timeline(unit)
    rd = COURSE / unit / "renders"
    gd, pd = rd / "groups", rd / "groups" / "parts"
    lst = COURSE / unit / "work" / "groups.txt"
    segs = film_segments(tl)
    missing = sorted({str(gd / f"{s['group']}.mp4") for s in segs if not (gd / f"{s['group']}.mp4").exists()})
    if missing:
        print("join: missing", missing)
        return False
    have = {g: nb_frames(gd / f"{g}.mp4") for g in group_frames(tl)}
    bad = [f"{g}.mp4 has {have[g]} frames, the timeline {n}" for g, n in group_frames(tl).items() if have[g] != n]
    if bad:
        print("join: stale group renders (run render first):", bad)
        return False

    # one input per segment: the whole group render, or a part cut from it
    manifest_p = pd / "parts.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    inputs = []
    for s in segs:
        src = gd / f"{s['group']}.mp4"
        if s["of"] == 1:
            inputs.append(src)
            continue
        pd.mkdir(parents=True, exist_ok=True)
        part = pd / f"{s['group']}-{s['n']}.mp4"
        entry = {"source": src.name, "src_start_f": s["src_start_f"], "dur_f": s["dur_f"], "scenes": s["scenes"],
                 "x264": " ".join(X264)}
        fresh = (part.exists() and part.stat().st_mtime > src.stat().st_mtime and manifest.get(part.name) == entry
                 and frames_of(part) == s["dur_f"])
        if fresh:
            print(f"join: {part.relative_to(rd)} up to date ({s['dur_f']} frames)")
        else:
            t0 = time.time()
            if not cut_part(src, part, s["src_start_f"], s["dur_f"]) or frames_of(part) != s["dur_f"]:
                print(f"join: FAIL cutting {part} (frames {s['src_start_f']}..{s['src_start_f'] + s['dur_f'] - 1} of {src.name})")
                return False
            manifest[part.name] = entry
            manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
            print(f"join: cut {part.relative_to(rd)} = {src.name} frames {s['src_start_f']}..{s['src_start_f'] + s['dur_f'] - 1}"
                  f" ({s['dur_f']} frames, {time.time() - t0:.0f} s)")
        inputs.append(part)

    raw = rd / "raw.mp4"
    params = [vprobe(p) for p in inputs]
    differ = sorted({k for p in params for k in SAME if p[k] != params[0][k]})
    if not differ:
        print(f"join: stream copy of {len(inputs)} inputs (identical codec parameters)")
        lst.write_text("".join(f"file '{p}'\n" for p in inputs))
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-an",
                            "-c:v", "copy", str(raw)])
    else:
        # inputs encoded differently: stream copy would carry only the first file's SPS/PPS. Re-encode once, from the
        # original group renders trimmed per segment (the concat filter decodes each input with its own parameters).
        print(f"join: inputs differ in {differ}: re-encoding the joined film once")
        for p, vp in zip(inputs, params):
            if (vp["width"], vp["height"], vp["r_frame_rate"]) != (params[0]["width"], params[0]["height"], f"{FPS}/1"):
                print(f"join: FAIL {p.name} is {vp['width']}x{vp['height']} at {vp['r_frame_rate']}, not "
                      f"{params[0]['width']}x{params[0]['height']} at {FPS}/1")
                return False
        lst.write_text("".join(f"# re-encode: {s['group']}.mp4 frames {s['src_start_f']}..{s['src_start_f'] + s['dur_f'] - 1}\n"
                               for s in segs))
        cmd, chains = ["ffmpeg", "-v", "error", "-y"], []
        for i, s in enumerate(segs):
            cmd += ["-i", str(gd / f"{s['group']}.mp4")]
            chains.append(f"[{i}:v:0]trim=start_frame={s['src_start_f']}:end_frame={s['src_start_f'] + s['dur_f']},"
                          f"setpts=PTS-STARTPTS[v{i}]")
        fc = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[out]"
        ref = vprobe(gd / f"{segs[0]['group']}.mp4")
        cmd += ["-filter_complex", fc, "-map", "[out]", "-an", "-fps_mode", "passthrough", *X264, "-pix_fmt", ref["pix_fmt"],
                "-video_track_timescale", ref["time_base"].split("/")[1], "-colorspace", ref["color_space"],
                "-color_primaries", ref["color_primaries"], "-color_trc", ref["color_transfer"],
                "-color_range", ref["color_range"], str(raw)]
        r = subprocess.run(cmd)
    got = frames_of(raw)
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-map", "0:v:0", "-f", "null", "-"],
                         capture_output=True, text=True)
    errors = (dec.stderr or "").strip()
    order = " ".join(s["group"] if s["of"] == 1 else f"{s['group']}-{s['n']}" for s in segs)
    print(f"join: {raw} {got} frames (timeline {tl['total_f']}); order {order}; decode "
          + ("clean" if not errors and dec.returncode == 0 else f"ERRORS: {errors[:400]}"))
    return r.returncode == 0 and got == tl["total_f"] and not errors and dec.returncode == 0


def sound_inputs(unit):
    """What a delivery needs beside picture and voice; a missing or stale one stops compose (DELIVER_DRAFT=1 skips
    this for a picture-only draft). Before this check a film could be composed with no bed, no effects or one
    caption track and still pass verify."""
    w = COURSE / unit / "work"
    faults = []
    srcs = [w / "bed-map.json"] + sorted(w.glob("sfx-events-*.json"))
    if not (w / "bed-map.json").exists():
        faults.append(f"work/bed-map.json is missing: write it with the storyboard, then run sound.py {unit}")
    for stem in ("bed.wav", "sfx.wav"):
        f = w / stem
        if not f.exists():
            faults.append(f"work/{stem} is missing: run sound.py {unit}")
        elif any(x.exists() and x.stat().st_mtime > f.stat().st_mtime for x in srcs):
            faults.append(f"work/{stem} is older than the bed map or an effects file: run sound.py {unit} again")
    if not (w / "captions.en.srt").exists():
        faults.append("work/captions.en.srt is missing: write captions.en.txt and run captions_en.py")
    return faults


def stand_ins(unit):
    """The film's pictures that are still stand-ins: copies hfkit's photos() marked, and files with the bytes of a marked
    stand-in anywhere in the course (a picture copied by hand)."""
    known = set()
    for d, dirs, files in os.walk(COURSE):
        dirs[:] = [x for x in dirs if x not in ("hf", "renders", "node_modules", ".git")]
        known |= {coursekit.file_sha(p) for f in files if f.endswith(".placeholder.txt")
                  for p in [Path(d) / f[:-len(".placeholder.txt")]] if coursekit.stand_in_note(p)}
    photos = CFG["media"]["photos_dir"]
    if photos:   # may lie outside the course
        known |= {coursekit.file_sha(p) for n in (COURSE / Path(photos).expanduser()).rglob("*.placeholder.txt")
                  for p in [n.with_name(n.name[:-len(".placeholder.txt")])] if coursekit.stand_in_note(p)}
    found = []
    for g in group_frames(timeline(unit)):
        for p in sorted((COURSE / unit / "hf" / g / "assets").rglob("*")):
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and p.is_file() \
                    and (coursekit.stand_in_note(p) or (known and coursekit.file_sha(p) in known)):
                found.append(str(p.relative_to(COURSE)))
    return found


def stand_ins_stop(unit):
    found = [] if ALLOW_STAND_INS else stand_ins(unit)
    if found:
        print(f"deliver: STOPPED, {len(found)} picture(s) of the film are still stand-ins:")
        for f in found:
            print("  " + f)
        print("Put the real pictures in and build their groups again, or deliver on purpose with --allow-stand-ins")
    return bool(found)


def delivery_note(unit):
    """After a delivery: name the stand-ins it was allowed to hold, on the screen and in renders/<unit>-delivery.txt."""
    note, found = COURSE / unit / "renders" / f"{unit}-delivery.txt", stand_ins(unit)
    if not found:
        note.unlink(missing_ok=True)
        return
    text = f"{unit}-final.mp4 holds {len(found)} stand-in picture(s), allowed with --allow-stand-ins:\n" + "".join(f"  {f}\n" for f in found)
    note.write_text(time.strftime("%Y-%m-%d %H:%M ") + text, encoding="utf-8")
    print("deliver: " + text, end="")


def compose(unit):
    if stand_ins_stop(unit):
        return False
    w = COURSE / unit / "work"
    rd = COURSE / unit / "renders"
    out = rd / f"{unit}-final.mp4"
    faults = [] if os.environ.get("DELIVER_DRAFT") == "1" else sound_inputs(unit)
    if faults:
        print("compose: STOPPED, delivery inputs are not ready (DELIVER_DRAFT=1 composes a draft without them):")
        for f in faults:
            print("  " + f)
        return False
    # Chapter line: when work/chapters.json exists (chapters.py writes it from the
    # storyboard's "chapters:" line), the thin line is burned into the joined picture once, before the
    # compose, and the final file is marked with the same chapters afterwards.
    video, chap = rd / "raw.mp4", w / "chapters.json"
    if chap.exists():
        tl_mp4 = rd / "raw.tl.mp4"
        if not tl_mp4.exists() or tl_mp4.stat().st_mtime < max(video.stat().st_mtime, chap.stat().st_mtime):
            c = [sys.executable, str(PIPE / "chapter_timeline.py"), "burn", "--video", str(video),
                 "--chapters", str(chap), "--out", str(tl_mp4)]
            print(" ".join(c))
            if subprocess.run(c).returncode != 0 or nb_frames(tl_mp4) != nb_frames(video):
                print("compose: burning the chapter line FAILED")
                tl_mp4.unlink(missing_ok=True)
                return False
        video = tl_mp4
    else:
        print("compose: no work/chapters.json, the film has no chapter line")
    cmd = [sys.executable, str(PIPE / "compose.py"), "--video", str(video), "--voice", str(w / "narration.wav"),
           "--subs", str(w / "captions.srt"), "--subs-mode", "soft", "--out", str(out)]
    # Levels: the voice measures -17.6 LUFS and the code-made bed -21.3 LUFS, so -5 dB puts the bed about
    # 9 LU under the voice before ducking (the previous, accepted course sat 7.6 LU under with a denser bed).
    # The effects stem is already trimmed under speech by sound.py; +2 dB keeps its stamp just under voice peaks.
    if (w / "bed.wav").exists():
        cmd += ["--music", str(w / "bed.wav"), "--music-db", str(CFG["delivery"]["music_db"])]
    if (w / "sfx.wav").exists():
        cmd += ["--sfx", str(w / "sfx.wav"), "--sfx-db", str(CFG["delivery"]["sfx_db"])]
    cmd += COMPOSE_EXTRA   # `deliver.py <unit> compose --flag …` passes its extra flags to compose.py
    print(" ".join(cmd))
    if subprocess.run(cmd).returncode != 0:
        return False
    # Second soft track: English captions (course.json captions.tracks: the first track is captions.srt, the second
    # captions.en.srt). compose.py writes one track, so the file is remuxed once more with both, the first the
    # default. Nothing is re-encoded.
    en = w / "captions.en.srt"
    (t0, t1) = CFG["captions"]["tracks"][:2]
    if not en.exists():
        print("compose: no captions.en.srt, the film has the first caption track only")
        return mark_chapters(unit, out)
    tmp = rd / f"{unit}-final.2subs.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-i", str(en),
                        "-map", "0:v", "-map", "0:a", "-map", "0:s:0", "-map", "1:0",
                        "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
                        "-metadata:s:s:0", f"language={t0['lang']}", "-metadata:s:s:0", f"title={t0['title']}",
                        "-metadata:s:s:1", f"language={t1['lang']}", "-metadata:s:s:1", f"title={t1['title']}",
                        "-disposition:s:0", "default", "-disposition:s:1", "0",
                        "-movflags", "+faststart", str(tmp)])
    if r.returncode != 0 or nb_frames(tmp) != nb_frames(out):
        print("compose: adding the second caption track FAILED; the film keeps the first track only")
        tmp.unlink(missing_ok=True)
        return False
    tmp.replace(out)
    print(f"compose: caption tracks {t0['lang']} (default) + {t1['lang']} in {out.name}")
    return mark_chapters(unit, out)


def mark_chapters(unit, out):
    """Chapter markers in the file (QuickTime, IINA, VLC show them), from the same work/chapters.json."""
    chap = COURSE / unit / "work" / "chapters.json"
    if not chap.exists():
        return True
    c = [sys.executable, str(PIPE / "chapter_timeline.py"), "mark", "--video", str(out), "--chapters", str(chap)]
    print(" ".join(c))
    return subprocess.run(c).returncode == 0


def verify(unit):
    w = COURSE / unit / "work"
    out = COURSE / unit / "renders" / f"{unit}-final.mp4"
    # one contact-sheet still per beat: the picture 0.2 s after each cue (verify adds the 0.2 s)
    cues = json.loads((w / "cues.json").read_text())
    moments = w / "verify-moments.json"
    moments.write_text(json.dumps({"key_moments": [{"t": c["t"], "type": c["id"]} for c in cues]}, ensure_ascii=False))
    cmd = [sys.executable, str(PIPE / "verify.py"), "--final", str(out), "--timeline", str(moments),
           "--expect-size", CFG["delivery"]["size"], "--expect-fps", str(CFG["delivery"]["fps"]), "--max-frames", "200",
           "--qa-dir", str(COURSE / unit / "renders" / "qa")]
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode == 0


def main(argv):
    global COURSE, CFG, PIN, ALLOW_STAND_INS
    course, rest = coursekit.pop_course(argv[1:])
    ALLOW_STAND_INS = "--allow-stand-ins" in rest
    rest = [a for a in rest if a != "--allow-stand-ins"]
    argv = argv[:1] + rest
    if len(argv) < 3:
        sys.exit(__doc__)
    COURSE = coursekit.find_course(course)
    CFG = coursekit.load(COURSE)
    PIN = CFG["engine"]
    if argv[2] == "compose":
        COMPOSE_EXTRA[:] = argv[3:]
    if not PIPE.exists():
        sys.exit(f"{PIPE} not found: deliver.py needs the opus-video-pipeline skill's scripts beside this kit "
                 "or in ~/.claude/skills")
    unit, c = argv[1], argv[2]
    if c == "render":
        ok = render(unit, argv[3:])
    elif c == "join":
        ok = join(unit)
    elif c == "compose":
        ok = compose(unit)
    elif c == "verify":
        ok = verify(unit)
    elif c == "all":
        ok = not stand_ins_stop(unit) and render(unit, []) and join(unit) and compose(unit) and verify(unit)
    else:
        sys.exit(__doc__)
    if ok and c in ("compose", "all"):
        delivery_note(unit)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv)
