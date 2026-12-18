# Design stage — TREATMENT.md, look tests, craft rules

Contents: §1 TREATMENT.md and its template (palette, type roles, section idioms, motion,
texture, don't) · §2 look tests · §3 craft rules · §4 render spec

The goal is video that is beautiful, elegant and eye-catching. Elegance comes from restraint and
consistency: a small palette, a few type roles, one motif and one motion language. Eye-catching
comes from a few earned moments of contrast: one rare accent, one signature move, and hooks that
hit. Fun comes from a few planned beats of surprise or play that the story has earned, not from
more effects. Decide these before any frame code. Most "AI-looking" video comes from deciding them per
scene.

The numbers below are defaults for TREATMENT.md, not lint failures: a treatment may break one on
purpose and say why. Methods are adapted from mexicat/pdoom-video (MIT), JohnHeibel/ClaudeAnimationBase
(MIT), alchaincyf/huashu-art-motion (MIT), Take One and cinetic (MIT), Tejashmakwana/motionmaxxing
(Apache-2.0) and W3C clreq. No code is copied. Nothing comes from unlicensed repos (e.g.
JohnHeibel/PDoomVideo).

Contents: 1. TREATMENT.md (the template) · 2. Look tests · 3. Craft rules · 4. Render spec.

## 1. TREATMENT.md (one per film, before the storyboard)

Write `$P/TREATMENT.md` (for HyperFrames, also link it as the engine's `frame.md`/design spec).
Template; the reference implementation is `videos/hemorrhoid-surgery-tw/hf/frame.md`:

```markdown
# TREATMENT — <title>
Logline: <one sentence: what the viewer feels and learns>
Concept angle: <the visual world in one phrase, e.g. "溫柔的晨光診間">
Motif: <one object/shape/gesture that travels through every section and changes with the story>
Opening ↔ ending: <how the last frame rhymes with the first>

## Palette (hex tokens)
| Role | Hex | Use |
| canvas | | background |
| ink / ink-2 | | text |
| signal | | THE accent: focal shapes, the hook, large text only |
| rare accent | | owned by ONE moment (~2 s) — the climax/punchline; nowhere else |
| support (≤2) | | secondary meaning (e.g. calm/safe) |

## Type roles
| Role | Font, weight, size | Use |
| display / hook | | titles, chorus words, key numbers |
| body / lyric | | narration captions, verse lyrics |
| mono / label | | data, "the machine", annotations |

## Section idioms
<per section/chapter: its visual idiom inside the shared palette/type/grain — e.g. verse = intimate
close type, chorus = full-frame scale, bridge = stripped to one colour>

## Motion language
Easing family, entry style, the ONE primary transition, the signature move (used ~3 times),
transition vocabulary (3–5 kinds per film, each caused by something on screen), camera rules.

## Texture
Grain (seeded per frame), vignette, halation/glow — amounts.

## Don't
<the list that keeps it on-brand: forbidden colours, effects, imagery, words>
```

Start the Don't list from the defaults that make a film look generated, each named (HyperFrames
spec.md): a dark void with floating elements; glow and particles; purple-blue or mesh gradients
and glass cards; the cream-paper serif-and-mono look; everything centred, or fading and sliding
up; text that moves while it is read; three cards in a row; a title over a dimmed screenshot.
Name the patterns: "avoid a generic AI look" only swaps one default for another. Add whatever
each review round catches.

## 2. Look tests (before building the whole film)

Build three ~20 s looks of the **hook moment** (the chorus for an MV, the key reveal for an
explainer), each a distinct treatment, plus a plain baseline. Render them at delivery size. Compare
them with the review pack (references/review.md), pick one and record it in BRIEF.md. This is not an
approval gate: show the user the stills as a progress update. Pause only if they asked to choose.
A design-off for an act that stays weak (three designers with story, camera and rhythm biases, plus
one judge) costs four sub-agents. Offer it to the user; never run it by default.

## 3. Craft rules

**Motion** (measured in professional motion design; numbers at 30 fps):
- Median move ~10 frames (0.33 s). Landings ease out; exits ease in; overshoot is rare (< 10 %).
  Ease by role: arrive `expo.out`, camera `power2.inOut`, exit `power3.in`; exits run 40–50 %
  shorter than entrances.
- Nothing grows from scale 0. Arrive from oversize, from the frame edge, or by a mask reveal.
  Transform entries beat opacity fades.
- Cut on motion, not on rest. At most ~3 frames of total stillness, except deliberate holds. A long
  static hold gets a slow push-in.
- End hold 0.6–1.4 s.
- One read at a time. Fast actions, slow meanings.
- Camera is punctuation: fast pushes only for reveals, turns, key numbers and jokes. Never three
  push-ins in a row.
- Speed limits:
  - Text being read moves ≤ ~3 px/frame.
  - Anything faster than ~12 px/frame gets motion blur.
  - Faster than ~80 px/frame: redesign the move.
- Motion blur only on 1–3 snap beats per section (slams, whips). Never on text being read, slow
  drifts or fades.
  - Default: a cheap per-element blur keyed to velocity. Use CSS `filter: blur()` or a directional
    smear copy, animated with the move.
  - Multi-sample (sub-frame) blur: HyperFrames' motion-blur reference or `@remotion/motion-blur`.
    It multiplies Chrome captures (16 samples ≈ 16× render time). Use it only on short spans, and
    time a 5 s test first. Never apply it film-wide on this 16 GB Mac.

**Colour and texture:**
- Gradients get grain or dither, or they band after YouTube re-encodes. Grain is seeded from the
  frame index, never `Math.random()`.
- One signal colour; the rare accent appears once.
- Check contrast: `hyperframes check` runs WCAG by default.
- Grading: `hyperframes grade-compare --luts a.cube,b.cube` or `@remotion/effects` `lut`; registry
  `grain-overlay`, `vignette`, `light-leak`.

**Traditional Chinese typography** (W3C clreq, Taiwan conventions):
- Punctuation sits centred in the character square, horizontal text has no hanging punctuation,
  and two adjacent full-width marks compress to 1.5 em.
- Line-start ban: 、，。：；！？ and closing quotes or brackets. Line-end ban: opening quotes,
  brackets and 《.
- Han↔Latin/numeral spacing ≤ ¼ em: CSS `text-autospace: normal`, `text-spacing-trim: trim-start`,
  `font-feature-settings: 'halt'` on titles. Set `lang="zh-Hant-TW"`.
- Line length is a whole multiple of the font size.
- Free TC fonts (all OFL; installed as Homebrew casks):
  - Noto Sans/Serif CJK TC.
  - Source Han Sans/Serif VF.
  - GenSeki Gothic, GenSen Rounded, GenYo Min (Taiwan-tuned Source Han derivatives).
  - jf open-huninn 粉圓: rounded, friendly.
  - LXGW WenKai TC: handwritten kai.
- Self-host and subset to the glyphs used (`videos/hemorrhoid-surgery-tw/hf/tools/subset_fonts.sh`).
- Never fake bold or italic CJK: use a real weight.
- Lengths: on-screen text in explainers ≤ 8 characters per beat where possible; lyric lines ≤ 12–14
  characters.
- Vertical setting (`writing-mode: vertical-rl`) is a legitimate look for titles and quotes, not
  for running text.

**Lyric choreography (MV):**
- Highlighting never runs ahead of the voice; at most ~0.4 s of dim anticipation.
- Hooks slam word by word; verses run as karaoke; never both treatments on the same line.
- Verses are intimate, choruses open up, and the bridge strips everything down. Each repeat of the
  chorus escalates (plan all of them, 4 steps).
- Give a big lyric a calm area of the frame. Alternate subtitle-sized and huge lyrics; the hook is
  the loudest type in the film.
- One lyric layer on screen (no burned subtitles over kinetic lyrics).

**Explainer shot table** (STORYBOARD rows):

`time | concrete object (noun) | what it does (verb) | camera | on-screen text (≤ 8 chars) | engine`

Every visual beat lands on its spoken keyword. The full handoff format (purpose, reads, holds and
a beat table cued by quoted narration) is the animation map in [delegation.md](delegation.md) §2.

**Feeds and hooks:**
- Frame 0 is a finished picture: no fade-in from black on autoplay feeds.
- Safe zones (px, at 1080×1920 / 1920×1080; top/bottom/left/right):
  - IG Reels: 220/340/60/180
  - YT Shorts: 220/280/60/160
  - YT landscape: 120/60/60/300
- Must-read text ≥ 48 px on 1080×1920.

## 4. Render spec

Default: **1920×1080 at 30 fps**, delivery quality (HyperFrames CRF 16).

| Exception | When | How |
|---|---|---|
| 60 fps | Kinetic/lyric MV with fast type, and only after a timed 20 s test render shows the full render fits the time available | `--fps 60`; record the test timing in BRIEF.md |
| 4K | Only when the user asks for a YouTube 4K deliverable | `--resolution landscape-4k` (supersampled, same composition) |
| 9:16 feed version | Reels/Shorts/TikTok | a second project at 1080×1920, 30 fps, included in the review pack. Never crop or blur-pad 16:9 (references/portrait-vertical.md) |
| Manim | Math scenes | `-qh --fps <brief> -r 1920,1080`; in 0.22, `--format` replaces `-g/-i` |

Record size and fps in BRIEF.md and pass them to `verify.py --expect-size/--expect-fps`. If render
workers die on 16 GB, use `--low-memory-mode`.
