# Export and cleanup

Run at the end of each video delivery and when explicitly asked to tidy an existing film.
Use the existing shared `skills/opus-video-pipeline/scripts/tidy.py`; do not modify Claude's
entrypoints, hooks or billing wrappers to add Codex behavior. Scope one video at a time.

## Confirm delivery first

- Reuse the approved final and its QA; do not claim a local file is already on Drive.
- Export only to the requested destination, preserving folder permissions. For Drive, use the
  connected Google Drive skill; read back the uploaded file's ID, name, parent, size and URL.
  Verify provider checksum when available. Do not create duplicates after an uncertain upload:
  first list the destination. A tool success without readback is not confirmed export.
- Record local SHA-256/bytes, remote metadata, verification method and date in project
  `delivery.json`. Keep credentials, signed upload URLs and tokens out of records and logs.
- If the connector rejects a large upload, keep the master. A smaller same-resolution delivery
  encode is acceptable after duration, audio, full-decode and representative text/frame checks.
  Label the derivative; do not silently lower resolution or claim identical picture bytes.
  Record the actual limit for this delivery, not a universal Drive size limit.

## Plan before deletion

Create or reconcile project `tidy.json`, with `finals`, `keep` and `delete` globs and reasons.
Read the script's `--help`; its defaults delete non-final files throughout `renders/`.
Explicitly keep QA packs/stills needed to support review, selected look references, all delivery
variants, authoritative audio and current assets useful for the next revision. Sources, scripts,
prompts, licenses, timing, records, user assets, queued inputs and weights are not disposable.
Unused caches, failed temporary exports, obsolete derivatives and superseded renders are candidates;
being inside `work/` or being reproducible does not by itself make something unused.

```sh
PY=.venv-mv/bin/python
TIDY=skills/opus-video-pipeline/scripts/tidy.py
$PY "$TIDY" "$P" --verbose
```

Inspect every candidate and save the exact relative paths, bytes and reasons in the project
cleanup record. Reject candidates outside this project, traversing symlinks, or still needed
by a queued/running job. Do not broadly print process command lines: they may contain secrets.
Ask once before deleting project renders or user assets, covering the actual reviewed list;
do not ask again when that exact list already has explicit approval. A generic cleanup request
does not authorize model deletion or cleanup of unrelated films and harness fixtures.

## Apply and close

After final QA, any requested export readback, and approval of the deletion scope:

```sh
$PY "$TIDY" "$P" --apply --verbose
```

Recheck the plan immediately before applying; if candidates changed, review the difference first.
Afterward verify final/source hashes, required audio/timing and QA evidence, actual removed paths
and reclaimed bytes. Dry-run again to confirm no approved candidates remain. Preserve a cleanup
receipt and logs; update reproduction instructions for any cache that must be rebuilt, plus
`REVIEW.md` and root `work/PROGRESS.md` so they do not promise deleted files. Report the actual
Drive link (when requested), what was preserved, freed space and any deferred cleanup.
If export or approval is unresolved, keep the affected files and state that cleanup is pending.
