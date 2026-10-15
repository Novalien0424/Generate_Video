"""Shared helpers for the render-to-real harness: project config, shots, frame maths, JSON, ffmpeg.

Python 3.10+ stdlib only. Frame ranges are half-open [a, b). All times on the project clock are seconds;
they become frames only through fi() so every stage rounds the same way.
"""
import datetime as _dt
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = SKILL_DIR / "models"            # R2R_MODELS_DIR (tests) adds a folder searched first, read per call


class Stop(Exception):
    """A deliberate stop with a message meant for the user (bad input, unsafe action, failed check)."""


def require(cond, msg):
    if not cond:
        raise Stop(msg)


def now():
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, value):
    """Atomic write; never leaves a half-written state file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(value, fh, ensure_ascii=False, indent=2, allow_nan=False)
        fh.write("\n")
    os.replace(tmp, path)
    return path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------- project

class Project:
    """restyle.json plus everything it points at. Paths in the config are relative to the config file."""

    def __init__(self, config_path):
        self.config_path = Path(config_path).expanduser().resolve()
        require(self.config_path.is_file(), f"No project config at {self.config_path}")
        self.root = self.config_path.parent
        self.cfg = read_json(self.config_path)
        self.fps = int(self.cfg["fps"])
        self.width, self.height = int(self.cfg["width"]), int(self.cfg["height"])
        self.bible = read_json(self.path("bible"))

    def path(self, key, **fmt):
        value = self.cfg["paths"][key].format(**fmt)
        return (self.root / Path(value).expanduser()).resolve()

    def work(self, *parts):
        """Harness working area inside the project's restyle folder."""
        p = self.root.joinpath(*parts)
        return p

    def fi(self, t):
        return int(round(float(t) * self.fps))

    def shots(self):
        """Shots in film order with frame bookkeeping from the renderer's meta files.

        n          : frames in the cut
        cut_first  : render frame number of the first cut frame (inclusive)
        pre, post  : handle frames actually on disk before / after the cut
        song_a/b   : half-open range on the song clock, in frames
        """
        out = []
        for s in read_json(self.path("shotlist"))["shots"]:
            sid = s["id"]
            meta = read_json(self.path("meta", id=sid))
            frames_dir = self.path("frames", id=sid)
            have = sorted(int(p.stem[2:]) for p in frames_dir.glob("f_*.png")) if frames_dir.is_dir() else []
            n = self.fi(s["end"]) - self.fi(s["start"])
            require(meta["n"] == n, f"{sid}: meta n={meta['n']} but the shot list says {n} frames")
            cut_first, cut_last = meta["cut_first"], meta["cut_last"]
            pre = post = 0
            if have:
                require(all(f in set(have) for f in range(cut_first, cut_last + 1)),
                        f"{sid}: cut frames missing on disk")
                hs = set(have)
                while cut_first - pre - 1 in hs:
                    pre += 1
                while cut_last + post + 1 in hs:
                    post += 1
            bshot = self.bible.get("shots", {}).get(sid, {})
            out.append({
                "id": sid, "start": s["start"], "end": s["end"], "n": n,
                "song_a": self.fi(s["start"]), "song_b": self.fi(s["end"]),
                "cut_first": cut_first, "pre": pre, "post": post, "frames_dir": str(frames_dir),
                "location": s["location"], "characters": list(s.get("characters", [])),
                "transition_in": str(s.get("transition_in", "cut")), "sing": s.get("sing", "none"),
                "shot": s, "looks": looks_for(self.bible, sid, s.get("characters", [])),
                "flags": list(bshot.get("flags", [])), "group": bshot.get("group"),
            })
        return out


def looks_for(bible, sid, characters):
    """character -> look id for this shot. A look may be a list when it changes inside the shot."""
    over = bible.get("shots", {}).get(sid, {}).get("looks", {})
    looks = {}
    for c in characters:
        if c in over:
            looks[c] = over[c]
            continue
        rule = bible["characters"][c].get("look_by_shot")
        if rule:
            looks[c] = next(r["look"] for r in rule if sid in r["shots"] or "*" in r["shots"])
        else:
            looks[c] = bible["characters"][c]["look"]
    for c, v in over.items():          # a look can be forced for someone the shot list omits
        looks.setdefault(c, v)
    return looks


def transition_kind(text):
    t = str(text).lower()
    for k in ("match_cut", "dissolve", "fade", "whip_blur", "flash", "zoom", "dip"):
        if k in t:
            return k
    return "cut"


def load_profile(model_id):
    extra = os.environ.get("R2R_MODELS_DIR")
    th = os.environ.get("R2R_FAL_TEST_HOST", "")
    if extra and th.split(":")[0] not in ("127.0.0.1", "localhost"):
        extra = None                          # never let a stray override reprice real quotes
    dirs = ([Path(extra)] if extra else []) + [MODELS_DIR]
    p = next((d / f"{model_id}.json" for d in dirs if (d / f"{model_id}.json").is_file()), None)
    require(p, f"No model profile {model_id} in {', '.join(str(d) for d in dirs)}")
    prof = read_json(p)
    prof["_path"] = str(p)
    return prof


# ---------------------------------------------------------------- ffmpeg

def have_tool(name):
    return shutil.which(name) is not None


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise Stop(f"{Path(str(cmd[0])).name} failed: {(r.stderr or r.stdout).strip()[-1500:]}")
    return r


def probe(path):
    """Video facts the harness relies on, read with ffprobe (never assumed)."""
    r = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames,codec_name,pix_fmt:format=duration,size",
             "-of", "json", path])
    d = json.loads(r.stdout)
    st, fm = d["streams"][0], d["format"]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    a = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name",
             "-of", "csv=p=0", path]).stdout.strip()
    return {"width": int(st["width"]), "height": int(st["height"]), "fps": num / den, "fps_str": st["r_frame_rate"],
            "frames": int(st.get("nb_read_frames") or 0), "duration": float(fm.get("duration") or 0),
            "bytes": int(fm.get("size") or 0), "codec": st.get("codec_name"), "pix_fmt": st.get("pix_fmt"),
            "audio": bool(a)}
