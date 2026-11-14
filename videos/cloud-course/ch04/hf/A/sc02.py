"""S02 用名字找，不記位址 (1320 f).

訂單 and 付款 on one line that does not link them yet (the title card's line retracts into 訂單 and leaves the faint
future line between). Addresses (位址 / IP); 付款 is binned and remade at a new place, its plate flaps .27 → .41; the
hard-coded note leads 小單 to the empty lot (the joke); the note learns the name; the directory answers and 小單
lays the line to 付款; 服務探索 / Service discovery; DNS; a browser asks the same board; Route 53 + Vortex 參考.
The last frame is rebuilt by S03 (GA4.final02), so every object here is made by the GA4 constructors.
"""
import json


def timing(sc):
    w = sc.word
    T = {"ord": w("訂單服務要"), "hu": w("呼叫"), "fu": w("付款服務，"), "yi": w("一串"),
         "P": w("P。"), "hao": w("位址就換") - 2, "rename": w("改記"), "gao": w("告訴"), "xian": w("現在的"),
         "fwts": w("服務探索"), "s": w("service"), "D": w("DNS"), "lian": w("連到"), "bei": w("背後"), "cha": w("查的"),
         "V": w("Vortex"), "R": w("Route")}
    T["ipEnd"] = T["P"]
    T["sdEnd"] = T["s"] + 24                     # Service discovery typed on across its spoken word (17 letters, 1.5 f)
    T["take"] = sc.cue(4)                        # the old 付款 lands in the bin
    T["unfold"] = 360                            # the new 付款 stands (geo4.P2RUN)
    T["hop"] = [sc.cue(6) + 4, sc.cue(6) + 18]   # 小單 hops over 訂單 to the note
    T["dash"] = [sc.cue(6) + 24, sc.cue(6) + 40]  # … and dashes to the old address with it
    T["back"] = [sc.cue(8) - 43, sc.cue(8) - 5]  # walks back to 訂單
    T["pan10"] = [sc.cue(10) + 3, sc.cue(10) + 31]  # up to the directory, once 我要找付款 has been read for 1.5 s
    T["ride"] = [sc.cue(10) + 79, sc.cue(10) + 107]  # lays the line from 訂單 to 付款, after the answer has gone on
    T["up"] = [sc.cue(13) - 32, sc.cue(13) - 5]     # 小單 rides a branch up to the platform between the two lookups
    T["walk"] = [T["cha"] + 13, T["cha"] + 33]        # … walks along it to under the tea shop's board
    T["back2"] = [T["V"] + 7, T["V"] + 31]            # … and back under the internet's lookup
    T["unlink"] = [T["V"] + 33, T["V"] + 43]          # the link between the lookups retracts before the Route 53 lead-in
    return T


