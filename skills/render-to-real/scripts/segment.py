"""Stage 1: plan generation segments from the shot list and one model profile. Free; no network.

A segment is one model request: one or more consecutive shots sent as one guide video, plus roll frames
(real handle frames) and, only if unavoidable, held pad frames. Every cut frame of every shot lands in
exactly one segment, and the ledger records where it sits in the guide, so the take can be cut back
frame-exactly later.

Hard breaks (never inside one segment):
  - location change, or any character's look changes between the two shots
  - a shot flagged "isolate" (text inserts, on-screen transformations, anything that needs its own prompt)
  - a dissolve into the next shot (the edit needs real handle frames on both sides)
  - profile.multi_shot is false (one shot per request)
Within a run of compatible shots, a dynamic programme picks the partition with the lowest estimated cost,
plus a small penalty per extra cut (fewer cuts per request = less for the model to get wrong).
"""
import argparse
import math

from r2r_common import Project, Stop, load_profile, now, require, transition_kind, write_json
import pricing


def hard_break(a, b, profile):
    if not profile.get("multi_shot", False):
        return "one shot per request (profile)"
    if a["location"] != b["location"]:
        return "location"
    if transition_kind(b["transition_in"]) in ("dissolve", "fade", "match_cut"):
        return f"{transition_kind(b['transition_in'])} into {b['id']}"
    same_group = a.get("group") and a.get("group") == b.get("group")   # designed in-shot look swaps
    if not same_group and ("isolate" in a["flags"] or "isolate" in b["flags"]):
        return "isolated shot"
    if not same_group:
        for c in set(a["looks"]) & set(b["looks"]):
            if a["looks"][c] != b["looks"][c]:
                return f"look change ({c})"
    return None


def runs(shots, profile):
    out, cur, reasons = [], [shots[0]], []
    for a, b in zip(shots, shots[1:]):
        why = hard_break(a, b, profile)
        if why:
            out.append(cur)
            reasons.append((a["id"], b["id"], why))
            cur = [b]
        else:
            cur.append(b)
    out.append(cur)
    return out, reasons


def legal_frames(n, profile):
    """Smallest legal guide length >= n on the model's frame grid (k*mult + add), within limits."""
    fps = profile["guide"]["fps"]
    lo = math.ceil(profile["input"]["min_s"] * fps - 1e-9)
    n = max(n, lo)
    grid = profile["guide"].get("frame_grid")
    if grid:
        m, add = grid["mult"], grid["add"]
        n = add + m * max(0, math.ceil((n - add) / m))
    return n


def max_seconds(profile, resolution=None):
    if resolution == "__abs__":
        return profile["input"]["max_s"]
    by_res = profile["input"].get("max_s_by_res", {})
    return by_res.get(resolution or profile.get("plan_resolution"), profile["input"]["max_s"])


def build_segment(group, profile, fps, resolution=None):
    """Lay out one segment: roll frames from real handles first, hold-pad only what is left.
    min_tail_frames reserves frames after the last cut frame for models that may return a shorter take."""
    want_pre = int(round(profile["guide"].get("roll_s", 0) * fps))
    tail_min = profile["guide"].get("min_tail_frames", 0)
    want_post = max(want_pre, tail_min)
    first, last = group[0], group[-1]
    pre = min(first["pre"], want_pre)
    post = min(last["post"], want_post)
    body = sum(s["n"] for s in group)
    tail_hold = max(0, tail_min - post)              # handles too short for the reserve: hold the rest
    target = legal_frames(pre + body + post + tail_hold, profile)
    # extend with more real handle frames before holding: after first, then before
    extra = target - (pre + body + post + tail_hold)
    more_post = min(extra, last["post"] - post)
    post += more_post
    extra -= more_post
    more_pre = min(extra, first["pre"] - pre)
    pre += more_pre
    extra -= more_pre
    hold = tail_hold + extra          # held copies of the final frame; trimmed after generation
    total = pre + body + post + hold
    max_f = int(math.floor(max_seconds(profile, resolution) * fps + 1e-9))
    if total > max_f:
        return None
    ledger, pos = [], pre
    for s in group:
        ledger.append({"id": s["id"], "guide_a": pos, "guide_b": pos + s["n"], "song_a": s["song_a"],
                       "song_b": s["song_b"], "render_first": s["cut_first"]})
        pos += s["n"]
    return {"shots": [s["id"] for s in group], "pre_roll": pre, "post_roll": post, "hold_pad": hold,
            "frames": total, "seconds": round(total / fps, 4), "cuts": len(group) - 1, "ledger": ledger}


