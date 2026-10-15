---
name: mac-fleet
description: Run compute on the user's other Mac minis (a Mac mini M4 and a second Mac mini M6) over Tailscale SSH - check hosts, copy files, start/watch/stop detached jobs, see memory/GPU use, and farm out H3 video shots (provision weights, push one shot's inputs, run, pull frames back). Use when the user wants work split across machines, mentions the M4 / other M6 / Mac fleet / Tailscale / remote Mac / separate computing, or a long render queue would finish sooner in parallel.
---

# mac-fleet: separate computing on the user's Mac minis

Built 2026-10-07. Tool: `~/.claude/skills/mac-fleet/scripts/fleet.py` (stdlib Python, uses the system `ssh` and
`rsync`). Run `python3 ~/.claude/skills/mac-fleet/scripts/fleet.py --help` for every command.

## The fleet (tailnet tailf9113c.ts.net)
| name | machine | Tailscale IP | notes |
|---|---|---|---|
| (this Mac) | macmini-m6-anhe, Apple M6, 32 GB, 12-core GPU | 100.90.64.101 | ComfyUI-H3, Blender, Drive sync, the project |
| `m4` | Louis's Mac mini, Apple M4, 16 GB, 10-core GPU, macOS 26.5.1, ~66 GB free | 100.112.33.79 | tag:macmini; prep/finishing node |
| `m6b` | macmini-m6-33, Apple M6, 32 GB, 12-core GPU, macOS 27.0.1, ~290 GB free | 100.64.215.110 | tag:macmini; second H3 renderer |

Config lives in `~/Projects/Generate_Video/.env` (owner-only, git-ignored; the fal key is in there too, so never
`cat` it - read or change FLEET_ lines only): `FLEET_HOSTS=m4,m6b`, then `FLEET_<NAME>_HOST`, `_USER`, `_KEY`.
The user fills the USER values. `fleet.py check` prints the real chip/RAM, so fix the names if M4/M6 are swapped.

## One-time setup per remote Mac (the user does the clicks)
1. SSH login without a password prompt (jobs run unattended, `BatchMode=yes`). Either:
   - macOS Remote Login: System Settings > General > Sharing > Remote Login ON, then from this Mac
     `! ssh-copy-id -i ~/.ssh/id_ed25519.pub <user>@<ip>` (asks the remote password once), or
   - Tailscale SSH: only with the open-source `brew install tailscale` daemon (`sudo tailscale set --ssh`); the
     App Store / standalone Tailscale app cannot run an SSH server. "check" mode ACLs ask for browser re-auth,
     which breaks overnight jobs, so prefer Remote Login + key for unattended work.
2. Fill `FLEET_<NAME>_USER` in .env; run `fleet.py check` (writes `~/.cache/mac-fleet/hosts.json`).
3. Remote login shell must find Homebrew: `/opt/homebrew/bin` via `~/.zprofile` (commands run as `zsh -lc`).
4. Network: `tailscale ping <ip>` should say "via direct" (same LAN = fast). "via DERP" relays are far too slow
   for the ~42 GB of H3 weights; fix the network (or download weights on the remote from Hugging Face instead).

## Roles by RAM (one heavy job per Mac at a time)
- 32 GB (M6): H3 video, staged (peaks 28-32 GB footprint + 15-18 GB swap), mflux pictures (21 GB), Blender.
- 24 GB: mflux pictures (tight), Blender depth passes, ffmpeg encodes, reports. No H3 video.
- 16 GB: Blender depth passes, encodes, reports only.
Never run two heavy jobs on one Mac (H3 + mflux together thrash swap). This Mac keeps the Drive export,
reports and cleanup; remotes only compute.

