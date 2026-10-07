# Tool selection — research snapshot (2026-10-02)

Why each piece of the pipeline was chosen. Re-verify before big decisions:
`gh api repos/<owner>/<repo> --jq '.stargazers_count, .pushed_at, .license.spdx_id, .archived'`

## Chosen

| Role | Project | ★ | Last push | Licence | Why |
|---|---|---|---|---|---|
| Render engine (default) | heygen-com/hyperframes | 55.4k | 2026-10-02 | Apache-2.0 | HTML→deterministic MP4, built for agents; ships a `music-to-video` skill (beat analyzer → storyboard → one sub-agent per frame → assemble → render). No licence fee for company use. Needs Node ≥22. |
| Render engine (alt) | remotion-dev/remotion | 61.5k | 2026-10-01 | Remotion License | Most mature code-video framework (React). Free for personal use (individuals / companies ≤3 people). |
| Agent knowledge (Remotion) | remotion-dev/skills | 4.8k | 2026-10-01 | — | Official Remotion Agent Skills (timing, audio, captions, rendering). |
| Beat-sync method reference | Vincentwei1021/video-shotcraft | 10.2k | 2026-09-28 | Apache-2.0 | Remotion skill with a documented beat-grid method (least-squares grid, band-split drums); ideas reused in analyze_music.py. 152 shot recipes worth borrowing. |
| Analysis | librosa/librosa | 8.6k | 2026-09-29 | ISC | Beat tracking, onsets, features (v1.0: keyword-only args). |
| Lyric timing | m-bain/whisperX | 24.3k | 2026-09-26 | BSD-2 | Word timestamps via forced alignment; used only as a clock. |
| Stem separation (fallback) | nomadkaraoke/python-audio-separator | 1.4k | 2026-10-01 | MIT | Maintained wrapper around current separation models. Prefer Suno's own stems. |
| Optional beat tracker | CPJKU/beat_this | 0.4k | 2026-05-28 | MIT | State-of-the-art beats + downbeats; `--tracker beat_this`. |
| Math/science scenes | ManimCommunity/manim | 41.2k | 2026-09-29 | MIT | The standard for formula/graph animation; most-cited explainer stack with Opus 5.5. |
| Local TTS (Chinese) | FunAudioLLM/CosyVoice · QwenLM/Qwen3-TTS | 23.8k · 13.6k | 2026-05 · 2026-03 | Apache-2.0 | Strong Mandarin; run via `narrate.py --engine cmd`. |
| Apple-Silicon audio runner | Blaizzy/mlx-audio | 8.0k | 2026-09-28 | MIT | Native MLX TTS/STT on M-series Macs. |
| Free online TTS | rany2/edge-tts | 12.1k | 2026-03-22 | — | Best free zh-TW voices; unofficial use of a Microsoft service. |
| Local ASR (Chinese) | k2-fsa/sherpa-onnx (SenseVoice) | 15.1k | 2026-09-22 | Apache-2.0 | Fast CPU ASR; feed its transcript to align_lyrics.py. |
| Compose / QA | FFmpeg | 64.7k | 2026-10-02 | LGPL/GPL | Mux, loudness, subtitles, black/freeze detection. |

## Considered and not used

| Project | Reason |
|---|---|
| mifi/editly | No push since 2025-05. |
| facebookresearch/demucs | Frozen since 2023 (adefossez/demucs is the live fork; audio-separator wraps newer models). |
| mir-aidj/all-in-one (structure analysis) | No push since 2024-05. |
| gcui-art/suno-api, KIE, sunoapi.org | Unofficial Suno wrappers: ToS/operational risk; gcui-art idle since 2026-03. |
| DojoCodingLabs/remotion-superpowers | Idle since 2026-02; music via an unofficial Suno gateway. |
| digitalsamba/claude-code-video-toolkit (2.2k, MIT, active) | Good general toolkit (Remotion + ElevenLabs + ACE-Step + FFmpeg skills). Not music-video specific; install alongside if you also make narrated explainers. |
| motion-canvas (19k, MIT) / revideo (4k, MIT) | Viable, but no maintained agent skill for music videos. |
| Manim (41k, MIT) | Excellent for math/explainers, not MV aesthetics. |

## Educational-video skills seen (small, used as references only)

runesleo/claude-video-kit (120★, narrated 9:16 explainer), AmitSubhash/3brown1blue (36★, Manim rules),
iart-ai/explainer-video-skills (28★), tuzhechen2005/opus-video-skills (70★, Opus 5.5 style packs),
Yusuke710/manim-skill (159★, idle since Jan). None is established enough to depend on; patterns
from them are folded into opus55-playbook.md and explainer.md.

## Music generation landscape

- **Suno**: no public self-serve API (partner programme announced July 2026; a platform.suno.com
  entry page exists but terms are not public). The pipeline treats Suno output as files exported
  by hand — see suno-handoff.md.
- **ACE-Step 1.5** (ace-step/ACE-Step-1.5, 13k★, MIT, active): open source, runs locally; the
  option if fully programmatic generation is ever needed.
- **ElevenLabs Music**: has an official API; check current terms for commercial use.

## Verified in the build sandbox vs not

Tested on a synthetic 124 BPM song with known ground truth: prep_audio, analyze_music (128/128
beats, mean error 7 ms; all 5 section boundaries ±15 ms), align_lyrics matching (EN + ZH, misheard
words, backing vocals, instrumental gaps), compose (offset detection, pad, burn/soft subs,
true-peak loop, vertical variant), verify, video-timeline.ts (strict tsc against real Remotion types);
explainer mode: narrate.py (mixed zh/en script, cmd backend, per-scene language, tiling spans, captions),
compose --voice --music (ducked bed, loudness, soft captions), cost_guard.sh / safe-claude.sh, setup.sh
(21 HyperFrames skills installed from GitHub, hyperframes doctor ok).
Not executed in the sandbox (no model downloads / headless Chrome there): WhisperX transcription,
audio-separator, beat_this, macOS say, edge-tts, Manim, and actual HyperFrames / Remotion renders.
