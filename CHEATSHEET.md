# Video pipeline cheat sheet

How to ask Claude Code for a video in this workspace, what you get, and how audio is handled.
Visuals render locally from code. Demos use free local audio; paid voices or music (ElevenLabs, Suno)
only for a final you approved. Video-generation APIs only when you name one.

## Start a session

```bash
cd <your clone of this repository>
bash skills/opus-video-pipeline/scripts/safe-claude.sh                     # demo session: strips API keys
bash skills/opus-video-pipeline/scripts/safe-claude.sh --with-audio-keys   # final-audio session
```

Then type `/status` and check it shows your subscription, not an API key. If anything looks broken,
run `/video-doctor` (add `--smoke` for a test render). On a fresh clone, `./setup.sh` then `./start.sh` does all of this;
no API key is needed.

## What you can make

| Kind | Clock (everything is timed to it) | Engine | Skill |
|---|---|---|---|
| **Course film** (a narrated series, one unit per film) | the narration | HyperFrames | `skills/course-kit` |
| **Explainer / lesson** (教學解說) | the narration | Manim (formulas, graphs, physics) · HyperFrames (diagrams, typography, Chinese text) · Remotion (React, 3D, charts) | `opus-video-pipeline` |
| **Music / lyric video** (MV、歌詞影片) | your Suno song, or one Claude writes with you first | HyperFrames (kinetic type, default) · Remotion · p5.brush (hand-drawn) | `opus-video-pipeline` |
| Short English explainer | Kokoro voice (offline) | HyperFrames | `/faceless-explainer` |
| Motion graphic, under ~30 s | — | HyperFrames | `/motion-graphics` |
| Overlays on your footage | your clip | HyperFrames | `/talking-head-recut` |
| Captions on your footage | local transcription | HyperFrames | `/embedded-captions` |
| Product promo from a URL | — | HyperFrames | `/product-launch-video` |
| Code-change video from a PR | — | HyperFrames | `/pr-to-video` |
| Montage / sizzle reel | — | HyperFrames | `/general-video` |
| Slide deck (navigable, not MP4) | — | HyperFrames | `/slideshow` |

**Pick by type and style.** Claude starts by asking what kind of video and which style, then picks
the route (`skills/opus-video-pipeline/references/style-menu.md`). Besides our own engines, five
surveyed toolkits are pinned locally (`bash skills/opus-video-pipeline/scripts/toolkits.sh list`):

| Toolkit | Use it for | Audio |
|---|---|---|
| Take One | style-led MVs and shorts: 21 looks (watercolour, crayon, paper cut-out, pixel, ink wash, kinetic lyric…) | Suno for vocals; its code score for instrumentals |
| cinetic | launch films, loops, logo stings: premium motion design locked to the beat (Remotion/HyperFrames) | synthesised score, or your track |
| claude-animation-base | hand-painted watercolour character cartoons (the P(doom) paper look), p5.brush | your song |
| huashu-art-motion | painted art styles (Monet, Van Gogh, ink, pixel… 36) and explainer grammars (3b1b, Kurzgesagt, Vox) | code score, or your voice/song |
| pdoom-video | reference film for karaoke lyrics and cinematic three.js plates | (method only) |

Whatever the route, our pipeline keeps the approval, the audio clock, compose, verify and review.

