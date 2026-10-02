# Video pipeline cheat sheet

How to ask Claude Code for a video in this workspace, what you get, and how audio is handled.
Everything renders locally at zero extra cost (only Claude subscription usage).

## Start a session

```bash
cd ~/Projects/Generate_Video
bash ~/.claude/skills/opus-video-pipeline/scripts/safe-claude.sh   # strips API keys from Claude Code only
```

Then type `/status` and check it shows your subscription, not an API key. If anything looks broken,
run `/video-doctor` (add `--smoke` for a test render).

## What you can make

| Kind | Clock (everything is timed to it) | Engine | Skill |
|---|---|---|---|
| **Explainer / lesson** (教學解說) | the narration | Manim (formulas, graphs, physics) · HyperFrames (diagrams, typography, Chinese text) · Remotion (React, 3D, charts) | `opus-video-pipeline` |
| **Music / lyric video** (MV、歌詞影片) | your Suno song | HyperFrames (kinetic type, default) · Remotion (photo / illustrated, coded) | `opus-video-pipeline` |
| Short English explainer | Kokoro voice (offline) | HyperFrames | `/faceless-explainer` |
| Motion graphic, under ~30 s | — | HyperFrames | `/motion-graphics` |
| Overlays on your footage | your clip | HyperFrames | `/talking-head-recut` |
| Captions on your footage | local transcription | HyperFrames | `/embedded-captions` |
| Product promo from a URL | — | HyperFrames | `/product-launch-video` |
| Code-change video from a PR | — | HyperFrames | `/pr-to-video` |
| Montage / sizzle reel | — | HyperFrames | `/general-video` |
| Slide deck (navigable, not MP4) | — | HyperFrames | `/slideshow` |

**Not available at zero cost:** realistic AI footage or avatar presenters (HeyGen is paid; local LTX
is not installed — `install-extras.sh --with-ltx` adds it), music generated inside the pipeline by
Suno (you export it), sound effects (HyperFrames' SFX library is HeyGen-hosted; supply your own files).

## Example requests

Explainer:
> 用 opus-video-pipeline 做一支 2 分鐘的教學影片，主題「為什麼天空是藍的」，對象國中生，
> 台灣華語旁白用 edge-tts，16:9，字幕 soft，配樂用 input/bed.wav。

> Use opus-video-pipeline to make a 3-minute explainer on the chain rule for first-year students,
> English voice via edge-tts, Manim for the formulas, 16:9, burned-in captions, no music.

Music video:
> Make a lyric video for videos/neon-rain/input/song.wav with stems in input/stems and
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

## Approval checkpoints

- **Explainer:** brief → `SCRIPT.md` + `FACTS.md` (every claim with its source) **✓ you approve** →
  voice (hear one scene first if the voice is new) → storyboard **✓ you approve** → build scene by
  scene → compose → QA contact sheet.
- **MV:** brief → audio prep → lyric timing (lines marked `<-- check` **✓ you review**) → storyboard
  **✓ you approve** → build → compose → QA.

Handy follow-ups: "re-voice S03 with 'H₂O' spelled as 水", "re-render only scene S05",
"make a 9:16 version", "word-level captions", "louder for podcast (−16 LUFS)".

## Voices

| Option | Quality | Network | Notes |
|---|---|---|---|
| `say` (Meijia zh-TW / Samantha en) | ok | offline | Better with the Enhanced voice (System Settings → Accessibility → Spoken Content) |
| `edge-tts` (zh-TW-HsiaoChenNeural / HsiaoYu / YunJhe) | best free zh-TW | online | Unofficial use of a Microsoft service |
| Kokoro (inside HyperFrames) | good English | offline | Chinese voices exist but sound mainland Mandarin |
| `cmd` (CosyVoice, Qwen3-TTS, mlx-audio…) | varies | offline | Any local model via a command template; not installed by default |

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
   Sources: a Suno instrumental you export, or local MusicGen-small (installed; weights are
   non-commercial CC-BY-NC — fine for personal use).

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
| Encode | Video stream-copied when untouched, else x264 CRF 18; AAC 320k; `+faststart` |
| Subtitles | `--subs-mode soft` (selectable track) or `burn` (libass, Noto Sans CJK TC). One text layer on screen |
| Vertical | `--vertical out_9x16.mp4` blur-pad copy (re-rendering at 1080×1920 looks better) |

`verify.py` then checks: one H.264 + one audio stream, durations match, A/V sync within one frame,
loudness within ±1 LU, no black frames > 1 s or frozen picture > 3 s, and writes
`renders/qa/contact_sheet.jpg`, which Claude looks at before delivering.

## Delivery targets

| Platform | Size | Loudness |
|---|---|---|
| YouTube | 1920×1080 (or 4K), 30/60 fps | −14 LUFS |
| Reels / TikTok / Shorts | 1080×1920, keep text in the centre safe area | ≈ −14 LUFS |
| Podcast / Apple Music style | — | −16 LUFS |

## Zero-cost rules

- Launch with `safe-claude.sh`; `/status` must show the subscription. Keep "extra usage" off on your plan.
- Never: HeyGen sign-in, `hyperframes cloud`/`lambda`, Remotion Lambda, ElevenLabs, fal, Gemini TTS/Lyria —
  unless you ask for that specific service. When a tool offers sign-in, choose offline/local.
- Approve script and storyboard before any frame code; iterate per scene; one delivery render at the end.

## Where things live

| What | Path |
|---|---|
| Pipeline skill + scripts | `~/.claude/skills/opus-video-pipeline/` |
| Health check / installer | `~/.claude/skills/video-doctor/` (`doctor.sh [--smoke]`, `install-extras.sh`) |
| Python env (torch 2.8 pinned for WhisperX) | `.venv-mv/` |
| Videos | `videos/<slug>/{input,work,renders}` |
| Global instructions | `~/.claude/CLAUDE.md` |
