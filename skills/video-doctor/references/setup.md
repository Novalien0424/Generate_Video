# Setup in detail

The short version is in the [README](../../../README.md#start). This page says what `./setup.sh` does, what each extra
adds, how the free and paid voices are chosen, and what to do when something fails.

Contents: What setup.sh does · Flags and exit codes · What it copes with · Extras · Platforms · Slow networks and mirrors · Skills: what is linked, how to
update · Voices and keys · Without a key, step by step · Troubleshooting · Codex · The older installers · Remove it

## What setup.sh does

It is plain bash, runs on a Mac with nothing installed, asks for no password and can be run again at any time: what
is already there is kept.

1. **Tools.** Uses your own `uv`, Node 22 or newer and FFmpeg when they are good enough. What is missing comes from
   conda-forge through micromamba (one checksummed binary) into `.tools/`; no Homebrew needed. Your own copies stay as
   they are, and each line says whose copy is used.
2. **Python.** Creates `.venv-mv` (Python 3.12) with the packages of `requirements/`, at the versions in
   `requirements/lock.txt`. An environment that is already there is never replaced; packages are only added to it.
3. **Picture engine.** Fetches the pinned HyperFrames version and a headless Chrome, unless they are cached. On Linux the
   browser goes into `.tools/`, with the system libraries it needs when the system lacks them.
4. **Fonts.** Noto Sans CJK TC, JetBrains Mono and Inter into your own font folder (66 MB; `--no-fonts` skips them).
5. **Skills.** Links the skills of this repository so Claude Code finds them, and copies the engine's own guide.

It ends with a table of what you have and a short summary. `./setup.sh --check` prints that table at any time and changes nothing;
its exit code is 1 only when something your chosen set cannot work without is missing. `--dry-run` says what an
install would do. `./setup.sh --smoke` makes a ten-second sample film: voice, timing, picture, mix, checks.

What it fetches is pinned: exact versions of uv, Node, FFmpeg, micromamba, HyperFrames and its browser, a lock file for
Python, a commit for the Remotion guides. Not pinned: `audio-separator` and the Linux browser's system libraries.

Outside the clone it writes only the fonts and the usual folders of the tools it runs: uv (`~/.local/share/uv`,
`~/.cache/uv`), npm (`~/.npm`) and HyperFrames (`~/.hyperframes`, `~/.cache/hyperframes`). It does not touch your
shell profile, so start work with `./start.sh`, which puts the tools on `PATH` for that session.
`./start.sh --run COMMAND` runs one command the same way.

## Flags and exit codes

`./setup.sh --help` lists every flag. `--update` brings tools, packages and copied guides to the versions of the
repository after a `git pull`; what is already right is not fetched again. `--uninstall` is under [Remove it](#remove-it).

| Exit code | Meaning |
|---|---|
| 0 | usable; the summary may still name parts films can be made without |
| 1 | something the chosen sets need is missing or failed; run it again |
| 2 | wrong command line |
| 3 | refused before changing anything: root, a system too old, a read-only folder, not enough disk |
| 130 | stopped with Ctrl-C |

`./start.sh` ends with 127 when Claude Code is not installed.

## What it copes with

"Tested" was run on 2026-12-23; "read only" is in the code and was not run.

| Situation | What happens | |
|---|---|---|
| no git, no `.git` folder (ZIP download), no Xcode tools, no compiler | not needed | tested |
| no `curl` | uses `wget`; without both it gives the command that installs `curl` | tested on Linux |
| no network | says so once and fetches nothing; a finished install still passes | tested |
| the network drops | the next run goes on: finished packages and partial files are kept (the browser starts again) | tested |
| a proxy | `HTTPS_PROXY` reaches every download, the engine and the online voice | tested |
| not enough disk | checked first, with the size of each set; checked again before each part | tested |
| macOS older than 13 | refused; extras that need macOS 14 are left out and named | tested with a pretended version |
| `sh`, `zsh` or `dash setup.sh`, bash 3.2, sourcing it | runs in bash; sourcing is refused with the right command | tested |
| spaces, Chinese characters or brackets in the path | works | tested |
| old or unfit uv, Node, FFmpeg; active conda or venv; `PYTHONPATH`, `PIP_*` set | left as they are, the clone gets its own; foreign Python settings do not reach it | tested |
| stopped or killed half-way | the next run removes unfinished parts and goes on | tested |
| two runs at once | the second one says so and stops | tested |
| read-only folder; root or sudo | refused, with the reason | tested |
| iCloud, Dropbox, Google Drive, OneDrive folder, a Windows drive in WSL2 | warns and gives the command that moves the clone | tested for iCloud Drive |
| a drive that cannot hold links | refused | read only |
| Apple Silicon Mac whose terminal runs under Rosetta | starts itself again natively | read only |

## Extras

`./setup.sh --with speech,manim` adds them; the choice is remembered for later runs and for `--check`.

| Extra | Adds | Needs |
|---|---|---|
| `speech` | word timing by WhisperX, lyric alignment, measured voice checks | about 1 GB, several GB on Linux with an NVIDIA card; models on first use; macOS 14, no Intel Macs; Linux: `libgomp1` |
| `manim` | math and science scenes | nothing else (macOS 14 on Apple Silicon); formulas need LaTeX: `brew install --cask basictex`, or `sudo apt install texlive-latex-extra dvisvgm` |
| `music` | beats and sections of a song, vocals out of a finished song | about 1.5 GB; the separation model is 640 MB more on first use; no Intel Macs |
| `kokoro` | offline neural voices | macOS 14, no Intel Macs; about 350 MB of model on first use: `./start.sh --run npx -y hyperframes@VERSION tts "Hello" -o /tmp/hello.wav` (`VERSION`: the one `--check` shows) |
| `remotion` | the Remotion guides, for React-made scenes | |
| `blender` | checks for Blender, for 3D shots | Blender itself (about 1 GB): https://www.blender.org/download or `brew install --cask blender` |
| `upscale` | Real-ESRGAN with its models (52 MB) | not for Linux on arm64 |
| `publish` | checks what a page on your own server needs | a server you reach by ssh |

## Platforms

What was run, and what is only expected to work, is in the README: [What is tested](../../../README.md#what-is-tested).

- **macOS**: 13 or newer. Written for Apple Silicon. Intel Macs get the default set and `manim`; the packages of
  `speech`, `music` and `kokoro` have no build for them.
- **Linux** (x86_64, arm64; glibc, so not Alpine): no offline voice without the `kokoro` extra, so the sample film has a
  tone. `mac-fleet`, the Keychain look-ups and `install-extras.sh` are macOS only.
- **Windows**: use WSL2 (`wsl --install`), then follow the Linux route inside Ubuntu, in the Linux home folder and not
  under `/mnt/c`.

## Slow networks and mirrors

Nothing here names a mirror. `setup.sh` honours the variables you may already have:

| For | Variable |
|---|---|
| Python packages | `UV_DEFAULT_INDEX` (also `UV_INDEX_URL`, `PIP_INDEX_URL`) |
| Python itself | `UV_PYTHON_INSTALL_MIRROR` |
| Node packages | `npm_config_registry` |
| uv, Node, FFmpeg | `CONDA_CHANNEL_ALIAS` |

Behind a proxy set `HTTPS_PROXY=http://host:port`. When a download stops, run `./setup.sh` again: it goes on from there.

## Skills: what is linked, how to update

`./setup.sh` makes links in `.claude/skills/` inside this clone, pointing at `skills/`. Claude Code finds them when it
is started in this folder, and `git pull` updates them. The HyperFrames and Remotion guides are copies;
`./setup.sh --update` renews them.

- `./setup.sh --skills user` links them into `~/.claude/skills` instead, for use from any folder.
- `./setup.sh --skills none` leaves skills alone.
- A skill you already have under the same name is left alone and named. Claude Code prefers the one in
  `~/.claude/skills`.
- `zsh skills/sync.sh install` is the maintainer's way: copies, which it overwrites.

## Voices and keys

Everything runs without a key. A key in `.env` only makes a paid tool possible: each paid step still has to be asked
for, and paid narration also needs a spending limit and the words that approved it.

**Free voices** (`skills/opus-video-pipeline/scripts/free_voice.py`): edge-tts online (an unofficial Microsoft
service, fine for drafts and personal films; read its terms before commercial use), else an offline voice (Chinese:
macOS `say`, then Kokoro; other languages: Kokoro, then `say`). One voice is chosen for the whole film and printed.

**Course films** (`course.json`, block `voice`):

| The course says | A key is there | No key |
|---|---|---|
| nothing about a voice | ElevenLabs route, with its limit and approval | free voice |
| `voice_id`, or `"provider": "elevenlabs"` | ElevenLabs route | stops and says the key is missing; no other voice is used |
| `"provider": "free"` | free voice | free voice |

- `new_course.py` writes `"provider": "free"` when it finds no key.
- To ElevenLabs: put `ELEVENLABS_API_KEY` in `.env`, fill in `voice_id`, run
  `coursekit.py set-voice elevenlabs`, and record each unit again.
- To a free voice on purpose: `voice.sh u01 --free-voice`, or `--free-voice=edge-tts:zh-TW-YunJheNeural`.
- A unit that already has ElevenLabs takes is left alone; `--set-paid-takes-aside` moves them to
  `work/voice/paid-<time>/` first.
- The free voice a course first used is written to `free_voice`, and later units keep it. When it cannot be reached,
  recording stops.

**Other films**: `narrate.py --engine free`. The default stays macOS `say`, and is `free` where there is no `say`.

**Timing.** Timelines and captions need to know when each word is spoken. edge-tts reports it. For offline voices each
sentence is measured, and its words are aligned by WhisperX when the `speech` extra and its model are there, else
spread over the sentence by length. The run prints which one was used.

## Without a key, step by step

| Step | Paid tool and its key | Without it |
|---|---|---|
| Narration | ElevenLabs, `ELEVENLABS_API_KEY` | a free voice, as above |
| Still images | OpenAI, `OPENAI_API_KEY` | a striped stand-in with a note beside it; draw the picture in code or put your own file in its place (it is never overwritten). `deliver.py` stops while one is left; `--allow-stand-ins` delivers on purpose |
| Fact check | Claude API, `DELEGATE_API_KEY` in `~/.config/delegate/env` | a checklist (`<name>.todo.md`) for a fresh sub-agent of your own session, and exit code 7. The unit is not recorded until the report is written; `voice.sh --unchecked` records on purpose |
| Music | Suno, browser sign-in | the bed and effects `sound.py` and the pipeline synthesize, or a file of yours |
| Generated video | fal (`FAL_KEY`), Higgsfield (sign-in) | nothing equivalent: keep the picture made by code |
| Upload | your YouTube sign-in | nothing automatic: upload the finished file by hand in YouTube Studio |

## Troubleshooting

Run `./setup.sh --check` first: every WARN and FAIL line carries its fix. The full output of the
last install is `.tools/logs/setup.log`.

| You see | Do |
|---|---|
| `git` asks for the command line tools | accept, or download the repository as a ZIP: `setup.sh` itself needs neither git nor Apple's tools |
| `node … is too old` | nothing: `setup.sh` puts a newer one in `.tools/` and leaves yours |
| `command not found: npx` or `ffmpeg` in a session | start it with `./start.sh`, not `claude` |
| `python environment broken` | its Python does not run (moved, or removed by a cleanup): `mv .venv-mv .venv-mv.broken && ./setup.sh`, then delete the old folder |
| WhisperX or torchaudio does not load, `uv pip check` complains | something upgraded torch: `uv pip install --python .venv-mv/bin/python "torch==2.8.*" "torchaudio==2.8.*"`. Tools that want a newer torch get their own environment (`uv tool install`) |
| `ld: tapi error … unknown architecture` while Manim installs in an environment of your own | Xcode is older than macOS: update it, then `sudo xcode-select --switch /Applications/Xcode.app` |
| a render waits and says another one is running | the engine renders one film at a time per user; it takes its turn |
| Chinese text shows boxes or another face | `./setup.sh` without `--no-fonts` |
| `no free voice can speak now` | the line gives the reason for each voice; offline Chinese needs the macOS voice Meijia (System Settings > Accessibility > Spoken Content > Manage Voices) |
| `.env must be owner-only` | `chmod 600 .env` |
| `billing: API key set` | `ANTHROPIC_API_KEY` is set in your shell; `./start.sh` takes it out so Claude Code uses your plan |
| subtitles cannot be burned in | `brew install ffmpeg-full`; soft subtitles need nothing |

## Codex

The Codex entry points are in `.agents/` and `.codex/`; Codex reads them when started in this folder. After
`./setup.sh`, restore its engine references with
`.venv-mv/bin/python skills/codex-harness/setup.py install` ([skills/README.md](../../README.md#codex)).

## The older installers

`setup.sh` covers what most people need. Two scripts remain for the full workstation the maintainer uses:
`skills/opus-video-pipeline/scripts/setup.sh` (every Python package at once, engine packs by flag) and
`skills/video-doctor/scripts/install-extras.sh` (system tools, TeX packages, about 25 GB of local models; asks for
your password).

## Remove it

`./setup.sh --uninstall` removes `.tools/`, `.venv-mv/` (only one it made) and the skill links and guides it put in this
clone. It deletes only what it recorded as its own, inside the clone, and follows no link out of it. It keeps `videos/`, `.env` and
skills of your own, and lists what it left outside: the fonts it added, links made by
`--skills user`, and the caches of uv, npm and HyperFrames. Add `--dry-run` to look first. Then delete the folder.
