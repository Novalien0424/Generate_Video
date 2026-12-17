---
name: publish-course
description: Use when finished videos (a course, a series, a few films) should go online for other people - uploading them to the user's YouTube channel as unlisted videos, building a catalogue page that plays them, putting that page behind a basic password on the user's HostHatch server (avon-hosthatch, the apps host), adding or replacing an episode later, or checking that the page and its password gate still work.
---

# publish-course: unlisted YouTube videos behind a password-gated page

Tools: `skills/publish-course/scripts/` in this repository (stdlib Python, system `ssh`, `rsync`,
`ffmpeg`). Run each with `-h`. All three are safe to run again: nothing is uploaded or copied twice.

| Tool | Does | Touches |
|---|---|---|
| `yt.py` | `auth`, `whoami`, `plan`, `sync`, `status`, `adopt`, `retire`: uploads the films as unlisted videos, adds caption tracks and one playlist per track, records the ids | the user's YouTube channel; `<manifest>.state.json` |
| `site.py` | `build`, `check`, `serve`: one static folder (`index.html`, posters, transcripts) from the manifest and the recorded ids | a local output folder |
| `deploy.py` | `config`, `survey`, `gate`, `push`, `releases`, `verify`: installs the password gate in the proxy, copies the folder as a dated release, switches the site to it and proves the gate | the apps folder and one marked block of the proxy configuration on the server |

The films are on YouTube as unlisted links (anyone holding a link can watch); the page is the only
place the links are listed, and the web server asks for one shared password before serving it. The
password keeps the page from being found, it does not protect the films: say so if the user ever
treats it as protection.

