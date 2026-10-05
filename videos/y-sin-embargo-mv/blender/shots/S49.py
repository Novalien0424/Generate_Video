"""S49 202.60-206.10  Close, 85 mm, frontal, static: she hums the last phrase with closed lips, eyes open,
calm, the smallest smile; dust floats in the warm pool; the bow begins at 205.5."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.2)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    REST = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.25, -0.12, -1)), "lowerarm_r": ("dir", (-0.05, -0.7, -0.7)),
                             "upperarm_l": ("dir", (0.25, -0.12, -1)), "lowerarm_l": ("dir", (0.05, -0.7, -0.7))})
    GK.pose_key(hy, S, S.t0 - 0.5, REST, {"l": (0.4, 0, 0.3), "r": (0.4, 0, 0.3)})
    GK.pose_key(hy, S, 205.5, REST, {"l": (0.4, 0, 0.3), "r": (0.4, 0, 0.3)})
    BOW = dict(REST, **{"spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (8, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
                        "neck_01": ("rot", (8, 0, 0)), "head": ("rot", (14, 0, 0))})
    GK.pose_key(hy, S, S.t1 + 0.5, BOW, {"l": (0.4, 0, 0.3), "r": (0.4, 0, 0.3)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"mouthSmileLeft": 0.2, "mouthSmileRight": 0.2, "eyeSquintLeft": 0.25,
                                            "eyeSquintRight": 0.25, "cheekSquintLeft": 0.18, "cheekSquintRight": 0.18})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="hum")
    A.blinks(hy, S.first, S.last, every=(3.0, 4.0), seed=49)
    bpy.context.scene.frame_set(S.fi(203.5))
    head = C.bone_world(hy, "head")
    cam = Vector((head.x + 0.08, head.y - 1.45, head.z + 0.01))
    S.camera(lens=85, loc=cam, target=(head.x, head.y, head.z - 0.03), fstop=2.0, focus=(head.x, head.y - 0.1, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=(cam.x, cam.y + 0.04, cam.z - 0.01))
    rig = env["rig"]
    G.lights_level(rig, 1, 0.3, keys=("wash", "back", "curtain", "upstage", "orch", "house"))
    G.lights_level(rig, 1, 0.5, keys=("follow",))
    K.dust("dust", (-1.6, 0.25, sz + 0.9), (1.6, 1.8, sz + 2.6), count=220, size=0.0016, strength=2.2)
    GK.eye_light(S, hy, 1.3, "#ffd8b0")
