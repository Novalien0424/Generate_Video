"""S22 82.22-87.00 livehouse: wide, from the stage-right side at the front corner (house floor by the piano),
35 mm, static, low ceiling in frame. She walks left to right out of the dark into the hard white circle (it
hits her at 84.15), turns to the house, takes the mic stand with both hands and closes her eyes. The brick
wall close behind her; the pianist silhouette in the foreground."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import livehouse as SET


def build(S):
    env = SET.build(S, state="show")
    sz = SET.STAGE_Z
    stand = SET.mic(S, env["col"])
    hy = S.char(SET.HER, loc=(0, 0, sz), rot_deg=0)
    F = lambda t: S.f(t)
    # the walk: CMU 82_08 straight casual walk, placed so the pelvis ends on the mark
    f0, f1 = A.mocap(hy, "82_08", int(round(F(81.55))), src_from_s=8.7, src_dur_s=3.3, place=(-2.17, -0.08), heading_deg=90)
    loc_end, rot_end, p_end = SET.pelvis_state(hy, f1)
    hy.location.x += SET.HER_MARK.x - p_end.x
    hy.location.y += SET.HER_MARK.y - p_end.y
    loc_end, rot_end, p_end = SET.pelvis_state(hy, f1)
    print("WALK", f0, f1, "end pelvis", tuple(round(v, 3) for v in p_end), "light at", S.f(84.15))
    # stop: settle the feet under her, arms down (limb directions follow the walk's end yaw)
    z0 = math.degrees(hy.rotation_euler.z)
    phi0 = SET.facing_yaw_armature(hy, f1)
    print("YAW z0", round(z0, 1), "phi0", round(phi0, 1))
    stop = dict(SET.ARM_HANG_L, **SET.ARM_FIST_R)
    stop.update({"thigh_l": ("dir", (0.06, 0.0, -1)), "calf_l": ("dir", (0.03, 0.04, -1)), "foot_l": ("dir", (0.02, -0.5, -0.9)),
                 "thigh_r": ("dir", (-0.06, 0.0, -1)), "calf_r": ("dir", (-0.03, 0.04, -1)), "foot_r": ("dir", (-0.02, -0.5, -0.9)),
                 "spine_02": ("rot", (3, 0, 0)), "spine_03": ("rot", (4, 0, 0)), "neck_01": ("rot", (-3, 0, 0)),
                 "head": ("rot", (-4, 0, 0))})
    q_stop = SET.pelvis_yaw_quat(hy, phi0)
    SET.key_pose_keep_root(hy, f1 + 9, SET.yawed(stop, phi0), loc_end, q_stop, hands={"r": (1.0, 0.85), "l": (0.4, 0.2)})
    # turn to the house: world facing -Y  <=>  armature yaw = -z0
    t_turn1 = 85.55
    fy = -z0
    while fy - phi0 > 180: fy -= 360
    while fy - phi0 < -180: fy += 360
    q_face = SET.pelvis_yaw_quat(hy, fy)
    SET.key_pose_keep_root(hy, F(t_turn1), SET.yawed(stop, fy), loc_end, q_face, hands={"r": (1.0, 0.85), "l": (0.4, 0.2)})
    # hands to the stand (IK), eyes close
    up, lo = SET.grip_points(stand)
    tl, cl, crl, pl = A.ik_target(hy, "l")
    tr, cr, crr, pr = A.ik_target(hy, "r")
    for t, c in ((t_turn1, 0.0), (86.05, 1.0)):
        A.key_value(cl, "influence", F(t), c)
    for t, c in ((t_turn1 + 0.15, 0.0), (86.2, 1.0)):
        A.key_value(cr, "influence", F(t), c)
    tl.location = up + Vector((0.035, 0.03, 0)); tl.keyframe_insert("location", frame=F(85.9))
    tr.location = lo + Vector((-0.035, 0.03, 0)); tr.keyframe_insert("location", frame=F(86.05))
    hold = dict(stop, spine_03=("rot", (5, 0, 0)), head=("rot", (6, 0, 0)), neck_01=("rot", (3, 0, 0)))
    SET.key_pose_keep_root(hy, F(86.2), SET.yawed(hold, fy), loc_end, q_face, hands={"r": (0.75, 0.7), "l": (0.75, 0.7)})
    breathin = dict(hold, clavicle_l=("rot", (0, 0, 6)), clavicle_r=("rot", (0, 0, -6)), spine_03=("rot", (1, 0, 0)),
                    head=("rot", (2, 0, 0)))
    SET.key_pose_keep_root(hy, F(86.85), SET.yawed(breathin, fy), loc_end, q_face, hands={"r": (0.8, 0.7), "l": (0.8, 0.7)})
    SET.key_pose_keep_root(hy, F(S.t1 + 0.5), SET.yawed(dict(breathin, spine_03=("rot", (2, 0, 0))), fy), loc_end, q_face,
                           hands={"r": (0.8, 0.7), "l": (0.8, 0.7)})
    A.breathe(hy, F(85.6), S.last, period=3.0, amp=0.8)
    print("QUAT FLIPS", SET.fix_quat_continuity(hy))
    # the wing rims are for the wing shots: here she must walk out of darkness
    env["wing_rim"].data.energy = 0.0
    env["hand_rim"].data.energy = 0.0
    # face: fear, eyes shut before the first note
    A.key_expression(hy, F(S.t0 - 0.5), "fear", 0.55, keys=["browInnerUp", "eyeWideLeft", "eyeWideRight", "mouthPressLeft", "mouthPressRight"])
    A.blinks(hy, S.first, F(85.6), seed=22)
    SET.eyes_passage(hy, S, closed_until=200.0, close_from=86.25)
    A.set_face(hy, {"eyeBlinkLeft": 0.0, "eyeBlinkRight": 0.0}, int(F(86.2)))
    # camera: house floor at the stage's front-right corner, behind the pianist; low ceiling in frame
    cam = Vector((2.62, -3.45, 1.42))
    aim = Vector((-0.62, 0.35, 1.5))
    S.camera(lens=35, loc=cam, target=aim, fstop=4.0, focus=(0.0, 0.0, 1.5))
    SET.catchlight("S22_Catch", cam, (0, -0.1, sz + 1.43), energy=6.0, size=0.4)
