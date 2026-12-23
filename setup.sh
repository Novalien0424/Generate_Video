#!/usr/bin/env bash
# Set up this repository for making films. Plain bash: it runs on a Mac with nothing installed, without admin rights.
#
#   ./setup.sh                      the default set: narrated explainers, free voices, pictures drawn by code
#   ./setup.sh --with speech,manim  add extras: speech manim music kokoro remotion blender upscale publish
#   ./setup.sh --check              only look: a table of what is here, what is missing and how to get it
#   ./setup.sh --smoke              make a sample film of about ten seconds, to prove the install
#   ./setup.sh --update             after a git pull: bring tools, packages and skills to this version
#   ./setup.sh --uninstall          remove what setup put in this folder (never videos/, .env or your own tools)
#   ./setup.sh --dry-run            say what an install would do, change nothing
#   ./setup.sh --skills user        link the skills into ~/.claude/skills (default: project, only this folder; none)
#   ./setup.sh --no-fonts           skip the fonts (66 MB)
#   ./setup.sh --help               this text
#
# Safe to run again: it keeps what is done and goes on after an interruption. No sudo, no change to your shell
# profile, nothing paid. It writes .tools/ .venv-mv/ and .claude/skills/ here, missing fonts in your font folder, and
# the usual caches of uv, npm and HyperFrames in your home folder. Full output: .tools/logs/setup.log
# Honours HTTPS_PROXY, UV_DEFAULT_INDEX (UV_INDEX_URL, PIP_INDEX_URL), UV_PYTHON_INSTALL_MIRROR,
# npm_config_registry and CONDA_CHANNEL_ALIAS.
# Exit: 0 usable; 1 something needed is missing or failed; 2 wrong command line; 3 refused, nothing changed.
if [ -z "${BASH_VERSION:-}" ]; then   # sh setup.sh, zsh setup.sh; or sourced from zsh
  case "${ZSH_EVAL_CONTEXT:-}" in *file*) echo "run it, do not source it: ./setup.sh"; return 2 ;; esac
  exec bash "$0" "$@"
fi
case ":$SHELLOPTS:" in *:posix:*) exec env -u POSIXLY_CORRECT bash "$0" "$@" ;; esac
[[ "${BASH_SOURCE[0]}" == "$0" ]] || { echo "run it, do not source it: ./setup.sh"; return 2; }
set -uo pipefail

