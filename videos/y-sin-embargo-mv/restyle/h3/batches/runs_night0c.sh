#!/bin/zsh
# Night 0c: 20-step quality references with split sampling (memory resets between halves).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "N05 base20e split10 (staging + back ref)"
python3 restyle/h3/comfy_staged.py N05 --preset base20e --seed 7 --cn-strength 1.0 --cn-end 0.6 --split-steps 10 --tag base20e_split | grep -E '"stage"|total_s'
log "N08 base20e split10"
python3 restyle/h3/comfy_staged.py N08 --preset base20e --seed 7 --cn-strength 1.0 --cn-end 0.6 --split-steps 10 --tag base20e_split | grep -E '"stage"|total_s'
log "reports"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag base20e_split N05 N08 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
log "night0c done"
