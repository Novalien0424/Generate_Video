#!/usr/bin/env bash
# Pinned local copies of the surveyed third-party video toolkits (MIT code; bundled assets and
# vendored code keep their own licences).
# They are cloned outside ~/.claude/skills so their own SKILL.md files never auto-load;
# the opus-video-pipeline routes into them (references/style-menu.md) and the project
# contract still owns approvals, spend and timing.
#
#   toolkits.sh list                  status of every toolkit
#   toolkits.sh install <name|all>    clone/checkout the pinned commit (no npm install)
#   toolkits.sh deps <name>           install its npm deps with --ignore-scripts (when a build needs it)
#   toolkits.sh path <name>           print the local path
#
# Bump a pin: update the SHA below, run `install`, re-read its SKILL.md/README for changes,
# and record the date in references/tool-selection.md.
set -euo pipefail

ROOT="${VIDEO_TOOLKITS_DIR:-$HOME/.local/share/video-toolkits}"

# name|repo|sha|entry file (read first)
PINS="take-one|talsiach/take-one|02809449b6f7af838dc85ff0726c0019ebbc158b|SKILL.md
cinetic|Leonxlnx/cinetic|bee5d7807205d5543472c38312507f9bf366cbbf|README.md
claude-animation-base|JohnHeibel/ClaudeAnimationBase|0ac8bf2b31942376cb6b8c4074715595d512acd2|ANIMATION_GUIDE.md
huashu-art-motion|alchaincyf/huashu-art-motion|2571ee0a9a0467c4d99e935ea9e0fadda19210b0|SKILL.md
pdoom-video|mexicat/pdoom-video|fa164b74fd0b26a99375715b619c55b4a0fb3d05|README.md"

usage() { sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }

pin() { # name -> "repo sha entry"
  local line
  line=$(printf '%s\n' "$PINS" | grep "^$1|") || { echo "unknown toolkit: $1 (see: $0 list)" >&2; exit 2; }
  IFS='|' read -r _ repo sha entry <<<"$line"
  echo "$repo $sha $entry"
}

install_one() {
  local name=$1 p repo sha entry dir
  p=$(pin "$name") || exit $?
  read -r repo sha entry <<<"$p"
  dir="$ROOT/$name"
  mkdir -p "$ROOT"
  if [ ! -d "$dir/.git" ]; then
    git clone -q --filter=blob:none "https://github.com/$repo" "$dir"
  fi
  if ! git -C "$dir" cat-file -e "$sha^{commit}" 2>/dev/null; then
    git -C "$dir" fetch -q origin
  fi
  git -C "$dir" -c advice.detachedHead=false checkout -q "$sha"
  echo "ok   $name @ ${sha:0:7} -> $dir (read $entry)"
}

case "${1:-}" in
  list)
    printf '%s\n' "$PINS" | while IFS='|' read -r name repo sha entry; do
      dir="$ROOT/$name"
      if [ -d "$dir/.git" ]; then
        head=$(git -C "$dir" rev-parse HEAD)
        [ "$head" = "$sha" ] && st="ok" || st="drift (${head:0:7})"
        [ -d "$dir/node_modules" ] && st="$st +deps"
      else
        st="missing"
      fi
      printf '%-22s %-34s %s  %s\n' "$name" "$repo" "${sha:0:7}" "$st"
    done ;;
  install)
    [ -n "${2:-}" ] || usage 2
    if [ "$2" = all ]; then
      printf '%s\n' "$PINS" | cut -d'|' -f1 | while read -r n; do install_one "$n"; done
    else
      install_one "$2"
    fi ;;
  deps)
    [ -n "${2:-}" ] || usage 2
    pin "$2" >/dev/null || exit $?
    dir="$ROOT/$2"; [ -d "$dir/.git" ] || install_one "$2"
    # --ignore-scripts: third-party postinstall hooks never run implicitly. Puppeteer/playwright
    # renderers then need a browser: point PUPPETEER_EXECUTABLE_PATH at Chrome/Chromium.
    # cinetic installs per film (new-film.sh); it has no root package.json.
    if [ -f "$dir/package-lock.json" ]; then
      (cd "$dir" && npm ci --ignore-scripts --no-audit --no-fund)
    elif [ -f "$dir/package.json" ]; then
      (cd "$dir" && npm install --ignore-scripts --no-audit --no-fund)
    else
      echo "$2 has no package.json at its root; it installs per project (see style-menu.md)" >&2
    fi ;;
  path)
    [ -n "${2:-}" ] || usage 2
    pin "$2" >/dev/null; echo "$ROOT/$2" ;;
  -h|--help|"") usage 0 ;;
  *) usage 2 ;;
esac
