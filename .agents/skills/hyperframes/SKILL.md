---
name: hyperframes
description: Author, preview or render HyperFrames HTML video. Route new videos with no chosen engine.
---

# HyperFrames

Follow the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md) for engine choice and audio ownership. Keep the existing renderer and CLI pin. For pipeline projects, [video-pipeline](../video-pipeline/SKILL.md) owns narration, song timing and export.

For HyperFrames authoring, use the [0.10.36 authoring reference](../../../skills/vendor/hyperframes-0.10.36/hyperframes/SKILL.md) for the render contract and only the relevant `references/types/` or domain file. `format.md` and `runtimes.md` cover implementation. CLI flags live under [hyperframes-cli](../../../skills/vendor/hyperframes-0.10.36/hyperframes-cli/SKILL.md). Restore missing references from the repo root with `.venv-mv/bin/python skills/codex-harness/setup.py install --engine hyperframes`.

These are technical references. Run the project's pinned binary directly. Skip upstream launchers, events, feedback, account calls, hosted fallbacks, refreshes and additional approval gates. Paid analysis needs the user's explicit request. Set these variables from the repo root.

```sh
export HYPERFRAMES_PYTHON="$PWD/.venv-mv/bin/python"
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1
```

For an older music project, restore the retired analyzer with `setup.py install --legacy --engine hyperframes`. Reuse its `audiomap.json`. The 0.10.36 `beats --json` command returns beat times and tempo without that file’s song sections or key moments.

Give each editable clip a stable ID. Mount nested scenes from `compositions/` with matching IDs. Seek from a paused registered timeline. An unanimated host on 0.8.183 needed `data-no-timeline="true"` to avoid a 45-second wait. Check older flags against local `--help`.

From the composition directory, run `check --at-transitions --frame-check --strict --no-cache` on 0.10.36. Read the sample count and warnings. Inspect changed moments with `snapshot --at` or a whole new film with `snapshot --review`. For a requested preview, verify the running URL. For a deliverable render locally at delivery quality and compare the encoded transition with the snapshot and source.
