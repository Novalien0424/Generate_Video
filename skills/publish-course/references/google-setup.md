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
- The sign-in lasts 7 days. After that `yt.py` says to run `auth` again; nothing is lost. To end
  that, see "A sign-in that lasts" below.
- Quota per project per day (resets at midnight Pacific): 100 uploads, and 10,000 units for everything
  else. Captions cost 400 units each, a playlist entry 50, so a 24-film course needs two days for the
  captions. `yt.py plan` prints the arithmetic and `sync` stops by itself and can be run again.
- Google's audit page said in December 2026 that uploads from an unverified project "aren't restricted
  to private viewing mode". Earlier (2020 to 2025) such uploads were locked private. `sync` checks the
  first upload of every run and stops if the video did not stay unlisted. If that happens: upload the
  files by hand in YouTube Studio (Settings, "Upload defaults", visibility Unlisted; then drag up to 15
  files at a time), and run `yt.py adopt` to match them to the episodes by file name.

## A sign-in that lasts (publishing status "In production")
A project in Testing gives sign-ins that end after 7 days. In production they have no time limit
(they still end after six months without use, or when access is removed). No Google review is needed
for the owner's own use: the app stays unverified, the "Google hasn't verified this app" page still
shows at sign-in, and the cap of 100 users over the project's life does not matter for one user.
Done on 2026-12-11 for the course channel's project; the page offers "Back to testing" afterwards.

1. **A public home page and privacy policy.** "Publish app" on the Audience page stays greyed out,
   with only "finish setup on the Branding page" as the reason, until Branding has an app home page,
   a privacy-policy link and the authorised domain of those links. The form marks none of the three
   as required. Two static pages are enough: what the tool is and who uses it (its owner only), and
   what it reads, stores and shares (the token stays on the owner's computer; nothing is collected).
   No name or e-mail of the user on them. They were put on the apps host as a plain public folder
   (hosthatch-deploy skill, no gate).
2. **Branding** (`console.cloud.google.com/auth/branding`): fill the home page and the privacy-policy
   link, "Add domain" with the registrable domain (`example.com`, not the host name), Save.
3. **Audience** (`console.cloud.google.com/auth/audience`): "Publish app", read the dialog, Confirm.
   The status reads "In production".
4. **Sign in again**: `yt.py auth`. A token issued in Testing keeps its 7-day end, so the old sign-in
   is not enough. Copy the new `token.json` to any other Mac that uploads, and run `yt.py whoami` on each.
5. **Check**: ask Google's token endpoint to refresh the token and look at the answer's field names.
   A Testing token's answer carries `refresh_token_expires_in` (seconds left); a production token's
   does not. Print the field names only, never the values of the tokens.

These changes are the account owner's to allow. An agent presses "Publish app" only when the user
has said so for that account.

## Removing access
myaccount.google.com, "Security", "Third-party apps & services": remove the app. Delete
`~/.config/publish-course/token.json`. Deleting the Cloud project removes the client as well.
