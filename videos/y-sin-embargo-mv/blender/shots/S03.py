"""S03 (11.05-13.49) Intro B, first surge. Pressure / trapped.
Medium close 85 mm from the father's height, behind his right shoulder: Hsiao-yun at the dinner table over the
open exam workbook, tight headroom, the open shelf unit behind her like bars. The father's dark shoulder and his
phone-lit hand are cropped in the foreground; on 11.54 and 12.03 his two fingers tap twice on the workbook beside
her bowl (he never looks up from the phone). A flinch under her eyes; the pencil moves again."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K, props as P
import apartment as SET


def build(S):
    env = SET.build(S, state="night")
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    dress = SET.table_dinner(col, M, mother=False)
    # her open workbook in front of her, a second closed one under it
    x, y, r = SET.SEATS["her"]
    book = SET.open_book("TableBook", (x + 0.0, SET.T.y - 0.25, SET.T.z + 0.012), col, M, rot=math.radians(4), w=0.19, d=0.26)
    K.box("TableBook_under", (0.2, 0.27, 0.012), (x + 0.01, SET.T.y - 0.25, SET.T.z + 0.006), SET.book_mats()[1], col)
    # ------------------------------------------------------------ Hsiao-yun
    hy = S.char("hy17", loc=(x, y, 0), rot_deg=r)
    SET.char_home(hy, shoes_off=True)
    base = SET.seat(hy, x, y, r, lean=10)
    write = dict(base)
    write.update({"spine_02": ("rot", (10, 0, 0)), "spine_03": ("rot", (8, 0, 0)), "neck_01": ("rot", (8, 0, 2)),
                  "head": ("rot", (14, 0, 3)),
                  "upperarm_r": ("dir", (-0.22, -0.72, -0.62)), "lowerarm_r": ("dir", (0.4, -0.9, -0.08)),
                  "upperarm_l": ("dir", (0.28, -0.7, -0.62)), "lowerarm_l": ("dir", (-0.42, -0.9, -0.1))})

    def girl(fr, **over):
        p = dict(write)
        p.update(over)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "r", 0.55, thumb=0.5)
        A.hand_shape(hy, "l", 0.2, thumb=0.2)
        A.key_pose(hy, fr)
    girl(f(10.55))
    girl(f(11.0), lowerarm_r=("dir", (0.36, -0.92, -0.08)))
    # the hand arrives: she stops writing, a small flinch on each tap, head a hair lower
    girl(f(11.5), lowerarm_r=("dir", (0.34, -0.93, -0.06)), head=("rot", (15, 0, 3)))
    girl(f(11.62), lowerarm_r=("dir", (0.34, -0.93, -0.05)), head=("rot", (17, 0, 2)), neck_01=("rot", (9, 0, 2)))
    girl(f(12.1), lowerarm_r=("dir", (0.34, -0.93, -0.05)), head=("rot", (18, 0, 2)), neck_01=("rot", (10, 0, 2)))
    # obedience: the pencil moves again (small writing strokes)
    for k, t in enumerate((12.45, 12.7, 12.95, 13.2, 13.45, 13.7, 13.99)):
        dx = 0.05 if k % 2 else -0.02
        girl(f(t), lowerarm_r=("dir", (0.38 + dx, -0.9, -0.1)), head=("rot", (18, 0, 2 + (k % 2))), neck_01=("rot", (10, 0, 2)))
    pen = SET.pencil("Pencil", col, M)
    SET.pencil_in_hand(pen, hy, f(10.55), SET.T.z + 0.018, toward=(0.15, 1, 0))
    # face: eyes down on the book, tired, lips pressed; flinch (squint + brow) on the taps
    look = {"eyeLookDownLeft": 0.55, "eyeLookDownRight": 0.55}
    A.key_expression(hy, f(10.55), "tired", 0.5, extra=look)
    A.key_expression(hy, f(11.45), "tired", 0.5, extra=look)
    for t in (11.54, 12.03):
        A.key_expression(hy, f(t) + 1, {"eyeSquintLeft": 0.45, "eyeSquintRight": 0.45, "browDownLeft": 0.25, "browDownRight": 0.25,
                                        "mouthPressLeft": 0.35, "mouthPressRight": 0.35, "eyeBlinkLeft": 0.55, "eyeBlinkRight": 0.55}, 1.0, extra=look)
        A.key_expression(hy, f(t) + 6, "lips_pressed", 0.6, extra=look)
    A.key_expression(hy, f(12.6), "lips_pressed", 0.5, extra=dict(look, eyeLookDownLeft=0.62, eyeLookDownRight=0.62))
    A.key_expression(hy, f(13.99), "lips_pressed", 0.45, extra=dict(look, eyeLookDownLeft=0.62, eyeLookDownRight=0.62))
    A.blinks(hy, f(12.4), S.last, seed=5)
    # ------------------------------------------------------------ the father (foreground shoulder, phone, the taps)
    fx, fy, fr_ = SET.SEATS["father"]
    fa = S.char("father", loc=(fx, fy, 0), rot_deg=fr_)
    SET.char_home(fa, shoes_off=False)
    fbase = SET.seat(fa, fx, fy, fr_, lean=12)
    phone_pose = dict(fbase)
    phone_pose.update({"spine_02": ("rot", (8, 0, 0)), "spine_03": ("rot", (6, 0, 0)), "neck_01": ("rot", (14, 0, 0)), "head": ("rot", (18, 0, 0)),
                       "upperarm_r": ("dir", (-0.25, -0.25, -1)), "lowerarm_r": ("dir", (0.45, -0.8, 0.42)),
                       "upperarm_l": ("dir", (0.2, -0.1, -1)), "lowerarm_l": ("dir", (-0.15, -0.9, -0.2))})
    def dad(fr, lean=0.0):
        p = dict(phone_pose)
        p.update({"spine_01": ("rot", (12 + lean * 0.4, 0, 0)), "spine_02": ("rot", (8 + lean, 0, -lean * 0.3)),
                  "spine_03": ("rot", (6 + lean * 0.6, 0, -lean * 0.3)), "neck_01": ("rot", (14 - lean * 0.5, 0, 0)),
                  "head": ("rot", (18 - lean * 0.4, 0, lean * 0.3))})
        A.apply_pose(fa, p)
        A.hand_shape(fa, "r", 0.45, thumb=0.3)
        SET.two_fingers(fa, "l")
        A.key_pose(fa, fr)
    dad(S.first)
    dad(f(11.15))
    dad(f(11.45), 16)
    dad(f(12.15), 17)
    dad(f(12.7), 2)
    dad(S.last, 0)
    SET.glasses(fa)
    # his right hand holds the phone low at the table edge, past his right side, so it shows in the foreground
    ikp = SET.IK(fa, "r", S.first)
    sc.frame_set(S.first)
    rr0 = math.radians(fr_)
    fwd0 = Vector((math.sin(rr0), -math.cos(rr0), 0))
    right0 = Vector((-math.cos(rr0), -math.sin(rr0), 0))
    shr = C.bone_world(fa, "upperarm_r")
    pw = shr + fwd0 * 0.3 + right0 * 0.03 + Vector((0, 0, -0.16))
    fing = (fwd0 * 0.7 - right0 * 0.7).normalized()
    ikp.palm(S.first, pw, fing, palm_dir=(0.0, 0.0, 1.0))
    ikp.palm(S.last, pw + Vector((0, 0, 0.004)), fing, palm_dir=(0.0, 0.0, 1.0))
    sc.frame_set(S.first)
    ph = P.phone("FatherPhone", screen_color="#a9c8ff", screen_strength=2.6, col=col)
    face = SET.face_point(fa, S.first)
    hpos = SET.hand_point(fa, "r", S.first, along=0.07)
    SET.orient(ph, hpos + Vector((0, 0, 0.03)), (face - hpos).normalized(), fing)
    A.attach(ph, fa, "hand_r")
    pl = C.point_light("PhoneGlow", hpos + (face - hpos).normalized() * 0.12, 1.5, "#8fb4ff", 0.03)
    pl.data.volume_factor = 0.0
    # the taps: left hand IK onto the workbook corner beside her bowl
    ik = SET.IK(fa, "l", S.first)
    tap = Vector((x - 0.07, SET.T.y - 0.14, SET.T.z + 0.018))
    sc.frame_set(f(11.15))
    h0 = SET.hand_point(fa, "l", f(11.15), along=0.0)
    ik.at(f(11.15), loc=h0, infl=0.0)
    sh = C.bone_world(fa, "upperarm_l")
    reach = (tap - sh)
    reach.z = 0
    reach.normalize()
    fing = (reach * 0.85 + Vector((0, 0, -0.5))).normalized()      # fingers angled down onto the page
    wrist = lambda p, lift=0.0: p - fing * 0.15 + Vector((0, 0, 0.025 + lift))
    ik.cr.influence = 0.0
    A.key_value(ik.cr, "influence", f(11.15), 0.0)
    ik.palm(f(11.42), wrist(tap, 0.05), fing, infl=1.0, rot_infl=1.0)
    for t in (11.54, 12.03):
        ik.palm(f(t) - 2, wrist(tap, 0.035), fing)
        ik.palm(f(t), wrist(tap), fing)
        ik.palm(f(t) + 4, wrist(tap, 0.04), fing)
    ik.palm(f(12.4), wrist(tap, 0.07) + Vector((-0.04, 0.1, 0.0)), fing, infl=1.0, rot_infl=1.0)
    ik.at(f(12.8), infl=0.0, rot_infl=0.0)
    SET.fix_object_keys(ik.tgt)
    # ------------------------------------------------------------ camera: behind his right shoulder, his height
    hf = SET.face_point(hy, f(11.6))
    fh = SET.face_point(fa, S.first)
    rr = math.radians(fr_)
    back = Vector((-math.sin(rr), math.cos(rr), 0))
    right = Vector((-math.cos(rr), -math.sin(rr), 0))
    cam = Vector((-3.2, 4.62, 1.52))
    S.camera(lens=85, loc=cam, target=Vector((hf.x, hf.y + 0.05, 0.9)), fstop=2.0, focus=hf)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((0.0, 0.0, -0.01)))
    SET.catchlight(S, hy, energy=0.6, dist=0.5, side=0.1, up=0.05)
