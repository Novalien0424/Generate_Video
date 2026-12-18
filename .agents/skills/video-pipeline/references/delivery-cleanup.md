# Export and cleanup

Use the film’s verified final and the requested destination. On a Mac with Drive for desktop, the [Drive helper](../../../../skills/opus-video-pipeline/scripts/drive_run.py) makes on-demand source files readable over SSH. Copy inputs into the film project and record their hashes. For delivery through the mount, copy the finished video to the agreed folder, put captions and transcripts in its subfolder, and compare destination size or SHA-256 with the local final. When the user chose the connected Drive service, read back its file ID, parent, size and available checksum. Distinguish a verified mounted copy from confirmed cloud sync.

Keep the final master when a transfer fails. Inspect the destination before retrying an uncertain upload. Give revisions distinct names unless the user authorized replacement of a specific file. Record the source hash, destination, verification method and date in the film’s `delivery.json`. Report the actual link or path and any remaining sync or playback check.

Run [tidy.py](../../../../skills/opus-video-pipeline/scripts/tidy.py) on this film after final QA and any required export. Its default rules include nonfinal files throughout `renders/`. In `tidy.json`, list every retained final in `finals` and protect QA evidence, versions still in use and irreplaceable inputs with `keep` globs. Preserve scripts, timing, audio, source media, prompts, references, queued inputs and model weights.

```bash
.venv-mv/bin/python skills/opus-video-pipeline/scripts/tidy.py "$P" --verbose
```

Inspect the candidate paths and bytes, including directory contents. Check for pending jobs and paths crossing a symlink. Apply only an authorized scope. Deleting project renders or user assets requires approval of the reviewed list. Recheck the list before adding `--apply`. If export or deletion approval is pending, retain the affected files. After applying, confirm retained outputs, record actual bytes removed, and update the film’s progress and reproduction notes.
