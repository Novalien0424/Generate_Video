#!/usr/bin/env python3
"""publish-course site: one static folder that plays a course's unlisted YouTube videos. Stdlib only;
needs ffmpeg and ffprobe on PATH.

  site.py build MANIFEST --out DIR [--state F] [--strict] [--no-posters] [--only-current]
                [--keep-from OLD_SITE --keep KEY[,KEY…]]
      DIR/index.html (assets/template.html with the course data inlined), DIR/posters/<key>.jpg
      (1280 px wide, JPEG q 3, from `poster_at` seconds: episode, else track, else 3.0; one file for the
      player and the list), DIR/posters/posters.json (what each poster was taken from: film size and
      mtime, poster_at, width; a poster is remade when any of these changes), DIR/text/<key>.txt (transcript, UTF-8 with a BOM so a server that sends no charset still
      shows it right) and DIR/text/<key>.srt (captions, UTF-8), and for each subtitle language
      DIR/text/<key>.<lang>.txt (BOM) and DIR/text/<key>.<lang>.srt. Episode key = <track key>-<n, 2 digits>.
      Video ids come from the uploader's state file, <manifest without .json>.state.json beside the
      manifest: {"episodes": {"zh-01": {"videoId": "..."}}}. An episode without an id is shown as
      coming soon; --strict refuses to build while any is missing. Files in posters/ and text/ that no
      longer belong to an episode are removed (posters.json stays); nothing else in DIR is touched. The page holds no local
      path or source file name (the build refuses to write one that does).
      --keep-from OLD_SITE --keep KEY[,KEY…] (both or neither; --keep may repeat): the named episodes
      stay as OLD_SITE, an earlier build of this page (DIR itself is fine), shows them, for an old
      video still on the page while its local film and text have moved on. Their seconds, poster,
      transcript, captions and subtitle files come from OLD_SITE's page data and are copied from
      there, with the poster's posters.json entry; their local film, caption and transcript files
      are not read (they may be missing). Number and titles still come from the manifest, the video
      id from the state. Refused before anything is written when a key is not in the manifest or
      not in OLD_SITE's data, OLD_SITE has no readable data, or a file its data names is missing.
      --only-current: an episode keeps its video id only when the checksum recorded with the upload is
      the one of the manifest's film now; every other episode is shown as coming soon and the log says
      why. For a course whose uploads take several days: the page never plays an older version. The
      state file is only read. Episodes named by --keep are left as they are.
  site.py check DIR
      The data parses and has the agreed shape, every poster and text file it names exists, the page
      asks no host but www.youtube.com (the player at /embed/, after a click, and links to /watch),
      no http://, no local path, CSP hashes match. Exit 1 with the list.
  site.py serve DIR [--port 8765] [--password X]
      Local preview on 127.0.0.1; with --password, HTTP Basic sign-in (any user name) like the server.
      Exit 1 when anything on this computer already answers on that port.

Manifest: {"slug", "track_switch"?, "tracks": [{"key", "label", "lang", "course_title", "tagline"?,
"episode_label" ("第{n}集"), "poster_at"?, "caption_label"?, "subtitles"?, "parts"?, "episodes": [{"n", "title", "video"?,
"captions"?, "transcript"?, "poster_at"?, "summary"?, "subtitles"?}]}]}; relative paths are read from the manifest's folder;
unknown keys are ignored.
Subtitles (optional; one film with captions in more languages): a track's "subtitles" is
[{"lang", "label", "course_title"?, "tagline"?, "episode_label"?}] (caption_name is yt.py's), an
episode's is {lang: {"title"?, "captions"?, "transcript"?}}; an episode may lack a language. The
page then shows a caption-language switch (the track's label first, then each subtitle label); a
subtitle language takes its titles and labels from these entries (the track's when one is missing;
episode_label defaults to "Episode {n}", or "第{n}集" for zh), the page's own words follow it when
the template has them (zh, en), links go to that language's files, and the player opens with that
language's captions on (cc_load_policy=1&cc_lang_pref=<lang>&hl=<lang>).
Page data (the deploy tool reads it): <script id="course-data" type="application/json"> holding
{"slug", "track_switch"?: {"zh"?, "en"?}, "tracks": [{"key", "label", "lang", "course_title", "tagline",
"episode_label", "caption_label"?, "subtitles"?: [{"lang", "label", "course_title", "tagline", "episode_label"}], "episodes":
[{"key", "n", "title", "seconds", "videoId", "poster", "transcript", "captions",
"subtitles"?: {lang: {"title", "transcript", "captions"}}}]}]}, paths relative to index.html, a
missing title, tagline or file as null, "<" written as \\u003c. Without subtitles neither key is
written and the page is the same as before subtitles existed.
Tracks that are not languages (seasons of one course, say; optional): the manifest's
"track_switch": {"zh": "季別", "en": "Season"} names the track switch (default 語言 / Language; one
of the two is enough, the other falls back to it) and turns the page's words that call a track a
language neutral ("這裡還沒有影片。" for "這個語言還沒有影片。"); a track's "caption_label" ("中文")
is its own language's button in the caption switch (default: the track's "label"). Tracks may share
a "lang": ?lang=<code> and the browser's language pick the first track of that language, a saved
choice of another track of the same language or an episode link (#s2-03) still wins, and changing
to a track of the same language starts it at its first unwatched episode instead of the same
number. The page data then carries "track_switch" and "caption_label" as given; a manifest
without either builds the same page as before they existed (apart from later template changes).
A short line under each track's name (optional): a track's "blurb" ("第一季・給業務與 PM") is shown
under its "label" in the track switch, always visible (a phone has no hover, so a tooltip alone
would hide it there); the track's "tagline" is the button's tooltip. A subtitle language may give
its own "track_label" and "blurb" in the track's "subtitles" entry; the buttons then read in the
caption language. The page data carries these keys only when the manifest gives them.
A season listed before all its films exist (optional; example in
references/manifest-and-page.md, "Listing a season before all its films exist"):
  no film yet: an episode without "video" is listed in its place as coming soon, with a title card
      drawn by the page instead of a poster and no length, transcript or caption files (those keys
      are not read). The season's line then counts the films listed and the ones online. An id the
      state still records for it (an older film) is never put on the page; the log says so. --strict
      refuses such an episode, and so does --keep.
  "parts" (track): [{"from": 1, "title": "…", "subtitles"?: {lang: {"title"}}}]: a heading before
      the episode numbered "from", with the part's number and how many episodes it holds (up to the
      next part, in list order).
  "summary" (episode, and in its "subtitles" entry per language): one line under the title of the
      episode shown, and in the list where the tiles have room for it.
  With any of them the coming-soon tiles can be opened too. Page data, only where given: "noFilm":
  true and "summary" on an episode, "summary" in its subtitles, "parts" on a track.
"""
import argparse
import base64
import errno
import hashlib
import hmac
import html
import http.server
import json
import os
import re
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

