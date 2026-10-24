---
title: 用 AI 協作投影片：從一句要求，到能開會的提案（V5 動態版）
status: revision-4-rendering
language: zh-TW
engine: hyperframes
engine_pin: hyperframes@0.8.186
workflow: general-video
flow: automation
storyboard: no
type: explainer (online training course)
style: Delta kinetic
route: ours (HyperFrames HTML + GSAP 3.14.2), chapter projects in hf/ch01…ch10
size: 1920x1080
fps: 30
---

# Brief

**Request (2026-10-23):** make a new, energetic online training video that mostly follows
`AI協作思考_V11.md`, not necessarily every line, presented the best way. Every generated slide
version is flipped page by page (about 2 s a page) before the key slides are examined. Fun and
smooth to watch. ElevenLabs is authorized for the voice; the picture follows the audio's pace.
Research current HyperFrames/Remotion practice first, build a system-wide ElevenLabs v4 skill,
and run a solid QA.

**User answers (2026-10-23):**
- Look: **Delta kinetic** (Delta blue/white brand, slides as moving cards, camera pushes into key
  regions, marker highlights, kinetic titles, light music bed and flip SFX).
- Length: tight and energetic; **the ElevenLabs narration sets the length**. Emotion is directed
  so that energy lifts only at important points.
- Voice: audition, then pick → **Yu (Taiwan Mandarin, `fQj4gJSexpu8RDE2Ii5m`)**, chosen by
  measured audition (record in `work/voice/audition-metrics.json`); the earlier course brief
  asked for a Taiwanese male voice speaking as the instructor.
- De-AI pass (speak-human-tw): user chose 「全部套用」 for all 8 suggested fixes.

**Approval basis:** the story is the already-approved V11 nine-part course; this version tightens
the narration (SCRIPT.md) under the user's instruction to present it the best way. The `< >`
lines in V11 are the instructor's own words and are kept word for word (homophone typo fixes only:
協做→協作, 剪報→簡報).

**Inputs:** `input/source/` (V11 + Slides_V1–V7, symlinks to the 2026 project; Drive folder
`2026_Internal_Course` re-listed 2026-10-23: unchanged), 89 slide renders `input/slides-hd/`,
Delta Visual Explainer kit, Copilot UI reference.

**Providers and spend:** ElevenLabs only (authorized by the user: "I auth you to use eleven Labs API
to generate audio"). TTS `eleven_v4`: 4 auditions + 52 segments (est. US$0.39). The user confirmed on
2026-10-23 that this is **personal use**, so ElevenLabs Music individual-use terms apply and Remotion
stays a valid engine; the bed is three `music_v2_5` instrumental acts (est. US$1.99), SFX are
synthesized in code. Total ≈ US$2.37 upper bound; details in COST.json. No video-generation APIs.

**Timing:** `work/narration.wav` is the clock (`scripts/timeline.py`), `work/timeline.json` holds
every section's frame-exact start/duration; every slide page in a flip is exactly 60 frames.
Captions: `work/captions.srt/json` from the ElevenLabs character alignment (jieba word breaks).

**Rendering:** one HyperFrames project per chapter, rendered with
`--experimental-fast-capture=false` (macOS capture bug #5415), joined with FFmpeg, then
`compose.py` adds voice + ducked bed + SFX and burns the captions.

**Delivery (2026-10-23):** user chose "Add V5 next to V4" in Drive `2026_Internal_Course`
(1piQnQUcjPEGbQV9wevfvhSdYwcs4kGDX): `AI協作思考_V5動態版.mp4` + `AI協作思考_V5動態版_逐字稿.txt`; the V4 pair is
untouched. Video copied through Google Drive for desktop (installed and signed in by the user on 2026-10-23).

**Revision 4 (2026-10-24):** user asked to explain two names that appear without context: an on-screen
link note for 說人話 in S22, and a new section S30 (after the 第六輪 card) on how Delta Visual Explainer is
made — give Copilot the Delta template, ask for a skill, add it via 選擇技能 → 管理技能 → 新增技能, call it with @.
Narration approved as written; V5 on Drive to be replaced in place.
