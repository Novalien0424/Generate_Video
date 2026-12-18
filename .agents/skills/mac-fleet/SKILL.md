---
name: mac-fleet
description: Split, dispatch, monitor or retrieve renders and upscales across configured Mac minis. Diagnose hosts over Tailscale SSH.
---

# Mac fleet

Use `.venv-mv/bin/python skills/mac-fleet/scripts/fleet.py --help` from repo root. The stdlib helper uses
SSH/rsync; `FLEET_ENV` selects the config file. Do not print the shared `.env`.

For status, run `check` on the requested hosts. Report unreachable hosts and inspect
the recorded job with `job status` or `job tail`. Use `usage` for resource monitoring
and `job wait` for the exit code. A status request leaves jobs and files untouched.

For [dispatch, retrieval or cleanup](references/dispatch.md), use only the agreed hosts,
jobs and tool-owned scratch. The main Mac owns assembly and export. Removing a retired
H3 installation or its weights requires explicit permission. Ask before large provisioning
on a host outside the project's existing authorization.

For provisioning or network failures, consult the relevant section of the
[fleet operations reference](../../../skills/mac-fleet/SKILL.md). Check the login shell's
Homebrew path for missing tools and direct versus relayed Tailscale connectivity for slow
transfers. The live `check` and job records determine scheduling.
