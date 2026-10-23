# Directing emotion on Eleven v4

Official guidance (ElevenLabs prompting docs and v4 launch notes, retrieved 2026-10-23; sources in
api.md §11): tags are natural-language directions in square brackets placed **before** the words they
affect; one tag per clause; a tag's emotion **carries forward** until another tag; several directions
can share one bracket (`[warm, conversational]`). v4 also infers emotion from the text itself, so a
well-written untagged passage is a valid baseline. Punctuation shapes delivery: `?` lifts, `！` adds
intensity, ellipses add weight or hesitation, line breaks and `[pause]` add pauses (no SSML on v4).

## The emotion map method

1. Mark every scene with one baseline (`warm` explaining, `thoughtful` for caveats).
2. Choose 4–8 peaks for a 10–15 minute film, roughly one every 2 minutes: the hook, the first "aha",
   the main warning, one playful moment, the reversal, and the close.
3. Put the peak tag before the exact phrase and a **return tag right after it**; otherwise the energy
   leaks into the next sentences (and, through request stitching, into the next segment).
4. Open every segment with its own baseline tag so a stitched request does not inherit the last peak.
5. Make the words carry the peak too: a question, a short sentence, a concrete number.

| Peak | Tag | Then |
|---|---|---|
| Hook question | `[playful]` or `[curious]` | `[warm]` |
| Discovery / result | `[optimistic]`, `[excited]` (sparingly) | `[warm]` |
| Warning / common mistake | `[thoughtful, serious]` | `[warm]` |
| Self-correction, irony | `[playful]` | `[warm]` |
| Key recommendation / close | `[confident]` | end |

Avoid for training narration: reaction or sound tags (`[laughs]`, `[sighs]`, `[applause]`), `[shouts]`,
`[whispers]`, anxious/scared families. Chinese-language tags are unverified; keep tags in English.

## What was measured (2026-10-23, Taiwan Mandarin, stability 0.5 / similarity 0.75)

Same 176-character line per voice with `[curious] … [warm] … [excited] … [thoughtful] … [warm]`:
median pitch on the `[excited]` sentence vs the `[thoughtful]` one, and RMS level difference.

| Voice | Pitch lift | Level lift | Note |
|---|---|---|---|
| Yu (male, young) | +5.2 st | +8.8 dB | clear, natural contrast (chosen) |
| Anna Su – bright (female) | +7.7 st | +7.1 dB | strong lift |
| Ian (male) | +12.7 st | +12.1 dB | very dramatic; risk of over-acting |
| Tiffy (female, bilingual) | +4.9 st | +3.6 dB | steadiest |

All four read "Microsoft Copilot", "HVAC", "HEVC" correctly; no tag was spoken aloud in 52 production
segments using `[warm] [playful] [curious] [thoughtful] [thoughtful, serious] [confident]
[optimistic] [excited] [pause]`. These are measurements, not a listening test.
