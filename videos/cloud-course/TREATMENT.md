# TREATMENT — 雲端產品是怎麼跑起來的（全課共用）

Logline: 跟著一張訂單，把一個雲端產品走一遍；看完你畫得出它，也問得出問題。
Concept angle: 「波波線」— the product is a transit map. A request is a ride; places are stations;
a slow service is a delay; a queue is a platform. Everything the viewer learns is somewhere on one
map that grows through the eight episodes and the closing episode (結業篇).
Motif: the line that 小單 lays down as it travels. Wherever it has been, the line stays.
Opening ↔ ending: every episode opens on a sign board and closes on the map with one more
stretch of line drawn.

Chosen 2026-11-14 from three look tests (`looks/`): Look C (路線圖) is the base, because its
grammar scales to the whole course (eight episodes and a closing one) (labels outside small nodes, line colour as information, signage
for abstract content) and reads best at phone width. A fresh reviewer scored B 54 / C 50 / A 44 on
the 20-second test and recommended C for the whole course; its warning was that C is cold and
sparse. So this treatment keeps C's map and takes B's volume for openers and recap cards, and A's
tea-shop identity as flat pictures inside stations. Reference implementation: `looks/c/`
(`assets/lookc-rig.js`, `assets/lookc.css`, `compositions/`).

## Palette (hex tokens; one role each, never swapped)

