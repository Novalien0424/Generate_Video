"""Build MiniMax H3 Ref2VA prompts (official six-section full-reference format) for all 62 shots.

Identity is kept constant by construction:
  * one IDENTITY block per look (restyle/h3/identity.json), pasted VERBATIM into every shot that uses the look;
  * the same reference pictures per look in every shot (restyle/h3/refs/<look>_<kind>.png), always in the
    same <Picture N> order: Hsiao-yun, Uncle Hai, Mrs. Lin, Mr. Lin, then the shot's look plate;
  * the face invariants (mole, brows, eye tilt for her; scar, scarf for him) restated in retention_analysis.

Structure, camera and timing come from the Blender depth control (Fun ControlNet), so the text describes
look, light, action beats and timing; it never mentions depth or Blender.

  python3 restyle/h3/make_prompts.py            # all shots -> restyle/h3/prompts/<ID>.txt + refs/<ID>.json
  python3 restyle/h3/make_prompts.py N04 N05    # some shots
  python3 restyle/h3/make_prompts.py --style anime N04 N05   # anime -> prompts_anime/, refsets_anime/ (refs_anime/)
"""
import json
import math
import sys
from pathlib import Path

H3 = Path(__file__).resolve().parent
PROJ = H3.parent.parent
FPS = 24
MAX_PICTURES = 9                     # MiniMaxH3ReferenceToVideo limit
USE_PLATE = False                    # look plate per shot: off until a face-free plate stage exists
STAGING = json.loads((Path(__file__).resolve().parent / "staging.json").read_text()) \
    if (Path(__file__).resolve().parent / "staging.json").exists() else {}
ORDER = ["hsiaoyun", "hai", "mother", "father"]
REFS = "refs"
STYLE = "photo"                      # set by --style; "anime" swaps the look sentences and the identity overrides
ANIME = {
    "look": ("The target video is a high-detail Japanese anime feature film in theatrical 2D animation: hand-drawn "
             "characters with clean, fine, even line art and two-tone cel shading with soft painted gradients on "
             "faces and hair; richly detailed hand-painted background art with dense architectural detail; wet "
             "streets that mirror every light; rain drawn as fine bright streaks catching the light; cinematic "
             "composition, gentle bloom around lamps and neon, 16:9."),
    "faces": ("Faces keep the clean anime character design of the pictures from the first frame to the last: the same "
              "eye shape, eye colour and highlights, line weight and hair colour"),
    "film": "Japanese anime film",
    "frame": "the image is a clean anime film frame",
}


def load():
    sl = json.loads((PROJ / "story/SHOTLIST.json").read_text())
    shots = sl["shots"] if isinstance(sl, dict) else sl
    bible = json.loads((PROJ / "restyle/bible.json").read_text())
    beats = json.loads((PROJ / "restyle/beats.json").read_text())
    ident = json.loads((H3 / "identity.json").read_text())
    over = ident.get("styles", {}).get(STYLE, {})
    for grp in ("people", "looks"):
        for k, v in over.get(grp, {}).items():
            ident[grp][k] = {**ident[grp][k], **v}
    return {s["id"]: s for s in shots}, [s["id"] for s in shots], bible, beats, ident


def grid_len(n):
    """Smallest 17k+5 frame count >= n (H3's frame grid)."""
    return 5 + 17 * math.ceil(max(0, n - 5) / 17)


def clip_window(sid):
    """Generated window on the 17k+5 grid, centred on the cut inside the rendered handles."""
    meta = json.loads((PROJ / f"renders/meta/{sid}.json").read_text())
    n, handles = meta["n"], meta["handles"]
    g = grid_len(n)
    pre = (g - n) // 2
    if pre > handles or (g - n - pre) > handles:
        raise SystemExit(f"{sid}: grid length {g} needs more than the {handles}-frame handles")
    first = meta["cut_first"] - pre          # local Blender frame of generated frame 0
    return {"n": n, "grid": g, "pre": pre, "post": g - n - pre, "blend_first": first,
            "blend_last": first + g - 1, "song_start": (meta["g0"] - pre) / FPS}


