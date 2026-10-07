#!/bin/zsh
# Step 3 (after step 2): Hai anime master round 3 - stronger edit of his photo (seeds 21 22) + text-only (31 32).
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
log() { echo "[$(date +%T)] $*"; }
while pgrep -f runs_anime_step2.sh >/dev/null; do sleep 15; done
log "hai edit2"; python3 restyle/h3/make_refs.py --style anime --master-from hai=master/hai_MASTER.png --edit2 --seeds 21 22
log "hai text"; python3 restyle/h3/make_refs.py --style anime --master-text hai --seeds 31 32
log "step3 done"
