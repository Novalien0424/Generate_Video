"""hfkit — what a group's build.py imports to turn the narration clock into HyperFrames files.

    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared/py"))
    import hfkit
    G = hfkit.Group("ch01", "A")            # reads <unit>/work/timeline.json + cues.json
    G.scene("S01").cue(2)                   # scene-local frame of beat 2 (from cues.json)
    G.scene("S03").word("記下來")           # scene-local frame where those words begin (char times)
    G.write_scene("s01", "S01", js)         # compositions/s01.html, one sub-composition per scene
    G.write_index([...hosts...])            # index.html with every host + the narration slice
    G.sfx(...); G.write_sfx()               # <unit>/work/sfx-events-<G>.json (film seconds)

Times: every JS call in a scene file takes SCENE-LOCAL FRAMES. Host starts/durations are written as
seconds floored to 10 decimals so frame n (= n/30 s) always falls inside the right scene.
Nothing here is edited per scene: scene-specific code lives in the group's build.py.
"""
import json
import math
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]  # videos/cloud-course
FPS = 30
W, H = 1920, 1080
FONT_FACES = (
    '@font-face { font-family: "NotoTC"; font-weight: 500; src: url("assets/fonts/NotoTC-Medium.otf") format("opentype"); }\n'
    '@font-face { font-family: "NotoTC"; font-weight: 700; src: url("assets/fonts/NotoTC-Bold.otf") format("opentype"); }\n'
    '@font-face { font-family: "NotoTC"; font-weight: 900; src: url("assets/fonts/NotoTC-Black.otf") format("opentype"); }'
)
LIB = ["gsap.min.js", "bobo-core.js", "bobo-art.js", "bobo-cast.js"]
# The Vortex by VIVOTEK corner mark (TREATMENT.md, Brand): the official lockup file, drawn as it is with <img>,
# 40 px high, 40 px from the right and bottom edges, on a plain canvas tab filling the bottom-right 290 x 120 px.
# Static: present from the scene's first frame, never animated; above the world, below every card (z 12).
BRAND_HTML = ('    <div class="bb-brand"><img class="bb-brand-logo" src="assets/bobo/vortexcloud-logo.svg" '
              'alt="Vortex by VIVOTEK" width="209.32" height="40"></div>')


def secs(frames):
    """Seconds for a whole frame count, floored at 10 decimals (never past the frame boundary)."""
    v = math.floor(frames / FPS * 1e10) / 1e10
    s = f"{v:.10f}".rstrip("0").rstrip(".")
    return s or "0"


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
        """Scene-local frame of a storyboard beat (cues.json frame_local)."""
        return self.cues[beat]["frame_local"]

    def cue_end(self, beat):
        c = self.cues[beat]
        return int(math.floor((c["t_end"] - self.rec["start"]) * FPS))

    def word(self, text, after=None, nth=0):
        """Scene-local frame where `text` begins in this scene's narration (character times).
        after = a beat number: search from that cue's character onward."""
        start = self.cues[after]["char"] if after else 0
        i = -1
        for _ in range(nth + 1):
            i = self.text.find(text, i + 1 if i >= 0 else start)
            if i < 0:
                raise KeyError(f"{self.id}: {text!r} not in narration after beat {after}")
        # timeline.py guarantees one char time per character of clean_text (verify() checks it)
        return int(math.floor(self.times[i] * FPS + 1e-6))

    def cue_table(self):
        return {f"b{b:02d}": c["frame_local"] for b, c in sorted(self.cues.items())}


