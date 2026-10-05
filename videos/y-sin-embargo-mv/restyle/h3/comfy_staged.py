"""Staged H3 Track-A job for a 32 GB Mac: four small ComfyUI prompts per shot so the 15 GB text encoder, the
5 GB VAE and the 20 GB DiT+ControlNet are never resident together (MPS 'offload' = same RAM).

  python3 restyle/h3/comfy_staged.py N08 --preset taomate --seed 7 --refs-dir refs_smoke --tag smoke

  stage enc  : CLIPLoaderGGUF + VAEs + pictures -> MiniMaxH3ReferenceToVideo -> H3SaveStage(<name>)
  stage ctl  : VAE + depth frames + H3LoadStage(<name>) latent -> H3EncodeControl(<name>)
  stage samp : UnetLoaderGGUF [+LoRA] + SigmaShift + ModelPatchLoader + H3FunControlApplyLatent
               + H3LoadStage(<name>) -> SamplerCustomAdvanced -> H3SaveStage(<name>_out)
  stage dec  : VAE + H3LoadStage(<name>_out) -> VAEDecode -> SaveImage(h3/<ID>_<tag>/f)
Between stages: POST /free {unload_models, free_memory}. Per-stage seconds and peak footprint -> runs/<ID>_<tag>.json
"""
import argparse
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comfy_job as cj  # noqa: E402  (shared presets, models, api(), stage_inputs())

H3 = cj.H3


def footprint_gb(pid):
    try:
        out = subprocess.run(["footprint", "-p", str(pid)], capture_output=True, text=True, timeout=20).stdout
        for line in out.splitlines():
            if "phys_footprint:" in line:
                val, unit = line.split("phys_footprint:")[1].split()[:2]
                return float(val) / (1024 if unit.upper().startswith("MB") else 1)
    except Exception:
        pass
    return None


def server_pid():
    out = subprocess.run(["pgrep", "-f", "python main.py --listen 127.0.0.1 --port 8188"], capture_output=True,
                         text=True).stdout.split()
    return int(out[0]) if out else None


def swap_gb():
    s = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True).stdout
    return float(s.split("used = ")[1].split("M")[0]) / 1024


def gpu_util():
    out = subprocess.run(["ioreg", "-r", "-d", "1", "-c", "IOAccelerator"], capture_output=True, text=True).stdout
    i = out.find('"Device Utilization %"=')
    return int(out[i + 23:].split(",")[0].split("}")[0]) if i >= 0 else None


def sys_free_pct():
    out = subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if "free percentage" in line:
            return int(line.split(":")[1].strip().rstrip("%"))
    return None


def proc_cpu_rss(pid):
    out = subprocess.run(["ps", "-o", "%cpu=,rss=", "-p", str(pid)], capture_output=True, text=True).stdout.split()
    return (float(out[0]), int(out[1]) / 1048576) if len(out) == 2 else (None, None)


USAGE_ROWS = []


def run_stage(name, graph):
    pid = server_pid()
    samples = []
    stop = threading.Event()
    t0 = time.time()

    def watch():
        while not stop.is_set():
            cpu, rss = proc_cpu_rss(pid)
            row = {"t": round(time.time() - t0, 1), "stage": name, "footprint_gb": footprint_gb(pid),
                   "rss_gb": round(rss, 2) if rss else None, "cpu_pct": cpu, "gpu_pct": gpu_util(),
                   "swap_gb": round(swap_gb(), 2), "sys_free_pct": sys_free_pct()}
            samples.append(row)
            stop.wait(3)
    th = threading.Thread(target=watch, daemon=True)
    th.start()
    p = cj.api("/prompt", {"prompt": graph, "client_id": "h3-staged"})["prompt_id"]
    print(f"  [{name}] queued {p}", flush=True)
    while True:
        time.sleep(5)
        h = cj.api(f"/history/{p}")
        if p in h:
            st = h[p].get("status", {})
            break
    stop.set()
    th.join()
    USAGE_ROWS.extend(samples)

    def stat(key, fn):
        v = [r[key] for r in samples if r[key] is not None]
        return round(fn(v), 2) if v else None
    res = {"stage": name, "status": st.get("status_str"), "seconds": round(time.time() - t0, 1),
           "peak_footprint_gb": stat("footprint_gb", max), "peak_swap_gb": stat("swap_gb", max),
           "cpu_mean_pct": stat("cpu_pct", lambda v: sum(v) / len(v)), "cpu_peak_pct": stat("cpu_pct", max),
           "gpu_mean_pct": stat("gpu_pct", lambda v: sum(v) / len(v)), "gpu_peak_pct": stat("gpu_pct", max),
           "sys_free_min_pct": stat("sys_free_pct", min)}
    if st.get("status_str") != "success":
        res["error"] = [m for m in st.get("messages", []) if m[0] == "execution_error"]
    cj.api("/free", {"unload_models": True, "free_memory": True})
    time.sleep(3)
    print("  ", json.dumps({k: v for k, v in res.items() if k != "error"}), flush=True)
    return res


