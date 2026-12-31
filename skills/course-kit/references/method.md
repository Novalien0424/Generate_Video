# Method: from an idea to a published film

The order of work for one film of a course, who does each step, and the gate after it. Commands assume the working
directory is inside the course folder (or `--course PATH`); `K=<kit>/scripts`, `PY=` a Python with numpy, scipy,
soundfile, jieba, Pillow and fontTools.

## Contents

Order of work for a new film · Roles · 0. A new course · 1. Script and facts · 2. Lint · 3. Fact check · 4. Voice ·
5. Timeline · 6. Storyboard · 7. Picture groups · 8. Sound · 9. Captions and chapters · 10. Delivery · 11. Review ·
12. Publish · 13. Tidy and close the session · Gates that never move

## Order of work for a new film

1. The measurement or lab run the film rests on, so that the script is written from a record and not around a gap.
2. The script and facts, then lint; the director reads the whole narration in one go.
3. Two independent fact checks: one local, by an agent with tools (records, counts, web pages), one on the API from
   files alone (step 3). The director decides every finding.
4. Storyboard and voice in parallel: both start from the decided script; the timeline joins them.
5. `scaffold.sh`: the timeline, a drafted music map (the director reads it before the finish run), the group projects.
6. Builders: the first group builds the film kit and writes its ready marker, the others wait for the marker (step 7).
7. The review workflow, the director's rulings, one fix round per group, then the finish run (steps 7 and 10).

The numbered sections below give each step's commands and gate.

## Roles

The director (the main session) writes, directs and judges: the script, the facts, voice direction, the
storyboard and every verdict. Writers, fact checkers and storyboard drafters work from the briefs in
`templates/briefs/` (a storyboard writer with file access from `references/storyboard-writer.md`); group builders from `references/builder-brief.md` and a filled `builder-map.md`. A fact check
or text review that needs only files goes to the API through the `delegate` skill (`fact_check.sh`); checks that
need tools (lint, renders, pictures, web pages) stay local. Builders never render, commit or spend. Agent reports
sometimes mistype a path (most often the home folder): resolve a path yourself before concluding a file is missing.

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

For the local checks: search for a product word or acronym case-sensitively and as a whole word
(`grep -nw 'ABC'`); a case-insensitive search for a short acronym matches ordinary words and reports false hits.
Read a large lab record by key, printing only the few keys a scene cites (`python3 -c` with `json`, or `jq`);
never dump the whole file into the session.

What a checker with tools is asked for beyond matching figures (each found in real scripts that had passed a
read, 2026-12-25):
- **The words name the calculation that ran.** Where a sentence or a code card says how a figure was reached
  ("take these out", "swapped"), read the lab's code or recount from its rows: a record's own label can be looser
  than its test, and a viewer can redo the sum from the numbers on screen and get another answer.
- **Two figures that stand together come from one sample.** A count over 57 questions beside an average over 67,
  or a count over all items after a sentence about a subset, is a finding even when both numbers are right.
- **Who judged.** A label or list a lab agent made by looking at pictures is an AI assistant's, on screen and in the
  record, never "by hand" or "one person". The lab brief says so, so that the record does not start the error.
- **Sums drawn on screen close.** Piles that open out of a total add back up to it, or a pile is missing.
  The same for a product: factors printed beside a total (`762 次 × 16 毫秒` beside `12.4 秒`) carry enough digits
  that a viewer who multiplies reaches the total shown. A chart from the lab may print rounder labels than the
  record; the film takes its factors from the record.
- **Whose rule, whose total.** A wait, a share or a per-task figure is named for what it belongs to (the
  experiment's rule, one kind of work, one stage's loss), or it is heard as every system's, the whole night's or
  the whole result.
- **A confirm pass after the fixes**, by the same checker, on the script as it stands: a fix made for length or
  for the ear can change the meaning (a verb that covered one measurement now covers two). Only its "clear to
  record" opens the voice step.

