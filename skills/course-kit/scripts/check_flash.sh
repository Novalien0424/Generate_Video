#!/bin/bash
# check_flash.sh <film.mp4> <seconds> [<seconds> …]
# For each time verify flags as a "one-frame flash": pulls frames n-2 … n+2 around it (n = round(seconds · fps)),
# prints the RMSE of each neighbour pair and the RMSE across the flagged frame (n-1 vs n+1), then one word:
#   flash  n differs from both neighbours while n-1 and n+1 are alike (across under half the smaller neighbour pair)
#   move   the difference across n is as large as the neighbour pairs (a fast camera move or a cut): no fault
#   still  nothing changes around n (all pairs under 0.01)
# Frames and a strip to look at stay in $CHECK_FLASH_DIR (default: a new temporary folder, printed). Needs ffmpeg,
# ffprobe and ImageMagick's magick. RMSE values are normalised (0 = identical, 1 = opposite).
set -u
[ $# -ge 2 ] || { sed -n '2p' "$0" | sed 's/^# //'; exit 2; }
F="$1"; shift
[ -f "$F" ] || { echo "no such film: $F" >&2; exit 2; }
for t in ffmpeg ffprobe magick; do command -v $t >/dev/null || { echo "needs $t on PATH" >&2; exit 2; }; done
D="${CHECK_FLASH_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/check_flash.XXXXXX")}"; mkdir -p "$D"
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$F")
rmse() {  # normalised RMSE of two images (magick compare exits 1 when they differ: not an error)
  magick compare -metric RMSE "$1" "$2" null: 2>&1 | sed -n 's/.*(\([0-9.e+-]*\)).*/\1/p' | head -1
}
for s in "$@"; do
  n=$(python3 -c "import sys; from fractions import Fraction as Q; print(round(float(sys.argv[1]) * Q(sys.argv[2])))" "$s" "$FPS")
  lo=$((n - 2)); [ $lo -lt 0 ] && lo=0
  P="$D/f$n"
  ffmpeg -nostdin -hide_banner -loglevel error -y -i "$F" -map 0:v:0 \
    -vf "select='between(n,$lo,$((n + 2)))',scale=640:-2" -fps_mode passthrough -start_number $lo "$P-%d.png"
  if [ ! -f "$P-$((n - 1)).png" ] || [ ! -f "$P-$n.png" ] || [ ! -f "$P-$((n + 1)).png" ]; then
    echo "$s s (frame $n): needs a frame on each side inside the film: skipped"; continue
  fi
  pairs=""
  for a in $(seq $lo $((n + 1))); do
    [ -f "$P-$((a + 1)).png" ] && pairs="$pairs ${a}-$((a + 1)) $(rmse "$P-$a.png" "$P-$((a + 1)).png")"
  done
  before=$(rmse "$P-$((n - 1)).png" "$P-$n.png"); after=$(rmse "$P-$n.png" "$P-$((n + 1)).png")
  across=$(rmse "$P-$((n - 1)).png" "$P-$((n + 1)).png")
  word=$(python3 -c "
import sys; b, a, x = map(float, sys.argv[1:])
print('still' if max(b, a, x) < 0.01 else 'flash' if x < 0.5 * min(b, a) else 'move')" "$before" "$after" "$across")
  strip=(); for a in $(seq $lo $((n + 2))); do [ -f "$P-$a.png" ] && strip+=("$P-$a.png"); done
  magick "${strip[@]}" +append "$D/strip-f$n.jpg" 2>/dev/null
  echo "$s s (frame $n): pairs$pairs | across $((n - 1))-$((n + 1)) $across | $word"
done
echo "frames and strips: $D"
