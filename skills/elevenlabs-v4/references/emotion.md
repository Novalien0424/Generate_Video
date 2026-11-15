# Directing emotion on Eleven v4

Official guidance (ElevenLabs prompting docs and v4 launch notes, retrieved 2026-10-23; sources in
api.md §11): tags are natural-language directions in square brackets placed **before** the words they
affect; one tag per clause; a tag's emotion **carries forward** until another tag; several directions
can share one bracket (`[warm, conversational]`). v4 also infers emotion from the text itself, so a
well-written untagged passage is a valid baseline. Punctuation shapes delivery: `?` lifts, `！` adds
intensity, ellipses add weight or hesitation, line breaks and `[pause]` add pauses (no SSML on v4).

## The emotion map method

1. Mark every scene with one baseline (`warm` explaining, `thoughtful` for caveats).
2. Give each scene (30–60 s) one or two turns: the hook question, the "aha", the warning, a
   playful moment, the reversal, the close. Mark them in the script (a PEAK line) so the
   storyboard can answer each with a visible reaction. A film with a turn only every two minutes
   measured flat and the user asked for more feeling, without exaggeration (2026-11-14).
3. Put the peak tag before the exact phrase and a **return tag right after it**; otherwise the energy
   leaks into the next sentences (and, through request stitching, into the next segment). The
   phrase runs from one clause boundary to the next: a phrase that starts or stops mid-clause
   puts a tag inside the clause and splits the sentence.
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

## What was measured (2026-11-14, Yu, per-scene turns, about 45 takes of 30–60 s)

- No tag read aloud; no take overdone (largest turn +5.7 st against the take's median; the
  overdone line is +8 st or +12 dB).
- The four least varied takes (sentence pitch range 3.4–4.3 st) were re-recorded at stability 0.4
  with one more directed turn: one became clearly more varied (6.4 st, level range 5.3 vs 3.0 dB),
  two modestly, one not at all (the earlier take was kept).
- Three takes ended with a stray sound in the last 200 ms (−11 to −60 dB): faded out, originals kept.

## What was measured (2026-11-15, Yu, two more units: 18 takes, 7 retakes)

- No tag read aloud and no take overdone.
- Two stray tails (one on a retake), both faded; one needed its fade to start 40 ms earlier.
- Three takes re-recorded at stability 0.4: two measured more varied and were kept, one measured
  less varied and the earlier take was restored.
- Four retakes were wording fixes from review (a verb, an absolute, an added term). Each moved
  only its own scene's timing.
