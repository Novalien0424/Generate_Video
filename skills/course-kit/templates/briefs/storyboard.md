# Draft the storyboard and animation map of one film

You are drafting `STORYBOARD.md` for one film of a Traditional Chinese (zh-TW) video course whose pictures are
rendered by code (HyperFrames: HTML and JavaScript driven by a timeline). The script has passed its fact check and
its narration is recorded or being recorded, so the narration is fixed. The director reviews your draft; builders
then write the picture code from it, group by group, without asking questions. What is not in the storyboard does
not get built, and what is vague gets built wrong.

## Documents (attached, or in the course folder)

- `<unit>/SCRIPT.md`: the film. Each scene's VISUAL paragraph is the writer's description of the picture, with
  every on-screen string in `code`. It is your source for what is shown; you turn it into beats.
- `<unit>/FACTS.md`: where each figure comes from. Keep on-screen figures and source tags exact; add no figure.
- `TREATMENT.md`: the look and its rules.
- The course kit's `references/library.md` and `references/builder-brief.md`: the components builders have. Name
  objects by the library's component names where one fits; a component the library lacks is marked "new element"
  and described fully.
- A finished storyboard of this course, if there is one: the model for format and level of detail.

## Rules (lint_script.py and timeline.py check some of them)

1. **Cues.** Every cue is an exact, contiguous quote from that scene's NARRATION, short (4–12 characters is
   typical), unique within the scene, in the order spoken. The move of a beat finishes as the quoted words begin.
   Never write a time in seconds. Copy cue text character for character, punctuation included; letters the
   narration spells out one by one keep its spacing in the cue, however the screen writes them.
2. **Every PEAK phrase gets a beat** whose cue is that phrase (or begins with it), marked `PEAK.` in "does". A
   GUESS scene ends on its question with a guess card and a filling ring; its `pad_after` is 3.0; the reveal comes
   in the next scene.
3. **On-screen text** in `code`, exactly as the script's VISUAL gives it. Nothing appears that the script does not
   give: no new figure, label or example.
4. **Pace for the eye.** One new thing per beat; a beat every 3–8 seconds of speech (roughly every 12–35 spoken
   characters); no scene still for longer than about 8 seconds; nothing appears before the voice reaches it. Say
   what leaves as well as what arrives; the bottom 180 px stay clear (nothing to read below y 900); no more than
   about five readable things on screen at once; text a viewer must read is 40 px or more.
5. **Groups.** One HyperFrames project per group of two or three consecutive scenes (A, B, C…), the boundary where
   the picture changes most; listed in the front matter. At each boundary say how the two sides meet: the next
   group opens on the previous picture (the same call on both sides), or the words "hard cut", so that nobody tries
   to match a seam that is meant to jump.
6. **Continuity.** `transition_in` says how each scene's first picture grows out of the last one. Objects that
   return are named the same way each time and listed under "Recurring elements".
7. **Chapters.** 4–6 chapters in the front matter (`chapters:` … `name film 0:00 · name S04 b1 · …`), each at least
   10 seconds long, each name short enough for its share of the line (a short chapter takes a short name).
8. **Names.** A product, model, tool or source is named on screen only as the script names it, with its
   qualifier and date exactly as the script gives them; no vendor, version or internal name the script does not
   use.
9. **Sound.** One line per scene of the few sounds that mark moves.
10. **What cannot be shown as written** (too much text, two things in one place): solve it in the storyboard and
    list it in the notes. Where the VISUAL and the NARRATION disagree, follow the NARRATION, show nothing that
    contradicts it, and report it.
11. **A line that must stay beside a statement** (a source line, a mark such as "our inference", the frame of a
    what-if): name it in every beat row where the statement stands, and the beat it leaves on. It arrives with its
    statement and is pinned to the screen, not to the scene, so a camera push cannot carry it out of the frame.

## Output

The complete `STORYBOARD.md` in the format of the kit's `references/formats.md`, and nothing before it. After it,
a section `## Notes for the director` (cut before the file is used): decisions where the VISUAL was ambiguous or
would not fit, any on-screen string you shortened or split (old → new), any place where VISUAL and NARRATION
disagree, and anything a builder will find hard.
