"""S46 (191.33-195.00) Coda closes. Payoff of the planted flyer; the two taps inverted.
Close on hands, 85 mm, top-down three-quarter on the breakfast table in the morning bars of light: the mother's
hand comes from her apron pocket with the flyer folded tiny and soft with nine years and unfolds it beside the
phone, slowly, the folds opened like something sacred: the microphone image. The father's hand sets down his
chopsticks and his two fingers tap twice on the table (193.24, 193.70): the same taps, now thanks."""
import bpy, math
from mathutils import Vector, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="morning")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    T = SET.T
    dress = SET.coda_table(S, env, fruit=True)
    fa, fbase, mo, mbase = SET.coda_parents(S, env)
    for arm, base in ((fa, fbase), (mo, mbase)):
        p = dict(base)
        p.update({"spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (6, 0, 0)), "head": ("rot", (20, 0, 0))})
        A.apply_pose(arm, p)
        A.key_pose(arm, S.first)
        A.key_pose(arm, S.last)
    # ------------------------------------------------------------ the flyer: tiny (pocket) -> folded -> flat
    flat, folded, tiny = SET.flyer_pair(col)
    SET.flyer_aged(flat, folded, tiny)
    for o in (flat, folded, tiny):
        o.rotation_mode = "XYZ"
    spot = Vector((T.x + 0.2, T.y + 0.04, T.z))
    rot = Euler((0, 0, math.radians(172)), "XYZ")
    mr_ = math.radians(SET.SEATS["mother"][2])
    mfwd = Vector((math.sin(mr_), -math.cos(mr_), 0))
    mleft = Vector((math.cos(mr_), math.sin(mr_), 0))
    sc.frame_set(S.first)
    mpel = C.bone_world(mo, "pelvis")
    pocket = mpel + mfwd * 0.2 - mleft * 0.1 + Vector((0, 0, 0.0))
    t_out, t_place = 191.2, 191.85
    SET.key_visible(tiny, S.first, True)
    SET.key_visible(folded, S.first, False)
    SET.key_visible(flat, S.first, False)
    SET.key_obj(tiny, S.first, loc=pocket, rot=rot)
    SET.key_obj(tiny, f(t_out), loc=pocket + Vector((0, 0, 0.08)), rot=rot)
    SET.key_obj(tiny, f(t_place), loc=spot + Vector((0, 0, 0.0035)), rot=rot)
    SET.key_obj(tiny, f(192.15), loc=spot + Vector((0, 0, 0.0035)), rot=rot)
    SET.key_visible(tiny, f(192.2), False)
    SET.key_visible(folded, f(192.2), True)
    SET.key_obj(folded, f(192.2), loc=spot + Vector((0, 0, 0.0016)), rot=rot, scale=(0.5, 0.5, 1))
    SET.key_obj(folded, f(192.5), loc=spot + Vector((0, 0, 0.0016)), rot=rot, scale=(1.0, 1.0, 1))
    SET.key_visible(folded, f(192.6), False)
    SET.key_visible(flat, f(192.6), True)
    SET.key_obj(flat, f(192.6), loc=spot + Vector((0, 0, 0.001)), rot=rot, scale=(0.5, 0.5, 1))
    SET.key_obj(flat, f(192.85), loc=spot + Vector((0, 0, 0.001)), rot=rot, scale=(1.0, 0.5, 1))
    SET.key_obj(flat, f(193.15), loc=spot + Vector((0, 0, 0.001)), rot=rot, scale=(1.0, 1.0, 1))
    SET.key_obj(flat, S.last, loc=spot + Vector((0, 0, 0.001)), rot=rot, scale=(1.0, 1.0, 1))
    for o in (flat, folded, tiny):
        SET.fix_object_keys(o)
    # mother's hands: right hand brings it, both hands open the folds, then smooth it and rest on its edge
    ikr = SET.IK(mo, "r", S.first)
    ikl = SET.IK(mo, "l", S.first)
    down = (0, 0, -1)
    fing = (-mleft * 0.2 + mfwd * 0.9 + Vector((0, 0, -0.35))).normalized()
    wr = lambda p, lift=0.0: p - fing * 0.12 + Vector((0, 0, 0.035 + lift))
    ikr.palm(S.first, pocket + Vector((0, 0, 0.1)), (0, 0, -1), palm_dir=-mfwd)
    ikr.palm(f(t_out), pocket + Vector((0, 0, 0.17)), fing, palm_dir=down)
    ikr.palm(f(t_place), wr(spot, 0.01), fing, palm_dir=down)
    sc.frame_set(f(191.6))
    hl0 = SET.hand_point(mo, "l", f(191.6), along=0.0)
    ikl.at(f(191.6), loc=hl0, infl=0.0)
    for t, dx in ((192.2, 0.03), (192.5, 0.06), (192.85, 0.08), (193.15, 0.075)):
        ikr.palm(f(t), wr(spot - mleft * dx, 0.004), fing, palm_dir=down)
        ikl.palm(f(t), wr(spot + mleft * dx, 0.004), (mleft * 0.2 + mfwd * 0.9 + Vector((0, 0, -0.35))).normalized(), palm_dir=down)
    for t, k in ((193.6, 0), (194.2, 1), (S.t1 + 0.5, 2)):
        ikr.palm(f(t), wr(spot - mleft * 0.07 + mfwd * -0.06, 0.004 + 0.002 * k), fing, palm_dir=down)
        ikl.palm(f(t), wr(spot + mleft * 0.075 + mfwd * -0.05, 0.004), (mleft * 0.2 + mfwd * 0.9 + Vector((0, 0, -0.35))).normalized(), palm_dir=down)
    A.hand_shape(mo, "r", 0.15, thumb=0.2)
    A.hand_shape(mo, "l", 0.15, thumb=0.2)
    for fr in (S.first, S.last):
        for side in ("l", "r"):
            for fn in ("thumb", "index", "middle", "ring", "pinky"):
                for j in (1, 2, 3):
                    mo.pose.bones[f"{fn}_0{j}_{side}"].keyframe_insert("rotation_quaternion", frame=fr)
    # father's hand: chopsticks down (192.6), then the two taps (thanks)
    fr_ = math.radians(SET.SEATS["father"][2])
    ffwd = Vector((math.sin(fr_), -math.cos(fr_), 0))
    fleft = Vector((math.cos(fr_), math.sin(fr_), 0))
    ikf = SET.IK(fa, "r", S.first)
    ch = dress["chop_father"]
    bowl_p = Vector(dress["bowl_father"].location)
    ffing = (ffwd * 0.8 + fleft * 0.45 + Vector((0, 0, -0.62))).normalized()
    hold = bowl_p + Vector((0, 0, 0.14)) - fleft * 0.03
    rest = bowl_p + fleft * 0.12 - ffwd * 0.02
    tap = spot + Vector((-0.12, 0.13, 0.0))
    fw = lambda p, lift=0.0: p - ffing * 0.16 + Vector((0, 0, 0.0 + lift))
    ikf.palm(S.first, fw(hold), ffing, palm_dir=(-fleft.x, -fleft.y, -0.5))
    ikf.palm(f(192.1), fw(hold, -0.02), ffing, palm_dir=(-fleft.x, -fleft.y, -0.5))
    ikf.palm(f(192.6), fw(rest, 0.01), ffing, palm_dir=down)
    ikf.palm(f(192.95), fw(tap, 0.05), ffing, palm_dir=down)
    for t in (193.24, 193.70):
        ikf.palm(f(t) - 3, fw(tap, 0.035), ffing, palm_dir=down)
        ikf.palm(f(t), fw(tap), ffing, palm_dir=down)
        ikf.palm(f(t) + 4, fw(tap, 0.04), ffing, palm_dir=down)
    ikf.palm(f(194.3), fw(tap, 0.01), ffing, palm_dir=down)
    ikf.palm(S.last, fw(tap, 0.008), ffing, palm_dir=down)
    SET.two_fingers(fa, "r")
    for fr in (S.first, S.last):
        for fn in ("thumb", "index", "middle", "ring", "pinky"):
            for j in (1, 2, 3):
                fa.pose.bones[f"{fn}_0{j}_r"].keyframe_insert("rotation_quaternion", frame=fr)
    # chopsticks: in his hand until 192.6, then left on the table by the bowl
    sc.frame_set(S.first)
    hp = SET.hand_point(fa, "r", S.first, along=0.07)
    SET.orient(ch, hp, (ffing + Vector((0, 0, -0.6))).normalized(), Vector((0, 0, 1)))
    SET.carry(ch, fa, "hand_r", S.first, f(192.55), step=2)
    lie = Euler((0, math.radians(90), 0), "XYZ")
    lie.rotate(Euler((0, 0, math.atan2(ffwd.y, ffwd.x)), "XYZ"))
    ch.rotation_mode = "QUATERNION"
    SET.key_obj(ch, f(192.65), loc=rest + Vector((0, 0, 0.004)), quat=lie.to_quaternion())
    SET.key_obj(ch, S.last, loc=rest + Vector((0, 0, 0.004)), quat=lie.to_quaternion())
    for o in (ikr.tgt, ikl.tgt, ikf.tgt, ch):
        SET.fix_object_keys(o)
    # ------------------------------------------------------------ camera: top-down 3/4 from behind/between them
    aim = Vector((T.x + 0.09, T.y + 0.07, T.z))
    cam = Vector((T.x + 0.0, T.y + 0.56, T.z + 0.98))
    S.camera(lens=85, loc=cam, target=aim, fstop=3.2, focus=spot)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, -0.01, -0.005)))
