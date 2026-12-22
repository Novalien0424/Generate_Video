# Standing brief for group builders

Your message (made from `templates/briefs/builder-map.md`) names the unit, group, scenes, frame count, shared frames
and scratch folder. This file is the rest. Paths are relative to the course folder; `<kit>` is the course-kit skill.

## Contents

What this is · Read · Start from · Rules · Photos and footage · Composition · Layout faults the check does not
catch · Library options instead of hand-made fixes · Code and shared frames · Boundaries · Report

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
- Your unit's `STORYBOARD.md` (your scenes are the requirement; skim the neighbours), `SCRIPT.md`,
  `work/timeline.json` and `work/cues.json` (`frame_local` is the frame inside the scene, `frame_group` the frame
  inside your render).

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
  the exact same call in both groups; the later group copies the earlier group's code, not its description.

## Boundaries

Write only your own `<unit>/hf/<group>`, your sfx-events file and your scratch folder. Do not edit the kit, the
scripts, STORYBOARD / SCRIPT / TREATMENT or another group, and never run `build` or `sync` on another group. A
library defect: work around it in your build.py and report it. No commits, no renders, no skills update, sign-in,
cloud render or paid API.

## Report

`check` result with every warning explained; the review sheets you opened; stills of every scene's first and last
frame and of each board, card and stamp at its settled size; the smallest text a viewer must read per scene; the sfx
event count and the busiest 2 s window; anything in the library you had to work around.

Several builders can work on one Mac at once: `hfgroup.py` lets four engine runs (check, stills, review, render)
go at a time and makes the rest wait (`HFGROUP_SLOTS`, 0 for no limit). A check that still dies with
`check_runtime_failure` or "Browser process did not exit" is the machine, not the build: run it again later.
