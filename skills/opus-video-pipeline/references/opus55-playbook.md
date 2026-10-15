# Opus 5.5 video playbook — what the community converged on (checked 2026-10-02)

Opus 5.5 does not emit pixels or audio. It writes programs that draw frames, scripts and
storyboards, and it directs tools. Every rule below comes from public write-ups of the first three
weeks after launch; sources at the end.

1. **Work in Claude Code, not the chat app.** Long agentic runs, files on disk, sub-agents, skills.
2. **Words before pixels.** Script → fact check → timestamped storyboard (narration, on-screen
   text, visual, motion, transition per scene) → user approval → build. Give the approved narration
   to the build step; never let the build invent narration.
3. **Narration is the clock in explainers.** Generate and measure the voice first; build each scene
   to the duration the voice actually took (`narrate.py` → `scenes.json`). Music videos invert this:
   the song is the clock.
4. **A frame is a pure function of time.** Seekable `seek(t)` / `useCurrentFrame()`; no wall clock,
   no animation-frame loops, no unseeded randomness. Headless browser screenshots each frame, FFmpeg
   encodes. This is what makes re-renders identical and fixes surgical.
5. **Preview cheaply, then render.** Stills / snapshot sheets / draft-quality renders first; full
   delivery render once. Each full render of a long video spends real subscription usage.
6. **Critic loop.** After rendering, look at frames at scene starts and key moments and check the
   audio against the script (`verify.py` contact sheet + report). Fix the scene, not the whole video.
7. **Narration style.** Ask for flowing, explanatory sentences — "narrate like a university
   professor" — and ban "Claude-isms": strings of short punchy sentences, number stacking, hype. For
   Traditional Chinese, run the script through the user's `speak-human-tw` skill if installed.
8. **Accuracy is a gate, not a hope.** Educational videos need separate review of facts, formulas
   and pronunciation (names, terms, numbers). Keep `FACTS.md`: each claim with its source or
   derivation; the user signs off before narration is generated.
9. **One concept per video, spoken to "you".** Short explainers that teach one idea well beat
   surveys; second-person narration holds attention.
10. **Effort is a budget.** `/effort` high/max helps on script, storyboard and tricky scenes; routine
    scene code doesn't need max. On a subscription this is usage, not money — but limits are real.
11. **Separate what Opus made from what other tools made.** Viral demos often hide a TTS voice or a
    video model; this skill keeps every non-Claude component local and free unless the user asks.

Typical educational stacks seen in reviewed cases: Manim + edge-tts (calculus lesson); Remotion +
React/SVG + local CosyVoice (six-minute language lesson); diagrams + Qwen3-TTS (VAE explainer).

Sources: @deedydas workflow thread (2026-09-29); magiccreator.ai "How to use Claude Opus 5.5 to make
videos with code" (2026-09-28); @stretchcloud on seek(t) determinism (2026-09-28); @KevinK1v2 on
explainer pipelines (2026-09-28); @aj_dev_smith (/effort max, ~700k tokens per MV); athemeroy/
awesome-opus-5-5-videos (1,242 posts, 160 reviewed cases, snapshot 2026-09-25);
zhuyansen/awesome-claude-video-skills (180 repos, security-graded, updated 2026-09-30);
notpritam/forge ("one concept, second-person narration").
