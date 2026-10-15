# Local H3 route — retired 2026-10-15

The user retired local video generation (MiniMax H3 in ComfyUI on MPS) after it did not pass the quality
round. The runners (`comfy_job.py`, `comfy_staged.py`, batches, ComfyUI nodes, cleanup/night reports) and
the `h3-local-restyle` skill were removed; git history keeps them (before commit "Retire local video generation").

Kept here as inputs for a paid fal/Higgsfield pass (only on the user's explicit instruction):
`prompts*/`, `refsets*/`, `refs*/`, `master*/`, `identity.json`, `staging.json`, run records in `runs/`,
reports in `reports/`, and the generic QA tools in `tools/` (`blender_ref.py`, `face_compare.py`, `faceid.py`,
`ab_video.py`, `segment_from_clips.py`) plus `make_prompts.py`, `make_refs.py`, `export_audit.py`.

Remaining installs on the M6 Macs: `python3 skills/mac-fleet/scripts/fleet.py retire-h3 local` (main M6) and
`retire-h3 m6b`.
