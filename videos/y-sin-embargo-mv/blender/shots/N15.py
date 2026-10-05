"""N15 156.00-157.59  ARRIVAL: frontal medium, 35 mm, low, static. She stops at the centre mark under the full light
beside the mic stand, lifts her head to the house, breathes in; her right hand opens outward from her sternum."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, props as P
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.4)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.mic(env)
    tgt, con, cr = GK.sternum_ik(S, hy, "r")
    low = dict(GK.STAND, **{"head": ("rot", (6, 0, 0)), "neck_01": ("rot", (4, 0, 0))})
    GK.pose_key(hy, S, S.t0 - 0.5, low)
    lifted = dict(GK.STAND, **{"head": ("rot", (-8, 0, 0)), "spine_03": ("rot", (-7, 0, 0)), "clavicle_l": ("rot", (0, 0, 5)),
                               "clavicle_r": ("rot", (0, 0, -5))})
    GK.pose_key(hy, S, 156.9, lifted)
    opening = dict(lifted, **{"upperarm_r": ("dir", (-0.5, -0.6, -0.6)), "lowerarm_r": ("dir", (-0.5, -1.0, 0.0), 70)})
    GK.pose_key(hy, S, S.t1 + 0.5, opening, {"l": (0.3, 0, 0.2), "r": (0.05, 0.6, 0.0)})
    for t, v in ((S.t0 - 0.5, 1.0), (156.95, 1.0), (157.5, 0.0)):
        A.key_value(con, "influence", S.fi(t), v); A.key_value(cr, "influence", S.fi(t), v)
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.25})
    A.key_expression(hy, S.fi(157.2), {"browInnerUp": 0.15, "eyeWideLeft": 0.1, "eyeWideRight": 0.1, "jawOpen": 0.06})
    A.breathe(hy, S.first, S.last, period=2.4, amp=2.2)
    A.blinks(hy, S.first, S.last, seed=15)
    G.lights_level(env["rig"], 1, 1.0)
    S.camera(lens=35, loc=(0.25, -3.1, sz + 0.95), target=(0, 0, sz + 1.25), fstop=2.8, focus=(0, -0.1, sz + 1.4))
    S.cam_key(S.t0 - 0.5, loc=(0.25, -3.1, sz + 0.95))
    S.cam_key(S.t1 + 0.5, loc=(0.22, -2.95, sz + 0.95))
    GK.eye_light(S, hy, 1.4)
