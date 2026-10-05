"""S13 48.04-50.50  Caught. Medium, 50 mm, three-quarter from the upper flight, slightly high: a commuter's dark
silhouette comes down the stairs behind her as a foreground wipe (right to left). On its passing she turns her head
toward the stairs, her hand slaps flat to her sternum and her mouth shuts as the phrase ends (50.50); she reaches
for the trash bag."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U
import crowd

HY_AT = (-0.42, 0.72)


def build(S):
    env = U.build(S, state="night", corner=True, case=dict(U.CASE_A, lid=80.0))
    F = S.fi
    f0, f1 = S.first, S.last
    hy = S.char("hy17", loc=(HY_AT[0], HY_AT[1], U.LZ), rot_deg=90)
    keys = [(47.5, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-3, 0, 0)), "spine_03": ("rot", (-4, 0, 0)),
                    "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-10, 0, 2))}),
            (49.70, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-3, 0, 0)), "spine_03": ("rot", (-4, 0, 0)),
                     "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-9, 0, 2))}),
            # the turn: head toward the stairs behind her right shoulder, shoulders hunch
            (50.05, {"spine_01": ("rot", (2, 0, 0)), "spine_02": ("rot", (4, -10, 0)), "spine_03": ("rot", (6, -12, 0)),
                     "neck_01": ("rot", (4, -15, 0)), "head": ("rot", (6, -38, 0)),
                     "clavicle_r": ("rot", (0, 0, 6)), "clavicle_l": ("rot", (0, 0, -6))}),
            (50.45, {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", (8, -12, 0)), "spine_03": ("rot", (8, -14, 0)),
                     "neck_01": ("rot", (6, -16, 0)), "head": ("rot", (10, -40, 0))}),
            # turning to her left and dipping for the bag
            (50.95, {"spine_01": ("rot", (18, 14, 6)), "spine_02": ("rot", (16, 12, 6)), "spine_03": ("rot", (10, 8, 0)),
                     "neck_01": ("rot", (8, 0, 0)), "head": ("rot", (14, 8, 0))})]
    ik = U.hy_balcony_pose(hy, S, F, keys, stern=False)
    tl, conl, crl = ik["rail"]
    bag = U.build_trash_bag("BAG", (HY_AT[0] - 0.12, HY_AT[1] + 0.33, U.LZ))
    # left hand: off the rail and down to the bag's knot (in the tail handle)
    knot = bag.location + Vector((0, 0, 0.37))
    rail_m = tl.matrix_world.copy()
    grab = U.world_hand(knot + Vector((0.0, 0.0, 0.06)), (0, 0.2, -1), (1, 0, 0))
    tl.rotation_mode = "QUATERNION"
    U.bake_track(tl, [(f0, F(50.45), rail_m), (F(50.98), f1, grab)], f0, f1, step=1)
    # right hand: hovering (from S12), slaps flat to the sternum on the pass
    tr, *_ = U.free_target(hy, "r", pole_offset=(0.1, 0.5, -0.5))
    pressed = U.bone_point(hy, "spine_03", (-0.045, -0.105, 0.115), fingers_char=(0.55, -0.1, 0.85), palm_char=(0, 1, 0))
    hover = U.bone_point(hy, "spine_03", (-0.06, -0.16, 0.1), fingers_char=(0.45, -0.35, 0.8), palm_char=(0.1, 0.9, 0.3))
    U.bake_track(tr, [(f0, F(49.85), hover), (F(50.0), f1, pressed)], f0, f1, step=1)
    U.key_fingers(hy, f0, r="loose")
    U.key_fingers(hy, F(49.85), r="loose")
    U.key_fingers(hy, F(49.98), r="flat")
    # voice: soft singing to the end of the phrase; eyes open on the pass; mouth pressed shut after
    A.sing(hy, S, S.t0 - 0.5, 50.45, mode="soft", eyes_closed=False)
    A.set_face(hy, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, f0)
    A.set_face(hy, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, F(49.70))
    A.set_face(hy, {"eyeBlinkLeft": 0.0, "eyeBlinkRight": 0.0, "eyeWideLeft": 0.35, "eyeWideRight": 0.35,
                    "browInnerUp": 0.7}, F(49.90))
    A.set_face(hy, {"jawOpen": 0.0, "mouthPressLeft": 0.55, "mouthPressRight": 0.55, "mouthRollLower": 0.3,
                    "mouthClose": 0.1, "eyeWideLeft": 0.2, "eyeWideRight": 0.2, "browInnerUp": 0.6}, F(50.55))
    A.set_face(hy, {"jawOpen": 0.0, "mouthPressLeft": 0.55, "mouthPressRight": 0.55, "mouthRollLower": 0.3,
                    "mouthClose": 0.1, "eyeWideLeft": 0.1, "eyeWideRight": 0.1, "browInnerUp": 0.55}, f1)

    # the commuter: down the upper flight toward the landing, passing right in front of the lens (R -> L)
    pool = crowd.append(["crowd_walk_1", "crowd_walk_3"])
    xs = -3.2
    path = []
    for t, y in ((48.3, -5.9), (48.85, -4.75), (49.4, -3.6), (49.75, -2.85), (50.15, -2.05), (50.6, -1.2), (51.0, -0.95)):
        path.append((t, (xs, y, U.upper_flight_z(y))))
    U.commuter(pool, "COMMUTER", "crowd_walk_1", path, 180.0, F, bob=0.015)

    # light: catch for her face as she turns toward us
    head = C.bone_world(hy, "head")
    eye = C.area_light("CATCH_hy", (head.x - 1.2, head.y - 1.2, head.z + 0.2), (head.x, head.y, head.z + 0.08), 2.0,
                       "#e8f4ff", 0.2)
    eye.data.volume_factor = 0.0

    # camera: on the upper flight, 3/4 from behind her right, slightly high
    cam = Vector((-4.45, -3.15, U.upper_flight_z(-3.15) + 1.62))
    tgt = Vector((HY_AT[0] - 0.05, HY_AT[1] - 0.05, U.LZ + 1.0))
    S.camera(lens=50, loc=cam, target=tgt, fstop=2.8, focus=(head.x, head.y, head.z))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.003, 0.002, 0)))
