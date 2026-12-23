# Generate_Video

A harness for making narrated course films and other code-rendered videos with Claude Code. It holds
skills (instructions and scripts Claude Code loads on demand), agent definitions, project settings and the
setup scripts for the local toolchain. Pictures are rendered locally from code (HyperFrames, Remotion,
Manim, Blender); narration, timing, mixing, checks and publishing are scripted.

It is not a collection of films. There are no videos, media, model weights or keys in this repository:
each film is made in `videos/<slug>/`, which git ignores, and keys stay in your own `.env`.

Codex users: the Codex side has its own entry points in `.agents/`, `.codex/` and `skills/codex-harness/`
(see [AGENTS.md](AGENTS.md) and [skills/README.md](skills/README.md#codex)).

## Start

You need a Mac (Apple Silicon is what it is tested on) and [Claude Code](https://code.claude.com). No API key, no
Homebrew, no admin password.

```bash
git clone https://github.com/Novalien0424/Generate_Video.git && cd Generate_Video
./setup.sh            # installs what is missing, inside this folder
./setup.sh --smoke    # makes a ten-second sample film, to prove it
./start.sh            # opens Claude Code here
```

Then ask for a film in plain words: `make a one-minute explainer about why the sky is blue`. Claude Code shows you the
script before anything is made; the finished film lands in `videos/<name>/`.

The first run fetches about 600 MB, less when you already have uv, Node or FFmpeg. `./setup.sh --check`
shows what is there, what is missing and how to get it. Other computers: [what is tested](#what-is-tested).

## What you get

**It works with no keys.** The default set makes whole narrated films: free voices, pictures drawn by code, captions,
sound, checks.

| Set | For | Install |
|---|---|---|
| default | narrated explainers and course films | `./setup.sh` |
| `speech` | word timing from recordings, measured voice checks | `./setup.sh --with speech` (1 GB or more) |
| `manim` | math and science scenes | `./setup.sh --with manim` |
| `music` | music and lyric videos from your own song | `./setup.sh --with music` |
| `kokoro`, `remotion`, `blender`, `upscale`, `publish` | offline voices, React scenes, 3D shots, enlarging, your own page | `./setup.sh --with NAME` |

What a key adds. Copy the template (`cp .env.example .env && chmod 600 .env`) and fill in only what you want; without
the key the step takes the free route and says so:

| Key or sign-in | Adds | Without it |
|---|---|---|
| `ELEVENLABS_API_KEY` | a studio-grade narrator | a free voice |
| `OPENAI_API_KEY` | photoreal still images | pictures drawn by code; a marked stand-in where one was asked for, which stops delivery |
| `DELEGATE_API_KEY` (in `~/.config/delegate/env`, not `.env`) | independent fact checks on the Claude API | a checklist your own session works through; nothing is recorded until its report is there |
| Suno sign-in | songs | synthesized music, or your own file |
| `FAL_KEY`, Higgsfield sign-in | generated video | no free equivalent; the rest of the film is unaffected |
| YouTube sign-in | uploads by script | upload by hand |

A key is never permission to spend: every paid step is asked for by name and quoted first. A film that names a paid
voice stops when the key is missing; it does not change its narrator.

## If something fails

Every run of `./setup.sh` ends with a summary: what it installed, what was there, what is missing and the next command.
It can be run again at any time and goes on from where it stopped; the full output is in `.tools/logs/setup.log`.
`--update` follows a `git pull`, `--uninstall` removes what it put in this folder, `--help` lists the rest.

### What is tested

Only what was really run, on 2026-12-23, each time in a new clone:

| Computer or set | How it was tested | Result |
|---|---|---|
| Mac, Apple Silicon (macOS 27) | default install with an empty home folder and only the system's programs on `PATH`, sample film, free voices | passes |
| Mac, Apple Silicon, macOS 13 to 26 | not run | expected to work; `speech`, `manim` and `kokoro` need macOS 14 |
| Mac, Intel | not run; the versions exist for it | default set expected to work; `speech`, `music`, `kokoro` not supported |
| Linux on arm64 (Ubuntu 24.04, container) | default install, sample film (a tone for a voice), edge-tts voice | passes |
| Linux on x86_64 (Ubuntu 24.04, container under emulation) | default install; the browser that draws the frames cannot run under this emulation | installs; making a film expected to work, not tested |
| Windows with WSL2 | not run | expected to work like Linux on x86_64 |
| Windows without WSL, Alpine Linux | | not supported |
| `speech` | word times of the sample narration | passes on the Mac and on Linux arm64 |
| `manim` | one scene; formulas (LaTeX) not tested | passes on both |
| `music` | beats of a test track, voice separated from a tone | passes on both |
| `kokoro` | one sentence spoken | passes on both |
| `remotion` | guides copied, one second of film rendered | passes on the Mac |
| `upscale` | one picture enlarged | passes on the Mac; no build for Linux on arm64 |
| `blender` | an installed Blender is found; its download and a 3D shot are not tested | check passes |
| `publish` | tools found, scripts start; a real upload and server are not tested | check passes |
| Claude Code in a new clone | 2.1.357, not signed in: it lists the skills and the agent of this repository | passes; a whole film asked for in a new clone is not tested |

What you still do by hand: install Claude Code and sign in to it, add any key you want, and get Blender or LaTeX when
you want 3D shots or formulas.

### What to do

| You see | Do |
|---|---|
| anything missing or broken | `./setup.sh --check`, then the command on the line; `./setup.sh` can be run again safely |
| downloads crawl or stop | run it again; mirrors: [setup in detail](skills/video-doctor/references/setup.md#slow-networks-and-mirrors) |
| `command not found` for `npx` or `ffmpeg` | start with `./start.sh`, not `claude` |
| a render waits | another one is running; it takes its turn |
| `.env must be owner-only` | `chmod 600 .env` |
| no network, a proxy, a full disk, a folder in iCloud or Dropbox | the message names it and the way out; proxies and mirrors are in [setup in detail](skills/video-doctor/references/setup.md#slow-networks-and-mirrors) |

More, with Codex, updating the skills and removing everything: [setup in detail](skills/video-doctor/references/setup.md).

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
| Fact check | an independent check of the script against the fact sheet, by API or by your own session | `fact_check.sh` (uses `delegate`), then `apply_revision.py` |
| Voice | narration takes (a free voice, or ElevenLabs for an approved final) | `voice_batch.py`, `voice.sh` (`elevenlabs-v4`) |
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
setup.sh start.sh    install, check, sample film; open Claude Code
requirements/    the Python packages of each set and their lock
.env.example     names of the keys and settings, with what uses each
CLAUDE.md AGENTS.md CHEATSHEET.md
```

## Checks

They work after a default `./setup.sh`; `./start.sh --run` gives a command the tools it installed.

```bash
./start.sh --run uv pip install --python .venv-mv/bin/python -r requirements/dev.txt -c requirements/lock.txt   # once
./start.sh --run .venv-mv/bin/python skills/check_skills.py                                  # frontmatter, length, links
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/opus-video-pipeline/scripts/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/publish-course/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/render-to-real/scripts/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/vortex-portal/scripts/tests
./start.sh --run .venv-mv/bin/python -m pytest skills/elevenlabs-v4/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/codex-harness/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/course-kit/tests
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/openai-image/scripts
./start.sh --run .venv-mv/bin/python -m unittest discover -s skills/video-doctor/tests
```

All of them run offline (local mock servers and synthetic media). In `codex-harness` five link checks fail in a clone:
they point at the maintainer's own notes, which are not in this repository.

## What stays out of git

`videos/*` (films, media, renders), `.env` and `.env.*` other than `.env.example`, `skills/*/LOCAL.md`,
virtual environments, `node_modules`, caches, and media files outside the skills' own assets and test
fixtures. Sign-ins live under `~/.config/` (`publish-course`, `delegate`), never in the repository.
