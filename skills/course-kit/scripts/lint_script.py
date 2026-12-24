"""Lint a unit's SCRIPT.md (and STORYBOARD.md if present) before voice. Read-only.

Usage: python lint_script.py [--course PATH] <unit> [<unit> ...]     exit 1 if any ERROR
ERROR  a PEAK phrase that is not in its scene's NARRATION exactly once (voice_batch.py asserts this);
       a scene without EMOTION / NARRATION / VISUAL; a storyboard cue that is not in that scene's narration.
WARN   a number followed by 塊 in narration (heard as money: say 個 token); 行 after a number (say 筆);
       half-width punctuation or digits in narration; a GUESS scene whose narration does not end on a question;
       a narration length outside the range course.json gives this unit (lint.hanzi_range).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

NUM = "0-9〇一二三四五六七八九十百千萬億兆兩幾"


def lint(root, cfg, unit, out=print):
    """Print the findings for one unit; return the number of ERRORs."""
    bad = 0
    src = (root / unit / "SCRIPT.md").read_text(encoding="utf-8")
    nars, hanzi = {}, 0
    for b in re.split(r"\n(?=## S\d+ \|)", src)[1:]:
        sid = re.match(r"## (S\d+) \|", b).group(1)
        emo = re.search(r"^EMOTION: (.+)$", b, re.M)
        m = re.search(r"NARRATION:\n(.*?)\nVISUAL:\n", b, re.S)
        if not emo or not m:
            out(f"ERROR {unit} {sid}: missing EMOTION or NARRATION/VISUAL"); bad += 1; continue
        nar = m.group(1).strip(); nars[sid] = nar
        hanzi += len(re.findall(r"[一-鿿]", nar))
        for tag, phrase, ret in re.findall(r"^PEAK: (.+?) \| (.+?) \| (.+)$", b, re.M):
            if nar.count(phrase) != 1:
                out(f"ERROR {unit} {sid}: PEAK phrase found {nar.count(phrase)} times: {phrase}"); bad += 1
        for line in re.findall(r"^PEAK: .*$", b, re.M):
            if not re.match(r"^PEAK: (.+?) \| (.+?) \| (.+)$", line):
                out(f"ERROR {unit} {sid}: malformed PEAK line: {line}"); bad += 1
        if re.search(r"^GUESS: ", b, re.M) and not re.search(r"[？?]」?$", nar):
            out(f"WARN  {unit} {sid}: GUESS scene does not end on a question: …{nar[-24:]}")
        for hit in re.findall(rf"[{NUM}]+ ?塊(?!錢)", nar):
            if not re.fullmatch(r"[一幾] ?塊", hit):
                out(f"WARN  {unit} {sid}: number + 塊 is heard as money: {hit}")
        for hit in re.findall(rf"[{NUM}]+ ?行(?![動為程銷業政])", nar):
            out(f"WARN  {unit} {sid}: number + 行 (say 筆): {hit}")
        for hit in set(re.findall(r"[一-鿿][,;:?!]|[,;:?!][一-鿿]", nar)):
            out(f"WARN  {unit} {sid}: half-width punctuation: {hit}")
        for hit in set(re.findall(rf"[{NUM}半幾] ?([KMGT]B)(?![A-Za-z])", nar)):
            out(f"WARN  {unit} {sid}: unit letters unspaced, the voice can read them as a Chinese word (write {' '.join(hit)}): {hit}")
        for hit in set(re.findall(r"\d[\d,.]*%?", nar)):
            out(f"WARN  {unit} {sid}: digits in narration (write as read aloud): {hit}")
    rng = coursekit.hanzi_range(cfg, unit)
    if rng and not rng[0] <= hanzi <= rng[1]:
        out(f"WARN  {unit}: {hanzi} hanzi of narration, outside this unit's range {rng[0]}–{rng[1]} (course.json)")
    sb = root / unit / "STORYBOARD.md"
    ncue = 0
    if sb.exists():
        def plain(t):
            return re.sub(r"[「」『』\s]", "", t)
        for blk in re.split(r"\n(?=## Scene S\d+)", sb.read_text(encoding="utf-8"))[1:]:
            sid = re.match(r"## Scene (S\d+)", blk).group(1)
            nar = nars.get(sid, "")
            for row in re.findall(r"^\| *\d+[a-z]? *\| *(.*?) *\|", blk, re.M):
                for cue in re.findall(r"「(.*)」", row)[:1]:
                    ncue += 1
                    if plain(cue) not in plain(nar):
                        out(f"ERROR {unit} {sid}: storyboard cue not in narration: 「{cue}」"); bad += 1
    out(f"-- {unit}: {len(nars)} scenes, {hanzi} hanzi, {ncue} storyboard cues checked")
    return bad


def main(argv):
    course, units = coursekit.pop_course(argv)
    if not units or units[0].startswith("-"):
        sys.exit(__doc__)
    root = coursekit.find_course(course)
    cfg = coursekit.load(root)
    bad = sum(lint(root, cfg, u) for u in units)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
