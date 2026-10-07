"""Build and queue one H3 Track-A job (Ref2VA GGUF + Fun ControlNet 2.0 + reference pictures) on the local
ComfyUI server (~/ComfyUI-H3/run_server.sh), wait for it, and log time and outputs.

  python3 restyle/h3/comfy_job.py N05 --preset taomate --seed 7
  python3 restyle/h3/comfy_job.py N05 --preset base20 --control passes/N05/depth   # quality reference
  python3 restyle/h3/comfy_job.py N05 --preset taomate --control passes/N07/depth --tag wrongctl  # control test

Inputs per shot (made by make_prompts.py / depth_to_control.py / the reference stage):
  prompts/<ID>.txt, refsets/<ID>.json (picture order + grid length), passes/<ID>/depth/*.png (control frames),
  refs/<look>_<kind>.png and plates/<ID>_plate.png (copied into ComfyUI/input/h3/ on submit).
Outputs: ~/ComfyUI-H3/output/h3/<ID>_<tag>/f_*.png (+ .mp4 preview), runs/<ID>_<tag>.json (settings, timing).
"""
import argparse
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path

H3 = Path(__file__).resolve().parent
COMFY = Path.home() / "ComfyUI-H3"
URL = "http://127.0.0.1:8188"

PRESETS = {
    # TaoMate 3-step: drafts for framing and motion (user's choice for night 0); off-label on Ref2VA.
    "taomate": {"lora": "minimax_h3_taomate_3step_lora_avg_rank_19_bf16.safetensors", "lora_strength": 1.0,
                "steps": 3, "sampler": "euler", "scheduler": "simple", "shift": 12.0},
    # Base quality reference: 20 steps, no speed LoRA (finals recipe).
    "base20": {"lora": None, "steps": 20, "sampler": "res_multistep", "scheduler": "simple", "shift": 12.0},
    # 20-step finals on 32 GB: euler keeps no multistep history (res_multistep OOMed at step ~20 on N05, 107 f)
    # alibaba-pai Ref2VA Acc 8-step (PDD), Kijai pruned ComfyUI conversion: Ref2VA-trained middle ground
    "acc8": {"lora": "MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy.safetensors", "lora_strength": 1.0,
             "steps": 8, "sampler": "euler", "scheduler": "simple", "shift": 12.0},
    "base20e": {"lora": None, "steps": 20, "sampler": "euler", "scheduler": "simple", "shift": 12.0},
}
MODELS = {
    "unet": "MiniMax-H3-Ref2VA-Pruned-Q4_K_M.gguf",
    "clip": "qwen3vl-32B-MiniMax-H3-Q4_K_M.gguf",
    "vae": "minimax_h3_video_vae_fp16.safetensors",
    "audio_vae": "minimax_h3_audio_vae_fp32.safetensors",
    "controlnet": "minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors",
}


def api(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data else None,
                                 headers={"Content-Type": "application/json"})
    body = urllib.request.urlopen(req, timeout=60).read()
    return json.loads(body) if body.strip() else {}


def stage_inputs(sid, refset, control_dir, refs_dir="refs"):
    """Copy reference pictures into ComfyUI/input/h3/ and return their input-relative names."""
    dst = COMFY / "input" / "h3"
    dst.mkdir(parents=True, exist_ok=True)
    names = []
    for p in refset["pictures"]:
        src = H3 / p["file"] if p["kind"] == "plate" else H3 / refs_dir / Path(p["file"]).name
        if not src.is_file():
            raise SystemExit(f"missing reference picture {src}")
        name = f"{sid}__{src.name}" if p["kind"] == "plate" else src.name
        shutil.copy2(src, dst / name)
        names.append(f"h3/{name}")
    frames = sorted(Path(control_dir).glob("*.png"))
    if len(frames) < refset["length"]:
        raise SystemExit(f"control has {len(frames)} frames, need {refset['length']}")
    return names


