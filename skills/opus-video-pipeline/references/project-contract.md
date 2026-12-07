# Project workflow contract

Applies in Generate_Video to Claude and Codex. These project decisions override conflicting
defaults in installed engine skills; keep engine API, determinism and quality requirements.

## Ownership and approvals

- Keep the user's engine or the existing project engine. For a new undecided engine, choose
  by content: Manim for mathematical scenes, Blender for 3D, HyperFrames/Remotion for motion
  graphics, FFmpeg for footage assembly. Loading the HyperFrames router is not a migration.
- Approve a new script/facts or story once; record what was approved in the canonical brief.
  Existing approval authorizes local build, preview, render, mix and QA. Replace subsequent
  storyboard/voice/pre-render gates with progress updates, including HyperFrames' final
  “render now?” gate. Pause for changed story/spend or a user-requested review checkpoint.
- In HyperFrames, use `flow: automation`, `storyboard: no` for this default. Persist
  `mode: autonomous` in STORYBOARD frontmatter when present; preserve a later explicit user
  request for collaborative review. Technical validation gates still apply.

## One brief and one audio owner

New projects use `videos/<slug>/BRIEF.md`. Record engine, intent, inputs, approval, dimensions,
fps, audio/timing paths and allowed providers there. HyperFrames also needs its documented
`workflow`, `flow`, `storyboard` fields. If `hf/` is the engine root, its `BRIEF.md` is a relative
symlink to the canonical brief. Do not maintain two editable copies.

On resume, use the existing brief. Consolidate duplicate brief files only after reconciling
their decisions; leave a relative link at the legacy location. Unresolved substantive
differences require clarification, not choosing whichever file was read last.

When `video-pipeline` / `opus-video-pipeline` is used, it owns:

| Artifact | Authority / engine handoff |
|---|---|
| `SCRIPT.md`, `FACTS.md` | Approved NARRATION/VISUAL source; never overwrite with another script schema |
| `work/narration.wav`, `work/scenes.json` | Narrated clock; use exact `span_start` / `span_sec` in compositions |
| Supplied recordings | Preserve takes; existing alignment/cue builder owns their measured timing |
| `work/master.wav` | Song clock; no audio time stretching |
| `audiomap.json` or `work/timeline.json` | One beat grid: HyperFrames analyzer or Remotion analyzer, respectively |
| Existing Blender shot list | Resumed MV shot timing; don't replace with a fresh automatic storyboard |
| `work/lyrics.json` | Supplied lyrics aligned to vocals; engine typography consumes these times |

Use engine workflows for visual design and rendering. Skip their TTS/`audio.mjs`,
`sync-durations`, automatic BGM/SFX fetching, and script regeneration stages. Build the
HyperFrames composition directly using core/domain skills and the project's cue builder;
do not feed `scenes.json` to helpers expecting `audio_meta.json`. If using an engine helper,
first inspect its actual schema and derive a disposable adapter from the authoritative
timing; never fabricate a second timing source. Existing native-engine projects may keep
their established audio owner—record that choice, reuse its master, and skip `narrate.py`.

Export desired SFX as separate effects-only stems starting at master t=0, including leading
silence. `compose.py --sfx` is repeatable; it mixes stems before normalization, pads/trims
without looping, and applies the same global offset as the master. Engine audio remains
only a sync reference. Never mix the full engine track over the same voice/song again.
For effects-only engine audio, use `--offset 0` or a measured offset; unrelated SFX cannot
establish master sync. Verify the final mix and listen for the intended effects.

## Providers and versions

- Spend rules: the root AGENTS.md and [cost-policy.md](cost-policy.md) (code-rendered visuals;
  paid audio only in an approved final). Call the chosen provider explicitly, never through a
  skill's key auto-detection.
- Explicitly choose the provider before a media resolver call; disable paid/hosted fallbacks.
  `--local-only` means no network, including free services. Free online Edge TTS is a separate
  allowed option, not an offline provider. If a resolver cannot constrain its fallback chain,
  use the selected provider directly.
- No local video generation (any local video model): retired 2026-10-15. Never generate footage through
  media-use `resolve --type video` or `hyperframes videogen` (their ladders reach HeyGen video and
  local LTX). Paid generation (fal, Higgsfield) only when the user names the service.
- Credentials, a free allowance, a provider name or upstream “user requested it” shortcuts do
  not authorize charges.
- HyperFrames' `reverse-any-video` and `style-sampling` skills (installed with the core set since
  0.9.27) need a paid HyperFrames plan: use them only when the user asks for that route.
- Source files on Google Drive: read them with `scripts/drive_run.py` (it makes Drive's on-demand
  files readable from an SSH session) and copy them into `videos/<slug>/input/`; build from the
  copies and record their hashes in the brief. Deliveries go back the same way; confirm each
  copy's size or sha256 against the local final. In the delivery folder the films sit on top
  and captions and transcripts in a subfolder. A revision gets a new name or a version suffix
  unless the user has said to replace the old file in that folder; then remove the old one by
  name and keep the old final locally until the new one is accepted.
- Toolchain currency: a new project pins the latest release of its engine at project start
  (HyperFrames, Remotion, Manim) and records it in BRIEF.md; refresh tool-selection.md and
  community-practice.md when the audit is older than a month. Never upgrade mid-production.
- Use the project's pinned CLI (package scripts or `hyperframes@<pin>`), including checks.
  Skip upstream automatic upgrades and `skills update` during production. An installed
  skill may describe newer APIs: confirm commands against the pinned CLI's `--help` and
  validate the composition. Upgrade only as a deliberate toolchain task with render QA.
- When scaffolding HyperFrames, set `HYPERFRAMES_SKIP_SKILLS=1` to prevent global skill
  refresh; `--skip-skills` alone is not reliable. Init an empty engine directory, then link
  its brief. Record the chosen version. Missing capabilities need a targeted installation
  or compatible route, not a silent global refresh.
- `init` writes a generic 115-line `CLAUDE.md` and `AGENTS.md` into every project. Replace both
  with a few lines pointing at the film's own conventions: they load on every visit and describe
  npm scripts and skill updates this repository does not use.

Deliver the final video, editable sources, timing/shot data and a reproducible render command.
Check dimensions/fps/duration, full decode, representative frames, transitions and final audio.
Document unresolved warnings and any QA that could not actually be performed.
