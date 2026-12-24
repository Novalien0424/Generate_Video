# Standing brief for group builders

Your message (made from `templates/briefs/builder-map.md`) names the unit, group, scenes, frame count, shared frames
and scratch folder. This file is the rest. Paths are relative to the course folder; `<kit>` is the course-kit skill.

## Contents

What this is · Read · Start from · Rules · Photos and footage · Composition · Layout faults the check does not
catch · Library options instead of hand-made fixes · Code and shared frames · The film kit · Boundaries · Report

## What this is

A narrated course film whose pictures are drawn by code in one look, the duty desk seen from above (值班桌): paper
slips, cards, boards, stamps and hardware on a dark green mat, read the way a person would read them on a desk. The
director wrote the script, recorded the narration (the clock) and wrote the storyboard. You build the picture for
one group of two or three scenes.

Every chosen thing lands on the word that says it, quickly and with weight (13 frames, a jolt, two ink ticks).
Numbers on screen are measured, quoted exactly and drawn to scale. A viewer must be able to read everything at
phone width.

## Read

- The course's `BRIEF.md` and `TREATMENT.md` in full (palette, type roles, motion language, the Don't list).
- `<kit>/references/library.md` in full (folders, commands, the time rule, every component, engine notes). The kit
  sheet `<kit>/kit/build.py` uses the components: copy from it; do not redraw what the library holds. Build it with
  `hfgroup.py kit` to see its stills.
- Your unit's `STORYBOARD.md` (your scenes are the requirement; skim the neighbours; its "Conventions for this
  film" and "Recurring elements" bind you), `SCRIPT.md`, `work/timeline.json` and `work/cues.json` (`frame_local`
  is the frame inside the scene, `frame_group` the frame inside your render).
