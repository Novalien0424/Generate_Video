# ElevenLabs API reference: Eleven v4 narration, timing, SFX, music

Researched 2026-10-23 from official ElevenLabs docs, the API reference, the changelog, pricing pages and the ElevenLabs blog.
No paid endpoint was called and no API key was read. I made only two unauthenticated GETs, both free: `GET /v1/voices/accents?language=zh`
returned 200 with data, and `GET /v1/shared-voices` with filters returned 401 ("You must be logged in to use filters").
Changelog re-checked 2026-11-13 (no paid call): no change to `eleven_v4` tags or `/with-timestamps`; the credit
minimum (§5.1) and SFX v3 (§7) are noted where they apply.
Fact-checked 2026-11-29 against the docs, API reference, changelog and pricing pages (no paid call); changes cite S54–S64.

How this repository's tools use the API is in `SKILL.md` (`scripts/el.py`, `scripts/voice_qa.py`); this file is the
service contract and the research behind it.

Conventions:
- `[Sn]` points to the source list at the end. Doc pages carry no page date, so the date given is the retrieval date
  (2026-10-23, or 2026-11-29 where marked). Blog posts, the changelog and the terms pages show their own dates.
- **UNVERIFIED** marks a claim the official sources do not state. Many of these are my inferences or rely on secondary
  sources. Test them before relying on them.
- **CONFLICT** marks a point where two official sources disagree.

## Contents

| § | Title | Read when |
|---|---|---|
| 0 | Quick reference | you need an endpoint, a price or an output format fast |
| 1 | Eleven v4 TTS | choosing the model, request limits, voice settings, tags, pronunciation |
| 2 | Timing and alignment | timing captions from TTS, Forced Alignment, Speech to Text |
| 3 | Continuity across requests | splitting a long narration, stitching, replacing a segment |
| 4 | Output formats and tiers | picking an output format for the plan |
| 5 | Pricing, credits, quota | estimating cost, reading quota, key limits and spend caps |
| 6 | Voice discovery | finding, previewing or adding a voice |
| 7 | Sound Effects | generating SFX |
| 8 | Music | generating music, stems, licence terms |
| 9 | Rate limits, errors, retries, retention | 429s and errors, retries, retention, keys, MCP |
| 10 | Syncing a code-rendered video to TTS | building captions and visual cues from timings |
| 11 | Directing emotion with v4 | writing tags and punctuation, stability, an emotion map |

---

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

## 1. Eleven v4 TTS

### 1.1 Model IDs, limits, languages
- `eleven_v4`: "our highest-quality model, ideal for content creation, audiobooks…" [S2, S41].
  `eleven_v4_turbo`: low-latency variant, median inference ~100 ms [S1, S2]. Both launched 2026-09-28 [S30, S34].
- **100,000 characters per request for `eleven_v4` and `eleven_v4_turbo`** since 2026-11-23 (was 10,000) [S58]; the
  Turbo figure is only in the changelog. Segments of 150–600 characters stay the working practice (§3).
- Text to Dialogue is a separate endpoint. Keep the total at or below **2,000 chars** "for reliable generation" [S49].
- Other current IDs [S1]: `eleven_v3` (5k limit), `eleven_v3_conversational`, `eleven_multilingual_v2` (10k),
  `eleven_flash_v2_5` (40k), `eleven_flash_v2` (30k). `eleven_turbo_v2_5` and `eleven_turbo_v2` are deprecated.
- v4 supports 90+ languages, including **Mandarin Chinese (`zh`)** and **Cantonese (`yue`)** [S1, S2].
  `language_code` takes ISO 639-1 codes, with ISO 639-3 for languages that lack one (`yue`, `ast`, `fil`, `ceb`…) [S1].
  It enforces a language for the model and the text normalizer and is ignored when the model does not support the
  code [S4]. The API has no `zh-TW` value; use `zh`.
- Traditional vs Simplified characters: **UNVERIFIED**. The docs say only "Mandarin Chinese". Test Traditional-character
  input, including mixed Chinese/English technical terms.
- Always send `model_id`, because the TTS endpoint defaults to `eleven_multilingual_v2` [S4]. V4 is a model name, not
  an API path; `/v4/...` paths do not exist.

### 1.2 Taiwan-Mandarin accent
- v4 "native accent handling" [S2]:
  - When the generated language matches the reference voice's language, "the original accent is preserved exactly".
  - When the languages differ, v4 produces native-sounding speech in the target language instead of carrying over
    the source accent. That is always on today; a toggle is a research project with no timeline.
  - So **an English voice speaking Mandarin will not sound Taiwanese.** Which Mandarin variety it produces is
    UNVERIFIED.
- The accent comes from the voice [S43]. Pick a voice trained on Taiwan Mandarin.
- The Voice Library has an explicit accent value. The live `GET /v1/voices/accents?language=zh` call on 2026-10-23
  returned `taiwan mandarin` (code `zh-taiwan-mandarin`, name "Mandarin (Taiwan)"), along with `beijing mandarin`,
  `singapore mandarin`, `standard` and three Cantonese accents [S19].
- Tags such as `[Taiwanese Mandarin accent]` can "try" to guide accent, but "results may vary" [S2]. Treat that as a
  fallback, not a plan.

### 1.3 voice_settings on v4
- v4 uses **two settings: Stability and Similarity** [S2, S41].
  - "Style and Speed sliders are not available in Eleven v4, and SSML is not supported" [S2].
  - The docs say nothing about `use_speaker_boost` for v4.
- **`clone_strength`** (0–1) is a real API field in `voice_settings` [S4] and in dialogue `settings` [S49]. It applies
  only to Professional Voice Clones fine-tuned for v4, and the docs recommend 0 for most use cases.
  `el.py plan` accepts it beside `stability` and `similarity_boost`.
- The shared schema still lists `style` (default 0), `speed` (default 1, range 0.7–1.2) and `use_speaker_boost`
  (default true) [S4]. Do not send them for v4.
  - **CONFLICT:** a help-center page says speed "is available for all voices and all models" [S44]. The v4-specific
    pages say it is not [S2, S41]; follow the v4 pages.
  - What the API does with `speed`/`style` sent to v4 (ignore or reject) is UNVERIFIED.
- `similarity_boost` (TTS) is the same control as `similarity` (dialogue `settings`) [S4, S49].
- Stability semantics [S2, S45]:
  - Lower values give "more expressive, varied delivery"; higher values keep the performance "closer to a fixed
    baseline".
  - Too low can produce "odd performances that are overly random and cause the character to speak too quickly".
  - Too high can give "a monotonous voice with limited emotion".
  - Defaults are stability 0.5 and similarity 0.75; "the most common setting" is about 50/75 [S45].
  - The docs give **no v4-specific numeric ranges** (see §11c).