class G:
    def __init__(self):
        self.g, self.n = {}, 0

    def __call__(self, cls, **inputs):
        self.n += 1
        self.g[str(self.n)] = {"class_type": cls, "inputs": inputs}
        return str(self.n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sid")
    ap.add_argument("--preset", default="taomate", choices=list(cj.PRESETS))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--control", default=None)
    ap.add_argument("--cn-strength", type=float, default=0.8)
    ap.add_argument("--cn-end", type=float, default=0.6)
    ap.add_argument("--ref-size", default="match", choices=["match", "max"])
    ap.add_argument("--refs-dir", default="refs")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--from-stage", default="enc", choices=["enc", "ctl", "samp", "dec"])
    args = ap.parse_args()
    sid, pre = args.sid, cj.PRESETS[args.preset]
    tag = args.tag or f"{args.preset}_s{args.seed}"
    name = f"{sid}_{tag}"
    refset = json.loads((H3 / "refsets" / f"{sid}.json").read_text())
    prompt = (H3 / "prompts" / f"{sid}.txt").read_text()
    control = Path(args.control) if args.control else H3 / "passes" / sid / "depth"
    control = control if control.is_absolute() else H3 / control
    ref_names = cj.stage_inputs(sid, refset, control, args.refs_dir)
    W, Hh, L = refset["width"], refset["height"], refset["length"]
    M = cj.MODELS
    stages = []

    g = G()
    clip = [g("CLIPLoaderGGUF", clip_name=M["clip"], type="minimax"), 0]
    vae = [g("VAELoader", vae_name=M["vae"]), 0]
    avae = [g("VAELoader", vae_name=M["audio_vae"]), 0]
    r2v_in = {"clip": clip, "vae": vae, "audio_vae": avae, "prompt": prompt, "width": W, "height": Hh, "length": L,
              "ref_image_size": args.ref_size}
    for i, nm in enumerate(ref_names):
        r2v_in[f"ref_images.ref_image_{i}"] = [g("LoadImage", image=nm), 0]
    r2v = g("MiniMaxH3ReferenceToVideo", **r2v_in)
    g("H3SaveStage", name=name, conditioning=[r2v, 0], latent=[r2v, 1])
    stages.append(("enc", g.g))

    g = G()
    vae = [g("VAELoader", vae_name=M["vae"]), 0]
    ld = g("H3LoadStage", name=name)
    ctl = [g("LoadImagesFromFolderKJ", folder=str(control.resolve()), width=W, height=Hh, keep_aspect_ratio="stretch",
             image_load_cap=L, start_index=0, include_subfolders=False), 0]
    g("H3EncodeControl", vae=vae, control_video=ctl, latent=[ld, 1], name=name)
    stages.append(("ctl", g.g))

    g = G()
    model = [g("UnetLoaderGGUF", unet_name=M["unet"]), 0]
    if pre["lora"]:
        model = [g("LoraLoaderModelOnly", model=model, lora_name=pre["lora"],
                   strength_model=pre.get("lora_strength", 1.0)), 0]
    model = [g("MiniMaxH3SigmaShift", model=model, shift_video=pre["shift"], shift_audio=3.0), 0]
    patch = [g("ModelPatchLoader", name=M["controlnet"]), 0]
    model = [g("H3FunControlApplyLatent", model=model, model_patch=patch, name=name, strength=args.cn_strength,
               start_percent=0.0, end_percent=args.cn_end), 0]
    ld = g("H3LoadStage", name=name)
    guider = g("BasicGuider", model=model, conditioning=[ld, 0])
    sig = g("BasicScheduler", model=model, scheduler=pre["scheduler"], steps=pre["steps"], denoise=1.0)
    smp = g("KSamplerSelect", sampler_name=pre["sampler"])
    noise = g("RandomNoise", noise_seed=args.seed)
    out = g("SamplerCustomAdvanced", noise=[noise, 0], guider=[guider, 0], sampler=[smp, 0], sigmas=[sig, 0],
            latent_image=[ld, 1])
    g("H3SaveStage", name=name + "_out", latent=[out, 0])
    stages.append(("samp", g.g))

    g = G()
    vae = [g("VAELoader", vae_name=M["vae"]), 0]
    ld = g("H3LoadStage", name=name + "_out")
    img = [g("VAEDecode", samples=[ld, 1], vae=vae), 0]
    g("SaveImage", images=img, filename_prefix=f"h3/{sid}_{tag}/f")
    stages.append(("dec", g.g))

    order = [s for s, _ in stages]
    rec = {"sid": sid, "tag": tag, "preset": args.preset, **pre, "seed": args.seed, "cn_strength": args.cn_strength,
           "cn_end": args.cn_end, "ref_size": args.ref_size, "refs_dir": args.refs_dir, "models": M, "length": L,
           "size": [W, Hh], "pictures": ref_names, "stages": []}
    cj.api("/free", {"unload_models": True, "free_memory": True})
    t_all = time.time()
    for s, graph in stages[order.index(args.from_stage):]:
        r = run_stage(s, graph)
        rec["stages"].append(r)
        if r["status"] != "success":
            print(json.dumps(r.get("error"), indent=1)[:3000])
            break
    rec["seconds_total"] = round(time.time() - t_all, 1)
    (H3 / "runs").mkdir(exist_ok=True)
    (H3 / "runs" / f"{sid}_{tag}.json").write_text(json.dumps(rec, indent=1))
    if USAGE_ROWS:
        keys = list(USAGE_ROWS[0])
        (H3 / "runs" / f"{sid}_{tag}_usage.csv").write_text(
            "\n".join([",".join(keys)] + [",".join("" if r[k] is None else str(r[k]) for k in keys) for r in USAGE_ROWS]))
    print(json.dumps({"sid": sid, "tag": tag, "total_s": rec["seconds_total"],
                      "ok": all(r["status"] == "success" for r in rec["stages"]) and len(rec["stages"]) == 4}))


if __name__ == "__main__":
    main()
