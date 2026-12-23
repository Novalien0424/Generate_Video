#!/bin/bash
# voice.sh <unit> --max-usd N --authorized-by "TEXT" [--scenes S03,S10] [--rev NAME] [--course PATH]
# voice.sh <unit> [--free-voice[=ENGINE:VOICE]] [--scenes S03,S10] [--rev NAME] [--course PATH]
# voice.sh <unit> --qa-only [--scenes S03,S10] [--rev NAME] [--course PATH]
#
# Which voice (coursekit.py voice-route): a course that names ElevenLabs is recorded with it, and stops when the key is
# missing. A course whose voice.provider is "free", or that names no voice on a computer without a key, gets a free
# voice (opus-video-pipeline free_voice.py: edge-tts, else an offline voice), with no ceiling and no authorization to
# give; the voice used is written to course.json so later units keep it. --free-voice switches the course to it.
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
# Python: $PY, else course.json "python", else the repository's .venv-mv (env.sh), else python3 (needs numpy for the timeline).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
E="$HERE/../../opus-video-pipeline/scripts/env.sh"; [ -f "$E" ] && . "$E"   # VIDEO_PYTHON, .tools/bin on PATH
usage() { sed -n '2,4p' "$0" | sed 's/^# //'; exit 2; }
[ $# -ge 1 ] || usage
U=$1; shift
case "$U" in -*) usage ;; esac
MAX=""; AUTH=""; SCENES=""; REV="rev-$(date +%F)"; COURSE=""; QA_ONLY=0; FREE=0; FREE_VOICE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --max-usd) MAX=${2:-}; shift 2 ;;
    --authorized-by) AUTH=${2:-}; shift 2 ;;
    --scenes) SCENES=${2:-}; shift 2 ;;
    --rev) REV=${2:-}; shift 2 ;;
    --course) COURSE=${2:-}; shift 2 ;;
    --qa-only) QA_ONLY=1; shift ;;
    --free-voice) FREE=1; shift ;;
    --free-voice=*) FREE=1; FREE_VOICE=${1#*=}; shift ;;
    *) echo "voice.sh: unknown argument $1"; usage ;;
  esac
done
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root) || exit 1
ROUTE=paid
if [ $FREE = 1 ]; then ROUTE=free
elif [ $QA_ONLY = 0 ]; then ROUTE=$(CK voice-route) || exit 1; fi
if [ "$ROUTE" = no-key ]; then
  echo "STOP: this course is voiced with ElevenLabs and ELEVENLABS_API_KEY is missing (.env, environment, Keychain); nothing recorded. To change the whole course to a free voice on purpose: voice.sh $U --free-voice"; exit 1
fi
if [ $QA_ONLY = 0 ] && [ "$ROUTE" = paid ] && { [ -z "$MAX" ] || [ -z "$AUTH" ]; }; then
  echo "STOP: --max-usd and --authorized-by are both required (the requester's spend ceiling and words)"; exit 2
fi
CPY=$(CK get python); PY=${PY:-${CPY:-${VIDEO_PYTHON:-python3}}}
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
  if [ "$ROUTE" = paid ] && [ -n "$SCENES" ] && grep -qs '"provider": "free"' "$V/takes/$U"-S*.json; then
    echo "STOP: this unit was recorded with a free voice; record all of it with ElevenLabs (leave --scenes out)"; exit 1
  fi
  if [ -n "$SCENES" ]; then
    mkdir -p "$B/takes"
    cp -n "$V/batch.json" "$V/plan.json" "$UD/work/timeline.json" "$B/" 2>/dev/null
    for s in "${SS[@]}"; do cp -n "$V/takes/$U-$s.mp3" "$V/takes/$U-$s.json" "$B/takes/" 2>/dev/null; done
  fi
  FLAGS=(); [ "$ROUTE" = free ] && FLAGS=(--free)
  "$PY" "$HERE/voice_batch.py" --course "$C" ${FLAGS[@]+"${FLAGS[@]}"} "$U" > /dev/null 2>&1 || { echo "voice_batch FAILED"; exit 1; }
fi
if [ $QA_ONLY = 0 ] && [ "$ROUTE" = free ]; then
  FV=$(CK skill opus-video-pipeline scripts/free_voice.py)
  [ -f "$FV" ] || { echo "STOP: $FV not found (the opus-video-pipeline skill)"; exit 1; }
  WANT=${FREE_VOICE:-$(CK get voice.free_voice)}
  LOG="$V/free-voice.log"
  "$PY" "$FV" takes --batch "$V/batch.json" --out-dir "$V/takes" --lang "$(CK get language)" \
    ${WANT:+--voice "$WANT"} ${IDS:+--only "$IDS"} 2>&1 | tee "$LOG" | cut -c1-300
  rc=${PIPESTATUS[0]}
  if [ "$rc" != 0 ]; then
    [ -z "$WANT" ] || echo "(this course's free voice is $WANT; another one, for the whole course: --free-voice=ENGINE:VOICE)"
    echo "STOP: no free narration (exit $rc)"; exit "$rc"
  fi
  USED=$(sed -n 's/^free voice: //p' "$LOG" | head -1)
  CK set-voice free "$USED" || exit 1
  echo "voice: $USED, free. For ElevenLabs instead: ELEVENLABS_API_KEY in .env, voice.voice_id in course.json, then coursekit.py set-voice elevenlabs"
  echo "voice check: not run for a free voice (it reads the text as written): listen once; --qa-only runs it with the speech extra"
elif [ $QA_ONLY = 0 ]; then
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

if [ "$ROUTE" = paid ]; then   # also --qa-only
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
fi
# the timeline needs STORYBOARD.md: a new unit gets it after the voice (run timeline.py <unit> then)
if [ -f "$UD/STORYBOARD.md" ]; then
  "$PY" "$HERE/timeline.py" --course "$C" "$U" 2>&1 | tail -4 | cut -c1-200
  rc=${PIPESTATUS[0]}; [ "$rc" = 0 ] || { echo "STOP: timeline.py failed (exit $rc)"; exit "$rc"; }
fi
