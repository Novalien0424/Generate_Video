"""N06 135.81-138.18  Resolve begins. Single on her, 50 mm, frontal from his crouching eye level (slightly low), slow
push in (about 1.3x): her face in the streetlamp's amber, rain on it; she understands; her right hand goes to her
sternum (the keyhole of the green dress), pressing, the old reflex; her eyes fill. She is not singing.
Camera = his point of view, so he is not in frame. Background: the arcade she ran down, cold neon."""
import bpy, math
from mathutils import Vector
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
    HK.hy_kneel(hy, upright=False)
    tgt, con, cr, pole = HK.sternum_target(hy, "r", press=0.004)
    base = dict(HK.HY_KNEEL, spine_01=("rot", (-4, 0, 0)), spine_02=("rot", (2, 0, 0)), spine_03=("rot", (3, 0, 0)),
                upperarm_l=("dir", (0.18, -0.25, -1)), lowerarm_l=("dir", (-0.1, -0.85, -0.5)),
                upperarm_r=("dir", (-0.18, -0.25, -1)), lowerarm_r=("dir", (0.1, -0.85, -0.5)))
    def yp(t, extra, hands=(0.4, 0.4)):
        HK.key_shape(hy, F(t), extra, hands={"l": hands[0], "r": hands[1]}, base=base)
    yp(135.3, {"neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-6, 2, -2))})
    yp(136.0, {"neck_01": ("rot", (-3, 0, 0)), "head": ("rot", (-8, 1, -3))})
    yp(136.45, {"neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-6, 0, -3)), "spine_03": ("rot", (6, 0, 0)),
                "upperarm_r": ("dir", (-0.2, -0.45, -0.9)), "lowerarm_r": ("dir", (0.4, -0.6, 0.6))}, (0.42, 0.2))
    yp(137.1, {"neck_01": ("rot", (-1, 0, 0)), "head": ("rot", (-5, 0, -4)), "spine_03": ("rot", (8, 0, 0))}, (0.45, 0.1))
    yp(137.8, {"neck_01": ("rot", (-1, 0, 0)), "head": ("rot", (-4, 1, -5)), "spine_03": ("rot", (9, 0, 0))}, (0.5, 0.1))
    yp(138.7, {"neck_01": ("rot", (0, 0, 0)), "head": ("rot", (-3, 1, -5)), "spine_03": ("rot", (9, 0, 0))}, (0.5, 0.12))
    for t, v in ((135.3, 0.0), (136.25, 0.0), (136.8, 1.0), (138.7, 1.0)):
        A.key_value(con, "influence", F(t), v)
        A.key_value(cr, "influence", F(t), v)
    tgt.keyframe_insert("location", frame=F(136.8))
    tgt.location.y += 0.006
    tgt.keyframe_insert("location", frame=F(137.4))
    tgt.keyframe_insert("location", frame=F(138.7))
    look = {"eyeLookUpLeft": 0.12, "eyeLookUpRight": 0.12}
    A.key_expression(hy, f0, dict(look, browInnerUp=0.7, mouthPressLeft=0.25, mouthPressRight=0.25))
    A.key_expression(hy, F(136.4), dict(look, browInnerUp=0.8, eyeWideLeft=0.15, eyeWideRight=0.15), extra={"jawOpen": 0.05})
    A.key_expression(hy, F(137.2), dict(A.EXPR["tearful"], **look), weight=0.75, extra={"jawOpen": 0.02})
    A.key_expression(hy, F(138.0), dict(A.EXPR["tearful"], **look), weight=0.95)
    A.key_expression(hy, f1, dict(A.EXPR["tearful"], **look), weight=1.0)
    A.blinks(hy, F(136.1), F(137.0), seed=7, every=(1.6, 2.4))

    # light: catchlight at the lens, a little warm bounce from the wet ground; the set's lamp is the key
    S.sc.frame_set(F(137.0))
    head = C.bone_world(hy, "head")
    eye = C.area_light("CATCH_hy", (head.x + 0.9, head.y - 0.12, head.z + 0.15), (head.x, head.y, head.z + 0.1), 3.5,
                       "#ffe2c0", 0.15)
    eye.data.volume_factor = 0.0
    bnc = C.area_light("BOUNCE_hy", (head.x + 0.45, head.y, G + 0.05), (head.x, head.y, head.z), 14.0, "#ff9a50", 0.8)
    bnc.data.volume_factor = 0.0

    # camera: his crouching eye level, frontal, slow push (<= 1.4x)
    t0 = Vector((head.x, head.y, head.z - 0.04))
    t1 = Vector((head.x, head.y, head.z - 0.09))
    c0 = Vector((head.x + 1.22, head.y + 0.06, head.z + 0.02))
    c1 = Vector((head.x + 0.92, head.y + 0.05, head.z + 0.03))
    HK.trim_shadows(head)
    S.camera(lens=50, loc=c0, target=t0, fstop=2.4, focus=(head.x, head.y, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=c0, target=t0)
    S.cam_key(S.t1 + 0.5, loc=c1, target=t1)
