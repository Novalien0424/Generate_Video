# PROGRESS — cloud-course (resume here)

Last updated: 2026-11-15 02:40 (session 2). Read `## STATE NOW` first; `## UNITS 3–4` and `## TERMS REVISION` below are the history of how it got there. User instruction: restructure the course, produce units 1 and
2 with ElevenLabs speech, audit when all is done (no intermediate approvals).

## STATE NOW (2026-11-15 02:40): units 1–4 delivered, waiting for the user's audit
On Drive `AI_Stuff/AI_Course/Cloud_Course_Videos/` (all checksums matched the local finals):
- unit 1: `第1集_…_v3_含研發術語.mp4` (8:20.6; v1 and v2 kept), `_逐字稿_v3.txt`, `_字幕_v3.srt`
- unit 2: `第2集_…_v2_含研發術語.mp4` (6:36.4; v1 kept), `_逐字稿_v2.txt`, `_字幕_v2.srt`
- unit 3: `第3集_Docker與容器解決什麼問題.mp4` (5:28.9, sha256 3c34a8b7…), `第3集_逐字稿.txt`, `第3集_字幕.srt`
- unit 4: `第4集_多個服務如何共同運作.mp4` (5:42.5, sha256 e599c21a…), `第4集_逐字稿.txt`, `第4集_字幕.srt`
Unit 3 final: A 2779 f, B 3485 f, C 3604 f; freeze scan per group = title hold and end hold only;
join 9868 f; sound 276 events; verify all PASS (sync +0 ms, −14.2 LUFS, TP −2.2 dBTP, no flashes);
20 frames of the final read by the main session. Two independent review rounds each for units 3
and 4 (the cap); the last fixes after round 2 were verified by check, stills and my own read.
Voice estimate units 1–4: US$1.07 (COST.json); quota 11,366 of 40,219 characters.

For the audit:
- Nobody has listened to any unit (ASR and prosody measurement only). Listen list: unit 3 「它壞了。」
  (very quiet), 「現在可以講清楚了。」 and the closing 「把它包成 Docker。」 (fast); unit 4 "cache",
  "Valkey", "JSON", 檔名, the quiet serious line about secrets, 「環境變的」, 「還在。」, the fast last
  line; unit 2 佇列; unit 1 "PostgreSQL".
- Wording decisions made without asking: `secret` = 機密 (not 密鑰); tag sentence 「看標籤，就能核對…
  是不是同一包」; 「Vortex 的後端有用到容器」; on-screen language example Python (not Go) in unit 3;
  generic `www.example.com` lookup beside Route 53 in unit 4; kept simplifications in unit 4
  (「位址就換一個」, 「救不回來」); 映像倉庫 for registry (course glossary).
- Residual P2s not taken: unit 3 title hold 4.7 s, Docker Hub and ECR on the staging as built,
  smallest labels about 40–48 px in the one-shot ECS framing, term card names about 30 px when
  shown whole; unit 4 Compose sheet rows about 38 px in its wide shot, a few half-empty frames.
- Committed to main on 2026-11-15 at the user's instruction (23d53ed course, d79e9a8 harness
  review) and pushed to origin. `input/` is untracked on purpose (internal source documents).
  Kept until sign-off: all group renders and `parts/`, draft renders, superseded
  takes, review packs, earlier Drive versions. Stray scratch tree from a path typo under
  `/private/tmp/claude-501/-Users-novalien0024-…` can go when tidying.

For units 5–9 (after sign-off; not yet authorised): script from the COURSE.md term map, applying
the teaching rules in `skills/opus-video-pipeline/references/explainer.md` and the lessons listed
under "Lessons for ch03's review and for units 5–9" below. Order: main session writes SCRIPT /
FACTS / STORYBOARD → voice → `skills/elevenlabs-v4/scripts/voice_qa.py` on every take (fade
stray tail sounds, retake flat takes) → `timeline.py` → shared props for the unit if new
recurring objects are needed → one video-implementer per group, each sent its unit, group, frame
count and scratch folder plus `shared/BUILDER-BRIEF.md` → main-session read of the beat sheets →
one fix list each → `deliver.py <unit> render A B C` and `freezedetect=n=-50dB:d=2.5` on each
group render → join → sound (every `sfx-events-*.json` newer than the timeline) → compose →
verify → review pack → independent review (2 rounds at most) → Drive.

