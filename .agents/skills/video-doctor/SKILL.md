---
name: video-doctor
description: Diagnose and repair video toolchains, restore pinned references or validate engine upgrades in Generate_Video.
---

# Video doctor

Run from the repo root. Reproduce the failing component with its exact project command. For a general check, run `.venv-mv/bin/python skills/codex-harness/setup.py check` and `uv pip check --python .venv-mv/bin/python`. Test imports along the affected route. A missing optional dependency matters only when used.

- Keep Python 3.12, torch/torchaudio 2.8.* and torchvision 0.23.* together. Isolate audio-separator. Avoid the legacy Claude `doctor.sh` and `setup.sh` for Codex.
- Restore a missing reference bundle with `.venv-mv/bin/python skills/codex-harness/setup.py install --engine hyperframes` or `--engine remotion`. Preserve local drift. Versioned snapshots coexist. The reference pin, fixture packages and an in-production film's dependencies have separate lifecycles.
- For HTML, run the project's pinned CLI with [local settings](../hyperframes/SKILL.md). Inspect `doctor --json`'s `.ok` and the relevant subcheck. For Remotion check exact package alignment and the project browser runtime. [Known repair cases](references/repairs.md) cover speech, fonts, Blender, FFmpeg and SDK failures.

Rerun the failed operation after repair. For an engine change compare decoded frames on the same inputs, including a transition. Test the affected engine with `caffeinate -i .venv-mv/bin/python skills/codex-harness/smoke.py --engine NAME`. Choose `hyperframes`, `remotion`, `manim` or `blender`. [Fixture setup and tests](../../../skills/README.md#codex) · [Review](../video-pipeline/references/review.md)
