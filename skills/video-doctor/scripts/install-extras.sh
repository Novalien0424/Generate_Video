#!/usr/bin/env bash
# One-shot installer for every free/local tool the video skills can use on this Mac, including the
# steps that need sudo. Run it as yourself (NOT with sudo); it asks for your password once.
#
#   bash ~/.claude/skills/video-doctor/scripts/install-extras.sh [--no-models] [--no-acestep] [--switch-clt]
#
#   (default)     TeX for Manim (sudo) · ffmpeg-full (libass) · OCR/audio/media CLIs · fonts ·
#                 local AI tools (Parakeet ASR, FLUX image gen, upscaler, scene/silence cutters) ·
#                 model pre-downloads (~25 GB) · settings · verification
#   --no-models   skip model pre-downloads (they then happen on first use, mid-session)
#   --no-acestep  skip ACE-Step 1.5 (local song demos; own uv env + ~11.5 GB of weights)
#   --switch-clt  sudo xcode-select --switch to the Command Line Tools: fixes native builds
#                 ("ld: tapi error") but xcodebuild/iOS then need DEVELOPER_DIR. Prefer updating
#                 Xcode to 27 from the App Store.
#
# Paid/hosted providers (HeyGen, ElevenLabs, Gemini/Lyria, cloud render) are deliberately absent.
# Safe to re-run: steps are idempotent, downloads are checksum-verified, a failed step only warns.
set -uo pipefail

MODELS=1; ACESTEP=1; SWITCH_CLT=0
for a in "$@"; do
  case "$a" in
    --no-models)  MODELS=0 ;;
    --no-acestep) ACESTEP=0 ;;
    --switch-clt) SWITCH_CLT=1 ;;
    -h|--help)    sed -n '2,17p' "$0"; exit 0 ;;
    *) echo "unknown option: $a"; exit 2 ;;
  esac
done

VIDEO_HOME="${VIDEO_HOME:-$HOME/Projects/Generate_Video}"
VENV_BIN="$VIDEO_HOME/.venv-mv/bin"
PY="$VENV_BIN/python"
TEXBIN=/Library/TeX/texbin
SDK_FIX=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk
LOCAL_BIN="$HOME/.local/bin"
LOCAL_SHARE="$HOME/.local/share"
HF_CACHE_ROOT="$HOME/.cache/hyperframes"
SEP_MODELS="$HOME/.cache/audio-separator-models"
SETTINGS="$HOME/.claude/settings.json"
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/video-extras.XXXX")"
warned=0

step() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok()   { printf '  \033[32m ok \033[0m %s\n' "$*"; }
warn() { printf '  \033[33mWARN\033[0m %s\n' "$*"; warned=1; }
die()  { printf '  \033[31mFAIL\033[0m %s\n' "$*"; exit 1; }

sha_of() { shasum -a 256 "$1" 2>/dev/null | cut -c1-64; }
# fetch_verified <label> <url> <dest> <sha256>: skip if already correct, else download + verify
fetch_verified() {
  local label="$1" url="$2" dest="$3" sha="$4"
  if [[ -f "$dest" && "$(sha_of "$dest")" == "$sha" ]]; then ok "$label (cached)"; return 0; fi
  mkdir -p "$(dirname "$dest")"
  if curl -fsSL --retry 3 -o "$dest.part" "$url" && [[ "$(sha_of "$dest.part")" == "$sha" ]]; then
    mv "$dest.part" "$dest"; ok "$label"
  else rm -f "$dest.part"; warn "$label download/checksum failed ($url)"; fi
}
# hf_prefetch <label> <repo>: pull a Hugging Face repo into the shared HF cache
hf_prefetch() {
  local log; log="$WORK/hf-$(echo "$2" | tr '/' '_').log"
  "$PY" -W ignore -c "from huggingface_hub import snapshot_download; snapshot_download('$2')" >"$log" 2>&1 \
    && ok "$1" || warn "$1 failed — see $log"
}
# link_bin <target>: expose a venv console script on PATH via ~/.local/bin
link_bin() { mkdir -p "$LOCAL_BIN"; ln -sf "$1" "$LOCAL_BIN/$(basename "$1")"; }

