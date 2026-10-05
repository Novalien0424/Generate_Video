#!/bin/zsh
# log ComfyUI process memory + swap every 3 s until killed: time, rss_GB, phys_footprint_GB, swap_used
P=$(pgrep -f "python main.py --listen 127.0.0.1 --port 8188" | head -1)
while true; do
  rss=$(ps -o rss= -p $P 2>/dev/null); fp=$(footprint -p $P 2>/dev/null | awk '/phys_footprint:/{print $2,$3; exit}')
  sw=$(sysctl -n vm.swapusage | awk '{print $6}')
  echo "$(date +%T) rss=$(( ${rss:-0} / 1048576 ))GB footprint=$fp swap_used=$sw"
  sleep 3
done
