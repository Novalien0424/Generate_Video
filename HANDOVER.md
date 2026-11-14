# V5 delivered (2026-10-23), revision 4 delivered 2026-10-24 — energetic re-cut of the course, next to V4

Revision 4: S30 「小補充：Delta Visual Explainer 怎麼來的？」 (template → Copilot writes a SKILL.md → 選擇技能/管理技能/
新增技能 → @), S22 speak-human-tw link note. Now 13:46.0 (826.0 s), −14.3 LUFS / −1.8 dBTP, all verify checks PASS,
QA flips 7/7, captions 53/53, ASR 46/46, snap 50/50. Drive files replaced in place (same IDs/links): video 213,593,308 B,
transcript 18,205 B. Chapter renders are kept (renders/chapters/) so later edits re-render only changed chapters.
Drive desktop note: files created online are placeholders this session can't read; open one in TextEdit to fetch it
before overwriting.

Project: videos/ai-collab-course-v5 (records: BRIEF.md, TREATMENT.md, SCRIPT.md, FACTS.md, REPRODUCE.md, COST.json,
work/PROGRESS.md). Delta kinetic look, HyperFrames 0.8.186, one project per chapter (hf/ch01…ch10), ElevenLabs v4 voice Yu,
ElevenLabs Music bed (personal use, user-confirmed), code SFX. Narration is the clock: 796.5 s (13:16.5), 23,894 frames.
- Every page of all 7 decks (89 pages) flips at exactly 60 frames before the key pages are examined (measured 7/7).
- QA on the delivered file: verify PASS (0 freezes > 3 s, 0 black, 0 flashes, A/V +20 ms as expected), captions 51/51,
  ASR 45/45 sections, render vs snapshot 50/50. WARN loudness −16.0 LUFS / −1.5 dBTP (spoken-word level; kept on purpose).
- Fable reviews: r1 4/5/6/5/7/7/6/8 → r2 5/7/7/7/8/6/5/8 → r3 6/7.5/7.5/7/7.5/7/7/8.5 (hook, readability, motion,
  composition, style, distinctiveness, pacing, accuracy); no P0. Not an all-axis ≥8 pass; review cap (3) reached.
  Residuals: silent stretches inside flips (remarks only on some pages), hook title static at frame 0, a few P2 layout/colour
  items (S34 compare unmarked, S37/S38 slide bottom in caption band, S40 emoji checklist, S42 empty card bottoms).
- Drive `2026_Internal_Course` (1piQnQUcjPEGbQV9wevfvhSdYwcs4kGDX) now holds 4 files: V4 pair unchanged +
  `AI協作思考_V5動態版_逐字稿.txt` (1sl1zAz_1jxCez1puQKNvAD9oMC2gECOv, 17,115 B) + `AI協作思考_V5動態版.mp4`
  (1NNcHFtVv4kHV3viic5Nu25xs0z4nlTSV, 207,743,186 B = local, confirmed by Drive metadata; copied via Google Drive for desktop, installed/signed in 2026-10-23; this tmux session has file access).
