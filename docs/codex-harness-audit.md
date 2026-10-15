# Claude → Codex harness audit

Checked 2026-10-08. Target: GPT-6 Astra in Codex; shared media engines and scripts stay local.

## Scope and design

Reviewed the global Claude instructions, relevant settings/hook configuration, this project's
11 memory files, five first-party skills and their supporting script/reference structure,
project instructions, engine pins and sync script. Inventoried 98 top-level Claude skill
manifests; unrelated gstack/app packs were not copied or code-audited. The repo `.claude/`
directory is empty. No credentials, conversation histories or unrelated project memories
were loaded. This is an instruction/portability audit with offline harness checks, not a
fresh validation of every model, remote machine or third-party plugin.

All five repo skill folders initially matched their installed Claude copies. All 21 installed
Codex HyperFrames skill manifests match the corresponding Claude manifests byte-for-byte.
Remotion skills are present in Claude but absent from the current Codex catalog; they remain
an optional task-specific installation. Third-party packs retain their own update mechanism.

Codex discovers five compact entrypoints in `.agents/skills/`; they reuse `skills/` directly.
Root `AGENTS.md` holds project-wide constraints; video-specific facts live in nested files.
No model/config, permissions, global Claude installation, hooks or secrets were changed.
Root `CLAUDE.md` now points Claude at the same versioned project agreements.
Select GPT-6 Astra in Codex itself; prose instructions cannot select the runtime model.
New skills should be detected automatically; restart Codex if the catalog has not refreshed.

## Findings and counterpart

| Claude surface / issue | Codex treatment |
|---|---|
| No root `AGENTS.md`; preferences split between global instructions and auto-memory | Root agreements plus scoped clinic/MV instructions |
| `opus-video-pipeline` requires `/status`, `safe-claude.sh` and an Opus playbook every session | `video-pipeline` uses shared Python directly; local/free media defaults without claims about Codex account billing |
| Script → voice sample → storyboard approval contradicts saved “approve once, then go” preference | One script/facts or plot approval; existing approval carries through local delivery |
| Burned-caption examples conflict with the clinic preference | No subtitle bar by default; separate transcript; requested lyric typography stays supported |
| `video-doctor` hardcodes `~/.claude/skills` and runs the Claude billing guard | Codex doctor checks actual dependencies and installed Codex skills selectively |
| `setup.sh` targets `-a claude-code`, does not ensure Python 3.12, and its no-uv stem fallback can install incompatible torch into the shared environment | Not used by Codex; repair only needed components and isolate newer torch tools |
| H3's long notebook mixes photoreal history, 20-step finals and later approved Acc8 anime | Compact H3 workflow; current MV settings explicitly scoped to its `AGENTS.md`; historical detail loaded for setup/debugging |
| MV `CLAUDE.md` still suggests paid photoreal as default | Codex uses the later local-anime decision; no paid pass inferred |
| `mac-fleet` hardcodes a Claude helper path in prose | Call the repo helper; use its real `FLEET_ENV`/`FLEET_H3_PROJECT` overrides; confirm live host capacity |
| fal job ledger has valuable spend/recovery controls | Reuse unchanged runtime: exact quote + cap, one submit, recover unknown outcomes, preserve film timing |
| `qa_face.py` uses a separate environment | Codex skill explicitly selects `~/.venvs/restyle-qa/bin/python` |
| Two generated HyperFrames instruction files repeat a complete skill catalog | Reduced each from 107 to 23 lines, retaining timing, determinism, pinned checks and persistent preview rules |
| Claude Stop hook writes gstack timeline state | No Codex hook port: it is Claude/gstack bookkeeping, not part of rendering correctness |
| Saved Fable-review preference for major route/spend/toolchain decisions | Fable is not an available Codex model here; do not invent the reviewer or silently substitute a model. Surface the limitation if that review is requested; routine edits do not require it. |
| `sync.sh pull` uses `rsync --delete` | Documented overwrite risk; Codex files remain outside its destinations |

The shared test `test_models_override_needs_test_mode` assumed the real H3 pricing profile
had no `live_check`. That became false after legitimate calibration. Its assertion now checks
which profile file is loaded, preserving the test's purpose: overrides work only in local
test mode. Pricing was not changed. The later composition fix below changes shared production
code; repo files are intentionally newer than installed Claude copies. Review before `sync.sh pull`.

