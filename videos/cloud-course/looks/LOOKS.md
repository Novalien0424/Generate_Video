# Look tests — one hook, three treatments

The course (COURSE.md) needs one look that carries nine short e-learning videos about how a cloud
product works, told through 波波茶舖 (a fictional bubble-tea ordering app). Bar: beautiful, elegant,
eye-catching, and fun to watch. Audience: Sales Engineers and Technical PMs (adults at work; playful
is welcome, childish is not).

Each look builds the same 20-second silent test at 1920×1080, 30 fps (600 frames), from unit 1's
cold open. It must show the three things every later scene is made of: the product UI on a phone,
the system as a place the order travels through, and a title card.

## The 20 seconds (same for every look)

| Time | What the viewer sees | Words on screen (Traditional Chinese, exactly) |
|---|---|---|
| 0.0–6.5 s | A phone showing the 波波茶舖 app: one drink in the cart (珍珠奶茶), a 送出訂單 button. A tap lands at ~1.5 s. A counter runs 1 → 2 → 3 秒 (finished by ~5.0 s). The screen changes to the confirmation. Frame 0 is already a finished picture (no fade from black) | `波波茶舖` `珍珠奶茶` `送出訂單` → `訂單成立` |
| 6.5–14.0 s | The order ticket 「小單」 (a small character made from an order slip; simple, appealing, not babyish) leaves the phone and travels through the system. Four places appear as it reaches them, each with its name: 前端 → 後端 → 資料庫, then a side trip to 儲存空間. The path it took stays drawn behind it | `前端` `後端` `資料庫` `儲存空間` |
| 14.0–20.0 s | Title card. The path or the character resolves into it. Hold the last ~1.2 s still | `第 1 集` `一個雲端產品，實際由什麼組成？` and small: `雲端產品是怎麼跑起來的` |

The middle section is the heart: it is the idiom the whole course will use for "a request moving
through a system". Give it the most care.

## Look A — 茶舖剖面 (isometric cutaway)

The system is a small building seen in isometric cutaway, like an architectural model of a tea
shop: the counter at the front is 前端, the bar behind it is 後端, a ledger room is 資料庫, a
stockroom is 儲存空間. The phone stands in front as a large object. 小單 rides a ticket rail (like
the order rail in a kitchen) from room to room; the rail it has travelled lights up.
- Palette: canvas pale mint `#EAF4F1`; ink `#18322F`; signal tangerine `#FF6B3D` (小單, the lit
  rail, the tap); supports milk-tea `#C9A27E` and matcha `#7FB77E`; rare accent cobalt `#2F5BEA`
  for one moment only (訂單成立).
- Shapes: flat vector isometric (no gradients on faces: three flat tones per material), thin
  ink outlines only on the character and UI. Rooms assemble piece by piece when first reached.
- Type: a rounded Traditional Chinese display face if one is installed locally (jf open 粉圓 /
  GenSen Rounded), else Noto Sans TC Black; Noto Sans TC Medium for labels.
- Motion: things are built and placed (drop in from above with a small settle, slide along
  rails); the camera glides between rooms; one signature move: the room "lid" lifting to show
  inside.

## Look B — 封膜海報 (bold flat poster)

Flat, loud, graphic: big type, big simple shapes, full-bleed colour fields that change by section,
like a well-designed tea-brand poster in motion. Motifs from the cup: the round seal film (封膜),
the fat straw, and pearls. The system is drawn as thick straw-like pipes between four big round
"lids" (前端、後端、資料庫、儲存空間); 小單 slides through the pipes and the pearls roll behind it as the
trail. The straw punching through a seal film is the signature transition.
- Palette: field yellow `#FFD23F`; ink `#1B1B1B`; signal strawberry `#FF4F5E`; supports taro
  `#8E7CC3` and milk white `#FFF8EC`; pearls are ink. Rare accent: mint `#2EC4A6`, one moment only
  (訂單成立). Sections may swap the field to milk white or ink, never a gradient.
- Shapes: geometric, thick, no outlines, no shadows except one hard offset shadow style.
- Type: Noto Sans TC Black at poster scale (titles 140–200 px), tight tracking; labels Bold.
- Motion: punchy and rhythmic: slams, hard cuts on motion, masks and wipes made from the round
  seal shape; type arrives by mask or from oversize, never by fading up.

## Look C — 路線圖 (transit map)

The system is a transit map: thick coloured lines, round station nodes, clean signage. The four
places are stations (前端、後端、資料庫、儲存空間) on a white field; 小單 is a small token/train that
runs along the line, and the line draws itself as it goes. Platform-style signs carry status text
(a sign that flips to `訂單成立`). The phone is drawn in the same crisp diagram language.
- Palette: canvas `#FAFAF7`; ink `#111827`; the order line is the signal, red `#E4002B`; the photo
  line (to 儲存空間) blue `#0072CE`; a third line colour green `#00A651` is reserved for later
  units; rare accent signal-yellow `#FFD100`, one moment only (訂單成立).
- Shapes: uniform line weight (about 14 px lines, 3 px details), 45°/90° geometry only, generous
  white space, small precise icons. No shadows.
- Type: Noto Sans TC Bold/Black for station names and titles; tabular numerals for counters and
  signs.
- Motion: lines draw at constant speed with eased starts and stops; stations pop as the line
  reaches them; signs flip; the camera tracks along the line and pulls back to reveal the whole map
  for the title.

## For every look

- Not allowed: dark void with floating elements; glow, particles, mesh or purple-blue gradients,
  glass cards; the cream-paper serif-and-mono look; everything centred; everything fading and
  sliding up; three cards in a row; text that moves while it is being read; emoji; stock icons that
  clash with the look. Nothing grows from scale 0.
- Traditional Chinese text exactly as given; no other words on screen except tiny UI texture
  (prices, quantities) that fits the app.
- Fonts are local files subset to the glyphs used; GSAP is vendored; no network at render time.
  The previous course has both ready to copy: `videos/ai-collab-course-v5/hf/shared/` and
  `videos/ai-collab-course-v5/scripts/fonts.py`.
