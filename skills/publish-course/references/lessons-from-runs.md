# Lessons from real runs

What real uploads, pages and server runs showed, each with its date. Add a lesson here when a run
teaches one; replace a line when a later run settles it.

- `retire` on a real course (2026-12-10): two replaced films were deleted and taken out of the
  playlist (8 entries left, in episode order); the eight current videos stayed unlisted and
  processed; a second run found nothing to remove.
- Subtitles on a real course (2026-12-10, eight films, Mandarin voice, 中文 + English captions): `sync` added the
  second caption track to videos uploaded by the older tool; `verify` passed with the subtitle transcript check;
  playing an episode through a locally served page showed English captions in the English setting and Chinese in
  the main one. An embed address opened on its own answers "Error 153" (YouTube wants the embedding page), so test
  the player through the page.
- Seen in that run: the first `playlistItems.insert` right after `playlists.insert` answered 409 `alreadyExists`
  although the playlist was empty; the next `sync` added the item. Run `sync` again before looking further.
- Preview port (2026-12-24): on a busy machine another local app answered on the chosen port, and the screenshots
  showed that app. `site.py serve` now exits 1 when anything answers on the port at 127.0.0.1 or ::1. Before any
  other local server, check `lsof -nP -iTCP:N -sTCP:LISTEN` (no output: free); after the start, confirm the page's
  title (`curl -s http://127.0.0.1:N/ | grep -o '<title>[^<]*'`) before judging a screenshot.
- Phone widths (2026-12-24): headless Chrome lays a page out at 500 px or wider, so `--window-size=320,844` gives a
  cropped wider layout that looks like a broken page. Screenshot a wrapper with two iframes instead, with the preview
  running without `--password`, and delete the wrapper before `push`, which copies the whole folder:

  ```
  cat > site/phones.html <<'HTML'
  <!doctype html><style>body{margin:0;display:flex;gap:20px;background:#888}iframe{border:0;height:844px}</style>
  <iframe src="index.html" width="320"></iframe>
  <iframe src="index.html" width="390"></iframe>
  HTML
  "$CHROME" --headless=new --hide-scrollbars --window-size=730,844 --virtual-time-budget=4000 \
    --screenshot=phones.png http://127.0.0.1:N/phones.html
  rm site/phones.html
  ```
- Uploads that take several days (the channel's daily limit): each day, after `sync`, build from the full manifest
  with `site.py build M --out site --only-current` (no `--strict`), then push. An episode without an upload, or whose
  recorded checksum is not the manifest's film of now, is shown as coming soon, so the page never plays an older
  version. `deploy.py verify` reports "every episode has a video id" as failing until the last day, which is expected;
  leave out its `--state` until then, because the state file still lists the older uploads the page hides. An
  upload taken over with `adopt` may have no checksum and then stays hidden: the build's log names it.
- Captions for a film that carries its own subtitle tracks: extract them from the delivered file
  (`ffmpeg -i film.mp4 -map 0:s:0 zh.srt -map 0:s:1 en.srt`); they are then the film's by construction.
- A film that opens cold has its title card later: set `poster_at` to that moment and look at all posters on one
  sheet before the build.
- `deploy.py` on the server (2026-12-06): `survey`, `gate --apply` (the block went in, validate and reload passed,
  three other sites still answered 200), `push --yes` (first release of `cloud-course`, 74 files,
  2.1 MB), `releases`, and `verify` on the public address: every gate check passed (401 without the
  password on the page, a poster, a transcript and the release folder's own address; 200 with it;
  http sent to https; 0.8 s for the signed-in page). A second release and going back a release were
  only run against a local folder.
- Real uploads (2026-12-07, a channel created that day): the first video stayed unlisted (public
  watch page: `isUnlisted` true); ten films of 90 to 280 MB took about 15 s each; caption tracks went
  in while the videos were still processing. Still not known: whether Studio uploads report a file
  name to `adopt`.
- This Mac's `rsync` is openrsync (no `--chmod=D…,F…`); `deploy.py` sets modes on the server instead.
- A third site (2026-12-11, `vortex-courses`): the first `gate --apply` answered "did not pass `caddy
  validate`; nothing changed" and the same command a minute later installed the block. A failed check
  changes nothing, so read the message, run it once more, then look at the other sites' answers.
- YouTube chapters: put the `0:00 Title` lines in the episode's own `"description"`; the public watch
  page then lists them (`chapterRenderer` entries in its source) a few minutes after processing.
  Set it before the film uploads: `sync` never changes a video that is already up, so a description
  edited later needs a new upload or a hand edit in Studio.
- Re-ordering a course (2026-12-23): the state file is keyed by episode position (`<track>-<nn>`), so after new
  numbers in the manifest each key's record belongs to another film. Before `sync`: back up the manifest and the
  state file, move each recorded entry whole to its film's new key, and assert that the set of video ids is the same
  as before; then `plan` should list only films that are new or really changed. Without the move every moved film
  uploads again under the wrong key, and `retire` would later delete the wrong videos. Build the page again only when
  every key holds its own film's upload.
- Quota gone, work still owed (2026-12-25): caption tracks and the removal of replaced videos were finished
  in YouTube Studio through the research browser, with no API units, on the user's word for that route.
  Captions: the video's `/translations` page, "Edit" on the video-language row, then "Upload file" (in an
  empty editor it is a list entry; where automatic captions fill the editor it is under the three-dot
  menu), "With timing", publish. The browser tool takes over a native file chooser, so set the file on
  `input#captions-file-loader` directly; the "Upload" button outside the editor closes without loading
  anything. The browser is on another Mac and cannot fetch from this one: pass each file inside the call
  (gzip + base64, unpacked in the page) and compare its sha256 there before use; a Sonnet sub-agent can stage
  the files in `localStorage` so the bytes stay out of the main session. Check a loaded file in the editor
  (first line, a late line, list height per cue) before publishing, and the result on the watch page
  (`captionTracks`: language, `kind` absent for a manual track). A track added this way has no name, so
  `find_caption` will not match it: record a placeholder `captionId` in the state file, or the next `sync`
  adds a second track. Deleting: one video at a time from its own `/edit` page (three-dot menu, delete,
  tick, confirm) after checking id, link, title and the upload date in the dialog; afterwards the old ids
  answer 404 on oEmbed, and a later `yt.py retire` clears the hidden playlist entries and the records.
- The same evening on a second course (2026-12-25): twelve films were uploaded, captioned and recorded, 48 replaced
  videos deleted and both playlists tidied in Studio, with the browser on the Mac that held the files (paths, no bytes
  in the call). That method, its library and the recorder for the state file: `references/studio-route.md`. Its
  recorder writes the placeholder `captionId` the entry above asks for, and its playlist step removes the hidden
  entries without waiting for `retire`.
