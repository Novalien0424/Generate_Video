---
name: elevenlabs-v4
description: Use when generating narration, voiceover or speech with the paid ElevenLabs API (Eleven v4, eleven_v4, ElevenLabs TTS), choosing or auditioning ElevenLabs voices (e.g. Taiwan Mandarin narrators), directing emotion with audio tags, syncing captions or video to TTS character timestamps, checking ElevenLabs quota or spend, recovering a lost generation from history, or considering ElevenLabs sound effects, music, forced alignment, stems or its MCP server.
---

# ElevenLabs v4

A stdlib-only CLI wraps the API: `python3 SKILL_DIR/scripts/el.py [--env-file PATH] <command> --help`.
`SKILL_DIR` is the repository copy, `~/Projects/Generate_Video/skills/elevenlabs-v4`, from any
project: run from there, the CLI finds the key in that repository's `.env` when the working
directory has none (an installed copy under `~/.claude/skills` cannot, and may be older). The global
`--env-file` goes **before** the subcommand.
Free: `check` (key present, quota, v4 available) · `voices` (Voice Library search) · `add-voice` ·
`previews` · `plan` (validate + cost) · `captions` · `history` (find a generation) · `resolve` (close an
uncertain request in the ledger).
Paid: `tts` · `sfx` · `music` · `forced-align`, each needing `--max-usd` and `--authorized-by`.
`sfx` sends `eleven_text_to_sound_v3` (why: api-voices-sfx-music.md §7). No paid `sfx` call has been made
yet, so listen to the first result before a batch.

## Spend rule (non-negotiable)

An API key, a free allowance or a skill request is never permission to spend. Run a paid command only
after the user authorizes ElevenLabs for this job, or where the project's BRIEF.md records their standing
OK for it (AGENTS.md). Without a standing OK, quote the batch first (`plan` prints characters and USD)
and wait for their yes; with one, state the estimate, proceed and record the spend. Paid narration is
for the final after the user OK'd the local demo; a series keeps its approved voice. `--authorized-by`
carries their own words, or the BRIEF.md line. A quote gives both numbers: the list-rate estimate `plan` prints, which is what
`--max-usd` caps and so the figure the user must agree to, and the expected billing (about a fifth of it
for Traditional Chinese). No automatic retries: an interrupted request stays "submitted" in the ledger and
blocks that segment. Look for it with `history --voice-id V` (match the text and time; `--request-id` when
the error gave one; `--download ID.recovered.mp3` keeps what was generated), then close it with `resolve
--out-dir takes --id ID --billed | --not-billed --note "<what history showed>"` and take the segment again
with `tts --only ID`. Never print the key; it is read from `$ELEVENLABS_API_KEY`, an owner-only `.env`, or
the Keychain item `ELEVENLABS_API_KEY`.

Music: Starter–Pro terms are individual use only; Scale covers entities under 10 employees, Business
under 50; film/TV excluded. For a company video, compose music in code or get the user's licence call
(`music` refuses without `--license-ok`). Music and SFX are not kept in history: save on return.

## Workflow

1. **Voice.** `check`, then `voices --language zh --accent "taiwan mandarin" --out voices.json`
   (accent values: `GET /v1/voices/accents`). v4 keeps a voice's accent only when voice and script
   share a language. `previews voices.json previews/` downloads the owners' samples (free, no key
   sent). Save a chosen library voice with `add-voice <public_owner_id> <voice_id> --name <name>`
   (free) before generating with it. Measured Taiwan narrators: Yu (male, the production voice),
   Anna Su and Tiffy (female); all followed `[excited]` and `[thoughtful]` measurably
   ([references/emotion.md](references/emotion.md)). For US English (`voices --language en`), the
   delivered English unit used voice `iP95p4xoKVk53GoZ742B` (American male) at the step 3 settings.
2. **Audition** 2–4 voices on one ~150-char line holding a question, an English term, a number, one
   peak and a return to calm. Pick by listening; if you cannot listen, measure (ASR error,
   pitch/loudness lift on the peak line vs the calm line, pace) and say that it was measured, not heard.
3. **Batch** (`assets/batch.example.json`): one segment per scene or beat (150–600 chars beats
   45 single sentences, because v4 reads a passage as context), `model_id: eleven_v4`,
   `language_code: zh` (`en` for English), only `stability` (0.5 default; 0.4 livelier, 0.6 steadier)
   and `similarity_boost` 0.75. v4 has no style/speed/SSML. Tags and spaces are billed characters
   too; `plan` counts them. `plan` does not verify that the voice is in the account (`voices --mine`)
   or lint tags, so check both yourself.
