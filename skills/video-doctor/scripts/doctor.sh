#!/usr/bin/env bash
# What this computer has for making films, as a table: status, tool, version found, what needs it, how to get it.
#   bash skills/video-doctor/scripts/doctor.sh [--with NAMES | --all] [--smoke]        (./setup.sh --check runs it)
#   (default)      the default set plus the extras ./setup.sh was asked for (.tools/extras); every extra when
#                  setup.sh has not run here
#   --with NAMES   the default set plus these extras, comma-separated ("" for none): speech manim music kokoro
#                  remotion blender upscale publish
#   --all          everything
#   --smoke        then make a sample film of a few seconds, offline (smoke.sh)
# Downloads and changes nothing. Exit 1 when something the chosen set cannot work without is missing (FAIL); a WARN is a
# part that films can be made without.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SK="$(cd "$HERE/../../opus-video-pipeline/scripts" && pwd)"   # the copy beside this skill
ORIGINAL_PATH="$PATH"
# shellcheck source=../../opus-video-pipeline/scripts/env.sh
. "$SK/env.sh"
ALL="speech manim music kokoro remotion blender upscale publish"
SMOKE=0; EXTRAS=""
if [[ -f "$VIDEO_HOME/.tools/extras" ]]; then EXTRAS="$(tr '\n' ' ' < "$VIDEO_HOME/.tools/extras")"; else EXTRAS="$ALL"; fi
while [[ $# -gt 0 ]]; do
  case "$1" in
    --with) EXTRAS="${2-}"; EXTRAS="${EXTRAS//,/ }"; shift; [[ $# -gt 0 ]] && shift ;;
    --all) EXTRAS="$ALL"; shift ;;
    --smoke) SMOKE=1; shift ;;
    -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
  esac
done
for x in $EXTRAS; do [[ " $ALL " == *" $x "* ]] || { echo "unknown extra: $x (have: $ALL)" >&2; exit 2; }; done
chosen() { [[ " $EXTRAS " == *" $1 "* ]]; }
have() { command -v "$1" >/dev/null 2>&1; }
MAC=0; [[ "$(uname)" == Darwin ]] && MAC=1
have claude || [[ ! -x "$HOME/.local/bin/claude" ]] || PATH="$PATH:$HOME/.local/bin"   # where its installer puts it
sys_how() { # <Homebrew command> <Debian packages>: how this system gets a program setup.sh does not bring
  if [[ $MAC -eq 1 ]]; then echo "$1"; elif have apt-get; then echo "sudo apt install $2"; else echo "your package manager: $2"; fi
}

fail=0
row() { # <ok|WARN|FAIL> <tool> <found> <needed for> [how to get it]
  local colour=32
  [[ $1 == WARN ]] && colour=33
  [[ $1 == FAIL ]] && { colour=31; fail=1; }
  printf ' \033[%sm%-4s\033[0m  %-22s %-20s %s\n' "$colour" "$1" "$2" "$3" "$4"
  [[ $1 != ok && -n "${5:-}" ]] && printf '       %-22s get it: %s\n' "" "$5"
  return 0
}
head_() { printf '\n\033[1m%s\033[0m\n' "$*"; }
# modules <status when missing> <needed for> <how> <module>...: one row per Python module, really imported
IMPORTS='
import importlib, importlib.metadata as md, sys
dist = {"PIL": "pillow", "yaml": "PyYAML"}
for m in sys.argv[1:]:
    try:
        importlib.import_module(m)
        v = md.version(dist.get(m, m))
    except BaseException:
        v = "-"
    print(m, v, flush=True)
'
modules() {
  local status="$1" need="$2" how="$3" found m v; shift 3
  found="$("$VIDEO_PYTHON" -B -W ignore -c "$IMPORTS" "$@" 2>/dev/null)"
  for m in "$@"; do
    v="$(sed -n "s/^$m //p" <<<"$found" | head -1)"
    if [[ -z "$v" || "$v" == - ]]; then row "$status" "python: $m" missing "$need" "$how"; else row ok "python: $m" "$v" "$need"; fi
  done
}
skill_place() { # where Claude Code would load a skill from
  local d
  for d in "$HOME/.claude/skills" "$VIDEO_HOME/.claude/skills"; do
    [[ -f "$d/$1/SKILL.md" ]] && { echo "${d/#$HOME/~}"; return 0; }
  done
  return 1
}

echo "repository: $VIDEO_HOME"
printf '\n \033[1m%-4s  %-22s %-20s %s\033[0m\n' "" tool found "needed for"

# ---------------------------------------------------------------- the default set
PYOK=0
if [[ -d "$VIDEO_HOME/.venv-mv" ]] && ! "$VIDEO_HOME/.venv-mv/bin/python" -c '' >/dev/null 2>&1; then
  row FAIL "python environment" broken "every script (its Python does not run)" "mv '$VIDEO_HOME/.venv-mv' '$VIDEO_HOME/.venv-mv.broken' && ./setup.sh"
elif [[ -x "$VIDEO_HOME/.venv-mv/bin/python" || "$VIDEO_PYTHON" != python3 ]]; then
  V="$("$VIDEO_PYTHON" -c 'import platform; print(platform.python_version())' 2>/dev/null)"
  case "$V" in
    3.12.*) PYOK=1; row ok "python environment" "$V" "every script ($VIDEO_PYTHON)" ;;
    "") row FAIL "python environment" broken "every script ($VIDEO_PYTHON)" "move that environment away, then ./setup.sh" ;;
    *) PYOK=1; row WARN "python environment" "$V" "every script; they are tested on 3.12" "move .venv-mv away, then ./setup.sh" ;;
  esac
