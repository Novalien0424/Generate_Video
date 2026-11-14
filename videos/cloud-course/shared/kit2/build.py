"""Kit sheet 2: the 研發術語 kit's additions for units 3-4 (course-2 term card, framing, EC2, weaving terms into a scene).
A second sheet so the first (shared/kit) keeps its font subset, and with it every pixel, exactly as before.
This is proof of shared/lib/bobo-terms.js; it is not part of a film.

    PY=/Users/novalien0424/Projects/Generate_Video/.venv-mv/bin/python
    $PY videos/cloud-course/shared/kit2/run.py all     # build + sync + check --strict + review (hfgroup's flags)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "py"))
import hfkit  # noqa: E402
import terms  # noqa: E402

PAGE = 60  # frames per page; every arrival lands before the review beat 8 frames from the end

# a caption with the framing result, so the sheet shows whether frameAt found a clean placement
FR_NOTE = r"""
const note = (t, x, y) => S.text({text: t, x, y, size: 28, color: "ink2", hud: true});
"""
T_CARD3 = r"""
S.termTag().show();
const K = S.termCard({layout: "course2", filled: "unit3", title: true});
const p = K.frameAt("all"); K.cut(0, p);
""" + FR_NOTE + r"""if (!p.ok) note("frameAt(all): not clean", 1300, 64);
"""
T_CARD4 = r"""
S.termTag().show();
const K = S.termCard({layout: "course2", filled: "unit4", title: true});
const p = K.frameAt("all"); K.cut(0, p);
""" + FR_NOTE + r"""if (!p.ok) note("frameAt(all): not clean", 1300, 64);
"""
T_CARD4B = r"""
S.termTag().show();
const K = S.termCard({layout: "course2", filled: "unit4", title: true});
const p = K.frameAt("band:2"); K.cut(0, p);
""" + FR_NOTE + r"""if (!p.ok) note("frameAt(band:2): not clean", 1300, 64);
"""
# unit 4's card moment: whole (texture) → each new tile lands on its own framed column → whole again
T_UNIT4 = r"""
S.termTag().show();
const K = S.termCard({layout: "course2", filled: "unit3", title: true});
K.cut(0, K.frameAt("all"));
K.frame(24, 54, "入口").fill("route53", 70);
K.frame(84, 114, "設定").fill("parameter-store", 128).fill("secrets-manager", 138);
K.frame(160, 190, "資料庫").fill("documentdb", 204).fill("valkey", 214);
K.frame(238, 268, "all");
""" + FR_NOTE + r"""["入口", "設定", "資料庫", "all"].forEach((t, i) => { if (!K.frameAt(t).ok) note("frameAt(" + t + "): not clean", 1300, 64 + 36 * i); });
"""
UNIT4_MARKS = [("u4-all", 20), ("u4-route53", 72), ("u4-config", 140), ("u4-db", 216), ("u4-end", 292)]
# the new tiles on their own (side layout, scene size), EC2 without the Vortex mark
T_TILES3 = r"""
S.termTag().show();
[["ecr", "映像倉庫", 100, 150], ["route53", "DNS", 100, 360], ["documentdb", "", 100, 570], ["valkey", "快取", 760, 150],
 ["parameter-store", "", 760, 360], ["secrets-manager", "密碼", 760, 570]].forEach(([id, sec, x, y], i) =>
  S.awsTile({id, second: sec || undefined, x, y}).in(10 + 3 * i, "oversize", {from: 1.12}));
S.awsTile({id: "ec2", second: "虛擬機器", x: 1380, y: 150}).snap(32, {from: "right"});
S.awsTile({id: "ec2", x: 1480, y: 400, layout: "under"});
"""
# weaving terms into a story scene: tag in → the station's sign flips in place → chips → tile → tag out (and back)
T_WEAVE = r"""
S.future({x0: -200, y0: -100, x1: 2100, y1: 1200, seed: 41, n: 7});
S.line({pts: [[-40, 760], [1960, 760]]}).full(1);
const st = S.station({kind: "bar", name: "後端", x: 520, y: 760}); st.show();
const d = S.dan({x: 860, y: 748, h: 190, pose: "neutral", seed: 12});
const tag = S.termTag({z: 50});
tag.in(18).out(116).in(150).out(200);
S.termSign({station: st, en: "Compute"}).flip(44);
d.pose(46, "happy").look(46, -7, -2);
const ch = S.choices({x: 1020, y: 270, label: "常用的語言", items: ["Java", "Go", "Python"]});
ch.label(64).pops([74, 82, 90]);
const t = S.awsTile({id: "ec2", second: "虛擬機器", x: 1020, y: 470, z: 9}); t.snap(160, {from: "right"});
S.speech({text: "跑在這裡", x: 1060, y: 680, size: 44, side: "top", at: 0.3, len: 52, lean: 20}).pop(176);
ch.out(196, "left", {dist: 1200});
"""
WEAVE_MARKS = [("weave-tag", 24), ("weave-sign", 48), ("weave-chips", 94), ("weave-out", 120), ("weave-tile", 180), ("weave-end", 204)]
# opt-in fixes: a world tile flying to a screen-space card under a zoomed camera (space: "auto"), peek edge
T_FIXES2 = r"""
S.future({x0: -200, y0: -100, x1: 2400, y1: 1400, seed: 43, n: 7});
S.cam.cut(1, {cx: 1100, cy: 600, z: 1.25});
S.termTag().show();
const t = S.awsTile({id: "route53", second: "DNS", x: 900, y: 300});
const K = S.termCard({layout: "course2", filled: "unit3", under: true, title: true});
K.peek(24, {s: 0.5, x: 120, edge: 6});
K.fill("route53", 60, {from: t, space: "auto", line: true});
"""
T_FIXES2 = T_FIXES2 + FR_NOTE + r"""note("fill space auto · peek edge 6", 330, 64);
"""


PAGES = [("k2-card3", T_CARD3, PAGE), ("k2-card4", T_CARD4, PAGE), ("k2-card4b", T_CARD4B, PAGE),
         ("k2-unit4", T_UNIT4, 300, UNIT4_MARKS), ("k2-tiles3", T_TILES3, PAGE), ("k2-weave", T_WEAVE, 210, WEAVE_MARKS),
         ("k2-fixes", T_FIXES2, 90)]

P = hfkit.Project(HERE, dur_f=sum(p[2] for p in PAGES))
terms.use(P, layout="course2")  # bobo-terms.js, the AWS icons, and the course-2 card's glyphs in the font subset
t0 = 0
for page in PAGES:
    cid, js, n = page[:3]
    marks = page[3] if len(page) > 3 else [(cid, n - 8)]
    P.write_comp(cid, t0, n, js, marks=marks)
    t0 += n
P.write_index("波波線 kit sheet 2 (研發術語, units 3-4)", audio=None)
print("kit2:", len(PAGES), "pages,", P.dur_f, "frames")
