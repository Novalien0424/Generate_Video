"""Kit sheet 3: the recurring props of units 3-4 (shared/lib/bobo-props.js), one page per family with every state, and a
16 s demo (a crate is filled, sealed and labelled, unfolds into two boxes, one fails and is binned, a drawer survives
the box swap, the directory board answers a name, the laptop's battery drains and everything on it goes grey).
This is proof of the shared runtime; it is not part of a film. English captions (ink-2, 28 px) are the sheet's own.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/shared/kit3/run.py all     # build + sync + check --strict + review + stills
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "py"))
import hfkit  # noqa: E402
import props  # noqa: E402
import terms  # noqa: E402

PAGE = 60  # frames per still page; every move lands before the review beat 8 frames from the end

HEAD = r"""
const note = (t, x, y) => S.text({text: t, x, y, size: 28, weight: 700, color: "ink2", hud: true});
"""

# ---- 1. crate: every state at rest (w 260 / 300 / 150)
T_CRATE = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 51, n: 6});
S.crate({x: 250, y: 470, w: 260, open: true, filled: true, contents: ["slip", {kind: "chip", text: "Go 1.22"}, "blocks", "toolbox"]});
S.crate({x: 700, y: 470, w: 260});
S.crate({x: 1130, y: 470, w: 260, sealed: true});
S.crate({x: 1560, y: 470, w: 260, sealed: true, lock: true, label: "v1.2"});
note("open, with contents", 100, 500); note("closed", 650, 500); note("sealed (band)", 1050, 500); note("padlock + label", 1460, 500);
S.crate({x: 260, y: 920, w: 300, sealed: true, lock: true, label: "v1.2", name: "通知服務", nameAt: "front", nameSize: 44});
S.crate({x: 720, y: 920, w: 260, sealed: true, label: "v1.2"}).xray(20, "contents");
S.crate({x: 1150, y: 920, w: 260, sealed: true, lock: true}).xray(20, "key");
const sm = S.crate({x: 1520, y: 920, w: 150, sealed: true, lock: true, label: "v1.2", name: "映像檔"});
note("plate on front, w 300", 120, 950); note("x-ray: contents", 640, 950); note("x-ray: a key", 1080, 950); note("w 150, plate above", 1400, 950);
"""

# ---- 2. crate in motion: fill, close, seal, lock, label; copies; a locked crate's tug; folding out of a picture
T_CRATE2 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 52, n: 6});
S.shelf({x: 60, y: 300, w: 520});
const it = [S.progSlip({x: 130, y: 300, h: 110}), S.flapPlate({x: 260, y: 270, text: "Go 1.22", size: 40}), S.blocks({x: 390, y: 300, b: 34}), S.toolbox({x: 500, y: 300, w: 110})];
const c = S.crate({x: 320, y: 760, w: 300, open: true, contents: ["slip", {kind: "chip", text: "Go 1.22"}, "blocks", "toolbox"]});
it.forEach((h, i) => c.take(10 + 8 * i, h, i));
c.close(48); c.seal(56); c.lock(62); c.label(68, "v1.2");
note("take, close, seal, lock, label", 130, 800);
const src = S.crate({x: 1000, y: 560, w: 200, sealed: true, lock: true, label: "v1.2"}); src.xray(8, "key");
src.copies(20, [{x: 760, y: 900}, {x: 1000, y: 900}, {x: 1240, y: 900}, {x: 820, y: 330}, {x: 1180, y: 330}], {stagger: 4, dur: 16}).forEach((q) => q.xray(1, "key"));
note("copies: one becomes six", 850, 960);
const L = S.crate({x: 1600, y: 420, w: 220, locked: true, label: "v1.2"}); L.open(70);
note("locked: a tug fails", 1500, 450);
const st = S.station({kind: "menu", name: "菜單", x: 1640, y: 760, pic: {w: 240}}); st.show(); S.set(st.pic, 36, {opacity: 0});
const fc = S.crate({x: 1640, y: 640, w: 170, hidden: true, sealed: true}); fc.fold(52, {from: st.pr});
note("folds out of a picture", 1470, 930);
"""
CRATE2_MARKS = [("k3-crate2-mid", 34), ("k3-crate2", 72)]

# ---- 3. boxes 1: status on the treadmill, plates, fronts, inside, slot, socket
T_BOX1 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 53, n: 6});
const a = S.runbox({x: 300, y: 440, bw: 120, running: true, name: "容器 1", addr: "10.0.0.12"});
const b = S.runbox({x: 820, y: 440, bw: 120, running: true, name: "容器 2", addr: "10.0.0.27"}); b.stop(16);
const c = S.runbox({x: 1340, y: 440, bw: 120, running: true, name: "容器 3"}); c.fail(24);
note("running: lamp green", 180, 590); note("stopped: lamp grey", 730, 590); note("failed: red, slumps", 1210, 590);
S.cbox({x: 180, y: 900, bw: 120, name: "菜單"});
S.cbox({x: 480, y: 900, bw: 120, pic: "ledger", running: true, name: "資料庫"});
const x = S.cbox({x: 780, y: 900, bw: 120, running: true, xray: ["prog", "sheet", "sheet"]}); x.xray(14); x.strikeItem(30, 1);
const s = S.cbox({x: 1080, y: 900, bw: 120, running: true, slot: true});
const card = S.setCard({x: 1420, y: 740, lines: ["DB＝測試資料庫"], size: 40}); s.insert(34, card);
const k = S.cbox({x: 1580, y: 900, bw: 120, running: true, socket: true});
note("off, name plate", 100, 1000); note("picture front", 420, 1000); note("x-ray, file struck", 690, 1000); note("slot + card", 1000, 1000); note("socket", 1540, 960);
"""

