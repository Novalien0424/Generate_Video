# Roles and handoff — the main session directs, an Opus sub-agent builds (user rule 2026-11-13)

Contents: roles · §1 order of work · §2 the animation map · §3 the implementer brief ·
§4 accepting work · §5 several builders at once

The main Claude Code session (the user's top model) owns the words and the direction: brief,
script, facts, voice direction, treatment, the storyboard with its animation map, review verdicts
and delivery. Frame code is written by `video-implementer` sub-agents (Opus at high effort).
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
| Render → join → sound → compose → verify | the project's scripts, chained in one background shell job; no agent |
| Checks whose output has to be read (voice QA, reproductions, review packs) | `tester` (reports facts only) |
| Review | a fresh sub-agent with no model override (it inherits the main model) scores the stills; the main session reads the stills itself and decides |
| Deliver, tidy | main session |

Spawn `video-implementer` (`.claude/agents/video-implementer.md`: `model: opus`, `effort: high`).
Model aliases only; never a versioned model id. Effort lives in the agent file: a sub-agent on
another model does not inherit the session's level. The user set high on 2026-11-15 (it was
xhigh): six parallel xhigh builders had stopped on the weekly Opus limit, and Anthropic's Opus
guide reserves xhigh for a measured gain. If builds come back weaker, compare one scene at both
levels before raising it. First run at high (2026-11-15): eight builders (two kits, six scene
groups) built two 6–7 minute units in one day with no limit stop, and both units ended their
second review with no P0 and every axis at 7 or above.

## 1. Order of work (explainer)

1. Script + facts approved → final voice generated, measured and placed → `work/timeline.json`
   with each section's frames, `clean_text` and per-character times (`elevenlabs-v4`).
   The voice is final before any cue gets a time: a retake moves every cue after it. A wording
   fix from review re-voices one scene: rebuild the timeline, keep the earlier file beside it
   (`timeline.before-review1.json`), and re-time only the part that holds the scene.
2. TREATMENT.md and the chosen look.
3. The main session writes STORYBOARD.md with the animation map, one section per scene.
4. Brief 1 (one implementer): scaffold, shared library, cue builder and the first chapter. Look at
   its stills before fanning out; conventions set here are copied by every later chapter.
   Later units of a series: objects that recur go into the shared kit first, so parallel
   builders draw the same thing. Show that a kit change leaves delivered parts unchanged
   (re-snapshot a sample of their frames; pixel difference 0).
5. Remaining parts in parallel, all started in one message (a second wave nearly doubles the
   wall time). One builder per part of about two minutes (3–4 scenes); up to ~6 short scenes can
   go to one builder.
6. Per part: read the builder's sheets → one fix list → delivery render → freeze scan
   (review.md §1) → join, sound, compose, verify → review. Fixes go back to the **same**
   implementer with SendMessage so it keeps its context; re-render only what changed.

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
- **Parts start finished.** The first frame of each separately rendered part is a complete
  picture, and seams between parts are hard cuts, so parts join by stream copy. A scene entered
  by a hard cut also opens composed: an empty canvas at its frame 0 came back from review.
- **Counts agree.** A number on screen, the things it counts inside the frame and the number
  being spoken are the same at every moment. A sheet read 6 over seven boxes while the voice
  said three; a `6 = 6` punchline sat over four visible boxes. Name the framing that holds them
  all.
- Narration, on-screen wording, facts and the treatment are fixed inputs. A beat that cannot be
  built as written comes back as a question, not as a silent change.

## 3. The implementer brief

The agent file carries the standing rules, so a brief holds only what is specific:

```
Goal: build chapter <N> (scenes S..–S..) of videos/<slug> to the animation map. Done = `check`
passes with --strict and the snapshot sheets exist.
Read: videos/<slug>/BRIEF.md, TREATMENT.md, STORYBOARD.md (your scenes), work/timeline.json,
work/cues.json, hf/shared/ (library + conventions from chapter 1), and <engine reference section>.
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
Do not have the implementer render the full film, call TTS, fetch music or review its own look.

## 4. Accepting work

- Read the snapshot sheets (they are images) before accepting a part: reads in order, type
  readable at phone width, nothing in the caption band, the treatment held.
- First builds most often miss, in this order: text under 40 px at 1080p, mostly empty framings,
  an element cut by the frame edge in a settled frame, and still stretches. Look for these first.
  Then (units 5–6 of the cloud course): a count that disagrees with the voice, a prop hiding the
  one it belongs to (a sheet over its desk), a label that reads as another object's, content
  under the film's fixed marks (logo tab, corner tag), and a label on screen for under 1.5 s.
- Accept the structure, then send one consolidated fix list (scene and beat per item) with
  SendMessage to the same agent. An implementer's "check passes" is evidence; the main session
  still judges whether the scene says what the script says.
- A builder's draft render can pass a freeze scan that its delivery render fails: three of six
  parts in one run did, each with a still of 2.6–2.7 s. Builders scan drafts at `d=2.0`; every
  delivery render is scanned at the gate's 2.5 (review.md §1).
- Keep the project's PROGRESS.md resumable: it opens with the current state and the next
  command; per-part state (built / checked / rendered / reviewed) follows. Take its clock times
  from `date`: times written from memory ran up to 30 minutes late.

## 5. Several builders at once

- Each builder writes only its own folder and its own scratch sub-folder, and stops only
  processes it started, by PID. A pattern kill (`pkill -f`) has taken down other builders' checks.
- More than two renders at once on one Mac slow each other (four at once: over 27 min for a
  two-minute part). A quiet builder is usually waiting on a render: check the newest file times
  in its folder and its processes before treating it as stuck.
- A builder with no running process and no new file is not rendering: it is waiting on a
  permission prompt the user may not have seen. One builder retyped the home folder with a wrong
  digit and waited 2 h 40 min, then 23 min more. Tell the user as soon as you see it. After the
  prompt is answered, stop the agent and resume it with SendMessage; it keeps its context.
- A builder stopped by a usage limit keeps its context: resume it with SendMessage after the
  reset instead of starting a replacement.
