# The apps host on the HostHatch server (surveyed 2026-12-06)

Re-run `deploy.py survey` when something here looks out of date; it only reads.

## What is there
- `avon-hosthatch` (tailnet), Ubuntu 24.04, x86_64, 8 cores, 32 GB, a 112 GB disk at 79 %. Everything
  runs in Docker (about 43 containers, a dozen sites); no web server is installed on the host itself.
- **Login**: `ssh novalien0424@avon-hosthatch` from a Mac that carries `tag:deployer`; that account has
  `sudo` without a password. `root` is not permitted by the tailnet policy and the tools do not need
  it. "tailnet policy does not permit you to SSH…" means the Mac lacks the tag or the rule changed:
  the user fixes that in the Tailscale admin console; do not try other accounts.
- **Public proxy**: Caddy 2.11 in the container `n8n-docker-caddy-caddy-1` holds ports 80 and 443 on
  the public address. Its configuration is one file for every site on the server,
  `/root/n8n-docker-caddy/caddy_config/Caddyfile` (seen in the container as `/etc/caddy/Caddyfile`;
  tracked by a git checkout there, with dated `Caddyfile.bak-*` copies beside it). It contains
  addresses that are themselves secrets: never print the file or paste parts of it; `deploy.py` only
  ever prints the block it adds, with the hash masked.
- **The apps page**: the `apps.novalien.com` block serves the host folder `/root/apps` (mounted
  read-only at `/srv/onepage-apps`) as plain files, behind Cloudflare. `/root/apps` is a git checkout;
  apps are either a plain folder (`Bomka/index.html`) or, for anything released more than once, a
  symlink `<app>` pointing at `.<app>-releases/<stamp>`. Its root has no index page (404).
  `/root` is closed to other accounts, so every read or write there goes through `sudo`.

## How a course page sits there
- Releases: `/root/apps/.<slug>-releases/<UTC stamp>/`, live one = symlink `/root/apps/<slug>`.
  `deploy.py push` makes a new release (unchanged files are hard links to the previous one) and
  switches the symlink in one step. Going back: point the symlink at an older release
  (`deploy.py releases <slug>` lists them). The tool never deletes a release; ask the user before
  removing old ones, and remove them by naming the folder, not by a pattern.
- The password gate is a marked block at the top of the `apps.novalien.com` block
  (`deploy.py gate <slug>` prints it). It covers `/<slug>/` and `/.<slug>-releases/`, because Caddy's
  file server also serves the dot-folders by their own address: a gate on `/<slug>/` alone would
  leave every release open. `push` refuses to copy while the gate is missing.
- The hash is bcrypt at cost 10, made by the proxy itself (`caddy hash-password`, password on stdin).
  Caddy checks it on every request; at the default cost 14 each of a page's 25 pictures would take
  about a second.
- `gate --apply` writes the new file beside the old one, runs `caddy validate` on it, keeps the old
  file as `Caddyfile.bak-<slug>-<stamp>` (mode 600), swaps, reloads through Caddy's admin interface
  (no restart, other sites keep serving), and puts the old file back if the reload fails. It changes
  the configuration of every site's proxy, so show the user the block and get a yes first.
  It does not commit in the server's git checkout; the file shows there as modified, like the
  earlier hand edits.
- Removing a course page: delete the marked block (`BEGIN <SLUG> password gate` to `END …`), validate
  and reload the same way, then remove the symlink and the releases folder. Only on the user's word.

## Other things seen, so they are not rediscovered
- The second Caddy container (`docker-api-proxy`) is an internal read-only Docker API proxy, not a
  web proxy.
- Port 443 on the tailnet address belongs to Tailscale itself, not to the sites.
- Cloudflare does not cache what is fetched with an `Authorization` header unless the origin says
  `public`; the gate block adds `Cache-Control: private, no-cache` to be explicit.
