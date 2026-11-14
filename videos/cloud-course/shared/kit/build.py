"""Kit sheet: every shared component of 波波線 at rest, one family per 2-second page.
This is the proof that shared/lib works as documented in shared/README.md; it is not part of a film.

    $PY videos/cloud-course/scripts/hfgroup.py kit      # build + sync + check + review
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "py"))
import hfkit  # noqa: E402

PAGE = 60  # frames per page (card pages 90); every arrival lands before the review beat 8 frames from the end

STATIONS = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 3, n: 7});
S.line({pts: [[40, 420], [1880, 420]], color: "order"}).full(1);
[["counter", "前端", 180], ["bar", "後端", 580], ["ledger", "資料庫", 980], ["stock", "儲存空間", 1380]].forEach(([k, n, x], i) =>
  S.station({kind: k, name: n, x, y: 420, line: i === 3 ? "photo" : "order"}).pop(8 + 3 * i));
S.line({pts: [[40, 880], [1880, 880]], color: "green"}).full(1);
[["menu", "菜單服務", 180], ["spike", "訂單服務", 580], ["till", "付款服務", 980], ["bell", "通知服務", 1380]].forEach(([k, n, x], i) =>
  S.station({kind: k, name: n, x, y: 880, line: "green", sign: 48, pic: {w: 220}}).pop(10 + 3 * i));
"""

STATUS = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 5, n: 5});
const lab = (t, x, y) => S.text({text: t, x, y, size: 32, weight: 700, color: "ink2"});
// row 1: normal · slow · waiting
const a = S.line({pts: [[60, 330], [580, 330]]}); a.full(1);
S.station({name: "前端", x: 320, y: 330, pic: false}).pop(6); lab("normal", 80, 200);
const b = S.line({pts: [[680, 330], [1220, 330]]}); b.full(1); b.slow(14, {s0: 0, s1: 540});
S.station({name: "後端", x: 950, y: 330, pic: false}).pop(6).slow(16); lab("slow", 700, 200);
const c = S.line({pts: [[1320, 330], [1880, 330]]}); c.full(1);
S.station({name: "付款服務", x: 1600, y: 330, pic: false}).pop(6).wait(14, 50); lab("waiting", 1340, 200);
S.dan({x: 1600, y: 318, h: 150, pose: "waiting"});
// row 2: queued · failed · replica
const q = S.line({pts: [[60, 820], [580, 820]], color: "green"}); q.full(1);
S.station({name: "通知服務", x: 480, y: 820, pic: false, line: "green"}).pop(6); lab("queued", 80, 640);
const Q = S.queue({line: q, s: 330, gap: 76}); [8, 11, 14, 17].forEach((f) => Q.add(f));
const d = S.line({pts: [[680, 820], [1220, 820]]}); d.full(1);
S.station({name: "資料庫", x: 900, y: 820, pic: false}).pop(6).fail(16, {line: d, s: 220}); lab("failed", 700, 640);
const e = S.line({pts: [[1320, 820], [1880, 820]]}); e.full(1);
S.station({name: "後端", x: 1600, y: 820, pic: false}).pop(6).replica(20, {n: 3, dy: -100, len: 320}); lab("replica", 1340, 640);
"""

INSIDE = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 9, n: 8});
S.line({pts: [[40, 700], [1880, 700]]}).full(1);
S.station({kind: "bar4", name: "後端", x: 420, y: 700, node: "big", sign: 64}).pop(8);
const fe = S.station({kind: "counter", name: "前端", x: 1420, y: 700}).pop(6);
const P = fe.open(30, {x: 1000, y: 70, w: 860, h: 520,
  html: '<svg width="852" height="512" viewBox="0 0 300 180" style="position:absolute;left:0;top:0">' + Bobo.pic("counter") + "</svg>"});
S.text({text: "open(f) → panel", x: 1000, y: 610, size: 32, color: "ink2"});
"""

PHONES = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 4, n: 6});
const ph = [];
["cart", "confirm", "menu", "orders", "menu", "confirm"].forEach((s, i) => ph.push(S.phone({x: 30 + i * 312, y: 200, h: 640, screen: s,
  body: i === 5 ? "blue" : "ink", orders: [{name: "珍珠奶茶", price: "$55", note: "週五"}, {name: "珍珠奶茶", price: "$55", note: "週六"}]})));
