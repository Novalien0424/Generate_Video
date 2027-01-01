# Brief for a storyboard writer with file access

Send this, with the unit, the course folder and the Python to use, to an agent that writes `<unit>/STORYBOARD.md`
in the course folder and runs the checks itself. A drafter without file access (the API) gets
`templates/briefs/storyboard.md` instead and returns text; the rules are the same and live in that template. Paths
are relative to the course folder; `<kit>` is the course-kit skill, `K=<kit>/scripts`.

## The job

The film's script has passed its fact check and the director's read, and its narration is recorded or being
recorded: the NARRATION is fixed. Builders will write the picture code from the storyboard, group by group,
without asking questions: what is not in the storyboard does not get built, and what is vague gets built wrong.
The director reads the notes and the exceptions, not every line, so the file has to be right when it is handed
over.

## Read first, whole

- `<unit>/SCRIPT.md` (EMOTION, PEAK lines, an optional GUESS, NARRATION and VISUAL per scene; the VISUAL, with
  every on-screen string in `code`, is the source of what is shown) and `<unit>/FACTS.md` (where each figure
  comes from; on-screen figures and source tags stay exact).
- `TREATMENT.md` (the look and its rules) and any fact sheet the course keeps for the subject of the film.
- `<kit>/references/builder-brief.md`, then the parts of `<kit>/references/library.md` for the components you
  use (read its contents list and search it). Name objects by the library's component names where one fits;
  write "new element" with a full description where it has none.
- `<kit>/references/formats.md` section 5 and the course's best finished storyboard, if there is one: the model
  for format and level of detail (front matter, "How to read this", "Conventions for this film", "Recurring
  elements", one `## Scene Sxx - title` section per scene with group, pad_after, purpose, reads, hold,
  transition_in, sound and the beat table). Follow its format exactly, since `timeline.py` parses it; do not copy
  its content.
- `<unit>/work/STORYBOARD-RULINGS.md`, if it exists: the director's rulings on an earlier draft. They bind you.
- Every picture file the VISUAL names: check that it exists and open it, so the framing you write is true to the
  picture; read the record it cites when a beat depends on it.

## Rules

The rules of `templates/briefs/storyboard.md` (cues, PEAK beats, on-screen text, pace, groups, continuity,
chapters, names, sound, what cannot be shown). Two more for a writer with file access: edit nothing but
`<unit>/STORYBOARD.md` and `<unit>/work/STORYBOARD-NOTES.md` (never SCRIPT.md, FACTS.md, the takes or another
unit), and record, re-record or edit no audio and call no paid service.

**A line that must stay beside a statement** (a source line, a mark such as "our inference", the frame of a what-if) is
named in every beat row where the statement stands, with the beat it leaves on: a builder draws what the row says, and
a line named once is dropped too early or left up too long. It arrives with its statement, not a second later, and it
is pinned to the screen and not to the scene, so that a camera push cannot carry it out of the frame. Three of four
films broke this and were caught only in review.

## Checks that must end clean

1. `python3 $K/storyboard_strings.py <unit>`: prints every `code` string that neither the script nor the kit
   gives. Remove each one, or keep it only when it is a line-broken or shortened form of a script string, and list
   every kept one in the notes with the script string it comes from.
2. `$PY $K/timeline.py <unit>`: resolves every cue against the recorded takes and lints the storyboard. Fix every
   error and warning that belongs to the storyboard (a cue not found, cues out of order, a still stretch, a beat
   too dense). It needs the takes (`<unit>/work/voice/takes/<unit>-Sxx.mp3`). If they are not there yet, finish
   the storyboard, wait for them (check every few minutes, for as long as your message allows), and if they still
   are not there, say so in the notes and check every cue against SCRIPT.md's NARRATION with `$PY
   $K/lint_script.py <unit>` (it checks each cue is a quote of its scene).

Then count: every scene of SCRIPT.md has its section, and every PEAK phrase has its beat.

## Hand over

- `<unit>/STORYBOARD.md`, complete.
- `<unit>/work/STORYBOARD-NOTES.md`: the groups and their frame counts from the timeline; decisions where the
  VISUAL was ambiguous or would not fit; strings shortened or split (script -> screen); disagreements between
  VISUAL and NARRATION; new elements the library lacks, and which of them appear in more than one group (the film
  kit, see builder-brief.md); what a builder will find hard; the last lines of both checks. End it with a short
  list headed "For the director" that holds only the decisions the director must rule on.
- A final message of under 400 words: the last lines of both checks, the groups, and only the items for the
  director.

## The director's rulings

The director answers the "For the director" list in `<unit>/work/STORYBOARD-RULINGS.md`, one ruling per item
(accepted, changed to ..., or refused, with the reason), and fixes the storyboard or sends it back. Where a
ruling and the writer's notes disagree, the ruling wins; builders read the rulings for their group with the notes.
After the rulings, `bash $K/scaffold.sh <unit>` rebuilds the timeline, runs the strings check again, drafts
the bed map when it is missing (the director reads it), makes the group projects and prints the line per group
the builder messages need.