**Not used unless you name the service:** generated AI footage or avatar presenters (visuals are
code-rendered). Suno: Claude writes the lyrics and style prompt; through Suno's MCP server (the `suno`
skill, after you sign in once with `/mcp`) it can also generate takes and fetch the audio when you ask,
otherwise you generate and export. Sound effects: supply files or a local model (HyperFrames' SFX library is HeyGen-hosted).

## Example requests

Explainer:
> 用 opus-video-pipeline 做一支 2 分鐘的教學影片，主題「為什麼天空是藍的」，對象國中生，
> 台灣華語旁白用 edge-tts，16:9，字幕 soft，配樂用 input/bed.wav。

> Use opus-video-pipeline to make a 3-minute explainer on the chain rule for first-year students,
> English voice via edge-tts, Manim for the formulas, 16:9, soft captions, no music.

Music video:
> Write a Mandarin pop song about leaving home with me, then make its lyric video
> (I'll generate it in Suno). Elegant, warm, 16:9.

> Make a lyric video for videos/<slug>/input/song.wav with stems in input/stems and
> input/lyrics.txt. 16:9 and a 9:16 version, kinetic typography, neon blue/magenta palette.

Short pieces:
> /faceless-explainer: 60 s on how HTTPS works, offline Kokoro voice, no music, 9:16.
> /motion-graphics: 8 s stat count-up "1,242 videos", dark background, Inter font.

## What to include (Claude asks only for what's missing)

| Explainer | Music video |
|---|---|
| the **one** concept to teach | `input/song.wav` (mp3 works, WAV is better) |
| audience and level | `input/stems/` — at least the vocal stem; drums help beat timing |
| length (first video: 120–180 s ≈ 550–800 CJK chars / 300–450 English words) | `input/lyrics.txt` — copied verbatim from Suno, with `[Verse]` tags |
| aspect: 16:9 · 9:16 · 1:1 | aspect, look, references |
| language + voice | BPM if your Suno prompt stated one |
| look: palette, references | lyrics on screen: yes / no |
| captions: off · soft · burned | captions: off · soft |
| music bed: none · your file · generate locally | |

Each video lives in `videos/<slug>/` with `input/`, `work/`, `renders/`.

## Approval checkpoints (approve once; then progress updates)

- **Explainer:** brief → `SCRIPT.md` + `FACTS.md` (every claim with its source) → de-AI pass
  (`speak-human-tw` for 繁中, `humanizer` for English; zh-TW fixes listed for you to pick) **✓ you approve** →
  demo voice → (final paid voice: **✓ you OK the demo**, blind A/B, quoted batch) → design treatment
  + look tests (stills shown) → storyboard → build → compose → verify + independent review rounds.
- **MV:** (original song: lyrics **✓ you approve** → takes in Suno (you, or Claude through the `suno` skill) → **✓ you pick the
  take**) → audio prep → lyric timing (`<-- check` lines) → design + look tests → storyboard → build
  → compose → verify + review.

Handy follow-ups: "re-voice S03 with 'H₂O' spelled as 水", "re-render only scene S05",
"make a 9:16 version", "word-level captions", "louder for podcast (−16 LUFS)".

## Voices

| Option | Quality | Network | Notes |
|---|---|---|---|
| `say` (Meijia zh-TW / Samantha en) | ok | offline | Better with the Enhanced voice (System Settings → Accessibility → Spoken Content) |
| `edge-tts` (zh-TW-HsiaoChenNeural / HsiaoYu / YunJhe) | best free zh-TW | online | Unofficial use of a Microsoft service |
| Kokoro (inside HyperFrames) | good English | offline | Chinese voices exist but sound mainland Mandarin |
| `cmd` (BreezyVoice Taiwan accent, VoxCPM, mlx-audio…) | varies | offline | Any local model via a command template; not installed by default |
| ElevenLabs (final only) | best | online, paid | After you OK the demo and pick by blind A/B — see `references/audio.md` |

## How audio is handled

**Rule:** one clock per video, and the delivered soundtrack always comes from `compose.py` — never
from the render engine's own audio track. Audio is never time-stretched to fit pictures.

### Explainer — narration is the clock

1. `narrate.py` voices each scene separately (48 kHz mono) → `work/narration.wav` with 0.6 s
   lead-in, 0.45 s gaps between scenes, 1.2 s tail (`--lead-in/--gap/--tail`).
2. `work/scenes.json` gives each scene's exact span; every visual scene is built to that length.
3. `work/captions.srt` is sentence-level with estimated times. "Word-level captions" → WhisperX
   alignment of the narration (`align_lyrics.py`).
4. Pronunciation fix: edit the scene text (write numbers/terms as spoken), re-voice with `--scene S03`.
5. Music bed (optional): `compose.py --music bed.wav` loops/trims it to the voice, sets it to
   −20 dB (`--music-db`), side-chain ducks it under speech, fades it out (`--no-duck` to disable).
   Sources: demo — Tone.js or a local model (MusicGen-small is CC-BY-NC: demo only); final — a
   Suno instrumental you export or ElevenLabs Music.

### Music video — the song is the clock

1. `prep_audio.py` → `work/master.wav` (48 kHz / 24-bit stereo, the audio of record) + loudness
   report. Stems are picked by filename (`vocal`, `drum`/`percussion`/`beat`) and must be from the
   same take.
2. No stems? `--separate` runs `audio-separator` (BS-RoFormer, CPU, slow). Suno stems are cleaner.
3. Beats: HyperFrames' own analyzer is the only beat source for HyperFrames (`audiomap.json`);
   Remotion uses `analyze_music.py` (tempo, beats, downbeats, sections, kick/snare/hihat, energy).
   `beat_bias.py` can measure a constant HyperFrames offset → `compose.py --offset`.
4. Lyrics: WhisperX (large-v3) transcribes the vocal stem only as a clock; the text on screen always
   comes from `lyrics.txt`. Lyrics are never edited to match what the ASR heard.

### Final mix — `compose.py` (both modes)

| Step | What happens |
|---|---|
| Sync | Render audio (if any) cross-correlated with the master; fixed by one global offset |
| Loudness | Two-pass EBU R128: −14 LUFS, −1 dBTP (YouTube). True peak re-checked after AAC encode. `--lufs -16` podcasts · `--no-normalize` keeps Suno's level |
| Length | Audio is the truth: long render trimmed, short render holds its last frame (warns if > 1 s) |
| Encode | Video stream-copied when untouched, else x264 CRF 16 tagged BT.709; AAC 320k; `+faststart` |
| Subtitles | `--subs-mode soft` (selectable track) or `burn` (libass, Noto Sans CJK TC). One text layer on screen |

`verify.py` then checks: one H.264 + one audio stream, size/fps match the brief, durations match,
A/V sync within one frame, loudness within ±1 LU, no black frames > 1 s, frozen picture > 3 s or
one-frame flashes, and writes `renders/qa/` stills. A fresh reviewer sub-agent then scores a
stills-only review pack (up to 3 rounds) before delivery.

9:16 versions are a second project rendered at 1080×1920 — never a crop of the 16:9 film.

## Delivery targets

| Platform | Size | Loudness |
|---|---|---|
| YouTube | 1920×1080 at 30 fps (60 for fast kinetic MVs; 4K on request) | −14 LUFS |
| Reels / TikTok / Shorts | 1080×1920, keep text in the centre safe area | ≈ −14 LUFS |
| Podcast / Apple Music style | — | −16 LUFS |

## Cost rules (full policy: `skills/opus-video-pipeline/references/cost-policy.md`)

- Launch with `safe-claude.sh`; `/status` must show the subscription. Keep "extra usage" off on your plan.
- Visuals: code by default. Paid video generation (fal, Higgsfield…) only when you name the service;
  it's quoted first. Local video generation (H3, LTX) is retired.
- Audio: local for demos. Final voice/music may be paid after you OK the demo; metered APIs are quoted first.
- Approve script/lyrics once; iterate per scene; one delivery render at the end.

## Where things live

| What | Path |
|---|---|
| Pipeline skill + scripts | `skills/opus-video-pipeline/` (installed copy in `~/.claude/skills/` via `skills/sync.sh install`) |
| Health check / installer | `skills/video-doctor/` (`doctor.sh [--smoke]`, `install-extras.sh`) |
| Python env (torch 2.8 pinned for WhisperX) | `.venv-mv/` |
| Videos (ignored by git) | `videos/<slug>/{input,work,renders}` |
| Project instructions | `CLAUDE.md`, `AGENTS.md` |
| Keys (names only in git) | `.env` from `.env.example`; the `delegate` key in `~/.config/delegate/env` |
