#!/bin/zsh
# Anime masters: candidates for Hsiao-yun (from the user's Mars photos) and Uncle Hai (from his photoreal master).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
log "hsiaoyun from mars_3"; python3 restyle/h3/make_refs.py --style anime --master-from hsiaoyun=source_mars/mars_3.png --seeds 1 2 3
log "hsiaoyun from mars_2"; python3 restyle/h3/make_refs.py --style anime --master-from hsiaoyun=source_mars/mars_2.png --seeds 11 12
log "hai from hai_MASTER"; python3 restyle/h3/make_refs.py --style anime --master-from hai=master/hai_MASTER.png --seeds 1 2 3
log "masters done"
