# Revising a delivered film, and a second-language version

This file holds §7 and §8; roles and §1–§4 are in `delegation.md`.

## 7. Revising a delivered film

A revision of a few sentences the main session makes itself (when delegating pays: top of
`delegation.md`); the chain in its §1.6 then runs once per unit in the background.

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
- To add a term or a method, write one new scene at a seam between two parts instead of
  reworking a finished scene. No delivered scene is re-voiced or re-rendered, the old part
  renders join unchanged, and the cut is the hard cut the seam already had. Its first line
  picks up the scene before it and its last line hands over to the scene after, so the
  neighbours read as written for it. Measured (one 49 s scene, two languages): narration
  US$0.09; the first-language builder took 32 minutes plus a 7-minute fix round, each render
  6 minutes.
- Before the timeline is rebuilt around a new scene, save the delivered timeline and the basis
  the sound tool re-times effects from. Effects files hold film seconds, so without the basis
  every effect after the new scene plays early by its length, and no check reports it.
- When the user asks to rename a term, check the source material and published definitions
  first: the two names may be different things, and the user's team may use one of them
  loosely. Ask what their team means by it and which method the film should lead with, before
  writing. Then teach their word with the published definition, show the standard spelling
  once, and record the claim about their team in FACTS.md as the user's word.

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
  the same word), the flap boards whose tile count the new word does not fit, and any line typed
  on letter by letter (it loses its spaces). Read every sign on the first sheet against the
  glossary: this list was known and all four still reached the first build. It also swaps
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
- Four longer units, 23 parts, 43.8 film minutes in one session: about US$12 of list-price weight
  per film minute (71 sub-agents; the main session a fifth of the total). What it added:
  - A source file that spans two scenes (written with a longer duration than its scene) ends
    early in the warped build, because the warp maps one scene: 19 blank frames, page colour,
    not even the logo. The layout check, verify, black detection and the freeze scan all pass
    it; the reviewer found it. Join both scenes' maps for such a file, and scan every part
    render and every final for frames of one flat colour.
  - Predict the frozen spans before the first render: freeze-scan the first language's part
    render with a shorter window and map the spans through the warp. A stillness pass on those
    spans, before any render, fixed 14 of them for nothing. It is a floor: the fit itself made
    six more (a row or a plate that now arrives before its words).
  - A fix can undo a neighbour: removing a camera move to clear a frame edge freezes the span;
    drifting a dark card to clear a freeze moves its background and shows the page at the edge;
    re-timing a sign can park the character on it. Every fix brief names the frame-edge check,
    the 15-frame motion pairs and the blank-frame stills, whatever the item is about.
  - What four reviewers kept finding in the second language only: a gloss typed late, so the
    complete sign is up under 1.5 s; a sign that lands seconds before its word, because the new
    sentence puts the term last (land it on the word, not on the beat); wider plates touching
    their neighbours; the character parked on a plate or in the logo corner; an on-screen label
    carried over from the first language that the new film's own numbers contradict.
  - Start fit builders one unit at a time. Twenty at once tripled every layout check and slowed
    the single render queue; the renders, two to four per part, set the wall-clock again.
  - A sub-agent's hand-back channel carries one report. Ask for a second round's report by
    message, in the round message itself, or it is lost.
  - To change a helper that queued jobs will run, write the new file beside it and rename it over
    the old one: shells already running keep the old text, later jobs get the new.
  - A wait loop of the form `while pgrep -f "<command>"; do sleep 5; done` never ends: the
    loop's own shell carries that text on its command line, so `pgrep -f` finds it. Twelve such
    loops from builders polled for ten to thirteen hours after their checks had finished and kept
    their agents open. Brief builders to wait on the job's own pid (`wait`, or `kill -0 <pid>`)
    or on a line in its log, and list the lead session's child processes before closing a run.
