# Revising a published film

A published film is corrected, not remade: the scene list, scene ids and, where possible, beats stay, so that the
picture code changes only in strings and timing. Commands as in `method.md` (`K=<kit>/scripts`).

## Contents

1. Start · 2. The proposal · 3. Apply · 4. Re-voice · 5. Rebuild the changed groups · 6. Finish ·
7. Picture-only fixes · 8. What to keep · 9. Revising a published season in bulk · 10. Auditing a season ·
11. A wrong fact that many films show

## 1. Start

Make the folder `<unit>/work/rev-YYYY-MM-DD[-topic]/`. The trigger is a fact check report, an owner's note, or both;
run a fresh fact check of the published script when the facts moved (`fact_check.sh <unit> --out <unit>-recheck-…`).

## 2. The proposal

A reviser (brief `templates/briefs/reviser.md`) writes `REVISION.md` in that folder: decisions per finding, the new
scene blocks to re-voice (section 2), their beat tables (section 3), on-screen strings old → new with the groups to
re-render (section 4), sources re-read today (section 5), and the FACTS.md rows to change (section 6). The director
reviews it; a fact check of the proposal itself may go to the API like any script check.

## 3. Apply

```
$PY $K/apply_revision.py <unit> check                 # parse and validate, change nothing
$PY $K/apply_revision.py <unit> apply                 # SCRIPT.md and STORYBOARD.md; copies go to <rev>/before/
        [--rev NAME] [--with-optional] [--skip S04,S10]
$PY $K/lint_script.py <unit>
```

Without `--rev` the newest `rev-*` folder holding a REVISION.md is used. Then update FACTS.md by hand (section 6).

## 4. Re-voice

```
bash $K/voice.sh <unit> --scenes S03,S10 --rev <rev-folder-name> --max-usd 1 --authorized-by "<the requester's words>"
```

The old batch, plan, timeline and the named scenes' takes are copied to `<unit>/work/<rev>/before/`; only the named
scenes are recorded again (`--retake`); the voice check compares each new take with its old one
(`<unit>/work/voice/qa-<rev>-report.txt`); the timeline is rebuilt. Listen to every changed scene. Tail fades the
check proposes: `$PY $K/fix_tails.py <unit> --rev <rev-folder-name>` (only that report; `--dry-run` first), then
`timeline.py <unit>` again.

When a scene is inserted (a letter-suffixed id such as `S03T`), copy `work/timeline.json` to
`work/timeline-before-inserts.json` and run `sound.py <unit> --make-basis` **before** the insert: the timeline then
proves that every other group's render stays valid, and older sound events are re-timed.

## 5. Rebuild the changed groups

Change the strings section 4 lists in `hf/<G>/build.py` (a builder or the director), then `hfgroup.py build` and
`check` for each changed group, and look at stills of every changed beat.

## 6. Finish

```
bash $K/finish.sh <unit>
```

Rebuilds every group against the current timeline (so narration slices and sound events carry the new offsets,
also in groups whose picture did not change), checks each, makes the sound stems again (`sound.py`: the rebuild
rewrote the effects files they were made from), then `deliver.py <unit> all`. It stops before any render when a
group or the sound step fails. Log: `<unit>/work/finish.log`. Several films: the render
queue (`finish_queue.sh`, method.md step 10). After a fix, hand the unit back to the queue by removing its claim
(`rmdir work/finish-claims/<unit>`), and start a lane again if the queue has already ended: a lane that finds nothing to
claim exits. Then the film check (method.md step 11; after a fix, its confirm pass), the review pack, the reviewer, and
the owner.

## 7. Picture-only fixes

When only the picture of one or two groups changed and the other group renders are gone:

- A film **without** a burned chapter line: `splice_tail.py <unit> [G] [--raw] [--current] [--keep NAME]` stream-copies
  the film up to the group's first frame, then the new group render, and copies the sound and both caption tracks.