SELF="${BASH_SOURCE[0]}"   # started through a link: the folder that counts is the one the script is really in
while [[ -L "$SELF" ]]; do
  L="$(readlink "$SELF")"
  case "$L" in /*) SELF="$L" ;; *) SELF="$(dirname "$SELF")/$L" ;; esac
done
ROOT="$(cd "$(dirname "$SELF")" && pwd -P)"
TOOLS="$ROOT/.tools"
VENV="$ROOT/.venv-mv"
DOCTOR="$ROOT/skills/video-doctor/scripts/doctor.sh"
LOG="$TOOLS/logs/setup.log"
ALL_EXTRAS="speech manim music kokoro remotion blender upscale publish"

# Pins. The engine's pin lives in the course template (env.sh reads it); the Python pins in requirements/lock.txt.
MAMBA_VERSION=2.10.0-1
UV_PIN=0.14.0; NODE_PIN=24.24.0; FFMPEG_PIN=8.1.2   # conda-forge versions, there for all four platforms (uv: see osx-64)
CHROME=158.0.8127.88                                # Linux: the version HyperFrames uses, from Google's own bucket
REMOTION_SKILLS=2d814248b8204fd4ee081ec67a8d334f020a3b88   # remotion-dev/skills has no tags
REMOTION_SHA=25e2b23c3649893daf341966b338522a0c37d21a61f7da3b228483b43208a78a
NOTO=https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/OTF/TraditionalChinese
JBMONO=https://raw.githubusercontent.com/JetBrains/JetBrainsMono/v2.304/fonts/ttf
INTER=https://raw.githubusercontent.com/rsms/inter/v3.19/docs/font-files
FONTS="NotoSansCJKtc-Bold.otf|$NOTO|3ee160e5015106e3ec1a394301df54fa9bbbf8a251519984aec5c0abc50840c0
NotoSansCJKtc-Black.otf|$NOTO|8d0b82a379fac186ea5ec7ebf00828a5e58c32b3a5a917298f768299707d076d
NotoSansCJKtc-Medium.otf|$NOTO|2905dd3de65d7b7de764596e2294978407986f4cc0a66c9584c5b95c5aa9572e
NotoSansCJKtc-Regular.otf|$NOTO|dce08bd4fd91aa8aa76ed8fea4b694c2dfb8550f67871e326843212ddbeb88b4
JetBrainsMono-Bold.ttf|$JBMONO|5590990c82e097397517f275f430af4546e1c45cff408bde4255dad142479dcb
Inter-SemiBold.otf|$INTER|8c1990b6012254ea2b487161697d107357dd0ee55811cfd91c8c11227bbef457"
ESRGAN=https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424

usage() { sed -n '2,20p' "$ROOT/setup.sh" | sed 's/^# \{0,1\}//'; }
ARGS=("$@")
MODE=install; WITH=""; SKILLS=project; FONTS_ON=1; DRY=0; UPDATE=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --with)      [[ $# -ge 2 ]] || { echo "--with needs names: $ALL_EXTRAS" >&2; exit 2; }
                 WITH="$WITH ${2//,/ }"; shift 2 ;;
    --with=*)    WITH="$WITH $(tr ',' ' ' <<<"${1#*=}")"; shift ;;
    --check)     MODE=check; shift ;;
    --smoke)     MODE=smoke; shift ;;
    --update)    UPDATE=1; shift ;;
    --uninstall) MODE=uninstall; shift ;;
    --dry-run)   DRY=1; shift ;;
    --skills)    SKILLS="${2:-}"; shift; [[ $# -gt 0 ]] && shift ;;
    --no-fonts)  FONTS_ON=0; shift ;;
    -h|--help)   usage; exit 0 ;;
    *) echo "unknown option: $1 (./setup.sh --help)" >&2; exit 2 ;;
  esac
done
case "$SKILLS" in project|user|none) ;; *) echo "--skills takes project, user or none" >&2; exit 2 ;; esac
for x in $WITH; do
  [[ " $ALL_EXTRAS " == *" $x "* ]] || { echo "unknown extra: $x (have: $ALL_EXTRAS)" >&2; exit 2; }
done

HAD=(); GOT=(); LACK=(); CANNOT=()   # for the summary at the end
step() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok()   { printf '  \033[32m ok \033[0m %s\n' "$*"; }
note() { printf '       %s\n' "$*"; }
warn() { printf '  \033[33mWARN\033[0m %s\n' "$*"; }
bad()  { printf '  \033[31mFAIL\033[0m %s\n' "$*"; }
refuse() { bad "$1"; shift; for l in "$@"; do note "$l"; done; exit 3; }
# Before anything else, and above all before anything is removed: is this the repository, whole?
for f in start.sh requirements/lock.txt skills/course-kit/SKILL.md skills/opus-video-pipeline/scripts/env.sh skills/video-doctor/scripts/doctor.sh; do
  [[ -f "$ROOT/$f" ]] || refuse "$ROOT is not this repository, or not all of it ($f is missing). Clone or download it again and run ./setup.sh there."
done
# The only way a folder of this clone is deleted: it must really be where its name says, inside the clone, and be no link.
inside() { [[ "$1" == "$ROOT"/?* && ! -L "$1" && "$(cd "$(dirname "$1")" 2>/dev/null && pwd -P)" == "$(dirname "$1")" ]]; }
remove() { # <path>...
  local p rc=0
  for p in "$@"; do
    [[ -e "$p" || -L "$p" ]] || continue
    if inside "$p"; then rm -rf "$p" || rc=1; else warn "left alone, it is a link or leads out of this folder: $p"; rc=1; fi
  done
  return $rc
}
had()  { ok "$*"; HAD+=("$1"); }
got()  { ok "$*"; GOT+=("$1"); }
lack() { LACK+=("$1|$2"); }   # <what> <the next command>
have() { command -v "$1" >/dev/null 2>&1; }
chosen() { [[ " $EXTRAS " == *" $1 "* ]]; }
sha_of() { if have shasum; then shasum -a 256 "$1"; else sha256sum "$1"; fi 2>/dev/null | cut -c1-64; }
mb_of() { # what a set takes on the disk, with its caches (models that come on first use not counted)
  case "$1" in
    default) echo 2000 ;; core) echo 400 ;; manim) echo 700 ;; music) echo 2000 ;; kokoro) echo 300 ;; upscale) echo 150 ;;
    speech) if [[ "$OS" == Linux ]] && have nvidia-smi; then echo 9000; else echo 2000; fi ;;
    *) echo 10 ;;
  esac
}
mb_free() { df -Pk "$ROOT" 2>/dev/null | awk 'NR==2 {print int($4 / 1024)}'; }

# ------------------------------------------------------------------------------------------- the computer
OS="$(uname -s)"; ARCH="$(uname -m)"
if [[ "$OS" == Darwin && "$ARCH" == x86_64 && "$(sysctl -n hw.optional.arm64 2>/dev/null)" == 1 ]]; then
  echo "This terminal runs under Rosetta on an Apple Silicon Mac: going on natively."
  exec arch -arm64 /bin/bash "$ROOT/setup.sh" ${ARGS[@]+"${ARGS[@]}"}
fi
WSL=0; [[ "$OS" == Linux ]] && grep -qi microsoft /proc/version 2>/dev/null && WSL=1
case "$OS-$ARCH" in
  Darwin-arm64)              PLATFORM=osx-arm64;     MAMBA_SHA=9288bb5412a65b1f71ee0651292750fe53c91bd49561707a5d4d164d6afdeb6f ;;
  Darwin-x86_64)             PLATFORM=osx-64;        UV_PIN=0.13.17   # conda-forge stopped there for Intel Macs
                             MAMBA_SHA=535116f6c9ef426f43ca9500615954951fc6f0664f98d43f0d20bc02d6ee8acf ;;
  Linux-x86_64)              PLATFORM=linux-64;      MAMBA_SHA=73ffc9f5294c552c6abf3c647a014e3076a19e6dccd01286302e923a1cba9d1d
                             CHROME_OS=linux64;      CHROME_SHA=63401333cc587645bfaeea7f0c90958b327d249251e23954a47f30112ca23d5b ;;
  Linux-aarch64|Linux-arm64) PLATFORM=linux-aarch64; MAMBA_SHA=5f052d6b83c48b49cadd4a1819600835e8d9d33052879a9b68c9880de90e4b07
                             CHROME_OS=linux-arm64;  CHROME_SHA=9f89b7ef6574e4bbf6ddda9f17f1fab5626e93d6f7d852653232d0d3554df975 ;;
  MINGW*|MSYS*|CYGWIN*) refuse "Windows itself is not supported." "Install WSL2 (run 'wsl --install' in PowerShell), open Ubuntu, clone the repository there and run ./setup.sh again." ;;
  *) refuse "not supported here: $OS on $ARCH (macOS, or Linux on x86_64 or arm64)" ;;
esac
pkg_cmd() { # <Debian names>: how this Linux installs system packages
  if have apt-get; then echo "sudo apt update && sudo apt install -y $*"
  elif have dnf; then echo "sudo dnf install -y $*"; elif have pacman; then echo "sudo pacman -S $*"
  elif have zypper; then echo "sudo zypper install $*"; else echo "your package manager: $*"; fi
}

# This clone, whatever another clone, an active conda or virtual environment, or an earlier session exported.
# Only this script's own environment changes; nothing of yours is touched.
export VIDEO_HOME="$ROOT"
unset VIDEO_ENGINE PYTHONPATH PYTHONHOME VIRTUAL_ENV CONDA_PREFIX NODE_OPTIONS UV_PYTHON UV_PROJECT_ENVIRONMENT UV_SYSTEM_PYTHON
load_env() { # asked again after each step, because each step can add what it looks for
  unset VIDEO_PYTHON HYPERFRAMES_PYTHON HYPERFRAMES_FFMPEG_PATH HYPERFRAMES_FFPROBE_PATH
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

# ------------------------------------------------------------------------------------------- --uninstall
# .tools/packs records each guide this script copied: "<place>|<skill>|<pack> <version>", the place being "project" or the
# real path of the skills folder it went to. Only what is recorded, and still carries the mark, is ever replaced or removed.
RECORDS="$(cat "$TOOLS/packs" 2>/dev/null)"
if [[ ! -f "$TOOLS/packs" && -f "$ROOT/skills-lock.json" && -d "$TOOLS" ]]; then   # the first version left the record to `npx skills`
  RECORDS="$(awk -F'"' '/^    "/ {name = $2; ref = ""} $2 == "ref" {ref = $4}
    $2 == "source" && (($4 == "heygen-com/hyperframes" && ref != "") || $4 == "./.tools/src/remotion") {print "project|" name "|first version"}' "$ROOT/skills-lock.json")"
fi
recorded() { # <place> <folder>: was this folder put there by this script?
  local rec; rec="$(awk -F'|' -v at="$1" -v s="$(basename "$2")" '$1 == at && $2 == s {print; exit}' <<<"$RECORDS")"
  [[ -n "$rec" && -d "$2" && ! -L "$2" ]] && { [[ "$rec" == *"|first version" ]] || grep -qsx "${rec##*|}" "$2/.copied-by-setup"; }
}
ours_link() { [[ -L "$1" && "$(readlink "$1")" == */skills/"$(basename "$1")" && "$(cd "$1" 2>/dev/null && pwd -P)" == "$ROOT/skills/$(basename "$1")" ]]; }
if [[ $MODE == uninstall ]]; then
  step "removing what setup put in $ROOT"
  say_rm() {
    if ! inside "$ROOT/$1"; then warn "$1 is a link or leads out of this folder: left alone, with what it points to"
    elif [[ $DRY -eq 1 ]]; then note "would remove $1"; else remove "$ROOT/$1" && ok "removed $1"; fi
  }
  if [[ -e "$ROOT/.claude/skills" ]] && ! inside "$ROOT/.claude/skills"; then
    warn ".claude/skills is a link or leads out of this folder: left alone, with what it points to"
  else
    for d in "$ROOT"/.claude/skills/*; do
      if ours_link "$d"; then [[ $DRY -eq 1 ]] || rm "$d"
      elif recorded project "$d"; then [[ $DRY -eq 1 ]] || remove "$d"
      elif [[ -e "$d" || -L "$d" ]]; then note "kept .claude/skills/$(basename "$d") (not put there by setup)"; fi
    done
    if [[ $DRY -eq 1 ]]; then note "would remove the skill links and guides in .claude/skills"
    else ok "removed the skill links and guides in .claude/skills"; rmdir "$ROOT/.claude/skills" 2>/dev/null; fi
  fi
  if [[ -f "$VENV/.made-by-setup" ]]; then say_rm .venv-mv
  elif [[ -d "$VENV" ]]; then note "kept .venv-mv (not made by setup)"; fi
  FONTS_PUT="$(cat "$TOOLS/fonts" 2>/dev/null)"
  [[ ! -e "$TOOLS" && ! -L "$TOOLS" ]] || say_rm .tools
  echo
  echo "Left alone in this folder: videos/, .env, and everything git tracks."
  [[ ! -f "$ROOT/skills-lock.json" ]] || note "skills-lock.json, written by \`npx skills\`; delete it if you did not use that yourself"
  echo "Left outside it, because other programs may use them:"
  [[ -z "${FONTS_PUT:-}" ]] || while IFS= read -r f; do note "font: $f"; done <<<"$FONTS_PUT"
  for d in "$HOME"/.claude/skills/*; do ours_link "$d" && note "skill link, now to a folder without tools: $d"; done
  while IFS='|' read -r at s _; do [[ -z "$s" || "$at" == project || ! -d "$at/$s" ]] || note "guide: $at/$s"; done <<<"$RECORDS"
  note "caches, when nothing else uses them: ~/.cache/hyperframes ~/.hyperframes ~/.npm/_npx ~/.cache/uv ~/.local/share/uv/python"
  exit 0
fi

# ------------------------------------------------------------------------------------------- may it run here?
if [[ $EUID -eq 0 ]]; then
  refuse "run it as yourself, not as root or with sudo: it needs no admin rights, and as root it would leave files you cannot change." \
    "$([[ -n "${SUDO_USER:-}" ]] && echo "./setup.sh" || echo "in a container or on a fresh server: useradd -m -s /bin/bash film, then su - film")"
fi
if [[ "$OS" == Darwin ]]; then
  MACOS="$(sw_vers -productVersion)"
  [[ "${MACOS%%.*}" -ge 13 ]] || refuse "macOS $MACOS is too old: the browser that draws the pictures needs macOS 13 or newer."
elif ls /lib/ld-musl-* >/dev/null 2>&1; then
  refuse "this Linux uses musl (Alpine): the prebuilt tools need glibc. Use Ubuntu, Debian or Fedora."
fi
impossible() { # <extra>: prints why it cannot work on this computer
  case "$PLATFORM-$1" in
    osx-64-speech|osx-64-music|osx-64-kokoro) echo "its packages have no build for Intel Macs" ;;
    osx-arm64-speech|osx-arm64-kokoro|osx-arm64-manim) [[ "${MACOS%%.*}" -ge 14 ]] || echo "its packages need macOS 14 or newer" ;;
    linux-aarch64-upscale) echo "Real-ESRGAN has no build for Linux on arm64" ;;
  esac
}
CAN=""
for x in $EXTRAS; do
  if Y="$(impossible "$x")" && [[ -n "$Y" ]]; then CANNOT+=("$x: $Y"); else CAN="$CAN $x"; fi
done
EXTRAS="${CAN# }"
for d in .tools $([[ "$SKILLS" != project ]] || echo .claude .claude/skills); do   # what is written there would land elsewhere
  [[ ! -L "$ROOT/$d" ]] || refuse "$d is a link to another folder. Take the link away$([[ $d == .tools ]] || echo ", or use --skills none"), then run ./setup.sh again."
done
if [[ $DRY -eq 0 ]]; then
  if ! mkdir -p "$TOOLS/logs" 2>/dev/null || ! touch "$TOOLS/.w" 2>/dev/null; then
    refuse "cannot write in $ROOT (a read-only folder or disk). Move the repository into your home folder and run it there."
  fi
  if ! ln -sf .w "$TOOLS/.l" 2>/dev/null || [[ ! -L "$TOOLS/.l" ]]; then
    rm -f "$TOOLS/.w" "$TOOLS/.l"
    refuse "this disk cannot hold links (an exFAT or network drive?). Move the repository to the computer's own disk."
  fi
  rm -f "$TOOLS/.w" "$TOOLS/.l"
fi

TOTAL=0; SIZES=""
for x in default $EXTRAS; do TOTAL=$((TOTAL + $(mb_of "$x"))); SIZES="$SIZES, $x $(mb_of "$x")"; done
FREE="$(mb_free)"
if [[ ! -d "$TOOLS/conda" && ! -d "$VENV" && -n "$FREE" && "$FREE" -lt "$TOTAL" ]]; then
  refuse "not enough disk space: $FREE MB are free, a new install takes up to $TOTAL MB (${SIZES#, })." "A film's working files take 1 to 3 GB more."
fi

# Everything below is shown and also kept in the log: the script runs itself once more, through tee.
if [[ $DRY -eq 0 && -z "${SETUP_LOGGED:-}" ]]; then
  [[ ! -f "$LOG" ]] || mv "$LOG" "$LOG.old"
  { echo "$(date '+%Y-%m-%d %H:%M:%S')  ./setup.sh ${ARGS[*]+"${ARGS[*]}"}"; uname -a; } > "$LOG"
  trap : INT   # Ctrl-C reaches the inner run, which says how to go on
  SETUP_LOGGED=1 bash "$ROOT/setup.sh" ${ARGS[@]+"${ARGS[@]}"} 2>&1 | tee -i -a "$LOG"
  exit "${PIPESTATUS[0]}"
fi
if [[ $DRY -eq 0 ]]; then
  if ! mkdir "$TOOLS/.lock" 2>/dev/null; then
    P="$(cat "$TOOLS/.lock/pid" 2>/dev/null)"
    [[ -n "$P" ]] && kill -0 "$P" 2>/dev/null && refuse "another ./setup.sh is running in this folder (process $P); wait for it."
    mkdir -p "$TOOLS/.lock"   # left by a run that was killed
  fi
  echo $$ > "$TOOLS/.lock/pid"
  trap 'remove "$TOOLS/.lock"' EXIT
  tr ' ' '\n' <<<"$EXTRAS" | sed '/^$/d' > "$TOOLS/extras"
  trap 'echo; echo "Stopped. Run ./setup.sh again: it goes on from here."; exit 130' INT TERM
fi

case "$ROOT/" in
  "$HOME/Library/Mobile Documents/"*|"$HOME/Library/CloudStorage/"*|*/Dropbox/*|*/"Google Drive"/*|*/GoogleDrive/*|*/OneDrive/*) SYNCED="a synced folder" ;;
  /mnt/[a-z]/*) [[ $WSL -eq 1 ]] && SYNCED="a Windows drive" ;;
  "$HOME"/Desktop/*|"$HOME"/Documents/*) [[ -e "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Desktop" ]] && SYNCED="a folder iCloud syncs" ;;
esac
if [[ -n "${SYNCED:-}" ]]; then
  warn "this is $SYNCED: thousands of small files will be uploaded, and renders are slow or fail there."
  note "better, before going on (Ctrl-C now): mv '$ROOT' ~/Generate_Video && cd ~/Generate_Video && ./setup.sh"
fi

# quietly <name> <command...>: output goes to the log; on failure the end of it is shown
quietly() {
  local out="$TOOLS/logs/$1.log"; shift
  mkdir -p "$TOOLS/logs"
  "$@" >"$out" 2>&1; local rc=$?
  { printf '\n--- %s\n' "$*"; cat "$out"; } >> "$LOG"
  [[ $rc -eq 0 ]] && return 0
  tail -8 "$out" | cut -c1-220 | sed 's/^/       | /'; return 1
}
get() { # <url> <file>: curl, else wget; goes on where an earlier try stopped
  if have curl; then
    if { : >/dev/tty; } 2>/dev/null; then curl -fL -C - --retry 4 --connect-timeout 20 --speed-limit 500 --speed-time 60 --progress-bar -o "$2" "$1" 2>/dev/tty
    else curl -fsSL -C - --retry 4 --connect-timeout 20 --speed-limit 500 --speed-time 60 -o "$2" "$1"; fi
  else wget -q -c --tries=4 --timeout=60 -O "$2" "$1"; fi
}
fetch() { # <url> <file> <sha256>: used only when its checksum matches; a part is kept for the next run
  local part="$TOOLS/part/$3"
  mkdir -p "$TOOLS/part"
  get "$1" "$part" || { [[ "$(sha_of "$part")" == "$3" ]] || { warn "not fetched: $1"; return 1; }; }
  if [[ "$(sha_of "$part")" != "$3" ]]; then   # a changed file, or a page of a login portal
    rm -f "$part"; get "$1" "$part"
    [[ "$(sha_of "$part")" == "$3" ]] || { warn "checksum does not match: $1"; rm -f "$part"; return 1; }
  fi
  mv "$part" "$2"
}
CONDA_BASE="${CONDA_CHANNEL_ALIAS:-https://conda.anaconda.org}"; CONDA_BASE="${CONDA_BASE%/}"
NET=""
online() { # asked once, and only when something has to be fetched
  if [[ -z "$NET" ]]; then
    local u="$CONDA_BASE/conda-forge/$PLATFORM/repodata.json.zst"
    if ! have curl && ! have wget; then
      NET=0; bad "neither curl nor wget is here. $(pkg_cmd curl ca-certificates)"; lack "downloads (no curl)" "$(pkg_cmd curl ca-certificates)"
    elif { have curl && curl -fsIL --max-time 25 "$u" >/dev/null 2>&1; } || { ! have curl && wget -q --spider --timeout=25 --tries=1 "$u" 2>/dev/null; }; then NET=1
    else
      NET=0; bad "no network: ${CONDA_BASE#https://} cannot be reached${HTTPS_PROXY:+ through the proxy $(sed -E 's#//[^@/]*@#//#' <<<"$HTTPS_PROXY")}. Nothing can be fetched now."
      note "behind a company proxy: export HTTPS_PROXY=http://host:port; for a mirror see skills/video-doctor/references/setup.md"
      lack "the network" "check the connection, then ./setup.sh"
    fi
  fi
  [[ $NET -eq 1 ]]
}
room() { # <MB> <for what>
  local free; free="$(mb_free)"
  [[ -z "$free" || "$free" -ge "$1" ]] && return 0
  bad "not enough disk space for $2: it needs about $1 MB, $free MB are free"; lack "$2 (disk full)" "free $(($1 - free)) MB, then ./setup.sh"
  return 1
}

# ------------------------------------------------------------------------------------------- uv, Node, FFmpeg
native() { # on Apple Silicon an Intel program (an old Homebrew in /usr/local) does not count
  [[ "$PLATFORM" != osx-arm64 ]] || ! file -bL "$(command -v "$1")" | grep -q 'Mach-O' || file -bL "$(command -v "$1")" | grep -q arm64
}
ver_ge() { [[ "$(printf '%s\n%s\n' "$2" "$1" | sort -t. -k1,1n -k2,2n -k3,3n | head -1)" == "$2" ]]; }   # <is> <needed>
uv_ok() { have uv && native uv && V="$(uv --version 2>/dev/null | awk '{print $2}')" && [[ -n "$V" ]] && ver_ge "$V" 0.5.0; }
node_ok() { have node && have npx && native node && V="$(node -p 'process.versions.node' 2>/dev/null)" && [[ -n "$V" ]] && ver_ge "$V" 22.0.0 && npx --version >/dev/null 2>&1; }
ffmpeg_ok() { have ffmpeg && have ffprobe && native ffmpeg && ffmpeg -hide_banner -encoders 2>/dev/null | grep -c ' libx264 ' >/dev/null; }
place() { local p; p="$(command -v "$1")"; [[ "$p" == "$TOOLS/"* ]] && echo "this folder's own" || echo "yours, $p"; }

# conda/.done is written last: without it the folder is half an install. (Installs of the first version had none.)
if [[ $DRY -eq 0 && -d "$TOOLS/conda" && ! -f "$TOOLS/conda/.done" ]]; then
  WHOLE=1; for l in uv node ffmpeg; do [[ -L "$TOOLS/bin/$l" && ! -x "$TOOLS/bin/$l" ]] && WHOLE=0; done
  if [[ $WHOLE -eq 1 && -d "$TOOLS/conda/conda-meta" && -n "$(ls "$TOOLS/bin" 2>/dev/null)" ]]; then touch "$TOOLS/conda/.done"
  else note "an earlier run stopped half-way: its unfinished tools are removed and fetched again"; remove "$TOOLS/conda"; fi
fi
load_env

for x in ${CANNOT[@]+"${CANNOT[@]}"}; do warn "left out, not possible on this computer: $x"; done
step "1/5 tools: uv, Node 22+, FFmpeg"
NEED=(); LINKS=()
tool() { # <name> <conda spec> <links...>: keep, renew (--update) or ask for it
  local name="$1" spec="$2"; shift 2
  if "${name}_ok"; then
    if [[ $UPDATE -eq 1 && -L "$TOOLS/bin/$name" && "$(readlink "$TOOLS/bin/$name")" == ../conda/* ]] && ! compgen -G "$TOOLS/conda/conda-meta/${spec/=/-}-*" >/dev/null; then
      note "$name: this version of the repository uses $spec"
    else
      [[ $name == ffmpeg ]] && V="$(ffmpeg -version | awk 'NR==1 {print $3}')"
      had "$name $V" "($(place "$name"))"; return
    fi
  elif have "$name"; then note "$name: $(command -v "$name") is too old, for another processor or without a part needed here; it stays as it is and this folder gets its own"
  else note "$name: missing"; fi
  NEED+=("$spec"); LINKS+=("$@")
}
tool uv "uv=$UV_PIN" uv
tool node "nodejs=$NODE_PIN" node npm npx
tool ffmpeg "ffmpeg=$FFMPEG_PIN" ffmpeg ffprobe

micromamba() { # <log name> <prefix> <spec...>: from conda-forge, in a home of its own so that it leaves no ~/.conda behind
  local log="$1" prefix="$2" verb=create; shift 2
  local mamba="$TOOLS/micromamba"
  if [[ ! -x "$mamba" ]]; then
    if [[ "$OS" == Darwin ]]; then
      fetch "$CONDA_BASE/conda-forge/$PLATFORM/micromamba-$MAMBA_VERSION.tar.bz2" "$TOOLS/mamba.tar.bz2" "$MAMBA_SHA" || return 1
      (cd "$TOOLS" && tar xjf mamba.tar.bz2 bin/micromamba && mv bin/micromamba micromamba && rm mamba.tar.bz2) || return 1
    else   # a clean Ubuntu has no bzip2: the bare program
      fetch "https://github.com/mamba-org/micromamba-releases/releases/download/$MAMBA_VERSION/micromamba-$PLATFORM" "$mamba" "$MAMBA_SHA" || return 1
      chmod +x "$mamba"
    fi
  fi
  [[ -d "$prefix/conda-meta" ]] && verb=install
  mkdir -p "$TOOLS/mamba/home"
  HOME="$TOOLS/mamba/home" MAMBA_ROOT_PREFIX="$TOOLS/mamba" quietly "$log" "$mamba" "$verb" -y --no-rc --platform "$PLATFORM" -p "$prefix" \
    --override-channels -c "$CONDA_BASE/conda-forge" "$@"
  local rc=$?
  [[ $rc -ne 0 ]] || remove "$TOOLS/mamba"   # what did arrive is kept for the next try
  return $rc
}
install_tools() {
  local l
  rm -f "$TOOLS/conda/.done"
  micromamba tools "$TOOLS/conda" "${NEED[@]}" || return 1
  for l in "${LINKS[@]}"; do ln -sf "../conda/bin/$l" "$TOOLS/bin/$l"; done
  touch "$TOOLS/conda/.done"
}
[[ $DRY -eq 1 ]] || mkdir -p "$TOOLS/bin"
if [[ ${#NEED[@]} -gt 0 ]]; then
  if [[ $DRY -eq 1 ]]; then note "would fetch ${NEED[*]} from conda-forge into .tools/ (up to 130 MB on a Mac, 200 MB on Linux)"
  elif online && room 1500 "uv, Node and FFmpeg"; then
    note "fetching ${NEED[*]} from conda-forge into .tools/ (up to 130 MB on a Mac, 200 MB on Linux; no admin rights needed)"
    if install_tools; then for x in "${NEED[@]}"; do GOT+=("${x/=/ }"); done; ok "$(printf '%s ' "${LINKS[@]}")in .tools/bin"
    else
      bad "could not fetch them. Run ./setup.sh again, or install them yourself:"
      if [[ "$OS" == Darwin ]]; then note "brew install uv node ffmpeg     (Homebrew: https://brew.sh)"
      else note "$(pkg_cmd ffmpeg); Node 22+: https://nodejs.org/en/download; uv: https://docs.astral.sh/uv/"; fi
      lack "${NEED[*]}" "./setup.sh"
    fi
  else lack "${NEED[*]}" "./setup.sh"; fi
fi
if [[ "$OS" == Linux && $DRY -eq 0 ]] && ! have caffeinate; then   # the scripts keep a Mac awake with it
  # shellcheck disable=SC2016
  printf '#!/bin/sh\n# made by setup.sh: runs the command, as macOS caffeinate does\nwhile [ "${1#-}" != "$1" ]; do shift; done\nexec "$@"\n' > "$TOOLS/bin/caffeinate"
  chmod +x "$TOOLS/bin/caffeinate"
fi
load_env

# ------------------------------------------------------------------------------------------- Python
step "2/5 Python environment (.venv-mv, Python 3.12)"
# uv does not read pip's own mirror variable
if [[ -n "${PIP_INDEX_URL:-}" && -z "${UV_DEFAULT_INDEX:-}${UV_INDEX_URL:-}" ]]; then export UV_DEFAULT_INDEX="$PIP_INDEX_URL"; fi
export UV_HTTP_TIMEOUT="${UV_HTTP_TIMEOUT:-120}"
SETS=(core); for x in speech manim music kokoro; do chosen "$x" && SETS+=("$x"); done
# shellcheck disable=SC2034   # usable() reads MODS_<set> by name
{
MODS_core="numpy scipy soundfile PIL fontTools jieba yaml edge_tts"
MODS_speech="whisperx torchaudio librosa"; MODS_manim="manim"; MODS_music="librosa"; MODS_kokoro="kokoro_onnx"
}
ours() { [[ -f "$VENV/.made-by-setup" && ! -L "$VENV" ]]; }
usable() { # does the environment already import what this set needs?
  local mods="MODS_$1"
  # shellcheck disable=SC2086
  "$VENV/bin/python" -B -W ignore -c 'import importlib, sys; [importlib.import_module(m) for m in sys.argv[1:]]' ${!mods} >/dev/null 2>&1
}
add_cairo() { # manim's compiled parts, ready made: no compiler and no Homebrew needed
  local from="$TOOLS/cairo/lib/python3.12/site-packages" to="$VENV/lib/python3.12/site-packages" p specs names="pycairo|manimpango"
  [[ "$PLATFORM" == linux-aarch64 ]] && names="$names|glcontext|moderngl"   # these come as source only for it
  specs="$(sed -nE "s/^($names)==([0-9.]+).*/\\1=\\2/p" "$ROOT/requirements/lock.txt")"
  if [[ "$(cat "$TOOLS/cairo/.done" 2>/dev/null)" != "$specs" ]]; then
    remove "$TOOLS/cairo"
    # shellcheck disable=SC2086
    micromamba cairo "$TOOLS/cairo" python=3.12 $specs || return 1
    echo "$specs" > "$TOOLS/cairo/.done"
  fi
  inside "$to" || { warn "$to leads out of this folder"; return 1; }
  while IFS= read -r p; do
    rm -rf "${to:?}/$(basename "$p")"
    # uv recognises a package by a real .dist-info folder; the libraries are found beside the original
    if [[ "$p" == *.dist-info ]]; then
      cp -R "$p" "$to/"; p="$to/$(basename "$p")/WHEEL"
      [[ -f "$p" ]] || printf 'Wheel-Version: 1.0\nGenerator: conda\nRoot-Is-Purelib: false\nTag: py3-none-any\n' > "$p"
    else ln -s "$p" "$to/"; fi
  done < <(find "$from" -maxdepth 1 | grep -iE "/_?(cairo|$names)([-.][^/]*)?$")
}
without() { # <package>: an override file that leaves it out
  printf '%s; sys_platform == "never"\n' "$1" > "$TOOLS/without-$1.txt"; echo "$TOOLS/without-$1.txt"
}
install_set() {
  # An environment this script made follows the lock. Another one gets only what is missing, so its versions stay.
  local a=()
  ours && a=(-c "$ROOT/requirements/lock.txt")
  if [[ $1 == manim ]] && ours; then add_cairo || return 1; fi
  [[ "$OS" == Linux && $1 == speech ]] && ! have nvidia-smi && a+=(--torch-backend cpu)   # without the CUDA libraries (GBs)
  # No build for Linux on arm64; WhisperX hands its audio over itself and does not need it.
  [[ "$PLATFORM" == linux-aarch64 && $1 == speech ]] && a+=(--override "$(without torchcodec)")
  quietly "python-$1" uv pip install --python "$VENV/bin/python" -r "$ROOT/requirements/$1.txt" ${a[@]+"${a[@]}"}
}

