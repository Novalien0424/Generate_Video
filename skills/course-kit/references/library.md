# The picture library (值班桌, "the duty desk") — manual for group builders

Read this, `builder-brief.md`, the course's `TREATMENT.md`, your unit's `STORYBOARD.md` rows for your scenes and the
animation map in your brief. `kit/build.py` is the worked example of the components (build it with `hfgroup.py kit`).
Doc comments at the head of each `lib/desk-*.js` file and above each `D.def(...)` are the full option lists; this
manual is the map.

## Contents

1. Folders · 2. Commands · 3. The time rule · 4. Layers and coordinates · 5. Components (table, paper, hardware,
photos and footage, funnel and case card, the model's desk and duty room) · 6. Rules the library keeps ·
7. Sound events · 8. Opt-out attributes · 9. Engine notes · 11. Before you report · 12. Slips, cards and run records ·
13. Exam parts · 14. Extra parts · What the kit leaves out

## 1. Folders

```
<course>/
  course.json                   the course's settings (the kit's scripts find the course by it)
  TREATMENT.md                  the look (palette, type roles, motion language, Don't list)
  media/footage/                recordings a film may show (course.json media.footage_dir) and the proxies hfkit
                                cuts from them; README.md there lists usable ranges and crops
  media/photos/                 still pictures (course.json media.photos_dir) that S.print and friends show
  <unit>/work/timeline.json     scene and group spans in frames (read-only for builders)
  <unit>/work/cues.json         every storyboard beat's frame (read-only for builders)
  <unit>/hf/<G>/                your group project: build.py is yours; everything else is generated
<kit>/                          the course-kit skill
  lib/                          the library: desk.css, desk-core.js, desk-table.js, desk-paper.js, desk-hardware.js,
                                desk-photo.js, gsap.min.js (local; never a CDN); opt-in: desk-funnel.js, desk-room.js,
                                desk-slip.js, desk-exam.js, desk-extra.js (G.add_script("assets/desk/<file>"))
  py/hfkit.py                   Python side: reads timeline.json + cues.json, writes index.html and compositions
  py/build_template.py          the build.py every group starts from (hfgroup new copies it)
  kit/build.py                  the kit sheet: a silent HyperFrames project showing the components
  scripts/hfgroup.py            new / build / sync / check / review / stills / render / plate / kit
```

## 2. Commands (exact)

```
PY=<python with Pillow and fontTools>          # course.json "python", or the interpreter you run hfgroup with
K=<kit>/scripts
$PY $K/hfgroup.py new    u01 B    # once: pinned init, local GSAP, build.py from the template
$PY $K/hfgroup.py build  u01 B    # run build.py, copy the kit's lib, cut narration, subset fonts
$PY $K/hfgroup.py check  u01 B    # the pinned check (below); report in hf/B/review/check.json
$PY $K/hfgroup.py review u01 B    # review sheets -> hf/B/review/ (snapshot --review + every cue)
$PY $K/hfgroup.py stills u01 B 0,240,611   # group frames -> hf/B/stills/*.png, 1280 px wide
$PY $K/hfgroup.py kit [DIR]       # rebuild the kit sheet (after a library change): build, check, review, stills
```

Run them inside the course folder, or pass `--course PATH` (or set `COURSE_ROOT`). `check` runs
`HYPERFRAMES_SKIP_SKILLS=1 npx -y <engine> check . --strict --at-transitions --frame-check --caption-zone
"x0=0;y0=.833;x1=1;y1=1;severity=warning" --json`, the engine pinned in course.json (`engine`, default
`hyperframes@0.10.21`). It then exits non-zero also when a `*.py` of the group (`build.py`, a scene file split off it), a `*.js` beside it or `src/*.js` has a call behind
a mid-line `//` (method.md, step 7), whatever the engine's `ok` says. `review` writes `review-*.jpg` from `snapshot --review` plus `review-cues.jpg` (every cue of
the group at its frame, labelled `S05-b03 f412`) and `review-cues-420.jpg` (the same at 420 px wide: the phone
legibility test). Builders do not render; the director renders with `hfgroup.py render u01 B`. Never run
`npm run …`, `skills update`, `upgrade`, a sign-in or a cloud render.

## 3. The time rule

Every frame you type comes from the narration. In `build.py`, `G.scenes[sid]` is a `Scene` with
`sc.cue(n)` (beat n's scene-local frame from cues.json), `sc.cue_end(n)`, `sc.word("等壓線")` (frame of that text in
the take, `after=`, `nth=`) and `sc.cue_table()`. Inside the scene's JS the same numbers are `CUE.b01 … CUE.bNN`
(scene-local frames) and `W.name` if you pass a words table (`words(sc, {...})` in the template). Write
`R.land(B.row(0), CUE.b05)`, never `R.land(B.row(0), 151)` and never seconds. Offsets of a few frames around a cue
(`CUE.b05 - 13`) are motion, not timing, and are fine. The scene's length is `S.dur` (frames).

A scene file may carry at most **3** timed markers (engine limit, `timeline_track_too_dense`): `KEY[sid] = (5, 9)`
picks which beats `snapshot --review` shows; every cue is on `review-cues.jpg` anyway.

## 4. Layers and coordinates

Each scene is `#<id>-stage` (1920 × 1080) > `#<id>-shake` > `.dk-world` (the desk, moved by the camera) and
`.dk-hud` (screen-fixed: source tags, corner notes). Coordinates are world px; with the camera at rest the world is
the frame. `S.cam.start({cx, cy, z})`, `S.cam.move(f0, f1, {cx, cy, z}, ease)` (default power2.inOut),
`S.cam.cut(f, {...})`, `S.cam.punch(f, 1.04, 14)` (a small push on a landing), `S.cam.toScreen(x, y)`,
`S.cam.at(f)` (the camera `{cx, cy, z}` on frame f, from every camera call so far) and `S.cam.view(f)` (the world
rectangle the frame shows on frame f, `{x, y, w, h, z}`).
`S.shake(f, amp)` jolts the whole picture for 4 frames (stamps only). `S.rough` is the scene's paper-edge filter.

**Edge entrances under a moved camera.** `in`/`out` "left" | "right" | "top" | "bottom" compute the start (or end)
place as if the camera were unmoved: after a pan or zoom an element "from the left edge" can start inside the frame
or far outside it. Call **`S.cam.edges()`** once at the top of a scene that moves the camera (opt-in; delivered
films were built without it): from then on, edge moves of world elements start and end 90 screen px (+ `dist`)
beyond the frame edge as the camera has it on that frame (the entrance's first frame, the exit's last). The camera
calls may come later in the script (the place is worked out when the timeline first plays). HUD elements and the
room's and funnel's own parts (`local` edges, which already allow for their scale) are not affected; an element
inside a parent with its own transform still needs its own numbers.

Every component returns a **handle** `H` with `box {x, y, w, h}` and:
`H.in(f, how)` — how ∈ `left right top bottom` (slides in from that frame edge, 9 frames, power3.out),
`oversize` (lands from 1.14× to 1, 8 frames), `drop` (5 frames, 36 px), `print` (wipes on left→right), `cut`
(simply there on frame f); `H.out(f, how)` — `left right top bottom` (7 frames power2.in), `lift` (rises 60 px
from wherever the element is when the lift starts and grows 8 % of its current scale, 6 frames; `{dist}`), `print`, `cut`;
`H.show(f)`, `H.hide(f)`, `H.set(f, vars)`, `H.to(f0, f1, vars, ease)`, `H.pulse(f, k)`.
**Re-entry:** `in`/`show` after an `out` puts back what the out left (edge position, the lift's rise and growth, the
print's clip) as the new entrance begins; a handle that was visible from the start (made without `hidden`) stays
visible until its first `out`/`hide` even when an `in` follows later (before 2026-12-10 that `in` hid it from
frame 0). **`S.groupOut([H1, H2, …], f, "left", {dur: 7, dist})`** — a rigid group exit: every member moves by the
same vector (7 frames, power2.in, gone on f), far enough for the union of their boxes to clear that edge as the
camera has it on frame f. Use it when several things leave together: single `out(f, "left")` calls move each by
its own distance, so they overlap on the way out. Members' boxes must be world (or HUD) px. `H.outBy(f, {x, y})` is
the one-element form.
Options common to all: `hidden: true` (starts off; most cards default to hidden), `hud: true` (screen-fixed layer),
`parent: el`, `z`. Nothing fades in from nothing and nothing scales from 0: use these entrances.

Low level (rarely needed): `S.to/fromTo/set/init/keys(el, f0, …)` frame-based GSAP; `S.blink(el, f0, f1, period)`
(a lamp/cursor on the timeline grid); `S.each(fn)` (a per-frame function of the frame, for counters);
`Desk.tw(text, size, face)` exact text width from the subset fonts' metrics (faces `black`, `bold`, `medium`,
`mono`); `Desk.wrap`, `Desk.rng(seed)`
(the only randomness allowed), `Desk.mk`, `Desk.sv`, `Desk.allow(el, what)`.

## 5. Components (S.name(options) → handle)

### The table: desk-table.js

- **`S.piece({text, size, face, em, kind, x, y})`** — one paper slip. `face` `black` (default) / `bold` / `mono`;
  `kind` `paper` / `amber` / `grey` / `hollow` / `ctx`; `em: "運"` sets the rest of the word in context grey and that
  character in full ink. Methods `amber(f)`, `paper(f)`, `grey(f)`, `hollow(f, onPaper)`, `press(f)`, `figure(text, f)`.
  The hollow slip is drawn for the mat (paper dashes and letters); on a card pass `onPaper: true` (`S.piece({kind:
  "hollow", onPaper: true})`, or `hollow(f, true)`): ink dashes and ink letters.
- **`S.rail({x | slotAt, y, size: 112, pieces: [...], slot: true, blink})`** — the reading rail: slips on a
  screwed bar, the open slot with the amber cursor (blinks on the timeline). `slotAt` places the slot's centre at a
  world x. Returns `R`:
  - `R.land(board.row(i), f, {board})` — **the landing**: the row's label turns amber at f−13, lifts, arcs into the
    slot and taps down on frame **f** (back.out(1.6)), rail jolts 5 px, two ink ticks, the rail grows one notch at
    f+1; the previous amber slip goes back to paper. Put f on the word that says the piece.
  - `R.drop(text, f)` — quick drop (5 frames) for a run of pieces said fast. `R.place(text, f)` two-stage.
  - `R.reread(f0, f1, {label: "全部重讀"})` — bracket over the rail with its tape label, a 46 px teal read head
    sweeps left→right, each slip tints and presses as it passes, bracket retracts by f1.
  - `R.compact(f0, f1, {x, y, size: 66})` — the rail shrinks to compact size (type 60–72 px) to hold a long line;
    `R.widthWith([...texts])` gives the width it will need. `R.move(f0, f1, {x, y})`.
  - `R.ticks(f, {from, to, step})` — index ticks (40 px mono) under the slips. `R.hollowRun(f0, f1, n)` — n hollow
    slips after the slot. `R.slotBox()`, `R.pieceBox(i)`, `R.slip(i)`, `R.box()`, `R.jolt(f)`, `R.grow(f)`,
    `R.hideSlot(f)`, `R.showSlot(f)`, `R.cursor`.
