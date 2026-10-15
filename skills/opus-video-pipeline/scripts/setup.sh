#!/usr/bin/env bash
# opus-video-pipeline setup — run from the root of the repo/folder where you'll make videos.
#
#   bash .claude/skills/opus-video-pipeline/scripts/setup.sh [--engine hyperframes|remotion|both]
#        [--lyrics] [--stems] [--tts] [--manim] [--global]
#
#   --engine   which render engine skills to install (default: hyperframes)
#   --lyrics   WhisperX for lyric/narration word timing (large download; CPU on Mac is fine but slow)
#   --stems    audio-separator (only needed if Suno stems are unavailable)
#   --tts      edge-tts (free online zh-TW voices) + kokoro-onnx (offline Kokoro for HyperFrames tts);
#              macOS `say` needs nothing
#   --manim    Manim Community Edition for math/science scenes (macOS: brew install cairo pango pkg-config;
#              formulas need LaTeX: brew install --cask basictex)
#   --global   install agent skills to ~/.claude/skills instead of this project
#
# Everything installed here is free and runs locally; nothing needs an API key.
#
# Safe to re-run. Python packages go into ./.venv-mv (never the system Python).
set -euo pipefail

ENGINE="hyperframes"; LYRICS=0; STEMS=0; TTS=0; MANIM=0; SCOPE=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --engine) ENGINE="$2"; shift 2 ;;
    --lyrics) LYRICS=1; shift ;;
    --stems)  STEMS=1; shift ;;
    --tts)    TTS=1; shift ;;
    --manim)  MANIM=1; shift ;;
    --global) SCOPE=(-g); shift ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
done

ok()   { printf '  \033[32m✓\033[0m %s\n' "$*"; }
warn() { printf '  \033[33m!\033[0m %s\n' "$*"; }
die()  { printf '  \033[31m✗\033[0m %s\n' "$*"; exit 1; }

echo "== preflight"
command -v ffmpeg  >/dev/null || die "ffmpeg not found (macOS: brew install ffmpeg)"
command -v ffprobe >/dev/null || die "ffprobe not found (ships with ffmpeg)"
ok "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')"
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q " subtitles "; then ok "ffmpeg has libass (subtitle burn-in)"
else warn "ffmpeg lacks libass: --subs-mode burn will fail (soft subs still work). brew reinstall ffmpeg"; fi

command -v node >/dev/null || die "Node.js not found (need ≥22 for HyperFrames, ≥18 for Remotion)"
NODE_MAJOR=$(node -p 'process.versions.node.split(".")[0]')
if [[ "$ENGINE" != "remotion" && "$NODE_MAJOR" -lt 22 ]]; then die "HyperFrames needs Node ≥22 (found $(node -v))"; fi
ok "node $(node -v)"

PY=$(command -v python3 || true); [[ -n "$PY" ]] || die "python3 not found"
"$PY" - <<'EOF' || die "python ≥3.10 required"
import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)
EOF
ok "python $("$PY" -c 'import platform;print(platform.python_version())')"

echo "== python env (.venv-mv)"
if command -v uv >/dev/null; then
  [[ -d .venv-mv ]] || uv venv -q .venv-mv
  PIP=(uv pip install -q --python .venv-mv/bin/python)
else
  [[ -d .venv-mv ]] || "$PY" -m venv .venv-mv
  PIP=(.venv-mv/bin/python -m pip install -q)
fi
"${PIP[@]}" librosa numpy scipy soundfile
ok "librosa / numpy / scipy / soundfile"
if [[ $LYRICS -eq 1 ]]; then "${PIP[@]}" whisperx && ok "whisperx (models download on first use)"; fi
if [[ $STEMS  -eq 1 ]]; then
  # Own env: audio-separator wants torch>=2.13 on Apple Silicon, WhisperX pins torch~=2.8.
  # prep_audio.py runs it as a CLI, so a uv tool on PATH (~/.local/bin) is all it needs.
  SEP_EXTRA=cpu; command -v nvidia-smi >/dev/null && SEP_EXTRA=gpu
  if command -v uv >/dev/null; then uv tool install -q "audio-separator[$SEP_EXTRA]" --with audioread || uv tool upgrade -q audio-separator
  else "${PIP[@]}" "audio-separator[$SEP_EXTRA]" audioread; fi
  ok "audio-separator"
fi
if [[ $TTS -eq 1 ]]; then
  "${PIP[@]}" edge-tts && ok "edge-tts (free online voices; macOS say works offline)"
  # HyperFrames `tts` imports kokoro_onnx from HYPERFRAMES_PYTHON (this venv); doctor.sh checks it
  "${PIP[@]}" kokoro-onnx && ok "kokoro-onnx (offline Kokoro voices; model downloads on first use)"
fi
if [[ $MANIM -eq 1 ]]; then "${PIP[@]}" "manim==0.22.0" && ok "manim 0.22.0 (needs cairo/pango; LaTeX for MathTex)" || warn "manim install failed — macOS: brew install cairo pango pkg-config, then re-run"; fi

echo "== agent skills (${SCOPE[*]:-project scope})"
if [[ "$ENGINE" == "hyperframes" || "$ENGINE" == "both" ]]; then
  # Only the dependency closure of music-to-video + faceless-explainer (skips ~19 registry-block skills:
  # every installed skill's description sits in context each session and spends subscription usage).
  HF_SKILLS=(hyperframes hyperframes-core hyperframes-cli hyperframes-creative hyperframes-animation hyperframes-audio
             hyperframes-keyframes hyperframes-registry hyperframes-studio media-use music-to-video faceless-explainer
             general-video motion-graphics embedded-captions slideshow figma pr-to-video product-launch-video
             remotion-to-hyperframes talking-head-recut)
  args=(); for s in "${HF_SKILLS[@]}"; do args+=(--skill "$s"); done
  npx -y skills add heygen-com/hyperframes "${args[@]}" -a claude-code -y --full-depth ${SCOPE[@]+"${SCOPE[@]}"}
  ok "HyperFrames skills (${#HF_SKILLS[@]}: music-to-video, faceless-explainer + dependencies)"
  if npx -y hyperframes doctor --json 2>/dev/null | grep -q '"ok": *true'; then ok "hyperframes doctor: ok"
  else warn "hyperframes doctor reported issues — run: npx hyperframes doctor"; fi
fi
if [[ "$ENGINE" == "remotion" || "$ENGINE" == "both" ]]; then
  npx -y skills add remotion-dev/skills --skill '*' -a claude-code -y ${SCOPE[@]+"${SCOPE[@]}"}
  ok "Remotion agent skills"
  ok "Remotion licence: free for personal use (individuals / companies ≤3 people)"
fi

echo
echo "== zero-extra-cost check"
bash "$(dirname "$0")/cost_guard.sh" || true
echo
echo "Done. Start Claude Code with:  bash $(dirname "$0")/safe-claude.sh"
echo "Run pipeline scripts with:    .venv-mv/bin/python <skill>/scripts/<script>.py"
