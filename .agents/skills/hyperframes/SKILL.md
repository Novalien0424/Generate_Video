---
name: hyperframes
description: Build, edit, preview or render HTML video with HyperFrames, or select a route for a new undecided video. Preserve existing engines.
---

# HyperFrames for this repository

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md),
then the installed [upstream router](../../../skills/vendor/hyperframes/hyperframes/SKILL.md).
Upstream slash names identify sibling folders under `skills/vendor/hyperframes/`; read their
`SKILL.md` directly. They need no separate installation or slash-command tool.
Missing bundle: run `.venv-mv/bin/python skills/codex-harness/setup.py install --engine hyperframes`.

Read only the selected workflow and relevant domains: `hyperframes-core` for timing/layout,
`hyperframes-keyframes`/`hyperframes-animation` for motion, `hyperframes-cli` for checks/render,
`hyperframes-creative` for design, `hyperframes-audio` for effects, `media-use` for assets.
The bundle includes narrative, music, footage, deck, Figma and migration routes.

Use the project's exact CLI pin and its `--help`/`docs` when bundled guidance differs.
Set `HYPERFRAMES_PYTHON` to the absolute `.venv-mv/bin/python` and
`HYPERFRAMES_SKIP_SKILLS=1`. Skip upstream skill refreshes, automatic upgrades and repeated
creative approval gates. `video-pipeline` keeps ownership of narration and delivery audio.

Run the pinned composition checks, render locally, inspect frames/transitions and return
the result to pipeline composition/QA. Check a persistent preview's status when handing one
off. Publishing, hosted media and paid providers require the task's specific authorization.

Measured on 0.8.183: strict checks require stable IDs for editable timeline elements. Put
nested scenes in `compositions/` and give each host a matching `data-composition-id`;
additional root-level HTML compositions fail the multiple-entry-point check.
Static sub-composition hosts use `data-no-timeline="true"`; otherwise the renderer waits
45 seconds for an unregistered child timeline even when the composition check passes.
