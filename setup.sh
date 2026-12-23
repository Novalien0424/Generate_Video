#!/usr/bin/env bash
# Set up this repository for making films. Plain bash: it runs on a Mac with nothing installed, without admin rights.
#
#   ./setup.sh                    the default set: narrated explainers, free voices, pictures drawn by code
#   ./setup.sh --with speech,manim   add extras: speech manim music kokoro remotion blender upscale publish
#   ./setup.sh --check            only look: a table of what is here, what is missing and how to get it
#   ./setup.sh --smoke            make a sample film of a few seconds, offline, to prove the install
#   ./setup.sh --dry-run          say what would be installed, change nothing
#   ./setup.sh --skills user      link the skills into ~/.claude/skills (default: project, only inside this clone;
#                                 none: leave the skills alone)
#   ./setup.sh --no-fonts         skip the course fonts (66 MB)
#
# Safe to run again: what is already there is kept. No sudo, no change to your shell profile, nothing paid.
# What it writes: .tools/ .venv-mv/ and .claude/skills/ in this folder; fonts it had to fetch in your own font folder;
# and the usual caches of uv, npm and HyperFrames in your home folder.
# Slow network? It honours UV_DEFAULT_INDEX (or UV_INDEX_URL, PIP_INDEX_URL), UV_PYTHON_INSTALL_MIRROR,
# npm_config_registry and CONDA_CHANNEL_ALIAS.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
TOOLS="$ROOT/.tools"
VENV="$ROOT/.venv-mv"
DOCTOR="$ROOT/skills/video-doctor/scripts/doctor.sh"
ALL_EXTRAS="speech manim music kokoro remotion blender upscale publish"

# Pins. The engine's pin lives in the course template (env.sh reads it); the Python pins in requirements/lock.txt.
MAMBA_VERSION=2.10.0-1
UV_PIN=0.14.0; NODE_PIN=24.24.0; FFMPEG_PIN=8.1.2   # conda-forge versions, there for all four platforms (uv: see osx-64)
SKILLS_CLI=skills@1.12.2
REMOTION_SKILLS=2d814248b8204fd4ee081ec67a8d334f020a3b88   # remotion-dev/skills has no tags
NOTO=https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/OTF/TraditionalChinese
JBMONO=https://raw.githubusercontent.com/JetBrains/JetBrainsMono/v2.304/fonts/ttf
FONTS="NotoSansCJKtc-Bold.otf|$NOTO|3ee160e5015106e3ec1a394301df54fa9bbbf8a251519984aec5c0abc50840c0
NotoSansCJKtc-Black.otf|$NOTO|8d0b82a379fac186ea5ec7ebf00828a5e58c32b3a5a917298f768299707d076d
NotoSansCJKtc-Medium.otf|$NOTO|2905dd3de65d7b7de764596e2294978407986f4cc0a66c9584c5b95c5aa9572e
NotoSansCJKtc-Regular.otf|$NOTO|dce08bd4fd91aa8aa76ed8fea4b694c2dfb8550f67871e326843212ddbeb88b4
JetBrainsMono-Bold.ttf|$JBMONO|5590990c82e097397517f275f430af4546e1c45cff408bde4255dad142479dcb"

usage() { sed -n '2,20p' "$ROOT/setup.sh" | sed 's/^# \{0,1\}//'; }
MODE=install; WITH=""; SKILLS=project; FONTS_ON=1; DRY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --with)     [[ $# -ge 2 ]] || { echo "--with needs names: $ALL_EXTRAS" >&2; exit 2; }
                WITH="$WITH ${2//,/ }"; shift 2 ;;
    --with=*)   WITH="$WITH $(tr ',' ' ' <<<"${1#*=}")"; shift ;;
    --check)    MODE=check; shift ;;
    --smoke)    MODE=smoke; shift ;;
    --dry-run)  DRY=1; shift ;;
    --skills)   SKILLS="${2:-}"; shift; [[ $# -gt 0 ]] && shift ;;
    --no-fonts) FONTS_ON=0; shift ;;
    -h|--help)  usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done