# ---------------------------------------------------------------------------------------------
step "preflight"
[[ "$(uname)" == "Darwin" && "$(uname -m)" == "arm64" ]] || die "Apple Silicon macOS only"
[[ $EUID -ne 0 ]] || die "run as yourself, not with sudo (Homebrew refuses root); the script calls sudo itself"
command -v brew >/dev/null || die "Homebrew missing"
command -v uv >/dev/null || die "uv missing (brew install uv)"
[[ -x "$PY" ]] || die "pipeline venv missing at $PY — run setup.sh first (see video-doctor SKILL.md)"
[[ -x "$TEXBIN/tlmgr" ]] || die "BasicTeX missing — brew install --cask basictex"
ok "macOS $(sw_vers -productVersion), brew, uv, venv, BasicTeX"
FREE_GB=$(df -g "$HOME" | awk 'NR==2 {print $4}')
NEED_GB=$(( 30 + ACESTEP * 12 ))
[[ $FREE_GB -ge $NEED_GB ]] && ok "${FREE_GB} GB free" || warn "only ${FREE_GB} GB free; this run wants ~${NEED_GB} GB"

echo "  sudo is needed for: TeX packages; Rosetta (only if the upscaler needs it)$([[ $SWITCH_CLT -eq 1 ]] && echo "; xcode-select")"
sudo -v || die "sudo authentication failed"
# keep the sudo timestamp fresh while long downloads run; stops when this script exits
( while kill -0 $$ 2>/dev/null; do sudo -n true; sleep 50; done ) 2>/dev/null &

# ---------------------------------------------------------------------------------------------
step "1/8 TeX packages for Manim (sudo tlmgr)"
# Manim's documented BasicTeX set, plus ctex/xeCJK so Tex/MathTex can contain Chinese
# (TexTemplateLibrary.ctex, compiled with xelatex).
TEX_PKGS="standalone preview doublestroke relsize fundus-calligra wasysym physics dvisvgm jknapltx
          wasy cm-super babel-english gnu-freefont mathastext cbfonts-fd fontspec
          ctex xecjk zhnumber fandol"
sudo "$TEXBIN/tlmgr" update --self >/dev/null 2>&1 && ok "tlmgr updated" || warn "tlmgr self-update failed (continuing)"
# shellcheck disable=SC2086
if sudo "$TEXBIN/tlmgr" install $TEX_PKGS >"$WORK/tlmgr.log" 2>&1; then ok "TeX packages installed"
else warn "tlmgr install reported errors — see $WORK/tlmgr.log"; fi
export PATH="$TEXBIN:$PATH"

# ---------------------------------------------------------------------------------------------
step "2/8 compiler toolchain"
if [[ $SWITCH_CLT -eq 1 ]]; then
  sudo xcode-select --switch /Library/Developer/CommandLineTools && ok "xcode-select → $(xcode-select -p)"
  echo "  iOS/Xcode builds now need: DEVELOPER_DIR=/Applications/Xcode-26.5.0.app/Contents/Developer xcodebuild …"
fi
if printf 'int main(void){return 0;}' | cc -x c - -o "$WORK/a.out" 2>/dev/null; then
  ok "C toolchain links"
elif [[ -d "$SDK_FIX" ]] && printf 'int main(void){return 0;}' | SDKROOT="$SDK_FIX" cc -x c - -o "$WORK/a.out" 2>/dev/null; then
  export SDKROOT="$SDK_FIX"
  warn "linker/SDK mismatch (Xcode vs macOS $(sw_vers -productVersion) SDK) — using SDKROOT=$SDK_FIX for this run. Lasting fix: update Xcode to 27."
