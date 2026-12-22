# Reviews, fact checks and revisions by API

Contents: when this route fits · the kit · the check brief · the report · pairing with a local
lookup · timing · a second check · a revision returned as files · drafts by API (tried, not
proven) · cost and spend habit

## When this route fits

A reader that must judge a text against documents, and needs nothing else: a fact check of a
script against a fact sheet and its source, a second check after a revision, a revision from a
final record. The API model has no tools, so anything that needs a file opened, a figure looked
up in JSON, a picture seen, a linter run or characters counted exactly is not its job: it lists
those, and a local agent does them (below).

## The kit: one brief and one set of attachments per kind of job

Every check of the same kind sends the same brief and the same standing documents, and only the
unit under check changes. Write them once as a kit file and run it with `scripts/kit.sh` (its
header shows the format); `--count` on the first item of a kind, then the real runs.

```bash
K=~/.claude/skills/delegate/scripts/kit.sh
$K checks/fact-check.kit --file u03/SCRIPT.md --file u03/FACTS.md --count
$K checks/fact-check.kit --file u03/SCRIPT.md --file u03/FACTS.md --out checks/u03-check.md --label u03-check
```

What a fact-check kit held for a course of films (2026-12-22): the checker's standing
instructions, the fact sheet that is the only authority on the product, a text copy of the source
the sheet was written from, the direction notes and the latest change of rules, and the course
plan (for references to other films). Per item: the script, its fact file, and the lab record or
earlier report it depends on. Attach the derived fact sheet, not the confidential document it was
written from, and tell the user which internal documents went (SKILL.md, "Not sent").

## The check brief

The shape that produced usable reports:

1. **Role and stakes.** "You are the independent fact checker; you did not write it; a wrong
   sentence you miss goes into a finished film."
2. **"You have no tools here."** Where the standing instructions ask it to run code, open
   pictures or read the web, it lists the item under "Needs a local check" instead of trying.
3. **Each document and its authority:** which one is the only authority, which is evidence of
   intent and not proof (the writer's own fact file), which holds the latest rules.
4. **What to do, in order:** read the source and the sheet whole before the script; then sentence
   by sentence, and every on-screen string; then as the viewer ("what will they believe after
   this sentence, and is it true?"); then against the plan and neighbouring units.
5. **The report shape** below, with a word limit, and "do not pad, do not soften a finding".

## The report

At most about 2,500 words, in a fixed order:

- **Verdict**: one paragraph: ready or not, and what stands in the way.
- **Counts** by severity (for example WRONG, MISLEADING, UNSUPPORTED, SPEC, LANGUAGE, SUGGESTION).
- **Findings**, most severe first. Each: where, the exact sentence quoted, why, the row or page it
  was judged against, and a replacement that can be pasted in. No finding without a replacement.
- **Names**: a table of every product component the text names against the source's name for it.
- **Needs a local check**: each thing it could not verify, as a precise instruction (the figure,
  the sentence that carries it, the record and key cited).
- **Checked and right**: a short list, so the reader knows what was covered.

Ask for what it verified to be marked apart from what it inferred. The paste-in replacements are
what make a report cheap to act on: the director can apply them directly.

## Pairing with a local lookup

Send the "Needs a local check" list to a cheap local agent (Sonnet) or to the writer agent that
already has the files. Ask for a table: item, where it appears, the key path read, the value
found, MATCH / DIFFERS / NOT FOUND. Example: 40 figures of one script checked against a lab's
JSON in about two minutes, all MATCH, with two figures the record had not printed read out and one
derived total traced to the keys that give it.

## Timing

Send the check after your own edits to the same text have landed. Twice a check sent a minute
before the director edited a scene spent its findings on sentences that were already gone.

## A second check

Attach the first check's report as an extra file and ask: confirm each earlier finding fixed
(CONFIRMED / PARTLY / NOT FIXED), then check the whole text afresh; do not assume the rest is
right because it was read before.

## A revision returned as files

The API writer can return whole files. Ask for exactly this shape and nothing outside it:

```
=====REPORT=====
(at most 500 words: each change, old -> new, with its source; what could not be found; what to check locally)
=====SCRIPT.md=====
(the complete revised file, nothing omitted)
=====FACTS.md=====
(the complete revised file, nothing omitted)
=====END=====
```

Install with `scripts/unpack.py` (dry run first, then `--apply`; it backs up the old files to
`before-unpack-<time>/` and refuses an answer without `=====END=====`, a part that starts with a
code fence, or names other than `--expect`). Then run the project's own linter, and give the
report's "check locally" items to a local agent: the API writer cannot run the linter or count
characters exactly, so a length range or a "phrase occurs exactly once" rule is checked here.

## Drafts by API

**A script's first draft** (2026-12-22): one brief that carries the rules easy to miss, the film's own row and
neighbours, and the marker output shape; attachments are the writer brief, the plan, the fact sheet, one recorded
script with its fact file as the format model, the neighbouring scripts and the lab records the film may quote.
About 100K–190K tokens in, so US$1–1.5 before the answer. The draft then passes the same gate as any other
(check, revision, second check, the director's read).

**A storyboard with its animation map** (2026-12-22, two films): sent whole with `--effort high` and
`--max-tokens 128000`, both answers were cut off at the ceiling in the eleventh and twelfth of twelve scenes, at
about US$5.90 each. Thinking is billed as output and took most of the budget. Do not send a whole storyboard in one
call: split the film in two or three scene ranges (each call gets the full script, and the scene ids it owns), or
use `--effort medium`, and price it first. A local Opus builder that drafts its own group's map from the script is
the cheaper route when the director reviews the map anyway. Read any draft against the script before a builder
sees it.

## Cost and spend habit

- `--count` before the first job of a kind; `ledger --month` after a batch; the figure (and the
  month so far) in the report to the user.
- `--max-tokens 100000` or more for long reviews on Fable: thinking counts as output. Measured on
  2026-12-22 (ledger estimates, Fable 5.2, effort high): about twenty checks of one script each,
  52,000–96,000 tokens in and 33,000–56,000 out, US$1.7–2.7 apiece; one check of eight films at
  once, 475,000 in, US$5.35; one full revision, 53,000 in and 56,000 out, US$2.67. At the 64,000
  default the longest would have had little room; earlier, three Opus runs capped at 40,000 spent
  it all on thinking and returned nothing.
- Each check took 5–8 minutes. Several ran at once as background jobs (thirteen finished within
  twenty minutes) with no rate-limit error, so start them together and do other work meanwhile.
