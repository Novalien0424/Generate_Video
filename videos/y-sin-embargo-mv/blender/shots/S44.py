"""S44 (182.18-187.01) Coda. RECONCILIATION FRAME.
Medium three-shot, 50 mm, eye level, static, frontal from the entry: the parents side by side at the breakfast
table, nine years older (her grey hair, his grey temples), the phone between them with their daughter singing
on it; the window behind them is open, the rain has stopped, gold morning light rims them. The father's
chopsticks stop halfway to his mouth and his face slowly comes undone; the mother's hand goes to her mouth,
eyes wet. Their faces are lit warm for the first time (sun bounce from the table)."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="morning")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    T = SET.T
    dress = SET.coda_table(S, env, fruit=True)
    fa, fbase, mo, mbase = SET.coda_parents(S, env)
    # ------------------------------------------------------------ father: eating, chopsticks stop halfway
    def dad(fr, head=(16, 0, 0), sp=(6, 0, 0)):
        p = dict(fbase)
        p.update({"spine_02": ("rot", sp), "spine_03": ("rot", (4, 0, 0)), "neck_01": ("rot", (6, 0, 0)), "head": ("rot", head),
                  "upperarm_l": ("dir", (0.25, -0.35, -1)), "lowerarm_l": ("dir", (-0.25, -0.95, -0.1))})
        A.apply_pose(fa, p)
        A.hand_shape(fa, "r", 0.62, thumb=0.6)
        A.hand_shape(fa, "l", 0.35, thumb=0.3)
        A.key_pose(fa, fr)
    dad(S.first)
    dad(f(182.6), head=(14, 0, 0))
    dad(f(184.2), head=(16, 4, 0), sp=(7, 0, 0))
    dad(f(185.6), head=(18, 4, -2), sp=(8, 0, 0))
    dad(S.last, head=(19, 4, -2), sp=(8, 0, 0))
    ikf = SET.IK(fa, "r", S.first)
    sc.frame_set(S.first)
    rr = math.radians(SET.SEATS["father"][2])
    fwd = Vector((math.sin(rr), -math.cos(rr), 0))
    left = Vector((math.cos(rr), math.sin(rr), 0))
    bowl_p = Vector(dress["bowl_father"].location)
    mouth = SET.face_point(fa, None, up=0.03, fwd=0.095)
    fing = (fwd * 0.6 + left * 0.6).normalized()
    w_bowl = bowl_p + Vector((0, 0, 0.1)) - fing * 0.1 - left * 0.04
    w_half = (w_bowl + mouth) * 0.5 + Vector((0, 0, 0.0)) - fwd * 0.05
    ikf.palm(S.first, w_bowl, fing, palm_dir=(0, 0, -1))
    ikf.palm(f(182.0), w_bowl + Vector((0, 0, 0.015)), fing, palm_dir=(0, 0, -1))
    ikf.palm(f(182.55), w_half, (fing + Vector((0, 0, 0.5))).normalized(), palm_dir=(-left.x, -left.y, -0.3))
    ikf.palm(f(184.0), w_half + Vector((0, 0, -0.006)), (fing + Vector((0, 0, 0.5))).normalized(), palm_dir=(-left.x, -left.y, -0.3))
    ikf.palm(S.last, w_half + Vector((0, 0, -0.012)), (fing + Vector((0, 0, 0.5))).normalized(), palm_dir=(-left.x, -left.y, -0.3))
    SET.fix_object_keys(ikf.tgt)
    # his chopsticks travel with the hand
    ch = dress["chop_father"]
    sc.frame_set(S.first)
    hp = SET.hand_point(fa, "r", S.first, along=0.07)
    SET.orient(ch, hp + Vector((0, 0, 0.0)), (fing + Vector((0, 0, -0.9))).normalized(), Vector((0, 0, 1)))
    A.attach(ch, fa, "hand_r")
    A.key_expression(fa, S.first, "neutral", 1.0, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35})
    A.key_expression(fa, f(182.6), "wonder", 0.6, extra={"eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4})
    A.key_expression(fa, f(184.5), "tearful", 0.45, extra={"eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4, "jawOpen": 0.05})
    A.key_expression(fa, S.last, "tearful", 0.7, extra={"eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4, "jawOpen": 0.06})
    A.blinks(fa, S.first, S.last, seed=44)
    # ------------------------------------------------------------ mother: watching, then the hand to her mouth
    def mom(fr, head=(16, 0, 0), sp=(6, 0, 0)):
        p = dict(mbase)
        p.update({"spine_02": ("rot", sp), "spine_03": ("rot", (5, 0, 0)), "neck_01": ("rot", (6, 0, 0)), "head": ("rot", head),
                  "upperarm_l": ("dir", (0.2, -0.3, -1)), "lowerarm_l": ("dir", (-0.3, -0.95, -0.05)),
                  "upperarm_r": ("dir", (-0.2, -0.3, -1)), "lowerarm_r": ("dir", (0.35, -0.95, -0.05))})
        A.apply_pose(mo, p)
        A.hand_shape(mo, "r", 0.35, thumb=0.3)
        A.hand_shape(mo, "l", 0.35, thumb=0.3)
        A.key_pose(mo, fr)
    mom(S.first)
    mom(f(183.2), head=(15, -2, 0))
    mom(f(184.0), head=(12, -2, 0), sp=(4, 0, 0))
    mom(f(185.8), head=(13, -3, 2), sp=(4, 0, 0))
    mom(S.last, head=(13, -3, 2), sp=(4, 0, 0))
    ikm = SET.IK(mo, "r", S.first)
    sc.frame_set(f(183.2))
    h0 = SET.hand_point(mo, "r", f(183.2), along=0.0)
    ikm.at(f(183.2), loc=h0, infl=0.0)
    sc.frame_set(f(184.0))
    mm = SET.face_point(mo, None, up=0.03, fwd=0.095)
    mr_ = math.radians(SET.SEATS["mother"][2])
    mfwd = Vector((math.sin(mr_), -math.cos(mr_), 0))
    ikm.palm(f(183.95), mm + mfwd * 0.04 + Vector((0, 0, -0.12)), Vector((0, 0, 1)), palm_dir=-mfwd)
    ikm.palm(f(185.5), mm + mfwd * 0.035 + Vector((0, 0, -0.125)), Vector((0, 0, 1)), palm_dir=-mfwd)
    ikm.palm(S.last, mm + mfwd * 0.035 + Vector((0, 0, -0.13)), Vector((0, 0, 1)), palm_dir=-mfwd)
    SET.fix_object_keys(ikm.tgt)
    A.key_expression(mo, S.first, "soft", 0.8, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35})
    A.key_expression(mo, f(183.4), "tearful", 0.5, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35})
    A.key_expression(mo, S.last, "tearful", 0.85, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35, "eyeSquintLeft": 0.3, "eyeSquintRight": 0.3})
    A.blinks(mo, S.first, S.last, seed=45)
    # ------------------------------------------------------------ camera: frontal, eye level, from the entry
    ff = SET.face_point(fa, f(184.5))
    mf = SET.face_point(mo, f(184.5))
    mid = (ff + mf) * 0.5
    cam = Vector((mid.x + 0.02, 2.42, mid.z + 0.03))
    S.camera(lens=50, loc=cam, target=Vector((mid.x, mid.y, mid.z - 0.17)), fstop=2.8, focus=mid)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, 0.0, -0.004)))
    # warm key on both faces: sun bouncing off the table and the wall behind the camera
    key = C.area_light("Face_warm", (mid.x + 0.35, mid.y - 1.2, mid.z + 0.4), mid, 55.0, "#ffd6a0", 0.8)
    key.data.volume_factor = 0.0
    SET.catchlight(S, fa, energy=0.6, color="#ffe0b8", dist=0.55, side=0.0, up=0.05)
    SET.catchlight(S, mo, energy=0.6, color="#ffe0b8", dist=0.55, side=0.0, up=0.05)
