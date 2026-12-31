---
name: course-kit
description: Builds a course of narrated Traditional Chinese explainer films whose pictures are drawn by code (HyperFrames with a ready picture library, "the duty desk"), from a new course folder through script lint, an API fact check, paid narration, a timeline cued to the voice, group-by-group picture projects, synthesized sound, captions in two languages, chapters and frame-exact delivery, plus the tools to revise a film after publication. Use when starting or continuing a multi-film course, lesson series or teaching season in this style, adding a film to one, re-voicing or correcting a published film, or building, checking or extending the picture library and its kit sheet.
---

# course-kit: narrated course films, from course folder to delivered file

A generic, tested copy of the machinery behind the first course made in this repository. It holds no course
content: every course keeps its own folder, found by `course.json`, and its own settings in that file.

- Scripts: `scripts/` (Python 3.12 with numpy, scipy, soundfile, jieba, Pillow, fontTools; shell for the paid and
  API steps). Each prints its usage with no arguments. They find the course by `--course PATH`, else `COURSE_ROOT`,
  else the nearest `course.json` at or above the working directory.
- Picture side: `py/hfkit.py` (writes the HyperFrames files), `py/build_template.py` (a group's first build.py),
  `lib/` (the JavaScript and CSS library), `kit/build.py` (the kit sheet: every family of components, sample text
  and pictures drawn by code).
- Starting points: `templates/course/`, `templates/unit/` (a two-scene sample film that passes lint),
  `templates/briefs/` (writer, fact check, storyboard, builder map, reviser, film check; season-revise, season-audit and
  season-recheck for a season revised in bulk; season-audit-readers for a season audit),
  `templates/review-groups.workflow.js` (picture review: reviewer, then refuter), `templates/review-film.workflow.js`
  (a finished film: two reviewers, then a refuter), `templates/fix-film.workflow.js` (the fix round: fixer, then checker),
  `templates/confirm-film.workflow.js` (after the fixes: confirmer and fresh scorer, then refuter).
- Other skills it calls: `elevenlabs-v4` (el.py, voice_qa.py), `opus-video-pipeline` (compose.py, verify.py,
  chapter_timeline.py), `delegate` (the API fact check), `publish-course`. Each is looked up beside this
  skill, then in `~/.claude/skills/`.

## Read when

| File | When |
|---|---|
| [references/method.md](references/method.md) | planning or running any step: the order of work, roles, gates |
| [references/formats.md](references/formats.md) | writing or reading any course file: course.json, SCRIPT, STORYBOARD, cues, captions, sound maps |
| [references/library.md](references/library.md) | building a picture group or changing the library: commands, time rule, every component |
| [references/storyboard-writer.md](references/storyboard-writer.md) | briefing an agent that writes a storyboard in the course folder and runs its checks; the director's rulings |
| [references/builder-brief.md](references/builder-brief.md) | briefing a group builder (send it with a filled `templates/briefs/builder-map.md`); a film kit shared by groups |
| [references/revisions.md](references/revisions.md) | correcting a published film: proposal, apply, re-voice, rebuild, splice or patch; revising a whole season in bulk; auditing a season against its sources |

## Order of work (one film)

`K=<this skill>/scripts`; run inside the course folder.

1. New course (once): `python $K/new_course.py <folder> --title "…"`, then fill `course.json`, BRIEF, TREATMENT,
   COURSE.
2. New film: `python $K/new_unit.py u01 --title "…"`; a writer fills SCRIPT.md and FACTS.md
   (`templates/briefs/writer.md`).
3. Lint: `python $K/lint_script.py u01` (no ERROR before anything else).
4. Fact check by API: `bash $K/fact_check.sh u01 --dry`, then without `--dry`; decide every finding. With no API key it
   writes a checklist and exits 7: work through it with a fresh sub-agent and write the report it names. Until then
   `voice.sh` records nothing; `--unchecked` is the user's decision, never yours.
5. Voice. A course that names ElevenLabs (paid): `bash $K/voice.sh u01 --max-usd N --authorized-by "…"`; the ceiling and the requester's words come
   from the requester each time. A missing key stops it; never pass `--free-voice` to get past that without the user's
   word, because it changes the whole course's narrator. A course on a free voice (`voice.provider` "free", which
   `new_course.py` sets when there is no key): `bash $K/voice.sh u01`. Both refuse while an open-figure mark is left. Tail fades the voice check proposes:
   `python $K/fix_tails.py u01 [--rev NAME] [--dry-run]`.