def looks_for(sid, shot, bible):
    """{character: [look, ...]} for the characters in the shot (two looks = in-shot transformation)."""
    out = {}
    over = bible["shots"].get(sid, {}).get("looks", {})
    for cid in ORDER:
        if cid not in shot.get("characters", []):
            continue
        if cid in over:
            out[cid] = list(over[cid])
            continue
        ch = bible["characters"][cid]
        look = ch.get("look")
        for rule in ch.get("look_by_shot", []):
            if sid in rule["shots"] or rule["shots"] == ["*"]:
                look = rule["look"]
                break
        out[cid] = [look]
    return out


def ts(sec):
    m, s = divmod(max(0.0, sec), 60)
    return f"{int(m):02d}:{s:06.3f}"


def camera_sentence(cam):
    size = cam.get("shot_size", "")
    art = "An" if size[:1].lower() in "aeiou" and size else "A"
    bits = [f"{art} {size} shot" if size else "A shot"]
    if cam.get("lens_mm"):
        bits.append(f"{cam['lens_mm']} mm lens")
    if cam.get("angle"):
        bits.append(cam["angle"])
    if cam.get("height"):
        bits.append(f"camera at {cam['height']}")
    move = (cam.get("move") or "static").strip()
    tail = "the camera is locked off" if move == "static" else f"camera move: {move}"
    return ", ".join(bits) + "; " + tail + "."


