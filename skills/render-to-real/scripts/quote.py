"""Stage 5: turn prompt packs + guides into exact fal requests, price them, and freeze them for approval.

  quote.py draft    --project P --plan PLAN --resolution R --batch NAME [--only G01,G02] [--seed N]
      one job folder per segment under <restyle>/jobs/NAME/<seg>/ with the request; local files stay
      {"$file": path} until `fal_jobs.py upload` (free) swaps in fal CDN URLs
  quote.py finalize --project P --batch NAME [--offline]
      validates each uploaded request against the endpoint's saved OpenAPI schema, prices it from the
      profile (and the live price API unless --offline), writes quote.json, moves the job to
      awaiting_approval, and writes jobs/NAME/BATCH.md: the table the user approves with a cap
--offline quotes can't be approved (no live price check); use them to show a planning table only.
"""
import argparse
import json
import math
from pathlib import Path

import fal_jobs
import pricing
from segment import max_seconds as segment_max
from r2r_common import Project, Stop, digest, load_profile, now, read_json, require, write_json


def build_input(profile, pack, guide_file, resolution, seconds, frames, seed=None):
    refs = [{"$file": r["file"]} for r in pack["refs"] if r["role"] != "first_frame"]
    first = next(({"$file": r["file"]} for r in pack["refs"] if r["role"] == "first_frame"), None)
    values = {"$guide": {"$file": guide_file}, "$guide_list": [{"$file": guide_file}], "$ref_images": refs,
              "$ref_image_first": refs[0] if refs else None, "$anchor_first": first, "$frames": frames,
              "$auto_refs": None if refs else profile["pricing"].get("auto_refs", {}).get("count"),
              "$prompt": pack["text"], "$resolution": resolution, "$seed": seed,
              "$duration_int_str": str(max(math.ceil(seconds - 1e-9), profile["input"].get("min_out_s", 0))),
              "$duration_int": max(math.ceil(seconds - 1e-9), profile["input"].get("min_out_s", 0))}
    out = {}
    for field, src in profile["payload"].items():
        v = values[src] if isinstance(src, str) and src.startswith("$") else src
        if v is None or v == []:
            continue                     # optional inputs we don't have are left out, not sent as null
        out[field] = v
    return out


def draft(project, plan_path, resolution, batch, only=None, seed=None, dry_run=False):
    plan = read_json(plan_path)
    profile = load_profile(plan["model"])
    require(resolution in profile["resolutions"], f"{resolution} not offered by {profile['id']}")
    pdir = project.work("prompts", Path(plan_path).stem)
    gdir = project.work("guides", Path(plan_path).stem)
    made = []
    for seg in plan["segments"]:
        if only and seg["id"] not in only:
            continue
        pack = read_json(pdir / f"{seg['id']}.json")
        errs = [i for i in pack["lint"] if i.startswith("ERROR")]
        require(dry_run or not errs, f"{seg['id']}: prompt pack has lint errors; fix them first:\n  " + "\n  ".join(errs))
        g = read_json(gdir / seg["id"] / "guide.json")
        require(g["plan_segment"] == seg, f"{seg['id']}: guide was built from a different plan; rebuild guides")
        want = tuple(profile["guide"].get("size", {}).get(resolution) or (project.width, project.height))
        require(tuple(g["size"]) == want, f"{seg['id']}: guide is {g['size']}, {resolution} wants {list(want)}")
        lim = segment_max(profile, resolution)
        require(seg["seconds"] <= lim + 1e-6, f"{seg['id']}: {seg['seconds']:.2f} s is over {profile['id']}'s "
                                              f"{lim} s at {resolution}; use another resolution or route")
        inp = build_input(profile, pack, g["file"], resolution, seg["seconds"], seg["frames"], seed)
        job = project.work("jobs", batch, seg["id"])
        fal_jobs.draft(job, {"endpoint": profile["endpoint"], "input": inp})
        write_json(job / "context.json", {"plan": str(Path(plan_path).resolve()), "segment": seg["id"],
                                          "model": profile["id"], "resolution": resolution,
                                          "guide_sha256": g["sha256"], "prompt_pack": pack["segment"],
                                          "n_refs": len([r for r in pack["refs"] if r["role"] != "first_frame"]),
                                          "seconds": seg["seconds"], "frames": seg["frames"], "shots": seg["shots"],
                                          "segment_layout": {k: seg[k] for k in ("frames", "pre_roll", "post_roll",
                                                                                "hold_pad", "ledger")},
                                          "dry_run": dry_run, "lint_errors": errs})
        made.append(job)
    return made


