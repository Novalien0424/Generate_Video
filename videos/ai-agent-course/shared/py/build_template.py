"""__UNIT__ group __GROUP__: writes index.html and one compositions/<scene>.html per scene.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/ai-agent-course/scripts/hfgroup.py build __UNIT__ __GROUP__

Never edit the generated HTML: change this file and rebuild. Frames come from cues.json (CUE.bNN, injected per
scene by hfkit) or from the narration's character times (W.*, via words()); never type a time in seconds.
Read videos/ai-agent-course/shared/README.md first; shared/kit/build.py is the worked reference for every component.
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
    return "const W = " + json.dumps({k: sc.word(v) for k, v in table.items()}, ensure_ascii=False) + ";\n"


SCENES = {}  # sid → JS (one entry per scene; split a long scene into parts with write_scene(start=, dur=))
KEY = {}     # sid → up to 3 beat numbers to mark for snapshot --review (the PEAK first)

for sid, sc in G.scenes.items():
    print(f"{sid}: {sc.dur} frames, group frames {sc.start}–{sc.start + sc.dur - 1}, cues "
          + " ".join(f"b{b:02d}@{c['frame_local']}" for b, c in sorted(sc.cues.items())))
    js = SCENES.get(sid) or (words(sc, {}) + r"""
// TODO: the scene's beats, each landing on CUE.bNN (unbuilt placeholder: the scene id on the desk)
S.chip({text: "%s", x: 80, y: 80, size: 60}).show(0);
""" % sid)
    G.write_scene(sid.lower(), sid, js, key=KEY.get(sid, ()))

G.write_index()
# G.sfx("S03", sc.cue(5), "tap", "玉 lands") for every visible event, then write the file:
if G.events:
    G.write_sfx()
