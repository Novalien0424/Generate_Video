"""S40 159.96-163.51  Audience reveal: crane up and back over her shoulder, 24 mm; the gilt tiers rise into
frame; the orchestra silhouettes pass under the lens; she is centred small below, arms beginning to lift."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.5)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, GK.STAND)
    GK.pose_key(hy, S, 160.6, GK.STAND)
    mid = dict(GK.ARMS_OPEN, **{"upperarm_l": ("dir", (0.6, -0.2, -0.75)), "upperarm_r": ("dir", (-0.6, -0.2, -0.75)),
                                "lowerarm_l": ("dir", (0.6, -0.4, -0.3)), "lowerarm_r": ("dir", (-0.6, -0.4, -0.3))})
    GK.pose_key(hy, S, S.t1 + 0.5, mid, {"l": (0.1, 0.4, 0.0), "r": (0.1, 0.4, 0.0)})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    G.lights_level(env["rig"], 1, 1.0)
    S.camera(lens=24, loc=(0.55, 2.2, sz + 1.5), target=(0.0, -14.0, sz + 2.0), fstop=8.0, focus=(0, 0, sz + 1.3))
    S.cam_key(S.t0 - 0.5, loc=(0.5, 2.0, sz + 1.5), target=(0.0, -14.0, sz + 2.1))
    S.cam_key(S.t1 + 0.5, loc=(0.4, 5.4, sz + 3.6), target=(0.0, -12.0, sz + 0.4))