- Similarity: higher values follow the reference voice more closely "at the cost of some naturalness". With a noisy
  reference it can reproduce artifacts [S2, S45].

### 1.4 Audio tags
- Syntax: square brackets, natural language, placed **before** the words they affect, e.g. `[curious]` or
  `[whispering, playful]` (commas combine directions) [S3, S35].
- Full guidance is in §11. Tags count toward billed characters [S38].

### 1.5 Other request fields
- `seed`: integer 0–4,294,967,295. "Best effort… Determinism is not guaranteed" [S4].
- `apply_text_normalization`: `auto` (default), `on` or `off`. It spells out numbers, dates and similar [S4, S51].
  - `apply_language_text_normalization` works only for Japanese [S4] and is deprecated since 2026-11-17 [S57].
  - Normalization adds latency [S51].
  - For a Mandarin script, the most reliable approach is to **write numbers, units and symbols out the way they should
    be spoken** [S51].
- `audio_effects` (added 2026-10-12): filter preset, distance, reverb environment, background noise bed and pan.
  Effects are free. Reverb and pan produce stereo and are rejected (400) for `pcm_*`/`ulaw_*`/`alaw_*` [S4, S31].
  Leave this null for clean narration that will be mixed locally.
- `use_pvc_as_ivc`: nullable with no default (2026-10-19) [S32]. Deprecated on Text to Dialogue since 2026-10-26 [S54];
  the TTS reference does not mark it deprecated [S4].
- Pronunciation:
  - **Inline IPA** for v4: wrap the IPA in slashes inside double quotes, e.g. `"/ˌbaɪoʊˈkemɪstri/"` [S3, S37].
  - **Pronunciation dictionaries** support both **alias and phoneme rules on v4** and v4 Turbo. Pass up to
    **3 locators per request** as `{pronunciation_dictionary_id, version_id?}` [S4, S37].
  - Dictionary matching is case-sensitive and the first match wins [S3].
  - **SSML `<phoneme>`, `<break>` and `<sub>` do not work on v4** [S3, S37].
  - SSML replacements on v4 [S37]: `<break>` becomes `[pause]`, an ellipsis or a line break; `<prosody rate>` becomes
    `[slowly]`/`[rushed]`; `<emphasis>` becomes capital letters or a delivery tag.
  - UNVERIFIED: IPA or dictionaries for **Mandarin** (tones, polyphonic characters such as 行/重). The documented
    examples are all English. For a mis-read Chinese term, try an alias rule that swaps in an unambiguous homophone
    first and audition it.
- Pronunciation dictionaries and tags change the billed character count [S38].
- `el.py` sends no `pronunciation_dictionary_locators`; with it, pronunciation is fixed in the text (`SKILL.md`,
  "Pronunciation fixes").

---

## 2. Timing and alignment

### 2.1 `POST /v1/text-to-speech/{voice_id}/with-timestamps` [S4]
Response 200 (JSON):
```json
{
  "audio_base64": "…",
  "alignment":            {"characters": ["…"], "character_start_times_seconds": [0.0], "character_end_times_seconds": [0.1]},
  "normalized_alignment": {"characters": ["…"], "character_start_times_seconds": [0.0], "character_end_times_seconds": [0.1]}
}
```
- `alignment` times each character of the **original text**. `normalized_alignment` times each character of the
  **normalized text**, e.g. after numbers are expanded. Both are nullable [S4].
- Times are seconds relative to the start of that request's audio. That is my reading of the example; each request
  starts at 0 (UNVERIFIED wording).
- The audio comes back base64 inside the JSON. Response headers carry `request-id` and `character-cost` (from the
  official stitching example [S7]), plus `current-concurrent-requests` and `maximum-concurrent-requests` [S1].
  - A `history-item-id` response header was announced in an older ElevenLabs blog post that now returns 404.
    **UNVERIFIED** today.

### 2.2 Streaming variant [S5]
- `POST /v1/text-to-speech/{voice_id}/stream/with-timestamps` streams `StreamingAudioChunkWithTimestampsResponseModel`
  objects, each with `audio_base64`, `alignment` and `normalized_alignment` for that chunk.
- Whether chunk times are absolute or chunk-relative is **UNVERIFIED**; check the first and second chunk.
- For request stitching, a streamed response must be read to the end before its ID can serve as context [S7].
- Offline video work gains nothing from streaming; use the non-streaming endpoint.

### 2.3 How tags appear in alignment
- **UNVERIFIED (not documented anywhere I found).** The docs never say whether `[tag]` characters or inline `/IPA/`
  appear in `alignment.characters`, or with what durations. They do not say whether `normalized_alignment` strips
  them. Third-party searches found nothing.
- Treat both cases as possible in code (see §10). Check against one cheap approved sample: compare
  `"".join(alignment.characters)` with the synthesis text, then with the tag-stripped text.
- Production takes show the tags inside `alignment.characters` (`SKILL.md`, "Timing and captions"); `el.py` drops
  tag spans before matching either way.

### 2.4 Forced Alignment API [S8, S9]
- `POST /v1/forced-alignment`, multipart: `file` (any major audio format) and `text` (plain string).
  - Diarization is not supported [S8, S9].
  - Do not wrap the text in JSON [S8].
- Response:
  - `characters[]` = `{text, start, end}`
  - `words[]` = `{text, start, end, loss}`
  - top-level `loss`, the average alignment loss [S9].
- Limits:
  - Max text 675,000 chars and max audio 10 h [S8].
  - **CONFLICT** on file size: 3 GB [S8] vs "less than 1GB" [S9]. Assume < 1 GB.
- Languages: the page lists the 29 "multilingual v2" languages, which include Chinese [S8].
  - How CJK "words" are segmented (per character or per lexical word) is **UNVERIFIED**.
  - Test with one short clip before relying on `words[]` for Chinese. `characters[]` is the safer level.
- Price: "same rate as the Speech to Text API" [S8]. STT batch is $0.20/hour since 2026-11-17 [S57], but the pricing
  page does not list Forced Alignment, so $0.20/h is UNVERIFIED. `el.py` estimates $0.22/h, a deliberate over-estimate.
  A 12-minute master is about $0.04 by my arithmetic. Subscription credits for STT are 330 credits/min in the UI [S11].
- Use it to re-time a **clean display transcript** against the **final mixed or edited master** after trims, crossfades
  or pickups. For speech, a local WhisperX alignment gives the same result at no cost.
- Songs: the docs page says nothing about singing. A blog post says Forced Alignment runs on the "Cue" model and covers
  lyric timing: on 22 songs (EN/FR/ES/DE) 92.7% of words were within 0.3 s, but the mean start error was 0.82 s; Mandarin
  singing is untested, and it does not say whether vocals were isolated [S60]. A candidate cross-check for sung lyrics,
  not ground truth.

