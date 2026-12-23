"""hfkit — what a group's build.py imports to turn the narration clock into HyperFrames files.

    import os, sys; sys.path.insert(0, os.environ.get("COURSE_KIT_PY") or "<the kit's py folder>")
    import hfkit
    G = hfkit.Group("u01", "A")             # reads <unit>/work/timeline.json + cues.json
    sc = G.scene("S03")
    sc.cue(5)                               # scene-local frame of beat 5 (cues.json frame_local)
    sc.word("等壓線")                       # scene-local frame where those words begin (character times)
    G.write_scene("s03", "S03", js, key=[5])  # compositions/s03.html; CUE.b01… injected; ≤ 3 key beats marked
    G.write_index()                         # index.html: every scene host + the group's narration slice
    G.sfx("S03", sc.cue(5), "tap", "the map lands"); G.write_sfx()   # <unit>/work/sfx-events-<G>.json (film seconds)
    PH = G.photos(["N", "B"])               # assets/photos/<id>.jpg from the course's photos folder (S.print …)
    F = G.footage("recording-01.mp4", 34.2, 41.0, (0, 56, 1920, 1024))   # proxy → assets/film/
    G.write_scene("s11", "S11", js, media=[G.clip("film", F, at=sc.cue(3))])   # S.monitor({film: "film"}) plays it

The course is COURSE_ROOT (hfgroup.py sets it when it runs a build.py), else the nearest parent of the current
folder holding course.json. Footage, photos, a detector run's JSON, the pixelation table and the top crop come from
course.json "media".

Times: every JS call in a scene file takes SCENE-LOCAL FRAMES (CUE.bNN, W.name). Host starts/durations are written
as seconds floored to 10 decimals so frame n (= n/30 s) always falls inside the right scene. Nobody types a time.
Nothing here is edited per scene: scene code lives in the group's build.py.
"""
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import coursekit  # noqa: E402


def _course():
    """The course folder, or None (the kit sheet built outside a course)."""
    if os.environ.get("COURSE_ROOT"):
        return Path(os.environ["COURSE_ROOT"]).resolve()
    for p in (Path.cwd().resolve(), *Path.cwd().resolve().parents):
        if (p / coursekit.MARKER).is_file():
            return p
    return None


COURSE = _course()
CFG = coursekit.load(COURSE) if COURSE else coursekit.DEFAULTS
_MEDIA = CFG["media"]
FPS = 30
W, H = 1920, 1080
LIBDIR = "assets/desk"  # the kit's lib/ is copied here by hfgroup.py build/sync
LANG = CFG["language"]  # the <html lang> of index.html
LIB = ["gsap.min.js", "desk-core.js", "desk-table.js", "desk-paper.js", "desk-hardware.js", "desk-photo.js"]


def _media_dir(key):
    v = _MEDIA[key]
    if not v:
        return None
    p = Path(v).expanduser()
    return p if p.is_absolute() or COURSE is None else COURSE / p


FILM = _media_dir("footage_dir")      # recordings the films may show (never changed); proxies are made beside them
PHOTOS = _media_dir("photos_dir")     # still pictures for S.print, S.contactSheet, S.tabletPhoto
TOP_CROP = int(_MEDIA["top_crop"])    # px always cropped from the top of a recording (56 for browser recordings
                                      # whose automation labels reach y ≈ 51)