## 4. Voice

```
bash $K/voice.sh u01 --max-usd 3 --authorized-by "<the requester's words approving this spend>"
```

This is the paid route. With `voice.provider` "free" in course.json (or no voice named and no key on the computer) the
same script takes a free voice, needs neither option, writes the same take files and skips the voice check: listen
once instead. `--free-voice` moves a course to it on purpose; a unit with paid takes needs `--set-paid-takes-aside` too.

Neither route records a unit whose fact check is still a checklist without its report (`fact_check.sh` exit 7);
`--unchecked` does it on purpose and is noted in `work/voice/voice.log`.

Runs lint, refuses while an open mark is left, writes the batch (`voice_batch.py`), plans and records the takes
(`skills/elevenlabs-v4/scripts/el.py`), then the voice check (`voice_qa_inputs.py` + `voice_qa.py`) and, when a
storyboard exists, the timeline. The ceiling and the authorization come from the requester every time; the kit
holds no default. Gate: the director listens to every take the QA report flags and to every PEAK.

Read the report's heard differences as a listener would, not only as recognition noise. Most are digit forms
or harmless homophones (它／他). One that makes a different sentence which also sounds true is a fault of the
script, since the film has no burned captions: 「適用時」 was heard as 「試用時」 in a product sentence. Reword it so
the ear cannot take the other word (「適用的情況下」), record that scene again and note the change in `FACTS.md`.

The same goes for a character with two readings. The voice chooses one, and the wrong one is another real word:
「重量」 meant as "measure again" (chóng liáng) can come out as "weight" (zhòngliàng), and 「別人量的呢」 was read with
量 in the falling tone. Measuring pitch or asking the recogniser does not settle which was said. Write the sentence
so only one reading is possible (「重新量」, 「量出來的」) before the first recording, and where the report hears such a
character as another one (量 → 亮), reword and record again instead of taking the same text a second time. An
on-screen string may keep the short form; cue it by beat, not by matching the voice's words.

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
script does not give) and the timeline. `$PY $K/draft_bed_map.py u01 --write` drafts the bed map from the storyboard
and cues (title card in, guesses sparse, resolve near the end) for the director to read and edit; `scaffold.sh`
drafts it when it is missing or still the template, because the sound step stops the finish run without one. The
director reads the drafted map, and edits it, before the finish run. The director rules on the writer's "For the
director" list in `u01/work/STORYBOARD-RULINGS.md`. Gate: the director has read the storyboard against the script
scene by scene, and both checks end clean.

## 7. Picture groups

```
bash $K/scaffold.sh u01             # timeline, strings check, bed map, every missing group project, a line per group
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

`check` also fails on swallowed code: a `//` comment in the middle of a line with a call after it. The scene code sits
inside Python strings, where a note is easily added in front of the rest of a line, and the script stays valid without
the call, so the engine passes it (a fix round lost a camera push this way). Each hit is printed as `file:line: text`;
put the comment on its own line or at the end.

**Many groups at once.** Build in two stages per film: the kit builder writes the kit (a function for every
picture that crosses a group boundary, the notes, proof stills, the ready marker) and builds group A; the other
groups start only when the marker exists, briefed from the standing brief, a short builder map and the kit's
notes. The director's rulings outrank the storyboard, and the storyboard outranks a builder's taste. A group that
finds a kit fault works around it and reports it; send the report to the kit's author the same hour, so the fix
reaches every group. A film whose groups were built before it had a kit gets one consistency pass across its
groups (the same element drawn the same way on both sides of every boundary) before its final render, not a
retrofit of the kit.

**Judging a group.** First check that the sheet is from the final build: it is newer than `build.py`
(`find u01/hf/A/review -name 'review-cues*.jpg' -newer u01/hf/A/build.py` lists it only then). A stale sheet is not judged; judge fresh stills or ask for a new
sheet. Then read every cue of the sheet for the use of the frame:

