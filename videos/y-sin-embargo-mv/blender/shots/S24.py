"""S24 90.09-94.78 livehouse: AUDIENCE POV ONE (oppress). Breakdown 90.09: she opens her eyes. Her view from
the mic through the spot's glare: silhouettes at tables, faces down in phone glow, a couple talking, the host
checking his watch by the bar, and at the very back by the door a small permed-hair shape in a cardigan,
still. Slow handheld drift that searches and settles on the shape."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import livehouse as SET


def build(S):
    env = SET.build(S, state="show")
    sz = SET.STAGE_Z
    # the host by the bar end, checking his watch (left wrist up, head down to it)
    host = SET.extra_human("Host", "host", (-3.2, -8.12, 0.0), 168.0)
    base = {"spine_03": ("rot", (4, 0, 0)), "upperarm_r": ("dir", (-0.14, 0.02, -1)), "lowerarm_r": ("dir", (-0.05, -0.12, -1))}
    watch = dict(base, upperarm_l=("dir", (0.25, -0.55, -0.8)), lowerarm_l=("dir", (-0.75, -0.5, 0.35), 60),
                 neck_01=("rot", (12, 0, 0)), head=("rot", (16, 0, -8)))
    A.apply_pose(host, base); A.apply_pose(host, {"upperarm_l": ("dir", (0.14, 0.02, -1)), "lowerarm_l": ("dir", (0.05, -0.15, -1))})
    A.key_pose(host, S.f(S.t0 - 0.5))
    A.reset_pose(host); A.apply_pose(host, watch); A.hand_shape(host, "l", 0.35)
    A.key_pose(host, S.f(91.0)); A.key_pose(host, S.f(93.2))
    A.reset_pose(host); A.apply_pose(host, dict(watch, head=("rot", (10, 0, -2)))); A.key_pose(host, S.f(S.t1 + 0.5))
    # the shape at the back by the door: still, permed hair, cardigan (the stranger)
    st = SET.extra_human("Stranger", "stranger", SET.STRANGER_SPOT, 172.0)
    still = {"upperarm_l": ("dir", (0.12, 0.05, -1)), "lowerarm_l": ("dir", (0.04, -0.1, -1)),
             "upperarm_r": ("dir", (-0.1, -0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.35, -1)),
             "head": ("rot", (-2, 0, 0))}
    A.apply_pose(st, still); A.hand_shape(st, "r", 0.6, thumb=0.4)
    A.key_pose(st, S.f(S.t0 - 0.5)); A.key_pose(st, S.f(S.t1 + 0.5))
    A.breathe(st, S.first, S.last, period=4.5, amp=0.8)
    # her eyes at the mic (eye height 1.43 above her feet)
    eye = Vector((0.0, -0.08, sz + 1.43))
    a0 = Vector((-0.6, -5.0, 0.95))
    a1 = Vector((0.9, -8.0, 1.05))
    a2 = Vector((1.25, -9.0, 1.25))
    S.camera(lens=35, loc=eye, target=a0, fstop=2.8, focus=(1.6, -9.0, 1.3))
    S.cam_key(S.t0 - 0.5, loc=eye, target=a0)
    S.cam_key(92.3, target=a1)
    S.cam_key(S.t1 + 0.5, loc=eye + Vector((0.02, -0.03, -0.01)), target=a2)
    S.handheld(amp=0.006, freq=0.4, seed=24)
    SET.lens_glare(S.cam, src=(0.35, 1.28), strength=1.0, lens=35)
