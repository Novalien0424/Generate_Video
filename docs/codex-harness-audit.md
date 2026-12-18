# Codex video readiness audit

## Codex startup context · 2026-12-18

On this Mac, Codex CLI 0.179.0 listed five project skills at startup and registered all
17 in `skills/list`. The initial prompt contained no full project skill bodies before
or after the change. The five visible names cover production, repair, HyperFrames,
Taiwanese Mandarin editing and VORTEX operations. Prefer repo paths for `hyperframes`
and `speak-human-tw` because both names also exist globally.

| Measured item | Before | After |
|---|---:|---:|
| Project names in `codex debug prompt-input` | 17 | 5 |
| Project catalog rows including newlines, UTF-8 bytes | 891 | 261 |
| Root `AGENTS.md`, UTF-8 bytes | 6,544 | 6,330 |
| Descriptions across 17 skills, characters | 2,410 | 1,943 |
| All 17 `SKILL.md` files, UTF-8 bytes | 39,417 | 34,621 |

Only the first three rows measure startup content. This CLI omits descriptions by
default. Other clients, paths and enabled plugins can change the numbers.
`codex plugin list --json` reported 31 enabled plugin entries, all outside this
repository. No repo plugin manifest or project MCP registration was present.
Global names and plugin metadata can still appear. The audit covered discovery and
routing. It did not exercise live integrations or change plugin installations.