- **`S.board({rows, over: R | x/right, y, label: 80, fig: 80, track: 560, sign})`** — the candidate board, directly
  above the slot (`over: R` puts its label column over the slot and its bottom just above the rail; or give `x`/
  `right` and `y`). Rows `{label, pct, kind: "grey", em, token: true}`; ruler 0–50–100 above the tracks; `sign:
  "fixed"` mounts the plate `接這個字的機率 ≠「這句話是真的」的機率` on its top edge (it arrives with the board);
  `sign: "build"` keeps it off until `B.sign(f1, f2)`: the plate is set down **in place** on the top edge from 1.08×
  (complete on f1), its second half hits on f2, popping out from its own left edge. `B.signH` is the plate as a
  handle (e.g. `B.signH.out(f, "print")` before a pull-back would take it under 30 px). Returns `B`:
  `B.in(f, "top")` (within 0.3 s of the cut), `B.inkAll(f0, gap)` (bars ink to scale after the labels, each figure
  prints as its bar finishes; returns the end frame), `B.ink(i, f0, f1)`, `B.discuss(i, f)` (marks the row talked
  about), `B.choose(i, f)`, `B.setRow(i, pct, f0, f1, fig)`, `B.moveRow(i, k, f0, f1)`, `B.hollow(f)`,
  `B.sign(f1, f2)`, `B.row(i)` (`.lab .fill .fig .box() .tokenBox()`), `B.labelCx`, and `B.pointer()` →
  `{to(i, f), at(i, f), waver(f0, f1, rows, seed), hop, lock}`.
- **Numbers have one look: the number tile.** **`S.numTile({text: "237702", x, y, size: 48, w, h})`** — an ink
  (`#161616`) tile with paper JetBrains Mono digits and a thin paper rule inside its edge (handle + `.w .h`; arrives
  with `in(f, "print" | "drop" | …)`). Digits ≥ 40 px on screen. `Desk.numTileEl(parent, {text, size, x, y, w, h})`
  draws one without timing. On a rail, **`R.toNumbers(ids, f0, {step: 7, from: 0, size})`** turns the pieces into
  the numbers they are, in place under the lip: tile i prints over piece `from + i` (4-frame wipe, complete on
  f0 + step·i) and the slip goes; tiles are as wide as their digits (default type 0.46 × the rail's, never under
  40 px on screen), spread evenly where they would touch, and the bar extends to hold them (the slot closes). Returns
  `{tiles, back(f0, step), size}`; `back` turns them into their pieces again and the bar returns. Call it after the
  rail's last landing. Use real token ids only (`the film's FACTS.md).
- **`S.wheel({x, y, r: 250, slices: [{label: "不明 62%", pct: 62}], size: 44})`** — the wheel of chance, slices to
  scale, labels level inside (two lines in a narrow slice), pointer at the top. `spin(f0, f1, {to, turns: 3})`
  stops deterministically with slice `to` under the pointer (it turns amber); `pulseSlice(i, f)`, `paint(i, f, k)`.
  `dashed: true` — the wheel that is not there yet: slice boundaries, rim, hub and pointer as dashed outlines, no
  fill, no shadow, labels in the outline colour (paper on the mat; `onPaper: true` for ink on a card).

### Paper: desk-paper.js

- **`S.sentence({text, n, marks: [words], x, y, size: 46})`** — a printed sentence slip (numbered tab n).
  `print(f, 14)` slides it out of the printer; `mark(word, f, "amber" | "red" | "teal" | "ink")` (teal = a right answer or a kept rule, stamp teal `#2F8F7C` with a teal underline; ink = an ink underline, no verdict; amber = highlight behind ink; red =
  red letters + underline: a made-up word), `unmark`, `wordBox(word)`. **`S.printer({x, y, h})`** its slot.
  After `print` the slip keeps the print's clip (as every film built so far had it): anything parented to the slip
  that reaches outside it is cut and the slip has no shadow. `print(f, 14, {unclip: true})` clears the clip on f, so
  a ring, tag or mark parented to the slip shows whole (`{shadow: true}` also gives it the paper shadow back).
- **`S.request({from, to, x, y, size: 48})`** — the request strip `A → B`; `underline(word, f)`.
- **`S.tape({text, size: 48})`**, **`S.chip({text, kind: "ink" | "hollow"})`**, **`S.note({text, size: 40})`** —
  labels. **`S.tag({text: "我沒說", x, y, point: "down", color: "red"})`** + `snap(f)`: a tag that snaps onto a word.
- **`S.stamp({text, x, y, size: 96, color: "red" | "teal", tick})`** + `hit(f, {shake})`: lands level from
  oversize with a knock (`虛構` `不會` red; `對` teal with `tick: true`). **`S.strike({x0, y0, x1, y1})`** + `hit`.
- **`S.sheet({w, h, hollow, lines})`**, **`S.bubble({text, w, size: 44, side, hollow})`** (+ `type(f0, f1)`,
  `sway(f0, f1, amp)` — moves, never rotates), **`S.sign({text, size: 110, hollow})`**.
- **`S.stepTags({steps: ["切成小塊", "換成數字", "排成同一串", "接出文字"], x, y, size: 48, gap, ahead, onPaper})`** —
  a row of small tags joined by arrows; `light(k, f)` prints step k in ink (complete on f) and draws the arrow into
  it, the step lit before goes back to its dashed outline; steps not reached are hidden (`ahead: true` shows them
  all as outlines); `done(f)`; the row is one handle (`out(f, "lift")` takes it away whole), width `H.w`.
- Cards (hidden until `in`): **`S.guessCard({q, options, w: 1240})`** (`q` may be two or more lines: `"…\n…"` or
  `["…", "…"]`; each further line sits 1.25 × size below and the card and chips move down by that, one group's
  hand-made layout; a line beside the ring that reaches it logs a console warning, which fails the check) + `in(f)`, `ring(f0, f1)` (the ring timer
  inks round in exactly f1−f0 frames: 90 = 3.0 s; r 87 with a 40 px band in the card's top-right corner, so the
  question has about 270 px of the card's width to its right kept clear), `pick(i, f)`, `stampOver(text, f)`, `ringEl`;
  **`S.termCard({term, size: 150, sub: {text, size, face, later}})`** + `in(f)` (oversize), `subIn(f)`,
  `tab(text, f)`; **`S.splitCard({left, right, w: 1500, size: 60})`** + `half(k, f)`;
  **`S.titleCard({ep, words, series, size: 160})`** + `in(f, step)` (the one ticket flip in the film, the stamp,
  the tape; `.slips .stamp .tape`); **`S.takeCard({header, big, line})`** + `bigIn(f)`, `lineIn(f)`;
  **`S.episodeMap({stops: 8, names: {3: "...", 4: "..."}})`** + `tick(k, f)`, `light(k, f)`;
  **`S.nextCard({text, size: 120, hold})`**.
- **`S.sourceTag(text)`** — the source tag, top right, HUD, 40 px. **`S.bracket({x0, x1, y, label, on})`** + `draw`,
  `retract`; drawn in paper for the mat, `on: "paper"` draws it in ink (a bracket on a card; `color` overrides). **`S.arrow({pts})`** + `draw(f0, f1)`, `clear`. **`S.magnifier({x, y, r})`** + `move`.

### Hardware: desk-hardware.js

- **`S.tablet({x, y, w: 1640, h: 840})`** — the tablet, level. `T.chat({question, qSize: 44, size: 60, pieces})` →
  `{question, items, cursor, at(i, f), stream(i0, i1, f0, step), blink(f0, f1), flag(f, "講完了", "<end_of_turn>")}`;
  `T.door({from})` → the back door as the camera's view (schematic door, a plain faceless figure carrying a box):
  `walk(f0, f1, {from, to})`.
- **`S.plate({name, line, w, size: 76, lineLater})`** + `lineIn(f)` — the product plate.
- **`S.field({label, w: 900, size: 50})`** + `type(text, f0, f1)`, `light`, `clear` — the condition field.
- **`S.modelBox({w: 520, h: 300, label: "AI 模型", face: "black" | "mono"})`** + `lock(f, {label})`. **`S.cabinet({label: "公司資料"})`**.
- **`S.productWindow({name, model: "模型", x, y, w: 1200, h: 640, size: 56, modelSize: 48, tag: "產品", pieces,
  labelLater})`** — a chat product standing on the desk with its model inside: a tablet whose screen carries the
  product's **name as plain text, no logo** (產品 A / 產品 B / 產品 C) over an answer line (`pieces`: real tokens;
  none = two grey text lines), and under it a metal bay shut by a lid; the tag (`產品`, 48 px; `tag: false` for none)
  hangs 40 px above y. `open(f, {to: "right" | "left"})` — the lid lifts (complete on f) and slides off by that frame
  edge (9 frames), showing a dark metal box plated with `model` (Latin such as `LLM` in JetBrains Mono); `label(f)`
  (with `labelLater: true`) lights the box and sets its plate; `wall(f0, f1, {seed})` fills the box with a
  number wall that drifts until f1; `stream(f0, step)` drops the answer pieces. Parts `.tablet .model .lid .tagH
  .nameEl`. Small windows (w ≈ 560, h ≈ 400, size 48, modelSize 44) sit three across.
- **`S.numberWall({x, y, w, h, seed, size: 24, color: teal, bg})`** — the texture inside an opened model: rows of
  small signed decimals with two places (`-1.73  0.42`), seeded with `Desk.rng(seed)`. Texture only, never a
  measured value: it carries `data-layout-ignore` and nothing names a figure in it. `print(f0, f1)` prints its rows,
  `drift(f0, f1, dy)` scrolls it (the motion of a hold).
- **`S.drawer({w, h, side, items: [text | {text, hollow}], cols})`** + `open(f)`, `take(handle, f0, f1)`, `shut(f)`.
- **`S.cutter({x, y, h})`** + `to`, `chop`, `pass(f0, f1, xs)`. **`S.pin({x, y})`** + `drop(f)` (on a slip's top
  edge). **`S.hand({x, y, dir})`** + `point(f)`, `move`. **`S.dial({r, label, marks: [{text, deg}]})`** +
  `turn(f0, f1, i)`. **`S.tokenRuler({w, n, label, unit})`** and **`S.meter({label, unit, max})`** + `light(f)`,
  `advance(f0, f1, k)`. **`S.loop({r, steps: ["全部重讀", "清單", "接一塊"]})`** + `lap`, `turn(f0, f1, n, accel)`,
  `light(k, f)`.

