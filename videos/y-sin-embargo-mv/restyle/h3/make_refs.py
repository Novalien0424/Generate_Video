"""Reference pictures for H3 identity, made locally with Qwen-Image-2.1 (mflux 8-bit bundle).

Rule (research/local/h3/CHARACTER_CONSISTENCY.md): ONE photoreal master face per person; every picture of every
look is ONE edit of that master (never edit an edit); every picture is scored against the master (buffalo_l).

  (system python3; it calls mflux and the scorer)
  python3 restyle/h3/make_refs.py --master hsiaoyun=master/hy_master_seed_33.png --looks hy17club --seeds 1 2
  python3 restyle/h3/make_refs.py --master hai=master/hai_master_seed_5.png --looks hai

Writes refs/<look>_<kind>.png (the best-scoring seed) + refs/REFS.json (scores, seeds, prompts).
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
}
TAIL = ("Plain mid-grey seamless studio background, soft even studio light, 85 mm lens, sharp focus on the eyes, "
        "real photograph with natural skin texture and pores.")


def prompt(person, look, kind, ident):
    lk = ident["looks"][look]
    wardrobe = f"{lk['hair']}; wearing {lk['clothes']}." if kind == "body" else f"{lk['hair']}; wearing {lk['clothes'].split(',')[0].split(' and ')[0]}."
    return " ".join([KEEP[person], AGE.get(lk["age"], ""), FRAME[kind], wardrobe[0].upper() + wardrobe[1:], TAIL])


def score(paths):
    out = subprocess.run([str(PY), str(H3 / "tools/faceid.py"), "pairs", *map(str, paths)], capture_output=True,
                         text=True).stdout
    rows = [l for l in out.splitlines() if l and not l.startswith(("cosine", " "))]
    first = rows[0].split()[1:] if rows else []
    return [None if x == "no-face" else float(x) for x in first]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True, help="person=path (hsiaoyun=... or hai=...)")
    ap.add_argument("--looks", nargs="+", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, default=[1, 2])
    ap.add_argument("--kinds", nargs="+", default=None)
    ap.add_argument("--steps", type=int, default=40)
    args = ap.parse_args()
    person, master = args.master.split("=", 1)
    master = (H3 / master).resolve()
    ident = json.loads((H3 / "identity.json").read_text())
    out_dir = H3 / "refs"
    work = H3 / "refs_work"
    out_dir.mkdir(exist_ok=True)
    work.mkdir(exist_ok=True)
    book_p = out_dir / "REFS.json"
    book = json.loads(book_p.read_text()) if book_p.exists() else {}
    for look in args.looks:
        kinds = args.kinds or ident["looks"][look]["kinds"]
        for kind in kinds:
            p = prompt(person, look, kind, ident)
            w, h = (832, 1216) if kind == "body" else (1024, 1024)
            base = work / f"{look}_{kind}.png"
            subprocess.run([str(MFLUX), "--model", MODEL, "--image-paths", str(master), "--prompt", p, "--seed",
                            *map(str, args.seeds), "--width", str(w), "--height", str(h), "--steps",
                            str(args.steps), "--guidance", "1.0", "--output", str(base)], check=True,
                           capture_output=True)
            cands = sorted(work.glob(f"{look}_{kind}_seed_*.png"))
            sims = score([master, *cands])[1:]
            best = max(zip(sims, cands), key=lambda x: -1 if x[0] is None else x[0])
            (out_dir / f"{look}_{kind}.png").write_bytes(best[1].read_bytes())
            book[f"{look}_{kind}"] = {"master": str(master.relative_to(H3)), "prompt": p, "seeds": args.seeds,
                                      "scores": {c.name: s for c, s in zip(cands, sims)}, "chosen": best[1].name,
                                      "score": best[0]}
            print(look, kind, "->", best[1].name, best[0], flush=True)
            book_p.write_text(json.dumps(book, indent=1))


if __name__ == "__main__":
    main()
