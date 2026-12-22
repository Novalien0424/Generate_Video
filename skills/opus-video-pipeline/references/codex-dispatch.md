# Codex workers: Astra builds and renders, Terra drives the research browser

Contents: who does what · preflight · Astra · Terra · writing a brief · accepting work · limits

For a product feature film the main session directs and two Codex workers do the hands-on work
(user, 2026-12-18). Other film types keep `video-implementer` (delegation.md) unless the user
says otherwise.

| Work | Who |
|---|---|
| Brief, story, script, facts, capture plan, storyboard with animation map, verdicts, delivery | main session (Fable) |
| Operating the portal: rehearsing, takes, stills, marks, filing captures | Terra (`agent-model` role `terra`) through the Macmini research browser |
| Composition code, checks, renders, compose, harness QA | Astra (`agent-model` role `astra`) |
| Review of the encoded film | a fresh sub-agent with `model: "opus"` (review.md); the main session rules on each finding |

A Codex run starts with the repository's `AGENTS.md` and Codex's own skills in `.agents/skills/`
(`video-pipeline`, `vortex-portal`, `vortex-operations`, `video-interaction-mapper`). It knows
nothing of this conversation: the brief is all it has. Those skills belong to Codex; read them,
don't edit them.

## Preflight (once per session)

```bash
codex --version && codex login status
~/.local/bin/agent-model resolve astra && ~/.local/bin/agent-model resolve terra
grep -E '^(model|sandbox_mode|approval_policy)' ~/.codex/nova-auto.config.toml
```

The login should be the ChatGPT plan (an API key would make every run metered spend: stop and
ask), and the profile's `model` should equal the Astra alias.

## Astra: build and render

```bash
P=videos/<slug>; W="$P/work/codex"; mkdir -p "$W"      # from the repository root
caffeinate -i codex --profile nova-auto exec -C "$PWD" -o "$W/<task>.report.md" - \
  < "$W/<task>.brief.md" > "$W/<task>.log" 2>&1
```

Start it as one background shell job from the repository root and read the report when the job
ends. `nova-auto` is the user's unattended Astra profile (full local access, no prompts). Run it
exactly as written, with no sandbox flag: an override is flagged by the user's auto-mode rules,
and the narrower role profile cannot finish a film (measured: under `workspace-write` the `say`
voice wrote 78-byte WAVs and the render stopped at narration, and `exec` cannot answer an
approval prompt). One Astra job per film folder at a time.

## Terra: the research browser

```bash
P=videos/<slug>; W="$P/work/codex"; mkdir -p "$W"      # from the repository root
~/.local/bin/agent-model run terra -- exec --approve-for-me -C "$PWD" \
  -o "$W/<task>.report.md" - < "$W/<task>.brief.md" > "$W/<task>.log" 2>&1
```

`--approve-for-me` is required: without it every browser tool call is cancelled ("interactive
approval is unavailable in exec mode"). One Terra job at a time: the browser is shared, and one
recording runs per conversation. Do a single read (one label, one page) yourself with the
`vortex-portal` skill; a dispatch costs more than a lookup.

Every Codex run sends what it reads to OpenAI. On the demo portal that is the pages, the camera
pictures and the account name: say so in the delivery report. The Reseller portal shows real
customer names: operate it from the main session unless the user has said Terra may, and keep
uncleaned Reseller captures and the name map away from Astra.

## Writing a brief

Write it as you would to a capable colleague who has not seen the project: the goal and what it
is for, where things are, what is already decided, what done looks like, what to send back.
Point at files instead of pasting them. Leave out anything the worker's own skills already say.
OpenAI's guide for Astra
(developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md, "Prompting best
practices") asks for three things these templates carry: how the result will be verified, what
to do when part of the task is blocked (finish the rest, substitute nothing unasked), and how
each animation should move, checked between frames.

Astra build brief:

```markdown
Goal: build and render <film> in videos/<slug>/ for <audience and placement>.
Decided, do not change: SCRIPT.md, STORYBOARD.md (animation map), TREATMENT.md, the voice in
work/, captures and marks in shared/vortex/. If one of them cannot be built as written, say
why, finish the scenes it does not affect, and leave the substitution to me.
Yours: the composition code under <engine dir>, checks, the render, compose and verify.
Use the repository's video-pipeline skill and the film's own instructions.
Product screens follow skills/opus-video-pipeline/references/screen-in-picture.md; the map
names each shot's plate, marks step, zoom target and wait label.
Done: renders/final.mp4 at <WxH, fps>, verify.py passing, a contact sheet of every scene, and
the frames around each named cue checked for motion between them (pointer path, zoom, the
moment a result appears), not only the stills.
Limits: local tools only, no paid or hosted service, no browser or portal, no edits outside
videos/<slug>/, no commits. Read only videos/<slug>/, skills/ and files this brief names: not
.env, not another film's folder.
Report: paths; ffprobe size, fps, duration, codec; each check with its result; every warning;
what you could not do or did not test.
```

Terra capture brief:

```markdown
Goal: capture <feature> on the VORTEX demo portal for a film. Follow the repository's
vortex-portal skill for sign-in, limits and filing.
Set-up: your own tab, interface language <en|zh-TW>, site <name with cameras online>,
viewport 1440×900.
Rehearse these steps first:
<numbered steps, each with the control's expected label and the result that should appear>
If a label or a result differs from this plan, stop, record nothing and report the differences.
If the rehearsal matches, record one clean take per step group (no action overlay), and a 2×
still before and after each step with the pointer parked off the control. Log for each step: the control's box in CSS
pixels, the click point, the time in the take, and the time the result first shows.
Allowed: reading, searches and filters that save nothing. Not allowed: creating, editing or
deleting anything, exports, typing a password. A dialog that asks to confirm a change: cancel
it and report.
Finish: leave the portal (about:blank). File every capture into videos/<slug>/shared/vortex/.
Report: a table of files with pixel size and duration, the capture ids, the marks file path,
what each page showed in its own words, anything that surprised you.
```

## Accepting work

A report is a claim. Before a result is used:

- Astra: `ffprobe` the file yourself, read the contact sheet and cue frames, run
  `git status --short` and question any path outside the film folder, then go to review.md.
- Terra: `ffprobe` each take and `sips -g pixelWidth -g pixelHeight` each still, look at every
  still, read `captures.jsonl`, and list the browser tabs
  (`mcp__claude_ai_Macmini_Research_Browser__browser_tabs`, `list`): no portal page stays open.
- A worker that says a step was blocked or refused: report that to the user. Do not carry the
  step out another way.

A few-line fix (a label, a cue, a zoom scale) the main session makes itself and re-renders with
the command in Astra's report. New motion goes back as a brief that names the report it
follows, the frame or file at fault and the wanted result.

## Limits

- Codex runs use the user's ChatGPT plan: no metered spend, but say in the delivery report that
  Codex was used and for what.
- The `codex` plugin (`codex:rescue`) is for coding help. It cannot take a profile, so film
  builds go through the commands above.
- The measurements here were taken with codex-cli 0.179.0. After a Codex update, repeat one
  short Astra run and one Terra tab listing before a film depends on them.
