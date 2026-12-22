---
name: video-doctor
description: Health check for the local video toolchain behind opus-video-pipeline — Python venv, edge-tts, Manim, WhisperX, HyperFrames, Remotion skills, FFmpeg, cost guard — with an optional offline end-to-end smoke render. Use when a video pipeline step fails (narrate/compose/verify, manim, hyperframes render, pip build errors like "tapi error"), after upgrading tools or macOS/Xcode, or when asked to check, repair or re-install the video setup.
---

# Video doctor

Run the check and read every FAIL/WARN line:

```bash
VIDEO_HOME="${VIDEO_HOME:-$HOME/Projects/Generate_Video}"        # set once; the fixes below use it
bash "$VIDEO_HOME/skills/video-doctor/scripts/doctor.sh"           # checks only (~30 s)
bash "$VIDEO_HOME/skills/video-doctor/scripts/doctor.sh" --smoke   # + 2-scene say→manim→compose→verify render
```

Shell state does not carry between tool calls: repeat the first line in each call. Run these repository
copies, not the older ones installed under `~/.claude/skills`.

## Fixes

| Symptom | Fix |
|---|---|
| Python package import FAIL | `cd $VIDEO_HOME && bash $VIDEO_HOME/skills/opus-video-pipeline/scripts/setup.sh --engine both --tts --manim --lyrics --stems --global` (safe to re-run) |
| only `kokoro_onnx` import FAIL | `uv pip install --python $VIDEO_HOME/.venv-mv/bin/python kokoro-onnx` (additive; leaves torch alone). `setup.sh --tts` installs it on fresh setups |
| `ld: tapi error … unknown architecture` during a native build | Xcode is older than macOS: the user updates Xcode and runs `sudo xcode-select --switch /Applications/Xcode.app`; stopgap: prefix the install with the `SDKROOT=…` the doctor prints in its WARN line |
| venv conflicts (`uv pip check` fails, torchaudio won't load) | WhisperX needs torch/torchaudio 2.8.*: `uv pip install --python $VIDEO_HOME/.venv-mv/bin/python "torch==2.8.*" "torchaudio==2.8.*" "torchvision==0.23.*"`; put tools that need newer torch in their own env |
| venv missing | `uv venv --python 3.12 .venv-mv` first; Python 3.13+ lacks wheels for torch/whisperx/manim deps |
| Skill missing | same setup command; it reinstalls HyperFrames and Remotion skills into `~/.claude/skills` |
| hyperframes doctor issues | `HYPERFRAMES_PYTHON=$VIDEO_HOME/.venv-mv/bin/python npx hyperframes doctor` and follow its hints; choose local/offline options only. `whisper-cpp` missing → `brew install whisper-cpp`. `Docker running` ✗ only matters for Docker renders; Docker here is OrbStack: `open -a OrbStack` |
| cost guard FAIL | an Anthropic API key or routing variable is set; relaunch Claude Code with `bash $VIDEO_HOME/skills/opus-video-pipeline/scripts/safe-claude.sh` (add `--with-audio-keys` only for a final-audio session) |
| LaTeX packages / libass / whisper-cpp / OCR / local AI tools (parakeet-mlx, upscaler) missing | the user runs `brew install --cask basictex` (if `/Library/TeX/texbin/tlmgr` is absent), then `bash $VIDEO_HOME/skills/video-doctor/scripts/install-extras.sh` (needs their password; `--help` for options). Neither prompts reliably inside a `!` command: have them use a separate Terminal |
| font Noto Sans CJK TC / Inter / JetBrains Mono missing | the same `install-extras.sh` (fonts step, no sudo), or `brew install --cask font-noto-sans-cjk-tc font-inter font-jetbrains-mono` |
| Meijia Enhanced voice | manual: System Settings → Accessibility → Spoken Content → Manage Voices |

Installs that need sudo or a password are the user's to run in their own Terminal window (a `!` command
cannot show the password prompt reliably): give them the exact command.
After a fix, re-run the doctor and report the final RESULT line.
