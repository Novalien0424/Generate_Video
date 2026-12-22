# Brief for a script writer

Your message names your unit, the film's row in COURSE.md and its inputs. This file is the rest. Paths are
relative to the course folder.

## What this is

A Traditional Chinese (Taiwan) course of narrated films whose pictures are drawn by code. Your script is recorded
once an independent fact checker and the director have passed it; the owner judges the finished film. Accuracy
outranks polish: a sentence you cannot support is left out.

## Read first

- `BRIEF.md` (audience, promise, what a film must never do) and `COURSE.md` ("Rules for every script", your row,
  the course's facts).
- `TREATMENT.md`, so that your VISUAL lines can be built from the desk's objects.
- A finished script of this course, if there is one, for the voice and the rhythm of a GUESS scene.

## The script

- File `<unit>/SCRIPT.md`: a title line, an HTML comment (the one idea, sources, what the film owns), then scenes
  `## Sxx | title` with `EMOTION:`, one or two `PEAK: tag | phrase | return` lines (the phrase occurs exactly once,
  verbatim, in the narration), optional `GUESS:` (that scene's narration ends on the question), `NARRATION:` (one
  paragraph) and `VISUAL:` (English: what is on the desk, which picture or figure, which file; on-screen strings
  in `code`).
- Length: course.json `lint.hanzi_range` for this unit. Narration is spoken Mandarin as people in Taiwan say it:
  short sentences, full-width punctuation, numbers written in Chinese characters, English only for terms people
  really say in English.
- One idea, one guess, one demonstration, one sentence for the viewer to take away (the last scene).
- Films refer to each other by topic, never by number. Nothing points to a page, quiz or handout that is not
  published.

## Figures and facts

Every number in the narration or on screen comes from a record (a lab JSON file) or a page you read today.
`<unit>/FACTS.md` holds the table: scene, what is said, the value in the record, the file and key (or URL and date
read). If the run a scene needs does not exist yet, do not invent a number: write the scene around the question,
mark the gap as 【待實測：what must be measured】 (course.json `open_mark`), and list it under "Runs needed" with
exactly what to run. General claims come from primary sources read today, not from memory.

## Language pass

When the script is complete, run the `speak-human-tw` skill on the narration (non-interactive). It must not change
a fact or a figure. Put its summary at the end of FACTS.md.

## Before you report

Run `lint_script.py <unit>` and fix what it reports. Re-read the script once as the owner would: is any sentence
true only by accident of wording?

Write only inside `<unit>/`. No storyboard, no voice, no pictures, no commits, no paid service.

Report: the files; the lint line; every figure with its key; "Runs needed"; pages you could not read.
