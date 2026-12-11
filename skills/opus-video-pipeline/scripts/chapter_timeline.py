#!/usr/bin/env python3
"""Chapters a viewer can see and jump to: a segmented chapter bar in the picture, chapter markers in the
file, and a timestamp list for a YouTube description.

    PY=.venv-mv/bin/python; T=skills/opus-video-pipeline/scripts/chapter_timeline.py
    $PY $T burn  --video raw.mp4 --chapters chapters.json --out raw.tl.mp4   # draws the bar (one re-encode)
    $PY $T still --video raw.mp4 --chapters chapters.json --at 200 --out bar.png   # one frame, to judge the look
    $PY $T mark  --video final.mp4 --chapters chapters.json                  # embeds chapter markers (stream copy)
    $PY $T list  --chapters chapters.json --duration 478.2 [--out chapters.txt]   # "0:00 Title" lines

Which of the three a player shows:
  burned bar        every player, also Google Drive's preview and a phone (it is part of the picture)
  chapter markers   QuickTime Player (chapter menu), IINA / mpv / VLC (ticks and names on the seek bar), Apple TV.
                    Google Drive's preview and most browsers ignore them
  timestamp list    YouTube, when pasted in the description (first line 0:00, at least 3 chapters, each >= 10 s)

chapters.json: {"chapters": [{"title": "Meet the portal", "start": 0.0}, ...], "style": {...optional...}}
Starts are seconds on the final film's clock; the first must be 0. Style keys and defaults: see STYLE.

The bar is a thin line at the bottom edge: a 4 px track in one segment per chapter that fills as the film
plays. The chapter names show above it for a few seconds when a chapter begins (the current one lit), then
fade, so nothing but the line stays on the picture. "labels": "always" keeps the names up, "none" never
shows them. With names up the bar takes the bottom 78 px of a 1080-line picture, otherwise about 24 px:
keep film text out of that band. A player's own captions sit in the same band: say so on delivery.
"""
import argparse, json, math, subprocess, sys, tempfile
from pathlib import Path

STYLE = {
    "bg": "#081019",          # backing colour (the film's ground)
    "track": "#2b4257",       # unplayed track
    "fill": "#19c2ff",        # played track and the current chapter's number
    "text": "#eef5fa",        # current chapter's title
    "text_dim": "#8fa6b8",    # other chapters
    "font": "~/Library/Fonts/Inter-SemiBold.otf",
    "font_size": 22,          # px at 1080 lines; shrunk (not below min_font_size) until every label fits
    "min_font_size": 18,
    "labels": "intro",        # "intro": names for label_seconds at each chapter start; "always"; "none"
    "label_seconds": 4.0,
    "label_fade": 10,         # frames to fade the names in (out takes half as long again)
    "track_h": 4,             # px; the line itself
    "bottom": 6,              # px under the line
    "margin": 48,             # px left and right of the track
    "gap": 6,                 # px between chapter segments
    "number": True,           # "2  End User" rather than "End User"
    "backing": 1.0,           # opacity of the backing under the names (below 1, bright page text ghosts through)
    "idle_backing": 0.5,      # opacity of the soft shade behind the bare line
    "playhead": False,        # a dot at the play position (more movement on screen)
    "crossfade": 8,           # "always" only: frames for the lit name to move to the next chapter
    "crf": 17, "preset": "slow",
}
FADE, LABEL_GAP, IDLE_RISE = 28, 8, 14      # px at 1080 lines: clear-to-backing ramp, names to line, shade above the line


def load(path):
    d = json.loads(Path(path).read_text())
    ch = d["chapters"]
    if not ch or abs(ch[0]["start"]) > 1e-6:
        raise SystemExit("chapters: the first chapter must start at 0")
    if any(b["start"] <= a["start"] for a, b in zip(ch, ch[1:])):
        raise SystemExit("chapters: starts must increase")
    return ch, {**STYLE, **d.get("style", {})}


def stamp(sec):
    """A start time as YouTube reads it. A start just after a whole second is rounded up, so the link never
    lands on the last frames of the chapter before."""
    s = int(math.ceil(sec - 0.05)) if sec > 0 else 0
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def youtube_list(ch, duration):
    lines, problems = [f"{stamp(c['start'])} {c['title']}" for c in ch], []
    ends = [c["start"] for c in ch[1:]] + [duration]
    if len(ch) < 3:
        problems.append("YouTube needs at least 3 chapters")
    problems += [f"chapter \"{c['title']}\" is shorter than 10 s" for c, e in zip(ch, ends) if e - c["start"] < 10]
    return lines, problems


