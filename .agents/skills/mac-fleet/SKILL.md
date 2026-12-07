---
name: mac-fleet
description: Dispatch, monitor and retrieve renders or upscales on the configured Mac minis. Use for requested remote compute or render queue splitting.
---

# Mac fleet

Use `python3 skills/mac-fleet/scripts/fleet.py --help` from repo root. The stdlib helper uses
SSH/rsync; `FLEET_ENV` selects the config file. Do not print the shared `.env`.

Run `check` for the requested hosts before dispatch: names/IPs alone do not establish current
RAM, disk or availability. Run one heavy job per host. The main Mac owns export, reports and
final assembly.

Use `job start` (detached under `caffeinate -i`) or `upscale`, and monitor through the saved job
name. Stop only the recorded job using `job stop`, never broad `pkill -f`. Pull and verify results
before cleanup, then run `clean HOST --scratch` when no pending work needs those inputs.

Local video generation (ComfyUI, LTX) was retired on 2026-10-15 and nothing uses it. When `check` reports
`H3 LEFTOVER`, `retire-h3 HOST` (or `retire-h3 local`) removes `~/ComfyUI-H3` and the weights its
model symlinks point to; it refuses while a ComfyUI server is running. Run this destructive
operation only when the user explicitly authorizes removal of that installation and its weights.

Touch only tool-owned `~/fleet` scratch (and `~/ComfyUI-H3` when retiring it); unrelated remote
projects are out of scope. Ask before large provisioning on a host not already authorized for
this project.

For provisioning or network failures, consult the relevant section of the
[fleet operations reference](../../../skills/mac-fleet/SKILL.md), using the repo helper path
above in place of its legacy `~/.claude/skills` commands. Treat host specs and speed measurements
there as historical; the live `check` and job records determine scheduling.