def build_graph(sid, prompt, refset, ref_names, control_dir, pre, args, out_prefix):
    g = {}
    n = iter(range(1, 1000))

    def node(cls, **inputs):
        k = str(next(n))
        g[k] = {"class_type": cls, "inputs": inputs}
        return k

    unet = node("UnetLoaderGGUF", unet_name=MODELS["unet"])
    model = [unet, 0]
    if pre["lora"]:
        model = [node("LoraLoaderModelOnly", model=model, lora_name=pre["lora"],
                      strength_model=pre.get("lora_strength", 1.0)), 0]
    model = [node("MiniMaxH3SigmaShift", model=model, shift_video=pre["shift"], shift_audio=3.0), 0]
    if args.chunk_ff:
        model = [node("MiniMaxChunkFeedForward", model=model, chunks=args.chunk_ff, seq_threshold=4096), 0]
    vae = [node("VAELoader", vae_name=MODELS["vae"]), 0]
    avae = [node("VAELoader", vae_name=MODELS["audio_vae"]), 0]
    patch = [node("ModelPatchLoader", name=MODELS["controlnet"]), 0]
    ctl = [node("LoadImagesFromFolderKJ", folder=str(Path(control_dir).resolve()), width=refset["width"],
                height=refset["height"], keep_aspect_ratio="stretch", image_load_cap=refset["length"],
                start_index=0, include_subfolders=False), 0]
    model = [node("MiniMaxH3FunControlNetApply", model=model, model_patch=patch, vae=vae,
                  strength=args.cn_strength, start_percent=0.0, end_percent=args.cn_end, control_video=ctl), 0]
    clip = [node("CLIPLoaderGGUF", clip_name=MODELS["clip"], type="minimax"), 0]
    r2v_in = {"clip": clip, "vae": vae, "audio_vae": avae, "prompt": prompt, "width": refset["width"],
              "height": refset["height"], "length": refset["length"], "ref_image_size": args.ref_size}
    for i, name in enumerate(ref_names):
        r2v_in[f"ref_images.ref_image_{i}"] = [node("LoadImage", image=name), 0]
    r2v = node("MiniMaxH3ReferenceToVideo", **r2v_in)
    guider = node("BasicGuider", model=model, conditioning=[r2v, 0])
    sigmas = node("BasicScheduler", model=model, scheduler=pre["scheduler"], steps=pre["steps"], denoise=1.0)
    sampler = node("KSamplerSelect", sampler_name=pre["sampler"])
    noise = node("RandomNoise", noise_seed=args.seed)
    samp = node("SamplerCustomAdvanced", noise=[noise, 0], guider=[guider, 0], sampler=[sampler, 0],
                sigmas=[sigmas, 0], latent_image=[r2v, 1])
    images = [node("VAEDecode", samples=[samp, 0], vae=vae), 0]
    node("SaveImage", images=images, filename_prefix=f"{out_prefix}/f")
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sid")
    ap.add_argument("--preset", default="taomate", choices=list(PRESETS))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--control", default=None, help="folder of control PNGs (default passes/<ID>/depth)")
    ap.add_argument("--cn-strength", type=float, default=0.8)
    ap.add_argument("--cn-end", type=float, default=0.6)
    ap.add_argument("--ref-size", default="match", choices=["match", "max"])
    ap.add_argument("--chunk-ff", type=int, default=0)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--refs-dir", default="refs", help="reference picture folder (refs_smoke = CG stand-ins, mechanics only)")
    ap.add_argument("--wait", default=None, help="resume waiting for an already-queued prompt_id")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    sid = args.sid
    pre = PRESETS[args.preset]
    tag = args.tag or f"{args.preset}_s{args.seed}"
    refset = json.loads((H3 / "refsets" / f"{sid}.json").read_text())
    prompt = (H3 / "prompts" / f"{sid}.txt").read_text()
    control = Path(args.control) if args.control else H3 / "passes" / sid / "depth"
    if not control.is_absolute():
        control = H3 / control
    ref_names = stage_inputs(sid, refset, control, args.refs_dir)
    out_prefix = f"h3/{sid}_{tag}"
    graph = build_graph(sid, prompt, refset, ref_names, control, pre, args, out_prefix)
    runs = H3 / "runs"
    runs.mkdir(exist_ok=True)
    rec = {"sid": sid, "tag": tag, "preset": args.preset, **pre, "seed": args.seed, "cn_strength": args.cn_strength,
           "cn_end": args.cn_end, "ref_size": args.ref_size, "control": str(control), "models": MODELS,
           "length": refset["length"], "size": [refset["width"], refset["height"]], "pictures": ref_names}
    if args.dry:
        print(json.dumps(graph, indent=1)[:3000])
        return
    t0 = time.time()
    if args.wait:
        pid = args.wait
        rec["resumed_wait"] = True
    else:
        pid = api("/prompt", {"prompt": graph, "client_id": "h3-night0"})["prompt_id"]
    (runs / f"{sid}_{tag}.queued").write_text(pid)
    print(f"queued {sid} {tag} prompt_id={pid}", flush=True)
    while True:
        time.sleep(10)
        h = api(f"/history/{pid}")
        if pid in h:
            st = h[pid].get("status", {})
            rec.update({"prompt_id": pid, "status": st.get("status_str"), "seconds": round(time.time() - t0, 1),
                        "messages": [m[0] for m in st.get("messages", [])]})
            if st.get("status_str") != "success":
                rec["error"] = [m for m in st.get("messages", []) if m[0] == "execution_error"]
            break
    (runs / f"{sid}_{tag}.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec[k] for k in ("sid", "tag", "status", "seconds")}))
    if rec.get("error"):
        print(json.dumps(rec["error"], indent=1)[:3000])
        sys.exit(1)


if __name__ == "__main__":
    main()
