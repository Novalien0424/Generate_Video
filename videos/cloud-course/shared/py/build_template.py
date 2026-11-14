"""__UNIT__ group __GROUP__: writes index.html and one compositions/<scene>.html per scene.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build __UNIT__ __GROUP__

Never edit the generated HTML: change this file and rebuild. Frames come from cues.json (CUE.bNN,
injected per scene by hfkit) or from the narration's character times (W.*, via words()).
Read videos/cloud-course/shared/README.md first; ch01/hf/A/build.py is the worked example.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402

G = hfkit.Group("__UNIT__", "__GROUP__")


def words(sc, table):
    """{name: words in the narration} → `const W = {name: scene-local frame}` for the scene's JS."""
    return "const W = " + json.dumps({k: sc.word(v) for k, v in table.items()}) + ";\n"


SCENES = {}  # sid → JS (one entry per scene; split a long scene into parts with write_scene(start=, dur=))

for sid, sc in G.scenes.items():
    js = SCENES.get(sid) or (words(sc, {}) + r"""
S.future({x0: -600, y0: -400, x1: 3000, y1: 1500, seed: 1, n: 12});
// TODO: the scene's beats, each landing on CUE.bNN
""")
    G.write_scene(sid.lower(), sid, js)

G.write_index("__UNIT__ · group __GROUP__")
# G.sfx("S04", frame, "stamp", "重算 stamped on 小單") for every visible event, then:
G.write_sfx()
