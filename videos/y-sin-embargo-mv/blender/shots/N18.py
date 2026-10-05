"""N18 161.50-163.51  PROFILE SILHOUETTE + FAST PUSH: 85 mm, her profile against the haze beams raking from behind; a
fast eased push from medium to close: the open mouth, the throat, the lashes."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.3)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    P0 = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.5, -0.55, -0.62)), "lowerarm_r": ("dir", (-0.5, -1.0, 0.05), 70),
                           "spine_03": ("rot", (-10, 0, 0)), "head": ("rot", (-15, 0, 0))})
    GK.pose_key(hy, S, S.t0 - 0.5, P0, {"l": (0.3, 0.1, 0.2), "r": (0.05, 0.6, 0)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(P0, head=("rot", (-18, 0, 0))), {"l": (0.3, 0.1, 0.2), "r": (0.05, 0.6, 0)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.3, "eyeBlinkLeft": 0.3, "eyeBlinkRight": 0.3})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    rig = env["rig"]
    G.lights_level(rig, 1, 1.0)
    G.lights_level(rig, 1, 0.25, keys=("follow", "wash"))     # profile reads as silhouette with a gold rim
    bpy.context.scene.frame_set(S.fi(162.5))
    head = C.bone_world(hy, "head")
    rim = C.spot_light("ProfileRim", (2.6, 2.4, sz + 2.6), (head.x, head.y, head.z), 2600, "#ffcf7a", 18, 0.5)
    rim.data.volume_factor = 0.4
    # her right side faces -X; the camera sits on her right, beams behind her (upstage) in frame
    near, far = Vector((head.x - 1.55, head.y - 0.12, head.z + 0.02)), Vector((head.x - 4.6, head.y - 0.35, head.z - 0.15))
    S.camera(lens=85, loc=far, target=(head.x, head.y + 0.05, head.z - 0.06), fstop=2.2, focus=(head.x, head.y - 0.08, head.z + 0.05))
    S.cam_key(S.t0 - 0.5, loc=far)
    S.cam_key(161.7, loc=far)
    S.cam_key(163.3, loc=near)
    S.cam_key(S.t1 + 0.5, loc=near + Vector((0.08, 0, 0)))
