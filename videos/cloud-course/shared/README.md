# 波波線 shared library — conventions for group builders

Everything a scene of the cloud course needs that is not specific to one scene. It implements
`../TREATMENT.md` (palette roles, type roles, the cast, status grammar, motion language). Group
builders **use it and never edit it**: if something is missing or wrong, report it to the main
session; put scene-specific drawing and logic in your group's own `build.py`.

Proof that it works: the kit sheet (`shared/kit/`, every component at rest, one family per page)
and the worked example `ch01/hf/A/build.py` (S01–S03).

## Folders

```
videos/cloud-course/
  shared/lib/      bobo.css, bobo-core.js, bobo-art.js, bobo-cast.js, gsap.min.js  → copied to <group>/assets/bobo/
  shared/py/       hfkit.py (imported by every build.py), build_template.py (starter build.py)
  shared/kit/      kit-sheet HyperFrames project (build.py + generated files)
  scripts/         timeline.py (the clock; do not touch), hfgroup.py (create/build/check/review/render/stills)
  chNN/hf/<G>/     one HyperFrames project per group: build.py, handoff.json, index.html, compositions/*.html (generated),
                   assets/ (bobo copy, subset fonts, narration slice), review/ (check.json + review sheets), stills/
  chNN/renders/    <G>-draft.mp4
  chNN/work/       sfx-events-<G>.json (yours); everything else in work/ is read-only
```

## Commands (pinned engine `hyperframes@0.9.41`, always with `HYPERFRAMES_SKIP_SKILLS=1`; hfgroup does this)

```bash
PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
cd /Users/novalien0424/Projects/Generate_Video/videos/cloud-course
$PY scripts/hfgroup.py new    ch01 B             # pinned `init` in an empty ch01/hf/B, BRIEF.md link, starter build.py
$PY scripts/hfgroup.py build  ch01 B             # run build.py, copy shared/lib, cut the narration slice, subset fonts
$PY scripts/hfgroup.py check  ch01 B             # check --strict --at-transitions --frame-check --caption-zone <thin band>
$PY scripts/hfgroup.py review ch01 B             # snapshot --review → ch01/hf/B/review/review-*.jpg
$PY scripts/hfgroup.py render ch01 B             # render . --quality draft --fps 30 → ch01/renders/B-draft.mp4 + frame count
$PY scripts/hfgroup.py stills ch01 B 0,240,900   # group frames → ch01/hf/B/stills/B-fNNNN.png, 1280 wide, BT.709-correct
$PY scripts/hfgroup.py kit                       # rebuild + check + review the kit sheet
# one-off looks while iterating (seconds = group frame / 30):
( cd ch01/hf/B && HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@0.9.41 snapshot . --at 1.5,4.2 --no-end -o /tmp/x )
```

`check` takes ~2 min for a 60 s group, `review` ~1 min; the 59 s group A draft rendered in 85 s (5 workers).
There is no caption band in this course (soft subtitles only), so `--caption-zone` gets a 3 % strip at
the very bottom: it only catches text hugging the edge.

## How a group build works

`build.py` (start from the template) imports `hfkit`, builds one JS string per scene and writes:

```python
G = hfkit.Group("ch01", "B")        # timeline.json + cues.json for this group
sc = G.scene("S04")
sc.cue(7)                            # scene-local frame of beat 7 (cues.json frame_local)
sc.word("重算")                      # scene-local frame where those words begin (character times)
sc.speech_end, sc.dur                # frames
G.write_scene("s04", "S04", js)      # compositions/s04.html; CUE = {b01: …} is injected for you
G.write_scene("s04b", "S04", js2, start=G.scene("S04").start + 300, dur=485)   # a part of a scene:
                                     #   its CUE is shifted to the part's clock; subtract 300 from sc.word() frames yourself
G.write_index("第 1 集 · group B")  # hosts + <audio id="narration" src="assets/narration.wav">
G.sfx("S04", sc.cue(7), "stamp", "重算 stamped on 小單"); G.write_sfx()
G.write_handoff({...})               # what the next group needs to continue your last frame
```

