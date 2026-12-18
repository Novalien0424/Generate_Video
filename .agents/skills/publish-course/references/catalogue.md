# Course catalogue

## Local build and preview

Run `site.py build MANIFEST --out SITE --strict` for a complete release and `site.py check SITE`.
Omit `--strict` to preview missing-ID placeholders. For an authorized partial release, expect the
all-IDs check to flag placeholders and verify the intended episode set separately. Before the first
release or after a template change, run `site.py serve SITE --port 0 --password test` and inspect the
expected page at desktop and phone widths. Rebuild and compare each affected site on the Mac with its
manifest after a shared template change.

## Authorized HostHatch release

1. Follow the [server reference](../../../../skills/publish-course/references/server.md). Use the
   configured HostHatch account and mode-600 deploy settings. `deploy.py gate SLUG` and the `push` dry
   run contact the server. For a new or changed gate, show the redacted block and obtain the owner's
   approval before `deploy.py gate SLUG --apply`.
2. Run `deploy.py push SLUG SITE`, review the dry run, then add `--yes` for the authorized release. Keep
   writes to that site's releases and approved proxy block.
3. Run `deploy.py verify SLUG --state <manifest-stem>.state.json` and play through the live course page.
   Check login, assets, the direct release path and video IDs. Log the URL, sign-in name, playlist
   links, release date and any incomplete checks. Keep the password out of logs.
