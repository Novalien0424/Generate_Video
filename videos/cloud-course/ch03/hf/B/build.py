"""ch03 group B (S04–S06, film frames 2752–6188): writes index.html and compositions/s04, s05, s06.html.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/scripts/hfgroup.py build ch03 B

Never edit the generated HTML: change this file (or groupb.js, copied to assets/) and rebuild. Every frame below is
scene-local and comes from cues.json (CUE.bNN) or the narration's character times (W.*); the same frame numbers feed
the sound events, so picture and sound cannot drift.

Worlds. S04 is a shelf, two treadmills and a bin on a floor line (y 720). Its pad pans along that line to the demo
stage (GB.stage), built X0 px further right; S05 is that stage in its own coordinates, so S04's last frame is S05's
first by construction (same props, same future network shifted by X0, 小單 squashing on the stop in both). S05's pad
folds the stage away and leaves the floor line and 小單; S06 opens on exactly that and puts its two stations on it.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/py"))
import hfkit  # noqa: E402
import props  # noqa: E402
import terms  # noqa: E402

G = hfkit.Group("ch03", "B")
S4, S5, S6 = G.scene("S04"), G.scene("S05"), G.scene("S06")


def fill(js, **kw):
    for k, v in kw.items():
        js = js.replace("@" + k + "@", v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    assert "@" not in js.replace("@media", ""), [ln for ln in js.splitlines() if "@" in ln][:3]
    return js


# ------------------------------------------------------------------ shared geometry (world px)
Y, GND = 720, 708                     # the floor line (24 px) and the ground on it
X0 = 2200                             # the demo stage, further along S04's line
NET4 = {"x0": -400, "y0": -260, "x1": 2050, "y1": 1300, "seed": 34, "n": 11}
NET5 = {"x0": X0 - 200, "y0": -260, "x1": X0 + 2150, "y1": 1300, "seed": 35, "n": 11}
shift = lambda n, dx: dict(n, x0=n["x0"] + dx, x1=n["x1"] + dx)
FLOOR = [[-400, Y], [X0 + 2400, Y]]
FLOOR5 = [[-30, Y], [1790, Y]]            # S05: within 120 px of the frame at the group midpoint (frame-check)
FLOOR5X = [[[-1200, Y], [-20, Y]], [[1780, Y], [3000, Y]]]    # its extensions, off-camera at that frame

# S04: bin rolls in under the shelf (b07) | treadmill 1 | wall | treadmill 2 (drops in at b09). The crate and treadmill 1
# stand close, so b02-b05 can be framed close; the frame widens only when the second treadmill arrives.
L4 = {"Y": Y, "G": GND, "shelf": [20, 490, 500], "crate": [230, 250], "cup": 440, "dan0": 465,
      "t1": 760, "wall": 1021, "t2": 1225, "bw": 120, "bin": [230, 220], "isign": [372, 330], "csign": [736, 748],
      "m1": [60, 110], "m2": [820, 110], "m3": [560, 80], "x2": [1021, 380], "tools": [640, 250]}
CAM4 = {"c0": {"cx": 330, "cy": 500, "z": 2.2}, "c1": {"cx": 550, "cy": 590, "z": 1.55}, "c2": {"cx": 555, "cy": 439, "z": 1.75},
        "c4": {"cx": 700, "cy": 520, "z": 1.2}, "c4d": {"cx": 706, "cy": 525, "z": 1.22}, "c5": {"cx": 380, "cy": 380, "z": 1.5},
        "c6": {"cx": 760, "cy": 482, "z": 1.2}, "c7": {"cx": 741, "cy": 326, "z": 1.28}}

# S05: the demo stage (local coordinates; S04 builds it at X0), packed so the wide shot can sit at zoom 1.13
P5 = {"Y": Y, "G": GND, "shelf": [30, 420, 450], "crate": [200, 300], "bin": [200, 250], "t1": 700, "t2": 1190, "bw": 128,
      "plateDy": 147, "phase2": 2.385, "phone": [1490, 190, 480], "dan": 420, "dan2": 445, "eraser": [540, 470],
      "lineA": [[675, 390], [675, 310], [1570, 310]], "lineB": [[1165, 390], [1165, 362], [1570, 362]],
      "notice": [1130, 200], "desk": [40, 896], "board": [1150, 24], "counter": [548, 300], "x2": [460, 784]}
CAM5 = {"wide": {"cx": 880, "cy": 505, "z": 1.10}, "box1": {"cx": 350, "cy": 545, "z": 1.5},
        "shelf": {"cx": 742, "cy": 500, "z": 1.3}, "back": {"cx": 880, "cy": 510, "z": 1.06}, "close6": {"cx": 1440, "cy": 640, "z": 1.9}}
CAM4["cp"] = {"cx": X0 + CAM5["wide"]["cx"], "cy": CAM5["wide"]["cy"], "z": CAM5["wide"]["z"]}

# S06: two stations on the floor line; their columns stand above it (taller frames, plates 48 / 52 px), signs below it
P6 = {"nodeV": 470, "nodeC": 1450, "signY": 752, "q": [960, 830], "div": [956, 60, 360],
      "colL": [40, 210, 860, 510], "colR": [1020, 210, 860, 510], "frame": [30, 34, 800, 420], "osL": 48, "osR": 52,
      "big": [96, 140], "clock": [420, 188], "boot": [474, 164], "sec": [1450, 190],
      "vpic": [340, 546, 260, 150], "cpic": 1466, "bigCol": [430, 200, 1060, 520], "bigFrame": [30, 34, 1000, 430],
      "ec2": [1336, 168], "rent": [600, 234], "dan": 960, "danIn": 1200, "danEnd": 300}
CAM6 = {"start": CAM5["close6"], "med": {"cx": 930, "cy": 700, "z": 1.22}, "wide": {"cx": 960, "cy": 540, "z": 1.0},
        "left": {"cx": 470, "cy": 620, "z": 1.68}, "right": {"cx": 1450, "cy": 600, "z": 1.68},
        "wideD": {"cx": 960, "cy": 545, "z": 1.02}, "rightD": {"cx": 1462, "cy": 604, "z": 1.72}}


def W(sc, table):
    """{name: (text, after, nth) | text} → {name: scene-local frame} (character times)."""
    out = {}
    for k, v in table.items():
        t, after, nth = (tuple(v) + (None, 0)[len(v) - 1:]) if isinstance(v, tuple) else (v, None, 0)
        out[k] = sc.word(t, after=after, nth=nth)
    return out


# ================================================================== S04 容器：正在運作的那一份
w4 = W(S4, {"bei": "杯", "yin": "飲", "zhao": "照", "rq": ("容器", 3), "cn": "container", "ying": ("映像檔", 5), "huo": "活",
            "pao": "跑", "ting": "停", "rq1": ("容器", 8), "rq2": ("容器", 8, 1), "ge": "隔", "ge2": "各用", "ban": ("版", 11),
            "ying2": ("映像檔", 11), "ji": ("幾", 12), "fen": ("份", 12), "rq3": ("容器", 12), "feng": "封裝", "qi": "啟動",
            "dk": ("Docker", 13), "dk2": ("Docker", 14)})
c4 = S4.cue
F4 = {"stop0": c4(6) - 5, "take": c4(7), "spill0": c4(10) - 22, "spill1": c4(10) + 3, "p1a": c4(11) + 6, "p1b": w4["ban"] + 24,
      "m1out": c4(12) - 12, "p2a": c4(12) + 6, "p2b": w4["fen"], "m2out": c4(13) - 16, "m3in": c4(14) - 8, "type1": w4["dk2"] + 11,
      "hold": S4.speech_end, "tagout": S4.dur - 36, "badge": S4.dur - 24, "pan0": S4.dur - 23,
      "pan1": S4.dur - 1, "walk1": S4.dur - 3}
S04 = r"""
const L = @L@, P = @P@, X0 = @X0@, CAM = @CAM@, W = @W@, F = @F@;
S.future(@NET4@); S.future(@NET5@);
S.line({pts: @FLOOR@, z: 2}).full(0);
S.cam.cut(0, CAM.c0);
// ---- on screen at the cut (group A ends on the press): the sealed, padlocked crate on its shelf; an empty cup beside it
S.shelf({x: L.shelf[0], y: L.shelf[1], w: L.shelf[2]});
const cr = S.crate({x: L.crate[0], y: L.shelf[1], w: L.crate[1], sealed: true, lock: true, labels: ["v1.2"], z: 9});
const cup = GB.cup(S, {x: L.cup, y: L.shelf[1], h: 150});
const ST = GB.stage(S, X0, P);                       // the demo stage further along the line (in shot only in the pad)
const D = S.dan({x: L.dan0, y: L.Y - 12, h: 160, pose: "curious", seed: 41});
D.look(0, -8, -7, 1).lean(0, -5, 1);
// b01 小單 looks from the crate up to the cup: 還不是一杯飲料 (the dotted cup wobbles: nothing in it), a small head shake
D.blink(22).look(W.bei - 10, -2, -10).lean(W.bei - 10, -9, 8);
cup.wobble(W.bei);
D.lean(W.yin + 2, -3, 4).lean(W.yin + 7, -13, 5).lean(W.yin + 13, -6, 5);
// b02 照著它做出來: the cup outline wipes away, a treadmill rolls in, the camera widens; a box unfolds out of the crate
cup.out(W.zhao + 6, "mask");
const t1 = S.runbox({x: L.t1, y: L.G, bw: L.bw, empty: true, z: 4});
t1.belt.in(CUE.b02 - 20, "right", {dist: 900});
S.cam.move(W.zhao - 4, CUE.b02, CAM.c1);
t1.unfold(CUE.b02, {from: cr}); t1.run(CUE.b02);
D.look(CUE.b02 - 28, 9, -4).lean(CUE.b02 - 28, 5, 8).pose(CUE.b02, "happy").hop(CUE.b02 + 2, CUE.b02 + 12, {x: L.dan0, y: L.Y - 12}, {peak: 30});
// b03 the tag slides in; the treadmill's station sign lands on 容器; b04 its English line, last letter on "container"
const tag = S.termTag({z: 50}); tag.in(CUE.b03);
const cs = S.termSign({zh: "容器", en: "Container", x: 0, y: L.csign[1], size: 56, state: "one", z: 7});
cs.el.style.left = (L.csign[0] - cs.size("two").w / 2).toFixed(1) + "px";
cs.in(W.rq, "flip"); cs.second(W.cn);
D.pose(CUE.b03 - 6, "curious").look(W.rq - 6, 9, 7).lean(W.rq - 6, 4, 8);
// b05 the crate's sign: 映像檔 / Image (S03's name), dead still while the belt keeps running
const is = S.termSign({zh: "映像檔", en: "Image", x: L.isign[0], y: L.isign[1], size: 56, state: "two", z: 7});   // beside the crate
is.in(W.ying, "flip");
D.look(W.ying - 4, -9, -8).lean(W.ying - 4, -6, 8).blink(W.ying + 26);
// 小單 turns to the box: it is alive, the crate is not
D.pose(F.stop0 - 70, "neutral").look(F.stop0 - 60, 9, -5).lean(F.stop0 - 60, 5, 8).hop(F.stop0 - 44, F.stop0 - 32, {x: L.dan0, y: L.Y - 12}, {peak: 40});
// b06 容器是活的，會跑、會停: lamp pulse on 活; it stops a beat before 跑, runs on 跑, stops on 停; push to the box
S.cam.move(W.huo, CUE.b06, CAM.c2);
t1.box.lampPulse(W.huo);
t1.stop(F.stop0); t1.run(W.pao); t1.box.lampPulse(W.pao); t1.stop(W.ting);
// b07 整個丟掉: a bin rolls in under the shelf and the box tips into it, back over 小單's head
const bin = S.bin({x: L.bin[0], y: L.G, w: L.bin[1], z: 5}); bin.in(F.take - 18, "left", {dist: 700});
bin.take(F.take, t1.box, {dur: 14});
D.pose(F.take - 12, "squeezed").pose(F.take + 4, "happy").look(F.take + 4, -9, 2);
// b08 再做一份新的: an identical box unfolds out of the crate onto the same treadmill; the camera widens
const t1b = S.runbox({x: L.t1, y: L.G, bw: L.bw, empty: true, post: false, z: 4});
t1b.belt.hide(); t1b.unfold(CUE.b08, {from: cr}); t1b.run(CUE.b08); t1.belt.run(CUE.b08);
S.cam.move(CUE.b08 - 28, CUE.b08, CAM.c1);
D.look(CUE.b08 - 26, -9, -6).look(CUE.b08 + 4, -9, -2).pose(CUE.b08 + 4, "curious");
// b09 容器跟容器之間是隔開的: a second treadmill drops in, a second box unfolds on it; the wall drops between them
const t2 = S.runbox({x: L.t2, y: L.G, bw: L.bw, empty: true, z: 4, phase: 1.1});
t2.belt.in(W.rq1, "drop", {dist: 260});
t2.unfold(W.rq2, {from: cr}); t2.run(W.rq2);
const wall = S.wall({x: L.wall, y: L.G, h: 250, z: 5}); wall.drop(W.ge);
S.cam.move(CUE.b09 - 30, CUE.b09, CAM.c4);
S.cam.move(CUE.b09 + 4, CUE.b11 - 22, CAM.c4d, {ease: "sine"});   // a slow drift while the two boxes run side by side
// 各用各的: each lamp in turn; b10 不會互相弄亂: sheets spill out of one box and stop at the wall
t2.box.lampPulse(W.ge2 + 4); t1b.box.lampPulse(W.ge2 + 14);
t1b.box.spill(F.spill0, F.spill1, {to: L.wall - 19, n: 3, dir: 1});
t2.box.lampPulse(CUE.b10 + 10);
D.look(F.spill0, 9, -2).lean(F.spill0, 6, 8).look(CUE.b10 + 8, 9, -6).lean(CUE.b10 + 20, 0, 8);
D.pose(F.spill1 + 2, "curious").hop(F.spill1 + 4, F.spill1 + 16, {x: L.dan0, y: L.Y - 12}, {peak: 54}).pose(F.spill1 + 30, "happy").hop(F.spill1 + 40, F.spill1 + 50, {x: L.dan0, y: L.Y - 12}, {peak: 40});
// b11 版本是哪一個: a 研發 speech mark from the top edge; a pointer runs to the crate's label and v1.2 slaps on
const m1 = GB.say(S, {text: "版本是哪一個？", tag: "研發", x: L.m1[0], y: L.m1[1], at: 0.6, len: 46}); m1.in(CUE.b11, "top", {dist: 500});
const p1 = S.pointer({pts: [[L.m1[0] + 241, L.m1[1] + 152], [L.m1[0] + 241, 416]], z: 9}); p1.draw(F.p1a, F.p1b - 6);
cr.label(F.p1b, "v1.2");
is.pulse(W.ying2);
D.look(CUE.b11 - 4, -7, -10).lean(CUE.b11 - 4, -4, 8);
m1.out(F.m1out, "top"); p1.out(F.m1out, "mask");
// b12 現在跑了幾份: the second mark; its pointer runs down between the boxes; ×2 lands on 份
const m2 = GB.say(S, {text: "現在跑了幾份？", tag: "研發", x: L.m2[0], y: L.m2[1], at: 0.55, len: 46}); m2.in(CUE.b12, "top", {dist: 500});
const p2 = S.pointer({pts: [[L.x2[0], 226], [L.x2[0], 322]], z: 9}); p2.draw(F.p2a, F.p2b - 6);
const x2 = S.chip({text: "×2", x: L.x2[0], y: L.x2[1], kind: "ink", size: 56, anchor: "center", z: 9}); x2.in(F.p2b, "oversize");
t2.box.lampPulse(F.p2b); t1b.box.lampPulse(F.p2b + 3); cs.pulse(W.rq3);
D.look(CUE.b12 - 4, 9, -9).look(F.p2b, 9, -4);
m2.out(F.m2out, "top"); p2.out(F.m2out, "mask");
// the camera goes to each question's answer: the shelf (b11), the boxes (b12), then shelf and treadmill together (b13)
S.cam.move(CUE.b11 - 20, CUE.b11, CAM.c5); S.cam.move(CUE.b12 - 20, CUE.b12, CAM.c6); S.cam.move(CUE.b13 - 20, CUE.b13, CAM.c7);
// 負責封裝和啟動: the crate on 封裝, the boxes on 啟動; b13 the row label, then Docker on its spoken word
cr.pulse(W.feng); t2.box.lampPulse(W.qi); t1b.box.lampPulse(W.qi + 3);
const ch = S.choices({x: L.tools[0], y: L.tools[1], label: "最有名的工具", items: ["Docker"], z: 8});   // between the image (crate) and the containers (treadmills)
ch.label(CUE.b13); ch.pop(0, W.dk);
D.pose(W.dk, "happy").look(W.dk, -2, -10).lean(W.dk, -2, 8).blink(W.dk + 40);
// b14 the third mark is typed as it is said: 把它包成 Docker; 小單 nods along (three small leans); the tag leaves
const m3 = GB.say(S, {text: "把它包成 Docker", tag: "研發", x: L.m3[0], y: L.m3[1], at: 0.85, len: 46, typed: true}); m3.in(F.m3in, "top", {dist: 500}); m3.type(CUE.b14, F.type1);
D.look(F.m3in, 8, -9).lean(CUE.b14 + 2, 7, 5).lean(CUE.b14 + 9, -2, 5).lean(CUE.b14 + 16, 7, 5).lean(CUE.b14 + 23, -2, 5).lean(CUE.b14 + 30, 7, 5).lean(CUE.b14 + 37, 0, 5);
// the hold after the line (the name stays readable): the speech mark bobs once, Docker pulses, 小單 gives a small happy hop
S.tween(m3.el, F.hold + 1, F.hold + 7, {y: 0}, {y: -7}, "power2.out"); S.tween(m3.el, F.hold + 7, F.hold + 17, {y: -7}, {y: 0}, "power2.inOut");
ch.chip(0).pulse(F.hold + 6);
D.lean(F.hold + 2, 0, 6).hop(F.hold + 8, F.hold + 18, {x: L.dan0, y: L.Y - 12}, {peak: 26});
tag.out(F.tagout);
// pad: along the line to the demo stage (a whip-pan); 小單 runs ahead of the camera and lands on the stage; desk and 示意 arrive
D.look(F.pan0, 0, 0, 4).walk(F.pan0, F.walk1, {x: X0 + P.dan, y: L.Y - 12});
S.cam.move(F.pan0, F.pan1, CAM.cp, {ease: "inOut2", blur: true});
const desk = S.ctlDesk({hud: true, hidden: true, x: P.desk[0], y: P.desk[1], buttons: [{text: "啟動"}, {text: "刪除", kind: "outline"}], z: 32});
desk.in(F.pan1, "bottom", {dist: 300});
S.demo().in(F.badge, "flip");   // after the tag has gone (same place, same family)
"""
S04 = fill(S04, L=L4, P=P5, X0=X0, CAM=CAM4, W=w4, F=F4, NET4=NET4, NET5=NET5, FLOOR=FLOOR)
S4_SFX = [(0, "tap", "cut in: the sealed crate on its shelf"),
          (w4["bei"], "tick", "the dotted cup outline wobbles: empty"),
          (c4(2) - 20, "slide", "a treadmill rolls in from the right"),
          (c4(2) - 15, "whoosh", "a copy peels off the crate and hops to the treadmill"),
          (c4(2), "pop", "the box unfolds on the belt; lamp green, belt running"),
          (c4(3), "slide", "研發術語 tag slides in"), (w4["rq"], "flap", "sign 容器 flips down"), (w4["cn"] - 12, "write", "Container typed on"),
          (w4["ying"], "flap", "sign 映像檔 / Image flips down"),
          (F4["stop0"], "tick", "the box stops (lamp grey)"), (w4["pao"], "pop", "it runs again (lamp green)"), (w4["ting"], "tick", "it stops again"),
          (F4["take"] - 26, "slide", "a bin rolls in under the shelf"), (F4["take"], "stamp", "the box tips into the bin (thud)"),
          (c4(8) - 15, "whoosh", "a fresh copy hops off the crate"), (c4(8), "pop", "an identical box unfolds"),
          (w4["rq1"], "pop", "a second treadmill drops in"), (w4["rq2"], "pop", "a second box unfolds"), (w4["ge"], "stamp", "the wall drops between them"),
          (F4["spill0"], "slide", "sheets spill out of one box"), (F4["spill1"], "tick", "and stop at the wall"),
          (c4(11), "pop", "speech mark 版本是哪一個？"), (F4["p1b"], "stamp", "label v1.2 slaps on"),
          (c4(12), "pop", "speech mark 現在跑了幾份？"), (F4["p2b"], "pop", "×2 lands"),
          (c4(13), "slide", "row label 最有名的工具"), (w4["dk"], "pop", "chip Docker"),
          (F4["m3in"], "pop", "speech mark, typed: 把它包成 Docker"), (c4(14), "write", "把它包成 Docker typed"),
          (F4["pan0"], "whoosh", "whip-pan along the line to the demo stage"), (F4["pan1"] - 8, "slide", "control desk rises; 示意 flips in")]

# ================================================================== S05 示範：一個映像檔，兩個容器
w5 = W(S5, {"tz": ("通知服務", 2), "yd": ("一點二", 3), "tongzhi": ("通知", 5), "rq": ("容器", 8), "huai": ("壞", 10),
            "ying": ("映像檔", 12), "mei": ("沒事", 12), "ji": "幾秒", "xiu": "不用修", "huan": ("換", 16)})
c5 = S5.cue
SPAWN_A = list(range(c5(5) - 25, c5(10) - 30, 34)) + list(range(c5(14) + 14, S5.dur - 50, 34))
SPAWN_B = list(range(c5(6) + 20, S5.dur - 50, 34))
F5 = {"board": 24, "pressA": c5(4) - 32, "pressB": c5(6) - 32, "hop0": c5(8) - 20, "eraser": c5(8) - 5, "xray": w5["rq"],
      "rub0": w5["rq"] + 12, "notice": c5(5), "noticeOut": c5(5) + 84, "pressDel": c5(13) - 18, "pressC": c5(14) - 31,
      "count1": c5(14) - 24, "count2": w5["ji"] - 40, "fold": 970, "back0": c5(11) - 32, "back1": c5(11) - 8,
      "mid0": c5(11) - 9, "mid1": c5(11) + 2, "x1": c5(10) + 4, "x2b": c5(14) + 6,
      "spawnA": SPAWN_A, "spawnB": SPAWN_B, "travel": 25}
S05 = r"""
const P = @P@, CAM = @CAM@, W = @W@, F = @F@;
S.future(@NET4@); S.future(@NET5@);
const floor = S.line({pts: @FLOOR@, z: 2}); floor.full(0);
@FLOORX@.forEach((pts) => { const l = S.line({pts, z: 2}); l.full(0); S.each((f) => { l.el.style.display = f >= F.mid0 && f < F.mid1 ? "none" : ""; }); });
S.cam.cut(0, CAM.wide);
const ST = GB.stage(S, 0, P), cr = ST.cr, t1 = ST.t1, t2 = ST.t2, bin = ST.bin, ph = ST.ph;
const desk = S.ctlDesk({hud: true, x: P.desk[0], y: P.desk[1], buttons: [{text: "啟動"}, {text: "刪除", kind: "outline"}], z: 32});
const badge = S.demo();                              // already up (S04's pad flipped it in)
const D = S.dan({x: P.dan, y: P.Y - 12, h: 160, pose: "happy", seed: 52});
D.walk(-14, -2, {x: P.dan, y: P.Y - 12});            // the run from S04 ends here: it squashes on the stop
// a press is the button's squash and its tangerine ring (no finger: a fingertip would cover the button's word)
const press = (i, f) => { desk.press(i, f); };
// b01 來試試看: the stage is assembled (desk, 示意); the board hangs in from the top
const bd = S.board({hud: true, x: P.board[0], y: P.board[1], cols: 7, g: 56, idle: ["Vortex 茶鋪"], z: 30}); bd.in(F.board, "top", {dist: 420});
D.look(8, -6, -6).lean(8, -3, 8);
// b02 架上是通知服務的映像檔: 小單 looks up at the crate; its plate lands on 通知服務; b03 its label flaps to v1.2 on 一點二
D.look(CUE.b02, -9, -8).lean(CUE.b02, -6, 8).pose(CUE.b02, "curious");
cr.name(W.tz, "通知服務"); cr.label(W.yd, "v1.2");
// b04 啟動 is pressed; a box unfolds out of the crate onto treadmill 1, its plate 容器 1
press(0, F.pressA);
t1.unfold(CUE.b04, {from: cr}); t1.run(CUE.b04); t1.box.name(CUE.b04 + 7, "容器 1");
D.look(CUE.b04 - 24, 9, -3).lean(CUE.b04 - 24, 4, 8).pose(CUE.b04, "happy");
// b05 通知開始送出去了: the green line runs from box 1 to the phone; bell tokens ride it; 訂單已收到 at the phone
const lnA = S.line({pts: P.lineA, color: "green", z: 3}); lnA.draw(CUE.b04 + 4, CUE.b04 + 20);
const fa = GB.flow(S, lnA, {spawns: F.spawnA, travel: F.travel, z: 4});
const nt = GB.notice(S, {x: P.notice[0], y: P.notice[1], text: "訂單已收到", z: 9}); nt.in(F.notice, "oversize", {from: 1.3}); nt.out(F.noticeOut, "flip");
D.look(CUE.b05 - 6, 9, -7).lean(CUE.b05 - 6, 6, 8);
// b06 啟動第二個: pressed again; box 2 on treadmill 2 (plate 容器 2), its own green line to the phone
press(0, F.pressB);
t2.unfold(CUE.b06, {from: cr}); t2.run(CUE.b06); t2.box.name(CUE.b06 + 7, "容器 2");
const lnB = S.line({pts: P.lineB, color: "green", z: 3}); lnB.draw(CUE.b06 + 4, CUE.b06 + 20);
const fb = GB.flow(S, lnB, {spawns: F.spawnB, travel: F.travel, z: 4});
fa.arrivals.concat(fb.arrivals).forEach((f) => ph.bump(f));
// b07 兩個容器一模一樣: in step (same jog phase); ×2 between their plates
const x2 = S.flapPlate({x: P.x2[0], y: P.x2[1], text: "×2", texts: ["×1"], kind: "ink", size: 56, z: 9}); x2.in(CUE.b07, "oversize");
x2.flap(F.x1, "×1"); x2.flap(F.x2b, "×2");   // one running while box 1 is broken and binned; two again once box 3 runs
t1.lampPulse(CUE.b07); t2.lampPulse(CUE.b07);
D.look(CUE.b07, 4, -4).lean(CUE.b07, 0, 8);
// b08 現在來搞破壞: 小單 hops to box 1 with an eraser held up, mischievous; push to box 1
S.cam.move(F.hop0, CUE.b08, CAM.box1);
D.pose(F.hop0, "curious").hop(F.hop0, F.hop0 + 12, {x: P.dan2, y: P.Y - 12}, {peak: 46}).look(F.hop0 + 12, 9, -6).lean(F.hop0 + 12, 7, 8);
const er = S.eraser({x: P.eraser[0], y: P.eraser[1], size: 120, z: 10}); er.in(F.eraser, "oversize"); er.raise(CUE.b08);
// in the first box (its front opens to show what is inside), the eraser rubs and one sheet is struck out in red (b09)
t1.xray(F.xray);
const ip = t1.box.itemPt(1, F.xray);
er.moveTo(F.rub0 - 8, F.rub0, {x: ip.x + 18, y: ip.y - 26, r: -30}, {ease: "inOut2"}); er.rub(F.rub0, CUE.b09);
t1.box.strikeItem(CUE.b09, 1);
er.moveTo(CUE.b09, CUE.b09 + 7, {x: ip.x + 70, y: ip.y - 96, r: -24}, {ease: "out3"});   // lifts off: the struck file shows
D.look(F.xray, 9, -2).pose(CUE.b09, "alarmed").look(CUE.b09, 9, -4);
// b10 它壞了 (thoughtful): a hard hit, then the picture goes still: red lamp, belt stopped, line greyed, board 容器 1 故障
t1.fail(CUE.b10); lnA.fail(CUE.b10);
bd.flip(CUE.b10, ["容器 1 故障"], {hl: [[0, 5], [0, 6]], stagger: 1});
er.moveTo(CUE.b10, CUE.b10 + 9, {x: P.dan2 + 80, y: P.G - 22, r: 0}, {ease: "in2"}); er.bump(CUE.b10 + 9);
D.lean(CUE.b10, 0, 6).look(CUE.b10, 9, 2);
er.out(CUE.b11 + 20, "flip");
// b11 可是第二個容器沒事 (curious): the camera pulls back on 可是 and box 2 is there, still running, its lamp pulses;
// its tokens never stopped (wide at the group midpoint, so every off-camera piece of line is folded away there)
S.cam.move(F.back0, F.back1, CAM.wide);
t2.lampPulse(CUE.b11);
D.pose(CUE.b11 - 10, "curious").look(CUE.b11 - 8, 9, -4).lean(CUE.b11 - 8, 6, 8);
// b12 架上的映像檔也沒事: to the shelf; the padlock and the label pulse, untouched; 小單 relieved
S.cam.move(CUE.b12 - 22, CUE.b12, CAM.shelf);
S.tween(cr.lockEl, W.ying - 4, W.ying, {scale: 1}, {scale: 1.18}, "power2.out"); S.tween(cr.lockEl, W.ying, W.ying + 10, {scale: 1.18}, {scale: 1}, "power2.inOut");
const lab = cr.cellOf().el; S.tween(lab, W.ying + 2, W.ying + 6, {scale: 1}, {scale: 1.14}, "power2.out"); S.tween(lab, W.ying + 6, W.ying + 16, {scale: 1.14}, {scale: 1}, "power2.inOut");
D.look(CUE.b12 - 10, -9, -9).lean(CUE.b12 - 10, -6, 8).pose(W.mei, "happy").lean(W.mei, 0, 8);
// b13 把壞掉的丟掉: 刪除; box 1 tips back over 小單 into the bin under the shelf (its name hangs on the bin); widen
press(1, F.pressDel);
bin.take(CUE.b13, t1.box, {dur: 18, arc: 230});
S.cam.move(CUE.b13 - 20, CUE.b13, CAM.wide);
D.look(CUE.b13 - 14, 6, -10).look(CUE.b13 - 6, -6, -8).look(CUE.b13 + 4, -8, 2);
// b14 從映像檔再啟動一個: 啟動; a fresh box unfolds onto treadmill 1 (容器 3), its line back to green, tokens again
press(0, F.pressC);
const t3 = S.runbox({x: P.t1, y: P.G, bw: P.bw, empty: true, post: false, plateDy: P.plateDy, z: 4, phase: 0.8});
t3.belt.hide(); t3.unfold(CUE.b14, {from: cr}); t3.run(CUE.b14); t1.belt.run(CUE.b14); t3.box.name(CUE.b14 + 7, "容器 3");
lnA.normal(CUE.b14);
D.look(CUE.b14 - 26, 9, -4).pose(CUE.b14, "curious");
// b15 幾秒鐘: a counter beside it, from the press: 1 秒, 2 秒, stops at 3 秒 on 幾秒
const cnt = S.flapPlate({x: P.counter[0], y: P.counter[1], text: "1 秒", texts: ["2 秒", "3 秒"], kind: "n", size: 72, z: 8});   // board type: a counter
cnt.in(F.count1, "oversize"); cnt.flap(F.count2, "2 秒"); cnt.flap(W.ji, "3 秒");
D.look(W.ji - 4, 7, 6).pose(W.ji + 8, "happy");
// b16 容器壞了不用修，換一個就好 (optimistic): 小單 shakes its head on 不用修; the board flaps 壞了就換; all lamps green; pull back
D.pose(W.xiu - 6, "neutral").lean(W.xiu, -6, 4).lean(W.xiu + 6, 6, 4).lean(W.xiu + 12, 0, 4);
bd.flip(CUE.b16, ["壞了就換"], {hl: [[0, 1], [0, 2], [0, 3], [0, 4]], align: "center"});
t2.lampPulse(CUE.b16); t3.lampPulse(CUE.b16 + 3);
D.pose(CUE.b16, "happy").look(CUE.b16, 0, -4).hop(CUE.b16 + 2, CUE.b16 + 14, {x: P.dan2, y: P.Y - 12}, {peak: 40}).look(CUE.b16 + 20, 0, 0);
S.cam.move(CUE.b16 - 28, CUE.b16, CAM.back);
// pad: the stage folds away (each piece flips back about its top edge, left to right); the floor line and 小單 stay
const fo = F.fold;
[ST.sh, cr].forEach((h) => h.out(fo + 4, "flip")); bin.out(fo + 6, "flip"); t1.box.out(fo + 6, "flip");
t1.belt.out(fo + 8, "flip"); t3.out(fo + 8, "flip"); cnt.out(fo + 9, "flip"); x2.out(fo + 10, "flip"); t2.out(fo + 11, "flip");
[lnA, lnB].forEach((l) => Bobo.leave(S, l.el, fo + 13, "mask"));
ph.out(fo + 14, "flip");
// and the camera moves along the line to where group B's last scene puts its first station (S06 opens there)
S.cam.move(fo + 2, S.dur - 1, CAM.close6, {ease: "inOut2"});
bd.out(fo + 10, "top", {dist: 420}); desk.out(fo + 12, "bottom", {dist: 300}); badge.out(fo + 14, "left", {dist: 300});
"""
S05 = fill(S05, P=P5, CAM=CAM5, W=w5, F=F5, NET4=shift(NET4, -X0), NET5=shift(NET5, -X0), FLOOR=FLOOR5, FLOORX=FLOOR5X)
S5_SFX = [(F5["board"] - 6, "slide", "the board hangs in from the top"),
          (w5["tz"], "flap", "the crate's plate flips: 通知服務"), (w5["yd"], "flap", "its label flaps to v1.2"),
          (F5["pressA"], "tap", "啟動 pressed"), (c5(4) - 15, "whoosh", "a copy hops off the crate"), (c5(4), "pop", "box 1 unfolds, belt starts"),
          (c5(4) + 7, "flap", "plate 容器 1"), (c5(5), "chime", "first notification reaches the phone; 訂單已收到"),
          (F5["pressB"], "tap", "啟動 pressed again"), (c5(6), "pop", "box 2 unfolds"), (c5(6) + 7, "flap", "plate 容器 2"),
          (c5(7), "pop", "×2 lands"), (F5["hop0"] + 12, "step", "小單 hops to box 1"), (F5["eraser"], "pop", "the eraser comes up"),
          (F5["xray"], "slide", "box 1's front opens on its insides"), (F5["rub0"], "write", "the eraser rubs"),
          (c5(9), "strike", "a file struck out in red"), (c5(10), "strike", "box 1 fails: red lamp, belt stops"),
          (c5(10) + 1, "flap", "board: 容器 1 故障"), (c5(10) + 4, "flap", "×2 flaps to ×1"), (c5(14) + 6, "flap", "×1 flaps back to ×2"), (c5(11), "chime", "box 2 lamp pulses: still fine"),
          (w5["ying"], "tick", "padlock and label pulse: the image is untouched"),
          (F5["pressDel"], "tap", "刪除 pressed"), (c5(13), "stamp", "box 1 tips into the bin"),
          (F5["pressC"], "tap", "啟動 pressed"), (F5["count1"], "pop", "counter 1 秒"), (c5(14), "pop", "a fresh box unfolds: 容器 3"),
          (F5["count2"], "flap", "2 秒"), (w5["ji"], "flap", "3 秒"), (c5(16), "confirm", "board flaps 壞了就換; all lamps green"),
          (F5["fold"] + 4, "whoosh", "the demo stage folds away")]
for f in sorted(set(SPAWN_A + SPAWN_B)):
    pass  # the bell tokens are texture (one chime marks the first arrival); no event per token

# ================================================================== S06 跟虛擬機差在哪
w6 = W(S6, {"xu": "虛擬機", "vm": "VM", "dou": "都是", "zuo": ("作業系統", 5), "da": ("大", 6), "jiw": ("機", 7), "cheng": ("程式", 8),
            "hx": "核心", "dj": ("大家", 9), "miao": ("秒", 10), "shui": ("水電", 11), "chu": "廚房", "shui2": ("水電", 12),
            "ge": "各做", "zu": ("租", 14), "aws": "AWS", "ec2": ("EC2", 16)})
c6 = S6.cue
F6 = {"cnode": 9, "cpic": 11, "csign": 16, "walk0": 2, "walk1": 26, "tagout": S6.speech_end + 8, "hold": S6.speech_end, "outL": c6(11) - 4, "outR": c6(12) - 4,
      "anaOut": c6(13) + 30, "walkE0": c6(13) + 4, "walkE1": c6(13) + 44, "rent": w6["zu"] + 8}
S06 = r"""
const P = @P@, Q = @Q@, CAM = @CAM@, W = @W@, F = @F@;
S.future(@NET4@); S.future(@NET5@);
S.line({pts: @FLOOR@, z: 2}).full(0);
S.cam.cut(0, CAM.start); S.cam.move(CUE.b01 - 4, CUE.b01 + 18, CAM.med);   // close on the 容器 station, then out as the second station pops
const D = S.dan({x: P.dan2, y: P.Y - 12, h: 160, pose: "happy", seed: 63});
// frames 0–20, close up: the container station builds (node, a box on a treadmill as its picture, plate 容器); 小單 runs in
const nC = GB.node(S, {x: Q.nodeC, y: P.Y}); nC.pop(F.cnode);
const cpic = S.runbox({x: Q.cpic, y: P.G, bw: 110, running: true, z: 4}); cpic.in(F.cpic, "maskUp");
const cs = S.termSign({zh: "容器", x: Q.nodeC, y: Q.signY, size: 64, state: "one", anchor: "top", z: 7}); cs.in(F.csign, "flip");
D.pose(F.walk0, "neutral").walk(F.walk0, F.walk1 - 2, {x: Q.danIn, y: P.Y - 12}).look(F.walk1, 2, -6).pose(F.walk1, "happy");
D.walk(W.xu + 6, W.xu + 30, {x: Q.dan, y: P.Y - 12}).pose(W.xu + 6, "neutral");   // back to the middle, between the two stations
// b01 另一個詞: the tag slides in; an unnamed station pops on the line to the left (a machine as its picture)
const tag = S.termTag({z: 50}); tag.in(CUE.b01);
const nV = GB.node(S, {x: Q.nodeV, y: P.Y}); nV.pop(CUE.b01);
const vp = GB.box(S, {x: Q.vpic[0], y: Q.vpic[1], w: Q.vpic[2], h: Q.vpic[3] + 16, z: 4});
S.machine({parent: vp.el, x: 0, y: 0, w: Q.vpic[2], h: Q.vpic[3], fill: "white"});
GB.svg(vp.el, [0, 1, 2].map((i) => '<rect x="' + (16 + i * 78) + '" y="46" width="68" height="88" rx="9" fill="#FAFAF7" stroke="#111827" stroke-width="3"/><rect x="' + (22 + i * 78) + '" y="52" width="56" height="11" rx="4" fill="#111827"/>').join(""), "0 0 " + Q.vpic[2] + " " + Q.vpic[3], Q.vpic[2], Q.vpic[3], 0, 0, 2);
vp.in(CUE.b01 + 4, "maskUp");
D.look(CUE.b01 - 2, -9, 2).lean(CUE.b01 - 2, -5, 8);
// its sign lands on 虛擬機 and takes its English line, last letter on VM (b02); the finished face is centred on the node
const vs = S.termSign({zh: "虛擬機", en: "Virtual machine・VM", x: 0, y: Q.signY, size: 56, state: "one", z: 7});
vs.el.style.left = (Q.nodeV - vs.size("two").w / 2).toFixed(1) + "px";
vs.in(W.xu, "flip"); vs.second(W.vm);
D.look(W.xu - 2, -8, 7).look(W.vm + 6, -4, 4).blink(W.vm + 14);
// 都是隔開來跑，差在哪？ (curious): 小單 looks from one station to the other; b03 a ？ between the signs, the frame divides
D.pose(W.dou, "curious").look(W.dou + 8, -9, 2).lean(W.dou + 8, -6, 8).look(W.dou + 32, 9, 2).lean(W.dou + 32, 6, 8).look(CUE.b03, 0, 7).lean(CUE.b03, 0, 8);
const qm = S.text({text: "？", x: Q.q[0], y: Q.q[1], size: 150, weight: 900, anchor: "center", z: 8}); qm.in(CUE.b03, "oversize"); qm.out(CUE.b04 - 16, "flip");
const dv = GB.box(S, {x: Q.div[0], y: Q.div[1], w: 8, h: Q.div[2], z: 3}); dv.el.style.background = "#111827"; dv.el.style.borderRadius = "4px";
dv.in(CUE.b03, "maskDown", {dur: 14});
S.cam.move(CUE.b03 - 20, CUE.b03, CAM.wide);
S.cam.move(CUE.b08 + 12, CUE.b09 - 6, CAM.wideD, {ease: "sine"});   // a slow drift while the boxes show their insides
// b04 the VM column: one machine holding three whole computers slides in from the left (the station picture steps back)
vp.out(CUE.b04 - 6, "flip");
const wl = GB.box(S, {x: Q.colL[0], y: Q.colL[1], w: Q.colL[2], h: Q.colL[3], z: 4});
const VL = S.vmFrame({parent: wl.el, x: Q.frame[0], y: Q.frame[1], w: Q.frame[2], h: Q.frame[3], mode: "computers", n: 3, os: "作業系統", osSize: Q.osL});
wl.in(CUE.b04, "left", {dist: 1150});
D.pose(CUE.b04 - 10, "neutral").look(CUE.b04 - 8, -9, -4).lean(CUE.b04 - 8, -4, 8);
// between the beats 小單 keeps the comparison going: after the ？ it looks from station to station and hops; after the VM
// column lands it walks up to it, peers in and comes back (b05 lands with it in the middle again)
D.look(CUE.b03 + 10, -9, 2).lean(CUE.b03 + 10, -7, 8).look(CUE.b03 + 28, 9, 2).lean(CUE.b03 + 28, 7, 8).lean(CUE.b03 + 44, 0, 6);
D.hop(CUE.b03 + 46, CUE.b03 + 58, {x: Q.dan, y: P.Y - 12}, {peak: 34}).look(CUE.b03 + 62, 0, 8);
D.walk(CUE.b04 + 10, CUE.b04 + 34, {x: Q.dan - 40, y: P.Y - 12}).lean(CUE.b04 + 36, -9, 8).hop(CUE.b04 + 56, CUE.b04 + 68, {x: Q.dan - 40, y: P.Y - 12}, {peak: 56});
D.walk(CUE.b05 - 18, CUE.b05 - 2, {x: Q.dan, y: P.Y - 12}).lean(CUE.b05 - 18, 0, 6);
// b05 each computer gets its own thick 作業系統 plate (they stack in on 作業系統)
VL.layers(W.zuo, {stagger: 6});
// b06 又大又重: the beam bends under them, a plate 大; 小單 winces
VL.sag(W.da);
const big = S.label({text: "大", x: Q.big[0], y: Q.big[1], size: 64, z: 8}); big.in(W.da, "oversize");
D.pose(W.da, "squeezed").pose(W.da + 18, "neutral");
// b07 開機要等: a clock ticks beside 開機中… (it keeps ticking while the containers start, until the shops)
const ck = GB.clock(S, {x: Q.clock[0], y: Q.clock[1], r: 40, z: 8}); ck.in(CUE.b07, "oversize"); ck.tick(CUE.b07, F.outL, 12);
const boot = S.text({text: "開機中…", x: Q.boot[0], y: Q.boot[1], size: 48, weight: 700, z: 8}); boot.in(W.jiw, "mask");
D.pose(CUE.b07 + 6, "waiting");
"""
S06b = r"""
// b08 容器只帶程式: the container column wipes in (the same machine, no plates yet); three small boxes pop in, each showing
// just the program and its three needs
cpic.out(CUE.b08 - 6, "flip");
const wr = GB.box(S, {x: Q.colR[0], y: Q.colR[1], w: Q.colR[2], h: Q.colR[3], z: 4});
const VR = S.vmFrame({parent: wr.el, x: Q.frame[0], y: Q.frame[1], w: Q.frame[2], h: Q.frame[3], mode: "boxes", os: "作業系統核心（共用）", osSize: Q.osR});
const plate = VR.plates[0], plH = Math.round(Q.osR * 1.7);   // vmFrame's plate height for its type size
S.init(plate, {opacity: 0});
wr.in(CUE.b08, "mask", {dur: 12});
const bx = [0, 1, 2].map((i) => { const p = VR.slot(i, 3); const b = S.cbox({parent: wr.el, x: p.x, y: p.y + plH, bw: 120, xray: ["prog", "chip", "blocks", "tools"], phase: i * 1.7, z: 6, hidden: true}); b.in(CUE.b08 + 6 + 4 * i, "oversize"); b.xray(W.cheng + 3 * i); b.p = p; return b; });
D.pose(CUE.b08 - 6, "curious").look(CUE.b08 - 4, 9, -4).lean(CUE.b08 - 4, 5, 8);
// while the boxes show what is inside, 小單 walks over to them, hops and leans in (it stays by the column)
D.walk(CUE.b08 + 44, CUE.b08 + 68, {x: Q.dan + 40, y: P.Y - 12}).hop(CUE.b08 + 84, CUE.b08 + 96, {x: Q.dan + 40, y: P.Y - 12}, {peak: 60}).lean(CUE.b08 + 100, 9, 8).lean(CUE.b09 - 14, 3, 8);
// b09 大家共用的: one shared plate slides in under all three; each box hops up onto it as it passes
Bobo.arrive(S, plate, W.dj, "mask", {dur: 16}); S.tween(plate, W.dj - 16, W.dj, {x: -90}, {x: 0}, "expo.out");
bx.forEach((b, i) => b.hop(W.dj - 13 + 5 * i, W.dj - 3 + 5 * i, {x: b.p.x, y: b.p.y}, {peak: 34}));
// b10 幾秒就能啟動: the boxes light one, two, three; a 3 秒 plate (the clock on the left still ticking)
bx.forEach((b, i) => b.run(CUE.b10 - 10 + 5 * i));
const sec = S.flapPlate({x: Q.sec[0], y: Q.sec[1], text: "3 秒", kind: "n", size: 64, z: 8}); sec.in(W.miao, "oversize");
D.pose(CUE.b10, "happy").look(CUE.b10 + 30, -9, -4).lean(CUE.b10 + 30, -5, 8);
// b11 各自蓋一間店: the VM column turns over into three separate shops, each with its own kitchen, tank and pole; push left
[big, ck, boot].forEach((h) => h.out(CUE.b11 - 26, "flip"));   // the VM notes fold before the push starts (they never pass under the tag)
[wl, wr, sec].forEach((h) => h.out(F.outL, "flip")); bx.forEach((b) => b.out(F.outL, "flip"));   // both columns turn over
dv.out(F.outL, "top", {dist: 700});   // the divider lifts away with them: the two pushes that follow stay clear of the tag
const shops = GB.shops(S, {x: Q.colL[0] + 20, y: P.G, w: 820, z: 5}); shops.in(CUE.b11, "flip");
S.cam.move(CUE.b11 - 24, CUE.b11, CAM.left);
shops.beat(W.shui, "tank", 3).beat(W.shui + 2, "pipe", 3).beat(W.shui + 7, "pole", 3).beat(W.chu, "win", 3);
D.walk(CUE.b11 - 40, CUE.b11 - 26, {x: Q.dan, y: P.Y - 12}).pose(CUE.b11, "curious").look(CUE.b11, -9, -3);
D.hop(W.shui - 10, W.shui + 2, {x: Q.dan, y: P.Y - 12}, {peak: 40});
D.walk(CUE.b12 - 20, CUE.b12 - 4, {x: Q.dan + 40, y: P.Y - 12});
// b12 美食街的攤位: the container column turns over into food-court stalls on one shared tank, pipe and wire; pan right
const court = GB.court(S, {x: Q.colR[0] + 30, y: P.G, w: 800, z: 5}); court.in(CUE.b12, "flip");
S.cam.move(CUE.b12 - 24, CUE.b12, CAM.right, {blur: true});
S.cam.move(CUE.b12 + 2, CUE.b13 - 22, CAM.rightD, {ease: "sine"});   // drifts along the stalls (水電共用，各做各的生意)
D.hop(W.ge - 6, W.ge + 6, {x: Q.dan + 40, y: P.Y - 12}, {peak: 50});
court.beat(W.shui2, "fc-tank").beat(W.shui2 + 5, "fc-pipe").beat(W.shui2 + 10, "fc-power");
D.look(CUE.b12 - 6, 9, -3).lean(CUE.b12 - 6, 6, 8).pose(W.ge, "happy");
// b13 常常一起用: wide; the two pictures wipe off and 小單 steps aside (the divider left at b11)
S.cam.move(CUE.b13 - 20, CUE.b13, CAM.wide);
shops.out(F.anaOut, "mask"); court.out(F.anaOut + 4, "mask");
D.pose(CUE.b13, "neutral").lean(CUE.b13, 0, 8).look(F.walkE0 - 2, -9, 0).walk(F.walkE0, F.walkE1, {x: Q.danEnd, y: P.Y - 12}).look(F.walkE1 + 2, 9, -3);
// b14 租一台虛擬機: one large rented machine comes in from the right edge; the 出租 sign swings on it
const wb = GB.box(S, {x: Q.bigCol[0], y: Q.bigCol[1], w: Q.bigCol[2], h: Q.bigCol[3], z: 4});
const VB = S.vmFrame({parent: wb.el, x: Q.bigFrame[0], y: Q.bigFrame[1], w: Q.bigFrame[2], h: Q.bigFrame[3], mode: "boxes", os: ""});
wb.in(CUE.b14, "right", {dist: 1500});
const rent = S.tag({text: "出租", x: Q.rent[0], y: Q.rent[1], size: 64, z: 9}); rent.in(F.rent);
// b15 跑一群容器: five boxes drop in and start as they land
const five = [0, 1, 2, 3, 4].map((i) => { const p = VB.slot(i, 5); const b = S.cbox({parent: wb.el, x: p.x, y: p.y, bw: 124, phase: i * 1.3, z: 6, hidden: true}); b.in(CUE.b15 + 4 * i, "drop", {dist: 220}); b.run(CUE.b15 + 4 * i); return b; });
D.pose(CUE.b15 + 6, "happy");
// b16 叫 EC2: the official EC2 tile snaps onto the machine on its spoken name (no Vortex mark); the tag leaves; hold
D.pose(W.aws, "curious").look(W.aws, 9, -6).lean(W.aws, 5, 8);
const ec2 = S.awsTile({id: "ec2", x: Q.ec2[0], y: Q.ec2[1], z: 10}); ec2.snap(W.ec2, {from: "right"});
D.pose(W.ec2 + 2, "happy");
tag.out(F.tagout);
// the hold on EC2 (no new read): the tile pulses once, the five lamps pulse left to right, 小單 hops; then it all settles
ec2.pulse(F.hold + 2, {s: 1.06});
five.forEach((b, i) => b.lampPulse(F.hold + 12 + 4 * i));
D.hop(F.hold + 22, F.hold + 32, {x: Q.danEnd, y: P.Y - 12}, {peak: 26});
"""
S06 = fill(S06, P=P5, Q=P6, CAM=CAM6, W=w6, F=F6, NET4=shift(NET4, -X0), NET5=shift(NET5, -X0), FLOOR=[[x - X0, y] for x, y in FLOOR])
S06b = fill(S06b, F=F6)
S6_SFX = [(F6["cnode"], "chime", "the container station pops on the line"), (F6["csign"], "flap", "sign 容器"),
          (c6(1), "slide", "研發術語 tag slides in"), (c6(1), "chime", "a second, unnamed station pops"),
          (w6["xu"], "flap", "sign 虛擬機"), (w6["vm"] - 24, "write", "Virtual machine・VM typed on"),
          (c6(3), "pop", "？ between the signs"), (c6(3) - 10, "slide", "the divider draws down"),
          (c6(4), "whoosh", "the VM column slides in"), (w6["zuo"], "stamp", "three 作業系統 plates drop in"),
          (w6["da"], "stamp", "the beam sags; plate 大 (heavy thud)"), (c6(7), "tick", "the boot clock starts ticking"),
          (c6(8), "slide", "the container column wipes in"), (c6(8) + 6, "pop", "three small boxes pop"),
          (w6["dj"], "slide", "the shared core slides under"), (c6(10) - 10, "pop", "box 1 starts"), (c6(10) - 5, "pop", "box 2 starts"),
          (c6(10), "pop", "box 3 starts"), (w6["miao"], "flap", "3 秒"),
          (c6(11), "flap", "the VM column turns over into three shops"), (c6(12), "flap", "the container column turns into food-court stalls"),
          (F6["outL"] - 4, "whoosh", "the divider lifts away as both columns turn over"), (c6(14), "whoosh", "the rented machine slides in"), (F6["rent"], "tap", "出租 swings on"),
          (c6(15), "pop", "five boxes drop in"), (w6["ec2"], "stamp", "EC2 tile snaps on"), (F6["tagout"], "slide", "tag slides out")]

# ------------------------------------------------------------------ write
terms.use(G, layout="course2")
props.use(G)
(HERE / "assets").mkdir(exist_ok=True)
shutil.copyfile(HERE / "groupb.js", HERE / "assets/groupb.js")
G.add_script("assets/groupb.js")
G.write_scene("s04", "S04", S04)
G.write_scene("s05", "S05", S05)
G.write_scene("s06", "S06", S06 + S06b)
G.write_index("第 3 集 · group B (S04–S06)")
for sid, evs in (("S04", S4_SFX), ("S05", S5_SFX), ("S06", S6_SFX)):
    for f, kind, note in evs:
        G.sfx(sid, f, kind, note)
G.write_sfx()
G.write_handoff({
    "note": "Group B ends (S06's last frame) on the rented VM: the floor line (world y 720), two station nodes on it "
            "(虛擬機 at x 470 with its two-line sign 虛擬機 / Virtual machine・VM below, 容器 at x 1450 with sign 容器), a large VM "
            "frame (x 460–1460, y 234–664, blank milk floor plate) holding five running boxes, the 出租 tag on its top edge, the "
            "official EC2 tile on its top-right corner, 小單 happy at x 300 on the line. Camera centre (960, 540), zoom 1. "
            "The 研發術語 tag has left. Group C opens with a hard cut, so nothing here has to continue.",
    "last_frame": G.scene("S06").dur - 1,
})
print("ch03 B:", {s: G.scene(s).dur for s in ("S04", "S05", "S06")}, "frames")
