"""Where is this project? One screen: plans, guides, prompt lint, jobs by state, QA verdicts, promoted shots.

Run it first when resuming. Read-only; no network.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from r2r_common import Project, Stop, read_json


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", required=True)
    a = ap.parse_args(argv)
    p = Project(a.project)
    shots = [s["id"] for s in p.shots()]
    print(f"project {p.cfg.get('project')}: {len(shots)} shots, {p.width}x{p.height} @ {p.fps} fps")
    looks = p.bible["looks"]
    appr = [k for k, v in looks.items() if v.get("approved_refs")]
    print(f"looks with approved photoreal refs: {len(appr)}/{len(looks)} {' '.join(appr)}")
    for plan_p in sorted(p.work("plans").glob("*.json")):
        plan = read_json(plan_p)
        name = plan_p.stem
        segs = plan["segments"]
        g = sum((p.work("guides", name, s["id"], "guide.json")).exists() for s in segs)
        anchors = sum(any(next(p.work("anchors").glob(f"{e['id']}_f*.png"), None) for e in s["ledger"]) for s in segs)
        lint = Counter()
        for s in segs:
            pk = p.work("prompts", name, f"{s['id']}.json")
            if pk.exists():
                d = read_json(pk)
                lint["errors" if any(i.startswith("ERROR") for i in d["lint"]) else "clean"] += 1
        print(f"\nplan {name}: {plan['model']} {len(segs)} segments; guides {g}/{len(segs)}; anchors {anchors}; "
              f"prompts {dict(lint) or 'none'}; est {plan['est_total_usd']}")
        qa = Counter()
        for s in segs:
            for q in p.work("qa").glob(f"{name}_{s['id']}_*.json"):
                v = read_json(q).get("verdict")             # face-QA files carry no verdict
                if v:
                    qa[v] += 1
        if qa:
            print(f"  QA verdicts: {dict(qa)}")
    jobs = Counter()
    unknown = []
    for st in p.work("jobs").glob("*/*/state.json"):
        s = read_json(st)
        jobs[(st.parent.parent.name, s["status"])] += 1
        if s["status"] in ("submission_unknown", "submission_started"):
            unknown.append(str(st.parent))
    if jobs:
        print("\njobs:")
        for (batch, status), n in sorted(jobs.items()):
            print(f"  {batch}: {status} x{n}")
    if unknown:
        print("\n!! unknown-outcome submissions (recover, never resubmit):\n  " + "\n  ".join(unknown))
    sel = p.work("selection.json")
    done = read_json(sel)["shots"] if sel.exists() else {}
    print(f"\npromoted restyled shots: {len(done)}/{len(shots)}" +
          (f"  (missing: {' '.join(s for s in shots if s not in done)})" if done else ""))


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        raise SystemExit(f"Stopped: {e}")
