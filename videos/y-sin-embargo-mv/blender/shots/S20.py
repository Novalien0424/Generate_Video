"""S20 74.37-78.32 livehouse: from the wing across the tiny stage. The host steps back from the mic with a
shrug (who's next), turns toward the wing; the low room beyond, faces lit by phones; the white circle waits."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import livehouse as SET


def host_anim(S, host):
    """Host: at the mic (talking, hand on the mic) -> steps back/aside out of the light -> shrug toward the
    wing -> begins to raise his right arm to point at the wing (continues in S21)."""
    sz = SET.STAGE_Z
    # positions (armature object) and headings
    keys_loc = [(S.t0 - 0.5, (0.0, 0.10, sz)), (75.05, (0.0, 0.10, sz)), (75.95, (0.42, 0.3, sz)),
                (76.65, (0.9, 0.42, sz)), (S.t1 + 0.5, (0.95, 0.42, sz))]
    keys_rot = [(S.t0 - 0.5, 8.0), (75.1, 8.0), (76.0, -30.0), (76.75, -75.0), (S.t1 + 0.5, -80.0)]
    for t, p in keys_loc:
        host.location = p
        host.keyframe_insert("location", frame=S.f(t))
    for t, r in keys_rot:
        host.rotation_euler = (0, 0, math.radians(r))
        host.keyframe_insert("rotation_euler", frame=S.f(t))
    A.set_interp(host, "BEZIER", "EASE_IN_OUT")
    base = {"upperarm_l": ("dir", (0.14, 0.02, -1)), "lowerarm_l": ("dir", (0.05, -0.15, -1)),
            "head": ("rot", (6, 0, 0)), "spine_03": ("rot", (3, 0, 0))}
    at_mic = dict(base, upperarm_r=("dir", (-0.25, -0.75, -0.6)), lowerarm_r=("dir", (0.1, -0.6, 0.75)))
    A.reset_pose(host); A.apply_pose(host, at_mic); A.hand_shape(host, "r", 0.65, thumb=0.5)
    A.key_pose(host, S.f(S.t0 - 0.5)); A.key_pose(host, S.f(75.0))
    # stepping: two steps (pose-to-pose legs) while moving
    stepA = dict(base, thigh_l=("dir", (0.1, -0.35, -1)), calf_l=("dir", (0.05, 0.1, -1)),
                 thigh_r=("dir", (-0.1, 0.25, -1)), calf_r=("dir", (-0.05, 0.4, -1)),
                 upperarm_r=("dir", (-0.15, 0.1, -1)), lowerarm_r=("dir", (-0.05, -0.1, -1)))
    stepB = dict(base, thigh_r=("dir", (-0.1, -0.35, -1)), calf_r=("dir", (-0.05, 0.1, -1)),
                 thigh_l=("dir", (0.1, 0.25, -1)), calf_l=("dir", (0.05, 0.4, -1)),
                 upperarm_r=("dir", (-0.15, -0.1, -1)), lowerarm_r=("dir", (-0.05, -0.2, -1)))
    A.reset_pose(host); A.apply_pose(host, stepA); A.hand_shape(host, "r", 0.3); A.key_pose(host, S.f(75.6))
    A.reset_pose(host); A.apply_pose(host, stepB); A.key_pose(host, S.f(76.2))
    stand = dict(base, upperarm_r=("dir", (-0.15, 0.0, -1)), lowerarm_r=("dir", (-0.05, -0.15, -1)))
    A.reset_pose(host); A.apply_pose(host, stand); A.key_pose(host, S.f(76.7))
    # shrug: shoulders up, forearms out, palms up, head tilt
    shrug = dict(stand, clavicle_l=("rot", (0, 0, 9)), clavicle_r=("rot", (0, 0, -9)),
                 upperarm_l=("dir", (0.35, -0.2, -1)), lowerarm_l=("dir", (0.7, -0.7, 0.05), 80),
                 upperarm_r=("dir", (-0.35, -0.2, -1)), lowerarm_r=("dir", (-0.7, -0.7, 0.05), -80),
                 head=("rot", (2, 0, 10)))
    A.reset_pose(host); A.apply_pose(host, shrug); A.hand_shape(host, "l", 0.1, 0.4); A.hand_shape(host, "r", 0.1, 0.4)
    A.key_pose(host, S.f(77.1)); A.key_pose(host, S.f(77.4))
    A.reset_pose(host); A.apply_pose(host, stand); A.hand_shape(host, "r", 0.2); A.key_pose(host, S.f(77.8))
    # start of the point (completes in S21)
    point = dict(stand, upperarm_r=("dir", (-0.25, -0.9, -0.2)), lowerarm_r=("dir", (-0.1, -1, -0.05)),
                 head=("rot", (0, 0, 0)))
    A.reset_pose(host); A.apply_pose(host, point); A.hand_shape(host, "r", 0.55, thumb=0.2)
    A.key_pose(host, S.f(S.t1 + 0.5))


def build(S):
    env = SET.build(S, state="show")
    stand = SET.mic(S, env["col"])
    host = SET.extra_human("Host", "host", (0.0, 0.10, SET.STAGE_Z), 8.0)
    host_anim(S, host)
    # camera: inside the wing gap, eye level of a standing person, slow dolly in across the stage
    c0 = Vector((-3.35, 0.82, 1.95))
    c1 = Vector((-3.0, 0.74, 1.93))
    aim = Vector((0.6, -1.05, 0.95))
    S.camera(lens=35, loc=c0, target=aim, fstop=5.6, focus=(0.3, -0.2, 1.2))
    rim = C.area_light("S20_HostRim", (1.6, 1.2, 2.5), (0.6, 0.0, 1.6), 60, "#dfe7ff", 0.5)
    rim.data.volume_factor = 0.0
    S.cam_key(S.t0 - 0.5, loc=c0)
    S.cam_key(S.t1 + 0.5, loc=c1)
