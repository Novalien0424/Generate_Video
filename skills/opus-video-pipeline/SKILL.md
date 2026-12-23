---
name: opus-video-pipeline
description: Produces videos whose visuals are rendered by code (HyperFrames, Remotion, Manim) - narrated explainers and lessons (教學影片, 知識解說), software product feature films, page loops and operator lessons built on real screen captures (產品功能影片, VORTEX feature videos), music and lyric videos including writing the song for Suno (MV, 歌詞影片), short motion films, and art-style character shorts (動畫短片). Owns the design treatment, voice (local for demos, paid only in approved finals), mix, verification and independent review. Use for any request to make an explainer, lesson, animated explanation, product or feature video, launch film, music or lyric video, or a video for a song, including a plain "make a video about X".
---

# Opus video pipeline

In Generate_Video, read [the project contract](references/project-contract.md) before engine
skills. It owns approval, brief/audio handoffs, providers and pinned versions; conflicting
installed workflow defaults do not add gates or replace this project's timing.

If `LOCAL.md` exists beside this file, or in `~/.claude/skills/opus-video-pipeline/`, read it: it holds this
machine's hosts, accounts and standing decisions.

You are the producer. The quality bar is **beautiful, elegant and eye-catching, and fun and
interesting to watch** (the user's words: "very best high quality and fun/interesting videos").
Decide the look once (design stage), build to it, and have it reviewed by fresh eyes. Interest is
written in, not added in post: a hook worth staying for, and planned beats of surprise or play
(delegation.md §2).

**Roles (user rule, [references/delegation.md](references/delegation.md)).** The main session
(Fable) writes and directs: script, facts, voice direction, treatment, the storyboard with its
animation map, review verdicts, every spend decision. `video-implementer` sub-agents (Opus) build
the frames, one per part, and leave words, timing and look as given; auditors that need the
files are Opus sub-agents and reviews that need only files go to the Claude API (`delegate`); every render runs in a background shell job, and `tester` (Sonnet) runs
the checks whose output must be read. Mechanical work goes to Sonnet or Haiku. The main session makes a few-line fix
itself and sends new scene code to a builder (when each pays: top of delegation.md). In feature
mode the hands-on work goes to Codex instead: Terra operates the research browser, Astra builds
and renders ([references/codex-dispatch.md](references/codex-dispatch.md)).

Three modes share one toolchain:

| Mode | Clock (what everything is timed to) | Typical request |
|---|---|---|
| **explainer** (default for teaching) | the narration you generate | "Explain why the sky is blue in 2 minutes" |
| **mv** | the song (supplied, or written in M0 and generated in Suno) | "Make a lyric video for this track" / "Write a song about X and make the MV" |
| **feature** | the narration, or the picture for a silent page loop | "Make a feature video for VORTEX Think Search" / "a launch film for this feature" |

Short motion films and character shorts (style-menu.md) run in mv mode when a song or track is the
clock, explainer mode when narrated, and with the toolkit's own code score when the picture leads.

`SKILL_DIR` = this folder · `P` = `videos/<slug>` (one folder per video, kebab-case) · run Python
with `.venv-mv/bin/python` · every script has `--help` · times stay float seconds until a renderer
converts them to frames.

## Stage 0 — Cost gate (every session)

Run `bash SKILL_DIR/scripts/cost_guard.sh`. On FAIL, stop and tell the user how to fix it (usually:
relaunch with `bash SKILL_DIR/scripts/safe-claude.sh`), and ask them to confirm `/status` shows their
subscription. The spend rules in AGENTS.md and [references/cost-policy.md](references/cost-policy.md)
hold for the whole session: code-rendered visuals, paid audio only in an approved final, every
provider called explicitly (never through key auto-detection). When an engine skill offers a
sign-in or a hosted provider, choose offline/local. Stay interactive (no `claude -p` loops).
If the toolchain is missing: `./setup.sh` in the repository root (`--with manim,speech,remotion` for math, word timing,
React scenes; `--check` only looks). No API key is needed for any film: `narrate.py --engine free` picks a free voice.
A step whose paid tool has no key takes its free route and says so (`skills/video-doctor/references/setup.md` in the repository). Where the
brief names a paid voice and its key is missing, stop and tell the user; never replace the narrator.

## Stage 1 — Brief (human checkpoint)

Create `$P`. HyperFrames init requires an
empty engine directory, so use `$P/hf` when inputs already exist. Select a pinned CLI, set
`HYPERFRAMES_SKIP_SKILLS=1` for init, then link its brief per the project contract.
Create `$P/input`, `$P/work`, `$P/renders`. Write the single canonical `$P/BRIEF.md` from the user's
answers.

Ask **what type of video and what style** (and the audio source if unstated) with the menu in
[references/style-menu.md](references/style-menu.md), skipping what the request already says. One
AskUserQuestion round when the type is clear (style, audio and the most important missing items
below); at most two rounds otherwise. The answer picks the route: ours (HyperFrames/Remotion/Manim) or a
pinned toolkit (Take One, cinetic, claude-animation-base, huashu-art-motion; `scripts/toolkits.sh
install <name>` if missing). Record `type`, `style`, `route` and the toolkit pin in BRIEF.md. A
toolkit replaces design and picture rendering only; this skill keeps approval, audio, compose,
verify, review and tidy. Ask only what's still missing, in the same round where possible:

- Audience and level.
- The one concept to teach (explainer), or the song: supplied, or to be written (mv).
- Length, aspect/platform, and size + fps (default 1920×1080 at 30 fps; references/design-spec.md §4).
- Language and voice.
- Look within the chosen style: references, mood, brand palette.
- Captions on/off.

## Stage 2 — Design (every film)

Follow [references/design-spec.md](references/design-spec.md): write `$P/TREATMENT.md` (palette
tokens with one signal colour and one rare accent, type roles, one motif, section idioms, motion
language, texture, a "Don't" list). Then build three ~20 s look tests of the hook moment plus a plain
baseline, review them (references/review.md, 1 round), pick one and record it in BRIEF.md. Show the
user stills as progress, not as a gate, unless they asked to choose. For an MV with an original
song, the design stage runs after M0. On a toolkit route, seed TREATMENT.md from that toolkit's
style file (style-menu.md §4, then its section of toolkit-routes.md) and build the look tests with its renderer.

## Explainer mode

**E1 Script + facts (checkpoint).** Write `$P/SCRIPT.md` in the format in references/explainer.md:
one idea, second-person, flowing sentences, no Claude-isms (runs of short punchy sentences,
stacked numbers, hype); open on a question or picture the
viewer wants resolved, and give them something to enjoy every 30–40 s (a surprising fact, a turn,
a joke that suits the audience) without hype. Write `$P/FACTS.md`: every factual
claim, number and formula with its source or derivation; flag anything uncertain. Then run the
de-AI pass (references/explainer.md): `speak-human-tw` for Traditional Chinese, `humanizer` for
English, re-checked against FACTS.md. `narrate.py --script $P/SCRIPT.md --work $P/work --dry-run`
for the length estimate. Present script + facts; wait for approval. Never narrate unapproved text.
A script that rests on a product fact sheet or a lab's figures also passes the fact-check gate in
references/explainer.md before it is recorded.

**E2 Voice.** Demo voice first: `narrate.py --script $P/SCRIPT.md --work $P/work --engine say|edge-tts|free|cmd [--voice …]`
→ `narration.wav`, `scenes.json` (each scene's `span_start`/`span_sec`), `captions.srt/json`.
Pronunciation fixes: edit the scene text (spell numbers and terms as spoken) and re-run with `--scene <id>`.

If the final should use a paid voice, settle it **before E4**: a different voice changes every span.
The user OKs the demo, then picks by blind A/B, then approves the quoted batch
([references/audio.md](references/audio.md)). Then re-run narrate with the final voice. A series
keeps its approved voice: no new demo or A/B. Check every final take by measurement
(`elevenlabs-v4` `voice_qa.py`) before any cue gets a time.

**E3 Storyboard + animation map** (main session). Write `$P/STORYBOARD.md` in the format in
delegation.md §2: per scene its purpose, reads, declared holds, sound, and a beat table whose cues
are quoted words of the narration (the cue builder turns them into frames from the voice timing;
no hand-typed seconds). Manim for formulas/graphs; HyperFrames for diagrams, typography and Chinese
text; Remotion if requested. Continue under the existing script/story approval.

**E4 Build** (delegated). Follow references/explainer.md and TREATMENT.md. Each scene lasts exactly
its `span_sec`. Brief `video-implementer` agents per delegation.md §1 and §3: the first one sets up
the scaffold, shared library and chapter 1; look at its stills, then start the remaining chapters
together. When a builder hands back, render its part at delivery quality in the background
(`$P/renders/raw.mp4`, or one file per part, at the brief's size and fps), run the freeze scan on
it (review.md §1) and read its snapshot sheets meanwhile.

**E5 Compose.** `compose.py --video $P/renders/raw.mp4 --voice $P/work/narration.wav [--music $P/input/bed.wav] --out $P/renders/final.mp4 [--subs $P/work/captions.srt --subs-mode soft]`

## MV mode

**M0 Song** (only when there is no finished song). Follow [references/songwriting.md](references/songwriting.md):
concept → lyrics → fresh-critic rounds → user approves the lyrics (this is the story approval) →
Suno v6 style prompt and `sung_lyrics.txt` → takes (the `suno` skill when the user asked for
generation, else the user on suno.com) → rank them with
`align_lyrics.py` → the user picks (song gate) → export WAV + stems once.
**M1 Audio.** `prep_audio.py --input $P/input/song.wav --stems $P/input/stems --work $P/work`
(handoff details: references/suno-handoff.md).
**M2 Timing.** HyperFrames: its analyzer owns beat timing (references/engine-hyperframes.md); do not
re-analyze for cuts. Remotion: `analyze_music.py … --out $P/work/timeline.json [--bpm-hint N]`, and
act on its NOTES.
**M3 Lyrics.** `align_lyrics.py --lyrics $P/input/lyrics.txt --work $P/work --language <xx>`; show
lines marked `<-- check`; never change the lyrics to match the transcript.
**M4 Storyboard.** One scene per musical section. Every shot names its read, its lyric type mode
(subtitle / karaoke / slam / masthead) and its place in the chorus escalation (design-spec.md §3,
lyric choreography). Approve a new MV story once.
**M5 Build & render** per the engine guide and TREATMENT.md, delegated the same way as E4
(delegation.md; the map's cues are lyric lines and beats instead of narration).
**M6 Compose.** `compose.py --video $P/renders/raw.mp4 --audio $P/work/master.wav --out $P/renders/final.mp4 [--offset <beat_bias>]`

## Feature mode

A software feature shown on the real product: a feature film, a silent page loop, an operator
lesson or an overview. Follow [references/feature-film.md](references/feature-film.md):
F0 job and format → F1 story (opening and ending written together) → F2 facts → F3 the one
approval (script, facts, capture plan) → F4 capture by Terra (`vortex-portal` skill) → F5 voice
and animation map → F6 build and render by Astra → F7 review (muted and retelling, phone size,
facts) → deliver. E2 and E5 supply voice and compose; verify, review and tidy below apply.

## Verify, review and deliver (all modes)

`verify.py --final $P/renders/final.mp4 --expect-size <WxH> --expect-fps <fps> [--timeline … | --audiomap …] [--lyrics …]`
(the audio of record is read from final.compose.json). Exit 1 = fix and re-run.

Then run the independent review ([references/review.md](references/review.md)): automated gates,
a stills-only review pack, and one fresh reviewer sub-agent (`model: "opus"`, named; it reads the stills) per round. Pass = all axes ≥ 8 with no
P0. Final ≤ 3 rounds; log each round in the project's `PROGRESS.md`. For explainers, also re-read FACTS.md
against what is on screen.

Chapters on the timeline (a long film with named parts, or on request): `chapter_timeline.py` draws
a chapter bar in the picture, embeds chapter markers and writes the YouTube timestamp list
(ffmpeg-compose.md, "Chapters a viewer can see").

Deliver: path, duration, resolution, fps, loudness, review scores, and any WARN or residual issue
with its reason. After a run with sub-agents, `scripts/usage_report.py` shows where the tokens
went (delegation-costs.md §5); act on what it flags before the next film.

**Tidy (last step of every job; user rule).** Only the final video stays;
every intermediate file, artifact and video goes.
- When: after verify passes and any export is confirmed (Drive size matches).
- How: run `tidy.py $P` (dry run), read the list, then `tidy.py $P --apply` and report what was freed.
- Keeps: `renders/final*.mp4`, records (json/md/txt/srt), contact sheets, `input/`, `story/`, `song/`,
  scripts, assets and timing data.
- Deletes: raw/preview/mix renders, frame folders, qa frames, old version folders, HyperFrames
  snapshot scratch, Manim media, `*.blend1` and old TTS takes.
- Keeps per-part renders (`renders/chapters|scenes|shots|segments/`) until the user signs off, so a
  revision re-renders only the parts it changes (user rule); `tidy.py $P --signoff --apply` then.
- Project-specific leftovers (guide packs, stems, retired shots) go in `$P/tidy.json` (`finals`,
  `delete`, `keep`, with a reason each). Remote Macs: `fleet.py clean HOST --scratch`.

## Rules that prevent the classic failures

- One clock per video: narration (explainer) or song (mv). Visuals conform to it, never the reverse.
- Delivered audio is the master/voice mix plus explicit `--sfx` effects-only stems; engine
  audio is a sync reference. See the compose reference for stem timing and offset handling.
- One caption/lyric layer on screen (engine typography **or** burned subtitles); soft subtitles are fine.
- Fix a scene, not the video: re-voice with `--scene`, re-render that scene, re-concat. A
  delivered film: delegation-after-delivery.md §7.
- Sync problems: re-render or one global `--offset`; never stretch audio.
- A 9:16 version is a second project at 1080×1920, never a crop or blur-pad of the 16:9 render.

## Resume

| You have | Continue at |
|---|---|
| a project PROGRESS.md | its state block and the next command it names |
| brief only | E1 / M0 (no song) / M1 (song supplied) |
| approved lyrics, no song file | M0 Suno step |
| approved SCRIPT.md + FACTS.md | E2 (feature mode: F4 capture) |
| filed captures + marks.json, no storyboard | F5 |
| a Codex report in `work/codex/` | accept it (codex-dispatch.md), then F7 or the next brief |
| work/scenes.json or work/master.wav, no TREATMENT.md | Stage 2 (design) |
| TREATMENT.md + look chosen | E3 / M2 |
| approved storyboard / animation map | E4 / M5 (brief the implementers) |
| renders/raw.mp4 | E5 / M6 |
| renders/final.mp4 | Verify + review |
| verified + exported final | Tidy |

## References

| File | Read when |
|---|---|
| references/delegation.md | before the storyboard and before any build: roles (who does what), order of work, the animation map, the implementer brief, accepting work (§1–§4) |
| references/feature-film.md | feature mode: formats, story, scouting, facts, capture plan, the feature-mode review checks, deliverables |
| references/product-film-direction-2026-12.md | feature mode, choosing the cut: what the audience needs from a teaser, overview, feature introduction or lesson |
| references/vortex-feature-film-craft-2026-12.md | feature mode for VORTEX (product-specific study): what leading launches do and what the evidence supports |
| references/vsaas-feature-films-2026-12.md | feature mode for VORTEX (product-specific study): worked cuts from one verified action |
| references/screen-in-picture.md | writing the map or a build brief for any shot that shows a real interface: text size, 2× stills, zooms, pointer, waits, frame rate |
| references/codex-dispatch.md | before sending work to Codex Astra (build, render) or Terra (research browser): commands, brief templates, accepting work |
| references/animation-map-example.md | when writing the first animation map of a film: one scene written out in full, keys and beat table |
| references/delegation-costs.md | before spawning more than one builder, or when budgeting a run: what a run costs (§5), several builders at once (§6) |
| references/delegation-after-delivery.md | before revising a delivered film (§7) or making a second-language version of a delivered unit (§8) |
| references/community-practice.md | a new kind of film, or a toolchain audit: the community practice these rules came from |
| references/video-craft-survey-2026-12.md | a motion study before a new look: what the eye follows in leading product films (2026-12) |
| references/style-menu.md | Stage 1: type + style menu, route to ours or a pinned toolkit |
| references/toolkit-routes.md | after a toolkit route is chosen: that toolkit's section (its rules, what the contract overrides) |
| references/cost-policy.md | Stage 0, or whenever a tool offers a paid/hosted option |
| references/design-spec.md | Stage 2: TREATMENT.md template, look tests, motion/colour/CJK type/lyric rules, render spec |
| references/review.md | look tests and final: gates, review pack, reviewer rubric, round caps |
| references/songwriting.md | M0: lyrics, Suno v6 prompting, Mandarin pronunciation, takes, song gate |
| references/audio.md | choosing demo vs final voice/music, blind A/B, final-voice templates |
| references/explainer.md | explainer mode: script format, voices, engine per content type, music bed |
| references/engine-hyperframes.md | MV mode with HyperFrames (default), beat_bias.py |
| references/engine-remotion.md | Remotion in either mode, video-timeline.ts |
| references/suno-handoff.md | MV mode inputs from Suno |
| references/ffmpeg-compose.md | compose flags, loudness targets, subtitles/fonts, chapter bar and markers, recipes |
| references/tool-selection.md | why these tools, what was tested, alternatives |
| references/portrait-vertical.md | making a 9:16 phone version of an explainer: safe zones, sticker/build tooling, check gotchas, medical-ad humour checks |
| references/project-contract.md | always in Generate_Video: approvals, handoffs, providers, pins |
