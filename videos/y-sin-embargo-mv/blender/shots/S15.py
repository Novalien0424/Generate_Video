"""S15 (54.34-58.40) Instrumental verse. The clock set; the call hidden again.
Her desk under the cold LED lamp, medium 50 mm, three-quarter, slightly high, the rain-blue window behind.
Hsiao-yun takes the folded flyer from her skirt pocket, unfolds it on the desk and smooths it flat with both
palms (longing): the microphone image. She looks at it - rack focus from the flyer to her face on 56.33. Then
(fear) she slides it under the closed exam workbook and opens the book on top of it."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="night")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    # the desk's open exam book is replaced by a closed one she will open
    for o in [o for o in bpy.data.objects if o.name.startswith("ExamBook")]:
        o.hide_render = True
        o.hide_viewport = True
    D = SET.DESK
    book, cover = SET.closed_book("Exam", (D.x + 0.17, D.y - 0.06, D.z), col, M, rot=math.radians(-6))
    x, y, r = SET.DESK_CHAIR
    hy = S.char("hy17", loc=(x, y, 0), rot_deg=r)
    SET.char_home(hy, shoes_off=True)
    base = SET.seat(hy, x, y, r, lean=6)

    def girl(fr, head=(18, 0, 0), sp=(8, 0, 0), extra=None):
        p = dict(base)
        p.update({"spine_02": ("rot", sp), "spine_03": ("rot", (6, 0, 0)), "neck_01": ("rot", (8, 0, 0)), "head": ("rot", head)})
        if extra:
            p.update(extra)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "l", 0.15, thumb=0.2)
        A.hand_shape(hy, "r", 0.15, thumb=0.2)
        A.key_pose(hy, fr)
    girl(S.first, head=(10, 0, -6))
    girl(f(54.7), head=(14, 0, -4))
    girl(f(55.4), head=(20, 0, 0), sp=(10, 0, 0))
    girl(f(56.0), head=(22, 0, 2), sp=(10, 0, 0))
    girl(f(56.33), head=(21, 2, 3), sp=(9, 0, 0))
    girl(f(56.95), head=(21, 2, 3), sp=(9, 0, 0))
    girl(f(57.3), head=(18, 0, -2), sp=(11, 0, 0))
    girl(f(58.1), head=(20, 0, 0), sp=(11, 0, 0))
    girl(S.last, head=(21, 0, 0), sp=(11, 0, 0))
    # ------------------------------------------------------------ the flyer: folded -> unfolded -> smoothed -> under the book
    flat, folded, tiny = SET.flyer_pair(col)
    SET.key_visible(tiny, S.first, False)
    on_desk = Vector((D.x - 0.05, D.y - 0.17, D.z + 0.002))
    under = Vector((D.x + 0.09, D.y - 0.09, D.z + 0.0008))
    pocket = Vector((x + 0.17, y - 0.12, 0.52))
    t_unfold0, t_unfold1 = 54.95, 55.45
    # folded: from the pocket (right hip) up to the desk
    folded.rotation_euler = (0, 0, math.radians(-10))
    SET.key_obj(folded, S.first, loc=pocket)
    SET.key_obj(folded, f(54.35), loc=pocket + Vector((0.0, 0.08, 0.1)))
    SET.key_obj(folded, f(t_unfold0), loc=on_desk + Vector((0, 0, 0.002)))
    SET.key_visible(folded, S.first, True)
    SET.key_visible(folded, f(t_unfold0), False)
    # flat: appears at the folded footprint and opens out (two folds), then lies flat
    flat.rotation_euler = (0, 0, math.radians(-4))
    SET.key_visible(flat, S.first, False)
    SET.key_visible(flat, f(t_unfold0), True)
    SET.key_obj(flat, f(t_unfold0), loc=on_desk, scale=(0.5, 0.5, 1))
    SET.key_obj(flat, f((t_unfold0 + t_unfold1) / 2), loc=on_desk, scale=(1.0, 0.5, 1))
    SET.key_obj(flat, f(t_unfold1), loc=on_desk, scale=(1.0, 1.0, 1))
    SET.key_obj(flat, f(57.25), loc=on_desk, scale=(1, 1, 1))
    SET.key_obj(flat, f(57.75), loc=under, scale=(1, 1, 1))
    SET.key_obj(flat, S.last, loc=under, scale=(1, 1, 1))
    SET.fix_object_keys(folded)
    SET.fix_object_keys(flat)
    # the book lifts a hair as the flyer slides under it, and its cover opens on top (58.0-58.5)
    SET.key_obj(book, f(57.2), loc=book.location.copy())
    SET.key_obj(book, f(57.5), loc=book.location + Vector((0, 0, 0.012)))
    SET.key_obj(book, f(57.8), loc=book.location + Vector((0, 0, 0.0018)))
    SET.key_obj(cover, f(58.0), rot=(0, 0, 0))
    SET.key_obj(cover, f(58.25), rot=(0, math.radians(-95), 0))
    SET.key_obj(cover, f(58.55), rot=(0, math.radians(-178), 0))
    SET.fix_object_keys(book)
    SET.fix_object_keys(cover)
    # ------------------------------------------------------------ hands (IK): pocket, unfold, smooth, slide, open
    ikl = SET.IK(hy, "l", S.first)
    ikr = SET.IK(hy, "r", S.first)
    down = (0, 0, -1)
    fw = Vector((0.0, 1.0, -0.35)).normalized()
    sc.frame_set(S.first)
    hr0 = SET.hand_point(hy, "r", S.first, along=0.0)
    hl0 = SET.hand_point(hy, "l", S.first, along=0.0)
    ikr.at(S.first, loc=hr0, infl=0.0)
    ikr.palm(f(54.3), pocket + Vector((0.0, 0.0, 0.05)), (0, 0.3, -1), palm_dir=(-1, 0, 0))
    ikr.palm(f(54.8), on_desk + Vector((0.06, -0.12, 0.05)), fw, palm_dir=down)
    ikl.palm(f(54.6), hl0 + Vector((0, 0.15, 0.1)), fw, palm_dir=down, infl=0.6, rot_infl=0.6)
    ikl.palm(f(54.9), on_desk + Vector((-0.05, -0.13, 0.04)), fw, palm_dir=down)
    # unfold: hands draw apart (x), then up the page (y)
    ikl.palm(f(55.2), on_desk + Vector((-0.08, -0.13, 0.035)), fw, palm_dir=down)
    ikr.palm(f(55.2), on_desk + Vector((0.08, -0.13, 0.035)), fw, palm_dir=down)
    # smoothing: palms slide outward over the page, twice
    for k, t in enumerate((55.6, 55.9, 56.2)):
        s_ = 1 if k % 2 == 0 else 0.4
        ikl.palm(f(t), on_desk + Vector((-0.04 - 0.05 * s_, -0.1, 0.03)), fw, palm_dir=down)
        ikr.palm(f(t), on_desk + Vector((0.04 + 0.05 * s_, -0.1, 0.03)), fw, palm_dir=down)
    # she looks at it: hands rest at the bottom corners
    ikl.palm(f(56.95), on_desk + Vector((-0.07, -0.16, 0.03)), fw, palm_dir=down)
    ikr.palm(f(56.95), on_desk + Vector((0.07, -0.16, 0.03)), fw, palm_dir=down)
    # slide it under the book: left hand lifts the book edge, right hand pushes the flyer
    bk = Vector(book.location)
    ikl.palm(f(57.3), bk + Vector((-0.12, -0.08, 0.04)), (0.6, 0.6, -0.4), palm_dir=down)
    ikr.palm(f(57.25), on_desk + Vector((0.0, -0.12, 0.03)), fw, palm_dir=down)
    ikr.palm(f(57.75), under + Vector((-0.06, -0.14, 0.035)), fw, palm_dir=down)
    # open the cover: right hand takes the cover's right edge and lays it over to the left
    ikr.palm(f(58.0), bk + Vector((0.1, -0.05, 0.04)), fw, palm_dir=down)
    ikr.palm(f(58.25), bk + Vector((0.0, -0.05, 0.16)), (0, 0.6, -0.5), palm_dir=(-1, 0, -0.3))
    ikr.palm(f(58.55), bk + Vector((-0.2, -0.05, 0.05)), fw, palm_dir=down)
    ikl.palm(f(58.3), bk + Vector((-0.12, -0.12, 0.04)), fw, palm_dir=down)
    ikr.palm(S.last, bk + Vector((-0.08, -0.14, 0.035)), fw, palm_dir=down)
    ikl.palm(S.last, bk + Vector((-0.24, -0.12, 0.035)), fw, palm_dir=down)
    for t in (ikl.tgt, ikr.tgt):
        SET.fix_object_keys(t)
    # ------------------------------------------------------------ face
    look_dn = {"eyeLookDownLeft": 0.6, "eyeLookDownRight": 0.6}
    A.key_expression(hy, S.first, "tired", 0.4, extra=look_dn)
    A.key_expression(hy, f(55.4), "soft", 0.8, extra=dict(look_dn, browInnerUp=0.3))
    A.key_expression(hy, f(56.33), "wonder", 0.7, extra=dict(look_dn, mouthSmileLeft=0.1, mouthSmileRight=0.1))
    A.key_expression(hy, f(56.95), "wonder", 0.6, extra=look_dn)
    A.key_expression(hy, f(57.3), "fear", 0.45, extra=dict(look_dn, mouthPressLeft=0.4, mouthPressRight=0.4))
    A.key_expression(hy, f(58.2), "lips_pressed", 0.6, extra=look_dn)
    A.key_expression(hy, S.last, "tired", 0.5, extra=look_dn)
    A.blinks(hy, S.first, S.last, seed=15)
    # ------------------------------------------------------------ camera: 3/4 from her front-right, slightly high
    face = SET.face_point(hy, f(56.33))
    cam = Vector((2.05, 5.0, 1.5))
    aim = Vector((0.92, 4.62, 0.9))
    S.camera(lens=50, loc=cam, target=aim, fstop=2.0)
    fo = bpy.data.objects.new("FocusPull", None)
    col.objects.link(fo)
    S.cam.data.dof.focus_object = fo
    SET.key_obj(fo, S.first, loc=on_desk)
    SET.key_obj(fo, f(56.0), loc=on_desk)
    SET.key_obj(fo, f(56.6), loc=face)
    SET.key_obj(fo, f(57.2), loc=face)
    SET.key_obj(fo, f(57.6), loc=on_desk + Vector((0.1, 0.05, 0.0)))
    SET.key_obj(fo, S.last, loc=on_desk + Vector((0.1, 0.05, 0.0)))
    SET.fix_object_keys(fo)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((-0.012, -0.006, -0.004)))
    SET.catchlight(S, hy, energy=0.5, dist=0.5, side=0.1, up=0.06)
    env["L"]["lamp"].data.energy = 34.0
