#!/bin/zsh
# Night 0e: Acc 8-step (Ref2VA LoRA) on the rest of the test segment -> full segment preview to compare with TaoMate.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
for S in N04 N06 N07 N05; do
  log "$S acc8"
  python3 restyle/h3/comfy_staged.py $S --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --tag acc8_end1 | grep -E '"stage"|total_s'
done
log "report"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag acc8_end1 N04 N05 N06 N07 N08 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
log "night0e done"
