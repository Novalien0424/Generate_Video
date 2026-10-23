#!/bin/zsh
# Concatenate chapter renders (identical encoder settings) into renders/raw.mp4 and assert frame count.
set -e
cd "${0:A:h}/.."
rm -f work/chapters.txt
for f in renders/chapters/ch*.mp4; do echo "file '../$f'" >> work/chapters.txt; done
ffmpeg -v error -y -f concat -safe 0 -i work/chapters.txt -c copy renders/raw.mp4
want=$(python3 -c "import json;print(json.load(open('work/timeline.json'))['total_f'])")
got=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 renders/raw.mp4)
echo "raw.mp4 frames $got (timeline $want)"
[[ $got == $want ]]