def line_items(profile, seg_like, resolution, n_refs):
    usd = pricing.segment_usd(seg_like, profile, resolution, n_images=n_refs)
    p = profile["pricing"]
    return [{"label": f"{profile['id']} {resolution}, {seg_like['frames']} frames, {n_refs} reference images",
             "usd": round(usd, 4), "formula": p["kind"], "source": profile["verified"]}], usd


def finalize(project, batch, offline=False, key=None):
    root = project.work("jobs", batch)
    jobs = sorted(p.parent for p in root.glob("*/state.json"))
    require(jobs, f"No jobs in {root}")
    rows, total = [], 0.0
    live_cache = {}
    for job in jobs:
        st = read_json(job / "state.json")
        if st["status"] == "draft" and offline:          # no key yet: validate with placeholder URLs
            spec = read_json(job / "draft.json")
            spec["input"] = _placeholder_urls(spec["input"])
        elif st["status"] == "ready":
            spec = read_json(job / "ready.json")
        else:
            rows.append((job.name, st["status"], None, ""))
            continue
        ctx = read_json(job / "context.json")
        profile = load_profile(ctx["model"])
        sch_name = profile["endpoint"].replace("/", "__") + ".json"
        sch_path = next((p for p in (project.work("schemas", sch_name), project.work("research", "schemas", sch_name))
                         if p.is_file()), project.work("schemas", sch_name))
        require(sch_path.is_file(), f"No saved schema for {profile['endpoint']}: run "
                                    f"fal_jobs.py schema --endpoint {profile['endpoint']} --out {sch_path.parent}")
        problems = fal_jobs.validate_input(spec["input"], read_json(sch_path))
        require(not problems, f"{job.name}: request does not fit the endpoint schema:\n  " + "\n  ".join(problems))
        seg_like = dict(ctx.get("segment_layout") or {"frames": ctx["frames"]}, images=ctx.get("images", 1))
        items, usd = line_items(profile, seg_like, ctx["resolution"], ctx["n_refs"])
        live = None
        if not offline:
            if profile["endpoint"] not in live_cache:
                live_cache[profile["endpoint"]] = fal_jobs.price(profile["endpoint"], key)
            live = live_cache[profile["endpoint"]]
            check_live(profile, live)
        quote = {"endpoint": spec["endpoint"], "input": spec["input"], "line_items": items,
                 "estimate_usd": round(usd, 4), "currency": "USD", "live_price": live, "offline": offline,
                 "context": ctx, "quoted_at": now()}
        require(offline or not ctx.get("dry_run"), f"{job.name} was drafted with --dry-run (lint errors allowed); "
                                                    f"it can only be priced --offline, never approved")
        if offline:
            write_json(job / "quote.offline.json", quote)
            rows.append((job.name, "offline estimate", usd, " ".join(ctx["shots"])))
        else:
            fal_jobs.prepare(job, quote)
            rows.append((job.name, "awaiting approval", usd, " ".join(ctx["shots"])))
        total += usd
    md = [f"# Batch {batch}", "", f"Priced {now()}{' (OFFLINE ESTIMATE, not approvable)' if offline else ''}.", "",
          "| job | status | USD | shots |", "|---|---|---|---|"]
    md += [f"| {j} | {s} | {'' if u is None else f'{u:.2f}'} | {sh} |" for j, s, u, sh in rows]
    md += ["", f"**Total: ${total:.2f}**", "",
           "To approve, the user states a cap in their own words; record it with",
           f"`fal_jobs.py approve --job ... --message-file approval.txt --cap <USD>`."]
    (root / "BATCH.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return rows, total


def _placeholder_urls(v):
    if isinstance(v, dict) and set(v) == {"$file"}:
        return "https://placeholder.invalid/" + Path(v["$file"]).name
    if isinstance(v, dict):
        return {k: _placeholder_urls(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_placeholder_urls(x) for x in v]
    return v


def check_live(profile, live):
    return pricing.check_live(profile, live)


def calibrate(profile_id, key, accept=False):
    """Read the live unit price for a profile's endpoint; with accept=True record it as the profile's live_check."""
    prof = load_profile(profile_id)
    live = fal_jobs.price(prof["endpoint"], key)
    got = next((p for p in live["data"].get("prices") or [] if p.get("endpoint_id") == prof["endpoint"]), None)
    require(got, f"No live price for {prof['endpoint']}")
    print(f"live: {got.get('unit_price')} {got.get('currency', 'USD')} per {got.get('unit')}  |  profile pricing: "
          f"{json.dumps(prof['pricing'])[:300]}")
    if accept:
        matched = pricing.matching_rate(prof, float(got["unit_price"]))
        require(matched, f"Live unit price {got['unit_price']} per {got.get('unit')} matches none of the profile's rates; "
                         f"update models/{profile_id}.json from the model page (with a dated source) before accepting")
        path = Path(prof["_path"])                       # the file load_profile actually read
        raw = json.loads(path.read_text())
        raw["pricing"]["live_check"] = {"unit_price": float(got["unit_price"]), "unit": got.get("unit"),
                                        "matches": matched, "checked_at": now(), "source": live["source"]}
        path.write_text(json.dumps(raw, indent=2) + "\n")
        print(f"recorded live_check ({matched}) in {path}")
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calibrate", help="read the live unit price; --accept records it in the profile")
    c.add_argument("--model", required=True)
    c.add_argument("--accept", action="store_true")
    c.add_argument("--keychain-service", default="fal-api-key")
    c.add_argument("--project", help="restyle.json (to find its .env)")
    c.add_argument("--env-file")
    d = sub.add_parser("draft")
    d.add_argument("--project", required=True)
    d.add_argument("--plan", required=True)
    d.add_argument("--resolution", required=True)
    d.add_argument("--batch", required=True)
    d.add_argument("--only")
    d.add_argument("--seed", type=int)
    d.add_argument("--dry-run", action="store_true", help="draft despite prompt-lint errors for offline schema/price "
                                                          "checks only; such jobs can never be approved")
    f = sub.add_parser("finalize")
    f.add_argument("--project", required=True)
    f.add_argument("--batch", required=True)
    f.add_argument("--offline", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "calibrate":
        env = a.env_file or fal_jobs.env_file_for([a.project] if a.project else [])
        calibrate(a.model, fal_jobs.fal_key(a.keychain_service, env), a.accept)
        return
    project = Project(a.project)
    if a.cmd == "draft":
        jobs = draft(project, a.plan, a.resolution, a.batch, set(a.only.split(",")) if a.only else None, a.seed,
                     a.dry_run)
        print(f"drafted {len(jobs)} job(s) in {project.work('jobs', a.batch)}; next: fal_jobs.py upload --job ...")
    else:
        cred = project.cfg.get("credential", {})
        env = (project.root / cred["env_file"]) if cred.get("env_file") else None
        key = None if a.offline else fal_jobs.fal_key(cred.get("keychain_service", "fal-api-key"), env)
        rows, total = finalize(project, a.batch, a.offline, key)
        for r in rows:
            print(f"{r[0]}: {r[1]} {'' if r[2] is None else f'${r[2]:.2f}'}  {r[3]}")
        print(f"total ${total:.2f}; table in {project.work('jobs', a.batch, 'BATCH.md')}")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
