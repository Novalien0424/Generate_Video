"""Build static silhouette people for audiences, cram-school rows and commuters -> chars/crowd.blend.
Objects: crowd_<pose>_<k> (pose in sit, stand, desk, walk), one joined static mesh each, origin at floor
between the feet (sit: at seat height 0.45 m under the hips), facing -Y. Materials are dark and plain;
they are meant to be backlit or rim-lit, never lit frontally in close-up.

Use: K.instance(bpy.data.objects['crowd_sit_2'], name, loc, rot) after appending, or crowd.place(...).
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import common as C
import anim as A
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

VARIANTS = [
    {"gender": 0.0, "age": 0.45, "weight": 0.45, "height": 0.45, "hair": "bob01.mhclo", "clothes": ["female_casualsuit01.mhclo"], "col": "#2c3038"},
    {"gender": 1.0, "age": 0.5, "weight": 0.55, "height": 0.55, "hair": "short02.mhclo", "clothes": ["male_casualsuit02.mhclo"], "col": "#25282c"},
    {"gender": 0.0, "age": 0.6, "weight": 0.55, "height": 0.35, "hair": "ponytail01.mhclo", "clothes": ["female_casualsuit02.mhclo"], "col": "#33302e"},
    {"gender": 1.0, "age": 0.65, "weight": 0.7, "height": 0.5, "hair": "short04.mhclo", "clothes": ["male_casualsuit05.mhclo"], "col": "#1f2226"},
]

POSES = {
    "stand": {"upperarm_l": ("dir", (0.15, 0.03, -1)), "lowerarm_l": ("dir", (0.08, -0.15, -1)),
              "upperarm_r": ("dir", (-0.15, 0.03, -1)), "lowerarm_r": ("dir", (-0.08, -0.15, -1))},
    "sit": {"thigh_l": ("dir", (0.08, -1, -0.05)), "calf_l": ("dir", (0.03, -0.1, -1)), "foot_l": ("dir", (0, -1, -0.3)),
            "thigh_r": ("dir", (-0.08, -1, -0.05)), "calf_r": ("dir", (-0.03, -0.1, -1)), "foot_r": ("dir", (0, -1, -0.3)),
            "spine_01": ("rot", (-4, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
            "upperarm_l": ("dir", (0.18, -0.35, -1)), "lowerarm_l": ("dir", (-0.25, -1, -0.15)),
            "upperarm_r": ("dir", (-0.18, -0.35, -1)), "lowerarm_r": ("dir", (0.25, -1, -0.15))},
    "desk": {"thigh_l": ("dir", (0.08, -1, -0.05)), "calf_l": ("dir", (0.03, -0.1, -1)),
             "thigh_r": ("dir", (-0.08, -1, -0.05)), "calf_r": ("dir", (-0.03, -0.1, -1)),
             "spine_02": ("rot", (14, 0, 0)), "spine_03": ("rot", (10, 0, 0)), "neck_01": ("rot", (12, 0, 0)), "head": ("rot", (12, 0, 0)),
             "upperarm_l": ("dir", (0.25, -0.6, -0.75)), "lowerarm_l": ("dir", (-0.45, -1, 0.05)),
             "upperarm_r": ("dir", (-0.25, -0.6, -0.75)), "lowerarm_r": ("dir", (0.45, -1, 0.05))},
    "walk": {"thigh_l": ("dir", (0.05, -0.35, -1)), "calf_l": ("dir", (0.03, 0.15, -1)),
             "thigh_r": ("dir", (-0.05, 0.3, -1)), "calf_r": ("dir", (-0.03, 0.45, -1)),
             "upperarm_l": ("dir", (0.12, 0.25, -1)), "lowerarm_l": ("dir", (0.06, -0.1, -1)),
             "upperarm_r": ("dir", (-0.12, -0.3, -1)), "lowerarm_r": ("dir", (-0.06, -0.5, -1))},
}


def build_all():
    C.new_scene("Crowd")
    out_objs = []
    for k, v in enumerate(VARIANTS):
        for pose_name, pose in POSES.items():
            hi = HumanService._create_default_human_info_dict()
            hi["phenotype"].update({"gender": v["gender"], "age": v["age"], "weight": v["weight"], "height": v["height"]})
            hi["phenotype"]["race"] = {"asian": 0.6, "caucasian": 0.35, "african": 0.05}
            hi.update({"eyes": "low-poly.mhclo", "hair": v["hair"], "proxy": "proxy741.mhclo"})
            hi["clothes"] = v["clothes"] + ["shoes04.mhclo"]
            hi["rig"] = "game_engine"
            hi["skin_mhmat"] = "middleage_asian_female.mhmat"
            hi["skin_material_type"] = "MAKESKIN"
            st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 0
            body = HumanService.deserialize_from_dict(hi, st)
            arm = body.parent
            A.reset_pose(arm)
            A.apply_pose(arm, pose)
            meshes = [o for o in bpy.data.objects if o.parent == arm and o.type == "MESH"]
            # apply modifiers into static meshes
            dg = bpy.context.evaluated_depsgraph_get()
            parts = []
            for o in meshes:
                if not o.visible_get():
                    continue
                if o.name.endswith(".body") and any(m.type == "MASK" for m in o.modifiers):
                    pass
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
                ob = bpy.data.objects.new(o.name + "_s", me)
                ob.matrix_world = o.matrix_world
                bpy.context.scene.collection.objects.link(ob)
                parts.append(ob)
            for o in list(bpy.data.objects):
                if o not in parts and o not in out_objs:
                    bpy.data.objects.remove(o, do_unlink=True)
            # dark plain materials: skin a little lighter so rim light reads as a face
            skin = C.mat("crowd_skin", "#6b5448", 0.6)
            cloth = C.mat(f"crowd_cloth_{k}", v["col"], 0.85)
            hair = C.mat("crowd_hair", "#0c0b0b", 0.6)
            for ob in parts:
                ob.data.materials.clear()
                n = ob.name.lower()
                ob.data.materials.append(skin if (".body" in n or "proxy" in n or "eye" in n) else hair if any(h in n for h in ("bob", "short", "ponytail")) else cloth)
            bpy.ops.object.select_all(action="DESELECT")
            for ob in parts:
                ob.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]
            bpy.ops.object.join()
            j = bpy.context.active_object
            j.name = f"crowd_{pose_name}_{k}"
            # origin at the floor between the feet: lowest vertex -> z 0
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            zmin = min(vx.co.z for vx in j.data.vertices)
            for vx in j.data.vertices:
                vx.co.z -= zmin
            out_objs.append(j)
            # stash
            j.hide_render = False
            col = bpy.data.collections.get("crowd") or bpy.data.collections.new("crowd")
            if col.name not in bpy.context.scene.collection.children:
                bpy.context.scene.collection.children.link(col)
            for c in j.users_collection:
                c.objects.unlink(j)
            col.objects.link(j)
            j.location.x = (k * 4 + list(POSES).index(pose_name)) * 0.9
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(C.ROOT, "chars", "crowd.blend"))
    print("CROWD_SAVED", [o.name for o in out_objs])


def append(names=None):
    """Append crowd meshes (hidden, at origin) into the current file; returns dict name->object."""
    path = os.path.join(C.ROOT, "chars", "crowd.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if names is None or n in names]
    out = {}
    lib = bpy.data.collections.get("crowd_lib") or bpy.data.collections.new("crowd_lib")
    for o in dst.objects:
        o.location = (0, 0, -100)
        lib.objects.link(o)
        o.hide_render = True
        o.hide_viewport = True
        out[o.name] = o
    return out


def place(src, name, loc, rot_z_deg=0.0, scale=1.0, col=None, sit=False):
    """Linked duplicate of a crowd mesh, feet on the floor at loc. Seated variants (sit/desk) have the
    seat (thigh underside) about 0.45-0.5 m above the floor: put a chair/stool there."""
    o = src.copy()
    o.name = name
    o.hide_render = False
    o.hide_viewport = False
    (col or bpy.context.scene.collection).objects.link(o)
    o.rotation_euler = (0, 0, math.radians(rot_z_deg))
    o.scale = (scale, scale, scale)
    o.location = loc
    return o


if __name__ == "__main__":
    build_all()
