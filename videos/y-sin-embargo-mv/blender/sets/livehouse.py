"""Location 5: the basement livehouse in Taipei + its wing (shots S20-S30, S37).

STAGE CONVENTION (lib/rhymes.py): centre mark at (0, 0, STAGE_Z); the house is toward -Y; upstage +Y;
her wing is at -X and she walks toward +X (goal = screen right).

Layout (metres, world):
  room      x -4.6..4.6, y -9.8..1.45, house floor z 0, ceiling z 3.0 (low, pipes and ducts below it)
  stage     x -4.6..2.1, y -1.3..1.45, top z STAGE_Z = 0.30 (the visible stage is x -2.05..2.1;
            x < -2.05 is the wing, masked from the house by a black drape leg downstage)
  brick     the back wall of the stage at y = 1.45
  spot      one hard 5600K spot on the front pipe at SPOT_POS, iris = spot_size (see iris())
  musicians stage right (+X): pianist at a keyboard facing the singer, cellist upstage of him
  door      at the back of the room (y = -9.8), ajar, cold corridor light behind it

States: "show" (spot, phones, weak string lights), "work" (greenish work lights snapped on; the spot is
still there as a dead circle), "late" (S37: half-empty room, work lights off, host gone, pianist packing).
"""
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
import numpy as np
import common as C, anim as A, kit as K, props as P, crowd

STAGE_Z = 0.30
CEIL = 3.0
MARK = Vector((0.0, 0.0, STAGE_Z))
# her feet on the centre mark (facing the house) and the mic stand base in front of her
HER_MARK = Vector((0.0, 0.03, STAGE_Z))
MIC_BASE = Vector((0.0, -0.33, STAGE_Z))
# RHYME A: argument of R.A_wing(...) and where she stands (feet) in S21 / S37 (and S38)
WING_ARG = Vector((-3.30, -0.15, STAGE_Z))
WING_EYE_Z = STAGE_Z + 1.24       # camera = eye_z + 0.06: her shoulder height, so the fist is in frame
WING_FEET = Vector((-2.20, -0.15, STAGE_Z))   # her feet: 1.10 m ahead (+X) of the A_wing pos argument
WING_HEADING = 66.0                  # rot_deg: body turned 24 deg from +X toward the house; head turns to the light
CRATE_POS = Vector((-3.15, -0.55, STAGE_Z))   # behind her right shoulder in S21; FG left in N02
CRATE_H = 0.80                                # two crates stacked
HER = "hy17club"            # revision 2: the club look (green keyhole dress, hair down, black flats)
# backstage: doorway in the wing's left wall -> short corridor -> stairs up (toward -X) -> street door
BK_Y0, BK_Y1 = -0.70, 0.30          # corridor / stair width (y)
BK_DOOR_X = -4.6                    # doorway in the room's left wall
BK_STAIR_X = -5.2                   # foot of the stairs
BK_RISE, BK_RUN, BK_N = 0.22, 0.25, 10
BK_TOP_Z = STAGE_Z + BK_RISE * BK_N  # 2.50
BK_TOP_X = BK_STAIR_X - BK_RUN * BK_N  # -7.70: top landing starts
BK_STREET_X = -8.50                 # the street door
SPOT_POS = Vector((0.0, -1.55, 2.93))
SPOT_AIM = Vector((0.0, 0.06, 1.10))
SPOT_COLOR = "#eef2ff"             # 5600K against a slightly warm-balanced world reads cold white
IRIS_OPEN = 25.0                    # spot_size in degrees, before the iris starts to close
DOOR = Vector((2.35, -9.8, 0.0))
STRANGER_SPOT = Vector((2.45, -9.5, 0.0))

_SEED = 20


def _m(name, color, rough=0.7, metal=0.0, spec=0.5):
    return bpy.data.materials.get(name) or C.mat(name, color, rough, metal, spec=spec)


def _hide_from_camera(o):
    o.visible_camera = False


# ---------------------------------------------------------------- architecture
def _room(col):
    house_floor = K.plaster("lh_floor", "#1f1f20", "#151516", scale=0.6, rough=0.6, grime=0.4)
    K.plane("LH_HouseFloor", (9.2, 11.25), (0, -4.175, 0), house_floor, col)
    stage_mat = _m("lh_stage", "#3a3734", 0.33, spec=0.5)
    K.box("LH_Stage", (6.7, 2.75, STAGE_Z), (-1.25, 0.075, STAGE_Z / 2), stage_mat, col, bevel=0.01)
    skirt = K.velvet("lh_skirt", "#0b0b0c", 0.3)
    K.box("LH_StageSkirt", (4.2, 0.02, STAGE_Z - 0.02), (0.0, -1.31, STAGE_Z / 2), skirt, col)
    # taped X on the centre mark (white gaffer tape)
    tape = _m("lh_tape", "#d9d9d4", 0.8)
    for a in (45, -45):
        K.box(f"LH_MarkTape{a}", (0.16, 0.025, 0.002), (MARK.x, MARK.y - 0.02, STAGE_Z + 0.001), tape, col,
              rot=(0, 0, math.radians(a)))
    # brick back wall
    br = K.brick("lh_brick", "#5c3a30", "#47423d", scale=(17, 8), rough=0.9)
    K.plane("LH_BrickWall", (9.2, CEIL), (0, 1.45, CEIL / 2), br, col, rot=(math.radians(90), 0, 0))
    # other walls: dark painted plaster
    wall = K.plaster("lh_wall", "#23221f", "#161514", scale=0.8, rough=0.85, grime=0.35)
    # left wall with the wing doorway (y BK_Y0..BK_Y1, up to 2.4) into the backstage corridor
    def wall_l(name, y0, y1, z0, z1):
        K.plane(name, (y1 - y0, z1 - z0), (-4.6, (y0 + y1) / 2, (z0 + z1) / 2), wall, col, rot=(math.radians(90), 0, math.radians(90)))
    wall_l("LH_WallL", -9.8, BK_Y0, 0.0, CEIL)
    wall_l("LH_WallL2", BK_Y1, 1.45, 0.0, CEIL)
    wall_l("LH_WallL3", BK_Y0, BK_Y1, 2.4, CEIL)
    wall_l("LH_WallL4", BK_Y0, BK_Y1, 0.0, STAGE_Z)
    K.plane("LH_WallR", (11.25, CEIL), (4.6, -4.175, CEIL / 2), wall, col, rot=(math.radians(90), 0, math.radians(-90)))
    back = K.plaster("lh_backwall", "#262421", "#191816", scale=0.8, rough=0.85, grime=0.3)
    # back wall with a door opening at DOOR (0.9 x 2.05)
    dw, dh = 0.92, 2.06
    x0, x1 = DOOR.x - dw / 2, DOOR.x + dw / 2
    K.box("LH_BackWallA", (x0 + 4.6, 0.1, CEIL), ((x0 - 4.6) / 2, -9.85, CEIL / 2), back, col)
    K.box("LH_BackWallB", (4.6 - x1, 0.1, CEIL), ((x1 + 4.6) / 2, -9.85, CEIL / 2), back, col)
    K.box("LH_BackWallC", (dw, 0.1, CEIL - dh), (DOOR.x, -9.85, dh + (CEIL - dh) / 2), back, col)
    # ceiling
    ceil = K.plaster("lh_ceiling", "#1c1c1d", "#121213", scale=0.7, rough=0.9, grime=0.3)
    K.plane("LH_Ceiling", (9.2, 11.25), (0, -4.175, CEIL), ceil, col, rot=(math.radians(180), 0, 0))
    # wing masking: black drape legs (downstage and upstage of the entrance gap)
    drape = _m("lh_drape", "#070708", 0.95, spec=0.15)
    K.box("LH_DrapeDown", (0.04, 0.6, CEIL - STAGE_Z), (-2.07, -1.0, STAGE_Z + (CEIL - STAGE_Z) / 2), drape, col)
    K.box("LH_DrapeUp", (0.04, 0.32, CEIL - STAGE_Z), (-2.07, 1.29, STAGE_Z + (CEIL - STAGE_Z) / 2), drape, col)
    # wing back wall (stage-left side of the wing, rough black paint) and a wing work door, closed
    jm = _m("lh_doorframe2", "#2a2a2c", 0.5, 0.3)
    K.box("LH_WingJambA", (0.12, 0.05, 2.1), (-4.6, BK_Y0 - 0.025, STAGE_Z + 1.05), jm, col)
    K.box("LH_WingJambB", (0.12, 0.05, 2.1), (-4.6, BK_Y1 + 0.025, STAGE_Z + 1.05), jm, col)
    K.box("LH_WingHead", (0.12, BK_Y1 - BK_Y0 + 0.1, 0.05), (-4.6, (BK_Y0 + BK_Y1) / 2, 2.42), jm, col)
    # door at the back of the house: frame, leaf ajar, cold corridor light behind it
    frame = _m("lh_doorframe", "#2e2e30", 0.5, 0.3)
    K.box("LH_DoorJambL", (0.06, 0.14, dh), (x0 - 0.03, -9.84, dh / 2), frame, col)
    K.box("LH_DoorJambR", (0.06, 0.14, dh), (x1 + 0.03, -9.84, dh / 2), frame, col)
    K.box("LH_DoorHead", (dw + 0.12, 0.14, 0.06), (DOOR.x, -9.84, dh + 0.03), frame, col)
    leaf = K.box("LH_DoorLeaf", (dw - 0.02, 0.045, dh - 0.02), (0, 0, 0), _m("lh_doorleaf", "#202326", 0.45, 0.4), col)
    leaf.data.transform(Matrix.Translation(((dw - 0.02) / 2, 0, (dh - 0.02) / 2)))
    leaf.location = (x0 + 0.01, -9.86, 0.0)
    leaf.rotation_euler = (0, 0, math.radians(-72))   # ajar, swung out into the corridor
    corridor = C.emissive("lh_corridor", "#9fb2cc", 0.3)
    K.plane("LH_CorridorGlow", (2.2, 2.6), (DOOR.x, -10.9, 1.3), corridor, col, rot=(math.radians(90), 0, 0))
    K.box("LH_CorridorFloor", (2.2, 1.2, 0.02), (DOOR.x, -10.45, -0.01), _m("lh_corrfloor", "#56595c", 0.5), col)
    K.box("LH_CorridorWallL", (0.05, 1.2, 2.6), (DOOR.x - 1.1, -10.45, 1.3), _m("lh_corrwall", "#7d8288", 0.8), col)
    K.box("LH_CorridorWallR", (0.05, 1.2, 2.6), (DOOR.x + 1.1, -10.45, 1.3), _m("lh_corrwall", "#7d8288", 0.8), col)
    l = C.area_light("LH_CorridorLight", (DOOR.x, -10.5, 2.4), (DOOR.x, -8.6, 0.9), 90, "#cfdcf0", 0.8)
    l.data.volume_factor = 0.1
    # a tiny green exit-box above the door (no text: a plain glowing block)
    K.box("LH_ExitBox", (0.3, 0.06, 0.13), (DOOR.x, -9.78, dh + 0.22), C.emissive("lh_exit", "#2fd07a", 3.0), col)


