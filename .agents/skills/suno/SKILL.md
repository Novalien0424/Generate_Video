---
name: suno
description: Connect Suno, retrieve takes, stems, lyrics and timing, or plan and run authorized generations, covers and edits.
---

# Suno

Follow the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md) for paid audio. For account and take operations, use the [shared Suno operation table](../../../skills/suno/SKILL.md). For new or revised songs, use the [generation guide](../../../skills/suno/references/generate.md). For delivery into a video project, use the [Suno handoff](../../../skills/opus-video-pipeline/references/suno-handoff.md).

Discover live tools and use their returned schemas. [Connect Suno in Codex](references/connection.md) only for requested account setup.

## Work on the chosen take

- Match the take ID before downloading. Distinguish takes with the same title by ID,
  duration and date. Use WAV when available, decode it and verify duration. Keep the
  take ID, model, prompt, plan and permission record in the project.
- State the in-plan credits before use and record consumption with the take IDs.
  Existing downloads explicitly requested under the user's plan can proceed after
  stating the credit use. New paid audio follows the project's local-demo and final-mix
  approvals. Read account usage before and after, including for stems and MIDI. A sign-in
  or available credits alone gives no approval to generate, extend, publish or use Max Mode.
  After an interrupted create or edit, check the library, task history and credit usage
  before sending another request. Keep signed download URLs out of project notes.
- Save the lyrics verbatim, including section and backing lines. Store Suno alignment
  and analysis alongside the input as evidence. Use the original take as the clock and
  use the pipeline's local lyric and beat analysis for final cues. Compare the first attack and a late phrase on the export, stems and master. A region export or alternate take can invalidate every cue.
  For commercial reuse, confirm current rights for the plan on which the take was made.
