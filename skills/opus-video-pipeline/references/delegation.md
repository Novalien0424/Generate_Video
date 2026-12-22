# Roles and handoff — Fable directs, Opus builds and audits, the API reviews files, lighter models do the rest (user rule)

Contents: roles and when to delegate · §1 order of work · §2 the animation map · §3 the
implementer brief · §4 accepting work. Elsewhere: the worked map example in
`animation-map-example.md` · §5 what a run costs and §6 several builders at once in
`delegation-costs.md` · §7 revising a delivered film and §8 a second-language version in
`delegation-after-delivery.md`.

**Feature films (user, 2026-12-18).** The main session still directs, but Codex does the
hands-on work: Terra operates the research browser and Astra builds and renders. Commands,
briefs and acceptance are in `codex-dispatch.md`; §2 (the animation map) applies unchanged and
§3–§6 do not. Everything below is the route for every other film.

**Models (user, 2026-12-07; sub-agents 2026-12-22).** Every sub-agent is started with a named
model; none inherits the main session's. Opus writes, revises, builds and audits when the work needs
file access; Sonnet or Haiku take mechanical work; Fable-grade work that needs only files (fact
checks, text reviews, first drafts) goes to the Claude API through the `delegate` skill. Fable is
the main session: it directs, rules on each finding and reads every script before it is recorded.
Name models by alias (`fable`, `opus`, `sonnet`, `haiku`), which always resolves to the newest
release, never by a versioned id.

- **Fable**: the main session only (`model: fable` in `~/.claude/settings.json`): it directs, rules on
  each finding and reads every script before it is recorded. No sub-agent inherits it. A review that
  needs only files (a fact check of a script, a text review, a first draft) goes to the Claude API
  through the `delegate` skill, with its "needs a local check" list given to a local agent (user,
  2026-12-22). If the session is on another model (`/model`, fast mode), say so before writing a script
  or giving a verdict.
- **Opus**: `video-implementer` (the frame code), and every writer, reviser or auditor that needs file
  access (film review from stills, facts audit against the repository), spawned with `model: "opus"`.
- **Sonnet or Haiku**: `tester`, and any sub-agent whose task is mechanical (searching files,
  reading logs, converting formats, copying deliverables), spawned with `model: "sonnet"` or
  `"haiku"`. Their output is evidence, never a verdict on words or picture.

The main session owns the words and the direction: brief,
script, facts, voice direction, treatment, the storyboard with its animation map, review verdicts
and delivery. Frame code is written by `video-implementer` sub-agents.
This split exists because a build agent that also decides what to show drifts from the script,
and a director who also writes every tween runs out of context on a long film.

**When delegating pays.** A builder costs about its turns times its context (§5, `delegation-costs.md`), knows only its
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
| Checks whose output has to be read (voice QA, reproductions, review packs) | `tester` (Sonnet; reports facts only) |
| Mechanical work with nothing to judge (file searches, log reading, format conversion, copying deliverables) | a script, or a sub-agent with `model: "sonnet"` or `"haiku"` |
| Review and audit | a fresh sub-agent with `model: "opus"` scores the stills (or audits facts against the files); a text-only review or fact check goes to the Claude API through `delegate`; the main session reads the stills itself and rules on each finding |
| Deliver, tidy | main session |

Spawn `video-implementer`. Its model and effort live only in `.claude/agents/video-implementer.md`
(`model: opus`, `effort: high`); `tester`'s live in `~/.claude/agents/tester.md`. A sub-agent on another model takes its effort from that
file, not from the session. Effort is high by the user's choice: six builders at xhigh ran into
the weekly usage limit, and high cut their output by 17 % with the same turns and input, so effort
is not the main cost (§5, `delegation-costs.md`). Compare one scene at two levels before changing it.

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
   wall time). One builder per part of at most three scenes, about two minutes (§5, `delegation-costs.md`).
6. Per part: when the builder hands back, start its delivery-quality render and freeze scan
   (review.md §1) in the background and read its sheets meanwhile → one fix list covering both
   → render and scan again → join, sound, compose, verify → review. Re-render only what
   changed. Who gets the fix list: §5 (`delegation-costs.md`).
7. A series: prefer one unit per session, starting the next from PROGRESS.md in a fresh
   session. Two units in one director session share the builders' wall time, but the director
   re-reads both units on every turn.

