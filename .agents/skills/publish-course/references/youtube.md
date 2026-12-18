# Authorized YouTube publication

- Use the owner's channel. See [Google setup](../../../../skills/publish-course/references/google-setup.md)
  for OAuth and account-owner steps, and run `yt.py whoami` before uploading. Keep credentials and
  tokens private.
- Use the approved episode selection and privacy setting. The normal setting is `unlisted`. Anyone with
  a film link can play it. The course password gates the catalogue and its assets. Use `--allow-public`
  only for an explicitly authorized public release.
- For a first upload, use `yt.py sync MANIFEST --yes --limit 1` with any requested `--only` filter. Use
  `yt.py status MANIFEST` and play the first video. Stop if YouTube locks it private. Otherwise, run
  `yt.py sync MANIFEST --yes` with the same episode selection. Use `--no-playlists` on plan and sync when playlists are outside the requested scope. Check processing, privacy and
  captions with `status`. Resume on the same state after quota resets.
- Replacements get new IDs. Report the previous IDs and keep them available. With explicit permission to
  delete replaced videos, preview the list with `yt.py retire MANIFEST` and add `--yes` after verifying the replacement at its requested destination.
