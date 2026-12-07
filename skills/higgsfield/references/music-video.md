# Generated pictures for an existing song

The song comes first and is never altered to fit the picture. Generated takes are raw material:
the edit owns every cut, every title and the audio. Worked example with all its files:
`pdoom-video/films/vortex-heroes/` (47.5 s anime opening, nine takes, 110 credits, then a third
cut that added the story with no credits).

Contents: 1. Measure the song · 2. Story before shots · 2b. Shot table, then takes · 3. Budget
before generating · 4. Generate silent, one look at a time · 5. Edit · 6. Review · 7. Deliver.

## 1. Measure the song

Tempo, downbeats, sections and word timings from the song's own analysis (Suno `audio-analysis`
and `audio-lyrics-alignment`, or a local analysis). Write them to one file (`data/grid.json`) and
take every shot boundary from it. A tempo asked of Suno is not the tempo delivered: measure.

## 2. Story before shots

Write, before the shot table and before any credit is spent:

- three sentences: what is at stake, who takes it away, how it is won back;
- **where the brand lives in the picture**: its product as an object in the world, its logo on that
  object, and the logo's shape as something the heroes use. A logo that appears only on the end
  card is a film about someone else: the first two cuts of the example had exactly that fault;
- what each antagonist stands for, in two words that can be put on screen;
- which of these the video model draws (people, creatures, fights) and which are made exact
  elsewhere: the product and the logo as shots from the `blender-shots` skill, labels and screens
  in the edit. Models redraw logos wrongly, so design the takes to leave room for them (a lens, a
  palm, a blank screen, a clean sky).

## 2b. Shot table, then takes

One row per shot: id, bars, start, length, lyric, what happens in one sentence, who is in it, and
its source: a take, a plate moved in the edit, or a graphic made in the edit. Then group the shots
into takes of 4–6 s by who is in frame and where (`magi-2.md`, "Splitting a sequence into takes").
Mark the few events that must hit a sound; those are placed by hand in the edit.

## 3. Budget before generating

Seconds × the model's rate, plus stills, against `balance`. Decide the retake reserve and keep a
running subtraction in the log. With a balance that cannot be topped up, cover part of the running
time with free material: plates, held frames, comic-ink cards, type.

**Spend the credits on people.** In a four-way test of the same shots (2026-12-04) the user ranked
generated MAGI-2 footage far above drawn cut-out cards and code-built 3D characters: "MAGI2 is still
very much needed for People to have fluid and natural motion". Logos, products, light effects and
hard props are made by code for nothing (three.js in the MV studio, `blender-shots`), so no take is
spent on a shot without a person acting in it.

## 4. Generate silent, one look at a time

`generate_audio: false`. The song is not attached: a song passed as an audio reference does not
come back as the same audio (R), and cut times are set in the edit anyway. After each take:
`scripts/look_at_take.py`, Read the sheet, write the verdict and the real cut times in the log.

## 5. Edit

A frame-by-frame compositor (Python, frames piped to ffmpeg) gives exact control: for each output
frame pick the source frame, never blend two. What made a 47 s cut read as fast and finished:

