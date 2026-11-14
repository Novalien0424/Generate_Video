# V2 free refinement completed — 2026-10-22

All production and delivery work complete; no running production jobs. Latest authoritative handover:
`HANDOVER.md`. Movie: `videos/ai-collaboration-course-2026/renders/v2/final.mp4` (10:20, 1080p30).
Drive: https://drive.google.com/file/d/1DZpe8eNUokSlWW_oTcZboH5d_3q0HRfq/view?usp=drivesdk
Five V2 files uploaded and metadata-readback verified; receipt in project revisions/v2/delivery.json.
44.8px transparent subtitles, zero progress bars, visual-only complete dialogue, shorter commentary,
150 semantic reveals. Technical checks/full decode/visual samples complete. No perceptual listening.
Independent final round1: [8.3,8.6,8.2,8.5,9.2,7.9,8.0,9.0]; P0=0,P1=0,P2=1; non-Fable.
Free user review ready; formal all-axis≥8 not claimed. Residual short S07 comparison reading window.
No further agent round or render required; await user feedback. ElevenLabs not enabled or authorized.
Original finals/inputs preserved with hashes verified. No cleanup/commit/branch/toolchain change.
`/usage` unavailable. Detailed inspected evidence and limitations: project revisions/v2/REVIEW.md.

# Historical V2 production checkpoint — 2026-10-22

Free refined course resumed from HANDOVER. All 41 free Edge voices complete; 619.985s narration timeline,
297 transparent 44.8px subtitles, 114 planned shots, 150 per-element reveals. Reading holds added to
S14/S15/S16/S27/S35; no audio stretch. Original finals/source files retained. S03 neutral wording fixed.
Revised builders route VIDEO_REVISION=v2 to isolated docs/work/renders; existing engine preserved.
Capture/layout passed 114/114; 27 settled video frames compared with source plates pass (max RGB MAE 0.789).
All 114 shots rendered. Main render 25828 completed; S21 reading pause moved before second pair without changing total duration.
Final burn/compose/verify/decode/caption-check/pack job is session 4466; not yet delivered.
Seven cached Whisper samples complete; speech semantics/number checks only, no listening claim.
Final technical/visual audit plus Drive upload remain pending. No paid synthesis or cleanup authorized.
Subagent content audit in revisions/v2/CONTENT_AUDIT.md; not Fable; final visual audit pending.

# Codex video harness — checkpoint

## Active revision checkpoint — 2026-10-22 13:49 Asia/Taipei

User requested smaller transparent subtitles, no page progress bars, screen-only prompts/AI replies,
faster energetic narration/editing/meaningful animation. Explicitly wants a refined FREE version
first and will confirm before any ElevenLabs generation. User authorized a research subagent
for online-course audit criteria. Newest resumable state is **`HANDOVER.md` at repository root**.
V2 narration draft is 3,118 characters versus 5,981; 41 scenes and protected passages preserved.
Only produce.py has been adapted so far; other builders still need revision routing and motion work.
Free Edge generation active at checkpoint, session 28585, outputs work/v2/vo; check before restarting.
No V2 render/timing/QA yet. Both original finals and archived v1 sources preserved. No paid synthesis.

## Latest task — ElevenLabs V4 skill, 2026-10-22

User requested `.env` placeholder inspection and a researched, reusable emotion-directed V4 skill.
Root `.env` is absent; `.env.example:7` has an empty `ELEVENLABS_API_KEY`. Exported field also
absent. No secrets printed, no real credential file created and no Keychain authentication attempted.
Official V4, model catalog, prompting, timing API, settings, dialogue and pricing docs surveyed.
Important: model `eleven_v4` still uses the `/v1` API; V4-specific docs exclude Speed/Style sliders
and SSML. Do not inherit generic or V3 controls. `zh` is not a guaranteed Taiwan accent.

New Codex entrypoint: `.agents/skills/elevenlabs-voice/`; reference, UI metadata and a neutral-versus-
curious batch example included. Standard-library helper: `skills/codex-harness/elevenlabs_voice.py`
with `check-env`, offline `plan` and explicitly approved `generate` commands. Pipeline and Codex
AGENTS routing updated; shared Claude entrypoints/scripts, launcher and dependency pins untouched.
Paid execution requires actual user demo acceptance, exact digest-bound batch approval and USD cap;
it reserves quoted estimates, rejects silent retries/fallbacks, preserves request IDs and original
text, and requires new audio timing before picture rebuild. No account-wide hard billing cap claimed.
New offline tests: 18, combined harness suite 31. Skill/link/UI checks and actual offline CLI quote
pass. Example: 96 tagged characters / two takes estimated USD 0.007680 at the checked public rate,
not an authorized production quote. No paid network call or live voice/access/billing QA performed.
User still needs to enter their key privately, accept the local film voice demo and approve a
quoted blind A/B batch before synthesis. No new film audio or storyboard changes in this task.
Previous Drive delivery remains available; the 168-file cleanup scope below still awaits approval.

