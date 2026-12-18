---
name: remotion-best-practices
description: Author, revise, preview or render React video compositions in a Remotion project.
---

# Remotion

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md). Use the [official 4.0.549 index](../../../skills/vendor/remotion-4.0.549/remotion-best-practices/SKILL.md) for the relevant nested `REFERENCE.md`. Restore it with `.venv-mv/bin/python skills/codex-harness/setup.py install --engine remotion`. Preserve project pins. A new project pins `remotion` and every `@remotion/*` package to the same exact verified release.

Drive motion from `useCurrentFrame()` and deterministic inputs. Sequences get local frames. Evaluate the [music or narration clock](../../../skills/opus-video-pipeline/assets/remotion/video-timeline.ts) at the composition root. For contiguous scenes round each shared boundary once with `Math.round(seconds * fps)`. Duration is the difference of adjacent boundaries. Account for intentional transition overlap in the sequence length and inspect the joined result.

Use the local CLI. Verify requested Studio previews at their reported URL. For an authorized deliverable render the final, inspect the actual motion, then use [pipeline QA](../video-pipeline/references/review.md). The pipeline owns narration, song and mix. Preserve a single visible lyric layer. Cloud, provider and publication actions need their own authorization.
