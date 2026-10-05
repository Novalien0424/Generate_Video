"""S37 146.08-152.14 livehouse wing. ONE STILL SHOT, the darkest frame. RHYME A exact (same camera as S21):
over the shoulder from behind her in the wing, later that night: the room half empty, work lights off again,
the white circle waiting on the centre mark, the host gone, the pianist packing. Her right hand grips the skirt
and trembles; nothing else moves. At 151.6 the fist opens and her shoulders rise: she breathes IN (clean breath
for the match cut to S38 on 152.14)."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, rhymes as R
import livehouse as SET


def build(S):
    env = SET.build(S, state="late", string=2.2)
    sz = SET.STAGE_Z
    F = S.f
    stand = SET.mic(S, env["col"])
    env["spot"].data.energy = 560
    env["wing_rim"].data.energy = 18
    hy = S.char("hy17", loc=SET.WING_FEET, rot_deg=SET.WING_HEADING)
    head_light = {"head": ("rot", (2, 16, 0)), "neck_01": ("rot", (3, 8, 0)), "spine_03": ("rot", (5, 5, 0))}
    fist = dict(SET.P_FOLDED, **SET.ARM_HANG_L, **SET.ARM_FIST_R, **head_light)
    def key(t, pose, r=1.0, l=0.4):
        A.reset_pose(hy); A.apply_pose(hy, pose); A.hand_shape(hy, "r", r, thumb=0.85 * r); A.hand_shape(hy, "l", l, thumb=0.2)
        A.key_pose(hy, F(t))
    key(S.t0 - 0.5, fist)
    key(149.0, dict(fist, head=("rot", (3, 15, 0))))
    key(151.3, fist)
    # the fist opens as the breath goes in; shoulders rise, chest lifts, chin comes up a touch
    opened = dict(fist, clavicle_l=("rot", (0, 0, 10)), clavicle_r=("rot", (0, 0, -10)),
                  spine_02=("rot", (0, 0, 0)), spine_03=("rot", (-3, 5, 0)), neck_01=("rot", (0, 8, 0)), head=("rot", (-3, 16, 0)),
                  upperarm_r=("dir", (-0.25, 0.04, -1)), lowerarm_r=("dir", (-0.12, -0.06, -1)))
    key(151.95, dict(opened, clavicle_l=("rot", (0, 0, 8)), clavicle_r=("rot", (0, 0, -8))), r=0.35, l=0.3)
    key(S.t1 + 0.5, opened, r=0.15, l=0.25)
    SET.tremble(hy, "hand_r", S.first, F(151.4), amp=3.6, seed=37)
    SET.tremble(hy, "lowerarm_r", S.first, F(151.4), amp=1.3, seed=38)
    A.blinks(hy, S.first, S.last, seed=37)
    # the jacket lies on the crate again
    SET.jacket_on_crate(env)
    # camera: RHYME A, static (no handheld now)
    cam, aim, lens = R.A_wing(SET.WING_ARG, SET.WING_EYE_Z, SET.STAGE_Z)
    S.camera(lens=lens, loc=cam, target=aim, fstop=4.0, focus=(-0.6, -0.1, 1.4))
