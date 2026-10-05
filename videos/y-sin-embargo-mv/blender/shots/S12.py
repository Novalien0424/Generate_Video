"""S12 45.12-48.04  Secret joy at its most exposed. Medium close in profile, 85 mm, static, through the bars of the
balcony rail: eyes closed, she sings softly; her right hand lifts a few centimetres off her sternum, the fingers
loosening, almost opening. Not frontal. Cold fluorescent top light, a faint blue rim from the stairs, the fan
turning slowly behind her."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U

HY_AT = (-0.42, 0.72)


def build(S):
    env = U.build(S, state="night", corner=False)
    F = S.fi
    f0, f1 = S.first, S.last
    hy = S.char("hy17", loc=(HY_AT[0], HY_AT[1], U.LZ), rot_deg=90)
    keys = [(44.6, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-2, 0, 0)), "spine_03": ("rot", (-3, 0, 0)),
                    "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-8, 0, 2))}),
            (46.4, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-3, 0, 0)), "spine_03": ("rot", (-4, 0, 0)),
                    "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-10, 0, 3))}),
            (48.5, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-3, 0, 0)), "spine_03": ("rot", (-5, 0, 0)),
                    "neck_01": ("rot", (-5, 0, 0)), "head": ("rot", (-11, 0, 2))})]
    ik = U.hy_balcony_pose(hy, S, F, keys, stern=False)
    # right hand: pressed on the sternum, then lifts a few cm and the fingers loosen (almost opening)
    tr, *_ = U.free_target(hy, "r", pole_offset=(0.1, 0.5, -0.5))
    pressed = U.bone_point(hy, "spine_03", (-0.045, -0.105, 0.115), fingers_char=(0.55, -0.1, 0.85), palm_char=(0, 1, 0))
    hover = U.bone_point(hy, "spine_03", (-0.06, -0.16, 0.1), fingers_char=(0.45, -0.35, 0.8), palm_char=(0.1, 0.9, 0.3))
    U.bake_track(tr, [(f0, F(46.15), pressed), (F(47.2), f1, hover)], f0, f1, step=2)
    U.key_fingers(hy, f0, r="flat")
    U.key_fingers(hy, F(46.2), r="flat")
    U.key_fingers(hy, F(47.3), r="loose")
    U.key_fingers(hy, f1, r="loose")
    A.key_expression(hy, f0, {"browInnerUp": 0.25}, keys=["browInnerUp", "browDownLeft", "browDownRight"])
    A.key_expression(hy, F(47.2), {"browInnerUp": 0.5}, keys=["browInnerUp", "browDownLeft", "browDownRight"])
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="soft", eyes_closed=True)
    A.set_face(hy, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, f0)
    A.set_face(hy, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, f1)

    # light: cold key from above (the wall lamp over the corridor mouth), faint blue rim from the stairs, catch
    head = C.bone_world(hy, "head")
    top = C.area_light("KEY_top", (head.x + 0.5, head.y - 0.5, head.z + 1.1), (head.x, head.y, head.z), 22.0, "#d6efe8", 0.6)
    top.data.volume_factor = 0.05
    rim = C.area_light("RIM_blue", (head.x - 1.5, head.y + 0.4, head.z + 0.6), (head.x, head.y, head.z), 16.0, "#7f9ee0", 0.8)
    rim.data.volume_factor = 0.05
    eye = C.area_light("CATCH_hy", (head.x + 0.2, head.y - 1.2, head.z + 0.1), (head.x, head.y, head.z + 0.08), 1.2,
                       "#e8f4ff", 0.15)
    eye.data.volume_factor = 0.0

    # camera: profile from her right, through the side rail's bars
    tgt = Vector((head.x + 0.05, head.y, head.z - 0.13))
    cam = Vector((head.x + 0.12, head.y - 2.5, U.LZ + 1.0))
    S.camera(lens=85, loc=cam, target=tgt, fstop=2.8, focus=(head.x + 0.06, head.y - 0.06, head.z + 0.07))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.004, 0, 0.002)))
