"""The Lin apartment (location id `apartment`): an old 1970s Taipei block, 4th floor of 5.

PLAN (metres, floor z = 0, ceiling 2.7, north = +Y = the street facade with both grille windows)

    x=-3.6                    x=-0.12 x=0                     x=3.0
 y=5.4 +======[W1 dining]=========+=======[W2 desk]============+  exterior wall y 5.2..5.4 (glass y 5.3,
       |  DINING / LIVING          |  HER ROOM                  |  grille 15 cm outside the glass)
       |  round table T            |  desk under W2, lamp, books|
       |  rice cooker on a cabinet |  bed along the east wall   |
 y=2.42+---part.--+  (open)        +---D2(half-open)------------+
       |FRONT DOOR|  ENTRY / HALLWAY (y 1.1..2.3)  |frame| CORRIDOR (her door D2 north, kitchen D3 south)
 y=1.1 +----------+--------------------------------+-----+---D3---+--------------------+
                                        KITCHEN x -0.9..1.4, y -2.1..0.98: sink on the west wall under a
                                        black window, stove + range hood (one warm bulb) north of the sink.

States: "night" (cold green-white fluorescent ring over the table, white LED desk lamp, rain, the hood's warm
bulb as the only warm pool) and "morning" (coda: fluorescent off, gold sun through the open grille window W1,
rain stopped, dust in the beams).

build(S, state, ...) returns an env dict of anchors (Vectors) + handles to animatable objects/lights.
Everything is deterministic (seeded); no simulation caches.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler, Quaternion
import common as C
import kit as K
import props as P
import anim as A

TEX = os.path.join(C.ROOT, "textures")
FPS = 24

# ------------------------------------------------------------------ layout constants
CEIL = 2.7
FACADE_Y = 5.2          # inner face of the street wall
GLASS_Y = 5.30          # window glass plane
GRILLE_Y = GLASS_Y + 0.15
HALL_Y0, HALL_Y1 = 1.1, 2.3
NORTH_Y0 = 2.42         # dining / her room start (wall 2.3..2.42)
X_W, X_E = -3.6, 3.0
X_MID0, X_MID1 = -0.12, 0.0   # wall between dining and her room
T = Vector((-1.86, 3.50, 0.74))        # dinner-table top centre
TABLE_R = 0.46
W1_X = -1.86                           # dining window centre x
W2_X = 0.95                            # desk window centre x
WIN_W, WIN_H, SILL = 1.2, 1.1, 0.85
D2 = (0.30, 1.10)                      # her door x-range (hinge at the east jamb)
D3 = (0.0, 0.80)                       # kitchen door x-range (on the hall south wall)
KIT = (-0.9, 1.4, -2.1, 0.98)          # kitchen interior x0, x1, y0, y1
FRONT_DOOR = (1.28, 2.12)              # y-range on the west wall x=-3.6
RING_Z = 2.22

SEAT_R = 0.62
SEATS = {  # (x, y, rot_deg): characters face -Y at rot 0
    "her": (T.x, T.y - SEAT_R, 180.0),
    "father": (T.x + SEAT_R * math.cos(math.radians(120)), T.y + SEAT_R * math.sin(math.radians(120)), 30.0),
    "mother": (T.x + SEAT_R * math.cos(math.radians(60)), T.y + SEAT_R * math.sin(math.radians(60)), -30.0),
}
DESK = Vector((W2_X, 4.92, 0.75))      # desk top centre
DESK_CHAIR = (W2_X, 4.36, 180.0)
SINK = Vector((-0.60, -0.40, 0.90))    # sink basin centre (rim height)
SINK_STAND = (-0.06, -0.40, -90.0)     # where she stands, facing west
HOOD_BULB = Vector((-0.55, 0.06, 1.62))

_MATS = {}


def _m(key, fn):
    if key not in _MATS or _MATS[key].name not in bpy.data.materials:
        _MATS[key] = fn()
    return _MATS[key]


# ------------------------------------------------------------------ geometry helpers
def lathe(name, prof, mat, col=None, seg=40, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    """Surface of revolution about local Z from a profile [(r, z), ...] (open polyline)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((max(r, 0.0), 0.0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    return o


def parent_keep(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def group(name, objs, loc=(0, 0, 0), col=None):
    """Empty root at loc; objs parented to it keeping their world transforms."""
    e = bpy.data.objects.new(name, None)
    (col or bpy.context.scene.collection).objects.link(e)
    e.location = loc
    bpy.context.view_layer.update()
    for o in objs:
        parent_keep(o, e)
    return e


def _wall_segments(a0, a1, openings):
    """Split [a0, a1] by openings [(b0, b1, z0, z1)] into solid intervals and opening intervals."""
    ops = sorted(openings)
    out, cur = [], a0
    for b0, b1, z0, z1 in ops:
        if b0 > cur:
            out.append((cur, b0, None))
        out.append((b0, b1, (z0, z1)))
        cur = b1
    if cur < a1:
        out.append((cur, a1, None))
    return out


def wall(name, axis, a0, a1, c, t, mat, col, openings=(), z0=0.0, z1=CEIL):
    """axis 'x': wall runs along X from a0..a1 at y = c (thickness t). axis 'y': along Y at x = c."""
    objs = []
    for i, (b0, b1, op) in enumerate(_wall_segments(a0, a1, list(openings))):
        L = b1 - b0
        if L <= 1e-4:
            continue
        mid = (b0 + b1) / 2
        parts = [(z0, z1)] if op is None else [(z0, op[0]), (op[1], z1)]
        for j, (za, zb) in enumerate(parts):
            if zb - za <= 1e-4:
                continue
            if axis == "x":
                o = K.box(f"{name}_{i}{j}", (L, t, zb - za), (mid, c, (za + zb) / 2), mat, col)
            else:
                o = K.box(f"{name}_{i}{j}", (t, L, zb - za), (c, mid, (za + zb) / 2), mat, col)
            objs.append(o)
    return objs


# ------------------------------------------------------------------ materials
def mats():
    M = {}
    M["wall"] = _m("wall", lambda: K.plaster("apt_wall", "#c8cbbd", "#b9bcae", scale=0.5, grime=0.1))
    M["wall_room"] = _m("wall_room", lambda: K.plaster("apt_wall_room", "#cdd1cb", "#c0c4bd", scale=0.5, grime=0.1))
    M["ceil"] = _m("ceil", lambda: K.plaster("apt_ceil", "#d9dad2", "#cfd0c8", scale=0.5, grime=0.1))
    M["floor"] = _m("floor", lambda: K.plaster("apt_floor_terrazzo", "#8f8c84", "#858279", scale=0.6, rough=0.42, grime=0.1))
    M["floor_wood"] = _m("floor_wood", lambda: K.wood("apt_floor_wood", "#7b5a3e", "#6c4f36", scale=2.0, rough=0.5))
    M["kit_floor"] = _m("kit_floor", lambda: K.tiles("apt_kit_floor", "#9a9890", "#55524c", scale=(3.3, 3.3), rough=0.35, var=0.05, gap=0.02))
    M["kit_tile"] = _m("kit_tile", lambda: K.tiles("apt_kit_tile", "#d9dccf", "#8f918a", scale=(6.6, 6.6), rough=0.22, var=0.04, gap=0.03))
    M["skirt"] = _m("skirt", lambda: C.mat("apt_skirt", "#3b3029", 0.6))
    M["door"] = _m("door", lambda: K.wood("apt_door", "#6a4a33", "#5c412d", scale=1.5, rough=0.5))
    M["door_frame"] = _m("door_frame", lambda: K.wood("apt_door_frame", "#5a3e2b", "#3e2a1d", scale=2.0, rough=0.45))
    M["alu"] = _m("alu", lambda: C.mat("apt_alu", "#a9adb1", 0.32, metal=0.85))
    M["grille"] = _m("grille", lambda: C.mat("apt_grille", "#e6e3da", 0.45))
    M["glass"] = _m("glass", lambda: K.glass("apt_glass", "#c9d4dc", 0.04, 0.12))
    M["glass_dark"] = _m("glass_dark", lambda: C.mat("apt_glass_dark", "#0a0c0e", 0.03, spec=0.9))
    M["table_wood"] = _m("table_wood", lambda: K.wood("apt_table", "#5d4637", "#53402f", scale=1.5, rough=0.32))
    M["chair_wood"] = _m("chair_wood", lambda: K.wood("apt_chair", "#6a5040", "#5b4436", scale=2.0, rough=0.45))
    M["steel_leg"] = _m("steel_leg", lambda: C.mat("apt_steel_leg", "#3b3d40", 0.4, metal=0.7))
    M["cabinet"] = _m("cabinet", lambda: K.wood("apt_cabinet", "#6b513d", "#5f4735", scale=1.5, rough=0.5))
    M["desk"] = _m("desk", lambda: K.wood("apt_desk", "#a07a55", "#93704d", scale=1.5, rough=0.45))
    M["steel"] = _m("steel", lambda: K.metal("apt_steel", "#c4c7ca", 0.22))
    M["steel_brushed"] = _m("steel_brushed", lambda: K.metal("apt_steel_b", "#b7babd", 0.33))
    M["chrome"] = _m("chrome", lambda: K.metal("apt_chrome", "#d9dcdf", 0.08))
    M["white_enamel"] = _m("white_enamel", lambda: C.mat("apt_enamel", "#ece9e1", 0.28))
    M["counter"] = _m("counter", lambda: C.mat("apt_counter", "#8a8d86", 0.4))
    M["black_plastic"] = _m("black_plastic", lambda: C.mat("apt_blackplastic", "#141416", 0.4))
    M["porcelain"] = _m("porcelain", lambda: C.mat("apt_porcelain", "#f0eee8", 0.18, spec=0.6))
    M["porcelain_blue"] = _m("porcelain_blue", lambda: C.mat("apt_porcelain_blue", "#c9d6df", 0.2, spec=0.6))
    M["rice"] = _m("rice", lambda: C.mat("apt_rice", "#f3f0e6", 0.6))
    M["paper"] = _m("paper", lambda: K.paper("apt_paper", "#ece6d6"))
    M["kraft"] = _m("kraft", lambda: K.paper("apt_kraft", "#c4a77a"))
    M["note"] = _m("note", lambda: C.mat("apt_banknote", "#8aa0b8", 0.7, spec=0.2))
    M["fabric_bed"] = _m("fabric_bed", lambda: C.mat("apt_bed", "#8e9aa6", 0.9))
    M["red_cap"] = _m("red_cap", lambda: C.mat("apt_redcap", "#a3221f", 0.35))
    M["soy"] = _m("soy", lambda: C.mat("apt_soy", "#1c0d06", 0.08, spec=0.7))
    M["label"] = _m("label", lambda: C.mat("apt_label", "#d8c9a0", 0.6))
    M["tatung"] = _m("tatung", lambda: C.mat("apt_tatung", "#d2463c", 0.3))
    M["guava_skin"] = _m("guava_skin", lambda: C.mat("apt_guava_skin", "#8fb35a", 0.5))
    M["guava_flesh"] = _m("guava_flesh", lambda: C.mat("apt_guava_flesh", "#efe9cf", 0.55))
    M["apple_skin"] = _m("apple_skin", lambda: C.mat("apt_apple_skin", "#a8231e", 0.32))
    M["apple_flesh"] = _m("apple_flesh", lambda: C.mat("apt_apple_flesh", "#f1e3b8", 0.5))
    M["chopstick"] = _m("chopstick", lambda: C.mat("apt_chopstick", "#c9a46c", 0.5))
    M["rubber"] = _m("rubber", lambda: C.mat("apt_rubber", "#1b1b1d", 0.7))
    M["shoe_leather"] = _m("shoe_leather", lambda: C.mat("apt_shoe_leather", "#2a2018", 0.38))
    M["shoe_black"] = _m("shoe_black", lambda: C.mat("apt_shoe_black", "#0f0f10", 0.35))
    M["slipper"] = _m("slipper", lambda: C.mat("apt_slipper", "#5b6b78", 0.75))
    M["slipper_sole"] = _m("slipper_sole", lambda: C.mat("apt_slipper_sole", "#2d2f31", 0.8))
    M["porridge"] = _m("porridge", lambda: C.mat("apt_porridge", "#efe6d0", 0.4))
    M["pickles"] = _m("pickles", lambda: C.mat("apt_pickles", "#6d7a33", 0.45))
    M["cord"] = _m("cord", lambda: C.mat("apt_cord", "#d7d4cb", 0.6))
    return M


def book_mats():
    cols = ["#c9c8bd", "#a9b9c4", "#c2bb9a", "#b5aca0", "#9fb0a3", "#bdb0ab", "#d6d6cc", "#8597aa"]
    return [_m("book" + c, lambda c=c: C.mat("apt_book" + c, c, 0.7, spec=0.25)) for c in cols]


# ------------------------------------------------------------------ architecture
def build_architecture(col, M):
    T_ = 0.12
    # floors
    K.box("Floor_main", (X_E - X_W, NORTH_Y0 - HALL_Y0 + (FACADE_Y - NORTH_Y0), 0.02),
          ((X_E + X_W) / 2, (HALL_Y0 + FACADE_Y) / 2, -0.01), M["floor"], col)
    K.box("Floor_room", (X_E - X_MID1, FACADE_Y - NORTH_Y0, 0.02), ((X_E + X_MID1) / 2, (FACADE_Y + NORTH_Y0) / 2, 0.0),
          M["floor_wood"], col)
    kx0, kx1, ky0, ky1 = KIT
    kf = K.box("Floor_kitchen", (kx1 - kx0, ky1 - ky0, 0.02), ((kx0 + kx1) / 2, (ky0 + ky1) / 2, -0.01), M["kit_floor"], col)
    _uv_box(kf)
    # ceilings (separate per zone so the sun only enters by the windows)
    K.box("Ceil_main", (X_E - X_W + 0.3, FACADE_Y - HALL_Y0 + 0.3, 0.1), ((X_E + X_W) / 2, (HALL_Y0 + FACADE_Y) / 2, CEIL + 0.05), M["ceil"], col)
    K.box("Ceil_kitchen", (kx1 - kx0 + 0.3, ky1 - ky0 + 0.3, 0.1), ((kx0 + kx1) / 2, (ky0 + ky1) / 2, CEIL + 0.05), M["ceil"], col)
    # exterior street wall with the two windows
    ops = [(W1_X - WIN_W / 2, W1_X + WIN_W / 2, SILL, SILL + WIN_H), (W2_X - WIN_W / 2, W2_X + WIN_W / 2, SILL, SILL + WIN_H)]
    wall("Wall_facade", "x", X_W - T_, X_E + T_, FACADE_Y + 0.1, 0.2, M["wall"], col, ops)
    # west wall with the front door
    wall("Wall_west", "y", HALL_Y0 - T_, FACADE_Y, X_W - T_ / 2, T_, M["wall"], col,
         [(FRONT_DOOR[0], FRONT_DOOR[1], 0.0, 2.05)])
    # east wall
    wall("Wall_east", "y", HALL_Y0 - T_, FACADE_Y, X_E + T_ / 2, T_, M["wall_room"], col, [(1.4, 2.2, 0.0, 2.05)])
    # hall south wall (kitchen door D3, parents' room door, closet)
    wall("Wall_hall_s", "x", X_W - T_, X_E + T_, HALL_Y0 - T_ / 2, T_, M["wall"], col,
         [(D3[0], D3[1], 0.0, 2.05), (-2.9, -2.1, 0.0, 2.05), (1.75, 2.55, 0.0, 2.05)])
    # partition between entry and dining (west part only; the rest is open)
    wall("Wall_part", "x", X_W, -2.45, (HALL_Y1 + NORTH_Y0) / 2, T_, M["wall"], col)
    # her room: south wall with D2, west wall shared with dining
    wall("Wall_room_s", "x", X_MID1, X_E, (HALL_Y1 + NORTH_Y0) / 2, T_, M["wall_room"], col, [(D2[0], D2[1], 0.0, 2.05)])
    wall("Wall_mid", "y", HALL_Y1, FACADE_Y, (X_MID0 + X_MID1) / 2, T_, M["wall"], col)
    # corridor/entry door frame (header + jambs) at x = -0.12
    K.box("Corr_header", (0.12, HALL_Y1 - HALL_Y0, CEIL - 2.1), (-0.06, (HALL_Y0 + HALL_Y1) / 2, (2.1 + CEIL) / 2), M["wall"], col)
    for i, y in enumerate((HALL_Y0 + 0.04, HALL_Y1 - 0.04)):
        K.box(f"Corr_jamb{i}", (0.16, 0.08, 2.1), (-0.06, y, 1.05), M["door_frame"], col)
    K.box("Corr_trim", (0.16, HALL_Y1 - HALL_Y0, 0.08), (-0.06, (HALL_Y0 + HALL_Y1) / 2, 2.1), M["door_frame"], col)
    # kitchen walls
    wall("Wall_kit_w", "y", ky0 - T_, ky1, kx0 - T_ / 2, T_, M["kit_tile"], col, [(-0.95, 0.0, 1.05, 1.95)])
    wall("Wall_kit_e", "y", ky0 - T_, ky1, kx1 + T_ / 2, T_, M["kit_tile"], col)
    wall("Wall_kit_s", "x", kx0 - T_, kx1 + T_, ky0 - T_ / 2, T_, M["kit_tile"], col)
    for o in [ob for ob in col.objects if ob.name.startswith("Wall_kit")]:
        _uv_box(o)
    # tile the kitchen side of the hall wall (a thin skin)
    K.box("Kit_n_skin", (kx1 - kx0, 0.01, CEIL), ((kx0 + kx1) / 2, ky1 + 0.004, CEIL / 2), None, col)
    bpy.data.objects["Kit_n_skin"].hide_render = True
    # skirting boards
    for nm, a0, a1, c, ax in (("Sk_hall_n", X_W, X_E, HALL_Y1 - 0.065, "x"), ("Sk_hall_s", X_W, X_E, HALL_Y0 + 0.005, "x"),
                              ("Sk_din_w", NORTH_Y0, FACADE_Y, X_W + 0.005, "y"), ("Sk_din_e", NORTH_Y0, FACADE_Y, X_MID0 - 0.005, "y")):
        if ax == "x":
            K.box(nm, (a1 - a0, 0.012, 0.08), ((a0 + a1) / 2, c, 0.04), M["skirt"], col)
        else:
            K.box(nm, (0.012, a1 - a0, 0.08), (c, (a0 + a1) / 2, 0.04), M["skirt"], col)
    # door frames + leaves
    _door_frame("D2", D2[0], D2[1], (HALL_Y1 + NORTH_Y0) / 2, "x", M, col)
    _door_frame("D3", D3[0], D3[1], HALL_Y0 - T_ / 2, "x", M, col)
    _door_frame("DP", -2.9, -2.1, HALL_Y0 - T_ / 2, "x", M, col)
    _door_frame("DB", 1.75, 2.55, HALL_Y0 - T_ / 2, "x", M, col)
    _door_frame("DE", 1.4, 2.2, X_E + T_ / 2, "y", M, col)
    _door_frame("DF", FRONT_DOOR[0], FRONT_DOOR[1], X_W - T_ / 2, "y", M, col)
    # closed doors (parents' room, bathroom)
    K.box("Door_parents", (0.8, 0.04, 2.03), (-2.5, HALL_Y0 - 0.02, 1.015), M["door"], col)
    K.box("Door_bath", (0.04, 0.8, 2.03), (X_E - 0.02, 1.8, 1.015), M["door"], col)
    _knob("Knob_parents", (-2.15, HALL_Y0 + 0.02, 0.95), M, col)


def _uv_box(o):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1.0)
    bpy.ops.object.mode_set(mode="OBJECT")


def _door_frame(nm, a0, a1, c, axis, M, col, h=2.05, t=0.16):
    w = 0.06
    if axis == "x":
        K.box(nm + "_jl", (w, t, h), (a0 + w / 2, c, h / 2), M["door_frame"], col)
        K.box(nm + "_jr", (w, t, h), (a1 - w / 2, c, h / 2), M["door_frame"], col)
        K.box(nm + "_hd", (a1 - a0, t, w), ((a0 + a1) / 2, c, h - w / 2), M["door_frame"], col)
    else:
        K.box(nm + "_jl", (t, w, h), (c, a0 + w / 2, h / 2), M["door_frame"], col)
        K.box(nm + "_jr", (t, w, h), (c, a1 - w / 2, h / 2), M["door_frame"], col)
        K.box(nm + "_hd", (t, a1 - a0, w), (c, (a0 + a1) / 2, h - w / 2), M["door_frame"], col)


def _knob(nm, loc, M, col):
    return K.sphere(nm, 0.026, loc, M["chrome"], col, seg=16)


def door_leaf(name, hinge, width, axis_dir, open_deg, M, col, h=1.99, t=0.04, knob_side=1):
    """A hinged door leaf. hinge = (x, y); axis_dir = unit vector (x, y) of the closed leaf from the hinge.
    Returns the pivot empty (rotate it about Z to open: positive = counter-clockwise)."""
    piv = bpy.data.objects.new(name + "_pivot", None)
    col.objects.link(piv)
    piv.location = (hinge[0], hinge[1], 0.0)
    ang = math.atan2(axis_dir[1], axis_dir[0])
    leaf = K.box(name, (width - 0.01, t, h), (width / 2, 0, h / 2 + 0.005), M["door"], col)
    # simple raised panels so the leaf is not a blank slab
    for i, (z0, z1) in enumerate(((0.12, 0.95), (1.08, 1.86))):
        for s in (-1, 1):
            K.box(f"{name}_pnl{i}{s}", (width - 0.22, 0.012, z1 - z0), (width / 2, s * (t / 2 + 0.004), (z0 + z1) / 2), M["door_frame"], col).parent = leaf
    kn1 = K.sphere(name + "_knob", 0.027, (width - 0.07, t / 2 + 0.04, 0.95), M["chrome"], col, seg=16)
    kn2 = K.sphere(name + "_knob2", 0.027, (width - 0.07, -t / 2 - 0.04, 0.95), M["chrome"], col, seg=16)
    for o in (kn1, kn2):
        o.parent = leaf
    leaf.parent = piv
    piv.rotation_euler = (0, 0, ang + math.radians(open_deg))
    return piv


# ------------------------------------------------------------------ windows
def window(name, cx, M, col, state="closed", grille=True):
    """Aluminium sliding window 1.2 x 1.1 m, sill 0.85, in the facade; outer white iron grille 15 cm outside
    the glass (vertical bars every 12 cm + one horizontal band of curl motifs). state: closed | open."""
    objs = []
    x0, x1 = cx - WIN_W / 2, cx + WIN_W / 2
    z0, z1 = SILL, SILL + WIN_H
    fr = 0.045
    # outer frame
    for nm, size, loc in (("top", (WIN_W, 0.09, fr), (cx, GLASS_Y, z1 - fr / 2)),
                          ("bot", (WIN_W, 0.09, fr), (cx, GLASS_Y, z0 + fr / 2)),
                          ("l", (fr, 0.09, WIN_H), (x0 + fr / 2, GLASS_Y, (z0 + z1) / 2)),
                          ("r", (fr, 0.09, WIN_H), (x1 - fr / 2, GLASS_Y, (z0 + z1) / 2))):
        objs.append(K.box(f"{name}_fr_{nm}", size, loc, M["alu"], col))
    # inner sill (tiled ledge) and outer sill
    objs.append(K.box(f"{name}_sill_in", (WIN_W + 0.1, 0.12, 0.03), (cx, FACADE_Y - 0.03, z0 - 0.015), M["white_enamel"], col))
    objs.append(K.box(f"{name}_sill_out", (WIN_W + 0.1, 0.14, 0.03), (cx, FACADE_Y + 0.25, z0 - 0.03), M["wall"], col))
    # two sashes in two tracks; open = left sash slid behind the right one
    sw = WIN_W / 2 + 0.03
    for i, (sx, sy) in enumerate(((x0 + sw / 2, GLASS_Y - 0.02), (x1 - sw / 2, GLASS_Y + 0.02))):
        if state == "open" and i == 0:
            sx = x1 - sw / 2 - 0.02
        parts = []
        for nm, size, loc in (("t", (sw, 0.03, 0.035), (sx, sy, z1 - fr - 0.0175)),
                              ("b", (sw, 0.03, 0.035), (sx, sy, z0 + fr + 0.0175)),
                              ("l", (0.035, 0.03, WIN_H - 2 * fr), (sx - sw / 2 + 0.0175, sy, (z0 + z1) / 2)),
                              ("r", (0.035, 0.03, WIN_H - 2 * fr), (sx + sw / 2 - 0.0175, sy, (z0 + z1) / 2))):
            parts.append(K.box(f"{name}_sash{i}_{nm}", size, loc, M["alu"], col))
        g = K.box(f"{name}_glass{i}", (sw - 0.06, 0.006, WIN_H - 2 * fr - 0.06), (sx, sy, (z0 + z1) / 2), M["glass"], col)
        g.visible_shadow = False
        parts.append(g)
        objs += parts
    if grille:
        objs += build_grille(name + "_grille", cx, M, col)
    return objs


def build_grille(name, cx, M, col):
    """White-painted iron grille, a shallow cage mounted 15 cm outside the glass."""
    objs = []
    gw, gh = WIN_W + 0.1, WIN_H + 0.1
    x0, x1 = cx - gw / 2, cx + gw / 2
    z0, z1 = SILL - 0.05, SILL + WIN_H + 0.05
    y = GRILLE_Y
    fb = 0.022
    gm = M["grille"]
    for nm, size, loc in (("t", (gw, 0.012, fb), (cx, y, z1)), ("b", (gw, 0.012, fb), (cx, y, z0)),
                          ("l", (fb, 0.012, gh), (x0, y, (z0 + z1) / 2)), ("r", (fb, 0.012, gh), (x1, y, (z0 + z1) / 2))):
        objs.append(K.box(f"{name}_{nm}", size, loc, gm, col))
    # side returns back to the wall (the cage depth) and the top
    for s, xx in (("L", x0), ("R", x1)):
        for k, zz in enumerate((z0, (z0 + z1) / 2, z1)):
            objs.append(K.box(f"{name}_ret{s}{k}", (0.012, GRILLE_Y - FACADE_Y - 0.2 + 0.02, 0.012),
                              (xx, (GRILLE_Y + FACADE_Y + 0.2) / 2, zz), gm, col))
    # vertical bars every 12 cm
    n = int(round(gw / 0.12))
    bars = []
    for i in range(1, n):
        x = x0 + i * gw / n
        bars.append(K.cyl(f"{name}_v{i}", 0.006, gh, (x, y, (z0 + z1) / 2), gm, col, verts=8))
    objs += bars
    # horizontal band of curls at ~0.62 of the height
    zb = z0 + gh * 0.62
    for k, dz in enumerate((-0.06, 0.06)):
        objs.append(K.box(f"{name}_band{k}", (gw, 0.01, 0.016), (cx, y, zb + dz), gm, col))
    for i in range(n):
        xc = x0 + (i + 0.5) * gw / n
        bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.0045, major_segments=20, minor_segments=6,
                                         location=(xc, y, zb), rotation=(math.radians(90), 0, 0))
        tor = bpy.context.active_object
        tor.name = f"{name}_curl{i}"
        tor.data.materials.append(gm)
        for c in tor.users_collection:
            c.objects.unlink(tor)
        col.objects.link(tor)
        objs.append(tor)
    return objs


# ------------------------------------------------------------------ exterior: the block across the lane
def city_backdrop(col, state):
    """A facade across the narrow lane, ~9 m away: dark wall + window grid with a few lit windows
    (warm, cold, TV blue). In morning state: sunlit warm grey with dark windows."""
    m = bpy.data.materials.new("apt_city_" + state)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    out = N["Material Output"]
    N.remove(N["Principled BSDF"])
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    cw, ch = 0.85, 1.15   # window pitch (m)
    def mathn(op, a=None, b=None, va=None, vb=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if a is not None: L.new(a, n.inputs[0])
        if va is not None: n.inputs[0].default_value = va
        if b is not None: L.new(b, n.inputs[1])
        if vb is not None: n.inputs[1].default_value = vb
        return n.outputs[0]
    ux = mathn("DIVIDE", sep.outputs["X"], vb=cw)
    uz = mathn("DIVIDE", sep.outputs["Y"], vb=ch)
    cx_ = mathn("FLOOR", ux); cz_ = mathn("FLOOR", uz)
    fx = mathn("SUBTRACT", ux, cx_); fz = mathn("SUBTRACT", uz, cz_)
    mx = mathn("MULTIPLY", mathn("GREATER_THAN", fx, vb=0.18), mathn("LESS_THAN", fx, vb=0.82))
    mz = mathn("MULTIPLY", mathn("GREATER_THAN", fz, vb=0.3), mathn("LESS_THAN", fz, vb=0.72))
    mask = mathn("MULTIPLY", mx, mz)
    comb = N.new("ShaderNodeCombineXYZ"); L.new(cx_, comb.inputs[0]); L.new(cz_, comb.inputs[1]); comb.inputs[2].default_value = 7.3
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; L.new(comb.outputs[0], wn.inputs["Vector"])
    sepc = N.new("ShaderNodeSeparateColor"); L.new(wn.outputs["Color"], sepc.inputs[0])
    lit = mathn("GREATER_THAN", wn.outputs["Value"], vb=0.8 if state == "night" else 2.0)
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = C.srgb("#e8b98a")
    els[1].position = 0.45; els[1].color = C.srgb("#cfd8e6")
    e3 = els.new(0.7); e3.color = C.srgb("#5a7fc0")
    L.new(sepc.outputs[1], ramp.inputs[0])
    em_amt = mathn("MULTIPLY", mask, lit)
    emi = N.new("ShaderNodeEmission"); L.new(ramp.outputs[0], emi.inputs[0])
    st = mathn("MULTIPLY", em_amt, vb=0.16)
    L.new(st, emi.inputs[1])
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    if state == "night":
        bsdf.inputs["Base Color"].default_value = C.srgb("#1a1d22")
        bsdf.inputs["Roughness"].default_value = 0.6
    else:
        wall_ramp = N.new("ShaderNodeMix"); wall_ramp.data_type = "RGBA"
        wall_ramp.inputs[6].default_value = C.srgb("#d8c3a0")
        wall_ramp.inputs[7].default_value = C.srgb("#4a4642")
        L.new(mask, wall_ramp.inputs[0])
        L.new(wall_ramp.outputs[2], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.8
        # sunlit across the lane (the sun is behind our block in this cheat): a warm self-lit wall
        L.new(wall_ramp.outputs[2], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.9
    add = N.new("ShaderNodeAddShader")
    L.new(bsdf.outputs[0], add.inputs[0]); L.new(emi.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs["Surface"])
    o = K.plane("City_facade", (40, 30), (0, 14.0, 4.0), m, col, rot=(math.radians(90), 0, 0))
    # a lower dark band of shop shutters/arcade + rooftop silhouette against the sky
    roof = K.box("City_roofline", (40, 0.4, 0.3), (0, 12.8, 17.5), C.mat("apt_roofline", "#101215", 0.7), col)
    o.visible_shadow = False
    roof.visible_shadow = False
    return o


# ------------------------------------------------------------------ furniture & props
def round_table(col, M):
    top = lathe("Table_top", [(0.0, 0.0), (TABLE_R - 0.01, 0.0), (TABLE_R, 0.012), (TABLE_R, 0.026), (TABLE_R - 0.01, 0.035), (0.0, 0.035)],
                M["table_wood"], col, seg=64, loc=(T.x, T.y, T.z - 0.035))
    apron = lathe("Table_apron", [(TABLE_R - 0.07, -0.08), (TABLE_R - 0.06, -0.08), (TABLE_R - 0.06, 0.0)], M["table_wood"], col, seg=48,
                  loc=(T.x, T.y, T.z - 0.035))
    legs = []
    for i in range(4):
        a = math.radians(45 + 90 * i)
        lx, ly = T.x + 0.3 * math.cos(a), T.y + 0.3 * math.sin(a)
        legs.append(K.box(f"Table_leg{i}", (0.045, 0.045, T.z - 0.04), (lx, ly, (T.z - 0.04) / 2), M["table_wood"], col))
    return top


def chair(name, x, y, rot_deg, col, M, back=True):
    """Simple wooden dining chair, seat 0.44 high; faces -Y at rot 0 (like the characters)."""
    parts = []
    parts.append(K.box(name + "_seat", (0.42, 0.40, 0.035), (0, 0, 0.44), M["chair_wood"], col, bevel=0.006))
    for i, (lx, ly) in enumerate(((-0.18, -0.17), (0.18, -0.17), (-0.18, 0.17), (0.18, 0.17))):
        h = 0.44 if ly < 0 or not back else 0.92
        parts.append(K.box(f"{name}_leg{i}", (0.032, 0.032, h), (lx, ly, h / 2), M["chair_wood"], col))
    if back:
        parts.append(K.box(name + "_rail", (0.40, 0.025, 0.09), (0, 0.175, 0.86), M["chair_wood"], col, bevel=0.004))
        parts.append(K.box(name + "_rail2", (0.40, 0.02, 0.05), (0, 0.175, 0.66), M["chair_wood"], col))
    for i, (lx, ly, sz) in enumerate(((0, -0.17, (0.36, 0.02, 0.025)), (0, 0.17, (0.36, 0.02, 0.025)))):
        parts.append(K.box(f"{name}_str{i}", sz, (lx, ly, 0.18), M["chair_wood"], col))
    root = group(name, parts, (0, 0, 0), col)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    return root


def rice_cooker(name, loc, col, M, rot_deg=0.0):
    """Tatung-style electric pot: red enamel body, steel rim, domed lid, black knob, side handles, a front
    switch and the orange pilot light. Origin at the base centre; front faces -Y at rot 0."""
    parts = []
    body = lathe(name + "_body", [(0.0, 0.0), (0.118, 0.0), (0.128, 0.012), (0.132, 0.06), (0.132, 0.17), (0.128, 0.19), (0.12, 0.195)],
                 M["tatung"], col, seg=48)
    rim = lathe(name + "_rim", [(0.118, 0.19), (0.126, 0.192), (0.126, 0.205), (0.112, 0.208)], M["steel"], col, seg=48)
    lid = lathe(name + "_lid", [(0.122, 0.203), (0.118, 0.215), (0.095, 0.245), (0.05, 0.262), (0.0, 0.265)], M["tatung"], col, seg=48)
    knob = lathe(name + "_knob", [(0.0, 0.262), (0.018, 0.262), (0.022, 0.28), (0.012, 0.29), (0.0, 0.292)], M["black_plastic"], col, seg=24)
    foot = lathe(name + "_foot", [(0.0, -0.01), (0.105, -0.01), (0.11, 0.004), (0.0, 0.004)], M["black_plastic"], col, seg=32)
    parts += [body, rim, lid, knob, foot]
    for s in (-1, 1):
        h = K.box(f"{name}_handle{s}", (0.03, 0.06, 0.022), (s * 0.145, 0, 0.175), M["black_plastic"], col, bevel=0.006)
        parts.append(h)
    panel = K.box(name + "_panel", (0.06, 0.02, 0.05), (0, -0.13, 0.055), M["black_plastic"], col, bevel=0.004)
    sw = K.box(name + "_switch", (0.022, 0.012, 0.03), (0.012, -0.142, 0.058), M["white_enamel"], col, bevel=0.003)
    pilot = K.sphere(name + "_pilot", 0.0055, (-0.016, -0.141, 0.062), C.emissive(name + "_pilot_m", "#ff8a2a", 60.0), col, seg=12)
    parts += [panel, sw, pilot]
    root = group(name, parts, (0, 0, 0), col)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    return root, pilot


def bowl(name, loc, col, M, r=0.058, h=0.055, mat=None, fill=None):
    prof = [(0.0, 0.0), (r * 0.48, 0.0), (r * 0.5, 0.008), (r * 0.62, 0.008), (r * 0.9, h * 0.55), (r, h), (r - 0.004, h + 0.002),
            (r * 0.86, h * 0.6), (r * 0.5, h * 0.18), (0.0, h * 0.15)]
    o = lathe(name, prof, mat or M["porcelain"], col, seg=36, loc=loc)
    if fill:
        f = lathe(name + "_fill", [(0.0, h * 0.75), (r * 0.82, h * 0.72), (r * 0.9, h * 0.68)], fill, col, seg=36, loc=loc)
        f.parent = o
        f.location = (0, 0, 0)
    return o


def plate(name, loc, col, M, r=0.11, mat=None):
    prof = [(0.0, 0.0), (r * 0.55, 0.0), (r * 0.6, 0.006), (r * 0.62, 0.006), (r * 0.95, 0.017), (r, 0.02), (r - 0.003, 0.022),
            (r * 0.93, 0.019), (r * 0.6, 0.009), (0.0, 0.009)]
    return lathe(name, prof, mat or M["porcelain"], col, seg=48, loc=loc)


def wedge(name, kind, col, M, size=0.055, seed=0):
    """A fruit wedge (quarter of an ellipsoid): skin outside, flesh on the cut faces. Origin at the core edge,
    lying on its back with the skin up."""
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size * 0.55, v.co.y * size * 0.55, v.co.z * size * 0.5))
    # cut a wedge: keep 0 <= angle <= 75 deg around Z
    for nrm in (Vector((0, -1, 0)), Vector((-math.sin(math.radians(75)), math.cos(math.radians(75)), 0))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=nrm, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            try:
                bmesh.ops.contextual_create(bm, geom=edges)
            except Exception:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    skin, flesh = (M["apple_skin"], M["apple_flesh"]) if kind == "apple" else (M["guava_skin"], M["guava_flesh"])
    me.materials.append(skin)
    me.materials.append(flesh)
    for p in me.polygons:
        # flat cut faces -> flesh
        n = p.normal
        flat = abs(n.y + 1) < 0.08 or abs(n.dot(Vector((-math.sin(math.radians(75)), math.cos(math.radians(75)), 0))) - 1) < 0.08
        p.material_index = 1 if flat else 0
        p.use_smooth = not flat
    # lay it skin-up: the wedge's outer arc points +Z
    o.rotation_euler = (0, math.radians(-90), math.radians(rnd.uniform(-10, 10)))
    return o


def fruit_plate(name, loc, col, M, seed=11):
    """A plate of cut guava and apple wedges with a couple of toothpicks."""
    rnd = random.Random(seed)
    pl = plate(name, (0, 0, 0), col, M, r=0.105)
    items = [pl]
    for i in range(7):
        kind = "guava" if i % 2 == 0 else "apple"
        w = wedge(f"{name}_w{i}", kind, col, M, size=0.06 if kind == "guava" else 0.055, seed=seed + i)
        a = math.radians(i * 360 / 7 + rnd.uniform(-8, 8))
        w.location = (0.05 * math.cos(a), 0.05 * math.sin(a), 0.012)
        w.rotation_euler.z = a + math.radians(rnd.uniform(-15, 15))
        w.rotation_euler.x = math.radians(rnd.uniform(-8, 8))
        items.append(w)
    for k in range(2):
        tp = K.cyl(f"{name}_pick{k}", 0.0012, 0.06, (0.02 - 0.04 * k, 0.01, 0.045), M["chopstick"], col, rot=(math.radians(70), 0, math.radians(30 + 50 * k)), verts=6)
        items.append(tp)
    for it in items[1:]:
        it.parent = pl
    pl.location = loc
    return pl


def chopsticks(name, loc, rot_deg, col, M):
    """A pair of chopsticks lying flat, pointing along rot_deg (world yaw). The root's local Z is the stick axis."""
    a = K.cyl(name + "_a", 0.0035, 0.23, (0, 0, 0), M["chopstick"], col, verts=8)
    b = K.cyl(name + "_b", 0.0035, 0.23, (0.011, 0, 0), M["chopstick"], col, rot=(0, math.radians(1.5), 0), verts=8)
    b.parent = a
    a.location = loc
    a.rotation_euler = Euler((0, math.radians(90), 0), "XYZ")
    a.rotation_euler.rotate(Euler((0, 0, math.radians(rot_deg)), "XYZ"))
    return a


def thermos(name, loc, col, M):
    """Steel food thermos (soup jar) with a cup-lid. Origin at the base."""
    sm = _m("thermos_steel", lambda: C.mat("apt_thermos_steel", "#c9ccd0", 0.42, metal=0.75))
    body = lathe(name, [(0.0, 0.0), (0.044, 0.0), (0.049, 0.008), (0.049, 0.145), (0.046, 0.153), (0.041, 0.157)], sm, col, seg=40)
    band = lathe(name + "_band", [(0.0495, 0.05), (0.051, 0.058), (0.051, 0.085), (0.0495, 0.093)], _m("thermos_band", lambda: C.mat("apt_thermos_band", "#2f4a5e", 0.5)), col, seg=40)
    lid = lathe(name + "_lid", [(0.042, 0.155), (0.047, 0.161), (0.047, 0.205), (0.043, 0.21), (0.0, 0.212)], sm, col, seg=40)
    for o in (band, lid):
        o.parent = body
    body.location = loc
    return body, lid


def soy_bottle(name, loc, col, M):
    glass = lathe(name, [(0.0, 0.0), (0.034, 0.0), (0.037, 0.01), (0.037, 0.14), (0.03, 0.17), (0.016, 0.2), (0.014, 0.225)],
                  M["soy"], col, seg=36)
    label = lathe(name + "_label", [(0.0375, 0.04), (0.0378, 0.045), (0.0378, 0.11), (0.0375, 0.115)], M["label"], col, seg=36)
    cap = lathe(name + "_cap", [(0.0, 0.245), (0.017, 0.245), (0.017, 0.22), (0.0155, 0.218)], M["red_cap"], col, seg=24)
    for o in (label, cap):
        o.parent = glass
    glass.location = loc
    return glass


def workbook(name, size, loc, mat, col, M, rot=0.0):
    """A closed workbook: cover box + paper edge inset."""
    w, d, h = size
    cover = K.box(name, (w, d, h), loc, mat, col, rot=(0, 0, rot))
    return cover


def book_stack(name, base, n, col, M, seed=1, w=0.21, d=0.29, rot=0.0, jitter=0.012):
    rnd = random.Random(seed)
    bm_ = book_mats()
    z = base[2]
    objs = []
    for i in range(n):
        h = rnd.uniform(0.008, 0.03)
        bw, bd = w * rnd.uniform(0.85, 1.05), d * rnd.uniform(0.85, 1.03)
        o = workbook(f"{name}_{i}", (bw, bd, h), (base[0] + rnd.uniform(-jitter, jitter), base[1] + rnd.uniform(-jitter, jitter), z + h / 2),
                     bm_[rnd.randrange(len(bm_))], col, M, rot=rot + math.radians(rnd.uniform(-4, 4)))
        objs.append(o)
        z += h
    return objs, z


def open_book(name, loc, col, M, rot=0.0, w=0.21, d=0.29):
    """An open exam workbook lying flat: two pages with a slight valley at the spine (pages run along +-X)."""
    pm = M["paper"]
    l = K.box(name + "_L", (w, d, 0.006), (-w / 2 - 0.002, 0, 0.003), pm, col, rot=(0, math.radians(-3), 0))
    r = K.box(name + "_R", (w, d, 0.006), (w / 2 + 0.002, 0, 0.003), pm, col, rot=(0, math.radians(3), 0))
    # faint printed blocks (illegible, broad) on the pages
    ink = _m("ink", lambda: C.mat("apt_ink", "#9a9a96", 0.8))
    for side, ob in ((-1, l), (1, r)):
        for k in range(6):
            blk = K.box(f"{name}_ink{side}{k}", (w * 0.72, 0.012, 0.0005), (side * (w / 2 + 0.002), 0.1 - k * 0.04, 0.0065), ink, col)
            blk.parent = ob
            blk.matrix_parent_inverse = ob.matrix_world.inverted()
    root = group(name, [l, r], (0, 0, 0), col)
    root.location = loc
    root.rotation_euler = (0, 0, rot)
    return root


def pencil(name, col, M):
    m = _m("pencil", lambda: C.mat("apt_pencil", "#d9a521", 0.5))
    p = K.cyl(name, 0.0035, 0.17, (0, 0, 0), m, col, verts=6)
    tip = K.cyl(name + "_tip", 0.0018, 0.015, (0, 0, -0.092), M["chopstick"], col, verts=6)
    tip.parent = p
    return p


def desk_lamp(name, base_loc, head_loc, col, M):
    """White LED desk lamp: round base, arm, flat head with an emissive panel + a cold spot light."""
    lm = _m("lamp_white", lambda: C.mat("apt_lamp", "#e9e9e6", 0.35))
    base = lathe(name + "_base", [(0.0, 0.0), (0.075, 0.0), (0.078, 0.01), (0.07, 0.022), (0.0, 0.024)], lm, col, seg=36, loc=base_loc)
    b = Vector(base_loc) + Vector((0, 0, 0.02))
    elbow = Vector((b.x, b.y + 0.02, head_loc[2] - 0.02))
    h = Vector(head_loc)
    objs = [base]
    for i, (p, q) in enumerate(((b, elbow), (elbow, h))):
        d = q - p
        o = K.cyl(f"{name}_arm{i}", 0.008, d.length, (p + q) / 2, lm, col, verts=12)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        objs.append(o)
    hd = h - elbow
    ang = math.atan2(hd.y, hd.x)
    head = K.box(name + "_head", (0.2, 0.05, 0.018), (h.x, h.y, h.z), lm, col, rot=(0, 0, ang), bevel=0.005)
    head.visible_shadow = False
    panel = K.box(name + "_panel", (0.17, 0.035, 0.002), (h.x, h.y, h.z - 0.0095), C.emissive(name + "_led", "#f2f6ff", 18.0), col, rot=(0, 0, ang))
    panel.visible_shadow = False
    objs += [head, panel]
    panel["pos"] = (h.x, h.y, h.z - 0.0095)   # K.box applies transforms: origin is at the world origin
    return objs, panel


def hood(col, M):
    """Range hood above the stove on the kitchen west wall: steel box + chimney, a small warm bulb at its
    south end (the only warm light in the film's first act)."""
    kx0 = KIT[0]
    y0, y1 = -0.02, 0.78
    hz0 = 1.66
    sm = M["steel_brushed"]
    body = K.box("Hood_body", (0.52, y1 - y0, 0.16), (kx0 + 0.26, (y0 + y1) / 2, hz0 + 0.08), sm, col, bevel=0.006)
    lip = K.box("Hood_lip", (0.04, y1 - y0, 0.05), (kx0 + 0.5, (y0 + y1) / 2, hz0 + 0.025), sm, col)
    chim = K.box("Hood_chim", (0.26, 0.3, CEIL - hz0 - 0.16), (kx0 + 0.13, (y0 + y1) / 2, (hz0 + 0.16 + CEIL) / 2), sm, col)
    filt = K.box("Hood_filter", (0.42, y1 - y0 - 0.12, 0.004), (kx0 + 0.25, (y0 + y1) / 2 + 0.03, hz0 - 0.001), _m("filter", lambda: C.mat("apt_filter", "#2a2a2a", 0.5, metal=0.6)), col)
    bulb_cov = K.box("Hood_bulbcover", (0.07, 0.07, 0.006), (HOOD_BULB.x, HOOD_BULB.y, hz0 - 0.002), _m("bulbglass", lambda: C.mat("apt_bulbglass", "#fff0d8", 0.3)), col)
    bulb = K.sphere("Hood_bulb", 0.016, (HOOD_BULB.x, HOOD_BULB.y, hz0 - 0.012), C.emissive("Hood_bulb_m", "#ffb867", 40.0), col, seg=12)
    bulb.visible_shadow = False
    sw = K.box("Hood_switches", (0.012, 0.12, 0.025), (kx0 + 0.52, 0.45, hz0 + 0.06), M["black_plastic"], col)
    return body, bulb


def kitchen(col, M, state):
    kx0, kx1, ky0, ky1 = KIT
    # west counter: sink + stove
    cd = 0.6
    cab = K.box("Kit_cabinet_w", (cd - 0.03, 1.95, 0.84), (kx0 + cd / 2, -0.3, 0.42), _m("kitcab", lambda: C.mat("apt_kitcab", "#a7a99f", 0.55)), col)
    top_y0, top_y1 = -1.3, 0.72
    # steel counter top with a sink cut
    sx0, sx1 = SINK.x - 0.24, SINK.x + 0.24
    sy0, sy1 = SINK.y - 0.2, SINK.y + 0.2
    st = M["steel"]
    K.box("Kit_top_a", (cd, sy0 - top_y0, 0.04), (kx0 + cd / 2, (top_y0 + sy0) / 2, 0.88), st, col)
    K.box("Kit_top_b", (cd, top_y1 - sy1, 0.04), (kx0 + cd / 2, (sy1 + top_y1) / 2, 0.88), st, col)
    K.box("Kit_top_c", (sx0 - kx0, sy1 - sy0, 0.04), ((kx0 + sx0) / 2, SINK.y, 0.88), st, col)
    K.box("Kit_top_d", (kx0 + cd - sx1, sy1 - sy0, 0.04), ((sx1 + kx0 + cd) / 2, SINK.y, 0.88), st, col)
    # basin
    bd = 0.2
    basin = _m("basin", lambda: C.mat("apt_basin", "#7d8084", 0.38, metal=0.8))
    K.box("Sink_floor", (sx1 - sx0, sy1 - sy0, 0.01), (SINK.x, SINK.y, 0.9 - bd), basin, col)
    for nm, size, loc in (("n", (sx1 - sx0, 0.01, bd), (SINK.x, sy1, 0.9 - bd / 2)), ("s", (sx1 - sx0, 0.01, bd), (SINK.x, sy0, 0.9 - bd / 2)),
                          ("w", (0.01, sy1 - sy0, bd), (sx0, SINK.y, 0.9 - bd / 2)), ("e", (0.01, sy1 - sy0, bd), (sx1, SINK.y, 0.9 - bd / 2))):
        K.box("Sink_" + nm, size, loc, st, col)
    K.cyl("Sink_drain", 0.03, 0.004, (SINK.x, SINK.y, 0.9 - bd + 0.006), M["chrome"], col, verts=24)
    # tap: a gooseneck from the back ledge
    tx, ty = kx0 + 0.07, SINK.y + 0.06
    K.cyl("Tap_base", 0.02, 0.05, (tx, ty, 0.925), M["chrome"], col, verts=16)
    K.cyl("Tap_riser", 0.011, 0.26, (tx, ty, 1.08), M["chrome"], col, verts=16)
    spout = K.cyl("Tap_spout", 0.01, 0.2, (tx + 0.1, ty, 1.205), M["chrome"], col, rot=(0, math.radians(90), 0), verts=16)
    K.cyl("Tap_nozzle", 0.012, 0.03, (tx + 0.195, ty, 1.19), M["chrome"], col, verts=16)
    handle = K.box("Tap_handle", (0.07, 0.014, 0.01), (tx + 0.02, ty, 1.215), M["chrome"], col)
    nozzle = Vector((tx + 0.195, ty, 1.175))
    # stove
    K.box("Stove", (0.5, 0.56, 0.08), (kx0 + 0.29, 0.38, 0.94), _m("stove", lambda: C.mat("apt_stove", "#1d1d1f", 0.35)), col, bevel=0.01)
    for i, yy in enumerate((0.25, 0.52)):
        lathe(f"Burner{i}", [(0.0, 0.0), (0.075, 0.0), (0.075, 0.01), (0.04, 0.02), (0.0, 0.02)], M["steel"], col, seg=24, loc=(kx0 + 0.3, yy, 0.98))
    wok = lathe("Wok", [(0.0, 0.0), (0.08, 0.004), (0.15, 0.05), (0.165, 0.09), (0.16, 0.092), (0.145, 0.055), (0.075, 0.01), (0.0, 0.006)],
                _m("wok", lambda: C.mat("apt_wok", "#232323", 0.45, metal=0.8)), col, seg=40, loc=(kx0 + 0.3, 0.25, 1.0))
    # dish rack + bowls on the counter left of the sink (south)
    rack = K.box("Rack", (0.36, 0.42, 0.012), (kx0 + 0.3, -0.98, 0.905), M["steel"], col)
    for i in range(4):
        b = bowl(f"Rack_bowl{i}", (kx0 + 0.18 + 0.08 * i, -0.98, 0.95), col, M, r=0.058)
        b.rotation_euler = (0, math.radians(75), 0)
    # bowls in the basin (being washed) + one in her hand handled by the shot
    for i, (dx, dy) in enumerate(((-0.06, -0.08), (0.05, 0.06), (0.0, -0.02))):
        bowl(f"Sink_bowl{i}", (SINK.x + dx, SINK.y + dy, 0.9 - bd + 0.012 + 0.02 * i), col, M, r=0.058)
    # window above the sink (black at night) on the west wall
    win_mat = M["glass_dark"] if state != "morning" else M["glass"]
    K.box("Kit_window_glass", (0.006, 0.9, 0.85), (kx0 - 0.06, -0.475, 1.5), win_mat, col)
    for nm, size, loc in (("t", (0.08, 0.95, 0.04), (kx0 - 0.04, -0.475, 1.93)), ("b", (0.08, 0.95, 0.04), (kx0 - 0.04, -0.475, 1.07)),
                          ("m", (0.06, 0.03, 0.85), (kx0 - 0.04, -0.475, 1.5))):
        K.box("Kit_window_" + nm, size, loc, M["alu"], col)
    # hood + wall cabinets
    hood_body, bulb = hood(col, M)
    K.box("Kit_wallcab", (0.34, 0.95, 0.6), (kx0 + 0.17, -0.95 - 0.0, 2.25), _m("kitcab", lambda: C.mat("apt_kitcab", "#a7a99f", 0.55)), col)
    # fridge in the NE corner, small table + stool, a calendar block on the east wall
    K.box("Fridge", (0.6, 0.62, 1.55), (kx1 - 0.32, ky1 - 0.36 - 0.05, 0.775), _m("fridge", lambda: C.mat("apt_fridge", "#d8d5ca", 0.3)), col, bevel=0.02)
    K.box("Fridge_handle", (0.02, 0.03, 0.4), (kx1 - 0.63, ky1 - 0.15, 1.1), M["chrome"], col)
    K.box("Kit_counter_e", (0.55, 1.4, 0.86), (kx1 - 0.28, -1.0, 0.43), _m("kitcab", lambda: C.mat("apt_kitcab", "#a7a99f", 0.55)), col)
    K.box("Kit_counter_e_top", (0.58, 1.42, 0.03), (kx1 - 0.29, -1.0, 0.875), M["counter"], col)
    jar = lathe("Kit_jar", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.16), (0.04, 0.2), (0.0, 0.2)], _m("jar", lambda: C.mat("apt_jar", "#b47b45", 0.25)), col, seg=24,
                loc=(kx1 - 0.25, -0.75, 0.89))
    rc, _ = rice_cooker("Kit_ricecooker2", (kx1 - 0.3, -1.35, 0.89), col, M, rot_deg=-90)
    return {"nozzle": nozzle, "bulb": bulb, "tap_handle": handle}


def rain(name, bounds_min, bounds_max, count=6000, speed=9.0, length=0.35, color="#cfd8e6", strength=0.8,
         seed=3, col=None, wind=(0.4, 0.0)):
    """Local copy of kit.rain: in Blender 5.2 the Mesh Line node's END_POINTS end socket is named "Offset"
    (kit.rain asks for "End Location" and raises KeyError). Same seek-safe streak rain otherwise."""
    mn, mx = Vector(bounds_min), Vector(bounds_max)
    size = mx - mn
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = mn
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(count):
        bm.verts.new((rnd.random() * size.x, rnd.random() * size.y, rnd.random() * size.z))
    bm.to_mesh(me)
    bm.free()
    mod = o.modifiers.new("Rain", "NODES")
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    pos = N.new("GeometryNodeInputPosition")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    sf = N.new("GeometryNodeInputSceneTime")
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = speed
    L.new(sf.outputs["Seconds"], mul.inputs[0])
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    L.new(sep.outputs["Z"], sub.inputs[0]); L.new(mul.outputs[0], sub.inputs[1])
    mod_ = N.new("ShaderNodeMath"); mod_.operation = "FLOORED_MODULO"; mod_.inputs[1].default_value = size.z
    L.new(sub.outputs[0], mod_.inputs[0])
    wx = N.new("ShaderNodeMath"); wx.operation = "MULTIPLY_ADD"; wx.inputs[1].default_value = wind[0] / max(speed, 0.1)
    L.new(mod_.outputs[0], wx.inputs[0]); L.new(sep.outputs["X"], wx.inputs[2])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(wx.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(mod_.outputs[0], comb.inputs["Z"])
    setp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
    line = N.new("GeometryNodeMeshLine"); line.mode = "END_POINTS"
    line.inputs["Count"].default_value = 2
    end_sock = line.inputs.get("End Location") or line.inputs["Offset"]
    end_sock.default_value = (wind[0] / max(speed, 0.1) * length, 0, length)
    m2c = N.new("GeometryNodeMeshToCurve"); L.new(line.outputs[0], m2c.inputs[0])
    prof = N.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4; prof.inputs["Radius"].default_value = 0.0018
    c2m = N.new("GeometryNodeCurveToMesh"); L.new(m2c.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    inst = N.new("GeometryNodeInstanceOnPoints")
    mesh2pts = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], mesh2pts.inputs[0])
    L.new(mesh2pts.outputs[0], inst.inputs["Points"]); L.new(c2m.outputs[0], inst.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial")
    rm = bpy.data.materials.new(name + "_mat"); rm.use_nodes = True
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = C.srgb(color)
    rb.inputs["Emission Color"].default_value = C.srgb(color); rb.inputs["Emission Strength"].default_value = strength
    rb.inputs["Alpha"].default_value = 0.35
    rb.inputs["Roughness"].default_value = 0.1
    rm.surface_render_method = "BLENDED"
    sm.inputs["Material"].default_value = rm
    real = N.new("GeometryNodeRealizeInstances")
    L.new(inst.outputs[0], real.inputs[0]); L.new(real.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], go.inputs[0])
    mod.node_group = ng
    o.visible_shadow = False
    return o


def water_stream(name, top, length, col, radius=0.005):
    """A thin running-water stream: a cylinder with a scrolling noise in a glassy emissive-tinted material.
    Returns the object (scale X/Y to thicken it)."""
    o = K.cyl(name, radius, length, (top[0], top[1], top[2] - length / 2), None, col, verts=12)
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb("#dfe8ee")
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (30, 30, 6)
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 4.0; noise.inputs["Detail"].default_value = 3
    L.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(noise.outputs["Fac"], ramp.inputs[0])
    L.new(ramp.outputs[0], b.inputs["Alpha"])
    b.inputs["Emission Color"].default_value = C.srgb("#ffd6a0")
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.35
    L.new(noise.outputs["Fac"], em.inputs[0]); L.new(em.outputs[0], b.inputs["Emission Strength"])
    m.surface_render_method = "BLENDED"
    o.data.materials.append(m)
    o.visible_shadow = False
    # scroll the noise downward with time (keyframed mapping location, linear extrapolation)
    sock = mp.inputs["Location"]
    sock.default_value = (0, 0, 0)
    sock.keyframe_insert("default_value", frame=0)
    sock.default_value = (0, 0, 2.0 * 6)
    sock.keyframe_insert("default_value", frame=24)
    if nt.animation_data and nt.animation_data.action:
        for fc in A._fcurves(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.extrapolation = "LINEAR"
    return o


def steam(name, loc, radius=0.08, height=0.35, density=0.6, color="#ffffff", col=None, speed=0.12):
    """Rising steam: a small volume cylinder whose density is a noise scrolled upward with time and faded
    toward the top and sides. Deterministic."""
    o = K.cyl(name, radius, height, (loc[0], loc[1], loc[2] + height / 2), None, col, verts=16)
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = C.srgb(color)
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (14, 14, 6)
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 4
    noise.inputs["Distortion"].default_value = 0.6
    L.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = N.new("ShaderNodeMapRange"); ramp.inputs["From Min"].default_value = 0.45; ramp.inputs["From Max"].default_value = 0.75
    L.new(noise.outputs["Fac"], ramp.inputs["Value"])
    # vertical fade: object z in [-h/2, h/2]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    fz = N.new("ShaderNodeMapRange"); fz.inputs["From Min"].default_value = -height / 2; fz.inputs["From Max"].default_value = height / 2
    fz.inputs["To Min"].default_value = 1.0; fz.inputs["To Max"].default_value = 0.0
    L.new(sep.outputs["Z"], fz.inputs["Value"])
    # radial fade
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    cxy = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs["X"], cxy.inputs[0]); L.new(sep.outputs["Y"], cxy.inputs[1])
    L.new(cxy.outputs[0], ln.inputs[0])
    fr = N.new("ShaderNodeMapRange"); fr.inputs["From Min"].default_value = radius * 0.3; fr.inputs["From Max"].default_value = radius
    fr.inputs["To Min"].default_value = 1.0; fr.inputs["To Max"].default_value = 0.0
    L.new(ln.outputs["Value"], fr.inputs["Value"])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(ramp.outputs[0], m1.inputs[0]); L.new(fz.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(fr.outputs[0], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = density
    L.new(m2.outputs[0], m3.inputs[0]); L.new(m3.outputs[0], v.inputs["Density"])
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    sock = mp.inputs["Location"]
    sock.default_value = (0, 0, 0)
    sock.keyframe_insert("default_value", frame=0)
    sock.default_value = (0, 0, -speed * 6 * 1.0)
    sock.keyframe_insert("default_value", frame=24)
    if nt.animation_data and nt.animation_data.action:
        for fc in A._fcurves(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.extrapolation = "LINEAR"
    return o


def shoe(name, kind, col, M, length=0.27):
    """A simple shoe: rounded hull (sole + upper) with a dark opening; origin at heel-bottom centre,
    toe toward -Y. kind: 'leather' (father), 'flat' (mother / hers), 'slipper'."""
    mat = {"leather": M["shoe_leather"], "flat": M["shoe_black"], "slipper": M["slipper"], "flat_brown": _m("shoe_brown", lambda: C.mat("apt_shoe_brown", "#4a3426", 0.45))}[kind]
    w = length * 0.36
    sole = K.box(name, (w, length, 0.02), (0, -length / 2, 0.01), M["rubber"] if kind != "slipper" else M["slipper_sole"], col, bevel=0.012)
    hgt = 0.085 if kind == "leather" else 0.05 if kind != "slipper" else 0.03
    up = K.box(name + "_up", (w * 0.96, length * 0.92, hgt), (0, -length * 0.48, 0.02 + hgt / 2), mat, col, bevel=min(0.03, hgt * 0.45))
    for o in (up,):
        sub = o.modifiers.new("Sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        o.parent = sole
    if kind != "slipper":
        hole = K.box(name + "_hole", (w * 0.7, length * 0.45, 0.01), (0, -length * 0.3, 0.02 + hgt - 0.003), _m("shoe_in", lambda: C.mat("apt_shoe_in", "#0b0a09", 0.9)), col, bevel=0.01)
        hole.parent = sole
    return sole


PHONE_SEQ_FRAMES = 528
PHONE_SEQ_G0 = 4260   # global frame of f_0001 (song 177.50 s)


def phone_material_coda(name, S=None):
    """The father's phone screen in the coda: the image sequence textures/phone_screen/f_0001.png ... (640x360,
    frame k = song 177.50 + (k-1)/24 s, synced to the shot via S.g0) if present, else the still
    textures/phone_screen.png, else a warm gold emissive placeholder. UVs are set by coda_phone() so the
    16:9 image plays LANDSCAPE, letterboxed (extension CLIP -> black bars). Returns (material, kind)."""
    seq_dir = os.path.join(TEX, "phone_screen")
    still = os.path.join(TEX, "phone_screen.png")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
    kind = "placeholder"
    img = None
    first = os.path.join(seq_dir, "f_0001.png")
    if os.path.exists(first):
        try:
            img = bpy.data.images.load(first, check_existing=True)
            img.source = "SEQUENCE"
            kind = ("sequence", PHONE_SEQ_FRAMES)
        except Exception:
            img = None
    if img is None and os.path.exists(still):
        img = bpy.data.images.load(still, check_existing=True)
        kind = "still"
    if img is not None:
        t = N.new("ShaderNodeTexImage")
        t.image = img
        t.extension = "CLIP"
        t.interpolation = "Cubic"
        if kind != "still":
            iu = t.image_user
            iu.frame_start = 1
            iu.frame_duration = PHONE_SEQ_FRAMES
            iu.frame_offset = (S.g0 - S.H - PHONE_SEQ_G0) if S is not None else 0
            iu.use_auto_refresh = True
            iu.use_cyclic = False
        L.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 2.4
        m["screen_node"] = t.name
    else:
        # placeholder: a warm gold field with a small dark-red figure shape and a bright stage pool
        tc = N.new("ShaderNodeTexCoord")
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
        grad = N.new("ShaderNodeValToRGB")
        grad.color_ramp.elements[0].color = C.srgb("#3a1a08"); grad.color_ramp.elements[0].position = 0.0
        grad.color_ramp.elements[1].color = C.srgb("#ffc261"); grad.color_ramp.elements[1].position = 0.75
        L.new(sep.outputs["Y"], grad.inputs[0])
        # figure: ellipse mask around (0.5, 0.42)
        mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.5, -0.42, 0); mp.inputs["Scale"].default_value = (1, 1, 1)
        L.new(tc.outputs["UV"], mp.inputs["Vector"])
        mp2 = N.new("ShaderNodeVectorMath"); mp2.operation = "MULTIPLY"; mp2.inputs[1].default_value = (9.0, 3.2, 1.0)
        L.new(mp.outputs["Vector"], mp2.inputs[0])
        ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(mp2.outputs[0], ln.inputs[0])
        fig = N.new("ShaderNodeMath"); fig.operation = "LESS_THAN"; fig.inputs[1].default_value = 1.0
        L.new(ln.outputs["Value"], fig.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(fig.outputs[0], mix.inputs[0]); L.new(grad.outputs[0], mix.inputs[6])
        mix.inputs[7].default_value = C.srgb("#7a0c14")
        L.new(mix.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 2.0
    return m, kind


def coda_phone(name, col, S=None):
    """P.phone() with the coda screen material swapped in, UVs laid out for LANDSCAPE playback: the image's
    horizontal runs along the phone's local +Y (long axis), its vertical along local -X. Prop the phone with
    its long axis horizontal. Returns (phone root, kind)."""
    ph = P.phone(name, screen_color="#ffcf7a", screen_strength=2.0, col=col)
    scr = bpy.data.objects[name + "_scr"]
    m, kind = phone_material_coda(name + "_coda_screen", S)
    scr.data.materials.clear()
    scr.data.materials.append(m)
    me = scr.data
    uv = me.uv_layers.active or me.uv_layers.new()
    sw, sh = 0.066, 0.142           # screen size (x, y) local
    vid_w = sw * 16 / 9             # 16:9 image filling the short side
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = (co.y + vid_w / 2) / vid_w
            v = (-co.x + sw / 2) / sw
            uv.data[li].uv = (u, v)
    return ph, kind


# ------------------------------------------------------------------ the set
def build(S, state="night", hall_light=False, kitchen_slab=False, with_rain=True, d2_open=100.0, front_door_open=0.0,
          haze=True, ring_on=True, lamp_on=True, hood_on=True, front_hinge="south"):
    """Build the apartment. state: 'night' | 'morning'. Returns env (anchors + handles)."""
    _MATS.clear()
    col = K.collection("Apartment")
    M = mats()
    morning = state == "morning"
    C.world(S.sc, (0.004, 0.005, 0.008) if not morning else (0.05, 0.05, 0.05), 1.0)
    build_architecture(col, M)
    env = {"state": state, "col": col, "M": M}
    # ---- windows
    window("W1", W1_X, M, col, "open" if morning else "closed")
    window("W2", W2_X, M, col, "closed")
    city_backdrop(col, state)
    # ---- dining room
    round_table(col, M)
    chairs = {}
    for k, (x, y, r) in SEATS.items():
        chairs[k] = chair("Chair_" + k, x + 0.08 * math.sin(math.radians(r)) * 0, y, r, col, M)
    env["chairs"] = chairs
    # rice-cooker cabinet beside the table (west)
    cab_xy = (T.x - 0.7, T.y - 0.32)
    K.box("RC_cabinet", (0.46, 0.42, 0.7), (cab_xy[0], cab_xy[1], 0.35), M["cabinet"], col, bevel=0.008)
    rc, pilot = rice_cooker("RiceCooker", (cab_xy[0] + 0.02, cab_xy[1] + 0.0, 0.705), col, M, rot_deg=115)
    env["pilot"] = pilot
    # open shelf unit on the hall's south wall, behind her seat as seen from the father's place: "shelves like bars"
    shm = M["cabinet"]
    sx0, sx1 = -1.6, -0.36
    sy = HALL_Y0 + 0.01
    K.box("Shelf_back", (sx1 - sx0, 0.02, 1.85), ((sx0 + sx1) / 2, sy, 0.925), shm, col)
    nv = 6
    for i in range(nv + 1):
        K.box(f"Shelf_v{i}", (0.022, 0.28, 1.85), (sx0 + i * (sx1 - sx0) / nv, sy + 0.14, 0.925), shm, col)
    for j in range(6):
        K.box(f"Shelf_h{j}", (sx1 - sx0, 0.28, 0.02), ((sx0 + sx1) / 2, sy + 0.14, 0.01 + j * 0.366), shm, col)
    rnd = random.Random(4)
    bmats = book_mats()
    for j in range(1, 5):
        x = sx0 + 0.03
        while x < sx1 - 0.05:
            w = rnd.uniform(0.02, 0.045)
            if rnd.random() < 0.8:
                h = rnd.uniform(0.16, 0.3)
                K.box(f"Shelf_bk{j}_{x:.2f}", (w * 0.9, 0.2, h), (x + w / 2, sy + 0.15, 0.02 + j * 0.366 + h / 2), bmats[rnd.randrange(len(bmats))], col)
            x += w
    K.box("Shelf_box", (0.3, 0.24, 0.2), (sx0 + 0.25, sy + 0.14, 0.02 + 5 * 0.366 + 0.1), _m("cardboard", lambda: C.mat("apt_cardboard", "#9b8463", 0.8)), col)
    # sideboard + old TV (dark) on the dining west wall; calendar block; a wall clock
    K.box("Sideboard", (0.45, 1.3, 0.8), (X_W + 0.24, 4.35, 0.4), M["cabinet"], col, bevel=0.008)
    K.box("TV", (0.4, 0.6, 0.38), (X_W + 0.26, 4.35, 1.0), _m("tv", lambda: C.mat("apt_tv", "#1a1a1c", 0.3)), col, bevel=0.02)
    K.box("TV_screen", (0.005, 0.5, 0.3), (X_W + 0.462, 4.35, 1.0), M["glass_dark"], col)
    K.box("Calendar", (0.005, 0.3, 0.45), (X_MID0 - 0.004, 3.4, 1.55), _m("cal", lambda: C.mat("apt_cal", "#e8e2d2", 0.7)), col)
    K.box("Calendar_red", (0.006, 0.3, 0.06), (X_MID0 - 0.005, 3.4, 1.75), M["red_cap"], col)
    clock = lathe("Clock", [(0.0, 0.0), (0.14, 0.0), (0.15, 0.02), (0.0, 0.025)], _m("clock", lambda: C.mat("apt_clock", "#efece4", 0.4)), col, seg=32,
                  loc=(X_MID0 - 0.03, 4.4, 2.05), rot=(0, math.radians(-90), 0))
    # entry: shoe row + shoe cabinet + front door
    K.box("ShoeCab", (0.35, 0.9, 0.95), (X_W + 0.19, HALL_Y1 - 0.02 + 0.5, 0.475), M["cabinet"], col, bevel=0.008) if False else None
    K.box("ShoeRack", (0.95, 0.3, 0.32), (X_W + 1.2, HALL_Y0 + 0.16, 0.16), M["cabinet"], col, bevel=0.006)
    shoes = {}
    rnd = random.Random(9)
    row = [("father_l", "leather", 0.28), ("father_r", "leather", 0.28), ("mother_l", "flat_brown", 0.24), ("mother_r", "flat_brown", 0.24)]
    for i, (nm, kind, ln) in enumerate(row):
        s = shoe("Shoe_" + nm, kind, col, M, ln)
        s.location = (X_W + 0.42 + i * 0.13 + (0.02 if i % 2 else 0), HALL_Y1 - 0.06, 0.0)
        s.rotation_euler = (0, 0, math.radians(0 + rnd.uniform(-6, 6)))
        shoes[nm] = s
    env["shoes"] = shoes
    stairwell(col, M, state)
    if front_hinge == "south":
        df = door_leaf("FrontDoor", (X_W, FRONT_DOOR[0] + 0.02), FRONT_DOOR[1] - FRONT_DOOR[0] - 0.04, (0, 1), -front_door_open, M, col)
        env["front_knob_in"] = "FrontDoor_knob2"
        env["front_open_sign"] = -1
    else:
        df = door_leaf("FrontDoor", (X_W, FRONT_DOOR[1] - 0.02), FRONT_DOOR[1] - FRONT_DOOR[0] - 0.04, (0, -1), front_door_open, M, col)
        env["front_knob_in"] = "FrontDoor_knob"
        env["front_open_sign"] = 1
    env["front_door"] = df
    # her door (half-open), kitchen door (open)
    env["d2"] = door_leaf("D2_leaf", (D2[1] - 0.02, NORTH_Y0 - 0.01), D2[1] - D2[0] - 0.04, (-1, 0), -d2_open, M, col)
    door_leaf("D3_leaf", (D3[1] - 0.02, HALL_Y0 - 0.12), D3[1] - D3[0] - 0.04, (-1, 0), 100.0, M, col)
    # ---- ring light (fluorescent circle) with a pull cord
    tor_m = C.emissive("Ring_tube_m", "#dcf5e6", 9.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.016, major_segments=48, minor_segments=8, location=(T.x, T.y, RING_Z))
    ring = bpy.context.active_object
    ring.name = "Ring_tube"
    ring.data.materials.append(tor_m)
    for c in ring.users_collection:
        c.objects.unlink(ring)
    col.objects.link(ring)
    ring.visible_shadow = False
    shade = lathe("Ring_shade", [(0.0, 0.03), (0.27, 0.03), (0.28, 0.02), (0.28, 0.0)], M["white_enamel"], col, seg=48, loc=(T.x, T.y, RING_Z + 0.02))
    K.cyl("Ring_stem", 0.008, CEIL - RING_Z - 0.05, (T.x, T.y, (CEIL + RING_Z) / 2 + 0.025), M["white_enamel"], col, verts=8)
    cord_top = Vector((T.x + 0.06, T.y - 0.21, RING_Z))
    cord_len = 0.6
    cord = K.cyl("Ring_cord", 0.0016, cord_len, (cord_top.x, cord_top.y, cord_top.z - cord_len / 2), M["cord"], col, verts=6)
    knob = K.cyl("Ring_cordknob", 0.007, 0.03, (cord_top.x, cord_top.y, cord_top.z - cord_len - 0.012), M["cord"], col, verts=10)
    env["cord_knob"] = knob
    env["cord"] = cord
    env["cord_pull"] = Vector((cord_top.x, cord_top.y, cord_top.z - cord_len - 0.01))
    env["ring_tube_mat"] = tor_m
    # ---- her room: desk, chair, lamp, books, bed, wardrobe
    dm = M["desk"]
    dx0, dx1 = W2_X - 0.65, W2_X + 0.65
    dy0, dy1 = DESK.y - 0.28, FACADE_Y - 0.01
    K.box("Desk_top", (dx1 - dx0, dy1 - dy0, 0.03), (W2_X, (dy0 + dy1) / 2, DESK.z - 0.015), dm, col, bevel=0.004)
    K.box("Desk_drawers", (0.4, dy1 - dy0 - 0.02, DESK.z - 0.03), (dx1 - 0.21, (dy0 + dy1) / 2, (DESK.z - 0.03) / 2), dm, col)
    K.box("Desk_leg_l", (0.03, dy1 - dy0 - 0.02, DESK.z - 0.03), (dx0 + 0.02, (dy0 + dy1) / 2, (DESK.z - 0.03) / 2), dm, col)
    K.box("Desk_modesty", (dx1 - dx0 - 0.4, 0.02, 0.35), (W2_X - 0.2, dy1 - 0.02, DESK.z - 0.2), dm, col)
    chair("DeskChair", DESK_CHAIR[0], DESK_CHAIR[1], DESK_CHAIR[2], col, M)
    # workbooks: a high stack at the west end (the fruit plate lands on it), a wall along the back, a stack under the lamp
    # workbooks like a wall: a tall stack at the WEST end (the fruit plate lands on it), a wall along the back,
    # a low stack at the east end; the lamp stands at the east end and reaches over the open exam book
    wst, wz = book_stack("Books_W", (dx0 + 0.09, DESK.y - 0.14, DESK.z), 13, col, M, seed=3, rot=math.radians(4), jitter=0.006)
    wst2, _ = book_stack("Books_W2", (dx0 + 0.13, DESK.y + 0.14, DESK.z), 9, col, M, seed=13, rot=math.radians(-3))
    bst, bz = book_stack("Books_back", (W2_X - 0.08, dy1 - 0.12, DESK.z), 8, col, M, seed=5, w=0.3, d=0.21, rot=math.radians(90))
    est, ez = book_stack("Books_E", (dx1 - 0.14, DESK.y - 0.03, DESK.z), 5, col, M, seed=8, rot=math.radians(-6))
    rnd = random.Random(21)
    x = W2_X + 0.12
    while x < dx1 - 0.3:
        w = rnd.uniform(0.015, 0.035)
        h = rnd.uniform(0.2, 0.29)
        K.box(f"Books_up_{x:.3f}", (w, 0.2, h), (x, dy1 - 0.12, DESK.z + h / 2), bmats[rnd.randrange(len(bmats))], col)
        x += w + 0.002
    env["stack_top"] = Vector((dx0 + 0.09, DESK.y - 0.14, wz))
    env["desk_books"] = wst + bst + est
    eb = open_book("ExamBook", (W2_X + 0.02, DESK.y - 0.08, DESK.z + 0.003), col, M, rot=math.radians(-3))
    env["exam_book"] = eb
    lamp_objs, lamp_panel = desk_lamp("Lamp", (dx1 - 0.12, dy1 - 0.12, DESK.z), (W2_X + 0.16, DESK.y + 0.0, DESK.z + 0.47), col, M)
    env["lamp_panel"] = lamp_panel
    pen = lathe("PenCup", [(0.0, 0.0), (0.035, 0.0), (0.037, 0.1), (0.033, 0.1), (0.031, 0.006), (0.0, 0.006)], _m("pencup", lambda: C.mat("apt_pencup", "#3c5a74", 0.4)), col, seg=24,
                loc=(dx1 - 0.3, dy1 - 0.08, DESK.z))
    for k in range(4):
        K.cyl(f"PenCup_p{k}", 0.004, 0.16, (dx1 - 0.3 + 0.01 * (k - 1.5), dy1 - 0.08, DESK.z + 0.12), _m("pencil", lambda: C.mat("apt_pencil", "#d9a521", 0.5)), col,
              rot=(math.radians(8 * (k - 1.5)), math.radians(5), 0), verts=6)
    K.box("Bed", (0.95, 1.85, 0.42), (X_E - 0.5, 4.25, 0.21), _m("bedframe", lambda: C.mat("apt_bedframe", "#6b5440", 0.5)), col, bevel=0.01)
    K.box("Bed_quilt", (0.93, 1.5, 0.12), (X_E - 0.5, 4.1, 0.47), M["fabric_bed"], col, bevel=0.04)
    K.box("Bed_pillow", (0.6, 0.3, 0.1), (X_E - 0.5, 4.98, 0.47), _m("pillow", lambda: C.mat("apt_pillow", "#d8d6cf", 0.9)), col, bevel=0.04)
    K.box("Wardrobe", (0.6, 0.85, 2.0), (X_E - 0.31, 2.9, 1.0), M["cabinet"], col, bevel=0.01)
    K.box("Backpack", (0.3, 0.16, 0.4), (X_MID1 + 0.18, 3.6, 0.2), M["black_plastic"], col, bevel=0.04)
    # ---- kitchen
    kenv = kitchen(col, M, state)
    env.update({"tap_nozzle": kenv["nozzle"], "hood_bulb_obj": kenv["bulb"], "tap_handle": kenv["tap_handle"]})
    # ---- lights
    bpy.context.view_layer.update()
    L = {}
    if not morning:
        # fluorescent ring: hard cold top light, no fill
        L["ring"] = C.area_light("L_ring", (T.x, T.y, RING_Z - 0.03), (T.x, T.y, 0), 150.0 if ring_on else 0.0, "#cdeedd", 0.5, shape="DISK")
        L["ring"].data.volume_factor = 0.15
        L["ring_up"] = C.area_light("L_ring_up", (T.x, T.y, RING_Z + 0.04), (T.x, T.y, CEIL + 1), 25.0 if ring_on else 0.0, "#dff2e2", 0.5, shape="DISK")
        L["ring_up"].data.volume_factor = 0.0
        # rice cooker pilot
        pl = C.point_light("L_pilot", pilot.matrix_world.translation + Vector((0, 0, 0)), 0.6, "#ff8a2a", 0.004)
        L["pilot"] = pl
        bpy.context.view_layer.update()
        pl.location = pilot.matrix_world.translation + (pilot.matrix_world.translation - Vector((cab_xy[0], cab_xy[1], pilot.matrix_world.translation.z))).normalized() * 0.02
        pl.data.volume_factor = 0.0
        # desk lamp: cold white LED, the only key in her room
        lp = Vector(lamp_panel["pos"])
        L["lamp"] = C.spot_light("L_lamp", (lp.x, lp.y, lp.z - 0.02), (lp.x - 0.05, lp.y - 0.12, DESK.z), 28.0 if lamp_on else 0.0, "#eef3ff", angle=125, blend=0.7, radius=0.02)
        L["lamp"].data.volume_factor = 0.1
        # rain-blue city light through both windows
        for nm, cx in (("W1", W1_X), ("W2", W2_X)):
            L["blue_" + nm] = C.area_light(f"L_blue_{nm}", (cx, GLASS_Y + 0.9, SILL + 0.9), (cx - 0.3, FACADE_Y - 2.0, 0.6), 22.0, "#4a6fa8", 1.3)
            L["blue_" + nm].data.volume_factor = 0.3
        # range-hood bulb: one small warm pool
        L["hood"] = C.spot_light("L_hood", (HOOD_BULB.x, HOOD_BULB.y, HOOD_BULB.z - 0.03), (HOOD_BULB.x + 0.35, HOOD_BULB.y - 0.35, 0.6), 55.0 if hood_on else 0.0,
                                 "#ffae5e", angle=120, blend=0.9, radius=0.03)
        L["hood"].data.volume_factor = 0.6
        L["hood_pt"] = C.point_light("L_hood_pt", (HOOD_BULB.x + 0.05, HOOD_BULB.y, HOOD_BULB.z - 0.05), 4.0 if hood_on else 0.0, "#ffae5e", 0.03)
        L["hood_pt"].data.volume_factor = 0.2
        if kitchen_slab:
            # the warm slab the door throws on the hall floor (motivated by the hood bulb)
            L["slab"] = C.spot_light("L_slab", (0.2, 0.1, 1.95), ((D3[0] + D3[1]) / 2 + 0.45, HALL_Y0 + 0.7, 0.0), 160.0, "#ffae5e", angle=48, blend=0.12, radius=0.015)
            L["slab"].data.volume_factor = 0.05
        if hall_light:
            # a weak cold tube at the corridor's far end (left on for the night)
            K.tube_light("L_hall_tube", 0.6, (2.4, (HALL_Y0 + HALL_Y1) / 2, CEIL - 0.06), "#e2efe8", 8.0, col=col, light_energy=18.0)
        if with_rain:
            for nm, cx in (("W1", W1_X), ("W2", W2_X)):
                rain(f"Rain_{nm}", (cx - 1.0, GLASS_Y + 0.3, -0.5), (cx + 1.0, GLASS_Y + 2.2, 3.5), count=500, speed=7.0, length=0.16,
                       color="#a9bfdc", strength=0.25, seed=7 if nm == "W1" else 8, col=col)
    else:
        # morning: sun through the open grille window W1, warm bounce, sky fill; fluorescent off
        sun = bpy.data.lights.new("L_sun", "SUN")
        sun.energy = 6.5
        sun.color = C.srgb("#ffc77e")[:3]
        sun.angle = math.radians(0.35)
        so = bpy.data.objects.new("L_sun", sun)
        S.sc.collection.objects.link(so)
        so.rotation_euler = Euler((math.radians(62), 0, math.radians(165)), "XYZ")  # from north, slightly west, ~28 deg up
        sun.volume_factor = 1.0
        L["sun"] = so
        L["sky_W1"] = C.area_light("L_sky_W1", (W1_X, GLASS_Y + 0.6, SILL + 0.7), (W1_X, FACADE_Y - 2.0, 0.7), 130.0, "#d8e2ea", 1.2)
        L["sky_W1"].data.volume_factor = 0.05
        L["sky_W2"] = C.area_light("L_sky_W2", (W2_X, GLASS_Y + 0.6, SILL + 0.7), (W2_X, FACADE_Y - 2.0, 0.7), 40.0, "#bcd2e8", 1.2)
        L["sky_W2"].data.volume_factor = 0.05
        L["bounce"] = C.area_light("L_bounce", (T.x + 0.3, HALL_Y0 + 0.4, 1.6), (T.x, T.y + 0.6, 1.1), 70.0, "#ffdcae", 1.8)
        L["bounce"].data.volume_factor = 0.0
        L["pilot"] = None
        # sky beyond the windows
        sky = K.plane("Sky", (60, 30), (0, 30.0, 10.0), C.emissive("apt_sky", "#cfdcea", 1.6), col, rot=(math.radians(90), 0, 0))
        sky.visible_shadow = False
        if haze:
            h = C.volume_haze(S.sc, density=0.012, color=(1.0, 0.93, 0.82), anisotropy=0.6, size=1, center=(T.x, (NORTH_Y0 + FACADE_Y) / 2, CEIL / 2))
            h.scale = (X_MID0 - X_W, FACADE_Y - NORTH_Y0 + 1.2, CEIL)
            h.location = ((X_W + X_MID0) / 2, (NORTH_Y0 + FACADE_Y) / 2 - 0.5, CEIL / 2)
            env["haze"] = h
        K.dust("Dust_W1", (W1_X - 0.7, T.y + 0.4, 0.9), (W1_X + 0.7, FACADE_Y - 0.05, 2.0), count=160, size=0.0011, color="#fff0d0", strength=0.8, seed=12, col=col)
    env["L"] = L
    # ---- anchors
    env.update({
        "table": T.copy(), "seats": SEATS, "desk": DESK.copy(), "desk_chair": DESK_CHAIR, "sink": SINK.copy(),
        "sink_stand": SINK_STAND, "hood_bulb": HOOD_BULB.copy(), "w1": Vector((W1_X, GLASS_Y, SILL + WIN_H / 2)),
        "w2": Vector((W2_X, GLASS_Y, SILL + WIN_H / 2)), "d2_x": D2, "d3_x": D3, "front_door_y": FRONT_DOOR,
        "hall_y": (HALL_Y0, HALL_Y1), "rice_cooker": rc,
    })
    return env


# ------------------------------------------------------------------ characters: helpers
def char_home(arm, shoes_off=False, hair_grey=0.0, grey="#8e8a85", top_color=None, flat_fabric=0.15, flat_only=("cardigan",)):
    """Per-shot wardrobe tweaks. shoes_off hides the character's shoes and un-masks the feet (barefoot at
    home). hair_grey mixes the hair (and brows) toward a grey (coda). top_color recolours the blouse top
    (e.g. navy school jacket over the blouse in S17/S18)."""
    kids = [o for o in bpy.data.objects if o.parent == arm and o.type == "MESH"]
    body = next(o for o in kids if o.get("char_body"))
    if shoes_off:
        for o in kids:
            nm = o.name.split(".")[-1]
            if nm.startswith("shoes"):
                o.hide_render = True
                o.hide_viewport = True
                for md in body.modifiers:
                    if md.type == "MASK" and md.vertex_group == "Delete." + nm:
                        md.show_render = md.show_viewport = False
    if hair_grey > 0:
        for o in kids:
            nm = o.name.split(".")[-1]
            if any(k in nm for k in ("hair", "short", "ponytail", "bob", "eyebrow")):
                for sl in o.material_slots:
                    m = sl.material
                    if not m or not m.use_nodes or m.get("greyed"):
                        continue
                    nt = m.node_tree
                    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
                    sock = bsdf.inputs["Base Color"]
                    if not sock.is_linked:
                        continue
                    src = sock.links[0].from_socket
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
                    mx.inputs[0].default_value = hair_grey * (0.6 if "eyebrow" in nm else 1.0)
                    nt.links.new(src, mx.inputs[6])
                    mx.inputs[7].default_value = C.srgb(grey)
                    nt.links.new(mx.outputs[2], sock)
                    m["greyed"] = True
    if flat_fabric is not None:
        # restyle hygiene: knit/weave normal maps read as fine patterns in close shots -> soften them
        for o in kids:
            for sl in o.material_slots:
                m = sl.material
                if m and m.use_nodes and not m.get("flat") and any(k in m.name for k in flat_only):
                    for n in m.node_tree.nodes:
                        if n.type == "NORMAL_MAP" and "body" not in m.name:
                            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, flat_fabric)
                    m["flat"] = True
    if top_color:
        for o in kids:
            for sl in o.material_slots:
                if sl.material and sl.material.name.endswith("_top") and "elegantsuit" in sl.material.name:
                    b = sl.material.node_tree.nodes.get("Principled BSDF")
                    if b:
                        b.inputs["Base Color"].default_value = C.srgb(top_color)
    return body


def temple_grey(arm, amount=0.35, grey="#b9b5ae"):
    """Father in the coda: a lighter grey tint over the whole short hair (reads as grey at the temples)."""
    return char_home(arm, hair_grey=amount, grey=grey)


def glasses(arm, name="Glasses", on_forehead=True):
    """Reading glasses pushed up on the forehead, parented to the head bone."""
    col = bpy.context.scene.collection
    fm = _m("glass_frame", lambda: C.mat("apt_glass_frame", "#2a2420", 0.35))
    parts = []
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.024, minor_radius=0.0018, major_segments=24, minor_segments=6,
                                         location=(s * 0.032, 0, 0), rotation=(math.radians(90), 0, 0))
        r = bpy.context.active_object
        r.scale = (1.15, 1.0, 0.8)
        r.name = f"{name}_rim{s}"
        r.data.materials.append(fm)
        parts.append(r)
    br = K.box(name + "_bridge", (0.018, 0.003, 0.003), (0, 0, 0.008), fm, None)
    parts.append(br)
    for s in (-1, 1):
        parts.append(K.box(f"{name}_temple{s}", (0.003, 0.12, 0.003), (s * 0.06, 0.06, 0.005), fm, None))
    root = group(name, parts, (0, 0, 0))
    # place in head-bone space: up the head (+Y) and toward the face (+Z)
    hb = arm.pose.bones["head"]
    bpy.context.view_layer.update()
    Mh = arm.matrix_world @ hb.matrix
    up = (Mh.to_3x3() @ Vector((0, 1, 0))).normalized()
    fwd = (Mh.to_3x3() @ Vector((0, 0, 1))).normalized()
    head = Mh.translation
    if on_forehead:
        pos = head + up * 0.128 + fwd * 0.1
        tilt = -28
    else:
        pos = head + up * 0.1 + fwd * 0.1
        tilt = 0
    # orientation: root local -Y = toward face? rims lie in XZ plane, temples along +Y -> point temples backwards
    rmat = Matrix((up.cross(fwd).normalized() * -1, -fwd, up)).transposed()
    root.matrix_world = Matrix.Translation(pos) @ rmat.to_4x4() @ Matrix.Rotation(math.radians(tilt), 4, "X")
    root.parent = arm
    root.parent_type = "BONE"
    root.parent_bone = "head"
    bpy.context.view_layer.update()
    root.matrix_parent_inverse = (arm.matrix_world @ Matrix.Translation(hb.tail - hb.head) @ hb.matrix).inverted() if False else root.matrix_parent_inverse
    # recompute: keep world transform after bone-parenting
    mw = Matrix.Translation(pos) @ rmat.to_4x4() @ Matrix.Rotation(math.radians(tilt), 4, "X")
    bone_mw = arm.matrix_world @ hb.matrix @ Matrix.Translation((0, hb.length, 0))
    root.matrix_parent_inverse = bone_mw.inverted()
    root.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    root.matrix_parent_inverse = bone_mw.inverted() @ mw
    return root


def yaw_of(arm):
    """Current body yaw (deg) of the pelvis relative to the armature object's frame (0 = facing -Y)."""
    pb = arm.pose.bones["pelvis"]
    R = pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()
    f = R @ Vector((0, -1, 0))
    return math.degrees(math.atan2(f.x, -f.y))


def rotd(v, deg):
    """Rotate a character-frame direction by deg about Z (for posing a body that has turned)."""
    a = math.radians(deg)
    x, y, z = v
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def pose(arm, spec, yaw=0.0):
    """A.apply_pose with 'dir' vectors given in the BODY frame, rotated by the body yaw."""
    if abs(yaw) < 1e-6:
        A.apply_pose(arm, spec)
        return
    s2 = {}
    for b, sp in spec.items():
        if sp[0] == "dir":
            s2[b] = ("dir", rotd(sp[1], yaw)) + tuple(sp[2:])
        else:
            s2[b] = sp
    A.apply_pose(arm, s2)


LEGS = ["thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r"]
UPPER = ["spine_01", "spine_02", "spine_03", "neck_01", "head"]


def seat(arm, x, y, rot_deg, seat_h=0.46, knee=0.10, lean=8.0, foot_out=0.04, back_off=0.06):
    """Sit a character on a chair whose seat centre is at (x, y), facing rot_deg. Places the armature object
    (pelvis slightly behind the seat centre), drops it so the thigh bones sit one flesh-thickness above the
    seat, then solves the thigh slope so the feet land flat on the floor (shins near vertical).
    Returns the base seated pose dict (character frame, legs + spine_01)."""
    A.reset_pose(arm)
    r = math.radians(rot_deg)
    back = Vector((-math.sin(r), math.cos(r), 0))
    arm.location = (x, y, 0)
    arm.rotation_euler = (0, 0, r)
    bpy.context.view_layer.update()
    rest_foot = C.bone_world(arm, "foot_l").z
    slope = 0.25
    base = None
    for it in range(5):
        base = {
            "thigh_l": ("dir", (knee, -1, -slope)), "thigh_r": ("dir", (-knee, -1, -slope)),
            "calf_l": ("dir", (foot_out, -0.12, -1)), "calf_r": ("dir", (-foot_out, -0.12, -1)),
            "foot_l": ("dir", (0.06, -1, -0.5)), "foot_r": ("dir", (-0.06, -1, -0.5)),
            "spine_01": ("rot", (lean, 0, 0)),
        }
        A.apply_pose(arm, base)
        bpy.context.view_layer.update()
        hip = C.bone_world(arm, "thigh_l")
        arm.location.z += (seat_h + 0.085) - hip.z
        bpy.context.view_layer.update()
        fz = C.bone_world(arm, "foot_l").z
        err = fz - rest_foot          # >0: feet float -> steeper thighs
        thigh_len = (C.bone_world(arm, "calf_l") - C.bone_world(arm, "thigh_l")).length
        slope = math.tan(math.atan(slope) + math.asin(max(-0.9, min(0.9, err / max(thigh_len, 0.1)))))
        if abs(err) < 0.004:
            break
    pel = C.bone_world(arm, "pelvis")
    target = Vector((x, y, 0)) + back * back_off
    arm.location.x += target.x - pel.x
    arm.location.y += target.y - pel.y
    bpy.context.view_layer.update()
    return base


def foot_floor_z(arm):
    return min(C.bone_world(arm, "foot_l").z, C.bone_world(arm, "foot_r").z)


def stand(arm, x, y, rot_deg):
    A.reset_pose(arm)
    arm.location = (x, y, 0)
    arm.rotation_euler = (0, 0, math.radians(rot_deg))
    bpy.context.view_layer.update()


ARMS_DOWN = {"upperarm_l": ("dir", (0.16, 0.02, -1)), "lowerarm_l": ("dir", (0.08, -0.12, -1)),
             "upperarm_r": ("dir", (-0.16, 0.02, -1)), "lowerarm_r": ("dir", (-0.08, -0.12, -1))}


# ------------------------------------------------------------------ mocap walk segments (multi-heading)
_TRAVEL = {}


def clip_travel(clip, a, b):
    """Horizontal travel vector (source world) of a CMU clip between source frames a..b (at 24 fps)."""
    key = (clip, a, b)
    if key in _TRAVEL:
        return _TRAVEL[key]
    import retarget
    src = retarget._import_bvh(os.path.join(A.MOCAP_DIR, clip + ".bvh"))
    sc = bpy.context.scene
    cur = sc.frame_current
    sc.frame_set(a)
    p0 = src.matrix_world @ src.pose.bones["root"].head
    sc.frame_set(b)
    p1 = src.matrix_world @ src.pose.bones["root"].head
    act = src.animation_data.action
    bpy.data.objects.remove(src, do_unlink=True)
    bpy.data.actions.remove(act)
    sc.frame_set(cur)
    v = (p1 - p0)
    _TRAVEL[key] = Vector((v.x, v.y))
    return _TRAVEL[key]


def _range_keys(arm, f0, f1):
    for fc in A._fcurves(arm.animation_data.action):
        if not (fc.data_path.endswith("rotation_quaternion") or fc.data_path.endswith("].location")):
            continue
        for kp in fc.keyframe_points:
            if f0 - 1e-3 <= kp.co.x <= f1 + 1e-3:
                yield fc, kp


def walk(arm, frame_at, clip, src_from_s, dur_s, start_xy, heading_deg, speed=1.0, in_place=False, end_xy=None):
    """Bake a stretch of a CMU clip at frame_at so the pelvis starts at world start_xy and travels along
    heading_deg (0 = toward -Y, 90 = +X, 180 = +Y, 270 = -X), without touching the armature object's
    transform (so several segments with different headings can follow each other on one character).
    speed > 1 plays the clip faster. Returns (f0, f1) frames (f1 may be fractional when speed != 1)."""
    import retarget
    path = os.path.join(A.MOCAP_DIR, clip + ".bvh")
    a = 1 + int(round(src_from_s * FPS))
    b = a + int(round(dur_s * FPS))
    v = clip_travel(clip, a, b)
    want = math.radians(heading_deg) - math.pi / 2
    # retarget (fixed upstream 2026-10-04) aligns the target rest facing to the source rest, so the baked world
    # facing and the world root travel are both the source's rotated by H, independent of the armature object's
    # own rotation: no extra compensation needed here.
    H = want - math.atan2(v.y, v.x)
    f0, f1 = retarget.retarget(arm, path, frame_offset=frame_at, src_range=(a, b), heading=H, in_place=in_place)
    # time-scale the baked keys
    if abs(speed - 1.0) > 1e-4:
        for fc, kp in list(_range_keys(arm, f0, f1)):
            nx = f0 + (kp.co.x - f0) / speed
            d = nx - kp.co.x
            kp.co.x = nx
            kp.handle_left.x += d
            kp.handle_right.x += d
        f1 = f0 + (f1 - f0) / speed
        for fc in A._fcurves(arm.animation_data.action):
            fc.update()
    # move the pelvis track so the segment starts at start_xy
    sc = bpy.context.scene
    pb = arm.pose.bones["pelvis"]
    if end_xy is not None:
        # land the END of the segment at end_xy (heading then only sets the direction)
        sc.frame_set(int(math.floor(f1)))
        p1 = arm.matrix_world @ pb.head
        sc.frame_set(int(f0))
        p0 = arm.matrix_world @ pb.head
        start_xy = (end_xy[0] - (p1.x - p0.x), end_xy[1] - (p1.y - p0.y))
    sc.frame_set(int(f0))
    p0 = arm.matrix_world @ pb.head
    dw = Vector((start_xy[0] - p0.x, start_xy[1] - p0.y, 0.0))
    darm = arm.matrix_world.to_3x3().inverted() @ dw
    dloc = pb.bone.matrix_local.to_3x3().inverted() @ darm
    for fc, kp in list(_range_keys(arm, f0, f1)):
        if fc.data_path == 'pose.bones["pelvis"].location':
            kp.co.y += dloc[fc.array_index]
            kp.handle_left.y += dloc[fc.array_index]
            kp.handle_right.y += dloc[fc.array_index]
    for fc in A._fcurves(arm.animation_data.action):
        fc.update()
    return f0, f1


def settle(arm, frame, yaw_deg=None, level=True, legs=True, upper=True):
    """At `frame` (scene evaluated there), turn the walking body into a neutral standing pose: keep the pelvis
    xy, put it at rest height, optionally rotate it to face yaw_deg (body yaw in the armature frame), reset
    legs and spine. Leaves the pose set (not keyed)."""
    sc = bpy.context.scene
    sc.frame_set(int(round(frame)))
    pb = arm.pose.bones["pelvis"]
    R0 = pb.bone.matrix_local.to_3x3()
    # location: keep xy in armature space, zero the vertical
    darm = R0 @ pb.location
    darm.z = 0.0
    pb.location = R0.inverted() @ darm
    if yaw_deg is not None or level:
        cur = yaw_of(arm)
        target = cur if yaw_deg is None else yaw_deg
        # build pelvis rotation = yaw about armature Z applied to the rest orientation
        Rz = Matrix.Rotation(math.radians(target), 3, "Z")
        pb.rotation_mode = "QUATERNION"
        Mrest = pb.bone.matrix_local.to_3x3()
        # pose matrix (armature space) = Rz @ Mrest  -> basis = Mrest^-1 @ Rz @ Mrest (parent Root static)
        q = (Mrest.inverted() @ Rz @ Mrest).to_quaternion()
        pb.rotation_quaternion = q
    names = (LEGS if legs else []) + (UPPER if upper else [])
    for n in names:
        p = arm.pose.bones[n]
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Quaternion()
    bpy.context.view_layer.update()


def key_all(arm, frame):
    A.key_pose(arm, frame)


def interp_linear_range(arm, f0, f1):
    for fc, kp in _range_keys(arm, f0, f1):
        kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ props carried by hands (baked)
def carry(prop, arm, bone, f_on, f_off, step=1, offset=None):
    """Key `prop`'s world transform to follow arm/bone from f_on to f_off (inclusive), keeping the offset it
    has at f_on (or the given offset matrix in bone space). Before f_on and after f_off the prop keeps its
    keyed transforms (key them yourself to set it down where the hand leaves it). Baked, no constraints."""
    sc = bpy.context.scene
    pb = arm.pose.bones[bone]
    prop.rotation_mode = "QUATERNION"
    sc.frame_set(int(f_on))
    bpy.context.view_layer.update()
    Mb = arm.matrix_world @ pb.matrix
    if offset is None:
        offset = Mb.inverted() @ prop.matrix_world
    f = int(f_on)
    while f <= int(f_off):
        sc.frame_set(f)
        Mb = arm.matrix_world @ pb.matrix
        mw = Mb @ offset
        loc, rot, scl = mw.decompose()
        prop.location = loc
        prop.rotation_quaternion = rot
        prop.keyframe_insert("location", frame=f)
        prop.keyframe_insert("rotation_quaternion", frame=f)
        f += step
    return offset


def key_obj(o, frame, loc=None, rot=None, scale=None, quat=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=frame)
    if quat is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = quat
        o.keyframe_insert("rotation_quaternion", frame=frame)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        o.scale = scale
        o.keyframe_insert("scale", frame=frame)


def fade_light(light_obj, f0, f1, v0, v1):
    """Fade a light's energy from v0 to v1 between frames f0 and f1 (>= 12 frames for in-shot changes)."""
    K.light_key(light_obj, [(f0, v0), (f1, v1)])
    act = light_obj.data.animation_data.action
    for fc in A._fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def fade_emission(mat, f0, f1, v0, v1):
    nt = mat.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    s = em.inputs["Strength"]
    s.default_value = v0
    s.keyframe_insert("default_value", frame=f0)
    s.default_value = v1
    s.keyframe_insert("default_value", frame=f1)


def catchlight(S, arm, energy=1.5, color="#ffffff", dist=0.6, side=0.0, up=0.05):
    """A small low-energy light near the lens toward the face (eye catchlight + face readability)."""
    bpy.context.view_layer.update()
    head = C.bone_world(arm, "head") + Vector((0, 0, 0.08))
    cam = S.cam.matrix_world.translation
    d = (cam - head).normalized()
    side_v = d.cross(Vector((0, 0, 1))).normalized()
    p = head + d * dist + side_v * side + Vector((0, 0, up))
    l = C.area_light(f"Catch_{arm.name}", p, head, energy, color, 0.15)
    l.data.volume_factor = 0.0
    l.data.use_shadow = False
    return l


# ------------------------------------------------------------------ IK helpers
class IK:
    """IK hand target with keyable world location / influence. Starts at influence 0 (FK)."""

    def __init__(self, arm, side, first_frame=1, pole_offset=(0, 0.6, -0.3)):
        self.arm, self.side = arm, side
        self.tgt, self.con, self.cr, self.pole = A.ik_target(arm, side, pole_offset=pole_offset)
        self.con.influence = 0.0
        self.cr.influence = 0.0
        A.key_value(self.con, "influence", first_frame, 0.0)

    def palm(self, frame, wrist, fingers_dir, palm_dir=(0, 0, -1), infl=1.0, rot_infl=1.0):
        """Key the target at the WRIST position with the hand oriented: fingers along fingers_dir and the palm
        facing palm_dir (world). The hand bone's local +Y runs to the fingers and +Z is the palm normal."""
        orient(self.tgt, Vector(wrist), Vector(palm_dir), Vector(fingers_dir))
        self.tgt.rotation_mode = "XYZ"
        self.tgt.rotation_euler = self.tgt.matrix_world.to_euler()
        self.tgt.keyframe_insert("location", frame=frame)
        self.tgt.keyframe_insert("rotation_euler", frame=frame)
        if infl is not None:
            A.key_value(self.con, "influence", frame, infl)
        if rot_infl is not None:
            A.key_value(self.cr, "influence", frame, rot_infl)

    def at(self, frame, loc=None, infl=None, rot=None, rot_infl=None):
        if loc is not None:
            self.tgt.location = loc
            self.tgt.keyframe_insert("location", frame=frame)
        if rot is not None:
            self.tgt.rotation_mode = "XYZ"
            self.tgt.rotation_euler = rot
            self.tgt.keyframe_insert("rotation_euler", frame=frame)
        if infl is not None:
            A.key_value(self.con, "influence", frame, infl)
        if rot_infl is not None:
            A.key_value(self.cr, "influence", frame, rot_infl)


def hand_point(arm, side, frame=None, along=0.06):
    """World point in the palm (a little along the hand bone) at frame."""
    if frame is not None:
        bpy.context.scene.frame_set(int(frame))
    pb = arm.pose.bones[f"hand_{side}"]
    M = arm.matrix_world @ pb.matrix
    return M @ Vector((0, along, 0))


def body_axes(arm, frame=None):
    """(pelvis_world, forward, left) of the body at frame (forward from the pelvis yaw)."""
    if frame is not None:
        bpy.context.scene.frame_set(int(frame))
    p = C.bone_world(arm, "pelvis")
    yaw = math.radians(yaw_of(arm)) + arm.rotation_euler.z
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    left = Vector((math.cos(yaw), math.sin(yaw), 0))
    return p, fwd, left


def fix_object_keys(o, interp="BEZIER"):
    if o.animation_data and o.animation_data.action:
        for fc in A._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def two_fingers(arm, side, ext=0.08):
    """Index + middle extended (the taps), ring + pinky curled, thumb tucked."""
    for f, c in (("index", ext), ("middle", ext), ("ring", 0.85), ("pinky", 0.9)):
        for j in (1, 2, 3):
            b = f"{f}_0{j}_{side}"
            if b in arm.pose.bones:
                ang = c * (55 if j == 1 else 80 if j == 2 else 60)
                A.rot_bone(arm, b, (ang, 0, 0))
    for j in (1, 2, 3):
        b = f"thumb_0{j}_{side}"
        if b in arm.pose.bones:
            ang = 30 if j == 1 else 35
            A.rot_bone(arm, b, (0, 0, ang if side == "l" else -ang))


def table_dinner(col, M, her=True, father=True, mother=True, dishes=True):
    """Night dinner dressing: bowls of rice, chopsticks, a couple of shared dishes."""
    out = {}
    for k, on in (("her", her), ("father", father), ("mother", mother)):
        if not on:
            continue
        x, y, r = SEATS[k]
        d = Vector((T.x - x, T.y - y, 0)).normalized()
        side = Vector((d.y, -d.x, 0))
        p = Vector((x, y, 0)) + d * 0.36 + side * 0.13
        out["bowl_" + k] = bowl(f"Bowl_{k}", (p.x, p.y, T.z), col, M, fill=M["rice"])
        cs = p + side * 0.08 - d * 0.02
        out["chop_" + k] = chopsticks(f"Chop_{k}", (cs.x, cs.y, T.z + 0.004), math.degrees(math.atan2(d.y, d.x)), col, M)
    if dishes:
        greens = _m("greens", lambda: C.mat("apt_greens", "#3f5a2a", 0.5))
        p1 = plate("Dish_greens", (T.x - 0.12, T.y + 0.08, T.z), col, M, r=0.1, mat=M["porcelain_blue"])
        lathe("Dish_greens_fill", [(0.0, 0.025), (0.07, 0.018), (0.08, 0.012)], greens, col, seg=24, loc=(T.x - 0.12, T.y + 0.08, T.z))
        p2 = plate("Dish_tofu", (T.x + 0.14, T.y + 0.12, T.z), col, M, r=0.09)
        for i in range(5):
            K.box(f"Tofu{i}", (0.03, 0.03, 0.02), (T.x + 0.12 + 0.03 * (i % 3), T.y + 0.1 + 0.035 * (i // 3), T.z + 0.02), _m("tofu", lambda: C.mat("apt_tofu", "#c9a46a", 0.5)), col)
    return out


def face_point(arm, frame=None, up=0.085, fwd=0.075):
    """World point between the eyes (head-bone space: +Y up the head, +Z toward the face)."""
    if frame is not None:
        bpy.context.scene.frame_set(int(frame))
    pb = arm.pose.bones["head"]
    M = arm.matrix_world @ pb.matrix
    return M @ Vector((0, up, fwd))


def orient(obj, pos, z_dir, y_hint):
    """Place obj at pos with its local +Z along z_dir and local +Y as close as possible to y_hint."""
    z = Vector(z_dir).normalized()
    y = Vector(y_hint)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z).normalized()
    R = Matrix((x, y, z)).transposed()
    obj.matrix_world = Matrix.Translation(pos) @ R.to_4x4()


def in_hand(prop, arm, side, frame, offset=(0, 0.07, -0.02), z_dir=None, y_hint=None):
    """Put prop in a hand at frame (offset in hand-bone space) and keep it there (Child Of, permanent)."""
    bpy.context.scene.frame_set(int(frame))
    pb = arm.pose.bones[f"hand_{side}"]
    M = arm.matrix_world @ pb.matrix
    pos = M @ Vector(offset)
    if z_dir is None:
        prop.matrix_world = Matrix.Translation(pos) @ M.to_3x3().normalized().to_4x4()
    else:
        orient(prop, pos, z_dir, y_hint or (M.to_3x3() @ Vector((0, 1, 0))))
    return A.attach(prop, arm, f"hand_{side}")


def pencil_in_hand(pen, arm, frame, table_z, toward=(0, 1, 0), side="r"):
    """Pencil held for writing: tip on the paper a little ahead of the fingers, the shaft leaning back over
    the hand. Attached (Child Of) to the hand from `frame` on."""
    bpy.context.scene.frame_set(int(frame))
    hp = hand_point(arm, side, None, along=0.07)
    tw = Vector(toward).normalized()
    tip = Vector((hp.x, hp.y, table_z + 0.004)) + tw * 0.03
    top = hp - tw * 0.06 + Vector((0, 0, 0.11))
    z = (top - tip).normalized()
    orient(pen, tip + z * 0.092, z, Vector((0, 0, 1)).cross(z).cross(z) * -1 if abs(z.z) < 0.99 else Vector((0, 1, 0)))
    return A.attach(pen, arm, f"hand_{side}")


def envelope(name, loc, rot_deg, col, M):
    """Tuition envelope (kraft, 24 x 12 cm), lying flat; its open end is the local -X short side."""
    e = K.box(name, (0.24, 0.125, 0.008), (0, 0, 0.004), M["kraft"], col, bevel=0.001)
    flap = K.box(name + "_flap", (0.03, 0.124, 0.002), (-0.133, 0, 0.007), M["kraft"], col, rot=(0, math.radians(-12), 0))
    flap.parent = e
    e.location = loc
    e.rotation_euler = (0, 0, math.radians(rot_deg))
    return e


def banknote(name, col, M):
    """A banknote (NT$1000 size 16 x 7.6 cm), a thin blue-grey slip (no print)."""
    n = K.box(name, (0.16, 0.076, 0.0008), (0, 0, 0), M["note"], col)
    return n


SINK_BEATS = [22.25, 22.73, 23.22, 23.71, 24.20, 24.68, 25.17, 25.68, 26.19, 26.70, 27.24, 27.75, 28.26, 28.75, 29.26,
              29.75, 30.26, 30.74, 31.25, 31.74, 32.25, 32.74, 33.25, 33.74, 34.25, 34.76, 35.27, 35.76]


def sink_girl(S, env, t_a, t_b, sway_amp=1.0, head_extra=None, tap_turn=None, lean_extra=None):
    """Hsiao-yun at the kitchen sink washing a bowl under the stream (S07, S09). head_extra(t) -> extra head
    rotation (x, y, z) degrees; lean_extra(t) -> extra spine pitch. tap_turn = song time when her right hand turns
    the tap up (the hand leaves the bowl ~0.35 s before and returns ~0.45 s after). Returns (hy, bowl, ikl, ikr)."""
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    x, y, r = SINK_STAND
    hy = S.char("hy17", loc=(x, y, 0), rot_deg=r)
    char_home(hy, shoes_off=True)
    beats = [b for b in SINK_BEATS if t_a - 0.6 <= b <= t_b + 0.6][::2]
    for k, t in enumerate(beats):
        sgn = (-1) ** k
        hx, hyw, hz = head_extra(t) if head_extra else (0, 0, 0)
        le = lean_extra(t) if lean_extra else 0.0
        p = {"thigh_l": ("dir", (0.1, 0.02, -1)), "thigh_r": ("dir", (-0.1, 0.02, -1)),
             "spine_01": ("rot", (6 + le * 0.3, 0, 0)), "spine_02": ("rot", (8 + le * 0.4, 0, 2.5 * sgn * sway_amp)),
             "spine_03": ("rot", (6 + le * 0.3, 1.5 * sgn * sway_amp, 2.0 * sgn * sway_amp)), "neck_01": ("rot", (10, 0, 0)),
             "pelvis": ("rot", (0, 0, -1.2 * sgn * sway_amp)), "head": ("rot", (18 + hx, hyw, -3.0 * sgn * sway_amp + hz))}
        A.apply_pose(hy, p)
        A.hand_shape(hy, "l", 0.45, thumb=0.45)
        A.hand_shape(hy, "r", 0.3, thumb=0.3)
        A.key_pose(hy, f(t))
    sc.frame_set(f(t_a))
    bw = bowl("WashBowl", (0, 0, 0), col, M, r=0.058)
    noz = env["tap_nozzle"]
    ikl = IK(hy, "l", S.first)
    ikr = IK(hy, "r", S.first)
    c0 = Vector((noz.x + 0.03, noz.y - 0.05, 0.855))
    handle = env["tap_handle"]
    hpos = Vector((KIT[0] + 0.09, noz.y, 1.215))
    for fr in range(S.first, S.last + 1, 3):
        t = S.t(fr)
        ph = 2 * math.pi * (t - 22.0) / 1.96
        c = c0 + Vector((0.012 * math.cos(ph * 0.5), 0.015 * math.sin(ph * 0.5), 0.006 * math.sin(ph)))
        bw.rotation_euler = (math.radians(14 + 4 * math.sin(ph * 0.5)), 0, math.radians(90))
        bw.keyframe_insert("rotation_euler", frame=fr)
        key_obj(bw, fr, loc=c)
        ikl.palm(fr, c + Vector((0.03, -0.085, 0.02)), (-1, 0.15, -0.25), palm_dir=(0, 1, 0.3))
        in_tap = tap_turn is not None and (tap_turn - 0.35) <= t <= (tap_turn + 0.45)
        if in_tap:
            continue
        sc_ = c + Vector((0.0, 0.0, 0.03)) + Vector((0.02 * math.cos(ph), 0.02 * math.sin(ph), 0))
        ikr.palm(fr, sc_ + Vector((0.11, 0.06, 0.04)), (-0.75, -0.45, -0.5), palm_dir=(0, -0.3, -1))
    if tap_turn is not None:
        # reach up to the lever on the riser, push it round (turn up the water), back to the bowl
        ikr.palm(f(tap_turn) - 4, hpos + Vector((0.12, 0.05, 0.02)), (-0.9, -0.2, -0.3), palm_dir=(0, -0.2, -1))
        ikr.palm(f(tap_turn), hpos + Vector((0.12, 0.0, 0.02)), (-0.9, -0.3, -0.3), palm_dir=(0, -0.2, -1))
        ikr.palm(f(tap_turn) + 4, hpos + Vector((0.12, -0.05, 0.02)), (-0.9, -0.45, -0.3), palm_dir=(0, -0.2, -1))
        hd = bpy.data.objects["Tap_handle"]
        piv = bpy.data.objects.new("Tap_handle_piv", None)
        col.objects.link(piv)
        piv.location = (KIT[0] + 0.07, noz.y, 1.215)
        bpy.context.view_layer.update()
        parent_keep(hd, piv)
        key_obj(piv, f(tap_turn) - 2, rot=(0, 0, 0))
        key_obj(piv, f(tap_turn) + 4, rot=(0, 0, math.radians(-55)))
        fix_object_keys(piv)
    for o in (bw, ikl.tgt, ikr.tgt):
        fix_object_keys(o)
    return hy, bw, ikl, ikr


def kitchen_fx(S, env, stream_r=0.0045):
    col = env["col"]
    noz = env["tap_nozzle"]
    w = water_stream("Water", noz, noz.z - 0.82, col, radius=stream_r)
    steam("SinkSteam", (SINK.x + 0.05, SINK.y, 0.8), radius=0.22, height=0.8, density=2.5, color="#fff2e2", col=col, speed=0.1)
    hz = C.volume_haze(S.sc, density=0.025, color=(1.0, 0.9, 0.8), anisotropy=0.5, size=1, center=(-0.4, -0.3, 1.3))
    hz.scale = (1.0, 1.8, 2.4)
    return w


def slippers(arm, color="#5b6b78"):
    """Swap the mother's shoes for home slippers: hide the shoe mesh, un-mask the feet, and add a slipper (flat
    sole + an instep band) bone-parented to each foot. Call right after S.char() (rest pose)."""
    char_home(arm, shoes_off=True)
    bpy.context.view_layer.update()
    col = bpy.context.scene.collection
    up_m = _m("slipper_up_" + color, lambda: C.mat("apt_slipper_up" + color, color, 0.8))
    sole_m = _m("slipper_sole", lambda: C.mat("apt_slipper_sole", "#2d2f31", 0.8))
    out = []
    for s in ("l", "r"):
        ank = C.bone_world(arm, f"foot_{s}")
        ball = C.bone_world(arm, f"ball_{s}")
        toe = C.bone_world(arm, f"ball_{s}", tail=True)
        fwd = (toe - ank)
        fwd.z = 0
        L = fwd.length + 0.1
        fwd.normalize()
        ang = math.atan2(fwd.y, fwd.x) - math.pi / 2
        mid = ank + fwd * (L / 2 - 0.075)
        sole = K.box(f"Slipper_{arm.name}_{s}", (0.095, L, 0.018), (0, 0, 0), sole_m, col, bevel=0.008)
        sole.location = (mid.x, mid.y, 0.009)
        sole.rotation_euler = (0, 0, ang)
        band = K.box(f"Slipper_{arm.name}_{s}_band", (0.1, 0.075, 0.04), (0, 0, 0), up_m, col, bevel=0.015)
        bp = ball - fwd * 0.03
        band.location = (bp.x, bp.y, max(0.035, bp.z - 0.005))
        band.rotation_euler = (math.radians(-12), 0, ang)
        bpy.context.view_layer.update()
        for o in (sole, band):
            mw = o.matrix_world.copy()
            o.parent = arm
            o.parent_type = "BONE"
            o.parent_bone = f"foot_{s}"
            bpy.context.view_layer.update()
            pb = arm.pose.bones[f"foot_{s}"]
            bone_mw = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
            o.matrix_parent_inverse = bone_mw.inverted()
            o.matrix_basis = Matrix()
            o.matrix_parent_inverse = bone_mw.inverted() @ mw
            out.append(o)
    return out


def closed_book(name, loc, col, M, w=0.21, d=0.29, h=0.014, rot=0.0, cover_color=None):
    """A closed exam workbook whose cover can open: returns (root, cover_pivot). The pivot sits on the spine
    (local -X edge); rotate the pivot about local Y by -180 deg to open the cover flat to the left."""
    cm = _m("exam_cover", lambda: C.mat("apt_exam_cover", cover_color or "#b9c9d4", 0.6, spec=0.3))
    pages = K.box(name, (w, d, h), (0, 0, h / 2), M["paper"], col)
    piv = bpy.data.objects.new(name + "_spine", None)
    col.objects.link(piv)
    piv.location = (-w / 2, 0, h + 0.001)
    piv.parent = pages
    cover = K.box(name + "_cover", (w + 0.004, d + 0.004, 0.0018), (w / 2, 0, 0.0009), cm, col)
    cover.parent = piv
    # cover inside: faint print blocks so the opened spread reads as a workbook
    ink = _m("ink", lambda: C.mat("apt_ink", "#9a9a96", 0.8))
    for k in range(6):
        b = K.box(f"{name}_ink{k}", (w * 0.72, 0.012, 0.0005), (0, 0.1 - k * 0.04, h + 0.0003), ink, col)
        b.parent = pages
    pages.location = loc
    pages.rotation_euler = (0, 0, rot)
    return pages, piv


def flyer_pair(col):
    """The shared flyer in its three states, all created at the origin (keyed hide_render swaps between them)."""
    flat = P.flyer("Flyer_flat", state="flat", col=col)
    folded = P.flyer("Flyer_folded", state="folded", col=col)
    tiny = P.flyer("Flyer_tiny", state="tiny", col=col)
    return flat, folded, tiny


def key_visible(o, frame, vis):
    o.hide_render = not vis
    o.hide_viewport = not vis
    o.keyframe_insert("hide_render", frame=frame)
    o.keyframe_insert("hide_viewport", frame=frame)
    if o.animation_data and o.animation_data.action:
        for fc in A._fcurves(o.animation_data.action):
            if fc.data_path in ("hide_render", "hide_viewport"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def stairwell(col, M, state):
    """The landing outside the front door: grey terrazzo, a painted wall, the first steps down, and one cold
    fluorescent tube (the slab that comes in when the door opens)."""
    x0, x1 = X_W - 1.9, X_W - 0.12
    y0, y1 = 0.3, 3.0
    fm = _m("stair_floor", lambda: K.plaster("apt_stair_floor", "#8a8b86", "#7c7d78", scale=0.6, rough=0.5, grime=0.1))
    wm = _m("stair_wall", lambda: K.plaster("apt_stair_wall", "#b9c0b4", "#aab0a4", scale=0.6, grime=0.15))
    K.box("Stair_floor", (x1 - x0, y1 - y0, 0.02), ((x0 + x1) / 2, (y0 + y1) / 2, -0.01), fm, col)
    K.box("Stair_ceil", (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, CEIL + 0.05), wm, col)
    K.box("Stair_wall_w", (0.1, y1 - y0, CEIL), (x0 - 0.05, (y0 + y1) / 2, CEIL / 2), wm, col)
    K.box("Stair_wall_n", (x1 - x0, 0.1, CEIL), ((x0 + x1) / 2, y1 + 0.05, CEIL / 2), wm, col)
    K.box("Stair_wall_s", (x1 - x0, 0.1, CEIL), ((x0 + x1) / 2, y0 - 0.05, CEIL / 2), wm, col)
    for i in range(5):
        K.box(f"Stair_step{i}", (1.0, 0.28, 0.17), (x0 + 0.55, y0 + 0.3 + i * 0.28, -0.085 - i * 0.17), fm, col)
    K.box("Stair_rail", (0.04, 1.6, 0.04), (x0 + 1.08, y0 + 0.9, 0.9), M["steel_leg"], col)
    if state != "morning":
        K.tube_light("Stair_tube", 0.9, (x1 - 0.5, (y0 + y1) / 2 + 0.2, CEIL - 0.05), "#e6f2ee", 10.0, col=col, light_energy=160.0)



def coda_table(S, env, phone=True, fruit=True, covered=True, porridge=True):
    """Morning breakfast dressing (coda): porridge bowls + chopsticks for the parents, a dish of pickles,
    the soy-sauce bottle with the father's phone propped against it in LANDSCAPE (screen to the parents),
    her bowl covered with a plate at her empty place (south). Returns a dict of objects/anchors."""
    col, M = env["col"], env["M"]
    out = {}
    soy = soy_bottle("Soy", (T.x + 0.02, T.y - 0.03, T.z), col, M)
    out["soy"] = soy
    if phone:
        ph, kind = coda_phone("CodaPhone", col, S)
        a = math.radians(16)
        z_dir = Vector((0, math.cos(a), math.sin(a)))
        pos = Vector((T.x + 0.02, T.y - 0.03 + 0.037 + 0.006 + 0.036 * math.sin(a), T.z + 0.036 * math.cos(a) + 0.002))
        orient(ph, pos, z_dir, Vector((-1, 0, 0)))
        out["phone"] = ph
        out["phone_kind"] = kind
        out["screen"] = pos + z_dir * 0.006
        glow = C.area_light("PhoneScreenGlow", pos + z_dir * 0.03, pos + z_dir * 1.0, 1.2, "#ffd28a", 0.12)
        glow.data.volume_factor = 0.0
        glow.data.use_shadow = False
        out["glow"] = glow
    for k in ("father", "mother"):
        x, y, r = SEATS[k]
        d = Vector((T.x - x, T.y - y, 0)).normalized()
        side = Vector((d.y, -d.x, 0))
        p = Vector((x, y, 0)) + d * 0.36 + side * 0.04
        if porridge:
            out["bowl_" + k] = bowl(f"Porridge_{k}", (p.x, p.y, T.z), col, M, r=0.062, fill=M["porridge"])
            steam(f"Steam_{k}", (p.x, p.y, T.z + 0.05), radius=0.05, height=0.25, density=1.2, color="#fff6ea", col=col, speed=0.08)
        cs = p + side * 0.1 - d * 0.03
        out["chop_" + k] = chopsticks(f"Chop_{k}", (cs.x, cs.y, T.z + 0.004), math.degrees(math.atan2(d.y, d.x)), col, M)
    pk = plate("Dish_pickles", (T.x - 0.16, T.y + 0.1, T.z), col, M, r=0.07, mat=M["porcelain_blue"])
    lathe("Dish_pickles_fill", [(0.0, 0.02), (0.045, 0.016), (0.05, 0.012)], M["pickles"], col, seg=24, loc=(T.x - 0.16, T.y + 0.1, T.z))
    if covered:
        x, y, r = SEATS["her"]
        d = Vector((T.x - x, T.y - y, 0)).normalized()
        p = Vector((x, y, 0)) + d * 0.34
        b = bowl("HerBowl", (p.x, p.y, T.z), col, M, r=0.058, fill=M["rice"])
        cover = plate("HerBowl_cover", (p.x, p.y, T.z + 0.058), col, M, r=0.075)
        cs = p + Vector((0.09, 0.0, 0.0))
        chopsticks("Chop_her", (cs.x, cs.y, T.z + 0.004), 90, col, M)
        out["her_bowl"] = b
    if fruit:
        out["fruit"] = fruit_plate("CodaFruit", (T.x - 0.2, T.y - 0.12, T.z), col, M, seed=31)
    return out


def coda_parents(S, env, father_pose=None, mother_pose=None):
    """The parents, nine years older, seated side by side on the north side (window behind them)."""
    fx, fy, fr_ = SEATS["father"]
    mx, my, mr = SEATS["mother"]
    fa = S.char("father", loc=(fx, fy, 0), rot_deg=fr_)
    temple_grey(fa, 0.3, grey="#9a958e")
    fbase = seat(fa, fx, fy, fr_, lean=8)
    glasses(fa)
    mo = S.char("mother", loc=(mx, my, 0), rot_deg=mr)
    char_home(mo, hair_grey=0.62)
    mbase = seat(mo, mx, my, mr, lean=8)
    return fa, fbase, mo, mbase


def flyer_aged(flat_obj, folded_obj=None, tiny_obj=None):
    """'Soft with nine years': a warm-yellowed copy of the shared flyer material on these instances only."""
    src = bpy.data.materials.get("FlyerMat")
    if not src:
        return
    m = src.copy()
    m.name = "FlyerMat_aged"
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    sock = b.inputs["Base Color"]
    if sock.is_linked:
        fr = sock.links[0].from_socket
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 0.55
        nt.links.new(fr, mx.inputs[6])
        mx.inputs[7].default_value = C.srgb("#efd9a8")
        nt.links.new(mx.outputs[2], sock)
    b.inputs["Roughness"].default_value = 0.9
    for o in (flat_obj, folded_obj, tiny_obj):
        if o is not None:
            o.data.materials.clear()
            o.data.materials.append(m)
