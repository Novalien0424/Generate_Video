#!/usr/bin/env python3
"""Stage 9 - tidy a delivered video project: keep the final video(s) and what future generation needs,
delete every intermediate file, artifact and video. Dry run unless --apply.

  .venv-mv/bin/python skills/opus-video-pipeline/scripts/tidy.py videos/<slug>            # list + sizes
  .venv-mv/bin/python skills/opus-video-pipeline/scripts/tidy.py videos/<slug> --apply    # delete

Run it as the last step of every job, after verify.py passes and the export is confirmed (user rule,
2026-10-08: "only the final video is needed; intermediate files/artifacts and video should be cleaned up").

KEEP   finals: renders/final*.mp4|mov at the top of renders/ (or the "finals" globs in tidy.json)
       records anywhere: *.json *.md *.txt *.csv *.srt *.vtt *.ass, renders/**/contact_sheet.jpg
       sources and code: input/, story/, scripts, compositions, assets, prompts, refs, work/ timing data
       part renders: renders/chapters|scenes|shots|segments/ (what the join needs) stay until the user signs
                    off, so a revision re-renders only the parts it changes; --signoff deletes them
DELETE renders/**   every other file: raw/preview/mix renders, frame sequences, stills, qa frames, logs,
                    older version folders (renders/v1/...)
       engine caches: .hyperframes/ snapshot folders and images (glyph lists stay), hf*/snapshots/,
                      work/manim/ (Manim media dir), partial_movie_files/, __pycache__/
       backups/takes: *.blend1, work/tts_v*/
       + the "delete" globs of <project>/tidy.json; its "keep" globs win over every delete rule, and git-tracked
         files (prompts, guide records, scripts) are never deleted.

tidy.json: {"finals": ["renders/final.mp4"], "delete": {"glob": "why"}, "keep": {"glob": "why"}}
A glob ending in "/" names a directory. Refuses to run while a render/restyle process works in the project,
or when no final exists (nothing delivered yet).
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RECORDS = {".json", ".md", ".txt", ".csv", ".srt", ".vtt", ".ass", ".py", ".sh", ".toml", ".yaml", ".yml"}
DEFAULT_DIRS = {  # directory globs (relative to the project) -> why
    "**/__pycache__/": "Python bytecode",
    "**/.hyperframes/*/": "HyperFrames snapshot/anim-map scratch",
    "hf*/snapshots/": "HyperFrames QA snapshots",
    "work/manim/": "Manim media dir (scene renders, partial movie files)",
    "**/partial_movie_files/": "Manim partial movie files",
    "work/tts_v*/": "older TTS takes",
}
DEFAULT_FILES = {
    "**/*.blend1": "Blender backup copies",
    "**/.hyperframes/*.jpg": "HyperFrames snapshot sheets",
    "**/.hyperframes/*.png": "HyperFrames snapshot images",
}
BUSY = ("Blender", "ffmpeg", "hyperframes", "manim", "comfy_staged", "render_queue", "narrate.py", "compose.py",
        "remotion", "realesrgan")


def match(rel: str, pattern: str) -> bool:
    """fnmatch where '**/' also matches zero folders."""
    pattern = pattern.rstrip("/")
    return fnmatch.fnmatch(rel, pattern) or (pattern.startswith("**/") and fnmatch.fnmatch(rel, pattern[3:]))


def size(p: Path) -> int:
    if p.is_symlink() or p.is_file():
        return p.lstat().st_size
    return sum(f.lstat().st_size for f in p.rglob("*") if f.is_file() or f.is_symlink())


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024
    return ""


def busy(proj: Path) -> list[str]:
    """Render/restyle processes whose command line or working folder is inside the project."""
    out = subprocess.run(["ps", "-axo", "pid=,command="], text=True, capture_output=True).stdout
    hits = []
    for line in out.splitlines():
        pid, _, cmd = line.strip().partition(" ")
        if int(pid) == os.getpid() or not any(b in cmd for b in BUSY):
            continue
        cwd = subprocess.run(["lsof", "-a", "-p", pid, "-d", "cwd", "-Fn"], text=True,
                             capture_output=True).stdout.rpartition("\nn")[2].strip()
        if str(proj) in cmd or cwd == str(proj) or cwd.startswith(f"{proj}/"):
            hits.append(f"{pid} {cmd[:120]}")
    return hits


def git_tracked(proj: Path) -> set[Path]:
    """Files git versions under the project: prompts, guide records, scripts. Never deleted here."""
    out = subprocess.run(["git", "-C", str(proj), "ls-files", "-z", "--full-name", "."], capture_output=True)
    top = subprocess.run(["git", "-C", str(proj), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if out.returncode or top.returncode:
        return set()
    root = Path(top.stdout.strip())
    return {root / rel for rel in out.stdout.decode().split("\0") if rel}


# per-part renders that the join is built from: an edit to one chapter/scene re-renders only that part
PART_RENDERS = ["renders/chapters/", "renders/scenes/", "renders/shots/", "renders/segments/"]


def plan(proj: Path, cfg: dict, signoff: bool = False) -> tuple[list[Path], list[tuple[Path, str]]]:
    finals_globs = cfg.get("finals") or ["renders/final*.mp4", "renders/final*.mov"]
    finals = sorted({p for g in finals_globs for p in proj.glob(g) if p.is_file()})
    final_set = set(finals)
    keep_globs = list(cfg.get("keep", {})) + ["input/", "story/"] + ([] if signoff else PART_RENDERS)
    tracked = git_tracked(proj)

    def protected(p: Path) -> bool:
        """A final, a git-tracked file (versioned record/source), or kept by a tidy.json keep glob (a folder
        glob protects everything inside it)."""
        if p in final_set or p in tracked:
            return True
        rel = p.relative_to(proj).as_posix()
        chain = [rel] + [q.relative_to(proj).as_posix() for q in p.parents if q != proj and proj in q.parents]
        return any(match(r, g) for g in keep_globs for r in (chain if g.endswith("/") else [rel]))

    def holds_protected(d: Path) -> bool:
        return any(protected(f) for f in d.rglob("*"))

    doomed: list[tuple[Path, str]] = []
    gone: set[Path] = set()

    def add(p: Path, why: str) -> None:
        if protected(p) or any(q in gone for q in p.parents):
            return
        if p.is_dir() and holds_protected(p):   # a final or kept file is inside: take the rest
            for child in sorted(p.iterdir()):
                add(child, why)
            return
        gone.add(p)
        doomed.append((p, why))

    # 1. renders/: only finals, records and QA contact sheets survive; whole folders go when nothing survives
    def survives(f: Path) -> bool:
        return f in final_set or f.suffix.lower() in RECORDS or f.name == "contact_sheet.jpg"

    def walk(d: Path) -> None:
        for p in sorted(d.iterdir()):
            if p.is_dir() and not p.is_symlink():
                if any(survives(f) or protected(f) for f in p.rglob("*") if f.is_file()):
                    walk(p)
                else:
                    add(p, "render intermediates (renders/ keeps only finals and records)")
            elif not survives(p):
                add(p, "render intermediates (renders/ keeps only finals and records)")

    if (proj / "renders").is_dir():
        walk(proj / "renders")
    # 2. default engine caches and backups, then the project's own delete list
    rules = [(g, w, True) for g, w in DEFAULT_DIRS.items()] + [(g, w, False) for g, w in DEFAULT_FILES.items()]
    rules += [(g, w, g.endswith("/")) for g, w in cfg.get("delete", {}).items()]
    for p in sorted(proj.rglob("*")):
        if any(q in gone for q in p.parents):
            continue
        rel = p.relative_to(proj).as_posix()
        for g, why, is_dir in rules:
            if is_dir == (p.is_dir() and not p.is_symlink()) and match(rel, g):
                add(p, why)
                break
    return finals, doomed


def prune_empty(top: Path) -> None:
    for d in sorted((d for d in top.rglob("*") if d.is_dir()), key=lambda d: len(d.parts), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projects", nargs="+", type=Path, help="videos/<slug> folder(s)")
    ap.add_argument("--apply", action="store_true", help="delete (default: dry run)")
    ap.add_argument("--verbose", "-v", action="store_true", help="list every path, not a per-rule summary")
    ap.add_argument("--signoff", action="store_true",
                    help="the user signed off: also delete per-part renders (renders/chapters/ etc.)")
    a = ap.parse_args()
    status = 0
    for proj in (p.resolve() for p in a.projects):
        cfg_path = proj / "tidy.json"
        cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
        finals, doomed = plan(proj, cfg, a.signoff)
        print(f"== {proj.name}")
        if not finals:
            print("   no final video found (renders/final*.mp4 or tidy.json finals): nothing delivered, skipped")
            status = 1
            continue
        if a.apply and (hits := busy(proj)):
            print("   a render/restyle process is working here, skipped:\n   " + "\n   ".join(hits))
            status = 1
            continue
        for f in finals:
            print(f"   keep final  {f.relative_to(proj)}  ({human(size(f))})")
        groups: dict[str, list[Path]] = {}
        for p, why in doomed:
            groups.setdefault(why, []).append(p)
        total = 0
        for why, paths in groups.items():
            n = sum(size(p) for p in paths)
            total += n
            print(f"   {'delete' if a.apply else 'would delete'} {human(n):>9}  {why}  [{len(paths)} paths]")
            shown = paths if a.verbose else paths[:3]
            for p in shown:
                print(f"        {p.relative_to(proj)}{'/' if p.is_dir() else ''}")
            if len(paths) > len(shown):
                print(f"        ... {len(paths) - len(shown)} more (-v lists all)")
        if a.apply:
            for p, _ in doomed:
                if p.is_dir() and not p.is_symlink():
                    shutil.rmtree(p)
                elif p.exists() or p.is_symlink():
                    p.unlink()
            if (proj / "renders").is_dir():
                prune_empty(proj / "renders")
        print(f"   {'freed' if a.apply else 'would free'} {human(total)}" + ("" if a.apply else "  (dry run; --apply deletes)"))
    return status


if __name__ == "__main__":
    sys.exit(main())
