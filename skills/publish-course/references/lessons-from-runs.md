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
- `site.py serve` on a port another program holds shows that program's page: read the page title (or let the
  system pick a free port) before judging screenshots.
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
