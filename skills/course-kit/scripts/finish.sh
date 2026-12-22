#!/bin/bash
# finish.sh <unit> [--course PATH]
# After every changed group of a revised film is rebuilt and accepted: rebuilds every group against the current
# timeline (so each group's narration slice and sound events carry the new film offsets, also in groups whose
# picture did not change), checks each, then renders, joins, composes and verifies the film (deliver.py all).
# Stops before any render when a group fails its build or check. Log: <unit>/work/finish.log. No paid service.
# Python: $PY, else course.json "python", else python3.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
U="$1"; shift
COURSE=""; [ "${1:-}" = "--course" ] && COURSE="${2:-}"
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root) || exit 1
CPY=$(CK get python); PY=${PY:-${CPY:-python3}}
LOG="$C/$U/work/finish.log"; mkdir -p "$(dirname "$LOG")"; : > "$LOG"
GROUPS_=$("$PY" -c "import json,sys; print(' '.join(g['id'] for g in json.load(open(sys.argv[1]))['groups']))" "$C/$U/work/timeline.json")
echo "groups: $GROUPS_" | tee -a "$LOG"
bad=0
for G in $GROUPS_; do
  "$PY" "$HERE/hfgroup.py" --course "$C" build "$U" "$G" >> "$LOG" 2>&1 || { echo "BUILD FAILED $G" | tee -a "$LOG"; bad=1; continue; }
  out=$("$PY" "$HERE/hfgroup.py" --course "$C" check "$U" "$G" 2>&1); echo "$out" >> "$LOG"
  echo "$G: $(echo "$out" | grep -m1 '^ok:') errors=$(echo "$out" | grep -c '\[error\]') warnings=$(echo "$out" | grep -c '\[warning\]')" | tee -a "$LOG"
  echo "$out" | grep -q '^ok: True' || bad=1
done
[ $bad = 0 ] || { echo "STOP: a group failed its build or check; nothing rendered" | tee -a "$LOG"; exit 1; }
caffeinate -i "$PY" "$HERE/deliver.py" --course "$C" "$U" all 2>&1 | tee -a "$LOG" | tail -40
