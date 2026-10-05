# frame.md — 鍾雲霓微創痔瘡診所 · 痔瘡手術衛教

Concept angle: **「溫柔的晨光診間」** — a calm, warm, editorial clinic film. Soft blush light on a cream page,
serif headlines like a well-made patient booklet, the clinic's real people and rooms. Nothing clinical-cold,
nothing graphic. The viewer should exhale.

## Palette (brand, from hemordr.com)
| Role | Hex | Use |
|---|---|---|
| canvas | `#FCFAF9` | page background (all scenes, shared at root) |
| blush | `#FBEFF0` / `#FBE2E3` | panels, soft glows, card fills |
| ink (plum) | `#230C33` | headlines, body text |
| ink-2 | `#5B4A66` | secondary text |
| coral (accent) | `#EB666C` | focal shapes, underlines, active states, large text only |
| coral-deep | `#C2414A` | coral used as small text (contrast) |
| teal | `#096B72` | calm medical cues: labels, checks, sphincter, "OK" states |
| mint | `#DDF1EC` / `#92D1C3` | soft success panels |

One accent hue (coral). Teal is the secondary "calm/safe" signal. No gradient text, no neon, no pure black/white.

## Type
- Headlines: **Noto Serif CJK TC** 600–700, 72–120px, tracking 0.02em.
- Body / labels / captions: **Noto Sans CJK TC** 400/500/700, 30–44px body, 24–28px labels.
- Fonts are subset to the glyphs used and embedded via `@font-face` (assets/fonts).

## Layout
- 1920×1080. Side margin 120px. Top band: chapter label left (y≈80), clinic mark right.
- Bottom 190px is the caption zone: no scene text below y=880.
- Zone layouts: text column left (≈ 40%), visual right; or full-width diagram band.
- Cards: radius 28–36px, 2px borders `#EBC9CC`, soft shadow `0 24px 60px rgba(35,12,51,.08)`.
- Photos: radius 32px or arch tops; slow Ken Burns (scale 1.0→1.06).

## Motion
- Calm energy. Entrances `power3.out` 0.5–0.8s (no overshoot), arrivals staggered ≤0.5s per group.
- Every visual beat lands on its narration cue (cue table in STORYBOARD.md).
- Ambient: background blush glows drift/breathe slowly (sine, low amplitude); grain texture fixed.
- Scene transitions: blur crossfade 0.8s, `sine.inOut` (one primary transition for the whole film).
- Captions: one layer, cream pill with plum text, bottom center.

## Don't
- No real surgical imagery, blood, or anatomy beyond clean geometric illustration.
- No prices, testimonials, statistics on recurrence, 「無痛」「保證」.
