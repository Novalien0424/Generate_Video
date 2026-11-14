#!/usr/bin/env bash
set -euo pipefail

project="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$project/../.." && pwd)"
output="$project/work/source-review/font-fixed"
mkdir -p "$output"
FONTCONFIG_FILE="$project/source-fontconfig.conf" caffeinate -i soffice \
  -env:UserInstallation=file:///tmp/codex-course-2026-lo-fonts \
  --headless --convert-to pdf --outdir "$output" "$project"/input/source/*.pptx
for deck in "$output"/Slides_V*.pdf; do
  pdftoppm -scale-to 960 -png "$deck" "${deck%.pdf}"
done
"$repo/.venv-mv/bin/python" - "$project" <<'PY'
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

project = Path(sys.argv[1])
root = project / "work" / "source-review" / "font-fixed"
inventory = json.loads((root.parent / "inventory.json").read_text())
for deck in inventory["decks"]:
    stem = Path(deck["file"]).stem
    info = subprocess.check_output(["pdfinfo", str(root / f"{stem}.pdf")], text=True)
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    images = sorted(root.glob(f"{stem}-[0-9]*.png"))
    assert pages == len(images) == deck["slide_count"], stem
    fonts = subprocess.check_output(["pdffonts", str(root / f"{stem}.pdf")], text=True)
    assert "NotoSansCJKtc" in fonts, f"Missing CJK font: {stem}"
    tile_width, tile_height = 480, 296
    sheet = Image.new("RGB", (tile_width * 3, tile_height * ((pages + 2) // 3)), "#e5e7eb")
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(images):
        with Image.open(path) as original:
            thumbnail = ImageOps.contain(original, (tile_width - 12, 270))
            left, top = (index % 3) * tile_width + 6, (index // 3) * tile_height + 20
            sheet.paste(thumbnail, (left, top))
            draw.text((left, top - 16), f"{stem} / page {index + 1}", fill="#111827")
    sheet.save(root / f"{stem}-contact.jpg", quality=90)
    print(f"{stem}: {pages} pages, CJK font embedded")
PY
