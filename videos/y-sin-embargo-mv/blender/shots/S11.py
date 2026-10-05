"""S11 42.63-45.12  Proof is being made. Medium close, 85 mm, slow push in, from behind his right shoulder at his
seated eye level: Uncle Hai's hands stop on the lid mid-close (the surge, 42.63). He lifts his head and turns it
toward the corridor, listening (her voice off-screen). Unhurried, his right hand goes into the case and presses the
red REC button of the old cassette recorder; the reels begin to turn; a tiny red light. Inside the lid, taped: the
faded postcard of a grand theatre."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U


def build(S):
    aim = (U.HAI.x + 0.15, U.HAI.y - 0.5, 0.75)
    env = U.build(S, state="night", rain=False, case=dict(U.CASE_A, lid=96.0, lamp_aim=aim))
    F = S.fi
    f0, f1 = S.first, S.last
    case = env["case"]; rec = case["rec"]
    H = U.hai_night_a(S)
    hai = H["arm"]
    B = U.build_bandoneon()
    U.bando_in_case(B, case)

    # lid: being closed, stops on the surge
    U.key_lid(case, f0, 97.0)
    U.key_lid(case, F(42.63), 80.0)
    U.key_lid(case, F(42.75), 79.5)
    U.key_lid(case, f1, 79.5)
    A.set_interp(case["lid"], "BEZIER", "EASE_OUT")

    # recorder: REC pressed on 44.35, reels turn, red light
    f_rec = F(44.35)
    U.press(rec["rec"], f_rec, depth=0.006, hold=200)
    U.recorder_run(rec, f_on=f_rec + 2, f_off=None, f_end=f1 + 50, speed=2.2)

    # body: bent to the lid, then the head lifts and turns toward the corridor (listening)
    base = U.HAI_SEAT
    def hp(t, extra):
        A.reset_pose(hai); p = dict(base); p.update(extra); A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand"))])
    bent = {"spine_01": ("rot", (6, 0, 0)), "spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (9, 0, 0)),
            "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (18, 0, 0))}
    hp(42.05, bent)
    hp(42.63, dict(bent, head=("rot", (17, 0, 0))))
    hp(42.95, dict(bent, spine_03=("rot", (6, 0, 0)), neck_01=("rot", (4, 0, 0)), head=("rot", (2, -18, 0))))
    hp(43.45, dict(bent, spine_02=("rot", (9, -6, 0)), spine_03=("rot", (4, -6, 0)), neck_01=("rot", (0, 0, 0)),
                   head=("rot", (-4, -34, 2))))
    hp(44.10, dict(bent, spine_02=("rot", (10, -5, 0)), spine_03=("rot", (5, -5, 0)), neck_01=("rot", (1, 0, 0)),
                   head=("rot", (-3, -36, 2))))
    hp(44.60, dict(bent, spine_02=("rot", (11, -4, 0)), spine_03=("rot", (6, -4, 0)), neck_01=("rot", (2, 0, 0)),
                   head=("rot", (-2, -35, 1))))
    hp(45.70, dict(bent, spine_02=("rot", (11, -4, 0)), spine_03=("rot", (6, -4, 0)), neck_01=("rot", (2, 0, 0)),
                   head=("rot", (-3, -37, 1))))
    A.key_expression(hai, f0, {"eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4})
    A.key_expression(hai, F(42.9), {"browInnerUp": 0.3, "eyeWideLeft": 0.15, "eyeWideRight": 0.15})
    A.key_expression(hai, F(43.6), {"browInnerUp": 0.4, "eyeLookOutRight": 0.2, "eyeLookInLeft": 0.2})
    A.key_expression(hai, f1, {"browInnerUp": 0.35, "eyeLookOutRight": 0.25, "eyeLookInLeft": 0.25,
                               "mouthSmileLeft": 0.06, "mouthSmileRight": 0.06})
    A.blinks(hai, F(43.0), f1, seed=11, every=(2.0, 3.0))

    # hands: on the lid edge (both), then the right hand to the REC button
    tl, *_ = U.free_target(hai, "l", pole_offset=(0.4, 0.4, -0.4))
    tr, *_ = U.free_target(hai, "r", pole_offset=(0.4, 0.4, -0.4))
    lid = case["lid"]
    on_lid_l = U.obj_point(lid, (-0.2, -0.2, -0.05), (0, -1, 0.3), (0, 0, 1))
    on_lid_r = U.obj_point(lid, (0.2, -0.2, -0.05), (0, -1, 0.3), (0, 0, 1))
    # (lid local +X is the case's long axis; Hai faces local +Y side... his left/right map to lid -X/+X)
    btn = U.obj_center(rec["rec"]) + Vector((0, 0, 0.008))
    toward = (Vector((U.HAI.x, U.HAI.y, btn.z)) - btn).normalized()
    hover = U.world_hand(btn + toward * 0.08 + Vector((0, 0, 0.1)), (btn - (btn + toward * 0.08 + Vector((0, 0, 0.1)))), (0, 0, -1))
    down = U.world_hand(btn + toward * 0.075 + Vector((0, 0, 0.075)), (btn - (btn + toward * 0.075 + Vector((0, 0, 0.075)))), (0, 0, -1))
    U.bake_track(tl, [(f0, f1, on_lid_l)], f0, f1, step=2)
    U.bake_track(tr, [(f0, F(43.45), on_lid_r), (F(44.15), F(44.25), hover), (F(44.35), F(44.45), down),
                      (F(44.75), f1, hover)], f0, f1)
    U.key_fingers(hai, f0, l="grip", r="grip")
    U.key_fingers(hai, F(43.5), r="grip")
    U.key_fingers(hai, F(43.9), r="point")

    # light: catch for his eye as he turns toward us
    head = C.bone_world(hai, "head")
    cl = C.area_light("CATCH_hai", (head.x - 1.5, head.y + 0.4, head.z + 0.25), (head.x, head.y, head.z + 0.06), 2.5,
                      "#ffd9b0", 0.3)
    cl.data.volume_factor = 0.0

    # camera: behind his right shoulder, his seated eye level, slow push in (<= 1.3x)
    tgt = Vector((U.HAI.x + 0.12, U.HAI.y - 0.42, 0.82))
    d = Vector((-0.94, 0.34, 0.0)).normalized()
    tgt0 = Vector((U.HAI.x + 0.05, U.HAI.y - 0.32, 0.86))
    tgt1 = Vector((U.HAI.x + 0.05, U.HAI.y - 0.34, 0.86))
    c0 = tgt0 + d * 3.45 + Vector((0, 0, 0.42))
    c1 = tgt1 + d * 2.75 + Vector((0, 0, 0.36))
    S.camera(lens=85, loc=c0, target=tgt0, fstop=5.0, focus=(head.x, head.y - 0.1, head.z - 0.2))
    S.cam_key(S.t0 - 0.5, loc=c0, target=tgt0)
    S.cam_key(S.t1 + 0.5, loc=c1, target=tgt1)
