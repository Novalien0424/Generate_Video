# Dispatch, retrieval and cleanup

Run `check` for the requested hosts before dispatch and read each host's result, including
`UNREACHABLE`, disk, RAM and active jobs. Check the exact engine or executable and its
project pin on the chosen host using `sh` before pushing. For split renders, match font and asset hashes, seed and color settings. Render a shared boundary frame on both hosts and compare before committing a long sequence. Use `usage` during long jobs.
Run one heavy job per host. The main Mac owns export, reports and final assembly.

Push only required files to `~/fleet/work/`. Use a unique job name with `job start` (detached
under `caffeinate -i`) and record the host, job name and paths. Follow `job status` and
`job tail`, or use `job wait` for the recorded exit code. Use `upscale` for a complete local
round trip. Stop only the recorded job with `job stop`. Pull and verify results before
`clean HOST --scratch` and check that no pending work needs those inputs.

Local video generation (ComfyUI, LTX) was retired on 2026-10-15 and nothing uses it. When `check` reports
`H3 LEFTOVER`, `retire-h3 HOST` (or `retire-h3 local`) removes `~/ComfyUI-H3` and the weights its
model symlinks point to; it refuses while a ComfyUI server is running. Run this destructive
operation only when the user explicitly authorizes removal of that installation and its weights.

Touch only tool-owned `~/fleet` scratch (and `~/ComfyUI-H3` when retiring it); unrelated remote
projects are out of scope. Ask before large provisioning on a host not already authorized for
this project.