# ---- 4. boxes 2: facings, unfold from a crate, the partition wall and a spill, a row with xN
T_BOX2 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 54, n: 6});
["front", "left", "right", "away"].forEach((d, i) => { const b = S.cbox({x: 160 + i * 190, y: 400, bw: 120, running: true, phase: i}); if (d !== "front") b.turn(20 + i * 6, d); note(d, 130 + i * 190, 420); });
S.shelf({x: 1000, y: 330, w: 280});
const cr = S.crate({x: 1140, y: 330, w: 170, sealed: true, lock: true, label: "v1.2"});
const rb = S.runbox({x: 1560, y: 430, bw: 120, empty: true}); rb.unfold(46, {from: cr}); rb.run(46);
note("unfolds out of the crate", 1100, 470);
const L = S.runbox({x: 330, y: 880, bw: 110, running: true}), R = S.runbox({x: 820, y: 880, bw: 110, running: true, phase: 2});
S.wall({x: 604, y: 880, h: 250}).drop(14);
L.box.spill(22, 40, {to: 590, n: 3, dir: 1});
note("wall: the spill stops", 380, 960);
const row = S.boxRow({x: 1340, y: 840, n: 3, bw: 100, running: true}); row.xn(30, 3);
note("row of three, xN plate", 1180, 900);
"""
BOX2_MARKS = [("k3-box2-mid", 30), ("k3-box2", 52)]

# ---- 5. the bin
T_BIN = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 55, n: 6});
S.bin({x: 250, y: 700, w: 300});
const b2 = S.bin({x: 740, y: 700, w: 300}); const x2 = S.cbox({x: 560, y: 520, bw: 110, running: true}); b2.take(40, x2);
const b3 = S.bin({x: 1230, y: 700, w: 300}); const x3 = S.cbox({x: 1230, y: 500, bw: 110, name: "訂單"}); b3.hold(x3); b3.slip(36, {text: "A-13", size: 44});
const b4 = S.bin({x: 1660, y: 700, w: 300}); const x4 = S.cbox({x: 1660, y: 500, bw: 110}); b4.hold(x4); b4.sink(30);
note("empty", 200, 730); note("a box tips in", 640, 730); note("plate on the bin, slip out", 1080, 730); note("sunk: gone", 1600, 730);
"""

