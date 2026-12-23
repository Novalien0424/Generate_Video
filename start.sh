#!/usr/bin/env bash
# Open Claude Code in this repository, with its tools on PATH and paid API keys taken out of its environment.
#   ./start.sh [claude arguments]            (--with-audio-keys first: keep the paid voice keys for a final)
#   ./start.sh --run COMMAND [ARGS...]       run one command with the same tools, without Claude Code
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export VIDEO_HOME="$ROOT"
unset VIDEO_PYTHON VIDEO_ENGINE PYTHONPATH PYTHONHOME   # another project's modules must not reach this one's Python
if [[ "${1:-}" == --run ]]; then
  shift
  [[ $# -gt 0 ]] || { sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
  . "$ROOT/skills/opus-video-pipeline/scripts/env.sh"
  exec "$@"
fi
cd "$ROOT" || exit 1
# Claude Code's installer puts it in ~/.local/bin, which a new Mac does not have on PATH.
command -v claude >/dev/null || [[ ! -x "$HOME/.local/bin/claude" ]] || PATH="$PATH:$HOME/.local/bin"
if ! command -v claude >/dev/null; then
  echo "Claude Code is not on this computer. Get it (this script does not install it for you):"
  echo "  curl -fsSL https://claude.ai/install.sh | bash      or see https://code.claude.com/docs/en/setup"
  echo "then run ./start.sh again; the first start asks you to sign in."
  exit 127
fi >&2
exec bash "$ROOT/skills/opus-video-pipeline/scripts/safe-claude.sh" "$@"