SKILL = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL / "assets" / "template.html"
POSTER_WIDTH = 1280
POSTER_QUALITY = 3  # ffmpeg -q:v; flat-colour 1280x720 frames measured 70-97 KB
POSTER_RECORD = "posters.json"
DEFAULT_POSTER_AT = 3.0
# Not www.youtube-nocookie.com: that domain never sees the viewer's YouTube sign-in, so a signed-in
# viewer still gets YouTube's "Sign in to confirm you're not a bot" check (2026-12-10).
EMBED_HOST = "www.youtube.com"
WATCH_HOST = "www.youtube.com"
ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
TRACK_KEY_RE = re.compile(r"^[A-Za-z0-9_]+$")
LANG_RE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*")  # en, zh-TW: also part of a file name
DATA_RE = re.compile(r'<script id="course-data" type="application/json">(.*?)</script>', re.S)
DRIVE_HINT = ("run through skills/opus-video-pipeline/scripts/drive_run.py "
              "or point the manifest at a local copy")
BOM = b"\xef\xbb\xbf"


class BuildError(Exception):
    pass


def deadlock(path, text=""):
    """The one-line error for an uncached Google Drive file read from an SSH session (EDEADLK)."""
    return BuildError(f"cannot read {path}: Resource deadlock avoided (errno {errno.EDEADLK}); {DRIVE_HINT}")


def read_bytes(path):
    try:
        return Path(path).read_bytes()
    except OSError as e:
        if e.errno == errno.EDEADLK:
            raise deadlock(path)
        raise BuildError(f"cannot read {path}: {e.strerror or e}")


def run_tool(cmd, path):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        raise BuildError(f"{cmd[0]} is not on PATH")
    if r.returncode != 0 and "Resource deadlock avoided" in r.stderr:
        raise deadlock(path)
    return r


def load_json(path, what):
    try:
        return json.loads(read_bytes(path).decode("utf-8-sig"))
    except FileNotFoundError:
        raise BuildError(f"{what} not found: {path}")
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise BuildError(f"{what} is not valid UTF-8 JSON: {path} ({e})")


def state_path_for(manifest):
    name = manifest.name[:-5] if manifest.name.endswith(".json") else manifest.name
    return manifest.with_name(name + ".state.json")


def ep_key(track_key, n):
    return f"{track_key}-{n:02d}"


def as_seconds(v, what, problems):
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
        problems.append(f"{what}: poster_at must be a number of seconds")
        return None
    return float(v)


def read_inputs(manifest, state_file, frozen=()):
    """Validate the manifest and state; return (course, problems, notes) without touching the output.
    Episodes whose key is in `frozen` (--keep) read no local file: their paths come back as None."""
    m = load_json(manifest, "manifest")
    problems, notes = [], []
    if not isinstance(m, dict) or not isinstance(m.get("tracks"), list) or not m["tracks"]:
        raise BuildError(f"manifest needs a non-empty 'tracks' list: {manifest}")
    ids = {}
    if state_file.exists():
        st = load_json(state_file, "state file")
        eps = st.get("episodes") if isinstance(st, dict) else None
        if not isinstance(eps, dict):
            raise BuildError(f"state file has no 'episodes' object: {state_file}")
        for k, v in eps.items():
            vid = v.get("videoId") if isinstance(v, dict) else None
            if vid:
                if not isinstance(vid, str) or not ID_RE.match(vid):
                    problems.append(f"state: {k} videoId {vid!r} is not an 11-character YouTube id")
                else:
                    ids[k] = vid
    else:
        notes.append(f"no state file at {state_file}: every episode is shown as coming soon")
    base = manifest.parent

    def src(e, field, where):
        v = e.get(field)
        if v in (None, ""):
            return None
        if not isinstance(v, str):
            problems.append(f"{where}: {field} must be a path")
            return None
        p = Path(os.path.expanduser(v))
        p = p if p.is_absolute() else (base / p)
        try:
            ok = p.is_file()
        except OSError as err:
            if err.errno == errno.EDEADLK:
                problems.append(str(deadlock(p)))
                return None
            ok = False
        if not ok:
            problems.append(f"{where}: {field} not found: {p}")
            return None
        return p.resolve()

    def no_src(e, field, where):
        return None

    slug = m.get("slug") if isinstance(m.get("slug"), str) and m.get("slug") else "course"
    switch = read_track_switch(m, problems) if "track_switch" in m else None
    tracks, seen_tracks, seen, hidden = [], set(), set(), []
    for ti, t in enumerate(m["tracks"]):
        if not isinstance(t, dict):
            problems.append(f"track {ti + 1}: not an object")
            continue
        tk = t.get("key")
        if not isinstance(tk, str) or not TRACK_KEY_RE.match(tk):
            problems.append(f"track {ti + 1}: key must be letters, digits or _ (got {tk!r})")
            continue
        if tk in seen_tracks:
            problems.append(f"track {tk}: key used twice")
            continue
        seen_tracks.add(tk)
        for f in ("label", "lang", "course_title"):
            if not isinstance(t.get(f), str) or not t[f].strip():
                problems.append(f"track {tk}: {f} is required")
        lang = t.get("lang") if isinstance(t.get("lang"), str) else ""
        label = t.get("episode_label")
        if not isinstance(label, str) or not label.strip():
            label = "第{n}集" if lang.lower().startswith("zh") else "Episode {n}"
        tagline = t.get("tagline") if isinstance(t.get("tagline"), str) and t["tagline"].strip() else None
        cc_label = t.get("caption_label")
        if cc_label is not None and (not isinstance(cc_label, str) or not cc_label.strip()):
            problems.append(f"track {tk}: caption_label must be text (the caption switch shows it)")
            cc_label = None
        blurb = t.get("blurb")
        if blurb is not None and (not isinstance(blurb, str) or not blurb.strip()):
            problems.append(f"track {tk}: blurb must be text (the track switch shows it under the label)")
            blurb = None
        t_at = as_seconds(t.get("poster_at"), f"track {tk}", problems)
        subs = read_subtitles(t, tk, lang.strip(), problems) if "subtitles" in t else None
        sub_langs = [s["lang"] for s in subs or []]
        eps = t.get("episodes", [])
        if not isinstance(eps, list):
            problems.append(f"track {tk}: episodes must be a list")
            eps = []
        out_eps = []
        for e in eps:
            if not isinstance(e, dict):
                problems.append(f"track {tk}: an episode is not an object")
                continue
            n = e.get("n")
            if isinstance(n, bool) or not isinstance(n, int) or n < 1:
                problems.append(f"track {tk}: episode number must be a whole number from 1 (got {n!r})")
                continue
            key = ep_key(tk, n)
            if key in seen:
                problems.append(f"{key}: listed twice")
                continue
            seen.add(key)
            title = e.get("title")
            if not isinstance(title, str) or not title.strip():
                problems.append(f"{key}: title is required")
                title = ""
            at = as_seconds(e.get("poster_at"), key, problems)
            no_film = e.get("video") in (None, "")
            fsrc = no_src if key in frozen or no_film else src
            out_eps.append({
                "key": key, "n": n, "title": title.strip(),
                "video": fsrc(e, "video", key), "captions": fsrc(e, "captions", key),
                "transcript": fsrc(e, "transcript", key),
                "poster_at": at if at is not None else (t_at if t_at is not None else DEFAULT_POSTER_AT),
                "videoId": None if no_film else ids.get(key),
            })
            if no_film:
                out_eps[-1]["noFilm"] = True
                if key in ids:
                    hidden.append(key)
            if "summary" in e:
                out_eps[-1]["summary"] = text_or_problem(e["summary"], f"{key}: summary", problems)
            if subs is not None or "subtitles" in e:
                out_eps[-1]["subtitles"] = read_episode_subtitles(e, key, tk, sub_langs, fsrc, problems)
        track = {"key": tk, "label": (t.get("label") or "").strip(), "lang": lang.strip(),
                 "course_title": (t.get("course_title") or "").strip(), "tagline": tagline,
                 "episode_label": label, "episodes": out_eps}
        if subs is not None:
            track["subtitles"] = subs
        if "parts" in t:
            track["parts"] = read_parts(t["parts"], tk, [e["n"] for e in out_eps], sub_langs, problems)
        if blurb is not None:
            track["blurb"] = blurb.strip()
        if cc_label is not None:
            track["caption_label"] = cc_label.strip()
            if not subs:
                notes.append(f"track {tk}: caption_label is shown only beside subtitles; it has none")
        tracks.append(track)
    extra = sorted(set(ids) - seen)
    if extra:
        notes.append("state has ids for episodes not in the manifest: " + ", ".join(extra))
    if hidden:
        notes.append("no film in the manifest, so shown as coming soon and the video id the state records "
                     "is left off the page: " + ", ".join(hidden))
    by_lang = {}
    for t in tracks:
        by_lang.setdefault(t["lang"].lower(), []).append(t["key"])
    shared = [keys for keys in by_lang.values() if len(keys) > 1]
    if shared and switch is None:
        notes.append("tracks " + "; ".join(", ".join(k) for k in shared) + " share a language, and the "
                     "track switch is still named 語言 / Language: name it with \"track_switch\"")
    course = {"slug": slug, "tracks": tracks}
    if switch is not None:
        course["track_switch"] = switch
    return course, problems, notes


