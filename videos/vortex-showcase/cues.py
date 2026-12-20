#!/usr/bin/env python3
"""Turn the storyboard's cues into times: STORYBOARD.md + word timings -> work/cues.json.

  ../../.venv-mv/bin/python cues.py          # writes work/cues.json and prints the table
  ../../.venv-mv/bin/python cues.py --check  # prints only; exit 1 if a cue cannot be placed

A cue is the second column of a scene's beat table:
  "words"        the start of the first quoted word, found in that scene's narration
  "words"+0.5    the same, plus seconds
  start          the scene's span start
  end / end+1.2  the scene's last word, plus seconds (inside its hold)
Word times come from work/align/lyrics.json (align_lyrics.py on work/narration.wav);
spans from work/scenes.json. Frames are at 50 fps.
"""
import argparse, json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
FPS = 50
norm = lambda w: re.sub(r"[^a-z0-9]+", "", w.lower())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    scenes = {s["id"]: s for s in json.loads((HERE / "work/scenes.json").read_text())["scenes"]}
    words = {}
    for line in json.loads((HERE / "work/align/lyrics.json").read_text())["lines"]:
        words.setdefault(line["section"], []).extend(
            (norm(w["text"]), w["start"]) for w in line["words"] if norm(w["text"]))
    cues, bad, scene = [], [], None
    for raw in (HERE / "STORYBOARD.md").read_text().splitlines():
        m = re.match(r"## Scene (\S+)", raw)
        if m:
            scene = m.group(1); continue
        m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]*)\|", raw)
        if not (m and scene):
            continue
        n, cue = m.group(1), m.group(2)
        cid = f"{scene}.{n}"; s = scenes[scene]
        off = re.search(r"\+\s*([0-9.]+)\s*$", cue); plus = float(off.group(1)) if off else 0.0
        q = re.search(r'"([^"]+)"', cue)
        if q:
            want = [norm(x) for x in q.group(1).split() if norm(x)]; ws = words.get(scene, [])
            hit = next((i for i in range(len(ws) - len(want) + 1)
                        if [w for w, _ in ws[i:i + len(want)]] == want), None)
            if hit is None:
                bad.append(f"{cid}: {cue!r} is not in {scene}'s narration"); continue
            t = ws[hit][1] + plus
        elif cue.startswith("start"):
            t = s["span_start"] + plus
        elif cue.startswith("end"):
            t = s["audio_end"] + plus
        else:
            bad.append(f"{cid}: cannot read cue {cue!r}"); continue
        if not (s["span_start"] - 1e-6 <= t <= s["span_end"] + 1e-6):
            bad.append(f"{cid}: {t:.2f} s is outside {scene}'s span {s['span_start']}-{s['span_end']}")
        cues.append({"id": cid, "scene": scene, "cue": cue, "t": round(t, 3), "frame": round(t * FPS),
                     "what": m.group(3).strip()[:90]})
    for i in range(1, len(cues)):
        if cues[i]["t"] < cues[i - 1]["t"] - 1e-6:
            bad.append(f"{cues[i]['id']} ({cues[i]['t']}) comes before {cues[i-1]['id']} ({cues[i-1]['t']})")
    for c in cues:
        print(f"{c['id']:8} {c['t']:8.3f} s  f{c['frame']:5}  {c['cue']}")
    for b in bad:
        print("PROBLEM", b)
    if not a.check and not bad:
        out = {"fps": FPS, "duration": json.loads((HERE / 'work/scenes.json').read_text())["duration_sec"],
               "scenes": [{k: s[k] for k in ("id", "title", "span_start", "span_end", "audio_start", "audio_end")}
                          for s in scenes.values()], "cues": cues}
        (HERE / "work/cues.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote work/cues.json: {len(cues)} cues")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
