"""Does a group's picture use the frame? Reads the cue sheets of `hfgroup.py review` and prints what is top-heavy, light below or small.

    python frame_use.py [--course PATH] u01 B          # one line per flagged stretch, or "frame use: ok"
    python frame_use.py [--course PATH] u01 B --json   # + every frame's numbers → u01/hf/B/review/frame-use.json

`hfgroup.py review` calls it at its end. It renders nothing: the full-size cue frames are deleted after each review, but
review/review-cues*.jpg keeps every one as a 480 px tile (4 frame px per tile px), which is enough to see where things
are. The label under each tile is compared with cues.json, so a sheet older than a re-timed film is refused, not misread.

Content = pixels that differ from the desk mat by more than DIFF; the mat's grid and the objects' shadows stay under it.
The tags along the top edge (y < TAGS) and the subtitle zone (y > 900) are not looked at.
  top-heavy  the box around all content ends above y = 700, so the lowest quarter of the usable height is bare mat
  light-low  the box reaches lower, but under 8 % of the drawn content sits in the bottom third of the usable height: one
             small tag or outline stands over bare mat, which the box alone cannot see
  small      the box around all content covers under 25 % of the area y 70–900 (an empty frame counts)
Each is printed when consecutive cue frames show it for 4 s or more, first cue frame to last: what stands between two
cues is not measured, so one flagged cue frame alone is never reported. A flagged line ends with the mean share of the
content in the bottom third (low_share in the JSON). Advice, not a gate: the exit code is 0 whatever it finds.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

H = None            # the hfgroup module, course already set: hfgroup.py passes itself, main() loads it
MAT = (31, 78, 74)  # the library's desk mat, --mat #1F4E4A in lib/desk.css; a course with another mat changes it here
DIFF = 26           # largest channel difference still read as mat: grid + JPEG noise reach 19, the shadow #143532 25
TAGS = 88           # the taped tags along the top edge end at about y = 84
FLOOR = 900         # the subtitle zone starts here
BANDS = {"top": (TAGS, 400), "middle": (400, 650), "lower": (650, FLOOR)}
THIRD = FLOOR - (FLOOR - TAGS) // 3   # the bottom third of the usable height starts here
AREA = 1920 * (FLOOR - 70)
RUN = 5             # a tile row or column belongs to the box when it holds this many content pixels (20 px of frame)
END_Y = 700         # calibrated on built groups: 620 missed a bare lower frame, 750 flagged accepted ones
SMALL = 0.25
LOW = 0.08          # calibrated on built groups: finds the lone tag under a bare lower frame, passes accepted layouts
SECONDS = 4.0
TILE_W, TILE_H, COLS, PER_SHEET, LABEL_H = 480, 270, 4, 24, 34  # the layout hfgroup.sheet() writes
S = 1920 // TILE_W


class NoSheets(Exception):
    pass


def tiles(unit, gid):
    """(cue id, group frame, tile as an int array) for every cue frame, from the sheets on disk."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(H.font_path_mono()), 22)
    moments = H.review_moments(unit, gid)
    out = []
    for k in range(0, len(moments), PER_SHEET):
        part = moments[k:k + PER_SHEET]
        sfx = "" if len(moments) <= PER_SHEET else f"-{k // PER_SHEET + 1}"
        p = H.proj_of(unit, gid) / "review" / f"review-cues{sfx}.jpg"
        if not p.exists():
            raise NoSheets(f"no {p.name}: run `hfgroup.py review {unit} {gid}` first")
        img = Image.open(p).convert("RGB")
        rows = (len(part) + COLS - 1) // COLS
        want = Image.new("RGB", (COLS * (TILE_W + 8) + 8, rows * (TILE_H + LABEL_H + 8) + 8), (16, 16, 16))
        old = f"{p.name} does not match work/cues.json (re-timed since?): run `hfgroup.py review {unit} {gid}` again"
        if img.size != want.size:
            raise NoSheets(old)
        d = ImageDraw.Draw(want)
        spots = [(8 + (i % COLS) * (TILE_W + 8), 8 + (i // COLS) * (TILE_H + LABEL_H + 8)) for i in range(len(part))]
        for (x, y), (lab, f) in zip(spots, part):
            d.text((x + 4, y + TILE_H + 4), f"{lab} f{f}", fill=(255, 246, 224), font=font)
        got, exp = np.asarray(img).astype(int), np.asarray(want).astype(int)
        for (x, y), (lab, f) in zip(spots, part):
            strip = (slice(y + TILE_H + 4, y + TILE_H + LABEL_H), slice(x, x + TILE_W))
            if (abs(got[strip] - exp[strip]).max(axis=2) > 100).sum() > 8:  # one changed digit moves far more
                raise NoSheets(old)
            out.append((lab, f, got[y:y + TILE_H, x:x + TILE_W]))
    return out


def measure(tile):
    """Content share per band and in the bottom third, vertical centre of mass and bounding box, in frame pixels (1920 × 1080)."""
    import numpy as np
    on = abs(tile - np.array(MAT)).max(axis=2) > DIFF
    on[:TAGS // S] = False
    on[FLOOR // S:] = False
    m = {k: round(float(on[a // S:b // S].mean()), 4) for k, (a, b) in BANDS.items()}
    ys, xs = np.flatnonzero(on.sum(axis=1) >= RUN), np.flatnonzero(on.sum(axis=0) >= RUN)
    m["bbox"], m["box_share"], m["mass_y"] = None, 0.0, None
    m["low_share"] = round(float(on[THIRD // S:].sum() / on.sum()), 4) if on.any() else 0.0
    if len(ys) and len(xs):
        x0, y0, x1, y1 = (int(v) * S for v in (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))
        m["bbox"] = [x0, y0, x1, y1]
        m["box_share"] = round((x1 - x0) * (y1 - y0) / AREA, 4)
        m["mass_y"] = round(float(np.nonzero(on)[0].mean()) * S)
    m["top_heavy"] = bool(m["bbox"] and m["bbox"][3] < END_Y)
    m["light_low"] = bool(m["bbox"] and not m["top_heavy"] and m["low_share"] < LOW)
    m["small"] = m["box_share"] < SMALL
    return m


def stretches(frames, key):
    """Runs of consecutive cue frames with frames[i][key] that last SECONDS or more, first cue frame to last."""
    run = []
    for fr in frames + [None]:
        if fr and fr[key]:
            run.append(fr)
            continue
        if run and (run[-1]["frame"] - run[0]["frame"]) / H.FPS >= SECONDS:
            yield run
        run = []


def line(run, word):
    a, b = run[0], run[-1]
    boxes = [f["bbox"] for f in run if f["bbox"]]
    box = "empty"
    if boxes:
        box = "bbox x {}–{} y {}–{}".format(*(fn(v) for fn, v in zip((min, max, min, max), zip(*[(q[0], q[2], q[1], q[3]) for q in boxes]))))
    low = sum(f["low_share"] for f in run) / len(run)
    return (f"frame use: {word} {a['id']}..{b['id']} f{a['frame']}–{b['frame']} "
            f"({(b['frame'] - a['frame']) / H.FPS:.1f} s, {len(run)} cues) {box}, lower third {low:.0%}")


FLAGS = (("top_heavy", "top-heavy"), ("light_low", "light-low"), ("small", "small"))


def report(unit, gid, write_json=False, hf=None):
    """Print the flagged stretches of a group. `hf`: the hfgroup module in use (run as a script it is __main__, and a
    second import of it would have no course)."""
    global H
    H = hf or H
    if unit == "kit":  # a sheet of components, not a film
        return
    try:
        frames = [{"id": lab, "frame": f, **measure(t)} for lab, f, t in tiles(unit, gid)]
    except NoSheets as e:
        print(f"frame use: not measured, {e}")
        return
    lines = [line(r, w) for key, w in FLAGS for r in stretches(frames, key)]
    print("\n".join(lines) or "frame use: ok")
    if write_json:
        out = H.proj_of(unit, gid) / "review/frame-use.json"
        out.write_text(json.dumps({"unit": unit, "group": gid, "flags": lines, "frames": frames}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("frame use:", H.rel(out))


def main(argv):
    course, argv = coursekit.pop_course(argv)
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2 or any(a not in ("--json",) for a in argv if a.startswith("--")):
        print(__doc__)
        return 2
    import hfgroup
    hfgroup.COURSE = coursekit.find_course(course)
    hfgroup.CFG = coursekit.load(hfgroup.COURSE)
    try:
        report(*args, write_json="--json" in argv, hf=hfgroup)
    except (Exception, SystemExit) as e:  # advice never fails a caller
        print(f"frame use: not measured, {type(e).__name__}: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