| Device | How |
|---|---|
| Real cut points | each shot's in-point from the measured cuts, not the asked ones |
| Skip dead time | start a shot where its motion starts; a frozen stretch is cut out, not sped up |
| Speed | 0.9–1.25× by choosing source frames; faster looks wrong on drawn motion |
| Half-bar cuts from one shot | the same shot split in two entries, the second punched in 1.3–1.5× on the face or the hit |
| One-beat teases | two half-second pieces of later shots in the first second, so a person is on screen by 0.5 s |
| Cards | a halftone ink panel from each antagonist's sheet, one beat, before that fight |
| Impact frames | one or two frames black-and-white or inverted on the hit; a 3–4 frame punch-in after it |
| Plates | a still under a continuous push and tilt for the whole shot; a still that stops moving reads as frozen |
| A defeat never animated | each giant's frame graded stone-grey, one or two beats each |
| Frame 0 | a face or the hero image, not a graphic on black: reviewers scored a ring on black 5–6 for hook |
| Punch-ins past 1.3× | upscale the takes 2× locally first (`realesrgan-ncnn-vulkan -n realesr-animevideov3 -s 2` on PNG frames, about 1 s a frame); line art stays sharp at 2× crops |
| A figure drawn wrong in a wide shot | crop it out: split the shot into two tighter framings that each leave the wrong figure outside |
| Role captions | one bold word per character on their close-up ("CLOUD", "EDGE"), on the beat of the line that names them |
| Titles, lyrics, logo | composited; the brand's real logo file, never generated |
| The logo as light inside a take | an additive patch of the logo's mark keyed in the take's own frame fractions (so it follows any crop), with a dark disc under it where the picture is bright; it ends on the take's own cut |
| A screen's point of view | scan lines, a camera id, a time code, an analytics box that types a name, then a tear to dark static and "SIGNAL LOST" |
| Setup and payoff | a wall of nine feeds dying one a frame in the first verse, the same wall coming back before the end |
| Charges | the antagonist's card carries a name and two words ("LOCK-IN", "BLIND SPOTS") |
| Exact inserts | 13-frame Blender shots (`blender-shots` skill) before a drawn hit, over a frame of the drawn footage as backdrop so they sit in the same world |
| End card | the logo over a running shot of the product, dimmed and blurred, not over black |

Run a flash check on every render (no more than 3 flashes in any second, no saturated red) and a
freeze check (`ffmpeg -vf freezedetect=n=0.003:d=0.5`).

**Correctness pass before delivery** (each of these caught something):

- A sheet of the last frame of every shot and the first two of the next: one-frame glitches, a
  simile drawn literally, a tint that reads as a design change.
- Close crops of every hand and face at full size.
- Local speech recognition of the song against the subtitle text (`mlx_whisper --language ja`);
  the recogniser's start times run early, so use it for words, not timing.
- Lyrics in the language's own typeface: Japanese in Hiragino Sans, not a Traditional Chinese cut.
- A reverse angle swaps who is on the left. That is correct continuity; do not flip the shot.
- A QR-like pattern on any prop: test it with OpenCV's `QRCodeDetector`; it must not decode.

## 6. Review

A fresh sub-agent that sees only the rendered file and the timing data scores it (hook,
readability, motion, composition, consistency, generation defects, sync, story) and lists issues
as P0/P1/P2 with edit-only fixes. Three rounds raised this film's weakest scores from 5 to 7–8
with no new footage. Finish with a different brief: a **defect hunt** (stray frames at cuts, heads
cut by bars or crops, drawing defects, text against the lyric file, freezes and black frames, the
logo) over the whole film at 6 frames a second. It found what three critiques had not: two frames
of an ugly generated smear, and a head clipped in a reused frame. A generated "ink smear" can come
out as a brown fibrous blur: look at every smear frame, and drop it for a hard snap if it is ugly.

Ask one reviewer to **tell the story back** before it reads anything about the film. What it cannot
tell back is not in the picture. On the third cut that question found a shot with no stated
meaning (a chained camera: good or bad?) and a payoff with no setup; both were fixed with a label
and a half-second shot.

## 7. Deliver

Record the master's size and SHA-256, and back up the takes and sheets with it: they cannot be
generated again without credits. The Google Drive connector uploads at most about 7 MB a file (a
720p preview at 930 kb/s video fits 47 s); the master goes through Drive for desktop.

`Resource deadlock avoided` from `ls`, `mkdir` or `cp` on a Drive folder is not a Drive fault: the folder is
an un-downloaded placeholder (`ls -lOd` shows `dataless`) and the agent's shell has macOS's
dataless-materialisation policy off. Do the copy in a process that turns it on first: in Python,
`ctypes.CDLL(None).setiopolicy_np(3, 0, 2)`, then `os.makedirs` / `shutil.copyfile` / compare SHA-256.
Restarting Google Drive does not help.