case "$SKILLS" in project|user|none) ;; *) echo "--skills takes project, user or none" >&2; exit 2 ;; esac
for x in $WITH; do
  [[ " $ALL_EXTRAS " == *" $x "* ]] || { echo "unknown extra: $x (have: $ALL_EXTRAS)" >&2; exit 2; }
done

step() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok()   { printf '  \033[32m ok \033[0m %s\n' "$*"; }
note() { printf '       %s\n' "$*"; }
warn() { printf '  \033[33mWARN\033[0m %s\n' "$*"; }
bad()  { printf '  \033[31mFAIL\033[0m %s\n' "$*"; }
die()  { bad "$*"; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }
chosen() { [[ " $EXTRAS " == *" $1 "* ]]; }
sha_of() { if have shasum; then shasum -a 256 "$1"; else sha256sum "$1"; fi 2>/dev/null | cut -c1-64; }
# quietly <log name> <command...>: output goes to .tools/logs; on failure the end of it is shown
quietly() {
  local log="$TOOLS/logs/$1.log"; shift
  mkdir -p "$TOOLS/logs"
  "$@" >"$log" 2>&1 && return 0
  tail -12 "$log" | sed 's/^/       | /'; note "full log: $log"; return 1
}
# fetch <url> <file> <sha256>: a download is used only when its checksum matches
fetch() {
  curl -fL --retry 3 --connect-timeout 20 --progress-bar -o "$2.part" "$1" || { rm -f "$2.part"; return 1; }
  [[ "$(sha_of "$2.part")" == "$3" ]] || { warn "checksum does not match: $1"; rm -f "$2.part"; return 1; }
  mv "$2.part" "$2"
}

# ------------------------------------------------------------------------------------------- the computer
OS="$(uname -s)"; ARCH="$(uname -m)"
[[ "$OS" == Darwin && "$(sysctl -n hw.optional.arm64 2>/dev/null)" == 1 ]] && ARCH=arm64   # also under Rosetta
case "$OS-$ARCH" in
  Darwin-arm64)              PLATFORM=osx-arm64;     MAMBA_SHA=9288bb5412a65b1f71ee0651292750fe53c91bd49561707a5d4d164d6afdeb6f ;;
  Darwin-x86_64)             PLATFORM=osx-64;        UV_PIN=0.13.17   # conda-forge stopped there for Intel Macs
                             MAMBA_SHA=535116f6c9ef426f43ca9500615954951fc6f0664f98d43f0d20bc02d6ee8acf ;;
  Linux-x86_64)              PLATFORM=linux-64;      MAMBA_SHA=ac4e93e4e20c41525042e7c789efc6a3a615a954dfed52afebe83ddafe4199ad ;;
  Linux-aarch64|Linux-arm64) PLATFORM=linux-aarch64; MAMBA_SHA=e36cb66243374ea21d98a635e5ed697f270e0b0d4007972512bab2a10bad2174 ;;
  MINGW*|MSYS*|CYGWIN*) die "Windows itself is not supported. Install WSL2 (run 'wsl --install' in PowerShell), open Ubuntu, clone the repository there and run ./setup.sh again." ;;
  *) die "not supported here: $OS on $ARCH (macOS, or Linux on x86_64 or arm64)" ;;
esac
[[ "$OS" == Darwin && $EUID -eq 0 ]] && die "run it as yourself, without sudo: it needs no admin rights"

# This clone, whatever another clone or an earlier session exported.
export VIDEO_HOME="$ROOT"
unset VIDEO_ENGINE
load_env() { # asked again after each step, because each step can add what it looks for
  unset VIDEO_PYTHON HYPERFRAMES_PYTHON
  # shellcheck source=skills/opus-video-pipeline/scripts/env.sh
  . "$ROOT/skills/opus-video-pipeline/scripts/env.sh"
}

