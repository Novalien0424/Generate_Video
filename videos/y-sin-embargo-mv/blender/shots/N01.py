"""N01 118.00-119.75 livehouse (revision 2). HARD CUT on 118.00: flat greenish work lights snap on. Top-down from
the fly bar, 28 mm, static: she is small and off-centre inside the dead white circle; her left hand lets go of
the mic stand and she RUNS out of the circle right to left toward the wing (CMU 104_10 jog). The pianist and the
cellist glance up; the host drifts in from the house toward the mic. The empty circle is left in the frame.
RHYME D (answered by N23's gold circle): camera directly overhead, see TOPDOWN below."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import livehouse as SET

# RHYME D: directly overhead the stage, 28 mm, screen up = upstage (+Y), screen right = +X (her goal side).
# The centre mark sits right of centre and in the upper third; the house edge runs along the bottom.
TOPDOWN = {"loc": (-0.55, -0.70, 5.45), "aim": (-0.55, -0.69, 0.30), "lens": 28}


def build(S):
    env = SET.build(S, state="work")
    sz = SET.STAGE_Z
    F = S.f
    stand = SET.mic(S, env["col"])
    spot = env["spot"]
    spot.data.spot_size = math.radians(13.0)
    spot.data.energy = 1500.0          # the dead circle must read white against the work-lit floor
    C.look_at(spot, Vector((0.0, 0.05, sz + 0.05)))
    # fly-bar camera above the low ceiling: ceiling, services and fixtures hidden from this camera only
    for o in env["col"].all_objects:
        if o.name.startswith(("LH_Ceiling", "LH_Pipe", "LH_Duct", "LH_RoundDuct", "LH_Tray", "LH_WorkFix", "LH_WorkTube",
                              "LH_StringWire", "LH_Bulb", "LH_Spot", "LH_ExitBox", "BK_CorrCeil", "BK_Soffit",
                              "BK_TopCeil", "BK_DoorWallTop", "BK_Wall", "LH_Drape")) and o.type in ("MESH", "CURVE"):
            o.visible_camera = False
    # her: the jog first (it fixes the armature's frame), then the pre-run poses in that frame
    hy = S.char(SET.HER, loc=(0, 0, sz), rot_deg=0)
    t_run = 118.52
    f0, f1 = A.mocap(hy, "104_10__jogstop__120fps", int(round(F(t_run))), src_from_s=0.0, src_dur_s=1.95,
                     place=(-0.32, 0.06), heading_deg=-90)
    z_obj = math.degrees(hy.rotation_euler.z)
    phi_run = SET.facing_yaw_armature(hy, f0)
    loc_run, rot_run, p_run = SET.pelvis_state(hy, f0)
    face_house = -z_obj
    while face_house - phi_run > 180: face_house -= 360
    while face_house - phi_run < -180: face_house += 360
    hip_z = SET.HER_MARK.z + 0.83
    P_mark = Vector((SET.HER_MARK.x, SET.HER_MARK.y, hip_z))
    base = SET.her_pose((16, 0, 0), (7, 0, 0), 10, 9, "fist")
    base.pop("upperarm_l"); base.pop("lowerarm_l")
    stand_l = {"upperarm_l": ("dir", (0.1, -0.6, -0.8)), "lowerarm_l": ("dir", (-0.4, -0.8, 0.35))}
    def key(t, pose, P, yaw, hands=None):
        SET.key_pose_keep_root(hy, F(t), SET.yawed(pose, yaw), SET.pelvis_loc_for_world(hy, P),
                               SET.pelvis_yaw_quat(hy, yaw), hands=hands or {"r": (1.0, 0.85), "l": (0.6, 0.4)})
    key(S.t0 - 0.5, dict(base, **stand_l), P_mark, face_house)
    key(118.08, dict(base, **stand_l), P_mark, face_house)
    # the let-go: the hand drops off the stand, the head comes up, the body turns to her right (the wing)
    drop = dict(base, upperarm_l=("dir", (0.18, 0.05, -1)), lowerarm_l=("dir", (0.1, -0.2, -1)), head=("rot", (4, 0, 0)))
    key(118.3, drop, P_mark, face_house, {"r": (1.0, 0.85), "l": (0.3, 0.1)})
    lean = dict(drop, spine_02=("rot", (10, 0, 0)), spine_03=("rot", (8, 0, 0)),
                thigh_r=("dir", (-0.05, -0.35, -1)), calf_r=("dir", (-0.02, 0.15, -1)))
    key(118.42, lean, P_mark.lerp(Vector((p_run.x, p_run.y, hip_z)), 0.35), (face_house + phi_run) / 2,
        {"r": (0.9, 0.7), "l": (0.4, 0.2)})
    up, lo = SET.grip_points(stand)
    tl, cl, crl, pl = A.ik_target(hy, "l")
    tl.location = up + Vector((0.035, 0.03, 0))
    A.key_value(cl, "influence", F(S.t0 - 0.5), 1.0)
    A.key_value(cl, "influence", F(118.1), 1.0)
    A.key_value(cl, "influence", F(118.28), 0.0)
    SET.fix_quat_continuity(hy)
    # the stand rocks once as her hand lets go (small, deterministic)
    stand.rotation_mode = "XYZ"
    for t, ax in ((118.1, 0.0), (118.3, 2.2), (118.55, -1.4), (118.85, 0.6), (119.2, 0.0)):
        stand.rotation_euler = (math.radians(ax), 0, math.radians(180))
        stand.keyframe_insert("rotation_euler", frame=F(t))
    A.set_interp(stand, "BEZIER", "EASE_IN_OUT")
    # the musicians glance up toward her as she runs (static silhouettes: a small turn of the whole figure)
    for nm, d in (("pianist", 14.0), ("cellist", -12.0)):
        o = env.get(nm)
        if o is None:
            continue
        r0 = o.rotation_euler.z
        o.animation_data_clear()
        for t, v in ((118.3, 0.0), (118.75, d), (119.6, d)):
            o.rotation_euler.z = r0 + math.radians(v)
            o.keyframe_insert("rotation_euler", frame=F(t))
        A.set_interp(o, "BEZIER", "EASE_IN_OUT")
    # the host walks in from the house toward the stage edge, not looking at her
    host = SET.extra_human("Host", "host", (0, 0, 0), 0.0)
    A.mocap(host, "82_08", int(round(F(118.2))), src_from_s=8.75, src_dur_s=2.6, place=(-1.55, -3.05), heading_deg=146)
    # camera: RHYME D top-down, static
    S.camera(lens=TOPDOWN["lens"], loc=TOPDOWN["loc"], target=TOPDOWN["aim"], fstop=8.0, focus=(0, 0, 0.5))
    print("N01 run start", round(p_run.x, 2), round(p_run.y, 2), "frames", f0, f1)
