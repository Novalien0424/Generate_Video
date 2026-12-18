---
name: publish-course
description: Plan or publish finished courses to YouTube, manage captions and replacements, or preview and release their gated HostHatch catalogue.
---

# Publish finished videos

Use the requested destination and stage. A YouTube plan is offline. Uploading a film
and releasing a catalogue each require authorization. Keep credentials, personal details
and local paths out of public copy.

For a release, check the brief, applicable film instructions and [delivery files](../video-pipeline/references/review.md).
Follow the [project contract](../../../skills/opus-video-pipeline/references/project-contract.md).
Use `publish/<slug>.json`. Match each MP4 to its SRT and transcript. Each distinct film
gets its own track. Put additional languages in `subtitles`. Set `poster_at` to the title
card. Use local copies or [drive_run.py](../../../skills/opus-video-pipeline/scripts/drive_run.py)
for mounted Drive sources. See the [shared workflow](../../../skills/publish-course/SKILL.md)
for manifest details.

From the repo root run `.venv-mv/bin/python skills/publish-course/scripts/<script>.py`.

- **YouTube plan.** Run `yt.py plan MANIFEST`. Check the episodes, privacy, readability
  and estimated quota. Exclude playlists with `--no-playlists` when outside scope.
  The plan may cache hashes locally. Stop here for an estimate.
- **[YouTube upload or replacement](references/youtube.md).** Keep the matching
  `<manifest-stem>.state.json` across runs. Deletion requires separate approval.
- **[Catalogue](references/catalogue.md).** Build and preview locally. An authorized
  HostHatch release includes server checks. A changed gate requires owner approval.
