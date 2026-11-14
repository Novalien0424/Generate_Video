"""ch03 group A (S01-S03, film frames 0-2751): writes index.html, compositions/s01-s03.html, assets/grpA.js,
work/sfx-events-A.json and handoff.json.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch03 A

Never edit the generated HTML: change this file, the scene modules (sc01-sc03.py) or grpA.js, and rebuild.
Every frame is scene-local and comes from cues.json (CUE.bNN, injected by hfkit) or the narration's
character times (W.*). S01 has its own world; S02 and S03 share one (geo_a.py).
"""
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
sys.path.insert(0, str(HERE))
import hfkit  # noqa: E402
import props  # noqa: E402
import terms  # noqa: E402
import sc01  # noqa: E402
import sc02  # noqa: E402
import sc03  # noqa: E402

G = hfkit.Group("ch03", "A")
S1, S2, S3 = G.scene("S01"), G.scene("S02"), G.scene("S03")

G.write_scene("s01", "S01", sc01.head(S1) + sc01.S01)
G.write_scene("s02", "S02", sc02.head(S2) + sc02.S02)
G.write_scene("s03", "S03", sc03.head(S3) + sc03.S03)

terms.use(G, layout="course2")
props.use(G)
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "grpA.js", HERE / "assets/grpA.js")
G.add_script("assets/grpA.js")
G.write_index("第 3 集 · group A (S01-S03)")

for sc, ev in ((S1, sc01.sfx1(S1)), (S2, sc02.sfx2(S2)), (S3, sc03.sfx3(S3))):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx(), len(G.events), "events")
G.write_handoff(sc03.handoff(S3))
print("group A:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
