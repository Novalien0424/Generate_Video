# Codex video readiness audit

Checked 2026-10-21. **Ready for local code-rendered video production**, with completed
HyperFrames, Remotion, Manim and Blender fixtures. This supersedes the October 8 audit.
It does not certify every old project's missing assets, paid provider or remote Mac.

## Harness and counterparts

Nine discoverable entrypoints live in `.agents/skills/`; executable production code remains
in `skills/`. Root `AGENTS.md` contains shared constraints; nested instructions keep film
state scoped. `.codex/config.toml` selects `gpt-6-astra` for trusted-project sessions, not
retroactively for an already-running session. No permissions or billing claims are inferred.

| Claude capability | Codex counterpart |
|---|---|
| `opus-video-pipeline` | `video-pipeline`: story, audio clock, design, composition, QA and delivery |
| `video-doctor` and setup wrappers | `video-doctor` plus `skills/codex-harness/setup.py`; no Claude `/status` prerequisite |
| `render-to-real` | Same-name entrypoint reuses the fal ledger, quote/recovery and offline-tested submission controls |
| `mac-fleet` | Same-name entrypoint calls the repository helper; no global Claude path |
| HyperFrames router and domain skills | Compact `hyperframes` wrapper; 21 official skill folders loaded on demand |
| Remotion skill and domains | `remotion-best-practices` wrapper; official comprehensive skill and embedded references |
| Manim, Blender and FFmpeg workflows | `video-code-render`, paired with pipeline timing and QA |
| Traditional Chinese polishing | `speak-human-tw`: compact Taiwan-language adaptation, not a byte-for-byte copy |
| English polishing | `humanizer`: scoped adaptation preserving claims and author voice |
| Global instructions and video memory | Relevant agreements in root/nested `AGENTS.md`; project state in project files |
| Claude Stop/gstack hook | Intentionally not ported: bookkeeping, not a rendering dependency |
| Retired H3/ComfyUI/LTX | Intentionally not ported or reinstalled |

Unrelated Claude app/gstack plugins are outside this video task. No credentials or histories
were copied. Existing production engine pins, media and approved stories were preserved.

## Compact, current instruction design

