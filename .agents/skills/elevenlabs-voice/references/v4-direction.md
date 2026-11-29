# V4 survey and performance design

Official sources checked 2026-10-22. Recheck before a new batch or model migration; never
silently upgrade an approved production. No live paid generation was used for this survey.

## Findings that change implementation

| Decision | Finding / source |
|---|---|
| Quality-first narration | `eleven_v4`; the separate `eleven_v4_turbo` variant targets latency. The model catalog lists a 10,000-character V4 request limit. [Models](https://elevenlabs.io/docs/overview/models) |
| Model versus API version | Use `POST /v1/text-to-speech/{voice_id}/with-timestamps`, explicitly setting `model_id`; never invent `/v4/text-to-speech`. [Timing API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) |
| V4 controls | The model-specific page lists Stability and Similarity; V4 lacks Style/Speed sliders and SSML. Avoid generic settings examples that imply otherwise. `clone_strength` (0–1) is an API field in `voice_settings` since 2026-10-26; this helper does not send it. [V4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) |
| Tag reliability | Audio tags guide performance, not deterministic commands. Delivery and sound-effect interpretations can be confused; use clear vocal instructions and audition them. Punctuation and phrasing guide pauses; SSML breaks are unsupported. [Prompting](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices) |
| Taiwan accent | V4 supports Mandarin. Same-language reference accents and cross-language behavior differ; choose a Mandarin/Taiwan reference rather than assuming a language flag recreates Taiwan speech. [V4 accent behavior](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) |
| Price snapshot | Public V4 API rate: USD 0.08 / 1,000 characters; V4 Turbo: USD 0.04. Rates exclude taxes; confirm the actual account and any voice-specific costs. Count every planned take; assume none is free. [API pricing](https://elevenlabs.io/pricing/api) |

Generic [voice settings](https://elevenlabs.io/docs/api-reference/voices/settings/get-default)
define Stability as consistency/randomness and Similarity as closeness to the reference.
They are not named emotion/intensity sliders. For this skill, only `stability` and
`similarity_boost` are sent; both are bounded 0–1. Do not interpret `style=0.8` as "80% excited."

## Suggested direction, not provider-certified presets

These are creative starting points; Mandarin behavior must be auditioned, not assumed.
Use neutral as the control. Start with stability 0.5 / similarity 0.75 and change one factor
at a time within a quoted batch. These numbers are a testing baseline, not proven optimums.

| Beat | Intention | Candidate direction | What to avoid |
|---|---|---|---|
| Opening question | Invite the viewer to think | `[curious]` | Loud sales-pitch delivery |
| Explanation | Warm, clear authority | `[calm, clear delivery]` | Flatness or breathy whispering |
| Important contrast | Slow down the reasoning | `[thoughtful, measured delivery]` | Alarm or fake urgency |
| Useful discovery | Let the benefit register | `[pleased, lightly animated]` | Laughter on a serious fact |
| Call to action | Calm confidence | `[confident, encouraging delivery]` | Shouting or rushing |

The v4 guide's own examples now include `[curious]`, `[thoughtful]`, `[optimistic]`, `[proud]`, `[slowly]`,
`[pause]` and `[softly]` (checked 2026-11-13); the compound
directions are our experimental prompts, not guaranteed enum values. Tags are free-form text,
not a supported-tag registry. Keep one short tag per change and test whether it is performed,
ignored or spoken. Do not inject emotional words into the approved spoken script.

Example of the separation (original illustrative text, not a replacement for the V11 script):

```text
Transcript: 你也遇過這種情況嗎？投影片做完了，卻還沒回答真正的問題。
Synthesis:  [curious] 你也遇過這種情況嗎？投影片做完了，卻還沒回答真正的問題。
```

More vivid does not require more tags. Alternate questions, examples and concrete conclusions;
leave room for the visual explanation. Keep corporate instruction restrained. Record the user's
voice preference and observed successful tags per film, not as universal Mandarin facts.

## API and timing boundaries

- The helper uses per-request settings, never edits the account's saved voice settings.
- The generic [speech endpoint](https://elevenlabs.io/docs/api-reference/text-to-speech/convert)
  uses ISO 639-1 language codes; use `zh`, not an invented `zh-TW` API value. Seed is best-effort,
  not determinism. Defaults select another model, so explicitly pin V4.
- Start with `mp3_44100_128`. Higher MP3 bitrates and 44.1 kHz PCM/WAV have plan requirements;
  don't silently request a gated format. Output format remains part of the approved plan.
- Save `alignment` and `normalized_alignment` from the timing endpoint in seconds. They may
  differ from clean subtitle text after normalization or tags. The helper preserves the response;
  it does not claim it has aligned the final display transcript. Never fabricate missing timing.
- Service logging defaults on. Enterprise zero-retention changes history/recovery behavior;
  this skill does not promise confidentiality settings the account has not established.
- Multi-person storytelling uses a separate [Text to Dialogue API](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert).
  That endpoint currently recommends at most 2,000 total text characters and has its own schema;
  don't copy TTS `voice_settings` into it. It is documented here but not implemented in the helper.
- Inline IPA is documented for V4. Pronunciation edits need a separate synthesis/display mapping
  and audition; the current helper intentionally preserves text and does not implement IPA aliases.

## Evaluation and video handoff

Use a short, representative sample: one question, one technical term, one number and one closing
sentence. Quote a neutral take plus one directed take before sending text externally. For more
candidate voices or retakes, increase the quoted batch explicitly; no unlimited emotion search.

Pass only after checking: spoken words preserved; Taiwanese pronunciation acceptable to the user;
English names and acronyms clear; no read-out tags or unexpected sound effects; contrast without
caricature; natural pauses; unclipped audio. Preserve both user feedback and measured evidence.
Keep the selected voice consistent across scenes; generating one sentence per request can sound
choppy, so prefer a complete thought. Establish new measured audio timing before revising visuals.
