---
name: video-pipeline
description: Create or resume explainers, music/lyric videos, motion films and songs for video. Owns story, audio, timing, design and delivery; pair with the chosen engine.
---

# Video pipeline

Run commands from the repository root. `P=videos/<slug>`; `S=skills/opus-video-pipeline/scripts`;
Python is `.venv-mv/bin/python`. These shared scripts are agent-independent.
Read the [project workflow contract](../../../skills/opus-video-pipeline/references/project-contract.md)
before engine workflows. Keep the requested/existing engine; use HyperFrames routing when
selected or undecided. Do not run the Claude cost guard, launcher or setup script.

Cost policy ([cost-policy.md](../../../skills/opus-video-pipeline/references/cost-policy.md)): visuals are
code-rendered; paid video generation (fal, Higgsfield…) only on the user's explicit instruction;
no local video generation (ComfyUI, LTX) and no MiniMax H3 on any route; never media-use `resolve --type video`. Audio is local for demos; a paid final
voice/music only after the user OKs the demo, called explicitly (quote metered APIs).

Quality stages shared with the Claude skill: original songs per
[songwriting.md](../../../skills/opus-video-pipeline/references/songwriting.md); a per-film
`TREATMENT.md` and look tests per [design-spec.md](../../../skills/opus-video-pipeline/references/design-spec.md)
before the storyboard; capped independent review per
[review.md](../../../skills/opus-video-pipeline/references/review.md) before delivery; voice/music
tiers in [audio.md](../../../skills/opus-video-pipeline/references/audio.md).

For a new video, ask only for missing type, style and audio choices (offer relevant options in
[style-menu.md](../../../skills/opus-video-pipeline/references/style-menu.md) as a numbered list) and
route to our engines or a pinned toolkit (`skills/opus-video-pipeline/scripts/toolkits.sh`); a toolkit
replaces design and picture rendering only, with the overrides listed there.

Read existing brief, approvals and timing data to resume the unfinished stage. Capture missing
creative requirements in the single canonical `BRIEF.md`; reuse a legacy `input/brief.md`
on resume as described in the contract. Use reasonable defaults for reversible choices.
For a new narrative, present script plus sourced facts (or MV plot) for approval once, then
build through delivery. Preserve an already approved voice, story and advertising tone.

## Narrated video

1. Write `SCRIPT.md` using the format below and `FACTS.md` with sources/derivations for claims.
   Estimate duration with `narrate.py --script "$P/SCRIPT.md" --work "$P/work" --dry-run`.
   Before approval, run the de-AI pass in `skills/opus-video-pipeline/references/explainer.md`
   using `.agents/skills/speak-human-tw/` or `.agents/skills/humanizer/`. Their authorized
   rewrite mode replaces the Claude-only pick-list gate: polish before the single story review.
2. After approval, use `narrate.py` with `--engine say` (offline) or `--engine edge-tts`
   (free online; zh-TW: `--voice zh-TW-HsiaoChenNeural`) for the demo. Settle any paid final voice
   (audio.md: demo OK, blind A/B, quote) before building, because it changes every span. For
   ElevenLabs emotion-directed narration, use [elevenlabs-voice](../elevenlabs-voice/SKILL.md)
   for current model controls, clean-text/tag separation and capped batch execution.
   For supplied recordings, preserve the
   audio and align it; do not replace it with TTS. `--scene S03` regenerates just one TTS scene.
   For precise Edge subtitles, collect `WordBoundary` events (100 ns units) with the audio;
   align them to the original text and add each scene's measured audio offset. Assert full
   normalized text coverage. Do not substitute ASR text: it can hallucinate extra words in
   trailing silence, especially after Chinese narration.
   For an internal reading pause, preserve the original take and insert silence at an actual
   inter-word boundary. Shift every affected WordBoundary by the exact inserted sample count,
   then rebuild captions and visual cues. Verify the master with the inserted silence removed
   is byte-identical to the original speech PCM. This method preserved all 41 takes in the
   2026-10-22 course revision and aligned its corrected comparison cue within one 30 fps frame.
   When the user explicitly fixes page dwell time, shorten the spoken scope instead of speeding
   up the voice. A whole-sentence introduction may be excerpted from an existing take at its
   measured pause, with source sample ranges/hashes retained and fresh ASR checks on the cut.
   The course's later 2-second revision preserved 89 pages at exactly 60 frames each, reused
   seven intro excerpts with quiet cut boundaries (last 30 ms below −55 dBFS), and left the
   41 lesson takes unchanged. Caption coverage must follow only the selected speech.