JS = r"""
const G = GEO, CM = G.CAM2;
S.cam.cut(0, CM.C0);
S.future(G.NET);
// the line-and-boxes world sits in one plain wrapper (no stacking context), hidden only while the camera is on the
// directory alone and it is wholly off camera (that is the group's midpoint, sampled by --frame-check)
const W2s = Bobo.mk("div", "bb-abs", S.world, {left: "0px", top: "0px"});
const O = GA4.open02(S, G, W2s, 0), L = O.L, ord = O.ord, p1 = O.p1, dan = O.dan;
// frame 0–28: the title card's line beyond 訂單 retracts into the box; under it the faint future line: not linked yet
S.tween(L.LB.el, 4, 28, {clipPath: "inset(-60px 0px -60px 0px)"}, {clipPath: "inset(-60px " + (G.LX1 - G.ORD + 60) + "px -60px 0px)"}, "power2.inOut");
S.cam.move(12, CUE.b01, CM.C1);
ord.lampPulse(T.ord + 2); dan.look(T.hu, 8, -3, 6); p1.lampPulse(T.fu);

// b01 在哪裡？ lands in the gap from oversize
const wq = S.label({text: "在哪裡？", size: 64, x: G.GAP.x, y: G.GAP.y, anchor: "center", z: 9}).in(CUE.b01, "oversize");
GA4.wobble(S, wq.el, CUE.b01, 4);
wq.out(CUE.b02 - 6, "top", {dist: 900});
// b02 an address plate flips down onto each box; 小單 looks up at them and gives a little hop on 一串數字
ord.addr(CUE.b02, "10.0.0.12");
p1.addr(CUE.b02 + 9, "10.0.0.27");
dan.look(CUE.b02 - 4, 4, -9, 6).hop(T.yi, T.yi + 12, {x: G.DAN2X, y: G.FOOT}, {peak: 36});
// b03 研發術語 slides in; push to 訂單's plate; the small sign 位址 lands over it and takes its second line IP on the word
const tag = S.termTag({z: 50});
tag.in(CUE.b03);
S.cam.move(CUE.b03 - 28, CUE.b03, CM.C3);
const sg = S.termSign({zh: "位址", en: "IP", size: 64, state: "one", x: G.SIGNIP.x, y: G.SIGNIP.y, z: 9}).in(CUE.b03, "flip").second(T.ipEnd);
dan.look(CUE.b03, 3, -10, 6).pose(T.ipEnd + 2, "happy");
sg.out(T.ipEnd + 50, "flip");

// b04 to 付款: a bin rolls in, the box tips into it (its name re-hung on the bin), a dotted lot is left where it stood,
// and a new 付款 unfolds at another place, still wearing the old number
S.cam.move(T.ipEnd + 50, CUE.b04 - 8, CM.C4);
const bin = GA4.bin(S, G); bin.in(CUE.b04 - 26, "right");
bin.take(CUE.b04, p1, {plateSize: 52});
bin.hide(CUE.b10 + 1); p1.hide(CUE.b10 + 1);   // off camera from the widen on: out of S02's world (S03 rebuilds it without them)
const lot = GA4.lot(S, G, W2s); lot.hide(); lot.show(CUE.b04 + 2); lot.draw(CUE.b04 + 14);
const p2 = GA4.pay(S, G, G.P2, {hidden: true, running: false, lamp: "off", addr: "10.0.0.27", phase: G.PH.p2, parent: W2s});
p2.unfold(T.unfold); p2.run(T.unfold);
dan.pose(CUE.b04, "curious");
// b05 its plate flaps 10.0.0.27 → 10.0.0.41 (large in frame)
p2.addr(CUE.b05, "10.0.0.41"); p2.lampPulse(CUE.b05 + 2);

// b06 to 訂單: it holds a note and the number is typed onto it
S.cam.move(CUE.b06 - 38, CUE.b06 - 6, CM.C6);
const note = GA4.note(S, G, W2s); note.in(CUE.b06 - 20, "flip"); note.type(0, CUE.b06 - 16, CUE.b06);
dan.pose(CUE.b06 - 10, "curious").look(CUE.b06 - 10, 9, -5, 6);
// b07 PEAK (playful): 小單 hops over 訂單, takes the note and dashes to 10.0.0.27 — an empty lot. Red strike on the note
dan.pose(T.hop[0], "neutral").hop(T.hop[0], T.hop[1], {x: G.NOTE.x, y: G.FOOT}, {peak: 230});
note.moveTo(T.hop[1] - 2, T.hop[1] + 6, {x: G.NOTE.x, y: G.FOOT - 150 - 66}, {arc: 30});
note.follow(T.hop[1] + 6, T.back[1], dan, {dx: 0, dy: -216});
dan.walk(T.dash[0], T.dash[1], {x: G.P1, y: G.FOOT});
S.cam.move(T.dash[0] - 10, T.dash[1] + 2, CM.C7);
const sk = S.strike({x0: 34, y0: 20 + note.ch * 0.72, x1: 6 + note.cw, y1: 20 + note.ch * 0.3, w: 11, parent: note.body, z: 5});
sk.hit(CUE.b07);
dan.pose(CUE.b07, "alarmed").lean(CUE.b07, -7, 4);
// the beat: it peers into the lot, looks left, looks right (the new 付款 jogs happily at .41), then stares at us
dan.lean(CUE.b07 + 10, 14, 8).look(CUE.b07 + 10, 1, 9, 6).look(CUE.b07 + 24, -9, 0, 5).lean(CUE.b07 + 24, -4, 6);
dan.look(CUE.b07 + 36, 10, -3, 5).lean(CUE.b07 + 36, 6, 6);
p2.lampPulse(CUE.b07 + 40);
dan.pose(CUE.b07 + 48, "waiting").look(CUE.b07 + 48, 0, 0, 6).lean(CUE.b07 + 48, 0, 8);
dan.pose(T.back[0] - 2, "neutral").walk(T.back[0], T.back[1], {x: G.NOTE.x, y: G.FOOT});   // back under the note's place
// b08 back at 訂單: the note is rewritten — 付款
S.cam.move(T.back[0], T.back[1] + 2, CM.C6);
S.set(sk.el, CUE.b08 - 14, {opacity: 0});
note.retype(0, CUE.b08 - 14, CUE.b08, "付款");
note.moveTo(T.back[1] + 1, T.back[1] + 14, {x: G.NOTE.x, y: G.NOTE.y}, {ease: "inOut2", arc: 20});
dan.pose(CUE.b08, "happy").look(CUE.b08, 8, -5, 6);
dan.blink(CUE.b08 + 34); dan.pose(CUE.b08 + 50, "neutral"); ord.lampPulse(CUE.b08 + 60);
// b09 a speech mark from 訂單 drops in from the top edge: 我要找付款 (held still and in frame for 1.5 s)
const say = S.speech({text: "我要找付款", x: G.SAY.x, y: G.SAY.y, side: "bottom", at: 0.3, size: 48, z: 10});
say.in(CUE.b09, "top", {dist: 900}); ord.bump(CUE.b09 + 1);
dan.look(CUE.b09, -3, -9, 6);

// b10 up to the directory (it drops in as the camera arrives) and its rows flip in: one framing holds the board (rows at
// 55 px), 訂單 with its note, 小單 and 付款, every plate whole (the name plates wholly below the frame). 訂單's request
// arrives, the 付款 row lights on 現在的位址, the answer goes on to 付款, and 小單 lays the line from 訂單 to 付款
S.cam.move(T.pan10[0], T.pan10[1], CM.WA, {blur: true});
say.hide(T.pan10[1] + 2);   // off camera by then
S.set(L.far, T.pan10[1] + 1, {opacity: 0}); S.set(L.far, CUE.b13 - 31, {opacity: 1});   // the lines' far ends, off camera here
const D = GA4.dir(S, G, {filled: false});
D.in(T.pan10[1], "top"); D.fill(T.pan10[1] + 2, {stagger: 2});
const ask = D.ask(T.xian, G.ASKF, 0);
dan.look(T.xian - 10, 4, -10, 6);
// once the row has answered, the request line withdraws into the board (from 訂單's end)
S.tween(ask, T.xian + 7, T.xian + 14, {clipPath: "inset(0px 0px 0px 0px)"}, {clipPath: "inset(0px 0px 100% 0px)"}, "power3.in");
S.set(ask, T.xian + 14, {opacity: 0});
D.light(T.xian + 4, 0);
dan.pose(T.xian + 6, "happy");
D.reply(T.ride[0] - 4, 0, G.REPT);
const LC = GA4.lineC(S, G, W2s);
LC.draw(T.ride[0] - 6, T.ride[0], {s0: 0, s1: G.NOTE.x - G.ORD});
dan.pose(T.ride[0] - 4, "neutral").ride(T.ride[0], T.ride[1], LC, G.NOTE.x - G.ORD, G.DAN2END - G.ORD, {lay: true});
LC.draw(T.ride[1], T.ride[1] + 4, {s0: G.DAN2END - G.ORD, s1: LC.L});
dan.pose(T.ride[1] + 2, "happy"); p2.lampPulse(T.ride[1] + 4);
// b11–b12 the sign over the scene: a blank plate drops in on the cue, flips to 服務探索 on its word, then
// types its second line Service discovery across the spoken word
const sg2 = S.termSign({zh: "服務探索", en: "Service discovery", size: 64, state: "blank", hud: true, x: G.SIGN2.x, y: G.SIGN2.y, z: 9});
sg2.in(CUE.b11, "flip"); sg2.flip(T.fwts, "one"); sg2.second(T.sdEnd);
sg2.out(T.sdEnd + 50, "flip");

// b13 小單 rides a branch up from 付款 to a platform between the board and the space beside it (the camera rises with it);
// the tea shop's board takes its title on DNS — DNS / 網域名稱系統 — and 小單 looks up at it
const B2 = GA4.lines2b(S, G, W2s);
dan.pose(T.up[0] - 2, "neutral").ride(T.up[0], T.up[1], B2.LV, 0, B2.LV.L, {lay: true});
B2.LPL.draw(T.up[1], T.up[1] + 14); B2.LPR.draw(T.up[1], T.up[1] + 14);
S.cam.move(CUE.b13 - 30, CUE.b13, CM.F);
dan.pose(T.up[1] + 4, "curious").look(T.up[1] + 4, -8, -9, 6);
D.title(T.D);
dan.pose(T.D + 4, "happy").lean(T.D + 4, -5, 8);
// b14 a second, separate example beside it, for any website: a web lookup slides in; its address bar types
// www.example.com and its answer cell flips 203.0.113.10 on 連到; 小單 turns to it, then glances back and forth
const NP = GA4.netPlate(S, G, W2s).in(CUE.b14, "right");
NP.bar.type(CUE.b14 + 2, CUE.b14 + 22);
dan.pose(CUE.b14 - 6, "curious").look(CUE.b14 - 6, 9, -6, 6).lean(CUE.b14 - 4, 5, 8);
NP.answer(T.lian + 3);
dan.pose(T.lian + 5, "happy");
dan.look(T.cha - 4, -8, -8, 5).look(T.cha + 6, 8, -8, 5);
Bobo.handle(S, D.titleEl).pulse(T.cha, {s: 1.06}); NP.pulse(T.cha + 8, {s: 1.03});
// 查的也是它: a dotted link draws between the two DNS lookups (the same kind of directory); 小單 walks along the platform
// to under the tea shop's board, looks up at it, and walks back on 「Vortex 的架構圖上」 to stand under the internet's lookup
const link = GA4.dnsLink(S, G, W2s); link.ptr.draw(T.cha - 6, T.cha + 10); link.retract(T.unlink[0], T.unlink[1]);
dan.pose(T.walk[0] - 2, "neutral").walk(T.walk[0], T.walk[1], {x: G.DAN2WALK, y: G.PLATY - G.LW / 2});
dan.pose(T.walk[1] + 2, "curious").look(T.walk[1] + 2, -6, -10, 6);
dan.blink(T.V + 2); dan.pose(T.back2[0] - 2, "neutral").walk(T.back2[0], T.back2[1], {x: G.DAN2TOP, y: G.PLATY - G.LW / 2});
dan.look(T.back2[1] + 2, 8, -8, 6);
// b15 lead-in on 負責 DNS 的服務: in clear space above and between the two lookups, docked on neither, the row label
// DNS 服務 lands and an empty slot outline pulses under it; Route 53 lands in it on its word and the Vortex 參考 plate
// beside it: the service that does this job on the Vortex diagram. 小單 looks up, then hops; the tag leaves
const lab = GA4.dnsLabel(S, G, W2s).in(CUE.b15, "mask");
const slot = GA4.slotR53(S, G, W2s); slot.hide(); slot.show(CUE.b15); slot.draw(CUE.b15 + 12);
slot.pulse(CUE.b15 + 26, {s: 1.05}); slot.pulse(CUE.b15 + 40, {s: 1.05}); slot.hide(T.R);
dan.pose(CUE.b15, "curious").look(CUE.b15, 2, -10, 6);
GA4.tile(S, G, W2s).snap(T.R, {from: "top", dist: 520});
dan.pose(T.R + 2, "happy").lean(T.R + 2, 0, 6).hop(T.R + 4, T.R + 16, {x: G.DAN2TOP, y: G.PLATY - G.LW / 2}, {peak: 30});   // upright: S03 starts from it
GA4.vplate(S, G, W2s).in(T.R + 15, "right");
// the pad holds Route 53 and the plate (no new read): only a slow drift of the camera, ending on the last frame
S.cam.move(T.R + 30, S.dur - 1, CM.D2, {ease: "inOut2"});
tag.out(S.dur - 15);
"""


