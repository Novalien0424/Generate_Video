# Opus 5.5 and project CLAUDE.md (researched 2026-10-04)

Only what `~/.claude/CLAUDE.md` and `opus55-playbook.md` don't already say. All sources are primary Anthropic docs.

## 1. What's different about Opus 5.5

- **Effort is the only thinking control.** Thinking is always on and the default effort is medium [3][5]. At the same level it thinks more than Opus 5 did, especially at xhigh and max, so use those only where they measurably help [2]. To get less thinking, lower effort; prompt lines like "don't overthink" or "think carefully" are weaker [2].
- **Scale:** 1M context, 128K output [12]. It holds up on multi-hour runs with parallel subagents (testers ran it 18 hours unattended), and it delegates and checks its own work better than Opus 5 [1][2]. It reads charts, diagrams and screenshots more accurately; crop and zoom tools still help [2].
- **Failure modes:**
  - Early stops: it ends with a summary announcing the next step, an offer to continue, or a question that blocks nothing. Keep a checklist and name which stops you want [2].
  - It acts fast on loose specs; name the sources to read first [2].
  - Generic visual defaults: "avoid a generic AI look" swaps one default for another. List the specific patterns to avoid [2].
  - Carried over from Opus 5: scope creep, over-checking, over-delegation, long documents [2][4].
- **Stop doing:** "CRITICAL/MUST" in capitals and "if in doubt, use X", which make tools fire too often [6]. Drop "double-check" or "verify with a subagent" boilerplate [4]. Don't ask it to "show your reasoning": it can refuse [2].
- **Do more of:** state the outcome, the limits, the check and when it's done, with a reason for each rule [6][8].

## 2. CLAUDE.md

- **Context, not configuration.** Claude reads it but nothing forces compliance; anything that must happen every time belongs in a hook [7][9].
- **Where things go:** CLAUDE.md gets commands Claude can't guess, non-default conventions and gotchas. Procedures and reference go in skills, rules for one subtree in `.claude/rules/` with `paths:`, and corrections in auto memory [7][9]. Leave out what the code shows, file tours, volatile facts and tutorials [8].
- **Size:** under 200 lines, with headers and bullets. `@imports` don't save context [7]. Test each line: "Would removing this cause mistakes?" [8]
- **Loading:** user file, then project file, then `CLAUDE.local.md`. Files in the launch folder and every folder above it load at startup. Files in subfolders load only when Claude reads a file there. After `/compact`, only the root file is reloaded [7]. **So a CLAUDE.md in `videos/y-sin-embargo-mv/` stays invisible to a session launched at the repo root until Claude opens a file in that folder.**
- **Subagents** get CLAUDE.md but not auto memory, so any rule they need must live in CLAUDE.md (the Explore and Plan agents skip CLAUDE.md as well) [7][10].
- **Getting rules followed:** make them concrete, checkable and free of contradictions [7]. Use "IMPORTANT" on one line at most; a rule Claude keeps ignoring usually means the file is too long [8]. Check loading with `/context`; `/doctor prompt-audit` flags rules written for older models [7].

## 3. Long runs and delegation

- **Verification:** use a pass/fail check and ask for evidence such as command output or stills [8]. Ways to enforce it: in the prompt, a `/goal`, a Stop hook, or a fresh reviewer subagent that reports only correctness gaps [8].
- **State:** keep a progress file, a JSON status file and git. A fresh session that reads them often beats compaction [6]. Rewind doesn't capture files written by Bash or Blender; commit them [8].
- **Unattended:** a turn that ends in text is a report, not completion; a background job still running means not done [2]. After two failed corrections, `/clear` and rewrite the prompt [8].
- **Subagents** suit verbose output and independent research. Keep iterative, shared-context work in the main session [10]. Each spends usage [11]. Caps: `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` (default 20), `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (default 3). Resume a finished subagent with SendMessage [10].
- **Limits:** from v2.1.234, Claude Code resumes on its own when the usage limit resets (`/rate-limit-options`). The cache lasts one hour, so after a long break resuming from a summary is cheaper than reloading the full session [11]. Name sessions with `/rename` and reopen them with `claude --resume` [8].

## Rules to put in a project CLAUDE.md

```
- Build each shot from `blender/shots/<ID>.py`; edit the script and regenerate, never patch only the .blend.
- Keep `work/PROGRESS.md` as the shot checklist (todo → built → checked → rendered); update it after every shot.
- At session start, read `work/PROGRESS.md` and `git log -5` before changing anything.
- Commit shot scripts once a shot passes; rewind does not capture files Blender writes.
- A shot is done when its key-frame stills are rendered, viewed and their paths reported.
- Check each shot with a pass/fail command: frame range and fps match its song section; no missing files in the Blender log.
- Render drafts (low samples, half resolution) first; run the full-quality render once, after the draft passes.
- Run long renders in the background under `caffeinate -i`, log to `renders/`, and wait for completion before reporting.
- If checklist items are open and nothing blocks you, start the next shot instead of ending with a summary.
- Ask before changing the approved story, using a paid service or deleting renders or assets; otherwise ask only when blocked.
- Use subagents only for sizeable independent work (asset research, batch frame review); do small edits and checks yourself.
- Log each AI-generated texture, image or model with its tool and prompt in `blender/ASSET_CREDITS.md`.
- Write style rules as named patterns to avoid; when a frame looks generic, add that pattern to the list.
- When compacting, keep the shot checklist, approved story decisions and the current render command.
```

## Sources

[1] https://www.anthropic.com/claude-opus-5-5
[2] https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
[3] https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5
[4] https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
[5] https://platform.claude.com/docs/en/build-with-claude/effort
[6] https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
[7] https://code.claude.com/docs/en/memory
[8] https://code.claude.com/docs/en/best-practices
[9] https://code.claude.com/docs/en/features-overview
[10] https://code.claude.com/docs/en/sub-agents
[11] https://code.claude.com/docs/en/costs
[12] https://platform.claude.com/docs/en/models/opus-5-5/overview