- the content centred vertically and using the width; the main element at least half the frame wide;
- never a small picture in a mostly empty board (dashed slots for what is coming, or the first element landed
  centred and moved when the next arrives);
- text a viewer must read at or above the stated floor (builder-brief.md, "Composition"), smaller only in a recap
  of text already read large; a picture the viewer must inspect at or above its own size floor;
- no camera push that cuts required text or tiles at the frame edge;
- no board bare at a cue for more than a few frames (exits and entries overlap);
- no outline, board or card left empty for seconds after its cue: its content arrives within a few frames;
- no card landing over a picture or a table row: it goes on free mat beside it, or the layout makes room.

A cue sheet shows each cue's instant. Where the beat has a camera push the sheet understates the frame's use, so
ask for a still at the end of the push before ruling. On a tiled sheet, judge position inside each tile.

**Reviewing many groups.** `templates/review-groups.workflow.js` (a Workflow script; its `args` are listed at its top)
starts one reviewer per picture group, which returns structured findings (severity, kind, scene and beat, frames,
what, evidence, fix), then one refuter per group, which tries to disprove each finding from the stills. The
director rules on what survives, and may overrule the refuter: "the storyboard asks for exactly this" refutes a
builder's fault, not a fault of the storyboard itself. An `unverified` finding is open, not refuted.

- Name every agent's model (the script's `model`, default `opus`); an unnamed one inherits the session's.
- Every agent writes scratch images into its own subfolder: two reviewers sharing one overwrote each other's montages.
- Read the results from `journal.jsonl` in the run's transcript folder (its `result` lines, joined by `agentId` to the
  `started` lines that carry the labels); the task output shown in the session is truncated.
- A fix round never changes a group's frame count: the timeline and the neighbours' seams depend on it. A fix that
  needs more time is a script or storyboard change.

