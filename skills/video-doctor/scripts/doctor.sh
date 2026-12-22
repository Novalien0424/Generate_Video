#!/usr/bin/env bash
# Health check for the Opus video pipeline toolchain on this Mac.
#   bash skills/video-doctor/scripts/doctor.sh [--smoke]      (from the repository root)
#   --smoke   also run a 2-scene end-to-end explainer (say → manim → compose → verify), offline
# Exit 1 if a required piece is broken; optional pieces only WARN.
set -uo pipefail

VIDEO_HOME="${VIDEO_HOME:-$HOME/Projects/Generate_Video}"
PY="$VIDEO_HOME/.venv-mv/bin/python"
SK="$(cd "$(dirname "$0")/../../opus-video-pipeline/scripts" && pwd)"  # the copy beside this skill
SDK_FIX="/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"
SMOKE=0; [[ "${1:-}" == "--smoke" ]] && SMOKE=1
fail=0
P() { printf '  \033[32m ok \033[0m %s\n' "$*"; }
W() { printf '  \033[33mWARN\033[0m %s\n' "$*"; }
F() { printf '  \033[31mFAIL\033[0m %s\n' "$*"; fail=1; }

echo "== cost guard"
bash "$SK/cost_guard.sh" | grep -E "FAIL|WARN|RESULT" | sed 's/^/  /'
[[ ${PIPESTATUS[0]} -eq 0 ]] || fail=1

echo "== python env ($PY)"
if [[ -x "$PY" ]]; then
  P "$("$PY" --version)"
  for m in librosa numpy scipy soundfile whisperx faster_whisper torchaudio edge_tts manim kokoro_onnx transformers torch \
           jieba fontTools PIL yaml; do
    "$PY" -W ignore -c "import $m" 2>/dev/null && P "$m" || F "$m import failed — re-run setup.sh"
  done
  [[ -x "$(dirname "$PY")/edge-tts" ]] && P "edge-tts CLI" || F "edge-tts CLI missing in venv"
  # WhisperX pins torch~=2.8; anything that upgrades torch in this venv breaks torchaudio
  uv pip check --python "$PY" >/dev/null 2>&1 && P "venv dependencies consistent" \
    || F "venv conflicts — uv pip check --python $PY (WhisperX needs torch/torchaudio 2.8.*, torchvision 0.23.*)"
else
  F "venv missing — cd $VIDEO_HOME && uv venv --python 3.12 .venv-mv && bash $SK/setup.sh --engine both --tts --manim --lyrics --stems --global"
fi
if command -v audio-separator >/dev/null; then
  [[ -f "${AUDIO_SEPARATOR_MODEL_DIR:-$HOME/.cache/audio-separator-models}/model_bs_roformer_ep_317_sdr_12.9755.ckpt" ]] \
    && P "audio-separator (uv tool) + default model" || W "audio-separator default model not cached — install-extras.sh fetches it"
else
  W "audio-separator missing (only needed without Suno stems) — uv tool install 'audio-separator[cpu]' --with audioread"
fi
if command -v mlx_whisper >/dev/null; then
  compgen -G "${HF_HUB_CACHE:-${HF_HOME:-$HOME/.cache/huggingface}/hub}/models--mlx-community--whisper-large-v3-mlx/snapshots/*/weights.*" >/dev/null \
    && P "mlx-whisper (uv tool) + large-v3: voice_qa.py ASR on the GPU" || W "mlx-whisper large-v3 not cached — voice_qa.py ASR runs on the CPU (hf download mlx-community/whisper-large-v3-mlx)"
else
  W "mlx-whisper missing — voice_qa.py ASR runs on the CPU (uv tool install mlx-whisper)"
fi

echo "== system tools"
command -v ffmpeg >/dev/null && P "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')" || F "ffmpeg missing (brew install ffmpeg)"
if ffmpeg -hide_banner -filters 2>/dev/null | grep " subtitles " >/dev/null; then P "ffmpeg libass"
elif /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -hide_banner -filters 2>/dev/null | grep " subtitles " >/dev/null; then P "ffmpeg-full libass (compose.py uses it to burn captions; default ffmpeg has none)"
else W "no ffmpeg with libass — burned subtitles unavailable (brew install ffmpeg-full); soft subs work"; fi
command -v whisper-cli >/dev/null && P "whisper-cpp" || W "whisper-cpp missing (brew install whisper-cpp)"
command -v latex >/dev/null && P "LaTeX" || W "LaTeX missing — Manim MathTex unavailable (brew install --cask basictex)"
# The fonts the films and scripts name (install-extras.sh installs them as Homebrew casks into ~/Library/Fonts)
for f in "Noto Sans CJK TC:NotoSansCJKtc-Regular" "Inter:Inter-Regular" "JetBrains Mono:JetBrainsMono-Regular"; do
  if compgen -G "$HOME/Library/Fonts/${f#*:}.*" >/dev/null || compgen -G "/Library/Fonts/${f#*:}.*" >/dev/null; then P "font ${f%%:*}"
  else W "font ${f%%:*} missing — bash skills/video-doctor/scripts/install-extras.sh (or brew install --cask the font)"; fi
