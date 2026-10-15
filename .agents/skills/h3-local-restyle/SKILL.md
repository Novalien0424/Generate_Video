---
name: h3-local-restyle
description: Restyle Blender shots locally on Apple Silicon with the project's staged ComfyUI MiniMax H3, depth controls and identity references. Use for local anime or photoreal H3 generation; paid fal jobs use render-to-real.
---

# Local H3 restyle

The implementation is in [the MV's H3 directory](../../../videos/y-sin-embargo-mv/restyle/h3/).
Read that project's `AGENTS.md` and current progress before resuming; copy/adapt the harness for
another film instead of treating this MV's anime settings as universal defaults.

Use `comfy_staged.py`, not the single-prompt `comfy_job.py` runner. On MPS, CPU offload shares
the same RAM: encode, depth-control encode, sample and decode must run separately with `/free`
between stages. ComfyUI has its own environment under `~/ComfyUI-H3`; leave `.venv-mv` pinned.
One heavy H3/mflux job per Mac. Read each tool's `--help` before constructing a command.

1. Inspect existing runs, prompt IDs and queued jobs; resume an unfinished job instead of
   submitting it again. Use `mac-fleet` only for an authorized remote-compute task.
2. Generate camera-Z depth with `blender/tools/render_passes.py`: Raw view, 16-bit PNG,
   DOF off, background far, rain/haze hidden. Convert with `tools/depth_to_control.py`;
   normalize per clip and blur heads so CG facial geometry does not fight identity pictures.
3. Prepare approved identity pictures in the desired style. Anime requires drawn references;
   text alone does not turn photo refs into anime. Derive each look directly from its master.
4. `make_prompts.py` reads identity/staging; keep picture order fixed and at most nine images.
   Include time of day and palette. Explicitly distinguish people and hidden faces.
5. Use each shot's `17k+5` generation length within its 12-frame handles; trim by index to
   the edit. Record settings, prompt IDs, timing and memory. Split long sampling runs with
   `--split-steps`; stop/recover OOMs rather than launching overlapping jobs.
6. Inspect control adherence, faces, cuts, rain and temporal jumps. Face scores supplement
   visual review; tiny faces and anime/photo comparisons are not reliable identity gates.
7. Confirm export with `export_audit.py` before `cleanup.py --apply`; inspect its dry-run
   first. Preserve queued inputs, unexported outputs, chosen refs, prompts and run records.
   When the film is delivered, finish with the project-level `tidy.py` (video-pipeline).

Custom nodes and launcher: [shared ComfyUI files](../../../skills/h3-local-restyle/comfyui/).
For runtime setup, OOM diagnosis or measured presets, consult the relevant section of the
[historical H3 notebook](../../../skills/h3-local-restyle/SKILL.md) and dated project research
under `restyle/research/local/h3/`. Its older “finals: 20 steps” and photoreal recommendations
do not override the current project's approved preset. Validate new runtime/model choices
against current sources before a costly local batch.