# ---- 6. the drawer (a volume)
T_DRAWER = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 56, n: 6});
S.drawer({x: 200, y: 760, w: 160}).drop(40);
const bx = S.cbox({x: 520, y: 760, bw: 120, running: true, socket: true, xray: ["order", "order", "order"]}); bx.xray(8); const d2 = S.drawer({x: 790, y: 760, w: 160}); d2.plug(22, bx);
d2.takeSlips(26, 46, bx, {n: 3}); bx.itemsOut(26);
const d3 = S.drawer({x: 1130, y: 760, w: 160, slips: ["A-13", "", ""]}); d3.open(40);
const m = S.machine({x: 1360, y: 330, w: 500, h: 470});
const b4 = S.cbox({x: 1480, y: 760, bw: 110, running: true, socket: true}); const d4 = S.drawer({x: 1730, y: 760, w: 150}); d4.plug(10, b4);
m.draw(18); m.fail(40, [b4, d4]);
note("closed", 160, 790); note("plugged into a box", 520, 790); note("open: A-13 rises", 1020, 790); note("machine fails: all grey", 1480, 830);
"""

# ---- 7. the safe (secrets)
T_SAFE = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 57, n: 6});
S.line({pts: [[-40, 470], [1960, 470]]}).full(1);
S.safe({x: 240, y: 446, w: 200, node: {line: "order"}, name: "保險箱"});
const s2 = S.safe({x: 680, y: 446, w: 200}); s2.open(30);
const s3 = S.safe({x: 1260, y: 446, w: 200}); const pay = S.cbox({x: 1020, y: 446, bw: 100, running: true, name: "付款"}); s3.check(30, pay, true);
note("safe station", 170, 640); note("door open, key inside", 590, 520); note("pass accepted: opens", 1150, 640);
const s4 = S.safe({x: 520, y: 930, w: 200}); const menu = S.cbox({x: 270, y: 930, bw: 100, running: true, name: "菜單"}); s4.check(34, menu, false);
const s5 = S.safe({x: 1120, y: 930, w: 200}); s5.open(12); s5.swap(32); s5.strikeOld(40);
note("refused: pass struck", 420, 960); note("key swapped, old struck", 1040, 960);
"""

# ---- 8. the directory board (DNS)
T_DNS = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 58, n: 6});
const D = S.dirBoard({x: 160, y: 300, rows: [["付款", "10.0.0.27"], ["菜單", "10.0.0.15"], ["通知", "10.0.0.33"]], addrs: ["10.0.0.41"], g: 52, title: ["DNS", "網域名稱系統"]});
D.title(10);
const ask = S.cbox({x: 1260, y: 860, bw: 120, running: true, name: "訂單"}), tgt = S.cbox({x: 1640, y: 860, bw: 120, running: true, name: "付款", addr: "10.0.0.41"});
D.ask(24, ask.top(24), 0); D.answer(34, 0, "10.0.0.41"); D.reply(46, 0, tgt.top(46));
const bar = S.addrBar({x: 160, y: 860, text: "www.vortexcloud.com", size: 40}); bar.type(4, 22);
S.dirBoard({x: 1080, y: 200, rows: [["菜單", "10.0.0.15"], ["通知", "10.0.0.33"]], g: 44, filled: false}).fill(14, {stagger: 3});
note("fill: cells flip from blank", 1080, 450);
note("the asked row lights and flaps", 160, 750); note("request in, reply out", 1300, 1000);
"""

# ---- 9. laptop, battery, rack
T_LAPTOP = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 59, n: 6});
const a = S.laptop({x: 230, y: 430, w: 340}); a.mark(14, "tick"); a.text(20, "可以跑");
const b = S.laptop({x: 680, y: 430, w: 340}); b.open(12); b.mark(22, "cross");
[[1130, 0.9], [1580, 0.42], [1580, 0.12]].slice(0, 2).forEach(([x, v]) => S.laptop({x, y: 430, w: 340}).battery(0, 1, {from: v, to: v}));
const c = S.laptop({x: 1580, y: 430, w: 340}); c.battery(4, 40, {from: 0.6, to: 0.1});
note("tick + text", 160, 460); note("cross", 640, 460); note("battery full", 1060, 460); note("drains: yellow, red", 1460, 460);
const r1 = S.rack({x: 200, y: 950, w: 150, h: 300, name: "正式環境"}); r1.fail(30);
const r2 = S.rack({x: 470, y: 950, w: 150, h: 300}); r2.mark(28, "tick");
const r3 = S.rack({x: 740, y: 950, w: 150, h: 300, shelf: true}); const sl = S.progSlip({x: 0, y: 0, h: 70}); const sp = r3.shelfPt(0); sl.place(0, {x: sp.x - 36, y: sp.y}); sl.fall(26);
const lp = S.laptop({x: 1260, y: 950, w: 560, stage: true}); const sr = lp.screenRect(0);
const bs = [0, 1, 2].map((i) => S.cbox({x: sr.x + 110 + i * 150, y: sr.y + sr.h - 14, bw: 80, running: true, phase: i})); lp.battery(4, 30, {from: 0.5, to: 0}); lp.grey(34, bs);
note("rack fails", 140, 975); note("rack + tick", 410, 975); note("shelf: slip falls", 660, 975); note("stage: battery out, grey", 1120, 975);
"""

