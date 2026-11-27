# Roles and handoff — the main session directs, an Opus sub-agent builds (user rule)

Contents: roles · §1 order of work · §2 the animation map · §3 the implementer brief ·
§4 accepting work · §5 what a run costs · §6 several builders at once

The main Claude Code session (the user's top model) owns the words and the direction: brief,
script, facts, voice direction, treatment, the storyboard with its animation map, review verdicts
and delivery. Frame code is written by `video-implementer` sub-agents.
This split exists because a build agent that also decides what to show drifts from the script,
and a director who also writes every tween runs out of context on a long film.

| Work | Who |
|---|---|
| Brief, SCRIPT.md, FACTS.md, de-AI pass, approval | main session |
| Voice: emotion map, batch, every paid call (ElevenLabs), take QA decisions | main session; agents never call a paid API |
| TREATMENT.md; choosing among look tests | main session (an implementer builds the looks) |
| Project scaffold, shared library, timeline/cue builder, fonts | first `video-implementer` brief |
| Shared kit: recurring objects, characters and cards, with a stills sheet | one `video-implementer`, before the fan-out |
| STORYBOARD.md + animation map (§2) | main session |
| Chapter / scene builds, their `check` and snapshot sheets | `video-implementer`, one per chapter |
| Every render, the freeze scan, join → sound → compose → verify | the project's scripts, chained in one background shell job started by the main session; no agent waits on them |
| Checks whose output has to be read (voice QA, reproductions, review packs) | `tester` (reports facts only) |
| Review | a fresh sub-agent with no model override (it inherits the main model) scores the stills; the main session reads the stills itself and decides |
| Deliver, tidy | main session |

Spawn `video-implementer`. Its model and effort are set in `.claude/agents/video-implementer.md`
and stated nowhere else (a sub-agent on another model does not inherit the session's level;
aliases only, never a versioned model id). The user chose high after six xhigh builders stopped
on the weekly limit. Effort is not the main cost: from xhigh to high the builders' output fell
17 % while their turns and input stayed the same (§5). Compare one scene at two levels before
changing it.

## 1. Order of work (explainer)

1. Script + facts approved → final voice generated, measured and placed → `work/timeline.json`
   with each section's frames, `clean_text` and per-character times (`elevenlabs-v4`).
   The voice is final before any cue gets a time: a retake moves every cue after it. After a
   review re-voice, rebuild the timeline (keep the old file) and only the part with that scene.
2. TREATMENT.md and the chosen look.
3. The main session writes STORYBOARD.md with the animation map, one section per scene.
4. Brief 1 (one implementer): scaffold, shared library, cue builder and the first chapter. Look at
   its stills before fanning out; conventions set here are copied by every later chapter.
   Later units of a series: objects that recur go into the shared kit first, so parallel
   builders draw the same thing. Show that a kit change leaves delivered parts unchanged
   (re-snapshot a sample of their frames; pixel difference 0).
5. Remaining parts in parallel, all started in one message (a second wave nearly doubles the
   wall time). One builder per part of at most three scenes, about two minutes (§5).
6. Per part: when the builder hands back, start its delivery-quality render and freeze scan
   (review.md §1) in the background and read its sheets meanwhile → one fix list covering both
   → render and scan again → join, sound, compose, verify → review. Re-render only what
   changed. Who gets the fix list: §5.
7. A series: prefer one unit per session, starting the next from PROGRESS.md in a fresh
   session. Two units in one director session share the builders' wall time, but the director
   re-reads both units on every turn.

Reference implementations (copy and adapt; promote a script into this skill only after a second
film uses it unchanged):
- `videos/ai-collab-course-v5/scripts/`: one project per chapter, 13 minutes. `timeline.py`,
  `film_lib.py` + `scenes.py`, `check_all.sh`, `render_all.sh`, `join_chapters.sh`, `review_pack.py`.
- `videos/cloud-course/scripts/` + `shared/`: a series with a shared kit. `timeline.py` (groups,
  scenes inserted into a finished film without re-rendering the rest), `hfgroup.py`
  (build / check / review / stills / render per group), `deliver.py` (render, stream-copy join,
  compose, verify), `sound.py` (code-made bed and effects from the builders' event files).

## 2. The animation map (what the main session hands over)

STORYBOARD.md follows HyperFrames' `storyboard-format.md` (frontmatter `mode: autonomous`; one
`## Scene` heading per script scene; `reads` and `sound` keys), plus a beat table. It says what
the viewer sees, when, and why. It does not contain selectors, coordinates or tween code: those are
the implementer's craft.

```markdown
## Scene S07 — 補上背景
- chapter: 2
- span: from work/timeline.json (never typed here)
- idiom: chat → focus   (TREATMENT.md §Section idioms)
- purpose: the viewer sees that one sentence leaves three slots empty
- reads: the prompt appears; then each empty slot is named; then the count "3"
- hold: after 「任何資料」 until the scene ends (declared)
- transition_in: cut on S06's push
- sound: tick per chip; nothing on the hold

| # | cue (exact words from NARRATION) | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「只給了一句話」 | prompt bubble | types in as one line | mask reveal / stays | — |
| 2 | 「沒有對象」 | slot 對象 | outlines, stays hollow | from the top edge / dims on beat 3 | — |
| 3 | 「任何資料」 | counter | counts 0→3, signal colour | scale from oversize / holds | slow push 1.00→1.04 |
```

Rules for writing it:

- **Cues are quoted narration, not seconds.** The cue builder finds each quote in the section's
  `clean_text` and writes `work/cues.json` (`id`, `scene`, `text`, `t`, `frame`). A quote that is
  missing or ambiguous is an error to fix in the map, never a guessed time. Quote enough words to be
  unique inside the scene.
- **Land on the word.** A move finishes as its word starts: start = word time − move length
  (0.1–0.3 s for most moves; a hard hit is a 0-frame `set` on the word). A name (a label, a term,
  a logo) lands on the word that says it; if the cue quote starts earlier, the lead-in takes the
  cue and the name waits for its word.
- **Reveal across the scene.** Each element arrives when the voice names it; everything on screen
  in the first quarter and then frozen reads as a slideshow. Aim for a change with every clause.
  The measured gate is no still picture for more than 2.5 s outside a declared hold (review.md
  §1); a hold longer than ~2 s gets a slow push.
- **Hold a new name.** A scene that ends on a newly introduced term keeps it readable for at
  least 1.2 s after the last word (a scene pad in the script), or the cut eats it.
- **One read at a time**, in the order of `reads`; on-screen text ≤ 8 Chinese characters per beat
  and never a second copy of the narration. One treatment goes stale after ~6 s: change the
  treatment, never slow the tweens.
- **Say the purpose.** One line per scene on what the viewer must understand lets the implementer
  make the small calls the map does not cover.
- **Mark the peaks.** A line the voice turns on (elevenlabs-v4 emotion map) gets a visible answer:
  a character's reaction, the signature move, a camera punctuation. Baseline lines stay calm.
- **Plan the fun.** Each chapter carries at least one beat that exists to delight: a visual joke,
  an unexpected reveal, the motif doing something playful. Put it on a narration peak or right
  after a dense stretch, keep it true to the facts, and say in the map what should make the viewer
  smile so the implementer can build toward it.
- **Parts start finished.** The first frame of each separately rendered part, and of each scene
  entered by a hard cut, is a complete picture. Seams between parts are hard cuts, so parts
  join by stream copy.
- **Counts agree.** A number on screen, the things it counts in the frame and the number being
  spoken match (a sheet read 6 over seven boxes while the voice said three). A bar or area that
  stands for a quantity is drawn to scale, or the change of scale is drawn too (a second bar
  that opens up one cell): "seven hours" filling a third of a bar labelled one month was a P0.
  A figure appears only when the frame shows the state that gives it.
- Narration, on-screen wording, facts and the treatment are fixed inputs. A beat that cannot be
  built as written comes back as a question, not as a silent change.

## 3. The implementer brief

The agent file carries the standing rules, so a brief holds only what is specific:

```
Goal: build chapter <N> (scenes S..–S..) of videos/<slug> to the animation map. Done = `check`
passes with --strict and the snapshot sheets exist.
Read: videos/<slug>/BRIEF.md, TREATMENT.md, STORYBOARD.md (your scenes), work/timeline.json,
work/cues.json, the shared library's doc (not its source), one short scene file as the example,
and, on a film without its own conventions file, <the engine reference section> and
skills/opus-video-pipeline/references/project-contract.md.
Write only: videos/<slug>/hf/ch<NN>/ (+ scripts/scenes_<NN>.py if scenes are generated).
Scratch: <scratchpad>/<part>/ (yours alone).
Engine pin: hyperframes@<pin from BRIEF.md>.
Already decided / ruled out: <e.g. captions are burned at compose, keep the band clear; no
registry blocks; fonts are subset in hf/shared/fonts>.
Avoid by name: <TREATMENT.md's Don't list, plus what earlier chapters' reviews caught>.
Report: as the agent file lists, plus <anything specific>.
```

With two or more builders, write the part they share once as a file in the project (what the film
is, the read list, rules, checks, report) and send each builder a few lines: its part, its frame
count, its scratch folder, and that file's path. Briefs stay identical and the main session does
not retype them. Keep the read list to what the part needs: every file is read by every builder.
Do not have the implementer render, call TTS, fetch music or review its own look.

## 4. Accepting work

- Read the snapshot sheets (they are images) before accepting a part: reads in order, type
  readable at phone width, nothing in the caption band, the treatment held.
- First builds most often miss, in this order: text under 40 px at 1080p, mostly empty framings,
  an element cut by the frame edge in a settled frame, still stretches; then a count that
  disagrees with the voice, a prop hiding its owner, text under the logo tab or a corner tag,
  and labels shown for under 1.5 s. Look for these first.
- Accept the structure, then send one consolidated fix list (scene and beat per item); §5 says
  which builder gets it. An implementer's "check passes" is evidence; the main session still
  judges whether the scene says what the script says.
- Look at a kit prop's working state mid-run on the kit sheet, not only at rest: a meter whose
  digits blurred to dashes while "ticking" read as switched off in three parts, and only the
  reviewer saw it.
- A panel fixed to the screen (a running total in a corner) needs its keep-out zone written in
  the brief with its pixel box: camera pushes slid scene content under it in three of six parts.
- When a figure and the things it counts change on different cues, the map says which state
  holds between them (a grid showed fifty lit cells for 3.6 s under a counter still reading 168).
- Check each fix item like a storyboard line before sending it: against FACTS.md, against the
  beats before and after it, and that a hold it adds keeps something moving. Three P1s of one
  review came from fix items (a "slow" state left on under a recovery tally, a link drawn to
  the wrong service, a hold with nothing moving).
- Builders do not render. A builder's draft passed the freeze scan where the delivery render
  failed in three of six parts, and waiting on jobs took a quarter of the builders' input
  (§5). The gate is the scan of the delivery-quality render (review.md §1). Scan each part
  before writing its first fix list, so the still stretches go in that list: all ten first
  builds of the next run had one (2.5–4.3 s) after passing the builder's own check.
- Keep the project's PROGRESS.md resumable: it opens with the current state and the next
  command; per-part state (built / checked / rendered / reviewed) follows. Clock times come
  from `date`, not memory.

## 5. What a run costs

Every turn re-reads the agent's whole context, so an agent costs about its turns times its
context size, and a sub-agent's prompt cache lasts five minutes: a longer pause rewrites the
whole context. After a run, `scripts/usage_report.py` prints this per agent (turns, peak
context, the share spent waiting and after the first hand-back, files read). Two units built by
eight builders measured: 1,859 turns, 945 M input tokens, contexts of 450–865 k; 26 % of the
input went to turns that only waited on a job; 57 % came after the first hand-back; the
director's own 736 turns ran mostly above 450 k. The rules that follow from it:

- **No agent waits on a long job.** Renders and other jobs over four minutes run in the main
  session's background chain, which costs no turns and reports when it exits. The builder that
  blocked ten minutes at a time took no waiting turns and still cost the most, in cache
  rewrites.
- **The director acts on notifications**, not on check-in turns, and reads a part's stills in
  one turn.
- **Fix rounds.** The first fix list goes to the same builder with SendMessage: it knows its
  scenes and its context is still moderate. Each resume after five minutes rewrites the
  builder's whole context before it does anything. A later list (delivery stills, review findings)
  goes to a fresh builder briefed with the list by scene and beat, the part's folder and the
  kit doc: it starts near 100 k where the original holds several hundred. Resume the original
  instead when a fix depends on why something was built that way. Measured: a fresh fix
  builder cost 4–26 M input against 12–34 M for a first build, and its fixes held at the next
  review (one regression and one unfinished item in two units). Follow-ups after the hand-back
  took 35–68 % of the input of the six that got one, so send one complete list.
- **Small parts.** A builder's cost grows faster than its turn count. Three scenes is the most
  for one builder; two builders of two scenes cost less than one of four.
- **Short read lists.** A file in the brief is read by every builder and re-read on each of its
  turns: a 60 KB conventions file in front of 300 turns is about 5 M tokens per builder. Keep
  what every builder needs in a short file, per-kit detail in its own doc, and point at one
  short scene file as the example, not a whole earlier build.

Applied to the next two units (ten parts of at most two scenes, a 36 KB read list, fresh
builders for the review fixes): 1,663 builder turns and 403 M input, 11 % of it waiting. Turns
barely fell; the saving came from smaller contexts (175–530 k). One later unit of ten scenes:
five first builders 674 turns and 209 M (contexts 460–570 k), five fresh fix builders for both
review lists 298 turns and 43 M (190–235 k). The unit after it (eleven scenes, six parts): six
first builders 576 turns and 156 M (270–490 k), six fresh fix builders for both review lists 255
turns and 34 M (130–210 k), 11 % of the builders' input waiting.
A further review of that unit after delivery (the user asked for it), with two fix passes sent to
the same six builders: 538 turns and 134 M (peak contexts 170–510 k), 14 % of it waiting, 33 %
after the first hand-back. Resuming a builder for a second pass costs its whole context on every
turn: past about 350 k a fresh builder with a short list is cheaper.

## 6. Several builders at once

- A recurring element added across parts in a fix round (one device, several builders) comes back
  in as many layouts as builders: five pair moments returned with four layouts and the sign
  landing 0–1.5 s after its cue. Give its layout, the frame it lands on and its hold in the list.
- Stop a part's running render before sending its builder a follow-up: a build during a render
  changes the files the render reads.
- Briefs forbid `rm -r` on a typed or computed path: a mistyped scratch path became `rm -rf /r2`.

- Each builder writes only its own folder and its own scratch sub-folder, and stops only
  processes it started, by PID. A pattern kill (`pkill -f`) has taken down other builders' checks.
- More than two renders at once on one Mac slow each other (four at once: over 27 min for a
  two-minute part): queue them in the background chain. Chain steps with `&&`: a
  `while pgrep -f '<pattern>'` wait in the same command line matches its own shell and never ends.
- A builder with no running process and no new file is waiting on a permission prompt (a
  mistyped home path cost 2 h 40 min, then 1 h 45 min a second time): compare the newest file
  time in its folder with the clock whenever the other builders have handed back. When the
  prompt comes from the builder's own typo, stop it and resume it with the right path;
  otherwise tell the user at once.
- A builder can also finish, write its report as plain text and never hand back: its files stop
  changing and it shows as waiting on its own background work (76 min lost once). Read only the
  last text entry of its transcript, then carry on.
- A stopped builder keeps its context. After a usage limit resets or a prompt is answered,
  stop it if needed and resume it with SendMessage instead of starting a replacement.
- A builder spawned in the same turn as an edit to its agent file still got the old file. Edit
  the agent file, then spawn from a later turn.

## 7. Revising a delivered film

From rewording one sentence in six delivered units (2026-11-16). Edits this small the main
session makes itself; the chain in §1.6 then runs once per unit in the background.

- Before the first edit, copy the script, storyboard, build, cues and timeline of each touched
  part to `revisions/<name>/before/`, and move the old part render and final aside, not away.
- Rebuilding a part re-renders every scene in it. Compare the new render with the old one over
  the scenes meant to stay the same (review.md §1) before joining: a transition that moved 33
  frames passed the engine check and `verify.py`, and showed only there.
- An offset the picture carries outside the timeline (a scene that starts before its own
  narration, a boundary moved when scenes were inserted without a re-render) belongs in the
  part's build, computed from the timeline. Left as a note in PROGRESS.md, the next rebuild
  dropped it.
- A cue found by searching the scene's text (a comma, a common word, "the nth 你") binds to
  another occurrence once the sentence changes, with no error. List the changed scene's cues
  with matched text and time, and read the list before building.
- Taking a beat out takes its motion out: with the character's reactions to the old line gone,
  the new card stood still 2.7–4.8 s in all six units. Give the new words their own motion,
  then run the freeze scan on the rebuilt part.
- Look at the fresh build (`hyperframes snapshot --at <seconds>`). A stills helper that cuts
  frames from the last render shows the old picture.

## 8. A second-language version of a delivered unit

Measured on one unit (Traditional Chinese to US English, 14 scenes, six parts, 8.5 min).

- Order: a read-only survey of what assumes the first language (scripts, shared runtime, the
  unit's own sources) → a language switch in the timeline and caption code and a locale in the
  shared runtime, both opt-in, with proof that the first language's output is byte-identical → a
  glossary of every on-screen string, written by the main session → the storyboard ported beat
  for beat by an agent that also writes a checker (same beats, every cue an exact substring that
  occurs once, in order) → narration → one port builder per part, starting from a copy of the
  delivered sources.
- The example changes with the audience, not only the words (a bubble-tea shop became a coffee
  shop): choose the one that maps onto every scene of the series, so later units port the same way.
- Words run two to three times wider and beats change length: every ported part came back with
  still stretches the first language did not have (15 across six parts). Put "list your long
  beats and fill them" in the port brief, and expect one freeze list per part.
- A CJK font draws `’ “ ” × ·` full width in Latin text: keep straight quotes, write `x1`, use
  commas or brackets as separators.
- Two tiers of claim that share one word in the first language ("reference") need two wordings
  when the plate and the mark can both be read (`… reference` for uses, `On …'s diagram`).
- Parts that freeze on a neighbour's frame are built last: render the story parts, then take
  the plates, and re-take them after every change to a neighbour's first or last frame.
- Builders mistyped the home folder three times in one run: give `$HOME` in every brief.
- Cost: survey 66 turns and 14 M, pipeline switch 55 and 8 M, runtime locale 94 and 22 M,
  storyboard port 14 and 1.3 M, six port builders 604 turns and 137 M (contexts 240–430 k),
  three fresh fix builders 221 and 50 M, two reviewers 49 and 6 M. About two thirds of a first
  build of the same unit.
- Cheaper, proven on two parts of that unit: generate, then fit. A script copies each part's
  sources and swaps every on-screen string from a table; the build keeps the first language's
  frame numbers and the runtime warps the picture to the new narration (knots at shared beats).
  The build lists what needs a decision (stretched holds, flipped words, dropped beats) and a
  draft render lists the frozen spans. A fresh builder gets only those lists and a one-page
  brief, and may not re-time. Measured: 64 and 59 turns, 8.8 M and 11.1 M, against 186 and 157
  turns, 45 M and 38 M by hand; the tooling cost 27 M once.
- On that route: put each storyboard cue on the phrase that means the first language's cue (the
  lead-in, not the list item), or the picture lands seconds off; tell the fit builder to keep
  the type size and make room before shrinking; expect the first film's long holds to come along.
