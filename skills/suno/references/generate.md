# Suno: generating a song

Only when the user asks for a song. Spending rules: `SKILL.md`.

Writing the lyrics and the style prompt: the `opus-video-pipeline` skill's
`references/songwriting.md`. `audio-create` in custom mode takes `lyrics`, `style`, `title`,
`negative_style`, `model`, `duration` with `duration_strict`, `vocal_gender`, `controls` (style
influence, weirdness, variety) and an `idempotency_key` for a safe retry; `description` alone is
simple mode and cannot be mixed with `style`. Models on this plan when read (2026-11-30): `v6`
(reliable, the default), `v6-wild` (exploration), `v6-mini` (fast); `account-usage` lists the current
ones. Tell the user which model is being sent.

Measured on this account (five generations, 2026-11-28/29):

- **Tempo is a request, not a setting.** A style prompt asking for 124 BPM came back at 88–90 BPM
  four times. Read every take's tempo (`audio-analysis`) and plan cuts on the measured beats.
- **Strict duration holds:** 60 s asked gave 60.0 and 60.8 s; 15 s gave 14.8 s.
- **Endings:** name the ending in the lyrics (`[Complete final chord and short decay]`) and put
  `fadeout, long outro, incomplete ending` in the negative style; still check the tail of each take.
- **A song in several parts:** repeat the key, tempo and signature sounds in every part's style
  prompt, then match tempo locally with pitch preserved (Rubber Band) and crossfade ~160 ms on a
  phrase boundary.
- Each generation spends credits whether or not a take is usable, so change one thing at a time.

Claude cannot hear. Rank takes by measurement (`audio-analysis`, local ASR against the lyrics, the
tail) and by `audio-listen`, which is another model's description; say which, and the user picks by
ear.
