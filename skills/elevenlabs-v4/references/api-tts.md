# ElevenLabs API: Eleven v4 TTS, continuity, output formats

Holds §1 Eleven v4 TTS, §3 Continuity across requests and §4 Output formats and tiers. `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## Contents

- 1. Eleven v4 TTS
  - 1.1 Model IDs, limits, languages
  - 1.2 Taiwan-Mandarin accent
  - 1.3 voice_settings on v4
  - 1.4 Audio tags
  - 1.5 Other request fields
- 3. Continuity across requests
- 4. Output formats and tiers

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
