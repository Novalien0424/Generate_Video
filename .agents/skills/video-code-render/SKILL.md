---
name: video-code-render
description: Render video scenes with Manim, Blender or FFmpeg. Use for those requested engines, mathematical animation, 3D shots or footage assembly.
---

# Code rendering

Read the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md)
and the video's nested `AGENTS.md`. `video-pipeline` owns story approval, timing and delivery.
Keep the existing engine and source builders. Use narration spans or the approved shot list;
convert seconds to frame boundaries once and verify actual clip lengths before assembly.

- **Manim:** use `.venv-mv/bin/python -m manim`, one `Scene` per narrated scene. Animate to
  the measured span, using a deliberate hold only for the remainder. `MathTex` needs LaTeX;
  use `Text` with an installed CJK font for Chinese. Match size/fps across clips.
- **Blender:** use `/Applications/Blender.app/Contents/MacOS/Blender -b --python-exit-code 1 -P <builder.py>`
  with `PYTHONDONTWRITEBYTECODE=1`. Edit Python builders; preserve shot handles, camera/action
  continuity and asset licences. Prefer the project's resumable queue and assemble tools.
- **FFmpeg:** inspect inputs with `ffprobe`; match fps, size, pixel format and time base before
  concatenation. Preserve source media and audio. Keep filters and edit decisions in a script.
  Check `ffmpeg -filters` before caption burn: the installed 9.0.1 build lacks libass/drawtext.
  An isolated alternative is transparent caption PNGs in ffconcat, each with `option framerate 30`
  and frame-quantized duration, an explicit blank terminal image, then `fps=30` and `overlay`.
  Match the actual project fps; validate a short rendered sample before the full pass. Do not
  replace the global FFmpeg just to obtain subtitles.

Use current official engine docs for new APIs; do not upgrade an existing project incidentally.
Long local renders use `caffeinate -i`; save the command, job state and outputs in
`work/PROGRESS.md`. Validate affected stills, transitions, full decode and final audio through
the pipeline. A successful process exit alone does not establish visual quality.

For product-interface reconstruction, use an actual product screenshot as the scale reference,
not a marketing hero or the surrounding presentation's type ramp. Keep native CSS sizes and
apply one explicit viewport scale; verify resolved fonts with Chrome's
`CSS.getPlatformFontsForNode`, since a declared family can silently fall back. In the 2026-10-22
Copilot correction, 16 px message text at 125% produced 20 px output, replacing 64 px cards;
all 38 original dialogue views fit. Respect a user's desktop-fidelity requirement over generic
phone-readability defaults, and keep teaching labels outside the simulated application.
