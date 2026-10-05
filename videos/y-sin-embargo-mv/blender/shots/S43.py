"""S43 (178.00-182.18) Coda vocal: soft, ethereal, heard through a phone speaker in Taipei.
Taipei, the next morning (her night is their breakfast). Close, 50 mm, from the parents' side, slightly high:
the father's phone propped LANDSCAPE against the soy-sauce bottle, its screen showing Hsiao-yun small on the gold
stage, singing (the hero of the frame); the first daylight of the film lays the grille's warm bars across the
table. The mother's hands set a plate of cut fruit beside the phone, as always, for the daughter who is not
there. Rack focus from the screen to her hands."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="morning")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    T = SET.T
    dress = SET.coda_table(S, env, fruit=False)
    # the father, seated, out of frame left except his hand by his bowl; the mother standing at the table's east side
    fx, fy, fr_ = SET.SEATS["father"]
    fa = S.char("father", loc=(fx, fy, 0), rot_deg=fr_)
    SET.temple_grey(fa, 0.3, grey="#9a958e")
    fbase = SET.seat(fa, fx, fy, fr_, lean=10)
    p = dict(fbase)
    p.update({"spine_02": ("rot", (8, 0, 0)), "head": ("rot", (18, 6, 0)),
              "upperarm_l": ("dir", (0.2, -0.15, -1)), "lowerarm_l": ("dir", (-0.1, -0.85, -0.6)),
              "upperarm_r": ("dir", (-0.2, -0.15, -1)), "lowerarm_r": ("dir", (0.1, -0.85, -0.6))})
    A.apply_pose(fa, p)
    A.key_pose(fa, S.first)
    A.key_pose(fa, S.last)
    mo = S.char("mother", loc=(T.x + 0.62, T.y - 0.08, 0), rot_deg=-105)
    SET.char_home(mo, hair_grey=0.62)
    def mom(fr, sp=(10, 0, 0), head=(20, 0, 0)):
        A.apply_pose(mo, {"spine_01": ("rot", (6, 0, 0)), "spine_02": ("rot", sp), "head": ("rot", head), **SET.ARMS_DOWN})
        A.hand_shape(mo, "l", 0.45, thumb=0.3)
        A.hand_shape(mo, "r", 0.45, thumb=0.3)
        A.key_pose(mo, fr)
    mom(S.first)
    mom(f(179.6), sp=(18, 0, 0), head=(24, 0, 0))
    mom(f(180.8), sp=(16, 0, 0), head=(24, 0, 0))
    mom(S.last, sp=(12, 0, 0), head=(22, 0, 0))
    # the plate: in from frame left-top (her side), down beside the phone on 180.21 (the breakdown)
    plate = SET.fruit_plate("CodaFruit", (0, 0, 0), col, M, seed=31)
    put = Vector((T.x + 0.19, T.y - 0.12, T.z))
    start = put + Vector((0.26, 0.02, 0.18))
    ikl = SET.IK(mo, "l", S.first)
    ikr = SET.IK(mo, "r", S.first)
    path = [(S.first, start, 1.0), (f(178.6), start + Vector((-0.05, 0, -0.02)), 1.0), (f(179.7), put + Vector((0.02, 0, 0.04)), 1.0),
            (f(180.21), put, 1.0), (f(180.6), put, 1.0)]
    rr = math.radians(-105)
    mfwd = Vector((math.sin(rr), -math.cos(rr), 0))
    mleft = Vector((math.cos(rr), math.sin(rr), 0))
    for fr, c, infl in path:
        SET.key_obj(plate, fr, loc=c)
        ikl.palm(fr, c + mleft * 0.16 - mfwd * 0.05 + Vector((0, 0, 0.025)), (mfwd * 0.7 - mleft * 0.3 + Vector((0, 0, -0.5))).normalized(), palm_dir=-mleft, infl=infl, rot_infl=infl)
        ikr.palm(fr, c - mleft * 0.16 - mfwd * 0.05 + Vector((0, 0, 0.025)), (mfwd * 0.7 + mleft * 0.3 + Vector((0, 0, -0.5))).normalized(), palm_dir=mleft, infl=infl, rot_infl=infl)
    SET.key_obj(plate, S.last, loc=put)
    away = put + mfwd * -0.25 + Vector((0, 0, 0.12))
    ikl.palm(f(181.3), away + mleft * 0.12, mfwd, palm_dir=(0, 0, -1), infl=0.6, rot_infl=0.6)
    ikr.palm(f(181.3), away - mleft * 0.12, mfwd, palm_dir=(0, 0, -1), infl=0.6, rot_infl=0.6)
    ikl.at(f(181.8), infl=0.0, rot_infl=0.0)
    ikr.at(f(181.8), infl=0.0, rot_infl=0.0)
    for o in (plate, ikl.tgt, ikr.tgt):
        SET.fix_object_keys(o)
    # ------------------------------------------------------------ camera: between the parents' places, slightly high
    scr = dress["screen"]
    cam = Vector((T.x + 0.17, T.y + 0.62, T.z + 0.44))
    aim = Vector((T.x + 0.09, T.y - 0.06, T.z + 0.05))
    S.camera(lens=50, loc=cam, target=aim, fstop=2.0)
    fo = bpy.data.objects.new("FocusPull", None)
    col.objects.link(fo)
    S.cam.data.dof.focus_object = fo
    SET.key_obj(fo, S.first, loc=scr)
    SET.key_obj(fo, f(179.3), loc=scr)
    SET.key_obj(fo, f(180.1), loc=put + Vector((0, 0, 0.03)))
    SET.key_obj(fo, S.last, loc=put + Vector((0, 0, 0.03)))
    SET.fix_object_keys(fo)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, -0.01, -0.004)))
