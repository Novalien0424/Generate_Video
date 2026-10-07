#!/bin/zsh
# Japanese anime version of the rain scene N04-N08: Acc 8-step, CN 1.0 to the end, fixed 1024x576, anime pictures.
# N08 first (short) so the look can be checked early.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
for S in N08 N06 N07 N04 N05; do
  log "$S anime acc8 1024x576"
  python3 restyle/h3/comfy_staged.py $S --style anime --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1024x576 --control passes/$S/depth_1024 --tag anime_1024 | grep -E '"stage"|total_s|WATCHDOG'
done
log "reports + export"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag anime_1024 N04 N05 N06 N07 N08 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
nice -n 10 ~/ComfyUI-H3/.venv/bin/python restyle/h3/export_audit.py | tail -1
python3 restyle/h3/cleanup.py --apply | tail -1
log "anime done"
