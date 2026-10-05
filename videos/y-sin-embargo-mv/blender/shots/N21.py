"""N21 168.09-169.62  EXTREME CLOSE-UP, EYES: 100 mm, static: her eyes open and wet, catchlights, the brow lifting
with the phrase; a tear at the lash line; the mouth out of frame."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.3, with_house=False)
    hy = GK.at_mark(S, env)
    P0 = dict(GK.STAND, **{"head": ("rot", (-10, 0, 1)), "spine_03": ("rot", (-8, 0, 0))})
    GK.pose_key(hy, S, S.t0 - 0.5, P0)
    GK.pose_key(hy, S, S.t1 + 0.5, dict(P0, head=("rot", (-12, 0, 2))))
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.35, "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15})
    A.key_expression(hy, S.fi(S.t1 + 0.5), {"browInnerUp": 0.55, "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2})
    G.lights_level(env["rig"], 1, 1.0)
    bpy.context.scene.frame_set(S.fi(168.8))
    head = C.bone_world(hy, "head")
    eyes = next(o for o in bpy.data.objects if o.name.endswith("high-poly") and o.type == "MESH")
    dg = bpy.context.evaluated_depsgraph_get(); me = eyes.evaluated_get(dg).to_mesh()
    ec = sum((eyes.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    eye_z = ec.z
    # a tear: a tiny glossy bead at her left lower lash line (character left = +X), parented to the head bone
    tear = K.sphere("Tear", 0.0018, (ec.x + 0.031, ec.y - 0.012, eye_z - 0.014), C.mat("tear", "#ffffff", 0.0, spec=1.0, alpha=0.35))
    tear.parent = hy; tear.parent_type = "BONE"; tear.parent_bone = "head"
    hb = hy.pose.bones["head"]
    tear.matrix_parent_inverse = (hy.matrix_world @ hb.matrix @ __import__("mathutils").Matrix.Translation((0, hb.length, 0))).inverted()
    cam = Vector((ec.x + 0.02, ec.y - 0.62, eye_z + 0.06))
    S.camera(lens=100, loc=cam, target=(ec.x, ec.y, eye_z), fstop=2.8, focus=(ec.x, ec.y, eye_z))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0, 0.02, 0)))
    GK.eye_light(S, hy, 1.2, dist=0.5)