def js(sc):
    return "const T = " + json.dumps(timing(sc)) + ";\n" + JS


def sfx(sc):
    T = timing(sc)
    c = sc.cue
    ev = [(4, "whoosh", "the title card's line retracts into 訂單: 訂單 and 付款 are not linked"),
          (c(1), "pop", "在哪裡？ lands between the boxes"),
          (c(2), "flap", "訂單's address plate flaps on: 10.0.0.12"),
          (c(2) + 9, "flap", "付款's address plate flaps on: 10.0.0.27"),
          (c(3), "slide", "研發術語 tag slides in"),
          (c(3), "flap", "位址 sign flips over the plate"),
          (T["ipEnd"], "write", "second line IP types on"),
          (c(4) - 26, "slide", "the bin rolls in"),
          (c(4), "stamp", "old 付款 tips into the bin (thud)"),
          (T["unfold"], "pop", "a new 付款 unfolds at another place"),
          (c(5), "flap", "its plate flaps 10.0.0.27 → 10.0.0.41"),
          (c(6) - 16, "write", "付款＝10.0.0.27 typed onto the note"),
          (T["hop"][1], "pop", "小單 hops over 訂單 and takes the note"),
          (T["dash"][0] + 4, "step", "小單 dashes to the old address"),
          (c(7), "strike", "red strike on the note: an empty lot (bed drops out)"),
          (T["back"][0] + 6, "step", "小單 walks back to 訂單"),
          (c(8) - 14, "write", "the note is rewritten: 付款"),
          (c(9), "slide", "speech mark 我要找付款 drops in"),
          (T["pan10"][0], "whoosh", "camera rises to the directory"),
          (T["pan10"][1] + 4, "flap", "the directory board drops in and its rows flip in"),
          (T["xian"] - 2, "tick", "訂單's request reaches the board"),
          (T["xian"] + 4, "chime", "the 付款 row lights: 10.0.0.41 (bed returns)"),
          (T["ride"][0] - 4, "tick", "the answer goes on to 付款"),
          (T["ride"][0] + 6, "step", "小單 lays the line from 訂單 to 付款"),
          (T["ride"][1], "confirm", "the line reaches 付款"),
          (c(11), "flap", "a blank sign drops over the scene"),
          (T["fwts"], "flap", "服務探索"),
          (T["sdEnd"] - 20, "write", "Service discovery types on"),
          (T["up"][0] + 4, "step", "小單 rides a branch up beside the directory (camera rises)"),
          (T["D"], "flap", "title plate DNS / 網域名稱系統 flips down"),
          (c(14), "slide", "the internet's lookup slides in beside it"),
          (c(14) + 4, "write", "www.example.com types into the address bar"),
          (T["lian"] + 3, "flap", "its answer cell flips: 203.0.113.10"),
          (T["cha"] - 4, "tick", "a dotted link draws between the two DNS lookups"),
          (T["walk"][0] + 4, "step", "小單 walks along the platform to the tea shop's board"),
          (T["back2"][0] + 4, "step", "小單 walks back under the internet's lookup"),
          (c(15), "slide", "row label DNS 服務 and an empty slot appear in clear space"),
          (T["R"], "pop", "Route 53 lands under DNS 服務"),
          (T["R"] + 15, "slide", "Vortex 參考 plate slides in beside it"),
          (sc.dur - 15, "slide", "研發術語 tag leaves")]
    return ev
