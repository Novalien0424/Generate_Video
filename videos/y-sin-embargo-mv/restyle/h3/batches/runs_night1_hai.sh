#!/bin/zsh
# Night 1: Uncle Hai's shots with Acc 8 at higher resolution (smeared small faces), MPS cap 1.2 + swap watchdog.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "N07 acc8 1344x768"
python3 restyle/h3/comfy_staged.py N07 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1344x768 --control passes/N07/depth_1344 --tag acc8_1344 | grep -E '"stage"|total_s|WATCHDOG'
log "N04 acc8 1024x576"
python3 restyle/h3/comfy_staged.py N04 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1024x576 --control passes/N04/depth_1024 --tag acc8_1024 | grep -E '"stage"|total_s|WATCHDOG'
log "N07 acc8 1024x576"
python3 restyle/h3/comfy_staged.py N07 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1024x576 --control passes/N07/depth_1024 --tag acc8_1024 | grep -E '"stage"|total_s|WATCHDOG'
log "N05 acc8 1024x576"
python3 restyle/h3/comfy_staged.py N05 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1024x576 --control passes/N05/depth_1024 --tag acc8_1024 | grep -E '"stage"|total_s|WATCHDOG'
log "reports + export"
for T in acc8_1344:N07 acc8_1024:N04,N05,N07; do
  ~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag ${T%%:*} ${(s:,:)${T##*:}} 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
done
nice -n 10 ~/ComfyUI-H3/.venv/bin/python restyle/h3/export_audit.py | tail -1
python3 restyle/h3/cleanup.py --apply | tail -1
log "night1 done"
