# Y sin embargo: animated music video (Blender 5.2 + MPFB, EEVEE)

3:34.76 wordless tango MV. Story by Fable (`story/STORY.md`, approved, revision 2); Opus builds and renders it in
Blender. A photoreal/anime restyle pass runs only on paid fal or Higgsfield through the `render-to-real` skill
(`restyle/`), only on the user's explicit instruction and approval of a quoted batch with a USD cap (local H3
was retired 2026-10-15); the per-shot AI package is on Drive
(`ai_shots/`; locally only its prompts remain).
Start sessions from this folder, or open this file first: a CLAUDE.md in a subfolder only loads when a file
here is read.

## Start of every session
- Read `work/PROGRESS.md` (shot checklist and what's next) before changing anything. Update it after each shot.
- The song is the clock. All times are SONG SECONDS. Audio of record: `work/master.wav`. Structure:
  `work/song_map.md`. Shots: `story/SHOTLIST.json` (IDs S01–S29, N01–N25, S43–S50, in time order; S30–S42 retired).

## Commands (run from `blender/`; Blender = `/Applications/Blender.app/Contents/MacOS/Blender`)
- Shot stills / preview: `Blender -b -P lib/shotkit.py -- <ID> --mode stills [--times 120.5,121.0]` · `--mode preview`
- Final renders (resumable, skips existing frames, logs `renders/render_queue_*.log`):
  `caffeinate -i ~/Projects/Generate_Video/.venv-mv/bin/python tools/render_queue.py --jobs 2 [--only N01,N02]`
- Edit: `tools/assemble.py --src shots` → `renders/raw.mp4`; transitions come from each shot's `transition_in`
  (cut, flash, zoom, whip_blur, dissolve N, match_cut) plus overrides in `assemble.EDIT`.
- Mux + check: `compose.py --video renders/raw.mp4 --audio work/master.wav --out renders/final.mp4`, then
  `verify.py --final renders/final.mp4 --master work/master.wav --qa-dir renders/qa` (scripts in
  `~/.claude/skills/opus-video-pipeline/scripts/`, Python `~/Projects/Generate_Video/.venv-mv/bin/python`).
- Cut-by-cut review: `tools/transition_audit.py --src shots` → `renders/review/transitions_*.jpg`.
- AI hand-off: `tools/export_clips.py` → `deliverables/ai_shots/`; `deliverables/tools/reassemble_ai.py` rebuilds.
- Cleanup (2026-10-08): only `renders/final.mp4` and records stay. The PNG renders in `renders/shots/` were removed
  (frame ranges in `renders/meta/blender_frames.json`); H3 audits read the Drive `ai_shots/<ID>/<ID>_handles.mp4`
  through `restyle/h3/tools/blender_ref.py`. Re-render with `render_queue.py --only <IDs>` when a shot changes or
  `assemble.py` needs Blender frames. End every job with the pipeline's `tidy.py` (leftovers listed in `tidy.json`).

## Build rules
- Edit `blender/shots/<ID>.py` and `blender/sets/<location>.py`, then regenerate. Never hand-patch a `.blend`.
- `blender/lib/` is shared by every shot: change it only deliberately, rerun stills of affected shots, and note
  the change in `work/PROGRESS.md`. Subagents never edit `lib/`, `chars/` or `textures/` (see `blender/BUILD_BRIEF.md`).
- Characters are built by `lib/chars.py` (`Blender -b -P lib/chars.py -- <id>`): hy17 (uniform), hy17club (green
  club dress), hy20, hy23, hy26 (red dress), hai, mother, father. Fix looks in SPECS, not in shots.
- Keep 12-frame handles alive: action and camera keep moving through `S.t0-0.5 .. S.t1+0.5`.
- On-screen text: none, except the postcard slip "NEVER GIVE UP" (`textures/make_postcard_back.py`). No burned captions.
- Restyle hygiene: motion blur off; faces at least 1/8 of frame height when acting; pans ≤ ~18°/s at 35 mm; no fine
  fabric patterns; long static holds get a slight push-in (verify flags freezes over 3 s).
- Log every new asset with its licence in `blender/ASSET_CREDITS.md` (CC0/CC-BY only, attribution for CC-BY).

## Known gotchas (each cost hours once)
- Mocap: `lib/retarget.py` aligns rest facing; quaternion sign flips are fixed by shotkit after every build. After
  `A.mocap`, the facing lives in the pelvis rotation, not the object rotation.
- MPFB eyes: the cornea island renders black in EEVEE (fixed in `chars.fix_eyes`). Tight white garments read as
  skin unless they carry fold normals and a weave (fixed in `chars.fabric_material`).
- zsh doesn't word-split `$var`: use `${=var}`. `rm -rf` on globs is blocked; move stale renders to `renders/stale_*`.
- Home is `/Users/novalien0424` (0424). Prefer `~` in paths.
- The gstack browser is shared between parallel agents: load and read a page in one step.

## Working style (Opus 5.5)
- Default effort is medium; raise it for story or shot-list design and hard debugging. Don't write "think carefully".
- Long runs: background job under `caffeinate -i`, wait for its completion signal, then check the evidence (stills,
  logs, `verify.py`). A turn that ends with a job still running is not done. If checklist items are open and
  nothing blocks you, continue with the next one instead of ending on a summary.
- Delegate one location (set plus its shots) per subagent with `blender/BUILD_BRIEF.md`; subagents don't see auto
  memory, so rules they need belong here or in the brief. Do small edits and reviews yourself.
- Ask before changing the approved story, using any paid service, or deleting renders and assets. Otherwise
  decide, act and report.

## Photoreal restyle (fal, `restyle/`)
- Load the `render-to-real` skill and run `scripts/status.py --project restyle/restyle.json` first.
- Inputs: `restyle/restyle.json`, `bible.json` (style block, looks, locations, flags), `beats.json` (per-shot
  prompt content). Research and verified prices: `restyle/research/*_2026-10-04.md`.
- Routes, only when the user names one: H3 Max 3d-to-video; Seedance 2.5 edit for singing close-ups (stylized refs only; fal refuses
  photoreal faces); LTX render-to-real as the timing-safe baseline. N10's "NEVER GIVE UP" is composited, never
  generated. Restyled frames land in `renders/restyled/`; `blender/tools/assemble.py --src restyled` rebuilds.
- Key: `~/Projects/Generate_Video/.env` (`FAL_KEY=`, owner-only, git-ignored; the user edits it, never read it into chat) or the
  Keychain service `fal-api-key`. API scope is enough. Never resubmit a job; recover it.

## Delivery
Drive (local sync): `~/Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video/Y_sin_embargo_MV_動畫音樂影片/`
(folder id 1NfMkkyW9pezKo_MKTDD8RCEHZM7xqWVP). An upload is confirmed when the Drive file size matches the local one,
checked through the Drive API (search by title). The local `com.google.drivefs.item-id` xattr is often missing on
uploaded files, so don't use it as the test.
