# VORTEX showcase · progress

**State (2026-12-20 14:00 Asia/Taipei): finished and closed at the owner's word ("update progress, clean up and make commit and push first. Then stop"). Start nothing further without a new instruction.**

- Final film: `renders/final/VORTEX_Showcase_final.mp4` (Astra's build after TASK-4-final; my
  render; `verify.py` all PASS, −14.1 LUFS, −2.5 dBTP). On Drive in
  `AI_Stuff/AI_Video/VORTEX_Showcase_A-B/` with the transcript, `.en.srt`, PRESENTER.md and the
  two compared films (`Film A.mp4` = Opus, `Film B.mp4` = Astra); SHA-256 of the final matches.
- Outcome of the comparison: the owner preferred Astra's film, narrowly, and the Opus film's
  ending layout, which the final film now has. Astra keeps the feature-film build.
- Cleaned up with `tidy.py --signoff --apply` (list in `tidy.json`): 5.5 GB freed. Gone: the
  Opus build (`build-b/`), the four spread builds, every test and intermediate render, the
  builders' snapshot folders. Kept: `build-a/` (the final film's source and assets), captures
  under `shared/vortex/`, `work/` (voice, timing, cues, costs, Codex reports), review write-ups.
- Committed: the film's records and scripts only. `build-a/`, `work/`, `renders/` and
  `shared/vortex/` stay out of git (camera footage of real people).
- Not done, on purpose: no independent review of the final film (I looked at twelve frames of
  the changed shots: all landed); sound only measured, never listened to. Known in the final
  film: the three-result shot at 76–80 s is whole but small, with the lower half of the frame
  empty.
- For the skills, not yet folded in: a side-by-side reviewer tends to prefer the film seen
  second (always swap the order, read agreement by axis); a storyboard cue that leaves a panel
  on screen under a second is a director's fault to catch in the cue table before any build;
  `tidy.py` needs `finals` in `tidy.json` when the final is not `renders/final*.mp4`.

Final blind reviews (labels only):

| | Film A | Film B |
|---|---|---|
| Per-film Fable review, axes 1–8 | 8 · 7 · 8 · 8 · 9 · 8 · 7 · 9, no P0, 4 P1 | 7 · 7 · 8 · 7 · 8 · 7 · 7 · 8, no P0, 3 P1 |
| Side-by-side, A seen first (`compare-1.md`) | pace and finish | type, motion (narrowly), readability; overall, slightly |
| Side-by-side, B seen first (`compare-2.md`) | layout, motion, pace and finish; overall, slightly | type, readability |
| Side-by-side, Codex (`compare-codex.md`) | closing recap | all five axes; overall, clearly |

Agreed by all three comparisons: Film B's product screens are larger and easier to read and its
labels sit outside the product; Film A keeps whole pages in frame and has fewer rough frames.
Each Fable comparison preferred the film it saw second. Neither film meets the finish bar (every
axis 8 or more): the winner still needs its final round. Open on Film B: S06a row 2 shows three
person crops with the times set in the film's type where the storyboard names the three result
cards; the third card is cut by the frame edge at 76–80 s. Open on Film A: S04b's time panel and
camera list pass in under a second; chip rows about 22 px.

Finished films: `renders/final/a.mp4` (Astra), `renders/final/b.mp4` (Opus): fix round, my render
(11 min each), same audio, `verify.py` all PASS (−14.1 LUFS, −2.5 dBTP, sync 0 ms; WARN only
for dark canvas and declared holds). Blind copies `renders/blind-final/Film A.mp4`, `Film B.mp4`.
Drive, private, sizes and SHA-256 match: folder
https://drive.google.com/drive/folders/1mE5Twt-5-wVrpWBwpP1Ot2aeZ7QdcRd6 ·
Film A https://drive.google.com/file/d/1OHLdottxML-1P7bHqS0dkujd0JlIGRSR/view ·
Film B https://drive.google.com/file/d/1ibYR6TfwgT8MPSr6mxgm86xbGXAgA5AC/view

