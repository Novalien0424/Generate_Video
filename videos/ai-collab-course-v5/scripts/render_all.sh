#!/bin/zsh
# Render every chapter (delivery quality, fast capture OFF for macOS bug #5415, segmented capture with
# resume), then join them frame-exactly into renders/raw.mp4. Usage: render_all.sh [chNN ...]
set -e
cd "${0:A:h}/.."
export HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1 HF_SEGMENTED_CAPTURE=true
mkdir -p renders/chapters work/render-logs
chs=(${@:-$(cd hf && ls -d ch*)})
for n in $chs; do
  out=renders/chapters/$n.mp4
  if [[ -f $out && $out -nt hf/$n/index.html ]]; then echo "$n up to date"; continue; fi
  start=$(date +%s)
  (cd hf/$n && caffeinate -i npx --yes hyperframes@0.8.186 render --quality delivery --experimental-fast-capture=false \
      --workers auto -o ../../$out > ../../work/render-logs/$n.log 2>&1) || \
  (cd hf/$n && caffeinate -i npx --yes hyperframes@0.8.186 render --quality delivery --experimental-fast-capture=false \
      --workers auto --resume -o ../../$out >> ../../work/render-logs/$n.log 2>&1)
  echo "$n rendered in $(( $(date +%s) - start ))s: $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $out) frames"
done
