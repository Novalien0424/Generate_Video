#!/usr/bin/env python3
"""Shelve the films of a finished, accepted and published course: keep the film and its papers, give the disk space back.

    python shelve_units.py COURSE u01 [u02 ...] [--protect-manifest FILE]... [--apply]   # without --apply: only the list
    python shelve_units.py COURSE --all-finished [--protect-manifest FILE]... [--apply]  # every unit with its final film
    python shelve_units.py COURSE u01 [u02 ...] --restore-narration [--apply]            # first step before a revision

Goes further than tidy_units.py, which frees only what the next finish run makes again. Per unit with
renders/<unit>-final.mp4 it removes:
    hf/                                        the picture projects, with their build sources
    renders/*                                  except <unit>-final.mp4 and <unit>-final.compose.json
    work/bed.wav, work/sfx.wav, work/render-logs
and turns work/narration.wav into work/narration.flac; the wav goes only when both decode to the same samples.
Everything else stays: every file in the unit's root and the rest of work/ (voice takes, timeline, cues, captions).

--restore-narration writes work/narration.wav back from the flac, checked the same way, and keeps the flac. A
narration.wav that is there already is never overwritten.

--protect-manifest FILE (a JSON file, repeatable): every string in it that names an existing path (absolute, or
relative to the manifest's folder or the course) is protected. A path to remove that is, or holds, a protected one
refuses the whole run. After --apply each protected path is looked up again.

Refuses, with nothing removed (exit 1): the above; while a finish run or queue works in the course or a claim is open
(as tidy_units.py); when a path is a symlink or leads out of the unit. Exit 1 also when a narration could not be
converted (its wav stays) or a protected path is missing afterwards. Needs ffmpeg and ffprobe for the narration.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coursekit  # noqa: E402
from tidy_units import human, inside, measure, open_claims, running  # noqa: E402

WAV, FLAC = "work/narration.wav", "work/narration.flac"
WARNING = """This cannot be undone: the picture projects (hf/) and all renders but the final film go. After shelving, a picture fix
means building that part again from the storyboard, and the sound bed is synthesized again."""


def refuse(why):
    raise SystemExit(f"REFUSED, nothing removed: {why}")


def strings(node):
    """Every string value in a JSON document, at any depth."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, (dict, list)):
        for v in node.values() if isinstance(node, dict) else node:
            yield from strings(v)