ph[2].outline("menu.menu", 14).outline("menu.cart", 18).outline("menu.button", 22);
ph[4].spin(6, 60, "menu");
S.finger().tap(16, {x: ph[0].pt("cart.button").x + 40, y: ph[0].pt("cart.button").y + 10, hold: 200});
["cart", "confirm", "menu + outline", "orders", "spinner", "blue body"].forEach((t, i) => S.text({text: t, x: 40 + i * 312, y: 150, size: 30, color: "ink2"}));
"""

CAST = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 6, n: 5});
const ln = S.line({pts: [[40, 400], [1880, 400]]}); ln.full(1);
["neutral", "curious", "waiting", "squeezed", "alarmed", "happy", "wrapped", "asleep"].forEach((p, i) => {
  const d = S.dan({x: 170 + i * 226, y: 388, h: 180, pose: p, seed: 20 + i});
  if (p === "curious") d.look(0, 6, -2);
  S.text({text: p, x: 170 + i * 226, y: 430, size: 30, color: "ink2", anchor: "top"});
});
const b1 = S.board({x: 90, y: 600, cols: 5, g: 80, hang: false, idle: ["Vortex 茶鋪"]});
const b2 = S.board({x: 1000, y: 600, cols: 5, g: 80, hang: false, idle: ["Vortex 茶鋪"]});
b2.flip(16, ["訂單成立"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]]});
"""

SMALL = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 8, n: 5});
S.demo().in(8, "flip");
S.label({text: "前端", x: 120, y: 150, size: 150}).in(10, "oversize");
S.chip({text: "不用寫程式", x: 120, y: 420, kind: "ink"}).in(10, "left");
S.chip({text: "跑在：你的手機、瀏覽器", x: 120, y: 520, kind: "outline"}).in(12, "left");
S.chip({text: "記在資料庫", x: 120, y: 620, kind: "order"}).in(14, "left");
S.chip({text: "方塊是分工", x: 120, y: 720, kind: "outline", size: 56}).in(16, "left");
[1, 2, 3, 4, 5, 6].forEach((n, i) => S.step({n, x: 800 + i * 120, y: 200}).drop(8 + i * 2));
S.tag({text: "虛構案例", x: 820, y: 330}).in(14);
S.tag({text: "A-12", x: 1120, y: 330}).in(16);
S.bubble({text: "App 壞了", x: 1320, y: 330}).pop(14);
S.stamp({text: "重算", x: 920, y: 620, size: 72}).hit(18, {shake: false});
S.text({text: "$1", x: 1140, y: 580, size: 72, weight: 900});
S.strike({x0: 1130, y0: 640, x1: 1240, y1: 590}).hit(20);
S.tick({x: 1340, y: 620, size: 72}).draw(22);
Object.keys(Bobo.GLYPH).forEach((k, i) => { S.glyph(k, {x: 140 + i * 114, y: 920, size: 96}).in(8 + i, "drop"); S.text({text: k, x: 140 + i * 114, y: 985, size: 28, color: "ink2", anchor: "top"}); }); // clear of the corner mark
"""

TITLE = r"""
S.titleCard({ep: "第 1 集", lines: ["一個雲端產品，", "實際由什麼組成？"], course: "雲端產品是怎麼跑起來的", lineY: 800}).in(8);
"""
TAKE = r"""
const T = S.takeawayCard({ep: "第 1 集", header: "帶走三句話", rows: ["四種角色：前端、後端、資料庫、儲存空間", "前端在你手上，其他都在遠端機房", "方塊是分工，不等於機器數量"]});
T.in(4); T.row(0, 8); T.row(1, 16); T.row(2, 24);
"""
TAKE2 = r"""
const T = S.takeawayCard({ep: "第 2 集", header: "帶走三句話", rows: ["按責任拆開：各自更新、各自加人手", "靠 API 溝通：要答案就等，交代事情排隊", "代價：網路、維運、追查"]});
T.in(4); T.row(0, 8); T.row(1, 16); T.row(2, 26);
"""
QUESTION = r"""
const Q = S.questionCard({ep: "第 2 集", header: "問研發的一句話", lines: ["哪一段是要等的？", "其中一個慢了，使用者會看到什麼？"], line: true});
Q.in(6); Q.type(0, 10, 26); Q.type(1, 30, 52);
S.dan({x: Q.pt.x, y: Q.pt.y, h: 180, pose: "curious", seed: 4, hidden: true}).show(30).look(0, -7, -2);
"""
NEXT = r"""
S.nextCard({label: "下一集", title: "第 2 集｜為什麼要拆成微服務？"}).in(10);
"""
NEXT2 = r"""
const N = S.nextCard({label: "下一集", title: "第 3 集｜Docker 與容器解決什麼問題？", line: true, hold: true});
N.in(10);
S.dan({x: N.pt.x, y: N.pt.y, h: 140, pose: "happy", seed: 6, hidden: true}).show(34).look(0, 7, -1);
"""

# Brand (TREATMENT.md ## Brand): the corner mark over a map (a line runs under the tab), the phone header,
# the storefront's default sign, boards idling on Vortex 茶鋪 (5 tile-widths; centred on a wider board) and
# one flipping to 訂單成立
BRAND = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 17, n: 6});
S.line({pts: [[40, 990], [1300, 990], [1420, 1040], [1980, 1040]]}).full(1);
S.station({name: "前端", x: 700, y: 990, pic: false, sign: 44, plate: {side: "above"}}).pop(6);
S.phone({x: 50, y: 70, h: 760, screen: "menu"});
S.storefront({x: 470, y: 300, w: 560}).build(2, 20).sign(24);
const lab = (t, x, y) => S.text({text: t, x, y, size: 28, color: "ink2"});
const b1 = S.board({x: 1100, y: 110, g: 60, hang: false});            // cols from the idle text: 5
const b2 = S.board({x: 1100, y: 380, g: 60, hang: false, cols: 7});   // wider: the idle text is centred
const b3 = S.board({x: 1100, y: 650, g: 60, hang: false});
b3.flip(26, ["訂單成立"], {hl: [[0, 0], [0, 1], [0, 2], [0, 3]], stagger: 3});
lab("board() default idle · 5 tile-widths", 1100, 66); lab("cols: 7 · idle centred", 1100, 336); lab("flip → 訂單成立", 1100, 606);
"""
# the four ink cards at rest, each with its white lockup (scaled down together for one look; brand off)
CARDS = r"""
const at = [[38, 24], [980, 24], [38, 550], [980, 550]];
const cs = [
  S.titleCard({ep: "第 1 集", lines: ["一個雲端產品，", "實際由什麼組成？"], course: "雲端產品是怎麼跑起來的", lineY: 450, headY: 128, titleY: 520, size: 168}),
  S.takeawayCard({ep: "第 1 集", header: "帶走三句話", rows: ["四種角色：前端、後端、資料庫、儲存空間", "前端在你手上，其他都在遠端機房", "方塊是分工，不等於機器數量"]}),
  S.questionCard({ep: "第 2 集", header: "問研發的一句話", lines: ["哪一段是要等的？", "其中一個慢了，使用者會看到什麼？"], line: {auto: false}, under: false}),
  S.nextCard({label: "下一集", title: "第 3 集｜Docker 與容器解決什麼問題？", line: {auto: false}, under: false})];
cs.forEach((c, i) => { const w = Bobo.mk("div", "bb-abs", S.hud, {width: "1920px", height: "1080px", zIndex: String(40 + i)});
  w.setAttribute("data-layout-ignore", ""); // a contact sheet of scaled cards (the type floor is judged on the full-size card pages)
  w.appendChild(c.el); S.init(w, {x: at[i][0], y: at[i][1], scale: 0.47, transformOrigin: "0px 0px"}); });
cs[1].row(0, 2).row(1, 2).row(2, 2);
"""

