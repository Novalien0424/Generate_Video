# opus-video-pipeline

A Claude Code skill that makes videos whose pictures Claude renders with code: narrated explainers,
music and lyric videos, short motion films and painted character shorts. Everything renders
locally. Demos use free local audio; a paid voice or music comes only after you OK the demo.
AI video generation runs only when you name the service. 繁體中文說明: [README.zh-TW.md](README.zh-TW.md).

## How it works

Say what you want ("make a 2-minute explainer on why the sky is blue", "make the MV for
`input/song.wav`"). The skill then runs these stages:

1. **Cost check.** `scripts/cost_guard.sh` confirms Claude Code is on your subscription, not an API
   key. Launch with `scripts/safe-claude.sh` and it will be.
2. **Brief.** Claude asks what type of video and what style you want, plus anything still missing
   (audience, length, aspect, language, voice, captions). One round of questions, two at most.
   Your style choice picks the route: our own engines or one of the pinned toolkits below.
3. **Design.** Claude writes `TREATMENT.md` (palette, type, one motif, motion language, a "don't"
   list), renders three ~20 s look tests of the opening, and picks one. You see stills as progress.
4. **One approval.** Explainer: the script plus `FACTS.md`, a source for every claim. MV: the lyrics
   (if Claude writes the song with you) or the storyboard. Nothing is voiced or fully rendered before.
5. **Audio is the clock.** The narration or the song sets the timing and the picture is cut to it.
   Audio is never time-stretched. For an original song Claude writes the lyrics and Suno prompt,
   and you generate the takes in Suno.
6. **Build, verify, review.** Scenes render locally, `compose.py` mixes and masters (−14 LUFS),
   `verify.py` checks size, fps, sync and loudness, and a fresh reviewer scores it (pass: 8/10 on
   every axis, at most 3 rounds).
7. **Deliver and tidy.** You get `renders/final.mp4` with its duration, size and review scores;
   intermediate files are deleted.

Full instructions: [SKILL.md](SKILL.md). Example requests and audio details:
[CHEATSHEET.md](../../CHEATSHEET.md).

## Video types, styles and examples

The first style in each type is the default. Each "example" is a film made by that route's
engine or toolkit, so you can see the look before you ask for it.

### Explainer / lesson (the narration is the clock)

| Style | Route | Example |
|---|---|---|
| Clean diagrams and kinetic type (Manim for formulas) | ours: HyperFrames / Remotion / Manim | Built with this skill: 16:9 and 9:16 narrated explainers with a mascot, and narrated course series (see `skills/course-kit`) |
| Explainer grammars: 3b1b, Kurzgesagt, Vox, whiteboard | huashu-art-motion | [Style and grammar overview](https://github.com/alchaincyf/huashu-art-motion/blob/1468196505a51728686db118d52561aa27a25124/assets/showcase/hero.png) |
| Painted art style (Monet, ink wash, pixel…) | huashu-art-motion | [Painted styles overview](https://github.com/alchaincyf/huashu-art-motion/blob/1468196505a51728686db118d52561aa27a25124/assets/全风格总览.jpg) |
| Hand-drawn / storybook (crayon, paper cut-out, sketchbook) | Take One | [Style previews](https://github.com/talsiach/take-one/tree/43fd27b8878241deb50a5884a154b173272b858f/assets/previews) (`crayon`, `papercut`, `sketch`, `teach`) |

### Music / lyric video (the song is the clock)

| Style | Route | Example |
|---|---|---|
| Kinetic lyric typography on the beat | ours: HyperFrames | [Take One's `lyric` look](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/lyric-a.jpg) is the closest public still |
| Cinematic 3D plates with karaoke lyrics | ours, using the pdoom-video method | [*I'm Upping My P(doom)*, three.js version](https://www.youtube.com/watch?v=5EoO5413dBY) (4K, 60 fps; [source](https://github.com/mexicat/pdoom-video)) |
| Hand-painted watercolour characters (p5.brush) | claude-animation-base | [*I'm Upping My P(doom)*, watercolour version](https://youtu.be/8j-hR4fJywU) ([source](https://github.com/JohnHeibel/PDoomVideo)); [Clawd's emotions](https://github.com/JohnHeibel/ClaudeAnimationBase/blob/0ac8bf2b31942376cb6b8c4074715595d512acd2/docs/emotions.webp) |
| Named art look (Van Gogh, riso, pixel, ink wash) | huashu-art-motion or Take One | [Clawd in Van Gogh's wheat field](https://github.com/alchaincyf/huashu-art-motion/blob/1468196505a51728686db118d52561aa27a25124/assets/showcase/clawd-vangogh.gif); Take One's [`riso`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/riso-a.jpg) and [`pixel`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/pixel-a.jpg) |

### Short motion film (launch, teaser, logo sting, loop)

| Style | Route | Example |
|---|---|---|
| Premium motion design, one accent colour, beat-locked | cinetic | [Kiln launch teaser](https://raw.githubusercontent.com/Leonxlnx/cinetic/media/kiln-launch-teaser.mp4), [Halden logo sting](https://raw.githubusercontent.com/Leonxlnx/cinetic/media/halden-logo-sting.mp4), [Ledgerly feature loop](https://raw.githubusercontent.com/Leonxlnx/cinetic/media/ledgerly-feature-loop.mp4), [Quire 9:16](https://raw.githubusercontent.com/Leonxlnx/cinetic/media/quire-streaks-vertical.mp4) |
| Editorial / title sequence / dark premium | Take One | [Take One's demo film](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/README.md) (sound on; at the top of its README); previews [`title`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/title-a.jpg), [`dark`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/dark-a.jpg) |
| Simple motion graphic under ~30 s | ours: `/motion-graphics` | (none published) |

### Story / character short (the song or a voice track is the clock)

| Style | Route | Example |
|---|---|---|
| Hand-painted watercolour cartoon | claude-animation-base | [*I'm Upping My P(doom)*, watercolour version](https://youtu.be/8j-hR4fJywU) |
| Storybook looks (crayon, paper cut-out, pencil test, animated short) | Take One | Previews [`penciltest`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/penciltest-a.jpg), [`short`](https://github.com/talsiach/take-one/blob/43fd27b8878241deb50a5884a154b173272b858f/assets/previews/short-a.jpg) |
| Painted art style | huashu-art-motion | [Clawd's night at the museum](https://github.com/alchaincyf/huashu-art-motion/releases/latest) (98 s, painted scenes, code-made music; [clips](https://github.com/alchaincyf/huashu-art-motion/blob/1468196505a51728686db118d52561aa27a25124/assets/showcase/clawd-clips.md)) |

Some huashu examples (the Super Mario short, and the Monet and Egypt time-travel clips) put
AI-generated character frames over code-painted scenes. That image route stays off here unless you
name the service, so expect code-drawn characters in those looks.

## What to expect

- **Code-drawn pictures**: vector graphics, typography, 3D and painted or brushed textures. No
  realistic AI footage (Sora, Kling, Seedance) unless you ask for a named service.
- **Proven routes**: our own explainers and kinetic lyric MVs. **New routes**: the toolkit looks
  are installed and documented here but have not yet made a film in this repo, so the first one
  will be a shakedown run.
- **Render time**: watercolour (p5.brush) takes seconds per frame on the M4. Take One and cinetic
  run at 60 fps, which needs a timed 20 s test render first.
- **Formats**: 1920×1080 at 30 fps by default; 9:16 on request (a separate build, never a crop).
  claude-animation-base is 16:9 only.

## Toolkits

The toolkits are third-party (MIT code; their bundled assets keep their own licences). They are
pinned clones in `~/.local/share/video-toolkits/`, kept out of `~/.claude/skills` so their own
skills never load by themselves. A toolkit replaces design and picture rendering only; this skill
keeps the approval, audio, compose, verify, review and tidy.

```bash
bash scripts/toolkits.sh list              # pinned commit and status of each
bash scripts/toolkits.sh install all       # clone at the pinned commits
bash scripts/toolkits.sh deps take-one     # npm deps, install scripts disabled
```

| Toolkit | Repo |
|---|---|
| Take One | [talsiach/take-one](https://github.com/talsiach/take-one) |
| cinetic | [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) |
| claude-animation-base | [JohnHeibel/ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase) |
| huashu-art-motion | [alchaincyf/huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) |
| pdoom-video (read only; its song, lyrics and fonts are not MIT) | [mexicat/pdoom-video](https://github.com/mexicat/pdoom-video) |

How each toolkit's own rules are overridden here: [references/toolkit-routes.md](references/toolkit-routes.md).

## Setup

From the repository root (the full order is in the repository's `README.md`):

```bash
bash skills/opus-video-pipeline/scripts/setup.sh --engine hyperframes --tts [--manim] [--global]
bash skills/opus-video-pipeline/scripts/safe-claude.sh   # start Claude Code with API keys removed
```

`setup.sh` makes the Python 3.12 venv `.venv-mv` and installs `requirements.txt` (WhisperX with
torch/torchaudio 2.8.* included). Needs FFmpeg, Node 22+, uv and Chrome. Check the install with
`/video-doctor`.
