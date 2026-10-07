"""Stage 4: prepare each segment's prompt pack (references + prompt text) for one model. Free.

Inputs: the plan (segment.py), restyle/bible.json (style block, characters, looks, locations, per-shot flags),
restyle/beats.json (per-shot beat, timed events, what the Blender proxies stand for), approved lookdev
outputs (bible looks[].approved_refs; anchors/<SHOT>_fNNNN.png look plates and first-frame anchors;
plates/<SHOT>_fNNNN.png face-free plates; keyed by render frame, so they survive re-planning). Output per plan:

  prompts/<plan>/<seg>.json          refs in order with roles, timeline, rendered text, lint
  prompts/<plan>/PROMPTS.md          everything, for the user to review before any quote
  prompts/<plan>/<seg>.override.txt  optional hand edit; replaces the rendered text and is linted too

Reference policy comes from the model profile (refs.identity_policy):
  photoreal_required  H3, LTX, Wan: approved photoreal identity refs + a look plate of the SAME set;
                      Blender/CG character renders are refused (they pull the CG look in)
  no_photoreal_faces  Seedance via fal: photoreal faces in references are refused upstream, so identity comes
                      from stylized (CG) crops, realism from face-free plates and the prompt; photoreal
                      faces are refused here before they cost a refused request
"""
import argparse
import re
from pathlib import Path

import refprep
from r2r_common import Project, Stop, load_profile, now, read_json, require, write_json

ORDER = ["hsiaoyun", "hai", "mother", "father"]


# ---------------------------------------------------------------- references

def _src_ref(project, look, kind):
    """A Blender reference of one kind (face_front, front, ...) for a look, or None."""
    for p in project.bible["looks"][look]["source_refs"]:
        if Path(p).stem.endswith("_" + kind):
            return project.root / p
    return None


def _shot_image(project, kind, seg):
    """The approved anchor/plate for this segment: the first of its shots that has one (any render frame)."""
    for e in seg["ledger"]:
        hits = sorted(project.work(kind).glob(f"{e['id']}_f[0-9][0-9][0-9][0-9].png"))
        if hits:
            return hits[0]
    return None


def pick_refs(project, plan_name, seg, profile):
    pol = profile["refs"]["identity_policy"]
    max_n = profile["refs"]["max_images"]
    looks = project.bible["looks"]
    prepped = project.work("refs_prepped")
    refs = []

    def add(path, role, **kw):
        if path and Path(path).is_file():
            refs.append({"file": str(Path(path).resolve()), "role": role, **kw})

    shots = {s["id"]: s for s in project.shots()}
    first = shots[seg["ledger"][0]["id"]]
    if profile["refs"].get("first_frame_anchor"):                       # LTX: one photoreal first frame
        add(project.work("anchors", f"{first['id']}_f{first['cut_first'] - seg['pre_roll']:04d}.png"), "first_frame",
            photoreal_face=True, approved=True)
    else:
        if profile["refs"].get("look_plate"):
            add(_shot_image(project, "anchors", seg), "look_plate", photoreal_face=True, approved=True)
        chars = sorted(seg["looks"], key=lambda c: ORDER.index(c) if c in ORDER else 99)
        for c in chars:
            for look_id in seg["looks"][c]:
                lk = looks[look_id]
                if pol == "photoreal_required":
                    per_look = profile["refs"].get("per_look", 2)
                    approved = lk.get("approved") or dict(zip(("face", "body"), lk.get("approved_refs", [])))
                    for kind in ("face", "body")[:per_look]:     # per_look 0: identity comes from the anchor only
                        if approved.get(kind):
                            add(project.root / approved[kind], "identity", character=c, look=look_id, kind=kind,
                                photoreal_face=True, approved=True)
                else:                                             # stylized identity for Seedance
                    face = _src_ref(project, look_id, "face_front")
                    body = _src_ref(project, look_id, "front")
                    if face:
                        add(face, "identity", character=c, look=look_id, kind="face", photoreal_face=False,
                            approved=True, stylized=True)
                    if body:
                        add(refprep.prepare(body, prepped, figure=True), "identity", character=c, look=look_id,
                            kind="body", photoreal_face=False, approved=True, stylized=True)
        if profile["refs"].get("plate_role") == "face_free_plate":
            add(_shot_image(project, "plates", seg), "scene_plate", photoreal_face=False, approved=True)
    if len(refs) > max_n:                     # keep plates and each look's face first, then the rest in order
        key = lambda r: (r["role"] not in ("look_plate", "scene_plate", "first_frame"), r.get("kind") != "face")
        refs = sorted(refs, key=key)[:max_n]
    for i, r in enumerate(refs, 1):
        r["n"] = i
    return refs


# ---------------------------------------------------------------- timeline

