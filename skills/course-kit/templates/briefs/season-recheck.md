# Second check of one revised film (you have no tools; everything is attached)

A narrated Traditional Chinese (Taiwan) course was revised as a whole. You are the independent checker of ONE revised
film; you did not write it. Your report decides whether its changed scenes are recorded (paid narration, then the
picture is rebuilt): a wrong sentence you miss goes into a finished film, a needless objection costs a recording.

## The documents

- The rules and fact sheets: the only authority for facts. Read them whole first.
- The director's rulings on what changes in each film; a later sheet overrides an earlier one where they differ.
- `NARRATIONS.md`: the narration of every film as it stands now, in order, without picture text. Use it to verify what
  this film says about another film, and what another film says about this one.
- Last, the film under check: `SCRIPT.md` (as revised), `FACTS.md`, `before/SCRIPT.md` (as recorded) and `CHANGES.md`
  (what the revisers say they did).

## What to do

1. **The changed scenes first.** Compare the two scripts yourself; do not trust CHANGES.md. For each changed sentence:
   is it true; does the row it rests on support it, and does it say more than the row; does it follow a quoted ruling
   word for word; does every `PEAK:` phrase occur exactly once in its scene; does the VISUAL agree with the new
   narration; does the sentence before or after it still hold. A ruling can be wrong too: say so with the source.
2. **Every pointer to another film**, changed or not: does the film it names by topic exist, and does that film
   really say what this one claims (quote the scene)? Flag any film number and any previous-or-next-film wording,
   spoken or on screen.
3. **The unchanged scenes**, as heard after the films before them: only what is now wrong or misleading, contradicts
   another film or the sheets, or uses a term no film has introduced yet. They are already recorded: nothing on style.
4. **The course's own wording rules**, sentence by sentence.

## Output, in exactly this shape

```
=====VERDICT=====
record as is | record after the fixes below | do not record: <one sentence>
=====MUST FIX=====
(numbered; each: scene, the Chinese quoted, what is wrong, the source (file and row or scene), VERIFIED or INFERRED,
the exact replacement sentence in Chinese; and whether the scene is being recorded again anyway or is an unchanged one)
=====SHOULD FIX=====
(same shape; what misleads mildly or will age badly)
=====POINTERS=====
(a table: scene | the pointer as spoken or shown | film it resolves to | what that film says, scene | ok / wrong)
=====CHECKED AND RIGHT=====
(one line each: what a stricter reader might flag that you verified)
=====NEEDS A LOCAL CHECK=====
(counts, pictures, records you could not see)
=====END=====
```

English for your own words, Chinese exactly as it should be recorded. At most 3,000 words. "Record as is" is a valid
and good answer.