## Active project — AI collaboration course, delivered 2026-10-22

Follow-up: Drive delivery completed; cleanup awaits exact-scope approval.
User requested Drive delivery and cleanup as a permanent skills routine.
Codex pipeline now routes to `.agents/skills/video-pipeline/references/delivery-cleanup.md`;
shared Claude entrypoints/scripts are unchanged. Skill validation, isolated tidy-plan checks and
five Claude compatibility regressions pass. Project `tidy.json` and `cleanup-plan.json` list
168 obsolete files / 2438170956 bytes; exact-scope approval requested, not yet received.
Export is verified; do not apply deletion until that approval arrives.
Drive output folder is `1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN` under Video_Production_V11.
Movie, TRANSCRIPT, SUBTITLES, DIALOGUE and CHAPTERS uploaded; all five metadata readbacks match
name, MIME type, parent and byte size. Receipt: project `delivery.json`; remote checksum unavailable.
Movie ID `1zlt7rnvC9DGD869YoXmgFHa3m07k1n-c`, URL:
https://drive.google.com/file/d/1zlt7rnvC9DGD869YoXmgFHa3m07k1n-c/view?usp=drivesdk
Connector rejected the 490393680-byte original before invocation (100 MiB connector limit).
Retained original; completed same-resolution libx264 CRF 18 / slow / copied-AAC delivery encode
at `renders/final-drive.mp4`, 104264522 bytes. It fits the connector limit.
Session 57154 completed with exit 0: derivative verification/full decode passed, SSIM vs original
0.999120 across 39364 frames, compressed AAC hashes identical. 24-frame contact sheet inspected.
Drive version SHA-256: 803370e2e30fab89e849498f7e27df6dbc1cec7765f24cfcfaed436d4fa51d38.
No running jobs. Next only if user approves the displayed 168-file cleanup list: recheck unchanged
plan, execute shared tidy.py, verify retained hashes/content and report actual freed bytes.
Keep all QA packs, current revision assets and both finals. Update REVIEW/REPRODUCE archive
references and delivery/cleanup receipts after deletion; no deletions have occurred yet.

AI first version is complete at `videos/ai-collaboration-course-2026/renders/final.mp4`.
All production jobs finished, including the post-review correction render (session 32025, exit 0).
No render, installation or ASR process remains from this production. No commit, branch switch,
paid API use, asset deletion or public release. Requested Drive delivery is recorded above.

- 21:52.146, 1920×1080, 30 fps, H.264/AAC; 9 chapters, 41 scenes, 116 shots, 474 burned captions.
- Taiwan male Edge voice `zh-TW-YunJheNeural`, rate -8%, explicitly free online (not offline).
- Deliverables: final.mp4, TRANSCRIPT.txt, SUBTITLES.srt, DIALOGUE.txt, CHAPTERS.txt.
- Movie: 490393680 bytes; SHA-256
  `01203512740eaba3781930dc58cb0358daa5b5f8cb5d02b87b3a0061813eeaa2`.
- Source and reproduction: BRIEF.md, FACTS.md, TREATMENT.md, SCRIPT.md, STORYBOARD.md, REPRODUCE.md.
  Final status, review scores, evidence and remaining limitations are in project REVIEW.md.

### Source / authority

User answered all six questions and explicitly authorized production: all Delta employees;
preserve 幻覺 and angle-bracket wording; company M365 Copilot teaching simulation from official UI;
Delta branding; calm Taiwan male voice; 1080p 16:9 with burned captions and separate transcript.
V11 alone plus seven slide decks (89 pages) used. Copied all eight unchanged to Drive folder
Video_Production_V11 (`1fng3wivfMyn60CRaQGDujjy04-RHqBT7`) and local input/source/.
Six older MD files excluded, not deleted. Cloud parents, eight hashes and byte sizes verified.
Corrected local CJK source previews used; original PPTX unchanged.
Delta Visual Explainer v2 was FOUND via ChatGPT Work MCP resources and retained in input/delta-work-skill/.
This corrects the earlier local-only search; no missing-skill YouTube fallback was needed.
HTML/CSS plates → Chrome → FFmpeg 9.0.1, with narration-owned timing and no audio stretching.

