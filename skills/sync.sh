#!/bin/zsh
# Back up / restore the project's own Claude Code skills (the third-party packs - gstack, HyperFrames,
# Remotion, media skills - are installed by their own installers and are not kept here).
#   skills/sync.sh pull      ~/.claude/skills/<name>  ->  repo skills/<name>   (then commit)
#   skills/sync.sh install   repo skills/<name>       ->  ~/.claude/skills/<name> (mirror: removes files gone from the repo)
#   skills/sync.sh status    list differences between the two copies
set -e
REPO=${0:A:h}
SKILLS=(mac-fleet render-to-real opus-video-pipeline video-doctor elevenlabs-v4 suno publish-course higgsfield blender-shots vortex-portal openai-image)
case "$1" in
  pull)    for s in $SKILLS; do rsync -a --delete --exclude __pycache__ --exclude .DS_Store ~/.claude/skills/$s/ $REPO/$s/; echo "pulled $s"; done ;;
  install) for s in $SKILLS; do mkdir -p ~/.claude/skills/$s; rsync -a --delete --exclude __pycache__ --exclude .DS_Store $REPO/$s/ ~/.claude/skills/$s/; echo "installed $s"; done ;;
  status)  for s in $SKILLS; do diff -rq -x __pycache__ -x .DS_Store $REPO/$s ~/.claude/skills/$s && echo "same $s"; done; true ;;
  *) echo "usage: skills/sync.sh pull|install|status"; exit 1 ;;
esac
