"""ch02 group A (S01–S03, film frames 0–2407): writes index.html, compositions/s01–s03.html, assets/grpA.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch02 A

Never edit the generated HTML: change this file (or grpA.js beside it) and rebuild. Every frame below is
scene-local and comes from cues.json (CUE.bNN, injected by hfkit) or the narration's character times (W.*).
World: one coordinate system for all three scenes. The 後端 (bar4) node sits at (1300, 800) on the order
line y = 800. S01's last picture under the title card is S02's first; S02 and S03 share the block, so S02's
last frame and S03's first frame are the same picture by construction.
"""
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # importing group B's stage.py must not write into ch02/hf/B

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import scenes  # noqa: E402  (scene JS, beside this file)

G = hfkit.Group("ch02", "A")
S1, S2, S3 = G.scene("S01"), G.scene("S02"), G.scene("S03")


def words(sc, table):
    return "const W = " + json.dumps({k: sc.word(*v) if isinstance(v, tuple) else sc.word(v) for k, v in table.items()}) + ";\n"


def geo(d):
    return "const GEO = " + json.dumps(d, ensure_ascii=False) + ";\n"


# ------------------------------------------------------------------ write
G.write_scene("s01", "S01", geo(scenes.GEO) + words(S1, scenes.W1) + scenes.S01)
G.write_scene("s02", "S02", geo(scenes.GEO) + words(S2, scenes.W2) + scenes.S02)
G.write_scene("s03", "S03", geo(scenes.GEO) + words(S3, scenes.W3) + scenes.S03)
# the group helper module (scene-specific drawing, see grpA.js), loaded after the shared library
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "grpA.js", HERE / "assets/grpA.js")
G.add_script("assets/grpA.js")
G.write_index("第 2 集 · group A (S01–S03)")

for sc, ev in ((S1, scenes.sfx1(S1)), (S2, scenes.sfx2(S2)), (S3, scenes.sfx3(S3))):
    for f, kind, note in ev:
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())
G.write_handoff(scenes.handoff(S3))
print("group A:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
