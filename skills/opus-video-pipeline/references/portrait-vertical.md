# Portrait (9:16) versions of an existing explainer — what worked (2026-10-05)

Learned building the 1080x1920 remake of `videos/hemorrhoid-surgery-tw` (project `hf-portrait/`).

## Set-up
- A new aspect is a **new HyperFrames project** next to the old one (`hf-portrait/` beside `hf/`), sharing
  `../work/` (narration.wav, cues.json, lyrics.json, transcript.json). Never crop a 16:9 render: a 9:16 crop keeps
  608 of 1920 px. Same voice clock → no re-recording; music bed and compose flags stay the same.
- Size: 1080x1920 @ 30 fps is the delivery size for Reels/TikTok/Shorts/LINE VOOM; 4K only helps YouTube Shorts.
  Keep the portrait cut under 3:00 (Reels/Shorts limit).
- Tooling that paid off: `tools/chars.py` (sticker SVG library: one function per character/prop, expression
  layers toggled by opacity) + `tools/build.py` (expands `<!--@ peach("id", w=…) -->` placeholders in `src/sNN.html`,
  injects `CUE` = cues.json + extra word cues found in transcript.json, shared CSS/JS helpers, writes index.html).
  Render a sticker test sheet with headless Chrome before using the characters.

## Layout rules for phone feeds
- Must-read text inside x 64–944, y ~340–1450 (feed UI covers the right edge and the bottom ~400 px); nothing
  that must be read under 48 px. Decorative floor/brand below y≈1470.
- Frame 0 must be a finished picture (autoplay in a feed): no fade-in at t=0, only a small settle.
- One stage per scene that changes state (not a deck of cards); vertical push-up seams.
- A "camera scroll" scene needs a clipped viewport (`overflow:hidden` from y≈340 plus a top mask gradient),
  otherwise earlier content slides under the progress bar; reveal the next section's heading only on its scroll.

## HyperFrames check gotchas (v0.8.132)
- Sub-composition roots must be styled by their id (`#s01-root {…}`), not a shared class → `subcomposition_root_styled_by_class`.
- Big stacked CJK serif numerals (line-height 1) trip `content_overlap` because the font's content box is ~1.45 em;
  put `data-layout-allow-overlap` on the text elements themselves (on a `<g>` it is ignored).
- Dashed SVG strokes: a dasharray draw-on overwrites the dash pattern; reveal them with scale/opacity instead.
- Two tweens on one property overlapping by even 0.1 s → `overlapping_gsap_tweens`; leave gaps.
- Wrapping ambient floaters raise `rotation_pivot_drift` warnings (false positive); harmless.

## Medical-ad humour checks (Fable review caught these)
- No ✓ next to an outcome (e.g. sphincter safe) — reads as a guarantee. No numbers on gag props (battery %, years).
- Crop clinic photos away from anatomy models; never draw on a real person's photo.
- Gags must not make first-line advice look futile or put down other care; a "verdict" stamp contradicts
  "decide together" — use a sticker. Point lasers/instruments at the target tissue, never across the sphincter.
- End card: licensed institution name + address + disclaimer inside the safe box.