def _pipe(name, a, b, r, mat, col):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = K.cyl(name, r, d.length, (a + b) / 2, mat, col, verts=16)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def _ceiling_services(col):
    galv = K.metal("lh_galv", "#6f7378", 0.55)
    dark = _m("lh_pipe", "#2a2b2d", 0.5, 0.6)
    rust = _m("lh_pipe2", "#3b3631", 0.6, 0.4)
    # a big rectangular duct along the room on the left, a round duct on the right
    K.box("LH_Duct", (0.62, 11.2, 0.38), (-2.9, -4.2, CEIL - 0.24), galv, col, bevel=0.01)
    _pipe("LH_RoundDuct", (3.1, 1.4, CEIL - 0.3), (3.1, -9.7, CEIL - 0.3), 0.2, galv, col)
    # pipes across the stage and the house (along X), two along Y
    for i, (y, z, r, m) in enumerate(((1.1, 2.80, 0.05, dark), (0.35, 2.86, 0.035, rust), (-1.55, 2.84, 0.03, dark),
                                      (-3.4, 2.78, 0.045, rust), (-6.1, 2.82, 0.04, dark), (-8.4, 2.80, 0.05, dark))):
        _pipe(f"LH_PipeX{i}", (-4.58, y, z), (4.58, y, z), r, m, col)
    for i, (x, z, r) in enumerate(((-1.25, 2.9, 0.025), (1.6, 2.88, 0.03), (0.4, 2.93, 0.018))):
        _pipe(f"LH_PipeY{i}", (x, 1.42, z), (x, -9.75, z), r, dark, col)
    # cable tray over the house
    K.box("LH_Tray", (0.3, 8.0, 0.05), (1.0, -5.5, CEIL - 0.12), dark, col)


