"""World geometry shared by S01–S03 (world px; camera = centre + zoom; screen = (p - c)·z + 960/540)."""

LINE_Y = 800
BE = {"x": 1300, "y": 800, "picW": 480}           # the 後端 (bar4), node "big" r 34
SHELL = {"x": 700, "y": 380, "w": 1200, "h": 380}  # the opened block (S02, S03)
BAY_H, BAY_GAP, BAY_IN = 344, 12, 18
BAY_WS = [262, 300, 290, 276]                     # four compartments, deliberately not equal
BAY_W = 282
_bx = [SHELL["x"] + BAY_IN + sum(BAY_WS[:i]) + i * BAY_GAP for i in range(4)]
BAYS = [{"x": _bx[i], "y": SHELL["y"] + BAY_IN, "w": BAY_WS[i], "h": BAY_H} for i in range(4)]
BAY_PIC = {"x": 10, "y": BAY_H - 6 - 10 - 192, "w": 262, "h": 192}  # the picture inside a bay (padding-box px)
KINDS = ["menu", "spike", "till", "bell"]
JOBS = ["菜單", "訂單", "付款", "通知"]
SERVICES = ["菜單服務", "訂單服務", "付款服務", "通知服務"]
ST_X = [580, 903, 1750, 2040]                     # S03: the four services (group B's K.svc); 訂單→付款 860 apart as in B's S04 frame 0
ST_PIC_W = 220
ST_SIGN = 56
# arch slots over the 後端 (S01 b08 / S02 start): plate top-left, plate size 44
SLOTS = [[1020, 474], [1180, 402], [1364, 402], [1548, 474]]
POS = [1, 0, 3, 2]                                # job i (菜單 訂單 付款 通知) sits at SLOTS[POS[i]] after S01's juggle
CAM = {
    "A": {"cx": 900, "cy": 520, "z": 1.08},        # S01 frame 0: the shop and its 後端 (後端 plate clear of the brand corner)
    "B": {"cx": 803, "cy": 503, "z": 0.74},        # S01 b03: pulled back to fit the rush (phones beside it)
    "D": {"cx": 1190, "cy": 740, "z": 1.4},        # S01 b07–b08: on the 後端 (line at screen y 624)
    "D2": {"cx": 1222, "cy": 850, "z": 1.8},       # S01 last frames / S02 f0: the 後端 line at screen y 450 = the card's line; names wholly above the frame
    "S2c": {"cx": 1300, "cy": 560, "z": 1.3},      # S02 b01: the block alone, centred while it fills
    "S2a": {"cx": 1460, "cy": 533, "z": 1.2},      # S02 b02–b04: the block and its right column (chips, 上線)
    "S2": {"cx": 1580, "cy": 480, "z": 1},         # S02 from b05 on, and S03 frame 0: the block (line at screen y 860)
    "P6": {"cx": 1120, "cy": 582, "z": 1.95},      # S02 b06: 菜單 and its neighbours, label and 後端 plate wholly out
}
TITLE_LINE_Y = 450
TITLE = ('{ep: "第 2 集", lines: ["為什麼要拆成", "微服務？"], course: "雲端產品是怎麼跑起來的", '
         'lineY: 450, headY: 128, titleY: 520, size: 168, hold: true}')
NET = {"x0": -1500, "y0": -700, "x1": 3600, "y1": 1700, "seed": 22, "n": 24}  # one future network for all three scenes
BOARD2 = {"x": 1500, "y": 40, "g": 56}            # S02 board (8 tiles, one row); S03 brings its own at top-left

GEO = {"LY": LINE_Y, "BE": BE, "SHELL": SHELL, "BAYS": BAYS, "BAYPIC": BAY_PIC, "KINDS": KINDS, "JOBS": JOBS,
       "SERV": SERVICES, "STX": ST_X, "STPW": ST_PIC_W, "SIGN": ST_SIGN, "SLOTS": SLOTS, "CAM": CAM, "BOARD2": BOARD2, "NET": NET, "POS": POS}
