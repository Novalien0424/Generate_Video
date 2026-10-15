#!/bin/zsh
# Back up / restore the project's own Claude Code skills (the third-party packs - gstack, HyperFrames,
# Remotion, media skills - are installed by their own installers and are not kept here).
#   skills/sync.sh pull      ~/.claude/skills/<name>  ->  repo skills/<name>   (then commit)
#   skills/sync.sh install   repo skills/<name>       ->  ~/.claude/skills/<name> (new machine / restore)
set -e
REPO=${0:A:h}
SKILLS=(h3-local-restyle mac-fleet render-to-real opus-video-pipeline video-doctor)
case "$1" in
  pull)    for s in $SKILLS; do rsync -a --delete --exclude __pycache__ --exclude .DS_Store ~/.claude/skills/$s/ $REPO/$s/; echo "pulled $s"; done ;;
  install) for s in $SKILLS; do mkdir -p ~/.claude/skills/$s; rsync -a --exclude __pycache__ $REPO/$s/ ~/.claude/skills/$s/; echo "installed $s"; done ;;
  *) echo "usage: skills/sync.sh pull|install"; exit 1 ;;
esac