class Project:
    """A HyperFrames project folder whose files are generated (never edited by hand)."""

    def __init__(self, folder, dur_f):
        self.dir, self.dur_f, self.hosts, self.scripts = Path(folder), dur_f, [], []

    def add_script(self, path):
        """Load a group's own script after the library (path relative to the project root, e.g.
        "assets/groupc.js"). Its characters are included in the font subset by hfgroup."""
        if path not in self.scripts:
            self.scripts.append(path)

    def write_comp(self, comp_id, start, dur, js, marks=(), cue=None, css="", bg="#FAFAF7", brand=True):
        """One sub-composition file: skeleton + beat markers + JS (frames local to this file).
        marks = [(label, frame)]: a review beat whose snapshot (start + 0.3 s) lands ON that frame.
        brand=False leaves out the Vortex corner mark (every scene carries it by default)."""
        # snapshot --review samples a beat at its start + 0.25 s: start 7.5 frames early so the sheet shows the cue frame
        lines = [f'    <i class="clip beat" id="{comp_id}-bt{i:02d}" data-beat="{lab}" data-start="{secs(max(0, f - 7.5))}" '
                 f'data-duration="0.5"></i>' for i, (lab, f) in enumerate(marks) if 0 <= f < dur]
        html = f"""<template>
  <style>
{FONT_FACES}
#root {{ position: absolute; inset: 0; overflow: hidden; background: {bg}; font-family: "NotoTC", sans-serif; color: #111827;
  -webkit-font-smoothing: antialiased; font-variant-numeric: tabular-nums; }}
{css}
  </style>
  <div id="root" data-composition-id="{comp_id}" data-width="{W}" data-height="{H}">
{chr(10).join(lines)}
    <div class="bb-stage" id="{comp_id}-stage" style="background: {bg}">
      <div class="bb-screen" id="{comp_id}-screen"><div class="bb-cam" id="{comp_id}-cam" data-layout-allow-overflow></div></div>
{BRAND_HTML if brand else ""}
      <div class="bb-top" id="{comp_id}-top"></div>
      <div class="bb-hud" id="{comp_id}-hud"></div>
    </div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const S = Bobo.scene("{comp_id}", tl, {{ dur: {dur} }});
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
        n = html.count("\n") - html.split("<style>")[1].split("</style>")[0].count("\n")
        if n > 290:
            print(f"warning: {out.name} has {n} structural lines (lint caps at 300): split it")
        return out

    def write_index(self, title, audio="assets/narration.wav"):
        hosts = []
        for i, h in enumerate(self.hosts):
            hosts.append(f'  <div id="{h["id"]}" data-composition-id="{h["id"]}" data-composition-src="compositions/{h["id"]}.html" '
                         f'data-start="{secs(h["start"])}" data-duration="{secs(h["dur"])}" data-track-index="{i + 1}" '
                         f'data-width="{W}" data-height="{H}" style="z-index: {i + 1}"></div>')
        scripts = "\n".join([f'<script src="assets/bobo/{f}"></script>' for f in LIB] + [f'<script src="{p}"></script>' for p in self.scripts])
        aud = (f'  <audio id="narration" src="{audio}" data-start="0" data-duration="{secs(self.dur_f)}" '
               f'data-track-index="{len(hosts) + 1}" data-volume="1"></audio>') if audio else ""
        html = f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{title}</title>
{scripts}
<link rel="stylesheet" href="assets/bobo/bobo.css" />
<style>
{FONT_FACES}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #FAFAF7; }}
#root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #FAFAF7; font-family: "NotoTC", sans-serif; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{secs(self.dur_f)}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(hosts)}
{aud}
</div>
<script>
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

    def write_scene(self, comp_id, sid, js, start=None, dur=None, css="", beats=True, bg="#FAFAF7", brand=True):
        """One sub-composition for a scene (or a part of it: pass start/dur in group frames).
        CUE.bNN in the JS is the scene's cue frame, made local to this file.
        brand=False: no Vortex corner mark in this file (the default puts it in every scene)."""
        sc = self.scenes[sid]
        start = sc.start if start is None else start
        dur = sc.dur if dur is None else dur
        off = start - sc.start
        marks = [(f"{sid}-b{b:02d}", c["frame_local"] - off) for b, c in sorted(sc.cues.items())] if beats else []
        cue = {k: v - off for k, v in sc.cue_table().items()}
        return self.write_comp(comp_id, start, dur, js, marks=marks, cue=cue, css=css, bg=bg, brand=brand)

    # ------------------------------------------------------------------ sound events
    def sfx(self, sid, frame, kind, note):
        """A visible event a sound effect should land on (scene-local frame → film seconds)."""
        assert kind in SFX_KINDS, kind
        sc = self.scenes[sid]
        self.events.append({"t": round((sc.film_start + frame) / FPS, 3), "kind": kind, "note": note, "scene": sid})

    def write_sfx(self):
        ev = sorted(self.events, key=lambda e: e["t"])
        p = self.unit_dir / "work" / f"sfx-events-{self.gid}.json"
        p.write_text(json.dumps(ev, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return p

    def write_handoff(self, data):
        (self.dir / "handoff.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


SFX_KINDS = {"flap", "chime", "tap", "tick", "step", "stamp", "pop", "whoosh", "confirm", "delay", "strike", "slide", "write"}


def _indent(s, n):
    pad = " " * n
    return "\n".join(pad + ln if ln.strip() else ln for ln in s.splitlines())
