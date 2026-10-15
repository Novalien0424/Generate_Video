# Video stack audit — 2026-10-15

Scope: every skill, script and doc in this repo, measured against the user's policy of 2026-10-15
and the quality goal "beautiful, elegant and eye-catching". Inputs: four read-only research passes
(survey MV skills, code-render engines and craft, audio demo/final tiers, internal repo audit), all
sources accessed 2026-10-15. Unverified claims are marked.

## Policy (user, 2026-10-15)

1. **Video by code** is the default (HyperFrames / Remotion / Manim / p5 / Three.js …). Keep current
   with the latest code-video skills and tools.
2. **Video-generation APIs** (fal, Seedance, hosted H3, Veo, Kling, Runway, HeyGen avatar, …) only on
   the user's explicit instruction naming the service.
3. **Audio**: code/local for the first demo; paid APIs (Suno, ElevenLabs, Azure, …) allowed for the
   final result.
4. **No local LTX video generation** (removed in 990a82b).

## Findings

### What the survey got right and wrong

The survey's core finding holds: strong Opus-5.5 MVs are *song first* (human + LLM lyric iteration
→ Suno), then *Opus-coded animation* aligned to words and beats. Our pipeline already matches the
second half. Corrections from verifying the sources:

| Item | Verified | Verdict |
|---|---|---|
| Take One (talsiach/take-one, MIT, 10-13) | Yes. Director → independent Critic → parallel animators → integrator; fresh reviewer per round, all axes ≥ 8/10, ≤ 3 rounds; `gate.mjs` determinism/dead-air/pop checks; 1080p60 masters, 8× sub-frame blur | **Port** review loop, gates, MV storytelling rules |
| cinetic (Leonxlnx/cinetic, MIT) | Repo yes; **no Suno/lyric workflow** — launch films. "One More Prompt" not found (likely confused with HiAPI's "Just One More Prompt") | **Port** P0/P1/P2 critic + refuting verifier, motion-speed limits; reject its style bans |
| ClaudeAnimationBase (MIT, 1.2k★) | Yes. p5 2.3 + p5.brush, puppeteer → ffmpeg; storyboard by timed *reads* | **Port** storyboard method; optional hand-drawn route (slow on M4) |
| mexicat pdoom-video (MIT code) | Yes; alignment is **CTC forced alignment**, Whisper only cross-checks | **Port** TREATMENT.md style bible, karaoke rules, adaptive motion blur |
| huashu-art-motion (MIT, 4k★) | Yes. Shot table (noun/verb/camera/≤8-char text), camera-as-punctuation, 8 palettes, delivery gates | **Port** for explainers |
| HiAPI hand-painted skill | Vendor wrapper over ClaudeAnimationBase via a reseller proxy | **Ignore** |
| Donald Jewkes MV | Skills private; base footage was fal/Seedance (paid video) | **Ignore** install; port lyric-scale ideas |

No shared "secret songwriting skill" exists; the song is the lever, and it is iterated by hand.

### Engines and tools (delta since the 2026-10-02 snapshot)

- **HyperFrames 0.8.161** (latest, installed). Project pins are behind (0.8.113 / 0.8.132). 0.8.155
  fixed a black right-edge strip on 1080-wide SDR renders (every 1080×1920 portrait) with FFmpeg 7.1/8.0
  — FFmpeg 9 behaviour unverified. New and unused by us: `--resolution landscape-4k`, `check
  --at-transitions --frame-check --caption-zone`, `grade-compare --luts`, `audio`, default CRF 16.
- **Remotion 4.0.535**; `@remotion/effects` (lut, glow, light-leak, vignette, noise, paper, …) and
  `@remotion/motion-blur`. We had no pin.
- **Manim CE 0.22.0** installed (current); `--format` replaces `-g/-i/--write_to_movie`; we were unpinned.
- New code routes: p5.brush (hand-drawn), Three.js (HF adapter exists), TypeGPU, dotLottie. Motion
  Canvas / Revideo stagnant since 2026-07 — skip.

### Audio (demo → final)

| Role | Demo (code/local) | Final (API) |
|---|---|---|
| zh-TW narration | edge-tts HsiaoChen/YunJhe (only free real Taiwan accent); local: BreezyVoice (Taiwan CosyVoice), VoxCPM2 clone | Azure zh-TW neural (same voices, licensed) or ElevenLabs `eleven_v4` Taiwan-accent voice — choose by blind A/B |
| English narration | Kokoro (installed) | ElevenLabs `eleven_v4` (~$0.08/1k chars) |
| Song with vocals | ACE-Step 1.5 (MIT, MLX; 2B turbo fits 16 GB; Mandarin quality unverified) | **Suno v6** (Pro $8/mo, 20 downloads; Premier $24 for Advanced split/Studio) |
| Instrumental bed | Tone.js offline render; Stable Audio 3 Small (Mac unverified) | Suno v6 instrumental / ElevenLabs Music |
| SFX | Stable Audio 3 Small | ElevenLabs SFX v2 |

Changes since our docs: Suno v6 (2026-09-09; v4–v5.5 retired), download caps (2026-09-03; stems count
inside the song's one download), still no public Suno API; MiniMax Music API closed to new users;
**MusicGen (HyperFrames BGM) weights are CC-BY-NC** → demo only.

### Our repo

- **Policy conflicts.** "Zero extra cost" framing in ~10 files. A single "never call paid APIs" list
  mixes audio with video APIs. `safe-claude.sh` strips `ELEVENLABS_API_KEY`/`SUNO_API_KEY`, so final
  audio cannot run. `cost_guard.sh` only WARNs on them (correct for Anthropic billing). AGENTS.md's
  "quoted batch + USD cap" fits fal, not a Suno subscription.
- **LTX can come back** via the installed media-use skill: `resolve --type video` falls back to local
  LTX 2.3 under `--local-only`. Needs an explicit ban in the contract.
- **Quality gaps.**
  - There is no songwriting stage.
  - There is no design spec or style bible.
  - Visual QA is a self-review of 480-px thumbnails.
  - 30 fps is hard-coded.
  - Re-encodes run at CRF 18 with no BT.709 tags.
  - There is no typography or colour guidance.
  - The `--vertical` blur-pad is still recommended in two places.
- **Contradictions.**
  - Storyboard approval gates persist in CHEATSHEET, zero-cost.md, the playbook and the engine docs,
    although the contract removed them.
  - `engine-hyperframes.md` init is unpinned and ignores the contract.
  - The CHEATSHEET example burns captions, against the AGENTS.md default.
- **Health.**
  - opus-video-pipeline tests pass 6/6; render-to-real tests pass 22/22. Both suites use unittest.
  - All script `--help` commands run.
  - `qa_face.py`'s environment `~/.venvs/restyle-qa` is missing.

## Changes

| # | Pri | Change | Files | Status |
|---|---|---|---|---|
| 1 | P0 | Cost policy rewrite: video-gen API only on explicit instruction (fal also quoted + USD cap); paid audio allowed for finals after the local demo, with service + expected credits/cost stated | AGENTS.md, project-contract.md, SKILL.md, zero-cost.md → cost-policy.md, README*, CHEATSHEET, skills/README, video-doctor SKILL, .agents entrypoints | done |
| 2 | P0 | Key classes: Anthropic → FAIL; video-gen keys → WARN; audio keys → info, kept by safe-claude.sh | cost_guard.sh, safe-claude.sh | done |
| 3 | P0 | Ban LTX / `resolve --type video` / `videogen` | project-contract.md, .agents video-pipeline | done |
| 4 | P0 | render-to-real triggers only on explicit fal request | render-to-real SKILL.md (both) | done |
| 5 | P1 | **M0 song stage**: lyrics + critic, Suno v6 style/metatags, Mandarin pronunciation, takes ranked by lyric match, local demo route | references/songwriting.md, suno-handoff.md, SKILL.md | done |
| 6 | P1 | **Design stage**: TREATMENT.md style bible + 3 × ~20 s look tests; TC typography (clreq), motion numbers, blur rules, grain, safe zones | references/design-spec.md, SKILL.md | done |
| 7 | P1 | **Review stage**: fresh reviewer sub-agent per round on a review pack; 7 axes, PASS all ≥ 8, ≤ 3 rounds; refuting verifier; HF `check` flags | references/review.md, SKILL.md | done |
| 8 | P1 | verify.py: assert size/fps, sharper contact sheet, flicker (YDIF) warn | verify.py + tests | done |
| 9 | P1 | Encodes: CRF 16 + BT.709 tags on re-encode; fps from brief (60 for kinetic MV); `--resolution landscape-4k` for YouTube | compose.py, engine docs, SKILL.md | done |
| 10 | P1 | Audio tiers + final-voice hookup documented (cmd templates) | references/audio.md, explainer.md | done |
| 11 | P2 | Pins: manim 0.22.0, Remotion 4.0.535; pinned HF init; refresh-at-project-start rule | setup.sh, engine docs, contract | done |
| 12 | P2 | Remove gate contradictions, `--vertical`, burned-caption example | CHEATSHEET, playbook, engine docs | done |
| 13 | P2 | Refresh tool-selection.md to 2026-10-15 | tool-selection.md | done |
| 14 | P2 | Bump hemorrhoid project HF pins 0.8.113/0.8.132 → 0.8.161 (render QA needed) | videos/hemorrhoid-surgery-tw | **deferred** — project toolchain task |
| 15 | P2 | Promote recorded-voice chain, cue builder, font subsetting, transition audit into shared scripts | skills/ | **deferred** |
| 16 | P2 | `sync.sh` status/`--delete`; `~/.venvs/restyle-qa`; video MV CLAUDE.md rule-2 wording | various | **deferred / user decision** |

## Fable review (2026-10-15): APPROVE WITH CHANGES — all applied

- **Spend.**
  - Paid audio needs the user's explicit OK of the local demo; Claude's own review does not count.
  - In-plan credits (Suno downloads): state the use and proceed.
  - Metered APIs (ElevenLabs, Azure): quote and ask.
  - `SUNO_API_KEY` is always stripped, because only unofficial wrappers use it.
  - Providers are called explicitly. media-use auto-selects ElevenLabs when its key is set and the
    package imports, so `elevenlabs` is never installed into `.venv-mv` for demos.
- **Keys.** Stripped by default; `safe-claude.sh --with-audio-keys` keeps only the ElevenLabs and
  Azure keys. `cost_guard.sh` shows them as INFO, with the auto-routing warning.
- **Review loop caps.**
  - Stills-only pack, ≤ 24 stills at ≤ 960 px.
  - One fresh reviewer per round; the verifier is scripts, not agents.
  - Demo ≤ 1 round, final ≤ 3, then ship with a residual list.
  - A distinctiveness axis.
  - Rounds logged in `work/PROGRESS.md`.
  - The design-off is opt-in only.
- **Render defaults.**
  - 1080p30 is the default.
  - 60 fps only for kinetic MVs, after a timed 20 s test.
  - 4K only on an explicit YouTube request.
  - No film-wide sub-frame motion blur: blur only snap beats, CSS-style.
- **Encoding.** CRF 16 + BT.709 on re-encode paths only. FFmpeg 9 ignores `-color_*` output options,
  so the tags are written with a `setparams` filter. Tests assert the tags and that the stream-copy
  path is untouched.
- **verify.py.** `--expect-size/--expect-fps`. A one-frame flash check (WARN; a single cut is not
  flagged). Calibration on real renders is pending: the renders are not on this Mac.
- **Song gate.** The user hears the best ≥ 3 Suno takes, ranked by `align_lyrics.py` confidence.
- **Docs.**
  - A blind A/B before any final-voice spend.
  - Free TC font list, no faux bold, lyric line ≤ 12–14 characters.
  - A provenance line on every ported method; nothing taken from unlicensed repos.
  - `--vertical` replaced by "9:16 is a second project".

## Follow-up decisions (user, 2026-10-15, same day)

1. **Latest tools for the best quality.**
   - HyperFrames project pins bumped to 0.8.161.
   - Traditional Chinese font casks installed.
   - ACE-Step 1.5 installed for local song demos.
   - BreezyVoice skipped: CPU-only on Mac with Linux-pinned dependencies; edge-tts stays the zh-TW demo voice.
2. **No more local video generation:** it did not pass the quality round.
   - `h3-local-restyle` was removed: the skill, the Codex entry and the installed copy.
   - The H3 commands were removed from `fleet.py`; a new `fleet.py retire-h3 HOST|local` deletes old
     installs and their weights.
   - The MV project's ComfyUI runners were removed. Its prompts, references and run records are kept.
3. **Paid fal or Higgsfield is a route, on the user's instruction.**
   - Higgsfield was added to the policy, the guard and the launcher.
   - render-to-real has Higgsfield notes; its adapter gets built on the first instructed job.
   - Correction: only *local* LTX is banned; hosted LTX is a paid route like any other.
4. **API keys.**
   - Template: `.env.example` (ElevenLabs, Azure, fal, Higgsfield).
   - `scripts/secret.sh` reads a key at call time (environment → owner-only `.env` → Keychain), so keys
     never sit in Claude Code's environment.

## Open items for the user (before the follow-up)

1. **Portrait right edge (#14).** The shipped `hf-portrait` render (HyperFrames 0.8.132) may carry an
   8-px black strip on its right edge; 0.8.155 fixed this for FFmpeg 7.1/8.0. Check the delivered
   file:
   `ffmpeg -i <final_9x16.mp4> -vf "crop=8:ih:iw-8:0,signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | grep -m5 YAVG`
   A value near 16 on every frame means black: re-render with the current pin.
2. **`h3-local-restyle`** is local generative video. Rule 4 doesn't ban it, but rule 1 makes code the
   default. Keep it opt-in for the Blender MV, or retire it?
3. **`videos/y-sin-embargo-mv/CLAUDE.md`** still describes fal photoreal as that project's default
   route. Under rule 2 it needs your explicit instruction per job. Left untouched, as project
   history.

## Installs

No change needs admin rights. Still pending from the doctor: BasicTeX + `install-extras.sh`, which the
user runs with their password. Optional non-admin installs, each in its own environment and only when
first needed:

- ACE-Step 1.5 for local song demos (several GB of weights).
- BreezyVoice for local Taiwan-accent narration.
- Tone.js, per project.
