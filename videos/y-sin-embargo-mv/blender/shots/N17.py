"""N17 159.96-161.50  EXTREME LOW HERO: 24 mm from the glossy black stage floor at her feet, looking up; she towers
against the beams and the gilt tiers, her reflection beneath her, the mic stand a vertical at frame edge. Static."""
import bpy, math
from mathutils import Vector
import common as C, anim as A
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.45)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.mic(env)
    P0 = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.55, -0.6, -0.5)), "lowerarm_r": ("dir", (-0.55, -1.0, 0.1), 70),
                           "upperarm_l": ("dir", (0.35, -0.2, -0.9)), "lowerarm_l": ("dir", (0.3, -0.5, -0.6)),
                           "spine_03": ("rot", (-9, 0, 0)), "head": ("rot", (-12, 0, 0))})
    GK.pose_key(hy, S, S.t0 - 0.5, P0, {"l": (0.2, 0.3, 0.1), "r": (0.05, 0.6, 0)})
    P1 = dict(P0, **{"upperarm_l": ("dir", (0.55, -0.3, -0.7)), "lowerarm_l": ("dir", (0.55, -0.6, -0.2)), "head": ("rot", (-14, 0, 2))})
    GK.pose_key(hy, S, S.t1 + 0.5, P1, {"l": (0.1, 0.5, 0), "r": (0.05, 0.6, 0)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.2, "cheekSquintLeft": 0.15, "cheekSquintRight": 0.15})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    G.lights_level(env["rig"], 1, 1.0)
    S.camera(lens=24, loc=(0.35, -1.25, sz + 0.07), target=(0.0, 0.2, sz + 2.1), fstop=4.0, focus=(0, 0, sz + 1.2))
    S.cam_key(S.t0 - 0.5, loc=(0.35, -1.25, sz + 0.07))
    S.cam_key(S.t1 + 0.5, loc=(0.3, -1.12, sz + 0.07))
    GK.eye_light(S, hy, 1.2)
