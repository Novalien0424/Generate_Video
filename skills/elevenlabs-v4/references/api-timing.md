# ElevenLabs API: timing, alignment and syncing video

Holds §2 Timing and alignment and §10 Syncing a code-rendered video to TTS. `[Sn]` sources are in `api-sources.md`; conventions (UNVERIFIED, CONFLICT) are in `api.md`.

## Contents

- 2. Timing and alignment
  - 2.1 `POST /v1/text-to-speech/{voice_id}/with-timestamps` [S4]
  - 2.2 Streaming variant [S5]
  - 2.3 How tags appear in alignment
  - 2.4 Forced Alignment API [S8, S9]
  - 2.5 Speech to Text (Scribe) [S56, S57, S59]
- 10. Syncing a code-rendered video to TTS (practical; my engineering advice unless cited)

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
