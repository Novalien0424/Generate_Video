#!/bin/bash
# fact_check.sh <unit> [--dry | --count] [--out NAME] [--course PATH] [extra file ...]
#
# Independent fact check of one unit's script on the Claude API, from files alone, through the delegate skill
# (delegate.py run). It attaches, in this order: the course's fact sheets (course.json fact_check.sheets),
# <unit>/SCRIPT.md, <unit>/FACTS.md and any extra files (lab records, an earlier check report); the prompt is the
# course's brief (fact_check.brief) or the kit's templates/briefs/fact-check.md. It prints what it will attach
# before anything is sent, and refuses a file that course.json marks as local-only (fact_check.local_only).
# Model, effort and output length: course.json fact_check (defaults fable, high, 100000).
#   --dry     print the attachments and the command, send nothing (needs no credential)
#   --count   delegate.py's exact token count and price estimate, nothing sent (needs the API credential)
#   --out     report name (default <unit>-check-YYYY-MM-DD) → <course>/<fact_check.out_dir>/<NAME>.md
# Without an API credential nothing is sent: it writes <NAME>.todo.md, the same check for the model of your own session
# to run (a fresh sub-agent that did not write the script), and exits 0. The script is then NOT checked yet.
# Tool-bound checks (lint, recounts, pictures, web pages) stay local: the report lists them under
# "Needs a local check".
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
E="$HERE/../../opus-video-pipeline/scripts/env.sh"; [ -f "$E" ] && . "$E"   # .tools/bin on PATH
[ $# -ge 1 ] || { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
U=$1; shift
MODE=send; OUT=""; COURSE=""; EXTRA=()
while [ $# -gt 0 ]; do
  case "$1" in
    --dry) MODE=dry; shift ;;
    --count) MODE=count; shift ;;
    --out) OUT=$2; shift 2 ;;
    --course) COURSE=$2; shift 2 ;;
    *) EXTRA+=("$1"); shift ;;
  esac
done
CK() { python3 "$HERE/coursekit.py" "$@" ${COURSE:+--course "$COURSE"}; }
C=$(CK root)
LIST=$(CK fact-files "$U" ${EXTRA[@]+"${EXTRA[@]}"}) || exit 1
PROMPT=""; ARGS=()
while IFS= read -r f; do
  if [ -z "$PROMPT" ]; then PROMPT=$f; ARGS+=(--prompt-file "$f"); else ARGS+=(--file "$f"); fi
done <<< "$LIST"
MODEL=$(CK get fact_check.model); EFFORT=$(CK get fact_check.effort); MAXTOK=$(CK get fact_check.max_tokens)
OUTDIR="$C/$(CK get fact_check.out_dir)"
OUT=${OUT:-$U-check-$(date +%F)}
D=$(CK skill delegate scripts/delegate.py)
echo "fact check of $U: model $MODEL, effort $EFFORT"
echo "prompt:    ${PROMPT#$C/}"
while IFS= read -r f; do [ "$f" = "$PROMPT" ] || echo "attaching: ${f#$C/}"; done <<< "$LIST"
if [ "$MODE" = dry ]; then
  echo "would run: $D run ${ARGS[*]} --model $MODEL --effort $EFFORT --max-tokens $MAXTOK --out $OUTDIR/$OUT.md --label $OUT"
  exit 0
fi
[ -f "$D" ] || { echo "STOP: $D not found (the delegate skill)"; exit 1; }
if [ "$MODE" = count ]; then exec "$D" run "${ARGS[@]}" --model "$MODEL" --effort "$EFFORT" --count; fi
mkdir -p "$OUTDIR"
rc=0
"$D" run "${ARGS[@]}" --model "$MODEL" --effort "$EFFORT" --max-tokens "$MAXTOK" --out "$OUTDIR/$OUT.md" --label "$OUT" || rc=$?
[ "$rc" = 7 ] || exit "$rc"
T="$OUTDIR/$OUT.todo.md"   # 7 = delegate.py found no credential
{
  echo "# Fact check of $U: still to do"
  echo
  echo "There is no Claude API credential here, so nothing was sent. Run it in your own session:"
  echo
  echo "- [ ] Start a fresh sub-agent that did not write the script (a strong model, by name)."
  echo "- [ ] Give it this brief: $PROMPT"
  echo "- [ ] And these files, all of them, in this order:"
  while IFS= read -r f; do [ "$f" = "$PROMPT" ] || echo "  - $f"; done <<< "$LIST"
  echo "- [ ] Save its report as $OUTDIR/$OUT.md"
  echo "- [ ] Rule on every finding, then correct SCRIPT.md and FACTS.md before the voice is recorded."
} > "$T"
echo "NOT CHECKED YET: no API credential. The check for your own session to run:"
cat "$T"
echo "(for the paid API check: DELEGATE_API_KEY, see skills/delegate/SKILL.md)"
