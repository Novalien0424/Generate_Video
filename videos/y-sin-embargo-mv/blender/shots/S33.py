"""S33 132.00-135.81  Being seen. Over-the-shoulder two-shot, 50 mm, from behind her into his corner: on the open
case the cassette recorder plays her own voice (reels turning, red light). His hand presses STOP (132.49), taps
the recorder once, then two fingers tap twice on his own sternum (133.91, 134.40): that was you; it is in here.
The postcard of a grand theatre inside the lid. His amber lamp spills onto her for the first time; at 135.3 she
crouches to his level."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import underpass as U

HY_POS = (U.HAI.x - 0.98, U.HAI.y + 0.02, 0.0)


def build(S):
    env = U.corner_night_b(S)
    F = S.fi
    f0, f1 = S.first, S.last
    case = env["case"]; rec = case["rec"]
    H = U.hai_load(S, rot_deg=-90)
    hai = H["arm"]
    H["scar"].hide_render = True
    B = U.build_bandoneon()
    U.bando_in_case(B, case)

    # ---------------- recorder: playing her voice until STOP on 132.49
    f_stop = F(132.49)
    U.recorder_run(rec, f_on=1, f_off=f_stop, speed=2.4)
    play = rec["play"]
    for f, z in ((1, -0.006), (f_stop - 1, -0.006), (f_stop + 2, 0.0)):
        play.location.z = z; play.keyframe_insert("location", index=2, frame=f)
    U.press(rec["stop"], f_stop, depth=0.006, hold=4)

    # ---------------- Hai: FK body + gaze
    base = U.HAI_SEAT
    def hp(t, extra):
        A.reset_pose(hai); p = dict(base); p.update(extra); A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand"))])
    look_her = {"neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-12, 4, 0))}
    look_rec = {"spine_02": ("rot", (8, 0, -3)), "spine_03": ("rot", (6, 0, -2)), "neck_01": ("rot", (10, 0, 0)),
                "head": ("rot", (18, -14, 0))}
    hp(131.40, look_her)
    hp(131.95, dict(look_rec, head=("rot", (14, -10, 0))))
    hp(132.50, look_rec)
    hp(133.20, dict(look_rec, head=("rot", (16, -12, 0))))
    hp(133.60, {"spine_03": ("rot", (2, 0, 0)), "neck_01": ("rot", (-3, 0, 0)), "head": ("rot", (-13, 3, 0))})
    hp(134.40, {"spine_03": ("rot", (1, 0, 0)), "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-14, 3, -2))})
    hp(135.25, {"spine_03": ("rot", (1, 0, 0)), "neck_01": ("rot", (-3, 0, 0)), "head": ("rot", (-12, 3, -2))})
    hp(135.85, {"spine_03": ("rot", (3, 0, 0)), "neck_01": ("rot", (0, 0, 0)), "head": ("rot", (-2, 2, -2))})
    hp(136.40, {"spine_03": ("rot", (3, 0, 0)), "neck_01": ("rot", (1, 0, 0)), "head": ("rot", (-1, 2, -3))})
    A.key_expression(hai, f0, {"browInnerUp": 0.15})
    A.key_expression(hai, F(133.6), {"browInnerUp": 0.35, "mouthPressLeft": 0.25, "mouthPressRight": 0.25})
    A.key_expression(hai, F(134.6), {"browInnerUp": 0.4, "mouthSmileLeft": 0.12, "mouthSmileRight": 0.12,
                                     "mouthPressLeft": 0.2, "mouthPressRight": 0.2})
    A.key_expression(hai, f1, {"browInnerUp": 0.4, "mouthSmileLeft": 0.15, "mouthSmileRight": 0.15})
    A.blinks(hai, f0, f1, seed=33, every=(2.2, 3.5))

    # ---------------- Hai: hands (IK tracks)
    tl, *_ = U.free_target(hai, "l", pole_offset=(0.4, 0.4, -0.4))
    tr, *_ = U.free_target(hai, "r", pole_offset=(0.4, 0.4, -0.5))
    rest = U.hai_rest_targets(hai)
    btn = U.obj_center(rec["stop"]) + Vector((0, 0, 0.008))
    top = U.obj_center(rec["reels"][0]) + Vector((0.0, -0.02, 0.006))
    def above(p, up, back=0.07, side=0.05):
        wrist = p + Vector((back, side, up))
        return U.world_hand(wrist, (p - wrist), (0, 0, -1))
    stop_hover = above(btn, 0.10)
    stop_down = above(btn, 0.075)
    top_hover = above(top, 0.11)
    top_down = above(top, 0.08)
    U.bake_track(tl, [(f0, F(131.9), rest["l"]), (F(132.32), F(132.40), stop_hover), (F(132.49), F(132.56), stop_down),
                      (F(132.80), F(132.95), stop_hover), (F(133.12), F(133.16), top_hover), (F(133.22), F(133.25), top_down),
                      (F(133.36), F(133.40), top_hover), (F(133.85), f1, rest["l"])], f0, f1)
    s_out = U.hai_sternum_point(hai, "r", out=0.035)
    s_in = U.hai_sternum_point(hai, "r", out=0.0)
    U.bake_track(tr, [(f0, F(133.30), rest["r"]), (F(133.72), F(133.80), s_out), (F(133.91), F(133.93), s_in),
                      (F(134.10), F(134.18), s_out), (F(134.40), F(134.42), s_in), (F(134.55), F(135.2), s_in),
                      (F(135.85), f1, rest["r"])], f0, f1)
    U.key_fingers(hai, f0, l="rest", r="rest")
    U.key_fingers(hai, F(132.10), l="point")
    U.key_fingers(hai, F(133.55), l="point", r="rest")
    U.key_fingers(hai, F(133.70), r="two")
    U.key_fingers(hai, F(133.90), l="rest")
    U.key_fingers(hai, F(134.55), r="two")
    U.key_fingers(hai, F(134.75), r="flat")
    U.key_fingers(hai, F(135.5), r="flat")
    U.key_fingers(hai, F(135.95), r="rest")

    # ---------------- Hsiao-yun: arrived, wet; looks at the recorder, then at him; crouches on 135.3
    hy = U.hy_load(S, HY_POS, rot_deg=90)
    legs = U.crouch_setup(hy)
    st = U.HY_STAND
    def yp(t, extra, hands=0.35):
        U.key_shape(hy, F(t), extra, hands={"l": hands, "r": hands}, base=st)
    yp(131.40, {"neck_01": ("rot", (14, 0, 0)), "head": ("rot", (16, -6, 0)), "spine_03": ("rot", (5, 0, 0))})
    yp(132.60, {"neck_01": ("rot", (18, 0, 0)), "head": ("rot", (20, -8, 0)), "spine_03": ("rot", (6, 0, 0))})
    yp(133.30, {"neck_01": ("rot", (16, 0, 0)), "head": ("rot", (18, -6, 0)), "spine_03": ("rot", (6, 0, 0))})
    yp(133.75, {"neck_01": ("rot", (10, 0, 0)), "head": ("rot", (8, 0, 0)), "spine_03": ("rot", (4, 0, 0))})
    yp(135.25, {"neck_01": ("rot", (10, 0, 0)), "head": ("rot", (9, 2, 0)), "spine_03": ("rot", (4, 0, 0))}, 0.4)
    U.key_shape(hy, F(135.85), dict(U.HY_CROUCH, head=("rot", (-8, 0, 0))), hands={"l": 0.4, "r": 0.4})
    U.key_shape(hy, F(136.40), dict(U.HY_CROUCH, head=("rot", (-9, 1, 0))), hands={"l": 0.42, "r": 0.42})
    p0 = Vector(HY_POS)
    U.key_loc(hy, f0, p0)
    U.key_loc(hy, F(135.30), p0)
    U.key_loc(hy, F(135.85), p0 + Vector((-0.06, 0, -0.42)))
    U.key_loc(hy, f1, p0 + Vector((-0.06, 0, -0.43)))
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")
    # heels lift as she sinks
    for s in ("l", "r"):
        tgt = legs[s][0]
        r0 = tgt.rotation_euler.copy()
        tgt.keyframe_insert("rotation_euler", frame=F(135.30))
        tgt.rotation_euler.rotate_axis("X", math.radians(-25))
        tgt.keyframe_insert("rotation_euler", frame=F(135.85))
        tgt.location.z += 0.05
        tgt.keyframe_insert("location", frame=F(135.85))
        tgt.location.z -= 0.05
        tgt.keyframe_insert("location", frame=F(135.30))
    A.key_expression(hy, f0, {"browInnerUp": 0.45, "eyeLookDownLeft": 0.3, "eyeLookDownRight": 0.3})
    A.key_expression(hy, F(133.2), {"browInnerUp": 0.65, "eyeWideLeft": 0.15, "eyeWideRight": 0.15})
    A.key_expression(hy, F(134.4), {"browInnerUp": 0.7, "mouthPressLeft": 0.2, "mouthPressRight": 0.2})
    A.key_expression(hy, f1, {"browInnerUp": 0.75, "mouthPressLeft": 0.25, "mouthPressRight": 0.25})
    A.blinks(hy, f0, f1, seed=133)

    # ---------------- light: the lamp's spill reaches her now (aim between them) + a soft catch for his eyes
    lamp = env["lampobj"]["spot"]
    C.look_at(lamp, (U.HAI.x - 0.62, U.HAI.y + 0.05, 0.95))
    head = C.bone_world(hai, "head")
    cl = C.area_light("CATCH_hai", (U.HAI.x - 1.6, U.HAI.y - 0.25, 1.2), (head.x, head.y, head.z + 0.05), 2.5, "#ffd7a8", 0.3)
    cl.data.volume_factor = 0.0

    # ---------------- camera: OTS behind her right shoulder, his seated eye level, static
    cam0 = (U.HAI.x - 2.9, U.HAI.y - 0.9, 1.2)
    S.camera(lens=50, loc=cam0, target=(U.HAI.x - 0.3, U.HAI.y - 0.25, 0.78),
             fstop=3.5, focus=(head.x, head.y, head.z))
    S.cam_key(S.t0 - 0.5, loc=cam0)
    S.cam_key(S.t1 + 0.5, loc=(cam0[0] + 0.01, cam0[1] + 0.005, cam0[2] - 0.004))