| Role | Hex | Use |
|---|---|---|
| canvas | `#FAFAF7` | default field |
| ink | `#111827` | text, sign plates, outlines (3 px); also the field of title / recap / question / next-episode cards |
| ink-2 / rule | `#4B5563` / `#E5E7EB` | secondary text / the faint "future network" lines and hairlines |
| signal: order line | `#FF6B3D` tangerine | the request's line, 小單's cap, primary buttons, step badges |
| second line | `#0072CE` blue | a second path in the same scene (the photo's route to 儲存空間) |
| third line | `#00A651` green | "does not wait" traffic: queues and asynchronous hand-offs (from unit 2) |
| board highlight | `#FFD100` yellow | flap-board tiles for the word that matters (`訂單成立`, `逾時`, a delay), and "slow" status. Never a field colour |
| failure | `#E4002B` red | broken, failed, refused, struck out. Never a normal line or button |
| tea tones | `#C9A27E` milk-tea, `#7FB77E` matcha | flat fills inside station pictures only (counters, cups, shelves) |

The order line is not red (the look test used red): red has to mean failure in units 7 and 8.

## Type roles (Noto Sans CJK TC, subset per project; real weights only)

| Role | Weight, size at 1080p | Use |
|---|---|---|
| poster | Black, 120–180 px | titles on ink cards, the one big word of a scene |
| sign | Black, 56–72 px, white on an ink plate with a coloured left band | station names, labels (`前端`, `微服務`, `API`) |
| board | Black, 64–96 px on flap tiles | counters, statuses, takeaway rows |
| body | Bold, 40–48 px | chips, card lines, questions |
| UI texture | Medium, ≥ 28 px unless marked as texture | prices, quantities inside the phone |

Full-width punctuation keeps its full width (no tight tracking across ，。？). `lang="zh-Hant-TW"`.
Nothing a viewer must read is under 40 px. Text never moves while it is being read.

## The recurring cast

- **小單** — the order slip: white slip, tangerine cap, 3 px ink outline, two dot eyes, small
  mouth, two short legs, torn bottom edge. At least 10 % of frame height in story shots. It acts:
  `neutral` (small smile), `curious` (eyes aside, head tilt), `waiting` (flat mouth, foot tap),
  `squeezed`, `alarmed` (round mouth), `happy` (arc eyes), `wrapped` (as a `請求` parcel). Squash on
  stops, stretch on starts. It stays in contact with the line (rounded line cap under its feet).
- **Stations** — a node on the line + an ink sign plate + a flat picture of what the place is in
  the tea shop: 前端 = the counter, 後端 = the bar, 資料庫 = the ledger, 儲存空間 = the stockroom
  shelves; in unit 2 the four services are smaller stations of the same family (menu board, order
  spike, till, bell). Pictures use the 3 px ink line with flat fills (tea tones + white), no
  shading, no perspective tricks.
- **Going inside a station** — when a scene is about one place, the camera pushes to its station
  and the picture opens into a larger flat illustration in the same language (the ledger's rows,
  the shelves, the bar's rule checks). This is how the analogy scenes are drawn; it is not a
  different style.
- **The phone** — crisp diagram of the Vortex 茶鋪 app, large (≥ 60 % of frame height when it is
  the subject), with real words on its screen.
- **The board** — a hanging split-flap sign. It carries counters, statuses, the three takeaway
  rows, and anything the system "announces". It shows `Vortex 茶鋪` when idle, never blank.
- **Field cards** — full-bleed ink with poster type and a tangerine episode badge: title,
  帶走三句話, 問研發的一句話, 下一集. These are the loud moments.
- **Step badges** — round tangerine badges ①–⑥ like line numbers; once placed they stay.
- **`示意` badge** — small ink tag at top-left during demonstrations.
- **Future network** — faint `#E5E7EB` lines and unnamed stations behind the story map: the
  stops of later episodes. They fill the frame quietly and get coloured as the course goes on.

## Section idioms

| Section | Idiom |
|---|---|
| Cold open | board + large phone, a concrete moment, one puzzle; ends on the ink title card |
| Explaining a place | arrive at the station on the line → go inside → come back out with the sign lit |
| Demonstration | the whole map, `示意` badge, step badges, a control desk for anything the narrator "changes" (sliders read like departure intervals) |
| Trouble | status grammar below; the board announces it |
| Recap | ink card, three rows flip in one at a time; then the question card; then the teaser back on the map; then the next-episode card |

Status grammar (locked): normal = solid line · slow = the line turns dashed and its sign gets a
yellow `慢` tab · waiting = 小單 in `waiting` at a station, a small clock on the plate · queued =
tokens lined up along the green line · failed = red strike across the node, line greyed beyond it
· replica = parallel tracks with the same station name and ×N on the plate.

## Motion language

- Lines draw at constant speed with eased starts and stops; a station pops as the line reaches it
  and its sign flips down a beat later; 小單 leads the line, never follows it.
- Camera: tracks along the line a beat behind 小單; pulls back to show the whole map at the end of
  an idea; pushes into a station to go inside. Pans carry the directional blur from the look test;
  zooms stay sharp; never three pushes in a row.
- Signature move (about three times per episode): the flap cascade on the board.
- Arrivals: from the frame edge, by flip, by line or mask reveal, or from oversize. Nothing fades
  up from nothing and nothing grows from scale 0. Exits are 40–50 % shorter than entrances.
- Ease by role: arrive `expo.out`, camera `power2.inOut`, exit `power3.in`, flips `back.out`
  with one overshoot at most.
- Composition: the line sits on a third, not the centre; 小單 and the active station are large;
  no shot where more than about a third of the frame is empty canvas (the future network and the
  board fill it).
- Every move lands on its word (cues.json). A hard hit (stamp, strike, flap landing on the key
  word) is a zero-frame set on the word.

## Sound (code-made)

A light, steady bed (marimba/pluck, about 100–110 BPM) that drops out for puzzles and returns for
answers; flap clicks, a soft station chime per arrival, one rising note per numbered step, a
stamp, a delay tone. Effects only where something visibly happens.

## Don't

- No dark void with floating elements (ink cards are full-bleed posters with type, not voids);
  no glow, particles, gradients, glass cards, shadows; no cream paper; no emoji; no stock icons.
- No red for anything that is working; no yellow fields; no colour outside the table.
- No frame where everything is centred; no three cards in a row; no bullet-point slides (recap
  rows live on the board/card and arrive with the voice).
- No tiny 小單, no unexplained legend, no blank board, no thin grey labels.
- No second copy of the narration on screen: on-screen words are names, statuses, numbers and
  the short lines given in STORYBOARD.md, exactly as written there.
- No real brands, vendors or UI trademarks in the story scenes other than the course's own brand
  (Vortex by VIVOTEK, see Brand below); demonstrations carry `示意`. Real technology and vendor names
  appear only inside `研發術語` cutaways, under the rules of that section.

## Brand (user instruction, 2026-11-14)

The course is a Vortex by VIVOTEK training series for Vortex product managers.

- **Logo files** (official, from www.vortexcloud.com; never redrawn, recoloured, stretched, rotated,
  cropped or animated in pieces): `brand/vortex/vortexcloud-logo.svg` on the canvas `#FAFAF7`,
  `brand/vortex/vortexcloud-logo-white.svg` on ink `#111827`. Sources and the official style guide's
  rules are in `brand/vortex/SOURCES.md`. The logo sits only on a plain canvas or ink field, never
  over pictures or lines; clear space around it is at least the height of its cloud symbol; it is
  never under 32 px high. It arrives and leaves whole (cut, mask or with its card), never by scale.
- **Corner mark:** the lockup 40 px high in the bottom-right corner, 40 px from both edges, on every
  scene. The bottom-right 290 x 120 px of the frame is reserved for it (the logo's full clear space): on map scenes that rectangle
  is a plain canvas tab; on ink cards the white lockup sits in the same place on the card's ink.
  Nothing a viewer must read sits under it.
- **Loud moments:** the title card and the next-episode card carry the white lockup at 64 px high
  instead of the corner size.
- **The shop** is `Vortex 茶鋪` (was 波波茶舖): on the shop sign, the phone app's header and the
  board's idle state, and in the narration. It is still a fictional tea shop and keeps `虛構案例`.
  On the flap board Latin letters take half-width tiles, so `Vortex 茶鋪` is five tile-widths.
- The palette above is unchanged (the user chose course branding without recolouring). Vortex blue
  appears only inside the logo.

## 研發術語 (user instruction, 2026-11-14)

The course teaches general cloud architecture; these cutaways add the words R&D uses and one-line
Vortex references (COURSE.md `## Focus`). They are asides in the same look, not a second style.

- **Cutaway.** The story stops on its own frame (a plate), a flap wipe (the board's flap cascade,
  full frame, 8 frames) opens a plain canvas, and the ink tag `研發術語` sits top-left for the whole
  aside (same family as `示意`). It ends with the same wipe back onto the story's next frame. The
  order line, 小單 and the tea-shop station pictures stay in play, so the aside still reads as a
  stop on the line. 小單 acts in every aside (carries signs, reacts to long names).
- **Order inside an aside, always the same:** the idea's bilingual station sign → the common
  choices → the Vortex reference. Background first, name second.
- **Bilingual station sign.** Like a real station sign: the Chinese name in sign type over the
  English R&D term on a second line (`前端` / `Front end`, `資料庫` / `Database・DB`). English second
  lines are Black, at least 44 px, sentence case; acronyms stay upper case.
- **Common choices** are text chips only (ink outline, body type): `React` `Vue` `Angular`, `MySQL`
  `PostgreSQL`, `AWS` `Azure` `Google Cloud`. No third-party logos, ever. A row label in ink-2 names
  the row (`常見的框架`, `常用的語言`).
- **AWS tile.** The official AWS Architecture Icon (files in `brand/aws/icons/`, used byte-identical:
  never redrawn, recoloured, cropped, rotated or animated in pieces) at 96 px or larger on a white
  tile with a 3 px ink outline, the service's short name as written on the Vortex diagram beside or
  under it in sign type (`S3`, `Lambda`, `DynamoDB`, `API Gateway`, `Amazon MQ`), and where the
  column header does not already say what it is, a second line of at most six characters (`CDN`,
  `防火牆`, `寄 Email`). The icon's own colours are the only colours outside the palette, and only
  inside tiles. A tile arrives whole and snaps into place; it never fades up or scales from zero.
- **Vortex reference plate.** A canvas plate with a 3 px ink outline reading `Vortex 參考` beside the
  official Vortex by VIVOTEK lockup (Brand rules apply: plain field, clear space, never under 32 px).
  It marks every statement about the real product and is never used for the tea shop. A small
  `Vortex 參考` mark (text only) may sit beside a tile.
- **The term card.** One board that fills through the course: columns `前端` `入口` `後端` `資料庫`
  `儲存` `登入` `訊息` (more columns may be added by later units), each holding the AWS tiles
  introduced so far; slots not yet introduced are faint `#E5E7EB` outlines with no names (the
  future-network idiom). In unit 1 it gets the title `簡化的雲端架構圖`. It is a map of general
  roles with Vortex's names in it, not a copy of the Vortex diagram.
- **Wording about Vortex** follows COURSE.md `## Focus`: `Vortex 用的是` only for what R&D
  confirmed; otherwise `Vortex 的架構圖上有`.
- All other rules hold inside an aside: palette roles, type sizes (nothing to read under 40 px),
  motion language, the reserved bottom-right corner, no second copy of the narration on screen.

### From unit 3: terms are woven into the scenes (2026-11-14)

Units 1 and 2 were finished before the terms were asked for, so their terms sit in cutaways. From
unit 3 on there is no cutaway: the story does not stop.

- The tag `研發術語` slides in top-left when a scene starts naming things and leaves when it stops;
  it may come and go several times in a unit. While it is up, the same grammar applies: bilingual
  station sign (the place's own sign flips to two lines in place), text-only chips for common
  choices, official AWS tiles, the `Vortex 參考` plate or mark for statements about the real product.
- A term lands on its spoken word, in the place where the idea is being shown, and stays readable
  for at least 1.5 s before anything else arrives.
- The term card appears once per unit, near the end, to take that unit's new tiles (narrated in
  one sentence). It uses the later-units layout of the kit; the whole card may be texture, but each
  new tile is readable as it lands.
- Recurring props introduced for units 3–4: the crate (an image: sealed, padlock, version label),
  the box on a treadmill (a running container; lamp green / grey / red), the bin (a discarded
  container), the drawer (a volume, plugged into a box), the safe (secrets), the directory board
  (DNS). They are drawn in the station-picture language (3 px ink, flat tea-tone fills) and keep
  their meaning for the rest of the course.
- Voice (user, 2026-11-14): "we should feel emotional and carry audience's attention (but not
  exagerrated)". Scripts carry a baseline emotion per scene and one or two tagged turns; the
  picture answers each turn (小單's expression, a hit on the board, the bed dropping out).
