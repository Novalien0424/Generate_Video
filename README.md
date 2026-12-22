# Generate_Video

A harness for making narrated course films and other code-rendered videos with Claude Code. It holds
skills (instructions and scripts Claude Code loads on demand), agent definitions, project settings and the
setup scripts for the local toolchain. Pictures are rendered locally from code (HyperFrames, Remotion,
Manim, Blender); narration, timing, mixing, checks and publishing are scripted.

It is not a collection of films. There are no videos, media, model weights or keys in this repository:
each film is made in `videos/<slug>/`, which git ignores, and keys stay in your own `.env`.

Codex users: the Codex side has its own entry points in `.agents/`, `.codex/` and `skills/codex-harness/`
(see [AGENTS.md](AGENTS.md) and [skills/README.md](skills/README.md#codex)).

## What you need

- macOS on Apple Silicon. The scripts use `caffeinate`, the macOS Keychain, `say` and `~/Library/Fonts`.
- [Claude Code](https://code.claude.com), on a subscription plan.
- Homebrew, and through it: `uv` (for Python 3.12), Node 22 or newer, `ffmpeg` (`ffmpeg-full` for
  burned subtitles), BasicTeX for Manim formulas (`brew install --cask basictex`).
- The fonts Noto Sans CJK TC, Inter and JetBrains Mono (`install-extras.sh` installs them).
- Chrome. HyperFrames itself is not installed globally: the scripts call `npx hyperframes@<version>`,
  which fetches the pinned version on first use.
- The other tools the doctor checks (whisper-cpp, the zh-TW `say` voice Meijia, a working C toolchain).
  Run `/video-doctor` to see what is missing.

## Set up

Run everything from the repository root.

1. Clone:
   ```bash
   git clone <this repository> Generate_Video && cd Generate_Video
   brew install uv node ffmpeg && brew install --cask basictex
   ```
   If you clone somewhere other than `~/Projects/Generate_Video`, add `export VIDEO_HOME=<the clone>`
   to `~/.zprofile`: the installed skills run from `~/.claude/skills` and find the repository through it.
2. Python environment and engine skill packs:
   ```bash
   bash skills/opus-video-pipeline/scripts/setup.sh --engine both --tts --manim --global
   ```
   This creates `.venv-mv` (Python 3.12), installs `requirements.txt` (torch and torchaudio stay on
   2.8.* because WhisperX pins them), adds `kokoro-onnx` and Manim, and installs the third-party skill
   packs with their own installers:
   ```bash
   npx -y skills add heygen-com/hyperframes --skill hyperframes --skill hyperframes-core ... -a claude-code -y --full-depth -g
   npx -y skills add remotion-dev/skills --skill '*' -a claude-code -y -g
   ```
   (`setup.sh` lists the 21 HyperFrames skills it selects.) Add `--stems` for `audio-separator`, which
   gets its own uv tool environment because it needs a newer torch.
3. System tools, fonts and models, in your own Terminal (it asks for your password once):
   ```bash
   bash skills/video-doctor/scripts/install-extras.sh            # --help for options; --no-models skips ~25 GB
   ```
   It needs step 2's venv and BasicTeX. It also adds `ffmpeg-full` to your PATH in `~/.zprofile` and sets
   `HYPERFRAMES_PYTHON` in `~/.claude/settings.json` (a backup is kept).
4. This repository's own skills into `~/.claude/skills`:
   ```bash
   zsh skills/sync.sh install
   ```
5. Keys: `cp .env.example .env && chmod 600 .env`, then fill in only what you will use. Every name is
   commented with what reads it and whether it costs money.
6. The Claude API key for `delegate` (fact checks by API) does not go in `.env`: put
   `DELEGATE_API_KEY=...` in `~/.config/delegate/env` and `chmod 600` it. Never set `ANTHROPIC_API_KEY`
   in the shell that starts Claude Code; Claude Code would bill that key instead of your plan.
7. Start Claude Code with paid keys stripped from its environment, then check the toolchain:
   ```bash
   bash skills/opus-video-pipeline/scripts/safe-claude.sh
   ```
   In the session, run `/status` (it should show your subscription) and `/video-doctor`.

## Make a course film

A course lives in `videos/<slug>/` with a `course.json`; each unit is one film. The course kit,
[skills/course-kit](skills/course-kit/SKILL.md), holds the scripts, the picture library and the
templates, and its `SKILL.md` gives the order, the file formats and each script's arguments (every
script also has `--help`). In Claude Code you can simply ask for a course or a unit; the steps are:

| Step | What happens | Command or skill |
|---|---|---|
| Start | course and unit folders from the templates | `skills/course-kit/scripts/new_course.py`, `new_unit.py` |
| Script and facts | the main session writes `SCRIPT.md` and `FACTS.md`, every claim with its source | `opus-video-pipeline`, `speak-human-tw` for zh-TW |
| Lint | the script checked against the course's writing rules | `lint_script.py --course videos/<slug> <unit>` |
| Fact check | an independent check of the script against the fact sheet, by API | `fact_check.sh` (uses `delegate`), then `apply_revision.py` |
| Voice | narration takes (local voice for demos, ElevenLabs for an approved final) | `voice_batch.py`, `voice.sh` (`elevenlabs-v4`) |
| Voice check | each take measured against its text | `voice_qa_inputs.py`, then `elevenlabs-v4`'s `voice_qa.py` |
| Timeline | scene spans from the recorded voice | `timeline.py` |
| Storyboard | the main session writes `STORYBOARD.md` with its animation map | `opus-video-pipeline` |
| Picture groups | builders write the frames per group; build, check, stills, render | `hfgroup.py`, `video-implementer` sub-agents |
| Sound | a code-made bed and effects under the voice | `sound.py` |
| Captions and chapters | transcripts, English captions, chapter marks | `captions_en.py`, `chapters.py` |
| Deliver | render, join, compose, verify, review pack | `deliver.py`, `review_pack.py` |
| Publish (optional) | unlisted YouTube uploads and a password-gated page on your server | `publish-course` |

Other films (explainers, product feature films, music and lyric videos, short motion pieces) go through
the `opus-video-pipeline` skill; [CHEATSHEET.md](CHEATSHEET.md) shows how to ask for each.

## Who does what

- The main session directs: it writes the script and facts, sets the voice direction and the look, writes
  the storyboard, rules on every review finding and reads every script before it is recorded.
- Every sub-agent is started with a named model and none inherits the main session's: Opus for writers,
  revisers, builders (`.claude/agents/video-implementer.md`) and auditors that need the files; Sonnet or
  Haiku for mechanical work.
- Reviews and fact checks that need only files go to the Claude API through the `delegate` skill.
- Product feature films hand the hands-on work to Codex (one agent builds and renders, another drives a
  research browser): [codex-dispatch.md](skills/opus-video-pipeline/references/codex-dispatch.md).

Details: [delegation.md](skills/opus-video-pipeline/references/delegation.md). Working agreements shared
by Claude Code and Codex (approvals, spend, delivery): [AGENTS.md](AGENTS.md).

## What costs money

Each of these runs only when you ask for it, and metered calls are quoted first
([cost-policy.md](skills/opus-video-pipeline/references/cost-policy.md)):

- ElevenLabs narration for an approved final (`elevenlabs-v4`).
- The Claude API for `delegate` (your plan's API credits, or purchased credits).
- OpenAI still images (`openai-image`).
- fal video generation (`render-to-real`) and Higgsfield (`higgsfield`).

Everything else is local and free: rendering, demo voices (`say`, edge-tts, Kokoro), transcription,
mixing and checks. Suno takes come from your own Suno plan through its MCP server.

## The skills

| Skill | What it does | |
|---|---|---|
| `course-kit` | course films from script to delivery: scripts, picture library, templates | core |
| `opus-video-pipeline` | entry point for every other film: treatment, voice, mix, verification, review | core |
| `video-doctor` | health check and installer for the local toolchain | core |
| `delegate` | file-only work (fact checks, text reviews, drafts, batches) on the Claude API | core |
| `elevenlabs-v4` | paid final narration: voice audition, emotion tags, timestamps, take QA, spend ledger | core for paid voice |
| `openai-image` | stills from OpenAI's image models with a spend ledger | optional |
| `publish-course` | unlisted YouTube uploads, a catalogue page, a password gate on your own server | optional |
| `mac-fleet` | run jobs on your other Macs over Tailscale SSH | optional |
| `blender-shots` | exact logo and product shots rendered by Blender scripts | optional |
| `suno` | Suno through its MCP server: takes, stems, lyrics, credits | optional |
| `higgsfield` | Higgsfield generation through its MCP server, paid | optional |
| `render-to-real` | fal.ai restyle of 3D renders into live-action video, paid | optional |
| `vortex-portal` | captures and manual lookups for one product's web portal | optional, product-specific |

`vortex-portal`, and the feature-film references in `opus-video-pipeline` (`feature-film.md` and the
studies beside it), are written for one surveillance product (VORTEX) and its research browser. Keep them
as worked examples or drop them.

Skills that need a machine's hosts, accounts or standing decisions read a `LOCAL.md` beside their
`SKILL.md`, or beside the installed copy in `~/.claude/skills/<name>/`, when it exists. Keep your notes
beside the installed copy; `sync.sh` never copies, overwrites or deletes a `LOCAL.md`, and git ignores
`skills/*/LOCAL.md`.

## Repository layout

```
.claude/         project settings and the video-implementer agent definition
.agents/ .codex/ Codex entry points and configuration
skills/          the skills (see above), skills/sync.sh, skills/check_skills.py
videos/          your films, one folder each (ignored by git except its README)
requirements.txt the Python 3.12 environment .venv-mv
.env.example     names of the keys and settings, with what uses each
CLAUDE.md AGENTS.md CHEATSHEET.md
```

## Checks

```bash
.venv-mv/bin/python skills/check_skills.py                                  # frontmatter, length, links
.venv-mv/bin/python -m unittest discover -s skills/opus-video-pipeline/scripts/tests
.venv-mv/bin/python -m unittest discover -s skills/publish-course/tests
.venv-mv/bin/python -m unittest discover -s skills/render-to-real/scripts/tests
.venv-mv/bin/python -m unittest discover -s skills/vortex-portal/scripts/tests
.venv-mv/bin/python -m pytest skills/elevenlabs-v4/tests
.venv-mv/bin/python -m unittest discover -s skills/codex-harness/tests
```

All of them run offline (local mock servers and synthetic media).

## What stays out of git

`videos/*` (films, media, renders), `.env` and `.env.*` other than `.env.example`, `skills/*/LOCAL.md`,
virtual environments, `node_modules`, caches, and media files outside the skills' own assets and test
fixtures. Sign-ins live under `~/.config/` (`publish-course`, `delegate`), never in the repository.