def _string_lights(col, strength=5.0):
    """Catenary strings of small warm bulbs: along the brick wall and zig-zag over the house."""
    bulb = C.emissive("lh_bulb", "#ffb36b", strength)
    wire = _m("lh_wire", "#0d0d0d", 0.5)
    spans = [((-2.0, 1.40, 2.62), (2.1, 1.40, 2.62), 0.20, 14),
             ((-4.4, -1.6, 2.74), (4.4, -2.6, 2.74), 0.28, 22),
             ((-4.4, -3.6, 2.74), (4.4, -4.8, 2.74), 0.30, 22),
             ((-4.4, -6.0, 2.74), (4.4, -7.0, 2.74), 0.30, 22),
             ((-4.4, -8.2, 2.74), (4.4, -9.2, 2.74), 0.26, 22)]
    bulbs = []
    for si, (a, b, sag, n) in enumerate(spans):
        a, b = Vector(a), Vector(b)
        pts = []
        for i in range(n + 1):
            u = i / n
            p = a.lerp(b, u)
            p.z -= sag * 4 * u * (1 - u)
            pts.append(p)
        cu = bpy.data.curves.new(f"LH_StringWire{si}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.003
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        wo = bpy.data.objects.new(f"LH_StringWire{si}", cu)
        col.objects.link(wo)
        wo.data.materials.append(wire)
        for i, p in enumerate(pts[1:-1]):
            s = K.sphere(f"LH_Bulb{si}_{i}", 0.02, (p.x, p.y, p.z - 0.035), bulb, col, seg=10)
            s.visible_shadow = False
            bulbs.append(s)
    return bulbs, bulb


def _work_lights(col):
    """Ceiling fluorescent fixtures (the work lights). Returns (tube objects, area lights, emission nodes)."""
    tubes, lights = [], []
    housing = _m("lh_fixture", "#3a3c3c", 0.6, 0.3)
    for i, (x, y) in enumerate(((-1.0, 0.2), (1.2, 0.2), (-2.6, -3.0), (0.6, -3.0), (2.8, -3.6), (-1.8, -6.4),
                                (1.4, -6.6), (0.0, -8.8))):
        K.box(f"LH_WorkFix{i}", (1.3, 0.16, 0.05), (x, y, CEIL - 0.04), housing, col)
        t = K.tube_light(f"LH_WorkTube{i}", 1.2, (x, y, CEIL - 0.085), "#d6efc0", 0.0, col=col, light_energy=1.0)
        tubes.append(t)
        lights.append(bpy.data.objects[f"LH_WorkTube{i}_L"])
    return tubes, lights


# ---------------------------------------------------------------- backstage: corridor, stairs, street door
def _backstage(col, state):
    """Wing doorway (left wall, x=-4.6) -> 0.6 m corridor -> 13 steps up toward -X -> top landing -> the
    street door, open, a blue slab of rainy night beyond. Seen only in N02 (looking -X from the wing)."""
    conc = K.plaster("bk_concrete", "#3a3a37", "#2a2a28", scale=1.2, rough=0.8, grime=0.4)
    wallm = K.plaster("bk_wall", "#4a4c48", "#33352f", scale=1.0, rough=0.85, grime=0.45)
    nose = _m("bk_nosing", "#6d7072", 0.4, 0.6)
    y0, y1 = BK_Y0, BK_Y1
    yc, w = (y0 + y1) / 2, (y1 - y0)
    # corridor floor (stage level) and the stair flight
    K.box("BK_Floor", (BK_DOOR_X - BK_STAIR_X, w, 0.04), ((BK_DOOR_X + BK_STAIR_X) / 2, yc, STAGE_Z - 0.02), conc, col)
    for i in range(BK_N):
        x_front = BK_STAIR_X - i * BK_RUN
        ztop = STAGE_Z + (i + 1) * BK_RISE
        K.box(f"BK_Step{i:02d}", (BK_RUN, w, ztop - STAGE_Z + 0.02), (x_front - BK_RUN / 2, yc, (ztop + STAGE_Z) / 2 - 0.01), conc, col)
        K.box(f"BK_Nose{i:02d}", (0.03, w, 0.012), (x_front - 0.015, yc, ztop - 0.006), nose, col)
    K.box("BK_TopLanding", (BK_TOP_X - BK_STREET_X, w, 0.2), ((BK_TOP_X + BK_STREET_X) / 2, yc, BK_TOP_Z - 0.1), conc, col)
    # side walls of the corridor + stairwell, and the sloped soffit
    x_end = BK_STREET_X - 0.05
    for name, y in (("BK_WallS", y0 - 0.05), ("BK_WallN", y1 + 0.05)):
        K.box(name, (BK_DOOR_X - x_end, 0.1, 6.0), ((BK_DOOR_X + x_end) / 2, y, 3.0), wallm, col)
    K.box("BK_CorrCeil", (BK_DOOR_X - BK_STAIR_X + 0.4, w + 0.2, 0.1), ((BK_DOOR_X + BK_STAIR_X) / 2 - 0.2, yc, 2.45), wallm, col)
    soff = K.box("BK_Soffit", (math.hypot(BK_N * BK_RUN, BK_N * BK_RISE) + 0.3, w + 0.2, 0.1), (0, 0, 0), wallm, col)
    ang = math.atan2(BK_N * BK_RISE, BK_N * BK_RUN)
    soff.rotation_euler = (0, ang, 0)          # rises toward -X
    soff.location = ((BK_STAIR_X + BK_TOP_X) / 2 - 0.1, yc, (2.45 + BK_TOP_Z + 2.25) / 2 + 0.05)
    K.box("BK_TopCeil", (BK_TOP_X - x_end, w + 0.2, 0.1), ((BK_TOP_X + x_end) / 2, yc, BK_TOP_Z + 2.3), wallm, col)
    # handrail on the north wall
    rail = _m("bk_rail", "#565a5e", 0.35, 0.8)
    _pipe("BK_Rail", (BK_STAIR_X + 0.1, y1 - 0.04, STAGE_Z + 0.9), (BK_TOP_X, y1 - 0.04, BK_TOP_Z + 0.9), 0.02, rail, col)
    # the street door: frame + leaf swung open outward; beyond it a blue slab of night and rain
    fr = _m("bk_doorframe", "#2b2d30", 0.45, 0.4)
    dz0, dz1 = BK_TOP_Z, BK_TOP_Z + 2.05
    K.box("BK_DoorWallS", (0.12, 0.12, 6.0), (BK_STREET_X, y0 + 0.02, 3.0), fr, col)
    K.box("BK_DoorWallN", (0.12, 0.12, 6.0), (BK_STREET_X, y1 - 0.02, 3.0), fr, col)
    K.box("BK_DoorWallTop", (0.15, w + 0.2, 6.0 - dz1), (BK_STREET_X, yc, (dz1 + 6.0) / 2), wallm, col)
    leaf = K.box("BK_DoorLeaf", (0.045, w - 0.12, dz1 - dz0 - 0.03), (0, 0, 0), _m("bk_doorleaf", "#2f3a46", 0.4, 0.5), col)
    leaf.data.transform(Matrix.Translation((0, -(w - 0.12) / 2, (dz1 - dz0) / 2)))
    leaf.location = (BK_STREET_X - 0.06, y1 - 0.08, dz0 + 0.01)
    leaf.rotation_euler = (0, 0, math.radians(-118))     # swung out into the street
    sky = C.emissive("bk_street_blue", "#3e6aa8", 1.6)
    K.plane("BK_StreetSlab", (4.0, 4.0), (BK_STREET_X - 1.6, yc, dz0 + 1.6), sky, col, rot=(math.radians(90), 0, math.radians(90)))
    K.box("BK_StreetGround", (1.6, 3.0, 0.05), (BK_STREET_X - 0.8, yc, dz0 - 0.03), K.wet_ground("bk_wet", "#1b1f26", 2.0, 0.5), col)
    rn = K.rain("BK_Rain", (BK_STREET_X - 1.5, yc - 1.4, dz0), (BK_STREET_X - 0.15, yc + 1.4, dz0 + 3.2), count=900,
                speed=8.5, length=0.3, color="#bcd2f0", strength=1.4, seed=21, col=col)
    blue = C.area_light("BK_StreetLight", (BK_STREET_X - 0.3, yc, dz0 + 1.9), (BK_STAIR_X, yc, STAGE_Z + 0.6), 260, "#6f9ad8", 1.2)
    blue.data.size_y = 1.8
    blue.data.volume_factor = 0.0
    # one bare tube over the corridor (a work light: on in "work"; a dim bulb otherwise)
    on = state == "work"
    K.tube_light("BK_CorrTube", 0.9, (BK_STAIR_X + 0.3, yc, 2.36), "#d6efc0" if on else "#5c605a", 9.0 if on else 0.0,
                 rot=(math.radians(90), 0, 0), col=col, light_energy=55.0 if on else 0.0)


# ---------------------------------------------------------------- furniture
def _table(name, loc, col, top_mat, metal):
    x, y = loc
    K.cyl(name + "_top", 0.31, 0.03, (x, y, 0.735), top_mat, col, verts=28, bevel=0.005)
    K.cyl(name + "_leg", 0.025, 0.72, (x, y, 0.36), metal, col, verts=10)
    K.cyl(name + "_base", 0.2, 0.02, (x, y, 0.01), metal, col, verts=20)


def _stool(name, loc, col, mat, h=0.46, z0=0.0):
    x, y = loc
    K.cyl(name + "_seat", 0.17, 0.04, (x, y, z0 + h - 0.02), mat, col, verts=20)
    K.cyl(name + "_leg", 0.02, h - 0.04, (x, y, z0 + (h - 0.04) / 2), mat, col, verts=8)


PIANO_POS = Vector((2.12, -1.98, 0.0))     # pianist's stool on the house floor at the stage's front-right corner
PIANO_ROT = -128.0                         # he faces the singer (rot_deg convention: 0 faces -Y)


def _keyboard(col):
    """A stage piano on an X-stand in front of the pianist (house floor, stage-right front corner)."""
    blk = _m("lh_kbd", "#121214", 0.35, 0.1)
    keys = _m("lh_keys", "#cfcfc8", 0.5)
    root = bpy.data.objects.new("LH_KeyboardRig", None)
    col.objects.link(root)
    parts = [K.box("LH_Keyboard", (1.32, 0.36, 0.13), (0, -0.55, 0.86), blk, col, bevel=0.01),
             K.box("LH_Keys", (1.22, 0.15, 0.02), (0, -0.45, 0.93), keys, col)]
    for s in (-1, 1):
        for d in (-1, 1):
            parts.append(_pipe(f"LH_KbdStand{s}{d}", (0.45 * s, -0.55 + 0.16 * d, 0), (0.45 * s, -0.55 - 0.16 * d, 0.8), 0.012, blk, col))
    for o in parts:
        o.parent = root
    root.location = PIANO_POS
    root.rotation_euler = (0, 0, math.radians(PIANO_ROT))
    return PIANO_POS


def _cello(col, loc, rot_deg):
    """Cello between the knees of a seated crowd figure at loc facing rot_deg."""
    wood = _m("lh_cello", "#3a2216", 0.45)
    blk = _m("lh_celloblk", "#0e0c0b", 0.4)
    root = bpy.data.objects.new("LH_Cello", None)
    col.objects.link(root)
    body = K.sphere("LH_CelloBody", 0.5, (0, 0, 0), wood, col, seg=20)
    body.scale = (0.42, 0.13, 0.75)
    body.location = (0, -0.38, 0.6)
    body.rotation_euler = (math.radians(-14), 0, 0)
    neck = K.box("LH_CelloNeck", (0.05, 0.03, 0.55), (0, -0.36, 1.13), blk, col)
    neck.rotation_euler = (math.radians(-14), 0, 0)
    pin = K.cyl("LH_CelloPin", 0.006, 0.3, (0, -0.48, 0.12), blk, col, verts=6)
    bow = K.cyl("LH_CelloBow", 0.005, 0.7, (0.05, -0.55, 0.62), blk, col, verts=6, rot=(0, math.radians(80), math.radians(-10)))
    for o in (body, neck, pin, bow):
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    return root


def _crate(col):
    wood = K.wood("lh_crate", "#4a3a2c", "#2c2219", scale=3.0, rough=0.8)
    x, y, z = CRATE_POS
    K.box("LH_Crate", (0.52, 0.44, 0.45), (x, y, z + 0.225), wood, col, bevel=0.008, rot=(0, 0, math.radians(12)))
    K.box("LH_Crate2", (0.48, 0.4, CRATE_H - 0.45), (x + 0.01, y - 0.01, z + 0.45 + (CRATE_H - 0.45) / 2), wood, col,
          bevel=0.008, rot=(0, 0, math.radians(7)))
    # a flight case and coiled cables further back in the wing
    case = _m("lh_case", "#151515", 0.45, 0.2)
    K.box("LH_FlightCase", (0.6, 0.5, 0.75), (-3.3, 1.05, STAGE_Z + 0.375), case, col, bevel=0.01)
    K.box("LH_Amp", (0.45, 0.3, 0.45), (-4.15, 0.95, STAGE_Z + 0.225), case, col, bevel=0.01)
    return Vector((x, y, z + CRATE_H))


# ---------------------------------------------------------------- people
# (variant, seat-relative phone point in the figure's local frame (figure faces -Y))
PHONE_PT = {"desk_0": (-0.03, -0.50, 0.66), "desk_1": (-0.04, -0.62, 0.75), "desk_2": (-0.03, -0.50, 0.66),
            "desk_3": (-0.04, -0.58, 0.75), "sit_0": (-0.05, -0.38, 0.62), "sit_1": (-0.06, -0.48, 0.71),
            "sit_2": (-0.05, -0.38, 0.63), "sit_3": (-0.06, -0.45, 0.71)}
HEAD_PT = {"desk_0": (0, -0.22, 0.98), "desk_1": (0, -0.28, 1.12), "desk_2": (0, -0.2, 0.97), "desk_3": (0, -0.27, 1.1),
           "sit_0": (0, -0.04, 1.05), "sit_1": (0, -0.04, 1.22), "sit_2": (0, -0.05, 1.04), "sit_3": (0, -0.03, 1.2)}

# tables (x, y) and people at them: (variant, dx, dy, facing rot_deg, phone?) ; rot 180 = facing the stage
HOUSE = [
    ((-2.7, -2.55), [("desk_1", 0.0, -0.45, 180, True), ("sit_2", 0.45, 0.05, 110, False)]),
    ((0.35, -2.75), [("desk_0", -0.25, -0.42, 200, True), ("desk_3", 0.3, -0.4, 165, True)]),
    ((2.85, -2.5), [("sit_1", 0.0, -0.45, 185, True)]),
    ((-3.4, -4.4), [("desk_2", 0.1, -0.45, 175, True), ("sit_3", -0.45, 0.0, 250, False)]),
    ((-1.05, -4.55), [("desk_1", 0.0, -0.45, 180, True)]),
    ((1.55, -4.4), [("sit_0", -0.43, 0.0, 270, False), ("sit_1", 0.43, 0.0, 90, False)]),   # the couple talking (COUPLE)
    ((3.65, -4.6), [("desk_3", 0.0, -0.45, 190, True)]),
    ((-2.3, -6.35), [("desk_0", 0.0, -0.45, 180, True), ("desk_1", 0.42, 0.1, 120, True)]),
    ((0.45, -6.5), [("sit_3", 0.0, -0.45, 175, True), ("desk_2", -0.42, 0.05, 240, True)]),
    ((2.9, -6.6), [("desk_1", 0.0, -0.45, 185, True)]),
    ((-3.2, -8.2), [("sit_2", 0.0, -0.45, 180, True), ("desk_3", 0.43, 0.0, 100, True)]),
    ((-0.55, -8.4), [("desk_0", 0.0, -0.45, 170, True)]),
]
# who stays for S37 (late): indices into the flattened list
LATE_KEEP = {0, 3, 6, 9, 11, 13, 16, 17, 19}


def _audience(col, state, pool):
    top = K.wood("lh_tabletop", "#2b1f17", "#1a120c", scale=6, rough=0.5)
    metal = _m("lh_tablemetal", "#1b1b1c", 0.4, 0.7)
    stool_m = _m("lh_stool", "#141414", 0.5, 0.3)
    people, phones = [], []
    k = 0
    for ti, ((tx, ty), seats) in enumerate(HOUSE):
        _table(f"LH_Table{ti}", (tx, ty), col, top, metal)
        for si, (var, dx, dy, rot, has_phone) in enumerate(seats):
            k += 1
            idx = k - 1
            sx, sy = tx + dx, ty + dy
            _stool(f"LH_Stool{ti}_{si}", (sx, sy), col, stool_m)
            if state == "late" and idx not in LATE_KEEP:
                continue
            src = pool["crowd_" + var]
            o = crowd.place(src, f"LH_Aud{ti}_{si}", (sx, sy, 0.0), rot, col=col)
            o["aud_var"] = var
            people.append(o)
            if has_phone:
                ph = _phone_in_hands(col, o, var, f"LH_Phone{ti}_{si}", seed=ti * 7 + si)
                phones.append(ph)
    # the couple talking: a phone face-up on their table lights both faces from below
    cp = P.phone("LH_CouplePhone", screen_color="#a9cdfc", screen_strength=10.0, col=col)
    cp.location = (1.55, -4.42, 0.755)
    cp.rotation_euler = (0, 0, math.radians(20))
    l = bpy.data.lights.new("LH_CouplePhone_L", "POINT")
    l.energy = 9.0
    l.color = C.srgb("#9cc0ff")[:3]
    l.shadow_soft_size = 0.05
    l.volume_factor = 0.0
    lo = bpy.data.objects.new("LH_CouplePhone_L", l)
    col.objects.link(lo)
    lo.location = (1.55, -4.42, 0.8)
    return people, phones


def _phone_in_hands(col, person, var, name, seed=0, strength=12.0, light=12.0):
    rnd = random.Random(seed)
    ph = P.phone(name, screen_color=rnd.choice(["#9fc4ff", "#a9cdfc", "#8fb8ff", "#b5d2ff"]), screen_strength=strength, col=col)
    loc = Vector(PHONE_PT[var])
    head = Vector(HEAD_PT[var])
    d = (head - loc).normalized()
    # screen (+Z) toward the face
    q = Vector((0, 0, 1)).rotation_difference(d)
    ph.parent = person
    ph.location = loc
    ph.rotation_mode = "QUATERNION"
    ph.rotation_quaternion = q @ Quaternion((0, 0, 1), math.radians(rnd.uniform(-20, 20)))
    l = bpy.data.lights.new(name + "_L", "SPOT")
    l.spot_size = math.radians(40)
    l.spot_blend = 0.5
    l.shadow_soft_size = 0.04
    l.energy = light * rnd.uniform(0.8, 1.2)
    l.color = C.srgb("#9cc0ff")[:3]
    l.volume_factor = 0.0
    lo = bpy.data.objects.new(name + "_L", l)
    col.objects.link(lo)
    lo.parent = person
    lo.location = loc + d * 0.02
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d)
    ph["light"] = lo.name
    return ph