Always-loaded rules describe boundaries and completion; skill descriptions discriminate tasks.
Detailed engine guidance loads only when selected. This applies current official
[Astra guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra),
[skill authoring](https://learn.chatgpt.com/docs/build-skills),
[AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md) and
[project configuration](https://learn.chatgpt.com/docs/config-file/config-reference).

The [project contract](../skills/opus-video-pipeline/references/project-contract.md) overrides
upstream repeated approvals, automatic upgrades and provider defaults. Codex's Remotion
entrypoint explicitly overrides preview-only delivery for an authorized video deliverable.
One approved story carries through local delivery. Engines consume the existing audio clock;
they do not generate a second narration. Cleanup is dry-run-first with exact deletion scope.

Official [HyperFrames](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/skills.mdx)
and [Remotion](https://www.remotion.dev/docs/ai/skills) references are cached under ignored
`skills/vendor/`, reproducibly restored using `engines.lock.json`:

| Bundle | Source commit | SHA-256 of bundle contents |
|---|---|---|
| HyperFrames | `cfdddd8a90d1c0247a491ebb37cff7a51595fd28` | `c6ad8a9d4a616f0a795e51a03886b15a1a9ad45c0da09b89cd650342d21302b8` |
| Remotion | `039e8a2fc78b67efc228d5645367838b85818a1c` | `f8b268268de3386731e1402865934e59e0d208a28a21c60980f504a6ecf835ca` |

The installer stages and hashes downloads, refuses to overwrite drift and does no work for
verified bundles. A fixture's npm lock is separate from existing film pins. The fixture uses
HyperFrames 0.8.183, Remotion/@remotion/cli 4.0.537, React/react-dom 19.3.1 and GSAP 3.14.2.
The existing clinic HyperFrames 0.8.161 pins remain unchanged.

## Executed validation

Evidence is under `videos/_codex-smoke/validated/`; sources and reproducible runner are in
[`skills/codex-harness/`](../skills/codex-harness/). Setup commands are in the
[skills README](../skills/README.md).

| Check | Result |
|---|---|
| Python | 3.12.13; `uv pip check` found 142 compatible packages |
| Actual imports | torch/torchaudio 2.8.0, librosa 1.0.0, Manim 0.22.0, soundfile passed |
| Local speech | macOS `say`: English narration and a 5.142-second Meijia zh-TW sample |
| Blender | Installed 5.2.2 LTS; EEVEE render completed; MPFB 2.0.18 enabled, core assets restored and production service imports passed |
| Reference restore | Both locked hashes pass; repeated install is a no-op |
| Harness tests | 13 offline tests: integrity, preservation, pinned install, safe output paths and Claude compatibility |
| Shared media tests | 11 composition/verification tests passed |
| fal tests | 22 offline tests passed against local mocks; no paid endpoint called |
| Instruction checks | Nine skill frontmatters, local links, JSON/TOML and whitespace checked |

Actual render/decode results, all H.264/yuv420p at 30 fps:

| Engine | Output | Size | Video duration |
|---|---|---|---|
| HyperFrames → compose | `final.mp4` | 1280×720 | 10.233333 s |
| Remotion | `remotion.mp4` | 640×360 | 2.000 s |
| Manim | `manim.mp4` | 640×360 | 2.000 s |
| Blender EEVEE → FFmpeg | `blender.mp4` | 640×360 | 1.000 s |

HyperFrames strict checks reported zero errors/warnings. The final narrated clip has a
10.225-second unchanged audio clock, measured **0 ms lag**, **−14.0 LUFS**, **−2.5 dBTP**,
no mid-video black spans and no one-frame flashes. Local Whisper transcription matches all
24 script words after case/punctuation normalization. This verifies intelligible content and
signal timing, not subjective voice quality; **perceptual listening was not performed**.

Inspected all four contact sheets and a twelve-frame HyperFrames transition strip. Text is
legible, frames are composed correctly and the transition has no duplicate text layer.
The verifier flags a 4.1–8.366667 s freeze: the text deliberately holds while the small orbit
and progress line move. The warning is retained and explained, not suppressed.

## Self-review and boundaries

Fixed findings: missing Blender, a cropped/white first Blender fixture (corrected material,
camera and EEVEE render), HyperFrames child-timeline waits, install idempotence, duplicated
polish approval language, unsafe arbitrary fixture output paths, and destructive tidy wording
in the Codex entrypoint. Claude's maintained skill text is preserved; root preservation
agreements continue to take precedence over older tidy wording for both agents.
Blender script invocations now explicitly fail on Python exceptions instead of a zero exit.
The measured HyperFrames fixes are recorded in its skill. No model weights or project renders
were deleted; no existing film was migrated. All rendering jobs finished.

Static routing review covers new videos, approved resumes, existing Blender projects,
Remotion delivery, bilingual polish, fal quote-only work, dependency repair, docs-only edits
and cleanup without deletion permission. This is not a benchmark of fresh agent conversations.
Fable is unavailable here; this is self-review, **not** a claimed Fable review.

Readiness boundaries:

- New local code-rendered videos can proceed from the normal brief/story approval. Fixtures
  establish toolchain execution, not automatic creative approval for a film.
- A read-only check of the existing `hy26.blend` found twelve missing images. Installing
  the official core asset pack restored five; seven community/custom images remain missing,
  including active material inputs and `eye_dark_brown.png`. The saved character loads
  (11 objects, one armature), but that old film is **not** certified for a faithful rebuild.
  See `mv-asset-check.json` in the evidence directory. Recover originals, not substitutes.
- No live fal/other paid generation, metered audio, remote fleet dispatch or Drive export
  was tested. Those need their own authorization and task-specific checks.
- Local generative-video engines remain retired. The official MPFB core pack (267 MB) passed
  ZIP integrity/path checks and installed without overwriting differing assets. Archive SHA-256:
  `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107`.
  Community character packs and a new full character build were not validated.

## Claude compatibility follow-up

At the user's request, restored the three shared instruction files touched during migration:
`skills/opus-video-pipeline/SKILL.md`, `references/explainer.md` and
`references/project-contract.md` now match their pre-migration Git baseline and installed
Claude copies. Codex-only polish/export/cleanup adaptations stay in `.agents/skills/`.

`CLAUDE.md` and root routing explicitly separate agents. Claude continues to use
`opus-video-pipeline`, its installed engine/polish skills, cost guard, launcher, model settings
and hooks. No real `~/.claude` installation or settings were changed by this compatibility pass.
Shared project agreements, including asset preservation, still apply to both agents.
Claude's documented project skill location is `.claude/skills/`; no Codex directory was
installed or linked there. See [Claude skill discovery](https://code.claude.com/docs/en/skills#choose-where-skills-load).

Evidence: Claude CLI 2.1.301 responds to `--version`; all four maintained skill folders match
their installed Claude copies (ignoring bytecode/OS metadata); existing shared scripts and
production dependency pins have no Git diff. Five new offline regressions pass: normal key
stripping/argument forwarding, explicit audio-key mode, clean/rejected billing environments,
and installing exactly four skills into an isolated temporary HOME without Codex content.
All 13 harness tests pass; with the 33 shared media/fal tests, the validated total is 46.

## Delivery cleanup follow-up — 2026-10-22

Codex's pipeline now ends with the maintained
[export/cleanup routine](../.agents/skills/video-pipeline/references/delivery-cleanup.md):
destination readback and delivery receipt, project-specific keep/delete plan, exact-scope approval,
shared `tidy.py` execution, retained-output verification and reclaimed-byte report. It protects
sources, authoritative narration/timing, current revision assets, selected references and QA evidence.
The existing Claude script and entrypoints are unchanged. No blanket deletion of `work/`, model
weights, unrelated films or engine fixtures is authorized.

Validation: skill frontmatter/local links pass; an isolated fixture verifies the current project's
tidy configuration selects obsolete derivatives while preserving both final variants, input media,
narration/timing, chosen looks and QA frames. Dry run leaves all fixture files intact.
Live export/cleanup evidence belongs in the video's `delivery.json` and cleanup records, not here.

## ElevenLabs V4 skill — 2026-10-22

Added the tenth Codex entrypoint, [elevenlabs-voice](../.agents/skills/elevenlabs-voice/SKILL.md),
with an official-source [survey](../.agents/skills/elevenlabs-voice/references/v4-direction.md)
and neutral/directed batch example. Shared Claude skills, billing, settings and dependencies remain
unchanged. No SDK install, live credential authentication or paid generation was performed.
The root `.env` is absent; `.env.example` contains an empty `ELEVENLABS_API_KEY` field.

`skills/codex-harness/elevenlabs_voice.py` provides secret-safe inspection, offline plans and
explicitly approved V4 TTS-with-timestamps execution. It preserves clean text, permits only the
documented V4 Stability/Similarity controls, binds approval to the complete quote/payload digest,
reserves estimated charges before each request, refuses automatic retries and rejects unsafe output
paths. Completed outputs are hash-checked on resume. The local cost guard is not a provider-side
account billing cap; actual rates, taxes and any voice surcharges must be resolved before approval.

Validation: 18 new offline tests plus the existing 13 harness tests; 31 total. Model/settings,
text preservation, credential redaction, quote/cap checks, uncertain-request recovery, completed
resume, malformed response/ledger, symlinks, concurrency and redirect behavior are exercised.
Skill frontmatters, links, UI metadata and the CLI example plan pass. Taiwan accent, emotional
quality, account model access, live billing and real timestamp/text mapping remain untested.

No live Claude conversation was launched, no subscription/API billing was inferred from the
shell and no workflow was run through the real Claude hooks. This is local compatibility
validation, not a guarantee about an untested authenticated Claude session.

## Official installation sources

- [Blender downloads](https://www.blender.org/download/): restored the existing 5.2 family.
- [MPFB extension](https://extensions.blender.org/add-ons/mpfb/): installed 2.0.18.
- [MakeHuman asset packs](https://static.makehumancommunity.org/assets/assetpacks.html):
  system assets and separately licensed community packs, not guessed project substitutes.
