#!/bin/zsh
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv/restyle/h3/master
~/.venvs/mflux/bin/mflux-generate-qwen-2.1-edit --model OsaurusAI/Qwen-Image-2.1-mflux-8bit --prompt-file hai_master_prompt.txt --seed 7 17 27 37 --width 1024 --height 1024 --steps 40 --guidance 1.0 --output hai_master.png > hai_master_gen.log 2>&1
echo "[$(date +%T)] hai candidates done"
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
python3 restyle/h3/make_refs.py --master hsiaoyun=master/hsiaoyun_MASTER.png --looks hy17club --seeds 1 2
echo "[$(date +%T)] hy17club refs done"