- Spend ≈ US$2.39 ElevenLabs (TTS + 3 music acts + S30), no overage. Committed and pushed to main (user's choice):
  457ca29, 22ed6cd, cf5f7cd. The Codex-harness changes in the working tree are unrelated and left uncommitted.
- (Lines 12–22 describe round 3; revision 4 figures are in the paragraph at the top.)

## Clocked out — 2026-10-24

main = origin/main at cf5f7cd; V5 project and skills have no uncommitted changes. No jobs running. Kept until sign-off:
renders/chapters/ (10 chapters, with final.mp4 454 MB in renders/); after sign-off run
`tidy.py videos/ai-collab-course-v5 --signoff --apply`. TextEdit may still have the old V5 transcript open; close it
without saving. No pending work.

# V4 complete — every slide exactly 2 seconds

Latest user direction was「翻閱投影片每一張只需要停留兩秒 fix it」. Completed and delivered on2026-10-22. No unfinished render, paid request, QA or upload job remains.

Project: videos/ai-collaboration-course-2026.
- Current final: renders/v4/final.mp4,937.600s (15:37.6),1920×1080/30,48sections,183shots,344transparent captions.
- All7versions/89pages appear sequentially BEFORE their critique. Each browse page exactly60frames/2seconds;178seconds total. Analysis holds are separate and retain spoken timing.
- ElevenLabs v4 Yu Taiwan Mandarin voice. Seven complete-sentence intro excerpts replace per-page narration; no speed change. Original41lesson local timing unchanged. Source excerpt sample identity, pause reversibility and fullASR/7excerpt checks retained. No perceptual listening claim.
- Copilot native20px output, full18originalmessages and provenance retained. Source hashes/protected passages unchanged.154semanticreveals. Five final teaching plates improved for semantic line breaks/step diagram/acronym emphasis.
- Cost51successfulrequests/8512taggedchars,estimatedUS$0.680960; no topups/subscriptionchange/uncertainrequests. Two-second revision addszeroAPIcost. Existing paidtakes must NOT be regenerated blindly.

Current delivery — cleaned2026-10-23:
- Internal Course contains ONLY2files: https://drive.google.com/drive/folders/1piQnQUcjPEGbQV9wevfvhSdYwcs4kGDX
- Finalvideo: AI協作思考_最終版.mp4 https://drive.google.com/file/d/1Ki4V3gcOhsjv7GPsihj84twgVTFcTpUS/view (55948764bytes).
- Transcript: AI協作思考_逐字稿.txt https://drive.google.com/file/d/1Da8o1wz8CR-uWvouFSXVFHbpminAFBft/view (12218bytes).
- User explicitly requested cleanup:23assistant-created oldoutputs/previews/attachments/duplicatecopies and1emptyfolder permanentlydeleted afterlocalcopyverification. All14originaluserMD/PPTX files moved,IDs preserved,to AI_Stuff/AI_Video/Source/2026_Internal_Course (folder1fng3wivfMyn60CRaQGDujjy04-RHqBT7).
- Oldpreview/SRT/chapters/dialoguecloudlinks are no longer valid. Reuse the same two finalfileIDs in future; do not upload extra versions/previews/attachments by default.
- Localmaster/source/audio/reproductionrecords retained. No localfilesdeleted,commits,branchchangesornewAPIspend. Receipt/currentmetadata in revisions/v4/delivery.json. Both folders re-listed:exactly2finalfilesand14sourcefiles. No pending cleanup work.

QA: all89encodedbrowseclips60frames;107decodedsourcechecks/24captionchecks pass; all3deliveryfiles fullydecode with emptyerrorlogs.0msaudio lag. Final/DriveAACpacketsidentical,−14.23LUFS/−1.59dBTP. EightDriveframecomparisonsmaxMAE0.53193. Originalfullscan0black/0oneframeflashes;96declaredstableholds. Fivefinalpolishintervals separatelychecked after fullscan; exactaudio/timingpreserved. Scopeexplicitin final-polish-qa.json/REVIEW.md.

Two fresh final still reviews complete. Final scores8.2/8.4/8/8.5/8.8/7.8/8.1/8.7; P0/P1/P2=0. Distinctiveness7.8 is an honest residual: corporate teaching style. Do not claim all-axis creative pass, whole-film listening or Fable review. Fable unavailable. No further fix requested by reviewer.

Reproduce using revisions/v4/REPRODUCE.md; exact15-file source snapshot in source-final/. Earlier longdraft/timing and V1/V2/V3 finals preserved. V2/V3masterhashes unchanged. Cleanupdryrunonly(~2.3GBcandidates); no deletion/commit/branchchange. Preserve unrelatedworkingtreechanges. SharedElevenLabs helper authorization guard has19passingoffline tests from this production; no credentials printed.

## Clocked out — 2026-10-23

Rechecked all15source-snapshot hashes and Python syntax; current V4 SCRIPT/TRANSCRIPT match all48rendered narration sections. All89browse pages remain exactly2seconds;344captions and937.600s timeline match delivery. Root SCRIPT.md now explicitly links to current V4 while preserving the archived V1 text. Verification: work/v4/clock-out-check.json. No new rendering or API spend; no pending work.
