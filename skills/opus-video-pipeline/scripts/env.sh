# shellcheck shell=bash
# The one place that knows where this repository and its interpreter are. Bash scripts source it:
#   . "$(dirname "${BASH_SOURCE[0]}")/env.sh"
# It prints nothing and sets, for the script and what it starts:
#   VIDEO_HOME          the repository: $VIDEO_HOME, else the clone this file is in, else the clone the working
#                       directory is in, else ~/Projects/Generate_Video (the place installed skills always assumed)
#   VIDEO_PYTHON        the interpreter: $VIDEO_PYTHON, else the repository's .venv-mv, else $HYPERFRAMES_PYTHON,
#                       else python3
#   HYPERFRAMES_PYTHON  the same interpreter, under the name the HyperFrames CLI reads
#   VIDEO_ENGINE        the pinned engine, hyperframes@x.y.z (read from the course template, so there is one pin)
#   PATH                gains .tools/bin, where ./setup.sh puts only what the computer did not have

_video_repo_above() { # <folder>: the clone at or above it
  local d
  d="$(cd "$1" 2>/dev/null && pwd -P)" || return 1
  while [[ -n "$d" && "$d" != / ]]; do
    [[ -d "$d/skills/opus-video-pipeline" && -f "$d/requirements.txt" ]] && { printf '%s' "$d"; return 0; }
    d="$(dirname "$d")"
  done
  return 1
}

if [[ -z "${VIDEO_HOME:-}" ]]; then
  VIDEO_HOME="$(_video_repo_above "$(dirname "${BASH_SOURCE[0]}")" || _video_repo_above "$PWD" \
    || printf '%s' "$HOME/Projects/Generate_Video")"
fi
unset -f _video_repo_above

if [[ -z "${VIDEO_PYTHON:-}" ]]; then
  if [[ -x "$VIDEO_HOME/.venv-mv/bin/python" ]]; then VIDEO_PYTHON="$VIDEO_HOME/.venv-mv/bin/python"
  elif [[ -n "${HYPERFRAMES_PYTHON:-}" && -x "$HYPERFRAMES_PYTHON" ]]; then VIDEO_PYTHON="$HYPERFRAMES_PYTHON"
  else VIDEO_PYTHON=python3; fi
fi
HYPERFRAMES_PYTHON="$VIDEO_PYTHON"

VIDEO_ENGINE="${VIDEO_ENGINE:-$(sed -n 's/.*"engine": *"\(hyperframes@[^"]*\)".*/\1/p' \
  "$(dirname "${BASH_SOURCE[0]}")/../../course-kit/templates/course/course.json" 2>/dev/null)}"

case ":$PATH:" in
  *":$VIDEO_HOME/.tools/bin:"*) ;;
  *) [[ -d "$VIDEO_HOME/.tools/bin" ]] && PATH="$VIDEO_HOME/.tools/bin:$PATH" ;;
esac
export VIDEO_HOME VIDEO_PYTHON HYPERFRAMES_PYTHON VIDEO_ENGINE PATH