def protected(manifests, course):
    """The existing paths the manifests name."""
    out = set()
    for m in manifests:
        try:
            doc = json.loads(Path(m).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            refuse(f"the manifest {m} cannot be read ({e})")
        for s in filter(None, strings(doc)):
            out |= {p for p in (os.path.join(base, s) for base in (Path(m).resolve().parent, course)) if os.path.exists(p)}
    return out


def file_id(path):
    st = os.lstat(path)
    return st.st_dev, st.st_ino


def holders(paths):
    """The file ids of these paths and of every folder above them, as written and with symlinks followed. Ids and not
    names, so another spelling of the same path (upper case, a symlink on the way) is still the same path."""
    chains = {q for p in paths for x in (Path(os.path.abspath(p)), Path(os.path.realpath(p))) for q in (x, *x.parents)}
    return {file_id(q) for q in chains if os.path.lexists(q)}


def unit_folder(course, unit):
    """(the unit's folder, None) or (None, why there is none); SystemExit on a name or path that is not safe."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", unit):
        refuse(f"{unit!r} is not a unit name")
    if unit not in os.listdir(course):          # the exact spelling: U01 also opens u01 on many disks
        return None, "no such unit"
    if not inside(course, course / unit):
        refuse(f"{course / unit} is a symlink or leads out of the course")
    return course / unit, None


def plan(course, unit, held):
    """(the paths to remove, None) or (None, why the unit is skipped); SystemExit on a path that must not go."""
    u, why = unit_folder(course, unit)
    if u is None:
        return None, why
    renders, final = u / "renders", f"{unit}-final.mp4"
    if os.path.lexists(renders) and not inside(u, renders):
        refuse(f"{renders} is a symlink or leads out of the unit")
    names = sorted(os.listdir(renders)) if renders.is_dir() else []
    if final not in names or not (renders / final).is_file() or (renders / final).stat().st_size == 0:
        return None, f"no renders/{final}"
    if not inside(u, renders / final):
        refuse(f"{renders / final} is a symlink or leads out of the unit")
    found = [u / "hf", *(renders / n for n in names if n not in (final, f"{unit}-final.compose.json")),
             u / "work/bed.wav", u / "work/sfx.wav", u / "work/render-logs", u / WAV]
    found = [p for p in found if os.path.lexists(p)]
    for p in found:
        if not inside(u, p):
            refuse(f"{p} is a symlink or leads out of the unit")
        if file_id(p) in held:
            refuse(f"{p} is, or holds, a path that a protected manifest names")
    if u / WAV in found and not (u / WAV).is_file():
        refuse(f"{u / WAV} is not a file")
    return found, None


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *map(str, args)], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise RuntimeError(f"ffmpeg: {(r.stderr.strip().splitlines() or ['failed'])[-1]}")
    return r.stdout.strip()


def samples_md5(path):
    """MD5 of the decoded samples. As 64-bit floats, which hold every PCM format exactly: ffmpeg's md5 output is
    16-bit unless told otherwise, and would call a 24-bit file equal to its 16-bit copy."""
    return ffmpeg("-i", path, "-map", "0:a:0", "-c:a", "pcm_f64le", "-f", "md5", "-")


def bit_depth(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=bits_per_raw_sample",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip().isdigit():
        raise RuntimeError(f"ffprobe gives no bit depth for {path.name}")
    return int(r.stdout)


def convert(src, dst, *codec):
    """Write dst from src beside it as .part, and put it in place only when both decode to the same samples."""
    part = dst.with_name(dst.name + ".part")
    try:
        part.unlink(missing_ok=True)
        ffmpeg("-i", src, "-map", "0:a:0", *codec, "-f", dst.suffix[1:], part)
        if samples_md5(src) != samples_md5(part):
            raise RuntimeError(f"{dst.name} does not decode to the samples of {src.name}")
        shutil.copystat(src, part)              # the date says when the voice was laid, not when it was packed
        os.replace(part, dst)
    finally:
        part.unlink(missing_ok=True)


def shelve(course, plans, apply):
    """List or remove; the problems met."""
    problems, freed, waiting = [], 0, 0
    for unit, (found, why) in plans.items():
        if found is None:
            print(f"{unit}: skipped, {why}")
            continue
        u, wav = course / unit, course / unit / WAV
        gone = [p for p in found if p != wav]
        sizes = [measure(p) for p in gone]
        for p, (n, size) in zip(gone, sizes):
            print(f"  {p.relative_to(course)}{f'/ ({n} files)' if p.is_dir() else ''}  {human(size)}")
        if wav in found:
            print(f"  {wav.relative_to(course)} becomes narration.flac  {human(wav.stat().st_size)}")
        n0, b0 = measure(u)
        if apply:
            try:
                for p in gone:                  # first, so that a full disk has room for the flac
                    shutil.rmtree(p) if p.is_dir() else p.unlink()
                if wav in found:
                    convert(wav, u / FLAC, "-c:a", "flac", "-compression_level", "8")
                    wav.unlink()
            except (OSError, RuntimeError) as e:
                problems.append(f"{unit}: {e}" + ("; narration.wav stays" if wav.exists() else ""))
            n1, b1 = measure(u)
        else:
            n1, b1 = n0 - sum(n for n, _ in sizes), b0 - sum(s for _, s in sizes)
            waiting += wav.stat().st_size if wav in found else 0
        freed += b0 - b1
        print(f"{unit}: before {n0} files, {human(b0)}; after {n1} files, {human(b1)}")
    print(f"{'freed' if apply else 'dry run, --apply would free'} {human(freed)}"
          + (f", and a good part of the {human(waiting)} of narration.wav" if waiting else ""))
    return problems


def restore(course, units, apply):
    """Bring narration.wav back; the problems met."""
    problems = []
    for unit in units:
        u, why = unit_folder(course, unit)
        if u is None:
            problems.append(f"{unit}: {why}")
            continue
        wav, flac = u / WAV, u / FLAC
        for p in (wav, flac):
            if os.path.lexists(p) and not inside(u, p):
                refuse(f"{p} is a symlink or leads out of the unit")
        if wav.exists():
            print(f"{unit}: narration.wav is there already, left alone")
        elif not flac.is_file():
            problems.append(f"{unit}: no {FLAC} to restore from")
        elif not apply:
            print(f"{unit}: dry run, --apply would write {WAV} from narration.flac ({human(flac.stat().st_size)})")
        else:
            try:
                bits = bit_depth(flac)
                convert(flac, wav, "-c:a", "pcm_s16le" if bits <= 16 else "pcm_s24le" if bits <= 24 else "pcm_s32le")
                print(f"{unit}: {WAV} restored, {human(wav.stat().st_size)}, same samples as narration.flac")
            except (OSError, RuntimeError) as e:
                problems.append(f"{unit}: {e}")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("course")
    ap.add_argument("units", nargs="*", metavar="UNIT")
    ap.add_argument("--all-finished", action="store_true", help="every unit that has its final film")
    ap.add_argument("--protect-manifest", action="append", default=[], metavar="FILE",
                    help="a JSON file whose paths must stay (repeatable)")
    ap.add_argument("--restore-narration", action="store_true", help="write work/narration.wav back from the flac")
    ap.add_argument("--apply", action="store_true", help="do it (default: only list)")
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
    keep = protected(a.protect_manifest, course)
    if a.protect_manifest:
        print(f"protected by manifest: {len(keep)} existing paths" + ("" if keep else " (WARNING: it protects nothing)"))
    no_tools = [t for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
    if a.restore_narration:
        if a.apply and no_tools:
            refuse(f"{' and '.join(no_tools)} not found")
        problems = restore(course, units, a.apply)
    else:
        held = holders(keep)
        plans = {u: plan(course, u, held) for u in units}      # every unit is checked before the first file goes
        if a.apply and "ffmpeg" in no_tools and any(found and course / u / WAV in found for u, (found, _) in plans.items()):
            refuse("ffmpeg not found, so narration.wav cannot be converted")
        print(WARNING)
        problems = shelve(course, plans, a.apply)
    if a.apply and a.protect_manifest:
        missing = sorted(p for p in keep if not os.path.exists(p))
        print(f"manifest paths missing afterwards: {len(missing)}")
        problems += [f"missing afterwards: {p}" for p in missing]
    for p in problems:
        print(f"PROBLEM {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