# The extras asked for add up over runs (.tools/extras), so --check and --smoke know them.
EXTRAS="$(cat "$TOOLS/extras" 2>/dev/null | tr '\n' ' ')"
for x in $WITH; do [[ " $EXTRAS " == *" $x "* ]] || EXTRAS="$EXTRAS $x"; done
EXTRAS="$(tr -s ' ' <<<"$EXTRAS" | sed 's/^ //; s/ $//')"

if [[ $MODE == check ]]; then   # this clone's own environment, and the extras asked for so far
  load_env
  exec bash "$DOCTOR" --with "${EXTRAS// /,}"
elif [[ $MODE == smoke ]]; then
  load_env
  A=(); chosen manim && A=(--manim)
  exec bash "$ROOT/skills/video-doctor/scripts/smoke.sh" ${A[@]+"${A[@]}"}
fi

[[ "$OS" == Linux ]] && warn "Linux: the default set should work but is not tested end to end; there is no offline voice, and" \
  && note "mac-fleet, the Keychain look-ups and install-extras.sh are macOS only."
have curl || die "curl is missing: install it with your system's package manager"

# ------------------------------------------------------------------------------------------- uv, Node, FFmpeg
node_ok() { have node && have npx && [[ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null)" -ge 22 ]] 2>/dev/null; }
ffmpeg_ok() { have ffmpeg && have ffprobe && ffmpeg -hide_banner -encoders 2>/dev/null | grep -c ' libx264 ' >/dev/null; }
load_env

step "1/5 tools: uv, Node 22+, FFmpeg"
NEED=(); LINKS=()
if have uv; then ok "uv $(uv --version 2>/dev/null | awk '{print $2}') ($(command -v uv))"
else NEED+=("uv=$UV_PIN"); LINKS+=(uv); note "uv: missing"; fi
if node_ok; then ok "node $(node -v) ($(command -v node))"
else NEED+=("nodejs=$NODE_PIN"); LINKS+=(node npm npx); note "node: $(have node && echo "$(node -v 2>/dev/null) is too old, 22 or newer is needed" || echo missing)"; fi
if ffmpeg_ok; then ok "ffmpeg $(ffmpeg -version | awk 'NR==1 {print $3}') ($(command -v ffmpeg))"
else NEED+=("ffmpeg=$FFMPEG_PIN"); LINKS+=(ffmpeg ffprobe); note "ffmpeg: $(have ffmpeg && echo "the one here has no x264 encoder or no ffprobe" || echo missing)"; fi

install_tools() { # what is missing, from conda-forge, into .tools/conda; only the named programs are linked into .tools/bin
  local base="${CONDA_CHANNEL_ALIAS:-https://conda.anaconda.org}" mamba="$TOOLS/micromamba" verb=create l
  mkdir -p "$TOOLS/bin"
  if [[ ! -x "$mamba" ]]; then
    fetch "${base%/}/conda-forge/$PLATFORM/micromamba-$MAMBA_VERSION.tar.bz2" "$TOOLS/micromamba.tar.bz2" "$MAMBA_SHA" || return 1
    (cd "$TOOLS" && tar xjf micromamba.tar.bz2 bin/micromamba && mv bin/micromamba micromamba) || return 1
    rm -f "$TOOLS/micromamba.tar.bz2"
  fi
  [[ -d "$TOOLS/conda/conda-meta" ]] && verb=install
  # its own home, so it leaves no ~/.conda and ~/.mamba behind
  mkdir -p "$TOOLS/mamba/home"
  HOME="$TOOLS/mamba/home" MAMBA_ROOT_PREFIX="$TOOLS/mamba" quietly tools "$mamba" "$verb" -y --no-rc --platform "$PLATFORM" -p "$TOOLS/conda" \
    --override-channels -c "${base%/}/conda-forge" "${NEED[@]}" || return 1
  rm -rf "$TOOLS/mamba/pkgs" "$TOOLS/mamba/home"
  for l in "${LINKS[@]}"; do ln -sf "../conda/bin/$l" "$TOOLS/bin/$l"; done
}
if [[ ${#NEED[@]} -gt 0 ]]; then
  if [[ $DRY -eq 1 ]]; then note "would fetch ${NEED[*]} from conda-forge into .tools/ (up to 130 MB on a Mac, 200 MB on Linux)"
  else
    note "fetching ${NEED[*]} from conda-forge into .tools/ (up to 130 MB on a Mac, 200 MB on Linux; no admin rights needed)"
    if install_tools; then ok "$(printf '%s ' "${LINKS[@]}")in .tools/bin"
    else
      bad "could not fetch them. Install them yourself and run ./setup.sh again:"
      note "macOS: brew install uv node ffmpeg     (Homebrew: https://brew.sh)"
      note "Linux: your package manager for ffmpeg and nodejs 22+; uv: https://docs.astral.sh/uv/"
    fi
  fi
fi
if [[ "$OS" == Linux && $DRY -eq 0 ]] && ! have caffeinate; then   # the scripts keep a Mac awake with it
  mkdir -p "$TOOLS/bin"
  # shellcheck disable=SC2016
  printf '#!/bin/sh\n# made by setup.sh: runs the command, as macOS caffeinate does\nwhile [ "${1#-}" != "$1" ]; do shift; done\nexec "$@"\n' > "$TOOLS/bin/caffeinate"
  chmod +x "$TOOLS/bin/caffeinate"
fi
load_env

# ------------------------------------------------------------------------------------------- Python
step "2/5 Python environment (.venv-mv, Python 3.12)"
# uv does not read pip's own mirror variable
if [[ -n "${PIP_INDEX_URL:-}" && -z "${UV_DEFAULT_INDEX:-}${UV_INDEX_URL:-}" ]]; then export UV_DEFAULT_INDEX="$PIP_INDEX_URL"; fi
SETS=(core); for x in speech manim music kokoro; do chosen "$x" && SETS+=("$x"); done
# shellcheck disable=SC2034   # usable() reads MODS_<set> by name
{
MODS_core="numpy scipy soundfile PIL fontTools jieba yaml edge_tts"
MODS_speech="whisperx torchaudio librosa"; MODS_manim="manim"; MODS_music="librosa"; MODS_kokoro="kokoro_onnx"
}
usable() { # does the environment already import what this set needs?
  local mods="MODS_$1"
  # shellcheck disable=SC2086
  "$VENV/bin/python" -B -W ignore -c 'import importlib, sys; [importlib.import_module(m) for m in sys.argv[1:]]' ${!mods} >/dev/null 2>&1
}
install_set() {
  # An environment this script made follows the lock. Another one gets only what is missing, so its versions stay.
  local lock=(); [[ -f "$VENV/.made-by-setup" ]] && lock=(-c "$ROOT/requirements/lock.txt")
  quietly "python-$1" uv pip install --python "$VENV/bin/python" -r "$ROOT/requirements/$1.txt" ${lock[@]+"${lock[@]}"}
}
if [[ -d "$VENV" ]] && ! "$VENV/bin/python" -c '' >/dev/null 2>&1; then
  bad "the Python in .venv-mv does not run, and this script does not replace an environment. Move it away, then set up again:"
  note "mv '$VENV' '$VENV.broken' && ./setup.sh"
elif [[ $DRY -eq 1 ]]; then
  [[ -d "$VENV" ]] && note "keeps the environment that is there" || note "would create .venv-mv"
  for s in "${SETS[@]}"; do usable "$s" && ok "packages: $s" || note "would install requirements/$s.txt"; done
elif ! have uv; then bad "skipped: uv is missing"
else
  if [[ -d "$VENV" ]]; then
    [[ -f "$VENV/.made-by-setup" ]] || note "an environment is already here, not made by this script: packages are only added, none replaced on purpose"
  elif quietly venv uv venv --python 3.12 "$VENV"; then touch "$VENV/.made-by-setup"; ok "created"
  else bad "could not create it (uv downloads Python 3.12 from GitHub; UV_PYTHON_INSTALL_MIRROR sets a mirror)"; fi
  if [[ -d "$VENV" ]]; then
    for s in "${SETS[@]}"; do
      if usable "$s"; then ok "packages: $s (already here)"; continue; fi
      case "$s" in
        speech) [[ "$PLATFORM" == osx-64 ]] && { bad "speech: PyTorch 2.8 has no build for Intel Macs"; continue; }
                note "speech: PyTorch and WhisperX are about 1 GB on disk (several GB on Linux); models come on first use" ;;
        manim)  if ! have pkg-config || ! pkg-config --exists cairo 2>/dev/null || ! have cc; then
                  warn "manim is built here and needs a C compiler and cairo first. Then run ./setup.sh again:"
                  if [[ "$OS" == Darwin ]]; then note "xcode-select --install; brew install cairo pango pkg-config"
                  else note "sudo apt install build-essential pkg-config libcairo2-dev libpango1.0-dev"; fi
                  continue
                fi ;;
      esac
      if install_set "$s" && usable "$s"; then ok "packages: $s"; else bad "packages: $s"; fi
    done
  fi
  # Inside ./start.sh a plain python3 is this environment.
  if [[ -d "$TOOLS/bin" && -f "$VENV/.made-by-setup" ]]; then
    for p in python python3; do
      # shellcheck disable=SC2016
      printf '#!/bin/sh\nexec "$(dirname "$0")/../../.venv-mv/bin/python" "$@"\n' > "$TOOLS/bin/$p"; chmod +x "$TOOLS/bin/$p"
    done
  fi
fi

# ------------------------------------------------------------------------------------------- the picture engine
load_env
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1
step "3/5 picture engine ($VIDEO_ENGINE) and its browser"
if [[ $DRY -eq 1 ]]; then note "would fetch $VIDEO_ENGINE (112 MB) and Chrome Headless Shell (about 200 MB) unless they are cached"
elif ! node_ok; then bad "skipped: Node is missing"
elif quietly engine npx -y "$VIDEO_ENGINE" --version && quietly browser npx -y "$VIDEO_ENGINE" browser ensure; then ok "ready"
else bad "the engine or its browser could not be fetched"; note "again by hand: npx -y $VIDEO_ENGINE browser ensure"; fi

step "4/5 fonts for course films (Noto Sans CJK TC, JetBrains Mono)"
if [[ "$OS" == Darwin ]]; then FONT_HOME="$HOME/Library/Fonts"; FONT_SYSTEM=/Library/Fonts
else FONT_HOME="$HOME/.local/share/fonts"; FONT_SYSTEM=/usr/share/fonts; fi
if [[ $FONTS_ON -eq 0 ]]; then note "skipped (--no-fonts)"
else
  while IFS='|' read -r name base sha; do
    if [[ -f "$FONT_HOME/$name" || -f "$FONT_SYSTEM/$name" ]]; then ok "$name (already here)"
    elif [[ $DRY -eq 1 ]]; then note "would fetch $name into $FONT_HOME"
    else
      mkdir -p "$FONT_HOME"
      if fetch "$base/$name" "$FONT_HOME/$name" "$sha"; then ok "$name in $FONT_HOME"
      else warn "$name not fetched. With Homebrew: brew install --cask font-noto-sans-cjk-tc font-jetbrains-mono"; fi
    fi
  done <<<"$FONTS"
fi

# ------------------------------------------------------------------------------------------- skills
step "5/5 skills for Claude Code ($SKILLS)"
fetch_commit() { # <repository> <commit> <folder>: exactly that commit
  rm -rf "$3"; git init -q "$3" && git -C "$3" fetch -q --depth 1 "https://github.com/$1" "$2" && git -C "$3" checkout -q FETCH_HEAD
}
engine_pack() { # <name> <repository, #tag or @commit> <skill>...: a third-party pack, copied (not linked), left alone when present
  local name="$1" repo="$2" from="$2" s want=() scope=-p; shift 2
  [[ "$SKILLS" == user ]] && scope=-g
  [[ "$repo" == *@* ]] && from="$TOOLS/src/$name"
  for s in "$@"; do
    [[ -e "$ROOT/.claude/skills/$s" || -e "$HOME/.claude/skills/$s" ]] || want+=(--skill "$s")
  done
  if [[ ${#want[@]} -eq 0 ]]; then ok "$name skills (already here)"
  elif [[ $DRY -eq 1 ]]; then note "would copy from $repo: ${want[*]//--skill/}"
  elif ! have npx; then bad "$name skills skipped: Node is missing"
  elif [[ "$repo" == *@* ]] && ! quietly "skills-$name" fetch_commit "${repo%@*}" "${repo#*@}" "$TOOLS/src/$name"; then
    warn "$name skills not copied (needs git and the network); run ./setup.sh again later"
  elif (cd "$ROOT" && quietly "skills-$name" npx -y "$SKILLS_CLI" add "$from" "${want[@]}" -a claude-code --copy $scope -y --full-depth); then
    ok "$name skills, from $repo"
  else warn "$name skills not copied (needs git and the network); run ./setup.sh again later"; fi
}
if [[ "$SKILLS" == none ]]; then note "skipped (--skills none)"
else
  if [[ "$SKILLS" == user ]]; then DEST="$HOME/.claude/skills"; else DEST="$ROOT/.claude/skills"; fi
  made=0; kept=""
  [[ $DRY -eq 1 ]] || mkdir -p "$DEST"
  for d in "$ROOT"/skills/*/SKILL.md; do
    s="$(basename "$(dirname "$d")")"
    if [[ -L "$DEST/$s" && "$(cd "$DEST/$s" 2>/dev/null && pwd -P)" == "$ROOT/skills/$s" ]]; then made=$((made + 1))
    elif [[ -e "$DEST/$s" || -L "$DEST/$s" || ( "$SKILLS" == project && -e "$HOME/.claude/skills/$s" ) ]]; then kept="$kept $s"
    elif [[ $DRY -eq 1 ]]; then made=$((made + 1))
    elif [[ "$SKILLS" == user ]]; then ln -s "$ROOT/skills/$s" "$DEST/$s" && made=$((made + 1))
    else ln -s "../../skills/$s" "$DEST/$s" && made=$((made + 1)); fi
  done
  if [[ $DRY -eq 1 ]]; then note "would link $made skills into ${DEST/#$HOME/~}"
  else ok "$made skills linked in ${DEST/#$HOME/~} (git pull updates them)"; fi
  [[ -z "$kept" ]] || note "left alone, you already have your own:$kept"
  engine_pack hyperframes "heygen-com/hyperframes#v${VIDEO_ENGINE#*@}" hyperframes hyperframes-cli hyperframes-registry
  if chosen remotion; then engine_pack remotion "remotion-dev/skills@$REMOTION_SKILLS" remotion-best-practices remotion-create remotion-markup remotion-render; fi
fi

# ------------------------------------------------------------------------------------------- extras outside Python
if chosen music; then
  if have audio-separator; then ok "audio-separator (already here)"
  elif [[ $DRY -eq 1 ]]; then note "would install audio-separator in its own uv environment"
  elif quietly audio-separator uv tool install "audio-separator[cpu]" --with audioread; then ok "audio-separator (its own uv environment)"
  else warn "audio-separator not installed; only songs without stems need it"; fi
fi

if [[ $DRY -eq 1 ]]; then echo; echo "Dry run: nothing was changed."; exit 0; fi
mkdir -p "$TOOLS"; tr ' ' '\n' <<<"$EXTRAS" | sed '/^$/d' > "$TOOLS/extras"

step "what you have now"
load_env
bash "$DOCTOR" --with "${EXTRAS// /,}"; RC=$?
echo
if [[ $RC -eq 0 ]]; then
  echo "Next:  ./setup.sh --smoke     a sample film of a few seconds, to prove it"
  echo "       ./start.sh             opens Claude Code here; then ask: make a one-minute explainer about ..."
  echo "Paid services are off. Each one works only after you put its key in .env (see .env.example) and ask for it."
else
  echo "Not usable yet: see the FAIL lines above, then run ./setup.sh again (it keeps what is done)."
fi
exit $RC
