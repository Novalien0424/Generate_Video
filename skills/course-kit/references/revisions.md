# Revising a published film

A published film is corrected, not remade: the scene list, scene ids and, where possible, beats stay, so that the
picture code changes only in strings and timing. Commands as in `method.md` (`K=<kit>/scripts`).

## Contents

1. Start · 2. The proposal · 3. Apply · 4. Re-voice · 5. Rebuild the changed groups · 6. Finish ·
7. Picture-only fixes · 8. What to keep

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
group or the sound step fails. Log: `<unit>/work/finish.log`. Then the review pack, the reviewer, and the owner.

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
when the owner has accepted the new one and cleanup was requested.
