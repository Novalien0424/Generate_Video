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
| `suno` | Suno through its official MCP server (`claude mcp get suno`): find a take, download audio, stems and lyrics, check credits, generate from a brief; what each action costs and what was measured |
| `elevenlabs-v4` | ElevenLabs Eleven v4 narration: voice audition, per-scene emotion direction, request stitching, character timestamps for captions/timing, take QA by measurement (`voice_qa.py`), spend ledger; paid calls need `--max-usd` and `--authorized-by` |
| `publish-course` | put finished videos online: unlisted YouTube uploads with captions and playlists (`yt.py`), a static catalogue page (`site.py`), and a password-gated dated release on the HostHatch apps host (`deploy.py`); sign-ins live in `~/.config/publish-course/`, never in the repo |
| `higgsfield` | Higgsfield through its MCP server: models and prices, MAGI-2 prompts, character sheets, Blender previs, anime look, pictures for a song, credit budget and log |
| `blender-shots` | finished toon shots from Blender Python scripts (logo and product exact, no credits): toon kit, logo tracer, contact sheets, the director-and-builders method, Blender 5.x pitfalls |
| `vortex-portal` | the real VORTEX portal through the research browser on this Mac: sign-in stays with the user, what may be read or tried, filing dated captures (`capture.py`), from capture to a claim in FACTS.md |
| `openai-image` | still images from OpenAI's image models (gpt-image-2.6-sunburst / -flare): prompting that works, a base picture plus edits for a consistent series, cost per picture, a spend ledger (`oai_image.py` gen, edit, batch, ledger); the local FLUX / Z-Image route was dropped 2026-12-09 |

Third-party packs come from their own sources. Codex engine references are restored into the
ignored `skills/vendor/` cache from reviewed commits and content hashes.
Secrets never live in skills: keys stay in the git-ignored `.env`.

## Claude Code

Keep using `CLAUDE.md`, the maintained skill folders above and the existing installed
engine/polish skills. Claude's launcher, cost guard, model settings and hooks are unchanged.
The Codex entrypoints, configuration, reference cache and smoke dependencies are separate;
`sync.sh` never installs them into Claude. Shared root working agreements still apply.

## Codex

Codex discovers the compact entrypoints in [`../.agents/skills/`](../.agents/skills/).
They reuse this directory's scripts and selected references; no global installation or copying
of shared Python code is needed. `video-pipeline` corresponds to `opus-video-pipeline`;
the other three first-party skills keep their names. Five additional entrypoints cover
HyperFrames, Remotion, Manim/Blender/FFmpeg, Traditional Chinese and English script polishing.
Do not install the legacy Claude entrypoints into Codex's skill catalog.

`elevenlabs-voice` adds expressive V4 narration direction, offline quotes and explicitly approved
API batches via `skills/codex-harness/elevenlabs_voice.py`. It does not authorize spending or
change the free-demo-first rule. Run `check-env` to inspect credential presence without exposing it;
read its skill for model-specific controls and approval/QA requirements. No live paid validation
is implied by the offline tests.

Edit Codex instructions in `.agents/skills/` and project `AGENTS.md` files directly.
`sync.sh pull` refreshes only the seven Claude folders and uses `rsync --delete`:
review differences first so it cannot erase uninstalled repo script changes. It never syncs
the Codex entrypoints. The two engine routers load the pinned upstream references on demand;
all 21 HyperFrames skill directories and Remotion's comprehensive bundle remain available.
`.codex/config.toml` selects GPT-6 Astra for trusted project sessions; it does not change a
running session or grant permissions. Newly added skills appear on the next turn; restart
Codex if discovery has not refreshed.

From the repository root, restore/check the reference bundles:

```bash
.venv-mv/bin/python skills/codex-harness/setup.py install
.venv-mv/bin/python skills/codex-harness/setup.py check
```

The installer uses Codex's system `skill-installer` (override its path with `--installer`).
It verifies the entire downloaded bundle and preserves any existing drifted installation.
It does not install Python, Blender or npm dependencies. Use `video-doctor` for missing runtimes;
keep Python 3.12 and torch/torchaudio 2.8.*. This Mac has Blender 5.2.2 LTS and MPFB installed.

Reproduce the local render checks (first install the locked fixture dependencies):

```bash
npm ci --prefix skills/codex-harness/smoke --ignore-scripts --no-audit --no-fund
caffeinate -i .venv-mv/bin/python skills/codex-harness/smoke.py
```

The runner uses macOS `say`, HyperFrames, Remotion, Manim, Blender and FFmpeg. It saves dated
outputs under `videos/_codex-smoke/`; `--engine` selects individual engines and `--output`
can resume a fixture directory beneath `videos/_codex-smoke/` (other paths are rejected).
Check `results.json`, logs, sheets and final audio. Automated
passes leave perceptual review marked pending. These are technical fixtures, not a finished
creative film or verification of every production asset/provider.

Harness regression checks (including Claude launcher/guard and sync isolation in a temporary HOME):

```bash
.venv-mv/bin/python -m unittest discover -s skills/codex-harness/tests -v
```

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