SWITCH_UI = ("zh", "en")   # the page's own words exist in these languages
SWITCH_TEXTS = ("track_label", "blurb")   # a subtitle language's own words for its track's switch button


def text_or_problem(v, where, problems):
    if isinstance(v, str) and v.strip():
        return v.strip()
    problems.append(f"{where} must be text")
    return ""


def read_parts(raw, tk, numbers, langs, problems):
    """Track "parts": [{"from", "title", "subtitles"?: {lang: {"title"}}}], in the order of the
    episode list; `numbers` are the track's episode numbers in that order."""
    if not isinstance(raw, list) or not raw:
        problems.append(f'track {tk}: parts must be a list such as [{{"from": 1, "title": "…"}}]')
        return []
    out, last = [], -1
    for i, p in enumerate(raw):
        where = f"track {tk}: parts[{i}]"
        if not isinstance(p, dict):
            problems.append(f"{where}: not an object")
            continue
        n = p.get("from")
        if isinstance(n, bool) or not isinstance(n, int) or n not in numbers:
            problems.append(f"{where}: from must be the number of one of the track's episodes (got {n!r})")
            continue
        if numbers.index(n) <= last:
            problems.append(f"{where}: from {n} must come after the part before it")
            continue
        last = numbers.index(n)
        part = {"from": n, "title": text_or_problem(p.get("title"), f"{where}: title", problems)}
        if "subtitles" in p:
            subs = p["subtitles"]
            if not isinstance(subs, dict):
                problems.append(f"{where}: subtitles must be an object keyed by language")
                subs = {}
            part["subtitles"] = {}
            for lang, sub in subs.items():
                if lang not in langs:
                    problems.append(f"{where}: subtitles {lang!r} is not in track {tk}'s subtitles "
                                    f"({', '.join(langs) or 'none'})")
                    continue
                title = sub.get("title") if isinstance(sub, dict) else None
                part["subtitles"][lang] = {"title": text_or_problem(title, f"{where}: subtitles {lang} title", problems)}
        out.append(part)
    return out


def read_track_switch(m, problems):
    """Manifest "track_switch": {"zh"?, "en"?} names the track switch; None when it is not usable."""
    raw = m.get("track_switch")
    if not isinstance(raw, dict) or not raw:
        problems.append('track_switch must be an object such as {"zh": "季別", "en": "Season"}')
        return None
    out = {}
    for k, v in raw.items():
        if k not in SWITCH_UI:
            problems.append(f"track_switch: {k!r} is not a page language (zh or en)")
        elif not isinstance(v, str) or not v.strip():
            problems.append(f"track_switch {k}: must be text")
        else:
            out[k] = v.strip()
    return {k: out[k] for k in SWITCH_UI if k in out} or None


def default_episode_label(lang):
    return "第{n}集" if lang.lower().startswith("zh") else "Episode {n}"


def read_subtitles(t, tk, track_lang, problems):
    """Track "subtitles": [{"lang", "label", "course_title"?, "tagline"?, "episode_label"?}];
    caption_name is the uploader's and is not shown. A missing title or tagline is null (the page
    falls back to the track's); a missing episode_label is the language's default."""
    raw = t.get("subtitles")
    if not isinstance(raw, list):
        problems.append(f"track {tk}: subtitles must be a list of objects")
        return []
    out, seen = [], set()
    for i, s in enumerate(raw):
        where = f"track {tk}: subtitles[{i}]"
        if not isinstance(s, dict):
            problems.append(f"{where}: not an object")
            continue
        lang = s.get("lang")
        if not isinstance(lang, str) or not LANG_RE.fullmatch(lang):
            problems.append(f"{where}: lang must be a language code such as \"en\" (got {lang!r})")
            continue
        if lang.lower() == track_lang.lower():
            problems.append(f"{where}: lang {lang} is the track's own language")
            continue
        if lang in seen:
            problems.append(f"{where}: lang {lang} used twice")
            continue
        seen.add(lang)
        if not isinstance(s.get("label"), str) or not s["label"].strip():
            problems.append(f"{where} ({lang}): label is required (the caption switch shows it)")
        texts = {}
        for f in ("course_title", "tagline", "episode_label"):
            v = s.get(f)
            if v is not None and not isinstance(v, str):
                problems.append(f"{where} ({lang}): {f} must be text")
                v = None
            texts[f] = v.strip() if isinstance(v, str) and v.strip() else None
        out.append({"lang": lang, "label": (s.get("label") or "").strip() if isinstance(s.get("label"), str) else "",
                    "course_title": texts["course_title"], "tagline": texts["tagline"],
                    "episode_label": texts["episode_label"] or default_episode_label(lang)})
        for f in SWITCH_TEXTS:   # the track switch in this language; written only when given
            if f in s:
                if not isinstance(s[f], str) or not s[f].strip():
                    problems.append(f"{where} ({lang}): {f} must be text (the track switch shows it)")
                else:
                    out[-1][f] = s[f].strip()
    return out


