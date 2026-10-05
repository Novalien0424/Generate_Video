"""N05 132.00-135.81  Being seen. Over-the-shoulder two-shot from behind her, low, 50 mm, her kneeling eye level,
static: she kneels on the wet pavement; in front of her the postcard face-up in a puddle (the theatre) and the
recorder on its side. Uncle Hai crouches to her eye level, picks up the recorder, taps it once (133.44), then taps
two fingers twice on his own sternum (133.91, 134.40): that was you; it is in here. The streetlamp's amber takes
her face for the first time. Eyelines locked."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import hai_kit as HK
import crowd


def listeners(env, n=6, seed=4):
    st = env.get("street")
    if st is not None:
        return st.corner_listeners(None, n=n, seed=seed)
    import crowd
    pool = crowd.append(["crowd_stand_0", "crowd_stand_1", "crowd_stand_2", "crowd_stand_3"])
    G = env["ground_z"]; h = env["hai"]
    out = []
    for i, (dx, dy, r) in enumerate([(3.3, 1.9, 135), (4.0, -1.0, 95), (2.7, -2.9, 60), (4.7, 0.6, 110), (1.8, 2.8, 165)][:n]):
        o, u = HK.listener(pool, f"crowd_stand_{i % 4}", f"LISTEN{i}", (h.x + dx, h.y + dy, G), r + 90, seed=seed + i)
        out.append(o)
    return out


def build(S):
    env = HK.corner_env(S, "night")
    F = S.fi
    f0, f1 = S.first, S.last
    G = env["ground_z"]
    P = HK.corner_after_collision(env, card_offset=(0.16, 0.14))
    listeners(env)
    rec = P["rec"]

    # ---------------- Uncle Hai: crouches to her level, the bandoneon hanging closed at his belly
    HK.darken_crowd()
    H = HK.hai_load(S, rot_deg=env["hai_rot"], loc=env["hai"], seated=False)
    hai = H["arm"]
    HK.wet_look(hai, 0.6)
    HK.scarf_state(H, loose=False)
    B = HK.build_bandoneon()
    HK.bando_strap(B, hai, down=0.3, fwd=0.2, L=0.09)
    legs = HK.plant_feet(hai, spread_knees=0.35)
    p0 = hai.location.copy()
    fwd = HK.char_dir(hai, (0, -1, 0))
    HK.key_loc(hai, F(131.4), p0)
    HK.key_loc(hai, F(132.0), p0)
    HK.key_loc(hai, F(132.6), p0 + Vector((0, 0, -0.5)) - fwd * 0.06)
    HK.key_loc(hai, F(136.4), p0 + Vector((0, 0, -0.51)) - fwd * 0.05)
    A.set_interp(hai, "BEZIER", "EASE_IN_OUT")
    def hp(t, extra):
        A.reset_pose(hai); p = dict(HK.HAI_CROUCH, spine_01=("rot", (10, 0, 0)), spine_02=("rot", (5, 0, 0)), spine_03=("rot", (3, 0, 0)))
        p.update(extra); A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball"))])
    A.reset_pose(hai); A.apply_pose(hai, dict(HK.HAI_STAND, spine_02=("rot", (10, 0, 0)), neck_01=("rot", (14, 0, 0)), head=("rot", (16, 0, 0))))
    A.key_pose(hai, F(131.4), bones=["spine_01", "spine_02", "spine_03", "neck_01", "head"])
    hp(132.6, {"head": ("rot", (6, 0, 0)), "neck_01": ("rot", (2, 0, 0))})
    hp(133.0, {"spine_02": ("rot", (14, 0, 4)), "head": ("rot", (14, 4, 0))})                 # picks up the recorder
    hp(133.5, {"spine_02": ("rot", (6, 0, 0)), "head": ("rot", (8, -4, 0)), "neck_01": ("rot", (0, 0, 0))})
    hp(133.9, {"spine_02": ("rot", (4, 0, 0)), "neck_01": ("rot", (-6, 0, 0)), "head": ("rot", (-8, 0, 0))})   # eyes on hers
    hp(134.9, {"spine_02": ("rot", (4, 0, 0)), "neck_01": ("rot", (-6, 0, 0)), "head": ("rot", (-9, 2, -2))})
    hp(136.3, {"spine_02": ("rot", (5, 0, 0)), "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-8, 2, -3))})
    # instrument: closed, hanging; settles as he crouches
    HK.bando_pose(B, F(131.4), L=0.09, tilt=0, lift=0.0, push=0.02)
    HK.bando_pose(B, F(132.6), L=0.09, tilt=0, lift=0.06, push=0.06)
    HK.bando_pose(B, F(136.3), L=0.09, tilt=0, lift=0.06, push=0.06)

    # hands: right -> recorder (ground) -> holds it out to her; left -> taps the recorder, then two taps on his sternum
    recm = rec["root"]
    S.sc.frame_set(f0)
    rp = recm.matrix_world.translation.copy()
    grab = HK.world_hand(rp + Vector((0.07, 0.0, 0.1)), (-0.6, 0.0, -0.8), (0, 0, -1))
    def offer(frame):
        bpy.context.view_layer.update()
        sp = C.bone_world(hai, "spine_03")
        return HK.world_hand(sp + fwd * 0.34 + Vector((0, 0.12, -0.18)), fwd * 0.8 + Vector((0, 0, 0.2)), Vector((0, 0, 1)) - fwd * 0.3)
    tr, *_ = HK.free_target(hai, "r", pole_offset=(0.5, 0.4, -0.5))
    tl, *_ = HK.free_target(hai, "l", pole_offset=(0.5, 0.4, -0.5))
    HK.bake_track(tr, [(f0, F(132.2), B["r_anchor"]), (F(132.85), F(132.98), grab), (F(133.3), f1, offer)], f0, f1)
    # recorder rides his right hand from the grab
    def rec_in_hand(frame):
        bpy.context.view_layer.update()
        Mh = hai.matrix_world @ hai.pose.bones["hand_r"].matrix
        R = Mh.to_3x3().normalized()
        loc = Mh.translation + R.col[1] * 0.075 + R.col[2] * 0.045
        Mr = (R @ Matrix.Rotation(math.radians(90), 3, "X")).to_4x4()
        Mr.translation = loc
        return Mr
    rest_rec = recm.matrix_world.copy()
    HK.bake_track(recm, [(f0, F(132.98), rest_rec), (F(133.0), f1, rec_in_hand)], f0, f1)
    for fc in A._fcurves(recm.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    # left: hover over the recorder, tap once on 133.44, then the sternum taps
    def rec_top(frame, up=0.0):
        M = rec_in_hand(frame)
        top = M.translation + Vector((0, 0, 0.09 + up))
        return HK.world_hand(top - fwd * 0.08 + Vector((0, 0, 0.05)), fwd * 0.6 + Vector((0, 0, -0.8)), (0, 0, -1))
    taps = HK.tap_segments(hai, F, [133.91, 134.40], side="l")
    HK.bake_track(tl, [(f0, F(132.9), B["l_anchor"]), (F(133.3), F(133.32), lambda f: rec_top(f, 0.05)),
                       (F(133.44), F(133.46), lambda f: rec_top(f, 0.0)), (F(133.55), F(133.56), lambda f: rec_top(f, 0.05))]
                 + taps + [(F(135.6), f1, B["l_anchor"])], f0, f1)
    HK.key_fingers(hai, f0, l="grip", r="grip")
    HK.key_fingers(hai, F(132.7), r="open")
    HK.key_fingers(hai, F(133.0), r="grip")
    HK.key_fingers(hai, F(133.15), l="point")
    HK.key_fingers(hai, F(133.62), l="two")
    HK.key_fingers(hai, F(134.6), l="flat")
    HK.key_fingers(hai, F(135.4), l="flat")
    HK.key_fingers(hai, F(135.9), l="grip")
    A.key_expression(hai, f0, {"browInnerUp": 0.2, "eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4})
    A.key_expression(hai, F(133.9), {"browInnerUp": 0.35, "mouthPressLeft": 0.25, "mouthPressRight": 0.25})
    A.key_expression(hai, f1, {"browInnerUp": 0.4, "mouthPressLeft": 0.2, "mouthPressRight": 0.2})
    A.blinks(hai, f0, f1, seed=5, every=(2.2, 3.4))

    # ---------------- Hsiao-yun kneeling, soaked: stares at the recorder, then at him
    hy = S.char("hy17club", loc=env["her"], rot_deg=env["her_rot"])
    HK.wet_look(hy, 1.0)
    HK.hy_kneel(hy, upright=False)
    base = dict(HK.HY_KNEEL, spine_01=("rot", (-4, 0, 0)), spine_02=("rot", (2, 0, 0)), spine_03=("rot", (3, 0, 0)),
                upperarm_l=("dir", (0.18, -0.25, -1)), lowerarm_l=("dir", (-0.1, -0.85, -0.5)),
                upperarm_r=("dir", (-0.18, -0.25, -1)), lowerarm_r=("dir", (0.1, -0.85, -0.5)))
    def yp(t, extra):
        HK.key_shape(hy, F(t), extra, hands={"l": 0.4, "r": 0.4}, base=base)
    yp(131.4, {"neck_01": ("rot", (16, 0, 0)), "head": ("rot", (18, 0, 0))})
    yp(133.0, {"neck_01": ("rot", (12, 0, 0)), "head": ("rot", (12, -4, 0))})
    yp(133.8, {"neck_01": ("rot", (4, 0, 0)), "head": ("rot", (2, 0, 0)), "spine_03": ("rot", (6, 0, 0))})
    yp(135.0, {"neck_01": ("rot", (2, 0, 0)), "head": ("rot", (0, 2, -2)), "spine_03": ("rot", (6, 0, 0))})
    yp(136.3, {"neck_01": ("rot", (2, 0, 0)), "head": ("rot", (-1, 2, -3)), "spine_03": ("rot", (7, 0, 0))})
    A.key_expression(hy, f0, {"browInnerUp": 0.55, "eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4})
    A.key_expression(hy, F(133.8), {"browInnerUp": 0.7, "eyeWideLeft": 0.15, "eyeWideRight": 0.15})
    A.key_expression(hy, f1, {"browInnerUp": 0.75, "mouthPressLeft": 0.2, "mouthPressRight": 0.2})
    A.blinks(hy, f0, f1, seed=55)

    # ---------------- light: warm bounce off the wet plaza onto both faces, catch for his eyes
    S.sc.frame_set(F(134.4))
    head = C.bone_world(hai, "head")
    Y0, H0 = env["her"], env["hai"]
    mid = (Y0 + H0) / 2
    b = C.area_light("BOUNCE", (mid.x + 0.2, mid.y, G + 0.05), (H0.x, H0.y, 1.2), 45.0, "#ff9a50", 1.0)
    # the amber pool on the wet pavement is his key here (the lamp is behind him): warm fill on his face
    k = C.area_light("AMBER_face_hai", (H0.x - 0.9, H0.y - 0.5, 1.6), (head.x, head.y, head.z), 40.0, "#ffa14a", 0.8)
    k.data.volume_factor = 0.0
    b.data.volume_factor = 0.0
    cl = C.area_light("CATCH_hai", (Y0.x - 0.55, Y0.y - 0.42, 1.25), (head.x, head.y, head.z + 0.05), 8.0, "#ffd9b0", 0.3)
    cl.data.volume_factor = 0.0

    # ---------------- camera: OTS behind her right shoulder, low (her kneeling eye level), static
    cam = Y0 + Vector((-2.02, -2.55, 0.9))
    tgt = Y0 + Vector((0.52, 0.28, 0.4))
    HK.trim_shadows(head)
    S.camera(lens=50, loc=cam, target=tgt, fstop=3.2, focus=(head.x, head.y, head.z))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.004, 0.002, -0.002)))
