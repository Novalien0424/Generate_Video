#!/usr/bin/env python3
"""Write what was done by hand or by script in YouTube Studio into <manifest>.state.json.

  studio_record.py M.json IDS.json              the films uploaded in Studio
  studio_record.py M.json IDS.json --captions   the same, and their caption tracks
  studio_record.py M.json --removed ID [ID...]  replaced videos deleted in Studio

IDS.json maps episode keys to video ids: {"s1-06": "<video id>", ...}.

A film is recorded the way `yt.py sync` records an upload, from the manifest's file as it is now, so
run this before that file changes again. The record it replaces moves to "previous" with
"replacedAt". --captions marks every caption file the manifest lists for these episodes (the track's
language and its "subtitles") as present: "captionId": "studio" and the file's sha256; use it once
all of them are confirmed. A track that already has an id from the API is left as it is.
--removed moves records from "previous" to "removed" with "removedAt" and "removedVia": "studio"; it
deletes nothing on YouTube, and refuses an id that is not under "previous".

Nothing is written when one entry is wrong. Before a change the state file is copied to
<manifest>.state.before-studio-<time>.json; a second run with the same input changes nothing.
No network. Why and when: references/studio-route.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt  # noqa: E402  (the manifest and state formats live there)

VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
STUDIO = "studio"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            while piece := fh.read(yt.PIECE):
                digest.update(piece)
        return digest.hexdigest()
    except OSError as exc:
        raise yt.read_stop(path, exc) from None


def read_ids(path: Path, course: yt.Course, state: yt.State) -> dict[str, str]:
    ids = yt.read_json(path, None)
    if not isinstance(ids, dict) or not ids:
        raise yt.Stop(yt.EXIT_USAGE, f"{path}: expected {{\"<episode key>\": \"<video id>\"}}")
    owner = {}                                      # every id the state knows -> where it is
    for key, rec in state.data["episodes"].items():
        for name in ("previous", "removed"):
            owner.update({old.get("videoId"): (key, name) for old in rec.get(name, [])})
    owner.update({rec["videoId"]: (key, "current") for key, rec in state.data["episodes"].items()
                  if rec.get("videoId")})
    problems = []
    for key, vid in ids.items():
        e = course.by_key.get(key)
        if e is None:
            problems.append(f"{key}: no such episode in the manifest")
        elif e.video is None:
            problems.append(f"{key}: the manifest has no film for it")
        if not isinstance(vid, str) or not VIDEO_ID.fullmatch(vid):
            problems.append(f"{key}: {vid!r} is not a video id")
        elif list(ids.values()).count(vid) > 1:
            problems.append(f"{key}: {vid} is given to more than one episode")
        elif owner.get(vid, (key, "current")) != (key, "current"):
            problems.append(f"{key}: {vid} is already recorded as {' '.join(owner[vid])}")
    if problems:
        raise yt.Stop(yt.EXIT_USAGE, "\n".join(problems))
    return ids


def record_film(e: yt.Episode, rec: dict, vid: str) -> bool:
    if rec.get("videoId") == vid:
        return False
    try:
        size, mtime = yt.file_stat(e.video)
    except OSError as exc:
        raise yt.read_stop(e.video, exc) from None
    now, digest = yt.now_iso(), sha256(e.video)
    previous = list(rec.get("previous", []))
    if rec.get("videoId"):
        previous.append({**{k: rec[k] for k in yt.RECORD_KEYS if k in rec}, "replacedAt": now})
    for key in yt.RECORD_KEYS + yt.SESSION_KEYS + ("captionError",):
        rec.pop(key, None)
    rec.update(videoId=vid, bytes=size, sha256=digest, mtime=mtime, uploadedAt=now,
               privacy="unlisted", adopted=True, previous=previous)
    print(f"{e.key}: recorded {vid}; replaced: "
          f"{', '.join(p.get('videoId', '?') for p in previous) or 'none'}")
    return True


def record_captions(e: yt.Episode, rec: dict) -> bool:
    changed = False
    tracks = [(e.lang, e.captions, None)] + [(s.lang, s.captions, s.lang) for s in e.subs]
    for lang, path, sub in tracks:
        if path is None:
            continue
        slot = rec if sub is None else yt.sub_record(rec, sub)
        if slot.get("captionId") not in (None, STUDIO):
            print(f"{e.key} {lang}: has an API track ({slot['captionId']}), left as it is")
            continue
        new = {"captionId": STUDIO, "captionSha256": sha256(path)}
        if all(slot.get(k) == v for k, v in new.items()):
            continue
        if sub is not None:
            if not isinstance(rec.get("subtitles"), dict):
                rec["subtitles"] = {}
            slot = rec["subtitles"][sub] = dict(slot)
        for key in ("captionError", "captionUpdatedAt"):
            slot.pop(key, None)
        slot.update(new)
        changed = True
        print(f"{e.key} {lang}: caption track marked as placed in Studio")
    return changed


def record_removed(state: yt.State, ids: list[str]) -> bool:
    episodes = state.data["episodes"]
    current = {rec.get("videoId") for rec in episodes.values()}
    listed = {name: {p.get("videoId") for rec in episodes.values() for p in rec.get(name, [])}
              for name in ("previous", "removed")}
    problems = [f"{vid}: is a current video, not a replaced one" for vid in ids if vid in current]
    problems += [f"{vid}: not under \"previous\" in {state.path.name}" for vid in ids
                 if vid not in current | listed["previous"] | listed["removed"]]
    if problems:
        raise yt.Stop(yt.EXIT_USAGE, "\n".join(problems))
    changed = False
    for key, rec in episodes.items():
        gone = [p for p in rec.get("previous", []) if p.get("videoId") in ids]
        if not gone:
            continue
        rec["previous"] = [p for p in rec["previous"] if p.get("videoId") not in ids]
        if not rec["previous"]:
            del rec["previous"]
        rec.setdefault("removed", []).extend(
            {**p, "removedAt": yt.now_iso(), "removedVia": STUDIO} for p in gone)
        changed = True
        print(f"{key}: moved to removed: {', '.join(p['videoId'] for p in gone)}")
    return changed


def back_up(path: Path) -> Path | None:
    if not path.exists():
        return None
    base = path.name.removesuffix(".json") + ".before-studio-" + time.strftime("%Y%m%d-%H%M%S")
    target, n = path.with_name(base + ".json"), 2
    while target.exists():                          # two runs within one second
        target, n = path.with_name(f"{base}-{n}.json"), n + 1
    shutil.copy2(path, target)
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("ids", type=Path, nargs="?", metavar="IDS.json")
    ap.add_argument("--captions", action="store_true", help="also mark the caption tracks")
    ap.add_argument("--removed", nargs="+", metavar="ID", help="replaced videos deleted in Studio")
    args = ap.parse_args(argv)
    if bool(args.ids) == bool(args.removed) or (args.captions and not args.ids):
        ap.error("give IDS.json (with or without --captions), or --removed ID [ID...]")
    try:
        course = yt.Course(args.manifest, allow_public=True)
        state = yt.State(course.state_path)
        if args.removed:
            changed = record_removed(state, args.removed)
        else:
            changed = False
            for key, vid in read_ids(args.ids, course, state).items():
                e, rec = course.by_key[key], state.rec(key)
                changed |= record_film(e, rec, vid)
                if args.captions:
                    changed |= record_captions(e, rec)
        if not changed:
            print("Nothing to change.")
            return 0
        saved = back_up(state.path)
        state.save()
    except yt.Stop as stop:
        print(stop, file=sys.stderr)
        return stop.code
    print(f"State: {state.path}" + (f" (before: {saved.name})" if saved else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
