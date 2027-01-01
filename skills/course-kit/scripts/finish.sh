#!/bin/bash
# finish.sh <unit> [--course PATH] [--allow-stand-ins]
# After every group of a new film (chapters made first), or every changed group of a revised film, is built and
# accepted: tests the chapters (chapters.py --check: each name fits its share of the line; only when the storyboard
# has a chapters: line or work/chapters.json exists), rebuilds every group against the current
# timeline (so each group's narration slice and sound events carry the new film offsets, also in groups whose
# picture did not change) in turn, checks them all at the same time (HFGROUP_SLOTS engine calls at once, 6 when
# unset; each group's output waits in a temp folder and goes into the log in group order), makes the bed and
# effects stems again (sound.py: a rebuild rewrites the sfx-events files the stems were made from, and deliver.py
# refuses stems older than them), then renders, joins, composes and verifies the film (deliver.py all). Stops before
# any build when the chapter test fails, before any render when a group fails its build or check or sound.py fails,
# and exits with deliver.py's own status (a failed delivery prints "STOP: deliver.py failed"). Log:
# <unit>/work/finish.log. No paid service. A unit whose fact check is still an unanswered checklist gets a
# NOT FACT-CHECKED line at the end (the status stays deliver.py's). --allow-stand-ins goes to deliver.py.
# Python: $PY, else course.json "python", else the repository's .venv-mv (env.sh), else python3.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
E="$HERE/../../opus-video-pipeline/scripts/env.sh"; [ -f "$E" ] && . "$E"   # VIDEO_PYTHON, .tools/bin on PATH
[ $# -ge 1 ] || { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
U="$1"; shift
COURSE=""; ALLOW=()
while [ $# -gt 0 ]; do
  case "$1" in
    --course) COURSE="${2:-}"; shift; [ $# -eq 0 ] || shift ;;
    --allow-stand-ins) ALLOW=(--allow-stand-ins); shift ;;
    *) shift ;;
  esac
done
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root) || exit 1
CPY=$(CK get python); PY=${PY:-${CPY:-${VIDEO_PYTHON:-python3}}}
LOG="$C/$U/work/finish.log"; mkdir -p "$(dirname "$LOG")"; : > "$LOG"
if grep -q '^chapters:' "$C/$U/STORYBOARD.md" 2>/dev/null || [ -f "$C/$U/work/chapters.json" ]; then
  out=$("$PY" "$HERE/chapters.py" --course "$C" "$U" --check 2>&1); rc=$?; echo "$out" >> "$LOG"
  [ $rc = 0 ] || { echo "STOP: chapter test failed, nothing built: $(echo "$out" | tail -1)" | tee -a "$LOG"; exit 1; }
  echo "$out" | grep -E '^(note: |chapters: ok)'
fi
GROUPS_=$("$PY" -c "import json,sys; print(' '.join(g['id'] for g in json.load(open(sys.argv[1]))['groups']))" "$C/$U/work/timeline.json")
echo "groups: $GROUPS_" | tee -a "$LOG"
bad=0
# Builds run in turn (about a second each); the checks mostly wait on the browser, so they run side by side.
export HFGROUP_SLOTS="${HFGROUP_SLOTS-6}"
T=$(mktemp -d) || exit 1
trap 'rm -rf "$T"' EXIT
# Background checks ignore Ctrl-C: end them, then die of the same signal so that a queue lane stops too.
trap 'kill $(jobs -p) 2>/dev/null; trap - INT; kill -INT $$' INT
trap 'kill $(jobs -p) 2>/dev/null; trap - TERM; kill -TERM $$' TERM
BUILT=""
for G in $GROUPS_; do
  "$PY" "$HERE/hfgroup.py" --course "$C" build "$U" "$G" >> "$LOG" 2>&1 || { echo "BUILD FAILED $G" | tee -a "$LOG"; bad=1; continue; }
  BUILT="$BUILT $G"
done
for G in $BUILT; do "$PY" "$HERE/hfgroup.py" --course "$C" check "$U" "$G" > "$T/$G.txt" 2>&1 & done
wait
for G in $BUILT; do
  out=$(cat "$T/$G.txt"); echo "$out" >> "$LOG"
  echo "$G: $(echo "$out" | grep -m1 '^ok:') errors=$(echo "$out" | grep -c '\[error\]') warnings=$(echo "$out" | grep -c '\[warning\]')" | tee -a "$LOG"
  echo "$out" | grep -q '^ok: True' || bad=1
  echo "$out" | grep '^\[error\] swallowed code' && bad=1   # the engine's ok does not cover it
done
[ $bad = 0 ] || { echo "STOP: a group failed its build or check; nothing rendered" | tee -a "$LOG"; exit 1; }
# The stems are made for one set of events files: the rebuild above rewrote them, so make the stems again.
"$PY" "$HERE/sound.py" --course "$C" "$U" >> "$LOG" 2>&1 \
  || { echo "STOP: sound.py failed (see $LOG); nothing rendered" | tee -a "$LOG"; exit 1; }
echo "sound: bed.wav and sfx.wav made again" | tee -a "$LOG"
caffeinate -i "$PY" "$HERE/deliver.py" --course "$C" "$U" all ${ALLOW[@]+"${ALLOW[@]}"} 2>&1 | tee -a "$LOG" | tail -40
rc=${PIPESTATUS[0]}
[ "$rc" = 0 ] || echo "STOP: deliver.py failed (exit $rc; see $LOG)" | tee -a "$LOG"
CK open-checks "$U" | while IFS= read -r f; do echo "NOT FACT-CHECKED: $U ($f is a checklist without its report)" | tee -a "$LOG"; done
exit "$rc"