- A film **with** a chapter line: `patch_groups.py <unit> C E [--keep NAME]` re-encodes once, takes the new group
  renders and lays the old film's bottom band (the chapter line) back over them; captions are written again from
  `work/captions.srt` and `work/captions.en.srt`.

Both keep the old film beside the new one (`<unit>-final.before-splice.mp4` / `.before-patch.mp4` by default) and
stop without replacing anything when a check fails. Re-run `deliver.py <unit> verify` afterwards.

A film made before the captions joined spelled letters ("Edge V L M" on screen): `despace.py <unit>` rewrites its
captions and transcript in place (`--check` lists what is left; times and file dates stay). The film's embedded
caption track changes only when it is composed again (`deliver.py <unit> compose`, then `verify`); a caption track
already published elsewhere is replaced there.

## 8. What to keep

The revision folder (REVISION.md, `before/`, QA reports) stays with the unit as its record. The kept old film goes
when the owner has accepted the new one and cleanup was requested; `tidy_units.py` (method.md step 13) then frees the
intermediates.

## 9. Revising a published season in bulk

When films are added or re-ordered, or a fact sheet moves under many films at once. The API steps go through the
`delegate` skill, from files alone; `D=<delegate>/scripts/delegate.py`, `B=<kit>/templates/briefs`, `W=` a dated
folder under the course's `work/`. Keep in `W` the rules sheet (new order with each film's topic, settled wording)
and `order.json` (the unit names in that order). `<rev>` is one revision folder name for every film.

1. **Propose, one job per film.** `$PY $K/narration_digest.py --out $W --order $W/order.json --brief
   $B/season-revise.md --label revise --only u01,u02 --shared $W/RULES.md [--notes $W/notes.json]` writes the
   digest and `revise-spec.json`; `$D batch submit $W/revise-spec.json --dry-run`, then without it. Each answer
   holds a verdict, findings with sources, the whole replacement narration per changed scene, what was cut and the
   picture consequence.
