#!/bin/zsh
# One-shot finishing pass: frame check -> assemble -> compose -> verify -> transition audit -> AI export -> Drive.
# Usage: zsh blender/tools/finalize.sh   (from the project root). Stops at the first failure.
set -e
P=~/Projects/Generate_Video/videos/y-sin-embargo-mv
PY=~/Projects/Generate_Video/.venv-mv/bin/python
S=~/.claude/skills/opus-video-pipeline/scripts
DRIVE="$HOME/Library/CloudStorage/GoogleDrive-novalien@gmail.com/我的雲端硬碟/AI_Stuff/AI_Video/Y_sin_embargo_MV_動畫音樂影片"
cd $P

echo "== 1. every shot has every cut frame"
$PY - <<'EOF'
import json, os, sys
shots = json.load(open("story/SHOTLIST.json"))["shots"]
bad = []
for s in shots:
    m = json.load(open(f"renders/meta/{s['id']}.json"))
    miss = [f for f in range(m["cut_first"], m["cut_last"] + 1) if not os.path.exists(f"renders/shots/{s['id']}/f_{f:04d}.png")]
    n = int(round(s["end"] * 24)) - int(round(s["start"] * 24))
    if miss or m["n"] != n:
        bad.append((s["id"], len(miss), m["n"], n))
print("missing:", bad or "none")
sys.exit(1 if bad else 0)
EOF

echo "== 2. assemble + compose + verify"
caffeinate -i $PY blender/tools/assemble.py --src shots --width 1920 --crf 12 | tail -1
$PY $S/compose.py --video renders/raw.mp4 --audio work/master.wav --out renders/final.mp4 | tail -2
$PY $S/verify.py --final renders/final.mp4 --master work/master.wav --timeline work/timeline_nov.json --qa-dir renders/qa | grep -E "PASS|WARN|FAIL"
$PY blender/tools/transition_audit.py --src shots

echo "== 3. AI hand-off package (retired rev-1 shots moved aside, not deleted)"
mkdir -p deliverables/_retired_rev1
for d in deliverables/ai_shots/S3[0-9](N) deliverables/ai_shots/S4[0-2](N); do
  mv "$d" deliverables/_retired_rev1/
done
caffeinate -i $PY blender/tools/export_clips.py | tail -1
cp renders/final.mp4 deliverables/MV_Y_sin_embargo_blender_1080p.mp4
cp story/STORY.md story/SHOTLIST.md story/SHOTLIST.json story/SELF_REVIEW.md deliverables/story/
ffmpeg -y -loglevel error -i renders/final.mp4 -vf scale=1280:-2 -c:v libx264 -crf 26 -c:a aac -b:a 160k -movflags +faststart renders/preview_720p.mp4

echo "== 4. Drive sync (retired rev-1 shot folders moved into _retired_rev1 on Drive too)"
mkdir -p "$DRIVE/_retired_rev1"
for d in "$DRIVE"/ai_shots/S3[0-9](N) "$DRIVE"/ai_shots/S4[0-2](N); do
  mv "$d" "$DRIVE/_retired_rev1/"
done
rsync -a --exclude "_retired_rev1" deliverables/ "$DRIVE/"
ls -la "$DRIVE/MV_Y_sin_embargo_blender_1080p.mp4"
echo "FINALIZE_DONE"