# A run that was killed while it created the environment left this mark.
if [[ $DRY -eq 0 && -f "$TOOLS/venv-started" ]]; then note "an earlier run stopped while creating it: starting it again"; remove "$VENV" "$TOOLS/venv-started"; fi
if [[ -d "$VENV" ]] && ! "$VENV/bin/python" -c '' >/dev/null 2>&1; then
  bad "the Python in .venv-mv does not run, and this script does not replace an environment. Move it away, then set up again:"
  note "mv '$VENV' '$VENV.broken' && ./setup.sh"
  lack "the Python environment (broken)" "mv '$VENV' '$VENV.broken' && ./setup.sh"
elif [[ $DRY -eq 1 ]]; then
  [[ -d "$VENV" ]] && note "keeps the environment that is there" || note "would create .venv-mv"
  for s in "${SETS[@]}"; do usable "$s" && ok "packages: $s" || note "would install requirements/$s.txt (about $(mb_of "$s") MB on disk)"; done
elif ! uv_ok; then bad "skipped: uv is missing"; lack "the Python environment" "./setup.sh"
else
  if [[ -d "$VENV" ]]; then
    ours || note "an environment is already here, not made by this script: packages are only added, none replaced on purpose"
  elif online && room 1000 "the Python environment"; then
    touch "$TOOLS/venv-started"
    if quietly venv uv venv --managed-python --python 3.12 "$VENV"; then touch "$VENV/.made-by-setup"; rm "$TOOLS/venv-started"; got "Python 3.12 environment"
    else remove "$VENV" "$TOOLS/venv-started"; bad "could not create it (uv downloads Python 3.12 from GitHub; UV_PYTHON_INSTALL_MIRROR sets a mirror)"; lack "the Python environment" "./setup.sh"; fi
  else lack "the Python environment" "./setup.sh"; fi
  if [[ -d "$VENV" ]]; then
    for s in "${SETS[@]}"; do
      if usable "$s" && ! { [[ $UPDATE -eq 1 ]] && ours; }; then had "packages: $s" "(already here)"; continue; fi
      if [[ $s == manim ]] && ! ours && ! usable manim && { ! have pkg-config || ! pkg-config --exists cairo 2>/dev/null; }; then
        warn "manim is built here in an environment of your own, and needs a compiler and cairo first"
        lack "packages: manim" "$([[ "$OS" == Darwin ]] && echo "xcode-select --install; brew install cairo pango pkg-config" || pkg_cmd build-essential pkg-config libcairo2-dev libpango1.0-dev); then ./setup.sh"; continue
      fi
      if [[ $s == speech && "$OS" == Linux ]] && ! compgen -G "/usr/lib*/libgomp.so.1" >/dev/null && ! compgen -G "/usr/lib/*/libgomp.so.1" >/dev/null; then
        warn "speech needs one small system library first: libgomp"
        lack "packages: speech" "$(pkg_cmd libgomp1); then ./setup.sh"; continue
      fi
      if ! online || ! { usable "$s" || room "$(mb_of "$s")" "packages: $s"; }; then lack "packages: $s" "./setup.sh"; continue; fi
      [[ $s == speech ]] && note "speech: about 1 GB of packages; its models come on first use"
      if install_set "$s" && usable "$s"; then got "packages: $s"; else bad "packages: $s"; lack "packages: $s" "./setup.sh (what failed is in ${LOG#$ROOT/})"; fi
    done
  fi
