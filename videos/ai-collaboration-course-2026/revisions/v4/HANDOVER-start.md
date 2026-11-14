# Session handover — V3 Copilot UI correction completed, 2026-10-22

## Latest user instruction and result

The user said the AI dialogue UI and fonts must closely resemble business Microsoft 365 Copilot;
V2's 64 px text was too large. This UI-only correction is COMPLETE, rendered, inspected and exported.
No rendering, QA, encoding or upload jobs remain running. No paid services, deletion, commit or branch change.

- 38 chat shots now show 18 complete original messages, with previous-message context.
- Official actual chat screenshot chat-advanced.png is the primary geometry reference;
  the marketing home hero was not used for scale.
- 16 px message / 14 px controls at 125% = 20 px / 17.5 px output. Chrome confirms Segoe UI
  and native macOS PingFang TC. This is a public-reference reconstruction, not authenticated tenant DOM.
- Right user bubbles, plain assistant responses, Work IQ/Auto, collapsed rail and fixed bottom composer.
- Course header/footer are outside the app; cross-platform custom-function provenance retained,
  including when that prompt is visible as previous context.
- All original words retained; 76 nonchat movie segments, V2 narration, 44.8 px subtitles and timing reused.
- Old V1/V2 finals remain intact. Two V2 final hashes rechecked against prior delivery records.

## Deliverables

- Master: videos/ai-collaboration-course-2026/renders/v3/final.mp4 (620.000 sec, 1080p30)
- Drive encode: renders/v3/final-drive.mp4 (55,441,714 bytes)
- Full movie: https://drive.google.com/file/d/1i6o85L_ubx1zcWykDYgJueoYx3M9Il6L/view?usp=drivesdk
- 36.933 sec UI preview: renders/v3/copilot-ui-preview.mp4 (1,922,424 bytes)
- Preview: https://drive.google.com/file/d/1YrxFU16kYfrliCzNiBgUZUulo45IfIrQ/view?usp=drivesdk
- Same existing folder: https://drive.google.com/drive/folders/1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN
- Metadata readback verified IDs, names, MIME, sizes and parent. No sharing changes.
- V2 transcript/SRT/dialogue/chapter attachments remain valid; no duplicate uploads.
- Local before/after: renders/v3/ui-before-after.png.
- Receipt: revisions/v3/delivery.json (local SHA256, metadata readback).

## Evidence and limits

- 38/38 chat layouts pass; all current messages fit. 18 full originals exact.
- 38 decoded final UI frame matches: maximum RGB MAE0.5093/255.
- 24 decoded subtitle checks pass, maximum MAE3.4466/255.
- Master, Drive derivative and preview fully decode with empty error logs.
- A/V lag0ms, -14.2LUFS, -1.6dBTP; no black spans/flashes.
- 52 freeze warnings are declared stable reading/settled-comparison holds.
- V2, V3 and Drive AAC packet SHA256 identical. No new listening/ASR claimed.
- Six Drive frame comparisons maxMAE0.2795/255; two dense derivative frames and preview inspected.
  Remote player transcoding/playback not inspected; full-frame SSIM statistics not recorded.
- Fresh look reviewer9.2, noP0/P1, minor approximate rail/avatar noted.
- Fresh final visual review: 21 stills + six strips. Fidelity9, type9, readability9,
  current-message visibility9.5, consistency9.5, transitions9, provenance9; noP0/P1/P2.
  Scoped visual pass, not whole-film pacing/listening or Fable review. Fable unavailable.
- Unchanged V2 S07-03 short comparison hold remains outside this UI-only revision.
- All QA and review detail: revisions/v3/REVIEW.md, FINAL_REVIEW.json; renders/v3/qa/.

## Reproduction and next work

- ui_v3.py builds from frozen V2 scenes/shots, never synthesizes or retimes audio.
- capture.mjs skips every nonchat shot in v3 to avoid writing through V2 plate symlinks.
- render.py returns V2 original MP4 paths for nonchat shots; only chat segments are rerendered.
- Commands and dependencies: revisions/v3/REPRODUCE.md.
- Source snapshots: revisions/v3/source and revisions/v2-source; V1 snapshot also retained.
- References/fonts/URLs/hashes: input/references/copilot-business/sources.json.
- Canonical brief updated; measured UI scale/font check recorded in Codex video-code-render skill.
- Cleanup dry-run only at work/v3/cleanup-dry-run.txt; V3 outputs explicitly retained.
  Old deletion scope remains unapproved. No cleanup approval needs to be repeated now.
- ElevenLabs remains inactive until the user accepts the free demo and approves an exact batch/USD cap.
- Prior handover preserved at revisions/v3/HANDOVER-start.md; V2 delivery receipts still valid.

## Subsequent cost survey (no spend authorization)
User asked how much Eleven v4 would cost and explicitly requested research. Current official API rate verifiedUSD0.08/1k; narration3,118chars incl spaces/punctuation =USD0.24944 per full take. Illustrative audition+main+25%retakes+20%tag allowance:5,638chars=USD0.45104; suggestUSD1 usage budget, not an approved batch. PAYG minimumUSD5; StarterUSD6/month with commercial licence and included allowance, notUSD6 plus usage. No account authentication, generation, top-up or subscription purchase. Survey record: revisions/v3/elevenlabs-price-survey.json. Exact voice/tags and paid-demo acceptance remain unapproved.
