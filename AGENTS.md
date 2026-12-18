# Generate_Video

Local video production: `videos/<slug>/` holds each brief, source, timing data and render.
Use `.venv-mv/bin/python` from the repo root; set `HYPERFRAMES_PYTHON` to its absolute path
when invoking HyperFrames. Keep Python 3.12 and torch/torchaudio 2.8.* in this environment;
tools requiring newer torch (audio-separator) use separate environments.

Aim for the craft of Apple’s product films and leading motion studios. Choose a visual idea
specific to the story. Judge the motion between keyframes, the sound and the result at viewing size.

## Working agreements

- Visuals are rendered by code by default (HyperFrames, Remotion, Manim, p5, Three.js, Blender).
  Video-generation APIs (fal, Higgsfield, Seedance, Veo, Kling, Runway, HeyGen video)
  run only on the user's explicit instruction naming the service, with a quoted batch and USD cap.
  No local video generation (ComfyUI, LTX). MiniMax H3 is not used at all, local or hosted
  (user, 2026-12-07: the quality is bad).
- Audio: code/local tools for the first demo. Paid audio is allowed for the final mix after the
  user has explicitly OK'd the local demo (agent review does not count). Credits inside a
  plan the user named (e.g. Suno downloads): state the use and proceed. Metered APIs (ElevenLabs,
  Azure TTS): quote the batch and ask first; where the project's BRIEF.md records the user's
  standing OK for that provider, state the estimate, proceed and record the spend. A series keeps
  its approved voice without a new demo. A credential alone is never spending permission.
- For new videos, get script/facts or story approval once. Existing approval carries forward:
  continue through voice, build, local render, composition and visual/audio QA without extra
  storyboard or pre-render pauses. Ask again for changes to the approved story or spend.
- Default to no burned subtitle bar; deliver a separate transcript. Requested lyric typography
  is fine, with only one visible lyric layer.
- Keep narration or the original song as the timing source. Do not stretch audio to fit visuals.
- Finish with the requested deliverable and inspected QA evidence, not a still-running job.
  Long local jobs use `caffeinate -i`. Keep the project's PROGRESS.md resumable: it opens with
  the current state and the next command; once a part is delivered, cut its history down to
  decisions and measured lessons.
- Clean generated scratch only after outputs are verified and any required export is confirmed.
  Preserve source media, chosen references, prompts, records, queued inputs and model weights.
  Ask before deleting project renders or user assets. Never print `.env` or credentials.
- Record reusable, measured fixes in the relevant skill/reference; keep project state in the
  project. Check current sources when selecting a new model/tool, not before routine edits.
- Before relying on an OpenAI or marketplace skill, check its current supported release and
  update it if stale. Use the Codex release bundle for system skills. Preserve local edits
  and version pins for existing films. Use maintained guidance for new work and flag any
  update that could not be applied.
- For major route/spend/toolchain proposals, the user prefers a Fable review. If that reviewer
  is unavailable, disclose the missing review; do not claim a substitute is Fable.
- Keep harness changes versioned. Do not switch branches under running batches or stage secrets,
  generated media, weights or personal photos; preserve unrelated working-tree changes.
  Commit only when requested; if the destination is unspecified, ask branch/PR versus main once.
  Cloud course: commit only skills, harness and lessons, never the course's own files.

## Load only what the task needs

**Claude Code** follows [CLAUDE.md](CLAUDE.md): its own skills in `skills/`, model roles, launcher,
cost guard, settings and hooks. Codex-specific exemptions do not apply to it.

**Codex** prefers [.agents/skills/](.agents/skills/) over global namesakes.
Use `video-pipeline` for production or critique, `video-doctor` for toolchain repairs.
For standalone tasks, select by directory name or frontmatter. Read only the matching
`SKILL.md` sections and references. Reuse instructions already in context. Use plugins
only for needed capabilities. Preserve the chosen renderer. Use the repo `hyperframes`
router for HyperFrames or undecided work. Keep `.agents/`, `.codex/`,
`skills/codex-harness/` and `skills/vendor/` [Codex-only](skills/README.md#codex).

For video work, read [the workflow contract](skills/opus-video-pipeline/references/project-contract.md)
before engine workflows. It explicitly overrides their repeated approval gates, automatic
updates and provider defaults in this repository. The active pipeline (`opus-video-pipeline`
in Claude, `video-pipeline` in Codex) owns audio and delivery
when used; rendering engines consume its timing and never regenerate its narration.
Read the applicable nested `AGENTS.md` when working inside a video, including from repo root.

Shared executable code stays in `skills/`; the Codex entrypoints call it directly. The Claude
`SKILL.md`, billing wrappers and setup scripts are not Codex prerequisites.
Use each script's `--help` for arguments. Scope checks to changed behavior; documentation-only
work needs link/frontmatter checks, not a video render. For media changes, inspect the rendered
frames and audio as well as the automated checks.
Harness checks and synthetic render fixtures may run without another creative approval.
Review relevant changes yourself before delivery; report evidence and untested capabilities.
