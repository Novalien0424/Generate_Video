"""Parse SCRIPT.md (sections, TYPE, EMOTION, NARRATION, flip REMARKS)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def parse(path=ROOT / "SCRIPT.md"):
    text = re.sub(r"<!--.*?-->", "", Path(path).read_text(), flags=re.S)
    sections, cur, mode = [], None, None
    for line in text.splitlines():
        m = re.match(r"^## (\S+) \| (.+)$", line)
        if m:
            cur = {"id": m[1], "title": m[2].strip(), "type": None, "emotion": "baseline",
                   "narration": "", "remarks": [], "deck": None}
            sections.append(cur); mode = None; continue
        if cur is None:
            continue
        m = re.match(r"^(TYPE|EMOTION|DECK|NARRATION|REMARKS):\s*(.*)$", line)
        if m:
            key, val = m[1], m[2].strip()
            if key in ("NARRATION", "REMARKS"):
                mode = key
            else:
                cur[key.lower()] = val; mode = None
            continue
        if mode == "NARRATION" and line.strip():
            cur["narration"] += line.strip()
        elif mode == "REMARKS" and line.strip():
            page, emo, words = [x.strip() for x in line.split("|", 2)]
            cur["remarks"].append({"page": int(page.lstrip("p")), "emotion": emo, "text": words})
    return sections


if __name__ == "__main__":
    import json
    s = parse()
    print(len(s), "sections")
    print(sum(len(x["narration"]) + sum(len(r["text"]) for r in x["remarks"]) for x in s), "chars")