def build(sid, shots, bible, beats, ident):
    shot = shots[sid]
    win = clip_window(sid)
    dur = win["grid"] / FPS
    looks = looks_for(sid, shot, bible)
    beat = beats.get(sid, {})
    style = bible["style"]
    loc = bible["locations"].get(shot["location"], shot["location"])

    # ---- reference pictures and subjects, fixed order, at most MAX_PICTURES
    plan = []                                   # (cid, look, [kinds])
    for cid in ORDER:
        for look in looks.get(cid, []):
            kinds = [k for k in ident["looks"][look]["kinds"]
                     if k != "sing" or "none" not in (shot.get("sing") or "none").lower()]
            kinds += [k for k in STAGING.get(sid, {}).get("extra_kinds", {}).get(cid, []) if k not in kinds]
            plan.append([cid, look, kinds])
    use_plate = USE_PLATE
    drop_order = ["plate", ("father", "face_34"), ("mother", "face_34"), ("hai", "face_34"),
                  ("hsiaoyun", "sing"), ("hsiaoyun", "face_34")]
    while sum(len(k) for _, _, k in plan) + use_plate > MAX_PICTURES:
        for d in drop_order:
            if d == "plate" and use_plate:
                use_plate = False
                break
            hit = [e for e in plan if d != "plate" and e[0] == d[0] and d[1] in e[2]]
            if hit:
                hit[-1][2].remove(d[1])
                break
        else:
            raise SystemExit(f"{sid}: cannot fit references into {MAX_PICTURES} pictures")
    pics, subj_lines, retention, cast = [], [], [], []
    subj_of = {}
    for s_idx, (cid, look, kinds) in enumerate(plan, start=1):
        subj_of.setdefault(cid, []).append(s_idx)
        lk, pp = ident["looks"][look], ident["people"][cid]
        lab = {}
        for kind in kinds:
            pics.append({"file": f"{REFS}/{look}_{kind}.png", "look": look, "kind": kind})
            lab[kind] = f"<Picture {len(pics)}>"
        faces = [f"{lab[k]} ({ident['kind_label'][k]})" for k in ("face_front", "face_34") if k in lab]
        line = (f"<Subject {s_idx}> is {pp['name']}, a {lk['age']}-year-old {pp['kind']}. "
                f"{pp['pron'][0]} face is exactly the face in {' and '.join(faces)}: {pp['face']}.")
        if "back" in lab:
            line += f" {lab['back']} shows {pp['pron'][1]} from behind: the back of the head, the hair and the outfit."
        if "sing" in lab:
            line += f" {lab['sing']} shows {pp['pron'][1]} face singing with the mouth open."
        if "body" in lab:
            line += f" {pp['pron'][0]} {lk['hair']} and {pp['pron'][1]} {lk['clothes']} come from {lab['body']}."
        else:
            line += f" {pp['pron'][0]} {lk['hair']}; {pp['pron'][1]} {lk['clothes']}."
        subj_lines.append(line)
        retention.append(f"<Subject {s_idx}> (appears in [Shot 1]): fully_preserved - {pp['pron'][1]} face from "
                         f"{' and '.join(lab[k] for k in ('face_front', 'face_34') if k in lab)}, "
                         f"{pp['inline_face']}, {pp['pron'][1]} {lk['hair']} and {pp['pron'][1]} "
                         f"{lk['clothes'].split(' and ')[0]} are retained exactly.")
        cast.append((cid, look, s_idx))
    env_idx = len(plan) + 1
    if use_plate:
        pics.append({"file": f"plates/{sid}_plate.png", "look": "plate", "kind": "plate"})
        subj_lines.append(f"<Subject {env_idx}> is the location, materials and lighting in <Picture {len(pics)}>: "
                          f"{loc}. It sets colour, surface and light; the framing belongs to this shot.")
        retention.append(f"<Subject {env_idx}> (appears in [Shot 1]): partially_preserved - the set's materials, "
                         f"colours and practical lights carry over; framing and layout belong to this shot.")
    else:
        subj_lines.append(f"<Subject {env_idx}> is the location: {loc}.")
        retention.append(f"<Subject {env_idx}> (appears in [Shot 1]): weak_reference - the location as described.")

    # ---- first clear appearance of each subject: picture-anchored face, mole/scar, hair, clothes
    def inline(cid, look, k):
        lk, pp = ident["looks"][look], ident["people"][cid]
        face_pic = next(x for x in pics if x["look"] == look and x["kind"].startswith("face"))
        n = pics.index(face_pic) + 1
        return (f"<Subject {k}>, the {lk['age']}-year-old {pp['kind'].split()[-1]} with the face of <Picture {n}>, "
                f"{pp['inline_face']}, {lk['inline']}")
    trans = len(looks.get("hsiaoyun", [])) > 1
    cast_txt = ""
    if cast:
        if trans:
            (c1, l1, k1), (c2, l2, k2) = [c for c in cast if c[0] == "hsiaoyun"][:2]
            others = [inline(*c) for c in cast if c[0] != "hsiaoyun"]
            cast_txt = (f"The woman starts the shot as {inline(c1, l1, k1)}, and becomes {inline(c2, l2, k2)} at the "
                        f"moment marked below: one and the same person, older, with a new haircut and new clothes. ")
            if others:
                cast_txt += "Also in the shot: " + "; ".join(others) + ". "
        else:
            cast_txt = "In this shot: " + "; ".join(inline(*c) for c in cast) + ". "
    stg = STAGING.get(sid, {}).get("staging")
    if stg:
        for cid, look, k in cast:
            stg = stg.replace(f"<S:{cid}>", f"<Subject {k}>")
        cast_txt += stg + " "

    # ---- timed events (song seconds -> clip seconds)
    ev = []
    for t_song, what in beat.get("events", []):
        t = t_song - win["song_start"]
        if 0 <= t <= dur:
            ev.append(f"At {ts(t)}, {what}.")
    ev.append(f"The action continues in one take to the last frame at {ts(dur - 1 / FPS)}.")

    # ---- voice: mouths only move where the song has her voice
    sing = (shot.get("sing") or "none").lower()
    if "none" in sing or not sing.strip():
        voice = "Everyone in the shot stays silent; lips rest closed, moving only with breath."
    else:
        k = subj_of.get("hsiaoyun", [1])[-1]
        voice = (f"<Subject {k}> (S1) sings a wordless vowel melody ({sing}); her jaw and lips open on the long "
                 f"notes and close on the breaths.")

    beat_txt = beat.get("beat", shot.get("action", ""))
    proxies = beat.get("proxies", "")
    if "text" in bible["shots"].get(sid, {}).get("flags", []):
        words = bible["shots"][sid].get("text", "")
        beat_txt = beat_txt.replace(f"; on the back, faded blue ballpoint capitals read {words}", "; the back of the card is plain cream")
        proxies = "" if words in proxies else proxies
        assert words not in beat_txt, sid
    POS = {"no neon": "the neon switched off", "no rain": "dry air"}
    light, fx = shot.get("lighting", ""), shot.get("fx", "")
    for k, v in POS.items():
        light, fx = light.replace(k, v), fx.replace(k, v)
    text_rule = "Signs, neon and posters are soft and unreadable; the image is a clean film frame."
    if "text" in bible["shots"].get(sid, {}).get("flags", []):
        text_rule = ("The back of the postcard is plain cream card; signs are soft and unreadable; the image is a "
                     "clean film frame.")
    if STYLE == "anime":
        text_rule = text_rule.replace("the image is a clean film frame", ANIME["frame"])

    look_line = ANIME["look"] if STYLE == "anime" else (
        "The target video is real live-action feature-film footage, " + style["block"].split(", ", 1)[1]
        .replace(", 16:9, no text.", ", 16:9."))
    desc = [
        look_line,
        f"[Shot 1] {camera_sentence(shot.get('camera', {}))} {cast_txt}{beat_txt}",
    ]
    if proxies:
        desc.append(proxies)
    tod, pal = shot.get("time_of_day", ""), shot.get("palette", "")
    if tod:
        desc.append(f"Time of day: {tod.replace('->', 'turning to')}." + (f" Palette: {pal}." if pal else ""))
    if light:
        desc.append(f"Lighting: {light.rstrip('. ')}.")
    if fx:
        desc.append(f"Atmosphere: {fx.rstrip('. ')}.")
    desc.append(" ".join(ev))
    desc.append(voice)
    keep = ("every person keeps the same face, hair and clothes for the whole shot" if not trans else
            "her face stays exactly the same through the whole shot; only her age, hair and clothes change, and "
            "only at the marked moment")
    faces = (ANIME["faces"] if STYLE == "anime" else
             "Faces keep real skin texture with pores, fine hair and natural colour from the first frame to the last")
    desc.append(f"{faces}; {keep}. {text_rule}")

    loc_key = shot["location"]
    sound = ident["soundscape"].get(loc_key, ident["soundscape"]["default"])
    if "rain" in (shot.get("time_of_day", "") + fx + light).lower() and "rain" not in sound.lower():
        sound = "Steady rain on pavement and awnings; " + sound
    film = ANIME["film"] if STYLE == "anime" else "live-action film"
    summary = (f"[reference generation] One continuous {dur:.2f}-second shot of a {film}: "
               + (", ".join(f"<Subject {k}>" for _, _, k in cast) + " in " if cast else "")
               + f"<Subject {env_idx}>. {beat_txt.split('.')[0]}.")

    prompt = "\n".join([
        "subject_definitions:", *subj_lines, "",
        "summary:", summary, "",
        "retention_analysis:", *retention, "",
        "detailed_description:", "\n".join(desc), "",
        "overall_soundscape:", sound, "",
        "non_diegetic_music:", ident["music"],
    ])
    w, h = (1024, 576) if STYLE == "anime" else (864, 480)
    refs = {"sid": sid, "window": win, "width": w, "height": h, "length": win["grid"], "style": STYLE,
            "pictures": pics, "looks": looks}
    return prompt, refs