Inside a scene's JS (`S` and `tl` exist; `CUE` and your `W` table are frames):

```js
S.future({x0: -600, y0: -400, x1: 3200, y1: 1500, seed: 4, n: 14});   // faint future network first
const ph = S.phone({x: 300, y: 70, h: 900, screen: "cart"});
ph.press(CUE.b02);                                                      // lands ON the cue frame
S.cam.move(CUE.b05 - 30, CUE.b05, {cx: 1500, cy: 420, z: 0.8});        // spans take [f0, f1]
```

**Time rule.** Every call takes scene-local frames. A method given one frame names the frame where
the move is *complete* (the move finishes as its cued word begins); exits end on their frame; methods
given `[f0, f1]` run across the span. Hard hits (`stamp.hit`, `strike.hit`, `phone.show(…, "cut")`)
are zero-frame sets on the frame.

**Layers.** `S.world` (moved by the camera; default parent), `S.under` (screen space, above the world,
below 小單: a card 小單 runs across), `S.top` (小單), `S.hud` (screen space: badges, corner clusters,
cards). Pass `{hud: true}` / `{under: true}` / `{parent: el}` to any component.

**Coordinates.** World px; the camera is a centre + zoom (`{cx, cy, z}`; identity = 960, 540, 1).
Screen position = (x − cx)·z + 960. Compute layouts in world px and the camera targets from the
screen position you want (see S01/S03 in `ch01/hf/A/build.py`).

## Components (all via `S.<name>(…)`; each returns a handle)

Every handle: `.in(f, how)` arrivals `oversize | pop | flip | flipUp | left | right | top | bottom | drop |
mask | maskUp | maskDown | swing | cut` (options `{dur, dist, from}`); `.out(f, how)` exits `left | right |
top | bottom | flip | mask | maskUp | cut` (≈55 % of the entrance); `.to(f0, f1, props, ease)`;
`.set(f, props)`; `.show(f)` / `.hide(f)`; `.pulse(f)`; `.el`. Nothing fades up and nothing grows from 0.

