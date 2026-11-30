# ElevenLabs API: quick reference

Holds §0 Quick reference (endpoints, prices, output formats). `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## 0. Quick reference

### 0.1 Endpoints

| Purpose | Method + path | Key params | Cost | Src |
|---|---|---|---|---|
| TTS + char timing | `POST /v1/text-to-speech/{voice_id}/with-timestamps` | body: `text`, `model_id`, `language_code`, `voice_settings`, `seed`, `previous_text`, `next_text`, `previous_request_ids`, `next_request_ids`, `pronunciation_dictionary_locators` (≤3), `apply_text_normalization`, `audio_effects`, `use_pvc_as_ivc`; query: `output_format`, `enable_logging` | per character (v4 API $0.08/1k) | S4, S10 |
| TTS stream + timing | `POST /v1/text-to-speech/{voice_id}/stream/with-timestamps` | same body; returns a stream of JSON chunks | same | S5 |
| TTS (audio only) | `POST /v1/text-to-speech/{voice_id}` | same body; returns the audio file | same | S6 |
| Forced alignment | `POST /v1/forced-alignment` (multipart) | `file`, `text` | Speech to Text rate, so $0.20/h by inference (UNVERIFIED, §2.4); `el.py` estimates $0.22/h | S8, S9, S10, S57 |
| Subscription/quota | `GET /v1/user/subscription` | none | no charge documented (UNVERIFIED that it is free) | S14 |
| History list | `GET /v1/history` | `page_size` (≤1000), `start_after_history_item_id`, `voice_id`, `model_id` (needs `source`), `date_after_unix`, `date_before_unix`, `sort_direction`, `search`, `source` (`TTS`/`STS`/`Flows`) | no charge documented | S15 |
| History item | `GET /v1/history/{history_item_id}` | returns `request_id`, `text`, `settings`, `alignments`, `character_count_change_from/to`… | no charge documented | S15 |
| History audio | `GET /v1/history/{history_item_id}/audio` | none | no charge documented | S15 |
| History bulk download | `POST /v1/history/download` | `history_item_ids[]`, `output_format` (`wav` or default) | no charge documented | S15 |
| My voices | `GET /v2/voices` | `search`, `voice_type`, `category`, `language[]`, `accent`, `gender`, `age`, `use_cases[]`, `page_size` (≤100), `next_page_token`, `voice_ids[]` | free read (no charge documented) | S16 |
| Voice Library search | `GET /v1/shared-voices` | `language`, `accent`, `locale`, `gender`, `age`, `use_cases[]`, `descriptives[]`, `category`, `search`, `featured`, `min_notice_period_days`, `include_custom_rates`, `include_live_moderated`, `sort`, `page`, `page_size` (≤100); **filters require an API key** | free read; rate-limited (§6) | S17, S58, live 401 |
| Accent vocabulary | `GET /v1/voices/accents` | `language`, `model_id` | free; worked unauthenticated on 2026-10-23 | S19, S33 |
| Add a library voice | `POST /v1/voices/add/{public_user_id}/{voice_id}` | body `new_name` (req), `bookmarked` | no credit charge documented; does **not** use a custom voice slot | S18, S12 |
| Sound effect | `POST /v1/sound-generation` | `text`, `duration_seconds` (0.5–30), `prompt_influence` (0–1, default 0.3), `loop`, `model_id`; query `output_format`, `enable_logging` | API $0.12/min (S10); UI: 200 credits per generation with automatic duration, 40 credits/s with a set duration (S10 tooltip, S21) | S20, S21 |
| Music | `POST /v1/music` | `prompt` XOR `composition_plan`, `music_length_ms` (3,000–600,000), `model_id` (`music_v1` default but deprecated, `music_v2`, `music_v2_5` recommended), `force_instrumental`, `seed` (plan only), `finetune_id`, `store_for_inpainting`, `sign_with_c2pa`; query `output_format` (`auto` default) | API $0.15/min; paid plans only | S22, S10, S23, S1 |
| Music plan | `POST /v1/music/plan` | `prompt`, `music_length_ms`, `source_composition_plan`, `model_id` | **free (no credits)**; tier rate limits apply | S24 |
| Stem separation | `POST /v1/music/stem-separation` (multipart) | `file`, `stem_variation_id` (`two_stems_v1` or `six_stems_v1`, the default); returns a ZIP; high latency | price not published (UNVERIFIED) | S61 |
| Voice Isolator | `POST /v1/audio-isolation` (and `/stream`) | an audio file up to 500 MB and 1 h; not for vocals in music (§8) | $0.12/min | S62, S10 |
| Usage stats | `POST /v1/workspace/analytics/query/usage-by-product-over-time` (legacy `GET /v1/usage/character-stats` is deprecated) | time window, metric | read | S52 |

All calls authenticate with the `xi-api-key` header [S28]. Regional hosts: `api.us.elevenlabs.io`, `api.eu.residency.elevenlabs.io`,
`api.in.residency…` and `api.sg.residency…` [S4].

### 0.2 Prices (API, USD, excluding tax) [S10, retrieved 2026-10-23]

| Product | API rate | Notes |
|---|---|---|
| Eleven v4 TTS (`eleven_v4`) | **$0.08 / 1k chars** | "~$0.08/minute" assumes about 1k chars per minute, an English-based estimate (see §5.3 for Mandarin) |
| Eleven v4 Turbo (`eleven_v4_turbo`) | **$0.04 / 1k chars** | real-time variant |
| v3 / Multilingual v2 | $0.08 / 1k | |
| v3 Conversational / Flash / Turbo | $0.04 / 1k | |
| Speech to Text, every Scribe model (since 2026-11-17) | $0.20 / hour batch, $0.22 / hour realtime | Forced Alignment is "same rate as STT" [S8] but not listed, so its $0.20/h is UNVERIFIED [S57] |
| Sound Effects | $0.12 / minute | the same page's FAQ says SFX is "billed per generation" (ambiguous) |
| Music | $0.15 / minute | finetune $1.50 |
| Plans/month | Free $0, Starter $6, Creator $22, Pro $99, Scale $299, Business $990 | S11 |

### 0.3 Output formats and plan gating [S4, S6, S20, S11]
- Default: `mp3_44100_128`.
- `mp3_44100_192` requires **Creator or above**.
- PCM and WAV at **44.1 kHz** (`pcm_44100`, `wav_44100`) require **Pro or above**.
- TTS formats: `mp3_22050_32`, `mp3_24000_48`, `mp3_44100_32/64/96/128/192`, `opus_48000_32/64/96/128/192`,
  `pcm_8000/16000/22050/24000/32000/44100/48000`, `wav_8000…wav_48000`, `ulaw_8000`, `alaw_8000`.
  The **streaming-with-timestamps** endpoint lists no `wav_*` formats [S5].
- UNVERIFIED: whether `pcm_48000`/`wav_48000` are gated. The reference text names only 44.1 kHz. Low-rate WAV/PCM
  (22.05/24/32 kHz) also appears ungated, but that is equally unverified.
- **CONFLICT:** the plans page lists Creator with "128 & 192 kbps" in its comparison table but puts "192kbps quality
  audio" on the Pro card [S11]. The API reference says Creator+ [S4]; follow the API reference.

---