def read_episode_subtitles(e, key, tk, langs, src, problems):
    """Episode "subtitles": {lang: {"title"?, "captions"?, "transcript"?, "summary"?}} for the track's languages;
    a language the episode lacks is left out."""
    raw = e.get("subtitles", {})
    if not isinstance(raw, dict):
        problems.append(f"{key}: subtitles must be an object keyed by language")
        return {}
    out = {}
    for lang, s in raw.items():
        if lang not in langs:
            problems.append(f"{key}: subtitles {lang!r} is not in track {tk}'s subtitles "
                            f"({', '.join(langs) or 'none'})")
            continue
        if not isinstance(s, dict):
            problems.append(f"{key}: subtitles {lang} must be an object")
            continue
        title = s.get("title")
        if title is not None and not isinstance(title, str):
            problems.append(f"{key}: subtitles {lang} title must be text")
        out[lang] = {"title": title.strip() if isinstance(title, str) and title.strip() else None,
                     "captions": src(s, "captions", f"{key} {lang}"),
                     "transcript": src(s, "transcript", f"{key} {lang}")}
        if "summary" in s:
            out[lang]["summary"] = text_or_problem(s["summary"], f"{key}: subtitles {lang} summary", problems)
    return {lang: out[lang] for lang in langs if lang in out}


def probe_seconds(video):
    r = run_tool(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                  "-of", "default=noprint_wrappers=1:nokey=1", str(video)], video)
    try:
        return float(r.stdout.strip().splitlines()[0])
    except (ValueError, IndexError):
        raise BuildError(f"ffprobe could not read the length of {video}: {r.stderr.strip()[-300:]}")


def poster_source(video, at):
    """What a poster is made from; the poster is remade when this differs from its record."""
    try:
        st = video.stat()
    except OSError as e:
        if e.errno == errno.EDEADLK:
            raise deadlock(video)
        raise BuildError(f"cannot read {video}: {e.strerror or e}")
    return {"source_size": st.st_size, "source_mtime": round(st.st_mtime, 3), "poster_at": at, "width": POSTER_WIDTH}


def load_record(path):
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
        return rec if isinstance(rec, dict) else {}
    except (OSError, ValueError):
        return {}


def make_poster(video, dest, at, seconds):
    """Extract one frame as a 1280-px JPEG."""
    tmp = dest.with_name("." + dest.stem + ".part.jpg")
    last = ""
    for t in (min(at, max(0.0, seconds - 0.25)), 0.0):
        r = run_tool(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                      "-frames:v", "1", "-vf", f"scale={POSTER_WIDTH}:-2:flags=lanczos", "-q:v", str(POSTER_QUALITY),
                      "-update", "1", str(tmp)], video)
        if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            os.replace(tmp, dest)
            return True
        last = r.stderr.strip()[-300:]
    tmp.unlink(missing_ok=True)
    raise BuildError(f"ffmpeg could not take a poster from {video}: {last}")


def decode_text(raw, path):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise BuildError(f"{path} is not UTF-8 (or UTF-16 with a BOM); save it as UTF-8")


def write_text(src, dest, bom):
    data = decode_text(read_bytes(src), src).encode("utf-8")
    data = (BOM + data) if bom else data
    if not dest.exists() or dest.read_bytes() != data:
        dest.write_bytes(data)


def payload(data):
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for a, b in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                 (" ", "\\u2028"), (" ", "\\u2029")):
        s = s.replace(a, b)
    return s


def sha(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def inline_blocks(page):
    styles = re.findall(r"<style>(.*?)</style>", page, re.S)
    scripts = [body for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", page, re.S)
               if "application/json" not in attrs]
    return styles, scripts


def csp_for(styles, scripts):
    return "; ".join([
        "default-src 'none'", "img-src 'self' data:",
        "style-src " + " ".join(sha(s) for s in styles),
        "script-src " + " ".join(sha(s) for s in scripts),
        f"frame-src https://{EMBED_HOST}", "base-uri 'none'", "form-action 'none'",
    ])


SECTION_RE = re.compile(r"^[ \t]*%%SUBS%%\n(.*?)(?:^[ \t]*%%ELSE%%\n(.*?))?^[ \t]*%%END%%\n", re.M | re.S)
FLAG_RE = re.compile(r"^[ \t]*%%IF:([A-Z]+)%%\n(.*?)(?:^[ \t]*%%ELSE:\1%%\n(.*?))?^[ \t]*%%END:\1%%\n", re.M | re.S)


def sections(template, subs, flags=()):
    """Lines between %%SUBS%% and %%END%% (each on its own line) stay only when a track has
    subtitles; lines between %%ELSE%% and %%END%% only when none has. A manifest without subtitles
    therefore gets the page it got before the caption switch existed, byte for byte.
    %%IF:NAME%% / %%ELSE:NAME%% / %%END:NAME%% do the same for a flag in `flags` and may sit
    inside a %%SUBS%% section (they are resolved first). NAMED: the manifest gives track_switch or
    a track's caption_label; without them the page is the one built before those keys existed.
    BLURB: a track gives "blurb", or a subtitle language gives "track_label" or "blurb"; the track
    switch's buttons then have two lines and a tooltip. LISTED: an episode has no film or gives a
    "summary", or a track gives "parts". One flag's section may not sit inside another's."""
    template = FLAG_RE.sub(lambda mo: mo.group(2) if mo.group(1) in flags else (mo.group(3) or ""), template)
    return SECTION_RE.sub(lambda mo: mo.group(1) if subs else (mo.group(2) or ""), template)


def page_flags(data):
    named = "track_switch" in data or any("caption_label" in t for t in data["tracks"])
    blurb = any("blurb" in t or any(f in s for s in t.get("subtitles") or [] for f in SWITCH_TEXTS)
                for t in data["tracks"])
    listed = any("parts" in t or any("noFilm" in e or "summary" in e or any("summary" in s for s in
                                     (e.get("subtitles") or {}).values()) for e in t["episodes"])
                 for t in data["tracks"])
    return (("NAMED",) if named else ()) + (("BLURB",) if blurb else ()) + (("LISTED",) if listed else ())


def put_listed(entry, e):
    """The optional keys of an episode as read from the manifest, on its page data entry."""
    for f in ("noFilm", "summary"):
        if f in e:
            entry[f] = e[f]
    for lang, s in entry.get("subtitles", {}).items():
        if "summary" in e["subtitles"].get(lang, {}):
            s["summary"] = e["subtitles"][lang]["summary"]


def render(data, template):
    template = sections(template, any(t.get("subtitles") for t in data["tracks"]), page_flags(data))
    styles, scripts = inline_blocks(template)
    if any("%%" in b for b in styles + scripts):
        raise BuildError("template: no %%placeholder%% may sit inside <style> or <script>")
    first = data["tracks"][0]
    values = {"LANG": html.escape(first["lang"], quote=True), "TITLE": html.escape(first["course_title"]),
              "DATA": payload(data), "CSP": csp_for(styles, scripts)}
    page, n = re.subn(r"%%(LANG|TITLE|DATA|CSP)%%", lambda mo: values[mo.group(1)], template)
    if n < 4:
        raise BuildError(f"template {TEMPLATE} is missing a %%LANG%%, %%TITLE%%, %%DATA%% or %%CSP%% placeholder")
    return page


def leaks(page, paths):
    needles = {str(Path.home())}
    for p in paths:
        needles |= {str(p), p.name, str(p.parent)}
    return sorted(n for n in needles if len(n) > 3 and n not in ("/", ".") and n in page)


def human(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024


# ---------------------------------------------------------------- --keep-from: episodes frozen to an earlier build

def keep_keys(keep):
    """--keep values ("zh-01,zh-02", given once or more) as a list of keys in order, without repeats."""
    keys = []
    for v in keep or []:
        for k in v.split(","):
            if k.strip() and k.strip() not in keys:
                keys.append(k.strip())
    return keys


def read_old_site(old):
    """An earlier build's episodes by key and its poster record; BuildError when its data is unreadable."""
    try:
        page = (old / "index.html").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise BuildError(f"--keep-from {old}: cannot read index.html ({getattr(e, 'strerror', None) or e})")
    m = DATA_RE.search(page)
    if not m:
        raise BuildError(f'--keep-from {old}: index.html has no <script id="course-data"> data')
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise BuildError(f"--keep-from {old}: the data in index.html is not valid JSON ({e})")
    if not isinstance(data, dict) or not isinstance(data.get("tracks"), list):
        raise BuildError(f"--keep-from {old}: the data in index.html has no tracks list")
    eps = {}
    for t in data["tracks"]:
        for e in (t.get("episodes") if isinstance(t, dict) and isinstance(t.get("episodes"), list) else []):
            if isinstance(e, dict) and isinstance(e.get("key"), str):
                eps[e["key"]] = e
    return eps, load_record(old / "posters" / POSTER_RECORD)


def plan_kept(course, keys, old, problems, notes):
    """What each kept episode takes from the earlier build at `old`: {key: {"seconds", "poster",
    "transcript", "captions", "subtitles"?, "files", "record"}}. A file must have the name this build
    would give it (so the clean-up keeps it and no other episode's file is overwritten) and must exist
    in `old`. Subtitle languages are the old page's, for the languages the track still lists; their
    titles are the manifest's where it gives that language."""
    old_eps, old_record = read_old_site(old)
    by_key = {e["key"]: (t, e) for t in course["tracks"] for e in t["episodes"]}
    plans = {}
    for key in keys:
        if key not in by_key:
            problems.append(f"--keep {key}: not an episode of the manifest")
            continue
        if "noFilm" in by_key[key][1]:
            problems.append(f"--keep {key}: the manifest lists it without a film (no \"video\"); "
                            "it is shown as coming soon")
            continue
        o = old_eps.get(key)
        if o is None:
            problems.append(f"--keep {key}: {old}/index.html has no episode {key}")
            continue
        t, e = by_key[key]
        files = []

        def take(field, rel, want):
            if rel is None:
                return None
            if rel != want:
                problems.append(f"--keep {key}: {field} in {old}/index.html is {rel!r}, not {want!r}")
                return None
            p = old / rel
            if not p.is_file() or p.stat().st_size == 0:
                problems.append(f"--keep {key}: {rel} is missing or empty in {old}")
                return None
            files.append(rel)
            return rel

        seconds = o.get("seconds")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float, type(None))):
            problems.append(f"--keep {key}: seconds in {old}/index.html is not a number")
            seconds = None
        plan = {"seconds": seconds, "poster": take("poster", o.get("poster"), f"posters/{key}.jpg"),
                "transcript": take("transcript", o.get("transcript"), f"text/{key}.txt"),
                "captions": take("captions", o.get("captions"), f"text/{key}.srt"), "files": files}
        plan["record"] = old_record.get(key) if plan["poster"] else None
        old_subs = o.get("subtitles", {})
        if not isinstance(old_subs, dict):
            problems.append(f"--keep {key}: subtitles in {old}/index.html is not an object")
            old_subs = {}
        langs = [s["lang"] for s in t.get("subtitles") or []]
        if "subtitles" in e:
            plan["subtitles"] = {}
            for lang in langs:
                s = old_subs.get(lang)
                if s is None:
                    continue
                if not isinstance(s, dict):
                    problems.append(f"--keep {key}: subtitles {lang} in {old}/index.html is not an object")
                    continue
                title = e["subtitles"][lang]["title"] if lang in e["subtitles"] else s.get("title")
                plan["subtitles"][lang] = {
                    "title": title if isinstance(title, str) else None,
                    "transcript": take(f"subtitles {lang} transcript", s.get("transcript"), f"text/{key}.{lang}.txt"),
                    "captions": take(f"subtitles {lang} captions", s.get("captions"), f"text/{key}.{lang}.srt")}
        dropped = [lang for lang in old_subs if lang not in langs]
        if dropped:
            notes.append(f"--keep {key}: subtitles {', '.join(dropped)} of {old} are left out: "
                         f"track {t['key']} no longer lists them")
        plans[key] = plan
    return plans


