"""Apply the tail fades a voice check proposes: the `fix: ffmpeg ... -af "afade=..."` lines of its report. Local only.

Usage: python fix_tails.py [--course PATH] <unit> [<unit> ...] [--rev NAME] [--dry-run]

Reports read (voice.sh writes them, voice_qa.py prints a fix line under a TAIL STRAY SOUND finding):
  without --rev   <unit>/work/voice/qa-report.txt and every qa-<rev>-report.txt beside it, oldest first;
  --rev NAME      only <unit>/work/voice/qa-NAME-report.txt (a revised film: the first recording's report no
                  longer describes the takes that were re-recorded).
--dry-run prints what would be done and changes nothing (no copy, no ffmpeg).

For each fix line the take keeps its name and its timing file (a fade changes no time). The take as recorded is
kept beside it as <take>.pre-fade.mp3 and the fade is made from that copy, so the take is encoded once more, not
once per run. Safe to run twice: a fix line is skipped when
  - the take's .pre-fade.mp3 is newer than the report (already faded after this report);
  - the take itself is newer than the report (re-recorded since: run voice.sh <unit> --qa-only again);
  - its filter is not a single tail fade (afade=t=out:st=...:d=...) or its take is not inside the unit's folder.
An existing .pre-fade.mp3 is reused as the source when the take's timing .json is not newer than it (the same
recording, faded before); otherwise it is replaced by a copy of the current take.
After a fade, run timeline.py <unit> again: narration.wav is made from the takes.
Exit 1 when a take named in a report is missing or a fade fails.
"""
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

AFADE = re.compile(r"afade=t=out:st=\d+(?:\.\d+)?:d=\d+(?:\.\d+)?")


def parse_fix(line):
    """(take path, filter, bitrate) of one report line holding `fix: ffmpeg ...`, or None."""
    i = line.find("fix: ffmpeg")
    if i < 0:
        return None
    try:
        words = shlex.split(line[i + len("fix: "):])
    except ValueError:
        return None
    opts = {}
    for k in ("-i", "-af", "-b:a"):
        if k in words and words.index(k) + 1 < len(words):
            opts[k] = words[words.index(k) + 1]
    if "-i" not in opts or "-af" not in opts:
        return None
    return opts["-i"], opts["-af"], opts.get("-b:a", "128k")


def reports(unit_dir, rev=None):
    """The voice-check reports of a unit to read, oldest first."""
    v = unit_dir / "work" / "voice"
    if rev:
        return [v / f"qa-{rev}-report.txt"]
    found = [p for p in [v / "qa-report.txt", *v.glob("qa-*-report.txt")] if p.is_file()]
    return sorted(set(found), key=lambda p: p.stat().st_mtime)


def plan(course, unit, rev=None):
    """[(report, take, filter, bitrate, verdict)] for one unit, verdict "fade" or a reason to skip."""
    unit_dir = (course / unit).resolve()
    out = []
    for rep in reports(course / unit, rev):
        if not rep.is_file():
            out.append((rep, None, "", "", f"report not found: {rep}"))
            continue
        seen = set()
        for line in rep.read_text(encoding="utf-8", errors="replace").splitlines():
            fix = parse_fix(line)
            if not fix or fix[:2] in seen:
                continue
            seen.add(fix[:2])
            src, af, kbps = fix
            take = Path(src) if Path(src).is_absolute() else course / src
            take = take.resolve()
            keep = take.with_name(take.stem + ".pre-fade.mp3")
            if not AFADE.fullmatch(af):
                verdict = f"not a single tail fade, skipped: {af}"
            elif unit_dir not in take.parents or take.name.endswith(".pre-fade.mp3"):
                verdict = f"not a take of {unit}, skipped: {take}"
            elif not take.is_file():
                verdict = "missing"
            elif keep.is_file() and keep.stat().st_mtime >= rep.stat().st_mtime:
                verdict = "already faded after this report"
            elif take.stat().st_mtime > rep.stat().st_mtime:
                verdict = f"re-recorded after {rep.name}: run voice.sh {unit} --qa-only again"
            else:
                verdict = "fade"
            out.append((rep, take, af, kbps, verdict))
    return out


def fade(take, af, kbps):
    """Fade one take in place from its .pre-fade.mp3 copy; True on success."""
    keep = take.with_name(take.stem + ".pre-fade.mp3")
    timing = take.with_suffix(".json")
    reuse = keep.is_file() and timing.is_file() and timing.stat().st_mtime <= keep.stat().st_mtime
    made = not reuse
    if made:
        shutil.copyfile(take, keep)          # a fresh mtime: marks "faded after this report"
    else:
        os.utime(keep)
    tmp = take.with_name(take.stem + ".faded.mp3")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(keep), "-af", af, "-c:a", "libmp3lame",
                        "-b:a", kbps, str(tmp)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode != 0 or not tmp.is_file() or tmp.stat().st_size == 0:
        tmp.unlink(missing_ok=True)
        if made:
            keep.unlink(missing_ok=True)     # the take is untouched; leave no marker
        print(r.stderr.strip()[-400:])
        return False
    os.replace(tmp, take)
    return True


def run(course, unit, rev=None, dry=False):
    """Apply (or with dry, print) the fades of one unit; return the number of failures."""
    faded = bad = skipped = 0
    for rep, take, af, kbps, verdict in plan(course, unit, rev):
        name = take.name if take else "-"
        if verdict == "fade":
            if dry:
                print(f"{unit}: would fade {name} ({af}) from {rep.name}")
                faded += 1
            elif fade(take, af, kbps):
                print(f"{unit}: faded {name} ({af}); unfaded copy {take.stem}.pre-fade.mp3")
                faded += 1
            else:
                print(f"{unit}: FADE FAILED {name}")
                bad += 1
        else:
            print(f"{unit}: {name}: {verdict}")
            skipped += 1
            bad += verdict == "missing" or verdict.startswith("report not found")
    word = "would be faded" if dry else "faded"
    print(f"-- {unit}: {faded} take(s) {word}, {skipped} skipped")
    if faded and not dry:
        print(f"   now run timeline.py {unit} again (narration.wav is made from the takes)")
    return bad


def main(argv):
    course, args = coursekit.pop_course(argv)
    rev, dry, units = None, False, []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--rev" and i + 1 < len(args):
            rev, i = args[i + 1], i + 2
            continue
        if a == "--dry-run":
            dry = True
        elif a.startswith("-"):
            sys.exit(__doc__)
        else:
            units.append(a)
        i += 1
    if not units:
        sys.exit(__doc__)
    root = coursekit.find_course(course)
    bad = sum(run(root, u, rev, dry) for u in units)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
