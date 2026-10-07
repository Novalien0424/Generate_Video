#!/bin/zsh
# Hai's anime pictures (one edit each of hai_ANIME_MASTER), then the anime rain scene (runs_anime.sh).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hai anime pictures"
python3 restyle/h3/make_refs.py --style anime --master hai=master_anime/hai_ANIME_MASTER.png --looks hai --seeds 1 2
log "pictures done"
restyle/h3/batches/runs_anime.sh
