# Method: from an idea to a published film

The order of work for one film of a course, who does each step, and the gate after it. Commands assume the working
directory is inside the course folder (or `--course PATH`); `K=<kit>/scripts`, `PY=` a Python with numpy, scipy,
soundfile, jieba, Pillow and fontTools.

## Contents

Roles · 0. A new course · 1. Script and facts · 2. Lint · 3. Fact check · 4. Voice · 5. Timeline ·
6. Storyboard · 7. Picture groups · 8. Sound · 9. Captions and chapters · 10. Delivery · 11. Review ·
12. Publish · 13. Tidy · Gates that never move

## Roles

The director (the main session) writes, directs and judges: the script, the facts, voice direction, the
storyboard and every verdict. Writers, fact checkers and storyboard drafters work from the briefs in
`templates/briefs/` (a storyboard writer with file access from `references/storyboard-writer.md`); group builders from `references/builder-brief.md` and a filled `builder-map.md`. A fact check
or text review that needs only files goes to the API through the `delegate` skill (`fact_check.sh`); checks that
need tools (lint, renders, pictures, web pages) stay local. Builders never render, commit or spend.

## 0. A new course

```
$PY $K/new_course.py <folder> --title "課程名稱"
```

Fill `course.json` (voice id, lint ranges, caption words, media folders, fact sheets), `BRIEF.md` (audience, promise,
never-list), `TREATMENT.md` (the look; the library's look is the default) and `COURSE.md` (the plan: one row per
film, the facts table). Gate: the owner approves the brief and the plan.

## 1. Script and facts

```
$PY $K/new_unit.py u01 --title "看懂天氣圖"
```

A writer (brief `templates/briefs/writer.md`) writes `u01/SCRIPT.md` and `u01/FACTS.md`. Every figure comes from a
record; a missing one is an open mark 【待實測：…】 with a "Runs needed" line. Local runs that measure a figure go
through `gpu_run.sh` when they need the GPU (one job at a time on the machine).

## 2. Lint

```
$PY $K/lint_script.py u01
```

Gate: no ERROR; every WARN fixed or explained.

## 3. Fact check

```
bash $K/fact_check.sh u01 --dry            # what will be attached, nothing sent
bash $K/fact_check.sh u01 --count          # price estimate (needs the API credential)
bash $K/fact_check.sh u01 [records …]      # the check → work/checks/u01-check-YYYY-MM-DD.md
```

The checker sees the course's fact sheets, the script, the fact file and any records you add, never a file
`fact_check.local_only` names. The director decides every finding, fixes the script, re-runs lint, and does the
"Needs a local check" items. Gate: no WRONG or MISLEADING finding open; no open mark left.

## 4. Voice

```
bash $K/voice.sh u01 --max-usd 3 --authorized-by "<the requester's words approving this spend>"
```

Runs lint, refuses while an open mark is left, writes the batch (`voice_batch.py`), plans and records the takes
(`skills/elevenlabs-v4/scripts/el.py`), then the voice check (`voice_qa_inputs.py` + `voice_qa.py`) and, when a
storyboard exists, the timeline. The ceiling and the authorization come from the requester every time; the kit
holds no default. Gate: the director listens to every take the QA report flags and to every PEAK.

A take with a stray sound after its last word gets a `fix:` line (a tail fade) in the report.
`$PY $K/fix_tails.py u01 --dry-run` lists them, without `--dry-run` applies them (the take as recorded stays as
`<take>.pre-fade.mp3`; safe to run twice); run the timeline again afterwards.

## 5. Timeline

```
$PY $K/timeline.py u01
```

Narration is the clock: frames, cues, captions, narration.wav and the transcript. Re-run after any take or
storyboard change. Gate: it writes nothing unless every cue resolves.

## 6. Storyboard

The director (or a drafter, brief `templates/briefs/storyboard.md`, or a writer with file access,
`references/storyboard-writer.md`, then the director) writes `u01/STORYBOARD.md` and `u01/work/bed-map.json`. Run
lint again (it checks every cue against the narration), `$PY $K/storyboard_strings.py u01` (on-screen strings the
script does not give) and the timeline. The director rules on the writer's "For the director" list in
`u01/work/STORYBOARD-RULINGS.md`. Gate: the director has read the storyboard against the script scene by scene,
and both checks end clean.

## 7. Picture groups

```
bash $K/scaffold.sh u01             # timeline, strings check, every missing group project, a line per group
$PY $K/hfgroup.py new    u01 A      # once per group (scaffold.sh does it for all)
$PY $K/hfgroup.py build  u01 A      # after every build.py or library change
$PY $K/hfgroup.py check  u01 A      # the pinned strict check
$PY $K/hfgroup.py review u01 A      # review sheets, every cue
$PY $K/hfgroup.py stills u01 A 0,240
```

One builder per group, in parallel, each with the standing brief and a filled builder map. When the storyboard has
new elements that more than one group shows, the builder of group A writes the film kit first (`hf/filmkit.py`,
`FILMKIT.md`, `FILMKIT.ready`; builder-brief.md, "The film kit") and the other builders start when it is ready.
Gate per group: the check passes with every warning explained, and the director has looked at the review sheets
at phone width.

## 8. Sound

```
$PY $K/sound.py u01
```

The bed from `bed-map.json` and the effects from every group's `sfx-events-<G>.json`, synthesized in code. Read
`work/sound-report.json` (missing groups, busy windows).

## 9. Captions and chapters

```
$PY $K/captions_en.py u01           # after writing u01/captions.en.txt
$PY $K/chapters.py u01
```

## 10. Delivery

```
caffeinate -i $PY $K/deliver.py u01 all      # render, join, compose, verify
```

Renders each group with the pinned engine, joins frame-exactly, mixes voice, bed and effects, adds two soft
subtitle tracks and the chapter line, and runs the pipeline's `verify.py`. Gate: verify passes.

## 11. Review

```
$PY $K/review_pack.py u01
```

An independent reviewer (fresh, not the director) judges the stills pack, the strips and the timing against the
brief and the storyboard. The director decides the findings; a fix goes back to the step it belongs to.

## 12. Publish

The `publish-course` skill uploads the final file and its caption tracks and builds the course page. Only after the
owner's go-ahead for that film.

## 13. Tidy

`skills/opus-video-pipeline/scripts/tidy.py <unit>` (dry run, then `--apply`) when cleanup was requested; editable
sources (scripts, storyboards, build.py files, records) stay.

## Gates that never move

- Nothing is recorded before the fact check is decided and no open mark is left.
- Every paid step carries its ceiling and the requester's authorization in the command; the tools hold neither.
- Nothing is published that a film points to but does not exist (a page, a quiz, a handout).
- A later decision of the owner outranks an older note in any file.
