---
name: opus-video-pipeline
description: Produce videos from code with Claude Code + Opus 5.5 at zero extra cost — educational explainers (narrated lessons, concept breakdowns, math/science animations, 教學影片, 知識解說) and music videos / lyric videos from a Suno song (MV, 歌詞影片) — rendered locally with HyperFrames, Remotion or Manim, voiced with free local/online TTS, mixed and verified with FFmpeg. Use this whenever the user wants to make any explainer, lesson, tutorial video, animated explanation, music video, lyric video or audio-reactive animation, or mentions a Suno track plus video, even if they just say "make a video about X".
---

# Opus video pipeline

In Generate_Video, read [the project contract](references/project-contract.md) before engine
skills. It owns approval, brief/audio handoffs, providers and pinned versions; conflicting
installed workflow defaults do not add gates or replace this project's timing.

You are the producer. Two modes share one toolchain:

| Mode | Clock (what everything is timed to) | Typical request |
|---|---|---|
| **explainer** (default for teaching) | the narration you generate | "Explain why the sky is blue in 2 minutes" |
| **mv** | the Suno song the user exported | "Make a lyric video for this track" |

`SKILL_DIR` = this folder · `P` = `videos/<slug>` (one folder per video, kebab-case) · run Python
with `.venv-mv/bin/python` · every script has `--help` · times stay float seconds until a renderer
converts them to frames.

## Stage 0 — Zero-cost gate (every session)

Run `bash SKILL_DIR/scripts/cost_guard.sh`. On FAIL, stop and tell the user how to fix it (usually:
quit and relaunch with `bash SKILL_DIR/scripts/safe-claude.sh`). Ask the user to confirm `/status`
shows their subscription. Then hold these lines for the whole session (details: references/zero-cost.md):
- Never call paid APIs or hosted renderers (HeyGen sign-in, `cloud render`, Lambda, fal/OpenRouter/
  Seedance/Veo/ElevenLabs/Gemini TTS) unless the user explicitly asks for that specific service.
- When a HyperFrames skill offers sign-in or a hosted provider, choose offline / local.
- Don't run this pipeline through `claude -p` loops; stay interactive.
If `.venv-mv/` or engine skills are missing: `bash SKILL_DIR/scripts/setup.sh --engine hyperframes --tts`
(+ `--manim` for math, `--lyrics` for word timing, `--engine both` for Remotion).

## Stage 1 — Brief (human checkpoint)

Read references/opus55-playbook.md once per session. Create `$P`; HyperFrames init requires an
empty engine directory, so use `$P/hf` when inputs already exist. Select a pinned CLI and set
`HYPERFRAMES_SKIP_SKILLS=1` for init, then link its brief per the project contract.
Create `$P/input`, `$P/work`, `$P/renders`. Write the single canonical `$P/BRIEF.md`
from the user's answers; ask only what's missing, in one message: audience and level, the one concept
to teach (explainer) or the song files (mv), length, aspect/platform, language and voice, look
(references, palette), captions on/off.

## Explainer mode

**E1 Script + facts (checkpoint).** Write `$P/SCRIPT.md` in the format in references/explainer.md:
one idea, second-person, flowing sentences, no Claude-isms; zh-TW scripts go through `speak-human-tw`
if that skill exists. Write `$P/FACTS.md`: every factual claim, number and formula with its source
or derivation; flag anything uncertain. `narrate.py --script $P/SCRIPT.md --work $P/work --dry-run`
for the length estimate. Present script + facts; wait for approval. Never narrate unapproved text.