def _sway(obj, amp_deg=0.8, period=5.0, seed=1):
    """Gentle deterministic life on a static silhouette: noise on its Z/X rotation."""
    obj.keyframe_insert("rotation_euler", frame=1)
    for fc in A._fcurves(obj.animation_data.action):
        if fc.data_path == "rotation_euler" and fc.array_index in (0, 2):
            m = fc.modifiers.new("NOISE")
            m.scale = 24 * period / 4
            m.strength = math.radians(amp_deg) * (0.5 if fc.array_index == 0 else 1.0)
            m.phase = seed * 3.1 + fc.array_index * 7.3


def _musicians(col, state, pool):
    out = {}
    stool_m = _m("lh_stool", "#141414", 0.5, 0.3)
    kb = _keyboard(col)
    _stool("LH_PianoStool", (PIANO_POS.x, PIANO_POS.y), col, stool_m, h=0.5)
    if state != "late":
        out["pianist"] = crowd.place(pool["crowd_desk_1"], "LH_Pianist", PIANO_POS, PIANO_ROT, col=col)
    else:
        out["pianist"] = crowd.place(pool["crowd_stand_1"], "LH_Pianist", PIANO_POS + Vector((0.35, 0.1, 0)), PIANO_ROT + 30, col=col)
        gb = K.box("LH_GigBag", (1.25, 0.3, 0.1), (0, 0, 0), _m("lh_gigbag", "#0f1012", 0.8), col, bevel=0.03)
        gb.parent = bpy.data.objects["LH_KeyboardRig"]
        gb.location = (0, -0.55, 1.0)
    # cellist on the stage, stage right, facing the singer's front
    _stool("LH_CelloStool", (1.45, 0.55), col, stool_m, h=0.48, z0=STAGE_Z)
    if state != "late":
        out["cellist"] = crowd.place(pool["crowd_sit_3"], "LH_Cellist", (1.45, 0.55, STAGE_Z), -62, col=col)
        _cello(col, Vector((1.45, 0.55, STAGE_Z)), -62)
    else:
        case = K.box("LH_CelloCase", (0.45, 0.28, 1.3), (1.8, 1.15, STAGE_Z + 0.66), _m("lh_cellocase", "#101114", 0.5), col, bevel=0.06)
        case.rotation_euler = (math.radians(-8), 0, math.radians(20))
    # cold rim on the musicians from upstage (motivated by the spot's spill off the brick)
    rim = C.area_light("LH_MusRim", (2.4, 0.6, 2.6), (1.8, -1.0, 1.0), 30, "#d8e2ff", 0.6)
    rim.data.volume_factor = 0.05
    out["keyboard"] = kb
    return out


# ---------------------------------------------------------------- MPFB extras (host, stranger)
def extra_human(name, kind, loc=(0, 0, 0), rot_deg=0.0):
    """A rigged MPFB human built at run time (0.5 s). kind: 'host' (male, dark clothes, backlit silhouette
    only) or 'stranger' (the woman at the back: permed curly bob and a grey cardigan, like the mother's
    silhouette, but a different, younger face with glasses). Returns the armature."""
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    hi = HumanService._create_default_human_info_dict()
    hi["name"] = name
    if kind == "host":
        hi["phenotype"].update({"gender": 1.0, "age": 0.55, "weight": 0.55, "height": 0.55, "muscle": 0.5})
        hi["phenotype"]["race"] = {"asian": 0.9, "caucasian": 0.08, "african": 0.02}
        hi.update({"eyes": "low-poly.mhclo", "eyebrows": "eyebrow002.mhclo", "hair": "short04.mhclo"})
        hi["clothes"] = ["male_casualsuit04.mhclo", "shoes03.mhclo"]
        hi["skin_mhmat"] = "middleage_asian_male.mhmat"
    else:
        hi["phenotype"].update({"gender": 0.0, "age": 0.52, "weight": 0.62, "height": 0.3, "muscle": 0.4})
        hi["phenotype"]["race"] = {"asian": 0.8, "caucasian": 0.15, "african": 0.05}
        hi["targets"] = [{"target": "head-square", "value": 0.5}, {"target": "chin-width-incr", "value": 0.4},
                         {"target": "nose-scale-horiz-incr", "value": 0.3}, {"target": "mouth-scale-horiz-incr", "value": 0.25},
                         {"target": "l-eye-scale-decr", "value": 0.3}, {"target": "r-eye-scale-decr", "value": 0.3}]
        hi.update({"eyes": "high-poly.mhclo", "eyebrows": "eyebrow004.mhclo", "hair": "elvs_inverted_curlybob1.mhclo"})
        hi["clothes"] = ["female_casualsuit02.mhclo", "f_cardigan_long_open_front.mhclo", "shoes02.mhclo"]
        hi["skin_mhmat"] = "middleage_asian_female.mhmat"
    hi["rig"] = "game_engine"
    hi["skin_material_type"] = "MAKESKIN"
    st = HumanService.get_default_deserialization_settings()
    st["subdiv_levels"] = 0
    try:
        body = HumanService.deserialize_from_dict(hi, st)
    except Exception:
        hi["targets"] = []
        body = HumanService.deserialize_from_dict(hi, st)
    arm = body.parent
    arm.name = name
    kids = [o for o in bpy.data.objects if o.parent == arm]
    cloth_dark = _m(f"{name}_cloth", "#1d1f23" if kind == "host" else "#2c2e33", 0.85)
    cardigan = _m(f"{name}_cardigan", "#5f5c58", 0.9)
    hair = _m(f"{name}_hair", "#0d0b0a", 0.55)
    for o in kids:
        if o.type != "MESH":
            continue
        n = o.name.lower()
        if "cardigan" in n:
            o.data.materials.clear(); o.data.materials.append(cardigan)
        elif "suit" in n or "shoes" in n:
            o.data.materials.clear(); o.data.materials.append(cloth_dark)
        elif "curly" in n or "short04" in n or "eyebrow" in n:
            for sl in o.material_slots:
                if sl.material:
                    C_tint(sl.material)
    if kind == "host":
        skin = _m(f"{name}_skin", "#3b2f29", 0.6)
        for o in kids:
            if o.type == "MESH" and (o.name == name or o.name.endswith(".body") or o is body):
                o.data.materials.clear(); o.data.materials.append(skin)
    if kind == "stranger":
        _glasses(arm, name)
    arm.location = loc
    arm.rotation_euler = (0, 0, math.radians(rot_deg))
    A.reset_pose(arm)
    return arm


def C_tint(mat):
    """Darken an MPFB hair material to near-black, keeping its alpha cards."""
    if not mat.use_nodes:
        return
    nt = mat.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            src = n.inputs["Base Color"]
            if src.is_linked:
                lk = src.links[0]
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 1.0
                mix.inputs[7].default_value = C.srgb("#2a2826")
                nt.links.new(lk.from_socket, mix.inputs[6])
                nt.links.new(mix.outputs[2], src)
            else:
                src.default_value = C.srgb("#141210")


def _glasses(arm, name):
    """Plain dark-rimmed glasses parented to the head bone (they make the lit face unmistakably not mother's)."""
    bpy.context.view_layer.update()
    head = arm.pose.bones["head"]
    Mh = arm.matrix_world @ head.matrix
    rim = _m(name + "_glassrim", "#111111", 0.35, 0.2)
    lens = K.glass(name + "_lens", "#dfe8ee", 0.05, 0.12)
    parts = []
    # head-bone space: +Y up the head, +Z toward the face; eyes are ~0.034 up, 0.075 forward
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.021, minor_radius=0.0022, major_segments=24, minor_segments=6)
        t = bpy.context.active_object
        t.name = f"{name}_GlassRim{s}"
        t.scale = (1.15, 0.85, 1.0)
        t.data.materials.append(rim)
        t.matrix_world = Mh @ Matrix.Translation((0.031 * s, 0.036, 0.098)) @ Matrix.Rotation(0, 4, "X")
        parts.append(t)
        bpy.ops.mesh.primitive_circle_add(vertices=20, radius=0.021, fill_type="NGON")
        g = bpy.context.active_object
        g.name = f"{name}_GlassLens{s}"
        g.scale = (1.15, 0.85, 1.0)
        g.data.materials.append(lens)
        g.matrix_world = t.matrix_world.copy()
        parts.append(g)
    br = K.box(f"{name}_GlassBridge", (0.016, 0.003, 0.003), (0, 0, 0), rim)
    br.matrix_world = Mh @ Matrix.Translation((0, 0.04, 0.1))
    parts.append(br)
    for s in (-1, 1):
        tm = K.box(f"{name}_GlassTemple{s}", (0.003, 0.003, 0.1), (0, 0, 0), rim)
        tm.matrix_world = Mh @ Matrix.Translation((0.056 * s, 0.038, 0.05))
        parts.append(tm)
    bpy.context.view_layer.update()
    for p in parts:
        mw = p.matrix_world.copy()
        for c in p.users_collection:
            c.objects.unlink(p)
        for c in arm.users_collection:
            c.objects.link(p)
        p.parent = arm
        p.parent_type = "BONE"
        p.parent_bone = "head"
        p.matrix_world = mw
    return parts


# ---------------------------------------------------------------- the spot and its iris
def _spot(col):
    housing = _m("lh_spothousing", "#101010", 0.4, 0.3)
    d = (SPOT_AIM - SPOT_POS).normalized()
    body = K.cyl("LH_SpotBody", 0.09, 0.34, SPOT_POS - d * 0.12, housing, col, verts=20)
    body.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    lensm = C.emissive("lh_spotlens", "#f4f7ff", 30.0)
    lens = K.cyl("LH_SpotLens", 0.07, 0.005, SPOT_POS + d * 0.05, lensm, col, verts=20)
    lens.rotation_euler = body.rotation_euler
    yoke = _m("lh_yoke", "#1a1a1a", 0.5, 0.4)
    K.box("LH_SpotClamp", (0.05, 0.05, 0.12), (SPOT_POS.x, SPOT_POS.y, CEIL - 0.13), yoke, col)
    s = C.spot_light("LH_Spot", SPOT_POS + d * 0.06, SPOT_AIM, 650, SPOT_COLOR, angle=IRIS_OPEN, blend=0.06, radius=0.02)
    s.data.volume_factor = 0.1
    # faint halo/spill around the hard beam (a real profile spot leaks a little): lets silhouettes read
    sp = C.spot_light("LH_SpotSpill", SPOT_POS + d * 0.06, SPOT_AIM, 8, SPOT_COLOR, angle=44, blend=1.0, radius=0.1)
    sp.data.volume_factor = 0.0
    return s