### Completed QA / review

Final verification: -14.2 LUFS, -1.6 dBTP, 0 ms lag, no black spans or flashes;
full decode exit 0 and empty error log. 75 declared reading-hold freeze warnings retained.
116 layouts pass with zero overflows; all plate contact sheets inspected.
Protected passages exact, original dialogue order/text exact excluding layout/Markdown,
eight source hashes unchanged, timeline contiguous, captions 100% normalized text coverage.
Actual final-video caption crops: 24/24 pass, maximum RGB MAE 1.2756/255.
Final post-fix pack: renders/qa/final-pack-r3/; inspected its contact/phone sheets, six motion strips
and enlarged S21/S27/S35/S38 frames. This pack is self-review, not a third independent score.

One look review: scores [9,8,6,8,9,8,5,9], no P0, two P1 fixed with five-phase opening and contrast.
Final round 1: [8,7.2,6.8,8.5,9,7.1,7.4,8], no P0, two P1 fixed: 64 px dialogue/captions,
shorter pages, neutral custom-command UI, explicit Copilot versus ChatGPT Work provenance,
S22/S31 narration clarifications. final-pack/ and revisions/round1/ retained.
Final round 2: [7.5,7.7,6.3,8.2,8.7,6.8,7,7.6], no P0, one P1 and six P2.
P1 fixed: every original-command page mentioning electricity/energy price context carries a
prominent unverified-scenario heading (S06-01, S27-02, S35-01), asserted and visually rechecked.
Other fixes: four-line measured dialogue pagination, intact parentheses/English phrases,
S21 two successive 64 px before/after pairs, S14 2×2 checklist, S38 64 px vertical layers,
opening meeting-note cue matches narration. final-pack-r2/ and revisions/round2/ retained.
All review is non-Fable; /usage unavailable. No claim of all-axis ≥8 creative pass.
Residual P2: conservative motion/hook, source-slide fine print and some short comparison holds,
minor CJK widow. Final scores are not retroactively changed after self-review.

Seven local cached Whisper ASR samples checked, including changed S22/S31; tail hallucinations
and English-name ambiguity are not subtitle sources or proof of actual pronunciation.
No perceptual listening: user must listen before approving voice / formal release.
ElevenLabs requires the user's demo acceptance plus a quoted batch and USD cap, not credentials alone.
No next render is required to inspect this version. Resume only from user feedback.

This production changed project files and two Codex-only skill notes (WordBoundary alignment,
FFmpeg PNG-caption fallback); it did not modify Claude skill entrypoints, shared executable code,
settings, hooks, launcher or billing. Earlier harness work below remains separate.

2026-10-21, Asia/Taipei. Resumed after reboot. **Local video engines are ready**: four completed
renders, inspected frames and measured audio QA. The current audit is
`docs/codex-harness-audit.md`, replacing the old October 8 audit.

## Delivered work

- Nine compact `.agents/skills/` entrypoints: pipeline, doctor, fal quote/recovery, fleet,
  HyperFrames, Remotion, code rendering, Taiwan Chinese and English polish.
- Root/nested instruction precedence preserved; project contract prevents extra approval
  gates, engine migration, unintended spend, narration duplication and unapproved cleanup.
- `.codex/config.toml`: trusted-project default `gpt-6-astra`; not proof of runtime selection.
- Locked upstream engine references installed under ignored `skills/vendor/`; restore/check
  with `.venv-mv/bin/python skills/codex-harness/setup.py install|check`.
- Blender 5.2.2 LTS, MPFB 2.0.18 and its official core asset pack installed. Shared Python 3.12 and torch/torchaudio 2.8
  preserved. No local H3/LTX, paid generation, branch switch, commit or media deletion.
- Reproducible fixtures/runner in `skills/codex-harness/`; npm dependencies installed.
  `smoke.py --output` is limited to subdirectories of `videos/_codex-smoke/`.

## Evidence

Directory: `videos/_codex-smoke/validated/` (ignored generated media).

