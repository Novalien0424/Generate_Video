#!/usr/bin/env python3
"""Free the disk space of finished films: list or remove what the next finish.sh run makes again by itself.

    python tidy_units.py COURSE u01 [u02 ...] [--apply]      # without --apply: only the list and the sizes
    python tidy_units.py COURSE --all-finished [--apply]     # every unit that has its final film

Removes, per unit with renders/<unit>-final.mp4:
    work/bed.wav, work/sfx.wav                 sound.py makes them
    renders/<unit>-final.mix.wav               compose.py makes it
    renders/raw.mp4, renders/raw.tl.mp4        the joined picture, without and with the chapter line
    renders/groups/<G>.mp4, renders/groups/parts/   the group renders, for the groups of work/timeline.json
Everything else stays: the final film, captions, transcript, narration, voice takes, build sources, timeline, cues,
chapters, review sheets. Also kept, because no finish run makes them again: hf/*/stills/ (hfgroup.py stills),
hf/*/.hyperframes/ (review snapshots, the project's edit history), a kept old film's .mix.wav, and any other file in
renders/groups/. The cost of tidying: the next finish run renders every group of the film, not only the changed ones.

Skips a unit without a final film, and one a finish run could not rebuild (no timeline, narration, bed map, or a
group without its build.py). Refuses, with nothing removed (exit 1): while a finish run or queue works in the course
(a process of the kit's finish or delivery scripts with this course, or a claim in work/finish-claims/ without its line
in work/finish-status.txt); when a path is a symlink or leads out of the course folder. Standard library only.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402

RUNNERS = re.compile(r"\b(?:finish|finish_queue)\.sh\b|\b(?:deliver|hfgroup|sound|chapters|splice_tail|patch_groups)\.py\b")


def processes():
    """[(pid, parent pid, command line)] of this computer; None when ps does not answer."""
    try:
        r = subprocess.run(["ps", "-axww", "-o", "pid=,ppid=,command="], capture_output=True, text=True, errors="replace")
    except OSError:
        return None
    rows = [x.split(None, 2) for x in r.stdout.splitlines()]
    return [(int(p[0]), int(p[1]), p[2]) for p in rows if len(p) == 3] if r.returncode == 0 else None


def running(course):
    """The kit's finish and delivery processes of this course. finish.sh hands every step the full course path, so a
    run started inside the folder without --course shows too. This tool's own parents do not count: a shell line
    such as `finish.sh … && tidy_units.py …` holds the words of a run that has ended."""
    rows = processes()
    if rows is None:
        return ["cannot read the process list (ps), so a running finish cannot be ruled out"]
    parent, own, pid = {p: pp for p, pp, _ in rows}, set(), os.getpid()
    while pid and pid not in own:
        own.add(pid)
        pid = parent.get(pid)
    here = re.compile(r"--course[ =]" + re.escape(str(course)) + r"/?(?:\s|$)")
    return [f"process {p} is running: {cmd[:160]}" for p, _, cmd in rows
            if p not in own and RUNNERS.search(cmd) and here.search(cmd)]


def open_claims(course):
    """Claims whose run has no line in the status file yet. A lane claims a unit and starts it at once, so its line
    begins at the claim's minute or the next: an older line of a unit that runs again does not count."""
    claims, status = course / "work/finish-claims", course / "work/finish-status.txt"
    lines = status.read_text(encoding="utf-8", errors="replace").splitlines() if status.is_file() else []
    starts = {m.groups() for m in (re.match(r"(\S+) \S+ exit=\d+ (\d\d:\d\d)-", x) for x in lines) if m}
    out = []
    for c in sorted(claims.iterdir()) if claims.is_dir() else []:
        at = c.stat().st_mtime
        if c.is_dir() and not {(c.name, time.strftime("%H:%M", time.localtime(at + s))) for s in (0, 60)} & starts:
            out.append(f"{c.name} is claimed in work/finish-claims/ and has no line for that run in "
                       "work/finish-status.txt (its lane was killed? then remove the claim)")
    return out


def cannot_rebuild(u, groups):
    """What a finish run would need and does not find."""
    need = ["work/narration.wav", "work/bed-map.json"] + [f"hf/{g}/build.py" for g in groups]
    return [n for n in need if not (u / n).is_file()]