4. **Generate.** `plan --batch batch.json --out plan.json`, then `tts --plan … --out-dir takes
   --max-usd N --authorized-by "<user's words>"`. Requests run in order with `previous_request_ids`
   (last 3, < 2 h old) so prosody carries across segments; `--only ID --retake` redoes one segment
   with neighbours on both sides and keeps the replaced take as `ID.take<N>.*`. `--max-usd` caps one run.
   Runs may overlap: a request the account's concurrency limit refuses (HTTP 429) waits and is sent
   again for up to `--wait-429` seconds (default 600, `0` fails at once), the only retry the paid commands make.
5. **QA every take by measurement:** `.venv-mv/bin/python SKILL_DIR/scripts/voice_qa.py takes/*.mp3
   --hint "<the English terms>"` (free, local; Generate_Video's `.venv-mv`; `--lang en` for English
   takes; `--help` for the rest).
   It needs faster-whisper `large-v3` cached locally and never downloads it; without it,
   `--skip-asr` runs the audio-only checks. On Apple Silicon it runs ASR on the GPU through
   mlx-whisper (`uv tool install mlx-whisper`, `mlx-community/whisper-large-v3-mlx` cached) and
   otherwise on the CPU; `--asr cpu` (or `VOICE_QA_ASR=cpu`) forces the CPU. One ASR runs at a time
   on the machine: a second run waits for the first (`--no-lock` skips the wait). It transcribes each take twice (plain and with the hint),
   diffs against `clean_text`, flags a tag read aloud, a stray sound after the last word, and takes
   that are flat, overdone or uneven in pace. Read the report before building a timeline:
   - A term wrong only in the plain pass is an ASR limit, not a TTS error. One wrong in both
     passes (`CHECK`) is usually a homophone the ASR prefers ("cache" → "cash", "Valkey" →
     "Valky"): it goes on the listen list. A real error: fix the text (see Pronunciation fixes)
     and retake only that segment.
   - Stray tail sound (`TAIL`, about one take in 14): fade it out with the printed `afade` command,
     keep the original beside it, and rebuild the timeline. The report also prints the tail's noise
     floor (a clean take is near −87 dBFS). If the faded file is still flagged, start the fade
     40 ms earlier and confirm the last word by ASR.
   - A character or short phrase missing or doubled in a long take (「地端」 without 「地」) is an
     ASR slip until a clip of a few seconds shows it too.
   - Flat take: retake at `stability` 0.4 with one more directed turn in the text, then
     `--against` the earlier take; keep the retake only if it measures more varied (5 of 7 did).
   - English takes are compared word by word, with sentences ending at `. `; spelling variants
     ("backend", "1" for "one", "stock room") are not errors. On a lively male voice the pitch
     tracker can jump an octave (sentence medians 10–17 st apart; a peak flagged OVERDONE at +13 st
     measured −4 st in its own sentence): judge those lines by level and rate, and list them.
   - Give the user a listen list: the lines measurement cannot judge (very quiet, very fast,
     unusual terms). Say that the voice was measured, not heard.
6. **One sentence reworded in a delivered take:** voice the new sentence in one request together
   with the sentences before and after it, cut out only the new sentence at the pauses on both
   sides, set its level from a neighbour both takes speak, and keep the old take as `ID.take<N>.*`.
   Every word before it keeps its time; rebuild the timeline and only the part with that scene.
   Six such fixes cost US$0.05 in total. A spliced sentence can pass ASR and still measure 5–12 %
   higher in pitch than its neighbour, and about 20 % faster in half the cases, so it goes on the
   listen list.

## Pronunciation fixes

el.py sends each segment's text as written and no pronunciation dictionary, so fixes go into the
text; then retake only that segment.
- Numbers, dates, units and symbols: write them as they should be spoken (二〇二六年, 百分之三十).
- Unit letters in Mandarin text (`GB`, `MB`) can be read as mainland unit words (吉字節, 兆字節),
  and not consistently: twice in a row for one sentence, then correctly in the next scene. Written
  with a space (`G B`) they are read as letters; restore the take's clean text and timing afterwards
  so cues and captions still say `GB`. `voice_qa.py` shows the fault as an insertion at the term.