else row FAIL "python environment" missing "every script" "./setup.sh (creates .venv-mv, Python 3.12)"; fi
if [[ $PYOK -eq 1 ]]; then
  modules FAIL "voice, mix, captions, pictures" "./setup.sh" numpy scipy soundfile PIL fontTools jieba yaml
fi

if have uv; then row ok uv "$(uv --version 2>/dev/null | awk '{print $2}')" "adding packages, delegate"
else row WARN uv missing "adding packages, delegate" "./setup.sh"; fi
if have ffmpeg && have ffprobe; then
  V="$(ffmpeg -version 2>/dev/null | awk 'NR==1 {print $3}')"
  if ffmpeg -hide_banner -encoders 2>/dev/null | grep -c ' libx264 ' >/dev/null; then row ok ffmpeg "$V" "sound, encoding, checks"
  else row FAIL ffmpeg "$V, no x264" "sound, encoding, checks" "./setup.sh"; fi
  LIBASS=0
  for f in ffmpeg /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg /usr/local/opt/ffmpeg-full/bin/ffmpeg; do
    "$f" -hide_banner -filters 2>/dev/null | grep -c ' subtitles ' >/dev/null && { LIBASS=1; break; }
  done
  if [[ $LIBASS -eq 1 ]]; then row ok "ffmpeg libass" yes "subtitles burned into the picture"
  else row WARN "ffmpeg libass" no "subtitles burned into the picture" "$(sys_how "brew install ffmpeg-full" "ffmpeg")"; fi
else row FAIL ffmpeg missing "sound, encoding, checks" "./setup.sh"; fi

NODE=0
if have node && have npx; then
  V="$(node -v 2>/dev/null)"; M="${V#v}"; M="${M%%.*}"
  if [[ "$M" =~ ^[0-9]+$ && "$M" -ge 22 ]]; then NODE=1; row ok node "$V" "HyperFrames, the picture engine"
  else row FAIL node "${V:-broken} (needs 22+)" "HyperFrames, the picture engine" "./setup.sh"; fi
