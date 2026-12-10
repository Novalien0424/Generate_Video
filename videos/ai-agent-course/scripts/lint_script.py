"""Lint an episode's SCRIPT.md (and STORYBOARD.md if present) before voice. Read-only.

Usage: python scripts/lint_script.py ep04 [ep05 ...]     exit 1 if any ERROR
ERROR  a PEAK phrase that is not in its scene's NARRATION exactly once (voice_batch.py asserts this);
       a scene without EMOTION / NARRATION / VISUAL; a storyboard cue that is not in that scene's narration.
WARN   a number followed by 塊 in narration (heard as money: say 個 token); 行 after a number (say 筆);
       half-width punctuation or digits in narration; a GUESS scene whose narration does not end on a question.
Added by the Fable review of 2026-12-09, which found PEAK lines that voice_batch.py would have refused."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUM = "0-9〇一二三四五六七八九十百千萬億兆兩幾"
bad = 0
for unit in sys.argv[1:]:
    src = (ROOT / unit / "SCRIPT.md").read_text()
    nars, hanzi = {}, 0
    for b in re.split(r"\n(?=## S\d+ \|)", src)[1:]:
        sid = re.match(r"## (S\d+) \|", b).group(1)
        emo = re.search(r"^EMOTION: (.+)$", b, re.M)
        m = re.search(r"NARRATION:\n(.*?)\nVISUAL:\n", b, re.S)
        if not emo or not m:
            print(f"ERROR {unit} {sid}: missing EMOTION or NARRATION/VISUAL"); bad += 1; continue
        nar = m.group(1).strip(); nars[sid] = nar
        hanzi += len(re.findall(r"[一-鿿]", nar))
        for tag, phrase, ret in re.findall(r"^PEAK: (.+?) \| (.+?) \| (.+)$", b, re.M):
            if nar.count(phrase) != 1:
                print(f"ERROR {unit} {sid}: PEAK phrase found {nar.count(phrase)} times: {phrase}"); bad += 1
        for line in re.findall(r"^PEAK: .*$", b, re.M):
            if not re.match(r"^PEAK: (.+?) \| (.+?) \| (.+)$", line):
                print(f"ERROR {unit} {sid}: malformed PEAK line: {line}"); bad += 1
        if re.search(r"^GUESS: ", b, re.M) and not re.search(r"[？?]」?$", nar):
            print(f"WARN  {unit} {sid}: GUESS scene does not end on a question: …{nar[-24:]}")
        for hit in re.findall(rf"[{NUM}]+ ?塊(?!錢)", nar):
            if not re.fullmatch(r"[一幾] ?塊", hit):
                print(f"WARN  {unit} {sid}: number + 塊 is heard as money: {hit}")
        for hit in re.findall(rf"[{NUM}]+ ?行(?![動為程銷業政])", nar):
            print(f"WARN  {unit} {sid}: number + 行 (say 筆): {hit}")
        for hit in set(re.findall(r"[一-鿿][,;:?!]|[,;:?!][一-鿿]", nar)):
            print(f"WARN  {unit} {sid}: half-width punctuation: {hit}")
        for hit in set(re.findall(r"\d[\d,.]*%?", nar)):
            print(f"WARN  {unit} {sid}: digits in narration (write as read aloud): {hit}")
    sb = ROOT / unit / "STORYBOARD.md"
    ncue = 0
    if sb.exists():
        for blk in re.split(r"\n(?=## Scene S\d+)", sb.read_text())[1:]:
            sid = re.match(r"## Scene (S\d+)", blk).group(1)
            nar = nars.get(sid, "")
            for row in re.findall(r"^\| *\d+[a-z]? *\| *(.*?) *\|", blk, re.M):
                for cue in re.findall(r"「(.*)」", row)[:1]:
                    ncue += 1
                    plain = lambda t: re.sub(r"[「」『』\s]", "", t)
                    if plain(cue) not in plain(nar):
                        print(f"ERROR {unit} {sid}: storyboard cue not in narration: 「{cue}」"); bad += 1
    print(f"-- {unit}: {len(nars)} scenes, {hanzi} hanzi, {ncue} storyboard cues checked")
sys.exit(1 if bad else 0)
