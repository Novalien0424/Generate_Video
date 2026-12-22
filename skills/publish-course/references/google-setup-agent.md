# Google setup for `yt.py`: procedure for an agent with a browser (Claude desktop)

The same setup as [google-setup.md](google-setup.md), written as steps an agent can follow on any Mac
that has this repository (`git pull` first; run the commands from the repository root; the system
`python3` is enough).

Goal: `yt.py whoami` prints the YouTube channel of **the course channel's Google account**, and the
two files `client.json` and `token.json` are in `~/.config/publish-course/` on the Mac that holds the
films (the upload Mac). Nothing is uploaded in this procedure; the uploads run afterwards in Claude
Code on the upload Mac. `LOCAL.md` beside the skill, if present, names this machine's account and
upload Mac.

Written 2026-12-07. Google renames console menus often: go by the result each step asks for.

Contents: Rules for the agent · Steps (1. The channel, 2. The Cloud project, 3. Enable the API, 4.
The consent screen, 5. The client, 6. Put the file in place, 7. Sign in, 8. Check, 9. Bring the two files to the upload Mac) · If something goes wrong.

## Rules for the agent
- Work only in the course channel's Google account. If the browser is in another account,
  switch (account picker, top right) before each step.
- Never type or ask for a password or a 2-step code: the user enters those. On an account that
  `LOCAL.md` names as agents-only, accept Google Cloud's Terms of Service and press "Allow" yourself,
  and report it; on any other account stop and ask at those two.
- Never open, print, paste or screenshot the contents of the downloaded client file. Move it, do not
  read it.
- Do not add a billing account, do not press "Publish app" (unless the user has asked
  for a sign-in that lasts: google-setup.md, "A sign-in that lasts"), do not create an API key or a service
  account, do not change or delete any existing project, channel or video.
- If a page differs from this text and the way forward is unclear, stop and say what the page shows.

## Steps

### 1. The channel
1. Open `https://studio.youtube.com/`.
2. If it asks to create a channel, create one. The channel name is shown to everyone who watches a
   video: ask the user for the name; no personal names.
3. Done when YouTube Studio shows the channel dashboard.

### 2. The Cloud project
1. Open `https://console.cloud.google.com/projectcreate`. On a first visit Google shows its Terms of
   Service: accept them as the rules above say.
2. Project name: `course-uploader`. Organisation: "No organization". Create.
3. Select that project in the project picker (top bar). Every later step must show `course-uploader`
   there.

### 3. Enable the API
1. Open `https://console.cloud.google.com/apis/library/youtube.googleapis.com`.
2. Check the project picker, press **Enable**.
3. Done when the page shows "API Enabled" / a **Manage** button.

### 4. The consent screen
1. Open `https://console.cloud.google.com/auth/overview` ("Google Auth Platform"), press
   **Get started**.
2. App name: `course-uploader` (do not put "Google" or "YouTube" in the name). User support e-mail:
   the account's own.
3. Audience: **External**.
4. Contact e-mail: the account's own. Tick the data-policy box, **Create**.
5. Open `https://console.cloud.google.com/auth/audience`. Publishing status must read **Testing**
   (leave it). Under "Test users", **Add users**: the account's own address, Save.
6. Done when the test-users list shows that address.

### 5. The client
1. Open `https://console.cloud.google.com/auth/clients`, **Create client**.
2. Application type: **Desktop app**. Name: `course-uploader-desktop`. Create.
3. In the "OAuth client created" dialog press **Download JSON** now: Google does not show the
   secret again later. (If the dialog was closed without downloading, delete this client and create
   a new one.)
4. Done when `~/Downloads/client_secret_….json` exists. A download made through the research browser
   (the Macmini Research Browser connector: a separate repository, whose download folder on this
   machine is named in `LOCAL.md`) is saved instead in that folder as `client-secret-….json`
   (hyphens, mode 644): take it from there in step 6. Check with `ls` that the file exists before saying the step is done.

### 6. Put the file in place (Terminal on the Mac you are working on)
```sh
mkdir -p ~/.config/publish-course && chmod 700 ~/.config/publish-course
ls ~/Downloads/client_secret_*.json        # must list exactly one file
mv ~/Downloads/client_secret_*.json ~/.config/publish-course/client.json
chmod 600 ~/.config/publish-course/client.json
python3 -c "import json,os;print(list(json.load(open(os.path.expanduser('~/.config/publish-course/client.json')))))"
```
The last line must print `['installed']`. `['web']` means the client type was wrong: redo step 5 as
"Desktop app". If `ls` lists more than one file, move only the one just downloaded.

### 7. Sign in
```sh
python3 skills/publish-course/scripts/yt.py auth
```
1. A browser tab opens. Choose the course channel's account.
2. "Google hasn't verified this app": **Continue** (on some layouts "Advanced", then "Go to
   course-uploader"). The app is the user's own.
3. The permission "Manage your YouTube account" must be ticked/allowed. Press **Allow** as the rules
   above say.
4. The tab says the sign-in is complete and the Terminal prints the channel.

The command waits five minutes for the browser and prints nothing meanwhile: start it in the
background or with a command timeout of at least 330 seconds (an agent's shell tool otherwise stops
it first), or have the user run the line in Terminal.

If the default browser is not the one signed in to this account, run the command with
`--no-browser` and open the printed link in the right browser on this same Mac. On a Mac where the
user's own Chrome is closed and only automation browsers run, the plain command opens the link in one
of those and nothing appears on screen (2026-12-07): use `--no-browser`, open the link in the browser
that holds the account's session, and press Allow there (on another account, bring that window to the
front for the user).

### 8. Check
```sh
python3 skills/publish-course/scripts/yt.py whoami
```
Done when it prints `Channel: <the name from step 1>`. The `longUploadsStatus` line needs nothing:
every film is under 15 minutes.

### 9. Bring the two files to the upload Mac
Skip this step when you are already working on the upload Mac.
```sh
scp -p ~/.config/publish-course/client.json ~/.config/publish-course/token.json \
    <user>@<upload-mac>:.config/publish-course/
ssh <user>@<upload-mac> 'chmod 600 ~/.config/publish-course/client.json ~/.config/publish-course/token.json'
```
If `scp` is refused, stop and ask the user how to move the files (AirDrop to the upload Mac, then the
same folder and `chmod 600`). Never send them through chat, e-mail or a shared drive.

Tell the user: "Google setup finished, channel <name>; the two files are on the upload Mac". The user
then tells Claude Code on the upload Mac to start the uploads; it runs `whoami` there first.

## If something goes wrong
| What you see | Cause | Do |
|---|---|---|
| "Access blocked: course-uploader has not completed the Google verification process" (error 403 `access_denied`) | the account is not a test user | step 4.5 |
| "Error 400: redirect_uri_mismatch" | the client is not a Desktop app | step 5 again |
| "No answer from the browser in time" in the Terminal | the consent page was left waiting | step 7 again |
| `whoami` says the account has no channel | step 1 was done in another account | step 1 in the right account, then step 7 again |
| `yt.py` says the API is not enabled / `accessNotConfigured` | step 3 was done in another project | step 3 with `course-uploader` selected |
| `yt.py` says to sign in again, days later | Testing-mode sign-ins last 7 days | step 7 again; to end it, google-setup.md "A sign-in that lasts" |
