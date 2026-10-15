---
name: mac-fleet
description: Dispatch and recover this project's renders or upscales on the user's configured Mac minis over Tailscale SSH. Use when remote compute, another Mac or splitting a render queue is requested.
---

# Mac fleet

Use `python3 skills/mac-fleet/scripts/fleet.py --help` from repo root. The stdlib helper uses
SSH/rsync; `FLEET_ENV` selects the config file and `FLEET_H3_PROJECT` selects the local video
directory (defaults to this repo's Y sin embargo MV). Do not print the shared `.env`.

Run `check` for the requested hosts before dispatch: names/IPs alone do not establish current
RAM, disk or availability. H3 needs a 32 GB host; 16 GB hosts handle depth, encodes and upscale.
Run one heavy job per host. The main Mac owns export, reports and final assembly.

For prepared H3 hosts: `h3 push` → `h3 run` → `job status`/`job tail` → `h3 pull`.
Pass the approved style/preset/control/size explicitly. A `<SHOT>_<TAG>.fleet` marker in
`restyle/h3/runs/` lets the local staged runner wait, pull and include remote results in its
batch. Existing prompt IDs and job records are recovery inputs, not reasons to resubmit.

For other work use `job start` (detached under `caffeinate -i`) or `upscale`; monitor through
the saved job name. Stop only the recorded job using `job stop`, never broad `pkill -f`.
Pull and verify results before cleanup. H3 pull validates and cleans automatically; other
finished jobs use `clean HOST --scratch` when no pending work needs those inputs.

Touch only tool-owned `~/fleet` scratch and the provisioned `~/ComfyUI-H3` renderer. Retain
weights; unrelated remote projects are out of scope. Ask before large provisioning on a
host not already authorized for this project. Copying an environment with `h3 install`
requires matching username and Python paths; otherwise provision a native environment.

For provisioning/network failures, consult the relevant section of the
[fleet operations reference](../../../skills/mac-fleet/SKILL.md), using the repo helper path
above in place of its legacy `~/.claude/skills` commands. Treat host specs and speed measurements
there as historical; the live `check` and job records determine scheduling.
