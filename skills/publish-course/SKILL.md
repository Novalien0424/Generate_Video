---
name: publish-course
description: Use when finished videos (a course, a series, a few films) should go online for other people - uploading them to the user's YouTube channel as unlisted videos, building a catalogue page that plays them, putting that page behind a basic password on the user's own web server (the apps host, a VPS with a Caddy proxy reached over SSH), adding or replacing an episode later, or checking that the page and its password gate still work.
---

# publish-course: unlisted YouTube videos behind a password-gated page

If `LOCAL.md` exists beside this file, or in `~/.claude/skills/publish-course/`, read it: it holds this
machine's hosts, accounts and standing decisions.

Tools: `skills/publish-course/scripts/` in this repository (stdlib Python, system `ssh`, `rsync`,
`ffmpeg`). `yt.py -h`, `yt.py <command> -h`, `site.py -h` and `deploy.py -h` print the formats.
`deploy.py` has no per-command help: `deploy.py <command> -h` runs the command. All three are safe
to run again: nothing is uploaded or copied twice.

| Tool | Does | Touches |
|---|---|---|
| `yt.py` | `auth`, `whoami`, `plan`, `sync`, `status`, `adopt`, `retire`, `recaption`: uploads the films as unlisted videos, adds caption tracks and one playlist per track, records the ids | the user's YouTube channel; `<manifest>.state.json` |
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
   that lasts"). If `LOCAL.md` names the course channel's Google account as agents-only, an agent
   does the console and consent clicks itself in the research browser and reports what it changed.
   A password or a 2-step code is always the user's to type. On any other Google account the user
   does the clicks.
2. **Server login**: `ssh <user>@<host>` from this Mac (the `user` and `host` in `deploy.json`), an
   account with `sudo` and no password prompt; `root` is not needed. Over Tailscale SSH the tailnet
   policy must let this Mac in (for example a tag such as `tag:deployer` and an SSH rule for it):
   "tailnet policy does not permit you to SSH…" means the tag or the rule is missing, and the user
   fixes it in the Tailscale admin console. Do not try other accounts or another way in.
3. **Settings**: `~/.config/publish-course/deploy.json`, mode 600 (format in `deploy.py -h`): host,
   user, the apps folder, the proxy's container and file, and per site the public address, the
   sign-in name and the password. Start from [assets/deploy.example.json](assets/deploy.example.json).
4. **The password**: the user gives one, or generate one (`python3 -c "import secrets;
   print(secrets.token_urlsafe(9))"`) and tell the user once, in the reply only. It lives in
   `deploy.json` and as a hash on the server; never in a repository, a log, a page or a command line
   that is echoed back.

