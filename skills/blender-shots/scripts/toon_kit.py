"""Toon kit for finished shots in headless Blender 5.x (EEVEE): flat tones, ink lines, shadeless
light, a painted plate behind the camera, a logo traced from its own file, and a per-frame render
loop where every transform is a pure function of time.

    blender -b -P toon_kit.py -- demo --out DIR [--still 0.5[,1.0]] [--step N] [--plate IMAGE] [--logo trace.json]

Copy this file into the project (`blender/toon_kit.py`) and write shot scripts beside it:

    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import toon_kit as kit
    def build(look):            # once per shot
        sc, R = kit.setup_scene(look, plate="/abs/plate.png")
        R["box"] = kit.prim("cube", "box", kit.toon("body", look["tones"], look["rim"]),
                            scale=(0.2, 0.1, 0.1), ink=R["ink"], bevel=0.02)
        return sc, R
    def shot(R, t, dur):        # every frame: set transforms and lights from t, nothing else
        R["box"].rotation_euler.z = t
    sc, R = build(kit.NIGHT); kit.render_shot(sc, R, shot, 1.0, "/abs/out/dir", kit.args())

Units: metres. Sizes go into the mesh (prim does this), never into an object's scale, or bevels and
ink shells come out invisible. No keyframes, no physics, no compositor: glow is added in the edit.
"""
import bpy, sys, math, os, json, random
from mathutils import Vector, Euler, Matrix

FPS = 30

# A look = lamp + three tones for light and for dark objects + rim colour + ink colour + plate gain.
NIGHT = dict(plate_gain=0.62, sun=(0.9, -0.5, 0.75), sun_e=4.6, backdrop=(0.02, 0.04, 0.08),
             tones=((0.13, 0.21, 0.36), (0.46, 0.60, 0.78), (0.90, 0.95, 1.0)), rim=(0.35, 0.85, 1.0),
             dark=((0.015, 0.02, 0.035), (0.05, 0.07, 0.11), (0.14, 0.19, 0.27)), ink=(0.0, 0.005, 0.02))
DAWN = dict(plate_gain=0.95, sun=(0.9, -0.35, 0.35), sun_e=3.4, backdrop=(0.62, 0.55, 0.70),
            tones=((0.36, 0.33, 0.50), (0.78, 0.72, 0.80), (1.0, 0.97, 0.93)), rim=(1.0, 0.82, 0.62),
            dark=((0.04, 0.035, 0.06), (0.11, 0.10, 0.15), (0.24, 0.22, 0.29)), ink=(0.02, 0.01, 0.03))


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def lerp(a, b, u):
    return a + (b - a) * u


def clamp01(u):
    return max(0.0, min(1.0, u))


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- toon kit

def toon(name, tones, rim=None, rim_at=0.80):
    """Three flat tones from the lamp (Shader to RGB -> constant ramp), plus a hard rim tone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*tones[0], 1)
    e[1].position, e[1].color = 0.28, (*tones[1], 1)
    e2 = e.new(0.62)
    e2.color = (*tones[2], 1)
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], ramp.inputs[0])
    col = ramp.outputs[0]
    if rim:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        rr = nt.nodes.new("ShaderNodeValToRGB")
        rr.color_ramp.interpolation = "CONSTANT"
        rr.color_ramp.elements[0].color = (0, 0, 0, 1)
        rr.color_ramp.elements[1].position = rim_at
        rr.color_ramp.elements[1].color = (*rim, 1)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "ADD"
        mix.inputs[0].default_value = 0.55
        nt.links.new(lw.outputs["Facing"], rr.inputs[0])
        nt.links.new(col, mix.inputs[6])
        nt.links.new(rr.outputs[0], mix.inputs[7])
        col = mix.outputs[2]
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col, em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def flat(name, rgb, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*rgb, 1)
    em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def ink_mat(rgb):
    m = flat("ink", rgb)
    m.use_backface_culling = True
    return m


def image_mat(name, path, gain=1.0, tint=None):
    """Shadeless picture. With `tint`, the image's alpha masks a flat colour (the logo as ink)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.extension = "CLIP" if tint else "EXTEND"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[1].default_value = gain
    if tint:
        em.inputs[0].default_value = (*tint, 1)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        else:
            m.blend_method = "BLEND"
    else:
        nt.links.new(tex.outputs["Color"], em.inputs[0])
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def outline(o, ink, thick=0.0045):
    """Ink line by inverted hull: a flipped, slightly larger shell that only shows its back faces."""
    o.data.materials.append(ink)
    md = o.modifiers.new("ink", "SOLIDIFY")
    md.thickness, md.offset = thick, 1.0
    md.use_flip_normals, md.use_rim = True, False
    md.material_offset = len(o.data.materials) - 1


def prim(kind, name, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), ink=None,
         bevel=0.0, thick=0.0045, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(**kw)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    if kind in ("uv_sphere", "cylinder", "cone", "torus"):
        for p in o.data.polygons:
            p.use_smooth = True
    # the size goes into the mesh, not the object's scale: bevels and ink shells are in local units
    o.data.transform(Matrix.Diagonal((*scale, 1.0)))
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 3
    if ink:
        outline(o, ink, thick)
    if parent:
        o.parent = parent
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def look_at(obj, target, roll=0.0):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    obj.rotation_euler.rotate_axis("Z", roll)




