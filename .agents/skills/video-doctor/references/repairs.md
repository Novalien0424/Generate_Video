# Local repair cases

- `ld: tapi error` usually means Xcode/SDK mismatch: inspect `xcode-select -p` and installed
  versions. Report any privileged step that requires the owner.
- If macOS `say` produces an empty take or FFprobe reports duration `N/A`, try one phrase
  with the selected voice in a fresh scratch directory and probe the AIFF. A sandboxed
  speech service produced empty audio here even though the executable was present.
  Retry the sample with access to the Mac’s offline speech service before rebuilding the
  environment or rerunning the batch. `say -v '?'` lists installed voices. Edge TTS is online.
- If the chosen HyperFrames offline voice requires `kokoro_onnx`, install it with
  `uv pip install --python .venv-mv/bin/python kokoro-onnx` and check the torch pins.
- If the installed transcription path calls `whisper-cli`, check it (`brew install whisper-cpp`). Its doctor's
  "Docker running" check only matters for Docker renders; Docker here is OrbStack.
- For burned captions, probe the default FFmpeg subtitles filter and the separately installed
  `ffmpeg-full` fallback that `compose.py` uses. Manim formulas need TeX plus the packages
  used by the project's template. Chinese text needs Noto Sans CJK TC or PingFang TC. Use a
  ctex template for Chinese TeX.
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
