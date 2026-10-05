"""S01 (0.00-5.57) Intro A, strings alone. Night rain. One long eased CRANE DOWN from the rooftop water tanks
and railings past the wall of windows (dark or TV-blue) to settle on her 4F window, the one cold-white desk
lamp. Hold the last second. Fade from black is done in the edit (see report)."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import street as SET


def build(S):
    env = SET.build(S, state="night", rain_box=((-11, -10.8, 7.5), (9, -1.0, 25.0)), rain_count=11000)
    # the girl at her desk (tiny, mostly silhouetted against the lit wall)
    seat = env["seat"]
    hy = S.char("hy17", loc=(seat.x, seat.y, seat.z), rot_deg=0)       # faces the window, as in the interior set
    SET.sit_down(hy, env["chair"].z, lean=14)
    f0, f1 = S.first, S.last
    A.key_pose(hy, f0)
    # small life: a writing nod, then her head lifts a little toward the rain on the glass
    A.apply_pose(hy, {"head": ("rot", (18, -4, 0)), "spine_03": ("rot", (6, 0, 0))}); A.key_pose(hy, S.fi(1.6))
    A.apply_pose(hy, {"head": ("rot", (6, 10, 2)), "neck_01": ("rot", (4, 6, 0))}); A.key_pose(hy, S.fi(3.4))
    A.apply_pose(hy, {"head": ("rot", (8, 12, 2)), "neck_01": ("rot", (4, 7, 0))}); A.key_pose(hy, f1)

    # camera: crane down, 28 mm, eased; settle on 4F frontal with her window right of centre
    hw = env["her_window"]
    S.camera(lens=28, loc=(-1.5, -11.6, 20.9), target=(-1.2, 4.0, 16.4), fstop=2.8)
    S.cam.data.dof.focus_object = S.cam_aim
    S.cam_key(S.t0 - 0.5, loc=(-1.5, -11.6, 20.9), target=(-1.2, 4.0, 16.4))
    S.cam_key(4.55, loc=(-1.45, -9.3, hw.z - 0.1), target=(-1.45, 0.0, hw.z - 0.3))
    S.cam_key(S.t1 + 0.5, loc=(-1.44, -9.24, hw.z - 0.12), target=(-1.44, 0.0, hw.z - 0.31))
