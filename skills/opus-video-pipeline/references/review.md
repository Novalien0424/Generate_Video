# Review stage — independent critic, gates, budget

Self-review misses what a fresh viewer sees. Every film gets independent, capped review rounds:
once on the look test (design-spec.md §2) and on the full draft render. Method adapted from Take One
(talsiach/take-one, MIT) and cinetic (Leonxlnx/cinetic, MIT). This file ports their methods; no code
from them is copied.

Contents: 1. Automated gates · 2. Review pack · 3. Reviewer — one fresh sub-agent per round · 4.
Budget. Feature mode adds checks of its own (muted and retelling, phone size, facts):
feature-film.md, F7.

## 1. Automated gates (scripts, run first — these are the verifier)

- **HyperFrames:** `hyperframes@<pin> check . --at-transitions --frame-check --caption-zone --strict`.
  It covers overflow, overlap, caption safe zone, WCAG contrast and overlapping tweens.
- **Determinism:** no `Math.random()`, `Date.now()` or rAF loops in frame code (grep the source).
  Seeded randomness only. A changed scene re-renders identically.
- **`verify.py`:**
  - Streams, duration, A/V sync and loudness.
  - Size/fps against BRIEF.md (`--expect-size`, `--expect-fps`).
  - Black/frozen spans.
  - One-frame flashes (WARN; a legitimate hard cut is a single spike and is not flagged). A
    snap-zoom can trip it: read the six frames around the time before sending it back.
  - Stills in `qa/frames/`.
- **Still picture:** on a delivery-quality render of every part, first build included, made by
  the main session's background chain (a draft render can pass where the delivery render fails):
  `ffmpeg -i <part.mp4> -vf "freezedetect=n=-50dB:d=2.5" -map 0:v -f null -`
  Each span it lists is either a hold declared in the storyboard or goes back to the builder.
  Small-area motion (rain alone) is listed as still.
  Run a second, looser scan as well, at the verifier's own setting
  (`freezedetect=n=0.003:d=3`): it lists the stretches where only a small thing moves. Those are
  where a key line sits small and unread for 3 s or more (a caveat that became a film's sign ran
  7 s like this); stage the line large on its words, then let it settle. A ring timer at a
  component's stock size registers at neither setting.
  On the joined film read the whole list, not the first five spans the verifier prints: match each
  span to the cue it sits in and pull one frame from inside it, several across any span over 5 s.
  A mark that covers under about 1 % of the frame (a tick, one character in a box) does not end a
  span at this setting: a 5.6 s span held two of them, each on its word. A span is a fault only
  when nothing the voice names arrives in it.
- **Scene cuts:** compare the first two frames of every scene on the joined film (the frames at `start_f`
  and `start_f + 1`, greyscale at 480 px; flag a pair where more than about 0.6 % of the pixels move by
  over 24 levels). A layer that takes its state "from frame f" one frame late shows its default for one
  frame at each cut: a browser window flashed a different page at four cuts of an eight-minute film,
  and the verifier's flash check named one of them. Fix it where the state is set, not scene by scene.
- **A state the voice names is held long enough to see, and the whole picture agrees with it.** "Off,
  or back on" left Off on screen for 0.5 s while a line still ran through the closed door; a card
  whose icons were dimmed only mid-sentence showed the wrong reading before and after. Hold a named
  state at least 1.2 s (start it on the words before, if the sentence is short), keep a correction
  on for the card's whole life, and take the card off before the voice starts the next subject.
- **A drawn line that never stops part-way is rounding.** GSAP writes a 0..1 `strokeDashoffset`
  (path with `pathLength: 1`) as whole numbers, so the line is all or nothing: a "retract to the
  door" did nothing and draws snapped on. Use `pathLength: 1000` and offsets in thousandths, and
  look at one frame mid-draw.
- **A label that says where to click needs the manual's own sentence.** A reviewer rightly refuses
  a control the facts sheet does not list; re-read the source, quote it in FACTS.md, and ring the
  column or menu the sentence names, never a row that the rule excludes.
- **Before the first round, shrink frame 0 to 360 px wide and read it.** Three rounds in a row marked
  the hook down for the same reason: the opening picture was composed, but nothing a phone could
  read said what the film was about until 13 s. The film's name belongs in frame 0 at label size.
- **Everything the voice names in an interface is shown at 28 px or more for a second, before the
  click that leaves it.** List the named controls from the script (icons, tabs, buttons) and check
  each on a still: three rounds each found another one shown only as a ring on an 11 px item.
- **A main-session edit is a build like any other:** run the part's check again after it. A label added
  to fill a quiet stretch sat under a token that crosses that band two seconds later; only the check saw it.
- **Rebuilt part (a revision):** compare it with its previous render over the scenes that were
  not meant to change, and read every frame under 40 dB:
  `ffmpeg -i <old.mp4> -i <new.mp4> -lavfi "psnr=stats_file=psnr.log" -f null -`
  Frame numbers line up only up to the first scene whose length changed; `trim` both inputs to
  compare a later scene. Untouched scenes measured 40.9 dB or more at their worst frame.

## 2. Review pack (stills only, never video)

