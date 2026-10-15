"""Reference pictures for H3 identity, made locally with Qwen-Image-2.1 (mflux 8-bit bundle).

Rule (research/local/h3/CHARACTER_CONSISTENCY.md): ONE photoreal master face per person; every picture of every
look is ONE edit of that master (never edit an edit); every picture is scored against the master (buffalo_l).

  (system python3; it calls mflux and the scorer)
  python3 restyle/h3/make_refs.py --master hsiaoyun=master/hy_master_seed_33.png --looks hy17club --seeds 1 2
  python3 restyle/h3/make_refs.py --master hai=master/hai_master_seed_5.png --looks hai

Writes refs/<look>_<kind>.png (the best-scoring seed) + refs/REFS.json (scores, seeds, prompts).

Anime style (2026-10-07): the same rule with a drawn master. First draw master candidates from photos, pick one
by eye, then make every picture as one edit of it:
  python3 restyle/h3/make_refs.py --style anime --master-from hsiaoyun=source_mars/mars_3.png --seeds 1 2 3
  python3 restyle/h3/make_refs.py --style anime --master hsiaoyun=master_anime/hsiaoyun_ANIME_MASTER.png --looks hy17club
Writes master_anime/<person>_anime_seed_N.png, then refs_anime/<look>_<kind>.png + refs_anime/REFS.json.
"""
import argparse
import json
import subprocess
from pathlib import Path

H3 = Path(__file__).resolve().parent
MFLUX = Path.home() / ".venvs/mflux/bin/mflux-generate-qwen-2.1-edit"
PY = Path.home() / "ComfyUI-H3/.venv/bin/python"
MODEL = "OsaurusAI/Qwen-Image-2.1-mflux-8bit"

KEEP = {"hsiaoyun": ("Keep this exact woman's identity from the reference photo: the same face shape, eyes, eyebrows, "
                     "nose, lips, skin tone and the small dark mole just below her left eye (right side of the image)."),
        "hai": ("Keep this exact man's identity from the reference photo: the same lined, weathered face, eyes, nose, "
                "light grey stubble and short grey-white hair, and the thin pale scar across his throat.")}
AGE = {17: "She is 17 years old: slightly fuller youthful cheeks, natural untouched eyebrows, bare face.",
       20: "She is 20 years old: a little leaner cheeks, natural eyebrows, bare face.",
       23: "She is 23 years old: a slimmer, more defined face, light natural makeup.",
       26: "She is 26 years old: poised adult face with defined cheekbones, groomed eyebrows, subtle stage makeup.",
       62: ""}
FRAME = {
    "face_front": "Head-and-shoulders photograph, facing the camera straight on, neutral relaxed expression, lips closed.",
    "face_34": "Head-and-shoulders photograph, head turned three-quarters to the left of the image, eyes following "
               "the turn, neutral expression, lips closed.",
    "sing": "Head-and-shoulders photograph, facing the camera, singing a long open vowel with her mouth wide open, "
            "eyebrows lifted, eyes open.",
    "body": "Knees-up photograph, standing facing the camera, arms relaxed at the sides, showing the full outfit.",
    "back": "Knees-up photograph of her seen from directly behind, standing, showing the back of her head and hair "
            "and the back of the full outfit.",
}
TAIL = ("Plain mid-grey seamless studio background, soft even studio light, 85 mm lens, sharp focus on the eyes, "
        "real photograph with natural skin texture and pores.")

# ---- anime style: a drawn master per person, every picture one edit of it
ANIME_LOOK = ("high-detail Japanese anime feature-film character art: clean fine even line art, two-tone cel shading "
              "with soft painted gradients on skin and hair, detailed hair strands, layered eye highlights")