### 2.5 Speech to Text (Scribe) [S56, S57, S59]
- `scribe_v3` and `scribe_v3_live` (2026-11-09) claim 27% fewer word errors than v2. They add
  `timestamps_granularity=character`, `secondary_language_codes` and `numbers_format`, and take files up to 5 GB.
- Spanish is in the ≤5% WER tier, Mandarin in the 5–10% tier. Nothing is stated about singing.
- **CONFLICT** on max duration: 15 h [S59] vs 10 h in the official skills repo [S63].
- Every Scribe model costs $0.20/h batch and $0.22/h realtime since 2026-11-17 [S57, S10]. `el.py` has no `stt` command.

---

## 3. Continuity across requests

- Fields on all four TTS endpoints [S4, S5]:
  - `previous_text`, `next_text`.
  - `previous_request_ids` and `next_request_ids`, **max 3 each**.
  - When both are sent, the request IDs win and the text is ignored.
  - "Results will be best when the same model is used across the generations."
- **Supported on `eleven_v4`:**
  - The official stitching guide's code uses `model_id="eleven_v4"` with `previous_request_ids` [S7].
  - The v4 launch post says "Request stitching… is also significantly more reliable in Eleven v4" [S34].
  - Stitching is **not** available for `eleven_v3` [S7].
- Constraints [S7, S4]:
  - Request IDs must be **no older than two hours**.
  - The earlier request must be fully processed, so stream bodies must be read to the end.
  - Stitching works on every plan **except** zero-retention mode: `enable_logging=false` disables history features,
    including stitching.
- Get the ID from the **`request-id` response header**. The official example uses
  `response.headers.get("request-id")` [S7].
  - The same ID appears in error bodies as `detail.request_id` [S26] and in history items as `request_id` [S15].
- Text to Dialogue gained the same fields on 2026-09-28. Its version is `future_text`, not `next_text`, and the text
  fields take max 100 chars [S30, S49].

**Recommended pattern for a long narration** (my synthesis of S7, S34 and S36):
1. **Prefer fewer, larger segments.**
   - "Eleven v4 works best when used for paragraphs or passages of text" [S36].
   - Generating one sentence per request isolates the model from context.
   - A 12-minute zh-TW script is roughly 3,000–3,600 Han characters (my estimate, see §5.3), which is well under one
     request (100k on v4).
   - Splitting is still useful for retakes and timing. A practical unit is one scene or beat of about 150–600 chars,
     not 45 single sentences.
2. Generate **sequentially** in one session, all within 2 h:
   - Pass `previous_request_ids` = the last ≤3 request IDs, in order.
   - Store each `request-id`, the payload digest and the response.
3. For the first segment, or after a gap of more than 2 h, use `previous_text` and `next_text`. These take plain text;
   send the clean neighbouring sentences without tags (UNVERIFIED whether tags help there).
4. To **replace a middle segment**:
   - Send `previous_request_ids=[…, id_{n-1}]` and `next_request_ids=[id_{n+1}, …]` [S4].
   - If those IDs are more than 2 h old, use `previous_text`/`next_text` instead.
5. Keep `voice_id`, `model_id`, `voice_settings`, `language_code` and `output_format` identical across segments. Vary
   only text and tags.

`el.py tts` follows steps 2–5: it sends the IDs of up to 3 completed neighbours on each side when they are under
110 minutes old, else their clean text (≤ 300 characters); `--no-stitch-ids` forces the text form.

---

## 4. Output formats and tiers
See §0.3.
- Recommended default for a code-rendered video: `mp3_44100_128` on any plan, `mp3_44100_192` on Creator+, and
  `wav_44100`/`pcm_44100` on Pro+.
- `pcm_*` is raw, headerless PCM. Prefer `wav_*` when a container is needed (UNVERIFIED: bit depth and channels are not
  stated).

---

## 5. Pricing, credits, quota

### 5.1 Plans and credits [S11, S12, S13]
- Monthly credits:

  | Plan | Credits |
  |---|---|
  | Free | 10k |
  | Starter | 30k |
  | Creator | 121k |
  | Pro | 600k |
  | Scale | 1.8M (3 seats) |
  | Business | 6M (10 seats) |

  Credits are shared across products [S11].
- In the UI, TTS costs 1 credit per character. "Generations made via API are discounted" [S38, S47].
- The API pricing page says "API usage is billed in US dollars, not credits" [S10]. It shows per-plan v4 inclusions
  equal to the plan fee at $0.08/1k: Free 10k, Starter 75k, Creator 275k, Pro 1,238k, Scale 3,738k and Business
  12,375k v4 characters [S10].
  - The exact credits-per-character for v4 API calls on each plan is **not published** (UNVERIFIED).
  - Measure it with the `character-cost` header and the `character_count` delta.
- Rollover: up to 2 months of unused credits while you stay on the same plan. A downgrade or cancellation forfeits
  them. The Free plan gets no rollover [S11, S12].
- Pay-as-you-go [S13]:
  - Prepaid, minimum $5, and expires after 12 months.
  - Used **after** subscription credits run out.
  - Optional monthly spend cap.
  - Service pauses at $0, with no overage.
  - Legacy usage-based billing still exists on old plans.
- Commercial use requires a paid plan. The Free plan is non-commercial and needs attribution [S12].
- No free regenerations through the API. The two free regenerations exist only on the website [S46].
- A request priced under one credit costs one credit (changelog check 2026-11-13).
- Some Voice Library voices carry a legacy **custom-rate credit multiplier**, e.g. 2×. Check `rate`/`fiat_rate` in
  library results [S17, S47].

### 5.2 Free quota-reading endpoints [S14, S15]
`GET /v1/user/subscription` returns these fields:
- `tier`, `status` (`trialing|active|incomplete|past_due|free|free_disabled`)
- `character_count` (used this period) and `character_limit`
- `next_character_count_reset_unix`, `billing_period`, `character_refresh_period`, `currency`
- `can_extend_character_limit`, `max_credit_limit_extension` (`"unlimited"`, `0` or int)
  - `allowed_to_extend_character_limit` and `max_character_limit_extension` are deprecated
- `current_overage`, `voice_slots_used`, `voice_limit`, `professional_voice_*`
- `can_use_instant_voice_cloning`/`can_use_professional_voice_cloning`, `open_invoices`, `next_invoice`,
  `pending_change`

Notes:
- The response has **no PAYG balance field**.
- Remaining included quota = `character_limit − character_count`. The values appear to be in **credits** despite the
  field names (UNVERIFIED).

