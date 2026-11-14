"""ch01 group T1 (S03T 研發術語：前端, an insert between A's S03 and B's S04): writes index.html,
compositions/s03t.html and assets/t1.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch01 T1

Never edit the generated files: change this file (or t1.js beside it) and rebuild. Every frame is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (sc.word); the F
table below names those frames with their offsets, so the picture (t1.js reads F) and the sound
events (G.sfx below) use the very same numbers.

World = screen at the identity camera. The order line runs across the lower third (y 800); the
前端 station sign is planted on it at the left (小單 brings it in as a blank plate on its head);
the framework story (page, chips) sits top-middle, the two phones stand on the line as stations,
the Vortex 參考 column docks at the right, and the term card peeks in at the bottom (HUD).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch01", "T1")
sc = G.scene("S03T")
c = sc.cue
w = sc.word

# ------------------------------------------------------------------ geometry (world px; identity camera = screen)
GEO = {
    "yO": 800,                       # order line
    "danX": 170, "danH": 200,        # 小單 stands left of the sign
    "nodeX": 330, "signX": 322, "signY": 571, "signSize": 72,   # 前端 station: node on the line, plate above
    "pageX": 560, "pageY": 104, "pageK": 1.15,   # the blank web page (560 x 370, drawn 15 % larger): top-middle, over the sign
    "chX": 700, "chY": 580, "chUpX": 790, "chUp": 160,          # 常見的框架 row beside the sign; slides up (and right) on b08
    "iosX": 960, "andX": 1220,       # the two phones stand on the line as stations
    "vpX": 1480, "vpY": 130,         # Vortex 參考 column: plate (stack, 387 x 218), two tiles (130 tall), caption
    "t1Y": 372, "t2Y": 520, "capY": 674,
    "bubX": 826, "bubY": 366,        # 研發's speech mark under the chips row, its tail pointing up at React
    "tie": [[786, 266], [736, 266], [736, 514], [684, 566]],   # React chip (left edge) → the 前端 sign's top-right corner
    "cams": {"wide": {"cx": 960, "cy": 540, "z": 1},
             "open": {"cx": 520, "cy": 640, "z": 1.3},      # 小單 large from the first frame the canvas shows
             "sign": {"cx": 540, "cy": 650, "z": 1.42},
             "page": {"cx": 725, "cy": 462, "z": 1.34},     # page (~53 % of the height), sign + 小單, chips: one tight frame
             "end": {"cx": 960, "cy": 560, "z": 0.94}},
}

# ------------------------------------------------------------------ frames (scene-local)
F = {
    "open": 9,                          # the flap wipe opens ON 9 (b01 is frame 2); tag ON 15
    "walk0": 0, "walk1": 62,            # 小單 is already walking in (blank plate on its head) as the canvas opens
    "lookUp": 80,                       # … looks up at the plate
    "nodePop": w("前端") - 33,          # the station node pops on the line
    "post0": w("前端") - 29, "post1": w("前端") - 19,   # its post draws up
    "hop0": w("前端") - 17, "hop1": w("前端") - 3,     # 小單 hops and tosses the plate …
    "toss0": w("前端") - 10,
    "plant": w("前端"),                 # … which lands on the post ON 前端
    "push0": c(2) - 26,                 # push to the sign
    "flip": c(2),                       # 前端 / Front end
    "fe": w("front end"),
    "cam2a": w("現在做") + 4, "cam2b": c(3) - 13,     # rise to frame the page area
    "page": c(3),                       # the blank page lands from the right edge
    "penStop": w("寫"),                 # the pen's one wobbly line stops
    "penLift": w("寫") + 9,
    "skel": c(4),                       # the framework drops in whole
    "label": c(4) + 8,                  # 常見的框架
    "lean": c(5),                       # 最常聽到的三個是 …: 小單 leans in
    "react": w("React"),                # React lands on its spoken word (the cue starts 2 s earlier)
    "vue": c(6), "angular": c(7),
    "b08": c(8),
    "ios": w("iOS"), "android": w("Android"),
    "vp": c(9), "vortex": w("Vortex", after=9),
    "t1": c(10), "t2": c(11), "cap": c(11) + 16,
    "suoyi": w("所以") + 16,
    "bub": c(12), "light": c(12) + 6, "tie0": c(12) + 4, "tie1": c(12) + 16,
    "b13": c(13), "lit": c(13) + 8, "pull0": c(13) - 18, "pull1": c(13) + 4,
    "blink": c(13) + 44,
    "close": sc.dur - 1,
}
F["closeStart"] = F["close"] - 8

# ------------------------------------------------------------------ scene file + group script
JS = "S.t1Scene(CUE, " + json.dumps(F) + ");"
G.write_scene("s03t", "S03T", JS)
terms.use(G)  # bobo-terms.js after the library + the official AWS icons in assets/aws/
(G.dir / "assets").mkdir(exist_ok=True)
(G.dir / "assets/t1.js").write_text("window.T1_G = " + json.dumps(GEO) + ";\n" + (HERE / "t1.js").read_text(encoding="utf-8"),
                                    encoding="utf-8")
G.add_script("assets/t1.js")
G.write_index("第 1 集 · group T1 (S03T 研發術語：前端)")

# ------------------------------------------------------------------ sound events (same frames as the picture)
SFX = [
    (F["open"] - 8, "flap", "flap wipe opens the canvas (story frame → 研發術語)"),
    (F["open"] + 6, "slide", "tag 研發術語 slides in from the left"),
    (F["open"], "step", "小單 walks in on the order line, a blank plate on its head (already moving as the canvas opens)"),
    (F["nodePop"], "pop", "station node pops on the line; its post draws up"),
    (F["hop0"], "whoosh", "小單 hops and tosses the plate"),
    (F["plant"], "tap", "the blank plate lands on its post (前端)"),
    (F["flip"], "flap", "sign flips to 前端 / Front end; camera pushes in"),
    (F["page"], "slide", "the blank web page slides in from the right edge"),
    (F["page"] + 2, "write", "a pen starts one wobbly line (until it stops)"),
    (F["skel"], "stamp", "the ready-made framework drops onto the page in one piece"),
    (F["label"], "slide", "row label 常見的框架"),
    (F["react"], "pop", "chip React (on its spoken word)"),
    (F["vue"], "pop", "chip Vue"),
    (F["angular"], "pop", "chip Angular"),
    (F["b08"] - 4, "slide", "the page leaves; the chips row slides up"),
    (F["b08"], "whoosh", "two phones rise from the bottom edge onto the line (iOS, Android)"),
    (F["ios"], "tick", "iOS station lights"),
    (F["android"], "tick", "Android station lights"),
    (F["vp"], "slide", "Vortex 參考 plate slides in from the right edge"),
    (F["vp"] + 1, "stamp", "the plate docks (soft stamp)"),
    (F["t1"], "tap", "tile 網頁版 (browser client icon) snaps in, name typed"),
    (F["t2"], "tap", "tile 手機 App (mobile client icon) snaps in, name typed"),
    (F["cap"], "slide", "caption Browser & App"),
    (F["bub"], "pop", "研發's speech mark 這個要改 React drops in"),
    (F["light"], "tick", "chip React lights; a short line ties it to the 前端 sign"),
    (F["b13"] + 2, "pop", "小單 hops, happy, toward the sign"),
    (F["b13"], "whoosh", "the term card peeks in at the bottom; camera pulls back"),
    (F["lit"], "tick", "the card's 前端 column lights (Browser & App)"),
    (F["closeStart"], "flap", "flap wipe closes onto the story's next frame"),
]
for f, kind, note in SFX:
    G.sfx("S03T", f, kind, note)
print("sfx:", G.write_sfx(), len(SFX), "events")
G.write_handoff({
    "note": "Insert group: opens on assets/plates/before.png (group A's last frame) and closes on assets/plates/after.png "
            "(group B's first frame), both pixel for pixel; the next group (B) is unchanged.",
    "frames": {"open_complete": F["open"], "close_start": F["closeStart"], "plate_whole": F["close"]},
})
print("group T1:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