else
  warn "C toolchain cannot link — native Python packages may fail to build (xcode-select --install)"
fi

# ---------------------------------------------------------------------------------------------
step "3/8 Homebrew tools"
# ffmpeg-full     libass (burned subtitles), rubberband, soxr, vidstab, zimg; keg-only (step 6 → PATH)
# tesseract-lang  OCR incl. chi_tra: lets Claude read rendered frames and check on-screen text
# espeak-ng       phonemizer Kokoro needs for non-English voices (zh, ja, …)
# whisper-cpp     whisper-cli for `hyperframes transcribe` (doctor.sh and hyperframes doctor check it)
# sox mediainfo imagemagick fd gifski  audio inspection, media metadata, image QA/montage,
#                 fast file search, high-quality GIF export of renders
for f in ffmpeg-full tesseract-lang espeak-ng whisper-cpp sox mediainfo imagemagick fd gifski; do
  if brew list --formula "$f" >/dev/null 2>&1; then ok "$f (already installed)"
  elif brew install "$f" >"$WORK/brew-$f.log" 2>&1; then ok "$f"
  else warn "$f failed — see $WORK/brew-$f.log"; fi
done

# ---------------------------------------------------------------------------------------------
step "4/8 fonts (user Library, no sudo)"
# Traditional Chinese typography (design-spec.md): Noto CJK TC, Source Han VF, GenSeki/GenSen/GenYo (Taiwan-tuned),
# jf open-huninn (rounded), LXGW WenKai TC (kai). Inter: HyperFrames' default UI font. JetBrains Mono: code scenes.
for c in font-noto-sans-cjk-tc font-noto-serif-cjk-tc font-source-han-sans-vf font-source-han-serif-vf \
         font-gensekigothic font-gensenrounded font-genyomin font-jf-open-huninn font-lxgw-wenkai-tc \
         font-inter font-jetbrains-mono; do
  if brew list --cask "$c" >/dev/null 2>&1; then ok "$c (already installed)"
  elif brew install --cask "$c" >"$WORK/cask-$c.log" 2>&1; then ok "$c"
  else warn "$c failed — see $WORK/cask-$c.log"; fi
done

# ---------------------------------------------------------------------------------------------
step "5/8 local AI + editing tools (Python, isolated envs)"
# Real-ESRGAN (ncnn/Vulkan) upscaler — not in Homebrew; official xinntao release binary + models.
# GitHub downloads are slow on this network (~50 KB/s), so it downloads in the background now.
RE_DIR="$LOCAL_SHARE/realesrgan-ncnn-vulkan"
install_realesrgan() {
  local zip="$WORK/realesrgan.zip" exe
  [[ -x "$RE_DIR/realesrgan-ncnn-vulkan" ]] && return 0
  curl -fsSL --retry 3 -o "$zip" \
    https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-macos.zip || return 1
  [[ "$(stat -f %z "$zip")" == 51817124 ]] || { echo "unexpected size"; return 1; }
  rm -rf "$RE_DIR" "$WORK/re" && mkdir -p "$WORK/re" "$LOCAL_SHARE" && unzip -q "$zip" -d "$WORK/re" || return 1
  exe="$(find "$WORK/re" -type f -name realesrgan-ncnn-vulkan | head -1)"; [[ -n "$exe" ]] || return 1
  mv "$(dirname "$exe")" "$RE_DIR" && chmod +x "$RE_DIR/realesrgan-ncnn-vulkan"
  xattr -dr com.apple.quarantine "$RE_DIR" 2>/dev/null || true
}
( install_realesrgan >"$WORK/realesrgan.log" 2>&1 ) &
RE_PID=$!

