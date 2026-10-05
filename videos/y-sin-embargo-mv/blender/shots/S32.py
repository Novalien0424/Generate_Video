"""S32 127.73-132.00  She answers the call by her own act. Wide, 35 mm, following behind her at a distance, slow
dolly: she stands, goes down the lower flight and into the corridor toward the sound, drifting left to right
toward his side; at the vanishing point the amber pool, the old man's silhouette on his stool, the recorder's red
light on the open case. Her walk gets surer."""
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
    H = U.hai_load(S, rot_deg=-90)
    H["scar"].hide_render = True
    A.apply_pose(H["arm"], dict(U.HAI_SEAT, head=("rot", (14, 0, 0)), neck_01=("rot", (8, 0, 0))))
    A.key_pose(H["arm"], f0)
    B = U.build_bandoneon(); U.bando_in_case(B, env["case"])

    hy, legs = U.hy_seated_on_edge(S, F)
    y0 = U.SIT_EDGE.y
    # ---- stand up (feet planted on step 6): body rises forward over the feet
    seat_loc = hy.location.copy()
    A.key_pose(hy, F(127.05))
    U.key_loc(hy, F(127.05), seat_loc)
    feet = {s: U.lower_flight_foot(6, s, y0, back=0.16) for s in ("l", "r")}
    stand_z = feet["l"].z - 0.062
    U.key_loc(hy, F(127.45), Vector((seat_loc.x + 0.2, y0, seat_loc.z + 0.12)))
    U.key_loc(hy, F(127.95), Vector((feet["l"].x, y0, stand_z - 0.03)))
    rise = {"spine_01": ("rot", (22, 0, 0)), "spine_02": ("rot", (14, 0, 0)), "spine_03": ("rot", (8, 0, 0)),
            "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (0, 0, 0)),
            "upperarm_l": ("dir", (0.2, -0.3, -1)), "lowerarm_l": ("dir", (0.05, -0.35, -1)),
            "upperarm_r": ("dir", (-0.2, -0.3, -1)), "lowerarm_r": ("dir", (-0.05, -0.35, -1))}
    U.key_shape(hy, F(127.45), rise, hands={"l": 0.35, "r": 0.35})
    walk_base = {"spine_01": ("rot", (3, 0, 0)), "spine_02": ("rot", (3, 0, 0)), "spine_03": ("rot", (2, 0, 0)),
                 "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (10, 0, 0))}

    # ---- the descent: one foot per step, then the corridor floor; drifting toward his side (-Y)
    plan = [("l", feet["l"]), ("r", feet["r"])]
    side = "r"
    yc = y0
    for i in range(5, -1, -1):
        yc -= 0.03
        plan.append((side, U.lower_flight_foot(i, side, yc, back=0.15)))
        side = "l" if side == "r" else "r"
    x = 0.25
    for k in range(4):
        yc -= 0.05
        x += 0.62
        plan.append((side, U.floor_foot(x, side, yc)))
        side = "l" if side == "r" else "r"
    durs = [0.56, 0.5, 0.47, 0.45, 0.44, 0.43, 0.45, 0.5, 0.52, 0.53]
    legs, f_end = U.walk_plan(hy, plan, F(128.0), durs, pelvis_drop=0.04, lift=0.07, keep_feet=legs)
    # upper body over the walk: looking down at the steps, then up the corridor; arm swing on the steps
    t = 128.0
    for k, d in enumerate(durs):
        sw = 1 if k % 2 == 0 else -1
        on_stairs = k < 6
        pose = dict(walk_base)
        pose["head"] = ("rot", (16 if on_stairs else -2, 0, 0))
        pose["neck_01"] = ("rot", (10 if on_stairs else 2, 0, 0))
        pose["upperarm_l"] = ("dir", (0.18, 0.18 * sw, -1)); pose["lowerarm_l"] = ("dir", (0.08, -0.2 + 0.1 * sw, -1))
        pose["upperarm_r"] = ("dir", (-0.18, -0.18 * sw, -1)); pose["lowerarm_r"] = ("dir", (-0.08, -0.2 - 0.1 * sw, -1))
        U.key_shape(hy, F(t + d * 0.5), pose, hands={"l": 0.35, "r": 0.35})
        t += d
    U.key_shape(hy, F(t + 0.4), dict(walk_base, head=("rot", (-3, 0, 0)), neck_01=("rot", (2, 0, 0))),
                hands={"l": 0.35, "r": 0.35})
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")
    A.key_expression(hy, f0, {"browInnerUp": 0.6})
    A.key_expression(hy, f1, {"browInnerUp": 0.5})

    # camera: behind her at a distance, her eye level, slow dolly following (<= 0.25 frame-widths/s)
    c0 = Vector((-7.2, -0.62, 3.05)); c1 = Vector((-4.1, -0.95, 2.1))
    t0 = Vector((14.0, -1.05, 1.45)); t1 = Vector((16.0, -1.15, 0.95))
    S.camera(lens=35, loc=c0, target=t0, fstop=5.6, focus=(U.SIT_EDGE.x + 1.5, y0, 2.0))
    S.cam_key(S.t0 - 0.5, loc=c0, target=t0)
    S.cam_key(S.t1 + 0.5, loc=c1, target=t1)
