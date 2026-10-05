"""Final-render queue: renders every shot at 1920x1080 (shotkit --mode final), cut range plus handles where
the edit needs them (dissolves) or a small 6-frame safety margin elsewhere. Skips frames already on disk, so
it can be stopped and resumed. Runs N Blender processes in parallel (GPU-bound; 2 is usually the sweet spot).

python render_queue.py [--jobs 2] [--only S38,S39] [--from S20]
"""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
BL = "/Applications/Blender.app/Contents/MacOS/Blender"
SHOTS = json.load(open(os.path.join(PROJ, "story", "SHOTLIST.json")))["shots"]
sys.path.insert(0, os.path.dirname(__file__))
from assemble import EDIT  # noqa: E402

H = 12
FULL_HANDLES = set()
ids = [s["id"] for s in SHOTS]
for sid, (kind, n) in EDIT.items():
    if kind == "dissolve":
        FULL_HANDLES.add(sid)
        FULL_HANDLES.add(ids[ids.index(sid) - 1])


def frames_for(s):
    n = int(round(s["end"] * 24)) - int(round(s["start"] * 24))
    margin = H if s["id"] in FULL_HANDLES else 6
    return 1 + H - margin, H + n + margin


def missing(sid, a, b):
    d = os.path.join(PROJ, "renders", "shots", sid)
    return [f for f in range(a, b + 1) if not os.path.exists(os.path.join(d, f"f_{f:04d}.png"))]


def render(s):
    sid = s["id"]
    a, b = frames_for(s)
    todo = missing(sid, a, b)
    if not todo:
        return sid, "done", 0
    a2, b2 = min(todo), max(todo)
    t = time.time()
    log = os.path.join(PROJ, "renders", "logs", f"{sid}.log")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "w") as fh:
        r = subprocess.run([BL, "-b", "-P", os.path.join(PROJ, "blender", "lib", "shotkit.py"), "--", sid,
                            "--mode", "final", "--frames", f"{a2}-{b2}"], stdout=fh, stderr=subprocess.STDOUT)
    left = missing(sid, a, b)
    return sid, ("ok" if r.returncode == 0 and not left else f"FAILED rc={r.returncode} missing={len(left)}"), time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", default=None)
    ap.add_argument("--from_s", default=None)
    a = ap.parse_args()
    todo = SHOTS
    if a.only:
        keep = set(a.only.split(","))
        todo = [s for s in SHOTS if s["id"] in keep]
    if a.from_s:
        todo = todo[[s["id"] for s in todo].index(a.from_s):]
    # longest first keeps both GPU slots busy
    todo = sorted(todo, key=lambda s: -(s["end"] - s["start"]))
    t0 = time.time()
    with ThreadPoolExecutor(a.jobs) as ex:
        for sid, status, dt in ex.map(render, todo):
            print(f"[{time.time() - t0:7.0f}s] {sid}: {status} ({dt:.0f}s)", flush=True)
    print("QUEUE_DONE")


if __name__ == "__main__":
    main()
