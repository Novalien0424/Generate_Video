---
name: video-doctor
description: Diagnose and repair video dependencies after failures, missing tools or upgrades. Preserve project engine pins and the shared Python/torch environment.
---

# Video doctor

Run from the repository root. Diagnose the failed component first; a full health request can
use all checks below. Do not run the legacy `doctor.sh`: it requires Claude skills and checks
Claude billing. Do not infer Codex billing from environment keys or require Claude `/status`.
For Codex harness health, run `.venv-mv/bin/python skills/codex-harness/setup.py check`;
`install` restores the locked engine references. See its `--help` before changing components.

```bash
.venv-mv/bin/python --version
uv pip check --python .venv-mv/bin/python
ffmpeg -version
ffprobe -version
node --version
```

For the failing Python path, test only relevant imports: `numpy`, `scipy`, `soundfile`,
`librosa`, `edge_tts`, `whisperx`, `torch`, `torchaudio`, `manim`, `kokoro_onnx`.
Use `HYPERFRAMES_PYTHON=<absolute repo>/.venv-mv/bin/python` with the project's pinned
HyperFrames CLI `doctor`; the version is in its `package.json`. A missing optional engine
or skill is not a failure for another engine. Check Codex skills in `.agents/skills/` and
the session's installed skill catalog, not `~/.claude/skills`.
Production does not auto-upgrade CLI pins or global skills. For a requested upgrade, compare
the installed guidance with the target CLI, then check and render a representative sample;
validation alone does not establish visual compatibility.

Repair the cause, then rerun the failed check:

- The shared environment is Python 3.12, torch/torchaudio 2.8.*, torchvision 0.23.*.
  Isolate audio-separator instead of upgrading this environment's torch.
- `ld: tapi error` usually means Xcode/SDK mismatch: inspect `xcode-select -p` and installed
  versions. Give the user the exact sudo command if a privileged repair is necessary.
- `say -v '?'` lists offline voices; Meijia is the zh-TW choice. Edge TTS requires network.
  Missing `kokoro_onnx` (HyperFrames offline TTS): `uv pip install --python .venv-mv/bin/python
  kokoro-onnx`; it adds only small deps and leaves torch alone.
- HyperFrames transcription needs `whisper-cli` (`brew install whisper-cpp`). Its doctor's
  "Docker running" check only matters for Docker renders; Docker here is OrbStack.
- Missing libass affects burned subtitles, not caption-free output. Manim formulas need LaTeX;
  Chinese text needs Noto Sans CJK TC/PingFang TC; use a ctex template for Chinese TeX.
- Never run the legacy `setup.sh` blindly: it targets Claude and its fallback stem installer
  can mix incompatible torch dependencies. Install only the missing dependency/environment.
- For Blender bundle signature failures, avoid writing `.pyc` into `Blender.app`:
  use `PYTHONDONTWRITEBYTECODE=1` or `sys.dont_write_bytecode = True` in Blender scripts.
  Use `--python-exit-code 1` before `-P` so a script exception cannot look like success.
  MPFB's extension and system asset pack are separate installs. After app recovery, check
  external image paths in saved characters; importing the add-on does not restore textures.
- LibreOffice 26.8 headless PDF exports on this Mac can lose all CJK glyphs despite installed
  fonts. Set a command-scoped `FONTCONFIG_FILE` that includes `/opt/homebrew/etc/fonts/fonts.conf`;
  alias a missing `Noto Sans TC` family to installed `Noto Sans CJK TC`. Use a separate
  `-env:UserInstallation=file:///tmp/<project>-lo` profile, inspect `pdffonts` and rendered pages.
  This fixed all seven course decks without changing source PPTX files or global settings;
  font substitution still requires layout review before production.

When requested, smoke-test a short synthetic local clip in a temporary directory using the
shared `narrate.py` → engine → `compose.py` → `verify.py`; inspect output before cleanup.
Report actual passes/failures and any untested component. No full film render is needed.
