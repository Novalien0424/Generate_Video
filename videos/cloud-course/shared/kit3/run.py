"""Build, check, review and still kit sheet 3 (the props for units 3-4) with the same pinned engine and flags as
scripts/hfgroup.py (which only knows shared/kit). Uses hfgroup's own functions; does not change it.

    $PY videos/cloud-course/shared/kit3/run.py build | check | review | stills | all
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import hfgroup  # noqa: E402


def build():
    hfgroup.copy_lib(HERE)
    subprocess.run([sys.executable, str(HERE / "build.py")], cwd=HERE, check=True)
    hfgroup.copy_lib(HERE)
    hfgroup.subset_fonts(HERE)


def check():
    (HERE / "review").mkdir(exist_ok=True)
    r = hfgroup.hf(["check", ".", "--strict", "--at-transitions", "--frame-check", "--caption-zone", hfgroup.BAND, "--json"], cwd=HERE, capture=True)
    (HERE / "review/check.json").write_text(r.stdout, encoding="utf-8")
    try:
        hfgroup.summarize(json.loads(r.stdout))
    except json.JSONDecodeError:
        print(r.stdout[-3000:], r.stderr[-3000:])
    print("exit", r.returncode)
    return r.returncode


def review():
    r = hfgroup.hf(["snapshot", ".", "--review", "--json"], cwd=HERE, capture=True)
    j = json.loads(r.stdout)
    out = HERE / "review"
    out.mkdir(exist_ok=True)
    for f in out.glob("review-*.jpg"):
        f.unlink()
    for f in Path(j["outputDir"]).glob("review-*.jpg"):
        shutil.copy2(f, out / f.name)
    (out / "review-plan.json").write_text(json.dumps(j.get("review", {}), ensure_ascii=False, indent=1), encoding="utf-8")
    print("review sheets:", sorted(p.name for p in out.glob("review-*.jpg")))


def stills():
    """Full-size PNGs of the frames listed in stills.json ({name: film frame}) -> stills/<name>.png."""
    want = json.loads((HERE / "stills.json").read_text(encoding="utf-8"))
    raw = HERE / ".hyperframes/stills-raw"
    if raw.exists():
        shutil.rmtree(raw)
    times = {name: round(f / 30 + 0.004, 4) for name, f in want.items()}
    r = hfgroup.hf(["snapshot", ".", "--at", ",".join(str(t) for t in times.values()), "--no-end", "--keep", "-o", str(raw)], cwd=HERE)
    if r.returncode:
        sys.exit("snapshot failed")
    out = HERE / "stills"
    out.mkdir(exist_ok=True)
    for name, t in times.items():
        src = raw / f"at-{('%.4f' % t).rstrip('0').rstrip('.')}s.png"
        if not src.exists():
            cand = sorted(raw.glob("at-*.png"), key=lambda p: abs(float(p.stem[3:-1]) - t))
            src = cand[0]
        shutil.copy2(src, out / f"{name}.png")
        print("still:", out.name + "/" + name + ".png", "<-", src.name)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "all"
    if c in ("build", "all"):
        build()
    rc = check() if c in ("check", "all") else 0
    if c in ("review", "all"):
        review()
    if c in ("stills", "all"):
        stills()
    sys.exit(rc)
