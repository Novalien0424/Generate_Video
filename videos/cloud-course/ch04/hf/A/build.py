"""ch04 group A (S01–S03, film frames 0–3046): writes index.html, compositions/s01–s03.html, assets/grpA4.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch04 A

Never edit the generated HTML: change this file, the scene modules beside it (sc01–sc03.py, geo4.py) or grpA4.js,
and rebuild. Every frame is scene-local and comes from cues.json (CUE.bNN, injected by hfkit) or the narration's
character times (each scene module's timing(): the same table drives the JS and the sound events).
Seams: S01 shows S02's opening picture under its title card (GA4.open02); S03 rebuilds S02's last frame
(GA4.final02). S03's last frame is followed by a hard cut to group B.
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
import geo4  # noqa: E402
import sc01  # noqa: E402
import sc02  # noqa: E402
import sc03  # noqa: E402

G = hfkit.Group("ch04", "A")
S1, S2, S3 = G.scene("S01"), G.scene("S02"), G.scene("S03")
assert geo4.END02 == S2.dur - 1, "geo4.END02 must be S02's last frame"

terms.use(G, layout="course2")   # bobo-terms.js: signs, tiles, the Vortex mark (and Bobo.textW for the props)
props.use(G)                     # bobo-props.js: boxes, laptop, bin, lot, directory board, crate, cards, rack, wrench
(HERE / "assets").mkdir(exist_ok=True)
shutil.copy2(HERE / "grpA4.js", HERE / "assets/grpA4.js")
G.add_script("assets/grpA4.js")

G.write_scene("s01", "S01", geo4.js() + sc01.js(S1))
G.write_scene("s02", "S02", geo4.js() + sc02.js(S2))
G.write_scene("s03", "S03", geo4.js() + sc03.js(S3))
G.write_index("第 4 集 · group A (S01–S03)")

for sc, mod in ((S1, sc01), (S2, sc02), (S3, sc03)):
    for f, kind, note in mod.sfx(sc):
        G.sfx(sc.id, f, kind, note)
print("sfx:", G.write_sfx())

# what group B needs to continue (a hard cut): the last frame and the rack of setting cards on screen
G.write_handoff({
    "note": f"S03's last frame (group frame {G.dur_f - 1}): the Parameter Store tile over a rack of setting cards (4 x 3, every slot "
            "filled), the small Vortex 參考 mark to the tile's right, no 研發術語 tag. Group B opens with a hard cut "
            "(storyboard S04 transition_in), so nothing here has to be matched pixel for pixel; the rack's screen box is "
            "given in case B wants to cut to the same rack. Rack: shared props S.cardRack({cols: 4, rows: 3}) default "
            "cells (96 x 62, gap 16, pad 22), 476 x 262 px at world scale, seen at camera zoom 1.6; 小單 stands right of "
            "the rack on its line (which runs under the rack and down off the bottom edge), looking up at the tile.",
    "S03_last_frame": {"rack_world_top_left": geo4.RACK, "rack_world_size": [476, 262], "camera_zoom": 1.6,
                       "rack_screen_box_approx": {"x0": 446, "y0": 393, "x1": 1208, "y1": 812},
                       "tile_screen_box_approx": {"x0": 330, "y0": 130, "x1": 1325, "y1": 338},
                       "dan_feet_screen_approx": {"x": 1352, "y": 854}},
})
print("group A:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
