"""Build, check and review kit sheet 2 with the same pinned engine and flags as scripts/hfgroup.py (which only knows
shared/kit). Uses hfgroup's own functions; does not change it.

    $PY videos/cloud-course/shared/kit2/run.py build | check | review | all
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
    hfgroup.summarize(json.loads(r.stdout))
    print("exit", r.returncode)
    return r.returncode


def review():
    r = hfgroup.hf(["snapshot", ".", "--review", "--json"], cwd=HERE, capture=True)
    j = json.loads(r.stdout)
    out = HERE / "review"
    out.mkdir(exist_ok=True)
    for f in Path(j["outputDir"]).glob("review-*.jpg"):
        shutil.copy2(f, out / f.name)
    (out / "review-plan.json").write_text(json.dumps(j.get("review", {}), ensure_ascii=False, indent=1), encoding="utf-8")
    print("review sheets:", sorted(p.name for p in out.glob("review-*.jpg")))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "all"
    if c in ("build", "all"):
        build()
    rc = check() if c in ("check", "all") else 0
    if c in ("review", "all"):
        review()
    sys.exit(rc)