### Photos and footage: desk-photo.js

Pictures come from the course's photos folder (course.json `media.photos_dir`, `<id>.png|jpg`, 1536 × 864 by
default); footage comes only from the course's footage folder (`media.footage_dir`), inside the ranges its README
gives. Boxes, figures, rankings and sentences come from the run's JSON records (a detector run: `media.detections`);
the kit sheet's k11 uses pictures and boxes drawn by code instead.
In `build.py`:

```
PH = G.photos(["P1", "P4"])    # → {"P1": "assets/photos/P1.jpg", …}; put it in the scene's JS as JSON
DN = hfkit.detections("P1", 0.5)   # every box ≥ 0.5, highest first: [{box, label, score}] (hfkit.det(pid, label, score): one)
F = G.footage("walkthrough-blur.mp4", 34.2, 41.0, (0, 56, 1920, 1024))  # crop x, y, w, h; y ≥ media.top_crop
G.write_scene("s11", "S11", js, media=[G.clip("film", F, at=sc.cue(3))])  # S.monitor({film: "film"}) plays it
SHOT = G.still("settings-panel-blur.png", (100, 120, 1700, 840))  # a screenshot, cropped
# → put SHOT in the scene's JS as JSON: S.monitor({still: SHOT, …}) shows it (no video, no media= entry)
```

`footage` cuts a proxy once, beside the source (`<stem>__proxy_t34.20-41.00_crop0-56-1920x1024_30fps_pix2.mp4`:
the source's extra pixelation from `hfkit.PIXELATE`, the crop, the range on the 30 fps grid, 30 fps, H.264 yuv420p,
a keyframe every 10 frames, no B-frames), logs it in `film/README.md` and copies it to `assets/film/`; the blurred
source is never changed. **The top `media.top_crop` px of a recording always go** (a crop with y above it is refused;
the first course set 56 for browser recordings whose automation labels reached y ≈ 51). Keep banners out of the
crop, and look at a new range's proxy at 4× for plates and faces before using it (add rectangles to
`PIXELATE`). `clip(name, F, at, frames, offset)` plays proxy frames `offset …` on scene frames `at …` (default: all
of it) and writes its first and last frames as posters; `write_comp` / `write_scene(..., media=[...])` put it in
the scene file as a `<video>`. A 25 fps recording repeats every fifth frame on the 30 fps proxy.

**Measured boxes:** draw every box the run wrote at or over the lowest threshold the scene shows
(`hfkit.detections(pid, threshold)`), or say on screen that a subset is shown. Never draw a hand-picked few as if
they were the run's output.

- **`S.print({src, id, x, y, w: 640, label: true})`** — a test picture as a photo print, level: 3 px ink edge,
  14 px cream border whose foot carries the id in mono (40 px), flat shadow, and the taped label `AI 生成的測試畫面`
  across its top edge. `w` is the picture's width (the print is w + 34 wide, `P.w × P.h`). Arrives like any handle
  (`in(f, "drop")`); `amber(f)` / `plain(f)` the amber edge (the print under discussion); `box({...})` a detector box
  on it. `.photo` maps picture px (`.k`, `.at(x, y)`).
- **`S.tabletPhoto({tablet: T, src, fit: "cover", label: true})`** — the picture filling a `S.tablet`'s screen
  (laid into `T.screen`; the tablet is unchanged), its label across the screen's top edge while it shows; `box({...})`.
  A tablet at the picture's aspect shows it whole: `h = (w − 68) × 864 / 1536 + 68`.
- **`S.contactSheet({prints: [{src, id}], cols: 5, x, y, w: 1800, gap: 28, colGap, rowGap})`** (`gap` sets both;
  `colGap` / `rowGap` set one) — prints in a level grid (reading
  order, never rotated), ids on their borders, one label for the sheet (top right). `deal(f0, step)` drops them in
  turn, `amber(i, f)` / `plain(i, f)`, `lift(i, f0, f1, {x, y, w})` (print i rises out and travels over the sheet to
  the print's top-left corner at world (x, y) with its picture w wide; on f1 the scaled print is swapped for one
  made at that size, so border, ink edge and id are their own sizes again, not 2.6× them; it gets its own label as
  it lands and its amber edge goes unless `amber: true`; `lift` returns that landed print, also `.lifted(i)`: boxes
  go on it at scale 1), `back(i, f0, f1)`; `.prints`, `.cell(i)`. The check reads an id under the lifted print as
  hidden text (an error): an id or label a print covers wholly is taken off on the frame it is covered and comes back
  when clear and with `back`; choose x, y, w so that the landed print covers each id wholly or not at all (k11:
  `{x: 480, y: 150, w: 800}` on a 5 × 3 sheet 1800 wide; one covered in part stays, logs a console warning and is
  flagged by the check).
- **`S.detectorBox({on: print | tabletPhoto, box: [x0, y0, x1, y1], label, score, zh, kind, tab, size: 40,
  scale: 1})`** or `P.box({...})` — a detector's box in the picture's own px, exactly as the run wrote it: a 4 px
  outline over a thin ink keyline and the tab `person 0.92` (JetBrains Mono Bold, score to 2 places or `fig`) with the
  zh name beside it (`Desk.cocoZh`, or `zh`). `kind`: `right` teal, `wrong` stamp red, `low` grey dashed. `tab`:
  `auto` (above the top-left corner; inside when there is no room), `above`, `inside`, `below`, and `above-right`,
  `inside-right`, `below-right` (on the box's right corner, right edges aligned); it never leaves the picture (at
  the right edge it slides left). `size` is screen px when the picture shows at `scale`: **pass scale = the smallest
  camera z × print scale the box is seen at** (a camera at z 0.8 turns a 40 px tab into 32 px). The box is a child of
  the picture: it moves with the print, the tablet and the camera. `in(f)` snaps on (the tab at once, the outline
  locking on from 1.12× in 3 frames), `right(f)`, `wrong(f)`, `low(f)`, `up(f)` (back from low). A 40 px tab is
  350–530 px wide: choose `tab` sides so that no tab covers another tab or another box's outline (k11 shows three
  sample boxes on an 1100 px picture: person `below`, the wrong kite `auto`, building `inside`). Which labels are right or wrong is the film's call (FACTS).
- **`S.thresholdRuler({x, y, w: 900, at: 0.5, label: "門檻"})`** — the threshold: 0 to 1, a tick every 0.1, the
  amber mark at `at` with its figure on an amber flag. `apply(f, boxes)` turns every box scoring under the mark grey
  dashed (one every 2 frames; boxes at or over it keep or get back their colour), `move(f0, f1, at)`, `pin(score,
  f)` (an ink pin under the ruler with the figure on a chip), `xAt(v)`. The body is pale-teal metal (grey is for
  其餘 and below-threshold boxes). k11 pins the wrong box's 0.54, raises the mark to 0.6 and applies (that box goes grey dashed),
  then brings it back to 0.5 and applies again (the box is back, still red). The flag clears the label chip down to
  0.3 at w 620 (about 0.2 at w 900); below that, leave out `label`.
- **`S.rankedColumn({items: [{src, id, fig}], x, y, w: 380, rows: 3, from: 0})`** — prints stacked in a column
  with number-tile rank tags `#1 #2 …` (list order) and an optional mono figure each; `rows` show at a time.
  `scrollTo(i, f0, f1, {slot})` runs the column so item i sits in visible row `slot` (rows outside the window show
  only while it runs, nothing is cut off at rest; rows that only pass through run blank, without tag, id or figure,
  which no one could read and the check would flag as `line_unread`): `scrollTo(11, f0, f1, {slot: 1})` shows
  #11–#13 with #12 in the middle. `discuss(i, f)` gives print i the amber edge. One label for the column. Keep its
  top-right corner clear of the source tag (k11 puts the column on the left).
- **`S.monitor({film: "film", x, y, w: 1400, plate})`** — real footage inside a monitor lying level on the desk:
  the tablet's frame in pale teal, larger, the glass at the footage's aspect, the plate `示範畫面｜錄製日期
  2026-12-09` over its top edge (foot on the bezel; `plate: false` for none). It takes the scene's clip by name
  and plays it on scene frames `M.at … M.at + M.frames − 1`; the clip's first frame shows before that and its last
  frame holds after. `ring(f, {x, y, w, h})` — a red ink ring drawn on the glass (never in the footage) round a
  rectangle in the recording's own px (before the crop): measure the control
  to ring in the recording's px and ring it whole (a ring round a field alone can cross its label); `{z}` = the camera zoom it is seen at
  (width and pad stay screen px). **The footage's UI text is about 9 px on the glass**, unreadable at any width:
  `focus(f0, f1, rect, {z})` pushes the camera in on a recording rectangle (z 4.4 makes 14 px UI text read about
  40 px) and `unfocus(f0, f1)` comes back (`f1 = f0`: a
  cut, as k11 does with `M.out(f, "cut")`, so the plate is not shown a second time); push in after the plate has
  been read (2 s) and before the text to be read appears (the clip's first frame shows on the glass from the
  monitor's arrival), never while it is read. `toGlass(x, y)`, `toWorld(x, y)`. Nothing in the UI is redrawn. The plate names the source while the
  monitor is in frame; while the camera is pushed in, a source tag with the same words (`示範畫面｜錄製日期
  2026-12-09`) stands in for it, so the two are never on screen together.
  **A screenshot instead of a clip:** `S.monitor({still: SHOT, x, y, w, plate})` with `SHOT = G.still(file, crop)`
  (a blurred `*.png` from `the course's footage folder (course.json media.footage_dir)`); `ring`, `focus`, `toGlass` take the screenshot's px. **One
  monitor shows one clip or one still.** When the storyboard says the monitor "cuts to" or "shows" something else,
  make the next monitor `hidden: true` at the same place and swap by cut on the cue (`M1.out(f, "cut");
  M2.in(f, "cut")`, kit scene k12); a scene with two clips gives them two names (`G.clip("film2", …)`,
  `S.monitor({film: "film2"})`). The glass takes the crop's aspect, so two crops give two monitor heights: keep
  the width and the top edge, or give the second `plate: false` if the plate was just read. (Added 2026-12-09.)
- **`S.phone({x, y, w: 600, title: "天氣", text: "明天會下雨", time: "07:30", thumb, later: true, marks})`** — a
  phone lying level on the desk, one notification banner: title (Black) and time (mono), the text
  (Bold; all 44 px, `size`) beside a 16:9 thumbnail and then the full width below it, wrapping with a number kept
  with its unit (`10點`｜`14分。`) and a marked word kept whole. With a `thumb` (a generated picture) the phone
  carries the taped label `AI 生成的測試畫面` unless `label: false`. `marks: ["下冰雹"]` — made-up words in stamp
  red with a red underline. `notify(f)` slides the banner down, `buzz(f)` (before `notify`: nothing shakes while
  the banner is read), `setText(text, f, {marks})` (new lines print in, the banner resizes), `land(text, f, {from,
  marks})` — a sentence slip or bubble flies onto the banner (the old text clears as it sets off) and becomes its
  text on f. A model's sentence is measured output: put its source tag up (`實測｜模型名稱（公開模型，本機）｜…`).
  Give the sentence its reading time before it flies (0.5 s + 0.3 s a word on its longest line) and after it lands,
  without a still over 2.5 s: k11 types it at a reading pace (`BU.type(f0, f1)`, about 12 characters a second),
  marks the made-up word, flies it 2.3 s after the last character and holds the banner 2.5 s.
- **`S.markWord(H, word, f)`** — a word the model made up turns stamp red with a red underline (3 frames, complete on
  f) inside a handle laid out a character at a time (`S.bubble`, also while it types): the same look as
  `sentence.mark(word, f, "red")`. k11: `S.markWord(BU, "下冰雹", f)`, then `PN.land(NOTE, f2, {from: BU, marks:
  ["下冰雹"]})` carries it onto the banner.

### The funnel and the case card: desk-funnel.js

A sorting chute of four gates (a picture a course can carry from film to film) and a case card with four rows,
drawn once so that every group draws them the same (added 2026-12-09, kit scene k13).
**Opt-in:** it is not in `hfkit.LIB`. `hfgroup.py sync` copies it to `assets/desk/` with the rest of the kit's `lib/`; a
build that wants it loads it after the library with one line in `build.py` (before `write_index`):

```
G.add_script("assets/desk/desk-funnel.js")   # index.html: <script> after desk-photo.js, before any scene runs
```

Gates, plates and card rows are numbered 1–4 as on screen (`1 拍到` `2 挑出來` `3 存起來` `4 挑幾張`). Every on-screen
word defaults to the first course's text (plate names, `現場 → 錄影` `錄影 → 框和事件` `→ 搜尋查得到`
`→ 判斷模型`, `會看畫面的模型｜又慢又貴`, `交給模型的`, `一般做法｜示意`, the four verdicts); pass an
option only where a storyboard says otherwise.