fi
# Inside ./start.sh a plain python3 is this environment (macOS's own opens a dialog when Apple's tools are missing).
if [[ $DRY -eq 0 ]] && ours; then
  for p in python python3; do
    # shellcheck disable=SC2016
    printf '#!/bin/sh\nexec "$(dirname "$0")/../../.venv-mv/bin/python" "$@"\n' > "$TOOLS/bin/$p"; chmod +x "$TOOLS/bin/$p"
  done
fi

# ------------------------------------------------------------------------------------------- the picture engine
load_env
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_TELEMETRY=1
step "3/5 picture engine ($VIDEO_ENGINE) and its browser"
engine() { npm_config_prefer_offline=true npx -y "$VIDEO_ENGINE" "$@"; }
engine_home() { # the folder npx keeps it in
  local p
  for p in "$(npm config get cache 2>/dev/null)"/_npx/*/node_modules/hyperframes; do
    grep -qs "\"version\": \"${VIDEO_ENGINE#*@}\"" "$p/package.json" && { echo "$p"; return 0; }
  done
  return 1
}
browser_runs() { timeout 90 "$1" --no-sandbox --headless --disable-gpu --dump-dom 'data:text/html,<p>drawn</p>' 2>"$TOOLS/logs/browser.log" | grep -c drawn >/dev/null; }
linux_browser() { # Chrome Headless Shell in .tools/browser, with the system libraries a bare Linux lacks from conda-forge
  local dir="$TOOLS/browser/$CHROME" run="$TOOLS/bin/render-browser"
  if [[ ! -f "$dir/.done" ]]; then
    fetch "https://storage.googleapis.com/chrome-for-testing-public/$CHROME/$CHROME_OS/chrome-headless-shell-$CHROME_OS.zip" "$TOOLS/browser.zip" "$CHROME_SHA" || return 1
    remove "$TOOLS/browser"; mkdir -p "$dir"
    "$VENV/bin/python" -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$TOOLS/browser.zip" "$dir" || return 1
    chmod -R u+rwX,go+rX "$dir"; chmod +x "$dir"/*/chrome-headless-shell; rm "$TOOLS/browser.zip"; touch "$dir/.done"
  fi
  cat > "$run" <<SH
#!/bin/sh
# made by setup.sh: the browser that draws the frames, with the system libraries this Linux may lack
T="\$(cd "\$(dirname "\$0")/.." && pwd)"
[ ! -d "\$T/browser-libs" ] || export LD_LIBRARY_PATH="\$T/browser-libs/lib\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}"
exec "\$T/browser/$CHROME/chrome-headless-shell-$CHROME_OS/chrome-headless-shell" "\$@"
SH
  chmod +x "$run"
  browser_runs "$run" && return 0
  note "this Linux lacks libraries the browser needs: they go into .tools/ too (about 60 MB)"
  remove "$TOOLS/browser-libs"
  micromamba browser-libs "$TOOLS/browser-libs" glib nss nspr at-spi2-core at-spi2-atk atk-1.0 dbus xorg-libxcomposite \
    xorg-libxdamage xorg-libxfixes xorg-libxrandr libgbm libxkbcommon alsa-lib expat fontconfig || return 1
  browser_runs "$run"
}
if [[ $DRY -eq 1 ]]; then note "would fetch $VIDEO_ENGINE (112 MB) and Chrome Headless Shell (about 200 MB) unless they are cached"
elif ! node_ok; then bad "skipped: Node is missing"; lack "the picture engine" "./setup.sh"
else
  if engine_home >/dev/null && engine --version >/dev/null 2>&1; then had "$VIDEO_ENGINE" "(already here)"
  elif ! online || ! room 900 "the picture engine"; then lack "$VIDEO_ENGINE" "./setup.sh"
  elif quietly engine engine --version; then got "$VIDEO_ENGINE"
  else bad "$VIDEO_ENGINE could not be fetched (npm_config_registry sets a mirror)"; lack "$VIDEO_ENGINE" "./setup.sh"; fi
  if ! engine_home >/dev/null; then lack "the render browser" "./setup.sh"
  elif [[ "$OS" == Linux ]]; then
    if [[ -n "${HYPERFRAMES_BROWSER_PATH:-}" && "$HYPERFRAMES_BROWSER_PATH" != "$TOOLS/"* ]] && browser_runs "$HYPERFRAMES_BROWSER_PATH"; then had "render browser" "(yours, $HYPERFRAMES_BROWSER_PATH)"
    elif [[ -x "$TOOLS/bin/render-browser" && -f "$TOOLS/browser/$CHROME/.done" ]] && browser_runs "$TOOLS/bin/render-browser"; then had "render browser $CHROME" "(already here)"
    elif online && room 900 "the render browser" && linux_browser; then got "render browser $CHROME" "(starts and draws)"
    else
      bad "the render browser does not start here (.tools/logs/browser.log)"; tail -3 "$TOOLS/logs/browser.log" 2>/dev/null | cut -c1-200 | sed 's/^/       | /'
      lack "the render browser" "./setup.sh; or your own: export HYPERFRAMES_BROWSER_PATH=/path/to/chrome-headless-shell"
    fi
  elif engine browser path 2>/dev/null | grep -q '^/.*chrome-headless-shell'; then had "render browser" "(already here)"
  elif online && room 900 "the render browser" && quietly browser engine browser ensure; then got "render browser"
  else bad "the render browser could not be fetched"; lack "the render browser" "./start.sh --run npx -y $VIDEO_ENGINE browser ensure"; fi
