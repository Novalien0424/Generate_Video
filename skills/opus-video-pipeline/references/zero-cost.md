# Zero-extra-cost operation (personal use)

Goal: each video consumes only Claude subscription usage. External music (Suno) is outside scope.

| Component | Runs | Cost |
|---|---|---|
| Claude Code + Opus 5.5 (planning, code, sub-agents) | Anthropic, via your Pro/Max login | Counts toward plan usage limits; no per-token bill while /status shows the subscription |
| HyperFrames CLI + local render | your Mac (Chrome + FFmpeg) | Free, Apache-2.0 |
| Remotion | your Mac | Free for personal use (individuals / ≤3-person companies) |
| Manim CE | your Mac | Free, MIT |
| TTS: say / Kokoro / CosyVoice / Qwen3-TTS / mlx-audio | your Mac | Free |
| TTS: edge-tts | Microsoft online service | Free, unofficial |
| ASR: WhisperX / SenseVoice (sherpa-onnx) / whisper.cpp | your Mac | Free |
| librosa, FFmpeg, scripts in this skill | your Mac | Free |
| Suno | external | your Suno plan (not counted) |

## Traps that create charges (cost_guard.sh checks the first four)

1. `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN`) in the environment that launches Claude Code →
   API billing instead of the subscription. Launch with `scripts/safe-claude.sh`; confirm `/status`.
2. Routing variables (`ANTHROPIC_BASE_URL`, Bedrock/Vertex/Foundry flags) → billing elsewhere.
3. Paid provider keys visible to skills: a Gemini key makes HyperFrames generate BGM with Lyria; AWS
   keys enable Lambda rendering; OpenRouter/fal keys invite image/video models.
4. HeyGen sign-in: HyperFrames prefers HeyGen-hosted TTS/BGM/video when signed in (`heygen.video` is
   metered). Choose offline/local when asked.
5. "Usage credits" / extra usage enabled on your Claude plan → after the limit, usage continues at
   API rates. Keep it off; a limit then just pauses work until reset.
6. `claude -p` / Agent SDK loops: today they draw from plan limits (the June 2026 change was paused),
   but the policy may change. Run this pipeline interactively.
7. Cloud render commands: `hyperframes cloud render`, `hyperframes lambda`, Remotion Lambda / Cloud Run.

## Spending subscription usage wisely

- Approve script and storyboard before any frame code; most waste is building the wrong thing.
- Iterate per scene (`narrate.py --scene`, re-render one scene, re-concat) instead of whole videos.
- Use stills / draft renders for review; one delivery render at the end.
- `/usage` shows where you stand. Big runs are big: a 5-minute agent-swarm MV used ~1.4B tokens
  (mostly cache reads); a 3-hour game build ~128M. Keep sub-agent fan-out proportional to scenes.