def iris(S, spot, keys, aim=None):
    """Key the spot's iris: keys = [(song_t, spot_size_deg), ...]; ease in/out (>= 12 frames apart)."""
    for t, a in keys:
        spot.data.spot_size = math.radians(a)
        spot.data.keyframe_insert("spot_size", frame=S.f(t))
    A.set_interp(spot.data, "BEZIER", "EASE_IN_OUT")


def aim_spot(spot, target):
    """Re-aim the spot (and its visible body) at a world point."""
    C.look_at(spot, target)


# ---------------------------------------------------------------- build
def build(S, state="show", audience=True, musicians=True, string=3.0, uniform=True):
    """Builds the room. Returns env: anchors (Vectors) and handles to lights/objects."""
    sc = S.sc
    C.world(sc, (0.006, 0.007, 0.009), 1.0)
    col = K.collection("Livehouse")
    _room(col)
    _ceiling_services(col)
    bulbs, bulb_mat = _string_lights(col, strength=string if state != "work" else string * 0.7)
    tubes, work = _work_lights(col)
    crate_top = _crate(col)
    _backstage(col, state)
    spot = _spot(col)
    pool = crowd.append()
    env = {"col": col, "spot": spot, "mark": MARK.copy(), "her_mark": HER_MARK.copy(), "mic_base": MIC_BASE.copy(),
           "wing_arg": WING_ARG.copy(), "wing_feet": WING_FEET.copy(), "crate_top": crate_top, "door": DOOR.copy(),
           "stranger_spot": STRANGER_SPOT.copy(), "work_lights": work, "work_tubes": tubes, "pool": pool,
           "bulbs": bulbs, "bulb_mat": bulb_mat}
    # weak warm glow from the string lights onto the brick and ceiling (one soft light per string)
    for i, (p, e) in enumerate((((0, 1.2, 2.45), 2.5), ((0, -2.1, 2.55), 5.0), ((0, -4.2, 2.55), 5.0),
                                ((0, -6.5, 2.55), 5.0), ((0, -8.7, 2.55), 4.0))):
        l = C.area_light(f"LH_StringGlow{i}", p, (p[0], p[1], 0), e * 3.0 * string / 4.0, "#ffbf80", 4.0)
        l.data.size_y = 0.4
        l.data.volume_factor = 0.0
    # the bar: a faint cold under-counter strip at the back left (depth cue for the POV)
    K.box("LH_Bar", (2.0, 0.6, 1.05), (-3.55, -8.9, 0.525), _m("lh_bar", "#141416", 0.5), col, bevel=0.01)
    K.box("LH_BarStrip", (1.9, 0.02, 0.02), (-3.55, -8.58, 0.95), C.emissive("lh_barstrip", "#7fa6d8", 2.5), col)
    for i in range(7):
        K.cyl(f"LH_Bottle{i}", 0.035, 0.28, (-4.4 + i * 0.22, -9.6, 1.42), _m("lh_bottle", "#1d2a24", 0.15), col, verts=10)
    K.box("LH_Shelf", (2.0, 0.25, 0.03), (-3.6, -9.62, 1.27), _m("lh_shelf", "#121212", 0.6), col)
    bl = C.area_light("LH_BarGlow", (-3.55, -8.55, 0.9), (-3.55, -8.0, 0.0), 30, "#7fa6d8", 1.6)
    bl.data.volume_factor = 0.0
    if audience:
        people, phones = _audience(col, state, pool)
        for i, p in enumerate(people):
            _sway(p, 0.7, 4.5 + (i % 5) * 0.6, seed=i)
        env["people"], env["phones"] = people, phones
    if musicians:
        env.update(_musicians(col, state, pool))
        for nm in ("pianist", "cellist"):
            if nm in env and state != "late":
                _sway(env[nm], 1.2, 2.2, seed=hash(nm) % 17)
    # cold rim into the wing from the lit stage (her silhouette edge in S21/S37)
    wr = C.area_light("LH_WingRim", (-1.55, -0.5, 1.65), (-2.2, -0.15, 1.15), 30 if state != "late" else 16, "#dbe4ff", 0.5,
                      spread=35)
    wr.data.volume_factor = 0.0
    env["wing_rim"] = wr
    # a low sliver of the same spill that catches her right hand (the fist) at the wing threshold
    hr = C.area_light("LH_WingHandRim", (-1.72, -0.7, 1.02), (-2.29, -0.34, 1.09), 16 if state != "late" else 13, "#dbe4ff", 0.25,
                      spread=28)
    hr.data.volume_factor = 0.0
    env["hand_rim"] = hr
    # a faint cold bounce off the stage floor / house (keeps black from going to zero, not a key)
    amb = C.area_light("LH_HouseAmb", (0, -4.0, 2.9), (0, -4.0, 0), 60 if state != "late" else 25, "#7f9cc8", 6.0)
    amb.data.size_y = 9.0
    amb.data.volume_factor = 0.0
    # work lights: snapped on in "work", otherwise dark tubes
    on = state == "work"
    for t, l in zip(tubes, work):
        l.data.energy = 120.0 if on else 0.0
        l.data.volume_factor = 0.0
        l.hide_render = not on
        em = t.data.materials[0].node_tree.nodes.get("Emission")
        if em:
            em.inputs["Strength"].default_value = 9.0 if on else 0.0
            em.inputs["Color"].default_value = C.srgb("#d6efc0" if on else "#5c605a")
    if on:
        fill = C.area_light("LH_WorkFill", (0, -3.5, 2.85), (0, -3.5, 0), 260, "#d2e8c0", 8.0)
        fill.data.size_y = 10.0
        fill.data.volume_factor = 0.0
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.02, 1)
        spot.data.energy = 650.0
    env["state"] = state
    if uniform:
        env["uniform"] = uniform_on_crate(env)
    return env


# ---------------------------------------------------------------- her: helpers shared by the shots
def mouth(arm):
    """Corrected mouth point for the hy17 rig (lips). A.mouth_world() lands ~7.5 cm higher, at eye level."""
    h = arm.pose.bones["head"]
    return (arm.matrix_world @ h.matrix) @ Vector((0, -0.04, 0.10))


def eyes_center(arm):
    h = arm.pose.bones["head"]
    return (arm.matrix_world @ h.matrix) @ Vector((0, 0.034, 0.08))


def mic(S, col=None, height=None):
    """The mic stand at MIC_BASE, mic pointing at her (+Y), grille just in front of her lips.
    Height from the lips of hy17 standing on HER_MARK in the singing pose (head tilted 4 deg)."""
    h = height or MIC_HEIGHT
    stand = P.mic_stand("LH_Mic", h, col)
    stand.location = MIC_BASE
    stand.rotation_euler = (0, 0, math.radians(180))
    # lib prop leaves a small gap between the pole top and the clip: add a short swivel joint
    blk = bpy.data.materials.get("LH_Mic_black2")
    j = K.cyl("LH_Mic_joint", 0.013, 0.075, (0, 0, h - 0.055), blk, col, verts=12)
    j.parent = stand
    return stand


MIC_HEIGHT = 1.30   # grille centre = STAGE_Z + 1.315: ~4 cm under hy17's lips (1.355 above her feet), 8 cm in front


def grip_points(stand):
    """World points on the pole for the left (upper) and right (lower) hands."""
    base = stand.matrix_world.translation
    h = MIC_HEIGHT
    return Vector((base.x, base.y, base.z + h - 0.20)), Vector((base.x, base.y, base.z + h - 0.34))


def face(arm, f, vals):
    A.set_face(arm, vals, int(round(f)))


MOUTH_KEYS = ["jawOpen", "mouthFunnel", "mouthPucker", "mouthLowerDownLeft", "mouthLowerDownRight",
              "mouthUpperUpLeft", "mouthUpperUpRight", "mouthClose", "mouthPressLeft", "mouthPressRight",
              "mouthRollLower", "mouthRollUpper", "mouthFrownLeft", "mouthFrownRight", "mouthStretchLeft", "mouthStretchRight"]


