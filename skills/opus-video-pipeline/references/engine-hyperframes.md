# Engine: HyperFrames (default)

HyperFrames' own `music-to-video` skill does the creative middle of the pipeline: beat analysis,
storyboard, one frame-worker sub-agent per scene, assembly, render. This skill wraps it: it
prepares the Suno audio and lyrics before, and replaces the audio, verifies and packages after.

Requirements: Node ≥22, FFmpeg, Python 3.10+ with librosa (setup.sh). `npx hyperframes doctor`
must pass; Chrome Headless Shell is fetched on first local render.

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

`hyperframes init` refuses a non-empty directory, so initialise first, then add our folders:

```bash
npx hyperframes init "videos/<slug>" --non-interactive --example=blank --skill=music-to-video
P=videos/<slug>; mkdir -p $P/input/stems $P/work $P/assets $P/renders
# user drops song.wav, stems/, lyrics.txt, brief.md into $P/input/
```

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
   - Canvas from `brief.md` (1920×1080, 1080×1920, or 1080×1080), 30 fps.
   - Step 3 (plan approval) is a human checkpoint: show the storyboard before building frames.
5. **Render** — draft while iterating, delivery for the final:
   `( cd $P && npx hyperframes check . --snapshots )`
   `( cd $P && npx hyperframes render . --quality delivery -o renders/raw.mp4 --fps 30 )`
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
