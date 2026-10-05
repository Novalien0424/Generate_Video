"""S34 135.81-138.18  Resolve begins. Single on her, 50 mm, frontal from his eye level, slow push in: her face in his
amber light; she understands; her right hand goes to her sternum, pressing (the old reflex), and her eyes fill.
The first time her face is warm-lit frontal. She is not singing."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U

HY_POS = (U.HAI.x - 0.98 - 0.06, U.HAI.y + 0.02, -0.43)


def build(S):
    env = U.corner_night_b(S)
    F = S.fi
    f0, f1 = S.first, S.last
    rec = env["case"]["rec"]
    for f, z in ((1, -0.006),):
        rec["stop"].location.z = 0.0
    # Hai is the camera here (his eye level); he is not loaded. His stool stays (out of frame).

    hy = U.hy_load(S, (HY_POS[0], HY_POS[1], 0.0), rot_deg=90)
    # plant the feet from the standing position, then sink into the crouch (as at the end of S33)
    legs = U.crouch_setup(hy)
    for s in ("l", "r"):
        tgt = legs[s][0]
        tgt.rotation_euler.rotate_axis("X", math.radians(-25))
        tgt.location.z += 0.05
    hy.location = Vector(HY_POS)
    stern = U.sternum_target(hy, "r", press=0.004)
    tgt, con, cr, pole = stern

    cr_ = U.HY_CROUCH
    def yp(t, extra, hands=(0.42, 0.42)):
        U.key_shape(hy, F(t), dict(cr_, **extra), hands={"l": hands[0], "r": hands[1]})
    yp(135.30, {"head": ("rot", (-16, 1, 0)), "neck_01": ("rot", (-8, 0, 0))})
    yp(136.00, {"head": ("rot", (-19, 1, -1)), "neck_01": ("rot", (-10, 0, 0))})
    yp(136.45, {"head": ("rot", (-15, 0, -2)), "neck_01": ("rot", (-8, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
                "upperarm_r": ("dir", (-0.2, -0.45, -0.9)), "lowerarm_r": ("dir", (0.4, -0.6, 0.6))}, (0.42, 0.2))
    yp(137.10, {"head": ("rot", (-13, 0, -3)), "neck_01": ("rot", (-7, 0, 0)), "spine_03": ("rot", (8, 0, 0))}, (0.45, 0.1))
    yp(137.80, {"head": ("rot", (-12, 1, -4)), "neck_01": ("rot", (-7, 0, 0)), "spine_03": ("rot", (9, 0, 0))}, (0.5, 0.1))
    yp(138.70, {"head": ("rot", (-11, 1, -4)), "neck_01": ("rot", (-6, 0, 0)), "spine_03": ("rot", (9, 0, 0))}, (0.5, 0.12))
    # the press: IK onto the sternum
    for t, v in ((135.30, 0.0), (136.25, 0.0), (136.80, 1.0), (138.70, 1.0)):
        A.key_value(con, "influence", F(t), v)
        A.key_value(cr, "influence", F(t), v)
    # a tiny press deeper at 137.3 (the reflex tightens)
    tgt.keyframe_insert("location", frame=F(136.8))
    tgt.location.y += 0.006
    tgt.keyframe_insert("location", frame=F(137.4))
    tgt.keyframe_insert("location", frame=F(138.7))

    # face: understanding -> shame and wonder -> eyes fill
    A.key_expression(hy, f0, {"browInnerUp": 0.7, "mouthPressLeft": 0.25, "mouthPressRight": 0.25,
                              "eyeLookUpLeft": 0.25, "eyeLookUpRight": 0.25})
    A.key_expression(hy, F(136.4), {"browInnerUp": 0.8, "eyeWideLeft": 0.15, "eyeWideRight": 0.15,
                                    "eyeLookUpLeft": 0.18, "eyeLookUpRight": 0.18}, extra={"jawOpen": 0.05})
    A.key_expression(hy, F(137.2), dict(A.EXPR["tearful"], eyeLookUpLeft=0.15, eyeLookUpRight=0.15), weight=0.75,
                     extra={"jawOpen": 0.02})
    A.key_expression(hy, F(138.0), dict(A.EXPR["tearful"], eyeLookUpLeft=0.12, eyeLookUpRight=0.12), weight=0.95)
    A.key_expression(hy, f1, dict(A.EXPR["tearful"], eyeLookUpLeft=0.12, eyeLookUpRight=0.12), weight=1.0)
    A.blinks(hy, F(136.1), F(137.0), seed=7, every=(1.6, 2.4))
    # wet eyes: brighten the eye coat (tears welling) as she fills
    for o in hy.children:
        if o.type == "MESH" and o.name.endswith("high-poly"):
            m = o.active_material
            b = m.node_tree.nodes["Principled BSDF"]
            for t, v in ((136.6, 1.0), (137.9, 1.0)):
                pass

    # light: lamp aimed onto her face; cold rim from the corridor; catchlight at the lens
    lamp = env["lampobj"]["spot"]
    head = C.bone_world(hy, "head")
    S.sc.frame_set(F(137.0))
    head = C.bone_world(hy, "head")
    C.look_at(lamp, (head.x + 0.1, head.y, head.z))
    rim = C.area_light("RIM_corr", (head.x - 1.6, head.y + 0.6, head.z + 1.1), (head.x, head.y, head.z + 0.1), 28.0,
                       "#bcdcff", 0.8)
    rim.data.volume_factor = 0.0
    eye = C.area_light("CATCH_hy", (head.x + 0.9, head.y - 0.05, head.z + 0.12), (head.x, head.y, head.z + 0.1), 1.6,
                       "#ffe2c0", 0.15)
    eye.data.volume_factor = 0.0

    # camera: frontal from his eye level (slightly low), slow push 1.35x
    tgt_pt = (head.x, head.y, head.z - 0.03)
    S.camera(lens=50, loc=(head.x + 1.2, head.y - 0.08, head.z + 0.06), target=tgt_pt, fstop=2.4,
             focus=(head.x, head.y, head.z + 0.08))
    S.cam_key(S.t0 - 0.5, loc=(head.x + 1.22, head.y - 0.08, head.z + 0.06), target=tgt_pt)
    S.cam_key(S.t1 + 0.5, loc=(head.x + 0.96, head.y - 0.06, head.z + 0.06), target=(head.x, head.y, head.z - 0.025))
