#!/bin/bash
# Run one local-model job at a time on this Mac (a 12B model at 4 bits needs about 8 GB and the whole GPU).
# Usage: gpu_run.sh <command> [args...]      e.g.  gpu_run.sh ~/.venvs/course-lab/bin/python -u lab_run.py all
# First come, first served: each caller takes a ticket in $GPU_RUN_DIR/queue/ and only the oldest live ticket may
# take the lock ($GPU_RUN_DIR/lock). Stale tickets and a stale lock (holder gone) are cleared. Keeps the Mac awake
# while running. GPU_RUN_DIR defaults to ~/.cache/course-kit/gpu, so every course on this Mac shares one queue.
# Long jobs: start detached (nohup … &) writing a log, then poll the log; keep each lab part short.
[ $# -ge 1 ] || { sed -n '3p' "$0" | sed 's/^# //'; exit 2; }
DIR="${GPU_RUN_DIR:-$HOME/.cache/course-kit/gpu}"
LOCK="$DIR/lock"; Q="$DIR/queue"
mkdir -p "$Q"
ticket="$Q/$(date +%s)-$(printf '%07d' $$)"
: > "$ticket"
cleanup() { rm -f "$ticket"; if [ "$(cat "$LOCK/pid" 2>/dev/null)" = "$$" ]; then rm -rf "$LOCK"; fi; }
trap cleanup EXIT
trap 'exit 130' INT TERM
waited=0
while :; do
  for t in "$Q"/*; do
    [ -e "$t" ] || continue
    p="${t##*-}"; p=$((10#$p))
    kill -0 "$p" 2>/dev/null || rm -f "$t"
  done
  holder="$(cat "$LOCK/pid" 2>/dev/null)"
  if [ -d "$LOCK" ] && [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null; then rm -rf "$LOCK"; fi
  first="$(ls "$Q" 2>/dev/null | sort | head -1)"
  if [ "$Q/$first" = "$ticket" ] && mkdir "$LOCK" 2>/dev/null; then break; fi
  if [ $((waited % 60)) -eq 0 ]; then
    echo "gpu_run: waiting for the GPU (place $(ls "$Q" | sort | grep -n "${ticket##*/}" | cut -d: -f1) in queue; held by pid ${holder:-?}: $(cat "$LOCK/what" 2>/dev/null))" >&2
  fi
  sleep 3; waited=$((waited + 3))
done
rm -f "$ticket"
echo $$ > "$LOCK/pid"
echo "$*" > "$LOCK/what"
caffeinate -i "$@"
