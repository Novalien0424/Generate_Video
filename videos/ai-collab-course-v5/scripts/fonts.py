"""Subset Noto Sans CJK TC (4 weights) to every character the film uses (HTML + captions + script)."""
import json, os, subprocess
from pathlib import Path
from script_io import ROOT

def main():
    txt = (ROOT / "work/used-text.txt").read_text()
    txt += "".join(c["text"] for c in json.loads((ROOT / "work/captions.json").read_text()))
    txt += (ROOT / "SCRIPT.md").read_text() + (ROOT / "work/dialogue-v11.json").read_text()
    chars = set(txt) | {chr(c) for c in range(0x20, 0x7f)} | set("，。、；：！？「」『』（）…—・→✓✗①②③④⏸＊＝％＋")
    chars = "".join(sorted(ch for ch in chars if ch.isprintable()))
    (ROOT / "work/font-chars.txt").write_text(chars)
    home = os.path.expanduser("~/Library/Fonts")
    for w in ("Regular", "Medium", "Bold", "Black"):
        subprocess.run([str(ROOT / "../../.venv-mv/bin/pyftsubset"), f"{home}/NotoSansCJKtc-{w}.otf",
                        f"--text-file={ROOT / 'work/font-chars.txt'}", f"--output-file={ROOT / f'hf/shared/assets/fonts/NotoTC-{w}.otf'}",
                        "--layout-features=*", "--no-hinting", "--name-IDs=*"], check=True)
    print(len(chars), "chars subset")

if __name__ == "__main__":
    main()
