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
$PY scripts/hfgroup.py plate  ch01 T1            # insert groups: the film frames around T1 → ch01/hf/T1/assets/plates/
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

## Insert groups

An insert is a short scene cut in between two finished scenes (`S03T` after S03) without touching the
groups around it. Its id carries a letter suffix and it is its own group and project (`T1`, `T2`, …), named
in the storyboard frontmatter where it falls: `A = S01–S03 · T1 = S03T · B = S04–S07 · … · C = S08–S09 ·
T3 = S09T · C = S10`. A group named twice (C here) stays one project and one render, its scenes back to
back; `deliver.py join` cuts that render into `renders/groups/parts/C-1.mp4`, `C-2.mp4` around the insert.
timeline.py rounds an insert's length up to a whole multiple of 3 frames, so every existing group keeps its
frames and cue numbers; it checks this against `work/timeline-before-inserts.json` and prints which groups
need a (re)render. To cut away earlier than a scene boundary (the picture already moves on in the
previous scene's pad), put `- lead_in: <s>` on the later scene (a multiple of 0.1 s): the boundary with the
previous scene of its group moves <s> earlier, the later scene's take starts <s> into it, and the
group's render, cues (`frame_group`) and narration stay exactly as they were. Only that scene's
`frame_local` values grow by <s>: a rebuild of that group must play the old pad's motion in the later
scene's first <s>.

**Plates.** After `new`, run `hfgroup.py plate <unit> <T>`: it writes `hf/<T>/assets/plates/before.png`, the
film frame just before the insert (the last frame of the scene it cuts away from), and `after.png`, the film
frame just after it (the first frame it returns to). Both are 1920 × 1080, frame-exact from the neighbours'
delivery renders (`renders/groups/<G>.mp4`), decoded BT.709 to RGB like `stills`. Open the insert on
`before.png` and close on `after.png`, full frame, so the cut in and out cannot be seen; the corner mark in
the plate sits exactly under your scene's own. Run `plate` again if a neighbouring group is re-rendered.

**Leave the finished groups alone.** Do not `build` or `sync` a group whose scenes did not change: its render
is still valid, and fresh assets would make `deliver.py render` render it again. Never hand-edit an existing
`work/sfx-events-<G>.json`: sound.py moves those files' times onto the new timeline from
`work/sfx-basis.json`, and an edited file counts as written on the new timeline. The insert's own events
come from `G.sfx(…)` / `G.write_sfx()` as usual.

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

## 研發術語 kit

The parts of TREATMENT.md `## 研發術語`: `shared/lib/bobo-terms.js` (runtime, loaded after the library;
hfgroup copies it to `assets/bobo/` with the rest of `shared/lib`) and `shared/py/terms.py` (opt-in, icons,
plates). Every part is on the kit sheet: pages `kit-terms-*` in `shared/kit/build.py` (signs, chips, tiles,
tiles2, card0/1/2 = empty / after unit 1 / after unit 2, peek, and a 13 s demo from plate to plate).

**Opt in** (the insert's `build.py`, before `G.write_index(…)`):

```python
import terms                 # shared/py, next to hfkit
terms.use(G)                 # <script src="assets/bobo/bobo-terms.js"> + brand/aws/icons/*.svg → assets/aws/ (byte-identical, checked)
```

Plates come from `hfgroup.py plate <unit> <T>` (Insert groups above). `terms.plate_from_render(unit, gid,
frame, out)` does the same from one group render (`frame = -1` is the last frame; colour chunks stripped so
the browser draws it 1:1) and is what the kit sheet uses; `terms.compare(a, b)` gives the largest pixel
difference between two stills (0 = identical).

| Part | Call | Methods / notes |
|---|---|---|
| cutaway | `S.cutaway({before, after, tagZ})` | `open(f = 9, {tag})`: every frame up to f − 9 is the before plate, pixel for pixel (frame f − 8 already shows the first leaf's edge: the clock renders frame n at n + 1e-4, so give **f ≥ 10** for the plate to hold on frames 0 and 1); then an 8 × 3 flap cascade (8 frames, top-left → bottom-right; each plate leaf falls about its hinge, back.out) opens onto the scene, complete ON f; the tag lands ON f + 6 (`tag:` a frame, or `false`). `close(f = S.dur − 1)`: the same wipe brings the after plate down, whole ON f and after. `.tag` = the tag handle |
| 研發術語 tag | `S.termTag({z})` | `in(f, "left")` · `out(f, "left")` (8 frames, gone ON f); in and out may repeat inside a scene · `show()` for a scene that continues a cutaway · `z: 50` keeps it above a HUD card (cards sit at 40). Same family and place as `示意` (do not use both) |
| bilingual sign | `S.termSign({zh, en, x, y, size: 64, state: "two" \| "one" \| "blank", band, anchor})` | `flip(f, "two")` from a blank plate or a one-line sign (the face swings back about its top edge and the new face swings down, back.out) · `second(f, {step: 1.5})` one → two: the plate grows down and the English line is typed on, last letter ON f (give `en` at creation with `state: "one"`) · `S.termSign({station: st, en})` turns an existing station's own plate (it arrives with `st.pop`) into the two-line face · `size(state)` = `{w, h}` of a face (`blank` is the size of the sign it becomes; `.w` / `.h` stay the one-line size, as before). Chinese in sign type, English Black ≥ 44 px (0.72 × size), white on ink with the band |
| choices | `S.choices({x, y, label, items, size: 44, gap: 20})` | `label(f)` (ink-2 row label, mask) · `pop(i, f)` / `pops([f…])` (each chip from 1.3 × oversize, ON its frame) · `light(i, f, {color: "order" \| "ink"})` · `chip(i)` handle · `.w` `.h`. Outline chips, text only |
| AWS tile | `S.awsTile({id, x, y, icon: 96, size: 56, second, layout: "side" \| "under", z})` | `snap(f, {from: "right" \| "left" \| "top" \| "bottom" \| [dx, dy], dur: 12})` arrives whole and snaps in (back.out) ON f · `light(f)` / `unlight(f)` tangerine ring · `.box` (parent px) `.w` `.h`. `{icons: ["res-client"], name: "網頁版"}` puts any icon file in a tile. The icon is `<img src="assets/aws/<file>.svg">`, never touched |
| Vortex 參考 | `S.vortexPlate({x, y, layout: "row" \| "stack"})` · `S.vortexMark({x, y})` | canvas plate, 3 px ink outline, `Vortex 參考` beside (or over, `stack`) the official canvas lockup, 40 px high (stack 36), clear space = the lockup's height inside the outline; arrives whole: `in(f, "right")`. The mark is the small text-only plate beside a tile |
| term card | `S.termCard({layout: "course2", filled: "unit1" \| "unit2" \| "unit3" \| "unit4" \| [ids], lit: [keys], title: true, x, y, s, hud, under, z, columns, bands, maxW, texture: 0.75, textureZoom})` | `fill(id, f, {from, line})` · `fillAll(ids, f, {stagger: 3, from})` · `light(key, f)` / `unlight(key, f)` (band tangerine + ring round the column) · `title(f)` (plate flips down, small line 6 frames later) · `pulseEmpty(f, {keys})` · `tile(id)` (light / unlight / pulse) · placement: `peek(f, {s: 0.5, x: 120, edge, cam})` rises from the bottom edge until the first band shows · `rise(f0, f1)` to full size · `place(f0, f1, {x, y, s})` · `cut(f, {…})` · geometry at frame f in parent px: `slotAt(id, f)` `colAt(key, f)` `headAt(key, f)` · framing (units 3 on): `frameAt(target, q)` `frame(f0, f1, target, q)` `frameCut(f, target, q)` |

`fill` from: `"snap"` (default: in its slot from slightly oversize, 8 frames, crosses no label) · `"top"
"bottom" "left" "right"` (from beyond the card) · `{x, y}` (a point in the card's parent px) · an
`S.awsTile` handle (that tile hides as the card's copy leaves from its place and size, 12 frames; `line: true`
draws a dotted ink-2 guide for the flight). A flying tile crosses other labels for those frames, so it carries
`data-layout-allow-occlusion` only while it travels.

```js
// the shape of S03T / S09T (frames from CUE / sc.word as always)
const CUT = S.cutaway({before: "assets/plates/before.png", after: "assets/plates/after.png"});
CUT.open(9);                                                      // canvas open ON 9, tag ON 15
const sg = S.termSign({zh: "前端", en: "Front end", x: 120, y: 150, size: 72, state: "blank"});
sg.in(CUE.b01, "drop").flip(CUE.b02);
const ch = S.choices({x: 120, y: 430, label: "常見的框架", items: ["React", "Vue", "Angular"]});
ch.label(CUE.b04).pops([CUE.b05, CUE.b06, CUE.b07]);
const cf = S.awsTile({id: "cloudfront", second: "CDN", x: 1040, y: 160, z: 12}); cf.snap(CUE.b06);
const K = S.termCard({filled: ["browser-app"]});
K.peek(CUE.b13, {s: 0.5}).light("前端", CUE.b13 + 10).rise(CUE.b15 - 26, CUE.b15);
K.fill("cloudfront", CUE.b16, {from: cf, line: true}).fillAll(["eks", "ecs", "lambda"], CUE.b16 + 12);
K.title(CUE.b17).pulseEmpty(CUE.b18);
CUT.close();                                                      // the after plate is whole on the last frame
```

**Slot names** (`Bobo.TERM_COLUMNS`, data: later units append columns or slots; `null` = an unassigned empty
slot, addressed `["資料庫", 2]`): `前端` Front end: `browser-app`, empty · `入口` Entry: `cloudfront`, `waf`,
`api-gateway`, `elb`, empty · `後端` Compute: `eks`, `ecs`, `lambda` · `資料庫` Database: `aurora`, `dynamodb`,
empty × 3 · `儲存` Storage: `s3` · `登入` Auth: `cognito` · `訊息` Messaging: `sqs`, `amazon-mq`, `sns`, `ses`,
`kinesis`. `Bobo.TERM_UNIT1` / `Bobo.TERM_UNIT2` are the ids introduced by the end of each unit;
`Bobo.AWS[id].name` is the short name on the tile (`Browser & App` = `res-client` + `res-mobile`).

**Card layout.** At `{x: 0, y: 0, s: 1}` the card is the subject of the whole frame. Seven columns with 96 px
icons and 40 px names do not fit one row (five slots under `入口`, `資料庫`, `訊息`), so columns pack into
bands no wider than 1520 px: `前端 入口` / `後端 資料庫` / `儲存 登入 訊息`. Each column is an ink header rail
(Chinese 44 px over English 40 px, ink-2 band, tangerine when lit) over one row of slots; a tile is the icon
over its name, 164 px tall. The body spans x 24–1572, y 124–1040, so the bottom-right 290 × 120 is clear and
x 1590–1920 is free; the title plate (56 px) sits at x 290, clear of the tag. Every slot keeps its place and
width filled or empty (an empty slot is sized for the name it will hold), so the card never reflows as it
fills. Card tiles carry the name only. Below 0.75 scale the card is texture (`data-layout-ignore` is on only
while it is that small).

**Opening and closing on plates.** Frame 0 is `before.png` and the last frame is `after.png`, pixel for pixel
(measured on the kit demo: largest difference 0, frames 0, 1 and 389). The plate layer is above everything
(z 60), and while a plate is the whole frame the scene under it (screen, under, top, HUD and the corner
mark) is hidden: the plate's own corner mark is the only one on screen, never doubled, and no audit reads
covered text. The open uncovers whatever the scene already holds, so the canvas can open onto a line already
drawn. A scene that continues a cutaway (ch01 S07U after S07T) has no `open`: it starts on the previous
scene's last frame with `S.termTag().show()`, and the scene before it has no `close`.

**A scene builder must not:** use an AWS icon outside a tile, recolour it, filter it, crop it or move parts of
it; put a third-party logo anywhere (chips are text); use the Vortex plate or mark for the tea shop, scale the
lockup below 32 px, or bring it in by scale; place anything above the plate layer; call `close(f)` before the
last frame unless the plate is meant to hold; write a second line longer than six characters (`資料流
Streaming` is thirteen: use `資料流`); expect a second line on a card tile (show it on the scene's standalone
tile, then `fill(id, f, {from: tile})`); type a time. Text widths come from the fonts' own advance widths
(`Bobo.textW`), so every layout above is fixed before the subset fonts load.

### Units 3 on: terms woven into the story, the course-2 card

From unit 3 the terms are not cutaways: the tag comes and goes within a story scene, station signs turn bilingual
in place, chips and tiles land in the scene, and the term card appears once near the end of the unit to take
that unit's tiles. Everything below is new methods, new options or new data; every existing call behaves as
before.

**Kit sheet 2** (`shared/kit2/`): unit 3 and unit 4 cards (whole; band 2 framed), unit 4's card moment, the new
tiles and EC2, a scene with the terms woven in, the opt-in fixes.
`$PY videos/cloud-course/shared/kit2/run.py all` builds, checks (hfgroup's pinned flags) and reviews it. It is a
second sheet because its font subset must hold the course-2 column names, while the first sheet's subset, and
every pixel of it, stays as it was.

**Font rule for `shared/lib`.** hfgroup subsets fonts from every `assets/**/*.js`, so a new character in
`bobo-terms.js` would change the font files of every group that syncs, and a changed subset alone moves a few
antialiased edge pixels by 1 level (measured on the mid-wipe frames). New Chinese strings in the runtime are
therefore written as `\u` escapes. A group that draws the course-2 card calls `terms.use(G, layout="course2")`,
which writes `assets/terms-course2.js` (a comment, never loaded) so its own subset holds 映像倉庫 and 設定.

**Course-2 card**, `S.termCard({layout: "course2", filled: "unit3" | "unit4", title: true})`
(`Bobo.TERM_LAYOUTS.course2`):

- **Columns and slots:** `前端` Front end: `browser-app`, empty · `入口` Entry: `cloudfront`, `waf`, `api-gateway`,
  `elb`, `route53` · `後端` Compute: `eks`, `ecs`, `lambda` · `映像倉庫` Registry: `ecr` · `資料庫` Database: `aurora`,
  `dynamodb`, `documentdb`, `valkey`, empty · `儲存` Storage: `s3` · `設定` Config: `parameter-store`,
  `secrets-manager` · `登入` Auth: `cognito` · `訊息` Messaging: `sqs`, `amazon-mq`, `sns`, `ses`, `kinesis`.
- **States:** `Bobo.TERM_UNIT3` is unit 2 + `ecr`; `Bobo.TERM_UNIT4` is unit 3 + `route53`, `parameter-store`,
  `secrets-manager`, `valkey`, `documentdb`. `Bobo.TERM_UNIT1` / `TERM_UNIT2` and the unit 1–2 card are unchanged.
- **New names** (`Bobo.AWS_MORE`, kept apart from `Bobo.AWS`): `ecr` ECR, `route53` Route 53, `documentdb`
  DocumentDB, `valkey` Valkey (the ElastiCache icon), `parameter-store` Parameter Store (the Systems Manager icon,
  see brand/aws/SOURCES.md), `secrets-manager` Secrets Manager, `ec2` EC2. EC2 is a stand-alone tile only, never on
  the card: `S.awsTile({id: "ec2", second: "虛擬機器"})`, with no Vortex mark.
- **Layout chosen.** Four bands by role: `前端 入口` / `後端 映像倉庫 設定` / `資料庫 儲存 登入` / `訊息`. Tiles (96 px
  icon, 40 px name) and header rails are the same as the unit 1–2 card. At s 1 the body is 1643 × 1216 px plus the
  title row, so it is taller than the frame:
  - The whole card is seen at `frameAt("all")`, about s 0.71: names about 28 px, texture, with layout audits off
    below 0.75.
  - Each new tile is read when it lands: frame its column first (s ≥ 1, names ≥ 40 px), then `fill`.

**Framing**: `K.frameAt(target, q)` → `{x, y, s, ok}`.

- **target:** `"all"` · `"band:N"` (1-based) · a column key · an AWS id (that slot's column) · `[keys…]`.
- **What a clean placement is:**
  - the target is whole inside x 40–1880, y 24–1056;
  - every other slot, header and title is either whole on screen (6 px from the edges) or wholly off it, so no
    tile is half-cut in a settled frame;
  - nothing to read sits in the tag corner (top-left 300 × 124; pass `tag: false` when no tag is up) or the brand
    corner (bottom-right 290 × 120).
- **Defaults:** a band at s 1; a column at s 1.25 (it tries 1–1.6); `"all"` at fit. The target's centre goes to
  (960, 560); the whole card sits near the left edge.
- `ok: false` means nothing clean was found and you get the centred fallback: check it.
- `K.frame(f0, f1, target)` moves there (power2.inOut); `K.frameCut(f, target)` cuts there.
- For a card in the world under a moving camera, pass `{cam: true}`: the placement is converted through the
  camera at f1.
- Four bands cannot be centred cleanly: a middle band at s 1 settles near the top or the bottom of the frame,
  with its neighbours whole.

```js
// unit 4's card moment (about 5–8 s near the end of the unit)
const K = S.termCard({layout: "course2", filled: "unit3", title: true, under: true});
K.cut(0, K.frameAt("all"));                                          // the whole card: texture
K.frame(CUE.b10 - 30, CUE.b10, "入口").fill("route53", CUE.b11);     // its column frames, then the tile lands, readable
K.frame(CUE.b12 - 30, CUE.b12, "設定").fill("parameter-store", CUE.b12 + 10).fill("secrets-manager", CUE.b13);
K.frame(CUE.b14 - 30, CUE.b14, "資料庫").fillAll(["documentdb", "valkey"], CUE.b14 + 12, {stagger: 10});
K.frame(CUE.b15 - 30, CUE.b15, "all");
```

**Weaving terms into a scene** (the words in a real scene come from STORYBOARD.md):

```js
const st = S.station({kind: "bar", name: "後端", x: 520, y: 760}); st.pop(CUE.b01);
const tag = S.termTag({z: 50});
tag.in(CUE.b03);                                                     // the beat that names things: tag in
S.termSign({station: st, en: "Compute"}).flip(CUE.b04);              // the station's own sign turns bilingual, in place
S.choices({x: 1020, y: 270, label: "常用的語言", items: ["Java", "Go", "Python"]}).label(CUE.b05).pops([CUE.b06, CUE.b07, CUE.b08]);
S.awsTile({id: "ec2", second: "虛擬機器", x: 1020, y: 470}).snap(CUE.b09);
tag.out(CUE.b10);                                                    // back to the story: tag out (it may come back later)
```

**Opt-in fixes for what the scene builders reported:**

- `S.speech({text, x, y, side: "top" | "bottom" | "left" | "right", at: 0.3, len: 56, lean})`: S.bubble's look with
  the tail on any side; `.pop(f)`, `.sag(f0, f1)`, and `.tip` (parent px). `S.bubble` is unchanged.
- `termCard.fill(id, f, {from: tile, space: "auto"})` converts the tile's box between world and screen through the
  camera at the start of the flight (what a hand-written `screenBox` did).
- `termCard.peek(f, {edge: 6})`: the frame edge falls 6 px below band 1's tiles, so a lit band-2 ring stays
  hidden (default 17). Add `cam: true` for a card in the world under a moved camera.
- `S.termCard({textureZoom: true})`: the texture rule counts the camera zoom for a card in the world.
  `texture: 0.8` moves the threshold.
- `S.termTag({z: 50})` and `S.cutaway({tagZ: 50})` keep the tag above a HUD card, instead of setting
  `tag.el.style.zIndex` by hand.
- `termSign.size(state)` gives the real size of a face. `S.termTag().out(f)` makes the tag leave.
- `S.cutaway.open(f)` is unchanged; use f ≥ 10 (see the table above).

## Props for units 3–4

The recurring objects of units 3 and 4 (TREATMENT.md `### From unit 3`), drawn once so all six groups draw them
the same way: `shared/lib/bobo-props.js` (runtime, **pure ASCII**: it adds nothing to any font subset) and
`shared/py/props.py` (opt-in). Proof: kit sheet 3, `shared/kit3/` (17 pages, one family per page with every state, the
subject-size pages `k3-big1/2`, the list sheet, and a 16 s demo); `$PY videos/cloud-course/shared/kit3/run.py all` builds, runs the
pinned strict check (0 errors, 0 warnings except `film_silent`, as kit 2), writes the review sheets and the named stills
(`kit3/stills/*.png`, frames listed in `kit3/stills.json`). The box and the program slip are unit 1's T2 art
(`ch01/hf/T2/t2kit.js` `boxFront` / `boxLid` / legs / `prog` / `treadmill`), copied, not redrawn; the rack is unit 1's
machine-room rack.

```python
import terms, props          # shared/py, next to hfkit
terms.use(G, layout="course2")
props.use(G)                 # <script src="assets/bobo/bobo-props.js"> after bobo-terms.js (the props use Bobo.textW)
```

**Rules for every prop**

- Every word is a parameter from your build.py (plates, labels, cards, rows); the runtime holds no CJK. Plates and labels
  keep their own type size (40 px or more), whatever the prop's size.
- Create a prop at the size it is seen at (`w`, `bw`, `h`, `size`): its outline is 3 px at that size and texture lines scale
  with it (clamped). A zoomed camera scales it like the rest of the world.
- Anchors: things that stand take x, y = the foot centre on their ground line (`progSlip crate cbox treadmill runbox bin
  drawer safe laptop rack press registry chair toolbox blocks lever wall lot orderSlip`); frames and sheets take the
  top-left (`machine machineGrid vmFrame dirBoard recipe tableSheet ctlDesk cardRack fileSheet addrBar shelf`); handheld
  parts take the centre (`setCard flapPlate arrowPlate equals padlock key wrench eraser hand`).
- On from frame 0 unless `hidden: true` or an arrival is called. The library handle acts on the prop's body: `in(f, how)`
  `out` `to` `set` `show` `hide` `pulse`.
- **Movers** on every prop (scene-local frames; segments run one after another, never overlapping):
  `place(f, {x, y, r, s, piv})` cut · `moveTo(f0, f1, {x, y, r, s, piv}, {ease, arc, land})` · `hop(f0, f1, {x, y}, {peak})`
  (squash on landing) · `ride(f0, f1, line, s0, s1, {ease: "trap", dy})` (stands on the line's top edge) ·
  `follow(f0, f1, target, {dx, dy})` (anything with `pos(f)`: 小單, a hand) · `tilt(f0, f1, r)` · `shake(f)` · `bump(f)` ·
  `pos(f)` (anchor, parent px) · `pt(lx, ly, f)` / `toLocal(x, y, f)` · `zAt(f, z)`. `piv` = the pivot relative to the
  anchor (boxes expose `.cpiv`, their centre).
- Status colours: lamp `green` running, `grey` stopped, `red` failed, `off` dark (ink-2). `grey(f)` is the dead-machine
  look (ink-2 line, rule fills) on every drawn prop.
- Roots carry `data-layout-allow-orbit` (props tip, fall and lean about a foot, corner or hinge); the crate's small inner
  copy of the language chip is `data-layout-ignore` (texture: the chip is read before it goes in).

| Prop | Call | States and timed methods (ON f unless a span) | Text params | Checked at |
|---|---|---|---|---|
| crate (an image) | `S.crate({x, y, w: 200, open, contents: ["slip", {kind: "chip", text}, "blocks", "toolbox", "key", "card"], filled, sealed, lock, locked, label, labels, labelSize, name, nameAt: "above" \| "front" \| "below", nameSize})` | `put(i, f)` content drops in · `take(f, prop, i, {dur: 14})` another prop flies in and becomes the crate's copy · `open(f)` / `close(f)` (flaps; contents rise / sink) · `seal(f)` band wraps over the seam · `lock(f)` padlock snaps · `tug(f)` lid rattles, stays shut (`locked` crates tug on `open`) · `label(f, text, {how: "slap" \| "flap" \| "cut"})` (later calls flap) · `name(f, text)` · `xray(f, "contents" \| "key" \| "slips")` / `xrayOff(f)` · `copies(f, [{x, y}], {stagger: 3, dur: 14})` → crates sliding out from behind it · `clone()` · `fold(f, {from: rect})` out of a picture · `runSlip(f0, f1)` · `grey(f)` · `top(f)` `labelPt(f)` `windowPt(f)` `itemPt(i, f)` | chip text, label, name | w 150, 170, 200, 260, 300, 460, 520 |
| treadmill | `S.treadmill({x, y, w: 260, k, post, legs, running, lamp})` | `run(f)` `stop(f)` `fail(f)` `lamp(f, c)` (the post's screen shows the box's state) · `grey(f)` · `beltY(f)` `slotX(u)` · `post: false, legs: false` = a small belt for a running slip | — | belt w 150, 286, 338, 598 |
| box (a running container) | `S.cbox({x, y, bw: 92, running, lamp, front: "window" \| "pic" \| "away" \| "left" \| "right", pic: "ledger" \| "menu" \| "spike" \| "till" \| "bell" …, name, nameSize: 48, addr, addrs, addrSize: 40, slot, socket, xray: ["prog" \| "sheet" \| "order" \| "chip" \| "blocks" \| "tools"], plateDy, phase})` | `run(f)` jogs, lamp green · `stop(f)` · `fail(f)` lamp red, slumps · `lamp(f, c)` · `lampPulse(f)` · `unfold(f, {from: crate})` · `turn(f, "front" \| "left" \| "right" \| "away")` · `name(f, text)` · `addr(f, text, {how: "flap"})` · `plateOff(f)` · `insert(f, setCard)` · `socketPt(f)` · `xray(f)` `strikeItem(f, i)` `itemsOut(f)` `itemPt(i, f)` · `spill(f0, f1, {to, n, dir})` · `pass(f, {side})` `passStrike(f)` `passOff(f)` · `grey(f)` · `top(f)` `centre(f)` | name, address(es) | bw 62, 80, 100–130, 230 |
| box on its treadmill | `S.runbox({…treadmill + cbox options, empty})` | `.box` `.belt`; `run` `stop` `fail` `lamp` `grey` act on both; `unfold` `name` `addr` `insert` `turn` `xray` `strikeItem` `spill` `pass` `lampPulse` go to the box. The box stands at 43 % of the belt, its plate hangs under the treadmill | as cbox | bw 104–120, 230 |
| row of boxes | `S.boxRow({x, y, n, bw, gap, names, …cbox options})` | `.boxes` · `xn(f, n)` ×N chip · `run/stop/lamp/grey(f, a, stagger)` | names | n 3, bw 100 |
| partition wall | `S.wall({x, y, h: 240, w: 26})` | `drop(f)` from the top edge (small shake) | — | h 250 |
| bin | `S.bin({x, y, w: 300})` | `take(f, box, {slot, dur: 18, plate})` the box tips in (its plates flip away, its name hangs upright on the bin front, lamp off) · `hold(box, {slot})` lying in it from frame 0 · `slip(f, {text, size: 44, out: 0.3})` an order slip rises and sticks out, readable → orderSlip · `sink(f)` all gone · everything inside is clipped at the bin floor | slip label, plate text | w 250, 300 |
| drawer (a volume) | `S.drawer({x, y, w: 160, slips: ["A-13", "", ""], slipSize: 44})` | `open(f, {lift})` the top front folds down, slip 0 rises readable · `close(f)` · `drop(f)` a slip falls into the top slit · `plug(f, box)` cable runs from its side and clicks into the box's socket · `unplug(f)` · `takeSlips(f0, f1, box, {n: 3})` slips ride the cable in · `grey(f)` · `socket(f)` `top(f)` | slip labels | w 130–160 |
| safe (secrets) | `S.safe({x, y, w: 200, node: {line}, name, nameSize})` | `pop(f)` as a station · `open(f)` / `close(f)` door swings about its hinge · `check(f, box, ok)` box shows its pass; green opens (door ON f + 10), red refuses (pass struck, rattle) · `refuse(f)` · `swap(f)` old key out, new (matcha) in · `strikeOld(f)` · `lamp(f, c)` · `grey(f)` · `keyPt(f)` | plate | w 200, 420 |
| directory board (DNS) | `S.dirBoard({x, y, rows: [[name, addr]], addrs, g: 52, title: [l1, l2], titleSize: 56, filled: true, hang})` | `fill(f, {stagger: 3})` cells flip from blank (cascade) · `light(f, i)` / `unlight(f, i)` row turns yellow · `answer(f, i, addr)` address flaps, lit · `title(f)` · `ask(f, {x, y}, i)` dotted request line in · `reply(f, i, {x, y})` on to the target (both attach to the nearer side) · `rowPt(i, side)` · `.w .h` | names, addresses, title | g 40, 44, 52 |
| laptop | `S.laptop({x, y, w: 320, stage})` | `open(f)` lid unfolds · `close(f)` · `mark(f, "tick" \| "cross", {color, centre})` · `text(f, str, {size: 44})` · `battery(f0, f1, {from, to})` green → yellow (½) → red (⅕) · `grey(f, [props])` · `screenRect(f)` (stage: boxes stand in it) | screen text | w 330–560 |
| rack | `S.rack({x, y, w: 150, h: 260, name, shelf})` | `fail(f)` red strike, LEDs dead · `mark(f, kind)` · `name(f, text)` · `shelfPt(f)` · `grey(f)` | plate | 150 × 300 |
| machine outline | `S.machine({x, y, w, h, fill})` | `draw(f)` · `fail(f, [props])` red strike, all in it grey · `grey(f, [props])` · `rect()` | — | 500 × 470, 520 × 420 |
| twenty machines | `S.machineGrid({x, y, cols: 5, rows: 4, cw: 150, ch: 104, gap: 34})` | `pop(f, {stagger: 5})` row by row · `fail(i, f)` · `cell(i)` `top(i)` | — | cell 110 × 76 |
| VM frame | `S.vmFrame({x, y, w, h, os, osSize: 40, mode: "boxes" \| "computers", n: 3})` | `layers(f0, {stagger})` plates drop in · `sag(f)` beam bends under the weight · `slot(i, n)` foot point on the plate · `addBoxes(f, boxes)` · `pin()` (a tag such as `出租`: `S.tag({x, y})` at it) · `grey(f)` | OS plate | 820 × 440 |
| program slip | `S.progSlip({x, y, h: 96})` | `run(f0, f1)` · `fall(f, {dir})` flat about its foot corner · `stand(f)` · `grey(f)` | — | h 60–130 |
| order slip | `S.orderSlip({x, y, text, size: 44})` | movers · `grey(f)` | label | 44 px |
| cards | `S.setCard({x, y, lines, size: 40, kind: "set" \| "key" \| "note"})` | `type(i, f0, f1)` · `retype(i, f0, f1, text)` · `flipTo(f, "hl" \| "w")` · `bounce(f, {x, y})` · `grey(f)` · `.cw .lead` (set cards: the ink lead band is what goes into a slot) | lines | 40–44 px |
| flap plate | `S.flapPlate({x, y, text, texts, size: 44, kind: "w" \| "n" \| "hl" \| "ink"})` | `flap(f, text, {kind})` · `cut(f, text)` (language chip, counters, any one-word flap) | text(s) | 40–44 px |
| recipe sheet | `S.recipe({x, y, w: 640, lines, size: 40, title, titleSize: 56})` | `unroll(f)` · `type(i, f0, f1)` · `title(f)` · `show(f)` · `.h` | lines, title | w 620 |
| list sheet | `S.tableSheet({x, y, heads, rows, size: 40})` | `unroll(f)` from the left · `col(i, f0, f1)` · `show(f)` · `cellPt(r, c)` (empty cells allowed) | heads, cells | 4 × 5 at 40 px |
| press | `S.press({x, y, w: 300, name, nameSize: 56})` | `stamp(f, {sheet, out: crate, outTo, shake})` · `bedPt(f)` | sign | w 300 |
| registry | `S.registry({x, y, w: 340, locked, open})` | `pop(f)` · `open(f)` / `close(f)` shutter · `store(f, crate)` into the doorway · `doorPt(f)` · `grey(f)` | — | w 360 |
| control desk | `S.ctlDesk({x, y, buttons: [{text, kind: "order" \| "outline"}], size: 48})` | `press(i, f)` + tap ring · `btnPt(i, f)` | button labels | 48 px |
| lever | `S.lever({x, y, w: 160, name})` | `pull(f)` | plate | w 160 |
| arrow plate | `S.arrowPlate({x, y, text, dir: deg, size: 44})` | `in(f, "flip")` | push / pull | 44 px |
| equals | `S.equals({x, y, size: 76})` | `link(f, a, b)` | — | 76 |
| chair · wrench · eraser · toolbox · blocks · padlock · key | `S.chair({x, y, h})` · `S.wrench({x, y, size, r})` `pry(f0, f1)` `down(f, {y})` · `S.eraser({x, y, size})` `raise(f)` `rub(f0, f1)` · `S.toolbox({x, y, w})` · `S.blocks({x, y, b})` `stack(f0, f1)` · `S.padlock({x, y, size})` `snap(f)` · `S.key({x, y, size, fill})` | | — | kit page parts2/3 |
| shelf · lot · bracket · pointer | `S.shelf({x, y, w})` `pt(u)` · `S.lot({x, y, w, h})` `draw(f)` · `S.bracket({x0, x1, y, side})` `draw(f)` `.tip` · `S.pointer({pts, color, w, head, dotted})` `draw(f0, f1)` | | — | parts3 |
| card rack · file · address bar · hand | `S.cardRack({x, y, cols, rows})` `hl(f, [i])` `cardRect(i)` `hideCard(i, f)` · `S.fileSheet({x, y, name, lines, size})` · `S.addrBar({x, y, text, size})` `type(f0, f1)` `endPt(f)` · `S.hand({x, y, size, from})` `reach(f0, f1, {x, y})` `lift` `leave(f0, f1)` | | names, lines | parts3 |

```js
// ch03 S05 in outline (frames from CUE as always; strings from STORYBOARD.md)
S.shelf({x: 120, y: 520, w: 420});
const cr = S.crate({x: 330, y: 520, w: 220, sealed: true, lock: true});
cr.name(CUE.b02, "通知服務"); cr.label(CUE.b03, "v1.2", {how: "flap"});
const desk = S.ctlDesk({x: 700, y: 820, buttons: [{text: "啟動"}, {text: "刪除", kind: "outline"}]}).in(CUE.b01, "bottom");
const t1 = S.runbox({x: 900, y: 600, bw: 110, empty: true}), t2 = S.runbox({x: 1350, y: 600, bw: 110, empty: true, phase: 1.5});
desk.press(0, CUE.b04 - 30); t1.unfold(CUE.b04, {from: cr}).run(CUE.b04); t1.name(CUE.b04 + 8, "容器 1");
const bin = S.bin({x: 1700, y: 600, w: 240});
t1.fail(CUE.b10); desk.press(1, CUE.b13 - 18); bin.take(CUE.b13, t1.box);
const fb = S.flapPlate({x: 1080, y: 380, text: "1 秒", texts: ["3 秒"], kind: "n"}); fb.flap(CUE.b15 - 12, "2 秒").flap(CUE.b15, "3 秒");
```

**Know before you build**

- `unfold(f, {from: crate})` starts 30 frames before f: a copy peels off the crate at f − 30, lands at f − 15 and folds
  flat while the box rises; the lid lands ON f. The crate itself is not touched (the image stays sealed). The box's plates
  flip in at f + 7; call `name(f2, text)` yourself for a plate that lands on a later word.
- The bin is a sandwich: its back at `z`, what is inside at `z + 1` (take/hold set the box's z), its front at `z + 2`.
  Everything inside is clipped at the bin floor, so `sink` leaves nothing showing under it.
- A drawer's cable follows the box's anchor every frame (not its jog bob). Unplug before the box leaves
  (`dr.unplug(f1); bin.take(f2, box)`), then `dr.plug(f3, newBox)`: the drawer never moves.
- `copies()` makes new crate props in the crate's state at call time (sealed, padlock, label, name, contents), hidden
  until they slide out from behind it; send them along lines with `c.ride(…)` after their landing frame.
- Labels and plates never go under 40 px, so on a 150 px crate the version label is large; leave it off below about
  200 px unless it must be read. `nameAt: "front"` fits crates from about 300 px with `nameSize` 44–56 (the porthole then
  drops to the bottom-left plank); the default plate hangs above.
- A set card's lead band is what goes into a box's slot (`box.insert(f, card)`), so the card's text stays out and readable.
- `dirBoard.ask` / `reply` attach to the side of the row nearer the other end. A board needs about 1.5 × its glyph size
  above it for the title plate.
- The laptop's battery mark is about 17 % of the laptop's width: it reads from about w 500 (the unit 4 stage laptop is
  much larger). `laptop.grey(f, [boxes])` greys what stands on it too.
- Not in the kit (draw them in your scene): the tea analogies (a cup's four needs, the sealed tea-kit pouch, shops vs
  food-court stalls, price notes), zone plates with their ledgers (`S.station({kind: "ledger"})`), the menu-view counter
  (a `flapPlate` or text), the small cache board, the JSON document card (a `setCard` or `fileSheet` with your lines),
  slips raining on the laptop, phone screens such as `訂單失敗` / `連不上` (the library phone and banner).
