"""S02 (5.57-11.05) Intro A. Isolation; the parents' love in their own language.
Wide 24 mm from the dark hallway through her half-open door: Hsiao-yun small at the desk under the cold LED lamp,
workbooks stacked like a wall, the grille window and the rain beside her. Her foot taps a private rhythm on the
beats. The mother comes out of the kitchen behind the camera carrying a plate of cut fruit, crosses into the room
(a silhouette against the lamp), sets the plate on top of the workbook stack, touches the girl's shoulder once on
the 9.06 beat - the foot stops - and turns back out toward us."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET

BEATS = [5.08, 5.57, 6.08, 6.57, 7.06, 7.55, 8.06, 8.54, 9.06, 9.57, 10.05, 10.56, 11.05, 11.54]


def build(S):
    env = SET.build(S, state="night", d2_open=100.0)
    sc = S.sc
    f = S.fi
    # ------------------------------------------------------------ the girl at her desk
    x, y, r = SET.DESK_CHAIR
    hy = S.char("hy17", loc=(x, y, 0), rot_deg=r)
    SET.char_home(hy, shoes_off=True)
    base = SET.seat(hy, x, y, r)
    write = dict(base)
    write.update({"spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (8, 0, 0)), "neck_01": ("rot", (10, 0, -3)),
                  "head": ("rot", (16, 0, -4)),
                  "upperarm_r": ("dir", (-0.25, -0.75, -0.6)), "lowerarm_r": ("dir", (0.35, -0.9, -0.1)),
                  "upperarm_l": ("dir", (0.3, -0.7, -0.6)), "lowerarm_l": ("dir", (-0.4, -0.9, -0.12))})
    def girl(fr, **over):
        p = dict(write)
        p.update(over)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "r", 0.55, thumb=0.5)
        A.hand_shape(hy, "l", 0.25, thumb=0.2)
        A.key_pose(hy, fr)
    girl(f(5.07))
    girl(f(6.4), head=("rot", (17, 0, -2)), lowerarm_r=("dir", (0.3, -0.92, -0.1)))
    girl(f(7.7), head=("rot", (15, 0, -5)), lowerarm_r=("dir", (0.38, -0.88, -0.1)))
    girl(f(8.9), head=("rot", (16, 0, -4)))
    # the touch lands: shoulders sink a little, head lower, the writing hand stops
    girl(f(9.45), spine_03=("rot", (11, 0, 0)), neck_01=("rot", (12, 0, -2)), head=("rot", (20, 0, -2)))
    girl(f(10.6), spine_03=("rot", (11, 0, 0)), neck_01=("rot", (12, 0, -2)), head=("rot", (21, 0, -1)))
    girl(f(11.6), spine_03=("rot", (10, 0, 0)), neck_01=("rot", (12, 0, -2)), head=("rot", (19, 0, -1)))
    # pencil in the right hand
    sc.frame_set(f(5.07))
    pen = SET.pencil("Pencil", env["col"], env["M"])
    hb = hy.pose.bones["hand_r"]
    Mh = hy.matrix_world @ hb.matrix
    pen.matrix_world = Mh @ __import__("mathutils").Matrix.Translation((0.0, 0.085, 0.02)) @ __import__("mathutils").Matrix.Rotation(math.radians(70), 4, "X")
    A.attach(pen, hy, "hand_r")
    # foot tap on the beats until the hand lands (9.06), then still
    fb = hy.pose.bones["foot_r"]
    for t in BEATS:
        if t >= 9.0:
            break
        sc.frame_set(f(t))
        q0 = fb.rotation_quaternion.copy()
        fb.keyframe_insert("rotation_quaternion", frame=f(t))
        up = q0 @ __import__("mathutils").Quaternion((1, 0, 0), math.radians(-16))
        fb.rotation_quaternion = up
        fb.keyframe_insert("rotation_quaternion", frame=f(t) + 5)
        fb.rotation_quaternion = q0
        fb.keyframe_insert("rotation_quaternion", frame=f(t) + 9)
    A.blinks(hy, S.first, S.last, seed=4)
    A.key_expression(hy, S.first, "tired", 0.6)
    # ------------------------------------------------------------ the mother with the fruit plate
    mo = S.char("mother", loc=(0, 0, 0), rot_deg=180)
    SET.slippers(mo)
    f0, f1 = SET.walk(mo, S.first, "82_08", 9.5, 3.9, None, 181.4, speed=1.3, end_xy=(0.68, 4.25))
    f_arr = int(round(f1)) + 7
    # stop: settle, a small turn toward the desk stack / the girl
    SET.settle(mo, f_arr, yaw_deg=-6)
    A.apply_pose(mo, {"spine_02": ("rot", (6, 0, 0)), "head": ("rot", (12, 0, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_arr)
    f_place = f(8.54)
    A.apply_pose(mo, {"spine_01": ("rot", (6, 0, 0)), "spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (6, 0, 0)),
                      "head": ("rot", (14, 0, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_place)
    f_touch = f(9.06)
    A.apply_pose(mo, {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", (6, 0, -4)), "spine_03": ("rot", (4, 0, -4)),
                      "neck_01": ("rot", (6, 0, -6)), "head": ("rot", (16, -6, -10)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_touch)
    A.key_pose(mo, f(9.75))
    f_turn0, f_turn1 = f(9.95), f(10.45)
    A.apply_pose(mo, {"spine_02": ("rot", (3, 0, 0)), "head": ("rot", (6, 0, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_turn0)
    SET.settle(mo, f_turn0, yaw_deg=180)
    A.apply_pose(mo, {"spine_02": ("rot", (4, 0, 0)), "head": ("rot", (8, 0, 0)), **SET.ARMS_DOWN})
    A.key_pose(mo, f_turn1)
    p_out = SET.body_axes(mo, f_turn1)[0]
    SET.walk(mo, f_turn1 + 3, "82_08", 9.5, 1.9, (p_out.x, p_out.y), 356, speed=1.3)
    # plate path: carried in the LEFT hand, a little out to her side (so the camera, behind her left, sees it),
    # then set on top of the tall workbook stack at the desk's front-left corner
    plate = SET.fruit_plate("FruitPlate", (0, 0, 0), env["col"], env["M"])
    stack = env["stack_top"]
    put = Vector((stack.x, stack.y, stack.z + 0.002))
    ikl = SET.IK(mo, "l", S.first)
    ikr = SET.IK(mo, "r", S.first)
    f_lift = f_arr - 2
    for fr in list(range(S.first, f_lift, 2)) + [f_lift]:
        p, fwd, left = SET.body_axes(mo, fr)
        c = p + fwd * 0.2 + left * 0.27 + Vector((0, 0, 0.2))
        SET.key_obj(plate, fr, loc=c)
        ikl.at(fr, loc=c + Vector((0, 0, -0.03)) - left * 0.02, infl=1.0)
    p, fwd, left = SET.body_axes(mo, f_place)
    SET.key_obj(plate, f_place, loc=put)
    ikl.at(f_place, loc=put + Vector((0, 0, -0.012)) + left * 0.06, infl=1.0)
    SET.key_obj(plate, S.last, loc=put)
    # left hand lets go and drops; right hand goes to the girl's left shoulder on the beat
    sc.frame_set(f_place)
    shoulder = C.bone_world(hy, "upperarm_l") + Vector((0.0, -0.01, 0.06))
    ikl.at(f_place + 4, loc=put + left * 0.12 + Vector((0, -0.04, 0.02)), infl=1.0)
    ikl.at(f_place + 11, infl=0.0)
    sc.frame_set(f_place - 6)
    hr0 = SET.hand_point(mo, "r", f_place - 6)
    ikr.at(f_place - 6, loc=hr0, infl=0.0)
    ikr.at(f_touch - 3, loc=shoulder + Vector((0, -0.01, 0.02)), infl=1.0)
    ikr.at(f_touch, loc=shoulder, infl=1.0)
    ikr.at(f(9.75), loc=shoulder + Vector((0.0, 0.0, 0.004)), infl=1.0)
    ikr.at(f(9.95), loc=shoulder + Vector((-0.05, -0.06, 0.06)), infl=0.6)
    ikr.at(f(10.15), infl=0.0)
    for tg in (ikl.tgt, ikr.tgt, plate):
        SET.fix_object_keys(tg)
    A.blinks(mo, S.first, S.last, seed=9)
    # ------------------------------------------------------------ camera: static, her seated eye level
    S.camera(lens=24, loc=(0.42, 1.72, 1.12), target=(0.92, 4.67, 0.95), fstop=4.0, focus=(0.8, 4.3, 1.0))
    # lead's pass: a barely-there push through the doorway so the hold after the touch stays alive
    from mathutils import Vector as _V
    _c, _d = _V((0.42, 1.72, 1.12)), (_V((0.92, 4.67, 0.95)) - _V((0.42, 1.72, 1.12))).normalized()
    S.cam_key(S.t0 - 0.5, loc=_c)
    S.cam_key(S.t1 + 0.5, loc=_c + _d * 0.3)
    # ------------------------------------------------------------ light: the hall barely there, the room's lamp bounce
    l = C.area_light("Hall_spill", (-0.6, 1.75, 2.45), (0.8, 1.9, 0.9), 22.0, "#9fb6c4", 0.6)
    l.data.volume_factor = 0.0
    b = C.area_light("Room_bounce", (1.3, 4.6, 2.55), (1.2, 3.6, 0.0), 18.0, "#c6d4e6", 1.4)
    b.data.volume_factor = 0.0
    env["L"]["lamp"].data.energy = 40.0
