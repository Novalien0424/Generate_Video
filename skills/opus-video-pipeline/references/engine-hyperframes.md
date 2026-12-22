# Engine: HyperFrames (default)

Contents: the MV workflow (division of labour, layout, steps, test notes), then
`## Narrated long-form explainer`, the only section a narrated film's builder needs.

HyperFrames' own `music-to-video` skill does the creative middle of the pipeline: beat analysis,
storyboard, one frame-worker sub-agent per scene, assembly, render. This skill wraps it: it
prepares the Suno audio and lyrics before, and replaces the audio, verifies and packages after.

> `music-to-video` and the other workflow skills are retired upstream (0.8.185, #5651). They stay
> installed here (the core skills are at the 0.9.41 tag) and Codex can restore the archived pack
> with `.venv-mv/bin/python skills/codex-harness/setup.py install --legacy --engine hyperframes`. Run every `init` / `skills` command with
> `HYPERFRAMES_SKIP_SKILLS=1`: 0.8.185's `skills update` prunes retired skills that
> `~/.agents/.skill-lock.json` attributes to heygen-com/hyperframes (0.9.41's never removes one).

> For the current Codex route see the [pinned engine](../../../.agents/skills/hyperframes/SKILL.md).
> The 2026-11-13 workflow below used 0.9.41 (`doctor` and a draft render
> pass). `render --start <s> --end <s>` re-renders one span as its own MP4, and renders are
> seeded. The fast-capture bug #5415 is untested on 0.9.x, so the delivery command below keeps
> fast capture off.

> Course films: the course kit pins the engine version in its own scripts (`skills/course-kit/scripts/`,
> the `hyperframes@…` they call). Read the version there rather than from this page; the 0.9.41
> notes here describe the version that was current when they were written.

Requirements: Node ≥22, FFmpeg, Python 3.12 with librosa (setup.sh). `npx hyperframes@<pin> doctor`
must pass; Chrome Headless Shell is fetched on first local render. Since 0.8.178, check, snapshot and
render use the Chrome the pin bundles, so hosts on the same pin render with the same browser.

## Division of labour — do not blur it

| Concern | Owner | File |
|---|---|---|
| Beat grid, phases, key moments used for cutting | HyperFrames analyzer **only** | `audiomap.json` |
| Lyric line/word times | this skill (`align_lyrics.py`) | `assets/lyrics.json` |
| Storyboard, templates, frame code | `music-to-video` skill (Steps 2–5) | `STORYBOARD.md`, `compositions/frames/*.html` |
| Delivered audio, loudness, subtitles, QA | this skill (`compose.py`, `verify.py`) | `renders/final*.mp4`, `renders/qa/` |

Do **not** run `analyze_music.py` to drive HyperFrames cuts: music-to-video states its analyzer is
the single source of beat timing, and its validators check anchors against `audiomap.json`.
`analyze_music.py` may be run only as an independent ruler for `beat_bias.py` (below).

## Project layout (HyperFrames owns the folder)

Follow the project contract: pinned CLI, `HYPERFRAMES_SKIP_SKILLS=1`, an empty engine directory,
canonical `BRIEF.md` symlinked into it. `<pin>` = the latest release at project start (record it in BRIEF.md;
never upgrade mid-production):

```bash
P=videos/<slug>; mkdir -p $P/input/stems $P/work $P/renders
HYPERFRAMES_SKIP_SKILLS=1 npx hyperframes@<pin> init "$P/hf" --non-interactive --example=blank --skill=music-to-video
ln -s ../BRIEF.md "$P/hf/BRIEF.md"; mkdir -p $P/hf/assets
# song.wav, stems/, lyrics.txt go in $P/input/; the brief is $P/BRIEF.md
```
Paths below written `$P/assets`, `$P/audiomap.json` mean the engine root (`$P/hf/…`).

## Steps

1. **Prep** — `prep_audio.py --input $P/input/song.wav --stems $P/input/stems --work $P/work`
2. **Hand the song to HyperFrames** — it expects `assets/bgm.mp3`:
   `ffmpeg -i $P/work/master.wav -c:a libmp3lame -q:a 0 $P/assets/bgm.mp3`
   (Measured: the mp3 handoff does not shift HyperFrames' analysis — identical to WAV.)
3. **Lyrics** (lyric videos) — `align_lyrics.py --lyrics $P/input/lyrics.txt --work $P/work --language <xx>`
   then `cp $P/work/lyrics.json $P/assets/lyrics.json`. Review low-confidence lines with the user.
4. **Run `/music-to-video` Steps 1–5** in `$P`. Tell it:
   - The music is user-supplied (skip BGM generation and HeyGen sign-in; choose offline if asked).
   - For lyric frames, take line text and times from `assets/lyrics.json` — never from a
     transcript — converting to frame-local seconds (`local_t = t − span_sec[0]`).
   - For a full-length song (3–5 min), lay out roughly one frame per musical section from
     `energy_phases` / `phrases`; its "~1–6 frames" guidance is tuned for short promos.
   - Canvas and fps from `BRIEF.md` (1920×1080, 1080×1920, or 1080×1080; 30 fps unless the brief says 60).
   - Design: TREATMENT.md is the design spec; lyric choreography per design-spec.md §3.
   - `flow: automation`, `storyboard: no` (contract): skip its plan-approval gate; build under the existing story approval.
5. **Render** — draft while iterating, delivery for the final:
   `( cd $P/hf && npx hyperframes@<pin> check . --snapshots --at-transitions --frame-check --caption-zone --strict )`
   (≥0.8.185 also emits craft warnings that `--strict` fails on: mark deliberate holds `data-hold`,
   UI texture text under 28 px `data-layout-ignore`, keep an `<audio id>` mounted for `film_silent`;
   on a machine where the GPU probe fails add `--no-browser-gpu`)
   `( cd $P/hf && npx hyperframes@<pin> render . --quality draft -o ../renders/draft.mp4 --fps <brief fps> )`
   `( cd $P/hf && HF_SEGMENTED_CAPTURE=true npx hyperframes@<pin> render . --quality delivery --experimental-fast-capture=false -o ../renders/raw.mp4 --fps <brief fps> )`
   (fast capture stays off for delivery until hyperframes#5415 closes: on macOS it can drop
   sub-compositions with `data-start` > 0 from renders ≥700 frames without warning; if a
   segmented render dies, rerun the same command with `--resume`)
   (+ `--resolution landscape-4k` only for a requested YouTube 4K deliverable)
6. **(Optional) bias check** — `analyze_music.py --master $P/work/master.wav --out $P/work/timeline.json`
   then `beat_bias.py --audiomap $P/audiomap.json --timeline $P/work/timeline.json`.
   If it prints an `--offset` value, pass it to compose (one global shift; cuts stay relative).
7. **Compose** — `compose.py --video $P/renders/raw.mp4 --audio $P/work/master.wav --out $P/renders/final.mp4`
   (+ `--subs $P/work/lyrics.srt --subs-mode soft` for accessibility; avoid burning ASS on top of
   HyperFrames kinetic lyrics — two lyric layers on screen look broken.)
8. **Verify** — `verify.py --final $P/renders/final.mp4 --master $P/work/master.wav --audiomap $P/audiomap.json --lyrics $P/work/lyrics.json`

## Notes from testing (synthetic 124 BPM track)

- HyperFrames analyzer: 123.0 BPM label, beats tracked only where drums play (96/128 on a song
  with a drumless intro/breakdown), mean +27 ms late, key moments at whole-second resolution.
  Good enough for its phrase/beat templates; `beat_bias.py` removes the constant part.
- `music-to-video` templates are kinetic-typography / promo oriented. For photographic or
  illustrated MVs, supply images/videos (its `stage-assets.mjs` cuts them on the beat grid) or use
  the Remotion engine.
- Vertical deliverable: render a second HyperFrames project at 1080×1920 rather than cropping.

## Narrated long-form explainer (10+ min) — measured on a 13-minute course film (2026-10-23)

- One HyperFrames project per chapter (generated by code from the timeline); each is a film with
  its own check and review. The master narration WAV is the clock; every start/duration is a whole
  frame, so rendered chapters concat (FFmpeg demuxer, stream copy) with an exact frame total.
- zh-TW needs Noto Sans TC via `@font-face` (only Noto Sans JP is bundled): subset the OTFs to the
  characters used (`pyftsubset … --text-file`, ~320 KB per weight) and re-subset when text changes.
  Vendor GSAP into `assets/`; no CDN at render time.
- GSAP gotchas the checker caught: centre with `xPercent:-50`, never a CSS `translateX(-50%)` on a
  tweened node; a `fromTo` applies its from-state at build time, so off-screen pages with
  `{opacity:1, x:1500}` from-vars peek in until their turn — add `immediateRender:false` and put the
  reveal (`opacity:1`) in the to-vars; create every tween target in static HTML before the timeline
  is built (innerHTML written later is "target not found").
- Zoom/pan: tween `scale` + `x`/`y` on a world wrapper inside the clip (transform-origin 0 0), never
  on the timed element; reset with `{x:0,y:0,scale:1}`, not a fit of the frame rect.
- Captions: burn ASS at compose from the TTS alignment (clean-text mapping, jieba word breaks) so a
  caption fix needs no re-render; keep the band clear with `check --caption-zone`.
- QA: `check --json --no-browser-gpu` per chapter, `snapshot --review` sheets, then render-vs-snapshot
  spot diffs (silent-drop bugs #5415, #5959).

Measured on 0.9.41 (a course series built on a shared kit, 2026-11):

- A render is ceil(duration × fps) frames: floor durations and starts so a part renders exactly
  its frame count and parts join by stream copy.
- A `<template>` sub-composition loses its `<head>`: declare fonts inside each scene file.
- CSS overrides SVG presentation attributes (`stroke-linecap` and the like): set them in `style`.
- `--frame-check` samples the part's midpoint frame and flags any SVG more than 120 px outside the
  frame, even with `data-layout-allow-overflow`: hide what is off camera at that frame.
- A move cannot start before its scene's frame 0: start it in the previous scene's tail or make
  it a hard change on the word.
- FFmpeg stills need the stream's BT.709 matrix stated, or their colours drift from the render.
- A draft render can hide a still stretch that the delivery render shows: run the freeze scan
  (review.md §1) on delivery renders.