def main():
    global STYLE, REFS
    argv = sys.argv[1:]
    if "--style" in argv:
        i = argv.index("--style")
        STYLE = argv[i + 1]
        del argv[i:i + 2]
    sfx = "" if STYLE == "photo" else f"_{STYLE}"
    REFS = f"refs{sfx}"
    shots, order, bible, beats, ident = load()
    want = argv or order
    (H3 / f"prompts{sfx}").mkdir(exist_ok=True)
    (H3 / f"refsets{sfx}").mkdir(exist_ok=True)
    md = ["# H3 prompts, all shots (generated by make_prompts.py; edit identity.json / beats.json, not these)\n"]
    for sid in want:
        p, r = build(sid, shots, bible, beats, ident)
        (H3 / f"prompts{sfx}" / f"{sid}.txt").write_text(p + "\n")
        (H3 / f"refsets{sfx}" / f"{sid}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
        md += [f"## {sid}  ({r['window']['n']} cut frames -> {r['length']} generated; "
               f"pictures: {', '.join(Path(x['file']).name for x in r['pictures'])})\n", "```text", p, "```\n"]
        print(sid, r["length"], len(p.split()), "words", len(r["pictures"]), "pictures")
    if len(want) == len(order) or sfx:
        (H3 / f"PROMPTS{sfx.upper()}.md").write_text("\n".join(md))


if __name__ == "__main__":
    main()