# extra heavy pixelation a recording still needs, per source file name, as (x, y, w, h) in source px: applied to
# every proxy of that source before the crop (number plates or faces an earlier blur missed; check proxies at 4×)
PIXELATE = {k: [tuple(r) for r in v] for k, v in _MEDIA["pixelate"].items()}
PIX_BLOCK = int(_MEDIA["pix_block"])  # block size of that pixelation (source px)
METRICS = "assets/fonts/metrics.js"  # advance widths of every character on screen, written by hfgroup.py sync
FONT_FACES = (
    '@font-face { font-family: "NotoTC"; font-weight: 700; src: url("assets/fonts/NotoTC-Bold.otf") format("opentype"); }\n'
    '@font-face { font-family: "NotoTC"; font-weight: 900; src: url("assets/fonts/NotoTC-Black.otf") format("opentype"); }\n'
    '@font-face { font-family: "JBM"; font-weight: 700; src: url("assets/fonts/JBMono-Bold.ttf") format("truetype"); }\n'
    # Noto Sans CJK TC Medium, opt-in (class dk-medium, face "medium"): its own family name, so no text that asks for
    # NotoTC at another weight can fall onto it; hfgroup.py sync subsets it for every project (the engine fetches it)
    '@font-face { font-family: "NotoTCM"; font-weight: 500; src: url("assets/fonts/NotoTC-Medium.otf") format("opentype"); }'
)
MAX_TIMED = 3  # check --strict on 0.10.21: more than 3 timed (non-composition) elements in one file is a warning
# sound.py's kinds (KIND_DB): use these names; the desk sounds map onto them (README "Sound events")
SFX_KINDS = {"stamp", "confirm", "strike", "step", "chime", "delay", "tap", "whoosh", "slide", "write", "flap", "tick", "pop"}


def secs(frames):
    """Seconds for a whole frame count, floored at 10 decimals (never past the frame boundary)."""
    v = math.floor(frames / FPS * 1e10) / 1e10
    s = f"{v:.10f}".rstrip("0").rstrip(".")
    return s or "0"


# ---------------------------------------------------------------- footage and photos (lib/desk-photo.js)
def _probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_packets:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"w": int(s["width"]), "h": int(s["height"]), "fps": int(num) / int(den), "dur": float(j["format"]["duration"]),
            "frames": int(s.get("nb_read_packets") or 0)}


def footage_proxy(src, t_in, t_out, crop=None, film=None):
    """The proxy HyperFrames plays for a recording in the course's footage folder (course.json media.footage_dir,
    the only footage source).

    crop = (x, y, w, h) in source px, even numbers, y >= TOP_CROP (course.json media.top_crop; default: the whole
    frame below it). PIXELATE[src] rectangles are pixelated first (plates or faces the blurred copy missed). The proxy is the source cropped, trimmed to source seconds [t_in, t_out) rounded to
    the 30 fps grid, at 30 fps constant (proxy frame k = the source at t_in + k/30, nearest source frame: one proxy
    frame per film frame), H.264 High yuv420p, a keyframe every 10 frames, no B-frames (exact, cheap seeks), BT.709
    tags, no audio, CRF 15. It is written once beside the source as
    <stem>__proxy_t<in>-<out>_crop<x>-<y>-<w>x<h>_30fps[_pixN].mp4 and logged in film/README.md; the source is never
    changed (delete a proxy to remake it). Returns {proxy, source, t_in, t_out, crop, size, source_size, frames, fps}."""
    if film is None and FILM is None:
        raise FileNotFoundError("no footage folder: set course.json media.footage_dir or pass film=")
    film = Path(film or FILM)
    s = film / src
    if not s.is_file():
        raise FileNotFoundError(f"{s}: footage comes only from the course's footage folder (media.footage_dir)")
    if "__proxy_" in s.name:
        raise ValueError(f"{src} is a proxy: name the blurred source")
    p = _probe(s)
    x, y, w, h = crop or (0, TOP_CROP, p["w"], p["h"] - TOP_CROP)
    if y < TOP_CROP:
        raise ValueError(f"crop {crop}: the top {TOP_CROP} px of a browser recording must be cropped (y >= {TOP_CROP})")
    if any(v % 2 for v in (x, y, w, h)) or x < 0 or w <= 0 or h <= 0 or x + w > p["w"] or y + h > p["h"]:
        raise ValueError(f"crop {crop}: even numbers inside the {p['w']}x{p['h']} source")
    f0, f1 = round(t_in * FPS), round(t_out * FPS)
    if not 0 <= f0 < f1 or f1 / FPS > p["dur"] + 1e-6:
        raise ValueError(f"[{t_in}, {t_out}) is not inside the source's {p['dur']} s")
    pix = PIXELATE.get(s.name, [])
    name = f"{s.stem}__proxy_t{f0 / FPS:.2f}-{f1 / FPS:.2f}_crop{x}-{y}-{w}x{h}_{FPS}fps{f'_pix{len(pix)}' if pix else ''}.mp4"
    out = film / name
    meta = {"proxy": name, "source": s.name, "t_in": round(f0 / FPS, 4), "t_out": round(f1 / FPS, 4), "crop": [x, y, w, h],
            "size": [w, h], "source_size": [p["w"], p["h"]], "frames": f1 - f0, "fps": FPS, "pixelate": [list(r) for r in pix]}
    if not out.exists():
        part = film / (name[:-4] + ".part.mp4")
        g, last = [], "0:v:0"
        for i, (rx, ry, rw, rh) in enumerate(pix):   # each rectangle: crop it, shrink by the block, blow it back up
            b = PIX_BLOCK
            g.append(f"[{last}]split[m{i}][c{i}];[c{i}]crop={rw}:{rh}:{rx}:{ry},scale={max(1, rw // b)}:{max(1, rh // b)}:"
                     f"flags=area,scale={rw}:{rh}:flags=neighbor[p{i}];[m{i}][p{i}]overlay={rx}:{ry}[o{i}]")
            last = f"o{i}"
        g.append(f"[{last}]crop={w}:{h}:{x}:{y},fps={FPS},trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS,"
                 "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(s), "-filter_complex", ";".join(g), "-map", "[v]",
                        "-an", "-sn", "-dn", "-map_metadata", "-1",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-g", "10", "-keyint_min", "10",
                        "-sc_threshold", "0", "-bf", "0", "-movflags", "+faststart", str(part)], check=True)
        q = _probe(part)
        if q["frames"] != f1 - f0 or (q["w"], q["h"]) != (w, h):
            part.unlink()
            raise RuntimeError(f"{name}: made {q['frames']} frames at {q['w']}x{q['h']}, expected {f1 - f0} at {w}x{h}")
        part.rename(out)
        _log_proxy(film, meta)
    return meta


