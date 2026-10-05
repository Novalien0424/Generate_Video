"""CRAM set: a big Taipei cram-school classroom at night (補習班). Shot: S05.
Layout (metres): room x -6..6, y -7 (back) .. 7 (front), ceiling 3.0. Students face +Y (the whiteboard on the front
wall). Rows of long narrow desks either side of a centre aisle (|x| < 0.6). Left wall (x = -6) is a band of
windows onto the rainy night (rain-streaked glass, blue city light). Fluorescent tube rows run front to back.
build(S) returns anchors; seats() lists the seat floor points per row/side.
"""
import bpy, math, random
from mathutils import Vector
import common as C
import kit as K
import street as ST          # shared mesh builder / helpers (my module)

ROWS_Y = [-3.3, -2.15, -1.0, 0.15, 1.3, 2.45, 3.6]
SEAT_DY = -0.48            # chair floor point relative to the desk centre line (students sit behind their desk)
DESK_Z = 0.74
SEAT_Z = 0.46
HER_ROW, HER_X = 3, 0.95


def seat_points():
    pts = []
    for r, y in enumerate(ROWS_Y):
        for side in (-1, 1):
            for k in range(5):
                x = side * (0.95 + k * 0.72)
                pts.append((r, side, k, Vector((x, y + SEAT_DY, 0.0))))
    return pts


def _streak_glass(name):
    """Window glass with rain running down it: noise stretched vertically drives roughness and a faint tint."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = C.srgb("#9fb6cf")
    b.inputs["Alpha"].default_value = 0.22
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    cmb = N.new("ShaderNodeCombineXYZ")
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 22.0
    mv = N.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = 1.6
    L.new(sep.outputs[1], mu.inputs[0]); L.new(sep.outputs[2], mv.inputs[0])
    L.new(mu.outputs[0], cmb.inputs[0]); L.new(mv.outputs[0], cmb.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 2.0
    L.new(cmb.outputs[0], nz.inputs["Vector"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.4; rr.inputs["From Max"].default_value = 0.7
    rr.inputs["To Min"].default_value = 0.02; rr.inputs["To Max"].default_value = 0.35
    L.new(nz.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.surface_render_method = "BLENDED"
    return m


def _night_backdrop(name):
    """Outside the windows: deep blue rain night with soft blobs of city light (emissive, no detail)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    geo = N.new("ShaderNodeNewGeometry")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 1.0
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = C.srgb("#0b1830")
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = C.srgb("#3d6aa8")
    e = ramp.color_ramp.elements.new(0.9); e.color = C.srgb("#8a5ab0")
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 3.0
    return m