**E2 Voice.** `narrate.py --script $P/SCRIPT.md --work $P/work --engine say|edge-tts|cmd [--voice …]`
→ `narration.wav`, `scenes.json` (each scene's `span_start`/`span_sec`), `captions.srt/json`.
Check one scene before voicing all if the voice is new; pause only if the user requested review. Pronunciation fixes: edit
the scene text (spell numbers/terms as spoken) and re-run with `--scene <id>`.

**E3 Storyboard.** Table per scene: span, what is on screen while each sentence is
spoken, motion, transition, engine (Manim for formulas/graphs; HyperFrames for diagrams/typography/
Chinese text; Remotion if requested). Continue under the existing script/story approval.

**E4 Build.** Follow references/explainer.md. Each scene must last exactly its `span_sec`; build and
check scenes one at a time (stills/draft renders), then render the delivery `$P/renders/raw.mp4`
at full length, 30 fps.

**E5 Compose.** `compose.py --video $P/renders/raw.mp4 --voice $P/work/narration.wav [--music $P/input/bed.wav] --out $P/renders/final.mp4 [--subs $P/work/captions.srt --subs-mode soft|burn]`

## MV mode

**M1 Audio.** `prep_audio.py --input $P/input/song.wav --stems $P/input/stems --work $P/work`
(handoff details: references/suno-handoff.md).
**M2 Timing.** HyperFrames: its analyzer owns beat timing (references/engine-hyperframes.md) — do not
re-analyze for cuts. Remotion: `analyze_music.py … --out $P/work/timeline.json [--bpm-hint N]`; act on
its NOTES.
**M3 Lyrics.** `align_lyrics.py --lyrics $P/input/lyrics.txt --work $P/work --language <xx>`; show
lines marked `<-- check`; never change lyrics to match the transcript.
**M4 Storyboard** one scene per musical section (approve a new MV story once); **M5 Build & render** per the engine
guide; **M6 Compose** `compose.py --video $P/renders/raw.mp4 --audio $P/work/master.wav --out $P/renders/final.mp4 [--offset <beat_bias>]`.

## Verify and deliver (both modes)

`verify.py --final $P/renders/final.mp4 [--timeline … | --audiomap …] [--lyrics …]` (the audio of
record is read from final.compose.json). Exit 1 = fix and re-run. Open `renders/qa/contact_sheet.jpg`
and look at it yourself; for explainers also re-read FACTS.md against what is on screen. Deliver path,
duration, resolution, loudness, and any WARN with its reason.

**Tidy (mandatory, last step of every job; user rule 2026-10-08).** Only the final video stays; every
intermediate file, artifact and video goes. After verify passes and any export is confirmed (Drive size matches),
run `tidy.py $P` (dry run), read the list, then `tidy.py $P --apply` and report what was freed. It keeps
`renders/final*.mp4`, records (json/md/txt/srt), contact sheets, input/, story/, scripts, assets and timing data;
it deletes raw/preview/mix renders, frame folders, qa frames, old version folders, HyperFrames snapshot scratch,
Manim media, `*.blend1` and old TTS takes. Project-specific leftovers (guide packs, stems, retired shots) go in
`$P/tidy.json` (`finals`, `delete`, `keep` with a reason each). Remote Macs: `fleet.py clean HOST --scratch`.

## Rules that prevent the classic failures

- One clock per video: narration (explainer) or song (mv). Visuals conform to it, never the reverse.
- Delivered audio is the master/voice mix plus explicit `--sfx` effects-only stems; engine
  audio is a sync reference. See the compose reference for stem timing and offset handling.
- One caption/lyric layer on screen (engine typography **or** burned subtitles); soft subtitles are fine.
- Fix a scene, not the video: re-voice with `--scene`, re-render that scene, re-concat.
- Sync problems: re-render or one global `--offset`; never stretch audio.

## Resume

| You have | Continue at |
|---|---|
| brief only | E1 / M1 |
| approved SCRIPT.md + FACTS.md | E2 |
| work/scenes.json or work/master.wav | E3 / M2 |
| approved storyboard | E4 / M5 |
| renders/raw.mp4 | E5 / M6 |
| renders/final.mp4 | Verify |
| verified + exported final | Tidy |

## References

| File | Read when |
|---|---|
| references/opus55-playbook.md | start of every session — current Opus 5.5 video practice |
| references/zero-cost.md | Stage 0, or whenever a tool offers a paid/hosted option |
| references/explainer.md | explainer mode: script format, voices, engine per content type, music bed |
| references/engine-hyperframes.md | MV mode with HyperFrames (default), beat_bias.py |
| references/engine-remotion.md | Remotion in either mode, video-timeline.ts |
| references/suno-handoff.md | MV mode inputs from Suno |
| references/ffmpeg-compose.md | compose flags, loudness targets, subtitles/fonts, recipes |
| references/tool-selection.md | why these tools, what was tested, alternatives |
| references/portrait-vertical.md | making a 9:16 phone version of an explainer: safe zones, sticker/build tooling, check gotchas, medical-ad humour checks |
