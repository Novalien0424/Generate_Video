---
name: mac-fleet
description: Runs compute on the user's other Mac minis (a Mac mini M4 and a second Mac mini M6) over Tailscale SSH - checks hosts, copies files, starts, watches and stops detached jobs, reads memory and GPU use, upscales clips, and removes an old local-video-generation install (retire-h3). Use when the user wants work split across machines, mentions the M4 / other M6 / Mac fleet / Tailscale / remote Mac / separate computing, or a long render queue would finish sooner in parallel.
---

# mac-fleet: separate computing on the user's Mac minis

Tool: `skills/mac-fleet/scripts/fleet.py` in this repository, not an installed copy under
`~/.claude/skills` (stdlib Python, uses the system `ssh` and `rsync`). Run
`python3 skills/mac-fleet/scripts/fleet.py --help` for every command
(hosts, check, sh, push, pull, job start/status/tail/wait/stop, usage, upscale, clean, retire-h3).
There is no per-command help: `fleet.py <command> --help` is read as a host name.

## The fleet (tailnet tailf9113c.ts.net; as checked 2026-10-07, `fleet.py check` prints the current values)
| name | machine | Tailscale IP | notes |
|---|---|---|---|
| (this Mac) | macmini-m6-anhe, Apple M6, 32 GB, 12-core GPU | 100.90.64.101 | Blender, Drive sync, the project |
| `m4` | Louis's Mac mini, Apple M4, 16 GB, 10-core GPU | 100.112.33.79 | tag:macmini; prep/finishing node |
| `m6b` | macmini-m6-33, Apple M6, 32 GB, 12-core GPU | 100.64.215.110 | tag:macmini; Blender / code-video renders (H3 install to retire) |

Config lives in `~/Projects/Generate_Video/.env` (owner-only, git-ignored; the fal key is in there too, so never
`cat` it - read or change FLEET_ lines only): `FLEET_HOSTS=m4,m6b`, then `FLEET_<NAME>_HOST`, `_USER`, `_KEY`.
The user fills the USER values. `$FLEET_ENV` points the tool at another env file. `fleet.py check` prints the real
chip/RAM, so fix the names if M4/M6 are swapped.
If `fleet.py hosts` lists nothing, the `FLEET_*` lines are missing from `.env` (they were on 2026-12-09): add
them from the table above and `.env.example`, touching no other line. Until then plain `ssh louiss-mac-mini`
reaches the M4 (it did on that date).

## One-time setup per remote Mac (the user does the clicks)
1. SSH login without a password prompt (jobs run unattended, `BatchMode=yes`). Either:
   - macOS Remote Login: System Settings > General > Sharing > Remote Login ON, then from this Mac
     `! ssh-copy-id -i ~/.ssh/id_ed25519.pub <user>@<ip>` (asks the remote password once), or
   - Tailscale SSH: only with the open-source `brew install tailscale` daemon (`sudo tailscale set --ssh`); the
     App Store / standalone Tailscale app cannot run an SSH server. "check" mode ACLs ask for browser re-auth,
     which breaks overnight jobs, so prefer Remote Login + key for unattended work.
2. Fill `FLEET_<NAME>_USER` in .env; run `fleet.py check` (writes `~/.cache/mac-fleet/hosts.json`). If SSH is
   refused with "tailnet policy does not permit you to SSH to this node", this Mac is tagged and the target is an
   untagged user-owned node: the user tags it in the Tailscale admin console (Machines > row menu at far right >
   Edit tags > `tag:macmini` > Save).
3. Remote login shell must find Homebrew: `/opt/homebrew/bin` via `~/.zprofile` (commands run as `zsh -lc`).
4. Network: `tailscale ping <ip>` should say "via direct" (same LAN = fast). "via DERP" relays are far too slow
   for large pushes; fix the network first.

## Roles by RAM (one heavy job per Mac at a time)
- 24 GB and up (M6): Blender renders/passes, code-video renders (HyperFrames/Remotion/Manim).
- 16 GB (M4): code-video renders, Blender passes, Real-ESRGAN upscale, ffmpeg encodes, reports.
No local video generation, and paid fal or Higgsfield runs are not fleet jobs (AGENTS.md).

## Removing an old local-generation install
`fleet.py check` flags `H3 LEFTOVER` on any host that still has `~/ComfyUI-H3`; nothing uses that folder any
more. Remove it with
`fleet.py retire-h3 HOST` (or `retire-h3 local` on this Mac). It deletes the folder plus the weight files its
model symlinks point to (~42 GB, possibly inside the Hugging Face cache), and refuses while a ComfyUI server
answers on :8188.

## Only necessary files; clean up after every job (user rule, 2026-10-07)
- Write only under `~/fleet` on a remote (bin/, jobs/ and work/ scratch). Everything else there belongs to the
  user's other projects: ask before installing, changing or deleting it. `retire-h3` is the one command that
  removes files outside `~/fleet`, and it runs on the user's word.
- After every job: pull the results to this Mac, verify them, then `fleet.py clean HOST --scratch` (removes
  finished job files and ~/fleet/work when no job is running). If a pull fails its check, leave the remote
  as is for a look; clean it after deciding.

## Upscale and finishing on the M4
- Anime upscale to 1920x1080: `realesrgan-ncnn-vulkan -n realesr-animevideov3 -s 2` then Lanczos to 1080p
  (clearly crisper line art than resizing; ~3 s/frame on a busy M6, <2 GB memory). `fleet.py upscale` does the whole
  round trip on the M4 at 1–2 frames/s end to end (24 frames 1024x576 in 19 s; 365 frames in 183 s) and leaves
  only `~/fleet/bin/realesrgan` (27 MB) on the host.
- Blender passes, code-video renders, ffmpeg encodes, audit videos, reports/QA.

## Rules
- Local compute only: everything over the tailnet; no hosted render services.
- Record time and memory for long jobs (`fleet.py usage HOST` while they run).
- `job stop` kills by pid file / process group. Never `pkill -f` (it kills unrelated shells).
- Disk surveys over SSH: `du` on ~ blocks for minutes on privacy-protected folders (Documents, Downloads,
  Desktop, Movies, Pictures). Measure only our footprint (`fleet.py clean HOST` prints what is left) or
  cap each `du` (`perl -e 'alarm 60; exec @ARGV' du -xsk DIR`).
- Long jobs run under `caffeinate -i` (done by `job start`).

## Last verified (2026-10-07)
- This Mac over its Tailscale IP: check, sh, push/pull (macOS openrsync has no `--mkpath`, so the tool makes remote
  folders first), job start/status/tail/stop, usage.
- m6b: check. m4: check and `upscale` (figures above).
