# BRIEF — 雲端基礎影片課程（cloud-course）

type: explainer (e-learning course, one video per unit)
style: 波波線 — transit-map look (look test C) with poster cards and tea-shop station pictures; TREATMENT.md, chosen 2026-11-14
route: ours — HyperFrames HTML + GSAP
engine: hyperframes
engine_pin: hyperframes@0.9.41
workflow: general-video
flow: automation
storyboard: no
size: 1920x1080
fps: 30
language: zh-Hant-TW (Traditional Chinese, Taiwan usage)
captions: no burned subtitle bar; soft subtitle track + separate transcript (AGENTS.md default)

## Request (user, 2026-11-13)

"What I want is a trad chinese video elearning course for cloud fundamentals. This course is TOO
biased toward cloud VMS, I only want CLOUD VMS as an example when everything is learned."
"You need to read everything and rethink, restructure the course, then make the first video and
also use elevenlabs for speech. The course need to be fun, interesting with full motion video to
enhance learining experience. you need to plan this chapter by chapter. Start by doing chapter 1 &
chapter 2 and I will audit when ALL is done."
"The goal here is to produce very best high quality and fun/interesting videos."
The eight-unit outline the user supplied is the course structure (COURSE.md).

## Revision request (user, 2026-11-14) — units 1 and 2 remade with R&D terms

The user likes the style and pace and asked for additions, not changes: "你不用去改原來已經產生的片段，
而是自然地把這個影片添加這些東西進去". The PMs must also learn the terms R&D uses: map to the
architecture Vortex actually uses ("不需要百分之百對應"; the provider must match: AWS), bring every
service name out after a plain introduction ("常見的 front-end 架構可能有 React、Vue 等等 … 而 Vortex 因為
選擇了 AWS 架構，所以很有可能是這個"), not categorically ("你不需要非常斬釘截鐵地說這些後端的架構").
Then, in the same session: "Purpose of this course again is full cloud architecture understanding …
the Vortex architecture itself is not that important" and "the "General Cloud architecture
understanding" is the course's FOCUS, NOT Vortex. Our original course outline and chapters is
percect, we just need to add Vortex reference and especially專有名詞的解釋".

- Sources: `input/vortex-architecture/` (two architecture diagrams and
  `VORTEX_User_Org_Privilege_Summary.md`, copied from Drive `AI_Stuff/AI_Course/Vortex_Architecture`).
- What was done: five `研發術語` scenes added between existing scenes (ch01: S03T, S07T, S07U, S09T;
  ch02: S04T, S07T), each its own HyperFrames group; existing groups are not rebuilt or re-rendered
  (their renders are cut at the insert points). Rules: COURSE.md `## Focus`, TREATMENT.md `## 研發術語`.
- Official AWS Architecture Icons in `brand/aws/` (see its SOURCES.md for the permission text).
- Voice for the new scenes: same ElevenLabs voice and settings, under the existing US$3 cap for
  units 1–2 (standing instruction "also use elevenlabs for speech").

## Units 3 and 4 (user, 2026-11-14 evening)

"yes this is good … Now I auth you to proceed and produce chapter 3 and 4." Voice: "the elevenlabs
voice API fee is not concern, remember that we should feel emotional and carry audience's attention
(but not exagerrated)": ElevenLabs narration for this course proceeds without a per-batch question;
spend is still recorded in COST.json. Vortex's back end is written entirely in Go (user).

## Decisions made without asking (the user audits at the end)

- Audience: Sales Engineers and Technical PMs who work with R&D; no coding (from the reference
  package's README).
- Running example: Vortex 茶鋪, a fictional bubble-tea ordering app. The real product Vortex appears as a
  one-line reference in the 研發術語 cutaways (2026-11-14) and as the worked example of the closing unit.
- Length: about 5–6 minutes per unit; the narration sets the length.
- One sub-project per unit: `ch01/`, `ch02/` … each with SCRIPT.md, FACTS.md, STORYBOARD.md,
  `work/`, `hf/`, `renders/`. Course-level files (COURSE.md, TREATMENT.md, `shared/`, `scripts/`,
  `input/`) sit here.
- Demonstrations are animated simulations of Vortex 茶鋪's system, labelled as 示意, not recordings.

## Approval

The user asked for units 1 and 2 to be produced and audited when all is done, so script, voice,
build and render proceed without intermediate approval. Scripts and FACTS.md are part of the audit
pack.

## Audio and spend

- Voice: ElevenLabs `eleven_v4`, voice Yu (Taiwan Mandarin, `fQj4gJSexpu8RDE2Ii5m`), the voice
  chosen by measured audition for the previous course. Authorized by the user: "also use
  elevenlabs for speech". No local demo voice step (the user chose ElevenLabs directly).
- Narration is the clock: `ch0N/work/narration.wav` + `ch0N/work/timeline.json`.
- Music bed and SFX: made by code (no paid music unless the user asks). Cap for ElevenLabs TTS on
  units 1–2: US$3; actual spend is recorded in COST.json.
- No video-generation APIs.

## Inputs

- `input/Cloud_VMS_Course_zh-TW_2026-11-13.zip` (sha256 2418ce59…b32757, 45,957,071 B, copied from
  Drive `AI_Stuff/AI_Course` on 2026-11-13), unpacked to `input/source/cloud_course_package/`.