def ffmeta(ch, duration, title=None):
    out = [";FFMETADATA1"] + ([f"title={title}"] if title else [])
    ends = [c["start"] for c in ch[1:]] + [duration]
    for c, e in zip(ch, ends):
        t = c["title"].replace("\\", "\\\\").replace("=", "\\=").replace(";", "\\;").replace("#", "\\#").replace("\n", " ")
        out += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(c['start'] * 1000)}", f"END={round(e * 1000)}", f"title={t}"]
    return "\n".join(out) + "\n"


def segments(ch, duration, width, margin, gap):
    """Each chapter's [x0, x1) on the track, in px. The track is linear in time; a gap is centred on each boundary."""
    w = width - 2 * margin
    b = [margin + c["start"] / duration * w for c in ch] + [margin + w]
    n = len(ch)
    return [(b[i] + (gap / 2 if i else 0), b[i + 1] - (gap / 2 if i < n - 1 else 0)) for i in range(n)]


def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_packets:format=duration", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s = d["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"w": int(s["width"]), "h": int(s["height"]), "fps": int(num) / int(den), "rate": s["r_frame_rate"],
            "frames": int(s["nb_read_packets"]), "duration": float(d["format"]["duration"])}


class Bar:
    """The band, built as premultiplied RGBA float arrays; frame(f) returns straight-alpha bytes for one film frame."""

    def __init__(self, ch, style, width, height, fps, frames):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFont
        self.np, self.ch, self.st, self.fps, self.frames = np, ch, style, fps, frames
        if style["labels"] not in ("intro", "always", "none"):
            raise SystemExit(f'chapter bar: "labels" is {style["labels"]!r}; use intro, always or none')
        k = height / 1080
        self.k, self.W = k, width
        W = width
        self.duration = frames / fps
        self.seg = segments(ch, self.duration, width, style["margin"] * k, style["gap"] * k)
        self.starts = [c["start"] for c in ch]
        rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255
        self.c = {n: rgb(style[n]) for n in ("bg", "track", "fill", "text", "text_dim")}
        # names: the largest size at which every one clears the next chapter
        font_path = str(Path(style["font"]).expanduser())
        labels = [(f"{i + 1}", c["title"]) if style["number"] else ("", c["title"]) for i, c in enumerate(ch)]
        size = style["font_size"] * k
        while True:
            font = ImageFont.truetype(font_path, int(round(size)))
            sp = font.getlength("  ") if style["number"] else 0
            widths = [font.getlength(n) + sp + font.getlength(t) for n, t in labels]
            room = [x1 - x0 - 10 * k for x0, x1 in self.seg]
            if style["labels"] == "none" or all(w <= r for w, r in zip(widths, room)):
                break
            size -= 1
            if size < style["min_font_size"] * k:
                tight = [t for (n, t), w, r in zip(labels, widths, room) if w > r]
                raise SystemExit(f"chapter bar: no room for {tight} even at {style['min_font_size']} px; shorten the title(s)")
        self.font_px = int(round(size))
        # the band, from its top: ramp, names, gap, line, bottom
        th = max(2, int(round(style["track_h"] * k)))
        row = int(round(style["font_size"] * k * 1.4))
        H = int(round(FADE * k)) + row + int(round(LABEL_GAP * k)) + th + int(round(style["bottom"] * k))
        H += H % 2
        self.H, self.th = H, th
        self.y = height - H                                   # even when the picture's height is
        self.ty = H - int(round(style["bottom"] * k)) - th
        rows = np.arange(H, dtype=np.float32)
        ramp = lambda a: a * a * (3 - 2 * a)
        self.full_a = ramp(np.clip(rows / (FADE * k), 0, 1)) * style["backing"]            # names showing
        self.idle_a = ramp(np.clip((rows - (self.ty - IDLE_RISE * k)) / (IDLE_RISE * k), 0, 1)) * style["idle_backing"]
        # track mask: one rounded bar per chapter (drawn 4x and reduced, for clean ends)
        S = 4
        m = Image.new("L", (W * S, th * S), 0)
        d = ImageDraw.Draw(m)
        for x0, x1 in self.seg:
            d.rounded_rectangle([x0 * S, 0, x1 * S - 1, th * S - 1], radius=th * S / 2, fill=255)
        self.mask = np.asarray(m.resize((W, th), Image.LANCZOS), np.float32) / 255
        asc, _ = font.getmetrics()
        base = self.ty - int(round(LABEL_GAP * k)) - int(round(style["font_size"] * k * 0.32))   # one baseline whatever the size

        def text_layer(i_active):
            cov = [Image.new("L", (W, H), 0) for _ in range(3)]       # dim, lit title, lit number
            for i, ((n, t), (x0, _)) in enumerate(zip(labels, self.seg)):
                x = int(round(x0 + 1))
                lit = i == i_active
                if n:
                    ImageDraw.Draw(cov[2 if lit else 0]).text((x, base - asc), n, font=font, fill=255)
                    x += int(round(font.getlength(n) + sp))
                ImageDraw.Draw(cov[1 if lit else 0]).text((x, base - asc), t, font=font, fill=255)
            out = np.zeros((H, W, 4), np.float32)
            for im, col, al in ((cov[0], self.c["text_dim"], 0.9), (cov[1], self.c["text"], 1.0), (cov[2], self.c["fill"], 1.0)):
                a = np.asarray(im, np.float32) / 255 * al
                out = self.over(np.concatenate([col * a[..., None], a[..., None]], -1), out)
            return out

        self.text = [] if style["labels"] == "none" else [text_layer(i) for i in range(len(ch))]
        self.xs = np.arange(W, dtype=np.float32)

    def over(self, top, under):
        return top + under * (1 - top[..., 3:4])

    def chapter(self, f):
        t = f / self.fps
        return max(j for j, s in enumerate(self.starts) if s <= t + 1e-6)

    def names(self, f):
        """How far the names are up at frame f, 0..1."""
        mode = self.st["labels"]
        if mode != "intro":
            return 1.0 if mode == "always" else 0.0
        i = self.chapter(f)
        since = f - round(self.starts[i] * self.fps)
        fin, hold = self.st["label_fade"], round(self.st["label_seconds"] * self.fps)
        fout = round(fin * 1.5)
        if since < fin:
            u = 1.0 if i == 0 else (since + 1) / (fin + 1)     # the film opens with them up: nothing pops in
        elif since < fin + hold:
            u = 1.0
        else:
            u = max(0.0, 1 - (since - fin - hold + 1) / (fout + 1))
        return u * u * (3 - 2 * u)

    def frame(self, f):
        np = self.np
        i, u = self.chapter(f), self.names(f)
        a = self.idle_a * (1 - u) + self.full_a * u
        img = np.empty((self.H, self.W, 4), np.float32)
        img[..., :3] = self.c["bg"] * a[:, None, None]
        img[..., 3] = a[:, None]
        if u > 0:
            text = self.text[i]
            cf, since = self.st["crossfade"], f - round(self.starts[i] * self.fps)
            if self.st["labels"] == "always" and i and since < cf:      # the lit name moves on over a few frames
                v = (since + 1) / (cf + 1)
                v = v * v * (3 - 2 * v)
                text = self.text[i - 1] * (1 - v) + text * v
            img = self.over(text * u, img)
        m = self.st["margin"] * self.k
        xp = m + (f + 1) / self.frames * (self.W - 2 * m)      # full at the last frame
        played = np.clip(xp - self.xs, 0, 1)[None, :]
        col = self.c["track"][None, None, :] * (1 - played[..., None]) + self.c["fill"][None, None, :] * played[..., None]
        ma = self.mask[..., None]
        rows = slice(self.ty, self.ty + self.th)
        img[rows] = self.over(np.concatenate([col * ma, ma], -1), img[rows])
        if self.st["playhead"]:      # a dot on the track, ringed in the ground colour so it reads over either side
            r = (self.th / 2 + 3 * self.k)
            cy = self.ty + self.th / 2 - 0.5
            x0, x1 = max(0, int(xp - r - 4)), min(self.W, int(xp + r + 5))
            y0, y1 = max(0, int(cy - r - 4)), min(self.H, int(cy + r + 5))
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dist = np.hypot(xx - xp + 0.5, yy - cy)
            for rad, c in ((r + 2 * self.k, self.c["bg"]), (r, self.c["fill"])):
                al = np.clip(rad + 0.5 - dist, 0, 1)[..., None]
                img[y0:y1, x0:x1] = self.over(np.concatenate([c * al, al], -1), img[y0:y1, x0:x1])
        # out as straight alpha: ffmpeg's premultiplied overlay darkens limited-range video (measured: the
        # ground came out near black and the fill 20 levels low)
        a = img[..., 3:4]
        img[..., :3] = np.where(a > 1e-4, img[..., :3] / np.maximum(a, 1e-4), 0)
        return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def overlay_cmd(video, bar, info, out, style, one_frame_at=None):
    fc = (f"[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[b];"
          f"[0:v][b]overlay=0:{bar.y}:format=yuv420:eof_action=pass[v]")
    cmd = ["ffmpeg", "-v", "error", "-y"]
    cmd += (["-ss", f"{one_frame_at:.4f}"] if one_frame_at is not None else []) + ["-i", str(video)]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{bar.W}x{bar.H}", "-r", info["rate"], "-i", "-",
            "-filter_complex", fc, "-map", "[v]", "-an"]
    if one_frame_at is not None:
        return cmd + ["-frames:v", "1", str(out)]
    return cmd + ["-c:v", "libx264", "-crf", str(style["crf"]), "-preset", style["preset"], "-pix_fmt", "yuv420p",
                  "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                  "-fps_mode", "passthrough", "-movflags", "+faststart", str(out)]


def burn(a):
    ch, style = load(a.chapters)
    info = probe(a.video)
    bar = Bar(ch, style, info["w"], info["h"], info["fps"], info["frames"])
    print(f"chapter bar: {len(ch)} chapters, names {style['labels']} at {bar.font_px} px, line at y={bar.y + bar.ty}, "
          f"band from y={bar.y}, {info['frames']} frames")
    p = subprocess.Popen(overlay_cmd(a.video, bar, info, a.out, style), stdin=subprocess.PIPE)
    try:
        for f in range(info["frames"]):
            p.stdin.write(bar.frame(f))
        p.stdin.close()
    except BrokenPipeError:
        pass
    if p.wait():
        raise SystemExit("chapter bar: ffmpeg failed")
    got = probe(a.out)["frames"]
    print(f"{a.out}: {got} frames (want {info['frames']})")
    return got == info["frames"]


def still(a):
    ch, style = load(a.chapters)
    info = probe(a.video)
    bar = Bar(ch, style, info["w"], info["h"], info["fps"], info["frames"])
    f = min(info["frames"] - 1, round(a.at * info["fps"]))
    p = subprocess.run(overlay_cmd(a.video, bar, info, a.out, style, one_frame_at=f / info["fps"]), input=bar.frame(f))
    return p.returncode == 0


def mark(a):
    ch, _ = load(a.chapters)
    info = probe(a.video)
    video = Path(a.video)
    with tempfile.TemporaryDirectory() as td:
        meta = Path(td) / "chapters.ffmeta"
        meta.write_text(ffmeta(ch, info["duration"], a.title))
        tmp = video.with_suffix(".marked" + video.suffix)
        # ffmpeg gives the QuickTime chapter track the least common multiple of every track's clock. A soft
        # caption track on a 1/1000000 clock makes that 48,000,000 ticks a second, a chapter over 44 s then
        # overflows 32 bits and the chapter track is written broken ("Referenced QT chapter track not found").
        # Captions need milliseconds: put them on a 1/1000 clock (setts rescales the times itself).
        subs = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "s", "-show_entries", "stream=index",
                               "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout.split()
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(meta), "-map", "0", "-map_metadata", "1",
                            "-map_chapters", "1", "-c", "copy", *(["-bsf:s", "setts=time_base=1/1000"] if subs else []),
                            "-movflags", "+faststart", str(tmp)])
        if r.returncode:
            raise SystemExit("chapter markers: ffmpeg failed")
    r = subprocess.run(["ffprobe", "-v", "warning", "-show_chapters", "-of", "json", str(tmp)], capture_output=True, text=True)
    got = json.loads(r.stdout).get("chapters", [])
    broken = "chapter track not found" in r.stderr
    if len(got) != len(ch) or broken or probe(tmp)["frames"] != info["frames"]:
        tmp.unlink()
        raise SystemExit(f"chapter markers: wrote {len(got)} of {len(ch)}" + (", QuickTime chapter track broken" if broken else "")
                         + "; file left unchanged")
    tmp.replace(video)
    for c in got:
        print(f"  {float(c['start_time']):8.3f}  {c['tags'].get('title', '')}")
    return True


def list_(a):
    ch, _ = load(a.chapters)
    lines, problems = youtube_list(ch, a.duration)
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    print(text, end="")
    for p in problems:
        print("WARN", p, file=sys.stderr)
    return not problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("burn", burn), ("still", still), ("mark", mark), ("list", list_)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        s.add_argument("--chapters", required=True)
        if name != "list":
            s.add_argument("--video", required=True)
        if name in ("burn", "still"):
            s.add_argument("--out", required=True)
        if name == "still":
            s.add_argument("--at", type=float, default=0.0, help="second of the film")
        if name == "mark":
            s.add_argument("--title", help="title tag for the file")
        if name == "list":
            s.add_argument("--duration", type=float, required=True)
            s.add_argument("--out")
    a = ap.parse_args(argv)
    sys.exit(0 if a.fn(a) else 1)


if __name__ == "__main__":
    main()
