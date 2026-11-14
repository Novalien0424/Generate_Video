---
name: elevenlabs-v4
description: Use when generating narration, voiceover or speech with the ElevenLabs API (Eleven v4, eleven_v4, ElevenLabs TTS), choosing or auditioning ElevenLabs voices (e.g. Taiwan Mandarin narrators), directing emotion with audio tags, syncing captions or video to TTS character timestamps, checking ElevenLabs quota or spend, recovering a lost generation from history, or considering ElevenLabs sound effects or music.
---

# ElevenLabs v4

A stdlib-only CLI wraps the API: `python3 SKILL_DIR/scripts/el.py [--env-file PATH] <command> --help`
(`SKILL_DIR` = this skill's folder, e.g. `~/.claude/skills/elevenlabs-v4`; the global `--env-file`
goes **before** the subcommand).
Free: `check` (key present, quota, v4 available) · `voices` (Voice Library search) · `add-voice` ·
`previews` · `plan` (validate + cost) · `captions` · `history` (recover by request id).
Paid: `tts` · `sfx` · `music` · `forced-align`, each needing `--max-usd` and `--authorized-by`.

## Spend rule (non-negotiable)

An API key, a free allowance or a skill request is never permission to spend. Run a paid command only
after the user explicitly authorizes ElevenLabs for this job; quote the batch first (`plan` prints
characters and USD) unless the user already authorized the work, and record their own words in
`--authorized-by`. No automatic retries: an interrupted request stays "submitted" in the ledger until
`history --request-id` recovers it. Never print the key; it is read from `$ELEVENLABS_API_KEY`, an
owner-only `.env`, or the Keychain item `ELEVENLABS_API_KEY`.

Music: Starter–Pro terms are individual use only; Scale covers entities under 10 employees, Business
under 50; film/TV excluded. For a company video, compose music in code or get the user's licence call
(`music` refuses without `--license-ok`). Music and SFX are not kept in history: save on return.

## Workflow

1. `check`, then `voices --language zh --accent "taiwan mandarin" --out voices.json` (accent values:
   `GET /v1/voices/accents`). v4 keeps a voice's accent only when voice and script share a language.
2. Audition 2–4 voices on one ~150-char line holding a question, an English term, a number, one peak
   and a return to calm. Pick by listening; if you cannot listen, measure (ASR error, pitch/loudness
   lift on the peak line vs the calm line, pace) and say that it was measured, not heard.
3. Write a batch (`assets/batch.example.json`): one segment per scene or beat (150–600 chars beats
   45 single sentences), `model_id: eleven_v4`, `language_code: zh`, only `stability`
   (0.5 default; 0.4 livelier, 0.6 steadier) and `similarity_boost` 0.75. v4 has no style/speed/SSML.
   Tags and spaces are billed characters too; `plan` counts them. `plan` does not verify that the
   voice is in the account (`voices --mine`) or lint tags, so check both yourself.
4. `plan`, then `tts --plan … --out-dir takes --max-usd N --authorized-by "<user's words>"`. Requests
   run in order with `previous_request_ids` (last 3, < 2 h old) so prosody carries across segments;
   `--only ID --retake` redoes one segment with neighbours on both sides.
5. QA every take: transcribe it (e.g. `faster_whisper` large-v3 with `language="zh"`, decoding the
   mp3 to a 16 kHz array first) and compare to `clean_text`; listen for read-aloud tags, clipped or
   doubled words. Fix the text (spell numbers as spoken), retake only that segment.

## Emotion (energy only where it matters)

Read [references/emotion.md](references/emotion.md). In short: tags are English, in square brackets,
placed before the words; a tag's emotion **carries forward until the next tag**, so every peak is
followed by a return tag: the scene's baseline (`[warm]` when explaining, `[thoughtful]` before a
caveat). Baseline `[warm]`/`[thoughtful]` for ~85–90 % of the film;
4–8 peaks per 10–15 minutes, one at most in a short clip (`[curious]`, `[playful]`, `[excited]`, `[confident]`, `[optimistic]`, `[thoughtful, serious]`).
Write the peak into the words too (question, short line). Avoid SFX/reaction tags.

## Timing and captions

`tts` saves each segment's `alignment` plus `clean_timing`: per-character times for the tag-free text.
Tags **do** appear inside the alignment arrays, so always map to clean text (coverage is reported;
refuse < 0.97). Place each take on the master timeline by its first character, never stretch audio,
and let scenes grow to fit. `captions` builds SRT/JSON cues from segment JSONs and their start times;
for CJK prefer word-aware splits (jieba) at clause punctuation, ≤ 20 characters per line.

## Measured notes (2026-10-23 production)

- Billed characters (`character-cost` header) were ~22 % of `len(text)` for Traditional Chinese on a
  pay-as-you-go key; trust the header, not the estimate (`plan` deliberately over-estimates).
- Whisper may drop short repeated phrases ("請支持，請支持…") in one take; re-transcribe pieces before
  calling it a TTS error.
- Library voices worked through the API after `add-voice` (free); Yu (Taiwan male) and Anna Su /
  Tiffy (Taiwan female) all followed `[excited]` and `[thoughtful]` measurably.

Changelog check 2026-11-13 (not exercised with a paid call): SFX v3 is `eleven_text_to_sound_v3`
and v2 is removed on 2027-03-01, so pass `sfx --model eleven_text_to_sound_v3`; a request priced
under one credit now costs one credit; no change to `eleven_v4` tags or `/with-timestamps`.

API details, prices, limits and sources: [references/api.md](references/api.md).
