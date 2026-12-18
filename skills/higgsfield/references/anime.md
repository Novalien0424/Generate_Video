# A 2D anime look from generated video

Tags: **D** documented with an example, **R** a named user's report, **M** measured on this account. Most anime evidence is on other models (mainly
Seedance); each line says so. The look is decided by pictures more than by words: on MAGI-2 "the
style lives in the reference sheets" (R), and in Frames mode the first frame decides it.

## Sheets and keyframes

1. **Style frame first**: one finished picture that fixes line weight, shading tones, palette and
   background treatment. Everything later attaches it or is edited from it.
2. **Character sheet per character**: `get_preset_instructions /character-sheet` (drawn route,
   Anime: `seedream_5_5`, 2K, 16:9; humanoids and creatures have their own texts). Plain ground,
   front + three-quarter + back + face. One hue that belongs to the character.
3. **More than one angle.** A single reference makes image models repeat its pose (R).
4. **Location plates** with nobody in them, reused (D).
5. **Keyframes** by editing: attach the sheet(s) and the plate to the image model and ask for the
   shot's first picture at 16:9. Regenerating a still is far cheaper than fixing a video (D).
6. Optional and stronger: a 4–6 s **turnaround video** of each character on grey, used as a video
   reference instead of the sheet (D demo, R).

Look at every picture before it is used: one character, right outfit, right number of fingers,
no stray text, nothing that reads as an existing franchise.

## Words that keep it drawn

Positive look line, used verbatim in every prompt of the film (shown working on MAGI-2 by an anime
creator, R):

> modern Japanese theatrical 2D animation, flat hand-drawn cel animation, sharp even line work,
> deep blacks, three-tone cel shading, hard rim light, painted background

then at the end a short exclusion: "not 3D, not photoreal, not game CG; no text, no logos, no
watermark, no extra people". Sand's own anime sample adds "Strictly maintain the 2D Japanese anime
aesthetic; do not shift to 3D CGI" (D, preview model).

Write motion as cause and effect ("she plants the left foot, the coat swings past and settles one
beat late"), not as adjectives (R).

## Timing that reads as animation

MAGI-2's admitted fault is over-smooth 2D motion in medium and wide shots (D). No prompt fix is
published. In order of evidence:

1. **Finish on twos in post.** Generate at the native 25 fps, then hold frames so there are 12.5
   drawings a second, and conform to the delivery rate afterwards. Shown on another video model; generating
   natively at 12 fps broke mouth shapes (R). ffmpeg: `fps=12.5` then `fps=30` duplicates frames
   unevenly (2-3-2-3); check a fast shot, and keep camera-only moves (pans over a still world) at
   full rate when the stepping looks like a fault.
2. **Prompt the holds**: one moving element per range and an explicit full stop ("turns in one
   sharp move and stops; holds completely still for the last second, only the coat hem moves") (R).
3. **Snap and hold wording**: "snappy key poses, no drifting in-betweens", "animated on twos";
   untested on MAGI-2, used without a comparison on Seedance (R).
4. Prefer close and medium-close framings for character acting; give wides to effects, vehicles,
   environments and silhouettes.

## Effects

- Named devices work on MAGI-2: impact frames, ink smears, speed lines, energy auras (R).
- Scope each to one moment: "at the moment of contact, one black-and-white impact frame with
  radial speed lines, then straight back to colour. Speed lines appear only in this shot" (R, Seedance).
- Smears: "only at the speed peak, one or two opaque ink smear drawings, then clean drawings; no
  semi-transparent afterimages" (R, MAGI-2).
- The fastest beat gets its own time range and a simple camera (D).
- Flash safety is the editor's job: at most 3 flashes in any second, no saturated red flashes.
  Impact frames can also be made in the edit (invert, threshold, 1–2 frames), which is controllable.

## Mixed rendering styles in one film

A film can change rendering mode per shot (flat pop 2D, comic ink with halftone, white ink on
black, toon-shaded 3D). Give each mode its own style frame and its own look line, keep character
sheets the same, and change mode on a cut, not inside a shot.

## Measured on this account (2026-12-02)

- The verbatim look line above plus Seedream anime sheets gave clean flat cel animation in all nine
  MAGI-2 takes; nothing drifted to 3D, with or without the "not 3D" line.
- Halftone "villain cards" made in the edit from a sheet's face panel (paper ground, black
  spotting, dot screen, one hue, speed lines) read as part of the film and cost nothing: one per
  antagonist, one beat each, placed before that character's fight.
- A frame graded nearly grey reads as "turned to stone"; held one or two beats each it tells a
  defeat that was never animated.
- Finishing on twos in post was not needed for close-ups (they arrive on twos) and was left off
  for wides: stepping a wide chase made it look slower, not more drawn.
