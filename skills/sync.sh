#!/bin/zsh
# Back up / restore the project's own Claude Code skills (the third-party packs - HyperFrames, Remotion,
# media skills - are installed by their own installers and are not kept here).
#   skills/sync.sh pull      ~/.claude/skills/<name>  ->  repo skills/<name>   (then commit)
#   skills/sync.sh install   repo skills/<name>       ->  ~/.claude/skills/<name> (mirror: removes files gone from the repo)
#   skills/sync.sh status    list differences between the two copies
# A skill's LOCAL.md (this machine's hosts, accounts and standing decisions; ignored by git) is never copied,
# overwritten or deleted in either direction. A listed skill whose source folder is missing is skipped with a notice.
set -e
REPO=${0:A:h}
SKILLS=(mac-fleet render-to-real opus-video-pipeline video-doctor elevenlabs-v4 suno publish-course higgsfield blender-shots vortex-portal openai-image delegate course-kit)
SKIP=(--exclude __pycache__ --exclude .DS_Store --exclude LOCAL.md)
case "$1" in
  pull)    for s in $SKILLS; do
             [[ -d ~/.claude/skills/$s ]] || { echo "skipped $s (no ~/.claude/skills/$s)"; continue; }
             rsync -a --delete $SKIP ~/.claude/skills/$s/ $REPO/$s/; echo "pulled $s"
           done ;;
  install) for s in $SKILLS; do
             [[ -d $REPO/$s ]] || { echo "skipped $s (no skills/$s in this repository)"; continue; }
             mkdir -p ~/.claude/skills/$s; rsync -a --delete $SKIP $REPO/$s/ ~/.claude/skills/$s/; echo "installed $s"
           done ;;
  status)  for s in $SKILLS; do
             [[ -d $REPO/$s && -d ~/.claude/skills/$s ]] || { echo "skipped $s (missing on one side)"; continue; }
             diff -rq -x __pycache__ -x .DS_Store -x LOCAL.md $REPO/$s ~/.claude/skills/$s && echo "same $s"
           done; true ;;
  *) echo "usage: skills/sync.sh pull|install|status"; exit 1 ;;
esac
