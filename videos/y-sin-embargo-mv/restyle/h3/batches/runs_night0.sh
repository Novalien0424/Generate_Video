#!/bin/zsh
# Night 0: Hai refs -> N04-N08 TaoMate (CN 1.0/1.0) -> N05 base 20 steps -> reports. Logs time + usage per stage.
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hai refs"
python3 restyle/h3/make_refs.py --master hai=master/hai_MASTER.png --looks hai --seeds 1 2
for S in N04 N05 N06 N07 N08; do
  log "$S taomate"
  python3 restyle/h3/comfy_staged.py $S --preset taomate --seed 7 --cn-strength 1.0 --cn-end 1.0 --tag taomate_cn1 | grep -E '"stage"|total_s'
done
log "N05 base20"
python3 restyle/h3/comfy_staged.py N05 --preset base20 --seed 7 --cn-strength 0.8 --cn-end 0.6 --tag base20 | grep -E '"stage"|total_s'
log "reports"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag taomate_cn1 N04 N05 N06 N07 N08 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean"
~/ComfyUI-H3/.venv/bin/python restyle/h3/night_report.py --tag base20 N05 2>&1 | grep -v -E "FutureWarning|tform.estimate|Applied providers|find model|set det-size|model ignore|input mean"
log "night0 done"
