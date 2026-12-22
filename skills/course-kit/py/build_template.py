"""__UNIT__ group __GROUP__: writes index.html and one compositions/<scene>.html per scene.

    python <kit>/scripts/hfgroup.py build __UNIT__ __GROUP__      (from anywhere inside the course)

Never edit the generated HTML: change this file and rebuild. Frames come from cues.json (CUE.bNN, injected per
scene by hfkit) or from the narration's character times (W.*, via words()); never type a time in seconds.
Read the kit's references/library.md first; the kit sheet (`hfgroup.py kit`, source kit/build.py) is the worked
reference for every component.
"""
import json
import os
import sys

# The kit's Python side, found in one place: hfgroup.py passes COURSE_KIT_PY; the path written here when the group
# was made is the fallback for running this file by hand.
sys.path.insert(0, os.environ.get("COURSE_KIT_PY") or "__KIT_PY__")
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
# G.sfx("S03", sc.cue(5), "tap", "the map lands") for every visible event, then write the file:
if G.events:
    G.write_sfx()
