"""Render control passes for the H3 restyle from a saved shot .blend (no rebuild, no lib/ changes).

  Blender -b shots/N05.blend -P tools/render_passes.py -- --frames 5-111 --res 864x480 \
      --out ../restyle/h3/passes/N05/depth_raw

Pass 'depth': every surface emits its camera-space Z depth (metres / DEPTH_SCALE) through a view-layer
material override, rendered with the Raw view transform into 16-bit greyscale PNGs. Rain, haze and other
volume-only objects are hidden and the world is black (= far). restyle/h3/tools/depth_to_control.py turns
the raw frames into the normalized near=white control video.
"""
import sys
sys.dont_write_bytecode = True  # never write .pyc into Blender.app (breaks its code signature on macOS 27)
import bpy, os, json
from bpy_extras.object_utils import world_to_camera_view

DEPTH_SCALE = 200.0  # metres mapped to 1.0; 16-bit PNG gives ~3 mm steps


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    o = {"frames": None, "res": "864x480", "out": None, "samples": 8}
    for i, k in enumerate(a):
        if k == "--frames":
            o["frames"] = [int(x) for x in a[i + 1].split("-")]
        elif k == "--res":
            o["res"] = a[i + 1]
        elif k == "--out":
            o["out"] = a[i + 1]
        elif k == "--samples":
            o["samples"] = int(a[i + 1])
    return o


def is_volume_only(ob):
    """True for objects whose materials only drive the Volume output (haze boxes, light shafts)."""
    mats = [s.material for s in getattr(ob, "material_slots", []) if s.material]
    if not mats:
        return False
    for m in mats:
        if not m.use_nodes or not m.node_tree:
            return False
        out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None or out.inputs["Surface"].is_linked or not out.inputs["Volume"].is_linked:
            return False
    return True


def hide_non_solid(sc):
    hidden = []
    for ob in sc.objects:
        n = ob.name.lower()
        if any(k in n for k in ("rain", "haze", "fog", "mist", "beam", "halo", "volume", "dust")) or is_volume_only(ob):
            if not ob.hide_render:
                ob.hide_render = True
                hidden.append(ob.name)
    return hidden


def depth_material():
    m = bpy.data.materials.new("H3_DEPTH_OVERRIDE")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    cam = nt.nodes.new("ShaderNodeCameraData")
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = DEPTH_SCALE
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    zout = cam.outputs.get("View Z Depth") or cam.outputs[1]
    nt.links.new(zout, div.inputs[0])
    nt.links.new(div.outputs[0], emi.inputs["Color"])
    nt.links.new(emi.outputs[0], out.inputs["Surface"])
    return m


def write_heads(sc, out, w, h):
    """Per frame, each armature's head as a screen-space circle (centre px, radius px), for head-blurring the
    depth control so the CG face shape does not reach the model."""
    cam = sc.camera
    arms = [o for o in sc.objects if o.type == "ARMATURE" and "head" in o.pose.bones and not o.hide_render]
    heads = {}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        rows = []
        for a in arms:
            pb = a.pose.bones["head"]
            p0 = a.matrix_world @ pb.head
            p1 = a.matrix_world @ pb.tail
            c = (p0 + p1) / 2
            v0, v1, vc = (world_to_camera_view(sc, cam, p) for p in (p0, p1, c))
            if vc.z <= 0:
                continue
            r = max(abs(v1.x - v0.x) * w, abs(v1.y - v0.y) * h) * 0.75 + 2
            rows.append({"arm": a.name, "x": vc.x * w, "y": (1 - vc.y) * h, "r": r})
        heads[f] = rows
    json.dump(heads, open(os.path.join(out, "heads.json"), "w"))


def main():
    o = args()
    sc = bpy.context.scene
    w, h = (int(x) for x in o["res"].split("x"))
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.engine = "BLENDER_EEVEE"
    r.use_motion_blur = False
    r.film_transparent = False
    ee = sc.eevee
    ee.taa_render_samples = o["samples"]
    for attr, val in (("use_raytracing", False), ("use_fast_gi", False), ("use_volumetric_shadows", False),
                      ("use_bloom", False), ("use_gtao", False), ("use_shadows", False)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    sc.view_settings.view_transform = "Raw"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    world = bpy.data.worlds.new("H3_DEPTH_WORLD")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (1, 1, 1, 1)   # sky/background = DEPTH_SCALE metres (far), never "0"
    bg.inputs[1].default_value = 1.0
    sc.world = world
    for cam in (o for o in sc.objects if o.type == "CAMERA"):
        cam.data.dof.use_dof = False            # depth must be sharp: DOF blur mixes background into edges
    hidden = hide_non_solid(sc)
    bpy.context.view_layer.material_override = depth_material()
    im = r.image_settings
    im.file_format = "PNG"
    im.color_mode = "BW"
    im.color_depth = "16"
    if o["frames"]:
        sc.frame_start, sc.frame_end = o["frames"]
    os.makedirs(o["out"], exist_ok=True)
    r.filepath = os.path.join(o["out"], "d_")
    print("PASSES_HIDDEN", hidden)
    write_heads(sc, o["out"], w, h)
    bpy.ops.render.render(animation=True)
    print("PASSES_DONE", sc.frame_start, sc.frame_end, o["out"])


main()
