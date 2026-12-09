# Compose & delivery (FFmpeg)

`compose.py` and `verify.py` cover the normal path. Read this when choosing flags or handling an
edge case.

## What compose.py guarantees

- **Explainer mix**: `--voice` + optional `--music` bed (looped/trimmed to the voice, −20 dB, side-chain
  ducked under speech, faded) → `<out>.mix.wav`, which then becomes the audio of record. verify.py
  finds it via `<out>.compose.json`, so `--master` can be omitted.

- **Effects**: repeat `--sfx work/sfx.wav` for effects-only stems on the master's clock
  (leading silence included). Optional `--sfx-db` applies gain to every stem. Stems are
  padded/trimmed, not looped; `<out>.mix.wav` becomes the audio of record. Do not supply a
  full engine mix containing the same narration/song. Export effects separately.
- **Audio of record**: the master or explicit voice/bed/SFX mix; the engine track is only
  an offset reference. `final.compose.json` records the mix, source clock and SFX inputs.
- **Offset**: if the render has audio, its onset envelope is cross-correlated with the master
  (±2 s window, 5 ms resolution). A confident lag ≥ ½ frame shifts the master to match the picture.
  Tested: a 100 ms engine lead-in was detected as exactly +0.100 s.
  Detection uses the master/voice-bed before SFX mixing. The offset shifts the whole mix.
  If engine audio contains only unrelated effects, pass `--offset 0` or a measured offset.
- **Loudness**: two-pass EBU R128 `loudnorm` (default −14 LUFS, −1 dBTP), then the AAC is
  encoded and its true peak re-measured; gain is trimmed until it is under the ceiling (AAC adds
  inter-sample overshoot — +1.9 dB on the transient-heavy test track). A quieter-than-target
  result after this is reported by verify as WARN, not FAIL: no clipping wins over loudness.
- **Duration**: song length is the truth. Long render → trimmed; short render → last frame cloned
  (a WARNING is printed if the gap exceeds 1 s — usually a wrong render length; re-render).
- **Video quality**: stream copy when no filter touches pixels; otherwise x264 CRF 18 `slow`,
  yuv420p, High profile, `+faststart`.

## Flags you will actually use

| Situation | Flags |
|---|---|
| MV delivery | `--video renders/raw.mp4 --audio work/master.wav --out renders/final.mp4` |
| Explainer delivery | `--video renders/raw.mp4 --voice work/narration.wav [--music input/bed.wav --music-db -20] --out renders/final.mp4` |
| Preserve designed effects | Add `--sfx work/sfx.wav` (repeat for multiple stems), optionally `--sfx-db -6` |
| HyperFrames beat bias measured | `--offset 0.022` (value from beat_bias.py) |
| Lyrics as selectable captions | `--subs work/lyrics.srt --subs-mode soft` (mov_text in MP4) |
| Simple burned lyrics (no kinetic type) | `--subs work/lyrics.ass --subs-mode burn [--fonts-dir fonts/]` |
| Keep Suno's loudness | `--no-normalize` (then `verify.py --skip-loudness`) |
| 9:16 version | Render a second project at 1080×1920 (portrait-vertical.md). `--vertical` (blur-pad) is a last resort for a throwaway preview only |

CJK burn-in needs a CJK font visible to libass: install Noto Sans CJK TC (or pass `--fonts-dir`
with the .otf/.ttf). `align_lyrics.py --font` sets the ASS font name; `--karaoke` adds word fill.

## Delivery targets

| Platform | Loudness | Notes |
|---|---|---|
| YouTube | −14 LUFS | 16:9 1920×1080 (or 3840×2160), 30/60 fps |
| Instagram Reels / TikTok / Shorts | ≈ −14 LUFS | 1080×1920; keep lyrics inside the centre safe area |
| Apple Music / podcasts style | −16 LUFS | `--lufs -16` |

## Manual recipes (edge cases)

Concatenate per-section renders (same codec/size/fps):
```bash
printf "file '%s'\n" renders/part_*.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy renders/raw.mp4
```
Fade picture in/out (audio fades belong in Suno or the master):
```bash
ffmpeg -i final.mp4 -vf "fade=t=in:st=0:d=0.5,fade=t=out:st=$(echo "$DUR-0.8" | bc):d=0.8" -c:a copy out.mp4
```
A second caption language: compose with the main track, then remux the other SRT in without
re-encoding, and check the frame count is unchanged:

```bash
ffmpeg -i final.mp4 -i captions.en.srt -map 0:v -map 0:a -map 0:s:0 -map 1:0 -c:v copy -c:a copy \
  -c:s mov_text -metadata:s:s:0 language=zho -metadata:s:s:1 language=eng \
  -disposition:s:0 default -disposition:s:1 0 -movflags +faststart final.2subs.mp4
```

Styled ASS kept as a soft track (MKV only — MP4 cannot carry ASS styling):
```bash
ffmpeg -i final.mp4 -i work/lyrics.ass -map 0 -map 1 -c copy -c:s ass final.mkv
```
Inspect loudness of anything: `ffmpeg -i X -af loudnorm=print_format=json -f null -`
