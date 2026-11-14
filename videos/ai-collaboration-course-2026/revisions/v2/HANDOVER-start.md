# Session handover — 2026-10-22 13:49 Asia/Taipei

## Active task and latest user direction

Refine the existing Delta internal course in `videos/ai-collaboration-course-2026/`.
The user reviewed the delivered V11 first version and requested:

1. Subtitles at **70% of the existing font size**, with **no background**.
2. **No running progress bar on each page**.
3. Show original prompts and AI answers on screen; **do not read them verbatim**. Narrate what changed and why instead.
4. Make the course noticeably faster, more engaging and dynamic; improve editing, voice delivery and meaningful animation together.
5. Estimate ElevenLabs cost; key has been entered privately.

Then the user explicitly clarified: **finish one refined version using free generation first; only activate ElevenLabs after the user reviews and confirms it.**
No paid synthesis is authorized. Do not ask another story/render permission for these requested edits.

The user also explicitly requested a **subagent to research criteria for interesting, rhythmic, dynamic online courses and audit the video**.
Final instruction in this session: quickly update this HANDOVER because the user will restart.

## Delivered baseline

- First version: `videos/ai-collaboration-course-2026/renders/final.mp4`, 21:52.146, 1920×1080/30.
- Drive derivative: `renders/final-drive.mp4`; original remains untouched.
- Drive movie: https://drive.google.com/file/d/1zlt7rnvC9DGD869YoXmgFHa3m07k1n-c/view
- Drive folder: https://drive.google.com/drive/folders/1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN
- Authoritative previous context: root `work/PROGRESS.md`, project `BRIEF.md`, `REVIEW.md`, `REPRODUCE.md`, `FACTS.md`, `TREATMENT.md`, `SCRIPT.md`, `STORYBOARD.md`, `delivery.json`.
- V11 + Slides V1–V7; nine chapters, 41 scenes, 116 shots, 474 captions.
- Existing engine: HTML/CSS → Chrome/Puppeteer plates → FFmpeg. Preserve it.
- First voice: free online Edge `zh-TW-YunJheNeural`, rate -8%; no music.
- Baseline technical QA passed. Creative weaknesses: static holds, limited motion, repetitive explanations. No perceptual audio listening was performed by prior agents.
- Existing 168-file / 2.44 GB cleanup plan is still **unapproved**. Delete nothing.

## Completed in this session

Read root AGENTS, workflow contract, entire script/storyboard, source review, delivery/QA notes, project Python/JS builders.
Loaded `.agents/skills/video-pipeline/SKILL.md`, `elevenlabs-voice/SKILL.md` + `references/v4-direction.md`, `speak-human-tw/SKILL.md`, `video-code-render/SKILL.md`, and shared design/audio references.

### Preservation

Copied original builders and delivery documents into:
`videos/ai-collaboration-course-2026/revisions/v1-source/`

Includes `produce.py`, `visuals.py`, `capture.mjs`, `render.py`, `qa.py`, brief/script/facts/treatment/review/reproduction, transcript/SRT/chapters/dialogue/storyboard.
Both original final videos and original work media remain intact.

### V2 narration

Created `videos/ai-collaboration-course-2026/revisions/v2/narration.json` with rewritten narration for S02–S41.
It explains the purpose/result of each iteration instead of echoing the prompt wording, reduces repetition, and keeps facts/limitations.
Previous protected passages remain exact: S01 (267 chars), protected S03 passage (104 chars). S01 therefore remains a longer opening.
The new complete narration is **3,118 characters**, down from **5,981**; 41 scenes retained.
Original dialogue text (2,164 characters) remains visual-only and preserved.

Ran successfully:
```sh
env VIDEO_REVISION=v2 .venv-mv/bin/python videos/ai-collaboration-course-2026/produce.py prepare
```

Created `revisions/v2/SCRIPT.md`, `TRANSCRIPT.txt`, `DIALOGUE.txt`, and `work/v2/content.json`, `protected-passages.json`.
This is a working draft, not yet a delivered/QA-passed revision.
Potential wording polish: S03 currently says `第四頁的大樓資料是假的嗎？原頁有註明：假設案例。`; consider neutral `第四頁的大樓資料從哪裡來？原頁已註明：假設案例。` before finalizing. Any edit needs prepare + regenerated affected audio.

### Code edits so far: ONLY produce.py

`produce.py` now supports `VIDEO_REVISION=v2`:

- `WORK=project/work/v2`, `DOCS=project/revisions/v2`, exported `RENDERS=project/renders/v2`.
- Revision name validated; original no-env behavior retains old directories.
- `prepare` loads revision `narration.json`, preserves protected text, writes docs to revision directory.
- V2 Edge rate **+15%**, genuine regeneration, **no time stretching**.
- Inter-scene inserted silence reduced from 0.8s to 0.24s; initial 0.20s; ending 0.8s.
- V2 caption font **44.8px = 64×0.7**; dark navy text with thin white glyph stroke, transparent canvas, no rounded backing box.
- Caption segmentation still uses old 64px width budget intentionally (short readable lines).
- V2 subtitles/chapters write into revision docs.

**These code changes are not fully tested yet.** Prepare passes. Float font size 44.8 still needs actual caption generation check.

## Active job at handover

Free Edge speech generation is **running** under `caffeinate -i`:

```sh
env VIDEO_REVISION=v2 caffeinate -i .venv-mv/bin/python -u videos/ai-collaboration-course-2026/produce.py voice
```

