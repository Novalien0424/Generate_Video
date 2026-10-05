"""S47 (195.00-198.83) Quiet strings. The cost: win-but-lose.
Wide 35 mm from the entry, static, the same vantage family as S02's door frame but the way now open: the whole
table in the first daylight of the film, the parents small and side by side watching the small screen, the phone,
the fruit plate, the unfolded flyer, and her empty chair in the foreground with her bowl covered by a plate.
The empty chair does the acting."""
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
    # the unfolded flyer beside the phone (from S46)
    flat, folded, tiny = SET.flyer_pair(col)
    SET.flyer_aged(flat, folded, tiny)
    for o in (folded, tiny):
        o.hide_render = o.hide_viewport = True
    flat.location = (T.x + 0.2, T.y + 0.02, T.z + 0.002)
    flat.rotation_euler = (0, 0, math.radians(172))
    # still, watching; the smallest life (breath, a blink, the mother's head leaning toward him)
    for k, fr in enumerate((S.first, f(196.6), f(198.1), S.last)):
        p = dict(fbase)
        p.update({"spine_02": ("rot", (6 + 0.6 * (k % 2), 0, 0)), "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (17, 4, -2)),
                  "upperarm_l": ("dir", (0.25, -0.35, -1)), "lowerarm_l": ("dir", (-0.25, -0.95, -0.1)),
                  "upperarm_r": ("dir", (-0.25, -0.35, -1)), "lowerarm_r": ("dir", (0.25, -0.95, -0.1))})
        A.apply_pose(fa, p)
        A.hand_shape(fa, "r", 0.35, thumb=0.3)
        A.hand_shape(fa, "l", 0.35, thumb=0.3)
        A.key_pose(fa, fr)
        p = dict(mbase)
        p.update({"spine_02": ("rot", (5 + 0.6 * (k % 2), 0, 0)), "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (15, -4, 3 + k)),
                  "upperarm_l": ("dir", (0.2, -0.3, -1)), "lowerarm_l": ("dir", (-0.3, -0.95, -0.05)),
                  "upperarm_r": ("dir", (-0.2, -0.3, -1)), "lowerarm_r": ("dir", (0.35, -0.95, -0.05))})
        A.apply_pose(mo, p)
        A.hand_shape(mo, "r", 0.35, thumb=0.3)
        A.hand_shape(mo, "l", 0.35, thumb=0.3)
        A.key_pose(mo, fr)
    for arm, sd in ((fa, 47), (mo, 48)):
        A.key_expression(arm, S.first, "soft", 0.8, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35})
        A.key_expression(arm, S.last, "soft", 1.0, extra={"eyeLookDownLeft": 0.35, "eyeLookDownRight": 0.35})
        A.blinks(arm, S.first, S.last, seed=sd)
    # ------------------------------------------------------------ camera: wide, from the entry, her chair in the foreground
    cam = Vector((T.x + 0.5, 1.5, 1.36))
    aim = Vector((T.x - 0.05, T.y + 0.3, 0.92))
    S.camera(lens=35, loc=cam, target=aim, fstop=5.6, focus=Vector((T.x, T.y + 0.3, 1.0)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + (Vector(aim) - Vector(cam)).normalized() * 0.22)   # lead: slow push toward the empty chair