`GET /v1/history` and `GET /v1/history/{id}`:
- An item includes `request_id`, `model_id`, `voice_id`, `text`, `settings`, `character_count_change_from/to`,
  `alignments{alignment, normalized_alignment}` and `output_format` [S15].
- **Music and SFX generations are not in history and cannot be retrieved through the API** [S15]. Save them at once.

Recovering an uncertain TTS request:
1. List with `source=TTS`, `voice_id`, `date_after_unix`.
2. Match on `request_id` when the error body gave one, else on text and time (the ledger learns the id only
   from a completed response).
3. Fetch `/history/{id}/audio`. The alignment is in the item JSON.
4. `el.py resolve --billed | --not-billed` closes the ledger entry; `tts --only ID` then takes the segment again
   (el.py does not rebuild a take from a history item).

History can lag a fresh generation slightly (old blog, UNVERIFIED today).

Cost of these reads: the docs state no credit charge for these GETs and describe them as account reads. Treat them as
free. The docs do not say so explicitly; still UNVERIFIED.

### 5.3 Estimating a ~12-min zh-TW narration (my arithmetic, UNVERIFIED rates)
- The official "1k chars ≈ 1 min" heuristic is English-based [S10]. Mandarin narration runs about 240–300 Han
  characters per minute (my estimate), so 12 min ≈ 3,000–3,600 characters before tags.
- At $0.08/1k one full pass is about **$0.25–0.30**. Three takes of every segment plus tags still come to about $1.
- CJK billing per character (1 vs 2) is **UNVERIFIED**; one third-party vendor counts CJK as 2. Bill from the
  `character-cost` header of the first approved request, not from `len(text)`. What the header measured in
  production is in `SKILL.md`, "Costs and environment".

### 5.4 Provider-side spend caps
API keys support [S48]:
- **scope restriction** (limit the endpoints a key can reach)
- a **credit quota** per key
- IP allowlisting
- expiry from 15 min to 30 days on user keys, and 15 min to 90 days on service-account keys (2026-10-26) [S54]

A per-member monthly credit limit is set with `PUT /v1/workspace/members/{user_id}/usage-limit`; personal limits count
API-key usage since 2026-11-09 [S56].

A dedicated key scoped to TTS, user and history reads, with a credit quota equal to the approved batch, gives a real
**provider-side ceiling**. The local helper's guard is client-side only. PAYG also has an optional monthly spend cap
[S13]. History downloads need the `speech_history_read` scope (2026-11-02) [S55], so a scoped key used with
`el.py history --download` must include it.

---

## 6. Voice discovery

- `GET /v2/voices` lists **your** voices: personal, workspace, saved library copies and defaults [S16].
  - Filters: `language[]`, `accent`, `gender`, `age`, `use_cases[]`, `voice_type` (`personal|community|default|
    workspace|non-default|non-community|saved`), `category`, `search`, `voice_ids[]` (≤100).
  - Paginate with `next_page_token` and `has_more`.
  - Items include `preview_url`, `labels`, `verified_languages[]`, `high_quality_base_model_ids` and
    `sharing.disable_at_unix`.
- `GET /v1/shared-voices` searches the **Voice Library** [S17].
  - For Taiwan narrators use `language=zh&accent=taiwan mandarin`. Accent values come from `GET /v1/voices/accents`
    [S19].
  - Also useful: `gender`, `age`, `use_cases=["…"]`, `descriptives=[…]`, `category=professional|high_quality`,
    `min_notice_period_days`, `include_custom_rates=false`, `sort=usage_character_count_1y|trending|cloned_by_count`.
  - Documented `use_case` values in examples are `audiobook` and `characters_animation`. The exact value for
    "educational" is UNVERIFIED, so filter client-side.
  - Filtering requires authentication: an unauthenticated call returned 401 `"You must be logged in to use filters."`
    (live, 2026-10-23).
  - Rate limit since 2026-11-23: 600 tokens/min, each request costing `1 + page*page_size//50` tokens [S58].
  - Fields to check per candidate:
    - `verified_languages[]`: `language`, `accent`, `locale`, `model_id` and a **per-language `preview_url`**
    - `rate`/`fiat_rate`: a non-null value means a credit multiplier
    - `free_users_allowed`, `notice_period`, `live_moderation_enabled` (adds latency) [S47]
- Previews:
  - `preview_url` points to static files on `storage.googleapis.com` [S17 example]. Fetching them makes no API call,
    and no credit charge is documented, so they are effectively free to listen to (inference).
  - A preview is the owner's sample, not your script on v4. Account-specific previews of your own text always cost
    credits [S46].
- Add a library voice with `POST /v1/voices/add/{public_user_id}/{voice_id}` and body `{"new_name": "…"}`. It returns
  `{voice_id}` [S18].
  - Library voices **do not use custom voice slots** [S12].
  - No fee is documented; the cost comes later as generation multiplied by the voice's `rate`.
  - Whether a library voice can be used through the API **without** adding it first is UNVERIFIED; adding is the safe
    path.
- Notice periods run from 30 days to 2 years. If the owner stops sharing, saved users keep access for the notice
  period. `disable_at_unix` is set on `GET /v1/voices/{id}` [S47].
  - For a reusable course voice, prefer `notice_period` ≥ 90–180 days (my recommendation).

---

