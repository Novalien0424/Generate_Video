#!/bin/sh
# Subset Noto Sans CJK TC (Medium, Bold, Black) to the glyphs build.py drew (work/font-chars.txt).
# Source: the locally installed OTFs; nothing is downloaded. Re-run after any text change.
set -e
cd "$(dirname "$0")"
PYFT=../../../../.venv-mv/bin/pyftsubset
for w in Medium Bold Black; do
  "$PYFT" "$HOME/Library/Fonts/NotoSansCJKtc-$w.otf" --text-file=work/font-chars.txt \
    --output-file="assets/fonts/NotoTC-$w.otf" --layout-features='*' --no-hinting --name-IDs='*'
done
ls -l assets/fonts
