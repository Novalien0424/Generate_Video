# Shared project skills and scripts

The skills built for this workspace, originally backed up from `~/.claude/skills/`.
Review differences before using `skills/sync.sh pull`; it can overwrite newer repo changes.
Use `skills/sync.sh install` to put the reviewed repo versions on a new Mac.

| skill | what it does |
|---|---|
| `opus-video-pipeline` | entry point: explainers and music/lyric videos (incl. songwriting for Suno) with HyperFrames, Remotion and Manim; design treatment and independent review |
| `video-doctor` | health check and installer for the local video toolchain |
| `render-to-real` | paid fal.ai 3D-to-video restyle (quote, approval, one POST, recover); only on the user's explicit instruction with a capped approval |
| `mac-fleet` | split work across the Mac minis over Tailscale (`scripts/fleet.py`: check, jobs, remote upscale, cleanup, `retire-h3`) |
| `elevenlabs-v4` | ElevenLabs Eleven v4 narration: voice audition, emotion tags at key lines only, request stitching, character timestamps for captions/timing, spend ledger; paid calls need `--max-usd` and `--authorized-by` |

Third-party packs (gstack, HyperFrames, Remotion, media skills) come from their own installers and are not kept here.
Secrets never live in skills: keys stay in the git-ignored `.env`.

## Codex

Codex discovers the compact entrypoints in [`../.agents/skills/`](../.agents/skills/).
They reuse this directory's scripts and selected references; no global installation or copying
of Python code is needed. `video-pipeline` is the Codex counterpart of `opus-video-pipeline`;
the other four keep their names. Do not install both versions into Codex's skill catalog.

Edit Codex instructions in `.agents/skills/` and project `AGENTS.md` files directly.
`sync.sh pull` refreshes only the five legacy Claude folders and uses `rsync --delete`:
review differences first so it cannot erase uninstalled repo script changes. It never syncs
the Codex entrypoints. Third-party engine skills remain separately managed; HyperFrames is
already installed in this Mac's Codex skill catalog. Remotion is optional and was only found
in the Claude catalog during the audit; install it for Codex if a task actually needs it.

After changing shared fal code, its offline suite is:

```bash
.venv-mv/bin/python -m unittest discover -s skills/render-to-real/scripts/tests -v
```

Audio composition regression checks use synthetic media and local FFmpeg:

```bash
.venv-mv/bin/python -m unittest discover -s skills/opus-video-pipeline/scripts/tests -v
```

The tests use temporary projects and localhost mock endpoints. For instructions-only edits,
validate frontmatter, local links and the affected commands instead. See the
[audit](../docs/codex-harness-audit.md) for scope and findings.
