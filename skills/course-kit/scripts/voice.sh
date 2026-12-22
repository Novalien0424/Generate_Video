#!/bin/bash
# voice.sh <unit> --max-usd N --authorized-by "TEXT" [--scenes S03,S10] [--rev NAME] [--course PATH]
# voice.sh <unit> --qa-only [--scenes S03,S10] [--rev NAME] [--course PATH]
#
# The paid narration of one unit, and the checks around it: lint, open-figure check, voice batch, plan, ElevenLabs
# takes (skills/elevenlabs-v4/scripts/el.py tts), voice check (voice_qa.py), timeline. The first recording and the
# re-voicing of named scenes are the same tool:
#   without --scenes   every scene is recorded (scenes already complete in the ledger are kept by el.py);
#   with --scenes      the named scenes are re-recorded (--retake). The old batch, plan, timeline and those scenes'
#                      takes are copied first to <unit>/work/<rev>/before/ (default rev: rev-YYYY-MM-DD), and the
#                      voice check compares each new take with its old one.
# Spending: --max-usd (the ceiling el.py enforces) and --authorized-by (the requester's own words approving this
# spend, recorded by el.py in its ledger) are required, every time; the tool never supplies them. It refuses to
# record while SCRIPT.md still holds the course's open-figure mark (course.json "open_mark").
# --qa-only skips the recording (takes already made) and needs neither.
# Stops with a STOP line and a non-zero exit when lint finds an ERROR, or the plan, the takes or the timeline fail.
# Python: $PY, else course.json "python", else python3 (needs numpy for the timeline).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
usage() { sed -n '2,3p' "$0" | sed 's/^# //'; exit 2; }
[ $# -ge 1 ] || usage
U=$1; shift
case "$U" in -*) usage ;; esac
MAX=""; AUTH=""; SCENES=""; REV="rev-$(date +%F)"; COURSE=""; QA_ONLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --max-usd) MAX=${2:-}; shift 2 ;;
    --authorized-by) AUTH=${2:-}; shift 2 ;;
    --scenes) SCENES=${2:-}; shift 2 ;;
    --rev) REV=${2:-}; shift 2 ;;
    --course) COURSE=${2:-}; shift 2 ;;
    --qa-only) QA_ONLY=1; shift ;;
    *) echo "voice.sh: unknown argument $1"; usage ;;
  esac
done
if [ $QA_ONLY = 0 ] && { [ -z "$MAX" ] || [ -z "$AUTH" ]; }; then
  echo "STOP: --max-usd and --authorized-by are both required (the requester's spend ceiling and words)"; exit 2
fi
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root) || exit 1
CPY=$(CK get python); PY=${PY:-${CPY:-python3}}
MARK=$(CK get open_mark)
EL=$(CK skill elevenlabs-v4 scripts/el.py); QA=$(CK skill elevenlabs-v4 scripts/voice_qa.py)
[ -f "$EL" ] || { echo "STOP: $EL not found (the elevenlabs-v4 skill)"; exit 1; }
UD="$C/$U"; V="$UD/work/voice"; B="$UD/work/$REV/before"
[ -f "$UD/SCRIPT.md" ] || { echo "STOP: $UD/SCRIPT.md not found"; exit 1; }

IDS=""; SS=()
if [ -n "$SCENES" ]; then
  IFS=',' read -ra SS <<< "$SCENES"
  IDS=$(printf "%s," "${SS[@]/#/$U-}"); IDS=${IDS%,}
fi

if [ $QA_ONLY = 0 ]; then
  "$PY" "$HERE/lint_script.py" --course "$C" "$U" 2>&1 | tail -3
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "STOP: lint_script.py found an ERROR; nothing recorded"; exit 1; }
  if [ -n "$MARK" ]; then
    n=$(grep -c -- "$MARK" "$UD/SCRIPT.md")
    if [ "$n" -gt 0 ]; then echo "STOP: $n line(s) of SCRIPT.md still hold the open-figure mark $MARK"; exit 1; fi
  fi
  if [ -n "$SCENES" ]; then
    mkdir -p "$B/takes"
    cp -n "$V/batch.json" "$V/plan.json" "$UD/work/timeline.json" "$B/" 2>/dev/null
    for s in "${SS[@]}"; do cp -n "$V/takes/$U-$s.mp3" "$V/takes/$U-$s.json" "$B/takes/" 2>/dev/null; done
  fi
  "$PY" "$HERE/voice_batch.py" --course "$C" "$U" > /dev/null 2>&1 || { echo "voice_batch FAILED"; exit 1; }
  python3 "$EL" plan --batch "$V/batch.json" --out "$V/plan.json" 2>&1 | grep -E "total_chars|estimated_usd"
  rc=${PIPESTATUS[0]}; [ "$rc" = 0 ] || { echo "STOP: el.py plan failed (exit $rc); nothing recorded"; exit 1; }
  if [ -n "$SCENES" ]; then
    python3 "$EL" tts --plan "$V/plan.json" --out-dir "$V/takes" --only "$IDS" --retake --max-usd "$MAX" \
      --authorized-by "$AUTH" 2>&1 | tail -$(( ${#SS[@]} + 5 )) | cut -c1-160
    rc=${PIPESTATUS[0]}
  else
    python3 "$EL" tts --plan "$V/plan.json" --out-dir "$V/takes" --max-usd "$MAX" --authorized-by "$AUTH" 2>&1 \
      | tail -25 | cut -c1-160
    rc=${PIPESTATUS[0]}
  fi
  [ "$rc" = 0 ] || { echo "STOP: el.py tts failed (exit $rc); no voice check, no timeline"; exit "$rc"; }
fi

"$PY" "$HERE/voice_qa_inputs.py" --course "$C" "$U" > /dev/null 2>&1
if [ -n "$SCENES" ]; then
  TAKES=(); AG=()
  for s in "${SS[@]}"; do
    TAKES+=("$V/takes/$U-$s.mp3")
    [ -f "$B/takes/$U-$s.mp3" ] && AG+=(--against "$B/takes/$U-$s.mp3")
  done
  OUT="$V/qa-$REV"
  "$PY" "$QA" "${TAKES[@]}" --hint "$(cat "$V/hints.txt")" --peaks "$V/peaks.json" ${AG[@]+"${AG[@]}"} --out "$OUT" > "$OUT-report.txt" 2>&1
else
  OUT="$V/qa"
  "$PY" "$QA" "$V/takes/$U"-S*.mp3 --hint "$(cat "$V/hints.txt")" --peaks "$V/peaks.json" --out "$OUT" > "$OUT-report.txt" 2>&1
fi
echo "voice_qa exit $?"
grep -E "^== |^TEXT|TAIL|FLAT|OVERDONE|RATE|TAGS|not heard|FLAG|flag" "$OUT-report.txt" | cut -c1-200
# the timeline needs STORYBOARD.md: a new unit gets it after the voice (run timeline.py <unit> then)
if [ -f "$UD/STORYBOARD.md" ]; then
  "$PY" "$HERE/timeline.py" --course "$C" "$U" 2>&1 | tail -4 | cut -c1-200
  rc=${PIPESTATUS[0]}; [ "$rc" = 0 ] || { echo "STOP: timeline.py failed (exit $rc)"; exit "$rc"; }
fi
