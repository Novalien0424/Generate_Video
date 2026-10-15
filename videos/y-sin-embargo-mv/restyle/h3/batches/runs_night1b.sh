#!/bin/zsh
# Night 1b: N04 (wide, Hai's face 44 px at 1024) at 1344x768 = memory test for 73-frame shots at H3's native size.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "N04 acc8 1344x768"
python3 restyle/h3/comfy_staged.py N04 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --size 1344x768 --control passes/N04/depth_1344 --tag acc8_1344 | grep -E '"stage"|total_s|WATCHDOG'
log "reports + export"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag acc8_1344 N04 N07 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
nice -n 10 ~/ComfyUI-H3/.venv/bin/python restyle/h3/export_audit.py | tail -1
python3 restyle/h3/cleanup.py --apply | tail -1
log "night1b done"
