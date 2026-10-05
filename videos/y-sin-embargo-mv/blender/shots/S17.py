"""S17 (62.95-67.43) Instrumental verse. A costly choice; love shown by her.
Later. Medium wide, 35 mm, from the corridor through its door frame into the dining room: the father asleep at
the table over the tuition envelope, glasses up on his forehead, phone face-down. Hsiao-yun (school jacket on,
her shoes in her hand) comes along the corridor with a thief's care, stops at the table, looks at him, reaches up
and pulls the cord: the fluorescent ring dies over 14 frames and the room falls to the corridor's cold spill and
the rice cooker's orange pilot light. Then she goes on toward the front door (frame left)."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K, props as P
import apartment as SET

PULL = 65.95


def build(S):
    env = SET.build(S, state="night", hall_light=True)
    sc = S.sc
    f = S.fi
    col, M = env["col"], env["M"]
    T = SET.T
    # ------------------------------------------------------------ the father asleep over the envelope
    fx, fy, fr_ = SET.SEATS["father"]
    fa = S.char("father", loc=(fx, fy, 0), rot_deg=fr_)
    SET.char_home(fa)
    base = SET.seat(fa, fx, fy, fr_, lean=16)
    rr = math.radians(fr_)
    fwd = Vector((math.sin(rr), -math.cos(rr), 0))
    left = Vector((math.cos(rr), math.sin(rr), 0))
    sl = dict(base)
    sl.update({"spine_02": ("rot", (26, 0, 0)), "spine_03": ("rot", (18, 0, 0)), "neck_01": ("rot", (10, 0, 0)),
               "head": ("rot", (6, 30, 38)), "clavicle_l": ("rot", (0, 0, 0)), "clavicle_r": ("rot", (0, 0, 0))})
    for k, fr in enumerate(range(S.first, S.last + 1, 40)):
        b = 1.2 if k % 2 else 0.0
        p = dict(sl)
        p["spine_03"] = ("rot", (18 - b, 0, 0))
        A.apply_pose(fa, p)
        A.hand_shape(fa, "l", 0.3, thumb=0.2)
        A.hand_shape(fa, "r", 0.35, thumb=0.2)
        A.key_pose(fa, fr)
    sc.frame_set(S.first)
    pel = C.bone_world(fa, "pelvis")
    arms_c = Vector((pel.x, pel.y, T.z)) + fwd * 0.46
    ikl = SET.IK(fa, "l", S.first)
    ikr = SET.IK(fa, "r", S.first)
    for fr in (S.first, S.last):
        ikl.palm(fr, arms_c - left * 0.12 + Vector((0, 0, 0.06)), (-left * 0.9 + fwd * 0.2).normalized(), palm_dir=(0, 0, -1))
        ikr.palm(fr, arms_c + left * 0.14 + fwd * 0.05 + Vector((0, 0, 0.035)), (left * 0.9 + fwd * 0.15).normalized(), palm_dir=(0, 0, -1))
    A.key_expression(fa, S.first, {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "jawOpen": 0.14, "mouthFrownLeft": 0.1, "mouthFrownRight": 0.1}, 1.0)
    A.key_expression(fa, S.last, {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "jawOpen": 0.17, "mouthFrownLeft": 0.1, "mouthFrownRight": 0.1}, 1.0)
    SET.glasses(fa)
    envl = SET.envelope("Envelope", (arms_c.x + fwd.x * 0.02, arms_c.y + fwd.y * 0.02, T.z), 0, col, M)
    envl.rotation_euler.z = math.atan2(left.y, left.x)
    ph = P.phone("FatherPhone", screen_color="#000000", screen_strength=0.0, col=col)
    ph.location = arms_c + left * 0.3 + fwd * 0.06 + Vector((0, 0, 0.0045))
    ph.rotation_euler = (math.pi, 0, math.atan2(fwd.y, fwd.x) + 0.3)      # face-down
    SET.table_dinner(col, M, her=False, father=False, mother=False, dishes=False)
    # ------------------------------------------------------------ Hsiao-yun: corridor -> table -> pull -> toward the door
    hy = S.char("hy17", loc=(0, 0, 0), rot_deg=-114)
    SET.char_home(hy, shoes_off=True, top_color="#1d2638")
    # her own chair is tucked in under the table (she has left it); she passes south of it and stops at the
    # table's west side, the father visible to her right, the pull cord within reach
    ch = env["chairs"]["her"]
    ch.location.y += 0.17
    ch.rotation_euler.z += math.radians(6)
    stop = Vector((-2.22, 2.82, 0))
    f0, f1 = SET.walk(hy, -18, "82_08", 9.5, 3.3, None, 246, speed=1.0, end_xy=(stop.x, stop.y))
    f_arr = int(round(f1)) + 5
    # stop: settle facing the cord / the father, a look, the reach, the pull
    SET.settle(hy, f_arr, yaw_deg=-108)

    def girl(fr, sp=(4, 0, 0), head=(6, 0, 0), extra=None):
        p = {"spine_02": ("rot", sp), "head": ("rot", head), **SET.ARMS_DOWN}
        if extra:
            p.update(extra)
        A.apply_pose(hy, p)
        A.hand_shape(hy, "l", 0.6, thumb=0.5)
        A.hand_shape(hy, "r", 0.25, thumb=0.2)
        A.key_pose(hy, fr)
    girl(f_arr, head=(8, 14, 0))
    girl(f(65.5), head=(16, 36, -4))               # she looks at him
    girl(f(PULL) - 2, sp=(2, 0, 0), head=(-8, 0, 4))
    girl(f(PULL) + 8, sp=(2, 0, 0), head=(-4, 0, 6))
    girl(f(66.6), head=(14, 34, -4))               # one more look in the dark
    t_go = 66.9
    girl(f(t_go), head=(4, 0, -10))
    SET.settle(hy, f(t_go), yaw_deg=53)
    girl(f(t_go) + 8, head=(2, 0, -4))
    p_out = SET.body_axes(hy, f(t_go) + 8)[0]
    SET.walk(hy, f(t_go) + 11, "82_08", 9.5, 1.6, (p_out.x, p_out.y), 299, speed=0.9)
    # the pull: right hand up to the cord knob, down 4 cm, release
    knob, cord = env["cord_knob"], env["cord"]
    kp = env["cord_pull"]
    ikr_h = SET.IK(hy, "r", S.first)
    sc.frame_set(f(65.5))
    h0 = SET.hand_point(hy, "r", f(65.5), along=0.0)
    ikr_h.at(f(65.5), loc=h0, infl=0.0)
    grip = lambda p: p + Vector((0.0, 0.0, -0.075))
    ikr_h.palm(f(PULL) - 6, grip(kp + Vector((0.04, -0.06, 0.02))), (0, 0, 1), palm_dir=(-0.5, 0.8, 0), infl=1.0, rot_infl=1.0)
    ikr_h.palm(f(PULL) - 1, grip(kp), (0, 0, 1), palm_dir=(-0.5, 0.8, 0))
    ikr_h.palm(f(PULL) + 3, grip(kp + Vector((0, 0, -0.045))), (0, 0, 1), palm_dir=(-0.5, 0.8, 0))
    ikr_h.palm(f(PULL) + 7, grip(kp + Vector((0.02, -0.06, -0.02))), (0, 0, 1), palm_dir=(-0.5, 0.8, 0))
    ikr_h.at(f(PULL) + 16, infl=0.0, rot_infl=0.0)
    SET.fix_object_keys(ikr_h.tgt)
    for o, dz in ((knob, 0.0), (cord, 0.0)):
        z0 = o.location.z
        SET.key_obj(o, f(PULL) - 1, loc=(o.location.x, o.location.y, z0))
        SET.key_obj(o, f(PULL) + 3, loc=(o.location.x, o.location.y, z0 - 0.045))
        SET.key_obj(o, f(PULL) + 6, loc=(o.location.x, o.location.y, z0))
        SET.key_obj(o, f(PULL) + 9, loc=(o.location.x, o.location.y, z0 - 0.006))
        SET.key_obj(o, f(PULL) + 12, loc=(o.location.x, o.location.y, z0))
        SET.fix_object_keys(o)
    # the light dies over 14 frames (a starter tube fading, not a cut)
    a, b = f(PULL) + 2, f(PULL) + 16
    SET.fade_light(env["L"]["ring"], a, b, 150.0, 0.0)
    SET.fade_light(env["L"]["ring_up"], a, b, 25.0, 0.0)
    SET.fade_emission(env["ring_tube_mat"], a, b, 9.0, 0.0)
    # her shoes in her left hand (carried low), baked to the hand
    shoes = []
    for k in range(2):
        s_ = SET.shoe(f"HerShoe{k}", "flat", col, M, 0.23)
        shoes.append(s_)
    ikl_h = SET.IK(hy, "l", S.first)
    for fr in list(range(S.first, S.last + 1, 2)):
        p, fwd_h, left_h = SET.body_axes(hy, fr)
        hp = p + left_h * 0.2 + fwd_h * 0.04 + Vector((0, 0, -0.08))
        ikl_h.palm(fr, hp, Vector((0, 0, -1)), palm_dir=-left_h)
        for k, s_ in enumerate(shoes):
            s_.rotation_mode = "XYZ"
            yaw = math.atan2(fwd_h.y, fwd_h.x)
            s_.rotation_euler = Euler((math.radians(-90), 0, yaw + math.pi / 2), "XYZ")
            s_.keyframe_insert("rotation_euler", frame=fr)
            SET.key_obj(s_, fr, loc=hp + Vector((0, 0, -0.2)) + left_h * (0.015 + 0.035 * k) - fwd_h * 0.03)
    for o in shoes + [ikl_h.tgt]:
        SET.fix_object_keys(o)
    A.blinks(hy, S.first, S.last, seed=17)
    A.key_expression(hy, S.first, "soft", 0.5)
    A.key_expression(hy, f(65.4), "soft", 1.0, extra={"browInnerUp": 0.3})
    A.key_expression(hy, f(66.6), "sad", 0.4, extra={"mouthSmileLeft": 0.08, "mouthSmileRight": 0.08})
    # ------------------------------------------------------------ camera: in the corridor, through its door frame
    cam = Vector((0.36, 1.33, 1.5))
    aim = Vector((-1.8, 3.25, 0.98))
    S.camera(lens=35, loc=cam, target=aim, fstop=4.0, focus=Vector((-1.6, 3.1, 1.1)))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Vector((-0.01, 0.0, -0.005)))
    spill = C.area_light("Corr_spill", (0.9, 1.7, 2.4), (-2.0, 2.9, 0.9), 60.0, "#b6ccd6", 0.8)
    spill.data.volume_factor = 0.0
