"""Stage 3: look development with an image-edit model, before any video is paid for.

  refs     one job per character look: Blender face + figure renders -> photoreal headshot and full body
  anchors  one job per segment: its first shot's middle render frame -> the same frame as a real photograph
           (look plate for H3/Wan); --frame first restyles the segment's first guide frame (LTX first-frame
           anchor). Saved as anchors/<SHOT>_fNNNN.png (render frame), so every plan reuses them.
  plates   one job per approved anchor: the same set with every person removed (face-free plate: the only
           photoreal scene reference Seedance accepts on fal), saved as plates/<SHOT>_fNNNN.png
  score    rank a job's candidates: edge PSNR (dB) and edge NCC against the source frame; >= 17 dB is good
  approve  copy a chosen candidate to refs/<look>/, anchors/<SHOT>_fNNNN.png or plates/<SHOT>_fNNNN.png
           (refs are also recorded in bible.json); prompts.py only uses approved images

Process (fal's clay-to-real pipeline): several candidates per anchor, keep the best by edge PSNR plus a human
look beside the guide frame, fix small defects with an edit rather than a re-roll, and fix geometry problems
in Blender, not in the prompt. Every input is padded to 16:9 because edit models match the majority aspect.
Jobs go through fal_jobs.py like video jobs (upload, quote.py finalize, approve, submit once).
"""
import argparse
import shutil
from pathlib import Path

import numpy as np

import fal_jobs
import refprep
from r2r_common import Project, Stop, load_profile, now, read_json, require, write_json

REF_PROMPT = ("IMAGE 1 and IMAGE 2 show a character as a computer render. Produce {what} of the same person as a real "
              "photograph: {desc}; {inv}. Keep the face shape and features, hairstyle, outfit, colours and body "
              "proportions exactly; change only the rendering into real skin with pores and fine hair, real hair "
              "strands and real fabric weave and folds. Soft even studio light, plain mid-grey background, {lens}, "
              "sharp focus. Ignore the renders' flat light and computer-generated skin. No text, no watermark.")
ANCHOR_PROMPT = ("IMAGE 1 is the ONLY source of truth for geometry and composition. Reproduce it EXACTLY: same camera, "
                 "same framing and crop, every person and object at the same position, size and silhouette. Repaint "
                 "surfaces only. Do not reframe, recenter or zoom out.\n{roles}\nWhat IMAGE 1 shows: {beat} {proxies}\n"
                 "Setting: {loc}.\n{block}\n{who}\nSelf-check: overlaid at 50 % on IMAGE 1 there are no double edges "
                 "on heads, shoulders, hands, key props or door and window edges.")
PLATE_PROMPT = ("Remove every person from IMAGE 1 and show the same place empty. Keep the camera, framing, set, props, "
                "light and colour exactly; fill what the people covered with the plausible continuation of the set. "
                "No people, no faces, no text.")


def _images(paths):
    return [{"$file": str(Path(p).resolve())} for p in paths]


def build_input(profile, prompt, images, size_key, seed=None):
    vals = {"$prompt": prompt, "$images": _images(images), "$size": profile["sizes"][size_key], "$seed": seed}
    out = {}
    for k, v in profile["payload"].items():
        v = vals[v] if isinstance(v, str) and v.startswith("$") else v
        if v is not None:
            out[k] = v
    return out


def _ctx(job, **kw):
    write_json(Path(job) / "context.json", {"frames": 0, **kw})


def draft_refs(project, profile, batch, looks=None):
    prepped = project.work("refs_prepped")
    made = []
    inv = project.bible["characters"].get("hsiaoyun", {}).get("invariants", "")
    for look_id, lk in project.bible["looks"].items():
        if looks and look_id not in looks:
            continue
        face = next(project.root / p for p in lk["source_refs"] if Path(p).stem.endswith("_face_front"))
        body = next(project.root / p for p in lk["source_refs"] if Path(p).stem.endswith("_front")
                    and not Path(p).stem.endswith("_face_front"))
        imgs = [refprep.prepare(face, prepped, aspect=16 / 9), refprep.prepare(body, prepped, figure=True, aspect=16 / 9)]
        for what, size, lens in (("a head-and-shoulders portrait", "portrait", "85 mm lens"),
                                 ("a full-length standing photograph", "portrait", "50 mm lens")):
            kind = "face" if "portrait" in what else "body"
            job = project.work("jobs", batch, f"{look_id}_{kind}")
            prompt = REF_PROMPT.format(what=what, desc=lk["description"], lens=lens,
                                       inv=inv if lk["character"] == "hsiaoyun" else "same face as in the renders")
            fal_jobs.draft(job, {"endpoint": profile["endpoint"], "input": build_input(profile, prompt, imgs, size)})
            _ctx(job, model=profile["id"], resolution=size, images=profile["payload"].get("num_images", 1),
                 n_refs=len(imgs), kind="lookdev_ref", look=look_id, ref_kind=kind, shots=[look_id])
            made.append(job)
    return made