## MANDATORY: only necessary files, clean up after every job (user rule, 2026-10-07)
- Remote footprint = `~/ComfyUI-H3` (renderer: code, custom nodes, .venv, the 7 weights; no git history, tests,
  docs, outputs) + `~/fleet` (jobs/ and work/ scratch). Nothing else on a remote is ours; never touch it (the
  remote Macs hold the user's other projects).
- After every job: pull results to this Mac, verify them, then clean the remote. `h3 pull` does this itself
  (frame count + stage status checked, then `h3 clean`); for other jobs run `fleet.py clean HOST`
  (removes finished job files, the fetch script once weights are in, and ~/fleet/work + ComfyUI input/temp
  whenever no H3 job is running). If a pull fails the check, the remote is left as is for a look; clean it
  after deciding.
- Then the usual local cleanup (export_audit.py, then cleanup.py --apply) on this Mac.

## Farming out H3 shots (h3-local-restyle pipeline)
1. Provision once (a 32 GB Mac with the same username + uv Python 3.12 path as this Mac):
   `fleet.py h3 install HOST` (copies ~/ComfyUI-H3 code + .venv, ~2 GB; torch/MPS work as-is) and
   `fleet.py h3 fetch HOST` (job h3-fetch: the host downloads the 7 weights from Hugging Face, resumable, sizes
   checked against this Mac; m6b got ~17-21 MB/s vs ~10 MB/s pushing from here). Different username or Python:
   follow the h3-local-restyle setup recipe on the host instead.
2. `fleet.py h3 serve HOST` once (job comfy-server), then per shot:
   `fleet.py h3 push HOST N05 --style anime --control passes/N05/depth_1024` (code, prompt, refset, pictures,
   control frames into ~/fleet/work/<project>/restyle/h3, plus the h3_stage_io node) ->
   `fleet.py h3 run HOST N05 -- --style anime --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0
   --split-steps 4 --size 1024x576 --control passes/N05/depth_1024 --tag anime_1024` (job h3_N05).
3. Watch: `fleet.py job status HOST`, `job tail HOST h3_N05`, `usage HOST`; `job wait HOST h3_N05` blocks.
4. Hand-off inside a local batch: write the host name into `restyle/h3/runs/<SHOT>_<TAG>.fleet`; when the local
   loop reaches that shot, comfy_staged.py waits for the remote job, pulls (which cleans the remote) and
   carries on, so the batch's report/export/cleanup include it.
Split a queue by expected minutes (Acc8 1024: ~48-66 s per output frame), longest shots first, so both M6s
finish together.

## The M4 (16 GB): no H3 video; prep and finishing work
- Anime upscale to 1920x1080: `realesrgan-ncnn-vulkan -n realesr-animevideov3 -s 2` then Lanczos to 1080p
  (clearly crisper line art than resizing; ~3 s/frame on a busy M6, <2 GB memory).
- Blender depth (and rain) passes for upcoming shots; ffmpeg encodes, audit videos, reports/QA.

## Rules
- Zero extra cost: everything local over the tailnet; no hosted render services.
- Record time and memory: comfy_staged.py writes the usage CSV on the remote; pull it with the frames.
- `job stop` kills by pid file / process group. Never `pkill -f` (it kills unrelated shells: a known gotcha).
- Disk surveys over SSH: `du` on ~ blocks for minutes on privacy-protected folders (Documents, Downloads,
  Desktop, Movies, Pictures). Measure only our footprint (`fleet.py clean HOST` prints what is left) or
  cap each `du` (`perl -e 'alarm 60; exec @ARGV' du -xsk DIR`).
- Long jobs run under `caffeinate -i` (done by `job start`). Ask before installing big things on a remote Mac
  the user hasn't set up for this, and before deleting anything there that this tool didn't create.

## Verified (2026-10-07)
- Against this Mac over its Tailscale IP: check, sh, push/pull (openrsync has no --mkpath: the tool makes remote
  folders first), job start/status/tail/stop, usage, h3 push.
- m6b (macmini-m6-33): check OK (M6, 32 GB, 12 GPU cores, macOS 27.0.1), h3 install + torch 2.14.1 MPS OK.
- m4: first refused ("tailnet policy does not permit you to SSH to this node": this Mac is tagged, the M4 was a
  user-owned untagged node). Fixed by the user: admin console > Machines > row menu (far right) > Edit tags >
  tag:macmini > Save (2026 UI wording). Then check OK; `upscale` OK: 24 frames 1024x576 -> 1920x1080 in 19 s
  end to end; the host keeps only ~/fleet/bin/realesrgan (27 MB) afterwards.
- m6b: h3 install (anchored excludes - an unanchored `input` exclude once dropped comfy_api/input and the server
  failed), h3 fetch (all 7 weights, sizes OK), h3 serve (ready in 12 s), h3 run N05 anime: ~970 s per Acc8 step
  at 1024x576 x 107 frames (137 min, same speed class as this Mac); hand-off + pull OK. Two clean bugs found
  and fixed: a zsh glob with no match aborted the whole `rm` (use `(N)`), and the post-pull clean did not
  remove ~/fleet/work (now `scratch=True`). After every batch run `fleet.py clean HOST --scratch` on each host.
- m4: `upscale` of 5 anime clips (365 frames) in 183 s end to end, frame counts checked.