def _log_proxy(film, meta):
    """One row per proxy at the end of film/README.md, under its own heading (kept as the file's last section)."""
    import datetime
    readme = film / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# Footage for the films\n"
    if meta["proxy"] in text:
        return
    head = "## Proxies for HyperFrames"
    if head not in text:
        text = (text.rstrip("\n") + f"\n\n{head}\n\nMade by the course kit's `py/hfkit.py` `footage_proxy()` (a build's `P.footage(...)`) "
                "for `S.monitor`: crop, trim on the 30 fps grid, 30 fps constant, H.264 High yuv420p, a keyframe every 10 frames, "
                "no B-frames, BT.709, no audio, CRF 15. The blurred sources above are never changed; delete a proxy and rebuild "
                "to remake it. Never uploaded.\n\n| Proxy | From | In–out (s) | Crop x, y, w, h | Frames | Made |\n|---|---|---|---|---|---|")
    x, y, w, h = meta["crop"]
    pix = f" (+{len(meta['pixelate'])} pixelated: {', '.join(str(tuple(r)) for r in meta['pixelate'])})" if meta.get("pixelate") else ""
    row = (f"| {meta['proxy']} | {meta['source']} | {meta['t_in']:.2f}–{meta['t_out']:.2f} | {x}, {y}, {w}, {h}{pix} | "
           f"{meta['frames']} | {datetime.date.today().isoformat()} |")
    readme.write_text(text.rstrip("\n") + "\n" + row + "\n", encoding="utf-8")


# a detector run on the course's pictures (course.json media.detections; boxes in picture px)
DETECT = (COURSE / _MEDIA["detections"]) if (COURSE and _MEDIA["detections"]) else None


def detections(pid, min_score=0.5, path=None):
    """Every detection the run wrote for picture `pid` scoring at least `min_score`, highest first, as
    [{box, label, score}] for S.detectorBox / P.box (boxes in picture px as written). Draw all of them for the lowest
    threshold the scene shows (or say on screen that a subset is shown): never a hand-picked few as the run's output."""
    if path is None and DETECT is None:
        raise FileNotFoundError("no detector run: set course.json media.detections or pass path=")
    run = json.loads(Path(path or DETECT).read_text(encoding="utf-8"))
    run = run.get("detect", run)   # a run may be kept under a top-level "detect"
    d = run["pictures"][pid]["detections"]
    out = [{"box": x["box"], "label": x["label"], "score": x["score"]} for x in d if x["score"] >= min_score]
    return sorted(out, key=lambda x: -x["score"])


