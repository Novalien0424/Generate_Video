#!/bin/bash
# finish_queue.sh <list file> [--course PATH]
# One lane of a render queue: finishes the units of the list (one a line; empty lines and # lines are skipped) one
# after another with finish.sh. Several lanes may share a list, so one film is checked while another renders: start
# the same command twice. A lane takes the first unit it can claim with mkdir <course>/work/finish-claims/<unit>;
# remove that folder to make the unit run again (also after a lane was killed: its claim stays). The list is read
# again before every unit, so lines appended while a lane works are picked up. One line per unit is appended to
# <course>/work/finish-status.txt:
#   <unit> final|NO-NEW-FINAL exit=<finish.sh's> <start>-<end> pass=N warn=N fail=N
# final: <unit>/renders/<unit>-final.mp4 is newer than the lane's start. The counts are the [verify] lines of
# <unit>/work/finish.log. A failed unit does not stop the lane: read the status file. Exits 0 when no unit is left to
# claim, 3 (nothing claimed) when the course's disk has less than FINISH_MIN_FREE_GB free (whole GB, default 4).
# Run each lane under caffeinate -i. No paid service.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
LIST="$1"; shift
COURSE=""; [ "${1:-}" = "--course" ] && COURSE="${2:-}"
[ -f "$LIST" ] || { echo "no list file: $LIST" >&2; exit 2; }
C=$(python3 "$HERE/coursekit.py" root ${COURSE:+--course "$COURSE"}) || exit 1
CLAIMS="$C/work/finish-claims"; STATUS="$C/work/finish-status.txt"; MIN=${FINISH_MIN_FREE_GB:-4}
mkdir -p "$CLAIMS"
START=$(mktemp) || exit 1                 # its file date is the lane's start
trap 'rm -f "$START"' EXIT

claim() {                                 # prints the first unit this lane could claim
  local x rest
  while read -r x rest || [ -n "$x" ]; do
    case "$x" in ''|'#'*) continue ;; esac
    [ -d "$C/$x" ] || { echo "$(date '+%H:%M') skipped $x: no such unit in $C" >&2; continue; }
    mkdir "$CLAIMS/$x" 2>/dev/null && { echo "$x"; return 0; }
  done < "$LIST"
  return 1
}

count() { grep -c "^\[verify\] $1" "$LOG" 2>/dev/null; }

while :; do
  FREE=$(df -Pk "$C" | awk 'NR == 2 { print int($4 / 1048576) }')
  [ "$FREE" -ge "$MIN" ] || { echo "$(date '+%H:%M') STOP: only $FREE GB free (floor $MIN GB)"; exit 3; }
  U=$(claim) || { echo "$(date '+%H:%M') no unit left to claim"; exit 0; }
  B=$(date '+%H:%M'); LOG="$C/$U/work/finish.log"
  echo "$B $U"
  bash "$HERE/finish.sh" "$U" --course "$C" < /dev/null; R=$?
  K=NO-NEW-FINAL
  [ -n "$(find "$C/$U/renders/$U-final.mp4" -newer "$START" 2>/dev/null)" ] && K=final
  P=$(count PASS); W=$(count WARN); F=$(count FAIL)
  echo "$U $K exit=$R $B-$(date '+%H:%M') pass=${P:-0} warn=${W:-0} fail=${F:-0}" | tee -a "$STATUS"
done
