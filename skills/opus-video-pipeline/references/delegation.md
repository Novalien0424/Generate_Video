# Roles and handoff — the main session directs, an Opus sub-agent builds (user rule)

Contents: roles and when to delegate · §1 order of work · §2 the animation map · §3 the
implementer brief · §4 accepting work · §5 what a run costs · §6 several builders at once ·
§7 revising a delivered film · §8 a second-language version

The main Claude Code session (the user's top model) owns the words and the direction: brief,
script, facts, voice direction, treatment, the storyboard with its animation map, review verdicts
and delivery. Frame code is written by `video-implementer` sub-agents.
This split exists because a build agent that also decides what to show drifts from the script,
and a director who also writes every tween runs out of context on a long film.

**When delegating pays.** A builder costs about its turns times its context (§5), knows only its
brief, and hands back only a report and stills. That cost pays for new frame code of a scene or
more: the director's context stays on the words and the review, and parts build in parallel. A
change of a few lines that needs no new motion (a reworded label, a moved cue, a wrong colour)
the main session makes itself, because briefing a builder and reading its work back would cost
more than the edit. Renders cost no turns in a background shell job; checks whose output only
needs reporting go to `tester`.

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

Spawn `video-implementer`. Its model and effort live only in `.claude/agents/video-implementer.md`
(aliases, never a versioned model id); a sub-agent on another model takes its effort from that
file, not from the session. Effort is high by the user's choice: six builders at xhigh ran into
the weekly usage limit, and high cut their output by 17 % with the same turns and input, so effort
is not the main cost (§5). Compare one scene at two levels before changing it.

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
  spoken match. A bar or area that stands for a quantity is drawn to scale, or the change of
  scale is drawn too (a second bar that opens up one cell): "seven hours" filling a third of a
  bar labelled one month taught the wrong size. A figure appears only when the frame shows the
  state that gives it.
- Narration, on-screen wording, facts and the treatment are fixed inputs. A beat that cannot be
  built as written comes back as a question, not as a silent change.

## 3. The implementer brief

The agent file carries the standing rules, so a brief holds only what is specific:

```
Goal: build chapter <N> (scenes S..–S..) of the film to the animation map. Done = `check`
passes with --strict and the snapshot sheets exist.
Project folder: $HOME/Projects/Generate_Video/videos/<slug>
Read: BRIEF.md, TREATMENT.md, STORYBOARD.md (your scenes), work/timeline.json,
work/cues.json, the shared library's doc (not its source), one short scene file as the example,
and, on a film without its own conventions file, <the engine reference section> and
skills/opus-video-pipeline/references/project-contract.md.
Write only: hf/ch<NN>/ (+ scripts/scenes_<NN>.py if scenes are generated).
Scratch: <scratchpad>/<part>/ (yours alone).
Engine pin: hyperframes@<pin from BRIEF.md>.
Already decided / ruled out: <e.g. captions are burned at compose, keep the band clear; no
registry blocks; fonts are subset in hf/shared/fonts>.
Avoid by name: <TREATMENT.md's Don't list, plus what earlier chapters' reviews caught>.
Report: as the agent file lists, plus <anything specific>.
```

Write the project folder with `$HOME`, never the expanded home path: builders who retype it
mistype its digits, and the write then waits on a permission prompt nobody sees (§6).

With two or more builders, write the part they share once as a file in the project (what the film
is, the read list, rules, checks, report) and send each builder a few lines: its part, its frame
count, its scratch folder, and that file's path. Briefs stay identical and the main session does
not retype them. Keep the read list to what the part needs: every file is read by every builder.
The implementer does not render, call TTS, fetch music or judge its own look: renders run in the
main session's chain, audio belongs to the main session, and the look is judged by fresh eyes.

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
- Look at a kit prop mid-action on the kit sheet, not only at rest: motion can turn it into
  something else (a ticking meter's digits blurred to dashes and read as switched off).
- A panel fixed to the screen (a running total in a corner) needs its keep-out zone written in
  the brief with its pixel box, because camera pushes slide scene content under it.
- When a figure and the things it counts change on different cues, the map says which state
  holds between them (otherwise a grid of fifty lit cells sits under a counter still reading 168).
- Check each fix item like a storyboard line before sending it: against FACTS.md, against the
  beats before and after it, and that a hold it adds keeps something moving. Fix items cause new
  faults as readily as first builds: a state left on under a later tally, a link drawn to the
  wrong service, a hold with nothing moving.
- The still-picture gate is the freeze scan of the delivery-quality render (review.md §1), not
  the builder's draft, which can pass where the delivery render fails. Scan each part before
  writing its first fix list so its still stretches go in that list: most first builds have one
  (2.5–4.3 s) even after the builder's own check passes.
- PROGRESS.md (AGENTS.md) also tracks per-part state (built / checked / rendered / reviewed).
  Clock times come from `date`, not memory.

## 5. What a run costs

Every turn re-reads the agent's whole context, so an agent costs about its turns times its
context size. A sub-agent's prompt cache lasts five minutes: a turn after a longer pause rewrites
the whole context, at many times an ordinary turn's cost. `scripts/usage_report.py` prints per
agent the turns, peak context, files read, and the share of input spent waiting and after the
first hand-back; run it after a film and act on what it flags.

Planning figures for a unit of ten or eleven scenes in five or six parts (cloud course,
2026-11): a first build costs about 100–135 turns and 12–42 M input per builder (peak contexts
270–570 k); a fresh fix builder about 40–60 turns and 4–26 M (130–235 k); all builders together
190–250 M. With the rules below about 11–14 % of builder input goes to waiting. Before them, two
units built by eight builders took 945 M input, 26 % of it waiting on jobs and 57 % after the
first hand-back; the next two units, under these rules, took 403 M. Turns barely fell: the saving
came from smaller contexts.

- **No agent waits on a long job.** Renders and other jobs over four minutes run in the main
  session's background chain, which costs no turns and reports when it exits. A builder that
  blocks on a job takes no waiting turns but pays in cache rewrites each time it wakes.
- **The director acts on notifications**, not on check-in turns, and reads a part's stills in
  one turn. Its own context ran above 450 k for most of a two-unit session, so each extra turn
  costs that much.
- **Fix rounds.** The first fix list goes to the same builder with SendMessage: it knows its
  scenes and its context is still moderate. A later list (delivery stills, review findings)
  goes to a fresh builder briefed with the list by scene and beat, the part's folder and the
  kit doc: it starts near 100 k where the original holds several hundred, and its fixes held at
  the next review (one regression and one unfinished item across two units). Resume the original instead when a fix depends on why something was built
  that way; past about 350 k of context a fresh builder with a short list is cheaper. Send one
  complete list: follow-ups after a hand-back took 35–68 % of a builder's input.
- **Small parts.** A builder's cost grows faster than its turn count. Three scenes is the most
  for one builder; two builders of two scenes cost less than one of four.
- **Short read lists.** A file in the brief is read by every builder and re-read on each of its
  turns: a 60 KB conventions file in front of 300 turns is about 5 M tokens per builder. Keep
  what every builder needs in a short file, per-kit detail in its own doc, and point at one
  short scene file as the example, not a whole earlier build.

## 6. Several builders at once

- A recurring element added across parts in a fix round (one device, several builders) needs
  its layout, the frame it lands on and its hold in the list; otherwise each builder invents its
  own layout and lands it at its own time.
- Stop a part's running render before sending its builder a follow-up: a build during a render
  changes the files the render reads.
- No `rm -r` on a typed or computed path (the implementer's agent file says so; put it in any
  other agent's brief): a mistyped scratch path became `rm -rf /r2`.
- Each builder writes only its own folder and its own scratch sub-folder, and stops only
  processes it started, by PID: a pattern kill (`pkill -f`) takes down other builders' checks.
- More than two renders at once on one Mac slow each other (four at once: over 27 min for a
  two-minute part): queue them in the background chain. Chain steps with `&&`: a
  `while pgrep -f '<pattern>'` wait in the same command line matches its own shell and never ends.
- A builder with no running process and no new file is waiting on a permission prompt, which
  nobody sees and which has held builders for hours. Whenever the other builders have handed
  back, compare the newest file time in its folder with the clock. When the prompt comes from
  the builder's own typo, stop it and resume it with the right path; otherwise tell the user at
  once.
- A builder can also finish, write its report as plain text and never hand back: its files stop
  changing and it shows as waiting on its own background work. Read only the last text entry of
  its transcript, then carry on.
- A stopped builder keeps its context. After a usage limit resets or a prompt is answered,
  stop it if needed and resume it with SendMessage instead of starting a replacement.
- A builder spawned in the same turn as an edit to its agent file gets the old file. Edit the
  agent file, then spawn from a later turn.

## 7. Revising a delivered film

A revision of a few sentences the main session makes itself (when delegating pays: top of this
file); the chain in §1.6 then runs once per unit in the background.

- Before the first edit, copy the script, storyboard, build, cues and timeline of each touched
  part to `revisions/<name>/before/`, and move the old part render and final aside, not away.
- Rebuilding a part re-renders every scene in it. Compare the new render with the old one over
  the scenes meant to stay the same (review.md §1) before joining: a moved transition passes the
  engine check and `verify.py` and shows only in that comparison.
- An offset the picture carries outside the timeline (a scene that starts before its own
  narration, a boundary moved when scenes were inserted without a re-render) belongs in the
  part's build, computed from the timeline: a note in PROGRESS.md gets dropped by the next
  rebuild.
- A cue found by searching the scene's text (a comma, a common word, "the nth 你") binds to
  another occurrence once the sentence changes, with no error. List the changed scene's cues
  with matched text and time, and read the list before building.
- Taking a beat out takes its motion out: without the reactions to the old line, the new card
  stands still for seconds. Give the new words their own motion, then run the freeze scan on
  the rebuilt part.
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
- Words run two to three times wider and beats change length, so every ported part comes back
  with still stretches the first language did not have. Put "list your long beats and fill
  them" in the port brief, and expect one freeze list per part.
- A CJK font draws `’ “ ” × ·` full width in Latin text: keep straight quotes, write `x1`, use
  commas or brackets as separators.
- Two tiers of claim that share one word in the first language ("reference") need two wordings
  when the plate and the mark can both be read (`… reference` for uses, `On …'s diagram`).
- Parts that freeze on a neighbour's frame are built last: render the story parts, then take
  the plates, and re-take them after every change to a neighbour's first or last frame.
- Cost by hand: about two thirds of a first build of the same unit. Survey, pipeline switch,
  runtime locale and storyboard port together 45 M; six port builders 604 turns and 137 M
  (contexts 240–430 k); three fresh fix builders 50 M; two reviewers 6 M.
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
- A whole unit on that route (11 scenes, five parts, 7.4 min): five fit builders plus one fresh
  fix builder 423 turns and 80 M, text and film reviewers 1.4 M, the main session 68 M; about
  0.43 of the hand port by list-price weight. Over half of the builders' input came after their
  first hand-back, in three rounds (contact-sheet review, frozen spans at the delivery render,
  the independent review). A fit edit can freeze the picture and a fit builder does not render:
  draft-render and freeze-scan each fitted part before answering its first hand-back, and send
  the sheet comments and the freeze list as one round.
- The swap table sees only first-language text: list by hand what is already in the target
  script or is a number (prices and units in a phone screen, a term whose two sign lines become
  the same word), and the flap boards whose tile count the new word does not fit. It also swaps
  what must not change: a component key that happens to be a word (a card column named like a
  sign) and a literal that times a lookup on the first-language narration; give keys their own
  entries and split a literal that is both shown and looked up. Example-specific art can sit in
  any part, not only where the script names it: search every part's drawings.
- Two units side by side on that route (9 scenes and three parts each, 6.1 and 6.4 min): about
  0.33 of the hand port per unit. A third of it was the independent review and its fixes, so send
  the reviewer's P2 list in the same round as its P1s. A one-item fix goes to a fresh builder with
  a narrow brief (under 100k context) rather than back to a 250k builder. Every later round that
  moves a framing can freeze a span or push something under a reserved corner: read a sheet of the
  changed framings and freeze-scan the delivery render after each round.
- Four units and 16 parts in one session held the same rate (about a third of a hand port per film
  minute). What the scale showed:
  - One porting agent per unit (cues, string table, glossary, anchors, generated builds, one fit
    list per part) takes that work off the lead, but resume it for a second phase and it rereads
    everything (about 500k context; over half its cost came after its first hand-back). Start a
    fresh agent for the second phase and hand it the first phase's files.
  - Check how many renders the engine runs at once before planning. HyperFrames locks to one per
    user account, so 70 renders ran in single file and set the wall-clock. Queue a render only
    for a part that is final, and drop the as-generated draft when the build notes already list
    the stretched holds.
  - A `//` comment added in the middle of a multi-statement line swallows the statements after it.
    Six animations vanished that way, from the port and from builders' notes, with every check
    green. Brief comments onto their own line and scan each part for code after `//` before its
    first render.
  - A freeze fix must change the whole frame. Small props do not clear `freezedetect`; ask the
    builder for the mean difference of two consecutive snapshots (about 0.8 of 255 is the line).
  - Put in the fit brief what the lead's sheet reads keep finding: text cut at a frame edge while
    a camera settles, a character standing on a wrapped card row, a sign whose plate is tall and
    empty before its gloss types, glosses complete for under 1.5 s, highlights that drop a word or
    swallow punctuation.
  - Cap the film reviewer's tool calls. Three reviews ran about 230 turns each and cost three
    times the fourth, which found as much.
  - Do not edit a helper script that queued jobs are running; the shell reads it as it goes.
  - Delete drafts, joins and mixes as each step ends (the user asked for it mid-run): let the
    render and delivery helpers do it.
