# ElevenLabs API: voices, sound effects, music

Holds §6 Voice discovery, §7 Sound Effects and §8 Music. `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## Contents

- 6. Voice discovery
- 7. Sound Effects [S20, S21, S32, S10]
- 8. Music [S22–S25, S10]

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
