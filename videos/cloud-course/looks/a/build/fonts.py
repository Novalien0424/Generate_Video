"""Subset the three faces Look A uses to the glyphs on screen.

GenSen Rounded 2 TW (H = display, B = UI names) come from the user's installed TTCs (face 0 is the
TW variant); Noto Sans CJK TC Medium is for labels. Run after build.py (it reads work/chars.txt).
"""
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = Path("/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin")
HOME_FONTS = Path(os.path.expanduser("~/Library/Fonts"))

FACES = [
    (HOME_FONTS / "GenSenRounded2-H.ttc", 0, "GenSenRounded2TW-H.otf"),
    (HOME_FONTS / "GenSenRounded2-B.ttc", 0, "GenSenRounded2TW-B.otf"),
    (HOME_FONTS / "NotoSansCJKtc-Medium.otf", None, "NotoTC-Medium.otf"),
]


def main():
    chars = (HERE / "chars.txt").read_text()
    out = ROOT / "assets" / "fonts"
    out.mkdir(parents=True, exist_ok=True)
    for src, num, name in FACES:
        cmd = [str(PY / "pyftsubset"), str(src), f"--text-file={HERE / 'chars.txt'}",
               f"--output-file={out / name}", "--layout-features=*", "--no-hinting", "--name-IDs=*"]
        if num is not None:
            cmd.append(f"--font-number={num}")
        subprocess.run(cmd, check=True)
        print(name, (out / name).stat().st_size, "bytes")
    print(len(chars), "chars")


if __name__ == "__main__":
    main()
