# Eleven v4 direction and timing

Use the [measured emotion guide](../../../../skills/elevenlabs-v4/references/emotion.md)
for Taiwan Mandarin examples and audition design. For narration, direct each segment
with a short, clear vocal intention and preserve the approved wording. Try the same
words in a baseline and directed take. Group complete thoughts to maintain cadence.

- The guarded helper sends `eleven_v4` to the timing endpoint with Stability and
  Similarity. Use punctuation and tested vocal directions for pacing. Audition the
  voice's Taiwan Mandarin and English pronunciations with representative lines.
  [Create speech with timing](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps)
- Avoid a bare `[clear]` for diction. In five of five English Sarah takes on 12 December 2026 it produced an actual throat clear before the first word. Listen before the first aligned word. If there is clean silence between a stray sound and speech, cut there and remap the sidecar. Keep an uncut original.
- The V4 API accepts up to 100,000 characters per request. The guarded plan
  counts the tags and spoken text together. Keep practical scene segments much
  shorter for focused direction and retakes.
  [ElevenLabs changelog, November 23, 2026](https://elevenlabs.io/docs/changelog/2026/11/23)
- `mp3_44100_128` is the default. Confirm account requirements for other
  formats and quote every candidate at verified rates.
  [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- Save raw and normalized alignment in seconds. Match it to display text
  after removing tags and inspect coverage against the spoken result. Preserve
  measured audio timings and check licensing for the chosen voice.
  [Shared timing reference](../../../../skills/elevenlabs-v4/references/api-timing.md)
