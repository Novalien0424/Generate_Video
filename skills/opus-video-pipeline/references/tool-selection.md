# Tool selection — research snapshot (2026-10-02, deltas 2026-10-15, 2026-10-23 and 2026-11-13)

See the [December 2026 survey](../../../docs/video-craft-survey-2026-12.md) for current choices and tested versions. Historical notes follow.

Contents: Delta 2026-11-13 · Delta 2026-10-23 · Delta 2026-10-15 · Chosen · Considered and not used
· Educational-video skills seen · Music generation landscape · Verified in the build sandbox vs not.

## Delta 2026-11-13

| Area | Change | Action |
|---|---|---|
| HyperFrames | 0.9.41 latest (2026-11-13; was 0.8.186). Here: `doctor` passes, blank project draft-renders (10 s in 18 s), and every flag this pipeline uses still exists. 0.8.208: video after a cut no longer ~70 ms late. 0.8.222: `render --start/--end` renders one span as its own MP4. 0.9.7: lint flags a `set` inside a running tween. 0.9.25: renders are seeded and `check` replays its last pass for an unchanged project. 0.9.0 removes the old distributed transport (Lambda/Cloud Run only). `check --strict` fails an empty project on `sweep_static`, as expected | New projects pin 0.9.41. Use `render --start/--end` to re-render a changed span. #5415 was not re-tested on 0.9.x: keep `--experimental-fast-capture=false` for delivery |
| HyperFrames skills | Since 0.9.9 the CLI installs skills at its own release tag (no auto-update across 0.x minors); `hyperframes update --check` (0.9.11). The kept set is 7 skills; `reverse-any-video` and `style-sampling` need a paid HyperFrames plan. Installed here: the 7 kept skills from 2026-10-29, the 14 retired ones from 2026-10-15 | Done 2026-11-13 on the user's instruction: `hyperframes@0.9.41 skills update` → 9 current (the 7 + the two paid-plan skills, which are not used without an explicit instruction); 0.9.41's updater never removes a skill, so the retired 14 (music-to-video route) are still installed. Keep `HYPERFRAMES_SKIP_SKILLS=1` for `init` during a production |
| Remotion | 4.0.543 (2026-11-11). 4.0.540: `/remotion-license` skill, warning when global skills shadow project skills; `magnify()`, `lightning()`, OpenTimelineIO import. Licences now sold at remotion.dev/pricing; Free License terms for individuals unchanged | engine-remotion.md pins 4.0.543; the 12 installed Remotion skills were updated 2026-11-13 (`npx skills update -g`). `/remotion-license` not installed (personal use is settled) |
| Claude Code | 2.1.317 (2026-11-02): a sub-agent on a different model uses its agent file's `effort`, else that model's saved level, not the session's. Fable 5.2 (2026-11-09) guide: works well as planner/orchestrator; most of the gain is at `high`. Opus 5.5 guide: default effort `medium`; reserve `xhigh` for a measured gain; name the visual patterns to avoid | `.claude/agents/video-implementer.md` sets `effort: high` (the user's choice after six xhigh builders ran long; delegation.md) |
| ElevenLabs | 2026-10-26: `clone_strength` on TTS; a request under one credit costs one credit. 2026-11-02: SFX v3 `eleven_text_to_sound_v3`; v2 removed 2027-03-01. No change to `eleven_v4` tags or `/with-timestamps` in the changelog. v4 $0.08 / 1k chars (secondary source) | `el.py sfx` defaults to v3 since 2026-11-28 (not yet called here); confirm the price on the pricing page before quoting |
| Toolkits | cinetic v1.5.1 (2026-11-04: 34-scene Remotion bank, calm default pace); huashu-design v3.3.0 (2026-11-10: polish loop); Take One (character-life and voice-cut rules). Local pins date from 2026-10-16 | Pins bumped 2026-11-13 after a diff review (no new postinstall, licences still MIT): take-one 43fd27b, cinetic f4bbfc8 (v1.5.1+9), huashu-art-motion 1468196 (v1.3.0); claude-animation-base and pdoom-video unchanged upstream. cinetic now takes music/SFX/stock from free web sources and Take One adds affiliate sign-up links: neither is used here (style-menu.md §4). The new upstream scripts were read, not run |
| Manim CE | 0.22.1 (2026-10-27, bugfix); installed | setup.sh pins 0.22.1 |
| Python env | edge-tts 7.4.2 (upgraded from 7.3.1 on 2026-12-11), whisperx 3.8.6, manim 0.22.1 are current. torch/torchaudio stay at 2.8.* (AGENTS.md), which also holds ctranslate2, onnxruntime and pillow 12 | No change |
| Google Drive | Over SSH, macOS disables on-demand download for the process, so uncached Drive files fail with "Resource deadlock avoided" | `scripts/drive_run.py <command>` enables it per process (verified: list, read, copy) |
| Not found | Any Anthropic guidance specific to video/motion; any public write-up of a Fable-plans / Opus-builds video pipeline or animation-map format. X, Reddit, YouTube and Bilibili were not searched | The handoff in delegation.md is our own, from the V5 production |