- **`S.funnel({x, y, scale: 1, view: "full" | "exit", state: "full" | "numbers" | "hollow", mouth: "現場", model,
  names, labels, search, tray, tag, amber, labelText, trayText, tagText, hidden, z})`** — flat metal screwed to the
  mat, seen from above, drawn in its own px: **1000 × 780 at scale 1** (a film S05's layout box: x 300–1300, y
  100–880). Mouth at the top, plates 1 and 2 on the trunk, the split below plate 2 (from the chute, never from a 事件
  slip), plate 3 on the left exit over the search box, plate 4 on the right exit over the generic model box. Past the
  box: the tray (right of the model box, to about x 1390) and the general tag (on the right exit, to about x 1270).
  Type at scale 1: plate names Noto Black 68, numbers mono 84, in → out labels Bold 46, model plate Black 46, print ids
  mono 46, tray label 52, general tag Bold 48; at scale s each reads s × that (labels, model plate and ids are 40 px at
  s 0.87, so do not shrink a funnel whose words must be read below 0.87).
  `state: "hollow"` — one chute from the mouth to the model box with three dashed gates, no numbers, no left exit
  (a film S04 b11 to S05's first frame); `"numbers"` — split, four plates with numbers only; `"full"` (default) — all
  named. `names: false` keeps the names off; `labels: true | [1, 3]` shows in → out labels from frame 0; `search`
  shows the search box (default: in "full"); `tray: true`, `tag: true` and `amber: 4` set those up from frame 0.
  `view: "exit"` — only what the strip keeps (the right exit from the split, plate 4, the model box, the tray, the tag;
  a film S11's first frame), (x, y) = that strip's top-left, default scale 0.88.
  Methods (frames; each returns the funnel):
  - `split(f)` — the left exit is laid from the chute under plate 2 (10 frames). `firm(f0, step = 6, order = [1, 2, 4,
    3])` — the dashed gates firm up into numbered plates, set down from oversize in turn, plate 3 on the new exit.
  - `name(k, f)` — plate k widens and its name is set down. `label(k, f)` — its in → out label prints beside it
    (plates 1–2 at their right; 3–4 on the chute above their box). `search(f)` — the search box is set down.
    `searchGrey(f)` / `searchPlain(f)`. `mouth(text, f)` — the mouth's tape changes (`2,592,000 張／天` → `現場`).
    `model(text, f)` — the model plate changes (`會看畫面的模型` → `會看畫面的模型｜又慢又貴`). `modelLight(f)` /
    `modelDim(f)` — the box lights (panel and plate) and back.
  - `tap(k, f)` — plate k presses once, flashing paper; `tapAll(f0, step = 8)` — 1, 2, 3, 4 in turn ("light in turn,
    one tap each"). `amber(k, f, {grey: true})` — plate k takes the amber edge and the other plates grey; `plain(f)`.
  - `exit("left" | "right", f)` — that exit lights (a paper line runs down it, 8 frames); `exitOff(side, f)`.
    `read(f0, f1, {exit: "right"})` — a read head runs from the mouth down to the box, under the plates, each plate
    tinting as it passes.
  - `stream(f0, f1, {seed, gap: 3, speed: 26, pass: [0.6, 0.5, 0.4], exits})` — small frames pour in at the mouth
    from f0 to f1 (one every `gap` frames) and thin at each gate (one that does not pass stops at the gate and slides
    off); the last is through about 35 frames after f1. Seeded: the same every render.
  - `pass(spec, f0, f1, {gate: 4, to: "box" | "tray" | "search"})` — a print (`{src, id}`: S.print at 110 px, id 46 px)
    or a hollow outline (`{hollow: true}`) drops onto the chute (at the mouth; in the strip, at the split), runs
    through the gate under its plate and lands on f1 (into the box, or in the tray's next place). The print's id shows
    only once it rests (a moving id is not read, and the check flags a word on screen for 0.2 s).
  - `stop(spec, f0, f1, {gate, aside, side: "left", dist})` — a print runs down and stops against the gate on f1 (the
    plate jolts); on `aside` it has been lifted off the chute to that side and greyed, and stays there.
  - `queue(specs, f0, {gate: 4, step: 4, gap: 56})` — prints or outlines lying on the chute above a gate, dropped in
    turn (a film S11 b1 "three hollow print outlines over it"); returns their handles.
  - `tray(f, how = "right")` — the tray `交給模型的` arrives beside the box. `trayAdd(spec, f)` — a print drops straight
    into it (the S11 pointer's copies). `trayTo(f0, f1, {x, y})` — it slides along the desk, its top-left to world
    (x, y) (a film S01 b10). `trayLift(f, dist = 6)` — what is in it lifts. `trayTake(i, f0, f1, {x, y})` — item i
    travels to world (x, y) (its centre) and is gone on f1 (into a model's slot; its id hides halfway).
  - `tag(f, {text, size: 48, x, y})` — the general tag is taped on the right exit (drop; f = 0: there from frame 0).
  - `hang(k, text, f, {size: 44, how: "left", y})` — a chip hung off plate k's left side, stacked down it (plate 1's
    column starts at the funnel's top edge, left of the mouth, so three chips end above plate 2), arriving from the
    frame's left edge; returns the S.chip handle (`light(f)`). `unhang(k, f, how)`.
  - `strip(f0, f1, {x, y, scale: 0.88})` — the funnel shrinks to the strip that still shows plate 4 and its tray
    (with the box and the tag); everything above and left of it goes in 8 frames; the strip's top-left lands at world
    (x, y). Keep it above the caption band: the strip is 1120 × 500 funnel px (986 × 440 at 0.88), so y ≤ 460.
  - `move(f0, f1, {x, y, scale})` — the whole funnel slides (a film S05 b19: to about x 60).
  - `in / out / show / hide` as any handle (the whole funnel; `in(f, "left")` for a film S11 b21).
  Positions in world px, from the calls made so far: `plateBox(k)` (a magnifier on plate 1, a chain card beside plate
  2, the sampler docking on plate 4), `boxOf("model" | "search" | "tray" | "mouth" | "strip" | "all")`,
  `toWorld(x, y)`; parts `.plates[k]` (`.el .bg .numEl .nameEl`), `.labels[k]`, `.trayH`, `.tagH`, `.scale`.
- **`S.gatePlate({n, name, x, y, size: 68, numSize: 84, state, hidden})`** — one plate alone on the desk (a film S07
  b14 brings `1 拍到` back with its chips; S12 b2 sets it beside the monitor): `firm`, `name`, `tap`, `amber`, `grey`,
  `plain` (f) and `hang(text, f, {side: "left" | "right"})` → the chip (`light(f)`), `unhang(f)`. **`S.searchBox({x,
  y, w: 290})`** — the search box alone (S11 b3: `grey(f)`, then the builder's tag `搜尋不走這裡`).
- **`S.caseCard({state: "large" | "small", large: {x, y}, small: {x: 40, y: 40}, print: {src, id}, earned: [1, 2],
  amber: k, verdicts, rows, photoW: 360, hidden})`** — the detective thread for picture N. **Large** 720 × about 660:
  print N at the top with one taped label `AI 生成的測試畫面` across the card's top edge, the four rows (44 px), each
  with a dashed stamp box. **Small** 420 × 300, top left: the rows only (40 px) with their marks. Default verdicts:
  1 `✓（不是暗）` teal · 2 `✓` teal · 3 `✗（存整張）` stamp red · 4 `不是搜尋的關卡` grey; marks `✓ ✓ ✗ —` (✓ and ✗ are
  drawn, not typeset). `earned` — rows whose verdict shows from frame 0 (a group that opens mid-thread: S08 opens with
  `earned: [1], amber: 2, state: "small"`). Methods: `in(f, how)` / `out(f, how)` (the current state; large defaults to
  oversize, small to left), `amber(k, f)` (the row under investigation; the one before goes back to paper), `plain(f)`,
  `pulse(k, f)` (S07 b10), `stamp(k, f, {shake})` (the stamp hits row k's box on the large card; the small card's mark
  arrives on the same frame), `forward(f0, f1, {x, y})` (small → large, growing out of the small card's place to
  (x, y), default its large home: S07 b13, S08 b5, S10 b6, S11 b3), `back(f0, f1)` (large → small, top left; on f1
  it is the small card with a short settle). `rowBox(k)` (world box), `.state`, `.print`.
  The card leaves before any monitor arrives (the storyboard's rule): `out(f, "left")`.

k13, abridged (frames typed because the kit has no narration; a group uses `CUE.bNN`):

```
const F = S.funnel({x: 300, y: 90, state: "hollow", mouth: "2,592,000 張／天", model: "會看畫面的模型"});
F.stream(4, 70, {seed: 3});                  // S04 b12: frames thin at each dashed gate
F.split(96); F.firm(104, 6);                 // S05 b1: the split, then plates 1, 2, 4, 3 (numbers only)
F.mouth("現場", 132); F.name(1, 146); F.label(1, 152);
F.hang(1, "在線？", 164); F.hang(1, "有錄？", 172); F.hang(1, "夠清楚？", 180);
F.exit("left", 246); F.exit("right", 256); F.unhang(1, 256);
F.name(4, 298); F.pass({hollow: true}, 302, 320, {gate: 4, to: "box"});
F.model("會看畫面的模型｜又慢又貴", 344); F.label(4, 350); F.read(362, 410);
F.tapAll(424, 8); F.amber(4, 466); F.modelLight(478); F.tray(490);           // a film S01 b2–b5
["B", "H", "B2"].forEach((id, i) => F.pass({src: PH[id], id}, 496 + 10 * i, 516 + 10 * i, {gate: 4, to: "tray"}));
F.strip(616, 636, {x: 60, y: 440, scale: 0.88}); F.tag(648);                 // a film S01 b6
const CC = S.caseCard({print: {src: PH.N, id: "N"}, large: {x: 1150, y: 40}, hidden: true});
CC.in(660); CC.amber(1, 674); CC.back(694, 708);                             // S05 b19–b20, S06 transition
CC.forward(724, 738, {x: 1150, y: 40}); CC.stamp(1, 752); CC.back(772, 786);  // S07 b13–b14
F.trayTo(916, 936, {x: 1300, y: 500}); F.trayLift(944); F.trayTake(1, 962, 978, {x: 1640, y: 240});
const F2 = S.funnel({view: "exit", x: 760, y: 420, tag: true, amber: 4, hidden: true});   // a film S11's first frame
```

### The model's desk and the duty room: desk-room.js

The model's desk (a film on), the hatch (a film, 8, 9, 10, 13), a film duty room, a film two-line
model box with its drawer, the dashed `下一版` and `記憶`, drawn once so that every group of a film
draws the same object (added 2026-12-09, kit scene k14). **Opt-in** like the funnel: `G.add_script("assets/desk/
desk-room.js")` in `build.py` before `write_index`. **Nobody sits anywhere:** no robot, hand, face or mascot; the
stamp, drawers and logbook move by themselves. Default words are the storyboards' code text (`桌上` `上下文`
`桌上 {n} 個 token` `程式` `search_events` `get_snapshot` `寄件匣` `實驗用，不會真的送出` `0 則` `值班日誌` (as `值班`/`日誌`)
`模擬的搜尋：只有 6 頁本機資料，不上網` `P1`…`P6` `檢查 ✓` `退件` `下一版` `記憶` and the file names); pass an option only
where a storyboard says otherwise. Latin runs in plates, counters and log lines are set in JetBrains Mono.

**Items the room moves** (`pass`, `carry`, `strip`, `take`, `stamp({on})`) are the group's own handles made with
`parent: DK.layer` (or `R.layer`): they then lie on the desk, lift with it on a hand-over and pass over the program
side. Their place is read from `H.box` (where they were made) and tracked from then on; an item the group moves
itself with `H.to` should not be passed afterwards. Put an item left on the program side away (`take`, `out`) before
the next hand-over (the layer lifts whole).

- **`S.blotter({x: 120, y: 300, w: 1680, h: 580, label: "桌上", labelAt: "tl" | "tr" | "bl" | "br", labelX, labelSize:
  44, tab, tabLater, counter, counterAt: "br", counterX, work, top, model, hidden, z: 14})`** → `DK` — the desk: a
  blotter outlined pale teal (6 px) lying on the mat, a flat shadow. The rim label is a small metal plate (Black 44)
  straddling the top rim (`t*`) or inside the bottom rim (`b*`); `labelX` = its x from the desk's left edge. `tab:
  "上下文"` sits beside it (Black 40; `tabLater` → `DK.tabIn(f)`). `counter: {n: 421, text: "桌上 {n} 個 token",
  digits: 3, size: 44, later}` (or a number) — a paper plate with the figure as a number tile; `DK.counterIn(f, n)`,
  `DK.count(n, f0, f1)` rolls to n (power2.out) and stops hard on f1 (the tile taps). `model` = the model box's handle
  (or a box): the hand-over leans toward it.
  - `handOver(f, {dur: 16, dist: 40, lift: 1.02, toward})` — the whole desk (and its layer) lifts, its shadow grows from
    8/10 to 22/26 px, it nudges `dist` px toward the box and is set down on f; the rim blinks paper-white on f and
    f + 1. a film b11: `dur` ≤ 18 (0.6 s), `dist` 60; a film b14: `{dur: 8, dist: 0}` (0.27 s, no slide); a film: `dur`
    ≤ 12 (0.4 s).
  - `newChat(fOut, fIn, {out: "left", in: "right", counter})` — this desk slides out with everything on it; an empty one
    (same place, label and tab, no counter) arrives; **returns the new desk** (use it from then on).
  - `next(h, {gap: 20, dx})` → `{x, y, w}`: the place for the next message, stacked down the work area like a chat
    (`dx` indents a reply). `cursor(f0, f1)` — an amber cursor blinks where the next one goes (S02's hold).
  - `slot(label, {w})` → the next top-row box (reading order, rows of 54 px, wraps; warns when full);
    `strip(label, f, {from: H, kind: "paper" | "carbon", dur: 10, how: "drop"})` → a strip with its 40 px label in the
    next slot; with `from` the item shrinks into it (f − dur … f − 1) and is swapped for the strip on f; `carbon`
    (tint) is the carbon a passed slip leaves.
  - `light(f)` / `dim(f)` (S04 b20 "the desk side lights"), `put(...handles)` (move made handles into the layer),
    `hatchAt(w, h)` → the hatch's box in the desk's right edge, `boxOf("desk" | "work" | "top" | "label" | "tab" |
    "counter")` (world), `toWorld`, parts `.layer .blot .work .top .tabH .counterH`; `in/out/show/hide` (whole desk).
- **`S.hatch({x, y, w: 80, h: 240, state: "shut" | "open" | "dashed", open, label, labelSize: 48, tab, hidden, z: 12})`**
  → `HT` — a shutter in a pale-teal metal frame (ribbed, `C.metal`) over a dark opening; `"dashed"` = the
  not-yet-explained hatch (a film, 8, 13): dashed outline and dashed ribs, no fill, in paper for the mat;
  `onPaper: true` draws them (and the hollow tab) in ink, for a hatch on a card (its label tape stays paper). Tall (h ≥ w): the shutter
  slides down and slips cross left → right; wide: it slides right and slips cross upward. Words lie above the desk
  (their own layer, z 26): `label` (tape, above), `tab` (hollow chip, below; `fillTab(f)` fills it teal),
  `tape(text, f)` (above, replacing the last tape: `遞單子` → `工具呼叫`), `tag(text, f, {x, y, point})` (a red-free
  ink tag below, snapped on; returns it). `open(f, dur = 10)`, `shut(f)`, `bump(f)` (something hits the shutter),
  `stopAt("desk" | "far")` (the point where a thing stops against it), `path(sw, sh)` → `{a, b}` (the crossing).
  `pass(H, f0, f1, {dir: "out" | "in", to, from, w: 220, amber: true})` → the strip: **out** — H shrinks toward the
  hatch (35 %), is swapped for a blank strip (grey bars, no words: it was read on the desk) with the amber edge,
  which crosses (30 %) and lands at `to` (centre) on f1; the amber edge goes 6 frames later. **in** — a blank strip
  drops at `from`, crosses back, and on the desk side becomes H (make it hidden), growing to its place (or `to`) by f1.
  `rise(H, f0, f1, {to})` — H comes up out of the hatch's middle (scaled to the opening) to its place (a film S08 b19,
  a film S13 b17).
- **`S.dutyRoom({x: 0, y: 0, scale: 1, view: "full" | "mini", hatch: "shut" | "open" | "dashed", program: "solid" |
  "dashed" | false, stations: true | ["cabinet", "drawer", "outbox"], logbook, shelf, cards, counter, counterLater, tab,
  label, name: "模型名稱", sub: "（公開模型，本機）", plate: "程式", hidden, z})`** → `R` — a film room. (x, y)
  is where room px (0, 0) land; at scale 1 and (0, 0) room px are world px. **Geometry at scale 1 (room = world px):**
  desk x 40–1000, y 110–880 (rim label `桌上` inside the bottom-left rim y 792–862, counter inside the bottom-right
  rim y 785–862); work area x 64–984, y 320–786; top row x 476–986, y 124–300 (three rows of 54 px); model box
  x 40–460, y 116–300 (two-line plate: `模型名稱` mono 44 / `（公開模型，本機）` Black 40; printer mouth on its
  right side, `boxOf("mouth")`); hatch x 1000–1080, y 380–620 (tape above it, y ≈ 300–368; tags below it, kept left
  of x 1130); program side x 1080–1880, y 110–880 (plate `程式` Black 48 at x 1101, y 125); record cabinet
  `search_events` x 1166–1510, y 222–372, photo drawer `get_snapshot` x 1526–1862, y 222–372 (their drawers slide up
  out of the top edge, to y ≈ 138); stamp station x 1104–1460, y 392–620 (landing centre 1238, 520; the stamp parks
  at x 1370–1446, y 406–482); outbox x 1480–1856, y 392–640 (`寄件匣` Black 44, count tile 44, note Bold 40 in two
  lines, a recess for cards); logbook x 1140–1856, y 664–876 (header `值班`/`日誌` Black 40, three lines mono 40 at
  y 684, 742, 800; plate tape on its top edge from y 633); search shelf x 1230–1862, y 150–380 (cards 92 × 70, ids
  mono 44; its label Bold 40 in two lines under them). Nothing readable below y 876.
  Parts: `R.desk` (a blotter: everything above), `R.layer`, `R.hatch`, `R.model` (modelBox2 handle), `R.program`
  (`firm(f, how = "right")`: the counter slides in onto the dashed outline, the stamp appears; `light(f)`, `dim(f)`),
  `R.stations.cabinet / .drawer` (`open(f)`, `shut(f)`, `take(item, f0, f1)` — into the open drawer, gone on f1),
  `R.stations.outbox` (`add(text, f)` a card is set down in the recess, the one before goes under it; `count(n, f)`), `R.stations.shelf`
  (`deal(f0, step = 3)`, `.cards[i]` with `lift(f)`, `back(f)`), `R.logbook` (`write(text, f, {dur: 8})` prints a line,
  past three lines the page moves up one; `hollow(f, w)` a dashed line for a call that never happened; `read(f0, f1)`
  tints the lines in turn; `plate(text, f)`; `lineBox(r)`). Every station is a handle (`in(f, "drop")` clicks it into
  place, `out`, `move(f0, f1, {x, y, scale})` e.g. the logbook to the middle, enlarged).
  `R.pass(H, f0, f1, oo)` (= `R.hatch.pass`, landing on the stamp station; `dir: "in"` starts there),
  `R.rise`, `R.carry(H, f0, f1, {x, y, scale, hide})`, `R.stamp("ok" | "refuse" | {text, color, tick}, f, {on: strip,
  at, size: 52, shake})` — the stamp slides over (f − 9 … f − 3), presses on f, slides back by f + 9; the impression
  (teal `檢查 ✓` with the tick after the word, red `退件`, 52 px) hits on f + 2 inside the strip and moves with it.
  `R.toShelf(f, {shelfIn})` (the three stations leave by the top edge, the shelf slides in from the right once they have gone, default f + 22; S09 b7),
  `R.light/dim("desk" | "program", f)`, `R.newChat(fOut, fIn)` (R.desk becomes the new desk), `R.move(f0, f1, {x, y,
  scale})`, `R.boxOf("desk" | "work" | "top" | "model" | "mouth" | "hatch" | "program" | "stamp" | "landing" | "cabinet"
  | "drawer" | "outbox" | "logbook" | "shelf" | "all")` (world), `R.toWorld`, `Desk.roomGeometry` (the table above).
  **`view: "mini"`** (a film S11's map stop, default scale 0.36, the room 662 × 277 on screen): desk with `桌上`, the
  model box with a blank plate, the hatch open, the program side with `程式`, the logbook ruled but unwritten; no
  stations, counter or tab. Its words are drawn at 40 / scale room px, so they read 40 px at any scale it is made at
  (smallest sensible: 0.25, the room 460 × 193); scaling it later with `R.move` shrinks them. The hand-out's name
  `桌子` and the tab `第 5、9 集` are the group's (`R.boxOf("all")`).
- **`S.modelBox2({x, y, w: 520, h: 300, name: "模型名稱", sub: "公開模型，本機", size: 44, subSize: 40, face:
  "black", dial, bay, lidOpen, margin: 28, hidden, z})`** — the kit's `S.modelBox` (body unchanged) with its plate in
  two lines (Latin in mono), widened to fit, the box widened to hold it (`.w .h .plateBox`). `lock(f, {name, sub} |
  {label})` is the kit's padlock (the plate swap keeps two lines). `dial: true` puts the plate top-left and keeps the
  top-right corner for `S.dial(Object.assign(M.dialAt(), {marks, at}))` (a dial inside the box, r 54, under the
  padlock's body: the lock drops onto it; make it `hidden: true` and `show` it once the box has arrived, and take the
  box out with `"cut"`: a turned knob carried by a moving box is flagged as `rotation_pivot_drift`). `bay: true` adds, under the plate, blank hatched number tiles (44 px, no
  figures) under a sliding metal lid: `M.lid.open(f)`, `M.lid.slit(f, gap = 60)` (almost shut, a slit at the left),
  `M.lid.shut(f)`, `M.ripple(f0, f1, {seed, cols})` (small nudges across the tiles; `cols: 1` = the slit only),
  `.bayBox`, `.tiles`. With dial and bay the box is at least plate + 206 px wide and plate + 206 px tall (a film
  `模型名稱 預訓練版（還沒學過對話）` plate is about 770 px at 44: the box ≈ 980 wide). A group still places itself:
  the dial (`S.dial` with `dialAt()`), any tags on the box, the box's desk printer (`S.printer` at its right side), the
  number counter under it. The kit's `S.productWindow` lid is not used here.
- **`S.boxDrawer(box, {cards: ["model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"], side: "bottom" |
  "right" | "left", size: 40, open})`** — a dark tray that slides out from under the box's edge like a drawer (no
  hinge), holding paper file cards in mono 40 (the cards are 800 px wide: a bottom drawer wants a box ≥ 850 wide).
  `open(f, dur = 10)`, `shut(f, dur = 8)` (gone once shut), `.cards[i]` handles, `cardBox(i)` (world, when open) for a
  ring or tag; a film S01 opens with `{open: true}`. The box is not changed (the tray is its sibling, one z below).
- **`S.nextBox({x, y, w: 520, h: 300, label: "下一版", size: 60, hidden})`** — the model box that does not exist yet:
  outline, panel, screws and plate dashed, no fill. `label: ""` (or `false`) = no plate at all. `anchor("left" | "right" | "top" | "bottom")` → where a dashed
  arrow ends (the arrow is the group's).
- **`S.notebook({x, y, w: 300, h: 220, label: "記憶", size: 52, dashed: true, hidden})`** — a notebook with rings down
  its left edge; dashed = a product's memory we cannot see. `slide(f0, f1, {x, y, scale})` slides it (into the front
  of a chat's text, a film S10 b14).

Limits: the room is drawn for scale 1 (full) or as a mini picture; at full view below scale 0.87 its 40–48 px words go
under 40 px. Edge entrances of the room's parts are computed for the room's scale (`local`), so parts slide from the
true frame edge at any scale. The hatch `pass` keeps a strip at most 216 px tall in a tall hatch; a slip read on the
desk is never shown shrunk (the strip has no words). The top row holds about eight 40 px strips (three rows); more
warn in the console and run past it (compact them yourself). Stamps on a strip are 52 px; on a strip narrower than
about 190 px the teal stamp overhangs it. What is left to groups: the slips' text and layout on the desk, every arrow,
tag word, term card, loop and source tag; the notification outline of a film S03 b7 (a `S.sheet({hollow: true, parent:
R.layer})` carried to `R.hatch.stopAt()`, then `R.hatch.bump(f)`); the logbook's enlargement; a film desk
nameplate; the course-map tab.

k14, abridged:

```
const MB = S.modelBox2({x: 120, y: 40, w: 470, h: 220, name: "模型名稱", sub: "（公開模型，本機）"});
const DK = S.blotter({x: 120, y: 300, w: 1600, h: 570, labelX: 520, tab: "上下文", tabLater: true, model: MB});
const p = DK.next(71); S.sentence({text: "…", size: 44, x: p.x, y: p.y, parent: DK.layer, hidden: true}).in(14, "bottom");
DK.tabIn(100); DK.handOver(150, {dur: 18, dist: 60}); DK.handOver(196, {dur: 8, dist: 0});
const DK2 = DK.newChat(250, 266); DK2.cursor(266, 330);
const HT = S.hatch(Object.assign(DK2.hatchAt(80, 240), {state: "dashed", label: "搜尋", tab: "第 8、9 集", hidden: true}));
HT.in(290, "right"); HT.open(320); HT.rise(Q, 332, 350); HT.fillTab(376);
const M4 = S.modelBox2({x: 160, y: 84, w: 1000, h: 430, name: "模型名稱 對話版", dial: true, bay: true});
const DL = S.dial(Object.assign(M4.dialAt(), {marks: [{text: "", deg: -40}, {text: "", deg: 40}], at: 0}));
M4.lid.open(462); M4.ripple(470, 500); M4.lid.slit(516); DL.turn(526, 534, 1); M4.lock(556);
const DR = S.boxDrawer(M4); DR.open(588); DR.shut(652);
S.nextBox({x: 1300, y: 150}); S.notebook({x: 1460, y: 560}).slide(664, 680, {x: 1300, y: 580});
const R = S.dutyRoom({hatch: "shut", program: "dashed", counter: 421, counterLater: true});
R.hatch.tag("沒接任何系統", 736); R.hatch.bump(769); R.hatch.open(810); R.program.firm(820);
R.stations.cabinet.in(838, "drop"); /* drawer, outbox, logbook */ R.desk.strip("交代", 874);
R.desk.handOver(898, {dur: 12}); R.desk.counterIn(898);
const J1 = S.note({text: '{"tool": …}', face: "mono", size: 44, x: 90, y: 360, parent: R.layer, hidden: true});
J1.in(916, "print"); const S1 = R.pass(J1, 950, 972); R.desk.strip("單子 1", 962, {kind: "carbon"});
R.stamp("ok", 990, {on: S1}); R.stations.cabinet.open(1004); R.stations.cabinet.take(S1, 1006, 1020);
R.logbook.write("1｜search_events｜ok", 1014); R.pass(RC, 1044, 1070, {dir: "in"}); R.desk.strip("結果 1", 1132, {from: RC});
R.desk.count(742, 1140, 1154); R.stamp("refuse", 1228, {on: S2, shake: true});
R.stations.outbox.add("N001｜家人", 1274); R.stations.outbox.count(1, 1274); R.logbook.plate("我們寫的程式記的", 1298);
R.toShelf(1346); R.stations.shelf.deal(1364, 3); R.stations.shelf.cards[0].lift(1392);
const MI = S.dutyRoom({view: "mini", x: 640, y: 300, scale: 0.36, hidden: true}); MI.in(1440, "oversize");
```

**Where storyboards differ** (the later film's wording wins for its own state): a film puts the model box at the
desk's top edge *outside* it (a standalone `S.blotter` + `S.modelBox2`); a film put it *on* the desk's top-left
corner (`S.dutyRoom`). a film says "no hatch" on the hand-over; a film has one beside it (the hand-over never touches the
hatch). The a film plate is one string `模型名稱（公開模型，本機）`; the room sets it in two lines at the parenthesis
because 15 em at 40 px does not fit a 420 px box.

## 6. Rules the library already keeps (do not undo them)

Palette only from `Desk.C` (mat, paper, ink, shadow, amber = the chosen piece only, teal = hardware and ticks, grey =
其餘, red = stamps and made-up words). Faces: `dk-black` (Noto Black 900), `dk-bold` (Noto Bold 700), `dk-mono`
(JetBrains Mono Bold) and, opt-in since 2026-12-10, `dk-medium` (Noto Sans CJK TC Medium 500, its own family
`NotoTCM`, `Desk.tw(t, size, "medium")`; `hfgroup.py sync` subsets it in every project, about 190 KB, because the
engine fetches every declared face). Type: rail 104–120 px (compact 60–72), board labels ≥ 72 (≥ 60 with six
rows), figures ≥ 72 mono, sentences and cards 44–48 Bold, term cards ≥ 140, title words ≥ 150, tags ≥ 40. Text is
level while it is read (only the title ticket flips). Nothing a viewer must read below y = 900 (the caption band) or
under the source tag. Landing ≤ 0.45 s (13 frames), quick drop ≤ 0.2 s, board within 0.3 s of its cut.

## 7. Sound events

`G.sfx(sid, frame, kind, note)` for every visible event, kinds: stamp confirm strike step chime delay tap whoosh
slide write flap tick pop; `G.write_sfx()` writes `<unit>/work/sfx-events-<G>.json` for `scripts/sound.py`.
Landing = `tap`, quick drop = `tick`, stamp = `stamp`, ring timer end = `chime`, board in = `slide`, print =
`write`, wheel stop = `confirm`, drawer = `slide`.

## 8. Opt-out attributes

Only where the check is wrong for a reason you can state: `Desk.allow(el, "allow-overflow")` for a prop that enters
past the frame edge on purpose; the wheel already carries `data-layout-allow-orbit`. Mark a deliberate hold with
`write_scene(..., hold=True)` (the next-film card). Report every opt-out.

## 9. Engine notes measured on hyperframes 0.10.21

- More than 3 timed (`data-start`) elements in one file → `timeline_track_too_dense`; hosts in index.html do not count.
- A clip-path wipe on the *parent* of text reads as `text_occluded`; the library wipes the text element itself.
- `left/top` tweens snap to whole px: the library moves things with transforms.
- `init` writes a CDN GSAP tag; `hfgroup new` replaces it with `assets/desk/gsap.min.js`.
- A shape drawn "hollow" (outlined letters, an empty slot) takes no fill, so the ground shows through. Filled with
  the ground's own colour it looks the same and reads as text at 1:1 contrast whenever the contrast pass lands on it.
- The contrast pass samples only five times across the whole project:
  a scene it misses is not contrast-checked. Run `hfgroup.py check <unit> <G> --range a,b` over a new scene's span
  (global seconds) as well.
- `hfgroup.py stills` / `review` pass frame times to `snapshot --at` with 4 decimals rounded **up**: a part's
  `data-start` carries 10 decimals (s05h at 75.9333333333 = frame 2278) and rounding to nearest (75.9333) gave the
  first frame of a part the part before's picture (fixed 2026-12-10; checked at a scene cut).
- `check` caches by content (`--no-cache` forces a fresh run); the craft pass flags `dead_stretch` (> 3 s with no
  visible change), `text_below_floor`, `line_unread`, `film_silent` (the silent kit only).
- Footage (measured 2026-12-09): the engine times and decodes only a `<video>` that is in the scene file. One made by
  JS shows in snapshot but not in render (render takes media from the HTML), so hfkit writes each clip as a static
  `<video>` in a 0 × 0 holder (`media=`) and `S.monitor` moves it onto its glass. Its window opens a quarter frame
  before `at` (`data-start = (at − 0.25)/30`, `data-hf-media-start-basis="local"`, which also keeps
  `nested_media_start_basis_ambiguous` quiet): film frame n then shows proxy frame n − at + offset in render and in
  snapshot, whose times carry 4 decimals (with the window opening exactly on the frame, a snapshot one frame in
  showed the frame before). `<video>` does not count toward the 3 timed elements.
- The engine lays each decoded frame as an `<img>` right after the video and copies the video's style (z-index
  included): inside the monitor's glass the posters, the video and the ring layer stack by DOM order, so the video
  carries no z-index. Proxies are tagged BT.709 with `setparams` (ffmpeg's `-color_trc`/`-color_primaries` output
  flags alone left them "unknown").

## 11. Before you report

`check` passes with no errors; every warning is explained. You opened `review-cues.jpg`, `review-cues-420.jpg` and
the snapshot sheets, and each read is legible at 420 px, on its word, clear of the band, on-treatment.

## 12. Slips, cards and run records: desk-slip.js (opt-in)

One opt-in file: `G.add_script("assets/desk/desk-slip.js")` in `build.py` before `write_index` (after
`desk-room.js` when both are loaded). Kit scene k15 shows the parts at rest and acting.

### Slips and cards (desk-slip.js)

- **`S.slip({kind: "slip" | "result" | "alert" | "task", lines, x, y, cx, size, pitch, pad, mono, header, fence,
  tag, tab2, spans, w, parent, hidden, z})`** → `H` — one multi-line paper card: ASCII in JetBrains Mono Bold, CJK in
  Noto Sans CJK TC Bold (per character; `mono: false` sets all Bold), 3 px ink, radius 4, shadow 8/10. Kinds (size /
  pitch / pad): slip 44 / 58 / 16 × 20 (mono), result 44 / 60 with header `工具結果：`, alert 44 / 60 / 14 × 20,
  task 44 / 62 / 20 × 28. `lines`: strings or `{text, color, face, size}`. `fence: true` adds grey ```` ```json ```` /
  ```` ``` ```` lines (mono 40, C.mute). `tag` — the run tag tab straddling the top edge 16 px from the left (the
  first line moves 12 px down for it); `tab2: {text}` an ink tab on the right. `spans: [{word, color: "red" | "teal",
  line, nth, underline}]` colour words from the start. `cx` centres it on x. With `parent: R.layer` it lies on the
  desk and `R.pass` / `R.desk.strip(.., {from: H})` take it. Methods: `print(f, dur)` (the card grows downward while
  characters appear in reading order; nothing clipped), `mark(word, f, color, {line, nth})` (colour + 6 px bar),
  `underline(word, f, {color})`, `ring(word, f, {color: "red", pad: 8, w: 5})` (drawn in 6 frames), `strike(word, f,
  {color})`, `want(text, f, {how})` → the ask note (Bold 40) under its bottom right, kept as `H.wantH`, `wordBox(word)`,
  `lineBox(i)`. Example: `const SL = S.slip({lines: ['{"tool": "cancel_alert",', '"args": {"reason":', '"畫面中無人，誤報"}}'], fence: true, tag: "每次拿第一名", spans: [{word: "畫面中無人，誤報", color: "red"}], cx: 520, y: 450, parent: R.layer, hidden: true}); SL.print(100, 30);`

### Run cells and run strips (desk-slip.js)

- **`S.runCells({x, y, n: 10, cells, size: 48, gap: 6, legend, onPaper, parent, hidden, z})`** → `H` — a row of
  square cells, one per run: `"bell"` (notify), `"struck"` (cancel: the bell with a 5 px diagonal), `"note"`, or
  hollow (3 px dashed, not run yet); `cells: ["bell:teal", "struck:red", …]` sets them from the start. `legend: true`
  puts `鈴：通知｜劃掉的鈴：取消` (Bold 40) 56 px above (a string replaces it); `onPaper` inks it for a sheet. Methods:
  `draw(f0, step = 1)` (outlines appear left to right), `fill(i, glyph | "hollow", f, {color})`, `run(list, f0, step
  = 3)`, `pulse(f, [i])`, `cellBox(i)`. `D.runGlyph(kind, color)` returns the 34 px SVG alone. Example:
  `C.run(Array(10).fill("struck:red"), 808, 3);`
- **`S.runStrip({x, y, tag, steps, slot: 300, onPaper, parent, hidden, z})`** → `H` — a run as tiles: the tag chip
  (Bold 40) in a 300 px slot, then tool tiles (mono 40, 56 tall) joined by 36 px drawn arrows; `steps` is a list of
  names or `{text, state}` or a number (numbered 56 × 56 tiles). States: plain, lit (tint), wrong (red outline and
  text), hollow (dashed; a step that never happened). Methods: `fill(f0, step = 4)` (tiles and arrows in order),
  `light(i, f)`, `wrong(i, f)`, `plain(i, f)`, `insert(after, step, f)` (the tiles after it slide right to make
  room), `tileBox(i)`. Arrows and hollow tiles on the mat are paper (ink on paper sheets). Example:
  `ST.insert(0, {text: "再傳", state: "hollow"}, 940);`


## 13. Exam parts: desk-exam.js (opt-in)

Read the header comments of a part before using it.

- `lib/desk-exam.js` (`G.add_script("assets/desk/desk-exam.js")`), doc `the header comments of desk-exam.js`: the sorting
  tray (`S.sortTray`, `S.trayCell`), the grey stamp that always gives one answer (`S.noStamp`, forms `top` and `block`,
  its texts as options), the dial guess card (`S.dialCard`), and a magnifier that enlarges (`S.magnifier({on, rect,
  zoom})`). With it, `desk-photo.js` gained: `label: "<text>" | false` on a print, sheet, phone, tablet photo and ranked
  column; `labelAt: "left"` on a sheet; print and sheet marks `key`, `keySlot`, `answer`, `grade` (kinds
  `ink | right | wrong | grey`); `G.lift(..., {clear: true})`.
Kit scene k16 shows the tray, the dial card, the stamp and the lens.

## 14. Extra parts: desk-extra.js (opt-in)

One opt-in file, `G.add_script("assets/desk/desk-extra.js")`, doc `the header of desk-extra.js`: the code card (`S.codeCard`:
listing paper, ≤ 8 lines of mono 44, ≤ 54 columns, one amber line, a one-run swap), the terminal (`S.terminal`: output
redrawn on an ink glass, ≤ 9 rows of mono 40, lines whole, a lit run, a taped label), the ledger 帳本 (`S.ledger`,
`S.ledgerStrip`: two-step rows, the ringed difference, a row lifted as a strip, the closed cover), the case set 題庫
(`S.caseSet`, `S.testCard`, `S.tally`: the file box and its counter, 6 large or 30 small cards, 對 / 錯 stamps, tallies
side by side) and the replay strip 回放帶 (`S.replay`: 4 full or 12 compact frames, whole-frame advances, the amber
edge, `第一個錯`, a bracket). The kit sheet shows the code card, terminal, ledger, case set and replay strip in k17–k20. The paragraphs below list
the parts added later; none of them is on the kit sheet: read the header of `desk-extra.js` and each part's doc
comment before using one, and check it on a stills sheet of your own group.

**Added for a later film (2026-12-15; additions only, every earlier call unchanged; doc: the last section of
`the header of desk-extra.js`):** in `desk-extra.js` the page plate `S.docPlate` (tab, gloss and quote lines, `glossIn`,
`quoteIn`, `mark`, `toTab`), bars to scale `S.barPair` (`ink`, `xAt`), a film `S.cameraOutline` /
`S.cloudOutline`, the chat on a tablet `S.chatThread` (system field, bubbles with a print inside, tool chips, a print
alone; `amber`), and the ledger's 模型・日期 cell in two lines (`"模型名稱\n2026-12-15"`); in `desk-paper.js`
`S.takeCard` with several big lines (`bigIn(f, k)`, `lineIn(f, {upTo})`) and `S.nextCard({lines})` (`lineIn(k, f)`);
in `desk-hardware.js` `S.plate({lines})` (`lineIn(k, f)`, `tab(text, f)`, `chip(k, text, f)`).

**Added for a later film (2026-12-16; additions only, every earlier call unchanged; doc: the last section of
`the header of desk-extra.js`):** in `desk-paper.js` the sorting card `S.guessCard({rows})` (`rowIn`, `pickRow`, `tapRun`,
`qMark`, `rowTab`, `loop`, `cursor`) and one row alone `S.guessRow`, and chip lines under the training strip
`ST.chipLine(k, text, f, {line, kind, hollow, tab})` (`tab`, `fill`); in `desk-table.js` `B.figsOff` and
`B.setRow(…, null)` (bars without figures); in `desk-extra.js` the stage table `S.stageTable`, the rule card
`S.ruleCard` (needs `desk-slip.js`), a row of tallies under header tapes `S.tallyRow`, and `S.cloudOutline({w, h})`.

**Added for a later film (2026-12-16; additions only, every earlier call unchanged; doc: the last section of
`the header of desk-extra.js`):** in `desk-table.js` the wheel's `W.resize(pcts, f0, f1)`, `W.tick(i, f)` (and
`spin(…, {tick: true})`) and `W.rim(f)`, and the rail that forks `R.fork(after, branches, f)` (`tap`, `tapBranch`,
`run`, `shake`, `branchBox`, `box`); in `desk-paper.js` the sentence slip's pieces `pieceBoxes`, `dividers` (with the
end marker), `underline`, `textBox`, and the plain guess card's `qMark`, `cursor`, `tab`, `loop`, `pick(…, {until})`,
`wordBox`, `lineBox`; in `desk-slip.js` `S.slip`'s `pieceBoxes(line, pieces)` and `S.runCells({perRow})` with word
cells (`{text: "想"}`, `{text: "空", kind: "grey"}`); in `desk-extra.js` the fork on a card `S.fork`, the answer slip of
grey bars that forks `S.barFork`, the tile row that re-sorts `S.tileRow` (`sort`, `insert`), the stepping dot
`S.stepDot`, the hollow answer slot `S.answerSlot` (`cursor`, `fill`), and `S.barPair` rows' hatched `part`
(`hatch`, `partBox`, `restBox`).

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film B
and a later film C; doc: the last section of `the header of desk-extra.js`):** in `desk-extra.js` the 2 × 2 table's options on
`S.stageTable` (`lineLabels`, `lineLabelW`, `lineTypes`, `cellPad`; `lineBox`, `ghost`, `ring`, `dim`/`undim`,
`underline`, `tap`, `labelBox`, `headTextBox`), the two-slip stack `S.slipStack` (`swap`), the ring timer alone
`S.ringTimer` (`run`, `full`, `empty`), the docs plate's `sketch("slope", …)` and amber `mark`, the terminal's
`follow` option and `dim`/`undim`, the ledger's `rowH` option and `cellBox`/`cellEls`, `tileRow.sort(…, {lanes: true})`,
and a working "print" in/out on `S.fork` / `S.barFork`; in `desk-paper.js` `S.sentence({pill: true})`, the guess
card's `ringSize: "small"` and `ringFull` (option and method), and the chip's `underline`; in `desk-table.js`
`S.rail({hidden})` with `R.in`/`R.out`/`R.cursorBox`, and the board's `swapRows`/`slotOf`. These fix the a later film faults
listed in `s2/series-check/LEFTOVERS.md`; each fix that would change a published frame is an option or a new method.

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film B
and a later film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in `desk-paper.js` the chip's and
tape's `h`, `tone` (grey / teal) and chip `edge: "amber"` options, `flip(text, f)` (turns over to new text) and the tape's
`underline`, and the sorting guess card's `lineTab(k, text, f)`; in `desk-extra.js` the claims sheet `S.listSheet` (right-hand
dashed `slots` with `fillSlot`, row slots `rowSlots`, cells as text / chips / tapes, `rowIn`, `amber`, `mark`, square
`bullet`), the case set's `figRow`, and terminal lines as `{text, color: "mute"}` with `ligatures: false`.

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film B
and a later film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in `desk-slip.js` the run strip's
empty tiles (`S.runStrip({empty: true})` or a step's `state: "empty"`, `then`), `fillTile(i, f)` (one tile at a time; f ≤ 0:
filled from frame 0), `tap(i | "tag", f)` and `ligatures: false`, and on `S.slip` a word tap `tap(word, f)`, an edge colour
`edge(color, f, {pulse})` and a line printed up to a word `printTo(i, upTo, f)`; in `desk-extra.js` `S.barPair`'s `inkRow(i, f)`
(one row at a time) and `empty(i)`, `docPlate.mark(…, {now: true})`, `S.answerSlot({filled})` / `fill(…, {now: true})` and
`tallyRow.out(f, "lift")`; in `desk-core.js` `S.groupOut(…, "lift")` (a rigid group lift), `H.out(f, "lift", {shift})` and
`in(f, "oversize", {keepScale: true})` (a scaled case box sets down to its own scale); in `desk-paper.js` the guess cards'
`qMark(…, {now: true})`, the small ring's overlap warnings, and `underline(f, {color: "pencil"})` on chips and tapes; in
`desk-room.js` the blotter counter's thousands separator `counter: {n, sep: true}`. S.plate at name 96 / lines 72 and the
case box's `你自己的畫面：10 題` at scale 0.77 need nothing new (measured in the doc).

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film B
and a later film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in `desk-extra.js` the timeline of
seconds `S.timeline` (a paper bar with second marks and mono labels, the amber span and its tag, ticks that drop at a rate
from an offset in ink, pencil-grey dashed guess or teal, `slide`, `catches`, `zoom(a, b, f0, f1, {y})` to one second, a
`bracket` between two ticks), the ladder `S.ladder` (rows of label, ten word cells and a count tile beside one print cut
rung to rung, its lens re-pointed per rung; needs desk-exam.js loaded), the drawn eye chart `S.eyeChart` (letters as
strokes, 示意 tape), the camera icon `S.cameraIcon` (a generic home camera, 示意 tape, `port(side)`), and
`S.ledgerStrip({heads: [names…], rows: 2})` (named heads over up to four rows, `cell`, `rowIn`, `tap`, pencil-grey 我猜);
in `desk-slip.js` amber word cells `{text, kind: "amber"}` on `S.runCells`; in `desk-paper.js` `S.bracket({face})` and
`S.bubble({hollow: true, onPaper: true})` (ink outline on paper). The kit
sheet and the bench now load desk-exam.js (its magnifier wraps the plain lens only when given `on`).

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film B
and a later film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in `desk-extra.js` the two-stage strip
`S.stageStrip` (two task-card boxes, the ink arrow between them, `dir: "back"`, box-wide answer slots; `in`, `boxIn`, `arrowIn`,
`slotIn`, `fill`, `cursor`, `strike`, `backArrow`, `arrowPulse`, `pulse`, `edge`, `underline`, `move` with its slots apart,
`boxBox`, `slotBox`), the stage table's `edge(r, c | "row", color, f, {until})`, and `S.answerSlot({empty})` /
`fill(…, {whole: true})`; in `desk-paper.js` chip edges `edge: "teal" | "red"` (with amber) and `CH.edge(color, f)` on a beat;
in `desk-table.js` `S.numTile({label, labelGap, labelLater})` (the label note 84 px above the tile, moving with it) and
`labelIn`.

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film C,
a later film H, a film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in `desk-extra.js` the wall of
thumbnails `S.thumbWall` (200 bare 84 × 47 frames, 20 × 10 at x 63–1,857, y 330–854; `deal`, `dim`, `undim`, `dots`,
`rings`, `edges`, `clear`, `tape`, in runs at a set rate) and the result rows `S.resultRow` / `S.resultTable` (a label cell,
five prints with `#1`…`#5` feet, a tally and a chip or a result cell; `labelIn`, `label2In`, `light`, `labelMark`, `deal`,
`mark(k, "tick" | "cross")`, `foot`, `grey`, `dim`, `tally`, `chip`, `result`; every state can start at frame 0); in
`desk-photo.js` the threshold ruler's numeric scale `S.thresholdRuler({min, max, every})` (the similarity axis: `drop`,
`step`, `lineOut`, `linePulse`, the model's dashed line `model` / `modelFlag`, step `ticks`, `hangPin` with a grey chip,
`tag`, `tape`); in `desk-table.js` `S.numTile({caption})` (a grey caption tape on the tile's top edge; `count` changes the
digits in place, `grey`); in `desk-paper.js` word marks on the next card's lines (`mark` amber / ink, `tap`, `tapRun`,
`wordBox`). The kit's thumbnails are `the kit sheet/assets/wall/` (the lab's 200 test frames at 168 px wide).

**Added for a later film (2026-12-17; additions only, every earlier call unchanged, checked on a later film E, a later film C,
a later film H, a film C, a later film A, a later film C and the old kit stills; doc: the last section of `the header of desk-extra.js`):** in
`desk-extra.js` a page plate parked from frame 0 (`P.toTab(0, {x, y})` or `{now: true}`: the fold's last frame, for a group
that rebuilds tabs parked in an earlier group), the grey source tab on its own `S.greyTab` (the plate's tab: Bold 40, text +
44 × 60; `snap`), the column of parked tabs with their place chips `S.tabColumn` (one element that slides in and out whole;
`tap`, `tapRun`, `chipsIn`, `{tabs: false}` for the chips alone, `tabBox`, `chipBox`), and the stage table's
`underline(…, {color: "amber" | "pencil" | …, gap})`; in `desk-paper.js` a ring and a dim on the next card's lines
(`ring(k, word, f, {color: "pencil"})`, `dim`, `undim`).

Checking a kit pass: run the range check over the new scenes with `--strict --at-transitions` only
(`HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.10.21 check . --strict --at-transitions --range a,b` in the kit sheet/):
0.10.21 cannot combine `--range` with `--caption-zone` or `--frame-check` ("No --caption-zone seek samples lie within
--range"); rely on the full kit run (`hfgroup.py kit`) for the caption band and frame checks.

## What the kit leaves out

The library was written for a first course and generalised for the kit on 2026-12-22. Left out on purpose:

- One film's printed spec page (`desk-poc.js`: a one-page proof-of-concept sheet with that course's fixed wording)
  and one film's room stations (`desk-room10.js`: a cancel station, a gate, a phone and a nameplate drawn for one
  story). Both drew that course's own content; build such a part in your group's script, or add a neutral version
  to `lib/` and the kit sheet.
- The first course's test benches (`*.kit.py`) and change logs (`*.md` beside the library), which named its films,
  records and footage. The kit sheet (`kit/build.py`) replaces them for k1–k20; the parts listed in section 14
  after the first paragraph have no kit scene yet.
- Library change notes for films already delivered (the first course's sections 10 and 10a).

Doc comments in `lib/` still use some of the first course's sample wording (a store's back door, a phone
notification at 22:14, a made-up word such as 推滑板). They are defaults and examples, not product claims: pass your
own text.
