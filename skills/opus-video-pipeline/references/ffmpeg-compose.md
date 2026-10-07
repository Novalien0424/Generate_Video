# Compose & delivery (FFmpeg)

`compose.py` and `verify.py` cover the normal path. Read this when choosing flags or handling an
edge case.

## What compose.py guarantees

- **Explainer mix**: `--voice` + optional `--music` bed (looped/trimmed to the voice, −20 dB, side-chain
  ducked under speech, faded) → `<out>.mix.wav`, which then becomes the audio of record. verify.py
  finds it via `<out>.compose.json`, so `--master` can be omitted.

- **Audio of record**: the delivered audio is `work/master.wav` (Suno), never the engine's track.
- **Offset**: if the render has audio, its onset envelope is cross-correlated with the master
  (±2 s window, 5 ms resolution). A confident lag ≥ ½ frame shifts the master to match the picture.
  Tested: a 100 ms engine lead-in was detected as exactly +0.100 s.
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
| HyperFrames beat bias measured | `--offset 0.022` (value from beat_bias.py) |
| Lyrics as selectable captions | `--subs work/lyrics.srt --subs-mode soft` (mov_text in MP4) |
| Simple burned lyrics (no kinetic type) | `--subs work/lyrics.ass --subs-mode burn [--fonts-dir fonts/]` |
| Keep Suno's loudness | `--no-normalize` (then `verify.py --skip-loudness`) |
| Quick vertical cut from 16:9 | `--vertical renders/final_9x16.mp4` (blur-pad; re-rendering at 1080×1920 looks better) |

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
Styled ASS kept as a soft track (MKV only — MP4 cannot carry ASS styling):
```bash
ffmpeg -i final.mp4 -i work/lyrics.ass -map 0 -map 1 -c copy -c:s ass final.mkv
```
Inspect loudness of anything: `ffmpeg -i X -af loudnorm=print_format=json -f null -`
