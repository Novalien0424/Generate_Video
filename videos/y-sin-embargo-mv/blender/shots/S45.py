"""S45 187.01-191.33  The real thing, not the phone: medium close, 50 mm, frontal, static. In the dimmed warm
pool she sings softly, eyes open, a small smile; not searching the house."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.2)
    hy = GK.at_mark(S, env)
    REST = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.25, -0.15, -1)), "lowerarm_r": ("dir", (-0.05, -0.75, -0.6)),
                             "upperarm_l": ("dir", (0.25, -0.1, -1)), "lowerarm_l": ("dir", (0.1, -0.5, -0.8)),
                             "head": ("rot", (-4, 0, -2))})
    GK.pose_key(hy, S, S.t0 - 0.5, REST, {"l": (0.35, 0, 0.2), "r": (0.3, 0.1, 0.2)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(REST, **{"head": ("rot", (-5, 0, 2))}), {"l": (0.35, 0, 0.2), "r": (0.3, 0.1, 0.2)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"mouthSmileLeft": 0.22, "mouthSmileRight": 0.22, "eyeSquintLeft": 0.3,
                                            "eyeSquintRight": 0.3, "cheekSquintLeft": 0.2, "cheekSquintRight": 0.2})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="soft")
    A.blinks(hy, S.first, S.last, every=(3.0, 4.5), seed=45)
    bpy.context.scene.frame_set(S.fi(189.0))
    head = C.bone_world(hy, "head")
    cam = Vector((head.x + 0.22, head.y - 1.8, head.z - 0.02))
    S.camera(lens=50, loc=cam, target=(head.x, head.y, head.z - 0.12), fstop=2.2, focus=(head.x, head.y - 0.1, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=(cam.x - 0.03, cam.y + 0.05, cam.z))
    rig = env["rig"]
    G.lights_level(rig, 1, 0.35, keys=("wash", "back", "curtain", "upstage", "orch", "house"))
    G.lights_level(rig, 1, 0.55, keys=("follow",))
    GK.eye_light(S, hy, 1.4, "#ffd8b0")