3. Build from `work/scenes.json`: `span_start` and `span_sec` are authoritative. Use the
   existing project's cue builder when present. Render `renders/raw.mp4` at the brief's fps/size.
4. Compose with `--voice "$P/work/narration.wav"`, optional `--music`/`--music-db`, and
   `--sfx "$P/work/sfx.wav"` for effects-only stems aligned to narration t=0.

```markdown
# Title
## S01 | Scene title
NARRATION:
Only the spoken text.
VISUAL:
What appears while it is spoken.
```

## Music video

0. No finished song: write it first (songwriting.md) and get the lyrics approved; the user
   generates takes in Suno and picks one.
1. `prep_audio.py --input "$P/input/song.wav" --work "$P/work"` (MP3 accepted;
   add `--stems` only when supplied; stem separation is optional).
2. HyperFrames' analyzer owns cut timing in `audiomap.json`. For Remotion use
   `analyze_music.py --master "$P/work/master.wav" --out "$P/work/timeline.json"`.
   Do not create competing beat grids. Keep Blender's existing shot list for a resumed MV.
3. For requested lyrics, `align_lyrics.py --lyrics "$P/input/lyrics.txt" --work "$P/work"`;
   inspect uncertain alignment without rewriting the supplied lyrics. Skip for wordless music.
4. Render visuals, then compose with `--audio "$P/work/master.wav"`; add `--sfx` for
   effects-only stems aligned to song t=0. Do not pass a renderer's full mix as SFX.

## Delivery

```bash
.venv-mv/bin/python "$S/compose.py" --video "$P/renders/raw.mp4" --voice "$P/work/narration.wav" --out "$P/renders/final.mp4"
.venv-mv/bin/python "$S/verify.py" --final "$P/renders/final.mp4" --expect-size 1920x1080 --expect-fps 30
```

For MVs replace `--voice` with `--audio` above. Verification reads the audio of record from
`final.compose.json`; add the relevant `--audiomap`, `--timeline` or `--lyrics` when available.
Fix failures; decode the entire final clip with FFmpeg, inspect `renders/qa/contact_sheet.jpg`,
transitions and text, and review the final audio including intended effects. When
removing caption bars, check for newly exposed frozen holds. Run the review rounds in review.md
(pass: all axes ≥ 8, no P0; final ≤ 3 rounds). Deliver final path, transcript, review scores,
duration, dimensions and unresolved warnings. Export only to the requested destination.

Close every delivery with the [export and cleanup routine](references/delivery-cleanup.md):
verify the requested destination, save its receipt, dry-run a project-specific `tidy.json`,
apply only authorized deletions, then verify retained outputs and report reclaimed bytes.
If cleanup needs approval, present the exact scope rather than silently skip this stage.
Never delete the only final, sources, narration/timing, chosen references, QA records or weights.

Use [FFmpeg reference](../../../skills/opus-video-pipeline/references/ffmpeg-compose.md) for
mix/offset/subtitle flags, not as permission to add captions. For requested Remotion work, the
[timeline adapter](../../../skills/opus-video-pipeline/assets/remotion/video-timeline.ts) is reusable;
load installed Remotion guidance or current official docs before authoring. HyperFrames init
requires an empty target; use a child `hf/` when the video folder already contains inputs.
