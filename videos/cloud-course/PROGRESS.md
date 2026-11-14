# PROGRESS — cloud-course (resume here)

Last updated: 2026-11-14 10:25 (session 1). Read `## STATE` and `## REBRAND` first; older sections below are history. User instruction: restructure the course, produce units 1 and
2 with ElevenLabs speech, audit when all is done (no intermediate approvals).

## Done
- Source: zip copied from Drive (`AI_Stuff/AI_Course`) to `input/`, unpacked to `input/source/`.
  Read in full: README, study guide, glossary, narration of M01–M03. M04–M08 read by section
  titles + study guide only; read each in full when scripting units 3–9.
- COURSE.md (9 units: the user's 8 + a Cloud VMS closing unit), BRIEF.md.
- ch01, ch02: SCRIPT.md, FACTS.md, STORYBOARD.md (animation map; every cue verified as a unique
  in-order quote of its scene's narration).
- De-AI pass (speak-human-tw, applied without confirmation because the user audits at the end):
  7 narration edits. ch01: S05 (dropped a 不是…是 contrast, added 換一支手機登入), S07 and S10
  (reworded 方塊是分工 so the 不是 A 是 B form appears once in the film), S09 (split the 而不是
  sentence). ch02: S05 (cut the 最重要的觀念 lead-in; 分辨的方法很簡單 → 怎麼分？), S08 (第一/第二/第三
  → 先說/再來/還有, because S09 already counts three).
- Voice: ElevenLabs eleven_v4, Yu. 19 takes in `ch0N/work/voice/takes/` (mp3 + alignment JSON,
  coverage 1.0). ch01 280.5 s, ch02 271.8 s of speech. Estimate US$0.25; quota moved 8,430 → 9,064
  characters. Ledgers: `ch0N/work/voice/takes/ledger.json`.

- Voice QA (tester, faster-whisper large-v3): no cut-offs, no tags read aloud, numbers and English
  terms correct; all mismatches are homophones except 佇列 heard as 劇烈/肚裂 in ch02 S05/S07
  (probably a rare-word ASR miss; not listened to). No retakes.
- Timing layer: `scripts/timeline.py` + `test_timeline.py` (10 pass). ch01 = 8845 f (4:54.8),
  groups A 0+1765, B 1765+3412, C 5177+3668. ch02 = 8555 f (4:45.2), groups A 0+2408, B 2408+2832,
  C 5240+3315. 105 + 96 cues. Outputs in `ch0N/work/` (narration.wav, timeline.json, cues.json,
  captions.*) and `ch0N/TRANSCRIPT.txt`.
- Look tests A/B/C built (`looks/a|b|c`, each with review sheets, stills, draft MP4). Fresh
  reviewer (stills only): B 54 / C 50 / A 44 on the 20 s test, recommends C for the course with
  B's poster cards and A's tea-shop identity as station pictures. Decision: TREATMENT.md (波波線).
  Order line changed from red to tangerine so red can mean failure.

- Shared library `shared/` (lib, py/hfkit.py, kit sheet, README.md conventions) and
  `scripts/hfgroup.py` (new/build/check/review/render/stills). ch01 group A (S01–S03) built,
  strict check 0 errors / 0 warnings, sheets + stills read and accepted by the main session
  (2026-11-14) with fixes sent back: closer framing in S03 b01–b04, storefront x-ray leftovers,
  bigger type + line motif on the question / next-episode cards (library), re-render the draft.
- Bed maps written: `ch0N/work/bed-map.json` (music-bed states by cue id).

## Group state (built / checked / sheets read / delivery render / reviewed)
| Group | State |
|---|---|
| ch01 A (S01–S03) | round 1 + round 2 fixes done and accepted; delivery render current |
| ch01 B (S04–S07) | round 1 + round 2 fixes done and accepted; delivery render in the background chain |
| ch01 C (S08–S10) | round 1 + round 2 fixes done and accepted (has `framing.py` audit); delivery render current |
| ch02 A (S01–S03) | built after the stall, two fix passes, accepted; delivery render `ch02/renders/groups/A.mp4` (2408 f) current |
| ch02 B (S04–S06) | polish round done and accepted; delivery render in the background chain |
| ch02 C (S07–S09) | polish round done and accepted; delivery render in the background chain |

Library owner (builder of ch01 A) is fixing library defects found by the groups (takeaway hinge,
question caret, desk.slide overlap, mask insets, tick.show, README notes). `sc02.py`/`sc03.py` in
the course root are stray stubs (probably ch02 A's): ask that builder, then remove.

## ch01 film state (2026-11-14 ~04:00)
- `ch01/renders/raw.mp4` 8845 f (joined), `ch01/renders/ch01-final.mp4` composed (bed −5 dB, effects
  +2 dB, soft subtitles) and verified: PASS on streams, size, fps, duration, sync (+0 ms), true peak,
  loudness (−14.2 LUFS). WARN: 9 still spans > 3 s (title hold 15.7–19.7 intended; others about 3 s
  at 9.3, 27.3, 30.8, 51.9, 65.7, 128.2 …). Decide after the review whether to add idle motion.
- Sound: `sound.py` re-run with all 305 events; 22 tests pass.
- Review pack: `ch01/renders/qa/pack/` (`scripts/review_pack.py ch01`). Round 1 reviewer running.

## REBRAND to Vortex (user, 2026-11-14 ~08:00) — in progress, supersedes "ch01 FINAL" below
User: "change all branding to "Vortex" and go get the Vortex by VIVOTEK logo, this course is for
Vortex PM … this include our chapter 1 as well"; chose course branding (logo on title / recap /
question / next-episode cards + a small corner mark); then "波波茶鋪need to be Vortex 茶鋪".
- Done: 波波茶舖 → `Vortex 茶鋪` in SCRIPT, STORYBOARD, FACTS, COURSE, BRIEF, TREATMENT, voice batches.
  Old takes kept in `ch0N/work/voice/takes-before-vortex/`. Re-recorded ch01 S02, S07, S10 and
  ch02 S01 (ElevenLabs, about US$0.05; ASR without a hint hears "Vortex茶鋪" in all four).
- Done: `timeline.py ch01` → 9073 f (5:02.4); groups A 0+1821, B 1821+3496, C 5317+3756. S02 +56 f,
  S07 +84 f, S10 +88 f (new takes: cue frames inside those scenes moved); other scenes only shifted.
- Done: `timeline.py ch02` → 8557 f (4:45.2); groups A 0+2410, B 2410+2832, C 5242+3315 (only S01
  changed; B and C scene-local cues identical).
- Done: logo fetched and checked by eye. Use `brand/vortex/vortexcloud-logo.svg` (canvas) and
  `vortexcloud-logo-white.svg` (ink): site header/footer files, no click-through. `partner-kit/`
  (same artwork + official style guide) came through a click-through licence ("lawful internal use");
  flag to the user. Brand rules written into TREATMENT.md `## Brand`.
- Briefed 08:45: library owner (ch01 A builder) → library Part 1 (corner mark auto-injected, logo on
  cards, phone header / storefront / board idle, half-width Latin tiles, kit, README `Brand`
  section) then ch01 A; ch01 B, ch01 C, ch02 A builders → rebuild on the new timeline, re-tune the
  re-recorded scene, own strings, reserve the bottom-right 290 x 104 px, then rebuild on the
  library; ch02 B+C builder → same, queued behind its final pass.
- Next: accept each report (stills), then for each unit `deliver.py render` (all groups) → `join` →
  `sound.py` → `compose` → `verify` → spot-check sheet → Drive (replace unit 1, add unit 2) →
  COST.json (voice total now about US$0.30).
- ch01 REBRANDED FINAL (09:37): all three groups rebuilt on the brand library (tab 290 x 120) and
  the new timeline; `ch01/renders/ch01-final.mp4` 9073 f, 302.43 s, 73.7 MB; verify all PASS (sync
  +0 ms, −14.3 LUFS); WARN 3 still spans > 3 s (title hold; 129.8–133.2; 160.7–164.1). 20-frame
  spot-check read by the main session: corner mark on every frame, logos on the cards, `Vortex 茶鋪`
  on sign / phone / board, no 波波 in captions or transcript. No new independent review after the
  rebrand. Drive: the three unit 1 files in `AI_Stuff/AI_Course/Cloud_Course_Videos/` replaced at
  09:37 (mp4 sha256 790fde88… matches local).
- ch02 REBRANDED FINAL (10:22): final-pass fixes + rebrand in all three groups;
  `ch02/renders/ch02-final.mp4` 8557 f, 285.23 s, 64.2 MB; verify all PASS, no still span > 3 s.
  25-frame spot-check + whip-cut strip read by the main session. Drive: `第2集_為什麼要拆成微服務.mp4`
  (sha256 5a5cbadd… matches local), `第2集_逐字稿.txt`, `第2集_字幕.srt` added to the same folder.
  No independent review after the final pass and rebrand (two rounds were run before them).

## STATE: units 1 and 2 delivered (2026-11-14 10:22) — waiting for the user's audit
- Nothing is committed (ask branch + PR vs main first). Group renders, takes-before-vortex and the
  old draft renders are kept until sign-off.
- For the audit: review scores ended 7–8.5, not 8 on every axis (ch01 three rounds, ch02 two);
  nobody has listened to voice / bed / effects (measurements only; 佇列 misheard by ASR in ch02 S05,
  S07); unit 9 (結業篇) is my addition; partner-kit licence click-through (delete
  `brand/vortex/partner-kit/` if not accepted); `虛構案例` tag kept on Vortex 茶鋪; board tile
  alignment (blank fifth tile after 訂單成立, name off-centre on 8 tiles); ch02 two moves became cuts
  (S04 b08, S07 b07); ch01 parked 下一集 payment card put away early; windows with more than 8
  effects in 2 s (see `work/sound-report.json`); M04–M08 of the reference read by titles only.
- Next after sign-off: units 3–9 (read the matching reference modules in full; start scripts from
  the Vortex names; reuse `shared/`, `scripts/`, the reviewer brief and the reserved-corner rule).

## ch01 FINAL (2026-11-14, about 07:20)
- `ch01/renders/ch01-final.mp4`: 8845 frames, 294.83 s, 1920x1080@30, H.264 + AAC + soft zh subtitles,
  72.7 MB. verify: all PASS (sync +0 ms, −14.2 LUFS, TP −2.4 dBTP); WARN 2 still spans > 3 s (title
  hold 15.7–19.7 intended; 127.9–131.3 in S06, small motion only). Spot-check sheet of 12 frames read
  by the main session: final-pass fixes present (前端 on a phone outside 機房, 小單 lifting the lid,
  cutaway shop, real ledger row, brackets and tags, end card).
- Three review rounds done (cap). Residual list for the audit: scores 7–8 (hook, motion, composition
  at 7); 小單 absent from about 91–133 s; whole-map plates 44–48 px; takeaway card long (about 20 s);
  four windows with more than 8 effects in 2 s; no listening check by a human on voice, bed or effects.
- Copied to Drive 07:14 at the user's request: `AI_Stuff/AI_Course/Cloud_Course_Videos/` (new folder) with
  `第1集_一個雲端產品實際由什麼組成.mp4` (sha256 matches the local file), `第1集_逐字稿.txt`, `第1集_字幕.srt`.
  Unit 2 goes into the same folder when final (check each target name does not exist first).

## Now (about 06:00)
- Two background chains are running: ch01 (render B → join → sound → compose → verify → pack) and
  ch02 (render B, C → join → sound → compose → verify → pack). When ch01's finishes: round 3 reviewer
  (last). When ch02's finishes: its round 1 reviewer. Same reviewer brief as before (general-purpose,
  no model override, pack folder only, may extract up to 20 extra frames).
- Then: fix what round 3 / ch02 review find (cap: ch02 3 rounds), deliver to Drive, COST.json, tidy.

## Watch-outs
- Builders sometimes type the home path as `novalien0024`; a write there waits for a permission
  nobody gives and the agent hangs silently. If a builder is quiet for over 45 minutes, check the
  newest file times in its group folder and its transcript's last tool call; stop it (TaskStop) and
  resume it with SendMessage.

## Review log
- ch01 round 1 (fresh reviewer, stills only, 04:10): hook 6.5, readability 7, motion 7, composition
  6.5, style 8.5, delight 7.5, sync/pacing 7, accuracy 7.5. No P0, 8 P1, 16 P2. Fixes sent 04:15 to the
  three ch01 builders (A: bigger look + route in the hook, margins, four inner blocks, part-name chips
  in S03, idle holds, `nextCard` library change; B: plate cut in S05, S06 b02 framing, larger racks and
  plates, perched stations on the cloud, blue band for 儲存空間, row sizes; C: plates never half-cut in
  pushes, all tiles grey on 全部, real-time replay counter, pan blur, 前端 plate on the phone, named place
  marks on the takeaway card, teaser on 後端, end card). Storyboard amended (S03 b1–4, S07 b14, S10 b2).
  Not taken: an owner for the clerk's hands; moving the S04 phone inset. Episode count settled as
  eight episodes plus a closing 結業篇 (TREATMENT.md reworded; narration says 八集).
- ch01 round 2 (new reviewer, stills + 20 extra frames): hook 7, readability 7, motion 7.5,
  composition 7, style 8.5, delight 8, sync/pacing 7.5, accuracy 9. No P0, 5 P1, 18 P2. Fixes sent to
  the three ch01 builders (A: `？` stops on the unknown route + larger 小單 in the hook, stop spacing,
  silhouettes inside the see-through shop, S03 chips, sharp 小單 in follow moves [library], `ep` on
  questionCard [library]; B: S07 opening framing, chore tags 56 px, 機房 sign, network behind the
  racks, counter sliver, clerk's hands, row sizes, ink pill; C: ⑤ on a line, A-12 crowding, 小單 not
  waiting before the lens arrives, board flips 狀況一/二, episode badge). Storyboard amended (S01 b5,
  S02 b5–6, S09 b2/b7). Order-line colour checked in the final film: #FF6A3D (token #FF6B3D); the
  reviewer's reading was a JPEG artifact. Round 3 is the last; then deliver with a residual list.
- ch01 round 3 (new reviewer, last round): hook 7, readability 8, motion 7, composition 7, style 8,
  delight 8, sync/pacing 8, accuracy 8. No P0, 4 P1, 16 P2. Review cap reached: no round 4. One P1 is
  a teaching error and must be fixed regardless (前端 drawn on a rack inside 機房 at the `＝4 台？`
  beat); final fix pass sent to the three builders, verified by check + stills + my own read, then
  re-render, compose, verify, deliver with the residual list.
- ch02 round 1 (new reviewer): hook 7, readability 7, motion 7, composition 7, style 8, delight 7,
  sync/pacing 8, accuracy 8. No P0, 4 P1, 19 P2. Fixes sent to the ch02 builders (A: 小單 present in
  S02–S03, ghost not enclosing two services, whip-pan cut into S04, slow grammar in S01, job names
  settle; B: `扣款成功了嗎？` held at the window, larger busy message, whip-pan arrival, `怎麼分？`
  header, desk framing, wide-stage sizes, visible ×3 reset; C: trace beat with the tag aside,
  docked 上線 controls, counter lands on 成立, chip style, plain ink tick, takeaway tiles 64 px).
  Plan: after these, one more review (round 2) mainly to catch teaching errors (ch01's was found
  only in its round 3), fix P0/P1 only, deliver.
- ch01 final pass: group A done and accepted (shop cutaway with four large blocks, board held and
  kept in frame, outline pulses + earlier peek); re-rendering. Waiting on B and C.
- ch02 round 2 (new reviewer, teaching checked scene by scene, 30 extra frames): hook 7, readability
  7.5, motion 7.5, composition 7.5, style 8.5, delight 8, sync/pacing 7.5, accuracy 8. No P0, 5 P1,
  14 P2. Two P1s are grammar/labelling errors (S01: frozen menu's blue line solid; S03: 單體式架構 plate
  over the split services). Final pass sent to both builders (A: those two, bigger rush at 4–5.5 s,
  banner/結帳中, tick in frame; B: sync lane pay-off held, menu loop through the hold; C: struck
  scoreboard held, 代價 tag whole, till rings + strike on the return side, 通知 in the slider shot,
  next order served, dashed stretch to 通知, badge ④ seated). No third review: verify by check +
  stills + my own read, then re-render, compose, verify, copy to Drive (same folder as unit 1).
- After the fixes: re-render (background `deliver.py`) A, B, C → join → `deliver.py ch01 compose` + `verify` →
  `review_pack.py ch01` → round 2 reviewer (new agent). Cap: 3 rounds.

## Running / next
1. Wave 2 builders report → read every review sheet and the chosen stills → fixes via SendMessage
   to the same builder. Check the group seams (last still of X against first still of Y): the
   B→C seam in ch01 and the A→B seam in ch02 are hard cuts by contract.
2. Wave 3: ch02 C (video-implementer), from `ch02/hf/B/handoff.json` + `stage.py`.
3. Sound: `scripts/sound.py` + `test_sound.py` done (16 tests pass; E major, 106 BPM; states
   out/sparse/normal/drive/resolve from `bed-map.json`; effects trimmed under speech, so re-run
   when narration changes). Re-run when all `sfx-events-*.json` exist:
   `.venv-mv/bin/python videos/cloud-course/scripts/sound.py ch01` (and ch02), then read
   `work/sound-report.json` for unknown kinds and dense clusters (pop cascades 100 ms apart are
   not thinned yet: have the same agent thin them if the full event list shows many).
   `scripts/deliver.py` (render / join / compose / verify) written by the main session, not run.
4. tester: delivery renders per group (`--quality delivery --experimental-fast-capture=false`),
   frame-exact join, `compose.py --video … --voice work/narration.wav --music work/bed.wav
   --sfx work/sfx.wav --subs work/captions.srt --subs-mode soft`, `verify.py --expect-size
   1920x1080 --expect-fps 30`.
5. Review pack + fresh reviewer (general-purpose, stills only, at most 3 rounds); fixes to the
   same builders; re-render only changed groups.
6. Deliver both videos + transcripts (Drive mount, check the target does not exist first);
   COST.json; tidy (keep group renders until sign-off).

## To flag at the audit
- 佇列 heard as 劇烈/肚裂 by ASR in ch02 S05/S07 (not listened to; retake if it sounds wrong).
- Music and effects are code-made; ElevenLabs Music would need the user's OK.
- Unit 9 (Cloud VMS closing unit) was added to the user's eight.
- No plain baseline look was built; M04–M08 of the reference read by titles only so far.
- Nothing is committed.

## Timing rules for the timeline builder
- A scene's span = its narration take + `pad_after` from STORYBOARD.md; the first scene starts
  0.3 s into the film; scenes follow each other with no extra gap.
- Whole frames at 30 fps; never stretch audio.