def rel(project, seg, song_t):
    """Song seconds -> seconds inside this request's video (roll frames included)."""
    return (project.fi(song_t) - seg["ledger"][0]["song_a"] + seg["pre_roll"]) / project.fps


def timeline(project, seg, beats, shots_by_id):
    rows = []
    for e in seg["ledger"]:
        b = beats.get(e["id"], {})
        shot = shots_by_id[e["id"]]["shot"]
        cam = shot.get("camera", {})
        rows.append({"shot": e["id"], "t0": round(e["guide_a"] / project.fps, 2), "t1": round(e["guide_b"] / project.fps, 2),
                     "beat": b.get("beat", ""), "proxies": b.get("proxies", ""),
                     "events": [f"at {rel(project, seg, t):.1f} s {txt}" for t, txt in b.get("events", [])],
                     "camera": f"{cam.get('shot_size', '')}, {cam.get('lens_mm', '')} mm, {cam.get('move', '')}".strip(", "),
                     "lighting": shot.get("lighting", ""), "sing": shot.get("sing", "none")})
    return rows


def _first_sentence(text, limit):
    """The action of a beat, shortened: drop a leading framing clause ("Low wide from the plaza: ..."),
    which the guide video already carries, then keep the first sentence or clause up to `limit` chars."""
    head, sep, rest = text.partition(":")
    if sep and len(head) <= 90 and rest.strip():
        text = rest.strip()
        text = text[:1].upper() + text[1:]
    s = re.split(r"(?<=[.;])\s", text, maxsplit=1)[0]
    s = s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return s[:-1] + "." if s.endswith(";") else (s if s.endswith(".") else s + ".")


def _who_lines(project, refs, seg, tag):
    """One line per look: label, stable features, and which reference images carry it."""
    looks, chars = project.bible["looks"], project.bible["characters"]
    out = []
    for c in sorted(seg["looks"], key=lambda c: ORDER.index(c) if c in ORDER else 99):
        for look_id in seg["looks"][c]:
            ns = [r for r in refs if r.get("look") == look_id]
            bind = ", ".join(f"{tag(r['n'])} {'face' if r.get('kind') == 'face' else 'clothes and hair'}" for r in ns)
            inv = chars[c].get("invariants")
            line = looks[look_id]["description"] + (f"; {inv}" if inv else "")
            out.append(f"{line}{f' ({bind})' if bind else ''}.")
    return out


SING = {"full": "she sings at full voice; her mouth opens and closes exactly as the figure's mouth does",
        "soft": "she sings softly; her mouth moves exactly as the figure's mouth does",
        "hum": "she hums with closed lips", "falter": "her singing falters; mouth shapes follow the figure exactly"}


# ---------------------------------------------------------------- renderers

def render_h3(project, seg, refs, rows, profile):
    """H3 3d-to-video scene intent: what the proxies are, who is who, light and look; positives only.
    The video carries camera, positions and timing, so beats shrink until the text fits the model's limit
    (soft limit first, hard limit at worst). The short style line stays verbatim in every H3 prompt."""
    st, loc = project.bible["style"], project.bible["locations"][seg["location"]]
    tag = lambda n: f"Image {n}"
    plate = next((r for r in refs if r["role"] == "look_plate"), None)
    soft = profile.get("prompt", {}).get("soft_max_chars") or 10 ** 6
    hard = profile.get("prompt", {}).get("max_chars") or 10 ** 6
    variants = []
    for beat_len, keep_proxies, keep_inv in ((150, True, True), (110, True, True), (80, True, False),
                                             (60, False, False), (40, False, False)):
        parts = [f"Live-action footage of {loc}." + (f" {tag(plate['n'])} is the exact look of this scene." if plate else "")]
        who = _who_lines(project, refs, seg, tag)
        if not keep_inv:
            inv = project.bible["characters"].get("hsiaoyun", {}).get("invariants", "")
            who = [w.replace("; " + inv, "") for w in who]
        parts += who
        for r in rows:
            line = f"{r['t0']:.1f}-{r['t1']:.1f} s: {_first_sentence(r['beat'], beat_len)}"
            if r["sing"] in SING:
                line += f" {SING[r['sing']].capitalize()}."
            if keep_proxies and r["proxies"]:
                line += " " + r["proxies"]
            parts.append(line)
        parts.append("Look: " + st.get("block_short", st["block"]))
        parts.append("One continuous take." if not seg["cuts"] else f"{seg['cuts'] + 1} shots, cut exactly where the video cuts.")
        variants.append((beat_len, " ".join(parts)))
    # prefer the soft target while beats stay readable (>= 80 chars); else the fullest text under the hard cap
    for beat_len, text in variants:
        if len(text) <= soft and beat_len >= 80:
            return text
    for beat_len, text in variants:
        if len(text) <= hard:
            return text
    return variants[-1][1][:hard]


