# TREATMENT — __TITLE__

> **Status (YYYY-MM-DD).** The look of the course: authoritative for palette, type, layout, motion and the Don't
> list. The picture library that implements it is the course kit's `lib/` (manual: the kit's
> `references/library.md`); builders read this file, the library manual and the builder brief.

The kit's library draws one world: **a desk seen straight from above** (the "duty desk"). Everything the film
shows is an object lying on a desk mat or a sheet printed for it: paper slips, cards, plates, stamps, a tablet,
desk hardware. The sections below keep the library's defaults; change a value here only together with the
library code that draws it (desk-core.js holds the palette).

## The world

One desk mat, seen from above, always level. Every object has a flat, hard-edged shadow down-right (no blur).
No people at the desk, no faces, no cute props.

Map the course's own ideas onto the desk's objects. Fill in this table before the first storyboard:

| Course idea | Drawn as |
|---|---|
| (the main object of the course, e.g. 天氣圖) | (e.g. a tablet lying level, the map drawn on it) |
| a term the viewer must learn | a term card set down from oversize |
| a finished sentence | a strip from the desk printer, the key word in amber |
| a measured figure | a number tile, or a bar drawn to scale on a board |
| something unknown or not there | a dashed outline with no fill |
| the source of what is shown | a taped source tag, top right |

Props that are only decoration: at most two in a frame, cropped by the frame edge.

## Palette and what each colour means

| Role | Colour | Rule |
|---|---|---|
| Desk mat | `#1F4E4A` with a still grid at ≤ 6 % contrast | the ground of every frame |
| Paper | `#FFF6E0` | slips, sheets, cards |
| Ink | `#161616` | text, outlines (3 px); shadows `#143532` |
| Signal amber | `#FFB000` | **the one thing being discussed** (the chosen piece, the cursor, the row talked about) |
| Support pale teal | `#9FD3C7` | hardware, the tablet, ruler ticks, the tick for "correct" |
| Remainder grey | `#B8C2BC` | the rest (`其餘`), anything not the subject |
| Stamp red | `#E4002B` | stamps and anything wrong or made up: the failure colour; also the pencil ring on real footage |

Amber never marks a failure and red never marks a choice. No gradients, glow, glass or particles.

## Type

| Role | Face | Size at 1920×1080 |
|---|---|---|
| Titles, slips on a rail | Noto Sans CJK TC Black | rail 104–120 px; title ≥ 150 px |
| Board labels, figures | Noto Sans CJK TC Black / JetBrains Mono Bold | ≥ 72 px (≥ 60 px on six rows) |
| Sentence slips, card text | Noto Sans CJK TC Bold | 44–48 px |
| Latin terms | JetBrains Mono Bold | term card ≥ 140 px; inline ≥ 44 px |
| Tags, notes, labels | Noto Sans CJK TC Bold / JetBrains Mono Bold | ≥ 40 px |

Nothing a viewer must read is under 40 px. Every required word is checked in a 420 px-wide export
(`hfgroup.py review` writes it).

## Layout

- **Caption zone:** nothing a viewer must read below y = 900 (soft captions and the chapter line sit there).
- **Source tag** at the top right; its band (x > 410, y < 110) holds nothing else.
- **One subject per frame.** When a second object arrives, the first moves aside or shrinks to a strip that is
  still readable. The frame is filled by making the subject large, not by adding props.

## Motion

- **Text is still and level while it is read.** The camera does not drift while new text is on screen.
- **Entrances:** from a frame edge, set down from slightly oversize with a hard settle, printed out of the printer,
  or dropped; stamps hit (2 frames). Nothing grows from scale 0 or fades in from nothing as its main entrance.
  No hinges, no 3D flips (the title card's ticket flip is the one exception).
- **Tempo:** a board arrives within 0.3 s of its cut; no stretch over 2.5 s with nothing moving outside a declared
  hold (`hold=True`).
- Eases: `power3.out` for arrivals, `back.out(1.6)` only for a tap, `power2.inOut` for the camera.

## Sound (made in code: the kit's scripts/sound.py)

Paper and desk sounds on visible events only (a tap for a landing, a printer tick, a stamp thud). One low bed,
entering under the title and resolving on the last card. Nothing under the voice louder than the voice needs.

## Pictures and footage (fill in if the course shows them)

- Where pictures come from (`media/photos/`, course.json `media.photos_dir`) and the label each carries
  (for example `程式繪製｜示意`, or `AI 生成｜示意` for a generated illustration).
- Where recordings come from (`media/footage/`): blurred before use; what must never be shown (faces, number
  plates, account names, IDs); the plate that names the source while the monitor is in frame.

## Don't

- Don't rotate or drift text that is being read.
- Don't use amber for anything but the subject, or red for anything but failure.
- Don't put anything a viewer must read in the bottom 180 px.
- Don't add faces, mascots or cute props.
- Don't draw a solid picture of something that does not exist or is not known: it is a dashed outline.
- (the course's own: add them as reviews find them)
