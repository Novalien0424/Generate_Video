#!/usr/bin/env python3
"""File one research-browser screenshot into a project and record where it came from.

  capture.py --project videos/<slug> --file NAME.png --url URL --note "what it shows"

Copies NAME from the research browser's output folder to
<project>/shared/vortex/captures/<id>-NAME and appends one JSON line to
<project>/shared/vortex/captures.jsonl. Never overwrites; safe to run again (same bytes: no new line).
"""
import argparse, datetime, hashlib, json, pathlib, shutil, sys

OUT = pathlib.Path.home() / "Library/Logs/mac-research-browser/out"

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="project folder, e.g. videos/ai-agent-course")
    ap.add_argument("--file", required=True, help="file name inside the browser's output folder, or a path")
    ap.add_argument("--url", required=True, help="address of the page that was captured")
    ap.add_argument("--note", required=True, help="what it shows and how you got there")
    ap.add_argument("--out-dir", default=str(OUT), help="browser output folder (for tests)")
    a = ap.parse_args()

    src = pathlib.Path(a.file)
    if not src.is_absolute():
        src = pathlib.Path(a.out_dir) / a.file
    if not src.is_file():
        print(f"not found: {src}", file=sys.stderr); return 1
    project = pathlib.Path(a.project)
    if not project.is_dir():
        print(f"no such project folder: {project}", file=sys.stderr); return 1

    data = src.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    base = project / "shared" / "vortex"
    caps = base / "captures"; caps.mkdir(parents=True, exist_ok=True)
    log = base / "captures.jsonl"
    rows = [json.loads(l) for l in log.read_text().splitlines() if l.strip()] if log.exists() else []
    for r in rows:
        if r["sha256"] == digest:
            print(f"already filed as {r['id']}: {r['file']}"); return 0

    now = datetime.datetime.now().astimezone()
    cid = f"V{now:%Y%m%d}-{sum(1 for r in rows if r['id'].startswith(f'V{now:%Y%m%d}-')) + 1:02d}"
    dest = caps / f"{cid}-{src.name}"
    if dest.exists():
        print(f"refusing to overwrite {dest}", file=sys.stderr); return 1
    shutil.copy2(src, dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
        dest.unlink(); print("copy did not match its source", file=sys.stderr); return 1
    row = {"id": cid, "captured": now.isoformat(timespec="seconds"), "url": a.url,
           "file": str(dest.relative_to(project)), "bytes": len(data), "sha256": digest, "note": a.note}
    with log.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{cid}  {dest}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
