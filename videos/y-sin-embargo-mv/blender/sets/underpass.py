"""Location 4: the pedestrian underpass, Uncle Hai's corner (S10-S14, S31-S36, S48).

WORLD LAYOUT (metres, z up). The corridor runs along +X; her goal (his corner) is at +X.
  corridor      x 0 .. END_X, y -CW .. +CW, floor z 0, ceiling CH
  lower flight  x -2.7 .. 0 on the -Y half (y -CW .. 0), 9 risers down to the corridor floor
  balcony       x -2.7 .. 0 on the +Y half (y 0 .. CW) at LZ, balustrade on its +X and -Y edges
                (she sings from its front rail, half hidden by the bars)
  mid-landing   x LAND_X0 .. -2.7, full width, z LZ
  upper flight  x UPX0 .. UPX1, climbs from the landing toward -Y to the street (STREET); seen from his
                corner she leaves right-to-left behind the -Y wall
  fan grille    in the stairwell's +Y wall beside the landing
  side passage  at the far end in the +Y wall (x SIDE_X0 .. END_X), morning commuters turn into it
  his corner    stool at HAI, case beside him toward the -Y wall, clip lamp on a conduit on the -Y wall
The stairwell above the landing and both flights is open to the night sky (rain).

States: "night" (empty, cold tubes, blue night slab, one amber lamp), "morning" (daylight down both
stairwells, tubes on, lamp off, commuters added by the shot).

Local helpers here (not in lib): world-space tile shader, leg IK, sternum contacts, finger poses,
seated/crouched poses, wet look, the bandoneon, the cassette recorder, the case, the scar and the
scarf-loosen shape key, a procedural stair/floor footstep walker.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, Quaternion
import numpy as np
import common as C
import kit as K
import anim as A

from hai_kit import *                                # Uncle Hai's props + rig helpers (moved there)
from hai_kit import _postcard_image, _img_mat, _smooth
import hai_kit as _hk

# ---------------------------------------------------------------- layout
CW = 2.4            # corridor half width
CH = 3.2            # corridor ceiling
END_X = 24.8        # far end wall
LZ = 1.5            # mid-landing / balcony height
STREET = 3.9
N_LO = 9            # lower flight risers
RISE_LO = LZ / N_LO
TREAD = 0.30
LO_X0 = -N_LO * TREAD   # top edge of the lower flight (-2.7)
LAND_X0 = -8.4
UPX0, UPX1 = -6.6, -2.7
N_UP = 15
RISE_UP = (STREET - LZ) / N_UP
SIDE_X0 = 21.8
SIDE2_X0, SIDE2_X1 = 20.9, 22.45   # second exit on the -Y wall (morning crossing flow)
HAI = Vector((23.2, -1.0, 0.0))
LAMP = Vector((22.75, -CW + 0.07, 1.48))
FAN_X = -1.25

PAL = {
    "tile_cream": "#cfc5aa", "tile_teal": "#3e7570", "grout": "#2e2a24", "band": "#24403d",
    "floor": "#5b5a55", "concrete": "#6d6a64", "ceiling": "#8a877e",
    "tube": "#dff5ea", "night": "#5d7cb8", "amber": "#ffa040",
}

COL = None


def _col():
    global COL
    if COL is None:
        COL = K.collection("underpass")
    return COL


# ---------------------------------------------------------------- materials
def _node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def tile_mat(name, upper, lower=None, band_z=1.25, size=0.105, grout=PAL["grout"], axis="x", rough=0.32,
             grime=0.45, wet=0.0, mortar=0.007):
    """Small square ceramic tiles in WORLD coordinates (tile size constant on every wall).
    axis = world axis running along the wall ('x' for walls whose normal is +-Y, 'y' for +-X walls,
    'xy' for floors). Two-tone: `lower` colour below band_z with a dark band. Grime: darker grout,
    vertical drip streaks, darker toward the floor."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    if axis == "x":
        nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    elif axis == "y":
        nt.links.new(sep.outputs["Y"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    else:
        nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.offset_frequency = 1
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (0.86, 0.86, 0.86, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    nt.links.new(comb.outputs[0], br.inputs["Vector"])
    # base colour: upper / lower (+ band)
    base = C.srgb(upper)
    if lower:
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = band_z
        nt.links.new(sep.outputs["Z"], gt.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = C.srgb(lower); mix.inputs[7].default_value = C.srgb(upper)
        nt.links.new(gt.outputs[0], mix.inputs["Factor"])
        # dark band 2 tiles high just above band_z
        bd1 = nt.nodes.new("ShaderNodeMath"); bd1.operation = "SUBTRACT"; bd1.inputs[1].default_value = band_z + size
        nt.links.new(sep.outputs["Z"], bd1.inputs[0])
        bd2 = nt.nodes.new("ShaderNodeMath"); bd2.operation = "ABSOLUTE"; nt.links.new(bd1.outputs[0], bd2.inputs[0])
        bd3 = nt.nodes.new("ShaderNodeMath"); bd3.operation = "LESS_THAN"; bd3.inputs[1].default_value = size * 0.98
        nt.links.new(bd2.outputs[0], bd3.inputs[0])
        mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
        nt.links.new(mix.outputs[2], mix2.inputs[6]); mix2.inputs[7].default_value = C.srgb(PAL["band"])
        nt.links.new(bd3.outputs[0], mix2.inputs["Factor"])
        col_src = mix2.outputs[2]
    else:
        rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = base
        col_src = rgb.outputs[0]
    # per-tile variation (brick color 1/2) * base
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(col_src, mul.inputs[6]); nt.links.new(br.outputs["Color"], mul.inputs[7])
    # grout colour where mortar
    gm = nt.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"
    nt.links.new(mul.outputs[2], gm.inputs[6]); gm.inputs[7].default_value = C.srgb(grout)
    nt.links.new(br.outputs["Fac"], gm.inputs["Factor"])
    # grime: streaks (noise stretched vertically) + darker toward floor
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.0, 3.0, 0.35) if axis != "xy" else (1.2, 1.2, 1.2)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = _node(nt, "ShaderNodeTexNoise", Scale=2.0, Detail=6.0, Roughness=0.6)
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.35; rr.inputs["From Max"].default_value = 0.75
    rr.inputs["To Min"].default_value = 1.0; rr.inputs["To Max"].default_value = 1.0 - grime * 0.6
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    fl = nt.nodes.new("ShaderNodeMapRange")
    fl.inputs["From Min"].default_value = 0.0; fl.inputs["From Max"].default_value = 0.9
    fl.inputs["To Min"].default_value = 1.0 - grime * 0.55; fl.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], fl.inputs["Value"])
    g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "MULTIPLY"
    nt.links.new(rr.outputs[0], g2.inputs[0]); nt.links.new(fl.outputs[0], g2.inputs[1])
    dirt = nt.nodes.new("ShaderNodeMix"); dirt.data_type = "RGBA"; dirt.blend_type = "MULTIPLY"
    dirt.inputs["Factor"].default_value = 1.0
    nt.links.new(gm.outputs[2], dirt.inputs[6])
    cg = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(g2.outputs[0], cg.inputs[k])
    nt.links.new(cg.outputs[0], dirt.inputs[7])
    nt.links.new(dirt.outputs[2], b.inputs["Base Color"])
    # roughness: glossy glaze, rough grout; wet lowers it
    rmr = nt.nodes.new("ShaderNodeMapRange")
    rmr.inputs["To Min"].default_value = rough * (1 - wet)
    rmr.inputs["To Max"].default_value = 0.85 * (1 - 0.5 * wet)
    nt.links.new(br.outputs["Fac"], rmr.inputs["Value"])
    nt.links.new(rmr.outputs[0], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.invert = True
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.55
    return m


def floor_mat(name, color=PAL["floor"], size=0.4, wet=0.5, puddles=0.58, flow=False):
    """Stone floor tiles in world XY, wet: puddle mask -> mirror-ish patches."""
    m = tile_mat(name, color, None, size=size, grout="#1c1b19", axis="xy", rough=0.5, grime=0.5, wet=0.0,
                 mortar=0.006)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = [n for n in nt.nodes if n.type == "NEW_GEOMETRY"][0]
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.7, 1.4, 1.0)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = _node(nt, "ShaderNodeTexNoise", Scale=1.6, Detail=5.0, Roughness=0.55)
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = puddles - 0.04; ramp.inputs["From Max"].default_value = puddles + 0.04
    ramp.inputs["To Min"].default_value = 0.0; ramp.inputs["To Max"].default_value = 1.0
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"])
    old = b.inputs["Roughness"].links[0].from_socket
    mn = nt.nodes.new("ShaderNodeMix"); mn.data_type = "FLOAT"
    nt.links.new(ramp.outputs[0], mn.inputs["Factor"])
    wm = nt.nodes.new("ShaderNodeMath"); wm.operation = "MULTIPLY"; wm.inputs[1].default_value = 1.0 - wet * 0.6
    nt.links.new(old, wm.inputs[0])
    nt.links.new(wm.outputs[0], mn.inputs[2])
    mn.inputs[3].default_value = 0.04
    nt.links.new(mn.outputs[0], b.inputs["Roughness"])
    # puddles are darker (wet stone)
    bc = b.inputs["Base Color"].links[0].from_socket
    dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"
    nt.links.new(ramp.outputs[0], dk.inputs["Factor"])
    nt.links.new(bc, dk.inputs[6]); dk.inputs[7].default_value = (0.45, 0.45, 0.47, 1)
    nt.links.new(dk.outputs[2], b.inputs["Base Color"])
    return m


def water_steps_mat(name, color="#55534e", flow_dir=(1, 0, 0), speed=0.55):
    """Wet concrete steps with a thin sheet of rain water running down them: stretched noise moving
    along flow_dir with time (driver on #frame, seek-safe) drives roughness + a faint normal ripple."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    v = nt.nodes.new("ShaderNodeValue"); v.label = "time"
    d = v.outputs[0].driver_add("default_value")
    d.driver.expression = "frame/24.0"
    off = nt.nodes.new("ShaderNodeVectorMath"); off.operation = "SCALE"
    nt.links.new(v.outputs[0], off.inputs["Scale"])
    off.inputs[0].default_value = (-flow_dir[0] * speed, -flow_dir[1] * speed, -flow_dir[2] * speed)
    add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"
    nt.links.new(geo.outputs["Position"], add.inputs[0]); nt.links.new(off.outputs[0], add.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping")
    sx = (0.5, 6.0, 1.0) if abs(flow_dir[0]) > abs(flow_dir[1]) else (6.0, 0.5, 1.0)
    mp.inputs["Scale"].default_value = sx
    nt.links.new(add.outputs[0], mp.inputs["Vector"])
    nz = _node(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=4.0, Roughness=0.5)
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.42; rr.inputs["From Max"].default_value = 0.62
    rr.inputs["To Min"].default_value = 0.03; rr.inputs["To Max"].default_value = 0.42
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.003
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # grimy concrete colour
    n2 = _node(nt, "ShaderNodeTexNoise", Scale=4.0, Detail=8.0)
    nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = tuple(c * 0.55 for c in C.srgb(color)[:3]) + (1,)
    ramp.color_ramp.elements[1].color = C.srgb(color)
    nt.links.new(n2.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def concrete(name, color=PAL["concrete"], rough=0.85):
    return K.plaster(name, color, "#3f3d39", scale=1.5, rough=rough, grime=0.4)


MATS = {}


def mats():
    if MATS:
        return MATS
    MATS["wall_x"] = tile_mat("UP_wall_x", PAL["tile_cream"], PAL["tile_teal"], axis="x")
    MATS["wall_y"] = tile_mat("UP_wall_y", PAL["tile_cream"], PAL["tile_teal"], axis="y")
    MATS["wall_x_hi"] = tile_mat("UP_wallhi_x", PAL["tile_cream"], PAL["tile_teal"], band_z=LZ + 1.25, axis="x")
    MATS["wall_y_hi"] = tile_mat("UP_wallhi_y", PAL["tile_cream"], PAL["tile_teal"], band_z=LZ + 1.25, axis="y")
    MATS["floor"] = floor_mat("UP_floor", wet=0.45, puddles=0.6)
    MATS["floor_wet"] = floor_mat("UP_floor_wet", wet=0.9, puddles=0.5)
    MATS["landing"] = floor_mat("UP_landing", color="#55544f", wet=0.85, puddles=0.48)
    MATS["steps_lo"] = water_steps_mat("UP_steps_lo", flow_dir=(1, 0, 0))
    MATS["steps_up"] = water_steps_mat("UP_steps_up", flow_dir=(0, 1, 0))
    MATS["ceiling"] = K.plaster("UP_ceiling", PAL["ceiling"], "#4a4741", scale=1.2, rough=0.9, grime=0.55)
    MATS["concrete"] = concrete("UP_concrete")
    MATS["rail"] = C.mat("UP_rail", "#4c5355", rough=0.35, metal=0.85)
    MATS["rail_wet"] = C.mat("UP_rail_wet", "#5a6264", rough=0.18, metal=0.9)
    MATS["nosing"] = C.mat("UP_nosing", "#77736a", rough=0.3, metal=0.8)
    MATS["dark_metal"] = C.mat("UP_dkmetal", "#23272a", rough=0.5, metal=0.7)
    MATS["housing"] = C.mat("UP_housing", "#b9b9b2", rough=0.55, metal=0.2)
    MATS["black"] = C.mat("UP_black", "#060708", rough=0.9)
    return MATS


# ---------------------------------------------------------------- geometry helpers


def _box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
    return K.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, _col(),
                 bevel=bevel)


def _stairs(name, n, origin, run_dir, rise, tread, width_dir, width, mat, nosing=True):
    """Solid flight built from n blocks. origin = bottom front corner at floor z of step 1 (world);
    run_dir = unit horizontal vector the flight CLIMBS along; width_dir = unit horizontal vector across."""
    o = Vector(origin); r = Vector(run_dir).normalized(); w = Vector(width_dir).normalized()
    bm = bmesh.new()
    for i in range(n):
        # step i: from run i*tread to (i+1)*tread ... block from base to top (i+1)*rise
        a = o + r * (i * tread)
        b_ = o + r * ((i + 1) * tread if i < n - 1 else (i + 1) * tread)
        z0, z1 = o.z - 0.02 - 0.3 if i == 0 else o.z + (i) * rise - 0.4, o.z + (i + 1) * rise
        z0 = min(z0, o.z + (i + 1) * rise - 0.4)
        corners = [a, a + w * width, b_ + w * width, b_]
        vs = [bm.verts.new((c.x, c.y, z0)) for c in corners] + [bm.verts.new((c.x, c.y, z1)) for c in corners]
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[k] for k in f])
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    _col().objects.link(ob)
    ob.data.materials.append(mat)
    # UVs not needed (world-space shaders)
    if nosing:
        for i in range(n):
            p = o + r * (i * tread) + w * (width / 2)
            z = o.z + (i + 1) * rise
            rot = (0, 0, math.atan2(w.y, w.x))
            K.box(f"{name}_nose{i}", (width - 0.06, 0.035, 0.012), (p.x + r.x * 0.017, p.y + r.y * 0.017, z + 0.003),
                  mats()["nosing"], _col(), rot=rot)
    return ob


def _rail_run(name, p0, p1, h=1.0, bars=True, spacing=0.12, mat=None, post_every=1.4, top_r=0.024):
    """Metal balustrade from p0 to p1 (bottom points, may slope): top rail tube, mid rail, vertical bars."""
    mat = mat or mats()["rail"]
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    objs = []
    # top rail
    mid = (p0 + p1) / 2 + Vector((0, 0, h))
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    t = K.cyl(name + "_top", top_r, L + 0.06, mid, mat, _col(), rot=rot, verts=16)
    objs.append(t)
    m2 = K.cyl(name + "_mid", 0.012, L, (p0 + p1) / 2 + Vector((0, 0, 0.12)), mat, _col(), rot=rot, verts=10)
    objs.append(m2)
    # posts
    np_ = max(2, int(L / post_every) + 1)
    for i in range(np_):
        p = p0 + d * (i / (np_ - 1))
        objs.append(K.cyl(f"{name}_post{i}", 0.022, h, p + Vector((0, 0, h / 2)), mat, _col(), verts=12))
    if bars:
        nb = int(L / spacing)
        src = None
        for i in range(1, nb):
            p = p0 + d * (i / nb)
            if src is None:
                src = K.cyl(f"{name}_bar", 0.008, h - 0.12, p + Vector((0, 0, 0.12 + (h - 0.12) / 2)), mat, _col(), verts=8)
                objs.append(src)
            else:
                objs.append(K.instance(src, f"{name}_bar{i}", p + Vector((0, 0, 0.12 + (h - 0.12) / 2)), col=_col()))
    return objs


def _tube(name, x, y, z, length=1.25, on=True, color=PAL["tube"], strength=14.0, energy=55.0, axis="x",
          vol=0.12):
    """Ceiling fluorescent fixture: metal housing + tube (+ area light when on)."""
    rot = (0, math.radians(90), 0) if axis == "x" else (math.radians(90), 0, 0)
    hs = (length + 0.08, 0.16, 0.06) if axis == "x" else (0.16, length + 0.08, 0.06)
    K.box(name + "_h", hs, (x, y, z + 0.03), mats()["housing"], _col(), bevel=0.01)
    em = C.emissive(name + "_m", color, strength if on else 0.0) if on else C.mat(name + "_off", "#9a9e9a", 0.3)
    t = K.cyl(name, 0.019, length, (x, y, z - 0.025), em, _col(), rot=rot, verts=12)
    t.visible_shadow = False
    L = None
    if on:
        l = bpy.data.lights.new(name + "_L", "AREA"); l.shape = "RECTANGLE"
        l.size = length if axis == "x" else 0.08
        l.size_y = 0.08 if axis == "x" else length
        l.energy = energy; l.color = C.srgb(color)[:3]
        if hasattr(l, "volume_factor"):
            l.volume_factor = vol
        L = bpy.data.objects.new(name + "_L", l); _col().objects.link(L)
        L.location = (x, y, z - 0.05)
    return t, L


# ---------------------------------------------------------------- the set
def build_structure(state="night"):
    M = mats()
    W = CW
    # --- corridor floor / ceiling / walls
    _box("C_floor", 0, END_X, -W, W, -0.2, 0.0, M["floor"])
    # wetter strip near the stairs (rain tracked in)
    wf = K.plane("C_floor_wet", (5.0, 2 * W - 0.02), (2.5, 0, 0.002), M["floor_wet"], _col())
    _box("C_ceiling", -0.3, END_X, -W - 0.3, W + 0.3, CH, CH + 0.7, M["ceiling"])
    _box("C_wall_L", 0, END_X, W, W + 0.3, 0, CH, M["wall_x"])            # +Y wall (we split for side passage below)
    _box("C_wall_R", 0, SIDE2_X0, -W - 0.3, -W, 0, CH, M["wall_x"])
    _box("C_wall_R2", SIDE2_X1, END_X, -W - 0.3, -W, 0, CH, M["wall_x"])
    _box("C_wall_R_lintel", SIDE2_X0, SIDE2_X1, -W - 0.3, -W, CH - 0.45, CH, M["wall_x"])
    # second passage (-Y): short, ends in a stair up to the street
    S2_Y1 = -W - 6.5
    _box("S2_floor", SIDE2_X0, SIDE2_X1, S2_Y1, -W, -0.2, 0, M["floor"])
    _box("S2_ceiling", SIDE2_X0 - 0.3, SIDE2_X1 + 0.3, S2_Y1, -W, CH - 0.45, CH + 0.4, M["ceiling"])
    _box("S2_wall_a", SIDE2_X0 - 0.3, SIDE2_X0, S2_Y1, -W, 0, CH, M["wall_y"])
    _box("S2_wall_b", SIDE2_X1, SIDE2_X1 + 0.3, S2_Y1, -W, 0, CH, M["wall_y"])
    _stairs("S2_stairs", 12, (SIDE2_X0, S2_Y1 + 3.6, 0.0), (0, -1, 0), 0.17, 0.3, (1, 0, 0), SIDE2_X1 - SIDE2_X0, M["steps_up"])
    _box("S2_back", SIDE2_X0 - 0.3, SIDE2_X1 + 0.3, S2_Y1 - 0.3, S2_Y1, 0, 6, M["concrete"])
    _box("C_end", END_X, END_X + 0.3, -W - 0.3, W + 0.3, 0, CH, M["wall_y"])
    # side passage cut: replace the part of +Y wall at the far end by an opening
    bpy.data.objects.remove(bpy.data.objects["C_wall_L"], do_unlink=True)
    _box("C_wall_L", 0, SIDE_X0, W, W + 0.3, 0, CH, M["wall_x"])
    _box("C_wall_L_lintel", SIDE_X0, END_X, W, W + 0.3, CH - 0.45, CH, M["wall_x"])
    # side passage (+Y) with its own stair up at the end (daylight in the morning)
    SP_Y1 = W + 7.0
    _box("SP_floor", SIDE_X0, END_X, W, SP_Y1, -0.2, 0, M["floor"])
    _box("SP_ceiling", SIDE_X0 - 0.3, END_X + 0.3, W, SP_Y1, CH - 0.45, CH + 0.4, M["ceiling"])
    _box("SP_wall_a", SIDE_X0 - 0.3, SIDE_X0, W, SP_Y1, 0, CH, M["wall_y"])
    _box("SP_wall_b", END_X, END_X + 0.3, W, SP_Y1, 0, CH, M["wall_y"])
    _stairs("SP_stairs", 12, (SIDE_X0, SP_Y1 - 3.6, 0.0), (0, 1, 0), 0.17, 0.3, (1, 0, 0), END_X - SIDE_X0, M["steps_up"])
    _box("SP_back", SIDE_X0 - 0.3, END_X + 0.3, SP_Y1, SP_Y1 + 0.3, 0, 6, M["concrete"])
    # pilasters for rhythm along the corridor
    for i, x in enumerate((4.2, 10.4, 16.6)):
        for s in (-1, 1):
            _box(f"C_pil{i}_{s}", x - 0.25, x + 0.25, s * W - (0.12 if s > 0 else -0.12), s * W, 0, CH,
                 M["wall_y"] if False else M["wall_x"])
    # drainage channel grate along the -Y wall
    K.box("C_drain", (END_X - 0.4, 0.16, 0.012), (END_X / 2, -W + 0.12, 0.004), M["dark_metal"], _col())
    # cable tray + pipes under the ceiling along +Y wall
    K.cyl("C_pipe1", 0.045, END_X, (END_X / 2, W - 0.12, CH - 0.18), M["dark_metal"], _col(),
          rot=(0, math.radians(90), 0), verts=16)
    K.cyl("C_pipe2", 0.03, END_X, (END_X / 2, W - 0.24, CH - 0.12), M["housing"], _col(),
          rot=(0, math.radians(90), 0), verts=12)

    # --- stairwell
    # lower flight on the -Y half: climbs toward -X from x=0 to LO_X0
    _stairs("ST_lower", N_LO, (0.0, -W, 0.0), (-1, 0, 0), RISE_LO, TREAD, (0, 1, 0), W, M["steps_lo"])
    # balcony (+Y half) slab and its front face toward the corridor
    _box("ST_balcony", LO_X0, 0.0, 0.0, W, 0.0, LZ, M["concrete"])
    K.box("ST_balcony_top", (abs(LO_X0), W, 0.02), (LO_X0 / 2, W / 2, LZ - 0.005), M["landing"], _col())
    _box("ST_balcony_face", -0.02, 0.0, 0.0, W, 0.0, LZ, M["wall_y"])
    # a service door in the balcony face (dark, illegible)
    K.box("ST_door", (0.03, 0.9, 1.35), (0.01, 1.3, 0.68), C.mat("UP_door", "#2c3433", 0.6, 0.3), _col())
    # landing
    _box("ST_landing", LAND_X0, LO_X0, -W, W, 0.0, LZ, M["concrete"])
    K.box("ST_landing_top", (abs(LAND_X0 - LO_X0), 2 * W, 0.02), ((LAND_X0 + LO_X0) / 2, 0, LZ - 0.005), M["landing"], _col())
    # upper flight: climbs from the landing toward -Y
    _stairs("ST_upper", N_UP, (UPX0, -W, LZ), (0, -1, 0), RISE_UP, TREAD, (1, 0, 0), UPX1 - UPX0, M["steps_up"])
    UY1 = -W - N_UP * TREAD
    _box("ST_street_top", UPX0 - 0.3, UPX1 + 0.3, UY1 - 3.0, UY1, STREET - 0.4, STREET, M["landing"])
    # stairwell walls (to street level + parapet)
    # +Y stairwell wall with an opening for the fan
    fx0, fx1, fz0, fz1 = FAN_X - 0.8, FAN_X + 0.8, LZ + 1.3 - 0.8, LZ + 1.3 + 0.8
    _box("ST_wall_L", LAND_X0, fx0, W, W + 0.3, 0, STREET + 0.9, M["wall_x_hi"])
    _box("ST_wall_L2", fx1, 0.0, W, W + 0.3, 0, STREET + 0.9, M["wall_x_hi"])
    _box("ST_wall_L3", fx0, fx1, W, W + 0.3, 0, fz0, M["wall_x_hi"])
    _box("ST_wall_L4", fx0, fx1, W, W + 0.3, fz1, STREET + 0.9, M["wall_x_hi"])
    _box("ST_wall_R_lo", LO_X0, 0.0, -W - 0.3, -W, 0, STREET + 0.9, M["wall_x"])         # -Y beside lower flight
    _box("ST_wall_R_lo2", LAND_X0, UPX0, -W - 0.3, -W, 0, STREET + 0.9, M["wall_x_hi"])
    _box("ST_wall_end", LAND_X0 - 0.3, LAND_X0, -W - 0.3, W + 0.3, 0, STREET + 0.9, M["wall_y_hi"])
    _box("ST_up_wall_a", UPX0 - 0.3, UPX0, UY1 - 3.0, -W, 0, STREET + 0.9, M["wall_y_hi"])
    _box("ST_up_wall_b", UPX1, UPX1 + 0.3, UY1 - 3.0, -W, 0, STREET + 0.9, M["wall_y_hi"])
    # above the corridor mouth: the slab face from CH to street
    _box("ST_lintel", -0.3, 0.0, -W - 0.3, W + 0.3, CH, STREET + 0.9, M["concrete"])
    # parapet rails at street level around the open stairwell
    _rail_run("PR_end", (LAND_X0 + 0.1, -W, STREET + 0.9), (LAND_X0 + 0.1, W, STREET + 0.9), h=0.9, bars=False)
    _rail_run("PR_L", (LAND_X0, W - 0.05, STREET + 0.9), (0.0, W - 0.05, STREET + 0.9), h=0.9, bars=False)
    # street surroundings (black building mass + far city glow)
    _box("ST_street_L", LAND_X0 - 6, 6, W + 0.3, W + 8, STREET - 0.4, STREET, M["landing"])
    _box("ST_street_R1", LAND_X0 - 6, UPX0 - 0.3, -W - 12, -W - 0.3, STREET - 0.4, STREET, M["landing"])
    _box("ST_street_R2", UPX1 + 0.3, 6, -W - 12, -W - 0.3, STREET - 0.4, STREET, M["landing"])
    _box("ST_street_R3", UPX0 - 0.3, UPX1 + 0.3, -W - 12, UY1 - 3.0, STREET - 0.4, STREET, M["landing"])
    _box("ST_bldg", LAND_X0 - 9, LAND_X0 - 4, -14, 14, STREET, STREET + 18, C.mat("UP_bldg", "#08090b", 0.9))
    _box("ST_bldg2", -4, 8, W + 5, W + 9, STREET, STREET + 22, C.mat("UP_bldg2", "#07080a", 0.9))
    # glowing window/sign blocks on the building (illegible)
    rnd = random.Random(11)
    for i in range(26):
        x = rnd.uniform(-3.5, 7.5); z = STREET + rnd.uniform(1.5, 18)
        c = rnd.choice(["#ffd9a0", "#bfe0ff", "#ff6fa8", "#7ff0e0"])
        s = 3.0 if c in ("#ffd9a0", "#bfe0ff") else 6.0
        K.box(f"ST_win{i}", (rnd.uniform(0.6, 1.4), 0.05, rnd.uniform(0.5, 1.0)), (x, W + 4.97, z),
              C.emissive(f"UP_win{i}", c, s * rnd.uniform(0.5, 1.0)), _col())

    # --- balustrades: balcony front (+X edge) and side (-Y edge over the lower flight)
    _rail_run("RL_front", (-0.06, 0.05, LZ), (-0.06, W - 0.05, LZ), h=1.02)
    _rail_run("RL_side", (LO_X0, 0.03, LZ), (-0.06, 0.03, LZ), h=1.02)
    # wall handrail along the lower flight (-Y wall), sloping
    _rail_run("RL_wall", (LO_X0 + 0.1, -W + 0.08, LZ - 0.05), (0.2, -W + 0.08, -0.05), h=0.9, bars=False, post_every=1.5,
              top_r=0.02)
    # upper flight centre rail (sloping toward street)
    UYm = -W - N_UP * TREAD
    _rail_run("RL_up", ((UPX0 + UPX1) / 2, -W - 0.15, LZ), ((UPX0 + UPX1) / 2, UYm + 0.2, STREET), h=0.9, bars=False,
              post_every=1.6, top_r=0.02)
    return {}


def build_fan(S):
    """Big ventilation fan grille in the stairwell's +Y wall beside the landing (FG left in S10).
    The blades turn slowly (driver on frame); a cold light from the shaft behind throws their shadows."""
    M = mats()
    cx, cz, R = FAN_X, LZ + 1.3, 0.8
    y = CW
    # recess frame
    K.box("FAN_frame", (2 * R + 0.3, 0.12, 2 * R + 0.3), (cx, y - 0.02, cz), M["dark_metal"], _col(), bevel=0.02)
    # shaft box behind (cuts the wall visually: dark box)
    # shaft: dark sides, a cold glowing back (so the grille and blades read backlit)
    for i, (sx, sz_, w_, h_) in enumerate(((0, 1, 2 * R, 0.04), (0, -1, 2 * R, 0.04), (1, 0, 0.04, 2 * R), (-1, 0, 0.04, 2 * R))):
        K.box(f"FAN_shaftwall{i}", (w_, 0.9, h_), (cx + sx * R, y + 0.45, cz + sz_ * R), M["black"], _col())
    K.box("FAN_back", (2 * R, 0.04, 2 * R), (cx, y + 0.9, cz), C.emissive("UP_fanback", "#a9c4d4", 1.4), _col())
    # grille slats (horizontal) in front
    src = None
    n = 15
    for i in range(n):
        z = cz - R + (i + 0.5) * (2 * R / n)
        if src is None:
            src = box_o("FAN_slat", (2 * R + 0.1, 0.07, 0.022), (cx, y - 0.08, z), M["rail"], rot=(math.radians(35), 0, 0))
        else:
            K.instance(src, f"FAN_slat{i}", (cx, y - 0.08, z), rot=(math.radians(35), 0, 0), col=_col())
    # rotor: hub + 5 blades, spins about Y
    hub = K.cyl("FAN_hub", 0.12, 0.12, (cx, y + 0.18, cz), M["dark_metal"], _col(), rot=(math.radians(90), 0, 0))
    rotor = bpy.data.objects.new("FAN_rotor", None); _col().objects.link(rotor)
    rotor.location = (cx, y + 0.2, cz)
    for i in range(5):
        a = i * 2 * math.pi / 5
        bl = box_o(f"FAN_blade{i}", (0.2, 0.02, R - 0.12), (0, 0, (R - 0.1) / 2 + 0.05), M["dark_metal"],
                   rot=(0, math.radians(18), 0))
        piv = bpy.data.objects.new(f"FAN_piv{i}", None); _col().objects.link(piv)
        piv.parent = rotor
        piv.rotation_euler = (0, a, 0)
        bl.parent = piv
    d = rotor.driver_add("rotation_euler", 1).driver
    d.expression = "frame*0.035"
    # shaft light (cold) behind the rotor shining into the stairwell
    l = C.spot_light("FAN_light", (cx, y + 0.8, cz + 0.1), (cx + 0.3, y - 2.6, LZ + 0.4), 160, "#bcd8f0", angle=80,
                     blend=0.35, radius=0.2)
    l.data.volume_factor = 1.0
    return rotor


def build_tubes(state="night"):
    """Fluorescent tubes along the corridor centre line, transverse fixtures in the stairwell mouth.
    Night: a couple dead (rhythm), the last section before his corner dim so his amber pool reads."""
    lights = []
    xs = [1.4 + i * 2.6 for i in range(9)]   # 1.4 .. 22.2
    dead = {3} if state == "night" else set()
    for i, x in enumerate(xs):
        on = i not in dead
        e = 46.0
        if state == "night" and x > 19.0:
            e = 20.0      # dim tube over his corner: the amber lamp wins there
        t, L = _tube(f"TUBE{i}", x, 0.0, CH - 0.02, on=on, energy=e, strength=12.0 if e > 20 else 6.0)
        if L:
            lights.append(L)
    # side passage tube + its cold spill out of the opening (cold rim behind his corner)
    _tube("TUBE_sp", (SIDE_X0 + END_X) / 2, CW + 2.5, CH - 0.47, on=True, energy=30.0, axis="y",
          strength=8.0)
    sp = C.area_light("SP_spill", ((SIDE_X0 + END_X) / 2, CW + 1.2, 2.2), ((SIDE_X0 + END_X) / 2 - 0.5, -1.0, 0.9),
                      70.0 if state == "night" else 40.0, "#bfe6f0", 1.6)
    sp.data.volume_factor = 0.4
    _tube("TUBE_s2", (SIDE2_X0 + SIDE2_X1) / 2, -CW - 3.2, CH - 0.47, on=True, energy=10.0 if state == "night" else 25.0,
          axis="y", strength=4.0)
    # stairwell: one cold wall lamp above the corridor mouth (lights the balcony and the lower flight)
    wl = C.area_light("ST_walllamp", (-0.35, 0.0, CH + 0.35), (-1.6, 0.0, LZ), 30.0, "#d2eee6", 0.5)
    wl.data.volume_factor = 0.2
    K.box("ST_walllamp_box", (0.1, 0.5, 0.07), (-0.32, 0.0, CH + 0.4), C.emissive("UP_wl", "#e6fff6", 2.5), _col())
    return lights


def build_lights(S, state="night"):
    """World, night slab / daylight, haze."""
    if state == "night":
        C.world(S.sc, (0.004, 0.006, 0.012), 1.0)
        # blue night slab down the open stairwell
        sky = C.area_light("SKY_slab", ((LAND_X0 + 0) / 2, -1.5, STREET + 5.0), ((LAND_X0 + 0) / 2, -1.0, 0.0), 900.0,
                           PAL["night"], 6.5, size_y=9.0)
        sky.data.volume_factor = 0.35
        # faint street glow spilling from the top of the upper flight
        g = C.area_light("SKY_streetglow", ((UPX0 + UPX1) / 2, -CW - N_UP * TREAD - 1.2, STREET + 1.6),
                         ((UPX0 + UPX1) / 2, -1.0, LZ), 150.0, "#7a8fd0", 3.0)
        g.data.volume_factor = 0.3
        hz = C.volume_haze(S.sc, density=0.011, color=(0.82, 0.9, 1.0), anisotropy=0.35, size=40, center=(9.0, -2.0, 2.0))
        hz.scale = (40, 26, 10)
        # denser air in his corner so the clip lamp draws a soft cone
        hc = C.volume_haze(S.sc, density=0.035, color=(1.0, 0.95, 0.9), anisotropy=0.5, size=4, center=(HAI.x - 0.6, HAI.y - 0.6, 1.2))
        hc.name = "Haze_corner"
        hc.scale = (3.2, 2.6, 2.4)
    else:
        C.world(S.sc, (0.02, 0.02, 0.022), 1.0)
        sun = C.area_light("DAY_stair", ((LAND_X0 + 0) / 2, -1.0, STREET + 5.0), ((LAND_X0 + 0) / 2 + 3, 0.0, 0.0), 2600.0,
                           "#ffe2b8", 6.0, size_y=8.0)
        sun.data.volume_factor = 0.6
        sp = C.area_light("DAY_sidepass", ((SIDE_X0 + END_X) / 2, CW + 6.6, 3.6), ((SIDE_X0 + END_X) / 2, 0.0, 0.6),
                          1500.0, "#ffd9a8", 2.4, size_y=2.0)
        sp.data.volume_factor = 1.0
        s2 = C.area_light("DAY_side2", ((SIDE2_X0 + SIDE2_X1) / 2, -CW - 5.8, 3.6), ((SIDE2_X0 + SIDE2_X1) / 2 + 0.6, -0.6, 0.9),
                          1300.0, "#ffe0b0", 1.6, size_y=2.0)
        s2.data.volume_factor = 1.0
        hz = C.volume_haze(S.sc, density=0.012, color=(1.0, 0.9, 0.75), anisotropy=0.45, size=40, center=(9.0, -2.0, 2.0))
        hz.scale = (40, 26, 10)
        # morning warmth reaching the far end: a soft gold bounce on the end wall from the side exits
        eb = C.area_light("DAY_endbounce", (END_X - 1.2, 0.8, 2.6), (END_X, -0.8, 1.2), 90.0, "#ffcf94", 2.0)
        eb.data.volume_factor = 0.2
    return hz


def _rain(name, bounds_min, bounds_max, count=3000, speed=8.5, length=0.32, color="#c8d4e8", strength=0.22,
          seed=4, wind=(0.25, 0.0)):
    """Local copy of kit.rain (its Mesh Line socket 'End Location' is called 'Offset' in Blender 5.2):
    falling streaks in a box, z = top - ((t*speed + offset) mod height), a pure function of the frame."""
    mn, mx = Vector(bounds_min), Vector(bounds_max)
    size = mx - mn
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.location = mn
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(count):
        bm.verts.new((rnd.random() * size.x, rnd.random() * size.y, rnd.random() * size.z))
    bm.to_mesh(me); bm.free()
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
    md = N.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; md.inputs[1].default_value = size.z
    L.new(sub.outputs[0], md.inputs[0])
    wx = N.new("ShaderNodeMath"); wx.operation = "MULTIPLY_ADD"; wx.inputs[1].default_value = wind[0] / max(speed, 0.1)
    L.new(md.outputs[0], wx.inputs[0]); L.new(sep.outputs["X"], wx.inputs[2])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(wx.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(md.outputs[0], comb.inputs["Z"])
    setp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
    line = N.new("GeometryNodeMeshLine"); line.mode = "END_POINTS"
    line.inputs["Count"].default_value = 2
    endsock = line.inputs.get("End Location") or line.inputs.get("Offset")
    endsock.default_value = (wind[0] / max(speed, 0.1) * length, 0, length)
    m2c = N.new("GeometryNodeMeshToCurve"); L.new(line.outputs[0], m2c.inputs[0])
    prof = N.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4
    prof.inputs["Radius"].default_value = 0.0008
    c2m = N.new("GeometryNodeCurveToMesh"); L.new(m2c.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    pts = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], pts.inputs[0])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(pts.outputs[0], inst.inputs["Points"]); L.new(c2m.outputs[0], inst.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial")
    rm = bpy.data.materials.new(name + "_mat"); rm.use_nodes = True
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = C.srgb(color)
    rb.inputs["Emission Color"].default_value = C.srgb(color); rb.inputs["Emission Strength"].default_value = strength
    rb.inputs["Alpha"].default_value = 0.22
    rb.inputs["Roughness"].default_value = 0.1
    rm.surface_render_method = "BLENDED"
    sm.inputs["Material"].default_value = rm
    real = N.new("GeometryNodeRealizeInstances")
    L.new(inst.outputs[0], real.inputs[0]); L.new(real.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], go.inputs[0])
    mod.node_group = ng
    o.visible_shadow = False
    return o


def build_rain(S, x0=-6.8, x1=0.0, y0=-CW - N_UP * TREAD, y1=CW, count=2200):
    return _rain("RAIN", (x0, y0, LZ - 0.2), (x1, y1, STREET + 4.5), count=count)


# ---------------------------------------------------------------- dressing (illegible signs, posters, kiosk)
def build_dressing(state="night"):
    rnd = random.Random(5)
    # illegible wayfinding light boxes (glowing blocks)
    for i, (x, side) in enumerate(((6.5, -1), (13.0, 1), (19.6, -1))):
        y = side * (CW - 0.06)
        K.box(f"SIGN{i}", (1.2, 0.1, 0.32), (x, y, 2.55), C.mat(f"UP_signbox{i}", "#1b2a2a", 0.4), _col())
        K.box(f"SIGN{i}_f", (1.1, 0.02, 0.24), (x, y - side * 0.055, 2.55), C.emissive(f"UP_sign{i}", "#d8f0ff", 1.6), _col())
        K.box(f"SIGN{i}_g", (0.28, 0.025, 0.14), (x - 0.35, y - side * 0.06, 2.55), C.emissive(f"UP_signg{i}", "#3fbf8a", 2.2), _col())
    # posters / notice boards: plain weathered blocks
    for i, x in enumerate((2.6, 8.4, 14.6)):
        c = rnd.choice(["#8a6f52", "#5e6f7a", "#7d5a5a"])
        K.box(f"POST{i}", (0.9, 0.02, 1.2), (x, CW - 0.02, 1.65), K.plaster(f"UP_post{i}", c, "#3a3530", 3, 0.9, 0.5), _col())
    # closed kiosk shutter on the -Y wall
    K.box("KIOSK", (2.2, 0.08, 2.2), (11.8, -CW + 0.04, 1.1), K.plaster("UP_shutter", "#6c716f", "#3d413f", 6, 0.6, 0.4), _col())
    # fire hose cabinet (red, plain)
    K.box("FIREBOX", (0.55, 0.16, 0.75), (17.6, CW - 0.08, 1.15), C.mat("UP_fire", "#7a1612", 0.45), _col())
    # an old bench? no: keep the corridor empty.
    # far end wall: a big plain map board (illegible), lit by the dim tube
    K.box("MAPBOARD", (0.05, 1.7, 1.1), (END_X - 0.03, -0.6, 1.75), K.plaster("UP_map", "#5f6a66", "#3a403e", 4, 0.8, 0.5), _col())


# ---------------------------------------------------------------- Uncle Hai's corner props


def build_clip_lamp(on=True, energy=70.0, target=None):
    """target: aim point (default: between his stool and the corridor)."""
    """Small amber clip lamp clamped to a vertical conduit on the -Y wall; spot + visible bulb glow."""
    M = mats()
    p = LAMP
    K.cyl("LAMP_conduit", 0.018, CH, (p.x + 0.12, -CW + 0.04, CH / 2), M["dark_metal"], _col(), verts=10)
    K.box("LAMP_clamp", (0.05, 0.05, 0.04), (p.x + 0.12, -CW + 0.07, p.z + 0.06), M["dark_metal"], _col())
    shade_m = C.mat("LAMP_shade", "#2f3a33", 0.4, 0.6)
    tgt = Vector(target) if target else Vector((HAI.x - 0.45, HAI.y + 0.1, 0.75))
    d = (tgt - p).normalized()
    rot = Vector((0, 0, -1)).rotation_difference(d).to_euler()
    # open cone shade (no caps) so the light inside can get out
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=24, radius1=0.085, radius2=0.045, depth=0.11)
    me = bpy.data.meshes.new("LAMP_shade"); bm.to_mesh(me); bm.free()
    shade = bpy.data.objects.new("LAMP_shade", me); _col().objects.link(shade)
    shade.location = p; shade.rotation_euler = rot
    shade.data.materials.append(shade_m)
    for poly in shade.data.polygons:
        poly.use_smooth = True
    mod = shade.modifiers.new("Solid", "SOLIDIFY"); mod.thickness = 0.003
    K.box("LAMP_arm", (0.14, 0.012, 0.012), (p.x + 0.06, -CW + 0.07, p.z + 0.05), M["dark_metal"], _col())
    bulb_m = C.emissive("LAMP_bulbm", "#ffb466", 30.0 if on else 0.0) if on else C.mat("LAMP_bulb_off", "#d8d0c0", 0.2)
    bulb = K.sphere("LAMP_bulb", 0.024, p + d * 0.035, bulb_m, _col(), seg=16)
    bulb.visible_shadow = False
    spot = None
    if on:
        spot = C.spot_light("LAMP_spot", p + d * 0.02, tgt, energy, PAL["amber"], angle=86, blend=0.55, radius=0.03)
        spot.data.volume_factor = 1.6
        glow = C.point_light("LAMP_glow", p + d * 0.06 + Vector((0, 0.05, 0)), 1.2, "#ffb060", 0.05)
        glow.data.volume_factor = 0.5
        # the amber pool bouncing off the wet floor: soft warm fill from below
        bounce = C.area_light("LAMP_bounce", (tgt.x, tgt.y, 0.05), (tgt.x, tgt.y, 1.2), 9.0, "#ff9a48", 1.6)
        bounce.data.volume_factor = 0.0
    return {"spot": spot, "bulb": bulb, "pos": p.copy(), "dir": d}


def build_trash_bag(name="BAG", loc=(0, 0, 0)):
    """Knotted black trash bag (plain glossy black), origin at its base."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, segments=24, ring_count=12, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    for v in o.data.vertices:
        z = v.co.z
        v.co.z = (z + 0.16) * 1.05
        k = 1.0 - 0.35 * max(0, (v.co.z - 0.22) / 0.12)
        v.co.x *= k * (1.0 + 0.06 * math.sin(v.co.y * 31)); v.co.y *= k * 0.85
        if v.co.z < 0.04:
            v.co.z = 0.04 * (v.co.z / 0.04) ** 0.5 if v.co.z > 0 else 0.0
    bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new(name + "_crumple", "VORONOI"); tex.noise_scale = 0.06
    dm = o.modifiers.new("Crumple", "DISPLACE"); dm.texture = tex; dm.strength = 0.018; dm.mid_level = 0.5
    sub = o.modifiers.new("Sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    o.modifiers.move(1, 0)
    knot = K.sphere(name + "_knot", 0.03, (0, 0, 0.36), None, None, seg=12)
    knot.scale = (1, 0.8, 1.4)
    m = C.mat("UP_bag", "#0d0d0e", 0.38, spec=0.5)
    o.data.materials.append(m); knot.data.materials.append(m)
    knot.parent = o
    K._link(o, _col()); K._link(knot, _col())
    o.location = loc
    return o


# ---------------------------------------------------------------- the bandoneon


# ---------------------------------------------------------------- character helpers


# ---------------------------------------------------------------- scarf + scar (Uncle Hai)


# ---------------------------------------------------------------- build entry
def build(S, state="night", rain=True, fan=True, corner=True, case=None, lamp_on=None, dressing=True):
    """Build the underpass. case: None | dict(center=(x,y), yaw=deg, lid=deg, postcard=bool, pale=bool).
    Returns anchors: balcony_front, landing_top, lower_top, corridor_end, hai (stool), lamp, case dict, etc."""
    global COL
    COL = None
    MATS.clear()
    mats()
    build_structure(state)
    build_tubes(state)
    build_lights(S, state)
    if dressing:
        build_dressing(state)
    rotor = build_fan(S) if fan else None
    if rain and state == "night":
        build_rain(S)
    env = {
        "balcony_front": Vector((-0.38, 1.0, LZ)),
        "landing": Vector((-4.5, 0.0, LZ)),
        "lower_top": Vector((LO_X0 + 0.15, -1.2, LZ)),
        "lower_foot": Vector((0.3, -1.2, 0.0)),
        "corridor_end": Vector((END_X, 0.0, 0.0)),
        "hai": HAI.copy(),
        "lamp": LAMP.copy(),
        "rotor": rotor,
    }
    if corner:
        env["stool"] = build_stool("STOOL", (HAI.x, HAI.y), 0.44)
        on = (state == "night") if lamp_on is None else lamp_on
        env["lampobj"] = build_clip_lamp(on=on, target=case.get("lamp_aim") if case else None)
        if case:
            ctr = case.get("center", (HAI.x - 0.45, HAI.y - 0.6))
            env["case"] = build_case("CASE", ctr, case.get("yaw", 0.0),
                                     case.get("lid", 100.0), case.get("postcard", True), case.get("pale", False),
                                     case.get("recorder", True))
            if case.get("crate", True):
                env["crate"] = build_crate("CRATE", ctr, case.get("yaw", 0.0))
                env["case"]["root"].location.z = CRATE_H
                bpy.context.view_layer.update()
    return env


# ---------------------------------------------------------------- footstep walker (stairs + floor)
def lower_flight_foot(i, side, y_center, back=0.12):
    """Ankle target on lower-flight step i (0 = bottom step, N_LO-1 = level with the landing), facing +X."""
    x = -i * TREAD - back
    z = (i + 1) * RISE_LO + 0.062
    return Vector((x, y_center + (0.09 if side == "l" else -0.09), z))


def floor_foot(x, side, y_center, z=0.0):
    return Vector((x, y_center + (0.09 if side == "l" else -0.09), z + 0.062))


def walk_plan(arm, steps, f_start, durs, pelvis_drop=0.035, lean=3.0, look_down=10.0, swing=0.18, lift=0.06,
              heading=(1, 0, 0), keep_feet=None):
    """Procedural footstep walk (stairs or floor), no foot sliding.
    steps: list of (side, ankle Vector). The first two entries are the starting stance (feet in place).
    durs: seconds per step (scalar or list). The armature object travels over the stance feet; leg IK plants
    the feet; small pelvis bob, arm swing and a look-down on stairs. Returns (legs, f_end).
    The armature must face `heading` already (rot_deg)."""
    sc = bpy.context.scene
    legs = keep_feet or {s: leg_ik(arm, s) for s in ("l", "r")}
    rest_pelvis = (arm.matrix_world @ arm.data.bones["pelvis"].head_local).z - arm.location.z
    H = Vector(heading).normalized()
    f = float(f_start)
    pos = {}
    # initial stance
    for s_, p in steps[:2]:
        pos[s_] = Vector(p)
        tg = legs[s_][0]
        tg.location = p
        tg.keyframe_insert("location", frame=f)
    def key_body(fr, bob=0.0, z_extra=0.0):
        a = pos["l"]; b = pos["r"]
        mid = (a + b) / 2
        ground = min(a.z, b.z) - 0.062
        loc = Vector((mid.x, mid.y, ground + z_extra - pelvis_drop + bob))
        loc = loc - Vector((H.x, H.y, 0)) * 0.0
        arm.location = (loc.x - 0.0, loc.y, loc.z + (arm.location.z - arm.location.z))
        arm.location.z = loc.z
        arm.keyframe_insert("location", frame=fr)
    key_body(f)
    durs = durs if isinstance(durs, (list, tuple)) else [durs] * len(steps)
    for k, (s_, p) in enumerate(steps[2:]):
        d = durs[k] * 24.0
        tg = legs[s_][0]
        p0 = pos[s_]
        p = Vector(p)
        # lift-off, mid-swing (raised), landing
        tg.location = p0; tg.keyframe_insert("location", frame=f)
        mid = p0.lerp(p, 0.5); mid.z = max(p0.z, p.z) + lift
        tg.location = mid; tg.keyframe_insert("location", frame=f + d * 0.5)
        tg.location = p; tg.keyframe_insert("location", frame=f + d * 0.9)
        # body: halfway between stances at mid-swing (higher), then over the new stance
        other = pos["r" if s_ == "l" else "l"]
        pos[s_] = mid.copy(); pos[s_].z = p0.z
        key_body(f + d * 0.5, bob=0.012)
        pos[s_] = p
        key_body(f + d * 0.95, bob=-0.004)
        f += d
    for s_ in ("l", "r"):
        for fc in A._fcurves(legs[s_][0].animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    return legs, f


# ---------------------------------------------------------------- Uncle Hai: seated rig set-up


# ---------------------------------------------------------------- baked hand tracks (IK targets)


def _notebook(name, opened=False):
    cover = C.mat(name + "_cover", "#2e3a4a", 0.7)
    page = K.paper(name + "_page", "#e9e3d2")
    root = K.box(name, (0.085, 0.125, 0.008), (0, 0, 0), cover, _col(), bevel=0.0015)
    if opened:
        pg = K.box(name + "_pg", (0.08, 0.118, 0.002), (0, 0, 0.0048), page, _col())
        pg.parent = root
        # pencil marks: a few grey strokes (illegible scribble, his writing in progress)
        mk = C.mat(name + "_mk", "#5a5852", 0.6)
        for i in range(3):
            s = K.box(f"{name}_mk{i}", (0.035 - i * 0.008, 0.003, 0.0004), (-0.01, 0.03 - i * 0.02, 0.0062), mk, _col())
            s.parent = pg
    return root


def place_in_hand(ob, arm, side, frame, along=0.06, off=0.018, roll_deg=0.0, axis="flat"):
    """Place `ob` in the hand at `frame` (hand frame: Y fingers, Z palm normal) and parent it to the hand."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[f"hand_{side}"]
    Mh = arm.matrix_world @ pb.matrix
    R = Mh.to_3x3().normalized()
    y, z = R.col[1], R.col[2]
    loc = Mh.translation + y * along + z * off
    if axis == "flat":           # object's XY plane parallel to the palm, its +Y along the fingers
        Rm = R.copy()
    else:                        # "pencil": object Z along (fingers + palm) diagonal
        d = (y * 0.55 + z * 0.75 + R.col[0] * 0.25).normalized()
        Rm = Vector((0, 0, 1)).rotation_difference(d).to_matrix()
    M = Rm.to_4x4(); M.translation = loc
    if roll_deg:
        M = M @ Matrix.Rotation(math.radians(roll_deg), 4, "Z")
    ob.matrix_world = M
    parent_to_bone(ob, arm, f"hand_{side}")
    return ob


def write_props(arm, f_pen, f_note_hand, f_knee):
    """Pencil in the right hand (writing grip), notebook in the vest pocket / in the left hand / open on the
    left thigh. Call AFTER the hand IK tracks are baked. Returns dict of objects (all visible: use swap_visible)."""
    sc = bpy.context.scene
    m = bpy.data.materials.get("PENCIL_m") or C.mat("PENCIL_m", "#b8862f", 0.5)
    pen = K.cyl("PENCIL_hand", 0.0042, 0.075, (0, 0, 0), m, _col(), verts=6)
    place_in_hand(pen, arm, "r", f_pen, along=0.055, off=0.022, axis="pencil")
    # notebook in the vest pocket (left chest), top edge showing
    nv = _notebook("NOTE_vest")
    sc.frame_set(f_note_hand - 6)
    bpy.context.view_layer.update()
    sp = arm.pose.bones["spine_03"]
    Ms = arm.matrix_world @ sp.matrix
    fw = char_dir(arm, (0, -1, 0)); lf = char_dir(arm, (1, 0, 0))
    p = Ms.translation + Ms.to_3x3().normalized() @ Vector((0, 0.13, 0)) + fw * 0.105 + lf * 0.085
    Rv = Matrix((lf, Vector((0, 0, 1)), -fw)).transposed()     # local X = his left, Y = up, Z = forward
    M = Rv.to_4x4(); M.translation = p
    nv.matrix_world = M
    parent_to_bone(nv, arm, "spine_03")
    nh = _notebook("NOTE_hand")
    place_in_hand(nh, arm, "l", f_note_hand, along=0.055, off=0.02)
    nk = _notebook("NOTE_knee", opened=True)
    sc.frame_set(f_knee)
    bpy.context.view_layer.update()
    th = arm.pose.bones["thigh_l"]
    Mt = arm.matrix_world @ th.matrix
    ax = Mt.to_3x3().normalized().col[1]       # along the thigh (toward the knee)
    upv = Vector((0, 0, 1))
    side = ax.cross(upv).normalized()
    p = Mt.translation + ax * 0.24 + upv * 0.085
    Rk = Matrix((side, ax, upv)).transposed()
    if Rk.determinant() < 0:
        Rk = Matrix((-side, ax, upv)).transposed()
    M = Rk.to_4x4(); M.translation = p
    nk.matrix_world = M
    parent_to_bone(nk, arm, "thigh_l")
    return {"pen": pen, "note_vest": nv, "note_hand": nh, "note_knee": nk}


# ---------------------------------------------------------------- Hsiao-yun helpers


def corner_night_b(S, rain=False):
    """The set for S31-S36: night, case open on its crate at his left-front, lid (postcard) facing the corridor."""
    return build(S, state="night", rain=rain, case=CASE_B)


CASE_B = dict(center=(HAI.x - 0.48, HAI.y - 0.58), yaw=-90.0, lid=100.0)
HAI_ROT_A = 25.0          # night A: he faces the case, his back half-turned to the stairs
CASE_A = dict(center=(HAI.x + 0.54 * math.sin(math.radians(HAI_ROT_A)), HAI.y - 0.54 * math.cos(math.radians(HAI_ROT_A))),
              yaw=180.0 + HAI_ROT_A, lid=100.0)


HAI_PACK = {  # bent over the case in front of him (night A, facing -Y)
    "spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (16, 0, 0)), "spine_03": ("rot", (12, 0, 0)),
    "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (16, 0, 0)),
    "upperarm_l": ("dir", (0.15, -0.75, -0.65)), "lowerarm_l": ("dir", (-0.1, -0.6, -0.8)),
    "upperarm_r": ("dir", (-0.15, -0.75, -0.65)), "lowerarm_r": ("dir", (0.1, -0.6, -0.8)),
}


def hy_balcony_pose(hy, S, F, keys, rail_hand=True, stern=True):
    """She stands at the balcony rail facing the corridor: left hand on the front rail (IK), right hand
    on the sternum (IK). keys: list of (t, extra_pose). Returns dict of IK handles."""
    out = {}
    for t, extra in keys:
        key_shape(hy, F(t), extra, hands={"l": 0.45, "r": 0.1}, base=HY_STAND)
    if rail_hand:
        tl, conl, crl, _ = A.ik_target(hy, "l", pole_offset=(0.3, 0.4, -0.4))
        bpy.context.view_layer.update()
        sh = C.bone_world(hy, "upperarm_l")
        p = Vector((-0.07, sh.y + 0.18, LZ + 1.02 + 0.035))
        tl.matrix_world = hand_matrix((0.9, 0.1, -0.25), (0.1, 0, -1), p)
        conl.influence = 1.0; crl.influence = 1.0
        out["rail"] = (tl, conl, crl)
    if stern:
        out["stern"] = sternum_target(hy, "r")
        out["stern"][1].influence = 1.0
        out["stern"][2].influence = 1.0
    return out


def hai_night_a(S, rot=None):
    """Hai seated for night A (facing his case)."""
    H = hai_load(S, rot_deg=HAI_ROT_A if rot is None else rot)
    H["scar"].hide_render = True
    return H


def upper_flight_z(y):
    """Walking surface height on the upper flight / landing at world y (stairs climb toward -Y)."""
    if y >= -CW:
        return LZ
    n = min(N_UP, max(0.0, (-CW - y) / TREAD))
    return LZ + math.ceil(n) * RISE_UP if n < N_UP else STREET


def lower_flight_z(x):
    """Walking surface height on the lower flight at world x (0 = foot, LO_X0 = top)."""
    if x >= 0:
        return 0.0
    i = int(min(N_LO - 1, (-x) // TREAD))
    return (i + 1) * RISE_LO


# ---------------------------------------------------------------- S31/S32: sitting on the landing edge
SIT_EDGE = Vector((-2.5, -1.15, LZ))
HY_SIT = {
    "thigh_l": ("dir", (0.1, -1, 0.05)), "thigh_r": ("dir", (-0.06, -1, 0.05)),
    "spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (14, 0, 0)), "spine_03": ("rot", (14, 0, 0)),
    "neck_01": ("rot", (24, 0, 0)), "head": ("rot", (22, 0, 4)),
    "clavicle_l": ("rot", (0, 0, -4)), "clavicle_r": ("rot", (0, 0, 4)),
    "upperarm_l": ("dir", (0.25, -0.6, -0.75)), "lowerarm_l": ("dir", (-0.45, -0.85, 0.15)),
    "upperarm_r": ("dir", (-0.25, -0.6, -0.75)), "lowerarm_r": ("dir", (0.45, -0.85, 0.15)),
}


def hy_seated_on_edge(S, F, wet=True):
    """Hsiao-yun sitting on the landing edge at the top of the lower flight, feet on step 6. Returns (hy, legs)."""
    hy = S.char("hy17", loc=(SIT_EDGE.x, SIT_EDGE.y, LZ), rot_deg=90)
    if wet:
        wet_look(hy, 1.0)
    legs = {s: leg_ik(hy, s) for s in ("l", "r")}
    A.apply_pose(hy, HY_SIT)
    lower_to_seat(hy, LZ - 0.0)
    for s in ("l", "r"):
        tg = legs[s][0]
        p = lower_flight_foot(6, s, SIT_EDGE.y, back=0.16)
        tg.location = p
        tg.rotation_euler = (0, 0, math.radians(90)) if False else tg.rotation_euler
    bpy.context.view_layer.update()
    return hy, legs



def hai_load(S, rot_deg=-90.0, loc=None, **kw):
    """Underpass wrapper: Hai at his underpass stool by default."""
    return _hk.hai_load(S, rot_deg, loc or (HAI.x, HAI.y, 0.0), **kw)