def det(pid, label, score, path=None):
    """One detection, picked by its label and its score as the run wrote it (4 places, e.g. det("N", "refrigerator",
    0.5447)): an error if there is not exactly one."""
    m = [x for x in detections(pid, 0, path) if x["label"] == label and abs(x["score"] - score) < 5e-5]
    if len(m) != 1:
        raise KeyError(f"{pid}: {len(m)} detections {label} {score}")
    return m[0]


class Scene:
    def __init__(self, group, rec, cues):
        self.g, self.rec = group, rec
        self.id = rec["id"]
        self.start = rec["start_f_in_group"]  # frame in the group project
        self.dur = rec["dur_f"]
        self.film_start = rec["start_f"]
        self.cues = {c["beat"]: c for c in cues}
        self.text = rec["clean_text"]
        self.times = rec["char_times_local"]
        self.speech_end = math.ceil(rec["speech_end_local"] * FPS)

    def cue(self, beat):
        """Scene-local frame of a storyboard beat (cues.json frame_local): the move lands ON this frame."""
        return self.cues[beat]["frame_local"]

    def cue_end(self, beat):
        """Scene-local frame where the quoted words of a beat end."""
        c = self.cues[beat]
        return int(math.floor((c["t_end"] - self.rec["start"]) * FPS))

    def word(self, text, after=None, nth=0):
        """Scene-local frame where `text` begins in this scene's narration (character times).
        after = a beat number: search from that cue's character onward; nth = the nth occurrence."""
        start = self.cues[after]["char"] if after else 0
        i = -1
        for _ in range(nth + 1):
            i = self.text.find(text, i + 1 if i >= 0 else start)
            if i < 0:
                raise KeyError(f"{self.id}: {text!r} not in narration after beat {after}")
        return int(math.floor(self.times[i] * FPS + 1e-6))

    def cue_table(self):
        return {f"b{b:02d}": c["frame_local"] for b, c in sorted(self.cues.items())}


