---
name: mac-fleet
description: Run compute on the user's other Mac minis (a Mac mini M4 and a second Mac mini M6) over Tailscale SSH - check hosts, copy files, start/watch/stop detached jobs, see memory/GPU use, upscale clips, and retire leftover local-video-generation installs (retire-h3). Use when the user wants work split across machines, mentions the M4 / other M6 / Mac fleet / Tailscale / remote Mac / separate computing, or a long render queue would finish sooner in parallel.
---

# mac-fleet: separate computing on the user's Mac minis

Built 2026-10-07. Tool: `~/.claude/skills/mac-fleet/scripts/fleet.py` (stdlib Python, uses the system `ssh` and
`rsync`). Run `python3 ~/.claude/skills/mac-fleet/scripts/fleet.py --help` for every command.

## The fleet (tailnet tailf9113c.ts.net)
| name | machine | Tailscale IP | notes |
|---|---|---|---|
| (this Mac) | macmini-m6-anhe, Apple M6, 32 GB, 12-core GPU | 100.90.64.101 | Blender, Drive sync, the project (H3 install to retire) |
| `m4` | Louis's Mac mini, Apple M4, 16 GB, 10-core GPU, macOS 26.5.1, ~66 GB free | 100.112.33.79 | tag:macmini; prep/finishing node |
| `m6b` | macmini-m6-33, Apple M6, 32 GB, 12-core GPU, macOS 27.0.1, ~290 GB free | 100.64.215.110 | tag:macmini; Blender / code-video renders (H3 install to retire) |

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
   for large pushes; fix the network first.

## Roles by RAM (one heavy job per Mac at a time)
- 24 GB and up (M6): Blender renders/passes, code-video renders (HyperFrames/Remotion/Manim), mflux pictures.
- 16 GB (M4): code-video renders, Blender passes, Real-ESRGAN upscale, ffmpeg encodes, reports.
Local video *generation* (H3 in ComfyUI, LTX) was retired on 2026-10-15: it did not pass the quality round.
Paid fal/Higgsfield runs need the user's explicit instruction and are not fleet jobs.

## Retiring the old H3 installs
`fleet.py check` flags `H3 LEFTOVER` on any host that still has `~/ComfyUI-H3`. Remove it with
`fleet.py retire-h3 HOST` (or `retire-h3 local` on this Mac). It deletes the folder plus the weight files its
model symlinks point to (~42 GB, possibly inside the Hugging Face cache), and refuses while a ComfyUI server
answers on :8188.

## MANDATORY: only necessary files, clean up after every job (user rule, 2026-10-07)
- Remote footprint = `~/fleet` (bin/, jobs/ and work/ scratch). Nothing else on a remote is ours; never touch
  it (the remote Macs hold the user's other projects).
- After every job: pull the results to this Mac, verify them, then `fleet.py clean HOST --scratch` (removes
  finished job files and ~/fleet/work when no job is running). If a pull fails its check, leave the remote
  as is for a look; clean it after deciding.

## Upscale and finishing on the M4
- Anime upscale to 1920x1080: `realesrgan-ncnn-vulkan -n realesr-animevideov3 -s 2` then Lanczos to 1080p
  (clearly crisper line art than resizing; ~3 s/frame on a busy M6, <2 GB memory).
- Blender passes, code-video renders, ffmpeg encodes, audit videos, reports/QA.

## Rules
- Local compute only: everything over the tailnet; no hosted render services.
- Record time and memory for long jobs (`fleet.py usage HOST` while they run).
- `job stop` kills by pid file / process group. Never `pkill -f` (it kills unrelated shells: a known gotcha).
- Disk surveys over SSH: `du` on ~ blocks for minutes on privacy-protected folders (Documents, Downloads,
  Desktop, Movies, Pictures). Measure only our footprint (`fleet.py clean HOST` prints what is left) or
  cap each `du` (`perl -e 'alarm 60; exec @ARGV' du -xsk DIR`).
- Long jobs run under `caffeinate -i` (done by `job start`). Ask before installing big things on a remote Mac
  the user hasn't set up for this, and before deleting anything there that this tool didn't create.

## Verified (2026-10-07; the h3 commands were removed 2026-10-15)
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
