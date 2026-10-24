# V5 production log (resumable)

Rebuild everything from sources, in order (all from `scripts/`, Python = repo `.venv-mv/bin/python`):
1. `build_voice_batch.py` → `work/voice/batch-main.json` (paid TTS already done; takes in `work/voice/takes/`, ledger there).
2. `voice_qa.py` (decode + ASR per take) → `work/voice/wav/`, `work/voice/voice-qa.json`.
3. `timeline.py` → `work/timeline.json`, `work/narration.wav`, `work/captions.{json,srt}`; then `captions_ass.py`.
4. `build_film.py` → `hf/ch01…ch10` (re-subset fonts if any on-screen text changes: see BRIEF/engine notes).
5. `check_all.sh`, `review_all.sh` (QA sheets), `sound.py` → `work/bed.wav`, `work/sfx.wav`.
6. `render_all.sh [chNN…]` (delivery, fast capture off, segmented + `--resume`), `join_chapters.sh` → `renders/raw.mp4`.
7. compose (see REPRODUCE in delivery notes) → `renders/final.mp4`, then verify + review.

## 2026-10-23
- Voice: 4 auditions (Yu chosen), 52 main segments, all coverage 1.0, ASR clean (F3 checked piecewise).
  Spend: ledger estimates US$0.33 + 0.056 auditions; billed-character headers ≈ 1,000 chars total.
- Timeline 789.47 s (23,684 frames) = 10 chapters; 89 flip pages × 60 frames each.
- check: 0 errors in 8/10 chapters; ch05 (scrolled chat line above the thread, clipped) and ch07
  (Copilot label 4 px above its thread box while scrolled) are checker false positives, verified on stills.
- Review sheets (snapshot --review) for all chapters inspected; fixed: flip pages peeking, crops cutting
  titles (S03/S12/S34/S38), lingering labels/marks (S07/S12/S29/S33), chip overlaps (S14/S16/S31),
  hard cut chat→flip (flip scenes now transparent so the chat zooms away beneath the deck), bigger
  side-by-side slides and closing layouts.
- Render 1 → final 13:09; verify PASS (WARN loudness −16.1, holds). QA: ASR 45/45, flips 60-frame pages, captions present.
- Fable review round 1: hook 4, readability 5, motion 6, composition 5, style 7, distinctiveness 7, pacing 6,
  accuracy 8; P0 S37 caption over slide; P1 round cards blank/short, hook static, dangling 」 in captions,
  closing chapter under-scaled, S41 tiny strip, S22 note unreadable, S08 off-balance.
- Revision 2: all P0/P1 + most P2 fixed (caption floor, round cards 2.6 s from frame 0, hook motion, caption
  quote rules, ch10 rebuilt, S33 readable pages, coral only for problems, chat slow push, closing card).
  Timeline 796.47 s. ElevenLabs Music bed (3 acts, D major, ~103 BPM; acts 2–3 atempo 0.99). Full re-render.
- Render 2 → final 13:16.5 (796.5 s, 23,894 frames). verify PASS (WARN loudness −15.4 LUFS kept: limiting to −14 would
  squash 14% of voice blocks by up to 9 dB; WARN 34 picture holds 3–7 s). QA: flips 7/7, captions 51/51, ASR 45/45, snap 50/50.
- Fable round 2: hook 5, readability 7, motion 7, composition 7, style 8, distinctiveness 6, pacing 5, accuracy 8 (not a pass).
  Verified real: S33 label over title, S34 chip under card, S25 crop cuts header, holds in S01B/S13/S19/S25.
  False positives: S22 note (present from 「交給子代理」), S19 caption gap (still fell in a 0.23 s inter-cue gap).
- Round 3 fixes DONE in code (not yet rebuilt): drift push-in on held scenes (film_lib DRIFT_TYPES, 0.15 %/s, cap 3.5 %);
  S33 labels moved top-right; S34 coral chip fades before the side-by-side.
- Round 3 (2026-10-23 evening) implemented and snapshot-checked, all chapters re-rendering:
  S01B chips on exact words (釐清內容/邏輯清晰/AI味道); S13 beats (反而看不到: dim slots; 請求被放大: big 請支持 stamp;
  chip on 下一輪); S19 header 「再看文字」 + cards on beats (card1 at 這種句子, card2 after highlight 1); S25 cam less tight on
  V4-15 (keep header) + left cell on 作業受到影響, right cell on 就暫停; flip progress bar under the deck; S22 note at 說人話;
  R-card title after the bars clear (+0.48 s); captions: gaps < 0.5 s closed to 2 frames (no blink). S01B: three big
  step cards land on their words, then fold into the chip row. S25 camera shows the whole page (title + header).
  S34 first mark fades with its chip. S13 big stamp marked as intentional occlusion. check: 9/10 clean, ch05 = known
  scrolled-chat false positive.
  Rejected with reason: caption box (user rule: white text + navy outline, no box); BA＝樓宇自動化 (V11 source term);
  loudness to −14 (would limit 14 % of voice blocks by up to 9 dB; −15.4 is within spoken-word range).
