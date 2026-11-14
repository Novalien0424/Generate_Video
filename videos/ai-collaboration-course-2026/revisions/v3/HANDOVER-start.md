# Session handover — V2 completed, 2026-10-22 Asia/Taipei

## Current state

The user's requested FREE refined version of the Delta internal AI collaboration course is complete.
No production, verification, encoding or upload job remains running. No paid synthesis, deletion,
commit or branch change occurred. The next step belongs to the user: review this free version.
ElevenLabs must stay inactive until the user accepts the demo and approves an exact batch/USD cap.

## Deliverables

- V2 local master: `videos/ai-collaboration-course-2026/renders/v2/final.mp4`
- V2 Drive encode: `videos/ai-collaboration-course-2026/renders/v2/final-drive.mp4`
- Drive movie: https://drive.google.com/file/d/1DZpe8eNUokSlWW_oTcZboH5d_3q0HRfq/view?usp=drivesdk
- Existing folder: https://drive.google.com/drive/folders/1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN
- `V2_TRANSCRIPT.txt`, `V2_SUBTITLES.srt`, `V2_DIALOGUE.txt`, `V2_CHAPTERS.txt` uploaded there.
- Receipt: project `revisions/v2/delivery.json`; all five IDs, names, MIME types, parent and byte sizes read back.
- Source/narration/storyboard/transcript/SRT/chapters: project `revisions/v2/`.
- Reproduction: `revisions/v2/REPRODUCE.md`, using `VIDEO_REVISION=v2`.
- Current QA/review: `revisions/v2/REVIEW.md`, `FINAL_REVIEW.json`, `CONTENT_AUDIT.md`.
- Prior detailed unfinished handover preserved at `revisions/v2/HANDOVER-start.md`.

## Completed requested changes

- 10:20, 1920×1080, 30 fps; 41 scenes / nine chapters / 114 shots / 297 captions.
- Narration 3,118 characters versus 5,981; original prompt/AI responses remain visual-only and complete.
- Protected S01 and S03 passages exact. S03 question changed to neutral「資料從哪裡來」before synthesis.
- Subtitles 44.8 px = 64×70%, glyph alpha only, no backing. No per-page progress bar.
- Free online Edge `zh-TW-YunJheNeural`, +15%; original PCM preserved without time stretching.
- 150 per-element reveals, matched comparisons and flow steps; original dialogue readable from first frame.
- Minimum original-page hold 4.2 sec; 26.569 sec deliberate reading silence across the course.
- S21 moves 2.373 sec from its tail to before「第二組」; timestamps shift with it, picture duration unchanged.
- Existing HTML/CSS → Chrome/Puppeteer → FFmpeg engine retained. All original source slides reused.
- Original two delivered V1 final hashes remain unchanged; all inputs/source assets retained.

## Evidence and limitations

- 114/114 layouts zero overflow; sources/dialogue/protected passages verified; subtitle coverage 100%.
- Final sync 0 ms; -14.2 LUFS, -1.6 dBTP; no black spans or flashes; full decode exit 0 / empty log.
- 24 actual final-caption checks pass, max RGB MAE 3.4466/255.
- 27 actual settled animation frames match complete plates, max RGB MAE 0.789/255.
- All 41 original speech PCM sequences match master after removing documented inserted silence.
- 63 freeze warnings are deliberate stable reading/settled holds. Longest shot 15.17 sec includes 3 reveals.
- All 114 layout thumbnails, 24 final stills, six sequences and six Drive representative frames inspected.
- Seven local cached Whisper samples checked; NO perceptual listening or full video playback claimed.
  English names/abbreviations (HVAC/HEVC, Copilot, Delta, ChatGPT Work) remain a listening focus.
- Fresh independent final reviewer: P0=0, P1=0, P2=1; ready for FREE USER REVIEW, not Fable.
  Scores: hook8.3, readability8.6, motion8.2, composition8.5, consistency9.2, distinctiveness7.9,
  sync/pacing8.0, accuracy9.0. Not all axes≥8, so no formal all-axis creative pass claimed.
- Remaining P2 at 02:07.30–02:10.40, S07-03: after right-hand V2 reveal only 1.37 sec remain.
  Large headline explains change; pause to read source detail. Optional future fix: reveal pane earlier.
- Reviewer's tentative arithmetic concern was withdrawn: original source explicitly includes 10萬元
  annual added maintenance, so 120−10=110 net and 300/110≈2.7 are consistent. Do not reintroduce it.
- Drive derivative: 60,290,811 bytes; full decode passes; AAC packets identical; SSIM0.999172 over18,600frames.
  SHA256 a62cf4fd67605a473a7924e6182a98ccfc22c4a1ef5063a827c43804cf1c375d.
  Master SHA256 adfcf39b688b3810e4009b24121d64c1472a0b0f68aaea0ae08de7e2b3f1a8a1.
  Remote checksum not exposed; remote player transcoding/playback was not inspected.

## Code and workspace

Project builders updated: produce.py, visuals.py, capture.mjs, render.py, qa.py; new motion_v2.py.
Revision-specific folders prevent V1 overwrite. Original builders/docs archived in revisions/v1-source/.
Added one measured Codex-only pipeline note for PCM-preserving reading pauses and shifted WordBoundary.
No Claude entrypoint/settings/shared toolchain changes. Existing unrelated work remains untouched.
V2 reproduction documents and sources are preserved; syntax and git diff whitespace checks pass.

`tidy.json` now explicitly retains all current V2 files. Dry run at work/v2/cleanup-dry-run.txt.
Earlier 168-file cleanup request is still unapproved; no deletion or new cleanup permission request.
Do not treat the older approval question as answered, and do not assume an exact old plan is still current.

ElevenLabs previous public estimate: 3,118 characters × USD0.08/1,000 ≈ USD0.25 per take before
voice surcharges, tags, taxes or retries; NOT an approved quote. No voice selected or paid batch created.
Credentials remain private; do not print .env or broadly print process arguments.
