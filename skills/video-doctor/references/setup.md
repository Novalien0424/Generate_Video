# Setup in detail

The short version is in the [README](../../../README.md#start). This page says what `./setup.sh` does, what each extra
adds, how the free and paid voices are chosen, and what to do when something fails.

Contents: What setup.sh does · Extras · Platforms · Slow networks and mirrors · Skills: what is linked, how to
update · Voices and keys · Without a key, step by step · Troubleshooting · Codex · The older installers · Remove it

## What setup.sh does

It is plain bash, runs on a Mac with nothing installed, asks for no password and can be run again at any time: what
is already there is kept.

1. **Tools.** Uses your own `uv`, Node 22 or newer and FFmpeg when they are good enough. What is missing comes from
   conda-forge through micromamba (one checksummed binary) into `.tools/`; no Homebrew needed.
2. **Python.** Creates `.venv-mv` (Python 3.12) with the packages of `requirements/`, at the versions in
   `requirements/lock.txt`. An environment that is already there is never replaced; packages are only added to it.
3. **Picture engine.** Fetches the pinned HyperFrames version and a headless Chrome, unless they are cached.
4. **Fonts.** Noto Sans CJK TC and JetBrains Mono into your own font folder (66 MB; `--no-fonts` skips them).
5. **Skills.** Links the skills of this repository so Claude Code finds them, and copies the engine's own guide.

It ends with a table of what you have. `./setup.sh --check` prints that table at any time and changes nothing;
its exit code is 1 only when something your chosen set cannot work without is missing. `--dry-run` says what an
install would do. `./setup.sh --smoke` makes a ten-second sample film: voice, timing, picture, mix, checks.

What it fetches is pinned: exact versions of uv, Node, FFmpeg, micromamba and HyperFrames, a lock file for Python, a
commit for the Remotion guides.

Outside the clone it writes only the fonts and the usual folders of the tools it runs: uv (`~/.local/share/uv`,
`~/.cache/uv`), npm (`~/.npm`) and HyperFrames (`~/.hyperframes`, `~/.cache/hyperframes`). It does not touch your
shell profile, so start work with `./start.sh`, which puts the tools on `PATH` for that session.
`./start.sh --run COMMAND` runs one command the same way.

## Extras

`./setup.sh --with speech,manim` adds them; the choice is remembered for later runs and for `--check`.

| Extra | Adds | Needs |
|---|---|---|
| `speech` | word timing by WhisperX, lyric alignment, measured voice checks | about 1 GB on a Mac, several GB on Linux; models on first use; no Intel Macs |
| `manim` | math and science scenes | a C compiler and cairo: `xcode-select --install`, `brew install cairo pango pkg-config`; formulas need LaTeX: `brew install --cask basictex` |
| `music` | beats and sections of a song, vocals out of a finished song | the separation model is about 640 MB on first use |
| `kokoro` | offline neural voices | about 350 MB of model on first use: `./start.sh --run npx -y hyperframes@VERSION tts "Hello" -o /tmp/hello.wav` (`VERSION`: the one `--check` shows) |
| `remotion` | the Remotion guides, for React-made scenes | |
| `blender` | checks for Blender, for 3D shots | `brew install --cask blender` |
| `upscale` | checks for Real-ESRGAN | `bash skills/video-doctor/scripts/install-extras.sh --no-models` (macOS, asks for your password) |
| `publish` | checks what a page on your own server needs | a server you reach by ssh |

## Platforms

- **macOS on Apple Silicon**: written for it and tested on it.
- **macOS on Intel**: the default set should work; `speech` does not (PyTorch 2.8 has no build for it).
- **Linux (x86_64, arm64)**: the default set resolves but has not been tested end to end. There is no offline voice
  without the `kokoro` extra, and `mac-fleet`, the Keychain look-ups and `install-extras.sh` are macOS only.
- **Windows**: use WSL2 (`wsl --install`), then follow the Linux route inside Ubuntu.

## Slow networks and mirrors

Nothing here names a mirror. `setup.sh` honours the variables you may already have:

| For | Variable |
|---|---|
| Python packages | `UV_DEFAULT_INDEX` (also `UV_INDEX_URL`, `PIP_INDEX_URL`) |
| Python itself | `UV_PYTHON_INSTALL_MIRROR` |
| Node packages | `npm_config_registry` |
| uv, Node, FFmpeg | `CONDA_CHANNEL_ALIAS` |

A download that stops half-way is not kept: run `./setup.sh` again.

## Skills: what is linked, how to update

`./setup.sh` makes links in `.claude/skills/` inside this clone, pointing at `skills/`. Claude Code finds them when it
is started in this folder, and `git pull` updates them. The HyperFrames guide is a copy; delete
`.claude/skills/hyperframes*` and run `./setup.sh` again after the engine version changes.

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

Run `./setup.sh --check` first: every WARN and FAIL line carries its fix. Logs of a failed install are in
`.tools/logs/`.

| You see | Do |
|---|---|
| `git` asks for the command line tools | accept, or run `xcode-select --install`; or download the repository as a ZIP |
| `node … is too old` | nothing: `setup.sh` puts a newer one in `.tools/` and leaves yours |
| `command not found: npx` or `ffmpeg` in a session | start it with `./start.sh`, not `claude` |
| `python environment broken` | its Python does not run (moved, or removed by a cleanup): `mv .venv-mv .venv-mv.broken && ./setup.sh`, then delete the old folder |
| WhisperX or torchaudio does not load, `uv pip check` complains | something upgraded torch: `uv pip install --python .venv-mv/bin/python "torch==2.8.*" "torchaudio==2.8.*"`. Tools that want a newer torch get their own environment (`uv tool install`) |
| `ld: tapi error … unknown architecture` while Manim installs | Xcode is older than macOS: update it, then `sudo xcode-select --switch /Applications/Xcode.app` |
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

Delete the clone: `.tools/`, `.venv-mv/` and the project skill links go with it. Links made by `--skills user` are in
`~/.claude/skills`; the fonts are in `~/Library/Fonts` (`~/.local/share/fonts` on Linux).
