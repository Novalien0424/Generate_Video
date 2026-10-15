#!/bin/zsh
# Night 0d: framing with CN kept on to the end (20 st), 8-step Ref2VA LoRA middle ground, N05 20 st OOM hypothesis.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "N08 base20e CN end 1.0"
python3 restyle/h3/comfy_staged.py N08 --preset base20e --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 10 --tag base20e_end1 | grep -E '"stage"|total_s'
log "N08 acc8 CN end 1.0"
python3 restyle/h3/comfy_staged.py N08 --preset acc8 --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 4 --tag acc8_end1 | grep -E '"stage"|total_s'
log "N05 base20e CN end 1.0"
python3 restyle/h3/comfy_staged.py N05 --preset base20e --seed 7 --cn-strength 1.0 --cn-end 1.0 --split-steps 10 --tag base20e_end1 | grep -E '"stage"|total_s'
log "reports"
for T in base20e_end1 acc8_end1; do
  ~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag $T $( [ $T = acc8_end1 ] && echo N08 || echo N05 N08 ) 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
done
log "night0d done"
