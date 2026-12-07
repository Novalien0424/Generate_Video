# Cost policy (user rules of 2026-10-15)

| What | Default | Paid route allowed when |
|---|---|---|
| **Visuals** | Code-rendered locally: HyperFrames, Remotion, Manim, p5/p5.brush, Three.js, Blender | Paid video generation (fal, Higgsfield; models such as Seedance, hosted H3, Veo, Kling, LTX) only on the user's explicit instruction naming the service, plus a quoted batch with a USD cap |
| **Voice** | Demo: macOS `say`, edge-tts, Kokoro, local TTS via `narrate.py --engine cmd` | Final: ElevenLabs / Azure TTS after the user OKs the demo and a blind A/B (references/audio.md) |
| **Music / song** | Demo: code (Tone.js) or local models (ACE-Step); MusicGen is CC-BY-NC and not installed | Final: Suno (user's plan) / ElevenLabs Music after the user OKs the demo |
| **SFX** | Local files or local models | Final: ElevenLabs SFX |
| **Never** | Local video generation (ComfyUI, LTX, any local video model): retired 2026-10-15, it did not pass the quality round. MiniMax H3 on any route, local or hosted (user, 2026-12-07: the quality is bad). media-use `resolve --type video` / `hyperframes videogen` (their ladders reach local LTX) | — |

Paid audio in a final needs the user's explicit OK of the local demo (Claude's review does not
count). Then:

- **In-plan credits** the user already pays for (Suno downloads): say what you'll use, then proceed.
- **Metered APIs** (ElevenLabs characters, Azure TTS): quote the batch (characters × rate) and ask
  first. Where BRIEF.md records the user's standing OK for that provider on this project, state
  the estimate, proceed and record the spend. A series keeps its approved voice without a new demo.
- **Call the provider explicitly**: `narrate.py --engine cmd` with the provider's script, or a
  resolver's explicit `--provider`. Never rely on auto-detection: media-use picks ElevenLabs by
  itself when `ELEVENLABS_API_KEY` is set and the `elevenlabs` package imports, and Remotion's
  voiceover guide defaults to ElevenLabs. Never install `elevenlabs` into `.venv-mv` for a demo.

A key in the environment is never permission by itself; a demo never uses a paid provider.

| Component | Runs | Cost |
|---|---|---|
| Claude Code (planning, code, sub-agents) | Anthropic, via your Pro/Max login | Counts toward plan usage limits; no per-token bill while /status shows the subscription |
| HyperFrames CLI + local render | your Mac (Chrome + FFmpeg) | Free, Apache-2.0 |
| Remotion | your Mac | Free for personal use (individuals / ≤3-person companies) |
| Manim CE, p5.js, Three.js | your Mac | Free, open source |
| TTS: say / Kokoro / BreezyVoice / mlx-audio | your Mac | Free |
| TTS: edge-tts | Microsoft online service | Free, unofficial (demo voice) |
| ASR: WhisperX / whisper.cpp | your Mac | Free |
| Suno, ElevenLabs, Azure TTS | external | Final audio only, per the rule above |

## Traps that bill outside the subscription (cost_guard.sh checks them)

1. `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN`) in the environment that launches Claude Code →
   API billing instead of the subscription. Launch with `scripts/safe-claude.sh`; confirm `/status`.
2. Routing variables (`ANTHROPIC_BASE_URL`, Bedrock/Vertex/Foundry flags) → billing elsewhere.
3. Video-generation and auto-detected provider keys visible to skills: a Gemini key makes
   HyperFrames generate BGM with Lyria; AWS keys enable Lambda rendering; fal/OpenRouter keys invite
   image/video models. `safe-claude.sh` hides these. Keep every paid key in the git-ignored,
   owner-only `.env` (template: `.env.example`) or the Keychain. Scripts read them at call time
   (`scripts/secret.sh`; fal via render-to-real), so no key needs to be in Claude Code's
   environment. `safe-claude.sh --with-audio-keys` remains for tools that only read exported
   ElevenLabs/Azure keys. `SUNO_API_KEY` is always hidden: Suno has no public API, so such a key only feeds
   unofficial wrappers.
4. HeyGen sign-in: HyperFrames prefers HeyGen-hosted TTS/BGM/video when signed in (`heygen.video` is
   metered). Choose offline/local when asked.
5. "Usage credits" / extra usage enabled on your Claude plan → after the limit, usage continues at
   API rates. Keep it off; a limit then just pauses work until reset.
6. `claude -p` / Agent SDK loops: today they draw from plan limits, but the policy may change. Run
   this pipeline interactively.
7. Cloud render commands: `hyperframes cloud render`, `hyperframes lambda`, Remotion Lambda / Cloud Run.

## Spending subscription usage wisely

- Approve the script/song and story once before any frame code; most waste is building the wrong thing.
- Iterate per scene (`narrate.py --scene`, re-render one scene, re-concat) instead of whole videos.
- Stills and look tests for review. A render costs machine time, not tokens, as long as no agent
  waits on it: run renders in the main session's background chain.
- Review rounds use sub-agents: cap them (references/review.md) and keep fan-out proportional to
  scenes. Big runs are big: a 5-minute agent-swarm MV used ~1.4B tokens (mostly cache reads).
- Sub-agent cost is turns times context. `scripts/usage_report.py` measures it after a run, and
  delegation-costs.md §5 holds the rules it led to: no agent waits on a long job, small parts, short
  read lists, late fix rounds to a fresh builder.
