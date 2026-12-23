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
# to work through and answer with the report the paid check would have written (<NAME>.md), and exits 7.
# Until that report is there, voice.sh and voice_batch.py do not record the unit and finish.sh says NOT FACT-CHECKED.
# Exit: 0 = checked, the report is written; 7 = not checked, a checklist was written; other = failed.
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
case "$rc" in 0|7) ;; *) exit "$rc" ;; esac
# this run answers or replaces the unit's earlier unanswered checklists
CK open-checks "$U" | while IFS= read -r f; do rm -f "$f"; echo "replaced the open checklist ${f#$C/}"; done
[ "$rc" = 7 ] || exit 0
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
  echo "- [ ] Rule on every finding, then correct SCRIPT.md and FACTS.md."
  echo "- [ ] Last: save the sub-agent's report, with each ruling, as $OUTDIR/$OUT.md"
  echo
  echo "The unit counts as checked when that report exists and is newer than this file; until then it is not recorded."
} > "$T"
echo "NOT CHECKED YET: no API credential. The check for your own session to run:"
cat "$T"
echo "To complete it: work through the list above in this session, then write the report to $OUTDIR/$OUT.md"
echo "(for the paid API check: DELEGATE_API_KEY, see skills/delegate/SKILL.md)"
exit 7