- `final.mp4`: HyperFrames → shared composition, 1280×720/30, 10.233333 seconds.
- `remotion.mp4`, `manim.mp4`: 640×360/30, two seconds each.
- `blender.mp4`: EEVEE, 640×360/30, one second.
- `results.json`, `REVIEW.md`, `logs/`, four `*-sheet.jpg`, `transition.jpg`, `qa/report.json`.
- English master: 10.225 seconds; sync 0 ms, −14.0 LUFS, −2.5 dBTP. Local Whisper matches
  all 24 words. Meijia zh-TW sample: `work/zh-TW.aiff`, 5.142 seconds.
- All render/decode checks passed and frames were inspected. Audio signal/transcript checked;
  no perceptual listening. Static-title freeze warning retained with motion/hold explanation.
- All 46 offline tests pass: thirteen harness, eleven composition/verification, twenty-two fal.
  Nine frontmatters, 39 local links across seventeen docs, JSON/TOML, harness syntax and
  `git diff --check` pass. Reference restore hashes and repeated-install no-op pass.

## Completion scope

New local code-rendered video production is ready. The next creative task needs its brief and
the normal single story/script approval, not another harness setup pass. Paid providers and
remote dispatch/export still require their task-specific authorization and validation.
Final Blender exit-code regression render passed and its sheet was inspected in
`videos/_codex-smoke/final-blender-check/`. An intentional Python exception returned the
configured nonzero exit code. LaTeX and dvisvgm are installed. All jobs have finished;
no background install/render remains. Changes are saved, unstaged and uncommitted.

## Existing-film limitation

`videos/y-sin-embargo-mv/blender/chars/hy26.blend` loads 11 objects/one armature but references
12 missing images at the first check, several actively linked to materials. Official core
assets restored five; seven community/custom images remain missing. See the evidence file
`mv-asset-check.json`. This includes project `blender/textures/eye_dark_brown.png`.
No production `.blend` or builder was modified. Preserve the approved appearance; recover
originals before resuming that particular film rather than silently substitute.

Core archive: `videos/_codex-smoke/validated/downloads/makehuman_system_assets_cc0.zip`.
SHA-256: `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107`.
Integrity/path validation passed; installation preserved any differing existing file.

Fable is unavailable; performed self-review, not Fable review. No production/creative film
review was claimed. Engine fixtures need no additional story approval under root AGENTS.md.

## Claude compatibility follow-up

User requested preserving Claude Code's workflow. Restored the three shared pipeline docs
to their pre-migration contents, matching installed Claude copies. All four maintained Claude
skill folders and their executable code are unchanged. Moved Codex-specific polish and final
export overrides into its own entrypoints; its cleanup safeguard remains there.
Root `AGENTS.md` and `CLAUDE.md` explicitly separate routing/settings and preserve Claude's
launcher, cost guard, engine/polish skills and hooks. No real Claude installation/settings
were written. Five new isolated compatibility regressions pass (13 harness tests total).
Claude CLI `--version` works; no live Claude conversation or paid provider call was made.

## 2026-10-22 V3 Copilot UI correction
User requests realistic business UI and smaller chat font. In progress: official screenshot reference, Segoe UI + native CJK, 20 px output body at 125% desktop scale. Preserve V2 voice/timing/captions and all prior finals. No paid services.

V3 look round 1: independent fresh reviewer overall9.2; P0=0,P1=0,P2=1 (minor peripheral glyph/avatar differences). Actual Chrome font query confirms Segoe UI and PingFang TC. 38/38 dialogue layouts pass; all 18 originals exact; 76 other plates/timing/captions unchanged. Full rendering under caffeinate; pending final QA and Drive export. Usage reading unavailable.

## 2026-10-22 V3 COMPLETE
38 chat shots /18 originals at20px;76 nonchat movie segments and all timing/captions reused.
Final620s1080p30 and36.933s preview rendered and all three deliverables fully decoded.
38 final UI checks maxMAE0.5093;24 subtitle checks pass;6 Drive frame comparisons maxMAE0.2795.
AAC packets identicalV2/V3/Drive;0mslag,-14.2LUFS,-1.6dBTP;0black/flashes;52declared stable holds.
Fresh final reviewer: fidelity9,type9,readability9,visibility9.5,consistency9.5,transitions9,provenance9;P0/P1/P2=0. Scoped visuals only. Usage reading unavailable.
Drive full1i6o85L_ubx1zcWykDYgJueoYx3M9Il6L;preview1YrxFU16kYfrliCzNiBgUZUulo45IfIrQ. Readback size/name/MIME/parent verified.
No active jobs, paid API, deletion, commit or branch change. Dry-run preserved under work/v3.

