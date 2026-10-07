#!/bin/zsh
# Anime reference pictures: each one ONE edit of the chosen anime master (2 seeds, best kept).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hy17club anime pictures"
python3 restyle/h3/make_refs.py --style anime --master hsiaoyun=master_anime/hsiaoyun_ANIME_MASTER.png --looks hy17club --kinds face_front face_34 body back --seeds 1 2
log "hai anime pictures"
python3 restyle/h3/make_refs.py --style anime --master hai=master_anime/hai_ANIME_MASTER.png --looks hai --seeds 1 2
log "refs done"
