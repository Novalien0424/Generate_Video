#!/bin/zsh
# Step 2: Hai's anime master in her art style (3 seeds), then her anime pictures (one edit each of her master).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hai master in her style"
python3 restyle/h3/make_refs.py --style anime --master-from hai=master/hai_MASTER.png --style-ref master_anime/hsiaoyun_ANIME_MASTER.png --seeds 1 2 3
log "hy17club anime pictures"
python3 restyle/h3/make_refs.py --style anime --master hsiaoyun=master_anime/hsiaoyun_ANIME_MASTER.png --looks hy17club --kinds face_front face_34 body back --seeds 1 2
log "step2 done"