## 2026-10-22 V4 active
User explicitly authorized full-deck browsing and expressive ElevenLabs production. 89 source slides inventoried. V4 model/account/voice verified by read-only API; Yu library voice added (rate1). Two sample takes267chars/$0.02136 started; total internal ceiling$1. Full revised narration, voice, timing, movie/QA/export pending. Prior finals preserved.

V4 main48takes complete. Quoted8187chars=$0.65496 plus samples267chars=$0.02136, totalestimate$0.67632. No retakes/topups. New master1720.6667sec; 89pages precede critique;183shots/612captions. Canonical speech PCM preserved and all alignment text covered. Running local fulltake Whisper checks (session41012); no perceptual-listening claim.

V4 look round1 complete, scores8/8.2/8/8.4/8.8/7.5/8/8.5, no blocking defects. Addressed low distinctive score with actual deck-cover opener, enlarged source schedule columns, prominent provenance. Rechecked8affected layouts; native20px chat unchanged. Final independent review pending.

V4 deliberateS04clarityretake58chars=$0.004640; totalestimated$0.680960,51completedAPIrequests,48chosentakes. NewS04ASRexact; originalretained. All130spansunchanged. Reburningcaptionssession92290; picture.mp4alreadycomplete. All48chosenrawtakesASRreviewed,noomissions/spokentags,0clippedsamples; notperceptuallistening.

V4 final caption burn complete; compose session59523 normalizes/muxes final voice. Full decoded source/caption and final review/export pending. Source audio48takes checked, paid51requests estimated$0.680960. No pending paid requests.

V4 latest steering: ALL89browsepagesexactly2sec. Removedperpagevoice;7introexcerptsfromexistingtakes,notimestretch/nospend. New937.600s,48sections,183shots,344captions. All183HTMLunchanged;94lessonvideo segmentsreusedafterinput/content/localtimingidentityproof. Rendering89two-secondpages,thenburn/compose/QA/export. Priorlongmasterandtimingspreserved.

V4 final round1: scores8.5/8.6/8/8.4/9/7.8/8/8.8, P0=0,P1=0. P2 semantic linebreaks(3shots) and generic diagrams(2shots) fixed,5layoutschecked. Caption/audio/timelineunchanged. Rendering5affectedshots, thenreburnandcopyverifiedaudio; reviewround2pending. Usage unavailable.

## 2026-10-22 V4 COMPLETE — exact2seconds
937.600s1080p30;89pages×60frames before critique;48sections/183shots/344captions. Sevenintroexcerpts reuse existingpaidvoice; no time stretch/newAPIspend. Totalestimated$0.680960.
Finalround2:8.2/8.4/8/8.5/8.8/7.8/8.1/8.7;P0/P1/P2=0. Distinctiveness7.8 disclosed; corporate aesthetic, no remaining concretefix. Fableunavailable; stillreviewonly. Usageunavailable.
107source+24captionchecks;all3deliveriesfullydecode;0mslag;DriveAACidenticalmaster;−14.23LUFS/−1.59dBTP. Fivepolishedintervalscheckedafterpriorfullscan, scope documented.
FullDrive1Ki4V3gcOhsjv7GPsihj84twgVTFcTpUS;preview1cbvt2BQU0rO108GRRpgEiedwAp_tnAP2;3updatedattachments. Fivefilesreadbackverified. Alljobsfinished. Tidy dryrunonly2.3GBcandidates;nodeletion,commit,branchchange. Priorfinals preserved.

## 2026-10-23 Clocked out
Current V4 script/code/delivery consistency verified:15source hashes,48narration sections,89pages×2seconds,344captions,937.600seconds. Added latest-script pointer to historical root SCRIPT.md; updated HANDOVER. No additional render/API calls or pending work.

## 2026-10-23 Drive cleanup COMPLETE
Userrequestedonlyfinaltranscript/video in InternalCourse. Moved/renamed existingfinal2files into course root, preservingIDs. Removed23verifiedassistantoutputs/duplicatecopies plus1emptyfolder. Moved14originalMD/PPTX into existingSource/2026_Internal_Course (reusedproductionfolder). Finalreadback:course2files,sourcearchive14files. Localfilesunchanged. CurrentdeliveryreceiptandHANDOVERupdated;no pendingwork.