def _lerp_keys(t, pts):
    """Piecewise smoothstep through [(t, value), ...]."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b:
            u = (t - a) / max(1e-6, b - a)
            u = u * u * (3 - 2 * u)
            return va + (vb - va) * u
    return pts[-1][1]


# emotional curves of vocal passage 2 (song seconds) -> weights
CURVES = {
    "k": [(87.0, 1.0), (90.09, 1.0), (92.0, 0.95), (99.4, 0.82), (104.0, 0.68), (109.0, 0.5), (113.4, 0.32)],
    "fear": [(86.0, 0.25), (90.0, 0.25), (91.0, 0.45), (95.0, 0.55), (100.0, 0.62), (104.0, 0.72), (109.0, 0.85), (118.0, 0.9)],
    "wide": [(90.0, 0.0), (90.6, 0.3), (95.0, 0.25), (100.5, 0.38), (104.0, 0.3), (108.0, 0.25), (110.0, 0.0)],
    "tear": [(108.0, 0.0), (110.5, 0.55), (118.0, 0.8)],
    "down": [(108.5, 0.0), (110.5, 0.55), (114.0, 0.7), (117.5, 0.75)],
    "browtight": [(86.0, 0.25), (90.0, 0.25), (91.0, 0.05)],
}


def sing_passage(arm, S, pad=0.6):
    """Mouth + brows for the whole vocal passage 2 (87.00-118.00), authored once in song time so every shot
    cuts on the same face: full (eyes closed) 87.00-90.09, falter (shrinking) 90.09-113.4, hum 113.4-117.66,
    lips pressed shut from 117.66. Keys only this shot's range (+pad)."""
    t, rms, cent = A.vocal_env()
    db = 20 * np.log10(rms + 1e-6)
    lo, hi = -55.0, np.percentile(db[db > -60], 98)
    ta, tb = S.t0 - 0.5 - pad, S.t1 + 0.5 + pad
    f0, f1 = int(math.floor(S.f(ta))), int(math.ceil(S.f(tb)))
    for f in range(f0, f1 + 1, 2):
        ts = S.t(f)
        i = np.searchsorted(t, ts)
        i0, i1 = max(0, i - 3), min(len(t), i + 3)
        lv = float(np.clip((db[i0:i1].mean() - lo) / (hi - lo), 0, 1) ** 1.3) if i1 > i0 else 0.0
        c = float(np.clip((cent[i0:i1].mean() - 400) / 1600, 0, 1)) if i1 > i0 else 0.0
        fear = _lerp_keys(ts, CURVES["fear"])
        vals = {k: 0.0 for k in MOUTH_KEYS}
        if ts < 86.9 or ts >= 118.05:
            if ts >= 117.66:
                vals.update({"mouthPressLeft": 0.6, "mouthPressRight": 0.6, "mouthRollLower": 0.3, "mouthRollUpper": 0.15})
            else:
                vals.update({"mouthPressLeft": 0.15 + 0.25 * fear, "mouthPressRight": 0.15 + 0.25 * fear, "jawOpen": 0.01})
        elif ts < 113.4:
            k = _lerp_keys(ts, CURVES["k"])
            jaw = k * (0.10 + 0.52 * lv)
            vals.update({"jawOpen": jaw, "mouthFunnel": k * 0.33 * lv * (1 - c),
                         "mouthLowerDownLeft": k * 0.28 * lv * c, "mouthLowerDownRight": k * 0.28 * lv * c,
                         "mouthUpperUpLeft": k * 0.12 * lv, "mouthUpperUpRight": k * 0.12 * lv})
            if ts > 98:
                st = 0.2 * fear * lv
                vals.update({"mouthStretchLeft": st, "mouthStretchRight": st})
        elif ts < 117.66:
            u = (ts - 113.4) / (117.66 - 113.4)
            vals.update({"jawOpen": 0.03 + 0.04 * lv * (1 - u), "mouthClose": 0.05 * lv, "mouthPressLeft": 0.15 + 0.35 * u,
                         "mouthPressRight": 0.15 + 0.35 * u, "mouthPucker": 0.08 * lv})
        else:
            u = min(1.0, (ts - 117.66) / 0.3)
            vals.update({"mouthPressLeft": 0.5 + 0.1 * u, "mouthPressRight": 0.5 + 0.1 * u,
                         "mouthRollLower": 0.3 * u, "mouthRollUpper": 0.15 * u})
        tear = _lerp_keys(ts, CURVES["tear"])
        brow_up = min(1.0, 0.25 + 0.6 * fear + 0.15 * lv * (ts < 113.4))
        vals.update({"browInnerUp": brow_up, "browDownLeft": _lerp_keys(ts, CURVES["browtight"]),
                     "browDownRight": _lerp_keys(ts, CURVES["browtight"]),
                     "mouthFrownLeft": 0.35 * tear, "mouthFrownRight": 0.35 * tear,
                     "cheekSquintLeft": 0.2 * tear, "cheekSquintRight": 0.2 * tear,
                     "eyeSquintLeft": 0.3 * tear, "eyeSquintRight": 0.3 * tear,
                     "eyeWideLeft": _lerp_keys(ts, CURVES["wide"]), "eyeWideRight": _lerp_keys(ts, CURVES["wide"])})
        A.set_face(arm, vals, f)


def eyes_passage(arm, S, gaze=None, closed_until=90.09, close_from=None, seed=4, pad=0.6):
    """Eyelids and gaze. Eyes closed (blink 1.0) until `closed_until` (opening over 6 frames), then blinks.
    gaze: [(t, (lr, ud))] lr>0 = look to her left, ud>0 = up; smooth between keys."""
    ta, tb = S.t0 - 0.5 - pad, S.t1 + 0.5 + pad
    f0, f1 = int(math.floor(S.f(ta))), int(math.ceil(S.f(tb)))
    fo = S.f(closed_until)
    for f in range(f0, f1 + 1, 2):
        ts = S.t(f)
        if close_from is not None and ts >= close_from:
            v = min(1.0, (ts - close_from) / 0.3)
        elif f <= fo - 6:
            v = 1.0
        elif f < fo:
            v = (fo - f) / 6.0
        else:
            v = 0.0
        A.set_face(arm, {"eyeBlinkLeft": v, "eyeBlinkRight": v}, f)
    if close_from is None and fo < f1:
        A.blinks(arm, max(f0, int(fo) + 18), f1, every=(2.2, 3.8), seed=seed)
    if gaze:
        for f in range(f0, f1 + 1, 2):
            ts = S.t(f)
            lr = _lerp_keys(ts, [(a, g[0]) for a, g in gaze])
            ud = _lerp_keys(ts, [(a, g[1]) for a, g in gaze])
            down = _lerp_keys(ts, CURVES["down"])
            ud = ud - down
            vals = {"eyeLookOutLeft": max(0, lr), "eyeLookInRight": max(0, lr), "eyeLookInLeft": max(0, -lr),
                    "eyeLookOutRight": max(0, -lr), "eyeLookUpLeft": max(0, ud), "eyeLookUpRight": max(0, ud),
                    "eyeLookDownLeft": max(0, -ud), "eyeLookDownRight": max(0, -ud)}
            A.set_face(arm, vals, f)


# gaze toward the back door from the mark: a little to her left and level
GAZE_DOOR = (0.32, -0.05)


def tremble(arm, bone, f0, f1, amp=1.6, seed=1, step=2):
    """Small deterministic tremor added on top of the bone's keyed rotation (sum of sines, ~3-5 Hz)."""
    pb = arm.pose.bones[bone]
    rng = random.Random(seed)
    fr = [(rng.uniform(3.0, 4.2), rng.uniform(0, 6)), (rng.uniform(4.6, 5.8), rng.uniform(0, 6))]
    sc = bpy.context.scene
    samples = []
    for f in range(int(f0), int(f1) + 1, step):
        sc.frame_set(f)
        samples.append((f, pb.rotation_quaternion.copy()))
    for f, base in samples:
        tt = f / 24.0
        ax = sum(math.sin(2 * math.pi * w * tt + p) for w, p in fr) * 0.5
        az = sum(math.cos(2 * math.pi * w * tt + p * 1.7) for w, p in fr) * 0.5
        pb.rotation_quaternion = base @ Euler((math.radians(amp * ax), 0, math.radians(amp * 0.6 * az)), "XYZ").to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)


def overlay_rot(arm, bone, f0, f1, fn, step=2):
    """Add a rotation offset fn(frame) -> (x, y, z) degrees on top of the keyed animation."""
    pb = arm.pose.bones[bone]
    sc = bpy.context.scene
    samples = []
    for f in range(int(f0), int(f1) + 1, step):
        sc.frame_set(f)
        samples.append((f, pb.rotation_quaternion.copy()))
    for f, base in samples:
        e = fn(f)
        pb.rotation_quaternion = base @ Euler([math.radians(v) for v in e], "XYZ").to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)


def bake_follow(obj, arm, bone, f0, f1, offset=None, ref_frame=None):
    """Bake obj to follow arm/bone (world matrix @ offset) every frame f0..f1 (no constraints). Without an
    explicit offset, the offset is taken from obj's current world matrix at ref_frame (default f0)."""
    sc = bpy.context.scene
    Mo = obj.matrix_world.copy()
    sc.frame_set(int(ref_frame if ref_frame is not None else f0))
    pb = arm.pose.bones[bone]
    Mb = arm.matrix_world @ pb.matrix
    off = offset if offset is not None else Mb.inverted() @ Mo
    obj.rotation_mode = "QUATERNION"
    for f in range(int(f0), int(f1) + 1):
        sc.frame_set(f)
        M = (arm.matrix_world @ pb.matrix) @ off
        obj.location = M.to_translation()
        obj.rotation_quaternion = M.to_quaternion()
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_quaternion", frame=f)
    return off


def catchlight(name, cam_loc, face_pt, energy=3.0, color="#ffffff", size=0.25):
    """A small soft light near the lens: catchlight in the eyes and a touch of front fill on the face."""
    c = Vector(cam_loc)
    p = Vector(face_pt)
    d = (p - c)
    pos = c + d * 0.25 + Vector((0, 0, 0.06))
    l = C.area_light(name, pos, p, energy, color, size)
    l.data.volume_factor = 0.0
    return l


def tear_glints(arm, name="TearGlint", strength=0.0):
    """A subtle wet line on each lower eyelid (thin glossy arc parented to the head bone)."""
    bpy.context.view_layer.update()
    h = arm.pose.bones["head"]
    Mh = arm.matrix_world @ h.matrix
    wet = C.mat(name + "_mat", "#f2f6ff", 0.02, 0.0, emission="#ffffff", strength=strength, spec=1.0)
    wet.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1.0
    out = []
    for s in (-1, 1):
        cu = bpy.data.curves.new(f"{name}{s}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0007
        sp = cu.splines.new("POLY")
        n = 9
        sp.points.add(n - 1)
        for i in range(n):
            u = i / (n - 1)
            ang = math.radians(-60 + 120 * u)
            # head-bone space: eye centre ~(+-0.0287, 0.034, 0.077); lower lid ~11 mm below centre, in front
            x = 0.0287 * s + 0.0125 * math.sin(ang)
            y = 0.034 - 0.0105 * math.cos(ang) * 0.85
            z = 0.0905 + 0.002 * math.cos(ang)
            sp.points[i].co = (x, y, z, 1)
        o = bpy.data.objects.new(f"{name}{s}", cu)
        for c in arm.users_collection:
            c.objects.link(o)
        o.data.materials.append(wet)
        o.matrix_world = Mh
        mw = o.matrix_world.copy()
        o.parent = arm
        o.parent_type = "BONE"
        o.parent_bone = "head"
        o.matrix_world = mw
        o.visible_shadow = False
        out.append(o)
    return out, wet


# ---------------------------------------------------------------- her standard poses (character frame)
# facing -Y; left = +X. "rot" on spine/neck/head: +X tilts forward/down.
P_FOLDED = {  # nervous, folded in: shoulders forward, chin down
    "spine_01": ("rot", (2, 0, 0)), "spine_02": ("rot", (4, 0, 0)), "spine_03": ("rot", (5, 0, 0)),
    "neck_01": ("rot", (4, 0, 0)), "head": ("rot", (5, 0, 0)),
    "clavicle_l": ("rot", (0, 0, 4)), "clavicle_r": ("rot", (0, 0, -4)),
}
ARM_FIST_R = {"upperarm_r": ("dir", (-0.21, 0.02, -1)), "lowerarm_r": ("dir", (-0.07, -0.1, -1))}
ARM_HANG_L = {"upperarm_l": ("dir", (0.15, 0.0, -1)), "lowerarm_l": ("dir", (0.06, -0.12, -1))}
ARM_HANG_R = {"upperarm_r": ("dir", (-0.15, 0.0, -1)), "lowerarm_r": ("dir", (-0.06, -0.12, -1))}


# ---------------------------------------------------------------- lens glare (S24: the spot flares in her eyes)
def _glow_mat(name, color, strength, falloff=2.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = falloff
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], mul.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = C.srgb(color)
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def lens_glare(cam, src=(0.42, 1.25), strength=1.0, lens=35.0):
    """Stylized veiling glare from the spot just above frame + three faint ghosts on the line through the
    frame centre. src = source position in NDC (x, y in -1..1, frame edges at +-1). Parented to the camera."""
    z = -0.3
    hw, hh = 0.3 * 18.0 / lens, 0.3 * 18.0 / lens * 9 / 16
    out = []
    def card(name, ndc, radius, mat):
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type="NGON")
        o = bpy.context.active_object
        o.name = name
        o.data.materials.append(mat)
        o.scale = (radius, radius, 1)
        o.parent = cam
        o.location = (ndc[0] * hw, ndc[1] * hh, z)
        o.visible_shadow = False
        for c in o.users_collection:
            c.objects.unlink(o)
        cam.users_collection[0].objects.link(o)
        out.append(o)
        return o
    card("Glare_Veil", src, hw * 1.2, _glow_mat("glare_veil", "#dfe6ff", 0.28 * strength, 2.4))
    card("Glare_Core", src, hw * 0.35, _glow_mat("glare_core", "#ffffff", 1.6 * strength, 3.0))
    for i, (t, r, s) in enumerate(((-0.9, 0.012, 0.06),)):
        card(f"Glare_Ghost{i}", (src[0] * (1 + t) , src[1] * (1 + t)), hw * r * 2,
             _glow_mat(f"glare_ghost{i}", "#bcd0ff", s * strength, 0.6))
    return out