## What has to exist first (the user does these once)
1. **Google**: a YouTube channel, a Cloud project with the YouTube Data API v3, a Desktop OAuth
   client saved as `~/.config/publish-course/client.json`, then `yt.py auth`
   ([google-setup.md](references/google-setup.md); when an agent with a browser does the clicks,
   [google-setup-agent.md](references/google-setup-agent.md)). The sign-in lasts 7 days while the
   project is in Testing and has no time limit once it is In production (google-setup.md, "A sign-in
   that lasts").
2. **Server login**: `ssh novalien0424@avon-hosthatch` from this Mac, an account with `sudo` and no
   password prompt. The tailnet policy lets Macs tagged `tag:deployer` in; `root` is not permitted and
   not needed. "tailnet policy does not permit you to SSH…" means the tag or the rule is missing: the
   user fixes it in the Tailscale admin console. Do not try other accounts or another way in.
3. **Settings**: `~/.config/publish-course/deploy.json`, mode 600 (format in `deploy.py -h`): host,
   user, the apps folder, the proxy's container and file, and per site the public address, the
   sign-in name and the password.
4. **The password**: the user gives one, or generate one (`python3 -c "import secrets;
   print(secrets.token_urlsafe(9))"`) and tell the user once, in the reply only. It lives in
   `deploy.json` and as a hash on the server; never in a repository, a log, a page or a command line
   that is echoed back.

## Rules
- Uploading publishes. Upload only the films the user named for this job, only as `unlisted` (the
  tools refuse `public` without `--allow-public`, which needs the user's word), and never delete or
  edit a video that is already on the channel: a replaced film becomes a new video and the old id is
  reported to the user. Only after the user says to remove the old versions, `yt.py retire` deletes
  them; it can delete nothing but the videos the state file lists as replaced, and a deleted video
  cannot be brought back.
- Titles, descriptions, the page and the server folder carry no name, e-mail or other personal detail
  of the user, and nothing the films themselves do not show.
- On the server, write only the site's own release folders and its one marked block in the proxy
  configuration, through `deploy.py`. The proxy serves every site on the server: show the user the
  block first and apply it after their yes. Never print the proxy configuration (it holds other
  sites' secrets), never delete a release or anything else there without the user's word.
- Files on the Google Drive mount fail with "Resource deadlock avoided" in an SSH session. Point the
  manifest at local copies (for this repository's films, `renders/<unit>-final.mp4`), or run the tool
  through `skills/opus-video-pipeline/scripts/drive_run.py`.
- Judge the page by looking at it (`site.py serve`, screenshots at desktop and phone widths) before
  the first push and after a template change.
- Change a page through the template and a rebuild from its manifest, on the Mac that holds the
  manifest. A live page patched in place is undone by the next build (2026-12-10: the player
  address had to be patched into a second site's live copy because its manifest was on another
  Mac; the template was brought level the same day). After a template change, rebuild every
  site in `deploy.json` and compare each with its live page before saying the change is everywhere.

## The run
1. **Manifest** (`<project>/publish/<slug>.json`, format in `yt.py -h`): tracks (one per language,
   or one per season: "Seasons" below),
   each with the course title, YouTube title and description patterns, and its episodes: number,
   title, the film, captions (`.srt`) and transcript (`.txt`). Use the current version of every film
   and say which file that is. The captions and transcript must be the ones made with that film: a
   manifest that points at working files picks up another session's revision (2026-12-07: a film of
   11-21 went up with captions rewritten that morning), so compare their dates before `sync`.
   `poster_at` is the second to take the poster from; a title card makes
   the best poster.
2. `yt.py plan M`: files, title lengths, and what the run costs against today's quota.
3. `yt.py sync M --yes --limit 1`, then `yt.py status M`: the first video must still be `unlisted`
   (the run stops itself if YouTube locked it private; then follow "by hand" in google-setup.md).
   Open its link once and look. Then `yt.py sync M --yes` for the rest. It stops by itself at the
   day's quota ("resume after midnight Pacific") and continues on the next run.
4. `yt.py status M` until every video is processed and unlisted; captions that were refused while a
   video was processing go in on the next `sync`.
5. `site.py build M --out <project>/publish/site --strict`, `site.py check`, look at it with
   `site.py serve --password test`.
6. The gate, once per site: `deploy.py gate <slug>` prints the block for the proxy; show it to the
   user, and after their yes `deploy.py gate <slug> --apply` (backup, validate, reload, restore on
   failure). What the server looks like and why the block is shaped that way: [server.md](references/server.md).
7. `deploy.py push <slug> <project>/publish/site` (a dry run), read the list, then `--yes`: a new
   dated release, and the site's symlink switches to it. `push` refuses while the gate is missing.
   Then `deploy.py verify <slug> --state <manifest>.state.json`: 401 without the password, 200 with
   it, posters, transcripts and the release folder's own address gated too, every recorded id on the page.
8. Record in the project's log: the address, the sign-in name (not the password), the playlist links,
   the date, and what remains for the user (listening, removing old versions).

## One film, several caption languages
When every language watches the same film (one voice, captions in each language), keep one track
and give it `"subtitles"` instead of a second track: one upload per episode, one playlist, and a
caption track per language on the same video. Make a second track only when the film itself differs
(another voice, other on-screen text). Format in `yt.py -h` and `site.py -h`: the track lists each
language (`lang`, `label` for the page, `caption_name` for YouTube, optional course title, tagline
and episode label), each episode gives `"subtitles": {"en": {"title", "captions", "transcript"}}`
and may lack a language.
- `sync` adds these caption tracks after the main ones (400 units each, counted by `plan`), records
  them under the episode's `"subtitles"` in the state, retries a refused one on the next run and
  clears them with `captionId` when a film is replaced. An older state file just gains them.
- The page shows a 字幕 / Subtitles switch (the track's `label` first). A subtitle language takes
  the titles, labels, transcript and page words of that language (the main ones where an entry is
  missing; a missing transcript hides the button) and opens the player with those captions on. With
  several tracks as well, the track switch is labelled 語言 / Language beside it.
- A manifest without `"subtitles"` builds the same page as before, byte for byte (the template's
  `%%SUBS%%` sections are dropped). After a template edit, run `test_site.py`.

## Seasons: tracks that are not languages
A second season in the same language is a second track: its own `key` (`s2`), `course_title`,
`episode_label`, `playlist_title` and episodes, the same `lang` and the same `"subtitles"`. Each
track is its own videos, playlist and episode keys (`s2-01`); nothing in `yt.py`, `site.py check`
or `deploy.py verify` is keyed by language. Two keys make the page say seasons, not languages:
- `"track_switch": {"zh": "季別", "en": "Season"}` (manifest): the track switch's name, default
  語言 / Language (one language is enough; the other falls back to it). With it the words that
  call a track a language turn neutral (這個語言還沒有影片 becomes 這裡還沒有影片).
- `"caption_label": "中文"` (track): the track's own language in the 字幕 / Subtitles switch,
  default the track's `label` (which would read 第一季 / English).

```json
{"slug": "ai-course", "track_switch": {"zh": "季別", "en": "Season"},
 "tracks": [
  {"key": "s1", "label": "第一季", "caption_label": "中文", "lang": "zh-TW",
   "course_title": "…", "episode_label": "第{n}集", "yt_title": "{course}｜{label} {title}",
   "playlist_title": "… 第一季", "caption_name": "中文",
   "subtitles": [{"lang": "en", "label": "English", "caption_name": "English", "course_title": "…"}],
   "episodes": [{"n": 1, "title": "…", "video": "…", "captions": "…", "transcript": "…",
                 "subtitles": {"en": {"title": "…", "captions": "…", "transcript": "…"}}}]},
  {"key": "s2", "label": "第二季", "caption_label": "中文", "lang": "zh-TW", "…": "the same fields"}]}
```
- On the page, `?lang=zh-TW` and the browser's language open the first track of that language; a
  saved choice of another track of that language, `?lang=s2` or an episode link (`#s2-03`) wins.
  Changing season opens it at its first unwatched episode, not the same number (that is for
  languages); captions are chosen per track.
- Adding season 2 to a live course: keep the first track's key as it is (a course that started as
  `zh` keeps `zh`). The state file is keyed by episode key, so renaming `zh` to `s1` would upload
  every film of season 1 again. Only the new films upload; `sync` makes the new playlist.
- `site.py build` notes tracks that share a language while the switch is still called 語言.
  A manifest without either key builds the page it built before they existed, byte for byte
  (`tests/golden/`, checked by `test_site.py`; the template's `%%IF:NAMED%%` sections go).
- `yt.py adopt` leaves a film whose file name another episode's film shares (`ep01.mp4` in each
  season's folder): those cannot be told apart by name.
- **A level name and a short line per track** (2026-12-17): a track's `"label"` may be a level
  (`"基礎課程"`, `"進階課程"`) and its optional `"blurb"` a short line shown under it in the switch
  (`"第一季・業務與 PM"`: about ten full-width characters, or it wraps on a 360 px phone). The
  line is always visible; the track's `tagline` is the button's tooltip. A tooltip alone was
  considered and dropped: a phone has no hover, so the line would never show there. For the
  English page words, give `"track_label"` and `"blurb"` in the track's `"subtitles"` entry. The
  track `label` is not used in YouTube titles (`{label}` there is the episode label), so renaming
  it edits no video. A manifest without these keys builds the page it built before.

## Phones
The page is one template for every width: under 560 px one column with the switches on top and
full-width buttons, 560 to 999 px a two-column episode list, from 1000 px the list beside the
player. Hover effects sit in `@media (hover:hover)` (a tap would leave them stuck on), and a phone
held sideways gets a player no taller than the screen. After a template edit look at 320, 390,
844x390 and 1440 px (`site.py serve`, a browser tool that can resize), and compare 1440 px with the
page before: a phone fix must not move anything there.

## Later
- **A new episode, language or season**: add it to the manifest, then steps 2 to 7. Only the new
  films upload. A season: "Seasons" above.
  A new caption language for films already up goes in as `"subtitles"`: no film uploads again.
- **A film was re-rendered**: `sync` sees the changed file, uploads it as a new video and prints the
  old id; rebuild, push, verify. Tell the user the old video is still on the channel and in the
  playlist, where the episode now shows twice.
- **Removing the old versions** (the user's word, per job): `yt.py retire M` lists them with their
  titles; `--yes` takes each out of the playlist, deletes it and moves its record from `previous`
  to `removed` in the state file. Do it after the page with the new videos is live and verified.
  100 units a video. The page is not touched: no rebuild or push.
- **The sign-in expired**: `yt.py auth` again. If that happens every 7 days the project is still in
  Testing: google-setup.md, "A sign-in that lasts".
- **A new password**: change it in `deploy.json`, `deploy.py gate <slug> --apply`, then `verify`.
- **Going back a release**: server.md.
- **Viewers get "Sign in to confirm you're not a bot" in the player**: YouTube decides that per
  viewer (an office network where many people share one address, a VPN, a browser or extension that
  blocks cross-site cookies), not per video. Check `yt.py status` and play the films signed out from
  here before touching anything (2026-12-10: all 24 played; the reports came from viewers' networks).
  The page loads the player from www.youtube.com, so a viewer signed in to Google in Chrome or Edge
  passes, and after play it tells everyone else to use "Open on YouTube". youtube-nocookie.com
  hides the viewer's sign-in and made the prompt more common. Only playing the films from our own
  server removes it; apps.novalien.com is behind Cloudflare, whose terms do not allow serving video
  through its CDN without a paid video product or an Enterprise plan, so that needs a DNS-only
  subdomain (the user's change) or a paid host.
- **An episode is being redone**: leave it out of `sync` with `--only`. If its old film is already
  up, build with `--state` pointing at a copy of the state file without that episode: the page shows
  it as coming soon.

## Quota (per Cloud project per day, resets at midnight Pacific; read 2026-12-06)
100 uploads at 1 unit in their own bucket; 10,000 units for the rest: a caption track 400, a playlist
50, a playlist entry 50, a list call 1. Twenty-four films with captions and two playlists come to
10,900 units, so the captions finish on the second day.

A new channel also has its own daily upload limit, which the API quota does not show: the eleventh
upload of the day was refused with `uploadLimitExceeded` (2026-12-07), and phone verification at
youtube.com/verify did not lift it the same day. `sync` notes the refusal in `quota.json`
(`uploadsExhausted`) and refuses locally until midnight Pacific, so plan a 24-film course over
three days, or build and push the page with what is up (without `--strict`) and again after each run.

## Last verified (2026-12-06)
- Seasons (2026-12-15, offline only): `tests/test_site.py` (23 tests: the golden pages, the page
  script of a two-season course run in node against a stand-in DOM by `tests/page_harness.js`),
  `tests/test_yt.py` (two seasons of one language against the mock API: four videos, two
  playlists, both caption languages on each video; adopt with shared file names) and
  `tests/test_deploy.py` (`verify` against a locally served gated page) pass. Not yet run on a real
  course or channel.
- `python3 skills/publish-course/tests/test_yt.py` (26 tests against a local mock of the API: resume
  after a broken upload, the unlisted check, quota stops, a replaced film, adopting hand uploads, no
  token in any output, extra caption languages, `retire`) and `tests/test_site.py` (16 tests) pass
  (2026-12-10, after `retire` was added).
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
- `deploy.py` on the server: `survey`, `gate --apply` (the block went in, validate and reload passed,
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
- Copying a built site to the Mac that holds `deploy.json`: give rsync the full remote path
  (`host:/Users/<name>/fleet/<slug>-publish/site/`) and list the folder afterwards; a relative remote
  path reported success and left nothing there.
- YouTube chapters: put the `0:00 Title` lines in the episode's own `"description"`; the public watch
  page then lists them (`chapterRenderer` entries in its source) a few minutes after processing.
