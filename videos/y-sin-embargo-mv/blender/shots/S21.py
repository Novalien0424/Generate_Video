"""S21 78.32-82.22 livehouse wing. RHYME A (first): over the shoulder from behind Hsiao-yun in the wing, 35 mm,
handheld micro-drift. The white circle ahead on the centre mark, the host's arm pointing at her from the stage;
she puts her jacket down on the crate (white blouse, schoolgirl), her right hand gathers a fist of the pleated
skirt and trembles, then she steps toward the light."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, rhymes as R
import livehouse as SET


def jacket(col):
    m = bpy.data.materials.get("lh_jacket") or C.mat("lh_jacket", "#1b2236", 0.9, spec=0.3)
    j = K.box("Jacket", (0.3, 0.22, 0.07), (0, 0, 0), m, col, bevel=0.025)
    sub = j.modifiers.new("Soft", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    return j


def host_point(S, sz):
    host = SET.extra_human("Host", "host", (0.95, 0.42, sz), -80.0)
    base = {"upperarm_l": ("dir", (0.14, 0.02, -1)), "lowerarm_l": ("dir", (0.05, -0.15, -1)), "spine_03": ("rot", (2, 0, 0))}
    point = dict(base, upperarm_r=("dir", (-0.25, -0.95, -0.15)), lowerarm_r=("dir", (-0.12, -1, 0.0)))
    A.apply_pose(host, point); A.hand_shape(host, "r", 0.55, thumb=0.2); A.key_pose(host, S.f(S.t0 - 0.5))
    point2 = dict(base, upperarm_r=("dir", (-0.3, -0.95, -0.05)), lowerarm_r=("dir", (-0.15, -1, 0.05)), head=("rot", (0, 0, -6)))
    A.reset_pose(host); A.apply_pose(host, point2); A.hand_shape(host, "r", 0.55, thumb=0.2); A.key_pose(host, S.f(79.4))
    A.key_pose(host, S.f(80.4))
    down = dict(base, upperarm_r=("dir", (-0.15, -0.05, -1)), lowerarm_r=("dir", (-0.05, -0.2, -1)))
    A.reset_pose(host); A.apply_pose(host, down); A.hand_shape(host, "r", 0.3); A.key_pose(host, S.f(81.2))
    # he steps back out of her way (toward stage right)
    for t, p in ((S.t0 - 0.5, (0.95, 0.42)), (80.9, (0.95, 0.42)), (82.3, (1.25, 0.75))):
        host.location = (p[0], p[1], sz); host.keyframe_insert("location", frame=S.f(t))
    A.set_interp(host, "BEZIER", "EASE_IN_OUT")
    A.reset_pose(host); A.apply_pose(host, down); A.key_pose(host, S.f(S.t1 + 0.5))
    return host


def build(S):
    env = SET.build(S, state="show")
    sz = SET.STAGE_Z
    stand = SET.mic(S, env["col"])
    host_point(S, sz)
    hy = S.char(SET.HER, loc=SET.WING_FEET, rot_deg=SET.WING_HEADING)
    F = lambda t: S.f(t)
    head_light = {"head": ("rot", (2, 16, 0)), "neck_01": ("rot", (3, 8, 0)), "spine_03": ("rot", (5, 5, 0))}
    fist = dict(SET.P_FOLDED, **SET.ARM_HANG_L, **SET.ARM_FIST_R, **head_light)
    def key(t, pose, r=1.0, l=0.4):
        A.reset_pose(hy); A.apply_pose(hy, pose); A.hand_shape(hy, "r", r, thumb=0.85 * r); A.hand_shape(hy, "l", l, thumb=0.2)
        A.key_pose(hy, F(t))
    key(S.t0 - 0.5, fist, r=0.8)
    key(78.9, fist, r=1.0)
    # a glance down and back at the folded uniform on the crate (the girl she left at the door)
    look = dict(fist, head=("rot", (16, -14, 0)), neck_01=("rot", (8, -6, 0)), spine_03=("rot", (6, 0, 0)))
    key(79.55, look)
    key(80.15, dict(look, head=("rot", (15, -12, 0))))
    key(80.8, fist)
    # the breath before the step: shoulders up a touch
    breath = dict(fist, clavicle_l=("rot", (0, 0, 7)), clavicle_r=("rot", (0, 0, -7)), spine_03=("rot", (1, 5, 0)),
                  head=("rot", (-2, 16, 0)))
    key(81.55, breath)
    # first step toward the light (left foot), the body turns to face the circle
    step = dict(breath, thigh_l=("dir", (0.05, -0.4, -1)), calf_l=("dir", (0.0, -0.05, -1)),
                thigh_r=("dir", (-0.06, 0.2, -1)), calf_r=("dir", (-0.03, 0.42, -1)), foot_r=("dir", (0, -0.2, -1)),
                head=("rot", (0, 6, 0)))
    key(S.t1 + 0.5, step)
    # body travel and turn toward the mark (+X) over the step
    f0, f1 = SET.WING_FEET, SET.WING_FEET + Vector((0.32, 0.05, 0))
    for t, p, r in ((81.6, f0, SET.WING_HEADING), (S.t1 + 0.5, f1, 80.0)):
        hy.location = p; hy.keyframe_insert("location", frame=F(t))
        hy.rotation_euler = (0, 0, math.radians(r)); hy.keyframe_insert("rotation_euler", frame=F(t))
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")
    # life: tremble in the fist, breathing
    SET.tremble(hy, "hand_r", S.first, S.last, amp=3.4, seed=21)
    SET.tremble(hy, "lowerarm_r", S.first, S.last, amp=0.8, seed=22)
    A.breathe(hy, S.first, S.last, period=3.2, amp=1.0)
    A.key_expression(hy, F(S.t0 - 0.5), "fear", 0.6, keys=["browInnerUp", "eyeWideLeft", "eyeWideRight", "mouthPressLeft", "mouthPressRight"])
    A.blinks(hy, S.first, S.last, seed=21)
    # camera: RHYME A
    cam, aim, lens = R.A_wing(SET.WING_ARG, SET.WING_EYE_Z, SET.STAGE_Z)
    S.camera(lens=lens, loc=cam, target=aim, fstop=4.0, focus=(-0.6, -0.1, 1.4))
    S.handheld(amp=0.005, freq=0.35, seed=21)