def anchor_name(shot_id, render_frame):
    """Anchors and plates are keyed by the render frame they restyle, so any plan can reuse them."""
    return f"{shot_id}_f{render_frame:04d}.png"


def draft_anchors(project, profile, plan_path, batch, only=None, frame="mid"):
    """frame=mid: the first shot's middle cut frame (look plate). frame=first: the segment's first guide frame,
    i.e. the first shot's cut_first minus the plan's pre-roll (LTX first-frame anchor)."""
    plan = read_json(plan_path)
    st, looks = project.bible["style"], project.bible["looks"]
    beats = read_json(project.work("beats.json"))
    shots = {s["id"]: s for s in project.shots()}
    prepped = project.work("refs_prepped")
    made = []
    for seg in plan["segments"]:
        if only and seg["id"] not in only:
            continue
        first = shots[seg["ledger"][0]["id"]]
        rf = first["cut_first"] - seg["pre_roll"] if frame == "first" else first["cut_first"] + first["n"] // 2
        still = Path(first["frames_dir"]) / f"f_{rf:04d}.png"
        require(still.is_file(), f"No render frame {still}")
        if project.work("anchors", anchor_name(first["id"], rf)).exists():
            continue                                         # already approved for this exact frame
        imgs, roles, who = [still], [], []
        for c, ids in seg["looks"].items():
            for look_id in ids:
                face = (looks[look_id].get("approved") or {}).get("face") or (looks[look_id].get("approved_refs") or [None])[0]
                require(face, f"{seg['id']}: approve a photoreal face ref for {look_id} before anchors (lookdev refs)")
                imgs.append(refprep.prepare(project.root / face, prepped, aspect=16 / 9))
                roles.append(f"IMAGE {len(imgs)} gives only the facial features, hair and clothes of "
                             f"{looks[look_id]['description'].split(':')[0]}.")
                who.append(looks[look_id]["description"] + ".")
        roles.append("Ignore the other images' composition, background and lighting.")
        b = beats.get(first["id"], {})
        prompt = ANCHOR_PROMPT.format(roles=" ".join(roles), beat=b.get("beat", ""), proxies=b.get("proxies", ""),
                                      loc=project.bible["locations"][seg["location"]], block=st["block"],
                                      who=" ".join(who))
        job = project.work("jobs", batch, f"{first['id']}_f{rf:04d}")
        fal_jobs.draft(job, {"endpoint": profile["endpoint"],
                             "input": build_input(profile, prompt, imgs[:profile["refs"]["max_images"]], "landscape")})
        _ctx(job, model=profile["id"], resolution="landscape", images=profile["payload"].get("num_images", 1),
             n_refs=len(imgs), kind="lookdev_anchor", shot=first["id"], render_frame=rf, frame=frame,
             still=str(still), shots=[first["id"]])
        made.append(job)
    return made


def draft_plates(project, profile, batch, shots=None):
    """Face-free plates from approved anchors (any plan): anchors/<SHOT>_fNNNN.png -> plates/<same name>."""
    made = []
    for anchor in sorted(project.work("anchors").glob("*_f[0-9][0-9][0-9][0-9].png")):
        sid = anchor.stem.rsplit("_f", 1)[0]
        if (shots and sid not in shots) or project.work("plates", anchor.name).exists():
            continue
        job = project.work("jobs", batch, anchor.stem)
        fal_jobs.draft(job, {"endpoint": profile["endpoint"], "input": build_input(profile, PLATE_PROMPT, [anchor], "landscape")})
        _ctx(job, model=profile["id"], resolution="landscape", images=profile["payload"].get("num_images", 1), n_refs=1,
             kind="lookdev_plate", shot=sid, anchor=anchor.name, still=str(anchor), shots=[sid])
        made.append(job)
    require(made, "No approved anchors without a plate (approve anchors first)")
    return made


def _gray(path, w=480, h=270):
    from PIL import Image
    return np.asarray(Image.open(path).convert("L").resize((w, h)), dtype=np.float32)[None]


def edge_psnr(a, b):
    from qa import edges
    ea, eb = edges(a, 1)[0], edges(b, 1)[0]
    ea, eb = ea / (ea.max() + 1e-6) * 255, eb / (eb.max() + 1e-6) * 255
    mse = float(np.mean((ea - eb) ** 2))
    return 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)


