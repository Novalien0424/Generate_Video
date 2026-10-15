"""Price formulas per billing kind. Each profile names its kind and carries its own dated numbers.

Estimates for planning and quoting. quote.py also reads the live unit price before any approval; the
actual charge is settled from the fal dashboard after the first job of each model. Never edit a profile
price without a dated source in its `verified` block.

`seg` is a plan segment (frames, pre_roll, post_roll, hold_pad, ledger) or a lookdev context
({"frames": 0, "images": n}). Per-shot billing attributes roll and hold frames to the outer shots.
"""
import math

from r2r_common import Stop


def shot_seconds(seg, fps):
    """Seconds per shot as the model sees them: the outer shots carry the roll and hold frames."""
    led = seg.get("ledger")
    if not led:
        return [seg["frames"] / fps]
    out = []
    for i, e in enumerate(led):
        f = e["guide_b"] - e["guide_a"]
        if i == 0:
            f += seg.get("pre_roll", 0)
        if i == len(led) - 1:
            f += seg.get("post_roll", 0) + seg.get("hold_pad", 0)
        out.append(f / fps)
    return out


def h3_latents(sec):
    """Latent frames for an H3 reference video at 24 fps, fitted to fal's published table
    (2 s -> 12, 5 s -> 32, 10 s -> 67, 15 s -> 102); 2-5 s interpolated (unverified)."""
    if sec <= 2:
        return 12
    if sec < 5:
        return 12 + (sec - 2) * 20 / 3
    return 7 * sec - 3


def segment_usd(seg, profile, resolution, n_images=None, n_videos=1):
    p = profile["pricing"]
    kind = p["kind"]
    imgs = profile.get("plan_ref_images", profile.get("refs", {}).get("recommended", 0)) if n_images is None else n_images
    if kind == "per_image":
        return p["usd_per_image"].get(resolution, p["usd_per_image"].get("*")) * seg.get("images", 1)
    if kind == "per_image_plus_inputs":
        return (p["usd_per_image"] + p["usd_per_extra_input"] * max(0, imgs - 1)) * seg.get("images", 1)
    fps = profile["guide"]["fps"]
    sec = seg["frames"] / fps
    if kind == "per_output_second":
        rate = p["usd_per_s"].get(resolution, p["usd_per_s"].get("*"))
        return rate * max(sec, p.get("min_billed_s", 0))
    if kind == "h3_per_shot":
        t = p["tokens"]
        total = p.get("fee_per_request", 0)
        auto = p.get("auto_refs", {})
        if imgs == 0 and auto:                     # no references -> H3 generates some, billed per image + tokens
            imgs = auto["count"]
            total += auto["usd_each"] * auto["count"]
        for s in shot_seconds(seg, fps):
            total += p["usd_per_s"][resolution] * max(p["min_billed_s_per_shot"], math.ceil(s - 1e-9))
            tok = h3_latents(s) * t["per_latent"][resolution] * (1 if n_videos else 0) + imgs * t["image_each"]
            total += max(0, tok - t["free_per_shot"]) / 1000 * t["usd_per_1k"]
        return total
    if kind == "seedance_tokens":
        w, h = profile["output_size"][resolution]
        out_s = sec                      # bill the full length; a shortfall only makes it cheaper
        in_s = sec * n_videos
        tokens = h * w * (in_s + out_s) * 24 / 1024
        factor = p["video_ref_factor"] if n_videos else 1.0
        return tokens * p["token_usd_per_1k"][resolution] / 1000 * factor
    if kind == "per_megapixel":
        w, h = profile["output_size"][resolution]
        mp = w * h * seg["frames"] / 1e6
        return p["usd_per_mp"] * (math.ceil(mp) if p.get("round_up_mp") else mp)
    raise Stop(f"Unknown pricing kind {kind!r} in {profile['id']}")


def profile_rates(profile):
    """Every unit rate the profile states, as (name, value), for matching a live unit price."""
    p = profile["pricing"]
    out = []
    for key in ("usd_per_s", "usd_per_image", "token_usd_per_1k"):
        for res, v in (p.get(key) or {}).items() if isinstance(p.get(key), dict) else []:
            out.append((f"{key}[{res}]", float(v)))
    for key in ("usd_per_mp", "usd_per_image", "usd_per_extra_input", "fee_per_request", "usd_per_minute"):
        if isinstance(p.get(key), (int, float)):
            out.append((key, float(p[key])))
    return out


def matching_rate(profile, unit_price):
    return next((name for name, v in profile_rates(profile) if abs(v - unit_price) < 1e-9), None)


def check_live(profile, live):
    """The live unit price must equal the value recorded at calibration (which itself had to match a profile
    rate). Fails closed when the profile was never calibrated. Pure: no network."""
    exp = profile["pricing"].get("live_check")
    if not exp:
        raise Stop(f"models/{profile['id']}.json has no pricing.live_check. Run `quote.py calibrate --model "
                   f"{profile['id']} --accept` with the user's key (it refuses unless the live price matches a profile rate)")
    prices = ((live or {}).get("data") or {}).get("prices") or []
    got = next((x for x in prices if x.get("endpoint_id") == profile["endpoint"]), None)
    if not got:
        raise Stop(f"No live price for {profile['endpoint']} in the quote's live price check")
    if not (abs(float(got["unit_price"]) - exp["unit_price"]) < 1e-9 and got.get("unit") == exp["unit"]):
        raise Stop(f"Live price {got.get('unit_price')} per {got.get('unit')} differs from the profile's "
                   f"{exp['unit_price']} per {exp['unit']}: update models/{profile['id']}.json before quoting")
