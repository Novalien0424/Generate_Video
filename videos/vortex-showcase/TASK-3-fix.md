# Task 3 — the fix round

Read `BUILD.md` first. It applies in full, and so does everything in `TASK-2-full.md`
("Known about the inputs" included).

Your build folder holds the whole film, built from the same BUILD.md by a builder with no
memory of this task. `NOTES-2.md` in the same folder is an independent reviewer's notes on the
rendered film, word for word; the reviewer saw frames of the render, not the code. This is the
only fix round: the film is judged as it stands when you hand back.

## Changed in the shared inputs since Task 2 (the same for every builder)

`STORYBOARD.md` and `work/cues.json` were corrected where the storyboard itself was at fault.
Build these rows as they now read; where a note in NOTES-2.md and a row below disagree, the
row wins.

- **S01 row 1:** the opening frame is a close framing that reaches all four frame edges; the
  drift can be seen.
- **S03a row 1, S06b row 1, S07 row 1:** their cue is now the scene's first frame, so no scene
  opens on empty canvas. **S06b row 5:** the source line arrives 0.6 s after "under two
  minutes".
- **S04b rows 4 and 5, S04c rows 1 and 2:** the camera list is shown as captured with no click
  marks on its rows; the search click is on "you choose" (frame 3810); `3 Results`, the chips
  and the three cards then hold in one settled shot through "Five minutes on"; the push to the
  third card comes on S04c row 2.
- **S04d rows 1 and 2:** still -32 is the Attribute panel with nothing chosen, -33 with red
  and Backpack chosen. Click marks go on -32, then one cut to -33. A state between the two is
  not shown, and no state is assembled from parts of two stills.
- Ruling for the whole film: a click mark is shown only where a captured before and after
  exist; a hover or chosen state is never copied from one card or control onto another.

## The notes

- Act on every P0 and P1 note, and on P2 notes where that is cheap. Take them in the notes'
  order of priority.
- Where you think a note is wrong, or a fix would break something the storyboard or the
  treatment decides, say so in your report and leave the picture as it is.
- The notes' "Keep" list names what must come through this round unchanged.
- A fix moves what sits beside it. After each fix, look at the frames around it (the cue
  before, the cue after, the first two frames of the scene) before going on.
- Do not rebuild what the notes do not fault.

Done: the composition renders with BUILD.md's delivery command; the strict check passes or
each remaining warning is explained; you have looked at new sheets of every scene you touched
and its neighbours, at full size and at 390 px wide; your report lists each note by its number
with one of: fixed (and the frame to look at), not fixed (and why), disagreed (and why).
