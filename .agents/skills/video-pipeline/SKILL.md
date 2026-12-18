---
name: video-pipeline
description: Direct, produce, recut or critique a video in Generate_Video, from story or script through master delivery.
---

# Video production

Start at the requested stage. A pitch or review-only request ends with the requested proposal or findings. For production, read the [contract](../../../skills/opus-video-pipeline/references/project-contract.md), applicable film instructions, `BRIEF.md` and current `PROGRESS.md` as available. Reuse the approved story, engine, sources and clock. Preserve the prior cut. New scripts and facts or stories get one user approval. Carry approved work through local delivery within the [workspace agreements](../../../AGENTS.md).

A brief from a director (the user, or Claude running `opus-video-pipeline`) may fix the script, animation map, look and captures. Build to them and return the evidence the brief names. If one cannot be built as written, say why, finish the scenes it does not affect and leave the substitution to the director.

## Direct the cut

What does a first-time viewer need to understand? For [software feature introductions, VORTEX demos and website loops](references/feature-intros.md), write the opening situation and its resolution together. Show why the task matters, how the product helps and what the person can do next. For [teasers, overviews and operator lessons](references/product-films.md), match the cut to the job. For a new look or substantial remake, use [direction in motion](references/direction.md). Test the difficult passage with sound and both joins. Judge the whole cut before polish.

Record the format, audience, sources and chosen look in the film’s brief or existing treatment. Give each important change a cue, a visible action, a readable result and a way into the next shot. [Worked map](../../../skills/opus-video-pipeline/references/animation-map-example.md) · [Screen recordings](../video-interaction-mapper/SKILL.md) · [VORTEX evidence](../vortex-portal/SKILL.md)

## Build from one clock

- **Narration.** Use the [scene format](../../../skills/opus-video-pipeline/references/explainer.md) and `FACTS.md`. Polish [Taiwan Mandarin](../speak-human-tw/SKILL.md) or [English](../humanizer/SKILL.md) before approval. `narrate.py --script "$P/SCRIPT.md" --work "$P/work" --dry-run` estimates length. Use `--engine say` for an offline demo. Edge TTS is online. [ElevenLabs](../elevenlabs-voice/SKILL.md) handles authorized finals.
- **Recorded speech.** Keep the selected takes and [measured cues](references/recorded-timing.md). Use the existing builder or `span_start` and `span_sec` from `work/scenes.json`.
- **Song.** Keep the original master, one beat map and aligned lyrics. [Song preparation and timing](references/direction.md#music-and-lyrics) · [Suno](../suno/SKILL.md)
- **Picture-led.** Use approved source timecodes, the shot list or the code score. A silent edit needs no audio master.

Use the film’s [HyperFrames](../hyperframes/SKILL.md), [Remotion](../remotion-best-practices/SKILL.md) or [other renderer](../video-code-render/SKILL.md). For an undecided engine use the HyperFrames router. For a requested [remote render](../mac-fleet/SKILL.md), check the target Mac’s pin. Recompose [portrait versions](../../../skills/opus-video-pipeline/references/portrait-vertical.md) on the same clock. For requested provider work use [OpenAI stills](../openai-image/SKILL.md), [fal](../render-to-real/SKILL.md) or [Higgsfield](../higgsfield/SKILL.md) within their respective approvals.

## Finish

[Review the encoded cut](references/review.md) against the story, motion, sound and delivery format. For revisions and production, fix and recheck affected moments and neighbors. For delivery, provide the requested master, editable source, timing, reproduction command, separate transcript and relevant QA. Record any unresolved limits. [Export and cleanup](references/delivery-cleanup.md) · [Requested course release](../publish-course/SKILL.md)