def render_seedance(project, seg, refs, rows, profile):
    """Seedance 2.5 editing: address @Video1 directly with an edit keyword; one role per reference; say what
    must not transfer from the stylized references; screen-direction rule; constraints as positives."""
    st, loc = project.bible["style"], project.bible["locations"][seg["location"]]
    tag = lambda n: f"@Image{n}"
    cuts = seg["cuts"]
    out = ["EDIT",
           f"Edit @Video1 into live-action footage: re-render every frame of @Video1 as a real 35 mm film recording of "
           f"real people in {loc}. Change only surfaces: skin, hair, fabric, materials, light and lens rendering. Keep "
           f"everything else in @Video1 exactly: {'every cut, ' if cuts else ''}every camera position, framing and move, "
           f"every pose, hand and head position, every mouth opening and closing, and the timing of every movement. "
           f"Left and right exactly as in @Video1; never mirror the image.", "", "SUBJECTS"]
    who = _who_lines(project, refs, seg, tag)
    if who:
        out += who
        out.append("Use those images only for identity, hair and clothes. Do not copy their grey background, flat "
                   "studio light, or computer-rendered skin and hair.")
        if len(seg["looks"]) > 1:
            out.append("Each person appears once; no duplicated person.")
    plate = next((r for r in refs if r["role"] == "scene_plate"), None)
    out += ["", "SCENE", (f"The place looks like {tag(plate['n'])}; use it only for materials, colour and light; "
                          f"positions and layout come from @Video1." if plate else f"The place is {loc}.")]
    out += ["", "SHOTS"]
    for k, r in enumerate(rows, 1):
        beat = r["beat"][:1].lower() + r["beat"][1:] if r["beat"] else ""
        line = f"Shot {k} ({r['camera']}): {beat}"
        if r["sing"] in SING:
            line += f" {SING[r['sing']].capitalize()}."
        if r["proxies"]:
            line += " " + r["proxies"]
        if r["events"]:
            line += " (" + "; ".join(r["events"]) + ")"
        out.append(line)
    out += ["", "REAL-WORLD DETAIL", st["block"], "", "CONSTRAINTS",
            ("Keep it subtitle-free; no logo, no watermark; no background music. " if "text" not in seg["flags"]
             else "No logo, no watermark; no background music. ") + st["signage"]]
    return "\n".join(out)


def render_ltx(project, seg, refs, rows, profile):
    st = project.bible["style"]
    return f"3DREAL. {_first_sentence(rows[0]['beat'], 220)} {st['block']}"


def render_plain(project, seg, refs, rows, profile):
    st, loc = project.bible["style"], project.bible["locations"][seg["location"]]
    plate = next((r for r in refs if r["role"] == "look_plate"), None)
    return (f"Turn this video into live-action footage of {loc}: real people, real materials, real light. Keep framing, "
            f"camera, poses, mouth movement and timing exactly. {_first_sentence(rows[0]['beat'], 220)} "
            + (f"Image 1 shows the exact look. " if plate else "") + st["block"])


RENDERERS = {"h3_scene_intent": render_h3, "seedance_edit": render_seedance, "ltx_3dreal": render_ltx,
             "plain_edit": render_plain}


# ---------------------------------------------------------------- lint

STYLISED = re.compile(r"\b(anim(e|ated|ation)|cartoon|stylized|stylised|painterly|cel[- ]shad|pixar|clay|"
                      r"cgi?|3d (look|style)|game engine|illustration)\b", re.I)
ALLOWED_CONTEXT = re.compile(r"(computer-rendered skin|3D animatic)", re.I)