The [Codex skills guide](https://learn.chatgpt.com/docs/build-skills) documents
`policy.allow_implicit_invocation: false` in `agents/openai.yaml`. With that policy,
the 12 specialists stay available through explicit `$skill` selection. For a standalone
job, open the relevant `.agents/skills/<name>/SKILL.md`. Every specialist also has a
direct link from a visible skill. Keep new procedures behind the action that needs
them. For example, an offline YouTube plan needs neither the upload procedure nor
the HostHatch release instructions.

Following the [GPT-6.3 Astra prompting guide](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices)
and [OpenAI’s skill guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra),
fresh read-only Astra sessions at `xhigh` compared the original and revised instructions
in partial checkouts. Both routed eight hypothetical requests correctly and preserved
the relevant action limits. The cases covered a README typo, critique only, approved
Remotion revision, offline YouTube plan, manual-only VORTEX licensing question,
pinned HyperFrames failure, unapproved ElevenLabs estimate and fleet status.
The final run skipped the live-capture, dispatch and publishing procedures. The
model can still consult adjacent skills to resolve a match. This sample tests routing,
not a guaranteed reduction in total tokens per task.

Run the [context tests](../skills/codex-harness/tests/test_skill_context.py) and skill
contract checks from the repo root. The opt-in CLI check inspects the prompt in memory
and reports failures without printing its contents.

```sh
CHECK_CODEX_PROMPT=1 .venv-mv/bin/python -m unittest discover -s skills/codex-harness/tests -p 'test_skill*.py'
```

## Release evidence · 2026-12-13

The four operator films exercised the [editorial checks](../.agents/skills/video-pipeline/references/product-films.md) on finished H.264 and ProRes files. All 21 timed changes passed in both formats. Shifting each one a frame early and a frame late failed all 84 challenges. At a 384 px player width, 39 of 450 samples on H.264 and 40 of 450 on ProRes needed visual reading. The date, outlined counts and pointer edges accounted for many of the differences. Read each export separately.

The two copies of each film decoded fully with zero measured audio lag. Four first-pass playback samples missed one or two presentations without a wait. Repeating the timing test on the same files yielded complete counts. Keep the original result when repeating a sampling test. Check the actual presentation timestamps and full decode before diagnosing a missing frame.

## Operator lessons · 2026-12-12

All 77 Codex harness tests, 18 shared verifier tests and 17 skill entrypoint checks passed. The main production entrypoint measures 366 words with `wc -w`. The project’s 17 entrypoints total 4,919 words. The [GPT-6.3 guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices) recommends testing proposed cuts to instructions against representative work. The test here was a specific teaching error. Two times changed under one cursor press while speech was still a step ahead.

The recorded intermediate state and a pause in the existing performance resolved that error. On the revised study, the two values landed 282 and 182 ms after the identifying words. Restoring the previous speech timing made those differences 1,080 and 980 ms. Both missed the planned window. The lesson compares 21 visible changes with the actual source states and individual words across four films. Timing alone cannot establish that a first-time viewer understands the task.

For tiny numbers in a 1080p export, use [the high-detail state check](../skills/codex-harness/state_change.py) with `--detail`. The downscaled crop of the second minute menu gave a relative error of 0.524 at the start of the hold. Sampling at full size reduced it to 0.250 against the same 0.5 limit. Both one-frame mistakes still failed. The isolated test also detects a single wrong frame within an otherwise correct hold.

The [small-player reader](../skills/codex-harness/screen_reads.py) returned empty strings on twelve white-on-blue samples. A second pass stretches contrast only after an empty result and records the retry. It never uses the expected words to choose a result. On the same 441 early lesson crops at a 384 px player width, exact matches rose from 394 to 406. All nonempty reads and all eight image hashes stayed identical. The other 35 samples still require review. A separate local Vision run on the original sheets missed 12 samples, including six the first reader missed. One was a capital I read as a lowercase L. Inspect the actual lettering and its neighbors.

The strongest reason to change the picture came from a muted viewer who could read the camera name in a handover but missed it earlier, at the moment of instruction. A closer view made the native name 2.6 times larger during the decision. The viewer identified the camera and both times in the new samples. Use the full window for orientation and close in before the choice.

A later Archive cut held a highlight around the result count while the voice said “one result.” A shade over the rest of the search field changed the filename. Its minimum normalized correlation still exceeded 0.996. The separate state test rejected frames 673–676. Removing the shade kept the outline and reduced the last sample’s relative error from 0.518 to 0.290 against the unchanged 0.5 limit. All 40 displayed samples matched both the filename and the count. Moving the change one frame in either direction still failed.

## Editorial review · 2026-12-12

The [screening notes and sources](product-film-direction-2026-12.md) inform the [separate treatments for a teaser, an introduction and a feature lesson](../.agents/skills/video-pipeline/references/product-films.md). The production entrypoint remains short. New tests run on the encoded picture and the supplied evidence.

All 74 local harness tests passed after the editorial additions. [The finishing notes](../.agents/skills/video-code-render/references/finishing.md) include a separate render test for shutter sampling and exposure stability.

- [film_review.py](../skills/codex-harness/film_review.py) binds a cut, declared shot intervals, subtitle cues and audible transients in a music stem by SHA-256. Applying the new introduction brief to the rejected 44-second cut flagged the missing definition and multi-site benefit, late name and 32.9 seconds of surveillance pictures. The editor marks which intervals contain camera pictures, including insets and stills.
- [screen_reads.py](../skills/codex-harness/screen_reads.py) samples the actual picture in each declared read at a specified display size. A synthetic 10 fps clip switched from RED to BLUE at 0.5 s. The OCR option flagged the interval beginning at 0.4 s and read all three samples correctly for the interval beginning at 0.5 s. The tool preserves the samples for inspection. A timeline declaration, three matching samples and a beat on a stem each answer different questions. Review motion, comprehension and audibility separately.
- [state_change.py](../skills/codex-harness/state_change.py) compares an entire short hold with registered before and after crops. The 50 fps introduction draft switched to Playback at 19.94 s. All 50 frames matched. Moving the expected cue one frame later flagged frame 997 alone. Tests also cover a stray frame inside the second hold, reversed references and indistinguishable controls.

## VORTEX field check · 2026-12-12

The new [VORTEX operations skill](../.agents/skills/vortex-operations/SKILL.md) brings the project to 17 validated skill entrypoints. The [portal skill](../.agents/skills/vortex-portal/SKILL.md) still owns access and recording. The operations references distinguish the documented paths from the English controls observed in the demo. Live checks covered an unsaved four-camera view across three sites, time selection, search and playback. Administrative actions were documented from the manual. All 17 entrypoints passed the system validator, and the harness checks for local links, entrypoints and engine pins passed.

## Readiness check · 2026-12-12

[Film study and sources](video-craft-survey-2026-12.md) · [Production skill](../.agents/skills/video-pipeline/SKILL.md) · [Reproduction](../skills/README.md#codex)

The host's Astra alias resolved to `gpt-6.3-astra`. The project inherits that selection. No project API client needed a model or tier change. Following the [migration guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices), I kept production constraints in the entrypoints and moved occasional procedures and examples behind links. All 16 project skills passed the system validator. Their combined entrypoint length went from 6,382 to 4,503 words by macOS `wc -w` (29.4% shorter). The main production skill went from 845 to 371. These figures measure entrypoints only.

**Creative review.** The revised route tests a difficult passage with sound and the whole rough cut before polish. Fable reviewed that workflow proposal. Two independent Astra sessions used the previous and revised instructions on the same blind cue comparison and constrained animation pitch. Both located the correct landing at frame 105 (3.500 s) and the late alternative at frame 114 (3.800 s) despite matching audio. Both proposed a legible nearest-neighbor loop. This small comparison shows retained behavior. It does not measure audience preference or prove a creative advantage.

**Local results**

| Check | Evidence |
|---|---|
| Runtime | Python 3.12.14. All 155 installed packages compatible. The current and legacy reference checksums passed. |
| Four renders, repeated | HyperFrames 0.10.36, Remotion 4.0.549, Manim 0.21.0 and Blender 5.2.2 LTS at 30 fps. The two runs matched for every decoded picture frame (318 + 60 + 60 + 30) and all 496 decoded audio blocks. Local evidence in `videos/_codex-smoke/{engine-upgrade-final,astra63-repeat}/`. |
| Review | Inspected the four sheets and the 12-frame transition span. The HyperFrames picture passed the strict check including 20/20 text contrasts. Its 10.600 s mux measured 0 ms lag against the 10.573 s speech master, −14.0 LUFS and −2.5 dBTP. Listening confirmed clear, mechanical demo speech. The other three fixtures were intentionally silent. |
| Regression tests | 59 harness, 36 shared pipeline, 22 offline fal and 43 publication mock tests passed. These cover corrupt late frames, unintended streams, rational frame rates, intentional silence, SDR tags, ProRes profile and PCM mismatches, caption text, scale and presentation order in matched shots, and evidence regeneration. |

**Operational changes.** A new versioned reference directory preserves prior installs. Use `setup.py install --legacy` for retired workflows. The smoke runner invokes the same [verifier](../skills/opus-video-pipeline/scripts/verify.py) on all four films. [Color notes](../.agents/skills/video-code-render/references/finishing.md) document a reproducible FFmpeg 9.0.2 case where output flags alone lost primaries and transfer. Use [frame spans and caption checks](../.agents/skills/video-pipeline/references/review.md) on a delivered encode.

**Production trial.** The Think search revision used local GPU animation, the original 25 fps captures and a 48 kHz mix. For one thumbnail-to-playback cut, correcting the aspect ratio reduced the mean absolute grayscale change between adjacent frames from 24.16 to 7.36 out of 255 in the same 456 × 303 patch. [Shot alignment](../skills/codex-harness/match_cut.py) helped with the uniformly scaled car detail. A separate comparison of the scene landmarks caught the unequal horizontal and vertical scaling. The two tests answer different questions.

The H.264 and ProRes 422 HQ exports have 1,344 presentations each. The [AVPlayer probe](../skills/codex-harness/playback.swift) exercised native playback at 1× with audio muted. It uses [AVPlayerItemVideoOutput](https://developer.apple.com/documentation/avfoundation/avplayeritemvideooutput). A separate full decode checked the files. Each exposed all 1,344 picture timestamps without a wait after playback began. The ProRes PCM matched the original WAV sample for sample. Rebuilding the MP4 from the extracted source package yielded an identical SHA-256 on this host. The Mac hardware encoder handled the full edit. The software fallback was exercised on a short extract.

**Scope.** The four engine fixtures used synthetic material. Listening used decoded PCM. The hosted video tool was checked on its built-in sample. No private recording went to a hosted video service. Provider cost, OAuth, remote fleet, publication and paid output quality were outside live testing. The host's Claude launcher and guard remain separate.

## Previous check · 2026-12-11

Start a film with [video-pipeline](../.agents/skills/video-pipeline/SKILL.md). It covers narrated, song-led, picture-led and revision work through delivery. Codex reads the existing brief, approvals and audio clock on resume. The project inherits model selection from the host. The local Astra alias resolved to `gpt-6.2-astra` at this check.

The 16 [project skills](../.agents/skills/) cover the 11 maintained Claude video workflows, bilingual script editing, engine-specific authoring and screen-recording storyboards. Blender toon and exact-logo work lives in [video-code-render](../.agents/skills/video-code-render/SKILL.md). HyperFrames exposes 21 pinned skill folders and the Remotion bundle contains all 11 specialist domains. Both bundles passed the SHA-256 checks in [the harness lock](../skills/codex-harness/engines.lock.json).

Six new entrypoints cover [Suno](../.agents/skills/suno/SKILL.md), [Higgsfield](../.agents/skills/higgsfield/SKILL.md), [OpenAI stills](../.agents/skills/openai-image/SKILL.md), [course publishing](../.agents/skills/publish-course/SKILL.md), [VORTEX product evidence](../.agents/skills/vortex-portal/SKILL.md) and [screen-recording storyboards](../.agents/skills/video-interaction-mapper/SKILL.md).

The entrypoints specify the outcome, the authoritative inputs, when the user decides, and how to verify delivery. Provider procedures and engine details load on demand. These choices follow the current [GPT-6.2 Astra prompting guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra#prompting-best-practices) and [OpenAI skill authoring guide](https://learn.chatgpt.com/docs/build-skills).

| Check | Observed result |
|---|---|
| Discovery and runtime | 16 manifests passed the Codex skill validator. The harness found both pinned bundles and all required tool and package metadata. Python imported torch and torchaudio 2.8.0 and Manim 0.21.0. |
| Harness and provider regression tests | 38 Codex harness tests and 22 fal tests passed locally. Provider requests used mocks. |
| Narration and export | A temporary two-scene fixture used macOS speech, FFmpeg composition and full decode. The 30 fps H.264 had 10.573 s of audio, 0 ms measured lag, −14.0 LUFS and −2.5 dBTP. Both sampled frames were inspected. Audio checks were instrumental. |
| Publication and capture | 26 mocked YouTube tests and 16 local catalogue tests passed. Local fixtures exercised release staging and capture deduplication. |
| Approved-film revision | A fresh Codex session selected the pinned Remotion project and existing Mandarin timing for a portrait version. It kept YouTube planning offline. A frame-boundary probe exposed a one-frame overlap in the shared example. The Codex Remotion guidance now derives each sequence length from adjacent rounded boundaries. |

Live Suno and Higgsfield tools and Figma writes were unavailable in the audit session. Provider sign-ins, paid generation, fleet dispatch and publication require their own live checks for a future job. The four engine render measurements below are historical.

### Production prompt evaluations

Fresh Astra sessions received the same creative brief and the same export-review task under the earlier and revised Codex producer prompts. The evaluations checked the output against the brief and the rendered frames against a known answer. This follows [OpenAI’s skill evaluation guidance](https://developers.openai.com/blog/eval-skills).

| Brief | What happened |
|---|---|
| Pitch a silent 12-second booth loop showing nearest-neighbor enlargement of an 8×8 fish, with at most six visible words. | Both sessions delivered a hook and a complete 12-second storyboard, used four visible words and returned to the opening frame. The revised prompt’s storyboard held the source fish beside the enlarged fish so the viewer could compare the same marked pixel at both sizes. These were concept evaluations. |
| Review two 7.5-second exports against the approved time of a selection change. | Both sessions identified the correct cut and the nine-frame delay in the other. The 11 automated checks passed for both exports. Their decoded audio was identical and their standard contact sheets sampled only 0.5 s and 7.0 s. At the approved 3.500 s cue, the faulty cut still showed the old selection until 3.800 s. |

The revised workflow gives editors a [timestamped frame sheet](../skills/codex-harness/cue_frames.py) with the picture before, at and after a cue. The helper also passed tests for fractional frame rates, variable frame rates, stream offsets and existing-file protection. On this fixture the shared review guide’s FFmpeg tile example wrote a sheet and then exited 234 trying to write another image to the same filename. The Codex prompt’s corrected one-sheet command exited 0.

To repeat the blind review, run `.venv-mv/bin/python skills/codex-harness/smoke/cue_fixture.py`. Give a fresh reviewer just the printed `review/` directory and the request to choose the cut that matches the beat sheet. Compare its verdict and timestamps with the separate `answer-key.json`. The generator randomizes the filenames assigned to the two versions. These comparisons exercised two Codex prompts. Claude Code was reference-only.

## Historical checks · October 2026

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