ANIME_MASTER = {
    "hsiaoyun": ("Redraw the woman in this photo as a character in a {look}. Keep her exact face: the same oval face "
                 "with soft full cheeks and a softly pointed chin, the same dark brown almond eyes with a gentle smile "
                 "in them, the same natural straight eyebrows, small nose and closed-lip smile. Draw her as a "
                 "17-year-old girl with a youthful face, bare of makeup. Long dark brown hair with soft layers and "
                 "long side-swept bangs, worn down past her shoulders. Head-and-shoulders portrait facing the viewer, "
                 "plain dark green sleeveless dress, plain mid-grey background, soft even light."),
    # a photoreal studio portrait stayed a photo with the wording above (2026-10-07): give the drawn master of
    # the other character as a second picture and ask for its exact art style
    "hai": ("Turn the man in the first picture into a hand-drawn Japanese anime character, drawn in exactly the art "
            "style of the second picture: the same clean line art, two-tone cel shading with soft painted gradients, "
            "the same colouring and level of detail. Keep his face: the same lean face with a few drawn wrinkle lines, "
            "heavy-lidded eyes, nose and mouth, light grey stubble drawn as fine dots, short grey-white hair and a thin "
            "pale scar across his throat; a 62-year-old man. Head-and-shoulders portrait facing the viewer, dark red "
            "wool scarf and worn navy windbreaker, plain mid-grey background, soft even light."),
}
# round 3 for Hai (2026-10-07): the plain edit stayed a photo and the style-picture edit gave a semi-realistic
# illustration (one seed copied her). This anime-only wording gave clean cel-shaded anime (chosen: seed 22).
# Text-to-image is not available: the OsaurusAI 2.1 bundle is edit-only (mflux-generate-qwen-2.1 -> vae mismatch).
ANIME_MASTER_EDIT2 = {
    "hai": ("Redraw this photo as a 2D Japanese anime film character with cel-shaded anime styling: simplified anime "
            "facial features with clean dark outlines, anime eyes with small highlights, a nose drawn with two short "
            "lines, flat two-tone cel shading with soft gradients, smooth flat colour on the skin, hair drawn as clean "
            "grouped strands. Keep his look: lean face with a few clean wrinkle lines, heavy-lidded eyes, short "
            "grey-white hair, light grey stubble, a thin pale scar across his throat, 62 years old. Head-and-shoulders, "
            "facing the viewer, dark red wool scarf, worn navy windbreaker, plain mid-grey background, soft even light."),
}
ANIME = {
    "KEEP": {"hsiaoyun": "Keep this exact anime character: the same face, eyes, eyebrows, hair, line art and colours.",
             "hai": "Keep this exact anime character: the same face, eyes, stubble, grey-white hair, scar, line art "
                    "and colours."},
    "AGE": {},
    "FRAME": {k: v.replace("photograph", "anime character illustration") for k, v in FRAME.items()},
    "TAIL": f"Plain mid-grey background, soft even light, {ANIME_LOOK}.",
}


def prompt(person, look, kind, ident, style="photo"):
    lk = ident["looks"][look]
    if style == "anime":
        lk = {**lk, **ident.get("styles", {}).get("anime", {}).get("looks", {}).get(look, {})}
    wardrobe = f"{lk['hair']}; wearing {lk['clothes']}." if kind in ("body", "back") else f"{lk['hair']}; wearing {lk['clothes'].split(',')[0].split(' and ')[0]}."
    if style == "anime":
        return " ".join([ANIME["KEEP"][person], ANIME["FRAME"][kind], wardrobe[0].upper() + wardrobe[1:], ANIME["TAIL"]])
    return " ".join([KEEP[person], AGE.get(lk["age"], ""), FRAME[kind], wardrobe[0].upper() + wardrobe[1:], TAIL])


