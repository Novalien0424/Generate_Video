# The Studio route: publishing when the API quota is used up

YouTube Studio does the same steps as `yt.py` and uses no API units. Take this route when `sync`
stops at the day's quota and the films cannot wait for midnight Pacific, or when the user asks for
it. The rules of SKILL.md hold unchanged: only the films named for the job, only unlisted, and
nothing is deleted without the user's word for that job. The channel's own daily upload limit
(`uploadLimitExceeded`) is not the API quota; expect Studio to be held to it as well (not tested).

First run 2026-12-25, Studio in Traditional Chinese: 12 films with two caption tracks each, 48
replaced videos deleted, two playlists tidied. The library was tidied up after that run, so watch
its first job of each kind before starting a batch.

Contents: What it needs · Run it · The browser tool · Upload · Captions · Delete · Playlist
leftovers · Afterwards

## What it needs
- A browser tool that runs Playwright code (`async (page) => {...}`) in a profile already signed in
  to the channel. On a sign-in page, stop: a password or a 2-step code is always the user's to type.
- The films and `.srt` files on the browser's own machine. Paths are read there. A browser on
  another machine cannot read them: for caption files, pass the bytes inside the call
  ([lessons-from-runs.md](lessons-from-runs.md), "Quota gone, work still owed"); for films, copy
  them over first.
- `scripts/studio_lib.js`. The words it looks for on the screen are in its `T` table (zh-TW); for
  another Studio language change that table only.
- `scripts/studio_tracks.py` (what a viewer gets) and `scripts/studio_record.py` (the state file).

## Run it
1. Make a temporary folder on the browser's machine with a copy of `studio_lib.js` and a `jobs.json`
   made from the manifest, so titles and descriptions are the ones `sync` would send:

   ```
   python3 - M.json <keys, e.g. s1-06,s1-07> > <folder>/jobs.json <<'EOF'
   import json, sys; from pathlib import Path
   sys.path.insert(0, "skills/publish-course/scripts"); import yt
   c = yt.Course(Path(sys.argv[1]), False); s = yt.State(c.state_path); eps = c.select(sys.argv[2])
   if c.errors: sys.exit("\n".join(c.errors))
   print(json.dumps({"channel": s.data["channel"]["id"], "playlists": s.data["playlists"],
     "keep": [r["videoId"] for r in s.data["episodes"].values() if r.get("videoId")],
     "replaced": [p["videoId"] for r in s.data["episodes"].values() for p in r.get("previous", [])],
     "up": {e.key: {"video": str(e.video), "title": e.yt_title, "desc": e.description,
                    "playlist": e.track["playlist_title"]} for e in eps},
     "srt": {e.key: {"original": str(e.captions), **{x.lang: str(x.captions) for x in e.subs}}
             for e in eps}}, ensure_ascii=False))
   EOF
   ```
2. Serve the folder on a free port (`lsof -nP -iTCP:PORT -sTCP:LISTEN` prints nothing):
   `python3 -m http.server PORT --bind 127.0.0.1 --directory <folder>`. The browser tool echoes the
   code of every call, so a library or a job list pasted into a call comes back each time.
3. Load both into your own tab, and again after the tab was closed:

   ```
   async (page) => {
     const ctx = page.context(), at = 'http://127.0.0.1:PORT/';
     const p = ctx.pages().find(x => x.url().includes('studio.youtube.com')) || await ctx.newPage();
     if (p.__aiBusy) return 'busy';
     p.__ai = eval(await (await ctx.request.get(at + 'studio_lib.js')).text());
     p.__jobs = JSON.parse(await (await ctx.request.get(at + 'jobs.json')).text());
     p.__aiChannel = p.__jobs.channel;
     return await p.__ai.list(p);
   }
   ```
4. Start the work without awaiting it, and poll from short calls:

   ```
   p.__ai.run(p, p.__ai.up, [p.__jobs.up['s1-06'], p.__jobs.up['s1-07']]);    // start
   for (let i = 0; i < 75 && p.__aiBusy; i++) await p.waitForTimeout(1000);   // poll
   return {busy: p.__aiBusy, res: p.__aiRes, last: (p.__aiLog || []).slice(-3)};
   ```
   `run` stops at the first result without `ok: true`. Look at the page before going on.
5. Stop the server and close your tab when the work is done.

