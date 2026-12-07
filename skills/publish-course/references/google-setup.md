# One-time Google setup for `yt.py` (the user does the clicks)

`yt.py` talks to the YouTube Data API v3 as the user, through an OAuth client the user owns. Nothing
here costs money. About five minutes, once per Google account. Menu names were read in December 2026;
Google renames them often, so go by what each step produces.

The same steps with direct links, checks and a hand-over from another Mac, for an agent that drives
a browser: [google-setup-agent.md](google-setup-agent.md).

1. **A YouTube channel exists** on the account that will own the videos (youtube.com, profile picture,
   "Create a channel"). Without one, `yt.py whoami` says the account has no channel.
2. **A Google Cloud project**: console.cloud.google.com, project picker, "New project". Any name; no
   billing account is needed.
3. **Enable the API**: "APIs & Services", "Library", search "YouTube Data API v3", "Enable".
4. **Consent screen** ("Google Auth Platform", or "OAuth consent screen" in older menus): app name
   anything, user support e-mail the account's own, audience **External**, publishing status left at
   **Testing**. Under "Audience", "Test users", add the same Google account. No scopes need to be
   listed there; `yt.py` asks for `youtube.force-ssl` at sign-in.
5. **Client**: "Clients" (or "Credentials"), "Create client" / "Create OAuth client ID", application
   type **Desktop app**. Download the JSON and save it as `~/.config/publish-course/client.json`
   (`mkdir -p ~/.config/publish-course && chmod 700 ~/.config/publish-course`, then `chmod 600` the file).
   It never goes into a repository or a chat.
6. **Sign in**: `python3 skills/publish-course/scripts/yt.py auth`. A browser tab opens; pick the
   account, pass the "Google hasn't verified this app" page ("Advanced", "Go to …": the app is the
   user's own), allow. The tool prints the channel it is now signed in to.

## What Testing mode means
- The sign-in lasts 7 days. After that `yt.py` says to run `auth` again; nothing is lost.
- Quota per project per day (resets at midnight Pacific): 100 uploads, and 10,000 units for everything
  else. Captions cost 400 units each, a playlist entry 50, so a 24-film course needs two days for the
  captions. `yt.py plan` prints the arithmetic and `sync` stops by itself and can be run again.
- Google's audit page said in December 2026 that uploads from an unverified project "aren't restricted
  to private viewing mode". Earlier (2020 to 2025) such uploads were locked private. `sync` checks the
  first upload of every run and stops if the video did not stay unlisted. If that happens: upload the
  files by hand in YouTube Studio (Settings, "Upload defaults", visibility Unlisted; then drag up to 15
  files at a time), and run `yt.py adopt` to match them to the episodes by file name.

## Removing access
myaccount.google.com, "Security", "Third-party apps & services": remove the app. Delete
`~/.config/publish-course/token.json`. Deleting the Cloud project removes the client as well.
