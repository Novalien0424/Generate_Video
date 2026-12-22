#!/usr/bin/env python3
"""File a research-browser screenshot or recording into a project with its provenance.

  capture.py --project videos/<slug> --file NAME.png --url URL --note "what it shows"

Looks for relative filenames in the browser's project folder and legacy output folder
($RESEARCH_BROWSER_DIR and $RESEARCH_BROWSER_OUT override the defaults below), or in --out-dir
when specified. Absolute paths are accepted directly.
Copies the file to <project>/shared/vortex/captures/<id>-NAME and appends one JSON
line to captures.jsonl. Never overwrites; a verified duplicate adds no new line.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys

OUT = pathlib.Path(os.environ.get("RESEARCH_BROWSER_OUT")
                   or pathlib.Path.home() / "Library/Logs/mac-research-browser/out").expanduser()
BROWSER_ROOT = pathlib.Path(os.environ.get("RESEARCH_BROWSER_DIR")
                            or pathlib.Path.home() / "Projects/mac-research-browser").expanduser()


def resolve_source(name, out_dir):
    src = pathlib.Path(name).expanduser()
    if src.is_absolute():
        candidates = [src]
    elif out_dir is not None:
        candidates = [pathlib.Path(out_dir).expanduser() / src]
    else:
        candidates = [BROWSER_ROOT / src, OUT / src]
    found = [path for path in candidates if path.is_file()]
    if not found:
        raise ValueError(f"not found: {', '.join(str(path) for path in candidates)}")
    if len(found) > 1:
        raise ValueError(f"ambiguous filename: {', '.join(str(path) for path in found)}; use an absolute --file path")
    return found[0]


def fingerprint(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def verify_duplicate(row, project, caps, expected):
    relative = pathlib.Path(row["file"])
    filed = project / relative
    if (relative.is_absolute() or ".." in relative.parts or filed.resolve().parent != caps.resolve() or
            not filed.is_file() or filed.is_symlink()):
        raise ValueError(f"indexed duplicate {row['id']} is missing or has an invalid filed path")
    if type(row.get("bytes")) is not int or row["bytes"] != expected[0] or fingerprint(filed) != expected:
        raise ValueError(f"indexed duplicate {row['id']} does not match its recorded size and SHA-256")


def next_id(rows, caps, now):
    prefix = f"V{now:%Y%m%d}-"
    ids = [row["id"] for row in rows]
    numbers = [int(match[1]) for name in ids
               if (match := re.fullmatch(re.escape(prefix) + r"([0-9]+)", name))]
    # An interrupted filing may leave a copied file without its index row.
    numbers.extend(int(match[1]) for path in caps.iterdir()
                   if (match := re.match(re.escape(prefix) + r"([0-9]+)-", path.name)))
    return f"{prefix}{max(numbers, default=0) + 1:02d}"


def copy_verified(src, dest, expected):
    # Exclusive creation also protects against an unexpected existing file.
    with src.open("rb") as source, dest.open("xb") as target:
        try:
            shutil.copyfileobj(source, target, length=1024 * 1024)
            target.flush()
            shutil.copystat(src, dest)
            if fingerprint(dest) != expected:
                raise ValueError("copy did not match its source")
        except (OSError, ValueError):
            dest.unlink()
            raise


def file_capture(args):
    src = resolve_source(args.file, args.out_dir)
    project = pathlib.Path(args.project).expanduser()
    if not project.is_dir():
        raise ValueError(f"no such project folder: {project}")
    size, digest = fingerprint(src)
    if not size:
        raise ValueError("empty capture: confirm the recording has stopped and the file is complete")
    base = project / "shared" / "vortex"
    caps = base / "captures"
    log = base / "captures.jsonl"
    expected_base = project.resolve() / "shared" / "vortex"
    if caps.resolve() != expected_base / caps.name or log.resolve() != expected_base / log.name:
        raise ValueError("capture directory and index must remain in the project at their recorded locations")
    caps.mkdir(parents=True, exist_ok=True)
    text = log.read_text(encoding="utf-8") if log.exists() else ""
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    ids = set()
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get("id"), str) or
                not isinstance(row.get("sha256"), str)):
            raise ValueError("invalid record in captures.jsonl")
        if row["id"] in ids:
            raise ValueError(f"duplicate capture ID in captures.jsonl: {row['id']}")
        ids.add(row["id"])
    duplicate = next((r for r in rows if r["sha256"].lower() == digest), None)
    if duplicate:
        verify_duplicate(duplicate, project, caps, (size, digest))
        print(f"already filed as {duplicate['id']}: {duplicate['file']}")
        return

    now = datetime.datetime.now().astimezone()
    cid = next_id(rows, caps, now)
    dest = caps / f"{cid}-{src.name}"
    copy_verified(src, dest, (size, digest))
    row = {"id": cid, "captured": now.isoformat(timespec="seconds"), "url": args.url,
           "file": str(dest.relative_to(project)), "bytes": size, "sha256": digest, "note": args.note}
    with log.open("a", encoding="utf-8") as stream:
        if text and not text.endswith("\n"):
            stream.write("\n")
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{cid}  {dest}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="project folder, e.g. videos/<slug>")
    ap.add_argument("--file", required=True, help="browser output filename or absolute path")
    ap.add_argument("--url", required=True, help="address of the page that was captured")
    ap.add_argument("--note", required=True, help="what it shows and how you got there")
    ap.add_argument("--out-dir", help="explicit browser output folder (relative --file only)")
    try:
        file_capture(ap.parse_args())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