fi

step "4/5 fonts (Noto Sans CJK TC, JetBrains Mono, Inter)"
if [[ "$OS" == Darwin ]]; then FONT_HOME="$HOME/Library/Fonts"; FONT_SYSTEM=/Library/Fonts
else FONT_HOME="$HOME/.local/share/fonts"; FONT_SYSTEM=/usr/share/fonts; fi
if [[ $FONTS_ON -eq 0 ]]; then note "skipped (--no-fonts)"
else
  n_had=0; n_got=0; miss=""
  while IFS='|' read -r name base sha; do
    if compgen -G "$FONT_HOME/${name%.*}.*" >/dev/null || compgen -G "$FONT_SYSTEM/${name%.*}.*" >/dev/null; then n_had=$((n_had + 1))
    elif [[ $DRY -eq 1 ]]; then note "would fetch $name into $FONT_HOME"
    elif online && mkdir -p "$FONT_HOME" && fetch "$base/$name" "$FONT_HOME/$name" "$sha"; then
      n_got=$((n_got + 1)); echo "$FONT_HOME/$name" >> "$TOOLS/fonts"
    else miss="$miss $name"; fi
  done <<<"$FONTS"
  [[ $n_had -eq 0 ]] || had "$n_had fonts" "(already here)"
  [[ $n_got -eq 0 ]] || got "$n_got fonts" "in ${FONT_HOME/#$HOME/~}"
  [[ -z "$miss" ]] || { warn "not fetched:$miss"; lack "fonts:$miss" "./setup.sh"; }