done
say -v '?' 2>/dev/null | grep -c '^Meijia' >/dev/null && P "say voice Meijia (zh-TW)" || W "Meijia voice missing (System Settings → Accessibility → Spoken Content)"
tmpc=$(mktemp -d)
if printf 'int main(void){return 0;}' | cc -x c - -o "$tmpc/a" 2>/dev/null; then P "C toolchain links"
elif printf 'int main(void){return 0;}' | SDKROOT="$SDK_FIX" cc -x c - -o "$tmpc/a" 2>/dev/null; then W "linker/SDK mismatch — Xcode is out of sync with macOS: update Xcode, then sudo xcode-select --switch /Applications/Xcode.app (stopgap: SDKROOT=$SDK_FIX)"
else F "C toolchain cannot link (xcode-select --install)"; fi
rm -rf "$tmpc"

echo "== HyperFrames"
if HYPERFRAMES_PYTHON="$PY" npx -y hyperframes doctor 2>&1 | grep -c "All checks passed" >/dev/null; then P "hyperframes doctor: all checks passed"
else W "hyperframes doctor reported issues — run: HYPERFRAMES_PYTHON=$PY npx hyperframes doctor"; fi
for s in opus-video-pipeline hyperframes music-to-video faceless-explainer remotion-best-practices; do
  [[ -f "$HOME/.claude/skills/$s/SKILL.md" ]] && P "skill $s" || F "skill $s missing"
done

echo "== de-AI script pass"
# speak-human-tw syncs from claude.ai (as a skill, or as a plugin under plugins/synced/<id>/); humanizer is a directory plugin.
if compgen -G "$HOME/.claude/skills/synced/*/speak-human-tw/SKILL.md" >/dev/null || [[ -f "$HOME/.claude/skills/speak-human-tw/SKILL.md" ]] \
   || compgen -G "$HOME/.claude/plugins/synced/*/speak-human-tw" >/dev/null; then
  P "skill speak-human-tw (Traditional Chinese)"
else W "speak-human-tw missing — enable it on claude.ai (Settings → Capabilities → Skills)"; fi
if compgen -G "$HOME/.claude/plugins/cache/*/humanizer*/*/SKILL.md" >/dev/null; then P "plugin humanizer (English)"
else W "humanizer missing — run: claude plugin install humanizer-blader@anthropic-plugin-directory"; fi

if [[ $SMOKE -eq 1 && $fail -eq 0 ]]; then
  echo "== smoke test (offline)"
  T=$(mktemp -d "${TMPDIR:-/tmp}/video-smoke.XXXX"); mkdir -p "$T/work" "$T/renders"
  cat > "$T/SCRIPT.md" <<'EOF'
# Smoke
## S01 | 開場
NARRATION:
天空看起來是藍色的，因為藍光比紅光更容易被空氣分子散射。
## S02 | Close
NARRATION:
That is why a clear sky looks blue.
EOF
  cat > "$T/scenes.py" <<'EOF'
import json
from manim import *
SP = {s["id"]: s["span_sec"] for s in json.load(open("work/scenes.json"))["scenes"]}
def hold(sc, i):
    r = SP[i] - sc.renderer.time
    if r > 1 / 30: sc.wait(r)
class S01(Scene):
    def construct(self):
        self.play(Write(Text("為什麼天空是藍的？", font="PingFang TC")), run_time=1.5); hold(self, "S01")
class S02(Scene):
    def construct(self):
        self.play(Create(Circle(color=BLUE).set_fill(BLUE, 0.8)), run_time=1.5); hold(self, "S02")
EOF
  (
    cd "$T" || exit 1
    "$PY" -W ignore "$SK/narrate.py" --script SCRIPT.md --work work --engine say >/dev/null 2>&1 || { echo "  narrate failed"; exit 1; }
    "$(dirname "$PY")/manim" -ql --fps 30 --media_dir work/manim scenes.py S01 S02 >/dev/null 2>&1 || { echo "  manim failed"; exit 1; }
    for s in S01 S02; do echo "file '$PWD/$(find work/manim -name "$s.mp4" | head -1)'"; done > work/concat.txt
    ffmpeg -v error -y -f concat -safe 0 -i work/concat.txt -c copy renders/raw.mp4 || exit 1
    "$PY" -W ignore "$SK/compose.py" --video renders/raw.mp4 --voice work/narration.wav --out renders/final.mp4 \
      --subs work/captions.srt --subs-mode soft >/dev/null 2>&1 || { echo "  compose failed"; exit 1; }
    "$PY" -W ignore "$SK/verify.py" --final renders/final.mp4 2>&1 | grep -E "PASS|FAIL|WARN" | sed 's/^\[verify\]/ /'
    exit "${PIPESTATUS[0]}"
  ) && P "smoke test passed → $T/renders/final.mp4" || F "smoke test failed — inspect $T"
fi

echo
[[ $fail -eq 0 ]] && { echo "RESULT: OK"; exit 0; } || { echo "RESULT: FAIL"; exit 1; }
