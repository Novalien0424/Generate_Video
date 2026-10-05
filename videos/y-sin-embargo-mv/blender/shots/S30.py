"""S30 118.00-122.83 livehouse. HARD CUT on 118.00: flat greenish work lights snap on. Top-down from the fly bar,
28 mm: she is small, low, off-centre inside the dead white circle; the host moves toward the mic; she steps BACK
out of the circle, turns and walks off right to left into the wing, leaving the empty circle. Static, then an
almost imperceptible pull-back (<= 1.1x)."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import livehouse as SET


def build(S):
    env = SET.build(S, state="work")
    sz = SET.STAGE_Z
    F = S.f
    stand = SET.mic(S, env["col"])
    SET.jacket_on_crate(env)
    spot = env["spot"]
    spot.data.spot_size = math.radians(13.0)
    C.look_at(spot, Vector((0.0, 0.05, sz + 0.05)))
    # fly-bar camera: above the low ceiling, which (with the pipes over the stage) is hidden from this camera only
    for o in env["col"].all_objects:
        n = o.name
        if n.startswith(("LH_Ceiling", "LH_Pipe", "LH_Duct", "LH_RoundDuct", "LH_Tray", "LH_WorkFix", "LH_WorkTube",
                         "LH_StringWire", "LH_Bulb", "LH_Spot", "LH_ExitBox")) and o.type in ("MESH", "CURVE"):
            o.visible_camera = False
    # her: mocap walk to the wing from 120.3 (CMU 82_08), placed first so the pre-walk poses use its frame
    hy = S.char("hy17", loc=(0, 0, sz), rot_deg=0)
    f0, f1 = A.mocap(hy, "82_08", int(round(F(120.35))), src_from_s=8.75, src_dur_s=3.0, place=(0.0, 0.5), heading_deg=-90)
    z_obj = math.degrees(hy.rotation_euler.z)
    phi_walk = SET.facing_yaw_armature(hy, f0)
    loc_walk, rot_walk, p_walk = SET.pelvis_state(hy, f0)
    face_house = -z_obj
    while face_house - phi_walk > 180: face_house -= 360
    while face_house - phi_walk < -180: face_house += 360
    print("S30 yaw z_obj", round(z_obj, 1), "walk", round(phi_walk, 1), "house", round(face_house, 1))
    hip_z = p_walk.z
    base = SET.her_pose((16, 0, 0), (7, 0, 0), 10, 9, "fist")
    base.pop("upperarm_l"); base.pop("lowerarm_l")
    stand_l = {"upperarm_l": ("dir", (0.1, -0.6, -0.8)), "lowerarm_l": ("dir", (-0.4, -0.8, 0.35))}
    hang_l = dict(SET.ARM_HANG_L)
    q_house = SET.pelvis_yaw_quat(hy, face_house)
    P_mark = Vector((SET.HER_MARK.x, SET.HER_MARK.y, hip_z))
    P_back = Vector((0.0, 0.5, hip_z))
    def key(t, pose, P, yaw, hands=None):
        SET.key_pose_keep_root(hy, F(t), SET.yawed(pose, yaw), SET.pelvis_loc_for_world(hy, P),
                               SET.pelvis_yaw_quat(hy, yaw), hands=hands or {"r": (1.0, 0.85), "l": (0.6, 0.4)})
    key(S.t0 - 0.5, dict(base, **stand_l), P_mark, face_house)
    key(118.35, dict(base, **stand_l), P_mark, face_house)
    key(118.85, dict(base, **hang_l, head=("rot", (12, 0, 0))), P_mark, face_house, {"r": (1.0, 0.85), "l": (0.3, 0.1)})
    # the left hand lets go of the stand
    up, lo = SET.grip_points(stand)
    tl, cl, crl, pl = A.ik_target(hy, "l")
    tl.location = up + Vector((0.035, 0.03, 0))
    A.key_value(cl, "influence", F(S.t0 - 0.5), 1.0)
    A.key_value(cl, "influence", F(118.4), 1.0)
    A.key_value(cl, "influence", F(118.85), 0.0)
    # two small steps back, out of the circle
    backA = dict(base, **hang_l, thigh_r=("dir", (-0.06, 0.3, -1)), calf_r=("dir", (-0.03, 0.45, -1)), head=("rot", (10, 0, 0)))
    backB = dict(base, **hang_l, thigh_l=("dir", (0.06, 0.3, -1)), calf_l=("dir", (0.03, 0.45, -1)), head=("rot", (8, 0, 0)))
    key(119.2, backA, P_mark.lerp(P_back, 0.45), face_house, {"r": (0.9, 0.7), "l": (0.3, 0.1)})
    key(119.6, backB, P_mark.lerp(P_back, 0.9), face_house, {"r": (0.8, 0.6), "l": (0.3, 0.1)})
    stand2 = dict(base, **hang_l, head=("rot", (8, 0, 0)))
    key(119.9, stand2, P_back, face_house, {"r": (0.7, 0.5), "l": (0.3, 0.1)})
    # turn right toward the wing, into the walk's first frame
    key(120.25, stand2, P_back, (face_house + phi_walk) / 2, {"r": (0.6, 0.4), "l": (0.3, 0.1)})
    print("QUAT FLIPS", SET.fix_quat_continuity(hy))
    # the host walks in from the house toward the stage edge (mic), not looking at her
    host = SET.extra_human("Host", "host", (0, 0, 0), 0.0)
    A.mocap(host, "82_08", int(round(F(119.3))), src_from_s=8.75, src_dur_s=3.0, place=(-1.75, -3.85), heading_deg=146)
    # camera: high over the stage looking almost straight down, the house edge at the bottom
    c0 = Vector((-0.45, -1.45, 4.3))
    tgt = Vector((-0.45, -0.25, 0.3))
    S.camera(lens=28, loc=c0, target=tgt, fstop=8.0, focus=(0, 0, 0.5))
    S.cam_key(119.8, loc=c0, target=tgt)
    S.cam_key(S.t1 + 0.5, loc=c0 + (c0 - tgt).normalized() * 0.32, target=tgt)
    S.cam_key(S.t0 - 0.5, loc=c0, target=tgt)