def score(paths):
    out = subprocess.run([str(PY), str(H3 / "tools/faceid.py"), "pairs", *map(str, paths)], capture_output=True,
                         text=True).stdout
    rows = [l for l in out.splitlines() if l and not l.startswith(("cosine", " "))]
    first = rows[0].split()[1:] if rows else []
    return [None if x == "no-face" else float(x) for x in first]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", help="person=path (hsiaoyun=... or hai=...)")
    ap.add_argument("--looks", nargs="+")
    ap.add_argument("--style", default="photo", choices=["photo", "anime"])
    ap.add_argument("--master-from", help="anime: person=photo.png -> master_anime/<person>_anime_seed_N.png")
    ap.add_argument("--style-ref", help="anime master: a drawn picture whose art style to copy (2nd input image)")
    ap.add_argument("--edit2", action="store_true", help="anime master: the stronger anime-only edit wording")
    ap.add_argument("--seeds", nargs="+", type=int, default=[1, 2])
    ap.add_argument("--kinds", nargs="+", default=None)
    ap.add_argument("--steps", type=int, default=40)
    args = ap.parse_args()
    if args.master_from:
        person, src = args.master_from.split("=", 1)
        out = H3 / "master_anime"
        out.mkdir(exist_ok=True)
        p = (ANIME_MASTER_EDIT2 if args.edit2 else ANIME_MASTER)[person].format(look=ANIME_LOOK)
        imgs = [str((H3 / src).resolve())] + ([str((H3 / args.style_ref).resolve())] if args.style_ref else [])
        subprocess.run([str(MFLUX), "--model", MODEL, "--image-paths", *imgs, "--prompt", p,
                        "--seed", *map(str, args.seeds), "--width", "1024", "--height", "1024", "--steps",
                        str(args.steps), "--guidance", "1.0", "--output", str(out / f"{person}_anime.png")], check=True,
                       capture_output=True)
        (out / f"{person}_anime_prompt_{Path(src).stem}_seeds_{'_'.join(map(str, args.seeds))}.txt").write_text(f"source: {src}\nstyle ref: {args.style_ref}\nseeds: {args.seeds}\n\n{p}\n")
        print(sorted(x.name for x in out.glob(f"{person}_anime_seed_*.png")))
        return
    person, master = args.master.split("=", 1)
    master = (H3 / master).resolve()
    ident = json.loads((H3 / "identity.json").read_text())
    out_dir = H3 / ("refs_anime" if args.style == "anime" else "refs")
    work = H3 / ("refs_anime_work" if args.style == "anime" else "refs_work")
    out_dir.mkdir(exist_ok=True)
    work.mkdir(exist_ok=True)
    book_p = out_dir / "REFS.json"
    book = json.loads(book_p.read_text()) if book_p.exists() else {}
    for look in args.looks:
        kinds = args.kinds or ident["looks"][look]["kinds"]
        for kind in kinds:
            p = prompt(person, look, kind, ident, args.style)
            w, h = (832, 1216) if kind in ("body", "back") else (1024, 1024)
            base = work / f"{look}_{kind}.png"
            subprocess.run([str(MFLUX), "--model", MODEL, "--image-paths", str(master), "--prompt", p, "--seed",
                            *map(str, args.seeds), "--width", str(w), "--height", str(h), "--steps",
                            str(args.steps), "--guidance", "1.0", "--output", str(base)], check=True,
                           capture_output=True)
            cands = sorted(work.glob(f"{look}_{kind}_seed_*.png"))
            sims = score([master, *cands])[1:]
            if kind == "back":   # no face to score: keep seed order, the user/agent checks it by eye
                sims = [None] * len(cands)
            best = max(zip(sims, cands), key=lambda x: -1 if x[0] is None else x[0])
            (out_dir / f"{look}_{kind}.png").write_bytes(best[1].read_bytes())
            book[f"{look}_{kind}"] = {"master": str(master.relative_to(H3)), "prompt": p, "seeds": args.seeds,
                                      "scores": {c.name: s for c, s in zip(cands, sims)}, "chosen": best[1].name,
                                      "score": best[0]}
            print(look, kind, "->", best[1].name, best[0], flush=True)
            book_p.write_text(json.dumps(book, indent=1))
            for c in cands:
                c.unlink()      # cleanup rule: scores are in REFS.json, the chosen picture is in refs/


if __name__ == "__main__":
    main()