def build(S, students=True, seed=5):
    rnd = random.Random(seed)
    col = K.collection("Cram")
    sky = bpy.data.worlds.new("CramWorld"); S.sc.world = sky
    sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
    wall = K.plaster("cram_wall", "#a7b2a8", "#8d988f", scale=1.2, grime=0.15)
    floor = ST.tile_mat("cram_floor", "#7d817c", tile=0.3, wet=0.0, streak=0.0, grout=0.9, plane="xy", rough=0.45, seed=3)
    ceil = C.mat("cram_ceiling", "#d9dcd6", rough=0.9)
    deskm = C.mat("cram_desk", "#c9c2b0", rough=0.5)
    deskleg = C.mat("cram_leg", "#3a3d40", rough=0.5, metal=0.5)
    chairm = C.mat("cram_chair", "#2c3a4a", rough=0.6)
    W, D, H = 9.0, 14.0, 3.0
    mb = ST.MB()
    mb.box((W, D, 0.05), (0, 0, -0.025), floor)
    mb.box((W, D, 0.05), (0, 0, H + 0.025), ceil)
    mb.box((W, 0.1, H), (0, D / 2 + 0.05, H / 2), wall)          # front
    mb.box((W, 0.1, H), (0, -D / 2 - 0.05, H / 2), wall)         # back
    mb.box((0.1, D, H), (W / 2 + 0.05, 0, H / 2), wall)          # right
    # left window wall: sill wall, head wall, mullions
    mb.box((0.1, D, 0.85), (-W / 2 - 0.05, 0, 0.425), wall)
    mb.box((0.1, D, 0.45), (-W / 2 - 0.05, 0, H - 0.225), wall)
    alu = C.mat("cram_alu", "#8d9296", rough=0.35, metal=0.8)
    for k in range(9):
        y = -D / 2 + k * D / 8
        mb.box((0.12, 0.08, H - 1.3), (-W / 2 + 0.02, y, 0.85 + (H - 1.3) / 2), alu)
    mb.box((0.14, D, 0.06), (-W / 2 + 0.02, 0, 0.85), alu)
    mb.box((0.14, D, 0.06), (-W / 2 + 0.02, 0, H - 0.45), alu)
    # teacher's platform, podium, whiteboard (pale rectangle), a monitor, a door at the back right
    mb.box((W, 1.6, 0.2), (0, D / 2 - 0.8, 0.1), C.mat("platform", "#6c6a64", rough=0.6))
    mb.box((1.1, 0.6, 1.05), (-1.6, D / 2 - 1.1, 0.2 + 0.525), C.mat("podium", "#4a4640", rough=0.6))
    wb = C.mat("whiteboard", "#eef1ec", rough=0.25, emission="#eef4ef", strength=1.6)
    mb.box((5.2, 0.04, 1.3), (0.6, D / 2 - 0.02, 1.55), wb)
    mb.box((5.3, 0.06, 1.4), (0.6, D / 2 - 0.0, 1.55), alu)
    mb.box((1.2, 0.08, 0.72), (-3.3, D / 2 - 0.1, 2.35), C.mat("monitor", "#0e1012", rough=0.3))
    mb.box((1.08, 0.02, 0.62), (-3.3, D / 2 - 0.15, 2.35), C.mat("monitor_scr", "#0c0d10", emission="#9fc0d8", strength=1.2))
    mb.box((1.0, 0.06, 2.1), (3.6, -D / 2 + 0.01, 1.05), C.mat("door", "#4d5258", rough=0.5))
    # desks: long narrow rows either side of the centre aisle, with a modesty panel
    for y in ROWS_Y:
        for side in (-1, 1):
            x0, x1 = side * 0.6, side * 4.25
            cx, w = (x0 + x1) / 2, abs(x1 - x0)
            mb.box((w, 0.42, 0.035), (cx, y, DESK_Z), deskm)
            mb.box((w, 0.02, 0.4), (cx, y + 0.2, DESK_Z - 0.22), deskm)
            for lx in (x0 + side * 0.05, cx, x1 - side * 0.05):
                mb.box((0.04, 0.38, DESK_Z), (lx, y, DESK_Z / 2), deskleg)
            # a few books / papers on the desks
            for k in range(5):
                if rnd.random() < 0.7:
                    px = side * (0.95 + k * 0.72) + rnd.uniform(-0.08, 0.08)
                    mb.box((0.26, 0.19, 0.01 + rnd.random() * 0.02), (px, y - 0.02, DESK_Z + 0.02),
                           C.mat("cram_paper", "#e4e1d8", rough=0.8), rot=(0, 0, rnd.uniform(-0.2, 0.2)))
    # chairs (simple stools with a back)
    for (r, side, k, p) in seat_points():
        mb.box((0.38, 0.36, 0.04), (p.x, p.y, SEAT_Z - 0.02), chairm)
        mb.box((0.36, 0.03, 0.34), (p.x, p.y - 0.18, SEAT_Z + 0.22), chairm)
        mb.box((0.03, 0.03, SEAT_Z), (p.x, p.y, SEAT_Z / 2), deskleg)
    mb.obj("CramRoom", col)

    # outside: backdrop + rain on the glass
    gl = _streak_glass("cram_glass")
    K.plane("CramGlass", (D, H - 1.3), (-W / 2 + 0.03, 0, 0.85 + (H - 1.3) / 2), gl, col, rot=(math.pi / 2, 0, math.pi / 2))
    bd = _night_backdrop("cram_night")
    K.plane("CramNight", (D + 10, 8), (-W / 2 - 4.0, 0, 2.0), bd, col, rot=(math.pi / 2, 0, math.pi / 2))
    ST.make_rain("CramRainOut", (-W / 2 - 2.5, -7, 0.0), (-W / 2 - 0.3, 7, 4.5), count=2500, speed=9.0, length=0.35,
                 strength=0.25, alpha=0.3, radius=0.0015, seed=12, col=col, wind=(0.0, 0.0))

    # fluorescent tube rows (visual tubes + one long soft light per row)
    for x in (-3.2, -1.2, 1.2, 3.2):
        for k in range(8):
            y = -6.0 + k * 1.7
            K.box(f"TubeHousing_{x}_{k}", (0.16, 1.26, 0.04), (x, y, H - 0.02), C.mat("tube_housing", "#c9cbc6", rough=0.5), col)
            K.tube_light(f"Tube_{x}_{k}", 1.2, (x, y, H - 0.06), color="#e4f5ec", strength=16.0, col=col,
                         rot=(math.pi / 2, 0, 0))
        l = C.area_light(f"TubeRow_{x}", (x, 0.0, H - 0.1), (x, 0.0, 0.0), 320.0, "#dff2e8", 0.3, size_y=13.0)
        l.data.volume_factor = 0.1
    # the window wall: cold blue rain light coming in (backlight / rim for the rows)
    wl = C.area_light("WindowBlue", (-W / 2 - 0.2, 1.0, 1.7), (0.0, 1.0, 1.0), 700.0, "#5f86d6", 1.6, size_y=13.0)
    wl.data.volume_factor = 0.3
    # front glow off the whiteboard (silhouettes the rows from the front)
    fg = C.area_light("WhiteboardGlow", (0.6, D / 2 - 0.3, 1.6), (0.6, 0.0, 1.0), 300.0, "#e8f2ec", 5.0, size_y=1.4)
    fg.data.volume_factor = 0.2
    C.volume_haze(S.sc, density=0.008, color=(0.85, 0.92, 0.95), anisotropy=0.3, size=14, center=(0, 0, 1.5))
    if hasattr(S.sc.eevee, "shadow_pool_size"):
        S.sc.eevee.shadow_pool_size = "1024"

    env = {"her_seat": Vector((HER_X, ROWS_Y[HER_ROW] + SEAT_DY + 0.02, 0.0)), "seat_z": SEAT_Z, "desk_z": DESK_Z}
    if students:
        import crowd
        pool = crowd.append()
        names = [f"crowd_desk_{k}" for k in range(4)] + [f"crowd_sit_{k}" for k in range(4)]
        for (r, side, k, p) in seat_points():
            if (r == HER_ROW and side == 1 and k == 0):
                continue
            if rnd.random() < 0.3:
                continue
            nm = names[rnd.randrange(4)] if rnd.random() < 0.8 else names[4 + rnd.randrange(4)]
            crowd.place(pool[nm], f"Stu_{r}_{side}_{k}", (p.x + rnd.uniform(-0.04, 0.04), p.y + 0.02, 0.0),
                        180 + rnd.uniform(-8, 8), col=col)
        # silhouettes: darken the crowd materials (backlit by the whiteboard, never lit frontally)
        done = set()
        for o in col.objects:
            if o.name.startswith("Stu_"):
                for m in o.data.materials:
                    if m and m.name not in done and m.use_nodes:
                        done.add(m.name)
                        bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                        if bs and not bs.inputs["Base Color"].is_linked:
                            c = bs.inputs["Base Color"].default_value
                            bs.inputs["Base Color"].default_value = (c[0] * 0.45, c[1] * 0.45, c[2] * 0.45, 1)
    return env