After the owner's pick (overall + five axes, two viewings, order swapped): `blind.py --reveal
renders/blind-final`, apply the brief's decision rule, show costs, winner to its final round and
delivery (transcript, captions, poster, PRESENTER.md), then `tidy.py`.

Skill learning to fold in: a side-by-side reviewer tends to prefer the film seen second, so
always run the pair with the order swapped and read agreement by axis, not the overall pick.

**Owner, 2026-12-20 about 08:56: "put both finished to gdrive for me to review, also ensure when
done, no subagent and subprocess left".** So: when both films are finished (after the fix
round, same audio on both), copy them blind-labelled (`Film A.mp4`, `Film B.mp4`) to a new
folder `AI_Stuff/AI_Video/VORTEX_Showcase_A-B/` on Drive with `drive_run.py`, check sizes and
SHA-256 against the local files, and give the owner the folder. Before the last report: no
agent of mine still running (ListAgents), no shell job of mine left (the Codex chains, render
queues, `caffeinate`, HyperFrames browsers), portal tab closed.

Next: when a full build hands back → render with BUILD.md's delivery command to
`renders/full/<a|b>.mp4`, freeze scan, `pack.py`, one blind Fable review each (`blind.py`),
notes back word for word as TASK-3 (one fix round) → same audio on both (`sound.py`,
compose.py with `work/narration.wav`, `work/bed.wav`, `work/sfx.wav`) → `blind.py` Film A / Film B
→ blind reviews, muted retelling, phone check → the owner's pick. Render look runs a2, a3 for
the spread sheet (`renders/look/render1.sh`).

## Look tests (scenes S02a–S02c, 22.24 s)

| Run | Builder | Wall | Check | Rendered by me | Still stretches (-50 dB, 2.5 s) |
|---|---|---|---|---|---|
| a1 (goes forward) | Astra | 23 min | passed | 47 s, 1112 frames | 1 |
| a2 | Astra | 20 min | passed | rendered | — |
| a3 | Astra | 22 min | passed | rendered | — |
| b1 (goes forward) | Opus | 20 min | passed | 46 s | 2 |
| b2 | Opus | 23 min | passed | 52 s | 3 |
| b3 | Opus | 18 min | passed | 49 s | 2 |

Spread across the six runs (`renders/qa/spread/look-spread.jpg`, my own read, not blind):
Astra set the typed sentence large in all three runs (box running off the right edge); Opus
kept the whole box in two of three, so the sentence is small. Astra lifted enlarged copies of
the camera names and header out of the page in two of three runs (a1, a2); a3 went close on
one card instead. Opus left the page as captured in all three and differed in where the
country labels sit. Card-3 and clip shots are close to the same in all six.

Blind note round on run 1 (labels P, Q by `blind.py`; key opened only to route the notes:
P = b1, Q = a1). Scores, axes 1–8 (hook, readability, motion, composition, style,
distinctiveness, sync, faithfulness): **P (Opus b1) 6 5 7 6 8 6 8 8, no P0, four P1.
Q (Astra a1) 7 6 5 5 6 6 7 4, one P0 (the result page altered: search box wiped, header text
and camera names enlarged as copies), three P1.** Notes copied unchanged to
`build-b/NOTES-1.md` and `build-a/NOTES-1.md`.

## Full build, first hand-in (blind labels M, N; key opened only to route notes: M = Opus b, N = Astra a)

| | Opus (M) | Astra (N) |
|---|---|---|
| Build wall-clock | 45 min | 29 min |
| Strict check | 0 errors, 2 warnings | passed, 4 craft warnings |
| Reviewer scores, axes 1–8 | 6 · 6 · 6 · 5.5 · 7 · 6.5 · 7 · 7 | 5 · 6 · 6 · 6 · 7 · 6 · 6 · 7 |
| P0 / P1 / P2 | 1 conditional / 10 / 13 | 1 / 7 / 10 |
| Still stretches (-50 dB, 2.5 s) | 8 | 12 |
| Muted retelling | matches the script beat for beat | story comes through; the "old way", the month and the limit beat did not |

Found in both films, so corrected in STORYBOARD.md and cues for both (TASK-3-fix.md): the
opening frame cut off inside the frame (S01 row 1 asked for a crop that cannot fill 16:9);
`3 Results` on screen about a second (S04b row 5 cue moved to "you choose", the shot now holds
through S04c row 1); scenes opening on empty canvas (S03a, S06b, S07 first cues moved to the
scene start; S06b source line earlier); click marks on controls captured only in their chosen
state (camera rows: no click; attribute panel: -32 then -33, nothing assembled).

Found in both films, so fixed in the shared inputs for both (TASK-2-full.md, "Known about the
inputs"): country labels read as row or column headings (S02b row 2 rewritten: a label on
each card), and `Relevance` unreadable in the four-card framing (S02b row 3 rewritten: the
camera goes to it). Also mine: still -17 carries a PLAYBACK hover on card 4 (clean cards in
-18); take -09 and still -17 are different runs (chip 23:50 against 23:40); the treatment's
"Product screen · date" mark is not used; label role 34–40 px.

Inputs both builders share, all final: SCRIPT.md (285 words, 17 beats), `work/narration.wav`
(141.58 s), `work/scenes.json`, `work/align/lyrics.json` (word times; run without
`--prompt-lyrics`), STORYBOARD.md (73 cues) → `cues.py` → `work/cues.json`, TREATMENT.md,
`shared/vortex/captures/` -09 to -58 with `marks.json`, `assets/` (logo, fonts, GSAP),
BUILD.md, TASK-1-look.md. Engine pin: hyperframes@0.10.52.

## Done

- Scout of the demo portal, 22:41–22:48, read only (shared/vortex/PORTAL.md).
- Value claims read from the owner's sales deck; story-structure research (sources in BRIEF.md).
- Draft 1 of brief, script and facts; independent Fable review; draft 2.

## The independent review of draft 1, and what changed

Verdict: the spine (ask, follow, hand over) is right and honestly sourced; draft 1 was not
approvable.

| Finding | Taken into draft 2? |
|---|---|
| The cart sightings of 2026/11/20 leave the one-month window about a day after the scout, and the clock on the cards is unsettled | Yes: the film no longer depends on them; the clock is settled at capture |
| "Follow" proved nothing new: Think search had already found both sightings, and month-wide Re-search returned look-alikes | Yes: wording is now "looks for people who look like him on the cameras and hours you choose"; a staged colleague is the preferred way to make the step true |
| A passer-by tracked across cameras in a customer film; unmasked footage reaching a builder | Yes: staging preferred; masking once on the shared captures; case title and reporter cropped |
| "Platform" and "value" thin: no vehicle, no filter, no "before" | Yes: a car question, a five-second attribute-filter shot, "would take hours" in S01 |
| Too long for an honest picture (about 2:40) | Yes: 296 → 268 words, one full question and two glimpses |
| Line edits; claims beyond FACTS.md ("alerts from all of them", "who, where and when", Taiwan as a country) | Yes |
| A presenter sheet for questions the film raises | Yes: added to the deliverables |
| Comparison: the two briefs and routes differed, the director was not blind, one run each, reviewers share a family with one contestant, the decision rule contradicted the stated limits | Yes: one BUILD.md word for word, both may render, one builder each, script-assigned blind labels, notes passed on unedited, three look tests each, order-swapped viewings, an optional Codex reviewer, "clear result" defined and scoped to two films |
| Capture risks: grid changes at 1440 wide, Event insight empty at night, a case card stuck on "Exporting…", deleting a case unverified | Yes: in the capture plan |

Not checked by the reviewer: any picture, the manual, the deck, the live portal, the web sources.

## Found during capture

- Capture was done by the main session, 07:28–07:55, after three Terra sessions came back
  incomplete (attempts 1 and 2 nothing recorded; attempt 3 partial, -01 to -08, not used). A
  departure from the 2026-12-18 role rule; reported to the owner in the delivery report.
- The followed case is the cart delivery of 2026/11/20 at VIVOTEK HQ, not the ladder: HQ
  cameras play a card's own date and time a month back. Bogotá NVR cards older than about
  2026/12/16 13:00 open a later time instead (that is what Terra's attempt 2 met).
- Think search found both cameras' sightings (16:56:38 and 16:56:55). Re-search on the person,
  narrowed to two hours and two cameras, returned the source, another person and the return at
  17:01:40 with the cart empty; it did not return the second camera's sighting. The script
  credits each step with what it did (FACTS.md, "What the capture showed").
- `test-showcase` was created 07:44, summarised with AI once, exported once as PDF, deleted
  07:50; the Case Vault list was the same afterwards. Portal tab cleared 07:55.
- Add to case opens on "Existing case" with another user's case chosen: pick New case first.

## Noted for the skills (not changed)

- `narrate.py --dry-run` estimated 42 s for 296 English words: its estimate is not usable for
  English; count words instead until it is fixed.
- The feature-mode brief should ask the owner who can pass a demo camera and when
  (feature-film.md F1 says so; draft 1 missed it).
- `align_lyrics.py --prompt-lyrics` on a 2 min 22 s narration left the first six lines without
  word times (the prompt text was transcribed as speech); without the flag: 0.988 mean
  confidence, 9 of 285 words interpolated. For narration, leave the flag off.
- `narrate.py` has one gap for the whole film; a film with clips needs a hold per beat. This
  film uses its own `timeline.py` + `work/holds.json`, and `cues.py` for the cue times (feature
  mode has no cue builder in `skills/`: delegation.md mentions one).
- Capture in the research browser without Terra: 2× stills through CDP `Page.captureScreenshot`
  with `clip.scale: 2`, kept in the page and saved with `browser_evaluate` + `filename`; the
  controller's clock is not the take's clock, so in-take times come from frame differences.
- Terra at medium effort ended two long capture sessions early; the capture brief was probably
  too long for one session (five groups). One group per dispatch next time.
- A capture brief should ask for the best seconds of each clip; I found them afterwards from
  frame sheets (`marks.json`, `clips`).
