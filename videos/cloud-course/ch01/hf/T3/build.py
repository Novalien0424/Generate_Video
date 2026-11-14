"""ch01 group T3 (S09T 研發術語：路上的三個名字, an insert between C's S09 and S10): writes index.html,
compositions/s09t.html and assets/t3.js.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch01 T3

Never edit the generated files: change this file (or t3.js beside it) and rebuild. Every frame is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (sc.word); the F
table below names those frames with their offsets, so the picture (t3.js reads F) and the sound
events (G.sfx below) use the very same numbers.

World: a schematic of the map just used (library stations and lines, not a copy of group C's
frame): the phone at the left, the tangerine order line out (y 780) and its return track (y 900),
後端 at the centre right, 資料庫 and 儲存空間 at the right, the blue photo line (y 250) on top. The
camera visits the phone end (request / response), the photo line (CDN, depots, CloudFront), the
door of the order line (firewall gate, WAF) and the login booth (Cognito); the term card lies in
the same world below the schematic, so the tiles fly from their places into its slots while the
camera pulls back, then the camera settles on the card.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch01", "T3")
sc = G.scene("S09T")
c = sc.cue
w = sc.word

# ------------------------------------------------------------------ geometry (world px)
X0, Y0 = 450, 990          # the term card's place in the world (card px + this = world px)
GEO = {
    "ph": {"x": 30, "y": 150, "h": 770},                 # the phone (369 px wide)
    "XL": 366, "yO": 780, "yR": 900, "yB": 250,          # lines start inside the phone
    "xBE": 1900, "xDB": 2350, "xST": 2350,               # 後端 · 資料庫 (order line) · 儲存空間 (photo line)
    "fe": {"x": 45, "y": 948},                           # 前端 plate under the phone
    "dan": {"x": 500, "h": 180},
    "req": {"x": 440, "y": 388, "post": 452},            # 請求 / Request over 小單 (size 74)
    "res": {"x": 1000, "y": 952, "post": 1012},          # 回覆 / Response under the return track
    "cdn": {"x": 1050},                                  # CDN stop on the photo line, plate above
    "cf": {"x": 1490, "y": 58},                          # CloudFront tile beside the CDN sign
    "depots": [1830, 1250, 520],                         # far → near (the last sits beside the phone)
    "parcels": [640, 740],
    "gate": {"x": 900, "top": 560, "bot": 920, "w": 150},  # the firewall gate spans both tracks
    "gsign": {"x": 892, "y": 952},                       # 防火牆 / Firewall under the return track
    "waf": {"x": 765, "y": 412}, "mark": {"x": 481, "y": 447},
    "booth": {"x": 1400, "w": 150, "h": 164},
    "bsign": {"x": 1392, "y": 952},                      # 登入 / 身分驗證 Authentication
    "badge": {"x": 1512, "y": 690},
    "bubble": {"x": 1480, "y": 470},                     # 你是誰？
    "cog": {"x": 1215, "y": 480}, "vplate": {"x": 1215, "y": 330},
    "danIn": 1150,                                       # 小單 between gate and booth
    "card": {"x": X0, "y": Y0},
    "danCard": {"x": X0 + 1720, "y": Y0 + 900},          # 小單 in the free strip right of the card
    "cams": {
        "wide": {"cx": 1265, "cy": 560, "z": 0.76},
        "phoneEnd": {"cx": 520, "cy": 620, "z": 1.25},   # the phone stays right of the 研發術語 tag
        "resp": {"cx": 700, "cy": 720, "z": 1.0},
        "photo": {"cx": 1300, "cy": 470, "z": 0.79},   # the photo line as a route: phone end, line, 儲存空間; 小單 on its line
        "cdn": {"cx": 1530, "cy": 260, "z": 1.0},
        "door": {"cx": 728, "cy": 760, "z": 1.0},
        "booth": {"cx": 1270, "cy": 770, "z": 1.15},
        "both": {"cx": 1265, "cy": 1015, "z": 0.524},
        "card": {"cx": X0 + 960, "cy": Y0 + 540, "z": 1.0},
    },
}

# ------------------------------------------------------------------ frames (scene-local)
cp0 = w("它把") + 16                       # the photo copies set off from the shelves
V = (GEO["xST"] - GEO["depots"][2]) / (c(7) - cp0)   # constant speed: the nearest copy lands ON b07
F = {
    "open": 9,
    "hi0": w("剛才") - 4,                                  # 小單 (wrapped) hops as 請求 is named
    "post1a": c(2) - 14, "post1b": c(2) - 6, "cam1a": c(2) - 25, "b02": c(2),
    "req": w("request") - 4,
    "arrow0": c(3) - 26, "post2a": c(3) - 14, "post2b": c(3) - 8, "cam2a": c(3) - 29, "b03": c(3),
    "b04": c(4), "pulse1": c(4) + 24, "cam3a": c(4) - 12, "cam3b": c(4) + 16,
    "names": w("名字"),
    "b05": c(5), "dim0": c(5) - 10, "signsOut": c(5) - 10, "cam4a": c(5) - 24, "pulse2": c(5) + 22,
    "cdnPop": c(6) - 24, "b06": c(6), "cdnWord": w("CDN"),
    "dep": [w("它把") + 2, w("它把") + 6, w("它把") + 10],
    "cp0": cp0, "cpLand": [round(cp0 + (GEO["xST"] - x) / V) for x in GEO["depots"]],
    "b07": c(7), "cam5a": c(7) - 20, "cam5b": c(7) + 6,
    "hop0": c(8) - 12, "b08": c(8),
    "cdnWord2": w("CDN", nth=1), "cam6a": c(9) - 24, "b09": c(9),
    "b10": c(10), "par0": c(10) - 15, "cam7a": c(10) - 24, "cam7b": c(10) + 4,
    "b11": c(11), "gsign": c(11) + 8,
    "b12": c(12), "hit2": c(12) + 14, "lift0": c(12) + 28, "lift1": c(12) + 38,
    "walk0": c(12) + 34, "walk1": c(12) + 74, "lower0": c(12) + 78, "lower1": c(12) + 88,
    "b13": c(13), "mark": c(13) + 8,
    "erase0": c(14) - 44, "ret1": c(14) - 36, "type0": c(14) - 28, "b14": c(14),
    "b15": c(15), "gsOut": c(15) - 6, "cam8a": c(15) - 22, "cam8b": c(15) + 2,
    "bpost0": c(16) - 12, "bpost1": c(16) - 6, "b16": c(16), "look16": c(16) + 35,
    "step2": w("二步"),
    "qBox": c(17) - 9, "b17": c(17),
    "pass0": c(18) - 14, "b18": c(18), "pass2": c(18) + 15, "pass3": c(18) + 29, "stamp": c(18) + 33,
    "vortex": w("Vortex", after=18), "bubOut": w("Vortex", after=18) - 8,
    "b19": c(19),
    "vpOut": c(20) - 49, "bsOut": c(20) - 51, "cam9a": c(20) - 49, "cam9b": c(20) - 25,
    "fill": [c(20) - (9 - i) * 3 for i in range(10)],
    "hopC0": c(20) - 35, "hopC1": c(20) - 7, "stub0": c(20) - 19, "stub1": c(20) - 11,
    "b20": c(20), "cam10a": c(20) - 1, "cam10b": c(20) + 27,
    "b21": c(21), "b22": c(22), "tag": c(22) + 7,
    "bu": w("補上"),
    "close": sc.dur - 1,
}
F["closeStart"] = F["close"] - 8
assert F["cpLand"][-1] == c(7), F["cpLand"]

# ------------------------------------------------------------------ scene file + group script
G.write_scene("s09t", "S09T", "S.t3Scene(CUE, " + json.dumps(F) + ");")
terms.use(G)
(G.dir / "assets").mkdir(exist_ok=True)
(G.dir / "assets/t3.js").write_text("window.T3_G = " + json.dumps(GEO) + ";\n" + (HERE / "t3.js").read_text(encoding="utf-8"),
                                    encoding="utf-8")
G.add_script("assets/t3.js")
G.write_index("第 1 集 · group T3 (S09T 研發術語：路上的三個名字)")

# ------------------------------------------------------------------ sound events (same frames as the picture)
SFX = [
    (F["open"] - 8, "flap", "flap wipe opens onto the schematic (story frame → 研發術語)"),
    (F["open"] + 6, "slide", "tag 研發術語 slides in"),
    (F["hi0"], "pop", "小單 (the 請求 parcel) hops at the phone end"),
    (F["b02"], "flap", "sign 請求 / Request flips down; camera pushes to the phone end"),
    (F["req"], "pop", "小單 bounces as 'request' is said"),
    (F["arrow0"], "slide", "an arrow runs back along the return track to the phone"),
    (F["b03"], "flap", "sign 回覆 / Response flips down"),
    (F["b04"], "whoosh", "both lines pulse along their length; 小單 unwraps; camera pulls back"),
    (F["b05"], "chime", "the photo line lights, the order line dims; camera rises to it"),
    (F["cdnPop"], "chime", "new stop pops on the photo line"),
    (F["b06"], "flap", "its sign flips: CDN / 內容傳遞網路"),
    (F["dep"][0], "pop", "depot 1 pops on the photo line"),
    (F["dep"][1], "pop", "depot 2"),
    (F["dep"][2], "pop", "depot 3, beside the phone"),
    (F["cp0"], "whoosh", "the tea photo copies itself out along the line to the depots"),
    (F["b08"], "confirm", "the menu photos fill at once from the nearest depot"),
    (F["b09"], "tap", "AWS tile CloudFront (CDN) snaps in beside the CDN stop"),
    (F["par0"], "slide", "two marked parcels slide out of the phone; camera pans to the door"),
    (F["b11"], "stamp", "the firewall gate drops across the line in front of 後端"),
    (F["gsign"], "flap", "gate sign 防火牆 / Firewall"),
    (F["b12"], "delay", "parcel 1 (red cross) bounces off the gate"),
    (F["hit2"], "delay", "parcel 2 bounces off the gate"),
    (F["lift0"], "slide", "the gate lifts; 小單 walks through"),
    (F["lower0"], "slide", "the gate drops back"),
    (F["b13"], "tap", "AWS tile WAF (防火牆) lands on the gate"),
    (F["mark"], "slide", "Vortex 參考 mark beside it"),
    (F["type0"], "write", "the sign's second line retypes to Web Application Firewall"),
    (F["b15"], "pop", "a login booth pops just inside the gate; camera pushes in"),
    (F["b16"], "flap", "booth sign 登入 / 身分驗證 Authentication"),
    (F["step2"], "step", "step badge ② drops on the booth"),
    (F["qBox"], "pop", "the booth asks 你是誰？ (typed)"),
    (F["b17"], "tap", "小單 holds up its pass"),
    (F["pass0"], "slide", "the pass goes into the booth"),
    (F["stamp"], "stamp", "… and comes back stamped"),
    (F["vortex"], "slide", "Vortex 參考 plate slides in"),
    (F["b19"], "tap", "AWS tile Cognito lands on the booth"),
    (F["cam9a"], "whoosh", "camera pulls back: the map and the card"),
    (F["hopC0"], "whoosh", "小單 leaps down beside the card"),
] + [(f, "flap", f"tile {i + 1} of 10 settles into its slot") for i, f in enumerate(F["fill"]) if i % 3 == 0 and i < 9] + [
    (F["b20"], "confirm", "the last tile (Cognito) lands; camera settles on the card"),
    (F["b21"], "flap", "title plate 簡化的雲端架構圖 flips down"),
    (F["b22"], "tick", "the empty slots pulse"),
    (F["tag"], "pop", "tag 第 2 集 swings onto the 訊息 column"),
    (F["closeStart"], "flap", "flap wipe closes onto the story's next frame"),
]
for f, kind, note in SFX:
    G.sfx("S09T", f, kind, note)
print("sfx:", G.write_sfx(), len(SFX), "events")
G.write_handoff({
    "note": "Insert group: opens on assets/plates/before.png (group C frame 2468) and closes on assets/plates/after.png "
            "(group C frame 2469, the first frame of S10's pull-back), both pixel for pixel.",
    "frames": {"open_complete": F["open"], "close_start": F["closeStart"], "plate_whole": F["close"]},
})
print("group T3:", G.dur_f, "frames;", [h["id"] for h in G.hosts])