## Rules
- Uploading publishes. Upload only the films the user named for this job, and only as `unlisted`
  (the tools refuse `public` without `--allow-public`, which needs the user's word). A video already
  on the channel changes only through these tools: `sync` adds caption tracks and playlist entries
  and never alters or removes a video, so a replaced film becomes a new video and the old id is
  reported to the user. Ask before deleting: `yt.py retire` runs only after the user says, for this
  job, to remove the old versions; it can delete nothing but the videos the state file lists as
  replaced, and a deleted video cannot be brought back.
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
  manifest. A live page patched in place is undone by the next build. After a template change,
  rebuild every site in `deploy.json` and compare each with its live page before saying the change
  is everywhere.

## The run
1. **Manifest** (`<project>/publish/<slug>.json`, format in `yt.py -h`): tracks (one per language,
   or one per season: "Tracks, caption languages, seasons, phones" below),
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
   `deploy.py` works only on a Mac that holds `deploy.json` (`deploy.py config` says so). When the
   site was built on another Mac, rsync the built folder and `<manifest>.state.json` there with the
   full remote path (`host:<absolute home>/fleet/<slug>-publish/site/`; a relative remote path
   reported success and left nothing), list the folder there, then run `push` and `verify` on that
   Mac over ssh.
   Then `deploy.py verify <slug> --state <manifest>.state.json`: 401 without the password, 200 with
   it, posters, transcripts and the release folder's own address gated too, every recorded id on the page.
8. Record in the project's log: the address, the sign-in name (not the password), the playlist links,
   the date, and what remains for the user (listening, removing old versions).

## Tracks, caption languages, seasons, phones
- Same film, more caption languages: one track with `"subtitles"`, not a second track. A second
  track only when the film itself differs (another voice, other on-screen text).
- A second season in one language is a second track with its own `key`; `track_switch` and
  `caption_label` make the page say seasons. Keep a live course's first key (`zh` stays `zh`): the
  state file is keyed by episode key, so a rename uploads season 1 again.
- A season can be listed before its films exist (an episode without `"video"`), in `"parts"`, with a
  `"summary"` per episode: manifest-and-page.md, "Listing a season before all its films exist".
- After a template edit run `tests/test_site.py`, then look at 320, 390, 844x390 and 1440 px (headless
  Chrome cannot show 320 or 390 by window size: "Phone widths" in lessons-from-runs.md).

The JSON example, the page's behaviour and the level-name and blurb keys:
[manifest-and-page.md](references/manifest-and-page.md). Key formats: `yt.py -h`, `site.py -h`.

## Later
- **A new episode, language or season**: add it to the manifest, then steps 2 to 7. Only the new
  films upload. A season: [manifest-and-page.md](references/manifest-and-page.md), "Seasons".
  A new caption language for films already up goes in as `"subtitles"`: no film uploads again.
- **A film was re-rendered**: `sync` sees the changed file, uploads it as a new video and prints the
  old id; rebuild, push, verify. Tell the user the old video is still on the channel and in the
  playlist, where the episode now shows twice.
- **Removing the old versions** (the user's word, per job): `yt.py retire M` lists them with their
  titles; `--yes` takes each out of the playlist, deletes it and moves its record from `previous`
  to `removed` in the state file. Do it after the page with the new videos is live and verified.
  100 units a video. The page is not touched: no rebuild or push.
- **Captions were corrected after upload**: `yt.py recaption M --only <keys> [--lang xx]` (dry run),
  then `--yes`; 450 units a track; the film and its id do not change, no rebuild or push is needed
  unless the transcript on the page changed too (then rebuild and push).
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
  server removes it; if the page's domain is behind Cloudflare, its terms do not allow serving video
  through its CDN without a paid video product or an Enterprise plan, so that needs a DNS-only
  subdomain (the user's change) or a paid host.
- **An episode is being redone**: leave it out of `sync` with `--only`. If its old film is already
  up, build with `--state` pointing at a copy of the state file without that episode: the page shows
  it as coming soon.
- **The old video stays on the page while its local files have moved on** (the remake is not
  published yet): build with `--keep-from <the last built folder> --keep <keys>`. Those episodes keep
  that build's length, poster and text, and their local files are not read; the build's log names
  them. Without it the page shows the remake's length, poster and transcript beside the old video.

## Quota (per Cloud project per day, resets at midnight Pacific; read 2026-12-06)
100 uploads at 1 unit in their own bucket; 10,000 units for the rest: a caption track 400, a playlist
50, a playlist entry 50, a list call 1, replacing a caption track's text (`captions.update`,
read 2026-12-23) 450. Twenty-four films with captions and two playlists come to
10,900 units, so the captions finish on the second day.

A new channel also has its own daily upload limit, which the API quota does not show: the eleventh
upload of the day was refused with `uploadLimitExceeded` (2026-12-07), and phone verification at
youtube.com/verify did not lift it the same day. `sync` notes the refusal in `quota.json`
(`uploadsExhausted`) and refuses locally until midnight Pacific, so plan a 24-film course over
three days, or build and push the page with what is up (`--only-current`, without `--strict`) and again
after each run ([lessons-from-runs.md](references/lessons-from-runs.md), "Uploads that take several days").

The quota belongs to the Cloud project, so every Mac and every course that publishes through it shares
the same 10,000 units, and `quota.json` counts only the calls of the Mac it is on. `quotaExceeded`
while the plan shows the day mostly unused means another job is spending it (2026-12-24 and 12-25: a
second course, published from another Mac to the same channel, used about 9,000 units in the minutes
after the reset). The console shows what was really spent: APIs & Services, YouTube Data API v3,
"Metrics" (requests per method) and "Quotas & System Limits". Say which job goes first when two are
waiting for the same reset, and let a detached follow-up retry for a week, not for two days.

The day's units are gone and the films cannot wait, or the user asks for Studio: upload, caption and
delete through YouTube Studio in a signed-in browser, [studio-route.md](references/studio-route.md).

## Lessons from real runs
- Offline tests, no network: `python3 skills/publish-course/tests/test_yt.py`, `test_site.py`,
  `test_deploy.py`, `test_studio_record.py`. Run them after any change to a tool or the template.
- Something odd in a run (a 409 on a new playlist, `caddy validate` failing once, a wrong page on
  the preview port, "Error 153" from an embed address):
  [lessons-from-runs.md](references/lessons-from-runs.md).