else row FAIL node missing "HyperFrames, the picture engine" "./setup.sh"; fi
if [[ $NODE -eq 1 ]]; then
  ENGINE_JS=""
  for p in "$(npm config get cache 2>/dev/null)"/_npx/*/node_modules/hyperframes/package.json; do
    [[ -f "$p" ]] && grep -c "\"version\": \"${VIDEO_ENGINE#*@}\"" "$p" >/dev/null && ENGINE_JS="$(dirname "$p")/bin/hyperframes.mjs"
  done
  if [[ -n "$ENGINE_JS" ]]; then
    row ok hyperframes "${VIDEO_ENGINE#*@}" "drawing and rendering the pictures"
    CHROME="$(HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 node "$ENGINE_JS" browser path 2>/dev/null | grep -m1 -E '^(/|[A-Z]:)')"
    if [[ -n "$CHROME" ]]; then row ok "render browser" "$(basename "$CHROME")" "drawing the frames"
    else row WARN "render browser" "not fetched yet" "drawing the frames (~200 MB, once)" "./setup.sh, or the first render fetches it"; fi
  else row WARN hyperframes "not fetched yet" "drawing and rendering the pictures" "./setup.sh, or the first use fetches it"; fi
fi

VOICES=0
if have say; then VOICES=1; row ok "voice: say" "macOS" "free offline voices for demos"; fi
if [[ $PYOK -eq 1 ]]; then
  if V="$("$VIDEO_PYTHON" -B -W ignore -c 'import edge_tts, importlib.metadata as m; print(m.version("edge-tts"))' 2>/dev/null)"; then
    VOICES=1; row ok "voice: edge-tts" "$V" "free online voices for demos"
  else row WARN "voice: edge-tts" missing "free online voices for demos" "./setup.sh"; fi
fi
[[ $VOICES -eq 1 ]] || row FAIL "a free voice" none "narration" "./setup.sh (edge-tts)"
if have say; then
  if say -v '?' 2>/dev/null | grep -c '^Meijia' >/dev/null; then row ok "voice: Meijia" yes "offline Traditional Chinese"
  else row WARN "voice: Meijia" missing "offline Traditional Chinese" "System Settings > Accessibility > Spoken Content > Manage Voices"; fi
fi

if [[ $MAC -eq 1 ]]; then FONT_DIRS=("$HOME/Library/Fonts" /Library/Fonts)
else FONT_DIRS=("$HOME/.local/share/fonts" "$HOME/Library/Fonts" /usr/share/fonts); fi
font_file() { local d; for d in "${FONT_DIRS[@]}"; do compgen -G "$d/$1.*" >/dev/null && return 0; done; return 1; }
MISSING=""
for f in NotoSansCJKtc-Bold NotoSansCJKtc-Black NotoSansCJKtc-Medium NotoSansCJKtc-Regular JetBrainsMono-Bold; do font_file "$f" || MISSING="$MISSING $f"; done
if [[ -z "$MISSING" ]]; then row ok "course fonts" "Noto CJK, JetBrains" "course films, Chinese text"
else row WARN "course fonts" "$(wc -w <<<"$MISSING" | tr -d ' \n') of 5 missing" "course films, Chinese text" "./setup.sh (missing:$MISSING)"; fi
if font_file Inter-SemiBold; then row ok "font Inter" yes "the chapter line's default face"
else row WARN "font Inter" missing "the chapter line's default face" "./setup.sh"; fi

if have claude; then row ok "Claude Code" "$(claude --version 2>/dev/null | awk '{print $1}')" "asking for films in plain words"
else row WARN "Claude Code" missing "asking for films in plain words" "https://code.claude.com/docs/en/setup"; fi
for s in opus-video-pipeline course-kit video-doctor; do
  if P="$(skill_place "$s")"; then row ok "skill $s" yes "from $P"
  else row FAIL "skill $s" "not installed" "Claude Code finding it" "./setup.sh --skills project"; fi
done
if P="$(skill_place hyperframes)"; then row ok "skill hyperframes" yes "from $P"
else row WARN "skill hyperframes" "not installed" "the engine's own guide" "./setup.sh"; fi
if [[ -d "$VIDEO_HOME/.tools/bin" && ":$ORIGINAL_PATH:" != *":$VIDEO_HOME/.tools/bin:"* ]]; then
  row WARN "PATH" ".tools/bin not on it" "commands typed outside ./start.sh" "start Claude Code with ./start.sh; other commands: ./start.sh --run COMMAND"
fi
# Inside Claude Code a billing variable already costs money; in a plain shell ./start.sh takes it out.
if COST="$(bash "$SK/cost_guard.sh" 2>/dev/null | sed -n '/^== Claude Code billing/,/^== paid/p' | grep FAIL)" && [[ -n "$COST" ]]; then
  if [[ -n "${CLAUDECODE:-}" ]]; then row FAIL "billing" "API key set" "staying on your Claude plan" "leave this session and start it with ./start.sh"
  else row WARN "billing" "API key set" "staying on your Claude plan" "start Claude Code with ./start.sh (it removes the key)"; fi
else row ok "billing" "no API key set" "staying on your Claude plan"; fi
row ok "API keys" "none needed" "paid extras only; .env.example names them"
FREE="$(df -k "$VIDEO_HOME" 2>/dev/null | awk 'NR==2 {print int($4 / 1048576)}')"
if [[ "${FREE:-0}" -ge 5 ]]; then row ok "disk" "$FREE GB free" "renders"
else row WARN "disk" "${FREE:-?} GB free" "renders" "free some space: a film's working files take 1 to 3 GB"; fi

# ---------------------------------------------------------------- extras
if chosen speech; then
  head_ "speech: word timing and voice checks"
  if [[ $PYOK -eq 1 ]]; then
    modules FAIL "word timing (align_lyrics.py), voice QA" "./setup.sh --with speech" whisperx faster_whisper librosa torch torchaudio
    V="$("$VIDEO_PYTHON" -c 'import importlib.metadata as m; print(m.version("torch"))' 2>/dev/null)"
    [[ -z "$V" || "$V" == 2.8.* ]] || row FAIL "torch pin" "$V" "WhisperX, which needs 2.8.*" "uv pip install --python .venv-mv/bin/python 'torch==2.8.*' 'torchaudio==2.8.*' 'torchvision==0.23.*'"
    if have uv; then
      # setup.sh leaves torchcodec out where it has no build (Linux on arm64); WhisperX works without it.
      CONFLICTS="$(uv pip check --python "$VIDEO_PYTHON" 2>&1)" || CONFLICTS="$(grep '^The package' <<<"$CONFLICTS" | grep -vE 'requires .torchcodec.*not installed')"
      if [[ "$CONFLICTS" != *"The package"* ]]; then row ok "packages agree" yes "WhisperX's torch pin"
      else row FAIL "packages agree" no "WhisperX's torch pin" "uv pip check --python $VIDEO_PYTHON shows the conflict"; fi
    fi
  fi
  if have mlx_whisper; then row ok mlx_whisper yes "faster voice QA on the GPU"
  elif [[ $MAC -eq 1 ]]; then row WARN mlx_whisper missing "faster voice QA on the GPU" "uv tool install mlx-whisper"; fi
  if have whisper-cli; then row ok whisper-cpp yes "hyperframes transcribe"
  else row WARN whisper-cpp missing "hyperframes transcribe (optional)" "$(sys_how "brew install whisper-cpp" "whisper.cpp")"; fi
fi
if chosen manim; then
  head_ "manim: math and science scenes"
  [[ $PYOK -eq 1 ]] && modules FAIL "math and science scenes" "./setup.sh --with manim" manim
  if have latex; then row ok LaTeX yes "formulas (MathTex)"
  else row WARN LaTeX missing "formulas (MathTex)" "$(sys_how "brew install --cask basictex, then install-extras.sh for the packages" "texlive-latex-extra dvisvgm")"; fi
  if [[ ! -d "$VIDEO_HOME/.tools/cairo" ]]; then   # ./setup.sh brings the compiled parts; other environments build them
    C="$(mktemp -d)"
    if printf 'int main(void){return 0;}' | cc -x c - -o "$C/a" 2>/dev/null; then row ok "C compiler" links "building Manim's pycairo"
    elif printf 'int main(void){return 0;}' | SDKROOT="$(xcrun --sdk /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk --show-sdk-path 2>/dev/null)" cc -x c - -o "$C/a" 2>/dev/null; then
      row WARN "C compiler" "Xcode too old" "building Manim's pycairo" "update Xcode, then sudo xcode-select --switch /Applications/Xcode.app (until then: SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk before the install)"
    else row WARN "C compiler" "cannot link" "building Manim's pycairo" "$(sys_how "xcode-select --install" "build-essential")"; fi
    rm -rf "$C"
  fi
fi
if chosen music; then
  head_ "music: song analysis and vocal separation"
  [[ $PYOK -eq 1 ]] && modules FAIL "beats and sections (analyze_music.py)" "./setup.sh --with music" librosa
  if have audio-separator; then
    if [[ -f "${AUDIO_SEPARATOR_MODEL_DIR:-$HOME/.cache/audio-separator-models}/model_bs_roformer_ep_317_sdr_12.9755.ckpt" ]]; then row ok audio-separator "with its model" "vocals out of a finished song"
    else row WARN audio-separator "model not fetched" "vocals out of a finished song" "the first use fetches it (~640 MB)"; fi
  else row WARN audio-separator missing "vocals out of a finished song (not needed with stems)" "./setup.sh --with music"; fi
fi
if chosen kokoro; then
  head_ "kokoro: offline neural voices"
  [[ $PYOK -eq 1 ]] && modules FAIL "hyperframes tts" "./setup.sh --with kokoro" kokoro_onnx
fi
if chosen remotion; then
  head_ "remotion: React-made scenes"
  if P="$(skill_place remotion-best-practices)"; then row ok "skill remotion" yes "from $P"
  else row FAIL "skill remotion" "not installed" "React-made scenes" "./setup.sh --with remotion"; fi
fi
if chosen blender; then
  head_ "blender: 3D shots"
  B="$(command -v blender || true)"; [[ -z "$B" && -x /Applications/Blender.app/Contents/MacOS/Blender ]] && B=/Applications/Blender.app/Contents/MacOS/Blender
  if [[ -n "$B" ]]; then row ok Blender yes "$B"
  else row FAIL Blender missing "3D shots (blender-shots)" "$(if [[ $MAC -eq 1 ]]; then echo "brew install --cask blender, or"; else echo "sudo snap install blender --classic, or"; fi) https://www.blender.org/download"; fi
fi
if chosen upscale; then
  head_ "upscale: enlarging clips and stills"
  if have realesrgan-ncnn-vulkan; then row ok Real-ESRGAN yes "enlarging clips and stills"
  else row FAIL Real-ESRGAN missing "enlarging clips and stills" "./setup.sh --with upscale"; fi
fi
if chosen publish; then
  head_ "publish: YouTube and your own page"
  if have ssh && have rsync; then row ok "ssh, rsync" yes "sending the page to your server"
  else row FAIL "ssh, rsync" missing "sending the page to your server" "$(sys_how "xcode-select --install" "openssh-client rsync")"; fi
  if [[ -f "${PUBLISH_COURSE_CONFIG:-$HOME/.config/publish-course/deploy.json}" ]]; then row ok "server settings" yes "deploy.py"
  else row WARN "server settings" "not written yet" "deploy.py" "copy skills/publish-course/assets/deploy.example.json (publish-course explains it)"; fi
fi
if [[ "$EXTRAS" == "$ALL" ]]; then
  head_ "script polish (used before a script is approved, when present)"
  if compgen -G "$HOME/.claude/skills/synced/*/speak-human-tw/SKILL.md" >/dev/null || skill_place speak-human-tw >/dev/null \
     || compgen -G "$HOME/.claude/plugins/synced/*/speak-human-tw" >/dev/null; then row ok speak-human-tw yes "Traditional Chinese scripts"
  else row WARN speak-human-tw missing "Traditional Chinese scripts" "claude.ai: Settings > Capabilities > Skills"; fi
  if compgen -G "$HOME/.claude/plugins/cache/*/humanizer*/*/SKILL.md" >/dev/null; then row ok humanizer yes "English scripts"
  else row WARN humanizer missing "English scripts" "claude plugin install humanizer-blader@anthropic-plugin-directory"; fi
fi

echo
if [[ $SMOKE -eq 1 ]]; then
  if [[ $fail -eq 1 ]]; then echo "sample film skipped: fix the FAIL lines first"
  else
    A=(); chosen manim && A=(--manim)
    bash "$HERE/smoke.sh" ${A[@]+"${A[@]}"} || fail=1
    echo
  fi
fi
if [[ $fail -eq 0 ]]; then echo "RESULT: OK"; else echo "RESULT: FAIL (the FAIL lines above)"; exit 1; fi