# WhisperX pins torch~=2.8 while audio-separator needs torch>=2.13 on Apple Silicon, so they cannot
# share a venv: keep the pipeline venv on WhisperX's torch and give audio-separator its own uv tool
# env (prep_audio.py runs it as a CLI). audioread is an undeclared audio-separator dependency.
if ! "$PY" -W ignore -c "import torchaudio, whisperx" >/dev/null 2>&1; then
  uv pip install -q --python "$PY" "torch==2.8.*" "torchaudio==2.8.*" "torchvision==0.23.*" >"$WORK/venv-mv.log" 2>&1
fi
"$PY" -W ignore -c "import torchaudio, whisperx" >>"$WORK/venv-mv.log" 2>&1 \
  && ok "pipeline venv: WhisperX + torch $("$PY" -c 'import torch;print(torch.__version__)' 2>/dev/null)" \
  || warn "WhisperX/torchaudio still broken — see $WORK/venv-mv.log"
if uv pip show -q --python "$PY" audio-separator >/dev/null 2>&1; then
  uv pip uninstall -q --python "$PY" audio-separator >>"$WORK/venv-mv.log" 2>&1
fi
if uv tool list 2>/dev/null | grep -c "^audio-separator " >/dev/null; then ok "audio-separator (uv tool, already installed)"
elif uv tool install -q "audio-separator[cpu]" --with audioread >"$WORK/uvtool-audio-separator.log" 2>&1; then ok "audio-separator (uv tool, own torch)"
else warn "audio-separator failed — see $WORK/uvtool-audio-separator.log"; fi

# parakeet-mlx: media-use's default ASR (better + 5-10x faster than whisper.cpp; 25 European langs).
# media-use looks for it at ~/.venvs/parakeet/bin/parakeet-mlx, then on PATH.
{ [[ -x "$HOME/.venvs/parakeet/bin/python" ]] || uv venv -q --python 3.12 "$HOME/.venvs/parakeet"; } >"$WORK/parakeet-mlx.log" 2>&1
if VIRTUAL_ENV="$HOME/.venvs/parakeet" uv pip install -q parakeet-mlx >>"$WORK/parakeet-mlx.log" 2>&1; then
  link_bin "$HOME/.venvs/parakeet/bin/parakeet-mlx"; ok "parakeet-mlx (~/.venvs/parakeet)"
else warn "parakeet-mlx failed — see $WORK/parakeet-mlx.log"; fi

# mflux: local FLUX image generation. 0.9.6 is the version media-use pins for the tier this
# 32 GB Mac selects (FLUX.1 schnell int4 with --low-ram); media-use finds mflux-generate on PATH.
{ [[ -x "$HOME/.venvs/mflux/bin/python" ]] || uv venv -q --python 3.12 "$HOME/.venvs/mflux"; } >"$WORK/mflux.log" 2>&1
if VIRTUAL_ENV="$HOME/.venvs/mflux" uv pip install -q "mflux==0.9.6" >>"$WORK/mflux.log" 2>&1; then
  for b in "$HOME"/.venvs/mflux/bin/mflux-*; do link_bin "$b"; done; ok "mflux 0.9.6 (~/.venvs/mflux)"
else warn "mflux failed — see $WORK/mflux.log"; fi

