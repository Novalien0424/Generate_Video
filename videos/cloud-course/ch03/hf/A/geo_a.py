"""World geometry for ch03 group A (world px; camera = centre + zoom; screen = (p - c)*z + 960/540).

S01 has its own world (the cold open: laptop, 通知 station, rack on one order line). S02 and S03 share a
second world (the rack's shelf close up, the laptop beside it, the counter; then the crate, the two
branches, the recipe sheet and the press), so S02's last frame and S03's first frame are one picture.
"""
import json

# ---------------------------------------------------------------- S01 (the cold open)
LY = 800                                   # the order line (centre); props stand on its top edge LY - 12
S1 = {
    "LY": LY,
    "NET": {"x0": -500, "y0": -200, "x1": 2600, "y1": 1400, "seed": 31, "n": 18},
    "ST": {"x": 1060, "picW": 300},        # 通知服務 station (bell)
    "DAN": {"x": 1290, "x2": 816, "h": 170},
    "LAP": {"x": 490, "w": 460},           # laptop (deck top = LY - 12 - 26 k)
    "BELT": {"x": 332, "w": 130},          # the small belt on the laptop deck
    "SLIP_H": 110,
    "RIDE": [830, 1508, 1560],             # slip: off the laptop onto the line, end of the ride, its spot on the plank
    "RACK": {"x": 1614, "w": 220, "h": 300},
    "PLANK": {"x": 1460, "w": 310},        # the shelf plank on top of the rack
    "BOARD": {"x": 800, "y": 300, "g": 52, "cols": 8},
    "SPEECH": {"x": 252, "y": 234, "size": 58, "lines": ["在我電腦上", "明明可以跑啊。"], "tail": 0.46, "len": 46},
    "Q": {"x": 1336, "y": 522, "size": 150},
    "CAM": {
        "C0": {"cx": 1150, "cy": 615, "z": 1.62},   # frame 0: board, station, 小單
        "C1": {"cx": 866, "cy": 615, "z": 1.45},     # b02-b03: laptop, station, board (rack not up yet)
        "C2": {"cx": 1390, "cy": 615, "z": 1.5},    # b04-b05: station and rack, the board (laptop wholly out)
        "C3": {"cx": 1000, "cy": 590, "z": 1.15},     # b06 on: laptop and rack together
    },
}
TITLE = {"ep": "第 3 集", "lines": ["Docker 與容器", "解決什麼問題？"], "course": "雲端產品是怎麼跑起來的",
         "lineY": 450, "headY": 128, "titleY": 520, "size": 168, "hold": True}

# ---------------------------------------------------------------- S02 + S03 (one world)
LY2 = 980                                  # the order line; props stand on GY2 = LY2 - 12
SH = {                                     # the 正式環境 rack with its shelf (S02, and S03's opening)
    "rack": {"x": 1610, "w": 400, "h": 260},
    "plank": {"x": 1100, "w": 1000},       # top = rack top - 16 = 680
    "belt": {"x": 1185, "w": 150},
    "slipX": 1145,                         # the slip stands here, then falls flat to the right
    "slots": [1455, 1725, 1955], "slotWs": [300, 220, 220], "slotH": 170,
    "chipSize": 44, "labSize": 48, "blockB": 32, "toolW": 96,
    "bracket": {"x0": 1315, "x1": 2055, "y": 498},
    "pivot": [1610, 800],                  # the flip into the counter turns about this point
}
LAP2 = {"x": 540, "w": 660, "belt": 290, "chip": 520, "blocks": 722, "tool": 822}
CTR = {"x": 1150, "w": 920, "top": 680, "needs": [1250, 1420, 1590, 1760], "drink": 1960, "chipY": 742}
S2 = {
    "LY": LY2, "SH": SH, "LAP": LAP2, "CTR": CTR, "DAN": {"x": 1030, "h": 170},
    "NET": {"x0": 70, "y0": 130, "x1": 2160, "y1": 1300, "seed": 32, "n": 16},
    "CAM": {
        "C2a": {"cx": 1545, "cy": 765, "z": 1.4},    # b01-b05: close on the rack's shelf
        "C2b": {"cx": 1480, "cy": 735, "z": 1.1},    # b06: a little wider for the bracket and its sign
        "W2": {"cx": 1145, "cy": 720, "z": 0.955},    # b07-b09: laptop and rack
        "CC": {"cx": 1585, "cy": 760, "z": 1.4},     # b10-b12 (and S03 frame 0): the counter
    },
}
S3 = {
    "LY": LY2, "SH": SH, "CTR": CTR, "DAN": {"x": 1030, "h": 170},
    "NET": {"x0": 70, "y0": 130, "x1": 2160, "y1": 1300, "seed": 32, "n": 16},   # = S02's network: the seam frame matches pixel for pixel
    "NETL": {"x0": -900, "y0": 0, "x1": 60, "y1": 1400, "seed": 33, "n": 8},   # more network to the left, for the map
    "CRATE": {"x": 400, "w": 300},
    "POUCH": {"x": 860, "w": 240, "h": 272},
    "LAPM": {"x": -450, "w": 500},         # the map: laptop and rack (S01's look), the copies go to them
    "RACKM": {"x": 1360, "w": 220, "h": 300}, "PLANKM": {"w": 310},
    "BOARD": {"x": 180, "y": 150, "g": 56, "cols": 8},
    "SHEET": {"x": 600, "y": 580, "w": 560},
    "PRESS": {"x": 1360, "w": 300}, "OUT": {"x": 1680, "w": 200},
    "CAM": {
        "CC": {"cx": 1585, "cy": 760, "z": 1.4},     # frame 0 = S02's last frame
        "F1": {"cx": 1170, "cy": 680, "z": 0.95},    # b01-b02: the shelf, the crate coming in, the board
        "PF1": {"cx": 495, "cy": 885, "z": 1.6},     # b02-b04: the crate and its sign (shelf wholly out)
        "PF1b": {"cx": 485, "cy": 855, "z": 1.45},   # b05-b06: crate and tea kit
        "M": {"cx": 400, "cy": 680, "z": 0.83},      # b07-b08: the map, laptop and rack
        "PF2": {"cx": 545, "cy": 855, "z": 1.45},    # b09-b10: crate and recipe sheet
        "PF3": {"cx": 1470, "cy": 780, "z": 1.45},   # b11: the press
    },
}


def js(name, d):
    return f"const {name} = " + json.dumps(d, ensure_ascii=False) + ";\n"