def drop_old_uploads(course, state_file, kept, notes):
    """--only-current: take the video id from every episode whose upload is not provably its film of now."""
    records = load_json(state_file, "state file")["episodes"] if state_file.exists() else {}
    for e in (e for t in course["tracks"] for e in t["episodes"]):
        if not e["videoId"] or e["key"] in kept:
            continue
        known = records[e["key"]].get("sha256")
        if not known:
            why = "its upload has no recorded checksum"
        elif not e["video"]:
            why = "the manifest names no film to compare"
        elif file_sha256(e["video"]) != known:
            why = "the film has changed since its upload"
        else:
            continue
        e["videoId"] = None
        notes.append(f"--only-current: {e['key']} is shown as coming soon, {why}")


def file_sha256(path):
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while piece := f.read(1 << 20):
                digest.update(piece)
    except OSError as e:
        if e.errno == errno.EDEADLK:
            raise deadlock(path)
        raise BuildError(f"cannot read {path}: {e.strerror or e}")
    return digest.hexdigest()


def copy_kept(src, dest):
    """Copy a kept file from the earlier build; nothing to do when that build is this folder."""
    if dest.exists() and os.path.samefile(src, dest):
        return
    data = read_bytes(src)
    if not dest.exists() or dest.read_bytes() != data:
        dest.write_bytes(data)


