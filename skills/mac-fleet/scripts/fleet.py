#!/usr/bin/env python3
"""mac-fleet: run work on the user's other Mac minis over Tailscale (plain OpenSSH client; works with macOS
Remote Login + key, or a Tailscale SSH server). Stdlib only. Hosts come from FLEET_* lines in the .env; no
other line of that file is read into memory, and nothing secret is printed.

  fleet.py hosts                          configured hosts
  fleet.py check [HOST ...]               reach + chip, RAM, GPU cores, macOS, free disk, tools, ComfyUI-H3, role
  fleet.py sh HOST -- CMD ...             run a command in a login shell, stream output
  fleet.py push HOST LOCAL [REMOTE]       rsync up   (REMOTE default: the same path relative to ~)
  fleet.py pull HOST REMOTE [LOCAL]       rsync down (LOCAL default: the same path relative to ~)
  fleet.py job start HOST NAME -- CMD     detached under caffeinate; log ~/fleet/jobs/NAME.log, exit code .exit
  fleet.py job status HOST [NAME] | job tail HOST NAME [-n N] | job stop HOST NAME
  fleet.py job wait HOST NAME [--every 60]   block until the job ends; exit code = the job's exit code
  fleet.py usage HOST                     memory, swap, GPU busy %, top processes
  fleet.py upscale HOST IN.mp4 OUT.mp4 [--size 1920x1080] [--model realesr-animevideov3] [--scale 2] [--fps 24]
                                          anime/video upscale on the host (Real-ESRGAN ncnn on Metal, <2 GB memory):
                                          push clip -> frames -> x2 -> Lanczos to size -> crf 14 mp4 -> pull ->
                                          frame count checked -> host cleaned. Blocks until done.
  fleet.py clean HOST [--scratch]         remove finished job files (+ ~/fleet/work when idle with --scratch)
  fleet.py h3 install HOST                copy this Mac's ~/ComfyUI-H3 (code, custom nodes, .venv; no weights/outputs)
                                          - works as-is when the host has the same username and uv Python path
  fleet.py h3 fetch HOST                  the host downloads the H3 weights from Hugging Face itself (job h3-fetch;
                                          resumable, sizes checked against this Mac's files) - faster than pushing
  fleet.py h3 models HOST                 copy the H3 weights this Mac uses (~42 GB) into the host's ~/ComfyUI-H3
  fleet.py h3 push HOST SHOT [--style anime] [--control passes/SHOT/depth_1024]   code + inputs for one shot
  fleet.py h3 serve HOST                  start the host's ComfyUI server as a fleet job (comfy-server)
  fleet.py h3 run HOST SHOT -- ARGS       comfy_staged.py SHOT ARGS on the host, as job h3_SHOT
  fleet.py h3 pull HOST SHOT TAG          frames + run record + usage CSV back to this Mac, check the frame count,
                                          then clean the host (h3 clean); report/export/cleanup happen here
  fleet.py h3 clean HOST SHOT TAG         remove a shot's frames, stage files, job files and idle scratch
Env file: $FLEET_ENV or ~/Projects/Generate_Video/.env.
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
ENV = Path(os.environ.get("FLEET_ENV", HOME / "Projects/Generate_Video/.env"))
STATE = HOME / ".cache/mac-fleet/hosts.json"
H3_PROJECT = Path(os.environ.get("FLEET_H3_PROJECT", HOME / "Projects/Generate_Video/videos/y-sin-embargo-mv"))
H3_DIR = H3_PROJECT / "restyle/h3"
COMFY = HOME / "ComfyUI-H3"
REMOTE_PROJ = f"~/fleet/work/{H3_PROJECT.name}"     # per-job project mirror on a remote; removed after the pull
REMOTE_H3 = f"{REMOTE_PROJ}/restyle/h3"
H3_MODELS = ["unet/MiniMax-H3-Ref2VA-Pruned-Q4_K_M.gguf", "text_encoders/qwen3vl-32B-MiniMax-H3-Q4_K_M.gguf",
             "vae/minimax_h3_video_vae_fp16.safetensors", "vae/minimax_h3_audio_vae_fp32.safetensors",
             "model_patches/minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors",
             "loras/MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy.safetensors",
             "loras/minimax_h3_taomate_3step_lora_avg_rank_19_bf16.safetensors"]


def load_hosts():
    cfg = {}
    if ENV.exists():
        for line in ENV.read_text().splitlines():
            line = line.strip()
            if line.startswith("FLEET_") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k] = v.strip().strip('"').strip("'")
    hosts = {}
    for name in [h.strip() for h in cfg.get("FLEET_HOSTS", "").split(",") if h.strip()]:
        p = f"FLEET_{name.upper()}_"
        hosts[name] = {"host": cfg.get(p + "HOST", ""), "user": cfg.get(p + "USER", ""),
                       "key": os.path.expanduser(cfg.get(p + "KEY", ""))}
    return hosts


def target(name):
    hosts = load_hosts()
    if name not in hosts:
        sys.exit(f"unknown host '{name}'; configured: {', '.join(hosts) or 'none'} (FLEET_HOSTS in {ENV})")
    h = hosts[name]
    if not h["host"] or not h["user"] or h["user"] == "CHANGE_ME":
        sys.exit(f"{name}: set FLEET_{name.upper()}_HOST and FLEET_{name.upper()}_USER in {ENV}")
    return h


def ssh_opts(h):
    o = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=30",
         "-o", "StrictHostKeyChecking=accept-new"]
    if h["key"] and Path(h["key"]).exists():
        o += ["-i", h["key"]]
    return o


def ssh(name, cmd, capture=False, check=False):
    h = target(name)
    full = ["ssh", *ssh_opts(h), f"{h['user']}@{h['host']}", "zsh -lc " + shlex.quote(cmd)]
    return subprocess.run(full, capture_output=capture, text=True, check=check)


def rsync(name, src, dst, up=True, extra=()):
    h = target(name)
    if up:   # macOS openrsync has no --mkpath: create the remote folder first
        d = str(dst) if str(dst).endswith("/") else str(Path(str(dst)).parent)
        ssh(name, "mkdir -p " + (d if d.startswith("~") else shlex.quote(d)), check=True)
    else:
        (Path(dst) if str(dst).endswith("/") else Path(dst).parent).mkdir(parents=True, exist_ok=True)
    rem = f"{h['user']}@{h['host']}:"
    e = "ssh " + " ".join(shlex.quote(x) for x in ssh_opts(h))
    args = ["rsync", "-az", "--partial", "--progress", *extra, "-e", e,
            str(src), rem + str(dst)] if up else ["rsync", "-az", "--partial", "--progress", *extra, "-e", e,
                                                  rem + str(src), str(dst)]
    return subprocess.run(args).returncode


def rel_home(p):
    p = Path(p).expanduser().resolve()
    try:
        return "~/" + str(p.relative_to(HOME))
    except ValueError:
        return str(p)


PROBE = r'''
echo "computer=$(scutil --get ComputerName)"
echo "chip=$(sysctl -n machdep.cpu.brand_string)"
echo "ram_gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))"
echo "gpu_cores=$(system_profiler SPDisplaysDataType 2>/dev/null | awk -F': ' '/Total Number of Cores/{print $2; exit}')"
echo "macos=$(sw_vers -productVersion)"
echo "free_gb=$(df -g ~ | awk 'NR==2{print $4}')"
echo "swap=$(sysctl -n vm.swapusage | awk '{print $6}')"
echo "load=$(sysctl -n vm.loadavg | awk '{print $2}')"
for t in python3 uv ffmpeg git hf caffeinate tailscale; do echo "tool_$t=$(command -v $t >/dev/null && echo yes || echo no)"; done
echo "blender=$([ -x /Applications/Blender.app/Contents/MacOS/Blender ] && echo yes || echo no)"
echo "comfyui_h3=$([ -x ~/ComfyUI-H3/.venv/bin/python ] && echo yes || echo no)"
echo "comfy_running=$(curl -s -m 2 127.0.0.1:8188/system_stats >/dev/null && echo yes || echo no)"
echo "fleet_jobs=$(ls ~/fleet/jobs/*.pid 2>/dev/null | wc -l | tr -d ' ')"
'''


def role(ram):
    if ram >= 32:
        return "H3 video (staged, 32 GB class), mflux pictures, Blender passes, encodes"
    if ram >= 24:
        return "mflux pictures (21 GB peak, tight), Blender depth passes, encodes, reports - no H3 video"
    return "Blender depth passes, ffmpeg encodes, reports - no H3 video, no mflux"


def cmd_check(names):
    names = names or list(load_hosts())
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    for n in names:
        r = ssh(n, PROBE, capture=True)
        if r.returncode != 0:
            msg = (r.stderr or "").strip().splitlines()[-1:] or ["no output"]
            print(f"{n}: UNREACHABLE ({msg[0][:160]})")
            if "Permission denied" in (r.stderr or ""):
                h = target(n)
                print(f"  -> add this Mac's key on {n}:  ! ssh-copy-id -i {h['key'] or '~/.ssh/id_ed25519'}.pub "
                      f"{h['user']}@{h['host']}   (or enable Tailscale SSH there: brew tailscale + `tailscale set --ssh`)")
            continue
        info = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
        info["role"] = role(int(info.get("ram_gb", "0") or 0))
        state[n] = info
        print(f"{n}: {info.get('computer')} | {info.get('chip')} | {info.get('ram_gb')} GB | {info.get('gpu_cores')} GPU "
              f"cores | macOS {info.get('macos')} | {info.get('free_gb')} GB free | swap {info.get('swap')} | "
              f"load {info.get('load')}")
        tools = " ".join(k[5:] for k, v in info.items() if k.startswith("tool_") and v == "no")
        print(f"   ComfyUI-H3 {info['comfyui_h3']} (server {info['comfy_running']}) | Blender {info['blender']} | "
              f"missing tools: {tools or 'none'} | fleet jobs {info['fleet_jobs']}")
        print(f"   role: {info['role']}")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1))


def cmd_job(argv):
    sub, name = argv[0], argv[1]
    if sub == "start":
        job, cmd = argv[2], " ".join(argv[argv.index("--") + 1:])
        d = "~/fleet/jobs"
        inner = f"{cmd}; echo $? > {d}/{job}.exit"
        remote = (f"mkdir -p {d} && rm -f {d}/{job}.exit && nohup caffeinate -i zsh -lc {shlex.quote(inner)} "
                  f"> {d}/{job}.log 2>&1 < /dev/null & echo $! > {d}/{job}.pid && echo started {job} pid $(cat {d}/{job}.pid)")
        return ssh(name, remote).returncode
    if sub == "status":
        job = argv[2] if len(argv) > 2 else "*"
        remote = (f"for p in ~/fleet/jobs/{job}.pid(N); do j=${{p:t:r}}; "
                  f"if kill -0 $(cat $p) 2>/dev/null; then s=running; "
                  f"elif [ -f ~/fleet/jobs/$j.exit ]; then s=\"exit $(cat ~/fleet/jobs/$j.exit)\"; else s=stopped; fi; "
                  f"echo \"$j: $s | $(tail -1 ~/fleet/jobs/$j.log 2>/dev/null | cut -c1-150)\"; done")
        return ssh(name, remote).returncode
    if sub == "wait":
        import time
        every = int(argv[argv.index("--every") + 1]) if "--every" in argv else 60
        job = argv[2]
        while True:
            r = ssh(name, f"p=~/fleet/jobs/{job}.pid; if [ ! -f $p ]; then echo missing; "
                          f"elif kill -0 $(cat $p) 2>/dev/null; then echo running; "
                          f"else cat ~/fleet/jobs/{job}.exit 2>/dev/null || echo stopped; fi", capture=True)
            st = (r.stdout or "").strip() if r.returncode == 0 else "unreachable"
            if st not in ("running", "unreachable"):
                print(f"{job} on {name}: {st}", flush=True)
                return int(st) if st.isdigit() else 1
            time.sleep(every)
    if sub == "tail":
        n = argv[argv.index("-n") + 1] if "-n" in argv else "40"
        return ssh(name, f"tail -n {int(n)} ~/fleet/jobs/{argv[2]}.log").returncode
    if sub == "stop":
        # kill the job's process group by its pid file only (never pkill -f: it hits unrelated shells)
        return ssh(name, f"p=$(cat ~/fleet/jobs/{argv[2]}.pid) && kill -TERM -- -$(ps -o pgid= $p | tr -d ' ') "
                         f"2>/dev/null || kill $p; echo stopped {argv[2]}").returncode
    sys.exit(f"job {sub}?")


def cmd_clean(name, scratch=False):
    """Remove finished job files and the fetch script once weights are in. scratch=True (after an h3 pull) also
    removes ~/fleet/work and ComfyUI input/temp when no H3 job is running; a plain clean keeps pushed inputs."""
    remote = (
        'cd ~/fleet 2>/dev/null || exit 0; busy=0; '
        'for p in jobs/*.pid(N); do j=${p:t:r}; if kill -0 $(cat $p) 2>/dev/null; then busy=1; '
        '[[ $j == comfy-server ]] || echo "keeping running job $j"; '
        'else rm -f jobs/$j.pid jobs/$j.exit jobs/$j.log; echo "removed finished job $j"; fi; done; '
        '[ -f h3_fetch.sh ] && [ ! -f jobs/h3-fetch.pid ] && rm -f h3_fetch.sh && echo "removed h3_fetch.sh"; '
        'h3busy=0; for p in jobs/h3_*.pid(N); do kill -0 $(cat $p) 2>/dev/null && h3busy=1; done; '
        + ('if [ $h3busy = 0 ]; then rm -rf work ~/ComfyUI-H3/input/h3 ~/ComfyUI-H3/temp; echo "removed job scratch"; fi; '
           if scratch else '')
        + 'echo "left on host: $(du -sh ~/ComfyUI-H3 2>/dev/null | cut -f1) ComfyUI-H3, $(du -sh ~/fleet | cut -f1) fleet"')
    return ssh(name, remote).returncode


ESRGAN = HOME / ".local/share/realesrgan-ncnn-vulkan"      # self-contained binary (MoltenVK inside) + models


def frame_count(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


def cmd_upscale(a):
    name, src, out = a[0], Path(a[1]).expanduser(), Path(a[2]).expanduser()
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d   # noqa: E731
    w, h = opt("--size", "1920x1080").split("x")
    model, scale, fps = opt("--model", "realesr-animevideov3"), opt("--scale", "2"), opt("--fps", "24")
    tool = "~/fleet/bin/realesrgan"
    have = ssh(name, f"[ -x {tool}/realesrgan-ncnn-vulkan ] && [ -f {tool}/models/{model}-x{scale}.bin ] && echo yes",
               capture=True).stdout.strip()
    if have != "yes":   # a persistent ~30 MB tool; the only thing besides ~/ComfyUI-H3 kept on a host
        rsync(name, ESRGAN / "realesrgan-ncnn-vulkan", f"{tool}/realesrgan-ncnn-vulkan")
        for ext in ("bin", "param"):
            rsync(name, ESRGAN / "models" / f"{model}-x{scale}.{ext}", f"{tool}/models/")
    job = f"upscale_{src.stem[:60]}"
    wd = f"~/fleet/work/upscale/{job}"
    if rsync(name, src, f"{wd}/in.mp4") != 0:
        sys.exit("push failed")
    script = "\n".join([
        "set -e", f"cd {wd}", "mkdir -p frames up",
        "ffmpeg -loglevel error -y -i in.mp4 frames/f_%05d.png",
        f"{tool}/realesrgan-ncnn-vulkan -m {tool}/models -n {model} -s {scale} -i frames -o up -f png",
        f"ffmpeg -loglevel error -y -framerate {fps} -i up/f_%05d.png -vf scale={w}:{h}:flags=lanczos -c:v libx264 "
        "-crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart out.mp4",
        "rm -rf frames up in.mp4", "echo done"])
    ssh(name, f"cat > {wd}/run.sh <<'FLEETEOF'\n{script}\nFLEETEOF", check=True)
    cmd_job(["start", name, job, "--", f"zsh {wd}/run.sh"])
    rc = cmd_job(["wait", name, job, "--every", "15"])
    if rc != 0:
        cmd_job(["tail", name, job, "-n", "20"])
        sys.exit(f"{job} failed on {name}: remote left as is for a look")
    rsync(name, f"{wd}/out.mp4", out, up=False)
    n_in, n_out = frame_count(src), frame_count(out)
    print(f"{out.name}: {n_out}/{n_in} frames at {w}x{h}")
    if n_in != n_out:
        sys.exit("frame count mismatch: remote left as is")
    ssh(name, f"rm -rf {wd} ~/fleet/jobs/{job}.pid ~/fleet/jobs/{job}.exit ~/fleet/jobs/{job}.log; "
              "rmdir ~/fleet/work/upscale ~/fleet/work 2>/dev/null; true")
    return 0


USAGE = r'''
ps_=$(sysctl -n hw.pagesize); vm_stat | awk -v ps=$ps_ '/Pages free/{f=$3}/Pages active/{a=$3}/Pages wired/{w=$4}/occupied by compressor/{c=$5} END{printf "mem_used_gb=%.1f free_gb=%.1f compressed_gb=%.1f\n",(a+w+c)*ps/2^30,f*ps/2^30,c*ps/2^30}'
echo "swap: $(sysctl -n vm.swapusage)"
echo "gpu_busy_pct=$(ioreg -r -d 1 -w 0 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)"
top -l 1 -o mem -n 6 -stats pid,mem,cpu,command | tail -7
'''


def cmd_h3(argv):
    sub, name = argv[0], argv[1]
    if sub == "models":
        dirs = sorted({str(Path(m).parent) for m in H3_MODELS})
        ssh(name, "mkdir -p " + " ".join(f"~/ComfyUI-H3/models/{d}" for d in dirs), check=True)
        for m in H3_MODELS:
            link = COMFY / "models" / m
            real = link.resolve()
            if not real.exists():
                print(f"skip {m}: not on this Mac")
                continue
            dst = rel_home(real)
            ssh(name, f"mkdir -p {shlex.quote(str(Path(dst).parent))}", check=True)
            print(f"== {m} ({real.stat().st_size / 1e9:.1f} GB)")
            if rsync(name, real, dst) != 0:
                sys.exit(f"copy failed: {m}")
            rl = os.readlink(link)
            ssh(name, f"cd ~/ComfyUI-H3/models/{Path(m).parent} && ln -sfn {shlex.quote(rl)} {shlex.quote(Path(m).name)}",
                check=True)
        return 0
    if sub == "install":
        # anchor top-level names with "/": an unanchored "input" also dropped the comfy_api/input package
        ex = [f"--exclude={x}" for x in ("/models/_hf", "/output", "/input", "/user", "/temp", "/.github", "/tests",
                                         "/tests-unit", "/docs", "/custom_nodes/*/tests", "/custom_nodes/*/docs", ".git", "__pycache__",
                                         "*.log", "*.example")]
        return rsync(name, str(COMFY) + "/", "~/ComfyUI-H3/", extra=ex)
    if sub == "fetch":
        lines = ["set -e", "mkdir -p ~/ComfyUI-H3/models", "cd ~/ComfyUI-H3/models"]
        for m in H3_MODELS:
            link = COMFY / "models" / m
            real = link.resolve()
            rel = real.relative_to(COMFY / "models" / "_hf")      # <org>/<repo>/<path in repo>
            repo, path = "/".join(rel.parts[:2]), "/".join(rel.parts[2:])
            size = real.stat().st_size
            dst = f"_hf/{rel}"
            url = f"https://huggingface.co/{repo}/resolve/main/{path}"
            lines += [f"mkdir -p {shlex.quote(str(Path(dst).parent))}",
                      f"if [ \"$(stat -f %z {shlex.quote(dst)} 2>/dev/null)\" != {size} ]; then echo get {path}; "
                      f"curl -sSL --fail -C - --retry 5 -o {shlex.quote(dst)} {shlex.quote(url)}; fi",
                      f"[ \"$(stat -f %z {shlex.quote(dst)})\" = {size} ] && echo ok {path} || "
                      f"{{ echo SIZE MISMATCH {path}; exit 1; }}",
                      f"mkdir -p {Path(m).parent} && ln -sfn {shlex.quote(os.readlink(link))} {shlex.quote(m)}"]
        lines.append("echo all weights ok")
        script = "\n".join(lines)
        ssh(name, f"mkdir -p ~/fleet && cat > ~/fleet/h3_fetch.sh <<'FLEETEOF'\n{script}\nFLEETEOF", check=True)
        return cmd_job(["start", name, "h3-fetch", "--", "zsh ~/fleet/h3_fetch.sh"])
    if sub == "push":
        shot = argv[2]
        style = argv[argv.index("--style") + 1] if "--style" in argv else "photo"
        sfx = "" if style == "photo" else f"_{style}"
        ctl = argv[argv.index("--control") + 1] if "--control" in argv else f"passes/{shot}/depth"
        h3 = REMOTE_H3
        ssh(name, f"mkdir -p {h3}/tools {h3}/runs {h3}/prompts{sfx} {h3}/refsets{sfx} {h3}/refs{sfx} "
                  f"{h3}/{Path(ctl).parent} ~/ComfyUI-H3/custom_nodes", check=True)
        items = [("comfy_staged.py", ""), ("comfy_job.py", ""), ("tools/", "tools/"),
                 (f"prompts{sfx}/{shot}.txt", f"prompts{sfx}/"), (f"refsets{sfx}/{shot}.json", f"refsets{sfx}/"),
                 (f"refs{sfx}/", f"refs{sfx}/"), (ctl.rstrip("/") + "/", ctl.rstrip("/") + "/")]
        for src, dst in items:
            if rsync(name, H3_DIR / src if not src.endswith("/") else str(H3_DIR / src) + "/", f"{h3}/{dst}") != 0:
                sys.exit(f"push failed: {src}")
        return rsync(name, COMFY / "custom_nodes/h3_stage_io.py", "~/ComfyUI-H3/custom_nodes/")
    if sub == "serve":
        return cmd_job(["start", name, "comfy-server", "--", "~/ComfyUI-H3/run_server.sh"])
    if sub == "run":
        shot, args = argv[2], " ".join(argv[argv.index("--") + 1:]) if "--" in argv else ""
        proj = REMOTE_PROJ
        return cmd_job(["start", name, f"h3_{shot}", "--", f"cd {proj} && python3 restyle/h3/comfy_staged.py {shot} {args}"])
    if sub == "pull":
        shot, tag = argv[2], argv[3]
        run = f"{shot}_{tag}"
        (COMFY / "output/h3" / run).mkdir(parents=True, exist_ok=True)
        rc = rsync(name, f"~/ComfyUI-H3/output/h3/{run}/", str(COMFY / "output/h3" / run) + "/", up=False)
        for f in (f"{run}.json", f"{run}_usage.csv"):
            rc |= rsync(name, f"{REMOTE_H3}/runs/{f}", str(H3_DIR / "runs") + "/", up=False)
        rec = H3_DIR / "runs" / f"{run}.json"
        if rc or not rec.exists():
            print(f"pull of {run} incomplete: remote left as is")
            return 1
        d = json.loads(rec.read_text())
        d["fleet_host"] = name
        rec.write_text(json.dumps(d, indent=1))
        got = len(list((COMFY / "output/h3" / run).glob("f_*.png")))
        if got != d.get("length") or not all(x.get("status") == "success" for x in d.get("stages", [])):
            print(f"{run}: {got}/{d.get('length')} frames or a failed stage: remote left as is for a look")
            return 1
        print(f"{run}: {got} frames pulled; cleaning {name}")
        return cmd_h3(["clean", name, shot, tag])
    if sub == "clean":
        # user rule: after a job only what the next job needs stays (the renderer + weights); never touch
        # anything outside ~/ComfyUI-H3/{output,input,temp} and ~/fleet
        shot, tag = argv[2], argv[3]
        run = f"{shot}_{tag}"
        # (N): zsh aborts the whole rm when a glob matches nothing
        ssh(name, f"rm -rf ~/ComfyUI-H3/output/h3/{run} ~/ComfyUI-H3/output/h3_stages/{run}*(N) "
                  f"~/fleet/jobs/h3_{shot}.pid ~/fleet/jobs/h3_{shot}.exit ~/fleet/jobs/h3_{shot}.log; "
                  f"echo removed {run} outputs")
        return cmd_clean(name, scratch=True)
    sys.exit(f"h3 {sub}?")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    c = a[0]
    if c == "hosts":
        for n, h in load_hosts().items():
            ok = h["host"] and h["user"] and h["user"] != "CHANGE_ME"
            print(f"{n}: {h['user'] or '?'}@{h['host'] or '?'}  key={'yes' if h['key'] and Path(h['key']).exists() else 'no'}"
                  f"  {'ready' if ok else 'EDIT .env'}")
        return 0
    if c == "check":
        return cmd_check(a[1:])
    if c == "sh":
        return ssh(a[1], " ".join(a[a.index("--") + 1:])).returncode
    if c == "push":
        return rsync(a[1], Path(a[2]).expanduser(), a[3] if len(a) > 3 else rel_home(a[2]))
    if c == "pull":
        local = Path(a[3]).expanduser() if len(a) > 3 else HOME / a[2].removeprefix("~/")
        return rsync(a[1], a[2], local, up=False)
    if c == "job":
        return cmd_job(a[1:])
    if c == "usage":
        return ssh(a[1], USAGE).returncode
    if c == "clean":
        return cmd_clean(a[1], scratch="--scratch" in a)
    if c == "upscale":
        return cmd_upscale(a[1:])
    if c == "h3":
        return cmd_h3(a[1:])
    sys.exit(f"unknown command {c}; see fleet.py --help")


if __name__ == "__main__":
    sys.exit(main() or 0)
