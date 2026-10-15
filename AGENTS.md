# Generate_Video

Local video production: `videos/<slug>/` holds each brief, source, timing data and render.
Use `.venv-mv/bin/python` from the repo root; set `HYPERFRAMES_PYTHON` to its absolute path
when invoking HyperFrames. Keep Python 3.12 and torch/torchaudio 2.8.* in this environment;
tools requiring newer torch (audio-separator) use separate environments.

## Working agreements

- Visuals are rendered by code by default (HyperFrames, Remotion, Manim, p5, Three.js, Blender).
  Video-generation APIs (fal, Higgsfield, Seedance, hosted H3, Veo, Kling, Runway, HeyGen video)
  run only on the user's explicit instruction naming the service, with a quoted batch and USD cap.
  No local video generation (H3/ComfyUI, LTX).
- Audio: code/local tools for the first demo. Paid audio is allowed for the final mix after the
  user has explicitly OK'd the local demo (Claude's own review does not count). Credits inside a
  plan the user named (e.g. Suno downloads): state the use and proceed. Metered APIs (ElevenLabs,
  Azure TTS): quote the batch and ask first. A credential alone is never spending permission.
- For new videos, get script/facts or story approval once. Existing approval carries forward:
  continue through voice, build, local render, composition and visual/audio QA without extra
  storyboard or pre-render pauses. Ask again for changes to the approved story or spend.
- Default to no burned subtitle bar; deliver a separate transcript. Requested lyric typography
  is fine, with only one visible lyric layer.
- Keep narration or the original song as the timing source. Do not stretch audio to fit visuals.
- Finish with the requested deliverable and inspected QA evidence, not a still-running job.
  Long local jobs use `caffeinate -i`; preserve resumable state in `work/PROGRESS.md`.
- Clean generated scratch only after outputs are verified and any required export is confirmed.
  Preserve source media, chosen references, prompts, records, queued inputs and model weights.
  Ask before deleting project renders or user assets. Never print `.env` or credentials.
- Record reusable, measured fixes in the relevant skill/reference; keep project state in the
  project. Check current sources when selecting a new model/tool, not before routine edits.
- For major route/spend/toolchain proposals, the user prefers a Fable review. If that reviewer
  is unavailable, disclose the missing review; do not claim a substitute is Fable.
- Keep harness changes versioned. Do not switch branches under running batches or stage secrets,
  generated media, weights or personal photos; preserve unrelated working-tree changes.

## Load only what the task needs

Repo skills are in `.agents/skills/`: `video-pipeline` (production), `video-doctor` (repair),
`render-to-real` (paid fal jobs, explicit instruction only), `mac-fleet` (remote compute).
Local video generation (H3/ComfyUI, LTX) was retired on 2026-10-15 after failing the quality round.
Preserve the requested or existing engine: Blender, Manim, Remotion, FFmpeg and custom code
are valid routes. Use the installed `hyperframes` router when HyperFrames is selected or the
engine is undecided; reading it does not require migrating another engine.
For video work, read [the workflow contract](skills/opus-video-pipeline/references/project-contract.md)
before engine workflows. It explicitly overrides their repeated approval gates, automatic
updates and provider defaults in this repository. `video-pipeline` owns audio and delivery
when used; rendering engines consume its timing and never regenerate its narration.
Read the applicable nested `AGENTS.md` when working inside a video, including from repo root.

Shared executable code stays in `skills/`; the Codex entrypoints call it directly. The legacy
Claude `SKILL.md`, billing wrappers and setup scripts are not Codex prerequisites.
Use each script's `--help` for arguments. Scope checks to changed behavior; documentation-only
work needs link/frontmatter checks, not a video render. For media changes, inspect the rendered
frames and audio as well as the automated checks.