# ---- 10. machine outlines and the grid of twenty
T_MACH = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 60, n: 6});
const m1 = S.machine({x: 70, y: 380, w: 520, h: 420}); m1.draw(18);
const a1 = S.cbox({x: 200, y: 760, bw: 110, running: true, socket: true}), d1 = S.drawer({x: 440, y: 760, w: 140}); d1.plug(8, a1);
const m2 = S.machine({x: 660, y: 380, w: 520, h: 420});
const a2 = S.cbox({x: 790, y: 760, bw: 110, running: true, socket: true}), d2 = S.drawer({x: 1030, y: 760, w: 140}); d2.plug(8, a2); m2.fail(36, [a2, d2]);
note("machine with box + drawer", 130, 850); note("it fails: all greys", 760, 890);
const G = S.machineGrid({x: 1250, y: 260, cols: 5, rows: 4, cw: 110, ch: 76, gap: 22}); G.pop(4, {stagger: 5}); G.fail(7, 40);
note("grid of twenty, one fails", 1250, 760);
"""

# ---- 11. VM frames: whole computers vs a shared core
T_VM = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 61, n: 6});
const L = S.vmFrame({x: 80, y: 300, w: 820, h: 440, mode: "computers", n: 3, os: "作業系統"}); L.layers(8, {stagger: 6}); L.sag(42);
const R = S.vmFrame({x: 1000, y: 300, w: 820, h: 440, mode: "boxes", os: "作業系統核心（共用）"});
const bs = [0, 1, 2].map((i) => { const p = R.slot(i, 3); return S.cbox({x: p.x, y: p.y, bw: 130, xray: ["prog", "chip", "blocks", "tools"], phase: i}); });
bs.forEach((b, i) => { b.xray(1); b.run(20 + 6 * i); });
note("whole computers, own OS each", 140, 840); note("boxes on one shared core", 1100, 840);
"""

