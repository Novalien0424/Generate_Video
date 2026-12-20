# Task 2 — the whole film

Read `BUILD.md` first. It applies in full.

Your build folder holds an earlier build of scenes S02a, S02b and S02c, made from the same
BUILD.md by a builder with no memory of this task: read its code before you add to it, keep
what is good and rework what is not. `NOTES-1.md` in the same folder is a reviewer's notes on
those three scenes, word for word. Act on every P0 and P1 note, and on P2 notes where that is
cheap. Where you think a note is wrong, say so in your report and leave the picture as it is.
A note about one scene usually names a habit: carry the fix through the whole film.

## Known about the inputs since Task 1 (the same for every builder)

- Still -17 has the product's PLAYBACK hover on card 4: the capture pointer was parked there.
  Cards 3 and 4 with no hover are in still -18 at the same size, 278 page px higher (card 3
  at `[146, 357, 570, 244]`, card 4 at `[738, 357, 570, 244]`). Wherever those cards are on
  screen with no pointer on them, take their pixels from -18.
- Take -09 and stills -18 and -19 come from a search run ten minutes after still -17: their
  range chip reads `2026/11/19 23:50:00 ~ 2026/12/19 23:50:00`, still -17's reads `23:40:00`.
  Either reading may be shown; one shot shows one reading.
- The treatment's label role lists a "Product screen · date" mark. The storyboard does not use
  it: do not add one. Country names are in the label face, as the storyboard says.
- STORYBOARD.md, scene S02b, rows 2 and 3 were rewritten after Task 1: a country label on
  each of the four cards, and a camera move to `Relevance`. The Task 1 build follows the old
  rows; build the new ones.
- Label role, ruling: 34–40 px. Where a wide shot cannot make a named thing readable at
  390 px wide, a closer shot of it just before or after carries the read; say in your report
  which shot does.

Build all 17 scenes of `STORYBOARD.md`, S01 to S07, in the one composition, each scene at its
span in `work/cues.json`, frame 0 to frame 7079.

Order that has worked: first the pieces every scene shares, then the film in order, looking at
each scene's sheets before starting the next. The film is one piece: the same pointer, the same
label, the same camera manners from the first scene to the last, and the motif drawn three
times only (TREATMENT.md).

Done: the composition renders with BUILD.md's delivery command; the strict check passes or
each remaining warning is explained; snapshot sheets of every scene exist in your build folder
and you have looked at them all, including frames inside each move, the first two frames of
every scene, and each scene at 390 px wide; every beat of the storyboard is either on screen at
its cue or named in your report.
