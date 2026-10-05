"""N12 (148.10-150.12) TRANSFORMATION WALK 1. Medium wide, 35 mm, eye level, static, down the arcade (three-quarter,
the view axis 50 deg off the arcade's normal): she walks toward the lens out of the corner into the arcade in the
green dress, soaked, night rain, the amber lamp behind her; the arcade's last pillar fully covers her around 149.12
and she emerges changed: chin-length bob, cream fisherman sweater, long dark skirt, black music folder under her
arm; the rain has stopped, flat morning grey. Same walk, same pace, same line. The character and the light state
switch on the middle frame of the full occlusion (measured by ray casts, printed as N12_OCCL)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK


def music_folder(arm, S, f_show):
    """A plain black music folder held under her left arm (Child Of upperarm_l)."""
    m = C.mat("folder_black", "#121315", rough=0.5)
    fo = K.box("MusicFolder", (0.235, 0.022, 0.31), (0, 0, 0), m, None, bevel=0.004)
    S.sc.frame_set(f_show); bpy.context.view_layer.update()
    Ms = arm.matrix_world @ arm.pose.bones["spine_02"].matrix
    up = (Ms.to_3x3() @ Vector((0, 1, 0))).normalized()
    fwd = (Ms.to_3x3() @ Vector((0, 0, 1))).normalized()
    left = up.cross(fwd).normalized()
    if left.dot(C.bone_world(arm, "upperarm_l") - C.bone_world(arm, "spine_03")) < 0:
        left = -left
    mid = C.bone_world(arm, "spine_02") + left * 0.165 + up * 0.02
    Mx = Matrix((fwd.cross(left).normalized() * 0 + fwd, left, up)).transposed().to_4x4()
    fo.matrix_world = Matrix.Translation(mid) @ Mx
    bpy.context.view_layer.update()
    A.attach(fo, arm, "spine_02", name="Hold")
    return fo


def build(S):
    env = SET.build_corner(S, state="night", rain_count=6000, scooter_skip=((24.6, 31.0),))
    sc = S.sc
    F = S.fi
    f0, f1 = S.first, S.last
    # ---------------- her, twice: the 17-year-old (soaked) and the 20-year-old; the same walk on both
    a17 = S.char("hy17club", loc=(0, 0, SET.ARC_Z), rot_deg=0)
    HK.wet_look(a17, 1.0)
    a20 = S.char("hy20", loc=(0, 0, SET.ARC_Z), rot_deg=0)
    for arm in (a17, a20):
        SET.transform_walk(S, arm, with_stop=False)
    for arm, mood in ((a17, "tearful"), (a20, "determined")):
        A.key_expression(arm, f0, mood, 0.4, extra={"eyeLookDownLeft": 0.1, "eyeLookDownRight": 0.1})
        A.key_expression(arm, f1, mood, 0.45)
        A.blinks(arm, f0, f1, seed=12, every=(1.6, 2.4))

    # ---------------- camera: static, three-quarter down the arcade
    wx = SET.wipe_x()
    eye = Vector((wx, SET.WALK_Y, 0.0)) - SET.F_AX * 7.0
    CAM = Vector((eye.x, eye.y, 1.55))
    AIM = Vector((wx - 0.1, SET.WALK_Y + 0.35, 1.0))
    S.camera(lens=35, loc=CAM, target=AIM, fstop=4.0, focus=(wx, SET.WALK_Y, 1.2))
    S.cam_key(S.t0 - 0.5, loc=CAM, target=AIM)
    S.cam_key(S.t1 + 0.5, loc=CAM + Vector((0.0, 0.02, 0.0)), target=AIM)
    fe = S.cam.data.dof.focus_object
    for t in (S.t0 - 0.5, S.t1 + 0.5):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        fe.location = C.bone_world(a17, "spine_03")
        fe.keyframe_insert("location", frame=F(t))

    # ---------------- find the occluded frames (end pillar) and switch on the middle one
    occ = SET.occlusion_frames(S, S.cam, a17, range(F(148.7), F(149.6) + 1), ["Pillar_R3"])
    full = [f for f, v in occ.items() if v >= 0.999]
    print("N12_OCCL", {f: round(v, 2) for f, v in occ.items()})
    fsw = full[len(full) // 2] if full else F(149.12)
    print("N12_SWITCH_FRAME", fsw, "song", round(S.t(fsw), 3), "full_frames", len(full))
    HK.swap_visible(a17, a20, fsw)
    music_folder(a20, S, fsw)
    SET.kill_state(S, fsw)
    SET.layer_morning_grey(S, fsw)
    SET.world_mix(S, [(-1e9, fsw, "#06080e", "#2a3342", "#0a0b0e", 1.0, (0, 1, 0.08), "#3a1a30"),
                      (fsw, None, "#8e9aa6", "#c3c9cc", "#6c6e6c", 1.0, None, None)])