def build(manifest, out, state=None, strict=False, posters=True, log=print, keep_from=None, keep=None,
          only_current=False):
    manifest = Path(manifest).expanduser().resolve()
    state_file = Path(state).expanduser().resolve() if state else state_path_for(manifest)
    keys = keep_keys(keep)
    if keep is not None and not keys:
        raise BuildError("--keep names no episode key")
    if keys and not keep_from:
        raise BuildError("--keep needs --keep-from (the earlier build whose episodes it keeps)")
    if keep_from and not keys:
        raise BuildError("--keep-from needs --keep (the episode keys to take from it)")
    old = Path(keep_from).expanduser().resolve() if keep_from else None
    course, problems, notes = read_inputs(manifest, state_file, set(keys))
    kept = plan_kept(course, keys, old, problems, notes) if keys else {}
    if only_current:
        drop_old_uploads(course, state_file, keys, notes)
    eps = [e for t in course["tracks"] for e in t["episodes"]]
    if strict:
        no_id = [e["key"] for e in eps if not e["videoId"]]
        no_film = [e["key"] for e in eps if not e["video"] and e["key"] not in keys]
        if no_id:
            problems.append("no video id yet (--strict): " + ", ".join(no_id))
        if no_film:
            problems.append("no film to take a poster and length from (--strict): " + ", ".join(no_film))
    if problems:
        raise BuildError("\n".join(problems))
    for n in notes:
        log("note: " + n)
    template = TEMPLATE.read_text(encoding="utf-8")
    out = Path(out).expanduser().resolve()
    for sub in ("posters", "text"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    keep = {"posters": {POSTER_RECORD}, "text": set()}
    old_record, record = load_record(out / "posters" / POSTER_RECORD), {}
    made = 0
    sources = [manifest, state_file]
    data = {"slug": course["slug"], "tracks": []}
    if "track_switch" in course:
        data["track_switch"] = course["track_switch"]
    for t in course["tracks"]:
        t_eps = []
        for e in t["episodes"]:
            key, seconds = e["key"], None
            if key in kept:   # --keep: as the earlier build shows it; no local file is read
                k = kept[key]
                for rel in k["files"]:
                    sub, name = rel.split("/")
                    copy_kept(old / rel, out / rel)
                    keep[sub].add(name)
                if k["record"] is not None:
                    record[key] = k["record"]
                t_eps.append({"key": key, "n": e["n"], "title": e["title"], "seconds": k["seconds"],
                              "videoId": e["videoId"], "poster": k["poster"],
                              "transcript": k["transcript"], "captions": k["captions"]})
                if "subtitles" in e:
                    t_eps[-1]["subtitles"] = k["subtitles"]
                put_listed(t_eps[-1], e)
                continue
            poster = out / "posters" / f"{key}.jpg"
            if e["video"]:
                sources.append(e["video"])
                seconds = probe_seconds(e["video"])
                want = poster_source(e["video"], e["poster_at"])
                if posters and (old_record.get(key) != want or not poster.is_file()):
                    make_poster(e["video"], poster, e["poster_at"], seconds)
                    made += 1
                    record[key] = want
            has_poster = poster.is_file() and "noFilm" not in e
            if has_poster:
                keep["posters"].add(poster.name)
                if key not in record and key in old_record:
                    record[key] = old_record[key]
            rel = {"poster": f"posters/{key}.jpg" if has_poster else None, "transcript": None, "captions": None}
            for field, ext, bom in (("transcript", "txt", True), ("captions", "srt", False)):
                if e[field]:
                    sources.append(e[field])
                    write_text(e[field], out / "text" / f"{key}.{ext}", bom)
                    keep["text"].add(f"{key}.{ext}")
                    rel[field] = f"text/{key}.{ext}"
            t_eps.append({"key": key, "n": e["n"], "title": e["title"],
                          "seconds": round(seconds, 1) if seconds is not None else None,
                          "videoId": e["videoId"], "poster": rel["poster"],
                          "transcript": rel["transcript"], "captions": rel["captions"]})
            if "subtitles" in e:
                subs = {}
                for lang, s in e["subtitles"].items():
                    subs[lang] = {"title": s["title"], "transcript": None, "captions": None}
                    for field, ext, bom in (("transcript", "txt", True), ("captions", "srt", False)):
                        if s[field]:
                            name = f"{key}.{lang}.{ext}"
                            sources.append(s[field])
                            write_text(s[field], out / "text" / name, bom)
                            keep["text"].add(name)
                            subs[lang][field] = f"text/{name}"
                t_eps[-1]["subtitles"] = subs
            put_listed(t_eps[-1], e)
        track = {"key": t["key"], "label": t["label"], "lang": t["lang"],
                 "course_title": t["course_title"], "tagline": t["tagline"],
                 "episode_label": t["episode_label"], "episodes": t_eps}
        if "subtitles" in t:
            track["subtitles"] = t["subtitles"]
        if "caption_label" in t:
            track["caption_label"] = t["caption_label"]
        if "blurb" in t:
            track["blurb"] = t["blurb"]
        if "parts" in t:
            track["parts"] = t["parts"]
        data["tracks"].append(track)
    page = render(data, template)
    leaked = leaks(page, sources)
    if leaked:
        raise BuildError("the page would show local paths or file names; change these titles: " + ", ".join(leaked))
    tmp = out / ".index.html.part"
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, out / "index.html")
    rec_text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    rec_path = out / "posters" / POSTER_RECORD
    if not rec_path.is_file() or rec_path.read_text(encoding="utf-8") != rec_text:
        tmp = out / "posters" / ("." + POSTER_RECORD + ".part")
        tmp.write_text(rec_text, encoding="utf-8")
        os.replace(tmp, rec_path)
    removed = []
    for sub, names in keep.items():
        for f in sorted((out / sub).iterdir()):
            if (f.is_file() or f.is_symlink()) and f.name not in names:
                f.unlink()
                removed.append(f"{sub}/{f.name}")
    for t in data["tracks"]:
        n = len(t["episodes"])
        mins = round(sum(e["seconds"] or 0 for e in t["episodes"]) / 60)
        missing = [e["key"] for e in t["episodes"] if not e["videoId"]]
        no_film = [e["key"] for e in t["episodes"] if "noFilm" in e]
        log(f"{t['key']} ({t['label']}): {n} episode{'s' if n != 1 else ''}, {mins} min, "
            f"{len(missing)} without a video id" + (f" ({', '.join(missing)})" if missing else "")
            + (f"; listed without a film: {', '.join(no_film)}" if no_film else ""))
        for s in t.get("subtitles", []):
            have = sum(1 for e in t["episodes"] if s["lang"] in e.get("subtitles", {}))
            log(f"  subtitles {s['lang']} ({s['label']}): {have} of {n} episode{'s' if n != 1 else ''}")
    if kept:
        log(f"kept as built in {old}: {', '.join(keys)} (length, poster and text from there; local files not read)")
    if removed:
        log(f"removed {len(removed)} stale file{'s' if len(removed) != 1 else ''}: " + ", ".join(removed))
    files = [p for p in out.rglob("*") if p.is_file()]
    log(f"posters made: {made}; folder {out}: {human(sum(p.stat().st_size for p in files))} in {len(files)} files")
    return data


# ---------------------------------------------------------------- check

URL_RE = re.compile(r"""(?i)\bhttps?://[^\s"'<>`\\);,]*""")
REL_RE = re.compile(r"^(posters|text)/[A-Za-z0-9_-]+(\.[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*)?\.(jpg|txt|srt)$")
REQUEST_PATTERNS = [
    (re.compile(r"""(?i)\b(?:src|href|srcset|poster|action|formaction|data|background|ping)\s*=\s*["']?\s*//"""),
     "a protocol-relative address (//host)"),
    (re.compile(r"""(?i)url\(\s*["']?\s*(?://|https?:)"""), "a CSS url() to another host"),
    (re.compile(r"(?i)@import"), "a CSS @import"),
    (re.compile(r"(?i)<script[^>]*\bsrc\s*="), "an external <script src>"),
    (re.compile(r"\bfetch\s*\("), "fetch()"),
    (re.compile(r"XMLHttpRequest"), "XMLHttpRequest"),
    (re.compile(r"sendBeacon"), "navigator.sendBeacon"),
    (re.compile(r"\bWebSocket\b"), "WebSocket"),
    (re.compile(r"\bEventSource\b"), "EventSource"),
    (re.compile(r"\bimport\s*\("), "a dynamic import()"),
    (re.compile(r"(?i)file:/|/Users/|/home/|/private/|/Volumes/|/tmp/|\b[A-Z]:\\\\"), "a local path"),
    (re.compile(r"%%[A-Z]+%%"), "an unfilled template placeholder"),
]
TRACK_FIELDS = {"key": str, "label": str, "lang": str, "course_title": str, "tagline": (str, type(None)),
                "episode_label": str, "episodes": list}
