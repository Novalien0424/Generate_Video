# Y sin embargo MV

3:34.76 wordless tango. Approved story: `story/STORY.md`, revision 2. Clock:
`work/master.wav`; shot timing: `story/SHOTLIST.json` (S01–S29, N01–N25, S43–S50).
Read `work/PROGRESS.md` when resuming production and update it after completed work.

## Current direction

The latest recorded choice (2026-10-07) is **local H3 Japanese anime, fixed 1024×576,
Acc 8-step, upscale to 1920×1080**. It supersedes the paid photoreal default in `CLAUDE.md`
and older H3 notes. Keep one generation resolution for the film. Rain shots N04–N08 were
exported for review; check subsequent progress/user feedback before starting a full-film batch.
Use `h3-local-restyle`; read `restyle/h3/identity.json`, staging and existing run records as needed.

## Blender work

- Edit `blender/shots/<ID>.py` or `blender/sets/<location>.py`, then regenerate; do not patch
  `.blend` files by hand. Character looks belong in `blender/lib/chars.py` SPECS.
- Keep action/camera moving across the 12-frame handles (`t0−0.5` through `t1+0.5`).
  Shared `blender/lib/` changes affect many shots: inspect affected stills and record the change.
- Only on-screen text is the postcard's “NEVER GIVE UP”; composite it after restyling.
  Record asset licences in `blender/ASSET_CREDITS.md` (CC0/CC-BY for Blender assets).
- Prevent bytecode writes into Blender.app. The executable is
  `/Applications/Blender.app/Contents/MacOS/Blender`.

From `blender/`: `Blender -b -P lib/shotkit.py -- <ID> --mode stills` (use the executable
above); `tools/render_queue.py` renders resumably; `tools/assemble.py --src shots|restyled`
assembles the selected source; `tools/transition_audit.py --src shots` produces cut reviews.
Inspect `blender/BUILD_BRIEF.md` for substantial shot/set work. Compose and verify from repo
root with `skills/opus-video-pipeline/scripts/` and this video's master audio.

## Delivery

Existing Drive destination: `AI_Stuff/AI_Video/Y_sin_embargo_MV_動畫音樂影片/`;
H3 reviews: `H3_local_restyle_tests/00_REVIEW_THIS/` beneath it. When exporting as requested,
confirm remote file size via Drive API; a local sync copy or missing xattr is not confirmation.
Report the full Drive path. Export/verify before scratch cleanup; retain prompts, approved refs,
run records and final videos. No additional paid pass is authorized by these notes.
Finish each job with the pipeline's `tidy.py` (this project's leftovers are in `tidy.json`);
Blender PNG renders were removed 2026-10-08, so audits use `restyle/h3/tools/blender_ref.py`.
