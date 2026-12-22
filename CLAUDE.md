# Generate_Video

Read [AGENTS.md](AGENTS.md) before producing or revising a film, publishing, spending,
deleting or committing: it holds the working agreements shared with Codex (approvals, spend,
delivery, versioning). A film's own `videos/<slug>/AGENTS.md` and its approved brief add to
them, and a later user decision outranks an older note.

## Where to start

- A course film (a narrated series in `videos/<slug>/`): `skills/course-kit` (its `SKILL.md`).
- Making or revising any other film: the `opus-video-pipeline` skill. A product feature film
  (VORTEX and other software) is its feature mode.
- The real VORTEX portal, or how a VORTEX feature works (the manual): `vortex-portal`.
- A broken toolchain: `video-doctor`.

Use the skill folders in [skills/](skills/) and their scripts ahead of an installed copy of the
same name. Check them with `.venv-mv/bin/python skills/check_skills.py` after editing one.

## Who does what

The main session (Fable) writes, directs and judges: script, facts, voice direction, animation
map, verdicts; it rules on each finding and reads every script before it is recorded. Every
sub-agent is started with a named model and none inherits the main session's: Opus for writers,
revisers, builders (`video-implementer`) and auditors that need file access; Sonnet or Haiku for
mechanical work. Fable-grade work that needs only files (fact checks, text reviews, first drafts)
goes to the Claude API through the `delegate` skill. For
product feature films the hands-on work goes to Codex: Astra builds and renders, Terra operates
the Macmini research browser. See
[delegation](skills/opus-video-pipeline/references/delegation.md) and
[codex-dispatch](skills/opus-video-pipeline/references/codex-dispatch.md).

## Shared with Codex

`.agents/`, `.codex/` and `skills/codex-harness/` belong to Codex: read them freely and leave
their edits to Codex unless the user asks. Claude's launcher, cost guard, settings and hooks are
separate and stay as they are.

## What is switched off here

`.claude/settings.json` turns off the plugins and skills this repository does not use. MCP
servers a machine does not need here may be disabled for this folder too (`/mcp` shows the
current state). When a task needs one, ask the user to run `/mcp enable <name>` (for example
`higgsfield`) or to switch the plugin on in `/plugin`.