class Project:
    """A HyperFrames project folder whose files are generated (never edited by hand)."""

    def __init__(self, folder, dur_f):
        self.dir, self.dur_f, self.hosts, self.scripts = Path(folder), dur_f, [], []

    def add_script(self, path):
        """Load a group's own script after the library (path relative to the project root, e.g. "assets/groupc.js").
        Its characters are included in the font subset by hfgroup."""
        if path not in self.scripts:
            self.scripts.append(path)

    def footage(self, src, t_in, t_out, crop=None, film=None):
        """A recording for S.monitor: its proxy (footage_proxy: cropped, trimmed, 30 fps, short GOP, made once
        beside the source) copied into this project as assets/film/<proxy>. Returns its meta for P.clip(...).
        film = another footage folder (default: course.json media.footage_dir)."""
        meta = footage_proxy(src, t_in, t_out, crop, film)
        d = self.dir / "assets/film"
        d.mkdir(parents=True, exist_ok=True)
        dst, made = d / meta["proxy"], Path(film or FILM) / meta["proxy"]
        if not dst.exists() or dst.stat().st_size != made.stat().st_size:
            shutil.copy2(made, dst)
        return dict(meta, src=f"assets/film/{meta['proxy']}")

    def still(self, src, crop=None, film=None):
        """A screenshot from the footage folder (course.json media.footage_dir, *.png) for S.monitor({still: ...}):
        cropped to (x, y, w, h) in the screenshot's px (default: all of it) and written to
        assets/film/<stem>__still_cropX-Y-WxH.png. Only files in that folder are taken. Returns {"src", "crop",
        "source"}: pass it as `still` in the monitor's options; rings and focus then take the screenshot's px, as with
        a clip."""
        from PIL import Image
        if film is None and FILM is None:
            raise FileNotFoundError("no footage folder: set course.json media.footage_dir or pass film=")
        s = Path(film or FILM) / Path(src).name
        if not s.exists():
            raise FileNotFoundError(f"{s} (stills come from the footage folder only)")
        im = Image.open(s).convert("RGB")
        x, y, w, h = crop or (0, 0, im.width, im.height)
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > im.width or y + h > im.height:
            raise ValueError(f"still {s.name}: crop {crop} outside {im.width}x{im.height}")
        d = self.dir / "assets/film"
        d.mkdir(parents=True, exist_ok=True)
        dst = d / f"{s.stem}__still_crop{x}-{y}-{w}x{h}.png"
        if not dst.exists() or dst.stat().st_mtime < s.stat().st_mtime:
            im.crop((x, y, x + w, y + h)).save(dst)
        return {"src": f"assets/film/{dst.name}", "crop": [x, y, w, h], "source": s.name}

    def clip(self, name, footage, at, frames=None, offset=0):
        """A footage clip for write_comp/write_scene(media=[...]) and S.monitor({film: name}): `footage` (P.footage(...))
        plays from scene-local frame `at` for `frames` frames (default: the rest of the proxy), starting `offset` frames
        into the proxy, one proxy frame per film frame. Its first and last frames are written as posters
        (assets/film/<proxy stem>.f<NNNN>.jpg, decoded BT.709) that the monitor shows before and after it plays."""
        total = footage["frames"]
        frames = total - offset if frames is None else frames
        if offset < 0 or frames <= 0 or offset + frames > total or at < 0:
            raise ValueError(f"clip {name}: offset {offset} + frames {frames} must fit the proxy's {total} frames; at >= 0")
        d, src = self.dir / "assets/film", self.dir / footage["src"]
        posters = {}
        for key, n in (("first", offset), ("last", offset + frames - 1)):
            jp = d / f"{footage['proxy'][:-4]}.f{n:04d}.jpg"
            if not jp.exists() or jp.stat().st_mtime < src.stat().st_mtime:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                                f"select=eq(n\\,{n}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
                                "-frames:v", "1", "-q:v", "2", str(jp)], check=True)
            posters[key] = f"assets/film/{jp.name}"
        return {"name": name, "src": footage["src"], "at": at, "frames": frames, "offset": offset, "crop": footage["crop"],
                "source": footage["source"], **posters}

    @staticmethod
    def _video(comp_id, m, dur):
        """The <video> of a clip. Its window opens a quarter frame before frame `at` (data-start) so every film frame n
        asks the decoder for proxy frame n − at + offset with a quarter frame to spare against rounding (snapshot times
        carry 4 decimals); at = 0 shifts the media start instead. The JS reads the data-dk-* attributes."""
        at, n, off = m["at"], m["frames"], m["offset"]
        if at + n > dur:
            raise ValueError(f"{comp_id}: clip {m['name']} runs to frame {at + n}, past the scene's {dur}")
        if at > 0:
            start, mstart, mdur = (at - 0.25) / FPS, off / FPS, n / FPS
        else:
            start, mstart, mdur = 0.0, (off + 0.25) / FPS, (n - 0.25) / FPS
        s10 = lambda v: (f"{math.floor(v * 1e10) / 1e10:.10f}".rstrip("0").rstrip(".") or "0")  # noqa: E731
        x, y, w, h = m["crop"]
        return (f'    <video id="{comp_id}-{m["name"]}" class="dk-film" src="{m["src"]}" muted playsinline preload="auto" '
                f'data-start="{s10(start)}" data-duration="{s10(mdur)}" data-media-start="{s10(mstart)}" '
                f'data-hf-media-start-basis="local" data-dk-at="{at}" data-dk-frames="{n}" data-dk-offset="{off}" '
                f'data-dk-crop="{x},{y},{w},{h}" data-dk-source="{m["source"]}" data-dk-first="{m["first"]}" '
                f'data-dk-last="{m["last"]}"></video>')

    def photos(self, ids, src_dir=None, width=None, quality=90):
        """Pictures (<photos folder>/<id>.png|jpg, course.json media.photos_dir, or src_dir) as
        assets/photos/<id>.jpg (`width` px wide when given; detector boxes stay in source px either way).
        A stand-in (openai-image without a key) keeps its note beside the copy, so deliver.py knows it.
        Returns {id: "assets/photos/<id>.jpg"}."""
        from PIL import Image
        if src_dir is None and PHOTOS is None:
            raise FileNotFoundError("no photos folder: set course.json media.photos_dir or pass src_dir=")
        src_dir = Path(src_dir or PHOTOS)
        d = self.dir / "assets/photos"
        d.mkdir(parents=True, exist_ok=True)
        out = {}
        for pid in ids:
            s = next((src_dir / f"{pid}{ext}" for ext in (".png", ".jpg", ".jpeg") if (src_dir / f"{pid}{ext}").exists()), None)
            if s is None:
                raise FileNotFoundError(f"{src_dir}/{pid}.png")
            dst = d / (f"{pid}-w{width}.jpg" if width else f"{pid}.jpg")
            stand_in, note = coursekit.stand_in_note(s), dst.with_name(dst.name + ".placeholder.txt")
            if not dst.exists() or dst.stat().st_mtime < s.stat().st_mtime \
                    or bool(stand_in) != bool(coursekit.stand_in_note(dst)):   # also a real picture older than the stand-in
                im = Image.open(s).convert("RGB")
                if width and im.width != width:
                    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
                im.save(dst, quality=quality)
                note.unlink(missing_ok=True)
                if stand_in:
                    note.write_text(f"Stand-in picture: a copy of {s}, which waits for the real one.\n"
                                    f"sha256: {coursekit.file_sha(dst)}\n", encoding="utf-8")
            out[pid] = f"assets/photos/{dst.name}"
        return out

    def write_comp(self, comp_id, start, dur, js, marks=(), cue=None, css="", hold=False, media=()):
        """One sub-composition file: skeleton + at most 3 review-beat markers + the scene's JS (frames local to it).
        marks = [(label, frame)]: snapshot --review shows that exact frame (its marker starts 9 frames earlier).
        hold=True marks the whole scene as a declared hold (data-hold) for the craft pass.
        media = [P.clip(...)]: footage the scene plays, written as static <video> elements (the engine times and
        decodes only media that is in the file; a video made by JS is mistimed in render) for S.monitor to take."""
        marks = [(lab, f) for lab, f in marks if 0 <= f < dur]
        if len(marks) > MAX_TIMED:
            raise ValueError(f"{comp_id}: {len(marks)} review beats; the engine allows {MAX_TIMED} timed elements per file "
                             "(hfgroup.py review shows every cue anyway: mark only the PEAK and the hardest moments)")
        lines = [f'    <i class="clip dk-beat" id="{comp_id}-bt{i:02d}" data-beat="{lab}" data-start="{secs(max(0, f - 9))}" '
                 f'data-duration="0.5"></i>' for i, (lab, f) in enumerate(marks)]
        if media:  # a 0 × 0 holder: S.monitor moves each video onto its glass
            lines += [f'    <div class="dk-abs" id="{comp_id}-media" style="width: 0; height: 0; overflow: hidden" data-layout-ignore>']
            lines += ["  " + self._video(comp_id, m, dur) for m in media] + ["    </div>"]
        html = f"""<template>
  <style>
{FONT_FACES}
#{comp_id}-root {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; overflow: hidden; background: #1F4E4A; }}
{css}
  </style>
  <div id="{comp_id}-root" data-composition-id="{comp_id}" data-width="{W}" data-height="{H}"{' data-hold' if hold else ''}>
{chr(10).join(lines)}
    <div class="dk-stage" id="{comp_id}-stage">
      <div class="dk-abs" id="{comp_id}-shake" style="width: {W}px; height: {H}px" data-layout-allow-overflow>
        <div class="dk-world" id="{comp_id}-world" data-layout-allow-overflow><div class="dk-mat" id="{comp_id}-mat" data-layout-ignore></div></div>
      </div>
      <div class="dk-hud" id="{comp_id}-hud"></div>
    </div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const S = Desk.scene("{comp_id}", tl, {{ dur: {dur} }});
      const CUE = {json.dumps(cue or {})};
{_indent(js.strip(), 6)}
      S.finish();
      window.__timelines["{comp_id}"] = tl;
    }})();
  </script>
</template>
"""
        out = self.dir / "compositions" / f"{comp_id}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        self.hosts.append({"id": comp_id, "start": start, "dur": dur})
        n = html.count("\n")
        if n > 290:
            print(f"warning: {out.name} has {n} lines (lint caps a file at 300): move helpers into a group script (add_script)")
        return out

    def write_index(self, title, audio="assets/narration.wav"):
        hosts = []
        for i, h in enumerate(self.hosts):
            hosts.append(f'  <div id="{h["id"]}" data-composition-id="{h["id"]}" data-composition-src="compositions/{h["id"]}.html" '
                         f'data-start="{secs(h["start"])}" data-duration="{secs(h["dur"])}" data-track-index="{i + 1}" '
                         f'data-width="{W}" data-height="{H}" style="z-index: {i + 1}"></div>')
        scripts = "\n".join([f'<script src="{LIBDIR}/{f}"></script>' for f in LIB[:1]] + [f'<script src="{METRICS}"></script>']
                            + [f'<script src="{LIBDIR}/{f}"></script>' for f in LIB[1:]] + [f'<script src="{p}"></script>' for p in self.scripts])
        aud = (f'  <audio id="narration" src="{audio}" data-start="0" data-duration="{secs(self.dur_f)}" '
               f'data-track-index="{len(hosts) + 1}" data-volume="1"></audio>') if audio else ""
        html = f"""<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{title}</title>
{scripts}
<link rel="stylesheet" href="{LIBDIR}/desk.css" />
<style>
{FONT_FACES}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #1F4E4A; }}
#root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #1F4E4A; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{secs(self.dur_f)}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(hosts)}
{aud}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
        (self.dir / "index.html").write_text(html, encoding="utf-8")


class Group(Project):
    def __init__(self, unit, gid):
        self.unit, self.gid = unit, gid
        self.unit_dir = COURSE / unit
        tl = json.loads((self.unit_dir / "work/timeline.json").read_text(encoding="utf-8"))
        cues = json.loads((self.unit_dir / "work/cues.json").read_text(encoding="utf-8"))
        grp = next(g for g in tl["groups"] if g["id"] == gid)
        super().__init__(self.unit_dir / "hf" / gid, grp["dur_f"])
        self.tl, self.start_f = tl, grp["start_f"]
        self.scenes = {}
        for rec in tl["scenes"]:
            if rec["group"] == gid:
                self.scenes[rec["id"]] = Scene(self, rec, [c for c in cues if c["scene"] == rec["id"]])
        self.events = []

    def scene(self, sid):
        return self.scenes[sid]

    def write_scene(self, comp_id, sid, js, start=None, dur=None, css="", key=(), hold=False, media=()):
        """One sub-composition for a scene (or a part of it: pass start/dur in group frames).
        CUE.bNN in the JS is the scene's cue frame, made local to this file. key = up to 3 beat numbers whose frames
        get a data-beat marker (the PEAK, the hardest landing); hfgroup.py review shows every cue regardless.
        media = [P.clip(name, F, at)] with `at` a scene-local frame (e.g. sc.cue(4)) — see write_comp."""
        sc = self.scenes[sid]
        start = sc.start if start is None else start
        dur = sc.dur if dur is None else dur
        off = start - sc.start
        marks = [(f"{sid}-b{b:02d}", sc.cue(b) - off) for b in key]
        cue = {k: v - off for k, v in sc.cue_table().items()}
        return self.write_comp(comp_id, start, dur, js, marks=marks, cue=cue, css=css, hold=hold, media=media)

    def write_index(self, title=None, audio="assets/narration.wav"):
        super().write_index(title or f"{self.unit} · group {self.gid}", audio)

    # ------------------------------------------------------------------ sound events
    def sfx(self, sid, frame, kind, note):
        """A visible event a sound effect should land on (scene-local frame → film seconds)."""
        assert kind in SFX_KINDS, f"{kind} is not one of {sorted(SFX_KINDS)}"
        sc = self.scenes[sid]
        self.events.append({"t": round((sc.film_start + frame) / FPS, 3), "kind": kind, "note": note, "scene": sid})

    def write_sfx(self):
        ev = sorted(self.events, key=lambda e: e["t"])
        p = self.unit_dir / "work" / f"sfx-events-{self.gid}.json"
        p.write_text(json.dumps(ev, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return p

    def write_handoff(self, data):
        (self.dir / "handoff.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _indent(s, n):
    pad = " " * n
    return "\n".join(pad + ln if ln.strip() else ln for ln in s.splitlines())