# ---------------------------------------------------------------- scene, logo, render loop

def setup_scene(look, plate=None, size=(1920, 1080), samples=24):
    """Empty scene: EEVEE, Standard view transform, one sun, the render camera R["cam"], and behind it
    a plane fixed to the camera that always fills the frame: the image `plate` (shadeless), or the
    look's flat backdrop colour. Returns (scene, R) with cam, sun, plate, plate_mat, ink."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = size[0], size[1], 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    R = {"ink": ink_mat(look["ink"])}
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    bpy.context.collection.objects.link(sun)
    sun.data.energy = look["sun_e"]
    sun.location = Vector(look["sun"]) * 5
    look_at(sun, (0, 0, 0))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    cam.data.lens, cam.data.sensor_width = 50, 36
    cam.data.clip_start, cam.data.clip_end = 0.05, 200
    sc.camera = cam
    D = 60.0
    wv = 2 * D * math.tan(math.atan(18 / 50))
    bpy.ops.mesh.primitive_plane_add(size=1)
    bd = bpy.context.active_object
    bd.name = "plate"
    pm = image_mat("plate", plate, look["plate_gain"]) if plate else flat("backdrop", look["backdrop"])
    bd.data.materials.append(pm)
    bd.parent = cam
    bd.location = (0, 0, -D)
    bd.scale = (wv * 1.25, wv * 1.25 * size[1] / size[0], 1)   # 25% spare: slide it for parallax
    R.update(cam=cam, sun=sun, plate=bd, plate_mat=pm)
    return sc, R


def logo_curve(name, trace, layer, material, extrude=0.0, parent=None):
    """A filled 2D curve from one layer of scripts/trace_logo.py's JSON (holes come from the nested
    loops). 1.0 wide, centred, facing +Z; extrude gives it thickness. The logo is never redrawn."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.resolution_u = "2D", "BOTH", extrude, 1
    for lp in trace["layers"][layer]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp["pts"]) - 1)
        for p, (x, y) in zip(sp.points, lp["pts"]):
            p.co = (x, y, 0.0, 1.0)
        sp.use_cyclic_u = True
    cu.materials.append(material)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def render_shot(sc, R, fn, dur, out_dir, argv=()):
    """fn(R, t, dur) sets the whole scene for time t; frames go to out_dir/f####.png. `--still a,b`
    renders only those times, `--step N` every Nth frame, `--resume` skips frames already on disk."""
    argv = list(argv)
    os.makedirs(out_dir, exist_ok=True)
    n = round(dur * FPS)
    frames = list(range(n))
    if "--still" in argv:
        frames = [min(n - 1, round(float(x) * FPS)) for x in argv[argv.index("--still") + 1].split(",")]
    step = int(argv[argv.index("--step") + 1]) if "--step" in argv else 1
    for f in frames[::step]:
        path = os.path.join(out_dir, f"f{f:04d}.png")
        if "--resume" in argv and os.path.exists(path):
            continue
        fn(R, f / FPS, dur)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print("done", out_dir, len(frames[::step]), "frames")


# ---------------------------------------------------------------- demo

def _demo(argv):
    look = NIGHT
    plate = argv[argv.index("--plate") + 1] if "--plate" in argv else None
    sc, R = setup_scene(look, plate)
    body = toon("body", look["tones"], look["rim"])
    dark = toon("dark", look["dark"], look["rim"], rim_at=0.86)
    R["led"] = flat("led", (0.2, 0.8, 1.0))
    R["rig"] = empty("rig")
    prim("cube", "body", body, R["rig"], scale=(0.19, 0.078, 0.066), ink=R["ink"], bevel=0.022)
    prim("cylinder", "barrel", dark, R["rig"], loc=(0.205, 0, 0), rot=(0, math.pi / 2, 0), ink=R["ink"],
         radius=0.056, depth=0.04, vertices=48)
    prim("torus", "ring", R["led"], R["rig"], loc=(0.227, 0, 0), rot=(0, math.pi / 2, 0),
         major_radius=0.044, minor_radius=0.0055, major_segments=64, minor_segments=12)
    if "--logo" in argv:  # the traced logo as a slab of light above the prop
        trace = json.load(open(argv[argv.index("--logo") + 1]))
        R["logo"] = logo_curve("logo", trace, "solid", R["led"], extrude=0.02)
        R["logo"].scale = (0.2, 0.2, 0.2)
        R["logo"].rotation_euler = (math.pi / 2, 0, 0)
        R["logo"].location = (-0.05, 0, 0.2)

    def shot(R, t, dur):
        u = t / dur
        R["rig"].rotation_euler = Euler((0, math.radians(12), math.radians(lerp(-15, -45, smooth(u)))), "XYZ")
        R["cam"].location = Vector((0.1, lerp(-1.5, -1.3, u), 0.2))
        look_at(R["cam"], (0.05, 0, 0.05))
        R["plate"].location = (lerp(-2, 2, u), 0, -60.0)            # the backdrop slides: parallax
        R["led"].node_tree.nodes["Emission"].inputs[1].default_value = 0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)

    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(os.getcwd(), "toon_demo")
    render_shot(sc, R, shot, 1.0, os.path.abspath(out), argv)


if __name__ == "__main__" and args()[:1] == ["demo"]:
    _demo(args())
