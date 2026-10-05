"""Procedural set-building kit: primitives, materials with procedural texture, rain, dust, practical lights.
All deterministic (seek-safe): no simulation caches; animated effects are pure functions of the frame.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Euler
import common as C

# ---------------------------------------------------------------- collections / primitives
def collection(name, parent=None):
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if col.name not in [c.name for c in (parent or bpy.context.scene.collection).children]:
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def _link(obj, col):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def box(name, size, loc, material=None, col=None, rot=(0, 0, 0), bevel=0.0):
    """size = (x, y, z) full dimensions; loc = centre."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = 2; m.limit_method = "ANGLE"
    if material:
        o.data.materials.append(material)
    return _link(o, col)


def cyl(name, radius, depth, loc, material=None, col=None, rot=(0, 0, 0), verts=32, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL"); m.width = bevel; m.segments = 2; m.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    if material:
        o.data.materials.append(material)
    return _link(o, col)


def sphere(name, radius, loc, material=None, col=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    if material:
        o.data.materials.append(material)
    return _link(o, col)


def plane(name, size, loc, material=None, col=None, rot=(0, 0, 0)):
    """size = (x, y)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if material:
        o.data.materials.append(material)
    return _link(o, col)


def instance(src, name, loc, rot=(0, 0, 0), scale=1.0, col=None):
    o = src.copy()  # linked duplicate (shares mesh)
    o.name = name
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


# ---------------------------------------------------------------- materials
def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _coords(nt, scale=1.0, kind="Object"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[kind], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def plaster(name, color, color2=None, scale=2.0, rough=0.85, grime=0.25):
    """Painted plaster / concrete with soft mottling and grime."""
    m, nt, b = _new(name)
    v = _coords(nt, scale)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 8
    nt.links.new(v, n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = C.srgb(color2 or color)
    ramp.color_ramp.elements[1].color = C.srgb(color)
    ramp.color_ramp.elements[0].position = 0.35 - grime * 0.3
    ramp.color_ramp.elements[1].position = 0.65
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def tiles(name, color, grout="#3a3a3a", scale=(10, 10), rough=0.35, var=0.06, gap=0.04, wet=0.0):
    """Ceramic/subway tiles via brick texture (offset 0 = grid)."""
    m, nt, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = C.srgb(color)
    c2 = C.srgb(color); br.inputs["Color2"].default_value = tuple(max(0, x * (1 - var)) for x in c2[:3]) + (1,)
    br.inputs["Mortar"].default_value = C.srgb(grout)
    br.inputs["Mortar Size"].default_value = gap
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    br.inputs["Scale"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough * (1 - wet)
    rr.inputs["To Max"].default_value = 0.9
    nt.links.new(br.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.3; bump.invert = True
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def brick(name, color="#7a3b2a", mortar="#5a544c", scale=(6, 12), rough=0.85):
    m, nt, b = _new(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = C.srgb(color)
    br.inputs["Color2"].default_value = tuple(x * 0.75 for x in C.srgb(color)[:3]) + (1,)
    br.inputs["Mortar"].default_value = C.srgb(mortar)
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.25
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5; bump.invert = True
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(name, color="#6b4a32", color2="#3e2a1c", scale=4.0, rough=0.45, planks=0):
    m, nt, b = _new(name)
    v = _coords(nt, 1.0)
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = scale
    w.inputs["Distortion"].default_value = 6.0; w.inputs["Detail"].default_value = 3.0
    nt.links.new(v, w.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = C.srgb(color2)
    ramp.color_ramp.elements[1].color = C.srgb(color)
    nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def metal(name, color="#9a9a9a", rough=0.3):
    return C.mat(name, color, rough=rough, metal=1.0)


def gold(name, rough=0.28):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = C.srgb("#d8a650")
    b.inputs["Metallic"].default_value = 1.0
    v = _coords(nt, 6.0)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 8
    nt.links.new(v, n.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough * 0.6; rr.inputs["To Max"].default_value = rough * 1.6
    nt.links.new(n.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def velvet(name, color="#6a0a12", sheen=1.0):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = C.srgb(color)
    b.inputs["Roughness"].default_value = 0.9
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Tint"].default_value = C.srgb("#ff9a8a")
    return m


def glass(name, color="#dfe8ee", rough=0.05, alpha=0.18):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = C.srgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    m.surface_render_method = "DITHERED"
    return m


def wet_ground(name, color="#1b1d20", scale=1.5, puddles=0.55):
    """Asphalt/stone that is wet: puddle mask drives roughness (mirror puddles reflect neon)."""
    m, nt, b = _new(name)
    v = _coords(nt, scale)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.5; n.inputs["Detail"].default_value = 6
    nt.links.new(v, n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = puddles - 0.05
    ramp.color_ramp.elements[1].position = puddles + 0.05
    ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1)
    ramp.color_ramp.elements[1].color = (0.75, 0.75, 0.75, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Roughness"])
    b.inputs["Base Color"].default_value = C.srgb(color)
    return m


def neon(name, color, strength=12.0):
    return C.emissive(name, color, strength)


def paper(name, color="#f1ece0"):
    return C.mat(name, color, rough=0.75, spec=0.2)


# ---------------------------------------------------------------- lights
def tube_light(name, length, loc, color="#e8f4ff", strength=18.0, rot=(0, math.radians(90), 0), col=None, light_energy=None):
    """Fluorescent tube: emissive cylinder + an area light so it actually lights the scene."""
    t = cyl(name, 0.018, length, loc, C.emissive(name + "_m", color, strength), col=col, rot=rot, verts=12)
    if light_energy:
        l = bpy.data.lights.new(name + "_L", "AREA"); l.shape = "RECTANGLE"; l.size = length; l.size_y = 0.06
        l.energy = light_energy; l.color = C.srgb(color)[:3]
        lo = bpy.data.objects.new(name + "_L", l); (col or bpy.context.scene.collection).objects.link(lo)
        lo.location = (loc[0], loc[1], loc[2] - 0.03)
        lo.rotation_euler = (0, 0, rot[2] if rot[1] else rot[2] + math.radians(90))
    return t


# ---------------------------------------------------------------- rain (geometry nodes, seek-safe)
def rain(name, bounds_min, bounds_max, count=6000, speed=9.0, length=0.35, color="#cfd8e6", strength=0.8,
         seed=3, col=None, wind=(0.4, 0.0)):
    """Falling streaks in an axis-aligned box. z = top - ((t*speed + offset) mod height), pure function of frame."""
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
    N = ng.nodes
    L = ng.links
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
    # wind drift proportional to fall
    wx = N.new("ShaderNodeMath"); wx.operation = "MULTIPLY_ADD"; wx.inputs[1].default_value = wind[0] / max(speed, 0.1)
    L.new(mod_.outputs[0], wx.inputs[0]); L.new(sep.outputs["X"], wx.inputs[2])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(wx.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(mod_.outputs[0], comb.inputs["Z"])
    setp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
    line = N.new("GeometryNodeMeshLine"); line.mode = "END_POINTS"
    line.inputs["Count"].default_value = 2
    sock = "Offset" if "Offset" in line.inputs else "End Location"   # renamed in Blender 5.x
    line.inputs[sock].default_value = (wind[0] / max(speed, 0.1) * length, 0, length)
    m2c = N.new("GeometryNodeMeshToCurve"); L.new(line.outputs[0], m2c.inputs[0])
    prof = N.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Resolution"].default_value = 4; prof.inputs["Radius"].default_value = 0.0018
    c2m = N.new("GeometryNodeCurveToMesh"); L.new(m2c.outputs[0], c2m.inputs["Curve"]); L.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L.new(setp.outputs[0], inst.inputs["Points"]); L.new(c2m.outputs[0], inst.inputs["Instance"])
    mesh2pts = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], mesh2pts.inputs[0])
    L.new(mesh2pts.outputs[0], inst.inputs["Points"])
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


def dust(name, bounds_min, bounds_max, count=400, size=0.004, color="#fff3dc", strength=3.0, drift=0.03, seed=5, col=None):
    """Floating dust motes for light beams; slow deterministic drift (sin of time)."""
    mn, mx = Vector(bounds_min), Vector(bounds_max)
    s = mx - mn
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = mn
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(count):
        bm.verts.new((rnd.random() * s.x, rnd.random() * s.y, rnd.random() * s.z))
    bm.to_mesh(me); bm.free()
    mod = o.modifiers.new("Dust", "NODES")
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    pos = N.new("GeometryNodeInputPosition"); idx = N.new("GeometryNodeInputIndex")
    st = N.new("GeometryNodeInputSceneTime")
    # offset = drift * sin(t*0.3 + idx)
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.3
    L.new(st.outputs["Seconds"], a.inputs[0]); L.new(idx.outputs[0], a.inputs[2])
    sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(a.outputs[0], sn.inputs[0])
    cs = N.new("ShaderNodeMath"); cs.operation = "COSINE"; L.new(a.outputs[0], cs.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(sn.outputs[0], comb.inputs["X"]); L.new(cs.outputs[0], comb.inputs["Z"])
    sc_ = N.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = drift
    L.new(comb.outputs[0], sc_.inputs[0])
    off = N.new("GeometryNodeSetPosition"); L.new(gi.outputs[0], off.inputs["Geometry"]); L.new(sc_.outputs[0], off.inputs["Offset"])
    pts = N.new("GeometryNodeMeshToPoints"); L.new(off.outputs[0], pts.inputs[0])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = size; ico.inputs["Subdivisions"].default_value = 1
    inst = N.new("GeometryNodeInstanceOnPoints"); L.new(pts.outputs[0], inst.inputs["Points"]); L.new(ico.outputs[0], inst.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = C.emissive(name + "_m", color, strength)
    real = N.new("GeometryNodeRealizeInstances")
    L.new(inst.outputs[0], real.inputs[0]); L.new(real.outputs[0], sm.inputs["Geometry"]); L.new(sm.outputs[0], go.inputs[0])
    mod.node_group = ng
    o.visible_shadow = False
    return o


def light_key(light_obj, t_frames_values, data_path="energy"):
    """Key a light property: [(frame, value), ...] with constant/linear steps as needed."""
    for f, v in t_frames_values:
        setattr(light_obj.data, data_path, v)
        light_obj.data.keyframe_insert(data_path, frame=f)