- Unified exec session ID: **28585**.
- Latest poll at ~13:48:43 showed generated S02, S01, S04, process still running.
- Output cache: `videos/ai-collaboration-course-2026/work/v2/vo/` (`.mp3`, `.wav`, `.json`).
- Sandbox DNS failed initially; reran with network escalation, approved. Exact command prefix is now allowed.
- Failed sandbox session 27123 exited; do not use it.
- On restart, check whether current job still exists before rerunning. If it ended/was terminated, same command resumes unchanged scene caches safely.
- Do not assume all 41 voice files or timing exist. At checkpoint there was **no `work/v2/scenes.json` or `narration.wav` yet**.

## Critical pending implementation — BEFORE rendering

Only `produce.py` was edited; remaining builders are still V1. **Do not launch a full render with them yet.**

1. `visuals.py` imports new WORK but `slide_path()` then incorrectly looks under `work/v2/slides-hd`. Fix it to reuse original `project/work/slides-hd` assets.
2. Import/use `DOCS` so V2 storyboard writes under `revisions/v2`, leaving baseline docs intact.
3. Remove `.caption-zone` backing/border and `.rail` from V2 HTML; preserve plain transparent subtitle region. Static Delta brand accent is not a running progress bar.
4. `render.py` still has its own `RENDERS=PROJECT/'renders'`. Route to imported revision `RENDERS` to avoid overwriting V1 outputs.
5. Remove the FFmpeg moving blue dot (`color=...16x6`, overlay `88+1728*min(t/duration,1)`) for V2.
6. `capture.mjs` hardcodes root `work`. Add validated `VIDEO_REVISION` routing to `work/v2`.
7. Implement meaningful per-element animation rather than repeating one whole-page entrance. Proposed approach: Chrome captures cropped semantic layers (slide/annotation, comparison halves, individual flow items, dialogue lines) and static scaffold separately; FFmpeg reveals them at narration/meaning cues. Keep text stable once shown; avoid incessant decorative motion.
8. Existing `visuals.PLAN` cue substrings refer to old narration. Update to new wording/timestamps; avoid zero/too-short shots from stale cues and chat weights. Some scenes retain many prompt pages: allow readable holds while concise matching commentary explains purpose.
9. Existing `qa.py` hardcodes baseline render/doc paths in several functions. Add revision routing or separate targeted v2 QA. Do not claim V1 evidence as V2 evidence.
10. Update canonical BRIEF/TREATMENT with current user direction and revision paths. Keep old decisions/history distinguishable.

Once voice completes: run timing/caption generation, generate revised shots, capture/layout QA, short motion sample and inspect, full render/burn/compose, technical checks/full decode, visual+audio checks, researcher audit. Finish with a completed free V2 movie for user review; no paid API calls. Prior Drive-delivery preference carries forward if exporting new version; use a new file/name, do not replace old delivered film.

## Research subagent

Spawned with explicit user authorization:
- Canonical task: `/root/course_audit_criteria`
- Proposed artifact: `videos/ai-collaboration-course-2026/revisions/v2/COURSE_AUDIT_CRITERIA.md`
- Research artifact exists on disk at handover. Read it before spawning any replacement; the live agent may not survive restart.
- Fable is unavailable; do not call this Fable review.

Findings already messaged:
- Guo 2014 engagement results are correlational; six minutes is not a universal learning limit. Simply speeding up an unenthusiastic voice is insufficient.
- Ibrahim et al. 2012 supports segmenting/signaling/weeding; Szpunar et al. 2013 supports brief retrieval prompts.
- Proposed production targets (agent recommendations, not research-derived hard cutoffs): 0 full-prompt/answer narration, 0 per-page progress bars; 44.8px subtitles/no fill; one active highlighted idea; meaningful visual changes typically every 5–10s; investigate holds >15s; matched concise commentary or short silent reading windows for prompts.
- Measured V1: median shot 10.3s; 29 shots >15s; 10 >20s; longest S41-02 36.57s. Cutting shots alone is not enough; animate actual comparisons/ordered concepts within shots.

## ElevenLabs estimate and credential handling

No synthesis or other paid call occurred.
Used safe helper `check-env`, then made root `.env` owner-only (chmod 600); never printed any secret.
Read-only authenticated `GET /v1/user/subscription` succeeded after network approval.
Sanitized result: `work/revision-v2/elevenlabs-account.json` (note this metadata folder differs from production `work/v2`).
Returned tier `payg`, active, character_count 0, character_limit 40219, remaining 40219, max_credit_limit_extension 0, currency USD.
Do not equate raw returned credit/character balance with a guaranteed zero invoice; actual credit conversion/account billing needs verification for exact paid batch.

Official public docs checked this session:
- https://elevenlabs.io/pricing/api — Eleven v4 US$0.08 / 1,000 characters, taxes excluded.
- https://elevenlabs.io/docs/overview/models — `eleven_v4`, 10,000-character per request limit.
- https://elevenlabs.io/docs/api-reference/user/subscription/get — read-only subscription fields.

Original 5,981 chars × $0.08/1,000 ≈ **US$0.48** per take, already reported to user.
Current draft 3,118 chars ≈ **US$0.25** per take before direction tags/voice surcharges/taxes/retakes.
No voice ID has been selected, no exact paid plan or approval JSON created, no sample or full batch authorized.
User expressly wants free refined film first, then confirmation before ElevenLabs. Do not initiate paid samples or ask for spend approval until the free revision is ready to review.

## Workspace safeguards

- Python: `.venv-mv/bin/python` from root. Preserve Python/torch pins and existing engine.
- Many pre-existing harness changes and untracked project files; no commit/branch switch requested.
- No deletions, no cleanup approval, no secrets staged, no Claude changes.
- Keep long local jobs under `caffeinate -i`; persist resumable state.
- Root `work/PROGRESS.md` still contains the previous delivered-state history; this HANDOVER is the newest session state.
