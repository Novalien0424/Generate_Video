"""S05 (15.93-18.83) End of Intro B: pressure. Wide from the back of the cram-school classroom, 35 mm, static, centred,
seated eye level: rows of students as dark silhouettes under fluorescent tubes, the rain-blue window wall on the
left, the whiteboard a pale rectangle ahead. Hsiao-yun (from behind, right of the aisle) is the only one whose
shoulders move, a slow sway on her own tempo (period 1.37 s) against the room's 117 BPM stillness."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import cram as SET
import street as ST


def build(S):
    env = SET.build(S)
    seat = env["her_seat"]
    hy = S.char("hy17", loc=(seat.x, seat.y, 0.0), rot_deg=180)
    period = 1.37
    t = S.t0 - 0.5
    k = 0
    while t <= S.t1 + 0.6:
        ph = 2 * math.pi * (t - S.t0) / period
        sway = math.sin(ph)
        ST.sit_down(hy, env["seat_z"], lean=11, arms="desk")
        A.apply_pose(hy, {
            "spine_01": ("rot", (2.2, 0, 1.2 * sway)),
            "spine_02": ("rot", (5.0, 0.8 * sway, 2.6 * sway)),
            "spine_03": ("rot", (3.8, 0.6 * sway, 2.2 * sway)),
            "neck_01": ("rot", (6, 0, -1.5 * sway)),
            "head": ("rot", (10 + 2.0 * math.sin(2 * ph + 0.6), 2.0 * sway, -3.5 * math.sin(ph - 0.5))),
        })
        A.key_pose(hy, S.f(t))
        t += period / 4
        k += 1
    A.key_expression(hy, S.first, "soft", 0.6, extra={"eyeBlinkLeft": 0.5, "eyeBlinkRight": 0.5})
    # a soft rim from the window side so her shoulders read against the rows (motivated by the blue window wall)
    rim = C.area_light("S05_Rim", (-1.5, seat.y + 1.2, 2.2), (seat.x, seat.y, 1.0), 25.0, "#7fa2e0", 1.0)
    rim.data.volume_factor = 0.0
    S.camera(lens=35, loc=(0.0, -6.3, 1.17), target=(0.15, 6.9, 1.32), fstop=2.8, focus=(seat.x, seat.y, 1.1))
    S.cam_key(S.t0 - 0.5, loc=(0.0, -6.3, 1.17), target=(0.15, 6.9, 1.32))
    S.cam_key(S.t1 + 0.5, loc=(0.01, -6.29, 1.172), target=(0.15, 6.9, 1.32))