## The browser tool
- Find your tab by its URL in every call and never act on `page` itself: in a shared browser the
  current tab may be another session's.
- Keep values on the tab's object (`p.__ai`). They survive between calls and go when the tab closes;
  `globalThis` does not survive.
- Keep a call under 90 seconds. At about two minutes the tool moves it to the background and it then
  times out, with the page left halfway. Two uploads fit in one call; a caption pair takes about
  45 s, a delete about 10 s.
- A file chooser that was opened and not used blocks every later call ("does not handle the modal
  state"). Dismiss it with the tool's own file-upload call without files, once per chooser listed.

## Upload (`up`)
- It opens `/videos/upload?d=ud` and sets the dialog's hidden file input, because the Create button
  gave no file chooser.
- The playlist must exist already. The choice does not always take, so `up` reads the field's text
  back and tries again.
- The "checks not finished" dialog can come up to 15 s after the last button and needs its "publish
  anyway" button. The final text is "published" or "processing"; both mean it is done.
- On `stop` the film is a private draft. Before any new `up`, find it with `list`: uploading again
  makes a second copy. Continue the draft with `up(p, {...job, resumeId: '<id>'})` (it opens
  `&udvid=<id>`), or with `up(p, job, true)` while its dialog is still open. If `stop` says the file
  is still going up, use the second form: leaving the page cuts the upload off.

## Captions (`cap`)
- Items are `{id, original, originalLabel, translation, translationLabel}`; the labels are the
  languages' names exactly as Studio lists them. For a third language, or after a half-finished
  pair, call it again without `original`.
- A new upload first asks for the video's language. Choose the language first, then untick "set as
  channel default": the choice ticks it again, and left ticked it changes the whole channel. The
  untick needs a mouse click at the checkbox's centre; a forced click on the element did nothing.
- The original-language file is only saved as a draft. It is published from the caption editor. A
  translation shows its own publish button.
- Each track is confirmed by its message on the page, then on the watch page:
  `studio_tracks.py s1-06=<id>`, which should say `OK`, `unlisted` and every language.
- A caption added through the API does not show in Studio's original-language area. It is not
  missing; check the watch page before adding it a second time.

## Delete (`del`)
- Only ids the state file lists under `previous` (`replaced` in `jobs.json`), only after the page
  with the new ids is live and verified, and only on the user's word for this job. A deleted video
  cannot be brought back.
- Show the user the ids with their titles from `list`, and use that approved list as the items:
  `p.__ai.run(p, (q, x) => q.__ai.del(q, x.id, x.title, q.__jobs.keep), items)`. Rebuild `jobs.json`
  after recording new uploads, or `keep` lacks them.
- `del` refuses an id in `keep`, compares the page's link with the id and the dialog's title with the
  expected one, and cancels on a difference. Do not work around a refusal; find out why.
- Check afterwards: `https://www.youtube.com/oembed?format=json&url=<watch address>` answers 404 for
  a deleted id and 200 for an unlisted one. Check the ids to keep as well.

## Playlist leftovers (`plTidy`)
- A deleted video stays in its playlist as a hidden entry. `plTidy(p, playlistId)` removes these on
  `/playlist/<id>/videos` and clicks only rows whose whole text is the deleted-video label and
  "remove".
- Each removal pulls the next hidden entry into view, so the visible count hardly moves while it
  works. Judge by `left`, counted after a reload, and call it again until `ok` is true.

## Afterwards
1. Record: `studio_record.py M.json ids.json` straight after the uploads (it takes size and checksum
   from the manifest's file as it is now), again with `--captions` when every track is confirmed,
   and `--removed ID...` after a delete.
2. Rebuild and push the page, then `deploy.py verify` (SKILL.md, steps 5 and 7).
3. On the next API day run `yt.py sync M.json --yes` once. The films count as up while the files are
   unchanged. A record without `playlistItemId` takes the entry's id from the playlist's listing; if
   the video is not in the playlist, `sync` adds it. Entries already there keep their place, so look
   at the order. The playlist's id must be in the state file (`playlists`), or `sync` makes a new one.
4. `sync` leaves a caption alone as soon as its record has a `captionId`, and `studio` is enough; it
   does not compare the checksum. `recaption` does: a file with the same checksum is "unchanged".
   After a correction it would try to replace a track called `studio`, which YouTube does not know.
   Replace that track in Studio instead, then run `studio_record.py M.json ids.json --captions`.
