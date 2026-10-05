"""S31 122.83-127.73  Dark night, held. Isolation wide, 28 mm, slightly high, static, from the top of the stairs:
the underpass staircase at night, empty, rain running down the steps. Hsiao-yun sits alone on the mid-landing at
the top of the lower flight, soaked, head down, two-thirds of the frame dark. Far down the corridor the one amber
pool. On 124.83 she lifts her head toward a thin tinny humming: her own recorded voice. Nobody comes."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U


def build(S):
    env = U.corner_night_b(S, rain=True)
    F = S.fi
    f0, f1 = S.first, S.last
    rec = env["case"]["rec"]
    rec["play"].location.z = -0.006
    U.recorder_run(rec, f_on=1, f_off=None, f_end=f1 + 50, speed=2.4)
    # far: Uncle Hai, still, waiting, not looking up
    H = U.hai_load(S, rot_deg=-90)
    H["scar"].hide_render = True
    A.apply_pose(H["arm"], dict(U.HAI_SEAT, head=("rot", (14, 0, 0)), neck_01=("rot", (8, 0, 0))))
    A.key_pose(H["arm"], f0)
    B = U.build_bandoneon(); U.bando_in_case(B, env["case"])

    hy, legs = U.hy_seated_on_edge(S, F)
    base = U.HY_SIT
    def yp(t, extra):
        A.reset_pose(hy); p = dict(base); p.update(extra); A.apply_pose(hy, p)
        A.hand_shape(hy, "l", 0.45, thumb=0.3); A.hand_shape(hy, "r", 0.45, thumb=0.3)
        A.key_pose(hy, F(t))
    yp(122.3, {})
    yp(123.6, {"spine_03": ("rot", (15, 0, 0)), "head": ("rot", (23, 0, 5))})
    yp(124.83, {"spine_03": ("rot", (14, 0, 0)), "head": ("rot", (22, 0, 4))})
    # the head lifts (slow, unsure), shoulders come up a little
    yp(125.55, {"spine_02": ("rot", (10, 0, 0)), "spine_03": ("rot", (8, 0, 0)), "neck_01": ("rot", (6, 0, 0)),
                "head": ("rot", (-4, 0, 0))})
    yp(126.6, {"spine_02": ("rot", (9, 0, 0)), "spine_03": ("rot", (6, 0, 0)), "neck_01": ("rot", (4, 0, 0)),
               "head": ("rot", (-6, 0, -2))})
    yp(128.3, {"spine_02": ("rot", (8, 0, 0)), "spine_03": ("rot", (5, 0, 0)), "neck_01": ("rot", (3, 0, 0)),
               "head": ("rot", (-7, 0, -2))})
    A.key_expression(hy, f0, {"eyeBlinkLeft": 0.7, "eyeBlinkRight": 0.7, "browInnerUp": 0.4})
    A.key_expression(hy, F(125.2), {"browInnerUp": 0.6, "eyeWideLeft": 0.1, "eyeWideRight": 0.1})
    A.key_expression(hy, f1, {"browInnerUp": 0.6})

    # camera: top-of-stairs height, frontal down the stairs, slightly high, static (behind the end-wall plane)
    bpy.data.objects["ST_wall_end"].hide_render = True
    cam = (-10.6, -0.55, 3.55)
    S.camera(lens=28, loc=cam, target=(6.0, -0.75, 1.05), fstop=5.6, focus=(U.SIT_EDGE.x, U.SIT_EDGE.y, 2.1))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=(cam[0], cam[1], cam[2] + 0.002))
