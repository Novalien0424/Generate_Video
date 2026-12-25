#!/usr/bin/env python3
"""What a viewer gets: read each video's public watch page, without the API or a sign-in.

  studio_tracks.py KEY=VIDEOID [KEY=VIDEOID...]

Prints one line a video: key, id, playability (OK when it plays), unlisted or not, and its caption
tracks as language/kind/name (kind "asr" is YouTube's own automatic track). Exit 1 when a page
could not be read or a video does not play.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request

WATCH = "https://www.youtube.com/watch?v={}&hl=en"


def parse(page: str) -> tuple[str, bool, list[tuple[str, str, str]]]:
    """(playability, unlisted, [(language, kind, name)]) from a watch page's source."""
    status = re.search(r'"playabilityStatus":\{"status":"(\w+)"', page)
    tracks = []
    at = page.find('"captionTracks":')
    if at >= 0:
        found, _ = json.JSONDecoder().raw_decode(page, at + len('"captionTracks":'))
        for t in found:
            name = t.get("name", {})
            text = name.get("simpleText") or "".join(r.get("text", "") for r in name.get("runs", []))
            tracks.append((t.get("languageCode", "?"), t.get("kind", "manual"), text))
    return status.group(1) if status else "?", '"isUnlisted":true' in page, tracks


def fetch(video_id: str) -> str:
    req = urllib.request.Request(WATCH.format(video_id),
                                 headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=30) as answer:
        return answer.read().decode("utf-8", "replace")


def main(argv: list[str]) -> int:
    if not argv or any(a in ("-h", "--help") for a in argv) or any("=" not in a for a in argv):
        print(__doc__.strip())
        return 0 if any(a in ("-h", "--help") for a in argv) else 2
    code = 0
    for arg in argv:
        key, _, vid = arg.partition("=")
        try:
            play, unlisted, tracks = parse(fetch(vid))
        except (OSError, ValueError) as exc:
            print(f"{key} {vid} not read: {exc}")
            code = 1
            continue
        print(key, vid, play, "unlisted" if unlisted else "NOT unlisted",
              ", ".join("/".join(t) for t in tracks) or "no caption tracks")
        if play != "OK":
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
