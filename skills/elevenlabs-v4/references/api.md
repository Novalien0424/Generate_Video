# ElevenLabs API reference: Eleven v4 narration, timing, SFX, music

Researched 2026-10-23 from the official docs, API reference, changelog, pricing pages and blog; changelog re-checked
2026-11-13; fact-checked 2026-11-29 (changes cite S54–S64). No paid endpoint was called.

How this repository's tools use the API is in `SKILL.md` (`scripts/el.py`, `scripts/voice_qa.py`); these reference files are
the service contract and the research behind it.

Conventions:
- `[Sn]` points to the source list in `api-sources.md`. Doc pages carry no page date, so the date given is the retrieval date
  (2026-10-23, or 2026-11-29 where marked). Blog posts, the changelog and the terms pages show their own dates.
- **UNVERIFIED** marks a claim the official sources do not state. Many of these are my inferences or rely on secondary
  sources. Test them before relying on them.
- **CONFLICT** marks a point where two official sources disagree.

## Contents

Open only the file that holds the section you need; `[Sn]` tags resolve in `api-sources.md`.

| § | Title | File | Read when |
|---|---|---|---|
| 0 | Quick reference | [api-quick.md](api-quick.md) | you need an endpoint, a price or an output format fast |
| 1 | Eleven v4 TTS | [api-tts.md](api-tts.md) | choosing the model, request limits, voice settings, tags, pronunciation |
| 2 | Timing and alignment | [api-timing.md](api-timing.md) | timing captions from TTS, Forced Alignment, Speech to Text |
| 3 | Continuity across requests | [api-tts.md](api-tts.md) | splitting a long narration, stitching, replacing a segment |
| 4 | Output formats and tiers | [api-tts.md](api-tts.md) | picking an output format for the plan |
| 5 | Pricing, credits, quota | [api-account.md](api-account.md) | estimating cost, reading quota, key limits and spend caps |
| 6 | Voice discovery | [api-voices-sfx-music.md](api-voices-sfx-music.md) | finding, previewing or adding a voice |
| 7 | Sound Effects | [api-voices-sfx-music.md](api-voices-sfx-music.md) | generating SFX |
| 8 | Music | [api-voices-sfx-music.md](api-voices-sfx-music.md) | generating music, stems, licence terms |
| 9 | Rate limits, errors, retries, retention | [api-account.md](api-account.md) | 429s and errors, retries, retention, keys, MCP |
| 10 | Syncing a code-rendered video to TTS | [api-timing.md](api-timing.md) | building captions and visual cues from timings |
| 11 | Directing emotion with v4 | [api-emotion.md](api-emotion.md) | writing tags and punctuation, stability, an emotion map |
| S1–S64 | Sources | [api-sources.md](api-sources.md) | an `[Sn]` tag needs its URL or date |
