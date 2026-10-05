"""N02 119.75-122.83 livehouse wing (revision 2). 35 mm, low, static, along the wing toward the backstage stairs:
FG the crate with her folded school uniform; she bursts past the lens (CMU 104_10 jog, looped), runs past the
crate without looking at it, through the doorway, down the short corridor and up the basement stairs (pose-to-
pose climb, two treads a stride, from 121.3) into the blue slab of the open street door at the top."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import livehouse as SET

CAM = Vector((-2.15, -0.2, 0.95))
AIM = Vector((-8.5, -0.2, 2.1))


def build(S):
    env = SET.build(S, state="work")
    sz = SET.STAGE_Z
    F = S.f
    stand = SET.mic(S, env["col"])
    hy = S.char(SET.HER, loc=(0, 0, sz), rot_deg=0)
    # 1. the run: two jog cycles on a slight diagonal from the stage gap to the foot of the stairs
    t_end = 121.22
    n = 2
    t_start = t_end - n * SET.JOG_PERIOD / 24.0
    start = Vector((-0.5, 0.55))
    goal = Vector((SET.BK_STAIR_X + 0.15, -0.2))
    bearing = math.degrees(math.atan2(goal.y - start.y, goal.x - start.x))
    f0, f_end = SET.jog_loop(hy, int(round(F(t_start))), n, (start.x, start.y), bearing + 90.0)
    loc_e, rot_e, p_end = SET.pelvis_state(hy, f_end)
    z_obj = math.degrees(hy.rotation_euler.z)
    phi = SET.facing_yaw_armature(hy, f_end)
    face = -90.0 - z_obj                       # armature yaw that faces world -X
    while face - phi > 180: face -= 360
    while face - phi < -180: face += 360
    print("N02 jog", f0, f_end, "end pelvis", tuple(round(v, 2) for v in p_end), "phi", round(phi, 1), "face", round(face, 1))
    # 2. the climb: strides every 0.36 s, two treads each, pelvis riding the flight; then the top landing
    P = 0.36
    x = p_end.x
    y0 = p_end.y
    t = t_end + 0.1
    k = 0
    def key_at(tt, pose, px, py, lift=0.0):
        SET.key_pose_keep_root(hy, F(tt), SET.yawed(pose, face), SET.pelvis_loc_for_world(hy, Vector((px, py, SET.stair_z(px) + 0.8 + lift))),
                               SET.pelvis_yaw_quat(hy, face), hands={"r": (0.6, 0.4), "l": (0.6, 0.4)})
    while t < S.t1 + 0.6:
        pose = SET.CLIMB_A if k % 2 == 0 else SET.CLIMB_B
        yy = y0 + (-0.2 - y0) * min(1.0, k / 3.0)
        key_at(t, pose, x, yy)
        mid = dict(SET.CLIMB_PASS) if k % 2 == 0 else SET._mirror(SET.CLIMB_PASS)
        key_at(t + P / 2, mid, x - 0.25, yy, lift=0.06)
        x -= 0.5
        t += P
        k += 1
    # 3. light: a work-light spill into the wing from the stage gap (lights her pass and the folded uniform)
    sp = C.area_light("N02_GapSpill", (-1.75, 0.35, 2.3), (-3.2, -0.4, 0.6), 70, "#d2e8c0", 1.0)
    sp.data.volume_factor = 0.0
    fill = C.area_light("N02_CrateFill", (-2.0, -0.6, 1.4), (-3.15, -0.55, 1.1), 6, "#d8e4d0", 0.4)
    fill.data.volume_factor = 0.0
    # camera: low in the wing gap, static, along the wing to the stairs
    S.camera(lens=35, loc=CAM, target=AIM, fstop=5.6, focus=(-4.6, -0.2, 1.3))
