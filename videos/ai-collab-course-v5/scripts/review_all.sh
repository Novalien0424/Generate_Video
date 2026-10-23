#!/bin/zsh
# snapshot --review for every chapter: scene starts/middles, seams, phone width -> work/review/chNN/
cd "${0:A:h}/.."
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1
for d in hf/ch*(/); do
  n=${d:t}
  (cd $d && npx --yes hyperframes@0.8.186 snapshot --review --no-browser-gpu --timeout 30000 --describe false -o ../../work/review/$n > ../../work/review-$n.log 2>&1)
  echo "$n $(ls work/review/$n 2>/dev/null | wc -l | tr -d ' ') files"
done
