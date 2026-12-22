# Brief for a revision writer

You draft the revision of one published film of a Traditional Chinese (zh-TW) video course. The film stays; it is
corrected, not remade. You write a proposal file only. The director reviews it, applies it (`apply_revision.py`),
records the voice of the named scenes (`voice.sh --scenes`) and has the pictures rebuilt. Change no other file.

## Read first (paths relative to the course folder)

1. The course's fact sheets and `COURSE.md`.
2. The finding that started the revision: a fact check report (`work/checks/…`), the owner's note, or both. Every
   finding must be decided.
3. The unit: `SCRIPT.md`, `STORYBOARD.md` (beats: cue quote, element, action), `FACTS.md`, and the rendered strings
   in `hf/<G>/build.py`.

## What the revision must do

- **Findings.** Fix every WRONG and MISLEADING finding, in the voice and on screen. Fix a smaller one when it costs
  only words in a scene that is being re-voiced anyway, or an on-screen string in a group being re-rendered anyway;
  otherwise list it as deferred with the reason. If you disagree with a finding, say why and what evidence settles
  it.
- **Quoted sources.** A plate that quotes a page must match the page today: re-read it, give the URL, the exact
  sentence and today's date.
- **Smallest sufficient change.** Keep the scene list, the scene ids and, where you can, the number and order of
  beats, so the picture code changes only in strings and timing. Keep the film's spoken register.

## The proposal file: `<unit>/work/rev-YYYY-MM-DD[-topic]/REVISION.md`

`apply_revision.py` reads sections 2 and 3 exactly as described here.

1. **Decisions**: one line per finding: fixed (where), deferred (why) or disputed (why).
2. **Scenes to re-voice**: for each, a fenced block holding the complete new scene exactly as it will stand in
   `SCRIPT.md`, its first line `## Sxx | title`, then `EMOTION:`, every `PEAK:` line (each phrase exactly once in
   the new narration), `NARRATION:` and `VISUAL:`. Under it, a short note: what changed and which finding it
   answers; old and new character counts. Scene blocks under a heading `## N. Ready if wanted` are applied only with
   `--with-optional`.
3. **Storyboard** (a heading `## 3. Storyboard`): for each re-voiced scene, a heading `### Sxx …` and the full new
   beat table (`| # | cue | element | does | arrives / leaves | camera |`). Every cue quote is an exact substring of
   the new narration, in beat order. A scene whose beats stay needs no table: the apply step checks the new voice
   against the table as built.
4. **On-screen strings** (`## 4. …`): every string to change, as `hf/<G>/build.py:<line>` old → new, including
   picture-only fixes. Say which groups must be re-rendered.
5. **Sources re-read today**: URL, exact quote, date.
6. **Records to update when applied**: the rows of `FACTS.md` that change.