Sources: npm and GitHub releases for hyperframes and remotion, hyperframes PR #5651, Claude Code
CHANGELOG and sub-agents/model-config docs, platform.claude.com prompting guides for Fable 5.2 and
Opus 5.5, elevenlabs.io/docs/changelog, toolkit release pages; local `doctor` and render on
2026-11-13.

## Delta 2026-10-23

| Area | Change | Action |
|---|---|---|
| HyperFrames | 0.8.186 latest on npm (2026-10-22); 0.8.187 is in the docs changelog, not yet on npm. 0.8.183: check/snapshot stills read CJK as UTF-8 (older stills could show mojibake). 0.8.184: multi-worker mp4 encodes during capture (byte-identical). 0.8.185: `snapshot --review` sheets; craft warnings in `check` (`text_below_floor` 28 px at 1080, `film_silent`, `dead_stretch`, `line_unread`, `first_frame_empty`); opt-in `data-motion-blur` (~1.7× render). 0.8.186: whisper keeps CJK tokens as separate words | Pin superseded: 0.9.41 (Delta 2026-11-13) |
| HyperFrames long renders | `HF_SEGMENTED_CAPTURE=true` (+ `HF_SEGMENT_FRAMES`, default 3000) with `render --resume`; mp4/mov, not shader transitions. No local cross-machine chunking (distributed = lambda / cloudrun / cloud) | Split long films into chapter projects; one chapter per Mac (`mac-fleet`) |
| HyperFrames open bugs | #5415: fast drawElement capture (macOS default) drops sub-compositions with `data-start` > 0 in ≥700-frame renders, silently. #5685: segmented + drawElement fails on flat frames. #5959 (unconfirmed): static image-clip tweens in render | Delivery renders `--experimental-fast-capture=false`; QA diffs render frames against snapshots |
| HyperFrames skills | 0.8.185 (#5651) publishes 7 skills and retires the workflow skills (music-to-video, faceless-explainer, general-video, …); `skills update` prunes them. Repo pin `cfdddd8` predates this | Keep `HYPERFRAMES_SKIP_SKILLS=1`; migration is its own toolchain task |
| HyperFrames CJK | Bundled fonts include Noto Sans JP only | Ship Noto Sans TC woff2 via `@font-face` |
| Remotion | 4.0.538. 4.0.537: `pageTurn()`, `lensBlur()`, `parseVtt()`. 4.0.538: `preservePitch`, `longShadows()`, perf. `@remotion/elevenlabs` reads Scribe STT, not TTS alignment | Pin superseded: 4.0.543 (Delta 2026-11-13). Licence: free for individuals and personal projects — this user's videos are personal use (2026-10-23), so Remotion stays a full option; a Company License matters only for companies over 3 people |
| ElevenLabs | `eleven_v4` `/with-timestamps` alignment confirmed on V4 takes; audio tags appear inside the alignment arrays | Captions map from clean text |

Sources: npm registry and release notes for hyperframes/remotion, GitHub issues #5415/#5685/#5959,
commit 688229314 (#5651), local V4 ElevenLabs takes; verified 2026-10-23 (production: videos/ai-collab-course-v5).

## Delta 2026-10-15 (full audit: docs/video-stack-audit-2026-10-15.md)

| Area | Change | Action |
|---|---|---|
| HyperFrames | 0.8.161 latest (55 releases since 0.8.107). 0.8.155 fixed a black right-edge strip on 1080-wide SDR renders with FFmpeg 7.1/8.0; 0.8.151 ProRes BT.709 tags; 0.8.122 waits for web fonts; new `--resolution landscape-4k`, `check --at-transitions --frame-check --caption-zone`, `grade-compare --luts`, `audio` | New projects pin the latest; old projects upgrade only as a toolchain task |
| Remotion | 4.0.535; `@remotion/effects` (lut, glow, light-leak, vignette, noise, paper…), `@remotion/motion-blur` | Pinned in engine-remotion.md |
| Manim CE | 0.22.0 (`--format` replaces `-g/-i/--write_to_movie`; `manim cache clear`) | Pinned in setup.sh |
| p5.js 2.3 + p5.brush 2.2 | Hand-drawn/watercolour look (ClaudeAnimationBase, MIT). Seed `randomSeed/noiseSeed` per frame; watercolour fills are seconds per frame on the M4 | Optional route for a hand-painted MV |
| Three.js r186 / TypeGPU | HyperFrames adapters exist | Use for 3D/shader looks |
| Lottie | lottie-web idle since 2025-09 | Prefer dotLottie |
| D3 | transitions are timer-driven, not seekable | Use scales/shapes/geo only; animate with GSAP/`interpolate` |
| Motion Canvas / Revideo | no pushes since 2026-07 | Skip |
| Suno | v6 (2026-09-09; v4–v5.5 retired); download caps since 2026-09-03 (Pro 20/mo, Premier 60/mo; stems inside the song's download); still no public API | suno-handoff.md, songwriting.md |
| MusicGen (HyperFrames BGM) | weights CC-BY-NC | Demo only |
| Audio tiers | Demo: edge-tts / Kokoro / BreezyVoice / ACE-Step 1.5 / Tone.js. Final: Azure zh-TW or ElevenLabs `eleven_v4`; Suno v6 | audio.md |
| MiniMax Music API | closed to new users 2026-08-20 | Not used |
| LTX local (or via media-use `videogen`) | user decision 2026-10-15 | Never; hosted LTX on fal/Higgsfield only on explicit instruction |
| Versions (2026-10-15) | p5 2.3.4, p5.brush 2.2.3, tone 15.1.22, three 0.186.1, @lottiefiles/dotlottie-web 0.81.0, @fal-ai/client 1.10.1 | Pin exact versions per project |
| Local video generation (ComfyUI, LTX) | retired 2026-10-15 (failed the quality round) | Removed from the repo; `fleet.py retire-h3` removes old installs |
| MiniMax H3 (local or hosted) | user decision 2026-12-07: the quality is bad | Never |
| Higgsfield | official API (`api.higgsfield.ai`, `HF_API_KEY`+`HF_API_SECRET`), prepaid balance | Paid route on explicit instruction (the `higgsfield` skill, through its MCP server) |
| ACE-Step 1.5 | installed in `~/.local/share/ACE-Step-1.5` (own uv env, MLX), REST API on :8001 | Local song demo (songwriting.md §3) |
| BreezyVoice | CPU-only on Mac, pins torch 2.3.1 and Linux-only wheels | Not installed; edge-tts is the zh-TW demo voice |
| Survey MV skills | Take One, cinetic, ClaudeAnimationBase, huashu-art-motion: methods ported (review.md, design-spec.md); HiAPI skill ignored (reseller proxy) | 2026-10-16: pinned local clones as selectable routes (`scripts/toolkits.sh`, style-menu.md); pdoom-video kept as a method reference |


Why each piece of the pipeline was chosen. Re-verify before big decisions:
`gh api repos/<owner>/<repo> --jq '.stargazers_count, .pushed_at, .license.spdx_id, .archived'`

## Chosen

| Role | Project | ★ | Last push | Licence | Why |
|---|---|---|---|---|---|
| Render engine (default) | heygen-com/hyperframes | 70.2k | 2026-10-23 | Apache-2.0 | HTML→deterministic MP4, built for agents; its `music-to-video` skill (retired upstream in 0.8.185, kept here via the pinned pack) (beat analyzer → storyboard → one sub-agent per frame → assemble → render). No licence fee for company use. Needs Node ≥22. |
| Render engine (alt) | remotion-dev/remotion | 66.5k | 2026-10-23 | Remotion License | Most mature code-video framework (React). Free for personal use (individuals / companies ≤3 people). |
| Agent knowledge (Remotion) | remotion-dev/skills | 5.5k | 2026-10-22 | — | Official Remotion Agent Skills (timing, audio, captions, rendering). |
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
from them are folded into community-practice.md and explainer.md.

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
