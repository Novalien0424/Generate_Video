"""S23 87.00-90.09 livehouse. RHYME B (cold): close, 85 mm, from her right side (profile), half hidden by the
mic, handheld micro-drift. Eyes closed, she takes the breath and the first real singing comes, clean. The flat
white spot leaves no shadow on her face."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, rhymes as R
import livehouse as SET


def build(S):
    env = SET.build(S, state="show")
    stand = SET.mic(S, env["col"])
    hy = SET.her_at_mic(S, env, stand)
    SET.key_spot(S, env["spot"], fist=env.get("fist_pt"))
    bpy.context.scene.frame_set(int(S.f(88.4)))
    head = (SET.eyes_center(hy) + SET.mouth(hy)) / 2     # mid-face point (between eyes and lips)
    cam, aim, lens = R.B_profile(head)
    print("B_PROFILE head", tuple(round(v, 3) for v in head), "cam", tuple(round(v, 3) for v in cam))
    S.camera(lens=lens, loc=cam, target=aim, fstop=2.8, focus=SET.eyes_center(hy))
    S.handheld(amp=0.004, freq=0.3, seed=23)
    SET.catchlight("S23_Catch", cam, head, energy=2.0, size=0.3)