A builder's report is evidence to check, not a verdict: measure one seam again yourself (`magick compare -metric
RMSE`), open the stills at full size wherever real footage is shown (faces and plates unreadable at full size),
and trace two or three on-screen figures to the record they come from. Send a group back with numbers: which beats
and frames, the target widths and text sizes, which stills to return; and say what is accepted, so it is not
reopened. Name each element by the text it shows (the dark tape `…`, the card headed `…`), not by its role: told to
enlarge "the recall chip", a builder enlarged the card beside it. A second return on the same point repeats the
string, the size and the place. Log each verdict with the clock time (`date`, not an estimate) in the unit's work
folder.

When the last group of a film is accepted, tell its builders the group is closed (the finish run rebuilds from
`build.py`, so an edit after acceptance reaches the film unseen), then start the finish run, or add the unit to the
render queue's list (step 10).

A finish run stops before rendering when one group's check warns, and in a queue that stop is found hours later.
Two habits keep it from happening: after any change to a shared part (the film's kit, the picture library), rebuild
and check every group that uses the part, not only the one the change was made for; and while the lane renders one
film, build and check every group of the films waiting behind it (`hfgroup.py build` then `check`, group by group),
so a failing group is mended before its turn.

Where groups copy a part from the group that owns it (the owner's `hf/A/tags.js` read into each user's `assets/` at
build time), `$PY $K/shared_copies.py u01` before the unit is queued: it lists every copy that differs from its
owner's file and every group whose check is older than its own sources. A user that finds a fault in a shared part
reports it with a small case and marks its workaround; the director sends the case to the owner, and after the
owner's fix every user drops its workaround, rebuilds and checks again.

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

Each chapter name must fit its share of the line at the smallest font size (a short last chapter takes a short
name); chapters.py tests that before it writes, and `chapters.py u01 --check` tests without writing.

## 10. Delivery

```
caffeinate -i $PY $K/deliver.py u01 all      # render, join, compose, verify
```

Renders each group with the pinned engine, joins frame-exactly, mixes voice, bed and effects, adds two soft
subtitle tracks and the chapter line, and runs the pipeline's `verify.py`. Gate: verify passes.

Scan the group renders before the film is assembled, because a fault found then costs one group's render:

```
caffeinate -i $PY $K/deliver.py u01 render [A B]   # the delivery renders alone
$PY $K/render_scan.py u01 [A B]                    # exit 1 on a still span, a flat run or a missing render
```

It lists every span of 2.5 s or more (`--min`) in which nothing moves, by scene and beat, and every run of frames of
one flat colour (a scene that is not shown). Fix the group that fails, build and check it, and render and scan that
group alone; make the sound again (step 8) before `deliver.py u01 all`, which keeps the renders that are up to date.
Fill a still span with motion that belongs to the line being spoken (the part it names moves, lights or is written),
not with decoration: a drifting background passes the scan and tells the viewer nothing. Title and end cards are
listed too; whether one may stand still is the director's ruling.

Motion that covers a few pixels (a switch that flips, a small tag that swings) does not break a still span, either for
the scan or for a viewer across a room: move something large enough to be noticed.

`stills` and the review sheets come from the engine's snapshot, which draws some 3D turns flat or a few pixels off
where the render draws them right. Judge a turn on the render, or on a short draft clip, before calling it a fault.

A "one-frame flashes" warning is often the first frame of a fast camera move: `bash $K/check_flash.sh
u01/renders/u01-final.mp4 <seconds>…` prints the neighbour and across RMSE around each and reads `flash` (frame n
differs from both neighbours, n-1 ≈ n+1: fix it) or `move` (n-1 vs n+1 as large as the neighbour pairs: no fault).
Open the sheet it writes all the same: one warning was a plate set down from oversize whose last digit was off
the frame for four frames, which reads as `move`. The scan does not flag every such landing, so look at the
first frame of each oversize arrival that is wide or sits in a slot.

The verify scan does not see a small element that goes dark for a frame or two (a word under a highlight band, a
marker in a terminal): the frame barely changes. Where a film lights words in a quick run, step through one such
run frame by frame in the finished render (`ffmpeg -i <film> -vf "select='between(n,A,B)',tile=3x2" -frames:v 1 out.jpg`).
Two causes met so far: a workaround in a `build.py` that outlived the library fix it worked around (after a library
change, grep every build for workarounds of the changed function and delete them), and two lights closer together
than the highlight's own run-in and run-out (keep a terminal's `light` calls at least 7 frames apart).

A newly built unit is finished in this order: chapters made (or made again) first (step 9), then
`bash $K/finish.sh u01`, which tests the chapters, rebuilds and checks every group, makes the sound again and
delivers; it stops before any build when a chapter name does not fit, before any render unless every group's
check passes, and exits with deliver.py's own status. The groups are built in turn and checked all at once (six
engine calls at a time unless `HFGROUP_SLOTS` says otherwise). Running beside many group builds on one machine, give
the finish its own engine slot so it never waits behind them and adds one browser, not six; the delivery render itself
does not wait for a slot. `finish.sh` renders and joins in one run, so there the render scan comes after it, on the group
renders it leaves.

```
HFGROUP_SLOTS=1 HFGROUP_SLOT_DIR=~/.cache/course-kit/finish-lane bash $K/finish.sh u01
```

**Finishing many films.** Write the units in a list, one a line, and start the queue twice (two lanes, each its own
background job); lines may be appended while it runs.

```
caffeinate -i bash $K/finish_queue.sh work/finish-list.txt       # one lane; the same command again is the second
```

Each unit is claimed by one lane (`work/finish-claims/<unit>`; remove the folder to run it again) and gets one line in
`work/finish-status.txt`: whether a new final file exists, exit code, times, verify counts. A failed unit does not stop
the lane, so read that file. A lane stops when the disk has less than `FINISH_MIN_FREE_GB` (4) free. Two lanes are
enough: the video tool renders one project at a time, so one film is checked while the other renders, and more lanes
only help the checks. Measured on one Apple-silicon Mac (2026-12-23): fourteen finish runs started at once starved one
another for 40 minutes; two lanes finished about one 8-minute film every 9 to 11 minutes.

**Rendering after a fix round.** Several render lanes may be queued at once only when the helper that starts them waits
for a free slot (`deliver.py render` does not wait by itself). Start each lane as its own background command, so that
the end of each is reported. A fix round over four films queued twenty groups, two at a time, for about three hours, so
rule on fixes with the queue in mind: a group rendered again for one weak point costs about a quarter of an hour.

Assemble the films one after another in one background command, or let each command take a lock folder first (`mkdir`
succeeds for only one of them). Never wait with `pgrep -f <script name>`: it matches full command lines, and the
waiting shell's own command line holds that name. Three background commands each rendered their groups and then waited
for a free turn with `while pgrep -f '<assemble script>'; do sleep 20; done`. They saw one another and waited for good,
long after the one assembly that had not waited was finished. When a job that should take minutes has reported nothing,
look with `ps` for the real program it waits for before waiting longer: it may not exist at all.

## 11. Review

**The film check**, after each finished film, while the queue works on the next: a fresh reviewer with
`templates/briefs/film-check.md` reads the verify lines, looks at held pictures of 4.5 s and more, compares one frame
at rest per changed scene (for a new film, one per beat) from the final file with the storyboard, measures loudness and
silence, and confirms that the poster second shows the title card complete. It also looks where a frame at rest shows
nothing wrong: a required label through its picture's entrances and exits, a claim's qualifier wherever the claim
stands, chapter names, camera moves, moving markers. Name the course's labels and qualifiers in the brief. Verdict in
under 100 words: OK, OK WITH NOTES or FIX. In a revised film, a flaw in a beat unchanged from the published film is a note for the next revision,
not a stop. A film rendered again after a FIX gets a confirm pass, on the fixed frames only and from the new file,
before it is called done.

**The full review:**

```
$PY $K/review_pack.py u01
```

An independent reviewer (fresh, not the director) judges the stills pack, the strips and the timing against the
brief and the storyboard. The director decides the findings; a fix goes back to the step it belongs to.

`templates/review-film.workflow.js` runs this review with three agents, against the course's own review brief (`args`
at its top). One reviewer does the whole brief and scores. A second, beside it, does not score: it checks only what
may never be wrong, over the whole film at one frame a second, and says which checks it only sampled. It is there
because a reviewer who weighs everything passes over single marks: in four films it found faults the scoring reviewer
had not, among them a mark of the made-up example left on a scene about the real product, and a statement that
outlived its source line by five seconds. A refuter then tries to disprove every finding from the film and the
binding texts.

The director rules on every finding in writing, in `RULINGS.md` beside the review: fix (with the exact change), stays
or refused, each with its reason. The refuter's verdict is evidence for that ruling, as in step 7. When an axis scores
under the brief's pass line, fix what the reviewer names for it, and have it scored again in the confirmation round.

**The fix round.** `templates/fix-film.workflow.js` gives each picture group's rulings, word for word, to one fixer, and
then to a checker that takes its own stills and trusts nothing in the report; where the check fails there is one more
pass. The check asks two things: is each fault gone on screen, and did the fix damage anything else. It earned its
place with a fix reported as done that was only half done.

**The confirmation round.** `templates/confirm-film.workflow.js` runs once the fixed groups are rendered and the film is
assembled again. Where review rounds are capped at two, the second one does both jobs: it confirms the fixes and scores
the film afresh. A confirmer checks every ruled fix in the new film, looks for damage in the groups rendered again and steps
through every join. Beside it, a reviewer who has not seen the film reads the rulings but not the earlier review, and
scores every axis. A refuter then takes the new findings.

A pass in round 1 is not the last word. In four films every ruled fix was confirmed, and yet the fresh reviewer found
faults the first round had passed. In two of the films it scored one axis under the pass line after round 1 had passed
or nearly passed it. Expect a second, smaller fix pass, and leave time for it.

That second pass has no review round after it, so the director closes it. Rule on every finding: the refuter's verdict is
evidence, and the director may side with the reviewer against it. Send each fix through `fix-film.workflow.js`, so that
an independent checker confirms it on its own stills. Then look at each fixed moment in the new group render, on frames
taken by index, and at the joins of the changed groups. The report to the owner says plainly that the axis was not scored
again after that pass.

A fixer may solve a composition point with a look the treatment forbids: one used a soft gradient rim where the
treatment allows only flat fills, and the checker passed it. The fix template now has both read TREATMENT.md. Where a
ruling invites such a shortcut (a light, a wash, a highlight), name the rule at stake in the ruling, and look at the
stills of every fix yourself.

After any change to a shared part, look at that part in every film that uses it, including the films that override it.
A kit change made for one film moved a heading in another, which had hidden the very part the change made room for,
and a passing check does not show that.

**The season audit**, once all films of a season are finished: revisions.md, section 10.

## 12. Publish

The `publish-course` skill uploads the final file and its caption tracks and builds the course page. Only after the
owner's go-ahead for that film.

## 13. Tidy and close the session

When cleanup was requested and the owner has accepted the films:

```
$PY $K/tidy_units.py <course> u01 u02            # or --all-finished; lists files and sizes, then again with --apply
```

It removes only what the next finish run makes again by itself: the sound stems, the mix, the joined picture and the
group renders. The final film, captions, narration, takes, sources, timeline, review sheets and stills stay. It skips a
unit without a final film or that could not be rebuilt, and refuses while a finish run or queue works in the course.
The next fix of a tidied film renders every group again, so do not tidy a film whose film check is still open. (The
pipeline's `tidy.py` is for a single-film project and does not know a course's layout.)

Two things the tool leaves grow with every review round, and can go once a film is delivered: the builders' and
checkers' stills in the picture projects (`hfgroup.py stills` makes them again), and the pictures in
`renders/qa/review<n>/` that no paper of that round names. Keep every paper and every picture a paper names: they are
the evidence for the rulings. In four films with two rounds each that was about 1 GB, and the agents' scratch folders
held nine times as much, so empty the session's scratch folder too.

**Shelving** gives back more, once the whole course is finished, accepted and published and the owner wants the space:

```
$PY $K/shelve_units.py <course> --all-finished --protect-manifest <publish manifest>   # lists; then again with --apply
```

A shelved unit keeps the final film with its compose.json, every file in the unit's root and `work/`, with the narration
as a FLAC that decodes to the same samples. The picture projects (`hf/`), every other file in `renders/` (QA sheets and
kept old films too), the sound stems and the render logs go, and that cannot be undone. Any path the JSON manifest names
is protected: the run refuses rather than remove one. A later fix starts with
`shelve_units.py <course> u01 --restore-narration --apply` (the revision and finish tools read `work/narration.wav`).
A picture fix then means building the part again from the storyboard, a full finish run needs every group built again,
and the sound bed is synthesized again.

Before saying that nothing is running, list the session's own child shells, not only render processes: wait loops that
picture agents started outlive the agents. From a shell the session starts, its parent is the session:

```
ps -axo pid,ppid,etime,command | awk -v p=$PPID '$2 == p' | cut -c1-200
```

Read what each one waits for, and stop only those this session started and no longer needs.

## Gates that never move

- Nothing is recorded before the fact check is decided and no open mark is left.
- Every paid step carries its ceiling and the requester's authorization in the command; the tools hold neither.
- Nothing is published that a film points to but does not exist (a page, a quiz, a handout).
- A later decision of the owner outranks an older note in any file.
