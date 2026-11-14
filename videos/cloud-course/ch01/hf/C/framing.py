"""framing.py — group C's framing audit (imported by build.py; nothing here is shared).

Replicates the library camera (bobo-core.js `camera()`: sequential moves, cut, punch; shakes ignored)
from the same keyframe lists build.py emits as JS, then walks every frame of a scene and reports:
  * labels (sign plates, step badges, the parked card and its tag, tags, signs, board, dial, chips):
    partly cut by a frame edge — they must be fully in or fully out;
  * pictures / the phone / panels: a sliver at an edge (visible, but less than `minfrac` of it);
  * the 示意 corner badge sitting over the phone screen or a picture/label.
A cut is tolerated only while the camera moves and for at most `grace` consecutive frames.
"""
import math

W, H = 1920, 1080
DEMO = (48, 40, 176, 104)  # 示意 badge, screen px (bobo.css .bb-demo, 40 px type)
RESERVED = (1630, 960, 1920, 1080)  # the corner mark's tab (TREATMENT ## Brand): nothing a viewer must read under it


def _ease(name):
    if name in (None, "inOut2"):
        return lambda u: 2 * u * u if u < 0.5 else 1 - (-2 * u + 2) ** 2 / 2
    if name == "out2":
        return lambda u: 1 - (1 - u) ** 2
    if name == "out3":
        return lambda u: 1 - (1 - u) ** 3
    if name == "inOut3":
        return lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
    if name == "sine":
        return lambda u: -(math.cos(math.pi * u) - 1) / 2
    if name == "expo":
        return lambda u: 1.0 if u >= 1 else 1 - 2 ** (-10 * u)
    if name == "none":
        return lambda u: u
    raise KeyError(name)


def moves_of(cams):
    """cams: [("cut", f, to) | ("move", f0, f1, to, ease?, blur?) | ("punch", f, z, dur)] → library move records."""
    out = []
    for c in cams:
        if c[0] == "cut":
            out.append((c[1] - 0.02, c[1] - 0.01, c[2], "none"))
        elif c[0] == "move":
            out.append((c[1], c[2], c[3], c[4] if len(c) > 4 and c[4] else "inOut2"))
        elif c[0] == "punch":
            out.append((c[1] - c[3], c[1], {"zMul": c[2]}, "expo"))
    return sorted(out, key=lambda m: m[0])


def cam_at(moves, f, start=None):
    c = dict(start or {"cx": 960, "cy": 540, "z": 1})
    for f0, f1, to, ease in moves:
        if f < f0:
            break
        g = {"cx": to.get("cx", c["cx"]), "cy": to.get("cy", c["cy"]),
             "z": to["z"] if "z" in to else c["z"] * to["zMul"] if "zMul" in to else c["z"]}
        if f <= f1:
            u = _ease(ease)(max(0.0, min(1.0, (f - f0) / max(1e-6, f1 - f0))))
            return {k: c[k] + (g[k] - c[k]) * u for k in c}
        c = g
    return c


def to_screen(r, k):
    x0, y0, x1, y1 = r
    s = lambda x, y: ((x - k["cx"]) * k["z"] + W / 2, (y - k["cy"]) * k["z"] + H / 2)
    a, b = s(x0, y0), s(x1, y1)
    return (a[0], a[1], b[0], b[1])


def _vis(r):
    x0, y0, x1, y1 = r
    w = max(0.0, min(W, x1) - max(0.0, x0))
    h = max(0.0, min(H, y1) - max(0.0, y0))
    return w * h, (x1 - x0) * (y1 - y0), w, h


def audit(name, cams, objs, dur, start=None, demo=None, grace=10, slack=1.0, margin=20.0):
    """objs: [(label, kind, rect | f -> rect, f_from, f_to, minfrac)] in world px. Returns problem strings."""
    moves = moves_of(cams)
    probs, runs = [], {}
    prev = None
    for f in range(dur):
        k = cam_at(moves, f, start)
        moving = prev is not None and any(abs(k[a] - prev[a]) > 1e-6 for a in k)
        prev = k
        for o in objs:
            lab, kind, rect, fa, fb = o[:5]
            if not (fa <= f < fb):
                continue
            r = rect(f) if callable(rect) else rect
            sr = to_screen(r, k)
            vis, area, _, _ = _vis(sr)
            bad = False
            if kind in ("label", "hang"):
                # fully in, with a clear margin (a plate touching the edge reads as cut), or fully out;
                # hanging signs hang from the top edge by design
                top = -slack if kind == "hang" else margin
                inside = sr[0] >= margin and sr[1] >= top and sr[2] <= W - margin and sr[3] <= H - margin
                bad = vis > slack * 10 and not inside
            else:
                minfrac = o[5] if len(o) > 5 else 0.3
                bad = 0 < vis and vis / area < minfrac
            key = lab
            if bad:
                runs.setdefault(key, []).append((f, moving))
            else:
                _flush(name, key, runs, probs, grace)
        # the reserved corner: no label, picture or phone part under the brand tab in a settled frame
        for o in objs:
            lab, kind, rect, fa, fb = o[:5]
            if not (fa <= f < fb):
                continue
            sr = to_screen(rect(f) if callable(rect) else rect, k)
            key = "brand corner over " + lab
            if sr[0] < RESERVED[2] and sr[2] > RESERVED[0] and sr[1] < RESERVED[3] and sr[3] > RESERVED[1]:
                runs.setdefault(key, []).append((f, moving))
            else:
                _flush(name, key, runs, probs, grace)
        if demo and demo[0] <= f < demo[1]:
            for o in objs:
                lab, kind, rect, fa, fb = o[:5]
                if not (fa <= f < fb) or kind in ("phone",):
                    continue
                sr = to_screen(rect(f) if callable(rect) else rect, k)
                key = "示意 over " + lab
                if sr[0] < DEMO[2] and sr[2] > DEMO[0] and sr[1] < DEMO[3] and sr[3] > DEMO[1]:
                    runs.setdefault(key, []).append((f, moving))
                else:
                    _flush(name, key, runs, probs, grace)
    for key in list(runs):
        _flush(name, key, runs, probs, grace)
    return probs


def _flush(name, key, runs, probs, grace):
    r = runs.pop(key, None)
    if not r:
        return
    static = [f for f, mv in r if not mv]
    if len(r) > grace or static:
        probs.append(f"{name}: {key} cut/sliver frames {r[0][0]}–{r[-1][0]} ({len(r)} f, {len(static)} static)")