Reference implementation: the course kit, `skills/course-kit/` (start at its `SKILL.md`). Its
`scripts/` hold `timeline.py` (groups, scenes inserted into a finished film without re-rendering
the rest), `hfgroup.py` (build / check / review / stills / render per group), `deliver.py`
(render, stream-copy join, compose, verify), `sound.py` (code-made bed and effects from the
builders' event files) and `review_pack.py`; `lib/` is the picture library and `py/hfkit.py` the
build helpers. Promote a script into the kit only after a second film uses it unchanged.

## 2. The animation map (what the main session hands over)

STORYBOARD.md follows HyperFrames' `storyboard-format.md` (frontmatter `mode: autonomous`; one
`## Scene` heading per script scene; `reads` and `sound` keys), plus a beat table. It says what
the viewer sees, when, and why. It does not contain selectors, coordinates or tween code: those are
the implementer's craft.

One scene of a map written out in full: `animation-map-example.md`.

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
- **A dated qualifier needs about 4 s.** A tape that limits a claim ("depends on the model; as
  of <date>") is read, not glanced at: cued on the last clause before a cut it was up for 2 s.
  Cue it a clause earlier.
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
mistype its digits, and the write then waits on a permission prompt nobody sees (§6, `delegation-costs.md`).

With two or more builders, write the part they share once as a file in the project (what the film
is, the read list, rules, checks, report) and send each builder a few lines: its part, its frame
count, its scratch folder, and that file's path. Briefs stay identical and the main session does
not retype them. Keep the read list to what the part needs: every file is read by every builder.
The implementer does not render, call TTS, fetch music or judge its own look: renders run in the
main session's chain, audio belongs to the main session, and the look is judged by fresh eyes.

A frame two builders share has one owner. When one part's last frame is the next part's first,
the shared file names which builder owns it; the other copies the owner's code for that frame
(positions come from the same functions, not from the description) once the owner has built.
Before accepting either part, render both and count the pixels that differ between the two frames
(`magick compare -metric AE -fuzz 8% a_last.jpg b_first.jpg null:`). Two builders given one
written spec differed by 4,600 pixels: one ended an arrow 25 px higher than the spec said, and
each placed the labels by its own formula. With the owner's geometry copied the count was 36.

## 4. Accepting work

- Read the snapshot sheets (they are images) before accepting a part: reads in order, type
  readable at phone width, nothing in the caption band, the treatment held.
- First builds most often miss, in this order: text under 40 px at 1080p, mostly empty framings,
  an element cut by the frame edge in a settled frame, still stretches; then a count that
  disagrees with the voice, a prop hiding its owner, text under the logo tab or a corner tag,
  and labels shown for under 1.5 s. Look for these first.
- Accept the structure, then send one consolidated fix list (scene and beat per item); §5 (`delegation-costs.md`) says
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
- Review from the render, not from the stills in the hand-back: those can predate the builder's
  last edit, and a still taken at a part's first frame can show the part before it. Render the part
  in the main session's chain, then pull the settled frame of each cue from the file, four to a
  sheet (`-vf "select='eq(n\,F1)+eq(n\,F2)+…',scale=1280:-1,tile=2x2" -fps_mode passthrough`).
- A frame that looks broken may be mid-move. Before a fix goes out, pull six or eight frames over
  the half second around it: a panel read as missing its tag and a layout read as cut off were both
  exits in progress.
- A position, a colour, a timing or a stacking order is the main session's own edit: change the
  generated source, rebuild, run the check, pull the frame again (minutes, and no builder context
  is re-read). Send back what needs a beat redesigned. In one eight-minute lesson four of six parts
  needed only such edits after review and two went in as built.
- Judge each mark on the ground it lands on. A colour rule written for paper (teal ticks for right
  answers) put ticks on a teal desk, where they vanished; the rule needs a second value for dark
  grounds, and the review looks at every tick, underline and ring against what is under it.
- Tie two things with the same mark before drawing a line between them. A connector routed round
  two full-width pages had to leave the frame margin and read as a box round the text it passed; a
  ring on each of the two numbers, drawn together, said the same thing.
- In picture-heavy scenes a label sits beside its picture, never over it; text on a rail sits
  below the bar, not across it; during a spoken list each row shows what it asks, not only its
  number.
- Renders run one behind another. A part that renders in about a minute alone took seven with
  builds, checks and stills running beside it; chain each render behind the one before
  (`while pgrep -f "<render command>" >/dev/null; do sleep 5; done; <next render>`).
- PROGRESS.md (AGENTS.md) also tracks per-part state (built / checked / rendered / reviewed).
  Clock times come from `date`, not memory.
