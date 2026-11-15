# Review stage — independent critic, gates, budget

Self-review misses what a fresh viewer sees. Every film gets independent, capped review rounds:
once on the look test (design-spec.md §2) and on the full draft render. Method adapted from Take One
(talsiach/take-one, MIT) and cinetic (Leonxlnx/cinetic, MIT). This file ports their methods; no code
from them is copied.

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
    snap-zoom or a plate landing can trip it (twice in one film, luminance moving under
    1.3 %): read the six frames around the time before sending it back.
  - Stills in `qa/frames/`.
- **Still picture:** on the delivery render of every part (a draft render can pass where the
  delivery render fails):
  `ffmpeg -i <part.mp4> -vf "freezedetect=n=-50dB:d=2.5" -map 0:v -f null -`
  Each span it lists is either a hold declared in the storyboard or goes back to the builder.
  Motion in a small area still counts as still at −50 dB (falling rain alone was listed): the
  stretch needs a move a viewer would notice.

## 2. Review pack (stills only, never video)

`renders/qa/pack/`:

- **Stills:** `contact_sheet.jpg` + `frames/` from `verify.py`, ≤ 24 stills at ≤ 960 px.
- **Strips:** for up to 6 key moments (hook words, slams, the busiest cut), one 12-frame strip each:
  ```
  ffmpeg -ss <t-0.2> -i final.mp4 -frames:v 12 -vf "scale=320:-2,tile=6x2" strip_<t>.jpg
  ```
- **Phone check:** the sheet at 360 px per tile.
- `qa/report.json` from verify.py.
- `timing.md`: hook words against their beats, from lyrics.json/captions.json.
- `BRIEF.md`, `TREATMENT.md`, the storyboard; `SCRIPT.md` and `FACTS.md` for explainers (wording
  and order-of-explanation issues only show against the script).

Build each round's pack in an emptied folder: stills left from the round before are scored as
if they were current.

## 3. Reviewer — one fresh sub-agent per round

A new sub-agent each round, with no history and no model override (it runs on the main session's
model; a cheaper model's pass is evidence, not a verdict). It reads only the pack, never the code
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
frames from the final file, not with another agent. Fix P2 issues when cheap. For that read, cut
two or three frames at each changed cue and tile them 4×3; keep a list of what each tile shows
(an ffmpeg built without `drawtext` cannot label them).

On a taught subject, ask the reviewer for the wrong reading each picture allows. In one unit
the two rounds raised two P0s and two P1s on accuracy after the main session had read every
sheet: a picture of single sign-on that read as a shared account, a real product's mark beside
a switched-off control, a table cell with one answer where the answer depends, and an absolute
in the words (explainer.md, teaching rules).

- **Pass:** every axis ≥ 8 and no P0.
- **Round caps:** look test or demo ≤ 1 round; final ≤ 3 rounds; each unit of a series ≤ 2, the
  second limited to confirming the first round's fixes and the scenes they changed. After the last
  round, deliver with an honest residual list for the user; don't loop.
- **A reviewer cannot listen.** Voice is checked by measurement (`elevenlabs-v4` `voice_qa.py`);
  the delivery report says so and lists the lines a human ear should check.

## 4. Budget

Review spends subscription usage: a reviewer reads stills, never full video.

- Per round: one reviewer, no parallel re-animator swarm.
- Re-render only the changed scenes, then rebuild the pack.
- Log each round in `work/PROGRESS.md`: round, scores, P0/P1 count, scenes changed, and the
  `/usage` reading when available.
