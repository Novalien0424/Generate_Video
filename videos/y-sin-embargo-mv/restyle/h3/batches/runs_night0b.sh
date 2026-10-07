#!/bin/zsh
# Night 0b: fixes for night 0 findings. Logs time + usage per stage.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hy17club back-view ref"
python3 restyle/h3/make_refs.py --master hsiaoyun=master/hsiaoyun_MASTER.png --looks hy17club --kinds back --seeds 1 2
log "N05 taomate + staging + back ref"
python3 restyle/h3/comfy_staged.py N05 --preset taomate --seed 7 --cn-strength 1.0 --cn-end 1.0 --tag taomate_stage | grep -E '"stage"|total_s'
log "N08 taomate, CN 1.3, no head blur"
python3 restyle/h3/comfy_staged.py N08 --preset taomate --seed 7 --cn-strength 1.3 --cn-end 1.0 --control passes/N08/depth_nohb --tag taomate_cn13_nohb | grep -E '"stage"|total_s'
log "N05 base20 euler + chunked FF (memory fix)"
python3 restyle/h3/comfy_staged.py N05 --preset base20e --seed 7 --cn-strength 1.0 --cn-end 0.6 --chunk-ff 4 --tag base20e_cff | grep -E '"stage"|total_s'
log "reports"
for T in taomate_stage:N05 taomate_cn13_nohb:N08 base20e_cff:N05; do
  ~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag ${T%%:*} ${T##*:} 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean|WARN"
done
log "night0b done"
