#!/usr/bin/env python3
"""mac-fleet: run work on the user's other Mac minis over Tailscale (plain OpenSSH client; works with macOS
Remote Login + key, or a Tailscale SSH server). Stdlib only. Hosts come from FLEET_* lines in the .env; no
other line of that file is read into memory, and nothing secret is printed.

  fleet.py hosts                          configured hosts
  fleet.py check [HOST ...]               reach + chip, RAM, GPU cores, macOS, free disk, tools, H3 leftovers, role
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
  fleet.py retire-h3 HOST|local         remove a retired ComfyUI-H3 install and its weights (local video generation was
                                          retired 2026-10-15); refuses while ComfyUI is running
Env file: $FLEET_ENV, else $VIDEO_ENV, else $VIDEO_HOME/.env, else the .env of the repository this file is in,
else ~/Projects/Generate_Video/.env.
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
REPO = Path(__file__).resolve().parents[3]   # the repository, unless this is an installed copy
if not ((REPO / ".env").is_file() and (REPO / "skills").is_dir()):
    REPO = HOME / "Projects/Generate_Video"
ENV = Path(os.environ.get("FLEET_ENV") or os.environ.get("VIDEO_ENV")
           or Path(os.environ.get("VIDEO_HOME") or REPO) / ".env").expanduser()
STATE = HOME / ".cache/mac-fleet/hosts.json"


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
echo "comfyui_h3=$([ -d ~/ComfyUI-H3 ] && echo yes || echo no)"
echo "fleet_jobs=$(ls ~/fleet/jobs/*.pid 2>/dev/null | wc -l | tr -d ' ')"
'''


def role(ram):
    if ram >= 24:
        return "Blender renders/passes, code-video renders (HyperFrames/Remotion/Manim), upscale, encodes"
    return "code-video renders, Blender passes, upscale, ffmpeg encodes, reports"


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
        left = " | H3 LEFTOVER: run `fleet.py retire-h3 " + n + "`" if info.get("comfyui_h3") == "yes" else ""
        print(f"   Blender {info['blender']} | missing tools: {tools or 'none'} | fleet jobs {info['fleet_jobs']}{left}")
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
    """Remove finished job files. scratch=True also removes ~/fleet/work when no job is running; a plain clean
    keeps pushed inputs."""
    remote = (
        'cd ~/fleet 2>/dev/null || exit 0; busy=0; '
        'for p in jobs/*.pid(N); do j=${p:t:r}; if kill -0 $(cat $p) 2>/dev/null; then busy=1; '
        'echo "keeping running job $j"; '
        'else rm -f jobs/$j.pid jobs/$j.exit jobs/$j.log; echo "removed finished job $j"; fi; done; '
        + ('if [ $busy = 0 ]; then rm -rf work; echo "removed job scratch"; fi; ' if scratch else '')
        + 'echo "left on host: $(du -sh ~/fleet | cut -f1) fleet"')
    return ssh(name, remote).returncode


# Local video generation (H3 in ComfyUI) was retired 2026-10-15. This removes an install and the weights its
# model symlinks point to (they may live outside the folder, e.g. in the Hugging Face cache).
RETIRE_H3 = r'''
d=~/ComfyUI-H3
[ -d $d ] || { echo "no ~/ComfyUI-H3 here"; exit 0; }
if curl -s -m 2 127.0.0.1:8188/system_stats >/dev/null; then echo "a ComfyUI server is running on :8188: stop it first (fleet.py job stop HOST comfy-server)"; exit 1; fi
targets=$(find $d/models -type l -exec realpath {} \; 2>/dev/null | grep -v "^$d/" | sort -u)
echo "removing:"; du -sh $d $=targets 2>/dev/null
rm -rf $d $=targets ~/fleet/h3_fetch.sh ~/fleet/work
echo "removed; free now: $(df -h ~ | awk 'NR==2{print $4}')"
'''


def cmd_retire_h3(name):
    if name == "local":
        return subprocess.run(["zsh", "-c", RETIRE_H3]).returncode
    return ssh(name, RETIRE_H3).returncode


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
    if have != "yes":   # a persistent ~30 MB tool; the only thing kept on a host besides ~/fleet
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
    if c == "retire-h3":
        return cmd_retire_h3(a[1])
    sys.exit(f"unknown command {c}; see fleet.py --help")


if __name__ == "__main__":
    sys.exit(main() or 0)
