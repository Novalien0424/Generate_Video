"""S39 156.00-159.96  THE FIRST FRONTAL SINGING CLOSE-UP. Rhyme B inverted: 50 mm, low, frontal, static.
Full voice, eyes open, looking out; her right hand opens outward from her sternum on the first phrase."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, rhymes as R
import grand as G, grandkit as GK


def build(S):
    env = G.build(S, house_lit=0.4)
    hy = GK.at_mark(S, env)
    tgt, con, cr = GK.sternum_ik(S, hy, "r")
    GK.pose_key(hy, S, S.t0 - 0.5, GK.STAND)
    A.key_value(con, "influence", S.fi(S.t0 - 0.5), 1.0); A.key_value(cr, "influence", S.fi(S.t0 - 0.5), 1.0)
    A.key_value(con, "influence", S.fi(156.5), 1.0); A.key_value(cr, "influence", S.fi(156.5), 1.0)
    OPEN = dict(GK.STAND, **{"upperarm_r": ("dir", (-0.55, -0.62, -0.5)), "lowerarm_r": ("dir", (-0.55, -1.0, 0.12), 70),
                             "spine_03": ("rot", (-6, 0, -2)), "head": ("rot", (-7, 0, 1))})
    GK.pose_key(hy, S, 157.9, OPEN, {"l": (0.3, 0, 0.2), "r": (0.05, 0.7, 0.0)})
    A.key_value(con, "influence", S.fi(157.6), 0.0); A.key_value(cr, "influence", S.fi(157.6), 0.0)
    OPEN2 = dict(OPEN, **{"upperarm_r": ("dir", (-0.6, -0.6, -0.42)), "head": ("rot", (-8, 0, 2))})
    GK.pose_key(hy, S, S.t1 + 0.5, OPEN2, {"l": (0.3, 0, 0.2), "r": (0.04, 0.8, 0.0)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.15, "eyeSquintLeft": 0.35, "eyeSquintRight": 0.35,
                                            "cheekSquintLeft": 0.2, "cheekSquintRight": 0.2})
    A.key_expression(hy, S.fi(S.t1 + 0.5), {"browInnerUp": 0.25, "mouthSmileLeft": 0.1, "mouthSmileRight": 0.1})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    A.blinks(hy, S.first, S.last, every=(3.5, 5.0), seed=39)
    bpy.context.scene.frame_set(S.fi(156.2))
    head = C.bone_world(hy, "head")
    cam, aim, lens = R.B_front(head)
    cam.z -= 0.09   # low
    S.camera(lens=lens, loc=cam, target=aim, fstop=2.0, focus=(head.x, head.y - 0.12, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=cam, target=aim)
    S.cam_key(S.t1 + 0.5, loc=(cam.x - 0.02, cam.y + 0.06, cam.z + 0.01), target=aim)
    G.lights_level(env["rig"], 1, 1.0)
    GK.eye_light(S, hy, 2.0)