| Component | Call | Methods / notes |
|---|---|---|
| camera | `S.cam` | `move(f0,f1,{cx,cy,z \| zMul},{ease,blur})` · `cut(f,{…})` · `punch(f,{z,dur})` · `follow(dan,f0,f1,{dx,dx1,cy1,z1,lag,lockY,blur})` · `shake(f,{amp})`. Pans with `blur:true` streak the world along the dominant direction of travel only; zooms stay sharp; the top layer (小單) is never blurred, and a rider laying its line (`ride(…, {lay:true})`) gets the line's head redrawn sharp under its feet while the blur is on. Moves never overlap. |
| line / track | `S.line({pts, r, color, w, dotted, gap, z, parent, clipRight})` | 45°/90° points, rounded bends. `draw(f0,f1,{s0,s1})` constant speed, eased ends · `full(f)` · `at(s)` · `sOf([x,y])` · `L`. Colours: `order` (tangerine), `photo`/`blue`, `green`, `future`. `clipRight` = world x where it enters a building. |
| status on a line | same handle | `slow(f,{s0,s1})` turns the stretch dashed · `fail(f,{from})` greys it beyond the break · `normal(f)` · `recolour(f, c)` |
| future network | `S.future({x0,y0,x1,y1,seed,n})` | faint `#E5E7EB` lines + unnamed stations (seeded); `recolour(i, f, c)` when a later episode claims one |
| station | `S.station({kind, name, x, y, line, band, node, sign, plate:{side,dx,dy}, pic:{w}})` | node on the line, ink plate (coloured band), flat tea-shop picture. `kind`: `counter` 前端 · `bar` 後端 · `ledger` 資料庫 · `stock` 儲存空間 · `bar4` big 後端 with four bays (`node:"big"`) · `menu` 菜單服務 · `spike` 訂單服務 · `till` 付款服務 · `bell` 通知服務. `pop(f)` node pops, picture builds, sign flips a beat later · `show(f)` · `light(f)` · `unplate(f)` |
| status grammar | station handle | `slow(f)` yellow 慢 tab · `wait(f, until)` clock on the plate (pose 小單 `waiting` yourself) · `fail(f,{line,s})` red strike + grey line beyond · `replica(f,{n,dy,len})` parallel tracks + ×N · `normal(f)` · queued: `S.queue` below |
| going inside | `st.open(f,{x,y,w,h,html})` | the picture opens into a panel (`inner` = your illustration, drawn in panel px) · `panel.close(f)` puts the picture back. The illustration itself belongs to your scene. |
| 小單 | `S.dan({x, y, h: 170, pose, hidden, parcel, seed})` | feet at (x, y). Moves: `place` · `ride(f0,f1,line,s0,s1,{lay:true})` (lays the line under its feet) · `hop` · `walk` · `slide` · `emerge(f0,f1,{from,to,clipY})` · `write(f0,f1)` (drawn line by line, wakes at f1) · `clip(f0,f1,{right:x})` · `show`/`hide`. Face: `pose(f, neutral \| curious \| waiting \| squeezed \| alarmed \| happy \| wrapped \| asleep)` · `look(f,dx,dy)` · `blink(f)`. Body: `lean(f, deg, dur)` — a held full-body lean about the feet (adds to the pose's tilt: `curious` already tilts +9°); use it so a look reads at story size · `size(f0, f1, h1)` — its world height eases to h1 (do it while it is out of sight, e.g. behind a clip; ch01 S03's larger peek). Squash/stretch, run cycle, blinks and leaving the frame are automatic. Keep h ≥ 10 % of frame height on screen (h·z ≥ 108). |
| phone | `S.phone({x, y, h, body: "ink" \| "blue", screen, orders, orderNo, prices})` | screens `cart` (送出訂單) · `confirm` (訂單成立) · `menu` (drink photos, cart row, button) · `orders` (訂單紀錄). `show(name,f,"cut" \| "slide")` · `bump(f)` · `press(f,{page})` (+ ring) · `outline(part,f,{color})` (default tangerine; use `"ink"` on the tangerine button) · `pulseOutline(part,f,{w: 15})` (a drawn outline thickens for a beat, peaking on f; call `outline` first) · `spin(f0,f1,page)` · `btnText(f,text,page)` · `grey(f)` · `banner(f,text)` · `box(part)` / `pt(part)` world rect/centre · `part(name)` DOM. Parts: `cart.button`, `cart.photo`, `cart`, `menu.menu`, `menu.cart`, `menu.button`, `menu.photo0..3`. Pass the page explicitly (`"menu.button"`). |
| board | `S.board({x, y, cols, rows, g, idle: ["Vortex 茶鋪"], band, hang, badge, align})` | split-flap; `flip(f, ["訂單成立"], {hl: "all" \| [[r,c]], stagger, at: [frames], align: "left" \| "center"})` — the signature cascade; `at` lands each tile on its spoken character. Idle text is its rest state: never blank, centred on the row. A run of 2+ Latin letters packs two letters per tile (two half-width tiles) and drops the space touching it: `Vortex 茶鋪` = Vo · rt · ex · 茶 · 鋪 = 5 tile-widths (`Bobo.boardRow(text)` gives the slots). `cols` defaults to the idle text's width (at least 4). Flips stay left-aligned unless `align: "center"`. Up to 3 rows. |
| storefront | `S.storefront({x, y, w, sign: "Vortex 茶鋪"})` | `build(f0,f1)` piece by piece · `sign(f)` · `xray(f, {blocks, links, stroke, strokeWidth, linkStroke, linkWidth, pics, frames})` facade turns see-through (plants included) → block elements. `pics: ["counter", …]` puts a faint silhouette (ink-2 line, no fill) of that station picture in each block; `frames: true` keeps the window and door outlines on the see-through front; then `lightBlock(i, f)` lights a block (tangerine edge, its picture in full line and colour). Defaults are faint rule-grey; for a phone-readable system pass `stroke: "ink2", strokeWidth: 2.4` and four `blocks` with matching `links`. Cutaway options: `links: null` (no connectors), `awning: false` (the awning goes with the facade, so the cut runs from roof to ground line), `silColor` / `silWidth` (silhouette line, default ink-2 / 7 picture units) and `boldWidth` (the lit picture's line, default 7); ch01 S02 uses a 2 × 2 grid of 260 × 178 blocks in ink (`stroke: "ink", strokeWidth: 3, silColor: "ink", silWidth: 4.5, boldWidth: 5`), see `ch01/hf/A/build.py`. `H.signEl` (the sign's plate box) and `H.art` (`.p-awning` etc.) are exposed for small settles (`H.sign` is the `sign(f)` method). |
| title card | `S.titleCard({ep, lines:[l1,l2], course, lineY, headY, titleY, size, under, hold})` | ink rises from its tangerine line: `in(f)` · `show(f)` · `out(f,{dur})` closes onto the line (the next scene's line) |
| 帶走三句話 | `S.takeawayCard({ep, header, rows:[3], marks, g: 66, margin: 120, lineGap})` | `in(f)` · `row(i, f)` tiles flip in one row at a time. Tiles never go below 64 px glyphs: a row too long for the safe width wraps onto a second line of tiles after ：，、。？ or a space (the 20-character ch02 row wraps after ，). A space is a half-tile gap, not a blank tile. |
| 問研發的一句話 | `S.questionCard({ep, header, lines:[2], size: 120, margin: 96, fit: "card" \| "line", line: true \| {y: 860, x}, caretHold})` | `ep: "第 1 集"` adds the tangerine episode badge above the header (off by default; the rest moves down 88 px). `in(f, "turn")` · `type(i, f0, f1)` with a caret (a pure function of the frame: it stays after the last typed character until the next line starts; `caretHold: n` hides it n frames after typing). Questions at poster scale, each fitted to one line inside 96 px margins (16 characters → 108 px); `fit: "card"` (default) gives both lines the same size. `line` runs the order line across the lower third (drawn on `in`); `H.pt` = screen point on it for 小單 (default x 1560): stand and pose 小單 there yourself. With `line` the card sits under 小單 (`S.under`) unless `under: false`. |
| 下一集 | `S.nextCard({label: "下一集", title, size, margin: 96, split: "auto" \| true \| false, line: true \| {y: 720, node: 1480, x, auto}, reveal: "mask" \| "cut" \| "flip", hold})` | `in(f, "wipe")`. Characters are revealed by a mask (default) or a cut, never grown (`"flip"` is the old per-character flip, opt-in). Without `line`: title 120 px, one line when it fits at ≥ 110 px, else split at ｜ (the bar becomes the line break). With `line` (the end-card layout): episode line and title line at the same size, up to 150 px, fitted inside the margins (第 2 集 / 為什麼要拆成微服務？ → 150 px; the Docker title → 123 px); the order line at two-thirds of the height (y 720) enters from the left, passes one white-ringed station node (`H.nodePt`, x 1480) and runs off the right edge; `H.pt` = point for 小單 (x 1220): keep 小單 ≤ 140 px tall there so it clears the title. The card goes under 小單 unless `under: false`. Add `hold: true` for the end hold. Explicit `size`, `split`, `y`, `node`, `x` are honoured. |
| chip / label / text | `S.chip({text, x, y, kind: ink \| outline \| order, size})` · `S.label({text, size: 150})` (ink plate, from oversize) · `S.text({…})` | body chips 40–60 px; the one big word 110–180 px |
| step badge | `S.step({n, x, y})` | `drop(f)`; once placed it stays |
| 示意 | `S.demo()` | `in(f, "flip")`, top-left, screen space |
| tag / bubble / stamp | `S.tag({text, x, y})` swings from a pin · `S.bubble({text, x, y, tail:[dx,dy]})` `pop(f)` `sag(f0,f1)` · `S.stamp({text, x, y, color})` `hit(f)` | stamps shake the camera unless `{shake:false}` |
| strike / tick / ring / finger | `S.strike({x0,y0,x1,y1}).hit(f)` (red = struck/failed only) · `S.tick({x,y}).draw(f)` (or `.show(f)`: already drawn) · `S.ring({x,y}).spread(f)` · `S.finger({scale}).tap(f,{x,y})` | |
| glyphs | `S.glyph(kind, {x, y, size})` | `cup shaker pricetag code photo video invoice clock machine card jar bell parcel` |
| queue (unit 2) | `S.queue({line, s, gap, dir, kind: "cup"})` | `add(f)` token lands in line · `take(f)` the head leaves, the rest close up (green line = does not wait) |
| control desk (unit 2) | `S.desk({x, y, w, rows:[{name, val, at}]})` | `slide(i, f0, f1, {at, val})` departure-interval sliders |
| low level | `S.tween(el,f0,f1,from,to,ease)` · `S.to` · `S.set` · `S.init` · `S.each(f => …)` | `Bobo.pic(kind)`, `Bobo.glyphSvg(kind)`, `Bobo.drink(…)`, `Bobo.svgBox(…)`, `Bobo.mk(…)`, `Bobo.C` (palette), `Bobo.rng(seed)` |

## Brand (TREATMENT.md `## Brand`, binding)

The course is a Vortex by VIVOTEK series; the shop is `Vortex 茶鋪` (still a fictional case: keep `虛構案例`).
The official lockups ship with the library (`shared/lib/vortexcloud-logo.svg` for canvas,
`vortexcloud-logo-white.svg` for ink, byte-for-byte from `brand/vortex/`; hfgroup copies them to
`assets/bobo/`). They are drawn only with `<img>`: never recoloured, redrawn, cropped, rotated, stretched
or animated in pieces, and never scaled except uniformly. `Bobo.LOGO` holds the paths and aspect ratios.

**Automatic (no code in your build.py):**
- **Corner mark.** `write_scene` (and `write_comp`) puts the canvas lockup in every scene: 40 px high,
  40 px from the right and bottom edges, on a plain canvas tab filling the bottom-right **290 x 120 px**
  (top-left corner rounded). It is static HTML in the scene skeleton: on from the scene's first frame,
  never animated, outside the camera (no pan, no blur). Stacking: above the world (z 12), below
  `S.under` (15), `S.top` (20) and the HUD (30), so every card covers it and 小單 / HUD items pass over it.
  It needs no opt-out attribute: the strict check accepts it as is (0 findings on the kit).
- **Card lockups.** Every ink card carries the white lockup on its ink, bottom-right, 40 px margins:
  40 px high on `takeawayCard` and `questionCard`, 64 px on `titleCard` and `nextCard`. It is a child of
  the card, so it arrives and leaves with the card's own wipe, mask or turn. No card layout moved: every
  card's line, node and 小單 point already clear the logo's clear space (the cloud is the lockup's full
  height: 40 px / 64 px on every side): question line y 860 and 小單 point x 1560; next-card line y 720,
  node x 1480, 小單 point x 1220; title line at your `lineY` (default 800). The takeaway rows are laid out
  down to y 1000 as before: a wrapped last row longer than about 1500 px would reach the logo; keep
  takeaway rows short enough to stay left of x 1600 below y 960.
- **Shop name.** The phone header reads `Vortex 茶鋪` on every screen (46 px from the left margin; the
  old cup icon is gone), the storefront's default sign is `Vortex 茶鋪`, the board's default idle is
  `Vortex 茶鋪`.

**What you change yourself:**
- Your own strings: every `波波茶舖` (note the new 鋪) in idle texts, flips, chips, labels, signs.
- Board widths: `Vortex 茶鋪` needs **5** tile slots. A `cols: 4` board must become `cols: 5`
  (width grows by one tile + gap = `round(g * 1.28) + round(g * 0.13)` px; move `x` left by that much if
  the board must stay put on its right edge). A 4-character flip (`訂單成立`) on a 5-slot board leaves the
  last slot blank (left-aligned); give `hl` as a list of the four slots (`[[0,0],[0,1],[0,2],[0,3]]`) so
  the blank stays ink-2, not yellow. Wider boards centre the idle text by whole tiles.
- **The bottom-right 290 x 120 px**: in every settled framing nothing a viewer must read may sit under
  it (chips, labels, plates, phone text, 小單's route stops). The strict check reports text the tab
  covers as `text_occluded` (an error): move the element, do not opt it out. Lines and pictures may run
  under the tab (it hides them), but do not park a key picture there.

**Opting out:** `G.write_scene(..., brand=False)` drops the corner mark from that file (for a scene that
opens on a full ink card whose own lockup is enough, or one that must stay clean); a card takes
`brand: false` to drop its own lockup. Say why in your report; the default is on.

## Rules

1. **The narration is the clock.** Frames come only from `CUE.bNN` (cues.json) and `sc.word()`
   (character times). Never type a time. A move lands as its cued word begins; a scene whose first cue
   is a few frames in either starts the move in the previous scene's tail or hard-changes on the word.
2. **One sub-composition per scene** (or per part of a scene): `write_scene` per scene; split when a file
   nears 290 lines (lint caps 300) — hfkit warns. Keep ≤ 3 timed elements per track per file (hfkit
   gives each host its own track; beat markers carry no track).
3. **Generated HTML is never edited by hand.** Change `build.py`, rebuild.
4. **Fonts:** `hfgroup.py build` re-subsets Noto Sans CJK TC (Medium/Bold/Black) to every character in
   your files and the library. If you change text, rebuild; never point at a CDN.
5. **Scene-specific components** (an illustration inside a station, a one-off prop) live in your group's
   `build.py` (or a helper module next to it), never in `shared/`.
6. **Words on screen** are exactly the STORYBOARD's `code` text; UI texture inside the phone only
   (prices, quantities). No narration copy, no invented labels, English only in this kit's captions.
7. **Palette roles are fixed:** tangerine = the order line, 小單's cap, buttons, step badges; blue = a
   second path; green = does-not-wait traffic; yellow = flap highlight tiles and 慢 only; red =
   failed/struck only; milk-tea/matcha only inside pictures. Text on tangerine/yellow is ink.
8. **Determinism:** no `Math.random`, `Date.now`, rAF; `Bobo.rng(seed)` for anything random.
9. **Continuity:** a scene's first frame equals the previous scene's last frame (share the world and
   cut the camera to the same place, as S02/S03 do). Read the previous group's `handoff.json` (and its
   last-frame still, e.g. `ch01/hf/A/stills/A-f1764.png`); write your own for the next group.
10. **Composition:** no more than about a third of any frame is empty canvas (use the future network,
    the board, the camera); the line on a third; 小單 and the active station large; never three
    pushes in a row; no frame where everything is centred.

## Sound events

`G.sfx(sid, frame, kind, note)` for every visible event a sound should land on; `G.write_sfx()` writes
`<unit>/work/sfx-events-<G>.json` as `[{t: film seconds, kind, note, scene}]`. Kinds: `flap chime tap
tick step stamp pop whoosh confirm delay strike slide write`. Use the same frame expression as the
visual event so the two can never drift; film time is added by hfkit.

## Opt-out attributes (legitimate uses only)

| Attribute | Where it is legitimate | Already set by |
|---|---|---|
| `data-layout-allow-overflow` | the camera world (`#<id>-cam`: the world is larger than the frame); lines that run off-frame; entrance/exit travel from or to an edge | hfkit (cam), `S.line`, `in/out` with an edge |
| `data-layout-ignore` | UI texture inside the phone; flap half-glyph layers; the future network; tap rings | `S.phone`, board tiles, `S.future`, `S.ring` |
| `data-layout-allow-occlusion` | the ink field of a card (its own background) | card components |
| `data-hold` | a storyboard "hold" (title card over the pad, the end card) | `hold: true` on cards |
| `data-layout-allow-orbit` | something that rotates about a point other than its centre while it travels (小單 leans about its feet) | `S.dan` |
| `data-layout-allow-overlap` | two texts meant to layer (rare) | nobody; justify it in your report |

Do not use them to silence a real finding: fix layout, overlaps and contrast instead. Info-level
findings that are a single transient sample (something sliding out from under a label) may stay;
name them in your report.

## Before you report

- [ ] `hfgroup.py build` then `hfgroup.py check` exits 0 (strict); every kept info finding explained.
- [ ] `hfgroup.py review`: open every sheet. Each beat frame shows its beat complete; seams are
      continuous (seam strips); phone sheet: every read legible at phone width; no frame mostly empty.
- [ ] Snapshot the moments the sheets do not cover (camera moves, exits) and look at them full size.
- [ ] On-screen words checked against STORYBOARD.md character by character; palette roles respected.
- [ ] `work/sfx-events-<G>.json` written; `handoff.json` written for the next group.
- [ ] Draft render only if asked; then `ffprobe` frame count = the group's `dur_f`.

## Measured on this pin (0.9.41)

- `snapshot --review` samples a `data-beat` at its start + 0.25 s; hfkit starts each beat marker 7.5
  frames before its cue, so the sheet shows the cue frame itself.
- Render length = ceil(duration × fps): hfkit writes durations and host starts floored at 10 decimals,
  so frame n always belongs to the right scene and a group renders exactly `dur_f` frames.
- A `<template>` sub-composition loses its `<head>`: fonts are declared inside each scene file (hfkit),
  library CSS/JS are loaded once by `index.html`.
- CSS beats SVG presentation attributes (`stroke-linecap` etc.): set those via `style` in components.
- ffmpeg stills need the stream's BT.709 matrix stated (hfgroup `stills` does it) or colours drift.
- `--frame-check` samples the group's midpoint frame and flags any SVG more than 120 px outside the
  frame, even with `data-layout-allow-overflow` (measured by the group builders). At that frame,
  compose so off-camera SVG (lines, pictures, the future network's edges) stays within 120 px of the
  frame, or hide what is off camera (`hide(f)` / `S.set(el, f, {opacity: 0})`).
- `S.set(el, f, {visibility: "hidden"})` alone applies from frame 0: give the starting state with
  `S.init(el, {visibility: "visible"})` first. Prefer opacity for show/hide.
- A move cannot start before the scene's frame 0: `in(f)` with `f − dur < 0` starts at 0 and lands
  late. Start such a move in the previous scene's tail, or make it a hard change (`"cut"`) on the word.
- Mask reveals (`mask`, `maskUp`, `maskDown`) on a wrapper with no box of its own (a station, a group
  div) use px insets measured from what it contains; elements with a real box use percentage insets.
- A group's own script: `G.add_script("assets/groupc.js")` before `G.write_index(…)` loads it after the
  library, and `hfgroup build` subsets fonts for every `*.js` under `assets/`. (Appending to
  `hfkit.LIB`, as ch01 C does, still works: those files live in `assets/bobo/`.)