## 7. Sound Effects [S20, S21, S32, S10]
- `POST /v1/sound-generation`. `model_id` is `eleven_text_to_sound_v2` (the API's default) or `eleven_text_to_sound_v3`
  (both listed on the API reference, checked 2026-11-28).
  - The docs have no description of v3 (UNVERIFIED differences).
  - v3 reached every workspace on 2026-11-02 [S55], but the API default is still v2, which is removed on 2027-03-01
    (changelog check 2026-11-13); `el.py sfx` defaults to v3 (not exercised with a paid call).
- `duration_seconds`: **0.5–30** [S20]. **CONFLICT:** the capability page says 0.1–30 [S21]. Null means the model
  picks the duration.
- `prompt_influence` 0–1, default 0.3. Higher follows the prompt more literally and varies less.
- `loop: true` makes a seamlessly looping effect.
- `output_format` (query) defaults to `mp3_44100_128`.
  - `wav_8000…wav_48000` were added 2026-10-19 [S32].
  - "WAV at 48 kHz for non-looping effects" [S21].
  - The same tier gates apply (192 kbps on Creator+, 44.1 kHz PCM/WAV on Pro+) [S20].
- `enable_logging` (ZRM, Enterprise only) was added 2026-10-19 [S32].
- Prices:
  - API: $0.12/minute [S10].
  - UI credits: 200 per generation with automatic duration; 40 credits/s when the duration is set [S10 tooltip, S21].
    The tooltip says "max 22 seconds", which is stale against 30 s.
- SFX are **not in history**, so save every response immediately [S15].

## 8. Music [S22–S25, S10]
- `POST /v1/music` returns an audio file.
  - Variants: `POST /v1/music/stream`, `POST /v1/music/detailed` (multipart: JSON metadata plus audio) and
    `/detailed/stream`.
  - `POST /v1/music/plan` creates a plan for free [S24].
  - Also available: video-to-music, stem separation, upload and finetunes [S29, S32].
  - Stem separation: `POST /v1/music/stem-separation`, multipart `file` and `stem_variation_id` (`two_stems_v1`, or
    `six_stems_v1` by default); returns a ZIP; the docs warn of high latency; price not published (UNVERIFIED) [S61].
  - For sung vocals use stems, not the Voice Isolator: it is "Not specifically optimized for isolating vocals from
    music" [S62].
  - `POST /v1/music/upload` with `with_timestamps` returns word timestamps for an uploaded song at the price of
    generating one, after a copyright check (half the cost is still charged if flagged). The official skills repo says
    Enterprise-only [S63]; the API page does not. Not usable for this work.
- Params:
  - `prompt` **or** `composition_plan`, never both.
  - `music_length_ms` 3,000–600,000, prompt only.
  - `force_instrumental`, prompt only.
  - `model_id`: `music_v1` (still the API default; deprecated, removed 2027-01-31), `music_v2`, `music_v2_5`
    (recommended; `el.py music` defaults to it) [S23, S1].
  - `seed`, plan only.
  - `output_format` default `auto`, which gives `mp3_44100_128` for v1 and `mp3_48000_192` for v2. Also
    `mp3_48000_240/320`, pcm and opus.
  - `respect_sections_durations`: v1 only; v2/v2.5 always enforce durations.
  - `store_for_inpainting`, `sign_with_c2pa`, `finetune_id`.
- Composition plan for v2/v2.5: `{chunks:[{text:"[Verse 1]\n…", duration_ms, positive_styles[], negative_styles[],
  context_adherence}]}`. The v1 schema is `positive_global_styles`/`negative_global_styles`/`sections` [S22, S23].
- **CONFLICT on length:** the API allows up to 600,000 ms (10 min) [S22, S24], while the docs say "maximum duration of
  5 minutes" [S23] and pricing says "5 minute duration limit" [S10]. Plan for ≤5 min per track.
- Price: API $0.15/min [S10]; UI 900 credits/min [S11]. **The Music API is for paid subscribers** [S23].
- Commercial terms: Music Terms Exhibit A, last updated 09 Oct 2026 [S25]:

  | Plan | API access | Downloads/month | Eligibility |
  |---|---|---|---|
  | Free | no | none | attribution required |
  | Starter | yes | 30 min | individual use only |
  | Creator | yes | 250 min | individual use only |
  | Pro | yes | 500 min | individual use only |
  | Scale | yes | 1,500 min | entities with < 10 employees |
  | Business | yes | 4,000 min | entities with < 50 employees |

  - Free to Pro are all restricted to **individual use**.
  - Streaming distribution is prohibited on Free and Starter.
  - Media rights on every non-Enterprise plan cover all online and offline commercial use **except film, TV, radio and
    Studio Games**.
  - Lossless or 192 kbps downloads require Pro+. Music concurrency is 2 on Starter–Pro and 5 on Scale/Business.
  - Exhibit A also caps generation minutes per month: Free 11, Starter 17, Creator 62, Pro 304.
  - Section 4.8(d) grants sync to audiovisual content; section 4.4 makes the user responsible for any AI-content
    disclosure a platform requires.
  - Prompts must not name artists, songwriters, songs, albums, publishers or labels.
  - **A corporate training video made for an employer may fail the "individual use only" eligibility on Pro and
    below.** Flag this to the user. This is a legal judgment, UNVERIFIED.

## 9. Rate limits, errors, retries, retention
- Concurrency by plan [S1, S27]:

  | Plan | Concurrency |
  |---|---|
  | Free | 2 |
  | Starter | 3 |
  | Creator | 5 |
  | Pro | 10 |
  | Scale | 15 |
  | Business | 15 |

  - The table is labelled "Multilingual v2"; Flash limits are double. **v4 is not listed** (UNVERIFIED which column
    applies).
  - Over the limit, requests queue at about +50 ms of latency; Enterprise is best-effort [S1].
  - Headers `current-concurrent-requests`/`maximum-concurrent-requests` [S1].
  - Free+PAYG gets Starter-level concurrency (3) [S13].
  - Since 2026-11-09, SFX concurrency is 4 (Free, Starter), 6 (Creator, Pro) and 8 (Scale, Business), with HTTP 429
    above it; Music is 2 on Starter–Pro [S56, S1].
- Error envelope: `{"detail": {type, code, message, status (legacy), request_id, param}}` [S26].

  | HTTP | Type | Codes |
  |---|---|---|
  | 400 | `validation_error` | `text_too_long`, `invalid_voice_settings`, `unsupported_model`, `invalid_output_format`… |
  | 401 | `authentication_error` | `invalid_api_key`… |
  | 402 | `payment_required` | `insufficient_credits` |
  | 403 | `authorization_error` | `feature_not_available`, `subscription_required`, `voice_access_denied`, `model_access_denied` |
  | 404 | `not_found` | `voice_not_found`, `history_item_not_found` |
  | 422 | validation | |
  | 429 | `rate_limit_error` | `rate_limit_exceeded`, `concurrent_limit_exceeded`, `system_busy` |
  | 500/503 | | |

- **CONFLICT on code names:** the help center uses `quota_exceeded` (400/401 page) and `too_many_concurrent_requests`
  [S27, S28]. Handle both name sets.
- Retry guidance [S26, S27]:
  - Rate limit: exponential backoff.
  - Concurrency: wait for in-flight requests to finish.
  - `system_busy`: "Generally, if you retry the request, it will succeed".
  - Whether a rejected 429 or 5xx is billed is **UNVERIFIED**. The project rule stands: never retry a paid request
    blindly. First check history for a matching `request_id` or text, and only then decide.
- Logging and retention [S29, S4]:
  - Retention is **on by default**.
  - Zero Retention Mode (`enable_logging=false`) is **Enterprise-only**. It disables history and request stitching, and
    covers `/v1/text-to-speech/*`, text-to-dialogue, `/v1/sound-generation` and the music generation endpoints.
- Keys [S48]:
  - Keys leaked to public GitHub are auto-disabled.
  - Use expiring, scoped keys with a credit quota.
- MCP and skills [S53, S63, S64]:
  - The local MCP server repo (`github.com/elevenlabs/elevenlabs-mcp`) is archived. Add the hosted server to Claude Code
    with `claude mcp add --transport http elevenlabs https://api.elevenlabs.io/v1/mcp`, then `/mcp` for OAuth.
  - Official skills: `npx skills add elevenlabs/skills` (12 skills, MIT, updated 2026-11-26).
  - The hosted MCP has no spend cap (per-tool approval in the client is the only control, and every retry is charged),
    returns signed links that expire in about 2 h instead of saving files, and documents no stitching ids, character
    alignment, forced alignment, stems or isolation. So `el.py` stays the paid path, and the MCP is only for browsing
    or designing voices.
  - `elevenlabs generate-skills` (a CLI that writes `SKILL.md` files offline) [S9 cookbook] could not be verified on
    2026-11-29: UNVERIFIED.

## 10. Syncing a code-rendered video to TTS (practical; my engineering advice unless cited)
1. **Keep three text layers per segment:**
   - `clean_text` for subtitles.
   - `synthesis_text` = clean text plus tags, inline IPA and pronunciation respellings.
   - `alignment.characters` as returned.
   - Build an explicit offset map from synthesis to clean. `el.py` records `clean_coverage` per take, and `captions`
     refuses a take below `--min-coverage` (default 0.97).
2. **Mapping algorithm:**
   - Strip tags with `\[[^\]]*\]` while recording which synthesis indices survive.
   - If `"".join(alignment.characters) == synthesis_text`, index directly.
   - If it equals the tag-stripped text, index through the map.
   - Otherwise use `difflib.SequenceMatcher` (or edit-distance alignment) between `alignment.characters` and
     `clean_text`, and fail when coverage is below 100%.
   - Do this because tag handling in alignment is undocumented (§2.3).
3. **Use `alignment`, not `normalized_alignment`, for captions.** Normalization can turn "2026" or "%" into spoken words
   whose characters no longer match the display text [S4, S51].
   - Use `normalized_alignment` only to check what was actually spoken.
   - In Chinese, write numbers the way they should be spoken, e.g. 二〇二六年 or 兩千零二十六年, to avoid ambiguity.
4. **CJK specifics:**
   - Each Han character, and each full-width punctuation mark, is one element in the arrays. Python `str` indexing by
     code point matches that; avoid byte offsets.
   - English words inside Chinese text come out character by character, so group consecutive ASCII into one word.
   - Normalize full-width and half-width punctuation consistently between the script and the synthesis text. Check
     whether the API echoes them unchanged (UNVERIFIED).
5. **Caption cues:**
   - Split clean text at 。！？；, then at ，、： when a line exceeds 18 Han characters (zh-TW convention; `captions --max-chars` default).
   - Cue start = first character's start; cue end = last non-punctuation character's end. Add about 80–120 ms of lead
     and tail, merge gaps under 200 ms, and enforce a minimum of about 0.8 s on screen.
6. **Visual cues:**
   - Put anchor markers in the script, e.g. `{{cue:chart_in}}`, that are removed before synthesis but recorded as
     clean-text indices.
   - Cue time = the anchor's character start plus the segment offset. Align motion "hits" to stressed syllables, i.e.
     the start of the key term.
7. **Global timeline:**
   - Segment offset = the cumulative **decoded** duration of the previous segments plus any inserted gaps.
   - Measure each decoded file (`ffprobe` on WAV or PCM).
   - MP3 encoder padding and priming (tens of ms per file) accumulates across many segments, so decode first or request
     `wav_44100`/`pcm_44100` on Pro.
   - Do not time-stretch the voice; adjust pauses between segments instead.
8. **After mixing or editing** (trims, retakes, room tone), re-align the final master: Forced Alignment API on the
   clean transcript at about $0.04 for 12 min, or local WhisperX. Rebuild captions from that, not from per-request
   timestamps.

## 11. Directing emotion with v4: energy only at the peaks

### 11a. Official audio-tag guidance
- **Placement and scope** [S35, S36]:
  - "Place a tag before the words it affects."
  - "When you add a tag, its emotion carries forward across the line, meaning you only need to introduce another tag
    when you want the delivery to shift."
  - Use **one tag per clause or phrase**: "Contrasting tags on the same words can blur the performance."
  - To change emotion mid-sentence, put a new tag before that clause.
- **Implication:** a peak tag keeps colouring later sentences until the next tag. **End every peak with an explicit
  return tag**, e.g. `[calm, even narration]`.
  - How far the effect carries across *requests* is undocumented. With stitching, the next request is conditioned on
    the previous audio (inference, UNVERIFIED), so open every segment with its baseline tag.
- **Combining:** put several directions in one bracket separated by commas, e.g. `[whispering, playful]` or
  `[nervous, trying to sound confident]` [S35].
  - Descriptive natural-language tags work: `[Quiet, measured narration]`, `[Warm, conversational tone]`,
    `[Building tension, measured pace]`, `[Gentle pause, then quiet realization]` [S2, S3].
- **Official v4 emotion families** [S35, blog 2026-09-30]:

  | Family | Tags |
  |---|---|
  | High energy | `[excited]`, `[playful]`, `[amazed]`, `[powerful]`, `[proud]`, `[optimistic]`, `[startled]` |
  | Heated | `[mad]`, `[aggressive]`, `[bitter]`, `[critical]`, `[repelled]` |
  | Tense | `[anxious]`, `[stressed]`, `[scared]`, `[threatened]`, `[vulnerable]`, `[confused]`, `[busy]` |
  | Low energy | `[tired]`, `[bored]`, `[distant]`, `[despair]`, `[let down]` |
  | Calm and reflective | `[peaceful]`, `[content]`, `[curious]`, `[thoughtful]`, `[trusting]` |
  | Delivery and volume | `[softly]`, `[quietly]`, `[hushed]`, `[whispers]`, `[shouts]`, `[booming]`, `[low, threatening]` |
  | Pacing | `[slowly]`, `[rushed]`, `[pause]`, `[long pause]`, `[drawn out]`, `[snappy]`, `[speedy]` |

  Other official examples: `[professional]`, `[reassuring]`, `[sympathetic]`, `[questioning]` [S3].
- **Risky tags for professional teaching:**
  - **Sound-effect tags** generate SFX: `[applause]`, `[clapping]`, `[footsteps]`, `[gunshot]`, `[thunder rumbling]`
    [S3, S35].
  - **Reactions** produce non-verbal audio: `[laughs]`, `[sighs]`, `[gasps]`, `[clears throat]` [S35].
  - **Experimental tags** are "less consistent across voices": `[sings]`, `[strong X accent]` [S3].
  - v4 is trained on both delivery and SFX, so an ambiguous tag "can occasionally be interpreted as a request for a sound
    effect". Write tags that describe **voice quality**, e.g. `[low, gravelly voice]` [S3].
  - A serious professional voice "may not respond well to playful tags like [giggles] or [mischievously]" [S3].
  - v4 sometimes adds stammers or groans on its own when the emotion calls for it [S35]. Listen for them at peaks.
- **Tags read aloud:** this "usually" happens when the model does not support tags or the brackets are wrong (parentheses
  or braces) [S35].
  - Whether **Chinese-language tags** such as `[興奮]` work is **UNVERIFIED**; every official example is English.
  - Keep tags in English inside Chinese text, and audition them.
- Tags guide delivery and do not guarantee it. "They're not perfect yet" [S2, S3]. When a tag misses, swap it for a
  neighbouring emotion (`[let down]` instead of `[despair]`) rather than rewriting the line [S35, S36].
- Without tags, "v4 infers emotion from context, meaning well-written passages will typically perform correctly even
  without tags" [S36]. That makes **untagged or lightly tagged text a valid baseline**.

### 11b. Punctuation, emphasis, sentence length, paragraphing
Official guidance:
- **Ellipses** add pauses and weight [S3].
  - On older models they also add "hesitation or nervousness" [S42].
  - Use them sparingly in confident teaching lines.
- **Dashes** are short pauses or cut-offs [S36, S42].
- **Exclamation marks** add intensity [S36].
- **Capitalization** increases emphasis [S3, S37].
- **Quotation marks** around a phrase add emphasis [S50].
- **Line breaks** and `[pause]` replace `<break>` [S37].
- "Text structure strongly influences output with v4. Use natural speech patterns, proper punctuation" [S3].
- "You can also add punctuation or **vary sentence length** to help further shape an output" [S36].
- The model reads the whole passage. "Context is key… it ties to preceding and succeeding text" [S50].

**Mandarin specifics are not documented (UNVERIFIED).** Practical adaptation:
- Unit letters (`GB`, `MB`) can be read as mainland unit words; the fix is in `SKILL.md`, "Pronunciation fixes".
- Capitalization does nothing for Han characters. It may make English acronyms be spelled letter by letter; avoid caps
  for emphasis.
- Use full-width 。，？！ and test `……` against `...` and `——` against `-`.
- For emphasis on a key term, try 「」 quotes (unverified analogue of the quotation-mark tip) or a short preceding
  clause such as 重點是， instead of tags.
- Short declarative sentences read as firm. Longer sentences with commas read as explanatory and calm.
- Use paragraph breaks between ideas to get natural resets.

### 11c. Stability on v4
- Officially, lower is "more expressive, varied delivery" and higher stays "closer to a fixed baseline" [S2].
  - Too low: "odd performances that are overly random and cause the character to speak too quickly".
  - Too high: "monotonous" [S45].
  - "For a more lively and dramatic performance… set the stability slider lower and generate a few times" [S45].
  - Default 0.5 [S4].
- **No official v4 numeric recommendation.** My suggested test grid for an energetic-but-professional teaching voice:
  - Baseline **0.50**.
  - Audition **0.40** (livelier) and **0.60** (steadier) on the same 3-sentence sample with one peak tag.
  - Keep similarity at 0.75. Raise it only if the Taiwan accent drifts; lower it if the voice sounds stiff.
  - UNVERIFIED: whether high stability damps how strongly tags are followed. That is the main thing the grid should
    reveal.
- Keep one stability value for a film's first takes. Vary the tags, not the settings, between segments. That keeps
  voice identity constant. The one exception is the retake of a flat take at 0.4 (SKILL.md), kept only when
  `voice_qa.py --against` measures it more varied.

### 11d. Emotion map method for a 12-minute lesson (proposal; tags from S3/S35 unless noted as mine)
1. **Baseline (about 85–90% of the runtime):** warm, clear, mid-pace. Open every segment with
   `[warm, clear, measured narration]`. This descriptive tag is mine, built on the official pattern
   `[Quiet, measured narration]`. Or use no tag at all and let context carry it.
2. **Peaks:** one or two turns per scene of 30–60 s (emotion.md; a turn only every two minutes measured flat and
   the user asked for more feeling without exaggeration). Scope each to 1–2 sentences, then reset to baseline.

| Peak | Purpose | Candidate tags | Then |
|---|---|---|---|
| Hook (first 15–30 s) | invite curiosity | `[curious]` (official), `[intrigued]` (blog example) | `[warm, clear, measured narration]` |
| Key reveal / "aha" | lift energy and confidence | `[optimistic]` or `[proud]` (official); for more lift `[excited]`, safest as `[quietly excited]` (mine, unverified) | reset tag |
| Warning / common mistake | seriousness without alarm | `[thoughtful]` (official), `[serious, measured]` or `[firm, concerned]` (mine); avoid `[anxious]`/`[scared]` | reset tag |
| Contrast / reasoning | slow down | `[slowly]` + `[thoughtful]`, an ellipsis before the punchline | reset tag |
| Takeaway / CTA | calm confidence | `[confident, encouraging]` (mine, cf. official `[reassuring]`, `[optimistic]`) | end segment |

3. Write the peak into the **words** as well: a rhetorical question, a short sentence, an exclamation. Tags amplify the
   text; they do not replace it [S36].
4. Budget: at most 1 tag per clause, about 1–3 tags per 300 characters, and never stack contrasting emotions [S35, S36].
5. Audition loop:
   - Use the same text neutral and tagged, blind A/B.
   - If a tag is ignored, swap in its neighbour.
   - If it is spoken aloud or produces SFX, rephrase it as a voice-quality description.

### 11e. Consistency when tags change between segments
- v4 "preserves speaker identity more reliably across generations, dialogue, narration, and regenerated lines" [S34].
  Request stitching is "significantly more reliable in Eleven v4" [S34].
- Use the same `voice_id`, `model_id`, settings and output format throughout. `seed` is best-effort only [S4].
- With `previous_request_ids`, the next segment is conditioned on the prior audio. After a peak segment, that may carry
  energy forward (inference, UNVERIFIED), which is why each segment opens with its baseline tag.
- If a peak sits mid-paragraph, the documented way is an inline tag plus a reset tag **inside one request**. Splitting
  a paragraph at the peak loses context (S36: v4 works best with passages). `el.py` sends the segment text as
  written, so inline peak and return tags reach the model.

---

## Sources (all retrieved 2026-10-23 unless a page date or another retrieval date is given)
- S1 Models (re-checked 2026-11-29): https://elevenlabs.io/docs/overview/models
- S2 Eleven v4: https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4
- S3 TTS best practices / Prompting Eleven v4: https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices
- S4 Create speech with timing: https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps
- S5 Stream speech with timing: https://elevenlabs.io/docs/api-reference/text-to-speech/stream-with-timestamps
- S6 Create speech: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- S7 Stitching multiple requests: https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching
- S8 Forced Alignment overview: https://elevenlabs.io/docs/overview/capabilities/forced-alignment
- S9 Create Forced Alignment: https://elevenlabs.io/docs/api-reference/forced-alignment/create (cookbook: https://elevenlabs.io/docs/eleven-api/guides/cookbooks/forced-alignment)
- S10 API pricing (re-checked 2026-11-29): https://elevenlabs.io/pricing/api
- S11 Plans pricing: https://elevenlabs.io/pricing
- S12 Billing: https://elevenlabs.io/docs/overview/administration/billing
- S13 Pay As You Go: https://elevenlabs.io/docs/overview/administration/pay-as-you-go
- S14 Get user subscription: https://elevenlabs.io/docs/api-reference/user/subscription/get
- S15 History: https://elevenlabs.io/docs/api-reference/history/list, …/history/get, …/history/get-audio, …/history/download
- S16 List voices (v2): https://elevenlabs.io/docs/api-reference/voices/search
- S17 List shared voices: https://elevenlabs.io/docs/api-reference/voices/voice-library/get-shared
- S18 Add shared voice: https://elevenlabs.io/docs/api-reference/voices/voice-library/share
- S19 Get voice accents: https://elevenlabs.io/docs/api-reference/voices/accents/get, plus live `GET https://api.elevenlabs.io/v1/voices/accents?language=zh` (2026-10-23)
- S20 Create sound effect: https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert
- S21 Sound effects overview: https://elevenlabs.io/docs/overview/capabilities/sound-effects
- S22 Compose music: https://elevenlabs.io/docs/api-reference/music/compose
- S23 Eleven Music overview (re-checked 2026-11-29): https://elevenlabs.io/docs/overview/capabilities/music (and composition plans: https://elevenlabs.io/docs/eleven-api/guides/how-to/music/composition-plans)
- S24 Create composition plan: https://elevenlabs.io/docs/api-reference/music/create-composition-plan
- S25 Music Terms (last updated 09 Oct 2026; re-read 2026-11-29): https://elevenlabs.io/music-terms
- S26 Errors: https://elevenlabs.io/docs/eleven-api/resources/errors
- S27 Help center 429: https://elevenlabs.io/docs/help-center/technical/api-error-code-429
- S28 Help center 400/401: https://elevenlabs.io/docs/help-center/technical/api-error-code-400-or-401
- S29 Zero Retention Mode: https://elevenlabs.io/docs/eleven-api/resources/zero-retention-mode
- S30 Changelog 2026-09-28 (v4 launch, stitching fields on dialogue): https://elevenlabs.io/docs/changelog/2026/9/28
- S31 Changelog 2026-10-12 (audio_effects): https://elevenlabs.io/docs/changelog/2026/10/12
- S32 Changelog 2026-10-19 (SFX WAV formats, enable_logging; use_pvc_as_ivc nullable): https://elevenlabs.io/docs/changelog/2026/10/19
- S33 Changelog 2026-07-27 (voices/accents endpoint): https://elevenlabs.io/docs/changelog/2026/7/27
- S34 Blog "Introducing Eleven v4" (published 2026-09-28, updated 2026-10-19): https://elevenlabs.io/blog/eleven-v4
- S35 Blog "The Eleven v4 Audio Tags list" (published 2026-09-30, updated 2026-10-15): https://elevenlabs.io/blog/elevenlabs-audio-tags-list
- S36 Blog "Emotional Text to Speech… with Eleven v4" (published 2026-09-28, updated 2026-09-29): https://elevenlabs.io/blog/emotional-text-to-speech-with-eleven-v4
- S37 Blog "Pronunciation dictionary guide… Eleven v4" (published 2026-10-01, updated 2026-10-15): https://elevenlabs.io/blog/pronunciation-dictionary-guide
- S38 How is character length calculated: https://elevenlabs.io/docs/help-center/account/general/how-is-character-length-calculated
- S39 Max characters: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/whats-the-maximum-amount-of-characters-and-text-i-can-generate
- S40 Audio tags with v3 and v4: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4
- S41 What is Eleven v4: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/what-is-eleven-v4
- S42 How can I add pauses: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-can-i-add-pauses
- S43 Select language and accent: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-i-select-the-language-and-accent
- S44 Can I change the pace: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/can-i-change-the-pace-of-the-voice
- S45 TTS playground (voice settings): https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech
- S46 Preview without losing quota: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/is-there-a-way-to-preview-audio-without-losing-quota-before-downloading
- S47 Voice Library help: https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-are-custom-rates-and-credit-multipliers, …/why-cant-i-use-some-voices-from-the-voice-library, …/what-is-a-notice-period, https://elevenlabs.io/docs/help-center/account/general/have-characters-changed
- S48 API keys: https://elevenlabs.io/docs/overview/administration/workspaces/api-keys
- S49 Text to Dialogue convert: https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert
- S50 How to produce emotions: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-to-produce-emotions
- S51 Numbers/normalization: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language
- S52 Usage: https://elevenlabs.io/docs/api-reference/analytics/workspace/usage, https://elevenlabs.io/docs/api-reference/legacy/usage/get
- S53 Changelog 2026-08-22 (hosted MCP): https://elevenlabs.io/docs/changelog/2026/8/22
- S54 Changelog 2026-10-26 (retrieved 2026-11-29, as are S55–S64): https://elevenlabs.io/docs/changelog/2026/10/26
- S55 Changelog 2026-11-02: https://elevenlabs.io/docs/changelog/2026/11/2
- S56 Changelog 2026-11-09: https://elevenlabs.io/docs/changelog/2026/11/9
- S57 Changelog 2026-11-17: https://elevenlabs.io/docs/changelog/2026/11/17
- S58 Changelog 2026-11-23: https://elevenlabs.io/docs/changelog/2026/11/23
- S59 Speech to Text overview: https://elevenlabs.io/docs/overview/capabilities/speech-to-text
- S60 Blog, Cue aligner (2026-10-28, updated 2026-11-05): https://elevenlabs.io/blog/cue-aligner
- S61 Separate stems: https://elevenlabs.io/docs/api-reference/music/separate-stems
- S62 Voice Isolator: https://elevenlabs.io/docs/overview/capabilities/voice-isolator
- S63 Official skills repository (updated 2026-11-26): https://github.com/elevenlabs/skills
- S64 MCP server and agent tooling: https://elevenlabs.io/mcp, https://elevenlabs.io/docs/eleven-api/resources/mcp-server, https://elevenlabs.io/docs/eleven-api/resources/agent-tooling