fi

# ------------------------------------------------------------------------------------------- skills
step "5/5 skills for Claude Code ($SKILLS)"
if [[ "$SKILLS" == user ]]; then DEST="$HOME/.claude/skills"; else DEST="$ROOT/.claude/skills"; fi
pack() { # <pack> <version> <function that prints the folder holding them> <skill>...: copies a third-party pack's skills
  local name="$1" version="$2" from="$3" s want=() theirs="" src place=project; shift 3
  [[ "$SKILLS" == user ]] && place="$(cd "$DEST" 2>/dev/null && pwd -P)"
  for s in "$@"; do
    if [[ "$SKILLS" == project && -e "$HOME/.claude/skills/$s" ]]; then :   # your own copy goes first in Claude Code
    elif [[ ! -e "$DEST/$s" && ! -L "$DEST/$s" ]]; then want+=("$s")
    elif ! recorded "$place" "$DEST/$s"; then theirs="$theirs $s"
    elif [[ $UPDATE -eq 1 ]] && ! grep -qxF "$place|$s|$name $version" <<<"$RECORDS"; then want+=("$s"); fi
  done
  [[ -z "$theirs" ]] || note "left alone, this setup did not put them there:$theirs"
  if [[ ${#want[@]} -eq 0 ]]; then had "$name guides" "(already here)"
  elif [[ $DRY -eq 1 ]]; then note "would copy the $name guides: ${want[*]}"
  elif src="$("$from")" && [[ -d "$src/${want[0]}" ]]; then
    for s in "${want[@]}"; do
      if [[ -e "$DEST/$s" ]]; then   # recorded, so it is the older copy
        if [[ "$place" == project ]]; then remove "$DEST/$s" || continue; else rm -rf "${DEST:?}/$s"; fi
      fi
      cp -R "$src/$s" "$DEST/$s" && echo "$name $version" > "$DEST/$s/.copied-by-setup" || continue
      RECORDS="$(awk -F'|' -v at="$place" -v s="$s" '!($1 == at && $2 == s)' <<<"$RECORDS"; echo "$place|$s|$name $version")"
    done
    sed '/^$/d' <<<"$RECORDS" > "$TOOLS/packs"
    got "$name guides"
  else warn "the $name guides were not copied"; lack "$name guides" "./setup.sh"; fi
}
engine_skills() { local h; h="$(engine_home)" && echo "$h/dist/skills"; }   # they come with the engine
remotion_skills() {
  local d="$TOOLS/src/remotion"
  remove "$d"; mkdir -p "$d"
  { online && fetch "https://codeload.github.com/remotion-dev/skills/tar.gz/$REMOTION_SKILLS" "$d/pack.tar.gz" "$REMOTION_SHA" && tar xzf "$d/pack.tar.gz" -C "$d"; } >/dev/null || return 1
  echo "$d/skills-$REMOTION_SKILLS/skills"
}
if [[ "$SKILLS" == none ]]; then note "skipped (--skills none)"
else
  made=0; kept=""
  [[ $DRY -eq 1 ]] || mkdir -p "$DEST"
  if [[ "$SKILLS" == user ]]; then OLD="$ROOT/skills"; else OLD=../../skills; fi
  for d in "$DEST"/*; do   # links to skills this version no longer has
    [[ -L "$d" && ! -e "$d" && "$(readlink "$d")" == "$OLD/$(basename "$d")" ]] && [[ $DRY -eq 0 ]] && rm "$d"
  done
  for d in "$ROOT"/skills/*/SKILL.md; do
    s="$(basename "$(dirname "$d")")"
    if ours_link "$DEST/$s"; then made=$((made + 1))
    elif [[ -e "$DEST/$s" || -L "$DEST/$s" || ( "$SKILLS" == project && -e "$HOME/.claude/skills/$s" ) ]]; then kept="$kept $s"
    elif [[ $DRY -eq 1 ]]; then made=$((made + 1))
    elif [[ "$SKILLS" == user ]]; then ln -s "$ROOT/skills/$s" "$DEST/$s" && made=$((made + 1))
    else ln -s "../../skills/$s" "$DEST/$s" && made=$((made + 1)); fi
  done
  if [[ $DRY -eq 1 ]]; then note "would link $made skills into ${DEST/#$HOME/~}"
  else had "$made skills linked" "in ${DEST/#$HOME/~} (git pull updates them)"; fi
  [[ -z "$kept" ]] || note "left alone, you already have your own:$kept"
  pack hyperframes "${VIDEO_ENGINE#*@}" engine_skills hyperframes hyperframes-cli
  if chosen remotion; then pack remotion "$REMOTION_SKILLS" remotion_skills remotion-best-practices remotion-create remotion-markup remotion-render; fi
fi

# ------------------------------------------------------------------------------------------- extras outside Python
if chosen music; then   # its own environment, because it needs a newer torch than WhisperX
  if have audio-separator; then had "audio-separator" "($(place audio-separator))"
  elif [[ $DRY -eq 1 ]]; then note "would install audio-separator in its own environment (about 1500 MB on disk)"
  elif uv_ok && online && room 2500 "audio-separator"; then
    A=(); [[ "$OS" == Linux ]] && ! have nvidia-smi && A=(--torch-backend cpu)
    # diffq is only for Demucs models and needs a compiler; the default model does without.
    if UV_TOOL_DIR="$TOOLS/uv-tools" UV_TOOL_BIN_DIR="$TOOLS/bin" quietly audio-separator uv tool install --managed-python --python 3.12 "audio-separator[cpu]" --with audioread --overrides "$(without diffq)" ${A[@]+"${A[@]}"}; then got "audio-separator" "(in .tools/)"
    else warn "audio-separator not installed; only songs without stems need it"; lack "audio-separator" "./setup.sh"; fi
  else lack "audio-separator" "./setup.sh"; fi
fi
if chosen upscale; then
  if have realesrgan-ncnn-vulkan; then had "Real-ESRGAN" "($(place realesrgan-ncnn-vulkan))"
  elif [[ $DRY -eq 1 ]]; then note "would fetch Real-ESRGAN with its models (52 MB)"
  else
    if [[ "$OS" == Darwin ]]; then R=macos; RS=e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a
    else R=ubuntu; RS=e5aa6eb131234b87c0c51f82b89390f5e3e642b7b70f2b9bbe95b6a285a40c96; fi
    if [[ -x "$VENV/bin/python" ]] && online && fetch "$ESRGAN-$R.zip" "$TOOLS/esrgan.zip" "$RS" \
        && remove "$TOOLS/esrgan" && "$VENV/bin/python" -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$TOOLS/esrgan.zip" "$TOOLS/esrgan"; then
      rm "$TOOLS/esrgan.zip"; X="$(cd "$TOOLS/esrgan" && find . -type f -name realesrgan-ncnn-vulkan | head -1)"
      chmod +x "$TOOLS/esrgan/$X"
      # shellcheck disable=SC2016
      printf '#!/bin/sh\n# made by setup.sh: the models are beside the program\nD="$(cd "$(dirname "$0")/../esrgan/%s" && pwd)"\nexec "$D/realesrgan-ncnn-vulkan" -m "$D/models" "$@"\n' "$(dirname "$X")" > "$TOOLS/bin/realesrgan-ncnn-vulkan"
      chmod +x "$TOOLS/bin/realesrgan-ncnn-vulkan"; got "Real-ESRGAN"
    else warn "Real-ESRGAN not fetched"; lack "Real-ESRGAN" "./setup.sh"; fi
  fi
fi
if chosen blender; then
  B="$(command -v blender || true)"; [[ -z "$B" && -x /Applications/Blender.app/Contents/MacOS/Blender ]] && B=/Applications/Blender.app
  if [[ -n "$B" ]]; then had "Blender" "($B)"
  else lack "Blender (about 1 GB, not fetched by this script)" "$([[ "$OS" == Darwin ]] && echo "https://www.blender.org/download, or brew install --cask blender" || echo "https://www.blender.org/download, or sudo snap install blender --classic")"; fi
fi
if chosen publish; then
  if have ssh && have rsync; then had "ssh and rsync"
  else lack "ssh and rsync" "$(pkg_cmd openssh-client rsync)"; fi
fi

if [[ $DRY -eq 1 ]]; then echo; echo "Dry run: nothing was changed. Up to $TOTAL MB in all (${SIZES#, }); $FREE MB are free."; exit 0; fi
rmdir "$TOOLS/part" 2>/dev/null

step "what you have now"
load_env
bash "$DOCTOR" --with "${EXTRAS// /,}"; RC=$?
line() { local IFS=,; [[ $# -eq 1 ]] || printf '  %-18s %s\n' "$1" "$(shift; printf '%s, ' "$@" | sed 's/, $//')"; }
step "summary"
line "installed now" ${GOT[@]+"${GOT[@]}"}
line "already there" ${HAD[@]+"${HAD[@]}"}
line "not possible here" ${CANNOT[@]+"${CANNOT[@]}"}
if [[ ${#LACK[@]} -eq 0 ]]; then printf '  %-18s nothing\n' missing
else for x in "${LACK[@]}"; do printf '  %-18s %s\n  %-18s   next: %s\n' missing "${x%%|*}" "" "${x#*|}"; done; fi
printf '  %-18s %s\n' "full output" "${LOG#$ROOT/}"
echo
if [[ $RC -eq 0 ]]; then
  echo "Next:  ./setup.sh --smoke     a sample film of about ten seconds, to prove it"
  echo "       ./start.sh             opens Claude Code here; then ask: make a one-minute explainer about ..."
  echo "Paid services are off. Each one works only after you put its key in .env (see .env.example) and ask for it."
elif [[ -n "$EXTRAS" ]] && bash "$DOCTOR" --with "" >/dev/null; then
  echo "The default set works; an extra you asked for does not yet: do what its \"next\" line says."
else
  echo "Not usable yet: see the FAIL lines above, then run ./setup.sh again (it keeps what is done)."
fi
exit $RC
