# Common brief for scene builders (AI course, 值班桌)

Your message names your unit, group, scenes, frame count and scratch folder. This file is the rest.
Course folder: `/Users/novalien0424/Projects/Generate_Video/videos/ai-agent-course` (repo root two
levels up). Python: `/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python`.

## What this is
A Traditional Chinese course on how AI models think, for staff who explain an AI product to
customers. One look (值班桌: the duty desk seen from above): the model writes by setting paper slips
into a reading rail one piece at a time; a candidate board over the rail's open slot shows what
could come next and how likely each is; the chosen piece turns amber and lands. The main session
wrote the script, recorded the narration (the clock) and wrote the storyboard. You build the
picture for one group.

The landing is the course's idiom: every chosen piece lands on the word that says it, quickly and
with weight (13 frames, jolt, two ink ticks). Numbers on the board are measured, quoted exactly and
drawn to scale. A viewer must be able to read everything at phone width.

## Read
- `BRIEF.md`; `TREATMENT.md` in full (palette, type roles, motion language, the Don't list).
- `shared/README.md` in full (folders, commands, the time rule, every component, engine notes).
  The kit sheet `shared/kit/build.py` uses every component once: copy from it; do not redraw what
  the library holds. Its stills are in `shared/kit/stills/`.
- Your unit's `STORYBOARD.md` (your scenes are the requirement; skim the neighbours), `SCRIPT.md`,
  `work/timeline.json` and `work/cues.json` (`frame_local` is the frame inside the scene,
  `frame_group` the frame inside your render).

## Start from
Your project is scaffolded (`<unit>/hf/<group>`, a template `build.py` that prints each scene's
cues). Commands: `scripts/hfgroup.py build|check|review|stills <unit> <group>` (engine
`hyperframes@0.10.21`, always through the script or as `HYPERFRAMES_SKIP_SKILLS=1 npx -y
hyperframes@0.10.21 …`).

## Course rules (on top of your standing rules, the treatment and the README)
- On-screen words and figures are exactly the `code` text in the beat tables; a figure on the
  board equals the measured one in the table, its bar is drawn to that percentage, and the source
  tag is up whenever measured figures are.
- Every beat lands on its cue: `CUE.bNN` (or `W.name` from the take's character times). Never type
  seconds; never type a frame that a cue gives you.
- Amber is the chosen piece only (one at a time); red is stamps and made-up words; grey is 其餘.
- The board appears within 0.3 s of its cut, directly above the slot (`over: R`); its bars ink to
  scale after the labels. The landing travels ≤ about 400 px. Quick runs use `R.drop` (≤ 0.2 s).
- Text is level and still while it is read; only the title card's ticket flips. Nothing a viewer
  must read below y = 900 (soft subtitles) or under the source tag.
- Arrivals come from an edge, from oversize, by print or by drop (the handle's `in`); never a fade
  from nothing or a scale from zero, no hinges, no 3D flips.
- No still picture longer than 2.5 s outside a declared hold (`hold=True`): fill a wait with
  motion that belongs to the idea (the cursor alone does not count).
- Sound events: `G.sfx(...)` for every visible event, then `G.write_sfx()` writes
  `<unit>/work/sfx-events-<group>.json`; effects only where something visibly happens; at most
  about 6 in any 2 s window. Re-export whenever the timeline changes.

## Photos and real footage (episodes 1 on; README §5 "Photos and footage", kit scene k11)
- Pictures come through `P.photos(...)`: lab test pictures from `lab/scenes/oa/`, an episode's made stills from
  `<unit>/stills/` (`src_dir=`). A picture a model was run on carries `AI 生成的測試畫面`; a made illustration
  carries `AI 生成｜示意` and never a figure, box or model answer. The storyboard says which.
- Detector boxes, scores and ranks come from the lab JSON the beat names (`hfkit.detections` / `hfkit.det`), never
  by eye. Draw every box at or over the lowest threshold shown, or say on screen that a subset is shown. The
  source tag names the model that produced the figures (`實測｜RT-DETR v2（公開模型，本機）｜2026-12-09` …).
- Real footage only from `shared/vortex/film/` through `P.footage(file, t_in, t_out, crop)` inside `S.monitor`
  with its plate; never from `shared/vortex/captures/`, never copied by hand. The crop starts at y ≥ 56 (hfkit
  refuses less). If the viewer must read UI text, push in with `M.focus` until it is ≥ 40 px; a highlight is the
  monitor's red ring. Nothing in the UI is redrawn.
- Look at every monitor beat in your stills at full size and report anything that shows a face, a readable
  number plate, the licence banner, a Device ID or MAC column, a LAN IP panel or a browser action label
  ("Click locator…", "Type…"). Do not try to fix the footage yourself: report the file, time and rectangle.

## Composition (from the review of episode 1's groups, 2026-12-09)

- Use the frame. A stretch where everything sits in one band and half the frame is empty for more than about two
  seconds is a fault; so is one small slip alone in an empty frame. When one thing is the subject of a beat, it is
  large and near the middle (a lone sentence slip at 56–60 px, not 40).
- What the voice names on a monitor must be readable there: show the still or clip large, or `M.focus` on the named
  rows (the page's own text at about 28 px or more), with the zh gloss beside it. A monitor about 500 px wide whose
  text is 5 px is decoration, not evidence.
- A red ink ring closes inside the glass around the thing it marks. A ring wider than the glass is clipped and reads
  as two red lines.
- Elements that several groups or episodes share (the funnel and case card: `desk-funnel.js`) come from the library;
  never redraw one in a group.
- `hfgroup.py check --range` fails together with `--caption-zone` ("No --caption-zone seek samples lie within
  --range"): the full check is the gate.
- Rail drops closer than 6 frames overlap the rail's jolt (`gsap_tween_tail`); a `print` wipe clips anything parented
  to the printed element that hangs outside its box (parent tapes outside it); `S.pulse` sets an absolute scale.

## Layout faults the check does not catch (from the review of episodes 4 and 5, 2026-12-10)

Every one of these came back for a fix; look for them in your own stills before you report.

- An object on the desk (`S.blotter`) is wholly inside its inner rim with at least 14 px to spare, or wholly outside
  it; nothing straddles the rim or covers its plates (`桌上`, `上下文`). The same holds for any outlined container: a
  slip, card or option never sits on its border.
- Nothing half-covers text. A card laid over other objects covers them whole, or their words are blanked while it is
  up; a stamp lands beside the characters it judges, never across half of one.
- At rest, and at the end of every push or punch-in, everything keeps at least 40 px from the frame edges (things
  entering or leaving, and a strip meant to run off the frame, excepted). A zoom never pushes text below y = 900 or
  under the source tag.
- The source tag's band (x > 410, y < 110) is empty apart from the tag, with 24 px of air under it; one source tag
  at a time.
- Every mark the storyboard names is drawn and can be seen at phone width (an ink underline is at least 5 px).
- The answer after a guess, and a PEAK statement, is the largest thing in its frame (72 px or more) and near the
  middle, not a 56 px slip in a corner.
- An object shrunk aside as a recap keeps its text at 28 px or more; below that, drop the text or do not shrink it.
- When an action is the point of a beat (a ripple over tiles, a dial notch, a printer printing), the object it
  happens on is large enough to see it happen.
- No frame that is nearly empty, and none with everything crowded into the top half while the rest is bare.
- An object another group also shows is built from the exact call or the geometry your message gives.

- **An underline or mark inside a printed line can be clipped away.** A line revealed with `clipPath: inset(...)` clips its
  children to its own box (line-height 1), so an underline placed below the text never shows, and the check does not
  notice (episode 4 group A: four underlines missing in the film, found only as a 10-second still stretch). Give the
  reveal a negative bottom inset (`inset(0% 0% -40% 0%)`) or parent the mark to the slip, and look at a still taken
  just after every underline, ring and strike: each one must be visible in it.

## Library options to use instead of hand-made fixes (2026-12-10; README §4, §5, §10a)

- A scene that moves the camera calls `S.cam.edges()` at its top, so edge entrances and exits start and end at the
  true frame edge.
- Things that leave together leave with `S.groupOut([...], f, how)`, not one `out` each (those overlap).
- A two-line guess question is `q: "line 1\nline 2"`; never add a line to the card by hand. A dashed (not yet) wheel,
  hatch or hollow slip on a card takes `onPaper: true`; a bracket on a card takes `on: "paper"`.
- A ring, tag or mark parented to a printed `S.sentence` needs `print(f, dur, {unclip: true})`, or it is cut at the
  slip's edge. Medium weight is the class `dk-medium` (face `"medium"` in `Desk.tw`).

## Boundaries
Write only your own `<unit>/hf/<group>`, your sfx-events file and your scratch folder. Do not edit
`shared/`, the scripts, STORYBOARD / SCRIPT / TREATMENT or another group, and never run `build`
or `sync` on another group. A library defect: work around it in your build.py and report it. No
commits, no renders, no skills update, sign-in, cloud render or paid API.

## Report (in addition to your standing report)
`check` result with every warning explained; the review sheets you opened; stills of every
scene's first and last frame and of each board, card and stamp at its settled size; the smallest
text a viewer must read per scene; the sfx event count and the busiest 2 s window; anything in the
library you had to work around.