# ---- 12. small parts 1: slip, cards, flap plate, recipe, press
T_PARTS1 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 62, n: 6});
S.progSlip({x: 130, y: 330, h: 130});
const tm = S.treadmill({x: 360, y: 340, w: 150, post: false, running: true}); S.progSlip({x: 360, y: 340 - 78 * tm.k + 2, h: 110}).run(0);
S.progSlip({x: 600, y: 330, h: 130}).fall(22);
note("slip", 100, 360); note("slip runs", 300, 360); note("falls flat", 560, 360);
S.setCard({x: 990, y: 200, lines: ["DB＝測試資料庫"], size: 40});
S.setCard({x: 1380, y: 200, lines: ["密碼"], size: 44, kind: "key"});
const n = S.setCard({x: 1710, y: 200, lines: ["付款＝10.0.0.27"], size: 40, kind: "note"}); n.type(0, 6, 30);
const yc = S.setCard({x: 990, y: 380, lines: ["金鑰"], size: 44, kind: "key"}); yc.flipTo(30, "hl");
const fp = S.flapPlate({x: 1380, y: 380, text: "Go 1.22", texts: ["Go 1.19"], size: 44}); fp.flap(34, "Go 1.19", {kind: "hl"});
const cnt = S.flapPlate({x: 1710, y: 380, text: "1 秒", texts: ["3 秒"], size: 44, kind: "n"}); cnt.flap(20, "2 秒"); cnt.flap(32, "3 秒");
note("cards, flipped card, flap plates", 1000, 460);
const rc = S.recipe({x: 80, y: 600, w: 620, lines: ["1 基底：Go 1.22", "2 加入：套件", "3 加入：程式", "4 啟動指令"], title: "Dockerfile"});
rc.unroll(12); [0, 1, 2, 3].forEach((i) => rc.type(i, 14 + i * 6, 19 + i * 6)); rc.title(44);
const bc = S.crate({x: 1760, y: 860, w: 150, sealed: true, lock: true}); const bcard = S.setCard({x: 1560, y: 600, lines: ["設定"], size: 40}); bcard.bounce(30, bc.top(30));
const pr = S.press({x: 1180, y: 1000, w: 300, name: "Build"});
const sh = S.progSlip({x: 0, y: 0, h: 60}); const bp = pr.bedPt(0); sh.place(0, {x: bp.x, y: bp.y});
const out = S.crate({x: 0, y: 0, w: 150, sealed: true, hidden: true}); pr.stamp(30, {sheet: sh, out, outTo: {x: 1520, y: 1000}});
note("recipe sheet (Dockerfile)", 160, 1030); note("press stamps a crate out", 1370, 1030);
"""

# ---- 13. small parts 2: registry, desk, lever, arrows, equals, chair, tools, toolbox, blocks
T_PARTS2 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 63, n: 6});
S.line({pts: [[-40, 500], [960, 500]]}).full(1);
const g1 = S.registry({x: 250, y: 488, w: 360}); const cr = S.crate({x: -100, y: 488, w: 160, sealed: true}); g1.store(26, cr); cr.label(40, "v1.2");
S.registry({x: 700, y: 488, w: 360, locked: true});
note("registry, crate stored", 140, 540); note("locked (private)", 610, 540);
const dk = S.ctlDesk({x: 1060, y: 120, buttons: [{text: "啟動"}, {text: "刪除", kind: "outline"}]}); dk.press(0, 30);
const lv = S.lever({x: 1700, y: 400, w: 160, name: "一個指令"}); lv.pull(40);
note("control desk", 1060, 300); note("lever (pulled)", 1620, 520);
S.line({pts: [[1040, 520], [1240, 520], [1420, 340]], color: "ink2"}).full(1);
S.arrowPlate({x: 1140, y: 590, text: "push", dir: 0}).in(20, "flip"); S.arrowPlate({x: 1440, y: 460, text: "pull", dir: 135}).in(26, "flip");
const ca = S.crate({x: 180, y: 900, w: 150, sealed: true, label: "v1.2"}), cb = S.crate({x: 560, y: 900, w: 150, sealed: true, label: "v1.2"});
S.equals({x: 370, y: 820}).link(32, ca.top(0), cb.top(0));
S.chair({x: 800, y: 900, h: 180});
const wr = S.wrench({x: 1000, y: 800, size: 150, r: -30}); wr.pry(10, 50);
const er = S.eraser({x: 1200, y: 830, size: 110}); er.raise(30);
S.toolbox({x: 1390, y: 900, w: 120});
S.blocks({x: 1560, y: 900, b: 36}).stack(10, 30);
note("equals links two crates", 200, 930); note("chair", 760, 930); note("wrench / eraser", 950, 930); note("toolbox / blocks", 1330, 930);
"""

# ---- 14. small parts 3: padlock, keys, lot, bracket, pointer, card rack, file, address bar, hand, order slip
T_PARTS3 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 64, n: 6});
S.padlock({x: 160, y: 220, size: 90}).snap(20);
S.key({x: 330, y: 220, size: 120}); S.key({x: 500, y: 220, size: 120, fill: "matcha"});
const lt = S.lot({x: 640, y: 300, w: 110, h: 150}); lt.draw(20);
S.bracket({x0: 760, x1: 1020, y: 290}).draw(24);
S.orderSlip({x: 1130, y: 330, text: "A-13", size: 44});
S.pointer({pts: [[1230, 150], [1330, 150], [1430, 250]]}).draw(10, 30);
note("padlock / old key / new key", 100, 330); note("lot", 620, 330); note("bracket", 840, 400); note("order slip", 1060, 360); note("pointer", 1250, 330);
const rk = S.cardRack({x: 100, y: 480, cols: 4, rows: 3}); rk.hl(26, [1, 6, 7]);
const fl = S.fileSheet({x: 700, y: 480, name: "secret.txt", lines: ["password=1234"], size: 40});
const pl = S.padlock({x: 1150, y: 560, size: 80}); S.strike({x0: 1110, y0: 610, x1: 1190, y1: 510}).hit(34);
S.addrBar({x: 700, y: 760, text: "www.vortexcloud.com", size: 40}).type(6, 26);
const cr = S.crate({x: 1550, y: 900, w: 200, sealed: true, open: false}); cr.xray(4, "key");
const hd = S.hand({x: 1500, y: 640, size: 150}); hd.reach(10, 30, {x: 1510, y: 740});
const ky = S.key({x: 1510, y: 760, size: 90, hidden: true}); ky.show(30); ky.follow(30, 52, hd, {dx: 6, dy: 20}); hd.lift(34, 52, {x: 1640, y: 600});
note("card rack, three lit", 100, 830); note("file open, padlock struck", 700, 680); note("address bar", 700, 870); note("hand lifts a key", 1520, 960);
"""

# ---- 16-17. subject size (400-600 px): the line stays 3 px, labels and plates stay at their own type sizes
T_BIG1 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 65, n: 6});
S.crate({x: 480, y: 900, w: 520, open: true, filled: true, contents: ["slip", {kind: "chip", text: "Go 1.22"}, "blocks", "toolbox"]});
S.crate({x: 1350, y: 900, w: 460, sealed: true, lock: true, label: "v1.2", name: "通知服務", nameAt: "front", nameSize: 56}).xray(10, "contents");
note("crate w 520, open", 360, 940); note("crate w 460: plate, label, x-ray", 1180, 940);
"""
T_BIG2 = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 66, n: 6});
S.runbox({x: 470, y: 820, bw: 230, running: true, name: "容器 1", addr: "10.0.0.12", socket: true, slot: true});
const sf = S.safe({x: 1400, y: 820, w: 420}); sf.open(20);
note("box bw 230 on its treadmill", 330, 1000); note("safe w 420, open", 1300, 860);
"""

# ---- 18. the list sheet (one file for the whole group): unrolls, then each column types on; a lever under it
T_SHEET = HEAD + r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 67, n: 6});
const ts = S.tableSheet({x: 140, y: 150, heads: ["容器", "映像檔", "儲存卷", "依賴"], rows: [["菜單", "v1.2", "", ""], ["訂單", "v2.0", "訂單卷", "資料庫"], ["付款", "v1.4", "", "訂單"], ["通知", "v1.2", "", "訂單"], ["資料庫", "v3.1", "資料卷", ""]], size: 40});
ts.unroll(10); ts.col(0, 12, 20); ts.col(1, 21, 29); ts.col(2, 30, 38); ts.col(3, 39, 47);
const lv = S.lever({x: 1500, y: 640, w: 160, name: "一個指令"}); lv.pull(48);
note("list sheet: columns type on", 160, 680); note("lever", 1460, 760);
"""

