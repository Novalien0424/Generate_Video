"""Props shared across sets (keep them identical everywhere): the open-mic flyer, the 全力以赴 note,
smartphones, and the microphone on its stand. Dimensions in metres. Each function returns the root object;
child parts are parented to it, so move/rotate/parent the root only.
"""
import bpy, math, os
from mathutils import Vector
import common as C
import kit as K

TEX = os.path.join(C.ROOT, "textures")


def _img_mat(name, path, rough=0.7, alpha=False, emission=0.0, sequence=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if sequence:
        t.image.source = "SEQUENCE"
        t.image_user.frame_duration = sequence["frames"]
        t.image_user.frame_offset = sequence.get("offset", 0)
        t.image_user.use_auto_refresh = True
        t.image_user.use_cyclic = False
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
    if emission:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def _uv_plane(name, w, h, material, col=None):
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if col:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    return o


def flyer(name="Flyer", state="flat", col=None):
    """The open-mic flyer. state: 'flat' (A5 148x210 mm, slightly curled), 'folded' (folded twice: 74x105 mm,
    3 layers thick), 'tiny' (folded small and soft after nine years: 37x52 mm, rounded corners)."""
    m = bpy.data.materials.get("FlyerMat") or _img_mat("FlyerMat", os.path.join(TEX, "flyer.png"), 0.8)
    if state == "flat":
        o = _uv_plane(name, 0.148, 0.210, m, col)
        sd = o.modifiers.new("Curl", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.angle = math.radians(8); sd.deform_axis = "Y"
        o.modifiers.new("Solid", "SOLIDIFY").thickness = 0.0004
        sub = o.modifiers.new("Sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
        o.modifiers.move(2, 0)
    else:
        w, h, t = (0.074, 0.105, 0.0016) if state == "folded" else (0.037, 0.052, 0.0035)
        o = K.box(name, (w, h, t), (0, 0, 0), m, col, bevel=0.0012 if state == "tiny" else 0.0004)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.cube_project(cube_size=0.2); bpy.ops.object.mode_set(mode="OBJECT")
    return o


def note(name="Note", col=None):
    """Uncle Hai's torn notebook page with 全力以赴 in pencil (14 x 10 cm)."""
    m = bpy.data.materials.get("NoteMat") or _img_mat("NoteMat", os.path.join(TEX, "note_quanli.png"), 0.85, alpha=True)
    o = _uv_plane(name, 0.14, 0.10, m, col)
    sd = o.modifiers.new("Curl", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.angle = math.radians(10); sd.deform_axis = "X"
    o.modifiers.new("Solid", "SOLIDIFY").thickness = 0.0003
    sub = o.modifiers.new("Sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
    o.modifiers.move(2, 0)
    return o


def phone(name="Phone", screen_color="#9fc4ff", screen_strength=3.0, screen_image=None, sequence=None, col=None,
          case_color="#1a1a1e"):
    """Smartphone 72 x 150 x 8 mm lying in its local XY plane, screen facing +Z. screen_image: path to a still,
    or with sequence={'frames': n, 'offset': k} the first frame of an image sequence (used in the coda:
    her performance playing on the father's phone)."""
    body = K.box(name, (0.072, 0.150, 0.008), (0, 0, 0), C.mat(name + "_case", case_color, 0.35), col, bevel=0.006)
    if screen_image:
        sm = _img_mat(name + "_screen", screen_image, 0.15, emission=screen_strength, sequence=sequence)
    else:
        sm = C.mat(name + "_screen", "#05070a", 0.12, emission=screen_color, strength=screen_strength)
    scr = _uv_plane(name + "_scr", 0.066, 0.142, sm, col)
    scr.location = (0, 0, 0.0041)
    scr.parent = body
    return body


def mic_stand(name="MicStand", height=1.36, col=None, chrome=True):
    """Round-base mic stand with a straight pole and a handheld dynamic mic in its clip, mic grille at the top.
    Origin at floor centre of the base. The mic points toward local -Y, tilted 15 degrees up."""
    mm = K.metal(name + "_chrome", "#c9ccd2", 0.18) if chrome else C.mat(name + "_black", "#141416", 0.4)
    black = C.mat(name + "_black2", "#0d0d0f", 0.45)
    base = K.cyl(name, 0.14, 0.02, (0, 0, 0.01), black, col, verts=48, bevel=0.004)
    pole = K.cyl(name + "_pole", 0.011, height - 0.03, (0, 0, (height - 0.03) / 2 + 0.02), mm, col, verts=16)
    pole.parent = base
    clip = K.cyl(name + "_clip", 0.018, 0.05, (0, -0.03, height - 0.02), black, col, rot=(math.radians(75), 0, 0), verts=16)
    clip.parent = base
    mic = K.cyl(name + "_mic", 0.017, 0.15, (0, -0.07, height - 0.005), black, col, rot=(math.radians(75), 0, 0), verts=24)
    mic.parent = base
    grille_m = K.metal(name + "_grille", "#9a9ea6", 0.45)
    g = K.sphere(name + "_grille", 0.026, (0, -0.145, height + 0.015), grille_m, col)
    g.parent = base
    return base


def mic_head_world(stand):
    """World position of the mic grille (for singer blocking / eyelines)."""
    g = bpy.data.objects[stand.name + "_grille"]
    return g.matrix_world.translation.copy()


def slip(name="Slip", col=None):
    """Uncle Hai's torn notebook slip with NEVER / GIVE UP in pencil (14 x 7 cm). Texture: textures/note_slip.png
    (regenerate with textures/make_slip.py "<WORDS>")."""
    m = bpy.data.materials.get("SlipMat") or _img_mat("SlipMat", os.path.join(TEX, "note_slip.png"), 0.85, alpha=True)
    o = _uv_plane(name, 0.14, 0.07, m, col)
    sd = o.modifiers.new("Curl", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.angle = math.radians(10); sd.deform_axis = "X"
    o.modifiers.new("Solid", "SOLIDIFY").thickness = 0.0003
    sub = o.modifiers.new("Sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
    o.modifiers.move(2, 0)
    return o
