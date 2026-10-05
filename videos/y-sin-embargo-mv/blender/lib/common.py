"""Shared helpers: paths, song timing, render setup, loading characters, simple materials and lights."""
import bpy, os, json, math
from mathutils import Vector, Euler, Quaternion

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
ROOT = os.path.join(PROJ, "blender")
FPS = 24
SHOTS = json.load(open(os.path.join(PROJ, "story", "SHOTLIST.json")))["shots"]
SHOT = {s["id"]: s for s in SHOTS}


def srgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)


# ---------------------------------------------------------------- timing
def song_frame(t):
    """Global frame index (0-based) of song time t (s)."""
    return int(round(t * FPS))


def shot_range(sid):
    """Local frame range (1..n) for a shot, from the global cut frames, so shots butt exactly."""
    s = SHOT[sid]
    a, b = song_frame(s["start"]), song_frame(s["end"])
    return 1, b - a, a  # first, last, global offset


class Clock:
    """Converts song time to this shot's local frame numbers."""
    def __init__(self, sid, handles=0):
        self.sid = sid
        self.first, self.last, self.g0 = shot_range(sid)
        self.handles = handles

    def f(self, t):
        """song seconds -> local frame (float)."""
        return t * FPS - self.g0 + 1

    def t(self, f):
        return (f - 1 + self.g0) / FPS

    @property
    def start(self):
        return SHOT[self.sid]["start"]

    @property
    def end(self):
        return SHOT[self.sid]["end"]


# ---------------------------------------------------------------- scene / render
def new_scene(name="Shot"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = name
    sc.render.fps = FPS
    return sc


def render_setup(sc, quality="final", res=(1920, 1080)):
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100 if quality == "final" else 50
    ee = sc.eevee
    ee.taa_render_samples = 40 if quality == "final" else 16
    for attr, val in (("use_raytracing", True), ("use_shadows", True), ("volumetric_tile_size", "8"),
                      ("volumetric_samples", 64 if quality == "final" else 32), ("use_volumetric_shadows", True),
                      ("shadow_ray_count", 1), ("shadow_step_count", 6), ("fast_gi_method", "GLOBAL_ILLUMINATION"),
                      ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    if hasattr(ee, "ray_tracing_method"):
        ee.ray_tracing_method = "SCREEN"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.film_transparent = False
    sc.render.use_motion_blur = False  # restyle hygiene: no motion blur
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    return sc


def world(sc, color=(0.005, 0.006, 0.01), strength=1.0, hdri=None):
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color[:3], 1)
    bg.inputs[1].default_value = strength
    if hdri:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri)
        w.node_tree.links.new(env.outputs["Color"], bg.inputs["Color"])
    return w


def volume_haze(sc, density=0.02, color=(1, 1, 1), anisotropy=0.4, size=60, center=(0, 0, 3)):
    """A big cube with a principled volume = haze for light beams."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    cube = bpy.context.active_object
    cube.name = "Haze"
    cube.scale = (size, size, size / 2)
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    cube.data.materials.append(m)
    cube.visible_shadow = False
    return cube


def look_at(obj, target, roll=0.0):
    d = Vector(target) - obj.location
    q = d.to_track_quat("-Z", "Y")
    obj.rotation_euler = q.to_euler()
    if roll:
        obj.rotation_euler.rotate_axis("Z", roll)


def area_light(name, loc, target, energy, color="#ffffff", size=1.0, shape="RECTANGLE", size_y=None, spread=None):
    l = bpy.data.lights.new(name, "AREA")
    l.energy = energy
    l.color = srgb(color)[:3]
    l.shape = shape
    l.size = size
    if size_y:
        l.size_y = size_y
    if spread is not None:
        l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def spot_light(name, loc, target, energy, color="#ffffff", angle=30, blend=0.15, radius=0.05):
    l = bpy.data.lights.new(name, "SPOT")
    l.energy = energy
    l.color = srgb(color)[:3]
    l.spot_size = math.radians(angle)
    l.spot_blend = blend
    l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def point_light(name, loc, energy, color="#ffffff", radius=0.05):
    l = bpy.data.lights.new(name, "POINT")
    l.energy = energy
    l.color = srgb(color)[:3]
    l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def mat(name, color, rough=0.6, metal=0.0, emission=None, strength=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if emission:
        b.inputs["Emission Color"].default_value = srgb(emission) if isinstance(emission, str) else emission
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def emissive(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = srgb(color) if isinstance(color, str) else color
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


# ---------------------------------------------------------------- characters
def load_char(cid, inst_name=None, location=(0, 0, 0), rot_z=0.0):
    """Append a character collection from chars/<cid>.blend. Returns (armature, body, objects)."""
    path = os.path.join(ROOT, "chars", f"{cid}.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [cid]
    col = dst.collections[0]
    if inst_name:
        col.name = inst_name
    bpy.context.scene.collection.children.link(col)
    arm = next(o for o in col.objects if o.type == "ARMATURE")
    body = next(o for o in col.objects if o.get("char_body"))
    arm.location = location
    arm.rotation_euler = (0, 0, rot_z)
    return arm, body, list(col.objects)


def camera(name="Cam", lens=50, loc=(0, -5, 1.5), target=(0, 0, 1.5), fstop=None, focus_obj=None, sensor=36):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        if focus_obj is not None:
            cd.dof.focus_object = focus_obj
    bpy.context.scene.camera = cam
    return cam


def bone_world(arm, bone, tail=False):
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ (pb.tail if tail else pb.head)
