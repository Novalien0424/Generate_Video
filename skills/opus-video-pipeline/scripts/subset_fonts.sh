#!/bin/sh
# Subset the installed Noto CJK TC fonts to the glyphs a HyperFrames project uses -> <project>/assets/fonts/*.woff2.
#   skills/opus-video-pipeline/scripts/subset_fonts.sh videos/<slug>/hf
# Reads <project>/index.html and <project>/compositions/*.html. Re-run after any on-screen text change.
# Uses an ephemeral fonttools env through uvx (does not touch .venv-mv). Fonts come from ~/Library/Fonts.
set -e
HF="$(cd "${1:?usage: subset_fonts.sh <hyperframes project folder>}" && pwd)"
F="$HOME/Library/Fonts"
TXT="$HF/.hyperframes/glyphs.txt"
mkdir -p "$HF/.hyperframes" "$HF/assets/fonts"
python3 - "$HF" "$TXT" <<'EOF'
import sys, pathlib, string
hf, out = pathlib.Path(sys.argv[1]), sys.argv[2]
chars = set(string.printable) | set("，。、：；？！「」（）《》…—－～·｜　＋→％１２３４５６７８９０")
for p in [hf / "index.html", *sorted((hf / "compositions").glob("*.html"))]:
    if p.exists():
        chars |= {c for c in p.read_text() if ord(c) > 127}
pathlib.Path(out).write_text("".join(sorted(chars)))
print(len(chars), "glyphs")
EOF
sub() {
  uvx --quiet --from 'fonttools[woff]' pyftsubset "$F/$1" --text-file="$TXT" --flavor=woff2 \
    --layout-features='*' --output-file="$HF/assets/fonts/$2.woff2"
}
sub NotoSansCJKtc-Regular.otf sans-400
sub NotoSansCJKtc-Medium.otf sans-500
sub NotoSansCJKtc-Bold.otf sans-700
sub NotoSerifCJKtc-SemiBold.otf serif-600
sub NotoSerifCJKtc-Bold.otf serif-700
ls -la "$HF/assets/fonts"
