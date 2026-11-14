"""World geometry for ch04 group A (S01–S03). World px; camera = centre + zoom; screen = (p - c)·z + (960, 540).

S01 has its own picture (the phone and the laptop with five boxes). Under the title card it cuts to S02's opening
picture (built by grpA4.js GA4.open02), so S01's last frame is S02's first. S02's world runs along one line at
y = LY. S03 rebuilds S02's last frame (GA4.final02) and travels right along the same line to its own stage around
XB (the crate, two environment zones, the rack of setting cards above).
"""
import json

NET = {"x0": -1700, "y0": -1100, "x1": 4600, "y1": 1900, "seed": 367, "n": 36}   # one future network for all three scenes

# ---- S01: the phone at left, five boxes on one laptop outline, the board above
PH1 = {"x": 60, "y": 150, "h": 780}
LAP = {"x": 1200, "y": 960, "w": 1000}
BW1, NS1 = 124, 44
BOX1 = [["菜單", 860, 580, "menu"], ["訂單", 1025, 750, "spike"], ["付款", 1190, 580, "till"],
        ["通知", 1355, 750, "bell"], ["資料庫", 1520, 580, "ledger"]]
L1Y = 800
DAN1 = {"x0": 380, "x1": 915, "y": 790, "h": 124}
BOARD1 = {"x": 932, "y": 36, "g": 60}
Q1 = {"x": 1190, "y": 300}
CAM1 = {
    "A": {"cx": 960, "cy": 540, "z": 1},
    "A2": {"cx": 984, "cy": 540, "z": 1},       # a slow drift while the lamps light
    "B": {"cx": 880, "cy": 500, "z": 1.15},     # b05: to the phone, every lamp still in frame
    "C": {"cx": 985, "cy": 530, "z": 1},        # b07: pull back to boxes and phone
    "D": {"cx": 1050, "cy": 640, "z": 1.6},     # b08: push to 小單 at the 訂單 box
}
TITLE = {"ep": "第 4 集", "lines": ["多個服務如何", "共同運作？"], "course": "雲端產品是怎麼跑起來的",
         "lineY": 800, "headY": 120, "titleY": 330, "size": 168, "hold": True}

# ---- S02: 訂單 and 付款 on one line; the directory board above
LY, FOOT, LW = 700, 690, 20
LX0, LX1, LGX, LBX = -135, 4600, 2300, 1700   # line ends: kept near the frames that show them (--frame-check)
ORD, P1, P2 = 520, 1220, 1680
BW, NS, PDY, AS = 120, 52, 34, 52
DAN2X, DAN2END = 395, 1560
GAP = {"x": 870, "y": 560}                       # 在哪裡？ between the two boxes
SIGNIP = {"x": 419, "y": 278}                    # 位址 / IP over 訂單's address plate
BIN = {"x": 1450, "y": 1100, "w": 260}
LOT = {"x": 1220, "y": 690, "w": 140, "h": 172}
NOTE = {"x": 900, "y": 470, "size": 48}
SAY = {"x": 380, "y": 290}
DIR = {"x": 810, "y": -260, "g": 52}
ASKF = {"x": 520, "y": 440}
REPT = {"x": 1680, "y": 440}
SIGN2 = {"x": 1300, "y": 160}                    # 服務探索 (screen px: a HUD sign over the scene)
NET2 = {"x": 1650, "y": -40, "w": 700}            # the internet's own lookup (address bar → answer), beside the tea shop's board
LV = [[1560, 700], [1560, 230], [1520, 230]]      # 小單's branch from 付款 up to the platform between the two lookups
PLATY, PLX = 230, [700, 2500]                     # the platform line under both lookups
DAN2TOP = 1520                                    # where 小單 stands on it
DNSLINK = [[1395, 20], [1644, 20]]                # 查的也是它: a dotted link between the two DNS lookups (retracts before b15)
DNSG = {"x": 1560, "y": -400}                     # the DNS 服務 group (row label, Route 53, Vortex 參考): above, between the lookups
LFAR = [200, 2040]                                # the order line / future line split: the far parts can hide while off camera
DAN2WALK = 1300                                   # 小單 walks along the platform to under the tea shop's board and back
P2RUN = 360                                      # S02 frame the new 付款 box starts running (its unfold)
END02 = 1346                                     # S02's last frame (dur 1347: pad_after 1.5 s since 2026-11-14)
PH = {"ord": 0.0, "p1": 1.7, "p2": 3.1}          # jog phases of the S02 boxes
CAM2 = {
    "C0": {"cx": 825, "cy": 483, "z": 1.2},      # frame 0: the line at screen y 800 = the title card's line
    "C1": {"cx": 862, "cy": 540, "z": 1.4},      # b01: medium on 訂單 and 付款
    "C3": {"cx": 470, "cy": 505, "z": 1.65},     # b03: push to 訂單's address plate (付款 wholly out)
    "C4": {"cx": 1450, "cy": 760, "z": 1.45},    # b04–b05: 付款, the bin and the new 付款
    "C6": {"cx": 580, "cy": 560, "z": 1.7},      # b06, b08: 訂單 with its note (the lot wholly out)
    "C7": {"cx": 1475, "cy": 760, "z": 1.4},     # b07: the empty lot, the bin, the new 付款
    "WA": {"cx": 1110, "cy": 205.5, "z": 1.05},  # b10–b12: the directory (rows 55 px), 訂單 with its note, 小單, 付款 and the
                                                 # line; name plates wholly below the frame, every plate whole
    "F": {"cx": 1580, "cy": -100, "z": 1.14},    # b13–b15: the tea shop's DNS board, 小單, the internet's lookup with Route 53
    "D2": {"cx": 1604, "cy": -96, "z": 1.14},    # the pad's hold: a slow drift that ends on S02's last frame (= S03's first)
}

# ---- S03: the stage around XB (two zones, the crate between them, the rack above)
XB = 2900
ZL = {"x": 2060, "y": 180, "w": 520, "h": 640}
ZR = {"x": 3220, "y": 180, "w": 520, "h": 640}
ZLBOX = {"x": 2130, "y": 780}
ZRBOX = {"x": 3290, "y": 780}
ZLLINE = [[2130, 660], [2130, 522]]
ZRLINE = [[3290, 660], [3290, 476], [3424, 476]]
STACK = [[-270, 650], [-90, 650], [110, 650], [290, 650], [-195, 500], [5, 500], [205, 500]]
RACK = {"x": XB - 238, "y": -330}
LU = [[3170, 700], [3170, -36], [3300, -36]]     # 小單's line up to the rack (between the crate and 正式環境)
LP = [[3170, -36], [2300, -36]]                  # the rack's platform line, drawn leftward from the junction
DAN3END = 3228                                   # 小單 stands right of the rack
CAM3 = {
    "B1": {"cx": 2780, "cy": 560, "z": 1.25},    # b01: 小單 with the crate
    "BW": {"cx": 2900, "cy": 480, "z": 1.06},    # b02, b10: both zones
    "P": {"cx": 2900, "cy": 540, "z": 1.85}, 
    "ZLF": {"cx": 2540, "cy": 615, "z": 1.42},   # b10: 測試環境, its card going into the slot (zone sign wholly out)
    "ZRF": {"cx": 3440, "cy": 615, "z": 1.42},   # b10: 正式環境, the same    # b04–b09: the crate (zone contents wholly out)
}

GEO = {k: v for k, v in dict(globals()).items() if k.isupper() and not k.startswith("_")}


def js():
    return "const GEO = " + json.dumps(GEO, ensure_ascii=False) + ";\n"