## UNITS 3–4 (user, 2026-11-14 evening: "yes this is good … Now I auth you to proceed and produce chapter 3 and 4")
Also from the user: "take side note that our backend all use GO language you can add this as minor
correction in previous chaptres"; "the elevenlabs voice API fee is not concern, remember that we
should feel emotional and carry audience's attention (but not exagerrated)".
- Go correction (ch01 only; languages are named nowhere else): S07T narration + one beat
  (`Go` chip lit + `Vortex 參考` mark), FACTS row 17, COURSE Focus. S07T re-recorded (old take
  `.take2`); `timeline.py ch01` → 15019 f (8:20.6), T2 = 3273 f. `sfx-events-T3.json` shifted by
  hand +87 f (T files are used as written; redo this for any later change of T2's length).
  The ch01 T2 builder is re-tuning S07T. Then: `deliver.py ch01 render T2` → join → sound →
  compose → verify → Drive as `第1集_…_v3_含研發術語.mp4` + `_v3` transcript and srt (v2 stays).
- Units 3 and 4 written by the main session: `ch03|ch04/SCRIPT.md` (9 scenes each, terms woven in,
  baseline emotion + 1–2 PEAK turns per scene), `FACTS.md`, `STORYBOARD.md` (114 / 125 beats, cues
  verified unique and in order), `work/bed-map.json`. De-AI rules applied while writing (no
  confirmation round). TREATMENT.md `### From unit 3` (no cutaways; tag comes and goes; props:
  crate, box, bin, drawer, safe, directory board).
- Voice: 18 takes, same voice and settings, tags per scene; estimate US$0.31. Timelines built:
  ch03 9697 f (5:23.2; A 2752, B 3407, C 3538), ch04 9886 f (5:29.5; A 3047, B 3411, C 3428).
  Voice QA (ASR + prosody measurement) running; if a take is re-recorded, re-run `timeline.py`.
- Voice QA round 3 (19 takes): all English terms recognised (JSON heard as "Jason", Valkey as
  "Valky" without the hint), no tag read aloud, no cut-offs; prosody by measurement: no take flat
  by the threshold, none overdone (largest peak +5.7 st). Least varied: ch03 S08 (3.4 st), S09,
  S04, S05. Those four were re-recorded at stability 0.4 with extra directed turns (same words;
  old takes are `.take1`; `batch-lively.json` / `plan-lively.json` hold the settings); second
  measurement running. If accepted: `timeline.py ch03` again before any build.
  ch01-S07T had a stray sound in its last 190 ms (−11 dB): faded out from 56.05 s (original kept
  as `ch01-S07T.with-tail-noise.mp3`), `timeline.py ch01` re-run (same frames).
  Listen list for the user: 佇列 n/a here; ch04-S05 "JSON", ch04 "Valkey" twice, the serious line
  in ch04-S04, 「還在。」 in ch04-S08, 「下一集，Kubernetes。」 (fast).
- ch01 v3 FINAL with the Go correction (18:30): T2 re-rendered (3273 f); join 15019 f, decode clean;
  sound 489 events; compose; verify all PASS (500.63 s = 8:20.6, sync +0 ms, −14.3 LUFS,
  TP −2.4 dBTP); WARN 4 still spans over 3 s (title hold, two in existing scenes, T3's final
  card), same as v2. Narration track checked at the faded tail (peak 0.003). Go beat read from
  the final file. Drive: `第1集_一個雲端產品實際由什麼組成_v3_含研發術語.mp4` (sha256 44126f2c…
  matches local), `第1集_逐字稿_v3.txt`, `第1集_字幕_v3.srt`; v1 and v2 untouched.
- COST.json: units 1–4 voice estimate US$0.96 in total (ch01 0.34, ch02 0.23, ch03 0.23, ch04 0.16).
- Voice round 4 (the four lively retakes vs the takes they replaced, by measurement): S05 clearly
  more varied (pitch range 6.35 vs 4.30 st, level 5.3 vs 3.0 dB): kept. S08 and S09 mixed but
  not worse and with stronger turns: kept. S04 not more varied: earlier take restored (the
  lively one kept as `ch03-S04.lively-not-used.*`). No retake is overdone by the thresholds.
  `timeline.py ch03` final: 9672 f (5:22.4); A 2752, B 3437, C 3483. ch04 unchanged: 9886 f.
  For a human listen: ch03-S05 「它壞了。」 (very quiet, 15.0–19.4 s), ch03-S08 「現在可以講清楚了。」
  (fast), ch03-S04 closing quote (fast).
- Projects scaffolded: `ch03/hf/A|B|C`, `ch04/hf/A|B|C` (empty templates).
- Kit extension accepted (still of the unit 4 card read): `S.termCard({layout: "course2", filled:
  "unit3" | "unit4"})` in four bands (前端 入口 / 後端 映像倉庫 設定 / 資料庫 儲存 登入 / 訊息),
  framing helper `K.frameAt / frame / frameCut`, tiles `ecr` `route53` `documentdb` `valkey`
  `parameter-store` `secrets-manager` `ec2`, `S.termTag().in().out()`, `S.speech` (tail on any
  side), opt-in fixes. Builders must call `terms.use(G, layout="course2")`. Proved unchanged for
  units 1–2 (41 frames, max pixel difference 0). Sheet: `shared/kit2/`. Rule: no new non-ASCII
  characters in `shared/lib/*.js`.
- Shared props for units 3–4: `shared/lib/bobo-props.js` (new, pure ASCII) + `shared/py/props.py`,
  sheet `shared/kit3/` (16 pages + demo), README `## Props for units 3–4`. At 19:28 it was in its
  final strict check (not stuck: files written 19:26, check process alive). Report arrived 19:50:
  24 components, strict check exit 0; six stills read by the main session (crate, box states,
  drawer, safe, DNS board, VM vs shared core) and accepted. Not in the kit (scene builders draw
  them): tea analogies, zone plates, the 38,000 counter and 慢→快 tab, the cache board, the JSON
  document card, phone failure screens, the 開機中 clock, the column divider, raining slips.
- 19:35: six video-implementers started in parallel, one per group: ch03 A (2752 f), B (3437 f),
  C (3483 f); ch04 A (3047 f), B (3411 f), C (3428 f). Common brief: `shared/BUILDER-BRIEF.md` (then named `BUILDER-BRIEF-units-3-on.md`)
  (copy of the scratchpad file they were given). Each writes only its `hf/<G>` and
  `work/sfx-events-<G>.json`. Stuck check: newest file times in the group folder + `ps` for
  hfgroup / hyperframes; a home-path typo makes a write hang (Watch-outs).
- All six builders stopped on the account's weekly usage limit (HTTP 429, model opus) while still
  reading kits and timings; nothing was built. 2026-11-14 19:50: the user said usage was reset; all six
  resumed with SendMessage (same agents, context kept). If any stops again on a limit, resume it
  the same way after the reset; do not start a replacement agent.
- 20:55: longer holds after six scenes that end on a newly named term (so the name is readable
  before the picture changes): ch03 S03 0.6→1.5, S04 0.5→1.2, S06 0.6→1.5; ch04 S02 0.6→1.5,
  S06 0.6→1.5, S07 0.5→1.5. Timelines rebuilt: ch03 9747 f (5:24.9; A 2779, B 3485, C 3483),
  ch04 9970 f (5:32.3; A 3074, B 3438, C 3458). All six builders told (scene-local cues
  unchanged; rebuild and re-export sfx events). Stale-sfx check before `sound.py`: every
  `sfx-events-*.json` must be newer than `work/timeline.json`.
- ch04 B: first report read (three beat sheets): accepted in structure; fix round sent (sparse
  framings S04 b01–b03, b05 and S05 b04–b09; half-cut tile and plate under the tag at S05 b16;
  `記憶體` tag under 40 px; new length 3438).
- ch03 A: first report read (three beat sheets + six stills at full size): 2779 f, strict check
  0 errors (3 seam `line_unread` warnings accepted), freeze scan clean except the declared title
  hold, 83 sfx events. Accepted; one fix sent (the quote speech mark in S01 b07 at least 64 px).
  After its reply: `deliver.py ch03 render A`.
- ch04 A: first report read (three beat sheets): 3074 f, strict check 0 errors (4 seam
  `line_unread` warnings accepted), freeze scan clean except the declared title hold, 86 sfx
  events. Accepted in structure; fix round sent (directory answer readable at S02 b10–b12;
  `DB＝…` cards at least 40 px at S03 b10–b11; 小單 and a filled frame at the group's end).
- Builders reported a scratchpad name collision (`scratchpad/snap.sh` shared by several builders):
  harmless (read-only snapshots), each now uses its own sub-folder. For later units tell every
  builder to use `scratchpad/<unit><group>/` from the start.
- ch03 A: fix accepted (quote speech mark now about 67 px, still read). FINAL build; delivery
  render started in the background (`deliver.py ch03 render A`).
- ch04 C: first report read (four beat sheets): 3458 f, strict check 0 errors (2 seam warnings
  accepted), freeze scan clean except the declared end hold, 123 sfx events. Accepted in
  structure; fix round sent (S07 sheet text and `Docker Compose` chip too small; DNS answer row
  too small at S08 b10).
- 21:31 state. Delivery renders done: `ch03/renders/groups/A.mp4` (2779 f), `ch04/renders/groups/B.mp4`
  (3438 f; fix round accepted from six stills). Draft renders running at the same time for
  ch03 B, ch03 C (first builds) and ch04 A, ch04 C (fix rounds): four at once, so each is slow
  (ch03 B's had run 27 min, still writing): slowness is contention, not a hang.
- ch04 A and ch04 C fix rounds accepted (stills read by the main session). All three ch04
  groups FINAL. Background chain started 21:50: `deliver.py ch04 render C` (A was already
  rendering) → `render A B C` (skips finished) → stale-sfx listing → `join` → `sound.py ch04` →
  `compose` → `verify` → freeze scan. Then: spot-check sheet, independent review round
  (`review_pack.py ch04`), fixes, Drive.
- ch03: A final and rendered; B and C first reports still pending (their draft renders were slow
  under contention). The ch04 C builder ran `pkill -f "C-draft.mp4 -vf freezedetect"`, which may
  have killed a ch03 C freeze pass (rerun if ch03 C reports one dying).
- ch04 assembled 22:25: `groups/C.mp4` 3458 f; join 9970 f (stream copy, decode clean); all three
  sfx files newer than the timeline; sound 310 events, no window over 8 in 2 s; compose; verify
  all PASS (332.33 s = 5:32.3, sync +0 ms, −14.2 LUFS, TP −2.4 dBTP, no flashes); the only still
  stretch is the declared title hold (20.4–24.2 s). `ch04/renders/ch04-final.mp4`. Contact sheets
  read by the main session. `review_pack.py` got STRIPS for ch03 and ch04; pack at
  `ch04/renders/qa/pack/` (+ SCRIPT.md, COURSE.md). Independent reviewer (general-purpose, pack +
  up to 40 extra frames) running: round 1 of at most 2 for this unit. Not yet on Drive.
- ch03 C: first report read (three beat sheets): 3483 f, strict check 0/0/0, freeze scan clean
  except the declared end hold, 95 sfx events (on the current timeline). Accepted in structure;
  fix round sent (opening frame cuts the laptop and a machine; `pull` plate, `公開的倉庫` label and
  `私有的倉庫` tag under 40 px; a cut `Vortex 參考` plate at S08 b11). After its reply:
  `deliver.py ch03 render C`. ch03 B: first report still pending.
- ch03 B: first report read (four beat sheets): 3485 f, strict check 0 errors / 0 warnings,
  freeze scan clean, 87 sfx events. Accepted in structure; fix round sent (S06 layer plates
  `作業系統` / `作業系統核心（共用）` far under 40 px; S05 `3 秒` counter under 40 px; S05 wide stage
  and S04 b02–b05 and S06 b01 too small / empty). Its builder had run a broad `pkill -f` on the
  shared check command line (may have killed other groups' checks at about 20:55; all groups
  have since re-run and reported): builders told to stop only their own PIDs.
- State 22:15: ch04 assembled, with the independent reviewer. ch03 A rendered; ch03 B and C in
  fix rounds. After both reply: `deliver.py ch03 render B C` → stale-sfx listing → `join` →
  `sound.py ch03` → `compose` → `verify` → freeze scan → `review_pack.py ch03` (+ SCRIPT.md,
  COURSE.md into the pack) → independent reviewer.
- ch03 C fix round accepted (four snapshots read); delivery render started (`deliver.py ch03 render C`).
- ch04 independent review, round 1 (general-purpose, pack + 40 frames; could not listen):
  hook 8, readability 7, motion 7, composition 6, style 8, delight 7, sync/pacing 7, accuracy 7.
  No P0; 4 P1; 15 P2. Taken:
  P1 `secret` was called 密鑰 (reads as a cryptographic key in Taiwan; 金鑰 is one of the three
  examples): now 機密 in S04, S07, S09 (narration, sign, takeaway row), with a plain gloss
  「用來證明我有權限」 and one new beat (three doors). P1 the deleted container restarted by
  itself in S08: 小單 now presses `啟動` (picture only). P1 Route 53 landed on the tea shop's
  internal directory: now on a separate web-lookup example with its own answer `203.0.113.10`.
  P1 小單 on the corner logo on two ink cards. P2 cache was named before the idea: S06 rewritten
  (helper stop → problem → copy → price notes → only then 快取 / Cache; 記憶體 dropped). P2 framing,
  short speech mark, long static DNS board, missing red strike, 小單's expression in serious
  beats, yellow card fields, DocumentDB without a Vortex mark, competing reads at Docker Compose.
  Not taken: re-voicing S02 / S05 for 通常 / 可能 (noted in FACTS as kept simplifications); moving
  the order slip to the database's volume (each service keeps its own data, as unit 2 taught);
  綠茶 $60 (matches the app since unit 1); the tag staying up through naming scenes.
- ch04 re-voiced: S04, S06, S07, S09 (old takes `.take1`; estimate +US$0.07). `timeline.py ch04`:
  10275 f (5:42.5); A 3074 (unchanged), B 3647, C 3554. All three ch04 builders resumed with
  fix lists (A: S02 picture fixes only). Voice QA (tester) running on the four takes.
  After the three replies: `deliver.py ch04 render A B C` → stale-sfx listing → join → sound →
  compose → verify → freeze scan → spot check → one confirmation review limited to the changed
  scenes (round 2 of 2) → Drive.
- Lessons for ch03's review and for units 5–9: explain before naming (the name is the last thing
  in its passage); a demonstration never shows something happening by itself that the taught
  tool does not do; AWS tiles for the real product dock on a real-product example, never on the
  tea shop's own picture; 小單 stays clear of the corner logo on ink cards; serious scenes keep
  小單 serious; avoid 中國用語 for terms (密鑰 → 機密).
- ch03 B fix round accepted (six stills read: layer plates 48–52 px, `3 秒` 72 px, tighter stage);
  delivery render started (`deliver.py ch03 render B`). ch03 C: delivery render had two still
  stretches (24.2–26.9 s, 55.9–58.5 s group time); sent back; re-render C after its reply.
- Voice QA round 5 on the four ch04 retakes: 機密 heard every time, no tag read aloud, no
  cut-offs, nothing flat or overdone. Stray sounds at the ends of S06 (−36 dB burst) and S07
  (−60 dB hiss): both faded out (originals kept as `*.with-tail-noise.mp3`), `timeline.py ch04`
  re-run (same frames; note its mtime is now newer than sfx files exported before 23:05, so
  compare sfx files by the builders' reports, not by mtime alone). For a human listen: "cache"
  (ASR writes "cash"), "Valkey", 檔名 in S04, the quiet serious line in S04.
- 23:10 state.
  ch03: A, B delivery renders final (`groups/A.mp4` 2779 f, `groups/B.mp4` 3485 f, B freeze scan
  clean). C: still-stretch fix accepted (camera drifts; a leftover dotted line also removed).
  Background chain started: `deliver.py ch03 render A B C` (re-renders C only) → sfx file
  listing → join → `sound.py ch03` → compose → verify → freeze scan → `review_pack.py ch03`
  (+ SCRIPT.md, COURSE.md). Then: read the contact sheets → independent reviewer (same brief
  as ch04's, with unit 3's term list) → fixes → Drive.
  ch04 after the review: A fixes accepted, `groups/A.mp4` 3074 f rendered, but its freeze scan
  found 62.2–65.8 s still (sent back; re-render A after the reply). C fixes accepted,
  `groups/C.mp4` 3554 f rendered, freeze scan clean except the end hold. B: re-timing S04 and
  S06, not yet reported. After A and B: `deliver.py ch04 render A B C` → join → sound → compose
  → verify → freeze scan → spot check → confirmation review of the changed scenes → Drive.
- ch03 assembled 23:35: `groups/C.mp4` 3483 f; join 9747 f (stream copy, decode clean); sfx files
  all newer than the timeline; sound 266 events; compose; verify all PASS (324.90 s = 5:24.9,
  sync +0 ms, −14.2 LUFS, TP −2.4 dBTP, no flashes). Still stretches: 23.2–27.9 s (declared
  title hold) and 73.7–78.3 s (S03, the tea-kit pouch passage: sent to the ch03 A builder; after
  its reply `deliver.py ch03 render A` → join → sound → compose → verify). Review pack at
  `ch03/renders/qa/pack/`; independent reviewer running on this assembly (round 1 of 2).
  Lesson: builders' draft renders hide stillness; the freeze scan must be run on the delivery
  render of every group (`freezedetect=n=-50dB:d=2.5`).
- ch04: A's still-stretch fix accepted, `deliver.py ch04 render A` running; C final; B pending.
- ch04 A final after its still-stretch fix: `groups/A.mp4` 3074 f, freeze scan = title hold only.
- ch03 independent review, round 1 (pack + 40 frames; could not listen): hook 8, readability 7,
  motion 8, composition 6, style 8, delight 8, sync/pacing 8, accuracy 7. No P0; 6 P1; 14 P2.
  Taken: P1 tag wording too strong → S07 re-voiced 「看標籤，就能核對…是不是同一包」; P1 Vortex
  sentence beyond Focus → S08 re-voiced 「Vortex 的後端有用到容器」 and beat 11 replaced (boxes
  under ECS / EKS, plate held; the four tea-shop services folding removed); P1 ECS / EKS
  behaviour rushed and tiny → restaged at medium with the ECR warehouse in frame; P1 the
  company's crate left in the public warehouse → moved to the private one; P1 tag over the board
  at `同一包`; P1 term card shown 1 s → S08 pad 0.8 → 2.2. P2: tea-kit still stretch (already in
  progress); language example Go → Python on screen (a compiled Go service needs no Go
  toolchain on the server); tag in at S02 b03; `Dependency` size; `Docker` chip stacked on the
  Image sign + label `最有名的工具`; `×2` while a container is dead; 小單's face on two calm
  lines; empty canvases in S08 and the teaser; edge-cut props; AWS tile sizes. Not taken: VM
  named before its idea (framed as 「你可能聽過」, accepted by the reviewer); 映像倉庫 kept (course
  glossary; `Registry` is on the sign); trimming the title hold.
- ch03 re-voiced: S07, S08 (old takes `.take1` / `.take2`; tails clean). `timeline.py ch03`:
  9868 f (5:28.9); A 2779 and B 3485 unchanged, C 3604. All three ch03 builders resumed with
  fix lists. After the replies: `deliver.py ch03 render A B C` → freeze scan per group → join →
  sound → compose → verify → spot check → confirmation review of the changed scenes → Drive.
- ch04 revised assembly: B accepted (six stills read: `機密` / `Secret`, three doors, 小單 alarmed in
  the fan-out, DocumentDB with its mark, S06 idea first then `快取` / `Cache`, Valkey held);
  `groups/B.mp4` 3647 f; join 10275 f; sound 320 events; compose; verify all PASS (342.50 s =
  5:42.5, sync +0 ms, −14.3 LUFS, TP −2.4 dBTP, no flashes); the only still stretch is the title
  hold. 20-frame spot check of every changed scene read by the main session. Review pack rebuilt.
  Confirmation reviewer (round 2 of 2) running: verifies the listed fixes and looks for anything
  new. If it finds no P0 / P1: copy to Drive as `第4集_多個服務如何共同運作.mp4`,
  `第4集_逐字稿.txt`, `第4集_字幕.srt` (check the names do not exist), update COST.json.
- ch03 B final after the review fixes: `groups/B.mp4` 3485 f, freeze scan clean. ch03 A and C
  fix rounds still running.
- ch04 confirmation review (round 2 of 2, the cap): hook 8, readability 8, motion 7,
  composition 7, style 8, delight 7, sync/pacing 8, accuracy 8. No P0. Fixes 1 (機密), 2 (cache
  idea-first), 3 (`啟動` press), 5 (ink cards) verified; 3 P1 left: `Vortex 參考` mark sitting on
  the tea-shop JSON document; the Route 53 lookup still tied to the tea shop's directory by a
  dotted link and naming a specific Vortex hostname; 小單 on the corner logo in the S09 teaser.
  Final fix lists sent to the three ch04 builders (A: generic `www.example.com` lookup, link
  retracts, Route 53 + plate as their own pair under `DNS 服務`, 小單 in the push; B: mark under
  the tile, `？` on the unnamed plate, yellow bands not fields, real doors; C: teaser position,
  new box's plate lands as `.58`, clearer press). STORYBOARD.md and FACTS row 5 updated to
  match. No third review: after the replies verify by check + stills + my own read of the final,
  then `deliver.py ch04 render A B C` → freeze scan → join → sound → compose → verify → Drive
  with a residual list (P2s not taken: Compose sheet rows about 38 px in the wide shot, a few
  half-empty frames, the laptop outline through the `示意` badge at one frame; listen list adds
  「環境變的」 in S03, which ASR wrote as 「環境電的」).
- 00:20 (2026-11-15). ch04 final fixes all accepted from stills: A (generic `www.example.com`
  lookup, link retracts, `Route 53` + plate under `DNS 服務`, 小單 in the push), B (mark under
  the DocumentDB tile, `？` plate, yellow bands, real doors), C (teaser clear of the logo, new
  box's plate lands as `.58` with a struck ghost `.12`, hard `啟動` press). Background chain:
  `deliver.py ch04 render C` → wait for the A and B renders → `render A B C` → freeze scan per
  group → join → sound → compose → verify. Then: my read of the changed frames in the final →
  Drive (`第4集_多個服務如何共同運作.mp4`, `第4集_逐字稿.txt`, `第4集_字幕.srt`) → COST.json.
  ch03: A fixes accepted (tea-kit items lift out on their words, Python example, tag at b03,
  `Dependency` 45.8 px), delivery render + scan running; B final; C still re-timing S07 / S08.
  Stray scratch tree from a path typo: `/private/tmp/claude-501/-Users-novalien0024-…` (harmless;
  remove when tidying).
- ch04 DELIVERED (2026-11-15 00:50): final assembly after the last fixes: A 3074 f, B 3647 f,
  C 3554 f; freeze scan per group = title hold and end hold only; join 10275 f; sound 319 events;
  compose; verify all PASS (342.50 s = 5:42.5, sync +0 ms, −14.3 LUFS, TP −2.3 dBTP, no flashes).
  12 frames of the last fixes read from the final file by the main session. Drive
  (`AI_Stuff/AI_Course/Cloud_Course_Videos/`): `第4集_多個服務如何共同運作.mp4` (95.7 MB, sha256
  e599c21a… matches local), `第4集_逐字稿.txt`, `第4集_字幕.srt`. Two independent review rounds
  (the cap); the last fixes after round 2 were verified by check, stills and my own read only.
  Residual list for the audit: Compose sheet rows about 38 px in its wide shot; a few half-empty
  frames; the laptop outline through the `示意` badge at one frame; kept simplifications
  「位址就換一個」 and 「救不回來」; nobody has listened (listen list: "cache", "Valkey", 檔名 in S04,
  the quiet serious line in S04, 「環境變的」 in S03, "JSON" in S05, 「還在。」 in S08, the fast last
  line 「下一集，Kubernetes。」).
- ch03: C's re-tuned build accepted from eight stills (one cut machine at the left edge in S08
  b11 to fold into the last fix list). Background chain: `deliver.py ch03 render A B C` →
  freeze scan per group → join → sound → compose → verify → review pack (stale stills removed).
  Then: confirmation review (round 2 of 2) → last fixes → Drive.
- COST.json updated from the ledgers.
- ch03 revised assembly (01:05): `groups/C.mp4` 3604 f; freeze scan per group = title hold and
  end hold only; join 9868 f; sound 277 events; compose; verify all PASS (328.93 s = 5:28.9,
  sync +0 ms, −14.2 LUFS, TP −2.2 dBTP, no flashes). Review pack rebuilt (24 current stills).
  Confirmation reviewer (round 2 of 2) running. Then: last fixes (include the machine cut at
  the left edge in S08 b11) → render changed groups → join → sound → compose → verify → my read
  → Drive (`第3集_Docker與容器解決什麼問題.mp4`, `第3集_逐字稿.txt`, `第3集_字幕.srt`).
- ch03 confirmation review (round 2 of 2, the cap): hook 8, readability 7, motion 8, composition 7,
  style 9, delight 8, sync/pacing 7, accuracy 8. No P0. Eight of nine listed fixes verified
  (tag sentence within FACTS row 13; Vortex sentence within Focus; crate carried to the private
  warehouse; tag corner; card hold; tea-kit lifts; Python everywhere; the small ones). Partly:
  the ECS / EKS run. 3 P1, all pictures that leave too fast: `份數：3` on screen 0.1 s; `同一包`
  held 0.8 s; fail → replace under 0.3 s with `3 / 3` unchanged. Final fix lists sent
  (C: those three + ECS mark and arrow at the pull, `Registry` size, cut machine / laptop, term
  card framed whole at about 92 % with the blanked header as a faint outline, `=` joining the
  labels; A: the shelf returning under `正式環境` at S03's start; B: divider stub behind the tag
  in S06). No third review: verify by check + stills + my own read of the final, then
  `deliver.py ch03 render A B C` → freeze scan per group → join → sound → compose → verify →
  Drive (`第3集_Docker與容器解決什麼問題.mp4`, `第3集_逐字稿.txt`, `第3集_字幕.srt`) → COST.json.
  Not taken: Docker Hub on a new second warehouse (end state is right), trimming the title hold.
- ch03 final fixes accepted from stills: A (the shelf returns alone, no `正式環境` sign; rendered),
  B (divider lifts before the shops / food-court pushes; rendered), C (one static framing for
  the order card → pull → start → fail in place with `2 / 3` → replace with `3 / 3`; `同一包`
  held 1.6 s with `=` joining the labels; `Registry` 41 px; cut props fixed; term card whole at
  0.76 with the blank header as a faint outline; a 5.5 s near-still in S08 found by its own scan
  and fixed). Background chain: `deliver.py ch03 render A B C` → freeze scan per group → join →
  sound → compose → verify → 20-frame sheet `scratchpad/c3final.png`. Then: my read of the sheet
  → Drive (`第3集_Docker與容器解決什麼問題.mp4`, `第3集_逐字稿.txt`, `第3集_字幕.srt`) → COST.json
  → final STATE block.
- Next: read each report's sheets and stills → fixes via SendMessage → `deliver.py <unit> render`
  → `join` → `sound.py` → `compose` → `verify` → freeze scan (`freezedetect=n=-50dB:d=2.5`) →
  one independent review round per unit (general-purpose reviewer, pack via `review_pack.py`) →
  fixes → Drive (`第3集_Docker與容器解決什麼問題.mp4`, `第4集_多個服務如何共同運作.mp4` + transcript and
  srt) → COST.json.

## TERMS REVISION (user, 2026-11-14, session 2) — in progress
Request and rules: BRIEF.md `## Revision request`, COURSE.md `## Focus` (+ term map for all nine
units), TREATMENT.md `## 研發術語`. Focus is general cloud architecture; Vortex is a one-line AWS
reference; existing scenes are not changed. Sources in `input/vortex-architecture/`.
- Done: six new scenes written into SCRIPT / STORYBOARD / FACTS (ch01 S03T, S07T, S07U, S09T;
  ch02 S04T, S07T; every cue checked as a unique in-order quote). Groups: ch01 `A · T1 · B · T2 ·
  C(S08–S09) · T3 · C(S10)`; ch02 `A · B(S04) · T1 · B(S05–S06) · C(S07) · T2 · C(S08–S09)`.
- Done: de-AI pass (speak-human-tw, applied without the confirmation round as in session 1):
  S09T lost its 第一/第二/第三 (S09 and S10 already count), S04T lost a 不會…而是, both chapters'
  first Vortex mention reads 我們真正的產品 Vortex so it is not heard as the tea shop.
- Done: voice, same batch settings; 6 takes in `ch0N/work/voice/takes/` (coverage 1.0, estimate
  about US$0.12, billed-character headers 334). ASR check by tester: see below when it reports.
- User, mid-session: "Longer run is fine, but do esure that thoe technical jargons are natually
  explained as you see fit." Five scenes rewritten so no name is deferred or left bare (S07T: what
  EKS/ECS and Lambda do; S07U: why 物件; S09T: request/response, WAF; ch02 S04T: REST and JSON
  shown; ch02 S07T: pub-sub, 串流) and re-recorded (superseded takes kept as `*.take1.*`; voice
  estimate for the revision about US$0.23 in all). First ASR round: all English terms recognised;
  only homophones flagged (程式/城市, 微服務/為服務, 佇列 again). Second ASR round on the five
  retakes: every English term recognised, no tag read aloud, no cut-off; no retake. For a human
  listen at the audit: ch02-S04T 50.4–51.2 s (ASR wrote 都有 twice on the full take, once on the
  tail alone), ch01-S07T last 50 ms (a −50 dB blip), 佇列 in ch02-S07T (11.4, 15.6, 42.5 s),
  PostgreSQL in ch01-S07U (11.4 s).
- Done: pipeline support accepted (timeline.py segments + 3-frame rounding of insert scenes,
  deliver.py join by segments with stream copy, sound.py re-timing via `sfx-basis.json`,
  `hfgroup.py plate`, `CLOUD_COURSE_ROOT` override; 13 + 27 tests pass). Real timelines rebuilt:
  ch01 14932 f (8:17.7), ch02 11848 f (6:34.9); only T groups need rendering. Projects scaffolded
  with plates: ch01 hf/T1, T2, T3; ch02 hf/T1, T2. Plates read by the main session: four cut
  points are still or settled; ch01 T3's landed on the ink takeaway card (C.mp4 is still to frame
  2468, pulls back from 2469, full ink by 2487), so the pipeline agent is adding an early-cut key
  to put T3 after C frame 2468 (then re-run `timeline.py ch01` and `plate ch01 T3`).
- Done: `brand/aws/` official AWS Architecture Icons (release 2026-07-31; SOURCES.md, contact sheet
  read by the main session). Bed maps extended (sparse during each aside).
- Done: early cut for ch01 T3. `- lead_in: 1.1` on S10 moves the S09|S10 boundary 33 frames
  earlier inside group C (S09 906 f, S09T starts 12007, S10 starts 13645 with 1287 f; total still
  14932). T3's plates are C.mp4 frames 2468 / 2469. All 183 cues keep `frame_group`; C's narration
  slice identical; 14 + 28 tests pass. If group C is ever rebuilt, its pull-back must play in
  S10's first 33 frames. S09's take tail (−47 dBFS) runs 0.2 s under S09T's first word (summed).
- Done: shared 研發術語 kit accepted (`shared/lib/bobo-terms.js`, `shared/py/terms.py`, kit pages
  and stills under `shared/kit/`, README `## 研發術語 kit`). Card = three bands (前端 入口 / 後端
  資料庫 / 儲存 登入 訊息), names only in card tiles. Stills read by the main session. Known: the
  kit sheet's strict check exits 1 on an older library page (`kit-status`, the 慢 tab mid-flip),
  not on the new kit; left as is. Storyboard details fixed after its report (S07U continues
  S07T's cutaway; card slot counts; S07U last beat).
- Running (started in parallel): three video-implementers. (1) ch01 T1 + T3; (2) ch01 T2;
  (3) ch02 T1 + T2. Each writes only its `hf/T?` and `work/sfx-events-T?.json`. If one is quiet
  for over 45 minutes, see Watch-outs (home path typo hang).
- ch01 T1 + T3: built, one fix round (opening actor, tighter framing b03–b07, 48 px pay-off line,
  caption, T3 b05–b06 framing), accepted by the main session from the beat sheets and stills;
  strict check 0/0/0; first and last frames pixel-identical to the plates; sfx events 29 + 46.
  Delivery render started in the background (`deliver.py ch01 render T1 T3`); if it was cut off,
  re-run the same command (it skips finished groups).
- ch01 T1, T3 delivery renders done: `ch01/renders/groups/T1.mp4` (1035 f), `T3.mp4` (1638 f).
- ch02 T1 + T2: built (strict check 0 errors; plates pixel-identical), beat sheets read by the
  main session; fix round sent (T2: b07 framing, sparse SES / first Kinesis frames; T1: Vortex
  plate off the corner mark). S07T `pad_after` raised 1.0 → 2.5 so the final card is held about
  1.8 s: `timeline.py ch02` rebuilt, total 11893 f (6:36.4), T2 = 1758 f, C segment 2 starts 9208.
- ch01 T2: built (strict check 0 errors, 3186 f, plates pixel-identical, 73 sfx events), beat
  sheets and stills read by the main session; fix round sent (leftover 運算 sign in S07U, half-cut
  plates in settled frames, content under the 研發術語 tag, livelier opening, AWS and S3 tiles on
  their spoken names).
- Seam check on the delivery renders of ch01 T1 and T3: first frame vs `before.png` 42.8 / 39.2 dB,
  last frame vs `after.png` 42.7 / 39.9 dB (encode loss only); the wipe starts on render frame 1.
  Kit note for later units: `S.cutaway.open(9)` shows the plate on render frame 0 only (the
  renderer's first captures are composition frames 1 and 2); the ch01 T2 builder used `open(10)`.
- ch02 fix round accepted (stills read). Delivery renders `ch02/renders/groups/T1.mp4` (1578 f),
  `T2.mp4` (1758 f). `deliver.py ch02 join` (parts B-1, B-2, C-1, C-2 cut; stream copy; 11893 f,
  decode clean) → `sound.py ch02` (557 events; B and C re-timed from the basis; T1, T2 as
  written) → `compose` → `verify`: all PASS (sync +0 ms, −14.2 LUFS, TP −2.3 dBTP, no flashes).
  WARN: one still span 108.57–112.43 s (T1 local 8.6–12.5 s, between the API window and REST).
  Sent back to the ch02 builder (also to scan both groups for other stills over 2.5 s). The four
  seams read by the main session from a 16-frame strip: story frame → wipe → aside → wipe → the
  same story picture continuing. After its report: re-render only the changed group(s), then
  join → sound → compose → verify again.
- ch01 T2 fix round accepted (beat sheets read: clean settled frames, 後端 props folded before
  S07U, names on spoken words, livelier opening). Background chain started: `deliver.py ch01
  render T2` → `join` → `sound.py ch01` → `compose` → `verify`. If it was cut off, re-run the
  remaining steps in that order (render skips finished groups).
- COST.json updated: voice estimate US$0.54 in total for units 1–2 (US$0.24 of it this revision);
  quota 9925 characters used.
- ch01 chain finished: `groups/T2.mp4` 3186 f; join (parts C-1 2469 f, C-2 1287 f; stream copy;
  14932 f; decode clean); sound; compose; verify all PASS (497.73 s, sync +0 ms, −14.3 LUFS,
  TP −2.4 dBTP, no flashes). Six seams read by the main session from a 24-frame strip: each
  aside opens from the story frame and returns to the same picture.
  Still stretches (`freezedetect=n=-50dB:d=2.5`): existing scenes 15.7 (title hold), 132.6,
  162.2, 195.4 (unchanged from the delivered version, shifted by the inserts); new: T2 local
  3.8–6.5, 28.0–31.4, 31.8–34.3, 39.6–42.4, 44.5–47.3, 73.8–77.8 s (sent to the ch01 T2 builder
  for idle motion); T3's final card hold 3.4 s (intended). After its report: `deliver.py ch01
  render T2` → join → sound → compose → verify.
- ch02 FINAL with terms (15:20): builder's still-stretch fix accepted; T1, T2 re-rendered; join →
  sound (559 events) → compose → verify: all PASS including frozen picture (0 over 3 s), sync
  +0 ms, −14.2 LUFS, TP −2.4 dBTP. `ch02/renders/ch02-final.mp4` 11893 f, 396.43 s, 118.9 MB.
  24-frame spot check of both asides read by the main session. Drive
  (`AI_Stuff/AI_Course/Cloud_Course_Videos/`, new names, earlier files untouched):
  `第2集_為什麼要拆成微服務_v2_含研發術語.mp4` (sha256 1cb3d05c… matches local),
  `第2集_逐字稿_v2.txt`, `第2集_字幕_v2.srt`. No independent review round on the new scenes; nobody
  has listened.
- ch01: waiting for the T2 idle-motion fix; then `deliver.py ch01 render T2` → join → sound →
  compose → verify → spot check → Drive as `第1集_…_v2_含研發術語.mp4` + `_v2` transcript and srt.
- ch01 FINAL with terms (16:39): T2 idle-motion fix accepted and re-rendered; join → sound (487
  events) → compose → verify: all PASS (497.73 s, sync +0 ms, −14.3 LUFS, TP −2.4 dBTP, no
  flashes). WARN 4 still spans over 3 s: 15.7 (title hold), 164.3 and 195.2 (existing scenes,
  unchanged), 451.2–454.6 (T3's final card under the last sentence + pad; left as a hold).
  `ch01/renders/ch01-final.mp4` 14932 f, 126.8 MB. 32-frame spot check of the three asides read
  by the main session. Drive (same folder, new names): `第1集_一個雲端產品實際由什麼組成_v2_含研發術語.mp4`
  (sha256 0332cb66… matches local), `第1集_逐字稿_v2.txt`, `第1集_字幕_v2.srt`.

### STATE after the terms revision (2026-11-14 16:40): both units delivered as v2, waiting for the audit
- Nothing is committed (ask branch + PR vs main first). Kept until sign-off: all group renders
  (`renders/groups/*.mp4` and `parts/`), draft renders, superseded takes (`*.take1.*`,
  `takes-before-vortex/`), the earlier deliveries on Drive (v1 files untouched).
- For the audit: no independent review round was run on the six new scenes (main-session review
  of beat sheets, stills, seam strips and spot-check sheets only); nobody has listened (ASR only:
  see the listen list above); files are larger than v1 (the cut parts of B and C are encoded at
  qpmax 12); ch01 is 8:17 and ch02 6:36; the de-AI pass was applied without the confirmation
  round; AWS icons are the 2026-07-31 release, whose colours differ slightly from the user's
  diagrams (same glyphs); Vortex statements follow COURSE.md `## Focus`.
- Kit and library notes for units 3–9 (not fixed, builders worked around them in their own
  projects): `termSign` blank state reports the one-line size; `bubble` tail only points down;
  `termCard.peek` shows a sliver of band 2; `termCard.fill({from: tile})` expects parent px;
  the 研發術語 tag sits under a HUD card (z-index); `station.open` panels cannot cover the card;
  the card's texture rule ignores camera zoom; `S.cutaway.open(9)` leaves the plate on render
  frame 0 only (use 10 for a one-frame margin); the kit sheet's strict check fails on the old
  `kit-status` page. Freeze scan used for acceptance: `freezedetect=n=-50dB:d=2.5` on the final.
- From unit 3 on, write the 研發術語 beats into the script from the start (COURSE.md term map).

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
