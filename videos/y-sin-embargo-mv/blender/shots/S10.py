"""S10 35.27-42.63  The underpass at night. Wide, 35 mm, from behind her on the balcony of the mid-landing: she
sings soft 'la' down the long tiled corridor for the echo (spine lengthens; left hand on the rail, right hand
flat on her sternum); FG left the big fan grille turning; far at the end, tiny, Uncle Hai packs his bandoneon,
his back to her, under the one amber dot."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import underpass as U

HY_AT = (-0.42, 0.72)


def build(S):
    env = U.build(S, state="night", case=dict(U.CASE_A, lid=100.0, lamp_aim=(U.HAI.x + 0.1, U.HAI.y - 0.45, 0.8)))
    F = S.fi
    f0, f1 = S.first, S.last

    # ---------------- far: Uncle Hai packing, back half-turned to the stairs
    hai = S.char("hai", loc=(U.HAI.x, U.HAI.y, 0), rot_deg=U.HAI_ROT_A)
    A.apply_pose(hai, U.HAI_SEAT); U.lower_to_seat(hai, 0.44)
    B = U.build_bandoneon()
    U.bando_in_case(B, env["case"])
    for i, t in enumerate((34.6, 36.4, 38.1, 39.9, 41.6, 43.3)):
        k = 1 if i % 2 else -1
        U.key_shape(hai, F(t), dict(U.HAI_PACK, spine_02=("rot", (16 + 3 * k, 2 * k, 0)),
                                    upperarm_r=("dir", (-0.15, -0.75 + 0.1 * k, -0.65)),
                                    upperarm_l=("dir", (0.15, -0.75 - 0.1 * k, -0.65))),
                    hands={"l": 0.5, "r": 0.5}, base=U.HAI_SEAT)

    # ---------------- Hsiao-yun on the balcony, singing soft 'la' down the corridor
    hy = S.char("hy17", loc=(HY_AT[0], HY_AT[1], U.LZ), rot_deg=90)
    keys = [(34.8, {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", (6, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
                    "neck_01": ("rot", (8, 0, 0)), "head": ("rot", (6, 0, 0))}),
            (37.3, {"spine_02": ("rot", (3, 0, 0)), "spine_03": ("rot", (2, 0, 0)), "neck_01": ("rot", (2, 0, 0)),
                    "head": ("rot", (-2, 0, 2))}),
            (39.6, {"spine_01": ("rot", (-2, 0, 0)), "spine_02": ("rot", (-1, 0, 0)), "spine_03": ("rot", (-2, 0, 0)),
                    "neck_01": ("rot", (-3, 0, 0)), "head": ("rot", (-8, 0, -2))}),
            (42.0, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-2, 0, 0)), "spine_03": ("rot", (-3, 0, 0)),
                    "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-11, 0, 1))}),
            (43.2, {"spine_01": ("rot", (-3, 0, 0)), "spine_02": ("rot", (-2, 0, 0)), "spine_03": ("rot", (-3, 0, 0)),
                    "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-12, 0, 2))})]
    U.hy_balcony_pose(hy, S, F, keys)
    A.sing(hy, S, S.t0 - 0.5, S.t1 + 0.5, mode="soft", eyes_closed=True)
    bag = U.build_trash_bag("BAG", (HY_AT[0] - 0.32, HY_AT[1] - 0.32, U.LZ))

    # ---------------- camera: wide, behind her, her eye level, centred on the vanishing point
    S.camera(lens=35, loc=(-6.7, -0.28, 2.98), target=(24.0, 0.08, 2.05), fstop=8.0, focus=(HY_AT[0], HY_AT[1], 2.7))
    S.cam_key(S.t0 - 0.5, loc=(-6.7, -0.28, 2.98))
    S.cam_key(S.t1 + 0.5, loc=(-6.69, -0.28, 2.981))