# ACE-Step 1.5: local song demos (songwriting.md §3). Own uv env (Python 3.12, MLX on Apple Silicon); MIT code + weights.
ACE_DIR="$LOCAL_SHARE/ACE-Step-1.5"
if [[ $ACESTEP -eq 1 ]]; then
  if { [[ -d "$ACE_DIR/.git" ]] && git -C "$ACE_DIR" pull -q || git clone -q --depth 1 https://github.com/ace-step/ACE-Step-1.5.git "$ACE_DIR"; } \
       >"$WORK/acestep.log" 2>&1 && (cd "$ACE_DIR" && uv sync -q --python 3.12) >>"$WORK/acestep.log" 2>&1; then
    ok "ACE-Step 1.5 ($ACE_DIR)"
  else warn "ACE-Step failed — see $WORK/acestep.log"; fi
fi

# CLI tools in their own uv-managed envs, exposed in ~/.local/bin
#   scenedetect: split multi-shot footage (embedded-captions admission) · auto-editor: silence cuts
#   hf: Hugging Face downloads
for t in "scenedetect[opencv]" "auto-editor" "huggingface_hub[cli]"; do
  name="${t%%\[*}"
  if uv tool list 2>/dev/null | grep -c "^$name " >/dev/null; then
    uv tool upgrade -q "$name" >"$WORK/uvtool-$name.log" 2>&1; ok "$name (uv tool, upgraded)"
  elif uv tool install -q "$t" >"$WORK/uvtool-$name.log" 2>&1; then ok "$name (uv tool)"
  else warn "$name failed — see $WORK/uvtool-$name.log"; fi
done

# ---------------------------------------------------------------------------------------------
step "6/8 shell PATH + Claude Code settings"
FFBIN="$(brew --prefix)/opt/ffmpeg-full/bin"
MARK="# >>> video-pipeline >>>"
if grep -qF "$MARK" "$HOME/.zprofile" 2>/dev/null; then ok "$HOME/.zprofile block already present"
else
  {
    printf '\n%s\n# added by install-extras.sh: ffmpeg-full (libass) before the regular ffmpeg; local tool shims\n' "$MARK"
    printf 'export PATH="%s:%s:$PATH"\n' "$FFBIN" "$LOCAL_BIN"
    printf '# <<< video-pipeline <<<\n'
  } >> "$HOME/.zprofile"
  ok "$HOME/.zprofile: ffmpeg-full + ~/.local/bin first on PATH (new shells)"
fi
export PATH="$FFBIN:$LOCAL_BIN:$PATH"
mkdir -p "$SEP_MODELS"
if cp "$SETTINGS" "$SETTINGS.bak-$(date +%Y%m%d%H%M%S)" 2>/dev/null && /usr/bin/python3 - "$SETTINGS" "$SEP_MODELS" "$PY" <<'EOF'
import json, sys
path, sep_dir, py = sys.argv[1:4]
d = json.load(open(path))
env = d.setdefault("env", {})
env["HYPERFRAMES_PYTHON"] = py
env["AUDIO_SEPARATOR_MODEL_DIR"] = sep_dir   # its default is /tmp, which macOS clears
with open(path, "w") as f:
    json.dump(d, f, indent=2, ensure_ascii=False); f.write("\n")
EOF
then ok "settings.json env: HYPERFRAMES_PYTHON, AUDIO_SEPARATOR_MODEL_DIR (backup kept)"
else warn "could not update $SETTINGS"; fi
export AUDIO_SEPARATOR_MODEL_DIR="$SEP_MODELS" HYPERFRAMES_PYTHON="$PY"

# ---------------------------------------------------------------------------------------------
step "7/8 model pre-downloads$([[ $MODELS -eq 0 ]] && echo " (skipped: --no-models)")"
if [[ $MODELS -eq 1 ]]; then
  # GitHub-hosted originals crawl here (~50 KB/s). These Hugging Face mirrors were verified on
  # 2026-10-02 as byte-identical to the GitHub release files HyperFrames downloads (same size,
  # matching sha256 / matching leading bytes); the sha256 below is enforced on every download.
  fetch_verified "Kokoro-82M model (HyperFrames TTS)" \
    https://huggingface.co/fastrtc/kokoro-onnx/resolve/main/kokoro-v1.0.onnx \
    "$HF_CACHE_ROOT/tts/models/kokoro-v1.0.onnx" 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
  fetch_verified "Kokoro voices" \
    https://huggingface.co/fastrtc/kokoro-onnx/resolve/main/voices-v1.0.bin \
    "$HF_CACHE_ROOT/tts/voices/voices-v1.0.bin" bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
  fetch_verified "u2net_human_seg (remove-background / embedded-captions matting)" \
    https://huggingface.co/davidfant/rembg-u2net/resolve/main/u2net_human_seg.onnx \
    "$HF_CACHE_ROOT/background-removal/models/u2net_human_seg.onnx" 01eb6a29a5c4d8edb30b56adad9bb3a2a0535338e480724a213e0acfd2d1c73c

  "$PY" -W ignore - >"$WORK/whisperx.log" 2>&1 <<'EOF' && ok "WhisperX large-v3 + zh/en alignment (align_lyrics.py)" || warn "WhisperX failed — see $WORK/whisperx.log"
import whisperx
whisperx.load_model("large-v3", "cpu", compute_type="int8")
for lang in ("zh", "en"):
    whisperx.load_align_model(language_code=lang, device="cpu")
EOF
  # MusicGen (HyperFrames BGM) is not prefetched: CC-BY-NC weights; ACE-Step / Tone.js cover local demos (2026-10-15)
  if [[ $ACESTEP -eq 1 && -d "$ACE_DIR" ]]; then
    ( cd "$ACE_DIR" && uv run acestep-download && uv run acestep-download --model acestep-5Hz-lm-0.6B --skip-main ) \
      >"$WORK/acestep-models.log" 2>&1 && ok "ACE-Step weights (2B turbo + LM 0.6B/1.7B)" || warn "ACE-Step weights failed — see $WORK/acestep-models.log"
  fi
  hf_prefetch "Parakeet TDT 0.6B v3, MLX (parakeet-mlx)" mlx-community/parakeet-tdt-0.6b-v3
  hf_prefetch "FLUX.1 schnell int4 (mflux, ~8.7 GB)" dhairyashil/FLUX.1-schnell-mflux-4bit

  # audio-separator's default model; original on GitHub (TRvlvr/model_repo, 639,331,213 bytes).
  # Mirror verified 2026-10-02: same size, identical bytes at 0–2 MB and 300–302 MB.
  fetch_verified "audio-separator BS-RoFormer (vocal stems)" \
    https://huggingface.co/1Mohammad/model_bs_roformer/resolve/main/model_bs_roformer_ep_317_sdr_12.9755.ckpt \
    "$SEP_MODELS/model_bs_roformer_ep_317_sdr_12.9755.ckpt" 5b84f37e8d444c8cb30c79d77f613a41c05868ff9c9ac6c7049c00aefae115aa
  # let the tool fetch the small companion files it wants beside the checkpoint (yaml config)
  audio-separator --download_model_only -m model_bs_roformer_ep_317_sdr_12.9755.ckpt \
      --model_file_dir "$SEP_MODELS" >"$WORK/separator.log" 2>&1 \
    && ok "audio-separator model set complete" || warn "audio-separator companion files failed — see $WORK/separator.log"

  npx -y hyperframes models install parakeet >"$WORK/hf-parakeet.log" 2>&1 \
    && ok "HyperFrames Parakeet (sherpa-onnx)" || warn "HyperFrames Parakeet failed — see $WORK/hf-parakeet.log"

  # Warm Kokoro (en + zh) through the real CLI; the English wav then feeds the whisper.cpp prefetch
  ( cd "$WORK" && npx -y hyperframes tts "Warm up." -o en.wav >hf-tts.log 2>&1 \
      && npx -y hyperframes tts "你好，這是測試。" -v zf_xiaobei -o zh.wav >>hf-tts.log 2>&1 ) \
    && ok "HyperFrames Kokoro TTS works (en + zh)" || warn "Kokoro TTS failed — see $WORK/hf-tts.log"
  if [[ -f "$WORK/en.wav" ]]; then
    for m in small.en large-v3; do
      ( cd "$WORK" && npx -y hyperframes transcribe en.wav --engine whisper --model "$m" >"hf-whisper-$m.log" 2>&1 ) \
        && ok "HyperFrames whisper.cpp $m" || warn "whisper.cpp $m failed — see $WORK/hf-whisper-$m.log"
    done
  fi
fi

echo "  waiting for the Real-ESRGAN download (slow GitHub, ~52 MB)…"
if wait "$RE_PID" && [[ -x "$RE_DIR/realesrgan-ncnn-vulkan" ]]; then
  mkdir -p "$LOCAL_BIN"
  printf '#!/bin/sh\n# added by install-extras.sh: models live beside the binary\nexec "%s/realesrgan-ncnn-vulkan" -m "%s/models" "$@"\n' \
    "$RE_DIR" "$RE_DIR" > "$LOCAL_BIN/realesrgan-ncnn-vulkan"
  chmod +x "$LOCAL_BIN/realesrgan-ncnn-vulkan"
  if ! lipo -archs "$RE_DIR/realesrgan-ncnn-vulkan" 2>/dev/null | grep -c arm64 >/dev/null && ! arch -x86_64 /usr/bin/true 2>/dev/null; then
    sudo softwareupdate --install-rosetta --agree-to-license >"$WORK/rosetta.log" 2>&1 \
      && ok "Rosetta 2 (the upscaler binary is Intel-only)" || warn "Rosetta install failed — see $WORK/rosetta.log"
  fi
  ok "Real-ESRGAN ncnn upscaler ($RE_DIR)"
else warn "Real-ESRGAN failed — see $WORK/realesrgan.log"; fi

# ---------------------------------------------------------------------------------------------
step "8/8 verification"
ffmpeg -hide_banner -filters 2>/dev/null | grep -c " subtitles " >/dev/null && ok "ffmpeg on PATH has libass" || warn "ffmpeg on PATH lacks libass"
tesseract --list-langs 2>/dev/null | grep -c '^chi_tra$' >/dev/null && ok "tesseract chi_tra" || warn "tesseract chi_tra missing"
command -v dvisvgm >/dev/null && ok "dvisvgm" || warn "dvisvgm missing"
TOOLS="espeak-ng whisper-cli sox mediainfo magick fd gifski scenedetect auto-editor hf audio-separator parakeet-mlx mflux-generate realesrgan-ncnn-vulkan"
for c in $TOOLS; do
  command -v "$c" >/dev/null && ok "$c on PATH" || warn "$c not on PATH"
done
"$PY" -W ignore -c "import torchaudio, whisperx" 2>/dev/null && ok "WhisperX + torchaudio load" || warn "WhisperX/torchaudio failed to load"
uv pip check --python "$PY" >/dev/null 2>&1 && ok "pipeline venv dependencies consistent" || warn "pipeline venv has conflicts (uv pip check --python $PY)"

cat > "$WORK/tex_test.py" <<'EOF'
from manim import *
class Formula(Scene):
    def construct(self):
        self.add(MathTex(r"I \propto \frac{1}{\lambda^{4}}"))
class ChineseFormula(Scene):
    def construct(self):
        self.add(Tex(r"散射強度 $I \propto \lambda^{-4}$", tex_template=TexTemplateLibrary.ctex))
EOF
for s in Formula ChineseFormula; do
  ( cd "$WORK" && "$VENV_BIN/manim" -ql -s --media_dir tex_out tex_test.py "$s" >"manim-$s.log" 2>&1 ) \
    && ok "Manim $s renders" || warn "Manim $s failed — see $WORK/manim-$s.log"
done

echo
bash "$HERE/doctor.sh" --smoke | tail -4

echo
if [[ $warned -eq 0 ]]; then echo "ALL DONE."; else echo "DONE WITH WARNINGS — logs in $WORK"; fi
echo "Next: open a new terminal (PATH changed), then restart Claude Code with"
echo "      bash ~/.claude/skills/opus-video-pipeline/scripts/safe-claude.sh"
echo "Manual extras (no CLI exists for these):"
echo "  · System Settings → Accessibility → Spoken Content → System Voice → Manage Voices →"
echo "    download Meijia (Enhanced/Premium) for better offline zh-TW narration with --engine say"
echo "  · App Store → update Xcode to 27 to remove the linker/SDK mismatch for good"