# ---------------------------------------------------------------- after-mocap helpers
def pelvis_state(arm, frame):
    bpy.context.scene.frame_set(int(frame))
    pb = arm.pose.bones["pelvis"]
    return pb.location.copy(), pb.rotation_quaternion.copy(), arm.matrix_world @ pb.head


def key_pose_keep_root(arm, frame, pose, root_loc, root_rot=None, hands=None):
    """apply_pose without reset (mocap may own unlisted bones), keep the pelvis where the mocap left it."""
    A.apply_pose(arm, pose)
    pb = arm.pose.bones["pelvis"]
    pb.location = root_loc
    if root_rot is not None:
        pb.rotation_quaternion = root_rot
    if hands:
        for side, (curl, thumb) in hands.items():
            A.hand_shape(arm, side, curl, thumb=thumb)
    A.key_pose(arm, frame)


def pivot_turn(arm, pivot, f0, f1, deg, step=1):
    """Turn the whole armature object about a vertical axis through world point `pivot` (smoothstep)."""
    M0 = arm.matrix_world.copy()
    P = Vector((pivot.x, pivot.y, 0))
    arm.rotation_mode = "XYZ"
    for f in range(int(f0) - 1, int(f1) + 2, step):
        u = min(1.0, max(0.0, (f - f0) / max(1, f1 - f0)))
        u = u * u * (3 - 2 * u)
        R = Matrix.Translation(P) @ Matrix.Rotation(math.radians(deg * u), 4, "Z") @ Matrix.Translation(-P)
        M = R @ M0
        arm.matrix_world = M
        arm.keyframe_insert("location", frame=f)
        arm.keyframe_insert("rotation_euler", frame=f)


def yawed(pose, deg):
    """Rotate every "dir" spec of a character-frame pose by deg about Z (armature space)."""
    R = Matrix.Rotation(math.radians(deg), 3, "Z")
    out = {}
    for b, spec in pose.items():
        if spec[0] == "dir":
            out[b] = ("dir", tuple(R @ Vector(spec[1]))) + tuple(spec[2:])
        else:
            out[b] = spec
    return out


def facing_yaw_armature(arm, frame):
    """Yaw (deg) of the body in armature space at `frame` (0 = facing armature -Y), from the hip line."""
    bpy.context.scene.frame_set(int(frame))
    l = arm.pose.bones["thigh_l"].head
    r = arm.pose.bones["thigh_r"].head
    left = (l - r)
    return math.degrees(math.atan2(left.y, left.x))


def pelvis_yaw_quat(arm, deg):
    """Pose-basis quaternion for the pelvis = rest orientation turned by deg about the armature Z."""
    rest = arm.data.bones["pelvis"].matrix_local.to_quaternion()
    q = Quaternion((0, 0, 1), math.radians(deg))
    return rest.inverted() @ q @ rest


# ---------------------------------------------------------------- the performance at the mic (S22 end .. S29)
# One song-timed performance, keyed identically in every shot so consecutive cuts match.
# Character frame (armature at rot 0 on HER_MARK, facing the house -Y). "rot" x>0 = forward/down, y>0 = turn left.
PERF_KEYS = [
    # t,      head(x,y,z),  neck(x,y,z), spine3 x, clav (deg up), right hand: "stand" or "fist"
    (86.20, (6, 0, 0), (3, 0, 0), 5, 0, "stand"),
    (87.00, (3, 0, 0), (2, 0, 0), 2, 6, "stand"),      # breath in, eyes closed
    (88.40, (4, 0, 0), (2, 0, 0), 3, 2, "stand"),      # the first real singing
    (90.10, (1, 2, 0), (1, 0, 0), 3, 2, "stand"),      # eyes open
    (91.00, (0, 9, 0), (0, 4, 0), 3, 3, "stand"),      # searching the back of the room
    (93.40, (-1, 7, -2), (0, 3, 0), 3, 3, "stand"),
    (96.30, (0, 9, 0), (0, 4, 0), 4, 4, "stand"),      # the right hand starts to leave the stand
    (97.10, (0, 9, 0), (0, 4, 0), 5, 5, "fist"),       # fist in the skirt
    (99.40, (1, 9, 0), (0, 4, 0), 5, 6, "fist"),       # rigid, staring
    (101.0, (0, 10, 1), (0, 4, 0), 5, 6, "fist"),
    (104.0, (1, 8, 0), (1, 3, 0), 6, 7, "fist"),
    (105.0, (2, 3, 0), (1, 1, 0), 6, 7, "fist"),       # eyes/head darting
    (106.0, (1, 10, 1), (1, 4, 0), 6, 7, "fist"),
    (107.1, (3, 4, -1), (1, 2, 0), 7, 8, "fist"),
    (108.1, (2, 8, 0), (1, 3, 0), 7, 8, "fist"),
    (109.2, (8, 4, 0), (3, 2, 0), 8, 8, "fist"),       # eyes go down
    (111.6, (12, 2, 0), (5, 1, 0), 9, 8, "fist"),
    (114.1, (14, 0, 0), (6, 0, 0), 10, 9, "fist"),
    (117.7, (15, 0, 0), (7, 0, 0), 10, 9, "fist"),     # lips pressed shut
    (118.5, (16, 0, 0), (7, 0, 0), 10, 9, "fist"),
]
GAZE = [(86.0, (0.0, -0.1)), (90.2, (0.15, 0.05)), (91.0, GAZE_DOOR), (104.0, GAZE_DOOR), (104.5, (-0.25, 0.0)),
        (105.2, (0.45, 0.05)), (105.9, (-0.1, -0.1)), (106.6, (0.35, 0.0)), (107.4, (0.05, 0.1)),
        (108.2, (0.3, -0.05)), (109.0, (0.1, -0.1)), (118.0, (0.0, -0.1))]
# spot: (t, spot_size deg, aim point). Iris steps (>= 14 frames): 97.36, 107.00; S28 cut: tight disc on her;
# S29: narrows with the voice to a coin on her fist at 118.00.
FIST_PT = Vector((-0.17, -0.11, STAGE_Z + 0.84))
SPOT_KEYS = [(86.0, IRIS_OPEN, SPOT_AIM), (97.06, IRIS_OPEN, SPOT_AIM), (97.66, 21.0, SPOT_AIM),
             (106.7, 21.0, SPOT_AIM), (107.3, 16.5, Vector((0.0, 0.0, STAGE_Z + 1.09))),     # face + fist stay in
             (109.04, 13.5, Vector((0.0, -0.06, STAGE_Z + 1.12))), (113.9, 10.0, Vector((0.0, -0.08, STAGE_Z + 1.2))),
             (114.4, 9.0, Vector((-0.02, -0.1, STAGE_Z + 1.12))), (116.3, 5.0, Vector((-0.1, -0.11, STAGE_Z + 0.98))),
             (117.6, 2.6, FIST_PT), (118.3, 1.6, FIST_PT)]


def her_pose(head, neck, sp3, clav, hand):
    p = dict(SET_P_LEGS)
    p.update({"spine_01": ("rot", (0, 0, 0)), "spine_02": ("rot", (1, 0, 0)), "spine_03": ("rot", (sp3 * 0.4, 0, 0)),
              "neck_01": ("rot", neck), "head": ("rot", head),
              "clavicle_l": ("rot", (0, 0, clav)), "clavicle_r": ("rot", (0, 0, -clav))})
    if hand == "fist":
        p.update({"upperarm_r": ("dir", (-0.21, 0.02, -1)), "lowerarm_r": ("dir", (-0.07, -0.1, -1))})
    else:
        p.update({"upperarm_r": ("dir", (-0.1, -0.6, -0.8)), "lowerarm_r": ("dir", (0.4, -0.8, 0.3))})
    p.update({"upperarm_l": ("dir", (0.1, -0.6, -0.8)), "lowerarm_l": ("dir", (-0.4, -0.8, 0.35))})
    return p


SET_P_LEGS = {"thigh_l": ("dir", (0.05, 0.0, -1)), "calf_l": ("dir", (0.02, 0.03, -1)), "foot_l": ("dir", (0.03, -0.5, -0.9)),
              "thigh_r": ("dir", (-0.06, 0.0, -1)), "calf_r": ("dir", (-0.02, 0.03, -1)), "foot_r": ("dir", (-0.05, -0.5, -0.9))}


