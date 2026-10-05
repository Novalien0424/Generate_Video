"""S14 50.50-54.34  He knows her face now. Wide, 35 mm, low, from his corner at his seated eye level, static: up the
corridor to the stairs, Hsiao-yun hurries away across the balcony and up the stairs, right to left, the trash bag
in her hand, and is gone behind the wall. In the foreground, soft, Uncle Hai has turned on his stool and watches
the empty stairs, his hand on the recorder; at the end he lowers the lid."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U
import crowd


def build(S):
    aim = (U.HAI.x - 0.3, U.HAI.y - 0.3, 0.8)
    env = U.build(S, state="night", case=dict(U.CASE_A, lid=80.0, lamp_aim=aim))
    F = S.fi
    f0, f1 = S.first, S.last
    case = env["case"]; rec = case["rec"]
    rec["rec"].location.z = -0.006
    U.recorder_run(rec, f_on=1, f_off=None, f_end=f1 + 50, speed=2.2)

    # ---------------- Hai, turned on his stool toward the stairs, left hand on the recorder
    H = U.hai_night_a(S, rot=-62.0)
    hai = H["arm"]
    B = U.build_bandoneon()
    U.bando_in_case(B, case)
    base = U.HAI_SEAT
    def hp(t, extra):
        A.reset_pose(hai); p = dict(base); p.update(extra); A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand"))])
    hp(50.0, {"spine_02": ("rot", (4, 6, 0)), "spine_03": ("rot", (2, 4, 0)), "head": ("rot", (-4, 8, 0))})
    hp(51.4, {"spine_02": ("rot", (4, 2, 0)), "spine_03": ("rot", (2, 0, 0)), "head": ("rot", (-5, -2, 0))})
    hp(52.6, {"spine_02": ("rot", (3, -2, 0)), "spine_03": ("rot", (2, -3, 0)), "head": ("rot", (-4, -8, 0))})
    hp(53.5, {"spine_02": ("rot", (5, 2, 0)), "spine_03": ("rot", (3, 2, 0)), "head": ("rot", (-2, -6, 0))})
    hp(54.9, {"spine_02": ("rot", (8, 6, 0)), "spine_03": ("rot", (5, 4, 0)), "head": ("rot", (4, 2, 0))})
    tl, *_ = U.free_target(hai, "l", pole_offset=(0.4, 0.4, -0.4))
    tr, *_ = U.free_target(hai, "r", pole_offset=(0.4, 0.4, -0.4))
    rest = U.hai_rest_targets(hai)
    rtop = U.obj_center(rec["reels"][0]) + Vector((0.02, 0.0, 0.02))
    on_rec = U.world_hand(rtop + Vector((0.05, 0.06, 0.05)), (-0.5, -0.6, -0.6), (0, 0, -1))
    lid_edge = U.obj_point(case["lid"], (0.12, -0.2, -0.05), (0, -1, 0.3), (0, 0, 1))
    U.bake_track(tl, [(f0, F(53.2), on_rec), (F(53.6), f1, lid_edge)], f0, f1, step=2)
    U.bake_track(tr, [(f0, f1, rest["r"])], f0, f1, step=6)
    U.key_lid(case, f0, 80.0)
    U.key_lid(case, F(53.6), 80.0)
    U.key_lid(case, f1, 48.0)
    U.key_fingers(hai, f0, l="flat", r="rest")
    A.key_expression(hai, f0, {"browInnerUp": 0.3})
    A.key_expression(hai, f1, {"browInnerUp": 0.4, "mouthPressLeft": 0.2, "mouthPressRight": 0.2})
    A.blinks(hai, f0, f1, seed=14)

    # ---------------- Hsiao-yun hurries away (mocap walk, sped up), bag in her left hand
    hy = S.char("hy17", loc=(-0.9, 0.35, U.LZ), rot_deg=0)
    A.mocap(hy, "82_08", 1, src_from_s=9.4, src_dur_s=4.2, place=(-0.95, 0.3), heading_deg=-46)
    U.retime_action(hy, 1, 1.45)
    A.key_expression(hy, 1, {"mouthPressLeft": 0.5, "mouthPressRight": 0.5, "browInnerUp": 0.5})
    bag = U.build_trash_bag("BAG", (0, 0, 0))
    U.hang_from_hand(bag, hy, "l", 1, drop=0.34)

    # ---------------- the commuter who came down: down the lower flight and along the corridor toward us
    pool = crowd.append(["crowd_walk_1"])
    path = [(50.0, (-3.2, -1.25, U.LZ)), (50.55, (-2.55, -1.25, U.LZ)), (52.4, (0.15, -1.3, 0.0)),
            (54.9, (3.4, -1.35, 0.0))]
    U.commuter(pool, "COMMUTER", "crowd_walk_1", path, 90.0, F, bob=0.015)

    # ---------------- camera: his corner, low, looking up the corridor to the stairs; Hai soft in FG
    cam = (U.HAI.x + 1.08, U.HAI.y + 0.42, 1.12)
    S.camera(lens=35, loc=cam, target=(-3.0, -1.2, 2.05), fstop=2.8, focus=(-1.5, 0.0, 2.2))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=(cam[0], cam[1] + 0.003, cam[2]))
