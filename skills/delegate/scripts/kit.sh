#!/bin/bash
# kit.sh: run `delegate.py run` with a saved kit (the brief, attachments and settings that every
# item of one kind of job shares) plus the arguments that change per item.
#
#   kit.sh KIT_FILE [delegate.py run arguments ...]
#
# KIT_FILE holds one delegate.py option per line, value after the first space; blank lines and
# lines starting with # are skipped. Paths are relative to the folder you run from (run from the
# project folder, as delegate.py expects). Arguments after KIT_FILE come later on the command
# line, so a repeated option (--model, --max-tokens) overrides the kit's.
#
#   # checks/fact-check.kit
#   --prompt-file checks/CHECK-BRIEF.md
#   --file checks/CHECKER-RULES.md
#   --file FACT-SHEET.md
#   --model fable
#   --effort high
#   --max-tokens 100000
#
#   kit.sh checks/fact-check.kit --file u03/SCRIPT.md --file u03/FACTS.md --count
#   kit.sh checks/fact-check.kit --file u03/SCRIPT.md --file u03/FACTS.md \
#       --out checks/u03-check.md --label u03-check
#   kit.sh checks/fact-check.kit --file u03/SCRIPT.md --file u03/FACTS.md --dry-run
#
# --count and --dry-run send no message (see delegate.py run --help).
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)/delegate.py"

if [ $# -lt 1 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'
  exit 0
fi
KIT=$1; shift
[ -f "$KIT" ] || { echo "kit.sh: no kit file $KIT" >&2; exit 2; }

ARGS=()
n=0
while IFS= read -r line || [ -n "$line" ]; do
  n=$((n + 1))
  line="${line#"${line%%[![:space:]]*}"}"          # strip leading space
  line="${line%"${line##*[![:space:]]}"}"          # strip trailing space
  case "$line" in ""|\#*) continue ;; esac
  case "$line" in
    --*" "*) ARGS+=("${line%% *}" "${line#* }") ;;  # option and value
    --*) ARGS+=("$line") ;;                         # a flag on its own
    *) echo "kit.sh: $KIT line $n does not start with --: $line" >&2; exit 2 ;;
  esac
done < "$KIT"

exec "$D" run "${ARGS[@]}" "$@"
