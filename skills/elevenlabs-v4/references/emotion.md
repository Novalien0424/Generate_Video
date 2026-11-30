# Directing emotion on Eleven v4

Official guidance (ElevenLabs prompting docs and v4 launch notes, retrieved 2026-10-23; sources in
api-emotion.md §11): tags are natural-language directions in square brackets placed **before** the words they
affect; one tag per clause; a tag's emotion **carries forward** until another tag; several directions
can share one bracket (`[warm, conversational]`). v4 also infers emotion from the text itself, so a
well-written untagged passage is a valid baseline. Punctuation shapes delivery: `?` lifts, `！` adds
intensity, ellipses add weight or hesitation, line breaks and `[pause]` add pauses (no SSML on v4).

## The emotion map method

1. Mark every scene with one baseline (`warm` explaining, `thoughtful` for caveats).
2. Give each scene (30–60 s) one or two turns: the hook question, the "aha", the warning, a
   playful moment, the reversal, the close. Mark them in the script (a PEAK line) so the
   storyboard can answer each with a visible reaction. A turn only every two minutes measured
   flat, and the user asked for more feeling without exaggeration.
3. Put the peak tag before the exact phrase and a **return tag right after it**; otherwise the energy
   leaks into the next sentences (and, through request stitching, into the next segment). The
   phrase runs clause boundary to clause boundary: a tag inside a clause splits the sentence.
4. Open every segment with its own baseline tag so a stitched request does not inherit the last peak.
5. Make the words carry the peak too: a question, a short sentence, a concrete number.

| Peak | Tag | Then |
|---|---|---|
| Hook question | `[playful]` or `[curious]` | `[warm]` |
| Discovery / result | `[optimistic]`, `[excited]` (sparingly) | `[warm]` |
| Warning / common mistake | `[thoughtful, serious]` | `[warm]` |
| Self-correction, irony | `[playful]` | `[warm]` |
| Key recommendation / close | `[confident]` | end |

Leave out of training narration: reaction or sound tags (`[laughs]`, `[sighs]`, `[applause]`), which
v4 renders as sounds, and `[shouts]`, `[whispers]` and the anxious/scared families, which do not fit
a calm teacher. Chinese-language tags are unverified; keep tags in English.

## Measured results (Taiwan Mandarin, stability 0.5 / similarity 0.75)

Voice audition, 2026-10-23: the same 176-character line per voice with
`[curious] … [warm] … [excited] … [thoughtful] … [warm]`; median pitch on the `[excited]` sentence vs
the `[thoughtful]` one, and RMS level difference.

| Voice | Pitch lift | Level lift | Note |
|---|---|---|---|
| Yu (male, young) | +5.2 st | +8.8 dB | clear, natural contrast (chosen) |
| Anna Su – bright (female) | +7.7 st | +7.1 dB | strong lift |
| Ian (male) | +12.7 st | +12.1 dB | very dramatic; risk of over-acting |
| Tiffy (female, bilingual) | +4.9 st | +3.6 dB | steadiest |

All four read "Microsoft Copilot", "HVAC", "HEVC" correctly. These are measurements, not a listening test.

Production with Yu, 2026-10-23 to 2026-11-15 (about 115 takes, from single segments to 30–60 s
scenes with per-scene turns), using `[warm] [playful] [curious] [thoughtful] [thoughtful, serious]
[confident] [optimistic] [excited] [pause]`:
- No tag was read aloud.
- No take was overdone: the largest turn was +5.7 st against the take's median (`voice_qa.py` flags
  OVERDONE at +8 st or +12 dB).
- The least varied takes measured a sentence pitch range of 3.4–4.3 st. A stability 0.4 retake with
  one more directed turn helped most of them (best: 6.4 st, level range 5.3 vs 3.0 dB); keep the
  earlier take when the retake measures no more varied.
