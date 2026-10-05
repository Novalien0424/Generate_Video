#!/bin/zsh
cd ~/Projects/Generate_Video/videos/y-sin-embargo-mv
python3 restyle/h3/comfy_staged.py N08 --preset taomate --seed 7 --refs-dir refs_smoke --cn-strength 1.0 --cn-end 1.0 --tag t1_cn1_end1
python3 restyle/h3/comfy_staged.py N08 --preset taomate --seed 7 --refs-dir refs_smoke --cn-strength 1.0 --cn-end 1.0 --control passes/N06/depth --tag t2_wrongctl