def lint(project, seg, refs, text, profile):
    issues, pol = [], profile["refs"]["identity_policy"]
    all_looks = sorted({lk for ids in seg["looks"].values() for lk in ids})
    if pol == "photoreal_required":
        if profile["refs"].get("per_look", 2) > 0:
            have = {r["look"] for r in refs if r["role"] == "identity" and r.get("kind") == "face"
                    and Path(r["file"]).is_file()}
            missing = [lk for lk in all_looks if lk not in have]
            if missing:
                issues.append(f"ERROR no approved photoreal face ref on disk for {', '.join(missing)}: run lookdev refs "
                              f"and approve (Blender renders pull the CG look into the video)")
        if profile["refs"].get("look_plate") and not any(r["role"] == "look_plate" for r in refs):
            sev = "ERROR" if profile["refs"].get("per_look", 2) == 0 else "WARN"
            issues.append(f"{sev} no approved look plate (anchor) for this segment"
                          + ("; it is this route's only reference" if sev == "ERROR" else
                             "; references may impose another room"))
        if profile["refs"].get("first_frame_anchor") and not refs:
            issues.append("ERROR LTX needs the segment's approved photoreal first frame (lookdev anchors --frame first)")
    if pol == "no_photoreal_faces":
        bad = [r for r in refs if r.get("photoreal_face")]
        if bad:
            issues.append("ERROR photoreal faces in references are refused by this model on fal: "
                          + ", ".join(Path(r["file"]).name for r in bad))
        if any(r.get("stylized") for r in refs):
            issues.append("WARN stylized face refs: bisect them once against the face filter before the batch")
        have = {r["look"] for r in refs if r.get("kind") == "face"}
        missing = [lk for lk in all_looks if lk not in have]
        if missing:
            issues.append(f"ERROR no stylized face reference found for {', '.join(missing)} (source_refs *_face_front)")
    if seg["seconds"] < profile.get("input", {}).get("min_s", 0) - 1e-6:
        issues.append(f"ERROR source {seg['seconds']:.2f} s is under the model's {profile['input']['min_s']} s minimum")
    limit = profile.get("prompt", {}).get("max_chars")
    soft = profile.get("prompt", {}).get("soft_max_chars")
    if limit and len(text) > limit:
        issues.append(f"ERROR prompt is {len(text)} chars, over the model's {limit}")
    elif soft and len(text) > soft:
        issues.append(f"WARN prompt is {len(text)} chars; this model works best under {soft}")
    for m in STYLISED.finditer(text):
        ctx = text[max(0, m.start() - 40):m.end() + 20]
        if not ALLOWED_CONTEXT.search(ctx):
            issues.append(f"WARN stylised word '{m.group(0)}' near: …{ctx.strip()}…")
    tags = {int(a or b) for a, b in re.findall(r"@Image(\d+)|\bImage (\d+)", text)}
    for r in refs:
        if r["role"] != "first_frame" and r["n"] not in tags:
            issues.append(f"ERROR reference {r['n']} ({r.get('look') or r['role']}) has no role in the prompt")
    for n in tags:
        if n > len(refs):
            issues.append(f"ERROR prompt names image {n} but only {len(refs)} references are attached")
    if "text" in seg["flags"]:
        issues.append("WARN on-screen text in this segment: composite it from the source after restyle (N10 slip)")
    return issues


# ---------------------------------------------------------------- main

def build(project, plan_path, profile):
    plan = read_json(plan_path)
    require(plan["model"] == profile["id"], f"Plan is for {plan['model']}, not {profile['id']}")
    beats = read_json(project.work("beats.json"))
    require("block" in project.bible["style"], "bible.json style.block (the verbatim style paragraph) is missing")
    render = RENDERERS[profile["prompt_style"]]
    name = Path(plan_path).stem
    shots_by_id = {s["id"]: s for s in project.shots()}
    out_dir = project.work("prompts", name)
    out_dir.mkdir(parents=True, exist_ok=True)
    md = [f"# Prompts: {plan['model']} ({plan['endpoint']})", "",
          f"Generated {now()} from bible.json and beats.json. Edit a segment by writing `<seg>.override.txt`.", ""]
    errors = 0
    for seg in plan["segments"]:
        refs = pick_refs(project, name, seg, profile)
        rows = timeline(project, seg, beats, shots_by_id)
        text = render(project, seg, refs, rows, profile)
        ov = out_dir / f"{seg['id']}.override.txt"
        if ov.exists():
            text = ov.read_text(encoding="utf-8").strip()
        issues = lint(project, seg, refs, text, profile)
        errors += sum(i.startswith("ERROR") for i in issues)
        write_json(out_dir / f"{seg['id']}.json", {"segment": seg["id"], "model": profile["id"], "created": now(),
                                                   "refs": refs, "timeline": rows, "text": text, "override": ov.exists(),
                                                   "lint": issues, "chars": len(text)})
        md += [f"## {seg['id']}  ({' '.join(seg['shots'])}, {seg['seconds']:.2f} s, {len(text)} chars)", "",
               "References: " + ("; ".join(f"{r['n']}={r.get('look', '')} {r.get('kind') or r['role']}"
                                          f"{' (stylized)' if r.get('stylized') else ''}"
                                          f"{'' if r['approved'] else ' (NOT APPROVED)'}" for r in refs) or "none"),
               "", "```text", text, "```", ""]
        if issues:
            md += ["Lint:"] + [f"- {i}" for i in issues] + [""]
    (out_dir / "PROMPTS.md").write_text("\n".join(md), encoding="utf-8")
    return out_dir, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--plan", required=True)
    a = ap.parse_args(argv)
    project = Project(a.project)
    plan = read_json(a.plan)
    out, errors = build(project, a.plan, load_profile(plan["model"]))
    print(f"wrote {out}/PROMPTS.md and one pack per segment; lint errors: {errors}")
    if errors:
        raise SystemExit(2)


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
