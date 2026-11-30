# What a run costs, and several builders at once

This file holds §5 and §6; roles and §1–§4 are in `delegation.md`.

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
- Where a kit leaves a choice, parallel builders each make it differently (six builders drew one
  customer two ways, one hopper two ways, one window two ways). In the build brief, name one part
  as the owner of each shared picture and tell the others to read that call.
- Builders judge stillness by their own actions and miss it; the freeze scan judges the whole
  frame. Six first renders had eleven frozen spans after six reports of "nothing still". Put the
  measurement in the build brief: at each long beat, two snapshots 15 frames apart with a mean
  difference above 0.8 of 255. Every builder that measured cleared its spans in one round.
- Say what the picture should look like, not an inequality. "Its dials larger than the machine's
  face" was met to the letter in two parts and read as one giant green gauge in both.
- A second list goes to the fix builder that took the first (under about 250 k), not to a third
  agent and not back to the first builder (400 k and more after a build).
- Queue a part's re-render only when its fix is final: a render started before the lead has read
  the fix is the one that gets thrown away.
- The lead's sheet read and the independent review find different things: the lead caught the
  teaching mistakes, the reviewer caught breaches of rules the lead had written and not checked.
  A reviewer given a tool-call budget (about 70–90) cost a fifth of an unbudgeted one.
