# frame.md — 痔瘡手術衛教 · 直式 9:16（小桃的痔瘡日記）

Concept: a warm **sticker-comic diary** on the clinic's cream page. Information is set like a good patient
booklet (serif headlines, calm sans labels); the jokes are set like stickers (rounded 粉圓 lettering, thick
plum outlines, bouncy motion). Funny never means crude: no fluids beyond one small coral drop, no real
anatomy, no cartoon on a real person's photo.

## Palette (brand, unchanged from the 16:9 film)
| Role | Hex | Use |
|---|---|---|
| canvas | `#FCFAF9` | page (shared at root) |
| blush | `#FBEFF0` / `#FBE2E3` | panels, glows |
| ink (plum) | `#230C33` | headlines, outlines of every sticker |
| ink-2 | `#5B4A66` | secondary text |
| coral | `#EB666C` | focal shapes, 痔痔, stamps, progress fill (large only) |
| coral text | `#D55C62` / `#C2414A` | coral words in headlines / small coral text |
| teal | `#096B72` | calm/safe cues, ticks, sphincter, chapter tags |
| mint | `#DDF1EC` / `#92D1C3` | conservative care, recovery, leaf of 小桃 |
| peach | `#FFD9CF` → `#F7A29E` | 小桃's body (sticker gradient) |
| butter | `#F2B04B` | sparkles, sweat highlights (accent of accent, tiny) |

## Type
- Headlines: Noto Serif CJK TC 700, 96–132px, plum, one coral word.
- Labels/body: Noto Sans CJK TC 500/700, 40–60px (never under 34px).
- Comic: Huninn (jf open 粉圓) 56–140px, plum fill or coral fill with a 10–14px cream stroke (paint-order).

## Layout (1080×1920)
- Top: story-style progress bar (7 segments, y≈178) + chapter tag pill (y≈214).
- Headline zone y 270–600. Stage y 620–1460. Floor line ≈ y 1470; below it a blush floor band with
  ambient shapes and the clinic name (decorative only; platform UI may cover it).
- Safe box for anything that must be read: x 64–944, y 230–1500.
- Stickers: 5px plum outline, soft ground shadow ellipse. Cards: radius 40px, 3px `#EBC9CC` border,
  shadow `0 30px 70px rgba(35,12,51,.10)`. Photos: radius 44px or arch top, 6px cream frame.

## Motion
- Information: power3.out / power2.out 0.5–0.8s. Mascots: back.out / elastic, squash-and-stretch, blinks,
  idle bob. Stamps SLAM (power4.in, then a 2-frame shake).
- Scene seams: vertical push — outgoing rises and blurs out, incoming rises from below (0.8s, power2.inOut),
  one direction for the whole film (up, like scrolling the diary).
- Every reveal lands on its spoken cue (cues.json); nothing moves on a wall clock.

## Don't
- No captions bar, no gradient text, no left-edge accent stripes, no identical card grids.
- No blood beyond a single small coral drop, no scalpels or needles in close-up, no realistic anatomy.
- No 「無痛」「保證」 on screen, no prices/testimonials/recurrence stats.
