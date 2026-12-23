#!/bin/bash
# scaffold.sh <unit> [--course PATH]
# For a unit whose STORYBOARD.md is written: rebuilds the timeline (timeline.py), runs the on-screen strings check
# (storyboard_strings.py), makes every group project that does not exist yet (hfgroup.py new; an existing
# <unit>/hf/<G> is left alone), and prints one line per group, "<unit> <group> <scenes> <frames>" (scenes comma-
# separated, frames = the group's dur_f), ready for the builder messages. When work/bed-map.json is missing or still the
# template it drafts one (draft_bed_map.py <unit> --write): the director reads the draft before the finish run, which
# stops without a map. Stops before any group project when the timeline or the draft fails. Exit 1 when the strings
# check printed anything or a scaffold failed. Log of hfgroup.py: <unit>/work/scaffold.log.
# Python: $PY, else course.json "python", else the repository's .venv-mv (env.sh), else python3. No render, no paid
# service.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
E="$HERE/../../opus-video-pipeline/scripts/env.sh"; [ -f "$E" ] && . "$E"   # VIDEO_PYTHON, .tools/bin on PATH
usage() { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
[ $# -ge 1 ] || usage
U="$1"; shift
case "$U" in -*) usage ;; esac
COURSE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --course) COURSE=${2:-}; shift 2 ;;
    *) echo "scaffold.sh: unknown argument $1"; usage ;;
  esac
done
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root) || exit 1
CPY=$(CK get python); PY=${PY:-${CPY:-${VIDEO_PYTHON:-python3}}}
[ -f "$C/$U/STORYBOARD.md" ] || { echo "STOP: $C/$U/STORYBOARD.md not found"; exit 1; }
LOG="$C/$U/work/scaffold.log"; mkdir -p "$(dirname "$LOG")"; : > "$LOG"

out=$("$PY" "$HERE/timeline.py" --course "$C" "$U" 2>&1); rc=$?
echo "$out" >> "$LOG"; echo "$out" | tail -2 | cut -c1-200
[ $rc = 0 ] || { echo "STOP: timeline.py failed (see $LOG)"; exit 1; }

bad=0
python3 "$HERE/storyboard_strings.py" --course "$C" "$U" 2>&1 | cut -c1-200
[ "${PIPESTATUS[0]}" = 0 ] || bad=1

if ! python3 "$HERE/draft_bed_map.py" --course "$C" "$U" --check >> "$LOG" 2>&1; then
  python3 "$HERE/draft_bed_map.py" --course "$C" "$U" --write \
    || { echo "STOP: no music map ($U/work/bed-map.json): fix the fault above first"; exit 1; }
fi

LINES=$("$PY" -c '
import json, sys
for g in json.load(open(sys.argv[1], encoding="utf-8"))["groups"]:
    print(g["id"], ",".join(g["scenes"]), g["dur_f"])
' "$C/$U/work/timeline.json") || { echo "STOP: cannot read $C/$U/work/timeline.json"; exit 1; }

while read -r G SC F; do
  if [ ! -e "$C/$U/hf/$G" ]; then
    "$PY" "$HERE/hfgroup.py" --course "$C" new "$U" "$G" >> "$LOG" 2>&1 \
      || { echo "SCAFFOLD FAILED $U $G (see $LOG)"; bad=1; continue; }
  fi
  echo "$U $G $SC $F"
done <<< "$LINES"
exit $bad