## Current official guidance applied

- Keep always-loaded instructions small, remove redundant stops and load details conditionally.
  Define completion and scope without prescribing every step. See OpenAI's September 11
  [Astra skills and prompts guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
- Use precise skill triggers and progressive disclosure; repository skills belong in
  `.agents/skills/`. Optional UI metadata and extra helper code are unnecessary here.
  See [Build skills](https://learn.chatgpt.com/docs/build-skills).
- Root-to-working-directory instructions accumulate; use scoped files rather than a global
  Claude fallback that could load incompatible instructions. See
  [AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
- Calibrate verification to the change and preserve initiative after authorization. See
  [GPT-6 Astra prompting](https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra#prompting-best-practices).

## Validation

Passed: all five skill-creator frontmatter validations, local Markdown links, all 21 shared
executable Python CLI help entrypoints (face QA in its own environment), all 22 existing
offline fal tests, and `git diff --check`.
No paid generation, remote dispatch, dependency installation or production video render was
needed for this migration. Instruction-only changes do not demonstrate end-to-end creative
quality or live Codex skill-selection behavior.

Manual routing cases for later workflow evaluation:

| Request | Expected behavior |
|---|---|
| “Make a zh-TW explainer” | HyperFrames router + `video-pipeline`; script/facts gate, then local delivery |
| “Approved, finish the video” | Resume artifacts; no second storyboard approval |
| “Restyle N08 as local anime” | `h3-local-restyle`, current MV preset; no fal submit |
| “Quote a fal restyle” | `render-to-real`; prepare concrete quote, no spend without cap |
| “Use the other M6 for N05” | `mac-fleet`; check, dispatch, pull/verify, tool-owned cleanup |
| “Fix torchaudio import” | `video-doctor`; preserve pinned shared environment |
| “Fix a README typo” | No video workflow, full render, or unconditional doctor |

These cases were reviewed against the instructions, not executed as fresh model runs.

## Follow-up conflict fixes — 2026-10-08

User authorized fixes after reviewing the X/Reddit comparison. The shared
[project contract](../skills/opus-video-pipeline/references/project-contract.md) now resolves
the six findings for both agents, without editing globally installed third-party skills:

| Finding | Implemented resolution |
|---|---|
| Engine SFX discarded | Repeatable `compose.py --sfx` effects-only stems, shared offset, explicit mix provenance; no duplicate engine narration/music |
| Repeated approval gates | Root agreements and contract explicitly override upstream storyboard/voice/final-render pauses after story approval |
| Competing briefs/audio | One canonical brief with relative links for engine/legacy locations; explicit timing owner and skipped upstream TTS/sync stages |
| Skills ahead of pinned CLI | Keep project pins; skip automatic updates; `HYPERFRAMES_SKIP_SKILLS=1` during init; inspect pinned command support |
| Provider/cost defaults | Select explicit providers, constrain fallback chains, preserve quoted service/batch/USD-cap approval |
| Over-broad engine routing | Preserve requested/existing engine; HyperFrames routing does not require a migration |

The shared Claude pipeline entrypoint now follows the same brief and approval contract.
Root `CLAUDE.md` selects maintained repo skills/scripts over stale installed copies.
No existing production project's brief, timing, source media or engine pin was migrated.

Validation passed: six new local FFmpeg integration tests and all 22 existing offline fal
tests; five Codex skill frontmatter checks, local Markdown links and `git diff --check`.
Audio tests measure encoded signal amplitudes and event times, covering multiple stems,
gain, padding without looping, trimming, positive/negative offsets, voice/bed/effects mixing,
normalization, no duplicated engine audio and input-overwrite rejection. Short clips also
exposed an offset-correlation bounds bug; clips as short as 1 ms now return inconclusive
instead of failing. No provider calls are involved in these audio tests.

A separate 4-second synthetic render passed full decode and `verify.py`: H.264/yuv420p,
320×180 at 30 fps, 4.000-second audio/video, measured 0 ms lag, −14.0 LUFS and −6.5 dBTP.
Its contact sheet was visually inspected. Audio was verified by signal measurements;
perceptual listening and production-video creative quality were not evaluated.
Instruction routing/precedence was reviewed statically, not benchmarked in fresh agent runs.
