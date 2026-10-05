"""N08 140.11-142.06  How it changes her. Close, 85 mm, three-quarter from her front-left, eyeline to frame left (to
him, off screen): her face in the same amber, rain on her; the fear leaves the face by degrees; her lips part as if
to breathe with the bellows; she rises from her knees to standing and the camera tilts up with her (slowly)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import hai_kit as HK


def build(S):
    env = HK.corner_env(S, "night")
    F = S.fi
    f0, f1 = S.first, S.last
    G = env["ground_z"]
    P = HK.corner_after_collision(env, card_offset=(0.16, 0.14))
    hy = S.char("hy17club", loc=env["her"], rot_deg=env["her_rot"])
    HK.wet_look(hy, 1.0)
    legs = HK.hy_kneel(hy, upright=True)
    kneel_loc = hy.location.copy()
    fwd = HK.char_dir(hy, (0, -1, 0))
    # ---- rise: 140.85 -> 141.95 (lean forward, then up); the legs go to a standing stance (off frame)
    stand_loc = Vector((env["her"].x - fwd.x * 0.06, env["her"].y - fwd.y * 0.06, G))
    HK.key_loc(hy, f0, kneel_loc)
    HK.key_loc(hy, F(140.85), kneel_loc)
    HK.key_loc(hy, F(141.35), kneel_loc.lerp(stand_loc, 0.45) + Vector((0, 0, 0.0)))
    HK.key_loc(hy, F(141.95), stand_loc)
    HK.key_loc(hy, f1, stand_loc)
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")
    S.sc.frame_set(f0)
    side = HK.char_dir(hy, (1, 0, 0))
    for s, sx in (("l", 1), ("r", -1)):
        tgt = legs[s][0]
        k_m = tgt.matrix_world.copy()
        tgt.keyframe_insert("location", frame=F(140.85)); tgt.keyframe_insert("rotation_euler", frame=F(140.85))
        # right foot steps up first (lunge), then the left
        ff = F(141.25) if s == "r" else F(141.6)
        ankle = stand_loc + side * (sx * 0.1) + Vector((0, 0, 0.07)) + fwd * (0.02 if s == "r" else 0.0)
        tgt.matrix_world = HK.hand_matrix(fwd * 0.9 + Vector((0, 0, -0.4)), fwd * -0.4 + Vector((0, 0, 1)), ankle)
        tgt.keyframe_insert("location", frame=ff); tgt.keyframe_insert("rotation_euler", frame=ff)
        tgt.keyframe_insert("location", frame=f1); tgt.keyframe_insert("rotation_euler", frame=f1)
        pole = legs[s][3]
        pole.keyframe_insert("location", frame=F(140.85))
    # ---- upper body
    up_look = {"neck_01": ("rot", (-8, 0, 0)), "head": ("rot", (-14, 0, -3))}       # looking up at him
    base_k = dict(HK.HY_KNEEL, spine_01=("rot", (-2, 0, 0)), spine_02=("rot", (2, 0, 0)), spine_03=("rot", (4, 0, 0)))
    stand = dict(HK.HY_STAND, spine_02=("rot", (0, 0, 0)), spine_03=("rot", (-1, 0, 0)))
    def yp(t, base, extra, hands=(0.35, 0.3)):
        HK.key_shape(hy, F(t), extra, hands={"l": hands[0], "r": hands[1]}, base=base)
    yp(139.6, base_k, up_look)
    yp(140.4, base_k, {"neck_01": ("rot", (-9, 0, 0)), "head": ("rot", (-15, 1, -4))})
    yp(140.85, base_k, {"neck_01": ("rot", (-9, 0, 0)), "head": ("rot", (-16, 1, -4)), "spine_03": ("rot", (2, 0, 0))})
    yp(141.3, base_k, {"spine_01": ("rot", (9, 0, 0)), "spine_02": ("rot", (4, 0, 0)), "neck_01": ("rot", (-10, 0, 0)),
                       "head": ("rot", (-12, 0, -2))})
    yp(141.95, stand, {"neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-5, 1, -2))})
    yp(142.6, stand, {"neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-6, 1, -1)), "spine_03": ("rot", (-2, 0, 0))})
    # face: stunned/tearful -> lit: the fear leaves, lips part, a breath with the bellows
    A.key_expression(hy, f0, dict(A.EXPR["tearful"]), weight=0.6)
    A.key_expression(hy, F(140.6), {"browInnerUp": 0.55, "eyeWideLeft": 0.15, "eyeWideRight": 0.15, "mouthFrownLeft": 0.15,
                                    "mouthFrownRight": 0.15}, extra={"jawOpen": 0.04})
    A.key_expression(hy, F(141.2), {"browInnerUp": 0.45, "eyeWideLeft": 0.2, "eyeWideRight": 0.2}, extra={"jawOpen": 0.1})
    A.key_expression(hy, F(141.9), {"browInnerUp": 0.3, "eyeWideLeft": 0.15, "eyeWideRight": 0.15, "mouthSmileLeft": 0.08,
                                    "mouthSmileRight": 0.08}, extra={"jawOpen": 0.12})
    A.key_expression(hy, f1, {"browInnerUp": 0.25, "eyeWideLeft": 0.1, "eyeWideRight": 0.1, "mouthSmileLeft": 0.12,
                              "mouthSmileRight": 0.12}, extra={"jawOpen": 0.09})
    A.blinks(hy, f0, f1, seed=8, every=(1.8, 2.6))

    # ---- light: rim from the arcade neon behind her, catch at the lens, warm bounce
    S.sc.frame_set(F(140.5))
    hk = C.bone_world(hy, "head")
    rim = C.area_light("RIM_neon", (hk.x - 1.3, hk.y - 0.5, hk.z + 0.5), (hk.x, hk.y, hk.z), 40.0, "#48d6d2", 0.8)
    rim.data.volume_factor = 0.0
    eye = C.area_light("CATCH_hy", (hk.x + 1.2, hk.y + 1.3, hk.z + 0.2), (hk.x, hk.y, hk.z + 0.1), 2.0, "#ffe2c0", 0.15)
    eye.data.volume_factor = 0.0
    bnc = C.area_light("BOUNCE_hy", (hk.x + 0.4, hk.y + 0.2, G + 0.05), (hk.x, hk.y, hk.z + 0.4), 8.0, "#ff9a50", 0.8)
    bnc.data.volume_factor = 0.0

    HK.trim_shadows(hk)
    # ---- camera: 85 mm, from her front-left (she looks to frame left), kneeling eye level -> tilt up with her
    S.sc.frame_set(f1)
    hs = C.bone_world(hy, "head")
    a = math.radians(51)
    d = (fwd * math.cos(a) + side * math.sin(a)).normalized()          # her front-left, clear of the lamp pole
    cam = Vector((hk.x, hk.y, 0)) + d * 1.95
    cam.z = (hk.z + hs.z) / 2 - 0.05
    t0 = Vector((hk.x, hk.y, hk.z + 0.02))
    t1 = Vector((hs.x, hs.y, hs.z + 0.0))
    S.camera(lens=85, loc=cam, target=t0, fstop=2.8, focus=(hk.x, hk.y, hk.z + 0.08))
    S.cam.data.dof.focus_object = None
    S.cam.data.dof.focus_distance = (cam - hk).length - 0.08
    S.cam_key(S.t0 - 0.5, loc=cam, target=t0)
    S.cam_key(140.95, target=t0)
    S.cam_key(142.35, target=t1)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0, 0, 0.003)), target=t1 + Vector((0, 0, 0.01)))
