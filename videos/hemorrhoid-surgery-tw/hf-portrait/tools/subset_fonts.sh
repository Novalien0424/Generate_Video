#!/bin/sh
# Subset the fonts to the glyphs this project uses -> assets/fonts/*.woff2.
# Run after tools/build.py (it scans the generated compositions). Uses an ephemeral fonttools env.
set -e
HF="$(cd "$(dirname "$0")/.." && pwd)"
F="$HOME/Library/Fonts"
TXT="$HF/.hyperframes/glyphs.txt"
mkdir -p "$HF/.hyperframes" "$HF/assets/fonts"
python3 - "$HF" "$TXT" <<'EOF'
import sys, pathlib, string
hf, out = pathlib.Path(sys.argv[1]), sys.argv[2]
chars = set(string.printable) | set("，。、：；？！「」（）《》…—－～·｜　＋→％１２３４５６７８９０✓")
for p in [hf / "index.html", *sorted((hf / "compositions").glob("*.html"))]:
    chars |= {c for c in p.read_text() if ord(c) > 127}
pathlib.Path(out).write_text("".join(sorted(chars)))
print(len(chars), "glyphs")
EOF
sub() {
  uvx --quiet --from 'fonttools[woff]' pyftsubset "$1" --text-file="$TXT" --flavor=woff2 \
    --layout-features='*' --output-file="$HF/assets/fonts/$2.woff2"
}
sub "$F/NotoSansCJKtc-Regular.otf" sans-400
sub "$F/NotoSansCJKtc-Medium.otf" sans-500
sub "$F/NotoSansCJKtc-Bold.otf" sans-700
sub "$F/NotoSerifCJKtc-SemiBold.otf" serif-600
sub "$F/NotoSerifCJKtc-Bold.otf" serif-700
sub "$HF/fonts-src/Huninn-Regular.ttf" huninn-400
ls -la "$HF/assets/fonts"