2. **Audit, one job for the season.** Fill `$B/season-audit.md` (the owner's request, the terms) in `W` and send it
   with the rules, the sheets and every SCRIPT.md (`$D run`): concept order, pointers, contradictions.
3. **Rule.** The director writes `RULINGS.md`: global rulings, then one line per film (accepted as proposed, or the
   exact change). A proposer's optional wording is not applied unless a ruling names it.
4. **Apply.** Agents (model named) take a few films each. Per film: copy SCRIPT.md and FACTS.md to
   `<unit>/work/<rev>/before/` (never over an earlier copy), change only the named scenes, run the lint, write
   `<unit>/work/<rev>/CHANGES.md` (before and after per scene), and report scenes to re-voice / strings only / rebuild.
   Cues the lint no longer finds in a changed scene are listed for step 7, not fixed.
5. **Rule again.** `RULINGS-2.md` takes what the audit adds and overrides the first sheet where they differ; the same
   agents apply it, adding to CHANGES.md.
6. **Check each revised film.** The command of step 1 with `$B/season-recheck.md --label recheck --rev <rev>` and
   `--shared` naming the rules and both rulings sheets. Run it after the last script edit: the digest it writes
   carries every film's narration as it now stands, so each pointer between films is verified once, from both sides.
   The director decides the findings.
7. **Produce.** Per film: storyboard rows of the changed scenes, `voice.sh --scenes … --rev <rev>`, the timeline, the
   changed groups, finish (sections 4 to 6).

Rules that kept this cheap:

- A recorded scene changes only for a wrong or misleading statement, never for style.
- Films point to each other by topic, never by number and never as the previous or next film: the order can then
  change without a new recording.
- Check the director's own rules sheet against its sources before it goes to every job: one wrong row number in it
  comes back in every answer.

## 10. Auditing a season

A read-only check of finished films against their sources and against each other. Run it when a season is complete,
before the next one is written on top of it, and when a source of truth has changed under published films. It needs
readers with file access; section 9, step 2 is the API job for a season already being rewritten. Measured once: twelve
readers in parallel, under ten minutes from start to last report.

1. **Script against transcript, by script, before anyone reads.** `$PY $K/script_vs_transcript.py <course> --out
   $W/transcripts.txt --order $W/order.json` prints SAME or the differences per unit and writes every transcript, in
   course order, into one bundle for the cross-film readers. Settle each difference first.
2. **Is the live film the one in the folder?** A film re-voiced or revised after its upload and never rendered or
   uploaded again leaves the older cut playing, while every working file looks right. For each published unit compare
   the sha256 of its final file with `sha256` in the publish state file (`<manifest>.state.json`), and check that the
   final file is newer than its narration. Whatever they say, read the caption files of the built site
   (`text/<key>.srt`), not the working transcript: they are what viewers get. Live faults and script faults are two
   lists: the first is mended by a new upload, the second by a revision.
3. **Readers in parallel.** Fill `templates/briefs/season-audit-readers.md` once for all of them; its head note gives
   the split: one reader per three to five films, two who read the whole season (one as a viewer, one for the claims
   about the product), and for a later season one for its plan. Full reports go to files.
4. **Rule.** The director opens the files behind every MUST before acting on it, and rules on every finding in one
   sheet: fix (which kind), leave (why), or not a fault.
5. **Fix, one kind per agent.**
   - Picture only: one builder per film. The brief says: if a ruling cannot be done cleanly, do not improvise; report
     with a still.
   - Re-voice: only where a spoken sentence is wrong (sections 2 to 6).
   - Records only (stale headers, fact-sheet rows): one agent for all films. It touches no narration, cue or build
     file, and writes nothing in a unit a builder holds.
   - A fix that puts a new string on screen gets its row in the unit's FACTS.md.
6. **Close.** Each re-rendered film gets its film check (method.md, step 11). A published one is not mended until the new
   file and its captions are uploaded: do step 2 again for it.

## 11. A wrong fact that many films show

When the owner corrects a fact about the product (a service it does not use, what a component is for), the words are
the small part. Learned on a correction that touched two spoken scenes and fourteen films:

- **Find every place first, then quote the scope.** Search all scripts, storyboards, fact sheets, `build.py` files and
  the shared library for the term and its neighbours, in both languages. A card or board that many films reuse carries
  the fact into each of them: every such film is a picture-only fix (section 7 or a rebuild of that one group).
- **Ask the owner only what the files cannot settle** (remove the item or keep it greyed; keep a concept with a new
  role), and write the answer into the revision's `CHANGES.md` in their words. The reviewer judges against that text.
- **The picture can repeat the claim the words no longer make.** Check what the changed scene shows, not only its
  strings: figures drawn like the product, arrows into the corrected service, a sign left over another object.
- **Groups that are not rebuilt keep their old sound events.** When a re-voiced scene changes length and a later group
  is only stream-copied, its effects file still holds the old film seconds: move them by each scene's start shift, or
  rebuild the group. After every assembly `sound-report.json` → `sfx.retime.outside_own_scene` must be empty; run the
  same test on the delivered film too, since an earlier revision may have left effects early or late.
- **A group's narration slice (`hf/<G>/assets/narration.wav`) is needed by every delivery render of that group.** Delete
  it only after the group's last render, and never put one group in two render queues: the second run removes the
  finished render before it starts.
- **Compare with the delivered render, not with memory.** Keep each replaced group render in the revision's `before/`;
  a still span, a flash or a dark band in the new render is a finding only when the delivered one does not have it.
  Snapshots of a group whose page holds an `<audio>` tag can show artefacts the render does not: judge the render.
- **Review the re-made film, then the fix.** One independent reviewer per changed film reads the final file against
  `CHANGES.md`; after a fix the same reviewer takes a second look at that stretch in the new final.