# ---- 15. the demo (16 s)
T_DEMO = r"""
S.future({x0: -100, y0: -60, x1: 2020, y1: 1140, seed: 70, n: 7});
S.line({pts: [[-40, 900], [1960, 900]]}).full(1);
// the four things a program needs, on a shelf; the open crate on the line
S.shelf({x: 60, y: 420, w: 520});
const it = [S.progSlip({x: 130, y: 420, h: 110}), S.flapPlate({x: 262, y: 386, text: "Go 1.22", size: 40}), S.blocks({x: 392, y: 420, b: 34}), S.toolbox({x: 505, y: 420, w: 110})];
const cr = S.crate({x: 320, y: 888, w: 260, open: true, contents: ["slip", {kind: "chip", text: "Go 1.22"}, "blocks", "toolbox"]});
it.forEach((h, i) => cr.take(24 + 12 * i, h, i));
cr.close(80); cr.seal(90); cr.lock(100); cr.label(110, "v1.2"); cr.name(120, "通知服務");
// two treadmills; boxes unfold out of the crate
const t1 = S.runbox({x: 780, y: 888, bw: 104, empty: true, socket: true, addr: "10.0.0.12", addrs: ["10.0.0.58"]});
const t2 = S.runbox({x: 1300, y: 888, bw: 104, empty: true, phase: 1.5});
t1.unfold(160, {from: cr}); t1.run(160); t2.unfold(186, {from: cr}); t2.run(186);
// a drawer stands beside box 1 and plugs in
const dr = S.drawer({x: 1030, y: 888, w: 130, slips: ["A-13", "", ""]}); dr.in(204, "right"); dr.plug(220, t1.box);
// box 1 fails and is binned; the drawer unplugs and stays
const bin = S.bin({x: 1700, y: 888, w: 250}); bin.in(232, "right");
t1.fail(248); dr.unplug(262); bin.take(282, t1.box);
// a fresh box on treadmill 1 (new address), the drawer plugs into it
const t3 = S.runbox({x: 780, y: 888, bw: 104, empty: true, post: false, socket: true, addr: "10.0.0.58"}); t3.belt.hide();
t3.unfold(306, {from: cr}); t3.run(306); t1.belt.run(306); dr.plug(322, t3.box);
// the directory board answers a name
const D = S.dirBoard({x: 1080, y: 210, rows: [["付款", "10.0.0.41"], ["菜單", "10.0.0.15"], ["通知", "10.0.0.12"]], addrs: ["10.0.0.58"], g: 40, title: ["DNS", "網域名稱系統"]});
D.in(140, "top"); D.title(152);
D.ask(346, t2.box.top(346), 2); D.answer(356, 2, "10.0.0.58"); D.reply(370, 2, t3.box.top(370));
// a laptop with two boxes on it: its battery drains and everything on it goes grey
const lp = S.laptop({x: 820, y: 560, w: 330, stage: true}); lp.in(130, "top");
const sr = lp.screenRect(0), lb = [0, 1].map((i) => S.cbox({x: sr.x + 82 + i * 110, y: sr.y + sr.h - 10, bw: 62, running: true, phase: i}));
lb.forEach((b) => b.in(130, "top"));
lp.battery(390, 440, {from: 1, to: 0}); lp.grey(446, lb);
"""
DEMO_MARKS = [("demo-fill", 60), ("demo-sealed", 127), ("demo-boxes", 200), ("demo-plugged", 236), ("demo-fail", 252),
              ("demo-binned", 290), ("demo-swap", 330), ("demo-dns", 374), ("demo-battery", 420), ("demo-grey", 472)]