- A misread English word: inline IPA, in slashes inside double quotes (`"/ˌbaɪoʊˈkemɪstri/"`);
  restore the clean text the same way. IPA is documented for English only.
- A misread Chinese word (polyphones such as 行, 重): swap in an unambiguous homophone and check it
  with ASR.

## Emotion (energy only where it matters)

Read [references/emotion.md](references/emotion.md) before tagging a script. The direction (user,
2026-11-14): alive and attention-holding without overacting, so one baseline per scene and one or two
directed turns, each followed by a return tag because a tag's emotion carries forward until the next
tag; the picture answers each turn. Leave out SFX and reaction tags (`[applause]`, `[laughs]`): v4
renders them as sounds.

## Timing and captions

`tts` writes `takes/<ID>.mp3`, `takes/<ID>.json` and `takes/ledger.json`. The JSON holds
`synthesis_text`, `clean_text` (tags removed), `request_id`, `character_cost`, the `alignment`, and
`clean_timing`: per-character times for the tag-free text. Tags **do** appear inside the alignment
arrays, so always map to clean text (coverage is reported; refuse < 0.97). Place each take on the
master timeline by its first character, never stretch audio, and let scenes grow to fit. `captions
--timeline T.json --out-json C.json [--out-srt C.srt]` builds cues from segment JSONs and their start
times (`[{"id": …, "json": path, "start": seconds}]`); `--max-chars` defaults to 18, a CJK line, so
raise it for English. For CJK prefer word-aware splits (jieba) at clause punctuation, at most 18
characters per line.

## Songs and music videos

- **Lyric timing comes from the local analysis** of the song (an earlier music-video project measured a 168 ms 95th
  percentile on word starts). `forced-align` on a sung recording is a second opinion at most:
  ElevenLabs' own test on 22 songs reports a mean start error of 0.82 s, with Mandarin untested
  ([references/api-timing.md](references/api-timing.md) §2).
- **Vocal stems:** Suno's own stems or the local separation. The Voice Isolator is not built for
  music, and the stem-separation endpoint publishes no price.
- Sound effects and spoken lines for a film follow the same quote, cap and ledger as narration.

## The hosted MCP server

ElevenLabs hosts one (`https://api.elevenlabs.io/v1/mcp`). It has no spend cap, returns links that
expire instead of saving files, and exposes neither request stitching nor character timing, so paid
generation stays with `el.py`. It is not registered in Claude Code here; add it only if the user wants
to browse or design voices through it ([references/api-account.md](references/api-account.md) §9).

## Costs and environment

- `eleven_v4` is US$0.08 per 1,000 characters on the API (checked 2026-11-29). Billed characters
  (`character-cost` header) were ~22 % of `len(text)` for Traditional Chinese on a pay-as-you-go
  key (2026-10-23); trust the header, not the estimate (`plan` deliberately over-estimates). Plans,
  credits and the other products' prices: [references/api-quick.md](references/api-quick.md) §0.2
  and [references/api-account.md](references/api-account.md) §5.
- In `.venv-mv`, `faster_whisper` cannot open a file path (PyAV mismatch): pass a 16 kHz mono
  float32 array, as `voice_qa.py` does.

References (open only the one you need):

| File | Read when |
|---|---|
| [references/emotion.md](references/emotion.md) | tagging a script: the emotion map, tags to leave out, measured results per voice |
| [references/api.md](references/api.md) | finding which file holds a cited §; the conventions (UNVERIFIED, CONFLICT) |
| [references/api-quick.md](references/api-quick.md) | §0: an endpoint, a price or an output format, fast |
| [references/api-tts.md](references/api-tts.md) | §1, §3, §4: model, limits, voice settings, tags, pronunciation; stitching; output formats |
| [references/api-timing.md](references/api-timing.md) | §2, §10: character timing, Forced Alignment, Speech to Text; captions and visual cues |
| [references/api-account.md](references/api-account.md) | §5, §9: cost, quota, spend caps; rate limits, errors, retries, retention, keys, MCP |
| [references/api-voices-sfx-music.md](references/api-voices-sfx-music.md) | §6–§8: finding or adding a voice; sound effects; music, stems, licence terms |
| [references/api-emotion.md](references/api-emotion.md) | §11: official tag guidance, punctuation, stability tests, emotion map, with sources |
| [references/api-sources.md](references/api-sources.md) | an `[Sn]` tag needs its URL or date |