EP_FIELDS = {"key": str, "n": int, "title": str, "seconds": (int, float, type(None)),
             "videoId": (str, type(None)), "poster": (str, type(None)), "transcript": (str, type(None)),
             "captions": (str, type(None))}
# optional: a track's "subtitles" list and its episodes' "subtitles" objects
SUB_FIELDS = {"lang": str, "label": str, "course_title": (str, type(None)), "tagline": (str, type(None)),
              "episode_label": str}
EP_SUB_FIELDS = {"title": (str, type(None)), "transcript": (str, type(None)), "captions": (str, type(None))}
# optional: the course's "track_switch" ({"zh"?, "en"?}) and a track's "caption_label"
# optional: a track's "parts" list; an episode's "noFilm" (true) and "summary", also in its subtitles


def check_parts(t, problems):
    """Shape of a track's optional parts: each starts at an episode of the track, in list order."""
    name, last = t.get("key", "?"), -1
    numbers = [e.get("n") for e in t.get("episodes") or [] if isinstance(e, dict)]
    if not isinstance(t["parts"], list):
        problems.append(f"data: track {name}: parts is not a list")
        return
    for p in t["parts"]:
        if not isinstance(p, dict) or not isinstance(p.get("title"), str) or not p["title"]:
            problems.append(f"data: track {name}: a part has no title")
            continue
        if p.get("from") not in numbers or numbers.index(p["from"]) <= last:
            problems.append(f"data: track {name}: part {p['title']!r} does not start at an episode after the part before it")
            continue
        last = numbers.index(p["from"])
        subs = p.get("subtitles", {})
        if not isinstance(subs, dict) or not all(isinstance(s, dict) and isinstance(s.get("title"), str) and s["title"]
                                                 for s in subs.values()):
            problems.append(f"data: track {name}: part {p['title']!r}: subtitles is not {{lang: {{\"title\"}}}}")


def check_subtitles(t, problems):
    """Shape of a track's optional subtitles and of its episodes'; returns the episodes' entries."""
    name = t.get("key", "?")
    langs = []
    if "subtitles" in t:
        if not isinstance(t["subtitles"], list):
            problems.append(f"data: track {name}: subtitles is not a list")
        else:
            for s in t["subtitles"]:
                if not isinstance(s, dict):
                    problems.append(f"data: track {name}: a subtitles entry is not an object")
                    continue
                for f, ty in SUB_FIELDS.items():
                    if f not in s or not isinstance(s[f], ty):
                        problems.append(f"data: track {name}: subtitles {s.get('lang', '?')}: {f} missing or wrong type")
                for f in SWITCH_TEXTS:
                    if f in s and (not isinstance(s[f], str) or not s[f]):
                        problems.append(f"data: track {name}: subtitles {s.get('lang', '?')}: {f} is not text")
                lang = s.get("lang")
                if isinstance(lang, str):
                    if not LANG_RE.fullmatch(lang) or lang in langs or lang == t.get("lang"):
                        problems.append(f"data: track {name}: subtitles lang {lang!r} is not a new language code")
                    langs.append(lang)
    entries = []
    for e in t.get("episodes") or []:
        if not isinstance(e, dict) or "subtitles" not in e:
            continue
        key = e.get("key", "?")
        if not isinstance(e["subtitles"], dict):
            problems.append(f"data: {key}: subtitles is not an object")
            continue
        for lang, s in e["subtitles"].items():
            if lang not in langs:
                problems.append(f"data: {key}: subtitles {lang!r} is not one of the track's subtitles")
            if not isinstance(s, dict):
                problems.append(f"data: {key}: subtitles {lang} is not an object")
                continue
            for f, ty in EP_SUB_FIELDS.items():
                if f not in s or not isinstance(s[f], ty):
                    problems.append(f"data: {key}: subtitles {lang}: {f} missing or wrong type")
            if "summary" in s and (not isinstance(s["summary"], str) or not s["summary"]):
                problems.append(f"data: {key}: subtitles {lang}: summary is not text")
            entries.append((f"{key} {lang}", s))
    return entries


def check_shape(data, problems):
    if not isinstance(data, dict) or not isinstance(data.get("slug"), str) or not isinstance(data.get("tracks"), list):
        problems.append('data: needs {"slug": str, "tracks": list}')
        return []
    if not data["tracks"]:
        problems.append("data: no tracks")
    if "track_switch" in data:
        sw = data["track_switch"]
        if (not isinstance(sw, dict) or not sw or any(k not in SWITCH_UI for k in sw)
                or not all(isinstance(v, str) and v for v in sw.values())):
            problems.append('data: track_switch is not {"zh"?: str, "en"?: str}')
    eps = []
    for ti, t in enumerate(data["tracks"]):
        if not isinstance(t, dict):
            problems.append(f"data: track {ti + 1} is not an object")
            continue
        for f, ty in TRACK_FIELDS.items():
            if f not in t or not isinstance(t[f], ty) or isinstance(t[f], bool):
                problems.append(f"data: track {t.get('key', ti + 1)}: {f} missing or wrong type")
        if "caption_label" in t and (not isinstance(t["caption_label"], str) or not t["caption_label"]):
            problems.append(f"data: track {t.get('key', ti + 1)}: caption_label is not text")
        if "blurb" in t and (not isinstance(t["blurb"], str) or not t["blurb"]):
            problems.append(f"data: track {t.get('key', ti + 1)}: blurb is not text")
        if "parts" in t:
            check_parts(t, problems)
        for e in t.get("episodes") or []:
            if not isinstance(e, dict):
                problems.append(f"data: track {t.get('key')}: an episode is not an object")
                continue
            for f, ty in EP_FIELDS.items():
                if f not in e or not isinstance(e[f], ty) or isinstance(e[f], bool):
                    problems.append(f"data: {e.get('key', '?')}: {f} missing or wrong type")
            if isinstance(e.get("key"), str) and isinstance(e.get("n"), int) and isinstance(t.get("key"), str) \
                    and e["key"] != ep_key(t["key"], e["n"]):
                problems.append(f"data: {e['key']}: key does not match track {t['key']} and n {e['n']}")
            if e.get("videoId") is not None and not ID_RE.match(str(e["videoId"])):
                problems.append(f"data: {e.get('key')}: videoId {e['videoId']!r} is not an 11-character id")
            if "summary" in e and (not isinstance(e["summary"], str) or not e["summary"]):
                problems.append(f"data: {e.get('key')}: summary is not text")
            if "noFilm" in e:
                has = [f for f in ("seconds", "videoId", "poster", "transcript", "captions") if e.get(f) is not None]
                if e["noFilm"] is not True or has:
                    problems.append(f"data: {e.get('key')}: noFilm is not true"
                                    if not has else f"data: {e.get('key')}: listed without a film but has {', '.join(has)}")
            eps.append(e)
        # subtitle files are checked like an episode's own: {"key": "zh-01 en", "transcript", "captions"}
        eps += [{"key": where, "transcript": s.get("transcript"), "captions": s.get("captions")}
                for where, s in check_subtitles(t, problems)]
    return eps