- The parts about your group of `work/STORYBOARD-NOTES.md` (the storyboard writer's notes) and
  `work/STORYBOARD-RULINGS.md` (the director's rulings on them), when they exist. A ruling wins over a note and
  over the storyboard; the storyboard wins over your own taste.
- `<unit>/hf/FILMKIT.md` when your message says the film has a film kit (below).
- Where an earlier film already built the same picture (your message names its folder), that `build.py`: reuse its
  construction for the beats that still match; the new storyboard wins wherever they differ.

## Start from

Your project is scaffolded (`<unit>/hf/<group>`, a template `build.py` that prints each scene's cues). Commands:
`<kit>/scripts/hfgroup.py build|check|review|stills <unit> <group>` (the engine pinned in course.json, always
through the script or as `HYPERFRAMES_SKIP_SKILLS=1 npx -y <engine> …`).

## Rules (on top of the treatment and the library manual)

- On-screen words and figures are exactly the `code` text in the beat tables; a figure on a board equals the
  measured one, its bar is drawn to that percentage, and the source tag is up whenever measured figures are.
- Every beat lands on its cue: `CUE.bNN` (or `W.name` from the take's character times). Never type seconds; never
  type a frame that a cue gives you.
- Amber is the chosen thing only (one at a time); red is stamps and made-up words; grey is 其餘.
- A board appears within 0.3 s of its cut, directly above the slot (`over: R`); its bars ink to scale after the
  labels. A landing travels at most about 400 px. Quick runs use `R.drop` (at most 0.2 s).
- Text is level and still while it is read; only the title card's ticket flips. Nothing a viewer must read below
  y = 900 (the caption band) or under the source tag.
- Arrivals come from an edge, from oversize, by print or by drop (the handle's `in`); never a fade from nothing or
  a scale from zero, no hinges, no 3D flips.
- An arrival from oversize is largest on its first frame, and the check does not look there. For a wide plate
  near a frame edge, or an answer that nearly fills its slot, take a still of that first frame: every character
  sits inside the frame and inside its container. If not, pass a smaller `scale` (or ask the file's owner for
  one); do not clip it.
- No still picture longer than 2.5 s outside a declared hold (`hold=True`): fill a wait with motion that belongs
  to the idea (the cursor alone does not count).
- Sound events: `G.sfx(...)` for every visible event, then `G.write_sfx()` writes
  `<unit>/work/sfx-events-<group>.json`; effects only where something visibly happens; at most about 6 in any 2 s
  window. Re-export whenever the timeline changes.

## Photos and footage

- Pictures come through `P.photos(...)` from the course's photos folder (course.json `media.photos_dir`) or a
  folder the storyboard names (`src_dir=`). A picture a model was run on carries the course's test-picture label;
  a made illustration carries an illustration label and never a figure, box or model answer. The storyboard says
  which.
- Detector boxes, scores and ranks come from the record the beat names (`hfkit.detections` / `hfkit.det`), never by
  eye. Draw every box at or over the lowest threshold shown, or say on screen that a subset is shown. The source
  tag names the model that produced the figures.
- Real footage only from the course's footage folder through `P.footage(file, t_in, t_out, crop)` inside
  `S.monitor` with its plate; never copied by hand. The crop starts at y >= course.json `media.top_crop` (hfkit
  refuses less). If the viewer must read UI text, push in with `M.focus` until it is at least 40 px; a highlight is
  the monitor's red ring. Nothing in the UI is redrawn.
- Look at every monitor beat in your stills at full size and report anything that shows a face, a readable number
  plate, a licence banner, a device id or MAC column, a LAN address or a browser automation label. Do not fix the
  footage yourself: report the file, time and rectangle.

## Composition

- Use the frame. A stretch where everything sits in one band and half the frame is empty for more than about two
  seconds is a fault; so is one small slip alone in an empty frame. When one thing is the subject of a beat, it is
  large and near the middle (a lone sentence slip at 56–60 px, not 40).
- `hfgroup.py review` ends with a `frame use:` line, measured on your cue frames. `top-heavy` = for 4 s or more
  nothing is drawn below y = 700; `light-low` = something is, but under 8 % of the drawn content sits in the bottom
  third (a lone tag over bare mat); `small` = everything fits in a box under a quarter of the usable area (y 70–900).
  It names the beats, group frames and the box the content fills. Fix a flag before you hand over (enlarge or lower the
  subject, bring the next object in earlier), or say in your report why that stretch is right. `ok` is not a pass on
  composition: it sees cue frames only, not one-sided or badly balanced ones.
- The check does not see composition, and groups tend to come back top-heavy: cards and plates in the top half
  with bare mat under them for many seconds. In any stretch longer than about 3 s the content is centred
  vertically (roughly y 150 to 930) and uses the width; the lower third is never bare while the top is crowded.
- Size for the frame, not for the minimum: the main card or plate of a beat is at least half the frame wide; text
  a viewer must read is 52 px or more where it fits (40 px is the floor for quotes and tags, not the target; a
  smaller size only in a recap of text the viewer already read large); UI text on a monitor's glass 24 px or more,
  or punch in on the line that matters. A picture the viewer must inspect (a photo, a still, tiles) keeps the size
  floor the storyboard or your message gives it.
- Never a small picture alone in a mostly empty board: show where the coming elements will stand as dashed slots,
  or land the first element centred and move it aside when the next one arrives.
- A board is never bare at a cue for more than a few frames: overlap the exit of one picture with the entry of the
  next.
- When an element leaves, the rest re-centres (a slide on the next cue) rather than staying parked in a corner.
  Read your cue sheet for all of this before you hand over.
- What the voice names on a monitor must be readable there: show the still or clip large, or `M.focus` on the named
  rows (the page's own text at about 28 px or more), with the zh gloss beside it. A monitor about 500 px wide whose
  text is 5 px is decoration, not evidence.
- A red ink ring closes inside the glass around the thing it marks. A ring wider than the glass is clipped and reads
  as two red lines.
- Elements that several groups or films share (the funnel and case card, the duty room) come from the library;
  never redraw one in a group.
- `hfgroup.py check --range` fails together with `--caption-zone` ("No --caption-zone seek samples lie within
  --range"): the full check is the gate.
- Rail drops closer than 6 frames overlap the rail's jolt (`gsap_tween_tail`); a `print` wipe clips anything parented
  to the printed element that hangs outside its box (parent tapes outside it); `S.pulse` sets an absolute scale.

## Layout faults the check does not catch

Every one of these came back for a fix on the first course; look for them in your own stills before you report.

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
- **An underline or mark inside a printed line can be clipped away.** A line revealed with `clipPath: inset(...)`
  clips its children to its own box (line-height 1), so an underline placed below the text never shows, and the
  check does not notice (on the first course, four underlines went missing and were found only as a 10-second still
  stretch). Give the reveal a negative bottom inset (`inset(0% 0% -40% 0%)`) or parent the mark to the slip, and look
  at a still taken just after every underline, ring and strike: each one must be visible in it.

## Library options instead of hand-made fixes

- A scene that moves the camera calls `S.cam.edges()` at its top, so edge entrances and exits start and end at the
  true frame edge.
- Things that leave together leave with `S.groupOut([...], f, how)`, not one `out` each (those overlap).
- A two-line guess question is `q: "line 1\nline 2"`; never add a line to the card by hand. A dashed (not yet) wheel,
  hatch or hollow slip on a card takes `onPaper: true`; a bracket on a card takes `on: "paper"`.
- A ring, tag or mark parented to a printed `S.sentence` needs `print(f, dur, {unclip: true})`, or it is cut at the
  slip's edge. Medium weight is the class `dk-medium` (face `"medium"` in `Desk.tw`).
- The parts listed in library.md section 14 (page plate, bars to scale, outlines, chat thread, stage table, timeline,
  ladder and more) replace hand-made versions.

## Code and shared frames

- Code and tokens read character for character. JetBrains Mono's ligatures draw `<|` and `|>` as triangles and `!=`
  as `≠`, and the check does not notice. Turn them off for your group's mono text
  (`font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0` on the scene roots) and look at a still
  of every line that holds `<|`, `|>`, `!=`, `->`, `=>`, `>=`, `<=`, `==` or `www`.
- A frame two groups share at a cut (the last frame of one, the first of the next) is built from one function with
  the exact same call in both groups; the later group copies the earlier group's code, not its description. In a
  film with a kit, that function is one kit call both groups make.
- Measure each seam, do not judge it by eye. Take stills of your group's frame 0 and of its true last frame
  (`frames - 1`; `hfgroup.py stills` names them `<G>-fNNNN.png`) and report the RMSE between each and the
  neighbour's still on the other side of the cut: `magick compare -metric RMSE mine.png theirs.png null:` (the
  figure in brackets runs 0 to 1). Where the storyboard says the next group opens on the previous picture it is
  near 0. A boundary the storyboard names a hard cut is not matched. When the neighbour has no still yet, say so.

## The film kit

The groups of one film are built by different builders at the same time. Without a shared source each redraws the
film's recurring new elements (a strip, a card, an outline, a tag) a little differently, and the film changes look
at every group boundary. So, when the storyboard has new elements that more than one group shows:

- **The film-kit builder** (your message says so; you also build group A). Before your own scenes, read the whole
  storyboard's "Recurring elements", "Conventions" and every beat table, and list every element the library lacks
  that appears in more than one group, and every picture that stands on both sides of a group boundary. Write them
  once in `<unit>/hf/filmkit.py`: a Python module holding one JavaScript source string `FILMKIT_JS` that defines
  a namespace `FK` (functions with explicit positions, sizes and options, the library's conventions: explicit
  frames, no typed seconds), and the Python helper a `build.py` needs to include it (for example one that writes
  `assets/filmkit.js` into a project and returns the script tag). Write `<unit>/hf/FILMKIT.md`: per function its
  signature, options, the storyboard elements it draws, the geometry other groups must match (positions of things
  that persist across a boundary) and one usage example. Give that geometry as the call, or a kit function that
  returns it, never as typed coordinates: a number in the notes drifts from what the function computes. Prove each
  function in your group, or in a small extra composition of your project where your group does not use it, at
  every size the storyboard uses it, one still per size, in `<unit>/hf/A/stills/filmkit-*.png`. Look in those
  stills for the faults kits have shown: a helper that ignores its own default position, a handle method whose
  name clashes with its geometry fields, a mark drawn over the text it points at, ink with too little contrast on
  the mat, an arrow whose first frame shows only its head. As soon as `filmkit.py` and `FILMKIT.md` are usable, before group A is
  finished, write the empty file `<unit>/hf/FILMKIT.ready`; after that never change a function's signature or
  geometry (add, do not alter). Then build group A with the kit.
- **Every other builder** of that film starts only when `FILMKIT.ready` exists. Read `FILMKIT.md` first, include
  `filmkit.py` the way it says, and draw every element it covers with it, without redrawing or restyling it. What
  the kit lacks and you need in more than one place goes in your `build.py` and your report; a kit function that is
  wrong for your scene is worked around in your group and reported (the function, what it does wrong, your
  workaround), never edited. The director sends the report to the kit's author, so every group gets the fix.
  Mark a workaround in the code with the word `workaround` and the function's name, so it can be found and removed
  when the function is fixed: a workaround left in after the fix can itself become the fault.

## Boundaries

Write only your own `<unit>/hf/<group>` (the film-kit builder also `<unit>/hf/filmkit.py`, `FILMKIT.md` and
`FILMKIT.ready`), your sfx-events file and your scratch folder. Do not edit the kit, the scripts, STORYBOARD /
SCRIPT / TREATMENT, the notes or rulings, the film kit (unless you are its builder) or another group, and never run
`build` or `sync` on another group. A library defect: work around it in your build.py and report it. No commits,
no renders, no skills update, sign-in, cloud render or paid API.

Several builders work at the same time. Keep every helper you write (a stills loop, a measuring script) inside your
own group folder, never in a shared scratch folder: one builder's `st.sh` there was replaced by another's and wrote
stills of the wrong group into a neighbour's `stills/`. Judge a layout only from stills you took after your last build.

When the launch message or a later one asks for a hold (a timing run needs a quiet machine until a stated time),
start no build, check or stills before that time, and do not leave one chained behind a wait in the background:
a chained build started inside a hold and voided the timings it ran beside. Read and write code meanwhile, and run
one build or check at a time afterwards.

## Report

The group is done only when `check` prints `ok: True`: the film's render stops on `ok: False`, and some warnings
make it false with 0 errors (`rotation_pivot_drift` is one: an element that still carries a rotation while the board
under it moves away). Fix the cause, or, where the check is wrong for a reason you can state, opt the element out
(`Desk.allow(el, "allow-orbit")`) and report it. A warning that leaves `ok: True` may be explained and left.

`check` result with every warning explained; the review sheets you opened; stills of every scene's first and last
frame and of each board, card and stamp at its settled size; the seam RMSE at each boundary (or "hard cut"); the
smallest text a viewer must read per scene; the sfx
event count and the busiest 2 s window; anything in the library you had to work around; every place you departed
from the storyboard and why. The film-kit builder adds the kit's functions, the time `FILMKIT.ready` was written,
and its stills; every builder of a film with a kit adds what it needed that the kit lacks.

Several builders can work on one Mac at once: `hfgroup.py` lets four engine runs (check, stills, review, render)
go at a time and makes the rest wait (`HFGROUP_SLOTS`, 0 for no limit). A run that prints "all 4 engine slots are
busy, waiting" is queued, not stuck: do not kill it and do not change `HFGROUP_SLOTS`; stop only processes you
started. A check that still dies with `check_runtime_failure` or "Browser process did not exit" is the machine, not
the build: run it again later.
