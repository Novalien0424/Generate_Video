#!/usr/bin/env bash
# Open Claude Code in this repository, with its tools on PATH and paid API keys taken out of its environment.
#   ./start.sh [claude arguments]            (--with-audio-keys first: keep the paid voice keys for a final)
#   ./start.sh --run COMMAND [ARGS...]       run one command with the same tools, without Claude Code
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export VIDEO_HOME="$ROOT"
unset VIDEO_PYTHON VIDEO_ENGINE
if [[ "${1:-}" == --run ]]; then
  shift
  [[ $# -gt 0 ]] || { sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
  . "$ROOT/skills/opus-video-pipeline/scripts/env.sh"
  exec "$@"
fi
cd "$ROOT" || exit 1
exec bash "$ROOT/skills/opus-video-pipeline/scripts/safe-claude.sh" "$@"
