# Builder message for one group (fill in and send with the standing brief)

The standing rules are the course kit's `references/builder-brief.md` and `references/library.md`; this message
names the job. One builder per group; builders run in parallel on different groups.

- **Unit and group:** `<unit>` group `<G>` (`<unit>/hf/<G>/`, already made with `hfgroup.py new <unit> <G>`).
- **Scenes:** S__–S__ (`<frames>` frames in the group's render; `work/timeline.json` has every scene's span).
- **Read:** `BRIEF.md`, `TREATMENT.md`, the storyboard rows of your scenes (skim the neighbours), `SCRIPT.md`,
  `work/cues.json`, and the parts about your group of `work/STORYBOARD-NOTES.md` and `work/STORYBOARD-RULINGS.md`
  (a ruling wins over a note).
- **Shared frames:** the frame this group shares with the group before it (its last frame = your first) is built
  with this exact call: `…` (copy the earlier group's code, not its description), or "hard cut" where the
  storyboard names one. The same for the group after.
- **Objects another group also shows** and the exact call or geometry for each: `…`.
- **Film kit:** none / you are the film-kit builder (write `hf/filmkit.py`, `FILMKIT.md` and `FILMKIT.ready`
  first, then group A) / the film has a film kit (start when `hf/FILMKIT.ready` exists; read `hf/FILMKIT.md`).
  The brief's section "The film kit" says what each means.
- **Earlier build to reuse:** the folder of an earlier film's group that built the same picture, if any: `...`.
- **Pictures and footage:** the files, crops and labels the storyboard names: `…`.
- **Key beats** for `KEY` (at most 3 per scene file, the PEAK first): `…`.
- **Known library limits** to work around: `…`.
- **Write only** your `hf/<G>/build.py` (and files it generates), `work/sfx-events-<G>.json` and your scratch folder
  `…`. No renders, no commits, no paid service.
- **Report:** the check result with every warning explained; the `frame use:` line, each flag fixed or explained; the review sheets you opened; stills of every scene's
  first and last frame and of each board, card and stamp at its settled size; the seam RMSE at each boundary (or
  "hard cut"); the smallest text a viewer must read per scene; the sfx event count and the busiest 2 s window;
  anything in the library or the film kit you had to work around.
