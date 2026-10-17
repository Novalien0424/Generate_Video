---
name: video-pipeline
description: Produce or resume this repository's narrated explainers and music or lyric videos (including writing an original song for Suno) using its songwriting, design, audio preparation, timing, composition, verification and review workflow. Use alongside the rendering engine skill; not for restyling or toolchain repair.
---

# Video pipeline

Run commands from the repository root. `P=videos/<slug>`; `S=skills/opus-video-pipeline/scripts`;
Python is `.venv-mv/bin/python`. These shared scripts are agent-independent.
Read the [project workflow contract](../../../skills/opus-video-pipeline/references/project-contract.md)
before engine workflows. Keep the requested/existing engine; use HyperFrames routing when
selected or undecided. Do not run the Claude cost guard, launcher or setup script.

Cost policy ([cost-policy.md](../../../skills/opus-video-pipeline/references/cost-policy.md)): visuals are
code-rendered; paid video generation (fal, Higgsfield…) only on the user's explicit instruction;
no local video generation (H3/ComfyUI, LTX); never media-use `resolve --type video`. Audio is local for demos; a paid final
voice/music only after the user OKs the demo, called explicitly (quote metered APIs).

Quality stages shared with the Claude skill: original songs per
[songwriting.md](../../../skills/opus-video-pipeline/references/songwriting.md); a per-film
`TREATMENT.md` and look tests per [design-spec.md](../../../skills/opus-video-pipeline/references/design-spec.md)
before the storyboard; capped independent review per
[review.md](../../../skills/opus-video-pipeline/references/review.md) before delivery; voice/music
tiers in [audio.md](../../../skills/opus-video-pipeline/references/audio.md).

For a new video, first ask the type and style (offer the options in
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
   (speak-human-tw for Traditional Chinese, humanizer for English).
2. After approval, use `narrate.py` with `--engine say` (offline) or `--engine edge-tts`
   (free online; zh-TW: `--voice zh-TW-HsiaoChenNeural`) for the demo. Settle any paid final voice
   (audio.md: demo OK, blind A/B, quote) before building, because it changes every span. For supplied recordings, preserve the
   audio and align it; do not replace it with TTS. `--scene S03` regenerates just one TTS scene.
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

Last step of every job (user rule, 2026-10-08: only the final video stays): after verification and
any confirmed export, run `.venv-mv/bin/python "$S/tidy.py" "$P"` (dry run), review it, then add
`--apply` and report what was freed. Put project-specific leftovers in `$P/tidy.json`
(`finals`, `delete`, `keep`, each glob with a reason). Remote Macs: `fleet.py clean HOST --scratch`.

Use [FFmpeg reference](../../../skills/opus-video-pipeline/references/ffmpeg-compose.md) for
mix/offset/subtitle flags, not as permission to add captions. For requested Remotion work, the
[timeline adapter](../../../skills/opus-video-pipeline/assets/remotion/video-timeline.ts) is reusable;
load installed Remotion guidance or current official docs before authoring. HyperFrames init
requires an empty target; use a child `hf/` when the video folder already contains inputs.