def score(job):
    """Edge PSNR and edge NCC of every downloaded candidate against its source frame."""
    from qa import edges, ncc
    ctx = read_json(Path(job) / "context.json")
    src = ctx.get("still")
    res = []
    for o in read_json(Path(job) / "outputs.json"):
        r = {"file": o["file"], "edge_psnr_db": None, "edge_ncc": None}
        if src:
            g, t = _gray(src), _gray(o["file"])
            r["edge_psnr_db"] = round(edge_psnr(g, t), 2)
            r["edge_ncc"] = round(ncc(edges(g)[0], edges(t)[0]), 3)
        res.append(r)
    res.sort(key=lambda r: -(r["edge_psnr_db"] or 0))
    write_json(Path(job) / "scores.json", res)
    return res


def approve(project, job, file, note=""):
    ctx = read_json(Path(job) / "context.json")
    file = Path(file).resolve()
    require(file.is_file() and str(file).startswith(str(Path(job).resolve())), "Pick a file from this job's outputs")
    if ctx["kind"] == "lookdev_ref":
        dst_dir = project.work("refs", ctx["look"])
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / f"{ctx['look']}_{ctx['ref_kind']}_{len(list(dst_dir.glob('*'))) + 1:02d}{file.suffix}"
        shutil.copyfile(file, dst)
        bible_p = project.path("bible")
        bible = read_json(bible_p)
        lk = bible["looks"][ctx["look"]]
        approved = lk.setdefault("approved", dict(zip(("face", "body"), lk.get("approved_refs", []))))
        approved[ctx["ref_kind"]] = str(dst.relative_to(project.root))      # re-approval replaces that kind
        lk["approved_refs"] = [approved[k] for k in ("face", "body") if approved.get(k)]
        write_json(bible_p, bible)
    elif ctx["kind"] == "lookdev_anchor":
        dst = project.work("anchors", anchor_name(ctx["shot"], ctx["render_frame"]))
        dst.parent.mkdir(parents=True, exist_ok=True)
        _save_png(file, dst)
    else:
        dst = project.work("plates", ctx["anchor"])
        dst.parent.mkdir(parents=True, exist_ok=True)
        _save_png(file, dst)
    log_p = project.work("lookdev_approvals.json")
    log = read_json(log_p) if log_p.exists() else []
    log.append({"at": now(), "job": str(job), "file": str(file), "approved_as": str(dst), "note": note})
    write_json(log_p, log)
    return dst


def _save_png(src, dst):
    from PIL import Image
    if dst.exists():                                   # keep the previous approval
        dst.rename(dst.with_name(f"{dst.stem}_prev_{now().replace(':', '')}{dst.suffix}"))
    Image.open(src).convert("RGB").save(dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("refs")
    r.add_argument("--project", required=True)
    r.add_argument("--model", required=True, help="image profile id, e.g. nano-banana-pro-edit")
    r.add_argument("--batch", required=True)
    r.add_argument("--looks", help="comma-separated look ids (default: all)")
    x = sub.add_parser("anchors")
    x.add_argument("--project", required=True)
    x.add_argument("--model", required=True)
    x.add_argument("--plan", required=True)
    x.add_argument("--batch", required=True)
    x.add_argument("--only", help="segment ids")
    x.add_argument("--frame", choices=["mid", "first"], default="mid")
    y = sub.add_parser("plates")
    y.add_argument("--project", required=True)
    y.add_argument("--model", required=True)
    y.add_argument("--batch", required=True)
    y.add_argument("--only", help="shot ids (default: every approved anchor without a plate)")
    s = sub.add_parser("score")
    s.add_argument("--job", required=True)
    p = sub.add_parser("approve")
    p.add_argument("--project", required=True)
    p.add_argument("--job", required=True)
    p.add_argument("--file", required=True)
    p.add_argument("--note", default="")
    a = ap.parse_args(argv)
    if a.cmd == "score":
        for x in score(a.job):
            print(f"{x['edge_psnr_db']} dB  ncc {x['edge_ncc']}  {x['file']}")
        return
    project = Project(a.project)
    if a.cmd == "approve":
        print("approved ->", approve(project, a.job, a.file, a.note))
        return
    prof = load_profile(a.model)
    require(prof["kind"] == "image", f"{a.model} is not an image profile")
    only = set(a.only.split(",")) if getattr(a, "only", None) else None
    if a.cmd == "refs":
        jobs = draft_refs(project, prof, a.batch, set(a.looks.split(",")) if a.looks else None)
    elif a.cmd == "anchors":
        jobs = draft_anchors(project, prof, a.plan, a.batch, only, a.frame)
    else:
        jobs = draft_plates(project, prof, a.batch, only)
    print(f"drafted {len(jobs)} job(s) in {project.work('jobs', a.batch)}; next: fal_jobs.py upload, quote.py finalize")


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