FIXES = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 13, n: 6});
const D = S.desk({x: 110, y: 110, w: 860, rows: [{name: "付款服務", val: "1 秒", at: 0.1}, {name: "通知服務", val: "1 秒", at: 0.1}]});
D.slide(0, 8, 28, {at: 0.85, val: "8 秒"});
S.tick({x: 1180, y: 190, size: 96}).show(2);
S.text({text: "tick.show · desk.slide · mask on a 0×0 wrapper", x: 110, y: 420, size: 30, color: "ink2"});
S.line({pts: [[980, 760], [1900, 760]]}).full(1);
S.station({kind: "till", name: "付款服務", x: 1400, y: 760, hidden: false}).in(30, "mask");
"""

PAGES = [("kit-stations", STATIONS, PAGE), ("kit-status", STATUS, PAGE), ("kit-inside", INSIDE, PAGE), ("kit-phones", PHONES, PAGE),
         ("kit-cast", CAST, PAGE), ("kit-small", SMALL, PAGE), ("kit-fixes", FIXES, PAGE), ("kit-title", TITLE, PAGE), ("kit-take", TAKE, 90), ("kit-take2", TAKE2, 90),
         ("kit-question", QUESTION, 90), ("kit-next", NEXT, 90), ("kit-next2", NEXT2, 90), ("kit-brand", BRAND, 90), ("kit-cards", CARDS, 90)]
NO_BRAND = {"kit-cards"}  # a sheet of scaled cards: the page's own corner mark would sit half under them

P = hfkit.Project(HERE, dur_f=sum(n for _, _, n in PAGES))
t0 = 0
for cid, js, n in PAGES:
    P.write_comp(cid, t0, n, js, marks=[(cid, n - 8)], brand=cid not in NO_BRAND)  # the review beat shows the page at rest
    t0 += n
P.write_index("波波線 kit sheet", audio=None)
print("kit:", len(PAGES), "pages,", P.dur_f, "frames")