def check(directory):
    d = Path(directory).expanduser().resolve()
    index = d / "index.html"
    if not index.is_file():
        return [f"{index} is missing"]
    page = index.read_text(encoding="utf-8")
    problems = []
    m = DATA_RE.search(page)
    if not m:
        problems.append('no <script id="course-data" type="application/json"> in index.html')
        eps = []
    else:
        if "<" in m.group(1):
            problems.append('data: a raw "<" inside the data script (must be written as \\u003c)')
        try:
            eps = check_shape(json.loads(m.group(1)), problems)
        except json.JSONDecodeError as e:
            problems.append(f"data: not valid JSON ({e})")
            eps = []
    for e in eps:
        for f in ("poster", "transcript", "captions"):
            rel = e.get(f)
            if not isinstance(rel, str):
                continue
            if not REL_RE.match(rel):
                problems.append(f"{e.get('key')}: {f} {rel!r} is not a posters/ or text/ file name")
            elif not (d / rel).is_file() or (d / rel).stat().st_size == 0:
                problems.append(f"{e.get('key')}: {f} {rel} does not exist or is empty")
            elif rel.startswith("text/"):
                try:
                    (d / rel).read_bytes().decode("utf-8-sig")
                except UnicodeDecodeError:
                    problems.append(f"{rel} is not UTF-8")
    rec = d / "posters" / POSTER_RECORD
    if rec.exists():
        try:
            if not isinstance(json.loads(rec.read_text(encoding="utf-8")), dict):
                raise ValueError("not an object")
        except ValueError as e:
            problems.append(f"posters/{POSTER_RECORD} is not a JSON object ({e})")
    if re.search(r"(?i)http://", page):
        problems.append("the page contains http://")
    for url in sorted(set(URL_RE.findall(page))):
        u = urlsplit(url)
        host = (u.hostname or "").lower()
        if u.scheme.lower() != "https":
            continue
        # the bare origin is the CSP's frame-src; the page itself loads only /embed/ and links /watch
        if ((host == EMBED_HOST and (u.path in ("", "/") or u.path.startswith("/embed/")))
                or (host == WATCH_HOST and u.path.startswith("/watch"))):
            continue
        problems.append(f"the page refers to another host: {url}")
    for rx, what in REQUEST_PATTERNS:
        hit = rx.search(page)
        if hit:
            problems.append(f"the page has {what}: {hit.group(0)[:60]!r}")
    for tag in re.findall(r"(?i)<link\b[^>]*>", page):
        if not (re.search(r'rel="icon"', tag) and re.search(r'href="data:', tag)):
            problems.append(f"a <link> other than the inline icon: {tag[:80]}")
    if '<meta name="robots" content="noindex,nofollow">' not in page:
        problems.append("robots noindex,nofollow meta is missing")
    csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', page)
    if not csp:
        problems.append("Content-Security-Policy meta is missing")
    else:
        policy = html.unescape(csp.group(1))
        styles, scripts = inline_blocks(page)
        for kind, blocks in (("style", styles), ("script", scripts)):
            for b in blocks:
                if sha(b) not in policy:
                    problems.append(f"an inline {kind} is not in the CSP (rebuild the page after a template edit)")
        if f"frame-src https://{EMBED_HOST}" not in policy:
            problems.append(f"the CSP does not limit frames to {EMBED_HOST}")
    return problems


# ---------------------------------------------------------------- serve

def port_in_use(port):
    """The address on which another program answers on this port, or None. Binding does not tell: on macOS
    127.0.0.1:N can be bound while another program holds *:N or [::1]:N, and a browser sent to
    localhost:N then shows that program."""
    for host in ("127.0.0.1", "::1"):
        try:
            socket.create_connection((host, port), timeout=1).close()
            return host
        except socket.timeout:
            return host                      # listening, too busy to accept
        except OSError:
            pass
    return None


def make_server(directory, port=8765, password=None, host="127.0.0.1"):
    root = str(Path(directory).expanduser().resolve())
    base = http.server.SimpleHTTPRequestHandler

    class Handler(base):
        extensions_map = {**base.extensions_map, ".html": "text/html; charset=utf-8",
                          ".txt": "text/plain; charset=utf-8", ".srt": "text/plain; charset=utf-8"}

        def __init__(self, *a, **kw):
            super().__init__(*a, directory=root, **kw)

        def authorized(self):
            h = self.headers.get("Authorization", "")
            if not h.startswith("Basic "):
                return False
            try:
                _, _, given = base64.b64decode(h[6:], validate=True).decode("utf-8").partition(":")
            except ValueError:
                return False
            return hmac.compare_digest(given.encode(), password.encode())

        def send_head(self):
            if password is not None and not self.authorized():
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="course preview", charset="UTF-8"')
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            return super().send_head()

        def list_directory(self, path):
            self.send_error(404)
            return None

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            super().end_headers()

    return http.server.ThreadingHTTPServer((host, port), Handler)


# ---------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser(prog="site.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the static folder")
    b.add_argument("manifest")
    b.add_argument("--out", required=True)
    b.add_argument("--state")
    b.add_argument("--strict", action="store_true", help="fail while any episode has no video id or no film")
    b.add_argument("--no-posters", action="store_true", help="take no new posters (existing ones are kept)")
    b.add_argument("--only-current", action="store_true",
                   help="show an episode as coming soon unless its upload's checksum is the film's of now")
    b.add_argument("--keep-from", metavar="OLD_SITE", help="an earlier build of this page that --keep takes episodes from")
    b.add_argument("--keep", action="append", metavar="KEY[,KEY…]",
                   help="episodes shown as OLD_SITE shows them (length, poster, text); local files not read")
    c = sub.add_parser("check", help="check a built folder")
    c.add_argument("dir")
    s = sub.add_parser("serve", help="local preview on 127.0.0.1")
    s.add_argument("dir")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--password")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        try:
            build(a.manifest, a.out, a.state, a.strict, not a.no_posters, keep_from=a.keep_from, keep=a.keep,
                  only_current=a.only_current)
        except BuildError as e:
            print("error: " + str(e).replace("\n", "\nerror: "), file=sys.stderr)
            return 1
        return 0
    if a.cmd == "check":
        problems = check(a.dir)
        if problems:
            print(f"check failed: {a.dir}", file=sys.stderr)
            for p in problems:
                print("  - " + p, file=sys.stderr)
            return 1
        print(f"check passed: {a.dir}")
        return 0
    d = Path(a.dir).expanduser().resolve()
    if not (d / "index.html").is_file():
        print(f"error: {d} has no index.html", file=sys.stderr)
        return 1
    taken = port_in_use(a.port) if a.port else None
    if taken:
        print(f"error: another program already answers on {taken} port {a.port} "
              f"(lsof -nP -iTCP:{a.port} -sTCP:LISTEN names it); pick another with --port", file=sys.stderr)
        return 1
    try:
        srv = make_server(d, a.port, a.password)
    except OSError as e:
        print(f"error: cannot listen on 127.0.0.1:{a.port} ({e.strerror}); pick another with --port", file=sys.stderr)
        return 1
    print(f"serving {d} at http://127.0.0.1:{srv.server_address[1]}/"
          + (" (Basic sign-in: any user name, the given password)" if a.password is not None else "")
          + "; Ctrl-C stops", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
