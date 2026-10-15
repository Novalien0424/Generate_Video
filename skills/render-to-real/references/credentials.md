# fal credential and spend authorization

## What the harness needs

One fal API key with **API scope** (fal dashboard -> Keys -> Create Key -> scope API; it is shown once). Nothing
else: no fal password, no ADMIN key, no card details. An ADMIN key would only add billing-event and credit-balance
reads; the dashboard shows the same. Google Drive backup goes through the local Drive for Desktop folder. The
face-QA models download from public Google and Hugging Face URLs without a token.

## Where it lives

Lookup order: an exported `FAL_KEY`/`FAL_API_KEY`, then the project's `.env` (`restyle.json` ->
`credential.env_file`, relative to restyle.json; this repo keeps one at the workspace root), then the macOS Keychain.

**Project `.env` (editable file).** The `.env` holds one line, `FAL_KEY=<key>`. The harness parses it as text
(never sources it), reads only `FAL_KEY`/`FAL_API_KEY`, and refuses the file unless it is owner-only
(`chmod 600`). It must be git-ignored (`.env` and `.env.*` are in the repo's `.gitignore`). The user edits it in
their own editor; the agent never reads it, prints it or opens it in a tool that would echo its contents.

**Keychain (alternative).** Store the key once in the login Keychain, in the user's own terminal (not through the
agent, so the key never appears in a transcript):

```bash
security add-generic-password -a "$USER" -s fal-api-key -w
# paste the key at the hidden prompt, press Return, paste again to confirm
```

`fal_jobs.py` reads it with `security find-generic-password -s fal-api-key -w` at the moment of a request. The
service name can be changed per project in `restyle.json` → `credential.keychain_service`. An exported `FAL_KEY` or
`FAL_API_KEY` takes precedence when present (CI, other machines).

To check that it works without spending anything: `python fal_jobs.py key-check --endpoint <endpoint>` (reads the
price API; submits nothing). To remove it: `security delete-generic-password -s fal-api-key`.

## How the key is protected

- Sent only to fal's API hosts (`queue.fal.run`, `rest.alpha.fal.ai`, `rest.fal.ai`, `api.fal.ai`) over HTTPS,
  with redirects disabled. Signed upload URLs and the media CDN get no key.
- Never printed, logged, written to a job file, placed on a command line, or pasted into chat. Every response
  is redacted before it is saved; the offline tests assert that no job file contains the key.
- If the user pastes a key into the conversation anyway, treat it as exposed: ask them to rotate it in the fal
  dashboard and store the new one with the command above.

## Spend authorization (possession of a key is not permission to spend)

- Every paid request is a job folder with an immutable `quote.json`: the exact input, the price lines and the
  live unit-price check. `quote.py finalize` writes `BATCH.md`, the table the user approves.
- Approval is the user's own words naming a cap, saved to `approval.txt` and recorded with
  `fal_jobs.py approve --cap <USD>`. The batch estimate must be at or under the cap. A standing "go ahead"
  covers the quoted batch only: more takes, another model, a higher resolution or re-rolls after visual review
  are new quotes.
- One user cap covering several batches (e.g. plates, then the video) is a named budget:
  `fal_jobs.py approve --budget climax --cap 5`. Every later batch under that name must fit what is left; the
  cap of an existing budget can't be raised without a new name and the user's words.
- A timed-out or dropped submit is an unknown outcome, not a failure. Recover it; never POST it again. Close it
  with `abandon` only when the request history search and the dashboard both show nothing (this releases its
  budget reservation).
- fal documents no per-key spend limit for self-serve accounts; billing is prepaid and the account locks below its
  threshold. The hard backstop is to load only the planned budget, and to use a dedicated key for this project
  that is deleted afterwards.
