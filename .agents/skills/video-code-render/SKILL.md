---
name: video-code-render
description: Render or edit footage, 3D shots, diagrams or canvas animation using FFmpeg, Blender, Manim, p5.js, Three.js or custom code.
---

# Code rendering

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md) and local film instructions. Keep the existing builders. Derive each frame boundary once from the narration, song or approved edit. Check actual clip lengths and judge the [motion between poses](../video-pipeline/references/direction.md#stage-the-move).

- **FFmpeg and recorded screens.** Probe frame timestamps, rotation, range, matrix and audio before editing. Align time bases and formats before joining. Keep native cadence when appropriate. Convert colors before tagging them. Save source ranges and the transform used by both picture and annotations. See [recorded timing](../video-pipeline/references/recorded-timing.md) for edits and [technical notes](references/finishing.md) for scaling, type and captions.
- **Blender.** Use `PYTHONDONTWRITEBYTECODE=1 /Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 -P <builder.py>`. Block camera, lens, contact and action with handles before materials and lighting. Check a moving draft from the edit camera. Use [shot construction](../../../skills/blender-shots/SKILL.md), [5.x notes](../../../skills/blender-shots/references/blender-5x.md) and [toon look](../../../skills/blender-shots/references/toon-look.md) as relevant. Trace authorized marks with `trace_logo.py` and inspect the contour at final scale.
- **Manim.** Use `.venv-mv/bin/python -m manim`. Keep matching objects or terms identifiable through transformations. Time each scene to its measured span. Check LaTeX for `MathTex` or a real TC font for `Text`.
- **Canvas, p5.js and Three.js.** Seek from explicit time with seeded state. Resolve local fonts and assets before capture. Test a nonsequential seek against the same frame reached in order. For a requested external toolkit, check [route overrides](../../../skills/opus-video-pipeline/references/toolkit-routes.md).

Use the film’s resumable queue where available. Check the joined frames and [final mix](../video-pipeline/references/review.md) in the delivered crop.