6. Timeline: `python $K/timeline.py u01` (after the storyboard exists; voice.sh runs it when it can).
7. Storyboard: STORYBOARD.md and work/bed-map.json (`templates/briefs/storyboard.md`, or
   `references/storyboard-writer.md` for a writer with file access); lint again;
   `python $K/storyboard_strings.py u01` (on-screen strings the script does not give); timeline again; the bed map:
   `python $K/draft_bed_map.py u01 --write` drafts it from storyboard and cues, the director reads and edits it.
   Director's rulings: the director answers the writer's "For the director" list in
   `u01/work/STORYBOARD-RULINGS.md`; a ruling wins over the writer's notes, and builders read both.
8. Picture groups: `bash $K/scaffold.sh u01` (timeline, strings check, a drafted bed map when it is missing, every
   missing group project, one `<unit> <group> <scenes> <frames>` line per group), then
   `python $K/hfgroup.py build|check|review|stills u01 A`, one builder per group (`check` also fails on a call hidden
   behind a mid-line `//`); a film kit first when groups share
   new elements (builder-brief.md). `review` ends with the frame-use check (`frame_use.py`). Many groups at once are
   reviewed with `templates/review-groups.workflow.js` (method.md, step 7).
9. Sound: `python $K/sound.py u01`.
10. Captions and chapters: `python $K/captions_en.py u01`, `python $K/chapters.py u01` (refuses a name that does not
    fit its share of the chapter line: a short last chapter takes a short name; `--check` tests without writing).
11. Delivery: `caffeinate -i python $K/deliver.py u01 all` (render, join, compose, verify; it stops while a stand-in
    picture is left: `--allow-stand-ins` only on the user's word); for a new or rebuilt group run `deliver.py u01 render`
    first, then `python $K/render_scan.py u01` (still spans and flat frames, by scene and beat); a flash warning is
    tested with `bash $K/check_flash.sh <film> <seconds>…` (`flash` or a camera `move`). Many films: two lanes of
    `bash $K/finish_queue.sh <list>` (method.md, step 10).
12. Review: a film check by a fresh reviewer after each finished film (`templates/briefs/film-check.md`);
    `python $K/review_pack.py u01` for the full review, or `templates/review-film.workflow.js`, then the director's
    written rulings, `templates/fix-film.workflow.js` and, on the new final file,
    `templates/confirm-film.workflow.js` (method.md, section 11).
13. Publish with `publish-course` after the owner's go-ahead; when asked, tidy with
    `python $K/tidy_units.py <course> u01…|--all-finished` (lists; `--apply` removes what `finish.sh` makes again).
    A course that is finished, accepted and published is shelved with `python $K/shelve_units.py <course> u01…|--all-finished
    --protect-manifest <manifest>` (lists; `--apply` keeps the final film, the unit's papers and `work/`, and removes the
    picture projects). Before revising a shelved film run it with `--restore-narration --apply` first.

Revisions: `apply_revision.py`, `voice.sh --scenes`, `fix_tails.py --rev`, `finish.sh` (chapter test, rebuild, sound,
deliver; exits with deliver.py's status),
`splice_tail.py`, `patch_groups.py`, `despace.py` (spelled letters joined in an older film's captions),
`narration_digest.py` (every film's narration in one file, and the batch spec of a season's API jobs),
`script_vs_transcript.py` (is every script what its film says; first step of a season audit)
(references/revisions.md). One GPU job at a time on a machine: `gpu_run.sh <command>`.

## Rules the tools keep

- Nothing paid runs without `--max-usd` and `--authorized-by` from the caller; nothing is sent to the API that
  `course.json` marks local-only, and `fact_check.sh` prints its attachments first.
- Narration is the clock: no time is typed in seconds; every move lands on a cue quoted from the narration.
- The engine is pinned (`course.json` `engine`, default `hyperframes@0.10.21`); no cloud render, no sign-in.
- Sound is synthesized in code; no downloaded or generated music.

## Tests

`python -m unittest discover -s skills/course-kit/tests` (offline, synthetic data only).
