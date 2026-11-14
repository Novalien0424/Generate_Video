---
name: remotion-best-practices
description: Build, edit or render React video compositions with Remotion. Use for requested Remotion work and existing Remotion projects.
---

# Remotion for this repository

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md),
then the [official skill](../../../skills/vendor/remotion/remotion-best-practices/SKILL.md).
Its embedded references cover creation, markup, Studio, rendering, captions, maps, multimedia
and upgrades. Load only the task's references. Missing bundle: run
`.venv-mv/bin/python skills/codex-harness/setup.py install --engine remotion`.

Preserve existing pins. For a new project, verify the current official release and pin every
`remotion`/`@remotion/*` package to the same version. Use local CLI rendering; hosted rendering
and provider integrations need task-specific authorization.

`video-pipeline` owns script approval, audio, timing and final verification. Reuse its
[timeline adapter](../../../skills/opus-video-pipeline/assets/remotion/video-timeline.ts)
and [engine reference](../../../skills/opus-video-pipeline/references/engine-remotion.md).
Frame-round timing only at the renderer boundary; animate from `useCurrentFrame()` with
deterministic inputs. Preserve the master audio duration. Requested captions use one layer.
For an authorized video deliverable, override the upstream preview-only default: render the
final without a second export request. Inspect representative frames and the final clip
before pipeline composition/QA.