`renders/qa/pack/`:

- **Stills:** `contact_sheet.jpg` + `frames/` from `verify.py`, ≤ 24 stills at ≤ 960 px. With more
  moments than `--max-frames`, the sheet is spread evenly over the whole film and the last line of
  the output says how many moments there were (a sheet cut at the cap left the last 30 s of an
  eight-minute lesson unseen).
- **Strips:** for up to 6 key moments (hook words, slams, the busiest cut), one 12-frame strip each:
  ```
  ffmpeg -ss <t-0.2> -i final.mp4 -vf "scale=320:-2,tile=6x2" -frames:v 1 strip_<t>.jpg
  ```
- **Phone check:** the sheet at 360 px per tile.
- `qa/report.json` from verify.py.
- `timing.md`: hook words against their beats, from lyrics.json/captions.json.
- `BRIEF.md`, `TREATMENT.md`, the storyboard; `SCRIPT.md` and `FACTS.md` for explainers (wording
  and order-of-explanation issues only show against the script).
- Empty the folder before each round: stale stills are scored as current.

## 3. Reviewer — one fresh sub-agent per round

A new sub-agent each round, with no history, spawned with `model: "opus"` (always named, never inherited from the
session; the reviewer needs the stills, so it is a sub-agent and not an API call). Its scores are
evidence: the main session rules on each finding. It reads only the pack, never the code
or earlier reviews, and may pull up to 40 more frames from the final file where the pack leaves a
doubt. The main session reads the same stills and makes the call. The reviewer scores 0–10 on
these axes, with timestamps for every issue:

1. **Hook:** frame 0 and the first 3 s pull you in.
2. **Readability:** every word is readable at phone size and is on screen long enough to read.
3. **Motion:** easing, speed, blur only on snaps, no strobing (judge from the strips).
4. **Composition and type:** hierarchy, grid, CJK typesetting, contrast.
5. **Style consistency:** the palette/type/motif from TREATMENT.md hold; the rare accent appears once.
6. **Distinctiveness and delight:** would anyone remember this look tomorrow, and is it fun to
   watch (a reveal, a visual joke, a playful beat that pays off), or is it template-safe? This axis
   stops "everything ≥ 8" from converging on sameness.
7. **Sync, pacing and variety:** visuals land on words and beats, there is no dead air, and choruses
   escalate.
8. **Accuracy** (explainers only): the screen matches FACTS.md.

It returns JSON: `{"scores": {...}, "issues": [{"p": "P0|P1|P2", "t": 12.4, "axis": "...", "problem": "...", "fix": "..."}]}`.

Fix the P0/P1 issues and re-check them with the scripts in §1 and the main session's own read of
frames from the final file (2–3 per changed cue and its neighbours, tiled 4×3), not with another
agent: a fix breaks what sits next to it (a caption lost when its arrival was re-timed, a hold
that became a still stretch). Fix P2
issues when cheap. For explainers, ask the reviewer what wrong reading each picture allows
(explainer.md, teaching rules): it finds accuracy faults the main session reads past.

- **Pass:** every axis ≥ 8 and no P0.
- **Round caps:** look test or demo ≤ 1 round; final ≤ 3 rounds; each unit of a series ≤ 2, the
  second limited to confirming the first round's fixes and the scenes they changed. After the last
  round, deliver with an honest residual list for the user; don't loop.
- **Scores from different fresh reviewers differ by about a point** on the same film: compare
  rounds by their P0/P1 lists, not by a one-point change in a score. A confirming round reads
  only what the first round named, so it can pass a fault a full review catches (a plate on the
  wrong chart lane passed two rounds).
- **Give the reviewer the audience** and what it already knows (for example, that viewers work
  on the real product): that decides which readings count as wrong, and without it a build
  scored 8 on accuracy while showing eight wrong readings. In a confirming round, list each fix
  with its time and ask CONFIRMED / PARTLY / NOT FIXED.
- **Check bilingual signs at full size** when a builder draws its own: no gate sees a
  hand-clipped second line that cuts the descenders (`Relay` read `Relav`).
- **Time on screen is what a second fresh reviewer finds.** With the first round's faults gone,
  the remaining P1s were all evidence shown too briefly (a two-column comparison up 1.5 s, an
  answer swapped in 0.5 s with no label, a figure blanked during a lift). Before the first
  round, list each piece of evidence with its seconds on screen and hold it 3 s or dock it
  beside what follows.
- **A figure belongs to one sentence.** When the sentence on screen changes, every figure
  measured for the old one goes hollow in the same frame; two rounds each found a board still
  showing the previous sentence's numbers.
- **A reviewer cannot listen.** Voice is checked by measurement (`elevenlabs-v4` `voice_qa.py`);
  the delivery report says so and lists the lines a human ear should check.

## 4. Budget

Review spends subscription usage: a reviewer reads stills, never full video.

- Per round: one reviewer, no parallel re-animator swarm.
- Re-render only the changed scenes, then rebuild the pack.
- Log each round in the project's `PROGRESS.md`: round, scores, P0/P1 count, scenes changed, and the
  `/usage` reading when available.