def her_at_mic(S, env, stand, t_from=86.2, t_to=118.5, tremble_fist=True):
    """hy17 on the mark facing the house, the whole vocal passage keyed in song time (same in every shot)."""
    hy = S.char(HER, loc=HER_MARK, rot_deg=0)
    for (t, head, neck, sp3, clav, hand) in PERF_KEYS:
        if t < t_from - 0.01 or t > t_to + 0.01:
            continue
        A.reset_pose(hy)
        A.apply_pose(hy, her_pose(head, neck, sp3, clav, hand))
        if hand == "fist":
            A.hand_shape(hy, "r", 1.0, thumb=0.85)
        else:
            A.hand_shape(hy, "r", 0.8, thumb=0.7)
        A.hand_shape(hy, "l", 0.8, thumb=0.7)
        A.key_pose(hy, S.f(t))
    # hands on the stand: IK (left always, right until the fist)
    up, lo = grip_points(stand)
    tl, cl, crl, pl = A.ik_target(hy, "l")
    tr, cr, crr, pr = A.ik_target(hy, "r")
    tl.location = up + Vector((0.035, 0.03, 0))
    tr.location = lo + Vector((-0.035, 0.03, 0))
    A.key_value(cl, "influence", S.f(t_from), 1.0)
    A.key_value(cr, "influence", S.f(min(t_to, 96.3)), 1.0)
    A.key_value(cr, "influence", S.f(97.0), 0.0)
    A.key_value(cr, "influence", S.f(t_from), 1.0)
    # life
    A.breathe(hy, S.first, S.last, period=3.4, amp=0.7)
    if tremble_fist and S.t1 > 97.0:
        tremble(hy, "hand_r", max(S.first, int(S.f(97.1))), S.last, amp=1.6, seed=31)
    sing_passage(hy, S)
    eyes_passage(hy, S, gaze=GAZE, closed_until=90.12, seed=11)
    if S.t1 > 97.0:
        bpy.context.scene.frame_set(int(S.f(117.6)))
        hb = hy.pose.bones["hand_r"]
        env["fist_pt"] = hy.matrix_world @ (hb.head * 0.3 + hb.tail * 0.7) + Vector((0.0, -0.03, -0.045))
    return hy


def key_spot(S, spot, keys=None, pad=1.0, fist=None):
    """Key spot size + aim from SPOT_KEYS (song time); only keys near this shot (+ neighbours).
    fist: world point of her fist (replaces FIST_PT so the coin lands on the real hand)."""
    keys = keys or SPOT_KEYS
    if fist is not None:
        keys = [(t, s_, (fist if a is FIST_PT else a)) for (t, s_, a) in keys]
    sel = [k for k in keys if S.t0 - 0.5 - pad <= k[0] <= S.t1 + 0.5 + pad]
    before = [k for k in keys if k[0] < S.t0 - 0.5 - pad]
    after = [k for k in keys if k[0] > S.t1 + 0.5 + pad]
    if before:
        sel.insert(0, before[-1])
    if after:
        sel.append(after[0])
    spot.rotation_mode = "XYZ"
    for t, size, aim in sel:
        spot.data.spot_size = math.radians(size)
        spot.data.keyframe_insert("spot_size", frame=S.f(t))
        C.look_at(spot, aim)
        spot.keyframe_insert("rotation_euler", frame=S.f(t))
    A.set_interp(spot.data, "BEZIER", "EASE_IN_OUT")
    A.set_interp(spot, "BEZIER", "EASE_IN_OUT")


def pelvis_loc_for_world(arm, P):
    """Pelvis pose-location value that puts the pelvis head at world point P (root is static)."""
    bpy.context.view_layer.update()
    b = arm.data.bones["pelvis"]
    p_arm = arm.matrix_world.inverted() @ Vector(P)
    return b.matrix_local.to_3x3().inverted() @ (p_arm - b.head_local)


def uniform_on_crate(env):
    """Revision 2: her school uniform folded in a neat square on the wing crate: navy skirt, navy jacket,
    white blouse on top (plain matte, no pattern). Soft rounded boxes, slightly offset like real folding."""
    top = env["crate_top"]
    navy = bpy.data.materials.get("lh_uniform_navy") or C.mat("lh_uniform_navy", "#1b2236", 0.9, spec=0.3)
    navy2 = bpy.data.materials.get("lh_uniform_navy2") or C.mat("lh_uniform_navy2", "#1f2740", 0.88, spec=0.3)
    white = bpy.data.materials.get("lh_uniform_white") or C.mat("lh_uniform_white", "#e9e7e1", 0.85, spec=0.3)
    layers = [("UniformSkirt", (0.31, 0.25, 0.035), navy, (0.0, 0.0), 12.0),
              ("UniformJacket", (0.30, 0.24, 0.055), navy2, (0.006, -0.004), 10.5),
              ("UniformBlouse", (0.27, 0.215, 0.035), white, (-0.004, 0.003), 13.5)]
    z = top.z
    out = []
    for name, size, m, off, rz in layers:
        o = K.box(name, size, (top.x + off[0], top.y + off[1], z + size[2] / 2), m, env["col"], bevel=0.012,
                  rot=(0, 0, math.radians(rz)))
        sub = o.modifiers.new("Soft", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        z += size[2] * 0.92
        out.append(o)
    # the blouse collar: a slightly lighter folded band at one end
    col_ = K.box("UniformCollar", (0.24, 0.05, 0.012), (0, 0, 0), white, env["col"], bevel=0.004)
    col_.matrix_world = Matrix.Translation((top.x - 0.004, top.y + 0.003, z + 0.004)) @ \
        Matrix.Rotation(math.radians(13.5), 4, "Z") @ Matrix.Translation((0, 0.075, 0))
    out.append(col_)
    return out


def jacket_on_crate(env):
    """(retired S30/S37 helper) now lays the folded uniform."""
    return uniform_on_crate(env)


def fix_quat_continuity(arm):
    """Flip quaternion key signs so consecutive keys stay in one hemisphere (Blender interpolates quaternion
    channels component-wise: a sign flip between a mocap key and a pose key swings the limb the long way)."""
    ad = arm.animation_data
    if not ad or not ad.action:
        return 0
    groups = {}
    for fc in A._fcurves(ad.action):
        if fc.data_path.endswith("rotation_quaternion"):
            groups.setdefault(fc.data_path, {})[fc.array_index] = fc
    flips = 0
    for path, fcs in groups.items():
        if len(fcs) != 4:
            continue
        maps = [{round(k.co[0], 3): k for k in fcs[i].keyframe_points} for i in range(4)]
        frames = sorted(set(maps[0]) & set(maps[1]) & set(maps[2]) & set(maps[3]))
        prev = None
        for f in frames:
            q = [maps[i][f].co[1] for i in range(4)]
            if prev is not None and sum(a * b for a, b in zip(prev, q)) < 0:
                for i in range(4):
                    k = maps[i][f]
                    k.co[1] = -k.co[1]
                    k.handle_left[1] = -k.handle_left[1]
                    k.handle_right[1] = -k.handle_right[1]
                q = [-v for v in q]
                flips += 1
            prev = q
        for fc in fcs.values():
            fc.update()
    return flips



# ---------------------------------------------------------------- revision 2: running (N01, N02)
JOG_CLIP = "104_10__jogstop__120fps"
JOG_A, JOG_PERIOD = 6, 20      # clip frames 6..26 at 24 fps = one full stride cycle (measured best loop)


def jog_loop(arm, frame_at, n, place, heading_deg):
    """n seamless cycles of the CMU 104_10 jog (one cycle = 20 frames, ~2.2 m), starting at frame_at with the
    first pelvis at place=(x, y), travelling along heading_deg. Returns (f0, f_end)."""
    import retarget, os
    f0, f1 = A.mocap(arm, JOG_CLIP, frame_at, (JOG_A - 1) / 24.0, JOG_PERIOD / 24.0, place=place, heading_deg=heading_deg)
    act = arm.animation_data.action
    fcs = [fc for fc in A._fcurves(act) if fc.data_path == 'pose.bones["pelvis"].location']
    fcs.sort(key=lambda fc: fc.array_index)
    D = [fc.evaluate(f0 + JOG_PERIOD) - fc.evaluate(f0) for fc in fcs]
    path = os.path.join(A.MOCAP_DIR, JOG_CLIP + ".bvh")
    for k in range(1, n):
        loc, rot = arm.location.copy(), arm.rotation_euler.copy()
        arm.location, arm.rotation_euler = (0, 0, 0), (0, 0, 0)
        bpy.context.view_layer.update()
        start = f0 + k * JOG_PERIOD
        retarget.retarget(arm, path, frame_offset=start, src_range=(JOG_A, JOG_A + JOG_PERIOD))
        arm.location, arm.rotation_euler = loc, rot
        bpy.context.view_layer.update()
        fcs = [fc for fc in A._fcurves(act) if fc.data_path == 'pose.bones["pelvis"].location']
        fcs.sort(key=lambda fc: fc.array_index)
        for fc in fcs:
            for kp in fc.keyframe_points:
                if start - 0.01 <= kp.co[0] <= start + JOG_PERIOD + 0.01:
                    kp.co[1] += k * D[fc.array_index]
                    kp.handle_left[1] += k * D[fc.array_index]
                    kp.handle_right[1] += k * D[fc.array_index]
            fc.update()
    A.set_interp(arm, "LINEAR")
    return f0, f0 + n * JOG_PERIOD


def stair_z(x):
    """Tread surface height of the backstage flight under world x (smoothed ramp)."""
    u = (BK_STAIR_X - x) / BK_RUN + 0.5
    return STAGE_Z + max(0.0, min(float(BK_N), u)) * BK_RISE


CLIMB_A = {  # left foot reaching two treads up, right leg driving; arms opposite (character frame)
    "spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (9, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
    "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-4, 0, 0)),
    "thigh_l": ("dir", (0.06, -0.85, -0.5)), "calf_l": ("dir", (0.0, 0.12, -1)), "foot_l": ("dir", (0, -1, -0.3)),
    "thigh_r": ("dir", (-0.06, 0.3, -1)), "calf_r": ("dir", (-0.03, 0.8, -0.6)), "foot_r": ("dir", (0, -0.1, -1)),
    "upperarm_r": ("dir", (-0.2, -0.55, -0.8)), "lowerarm_r": ("dir", (-0.05, -0.95, 0.35)),
    "upperarm_l": ("dir", (0.2, 0.45, -0.85)), "lowerarm_l": ("dir", (0.08, 0.1, -1)),
}


def _mirror(p):
    out = {}
    for b, spec in p.items():
        nb = b[:-2] + ("_r" if b.endswith("_l") else "_l") if b.endswith(("_l", "_r")) else b
        if spec[0] == "dir":
            v = spec[1]
            out[nb] = ("dir", (-v[0], v[1], v[2]))
        else:
            out[nb] = spec
    return out


CLIMB_B = _mirror(CLIMB_A)
CLIMB_PASS = {
    "spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (9, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
    "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-4, 0, 0)),
    "thigh_l": ("dir", (0.05, -0.05, -1)), "calf_l": ("dir", (0.0, 0.08, -1)), "foot_l": ("dir", (0, -0.8, -0.6)),
    "thigh_r": ("dir", (-0.05, -0.55, -0.85)), "calf_r": ("dir", (-0.02, 0.55, -0.85)), "foot_r": ("dir", (0, -0.4, -0.9)),
    "upperarm_r": ("dir", (-0.18, -0.1, -1)), "lowerarm_r": ("dir", (-0.05, -0.6, -0.8)),
    "upperarm_l": ("dir", (0.18, 0.05, -1)), "lowerarm_l": ("dir", (0.05, -0.5, -0.85)),
}
