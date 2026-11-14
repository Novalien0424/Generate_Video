# Engine: Remotion (alternative)

Explainer mode: see explainer.md (useNarration). Music-video mode below.

Choose Remotion when the user wants React, the Remotion ecosystem (3D via @remotion/three, Lottie,
maps, Player embedding), or visuals beyond kinetic typography that they prefer to code directly.

## Licence

Free for personal use (individuals and organisations of up to 3 people). Keep the brief's "personal
use" note; a commercial project for a larger company would need a Remotion Company License.

## Project layout

```bash
P=videos/<slug>; mkdir -p $P/input/stems $P/work $P/renders
npx create-video@4.0.543 --yes --blank --no-tailwind $P/remotion   # pin; keep every @remotion/* at the same exact version
cp <skill>/assets/remotion/video-timeline.ts $P/remotion/src/
```

The official Remotion skills (installed by setup.sh) cover framework rules; read
`/remotion-best-practices` before writing compositions.

## Data flow

1. `prep_audio.py` → `work/master.wav`, stems
2. `analyze_music.py --master work/master.wav --drums work/drums.wav --vocals work/vocals.wav --out work/timeline.json [--bpm-hint N]`
   Read its NOTES: drifting tempo → cut on `beats_sec` only; `octave_ambiguous` → confirm BPM with
   the user; low `downbeat_confidence` → verify bar 1 in Studio before locking bar-level cuts.
3. `align_lyrics.py ... --work work` → `work/lyrics.json`
4. Copy into the Remotion project:
   `cp work/timeline.json work/lyrics.json work/master.wav $P/remotion/public/`
5. Composition: fps and size from the brief (30 by default), `durationInFrames = Math.round(timeline.duration_sec * fps)`
   (set it in `calculateMetadata` or from the imported JSON). Include
   `<Audio src={staticFile("master.wav")} />` (from `@remotion/media`) so Studio previews in sync and
   compose.py can measure the render's offset. The delivered audio is replaced later anyway.

## Composition patterns with video-timeline.ts

```tsx
const m = useMusic(timeline as Timeline, lyrics as LyricsDoc);
// scene per section; treatment by energy level
const scene = m.section.level;                       // "low" | "mid" | "high"
// hard cuts on downbeats only in high sections; phrase-length holds in low ones
const cutNow = m.section.level === "high" && m.beat.isDownbeat && m.beat.sinceBeat < 1 / fps;
// bass-reactive punch, snare flashes, hihat micro-motion
const punch = 1 + 0.06 * m.pulse("kick");
const flash = m.pulse("snare", 0.08);
// lyric with word fill
m.lyric && <LyricLine text={m.lyric.line.text} word={m.lyric.wordIndex} fill={m.lyric.wordProgress} />
```

Map `key_moments`: `surge` → big transition / camera move on that downbeat; `breakdown` → strip the
frame back; `silence` → hold or black; `peak_section` → the most intense visual of the video.
Plan the storyboard from `sections` first (one scene per section, per design-spec.md), then build under the existing story approval.
Polish: `@remotion/effects` (`lut`, `noise`, `vignette`, `light-leak`, `glow`), `@remotion/motion-blur` on snap beats only.

Determinism (Remotion renders frames in parallel and out of order): derive everything from
`useCurrentFrame()`; use `random(seed)` from `remotion`, never `Math.random()` or `Date.now()`.

For richer shot vocabulary (camera moves, beat-cut recipes), Vincentwei1021/video-shotcraft
(Apache-2.0) is a good reference library; borrow recipes, keep this skill's timeline as the clock.

## Render

```bash
( cd $P/remotion && npx remotion render <CompositionId> ../renders/raw.mp4 --codec=h264 --crf=16 )
```
Spot-check stills first: `npx remotion render <CompositionId> out/frames --frames=0,300,900 --image-format=png`.
Then compose.py and verify.py exactly as in SKILL.md (pass `--timeline work/timeline.json` to verify).