PAGES = [("k3-crate", T_CRATE, PAGE), ("k3-crate2", T_CRATE2, 80, CRATE2_MARKS), ("k3-box1", T_BOX1, PAGE), ("k3-box2", T_BOX2, PAGE, BOX2_MARKS),
         ("k3-bin", T_BIN, PAGE), ("k3-drawer", T_DRAWER, PAGE, [("k3-drawer-mid", 36), ("k3-drawer", 52)]), ("k3-safe", T_SAFE, PAGE), ("k3-dns", T_DNS, PAGE, [("k3-dns-mid", 18), ("k3-dns", 52)]),
         ("k3-laptop", T_LAPTOP, PAGE, [("k3-laptop-mid", 8), ("k3-laptop", 52)]), ("k3-mach", T_MACH, PAGE), ("k3-vm", T_VM, PAGE), ("k3-parts1", T_PARTS1, PAGE, [("k3-parts1-mid", 31), ("k3-parts1", 52)]),
         ("k3-parts2", T_PARTS2, PAGE), ("k3-parts3", T_PARTS3, PAGE), ("k3-big1", T_BIG1, PAGE), ("k3-big2", T_BIG2, PAGE), ("k3-sheet", T_SHEET, PAGE, [("k3-sheet-mid", 30), ("k3-sheet", 52)]), ("k3-demo", T_DEMO, 480, DEMO_MARKS)]

P = hfkit.Project(HERE, dur_f=sum(p[2] for p in PAGES))
terms.use(P, layout="course2")  # bobo-terms.js (Bobo.textW, signs) and the course-2 glyphs
props.use(P)                    # bobo-props.js after it
t0, starts = 0, {}
for page in PAGES:
    cid, js, n = page[:3]
    marks = page[3] if len(page) > 3 else [(cid, n - 8)]
    P.write_comp(cid, t0, n, js, marks=marks)
    starts[cid] = t0
    t0 += n
P.write_index("波波線 kit sheet 3 (props, units 3-4)", audio=None)
# the stills the report names (film frame = page start + local frame)
STILLS = {"crate-states": ("k3-crate", 52), "crate-motion": ("k3-crate2", 72), "box-states": ("k3-box1", 52), "box-facings-wall-unfold": ("k3-box2", 52),
          "bin": ("k3-bin", 52), "drawer-plugged-open": ("k3-drawer", 52), "safe": ("k3-safe", 52), "directory-board": ("k3-dns", 52),
          "laptop-battery-rack": ("k3-laptop", 52), "machines-grid": ("k3-mach", 52), "vm-vs-shared-core": ("k3-vm", 52),
          "parts1": ("k3-parts1", 52), "parts2": ("k3-parts2", 52), "parts3": ("k3-parts3", 52),
          "big-crates": ("k3-big1", 52), "big-box-safe": ("k3-big2", 52), "list-sheet": ("k3-sheet", 52)}
STILLS.update({m[0]: ("k3-demo", m[1]) for m in DEMO_MARKS})
(HERE / "stills.json").write_text(json.dumps({k: starts[c] + f for k, (c, f) in STILLS.items()}, indent=1), encoding="utf-8")
print("kit3:", len(PAGES), "pages,", P.dur_f, "frames")
