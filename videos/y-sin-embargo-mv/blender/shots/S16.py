"""S16 (58.40-62.95) Breakdown 58.40: HOLD. 'No, and'; love against love.
Medium two-shot, 50 mm, eye level, static, frontal from the desk's window corner: the mother comes in with the
steel thermos of soup and sets it on the desk; she sees the flyer's corner under the workbook, draws it out,
looks at it, looks at her daughter. Hsiao-yun does not look up; the pencil stops. The mother folds the flyer
smaller, puts it into her own apron pocket and goes out, leaving the soup. The mother half in darkness."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="night")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    D = SET.DESK
    for o in [o for o in bpy.data.objects if o.name.startswith("ExamBook")]:
        o.hide_render = True
        o.hide_viewport = True
    book, cover = SET.closed_book("Exam", (D.x + 0.17, D.y - 0.06, D.z + 0.0018), col, M, rot=math.radians(-6))
    cover.rotation_euler = (0, math.radians(-178), 0)      # open (as she left it in S15)
    # ------------------------------------------------------------ the girl: writing, then frozen
    x, y, r = SET.DESK_CHAIR
    hy = S.char("hy17", loc=(x, y, 0), rot_deg=r)
    SET.char_home(hy, shoes_off=True)
    base = SET.seat(hy, x, y, r, lean=8)
    write = dict(base)
    write.update({"spine_02": ("rot", (11, 0, 0)), "spine_03": ("rot", (7, 0, 0)), "neck_01": ("rot", (9, 0, 0)), "head": ("rot", (19, 0, 0)),
                  "upperarm_r": ("dir", (-0.2, -0.72, -0.62)), "lowerarm_r": ("dir", (0.42, -0.9, -0.08)),
                  "upperarm_l": ("dir", (0.28, -0.7, -0.62)), "lowerarm_l": ("dir", (-0.42, -0.9, -0.1))})

    def girl(fr, **over):
        p = dict(write)
        p.update(over)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "r", 0.55, thumb=0.5)
        A.hand_shape(hy, "l", 0.2, thumb=0.2)
        A.key_pose(hy, fr)
    girl(S.first, lowerarm_r=("dir", (0.38, -0.9, -0.08)))
    girl(f(58.9), lowerarm_r=("dir", (0.46, -0.88, -0.08)))
    girl(f(59.5), lowerarm_r=("dir", (0.4, -0.9, -0.08)))
    # the flyer is drawn out: she freezes; shoulders up a hair; nothing else moves
    girl(f(59.95), lowerarm_r=("dir", (0.41, -0.9, -0.08)), spine_03=("rot", (6, 0, 0)), head=("rot", (20, 0, 0)))
    girl(f(61.3), lowerarm_r=("dir", (0.41, -0.9, -0.08)), spine_03=("rot", (6, 0, 0)), head=("rot", (21, 0, 0)))
    girl(S.last, lowerarm_r=("dir", (0.41, -0.9, -0.08)), spine_03=("rot", (7, 0, 0)), head=("rot", (21, 0, 0)))
    pen = SET.pencil("Pencil", col, M)
    SET.pencil_in_hand(pen, hy, S.first, D.z + 0.02, toward=(0.1, 1, 0))
    look_dn = {"eyeLookDownLeft": 0.62, "eyeLookDownRight": 0.62}
    A.key_expression(hy, S.first, "tired", 0.4, extra=look_dn)
    A.key_expression(hy, f(59.9), "tired", 0.4, extra=look_dn)
    A.key_expression(hy, f(60.2), "lips_pressed", 0.8, extra=dict(look_dn, browInnerUp=0.35))
    A.key_expression(hy, f(61.0), "lips_pressed", 0.9, extra=dict(look_dn, browInnerUp=0.45))
    A.key_expression(hy, S.last, "sad", 0.6, extra=look_dn)
    A.blinks(hy, S.first, f(59.8), seed=16)
    A.blinks(hy, f(61.6), S.last, seed=17)
    # ------------------------------------------------------------ the mother
    mo = S.char("mother", loc=(0, 0, 0), rot_deg=180)
    SET.slippers(mo)
    stand_xy = (0.47, 4.40)
    f0, f1 = SET.walk(mo, S.first, "82_08", 9.5, 1.5, None, 185, speed=1.05, end_xy=stand_xy)
    f_arr = int(round(f1)) + 4
    SET.settle(mo, f_arr, yaw_deg=-55)
    def mom(fr, sp2=(8, 0, 0), head=(14, 0, 0), extra=None):
        p = {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", sp2), "spine_03": ("rot", (4, 0, 0)), "neck_01": ("rot", (6, 0, 0)),
             "head": ("rot", head), **SET.ARMS_DOWN}
        if extra:
            p.update(extra)
        A.apply_pose(mo, p)
        A.hand_shape(mo, "l", 0.35, thumb=0.3)
        A.hand_shape(mo, "r", 0.35, thumb=0.3)
        A.key_pose(mo, fr)
    mom(f_arr, head=(16, 0, 0))
    mom(f(59.6), sp2=(16, 0, -4), head=(18, 0, -4))                 # sets the soup down
    mom(f(59.9), sp2=(18, 0, -10), head=(20, 0, -10))               # sees the corner, reaches
    mom(f(60.35), sp2=(6, 0, -4), head=(16, 0, -6))                 # the flyer in her hands: she looks at it
    mom(f(60.9), sp2=(6, -6, 0), head=(14, -30, -4))                # looks at her daughter (the hold)
    mom(f(61.45), sp2=(6, -6, 0), head=(15, -32, -4))
    mom(f(61.75), sp2=(7, 0, -3), head=(18, 0, -4))                 # folds it, decided
    mom(f(62.3), sp2=(5, 0, 0), head=(14, 0, 0))                    # into the apron pocket
    f_t0, f_t1 = f(62.45), f(62.95)
    mom(f_t0, sp2=(4, 0, 0), head=(10, 0, 8))
    SET.settle(mo, f_t0, yaw_deg=180)
    mom(f_t1, sp2=(4, 0, 0), head=(8, 0, 0))
    p_out = SET.body_axes(mo, f_t1)[0]
    SET.walk(mo, f_t1 + 3, "82_08", 9.5, 1.2, (p_out.x, p_out.y), 0, speed=1.05)
    # ------------------------------------------------------------ props: the thermos, the flyer
    th, lid = SET.thermos("Thermos", (0, 0, 0), col, M)
    st = SET.steam("ThermosSteam", (0, 0, 0.21), radius=0.035, height=0.2, density=1.5, col=col)
    st.parent = th
    put = Vector((D.x - 0.3, D.y - 0.16, D.z))
    flat, folded, tiny = SET.flyer_pair(col)
    under = Vector((D.x + 0.09, D.y - 0.09, D.z + 0.0008))
    flat.rotation_euler = (0, 0, math.radians(-4))
    ikl = SET.IK(mo, "l", S.first)
    ikr = SET.IK(mo, "r", S.first)
    # thermos carried in her left hand during the walk, set down at 59.6
    for fr in list(range(S.first, f_arr, 2)) + [f_arr]:
        p, fwd, left = SET.body_axes(mo, fr)
        c = p + fwd * 0.14 + left * 0.24 + Vector((0, 0, -0.12))
        SET.key_obj(th, fr, loc=c)
        ikl.palm(fr, c - left * 0.06 + Vector((0, 0, 0.11)), fwd, palm_dir=-left)
    p, fwd, left = SET.body_axes(mo, f(59.6))
    SET.key_obj(th, f(59.6), loc=put)
    ikl.palm(f(59.6), put - left * 0.06 + Vector((0, 0, 0.11)), fwd, palm_dir=-left)
    SET.key_obj(th, S.last, loc=put)
    ikl.palm(f(59.85), put - left * 0.12 + Vector((0, -0.04, 0.16)), fwd, palm_dir=-left)
    # the flyer: under the book -> drawn out (right hand) -> held in both hands -> folded -> tiny -> pocket
    SET.key_visible(folded, S.first, False)
    SET.key_visible(tiny, S.first, False)
    SET.key_visible(flat, S.first, True)
    SET.key_obj(flat, S.first, loc=under, scale=(1, 1, 1))
    SET.key_obj(flat, f(59.95), loc=under)
    out = under + Vector((-0.17, -0.06, 0.002))
    SET.key_obj(flat, f(60.2), loc=out)
    fdown = Vector((0, 0, -1))
    ikr.palm(f(59.6), under + Vector((-0.2, -0.25, 0.12)), (0.5, 0.8, -0.3), palm_dir=fdown, infl=0.0, rot_infl=0.0)
    ikr.palm(f(59.95), under + Vector((-0.13, -0.12, 0.04)), (0.5, 0.8, -0.3), palm_dir=fdown)
    ikr.palm(f(60.2), out + Vector((-0.06, -0.1, 0.04)), (0.5, 0.8, -0.3), palm_dir=fdown)
    # held up to look at, in front of her chest, tilted toward her face
    sc.frame_set(f(60.6))
    p, fwd, left = SET.body_axes(mo, f(60.6))
    held = p + fwd * 0.3 + left * 0.13 + Vector((0, 0, 0.36))
    tilt = Euler((math.radians(-35), 0, math.atan2(fwd.y, fwd.x) + math.pi / 2), "XYZ")
    flat.rotation_mode = "XYZ"
    SET.key_obj(flat, f(60.2), rot=flat.rotation_euler.copy())
    SET.key_obj(flat, f(60.5), loc=held, rot=tilt)
    SET.key_obj(flat, f(61.45), loc=held + Vector((0, 0, -0.02)), rot=tilt)
    for fr_, dz in ((f(60.5), 0), (f(61.45), -0.02)):
        ikl.palm(fr_, held + left * 0.085 - fwd * 0.03 + Vector((0, 0, dz - 0.06)), (fwd * 0.3 + Vector((0, 0, 1))).normalized(), palm_dir=-fwd)
        ikr.palm(fr_, held - left * 0.085 - fwd * 0.03 + Vector((0, 0, dz - 0.06)), (fwd * 0.3 + Vector((0, 0, 1))).normalized(), palm_dir=-fwd)
    # fold: flat halves (scale x), swap to the folded slip, then to the tiny packet
    SET.key_obj(flat, f(61.65), loc=held + Vector((0, 0, -0.05)), rot=tilt, scale=(0.5, 1, 1))
    SET.key_visible(flat, f(61.66), False)
    for o in (folded, tiny):
        o.rotation_mode = "XYZ"
    SET.key_visible(folded, f(61.66), True)
    SET.key_obj(folded, f(61.66), loc=held + Vector((0, 0, -0.05)), rot=tilt)
    SET.key_obj(folded, f(61.95), loc=held + Vector((0, 0, -0.08)), rot=tilt, scale=(1, 0.5, 1))
    SET.key_visible(folded, f(61.96), False)
    SET.key_visible(tiny, f(61.96), True)
    SET.key_obj(tiny, f(61.96), loc=held + Vector((0, 0, -0.08)), rot=tilt)
    for fr_, dz in ((f(61.75), -0.05), (f(61.95), -0.08)):
        ikl.palm(fr_, held + left * 0.04 - fwd * 0.04 + Vector((0, 0, dz - 0.05)), (fwd * 0.3 + Vector((0, 0, 1))).normalized(), palm_dir=-fwd)
        ikr.palm(fr_, held - left * 0.05 - fwd * 0.04 + Vector((0, 0, dz - 0.05)), (fwd * 0.3 + Vector((0, 0, 1))).normalized(), palm_dir=-fwd)
    # into the apron pocket (front, her right hip), hand slides in, then out empty
    pocket = p + fwd * 0.17 - left * 0.12 + Vector((0, 0, 0.02))
    SET.key_obj(tiny, f(62.25), loc=pocket + Vector((0, 0, 0.02)), rot=Euler((math.radians(-80), 0, math.atan2(fwd.y, fwd.x) + math.pi / 2)))
    SET.key_visible(tiny, f(62.3), False)
    ikr.palm(f(62.25), pocket + fwd * 0.02 + Vector((0, 0, 0.09)), Vector((0, 0, -1)), palm_dir=-fwd)
    ikr.palm(f(62.4), pocket + fwd * 0.03 + Vector((0, 0, 0.11)), Vector((0, 0, -1)), palm_dir=-fwd, infl=0.5, rot_infl=0.5)
    ikr.at(f(62.6), infl=0.0, rot_infl=0.0)
    ikl.at(f(62.1), infl=0.0, rot_infl=0.0)
    for o in (th, flat, folded, tiny, ikl.tgt, ikr.tgt):
        SET.fix_object_keys(o)
    A.blinks(mo, S.first, S.last, seed=21)
    A.key_expression(mo, S.first, "neutral", 1.0)
    A.key_expression(mo, f(60.4), {"browDownLeft": 0.2, "browDownRight": 0.2, "mouthPressLeft": 0.3, "mouthPressRight": 0.3}, 1.0)
    A.key_expression(mo, f(60.9), {"browInnerUp": 0.45, "mouthPressLeft": 0.35, "mouthPressRight": 0.35, "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15}, 1.0)
    A.key_expression(mo, f(61.6), {"browInnerUp": 0.3, "mouthPressLeft": 0.5, "mouthPressRight": 0.5}, 1.0)
    A.key_expression(mo, S.last, "tired", 0.5)
    # ------------------------------------------------------------ camera: frontal two-shot from the window corner
    cam = Vector((2.55, 5.0, 1.34))
    aim = Vector((0.76, 4.42, 1.15))
    S.camera(lens=50, loc=cam, target=aim, fstop=3.2, focus=SET.face_point(hy, f(60.9)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, 0.0, -0.004)))
    SET.catchlight(S, hy, energy=0.45, dist=0.5, side=0.1, up=0.06)
    SET.catchlight(S, mo, energy=0.9, dist=0.7, side=0.0, up=0.08)
    env["L"]["lamp"].data.energy = 34.0