def plan_run(group, profile, fps, cut_penalty, resolution=None):
    """Min-cost contiguous partition of one run (O(n^2), runs are short)."""
    n = len(group)
    best = [(0.0, None)] + [(math.inf, None)] * n
    max_cuts = profile["input"].get("max_cuts", 0)
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            if j - i - 1 > max_cuts:
                break
            seg = build_segment(group[i:j], profile, fps, resolution)
            if seg is None and j - i == 1:
                # one shot over this resolution's limit: plan it at the model's absolute limit and flag it,
                # so it can go out at a lower resolution or on another route; over the absolute limit stops
                seg = build_segment(group[i:j], profile, fps, resolution="__abs__")
                if seg is None:
                    raise Stop(f"{group[i]['id']} alone is longer than {profile['id']} accepts at any resolution "
                               f"({profile['input']['max_s']} s); split the shot in Blender or pick another model")
                seg["over_resolution_limit"] = resolution or profile["plan_resolution"]
            if seg is None:
                break
            soft = profile["input"].get("soft_max_s")
            over = max(0.0, seg["seconds"] - soft) if soft else 0.0
            cost = (pricing.segment_usd(seg, profile, (resolution if resolution in profile["resolutions"]
                                                       else profile["plan_resolution"]))
                    + cut_penalty * seg["cuts"] + over * 1.0)
            if best[i][0] + cost < best[j][0]:
                best[j] = (best[i][0] + cost, (i, seg))
    segs, j = [], n
    while j:
        i, seg = best[j][1]
        segs.append(seg)
        j = i
    return segs[::-1]


def plan(project, profile, cut_penalty=0.05, only=None, resolution=None):
    fps = project.fps
    require(profile["guide"]["fps"] == fps,
            f"Guide fps {profile['guide']['fps']} differs from the project's {fps}; conform first")
    shots = project.shots()
    if only:
        keep = set(only)
        shots = [s for s in shots if s["id"] in keep]
        require(shots, "No shots match --only")
    groups, breaks = runs(shots, profile)
    segments = []
    for g in groups:
        for seg in plan_run(g, profile, fps, cut_penalty, resolution):
            sh = [s for s in g if s["id"] in seg["shots"]]
            looks = {}
            for s in sh:
                for c, lk in s["looks"].items():
                    for x in (lk if isinstance(lk, list) else [lk]):
                        looks.setdefault(c, [])
                        if x not in looks[c]:
                            looks[c].append(x)
            seg.update({
                "id": f"G{len(segments) + 1:02d}", "location": sh[0]["location"], "looks": looks,
                "flags": sorted({f for s in sh for f in s["flags"]} |
                                ({"over_res_limit"} if seg.get("over_resolution_limit") else set())),
                "sing": [s["id"] for s in sh if s["sing"] not in ("none", "")],
                "est_usd": {r: round(pricing.segment_usd(seg, profile, r), 4) for r in profile["resolutions"]},
            })
            segments.append(seg)
    covered = [x["id"] for seg in segments for x in seg["ledger"]]
    require(covered == [s["id"] for s in shots], "Ledger does not cover every shot exactly once, in order")
    totals = {r: round(sum(s["est_usd"][r] for s in segments), 2) for r in profile["resolutions"]}
    return {
        "created": now(), "model": profile["id"], "endpoint": profile["endpoint"], "fps": fps,
        "resolution_limit": resolution or profile.get("plan_resolution"),
        "profile_checked": profile.get("verified"), "cut_penalty_usd": cut_penalty,
        "shots": len(shots), "segments": segments,
        "breaks": [{"after": a, "before": b, "why": w} for a, b, w in breaks],
        "est_total_usd": totals,
        "note": "Planning estimate from the profile's price table, not a quote. quote.py re-prices live.",
    }


def table(p):
    rows = ["| seg | shots | frames | s | roll pre/post | hold | cuts | looks | flags | " +
            " | ".join(f"${r}" for r in p["est_total_usd"]) + " |",
            "|---|---|---|---|---|---|---|---|---|" + "---|" * len(p["est_total_usd"])]
    for s in p["segments"]:
        looks = ", ".join(f"{c}:{'/'.join(v)}" for c, v in s["looks"].items())
        rows.append(f"| {s['id']} | {' '.join(s['shots'])} | {s['frames']} | {s['seconds']:.2f} | "
                    f"{s['pre_roll']}/{s['post_roll']} | {s['hold_pad']} | {s['cuts']} | {looks} | "
                    f"{','.join(s['flags'] + (['sing'] if s['sing'] else []))} | " +
                    " | ".join(f"{s['est_usd'][r]:.2f}" for r in p["est_total_usd"]) + " |")
    rows.append(f"\nTotal (planning estimate): " +
                ", ".join(f"{r} ${v:.2f}" for r, v in p["est_total_usd"].items()))
    return "\n".join(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="restyle.json")
    ap.add_argument("--model", required=True, help="profile id in the skill's models/ folder")
    ap.add_argument("--only", help="comma-separated shot ids (test batches)")
    ap.add_argument("--cut-penalty", type=float, default=0.05, help="USD-equivalent penalty per extra cut")
    ap.add_argument("--resolution", help="plan for this resolution's length limit (default: profile plan_resolution)")
    ap.add_argument("--out", help="default: <restyle>/plans/<model>.json")
    a = ap.parse_args(argv)
    project = Project(a.project)
    profile = load_profile(a.model)
    p = plan(project, profile, a.cut_penalty, a.only.split(",") if a.only else None, a.resolution)
    out = a.out or project.work("plans", f"{a.model}{'_' + a.only.replace(',', '-') if a.only else ''}.json")
    write_json(out, p)
    md = str(out).removesuffix(".json") + ".md"
    with open(md, "w", encoding="utf-8") as fh:
        fh.write(f"# Segment plan: {p['model']} ({p['endpoint']})\n\n{table(p)}\n\nBreaks:\n" +
                 "\n".join(f"- {b['after']} | {b['before']}: {b['why']}" for b in p["breaks"]) + "\n")
    print(table(p))
    print(f"\nwrote {out}\n      {md}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