def targets(unit, groups):
    """The removable paths of a unit, relative to its folder."""
    return ["work/bed.wav", "work/sfx.wav", f"renders/{unit}-final.mix.wav", "renders/raw.mp4", "renders/raw.tl.mp4",
            *(f"renders/groups/{g}.mp4" for g in groups), "renders/groups/parts"]


def inside(course, path):
    """True when no part of the path below the course is a symlink, so it cannot lead anywhere else."""
    return path.resolve() == path and path.is_relative_to(course) and path != course


def measure(path):
    """(files, bytes) of a file or a folder; symlinks are counted as themselves, never followed."""
    if path.is_symlink() or path.is_file():
        return 1, path.lstat().st_size
    sizes = [(Path(d) / f).lstat().st_size for d, _, files in os.walk(path) for f in files]
    return len(sizes), sum(sizes)


def human(n):
    for unit in ("bytes", "KB", "MB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def plan(course, unit):
    """(the paths to remove, None) or (None, why the unit is skipped); SystemExit on a path that is not safe."""
    u = course / unit
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", unit):
        raise SystemExit(f"REFUSED, nothing removed: {unit!r} is not a unit name")
    if not os.path.lexists(u):
        return None, "no such unit"
    final = u / "renders" / f"{unit}-final.mp4"
    for p in (u, final):
        if not inside(course, p):
            raise SystemExit(f"REFUSED, nothing removed: {p} is a symlink or leads out of the course")
    if not final.is_file() or final.stat().st_size == 0:
        return None, f"no renders/{unit}-final.mp4"
    try:
        groups = [g["id"] for g in json.loads((u / "work/timeline.json").read_text(encoding="utf-8"))["groups"]]
    except (OSError, ValueError, KeyError, TypeError):
        return None, "work/timeline.json cannot be read, so a finish run could not rebuild it"
    missing = cannot_rebuild(u, groups)
    if missing:
        return None, "a finish run could not rebuild it: no " + ", ".join(missing)
    found = [u / t for t in targets(unit, groups) if os.path.lexists(u / t)]
    for p in found:
        if not inside(course, p):
            raise SystemExit(f"REFUSED, nothing removed: {p} is a symlink or leads out of the course")
    return found, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("course")
    ap.add_argument("units", nargs="*", metavar="UNIT")
    ap.add_argument("--all-finished", action="store_true", help="every unit that has its final film")
    ap.add_argument("--apply", action="store_true", help="remove the files (default: only list them)")
    a = ap.parse_args(argv)
    if bool(a.units) == a.all_finished:
        ap.error("name the units, or pass --all-finished")
    course = coursekit.find_course(a.course)
    units = list(dict.fromkeys(a.units)) or sorted(
        d.name for d in course.iterdir() if (d / "renders" / f"{d.name}-final.mp4").is_file())
    busy = running(course) + open_claims(course)
    if busy:
        print("REFUSED, nothing removed: a finish run or queue is active in this course", file=sys.stderr)
        for b in busy:
            print("  " + b, file=sys.stderr)
        return 1
    plans = {u: plan(course, u) for u in units}      # every unit is checked before the first file goes
    freed = 0
    for unit, (found, why) in plans.items():
        if found is None:
            print(f"{unit}: skipped, {why}")
            continue
        sizes = [measure(p) for p in found]
        for p, (n, size) in zip(found, sizes):
            print(f"  {p.relative_to(course)}{f'/ ({n} files)' if p.is_dir() else ''}  {human(size)}")
        n0, b0 = measure(course / unit)
        if a.apply:
            for p in found:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
            groups = course / unit / "renders/groups"
            if groups.is_dir() and not any(groups.iterdir()):
                groups.rmdir()
            n1, b1 = measure(course / unit)
        else:
            n1, b1 = n0 - sum(n for n, _ in sizes), b0 - sum(s for _, s in sizes)
        freed += b0 - b1
        print(f"{unit}: before {n0} files, {human(b0)}; after {n1} files, {human(b1)}")
    print(f"{'freed' if a.apply else 'dry run, --apply would free'} {human(freed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
