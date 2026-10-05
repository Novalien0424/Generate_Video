"""S41 163.51-173.10  ONE UNBROKEN SHOT through the longest phrase: start on rhyme C (medium wide, 3/4 front
from house left), then a slow eased orbit of ~60 degrees toward frontal-right, 35 mm, low rising to eye level;
backlit beams sweep behind her. Arms open fully at ~166; the hand given (palm up to the house) at ~169."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, rhymes as R
import grand as G, grandkit as GK


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def build(S):
    env = G.build(S, house_lit=0.4)
    sz = env["stage_z"]
    hy = GK.at_mark(S, env)
    GK.pose_key(hy, S, S.t0 - 0.5, dict(GK.ARMS_OPEN, **{"upperarm_l": ("dir", (0.55, -0.2, -0.8)), "upperarm_r": ("dir", (-0.55, -0.2, -0.8)),
                                                          "lowerarm_l": ("dir", (0.5, -0.4, -0.4)), "lowerarm_r": ("dir", (-0.5, -0.4, -0.4))}),
                {"l": (0.1, 0.4, 0), "r": (0.1, 0.4, 0)})
    GK.pose_key(hy, S, 166.0, GK.ARMS_OPEN, {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    GK.pose_key(hy, S, 167.4, dict(GK.ARMS_OPEN, **{"head": ("rot", (-9, 0, 2))}), {"l": (0.05, 0.7, 0), "r": (0.05, 0.7, 0)})
    GK.pose_key(hy, S, 169.0, GK.HAND_GIVEN, {"l": (0.25, 0.1, 0.1), "r": (0.0, 0.6, 0.0)})
    GK.pose_key(hy, S, S.t1 + 0.5, dict(GK.HAND_GIVEN, **{"upperarm_r": ("dir", (-0.4, -0.9, -0.12))}),
                {"l": (0.25, 0.1, 0.1), "r": (0.0, 0.7, 0.0)})
    A.key_expression(hy, S.fi(S.t0 - 0.5), {"browInnerUp": 0.3})
    A.key_expression(hy, S.fi(168.5), {"browInnerUp": 0.45, "mouthSmileLeft": 0.15, "mouthSmileRight": 0.15, "cheekSquintLeft": 0.15, "cheekSquintRight": 0.15})
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="full")
    A.blinks(hy, S.first, S.last, every=(3.5, 5.0), seed=41)
    G.lights_level(env["rig"], 1, 1.0)
    # orbit around her (pivot at the mark), angle measured from +X; start at rhyme C, end frontal-right
    cam0, aim0, lens = R.C_mark((0, 0, sz), sz)
    r = math.hypot(cam0.x, cam0.y)
    a0 = math.atan2(cam0.y, cam0.x)            # about -121 deg
    a1 = a0 + math.radians(58)
    S.camera(lens=lens, loc=cam0, target=aim0, fstop=4.0, focus=(0, 0, sz + 1.3))
    f0, f1 = S.fi(S.t0 - 0.5), S.fi(S.t1 + 0.5)
    for f in range(f0, f1 + 1, 3):
        u = smooth((S.t(f) - (S.t0 - 0.3)) / ((S.t1 + 0.3) - (S.t0 - 0.3)))
        a = a0 + (a1 - a0) * u
        z = sz + 1.05 + 0.4 * u
        rr = r * (1.0 - 0.12 * u)
        S.cam.location = (rr * math.cos(a), rr * math.sin(a), z)
        S.cam.keyframe_insert("location", frame=f)
        S.cam_aim.location = (0, 0, sz + 1.05 + 0.12 * u)
        S.cam_aim.keyframe_insert("location", frame=f)
    for ob in (S.cam, S.cam_aim):
        A.set_interp(ob, "LINEAR")
    GK.eye_light(S, hy, 1.5)
