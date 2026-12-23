# Shared project skills and scripts

The skills built for this workspace, originally backed up from `~/.claude/skills/`.
Review differences before using `skills/sync.sh pull`; it can overwrite newer repo changes.
On a fresh clone `./setup.sh` in the repository root links these skills for Claude Code ([setup in detail](video-doctor/references/setup.md));
the rest of this file is for maintaining them. Use `skills/sync.sh install` to put the reviewed repo versions on a new Mac. A listed skill whose
folder is missing on the source side is skipped with a notice.

Hosts, accounts and standing decisions of one machine do not belong in a skill. Each skill that
needs them says near its top: read `LOCAL.md` beside this file, or in `~/.claude/skills/<name>/`,
if it exists. The notes normally live beside the installed copy (`~/.claude/skills/<name>/LOCAL.md`),
not in the repository tree, so the installed copy and the repository stay mirrors of each other.
`skills/*/LOCAL.md` is ignored by git all the same, and `sync.sh` never copies, overwrites or
deletes a `LOCAL.md` in either direction.

| skill | what it does |
|---|---|
| `opus-video-pipeline` | entry point: explainers, product feature films on real screen captures (feature mode; Codex Astra builds, Terra captures), and music/lyric videos (incl. songwriting for Suno) with HyperFrames, Remotion and Manim; design treatment and independent review |
| `video-doctor` | health check and installer for the local video toolchain |
| `render-to-real` | paid fal.ai 3D-to-video restyle (quote, approval, one POST, recover); only on the user's explicit instruction with a capped approval |
| `mac-fleet` | split work across the Mac minis over Tailscale (`scripts/fleet.py`: check, jobs, remote upscale, cleanup, `retire-h3`) |
| `suno` | Suno through its official MCP server (`claude mcp get suno`): find a take, download audio, stems and lyrics, check credits, generate from a brief; what each action costs and what was measured |
| `elevenlabs-v4` | ElevenLabs Eleven v4 narration: voice audition, per-scene emotion direction, request stitching, character timestamps for captions/timing, take QA by measurement (`voice_qa.py`), spend ledger; paid calls need `--max-usd` and `--authorized-by` |
| `publish-course` | put finished videos online: unlisted YouTube uploads with captions and playlists (`yt.py`), a static catalogue page (`site.py`), and a password-gated dated release on your own server behind a Caddy proxy (`deploy.py`, settings from `assets/deploy.example.json`); sign-ins live in `~/.config/publish-course/`, never in the repo |
| `higgsfield` | Higgsfield through its MCP server: models and prices, MAGI-2 prompts, character sheets, Blender previs, anime look, pictures for a song, credit budget and log |
| `blender-shots` | finished toon shots from Blender Python scripts (logo and product exact, no credits): toon kit, logo tracer, contact sheets, the director-and-builders method, Blender 5.x pitfalls |
| `vortex-portal` | the real VORTEX portal through the research browser on this Mac, and the VORTEX manual: sign-in stays with the user, what may be read or tried, takes and 2× stills for a film (`still2x.py`), filing dated captures (`capture.py`), from capture to a claim in FACTS.md |
| `delegate` | hands file-only work (fact checks, text reviews, drafts, digests, batches) to the Claude API on the user's API credits (`delegate.py` run, batch, ledger; `kit.sh` for a fixed brief per kind of job, `unpack.py` for files returned between markers); the key lives in `~/.config/delegate/env` |
| `course-kit` | the course-film kit (scripts, picture library, templates): start a course in `videos/<slug>/` and take each unit from script to delivery |
| `openai-image` | still images from OpenAI's image models (gpt-image-2.6-sunburst / -flare): prompting that works, a base picture plus edits for a consistent series, cost per picture, a spend ledger (`oai_image.py` gen, edit, batch, ledger); the local FLUX / Z-Image route was dropped 2026-12-09 |

Third-party packs come from their own sources. Codex engine references are restored into the
ignored `skills/vendor/` cache from reviewed commits and content hashes.
Secrets never live in skills: keys stay in the git-ignored `.env`.

## Claude Code

`check_skills.py` checks the Claude skills against Anthropic's skill-authoring guide
(frontmatter, description length, body length, links, contents lists); run it after editing one.

Keep using `CLAUDE.md`, the maintained skill folders above and the existing installed
engine/polish skills. Claude's launcher, cost guard, model settings and hooks are unchanged.
The Codex entrypoints, configuration, reference cache and smoke dependencies are separate;
`sync.sh` never installs them into Claude. Shared root working agreements still apply.

## Codex

Codex discovers the [project skills](../.agents/skills/) and inherits model selection from the host.
Start with [video-pipeline](../.agents/skills/video-pipeline/SKILL.md) for production or
[video-doctor](../.agents/skills/video-doctor/SKILL.md) for repair. The specialized skills load
shared scripts directly. The [December study](opus-video-pipeline/references/video-craft-survey-2026-12.md)
records the craft tests.

For a [VORTEX website feature](../.agents/skills/video-pipeline/references/feature-intros.md), Astra directs the edit and final review. Use [vortex-operations](../.agents/skills/vortex-operations/SKILL.md) for operator paths and limits. [vortex-portal](../.agents/skills/vortex-portal/SKILL.md) briefs Terra on authorized browser work. The [VSaaS study](opus-video-pipeline/references/vsaas-feature-films-2026-12.md) compares VORTEX, Alta and Verkada, with timed examples, checks and the repository split.

Edit Codex instructions in `.agents/skills/` and project `AGENTS.md` files.
Review local changes before `sync.sh pull`. It replaces the shared Claude folders with
`rsync --delete` and leaves the Codex entrypoints alone. Keep the two catalogs separate.

The [lock](codex-harness/engines.lock.json) selects HyperFrames 0.10.36 and the Remotion
reference snapshot tested with 4.0.549. Reference updates leave existing film dependencies
alone. For a film using retired workflows such as `music-to-video`, add `--legacy` to the
commands below to select the [archived pack](codex-harness/engines.legacy.lock.json).

From the repository root, restore/check the reference bundles:

```bash
.venv-mv/bin/python skills/codex-harness/setup.py install
.venv-mv/bin/python skills/codex-harness/setup.py check
```

The installer uses Codex's system `skill-installer` (override its path with `--installer`).
It verifies the entire downloaded bundle and preserves any existing drifted installation.
It does not install Python, Blender or npm dependencies. Use `video-doctor` for missing runtimes;
keep Python 3.12 and torch/torchaudio 2.8.*. This Mac has Blender 5.2.2 LTS and MPFB installed.

Reproduce the local render checks (install the locked fixture dependencies first):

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

For teasers, product introductions and feature lessons, use the [editorial guide](../.agents/skills/video-pipeline/references/product-films.md) and [film review tool](codex-harness/film_review.py) alongside the export checks. Open [Cut review](codex-harness/player_review.html) locally to compare two cuts at website size. For small text, inspect [three samples from each read](codex-harness/screen_reads.py). With smoke dependencies installed, `node skills/codex-harness/smoke/player-review.mjs` tests the player offline in a disposable Chrome profile.
For a stationary control, [check its change against two original crops](codex-harness/state_change.py) on every frame of a short hold.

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
validate frontmatter, local links and the affected commands instead.
