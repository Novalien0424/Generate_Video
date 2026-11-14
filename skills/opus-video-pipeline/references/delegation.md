# Roles and handoff — the main session directs, an Opus sub-agent builds (user rule 2026-11-13)

The main Claude Code session (the user's top model) owns the words and the direction: brief,
script, facts, voice direction, treatment, the storyboard with its animation map, review verdicts
and delivery. Frame code is written by `video-implementer` sub-agents (Opus at xhigh effort).
Renders and measurements are run by `tester`. This split exists because a build agent that also
decides what to show drifts from the script, and a director who also writes every tween runs out
of context on a long film.

| Work | Who |
|---|---|
| Brief, SCRIPT.md, FACTS.md, de-AI pass, approval | main session |
| Voice: emotion map, batch, every paid call (ElevenLabs), take QA decisions | main session; agents never call a paid API |
| TREATMENT.md; choosing among look tests | main session (an implementer builds the looks) |
| Project scaffold, shared library, timeline/cue builder, fonts | first `video-implementer` brief |
| STORYBOARD.md + animation map (§2) | main session |
| Chapter / scene builds, their `check` and snapshot sheets | `video-implementer`, one per chapter |
| Draft and delivery renders, `verify.py`, review packs, ASR checks | `tester` (reports facts only) |
| Review | a fresh sub-agent with no model override (it inherits the main model) scores the stills; the main session reads the stills itself and decides |
| Compose, deliver, tidy | main session |

Spawn `video-implementer` (`.claude/agents/video-implementer.md` in this repo: `model: opus`,
`effort: xhigh`). In a session started before that file existed, spawn `implementer` with
`effort: "xhigh"` and paste the agent file's rules into the brief. Model aliases only; never a
versioned model id. Effort must be set in the agent file or the call: since Claude Code 2.1.317 a
sub-agent on another model does not inherit the session's level. Anthropic's Opus guide reserves
xhigh for a measured gain; xhigh is the user's choice here, and a high-vs-xhigh comparison on one
scene is worth running if usage limits start to bite.

## 1. Order of work (explainer)

1. Script + facts approved → final voice generated and placed → `work/timeline.json` with each
   section's frames, `clean_text` and per-character times (`elevenlabs-v4` `clean_timing`).
   The voice is final before any cue gets a time: a retake moves every cue after it.
2. TREATMENT.md and the chosen look.
3. The main session writes STORYBOARD.md with the animation map, one section per scene.
4. Brief 1 (one implementer): scaffold, shared library, cue builder and the first chapter. Look at
   its stills before fanning out; conventions set here are copied by every later chapter.
5. Remaining chapters in parallel, all started in one message (a second wave nearly doubles the
   wall time; HyperFrames film.md). Up to ~6 short scenes: one implementer builds them all.
6. `tester` renders drafts and builds the pack; review (review.md); fixes go back to the **same**
   implementer with SendMessage so it keeps its context; re-render only what changed.

Reference implementation (13-minute narrated film, 10 chapter projects):
`videos/ai-collab-course-v5/scripts/` — `timeline.py` (voice takes → frames, char times, captions),
`film_lib.py` + `scenes.py` (cue lookup by spoken text, chapter HTML generated from the timeline),
`check_all.sh`, `render_all.sh`, `join_chapters.sh`, `review_pack.py`. Copy and adapt; promote a
script into this skill only after a second film uses it unchanged.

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
  (0.1–0.3 s for most moves; a hard hit is a 0-frame `set` on the word).
- **Reveal across the scene.** Each element arrives when the voice names it. Everything on screen
  in the first quarter and then frozen reads as a slideshow. No stretch ≥ 0.5 s where nothing
  changes unless the map declares a hold; a hold longer than ~2 s gets a slow push.
- **One read at a time**, in the order of `reads`; on-screen text ≤ 8 Chinese characters per beat
  and never a second copy of the narration. One treatment goes stale after ~6 s: change the
  treatment, never slow the tweens.
- **Say the purpose.** One line per scene on what the viewer must understand lets the implementer
  make the small calls the map does not cover.
- **Mark the peaks.** The scene that carries a narration emotion peak (elevenlabs-v4 emotion map)
  gets the film's bigger moves: the signature move, the rare accent, a camera punctuation.
  Baseline scenes stay calm.
- **Plan the fun.** Each chapter carries at least one beat that exists to delight: a visual joke,
  an unexpected reveal, the motif doing something playful. Put it on a narration peak or right
  after a dense stretch, keep it true to the facts, and say in the map what should make the viewer
  smile so the implementer can build toward it.
- Narration, on-screen wording, facts and the treatment are fixed inputs. A beat that cannot be
  built as written comes back as a question, not as a silent change.

## 3. The implementer brief

The agent file carries the standing rules, so a brief holds only what is specific:

```
Goal: build chapter <N> (scenes S..–S..) of videos/<slug> to the animation map. Done = `check`
passes with --strict and the snapshot sheets exist.
Read: videos/<slug>/BRIEF.md, TREATMENT.md, STORYBOARD.md (your scenes), work/timeline.json,
work/cues.json, hf/shared/ (library + conventions from chapter 1), and <engine reference>.
Write only: videos/<slug>/hf/ch<NN>/ (+ scripts/scenes_<NN>.py if scenes are generated).
Engine pin: hyperframes@<pin from BRIEF.md>.
Already decided / ruled out: <e.g. captions are burned at compose, keep the band clear; no
registry blocks; fonts are subset in hf/shared/fonts>.
Avoid by name: <TREATMENT.md's Don't list, plus what earlier chapters' reviews caught>.
Report: files changed; check result (errors, warnings, any waiver and why); paths of the snapshot
sheets; each beat you changed from the map and why; open questions.
```

Send one brief per chapter in a single message. Do not have the implementer render the full film,
call TTS, fetch music or review its own look: those belong to the roles above.

## 4. What comes back, and what the main session does with it

- Read the snapshot sheets (they are images) before accepting a chapter: reads in order, type
  readable at phone width, nothing in the caption band, the treatment held.
- An implementer's "check passes" is evidence. The main session still judges whether the scene
  says what the script says.
- Changes to the map go back as a short SendMessage to the same agent, naming the scene and beat.
- Log each chapter's state in `work/PROGRESS.md` (built / checked / rendered / reviewed) so a
  later session resumes without re-briefing.
