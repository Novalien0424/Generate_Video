"""Subset Noto Sans CJK TC (Medium/Bold/Black) to the glyphs look C draws.

Run: /Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python tools/fonts.py   (from looks/c)
Re-run whenever on-screen text changes. Source fonts are the locally installed OTFs (no download).
"""
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PYFT = Path("/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/pyftsubset")

# Every string drawn on screen (exact wording from LOOKS.md, plus tiny UI texture).
TEXT = [
    "波波茶舖", "珍珠奶茶", "送出訂單", "訂單成立", "秒",
    "前端", "後端", "資料庫", "儲存空間",
    "第 1 集", "一個雲端產品，實際由什麼組成？", "雲端產品是怎麼跑起來的",
    "$65", "×1", "0123456789",
]


def main():
    chars = set("".join(TEXT)) | {" "}
    chars = "".join(sorted(chars))
    (HERE / "font-chars.txt").write_text(chars, encoding="utf-8")
    src = Path(os.path.expanduser("~/Library/Fonts"))
    out = ROOT / "assets/fonts"
    out.mkdir(parents=True, exist_ok=True)
    for w in ("Medium", "Bold", "Black"):
        subprocess.run([
            str(PYFT), str(src / f"NotoSansCJKtc-{w}.otf"),
            f"--text-file={HERE / 'font-chars.txt'}",
            f"--output-file={out / f'NotoTC-{w}.otf'}",
            "--layout-features=*", "--no-hinting", "--name-IDs=*",
        ], check=True)
    print(len(chars), "chars:", chars)


if __name__ == "__main__":
    main()
