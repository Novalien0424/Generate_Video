# BUILD — the picture for "VORTEX: from a sentence to a case"

Your **build folder** and your **task file** are named in the message that sent you here. This
file holds what is true for every task on this film; the task file says which scenes to build
now.

## What the film is for

A 2 min 22 s film that a business leader plays to a customer who has never seen VORTEX (a cloud
video security platform). It runs on a meeting-room screen or a laptop, sometimes on a phone.
After it the customer should be able to say: you type what you are looking for, it finds the
video across sites, you follow the person, and you hand over a report. It has to look like the
work of a professional who is proud of the product: calm, exact, nothing decorative. The
screens are the real product and the viewer must be able to read them.

Internal film for Delta Security Services. Faces, plates, names and the account shown in the
captures stay as recorded: no blur, no masking.

## Read first

All paths are from `videos/vortex-showcase/`.

| File | What it gives you |
|---|---|
| `TREATMENT.md` | the look: palette, type roles, the motif, section idioms, motion language, the Don't list. Binding |
| `STORYBOARD.md` | every scene: purpose, what must be readable, the beat table (what happens on which words) |
| `work/cues.json` | the time and frame of every beat (`S02a.3` = scene S02a, row 3), and each scene's span. The only source of times |
| `shared/vortex/marks.json` | where things are on the captured pages (CSS px of a 1440×900 page; stills are 2×), what happens when inside each take, the best seconds of each clip, exact texts |
| `SCRIPT.md` | the narration, for context |
| `../../skills/opus-video-pipeline/references/screen-in-picture.md` | the rules for showing a real interface in a film |

Captures are in `shared/vortex/captures/`; the storyboard's `-17` means the file starting
`V20261220-17`. Stills are 2880×1800 PNG. Takes are 1440×900 WebM at 25 fps (the live wall,
`-14`, is 2560×1440). Captures `-01` to `-08` are not used. Open a still when you need to see
it; you do not need to open them all.

## Decided: do not change

The words on screen that the storyboard gives, the narration, every time in `work/cues.json`,
the scene spans, the order of beats, which capture a beat shows, the treatment's palette, type
roles and motif, and its Don't list. If a beat cannot be built as written, build the rest, say
which beat and why in your report, and do not substitute something else.

## Yours

Everything the storyboard and treatment leave open, and that is most of what a viewer will
judge: the framing of each shot, how large a screen sits in the frame and what surrounds it,
where the film's own labels go and how they are tied to what they name, sizes inside the type
roles, spacing, easing and the length of each move, how a transition from the treatment's
vocabulary is drawn, how the pointer and click mark look and travel, how the line is drawn.
Make it something you would show as your best work.

## Set-up

- Engine: HyperFrames, pinned `hyperframes@0.10.52`, for every command. GSAP 3.13.0 is at
  `assets/gsap.min.js`. No other engine, no upgrade, no `skills update`.
- If your build folder does not exist yet:
  `HYPERFRAMES_SKIP_SKILLS=1 npx hyperframes@0.10.52 init <build folder> --non-interactive --example=blank`
  then replace the generated `CLAUDE.md` and `AGENTS.md` in it with one line pointing at this
  file. If the folder exists, the task file says what is in it.
- 1920×1080, 50 fps. The film is 141.58 s; scene spans and frames are in `work/cues.json`.
- Fonts are local files in `assets/fonts/` (Inter 400/500/600/700, JetBrains Mono 400/500).
  The logo is `assets/vortex-logo-white.svg`. Nothing loads from the network.
- Copy or transcode what you use from `assets/` and `shared/vortex/captures/` into your build
  folder; the originals stay untouched. You may crop, scale and re-encode captures (for
  example to an all-keyframe MP4 so a take seeks exactly). You may not retime camera video,
  redraw a screen, or paint over what a capture shows.
- Frames are a pure function of time: no random numbers without a seed, no clock, no
  animation-frame loop.

## Screens

- The page is real. The pointer, click marks, typed characters, outlines and labels are drawn
  by the film, at the positions in `marks.json`.
- A viewer must be able to read what each scene's `reads` line names, at the moment the voice
  reaches it, on a phone held upright (the frame 390 px wide). When a still is shown larger
  than its captured size, use the 2× still, never an enlarged take.
- The film's own labels are at least 28 px tall at 1080p; anything a viewer must read stays at
  least 1.5 s.
- Nothing the film adds covers camera video or interface text the viewer is reading.
- A wait that is cut is cut openly, with the label the storyboard gives.
- There is no caption bar in this film; the whole frame is yours.

## Sound

Picture only. The voice, music and click sounds are added afterwards from `work/cues.json`,
so a click mark must land on its cue's frame. `work/narration.wav` is there if you want to
watch a draft with the voice.

## Checking your own work

Run the pinned engine's strict check, make snapshot sheets, and look at them. For every move
(pointer travel, camera move, a thumbnail growing into a clip, the line drawing, type arriving)
look at several frames inside the move, not only its first and last. Look at each scene at
390 px wide. Compare what is readable with the scene's `reads` line. Fix what you see before
handing back.

A draft render for your own viewing is allowed where your standing instructions allow one
(`npx hyperframes@0.10.52 render . --quality draft --fps 50 -o out/draft.mp4`, inside your
build folder). The delivery render is made afterwards, the same way for every build, with:
`HF_SEGMENTED_CAPTURE=true npx hyperframes@0.10.52 render . --quality delivery --experimental-fast-capture=false --fps 50 -o <file>`
so the composition must render with exactly that command from your build folder, with no
step that only you know.

## Limits

- Write only inside your build folder. Read only this film's `BUILD.md`, your task file, the
  files in the table above, `assets/`, `work/cues.json`, `work/scenes.json`,
  `work/narration.wav`, `shared/vortex/`, and your own build folder. Do not open any other
  folder of this film whose name starts with `build` or `look`, `work/codex/`, `BRIEF.md`,
  `PROGRESS.md`, another film's folder, or `.env`.
- Local tools only: no paid or hosted service, no sign-in, no browser session on the portal,
  no generated images, voice or music. No commits. Stop only processes you started.

## Report

Files written; the exact command that renders the composition; each check and its result;
every warning; each beat you could not build as written and why; what you looked at and what
you did not test; your wall-clock time.
