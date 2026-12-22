---
format: 1920x1080
fps: 30
message: 天氣圖上的線是等壓線；線越密，風越大。
audience: 剛開始看天氣預報的人
clock: work/timeline.json (narration); cue times come from work/cues.json, never typed here
groups: A = S01–S02 (one HyperFrames project per group)
chapters: burned after the render by chapter_timeline.py from these cues (a thin line at the bottom edge, names only for a few seconds as a chapter begins): 開場 film 0:00 · 等壓線 S02 b1
source_tag: top right, HUD, 40 px, one at a time: `示意｜程式繪製` while the drawn map is on screen
---

# __TITLE__ — storyboard and animation map

How to read this: each scene lists its group, `pad_after` (silent seconds after its narration, still part of the
scene), its purpose, the order of reads, holds, how it begins, its sounds, and a beat table. A cue is a verbatim
quote from that scene's NARRATION (「…」, short and unique in the scene, in spoken order) or `(pad)` (0.3 s after the
narration ends); the move of a beat finishes as the quoted words begin. Words in `code` are on-screen text exactly
as written; inside a table cell `\|` is the pipe character. Never write a time in seconds: the narration is the
clock (timeline.py turns every cue into a frame). The format in full: the kit's references/formats.md.

## Recurring elements

- **The map**: a tablet lying level (S.tablet, w 1100) with the drawn weather map as its picture; tape
  `示意｜程式繪製` on its top edge while it shows.

## Scene S01 — 先猜
- group: A
- pad_after: 3.0
- purpose: the question the film answers; the viewer commits to a guess.
- reads: the map → its lines → the guess card and its ring
- hold: the guess (the ring timer keeps time over the pad)
- transition_in: the film's first frame: the bare mat, the source tag top right
- sound: the tablet's slide; an ink tick per line; the card's set-down

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「打開一張天氣圖」 | map | the tablet with the map slides in, complete on the cue | from the left edge | — |
| 2 | 「一圈一圈的線」 | lines | the map's three closed lines ink one after another | ink | — |
| 3 | 「先猜猜看」 | guess card | S.guessCard `天氣圖上一圈一圈的線，是什麼？`, chips `風向｜氣壓｜溫度` | from oversize | — |
| 4 | 「那條線是什麼？」 | ring | PEAK. The ring timer starts and fills over the pad | — | — |

## Scene S02 — 等壓線
- group: A
- pad_after: 1.2
- purpose: the answer, the term, and the rule to take away.
- reads: the chip `氣壓` → the term card → the sentence slip
- hold: none
- transition_in: the guess card leaves; the chip it picked stays
- sound: the card's exit; a stamp-like set-down for the term; the printer's tick

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「答案是氣壓」 | guess card | chip `氣壓` turns amber (`pick`); the card leaves | to the left edge | — |
| 2 | 「所以叫等壓線」 | term card | S.termCard `等壓線` | from oversize | — |
| 3 | 「線越密，風越大。」 | slip | PEAK. S.sentence `線越密，風越大。` prints, `越密` marked amber | prints | — |
| 4 | (pad) | slip | settles; everything holds for the last read | — | — |