- Transcript uploaded: Drive 1sl1zAz_1jxCez1puQKNvAD9oMC2gECOv「AI協作思考_V5動態版_逐字稿.txt」, 17,115 bytes = local.
- Delivery still pending: Drive folder 1piQnQUcjPEGbQV9wevfvhSdYwcs4kGDX (add V5 next to V4); transcript via connector,
  video (141 MB) needs a signed-in browser upload or the user uploads renders/final.mp4. Then HANDOVER, tidy.
- Render 3 → final 13:16.5, 207,743,186 bytes. verify PASS: 0 freezes > 3 s (was 34 raw / 16 final), WARN loudness −16.0 LUFS
  (TP −1.5; AAC trim −1.92 dB; kept as spoken-word level). QA: flips 7/7, captions 51/51, ASR 45/45, snap 50/50.
- Fable round 3 (final round, cap 3): hook 6, readability 7.5, motion 7.5, composition 7, style 7.5, distinctiveness 7,
  pacing 7, accuracy 8.5; no P0. One P1 (silent flip stretches: the remarks are cut from one ElevenLabs request per deck
  and the 2 s/page flip is the user's requirement) and P2 polish items, listed as residuals in the delivery note.
  TREATMENT amended for the flip progress rail. Chat typos (不識, 大鋼) are what the user actually typed; kept verbatim.
- Delivered: Drive transcript 1sl1zAz_1jxCez1puQKNvAD9oMC2gECOv; video copied via Drive for desktop (see HANDOVER).
- Drive video 1NNcHFtVv4kHV3viic5Nu25xs0z4nlTSV, 207,743,186 B = local. tidy applied (~776 MB intermediates freed).

## 2026-10-24 — revision 4 (user content request)
- User: (1) 說人話 appears unexplained → on-screen link github.com/Raymondhou0917/speak-human-tw + 「這邊細節不多說，請大家可以自行研究」;
  (2) Delta Visual Explainer appears unexplained → research how Copilot makes a template into a skill, add a short section.
- Research (Microsoft Support, read 2026-10-24): Copilot in PowerPoint custom skills = SKILL.md folder (name/description
  frontmatter + instructions); ＋ → 選擇技能 → 管理技能 → 新增技能 (upload .md/.zip or paste); stored in the user's OneDrive
  技能 folder, personal; @mention to call; Brand kit can share skills org-wide; needs a Copilot licence and org settings.
- User approved: S30 narration as written; S22 note on-screen only; replace V5 on Drive in place.
- S30 voiced alone (el.py tts --only S30, stitched; est. US$0.014), ASR CER 0.021. Timeline 826.0 s (24,780 frames);
  only ch08 changed length (58.67 → 88.20 s). Music act 3 extended by 16 repeated bars (extend_act.py, seam measured clean).
- el.py fix: --max-usd now caps the run (it compared against the project's ledger total). voice_qa.py takes section ids.
- check: ch06/ch08 clean after moving the S22 notes off the input bar and enlarging the S30 cards. Full re-render running.
- Render 4 → final 13:46.0 (826.0 s, 24,780 frames), 213,593,308 B. compose: new 4x-oversampled pre-limiter (1.5 dB under
  the TP ceiling) before AAC — the codec overshoot on page-flip SFX had forced a −2.9 dB whole-mix trim (−17.1 LUFS).
  verify all PASS: −14.3 LUFS, TP −1.8 dBTP, 0 freezes/black/flashes. QA: flips 7/7, captions 53/53, ASR 46/46, snap 50/50.
- Drive replaced in place (same IDs): video 1NNcHFtVv4kHV3viic5Nu25xs0z4nlTSV 213,593,308 B; transcript
  1sl1zAz_1jxCez1puQKNvAD9oMC2gECOv 18,205 B (contains the speak-human-tw link). The transcript was an online-only
  placeholder: this session can't download Drive files, so it was opened in TextEdit (background) to fetch it first.
- tidy now keeps renders/chapters/ until sign-off (user 2026-10-24: re-render only what changed).
