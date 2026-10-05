"""S35 138.18-142.55  The gift demonstrated. Medium, 50 mm, frontal, slightly low, static: Uncle Hai lifts the
bandoneon from the case, pulls the red scarf loose (the thin pale scar shows) and plays FLAT OUT, bellows to
their limit, eyes shut, his whole body in it. On 141.57 he stops, breathing, takes the pencil from behind
his ear and the notebook from his vest and writes on his knee."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import underpass as U

CASE_B = U.CASE_B


def build(S):
    env = U.build(S, state="night", rain=False, case=CASE_B)
    F = S.fi
    f_first, f_last = S.first, S.last
    H = U.hai_load(S, rot_deg=-90)
    hai = H["arm"]
    base = U.HAI_SEAT
    B = U.build_bandoneon()
    case = env["case"]

    # ---------------- instrument path: case -> lap, bellows phrases, closed and rested
    U.place_bando_on_lap(B, hai, open_L=0.24)
    U.orient_anchors(B)
    yaw = hai.rotation_euler.z
    lap_p = B["root"].location.copy()
    slot = case["slot"].matrix_world.translation.copy()
    ax = Vector((math.cos(yaw), math.sin(yaw), 0))
    in_case = slot - ax * 0.05 + Vector((0, 0, 0.115))

    def root_key(t, p, tilt=0.0, roll=0.0):
        B["root"].location = p
        B["root"].rotation_euler = (math.radians(roll), -math.radians(tilt), yaw)
        B["root"].keyframe_insert("location", frame=F(t))
        B["root"].keyframe_insert("rotation_euler", frame=F(t))

    up = Vector((0, 0, 1)); fwd = U.char_dir(hai, (0, -1, 0)); right = U.char_dir(hai, (-1, 0, 0))
    root_key(137.60, in_case.lerp(lap_p, 0.3) + up * 0.18, tilt=-4)
    root_key(137.98, in_case.lerp(lap_p, 0.7) + up * 0.12, tilt=-3)
    root_key(138.35, lap_p + up * 0.01, tilt=0)
    # playing: the left end rises as the bellows open; the whole instrument breathes with him
    play = [  # (t, L, tilt, lift)
        (137.60, 0.09, 0, 0), (138.35, 0.10, 0, 0), (138.95, 0.11, 0, 0),
        (139.40, 0.30, 4, 0.02), (139.70, 0.22, 2, 0.01), (140.40, 0.50, 9, 0.04),
        (141.00, 0.63, 13, 0.06), (141.30, 0.55, 11, 0.05), (141.57, 0.46, 8, 0.04),
        (141.75, 0.40, 6, 0.03), (142.05, 0.10, 0, 0.0), (143.10, 0.10, 0, 0.0)]
    for t, L, tilt, lift in play:
        U.bando_set(B, L, F(t))
        if t > 138.4:
            root_key(t, lap_p + up * (0.01 + lift) + right * (-0.015 * L), tilt=tilt, roll=0)
    for ob in [B["root"], B["bellows"], B["L"]] + [o for o, _ in B["corners"]]:
        A.set_interp(ob, "BEZIER", "AUTO")

    # ---------------- body (FK) -------------------------------------------------------------
    def pose(t, extra, hands=(0.35, 0.35)):
        A.reset_pose(hai)
        p = dict(base); p.update(extra)
        A.apply_pose(hai, p)
        A.hand_shape(hai, "l", hands[0], thumb=0.3); A.hand_shape(hai, "r", hands[1], thumb=0.3)
        A.key_pose(hai, F(t))

    lean_case = {"spine_01": ("rot", (10, 0, -8)), "spine_02": ("rot", (18, 0, -8)), "spine_03": ("rot", (12, 0, -5)),
                 "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (14, 0, -5))}
    pose(137.60, lean_case)
    pose(137.98, {"spine_02": ("rot", (9, 0, -3)), "spine_03": ("rot", (6, 0, 0)), "head": ("rot", (12, 0, 0))})
    pose(138.35, {"spine_02": ("rot", (7, 0, 0)), "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (8, 6, 0))})
    # the scarf: chin lifts a little as the right hand pulls it loose (a confession)
    pose(138.70, {"spine_03": ("rot", (0, 0, 0)), "neck_01": ("rot", (-4, 0, 0)), "head": ("rot", (-8, -6, 3))})
    pose(138.95, {"spine_02": ("rot", (5, 0, 0)), "neck_01": ("rot", (0, 0, 0)), "head": ("rot", (2, 0, 0))})
    # flat out: torso rides the bellows, head goes back on the full stretch
    pose(139.40, {"spine_02": ("rot", (10, 4, 2)), "spine_03": ("rot", (6, 4, 0)), "head": ("rot", (10, 8, -6))})
    pose(139.70, {"spine_02": ("rot", (12, 0, 0)), "spine_03": ("rot", (8, 0, 0)), "head": ("rot", (14, 0, 0))})
    pose(140.40, {"spine_01": ("rot", (-4, 0, 0)), "spine_02": ("rot", (2, 6, 4)), "spine_03": ("rot", (-2, 6, 2)),
                  "neck_01": ("rot", (-6, 0, 0)), "head": ("rot", (-10, 10, -8))})
    pose(141.00, {"spine_01": ("rot", (-8, 0, 0)), "spine_02": ("rot", (-6, 8, 6)), "spine_03": ("rot", (-6, 8, 3)),
                  "neck_01": ("rot", (-10, 0, 0)), "head": ("rot", (-18, 12, -10))})
    pose(141.30, {"spine_01": ("rot", (-6, 0, 0)), "spine_02": ("rot", (-3, 6, 4)), "spine_03": ("rot", (-3, 6, 2)),
                  "neck_01": ("rot", (-8, 0, 0)), "head": ("rot", (-14, 10, -8))})
    # stop on 141.57: breath caught, head drops forward
    pose(141.57, {"spine_02": ("rot", (6, 2, 0)), "spine_03": ("rot", (4, 2, 0)), "neck_01": ("rot", (6, 0, 0)),
                  "head": ("rot", (10, 4, 0))})
    pose(141.80, {"spine_02": ("rot", (9, 0, 0)), "spine_03": ("rot", (7, 0, 0)), "neck_01": ("rot", (8, 0, 0)),
                  "head": ("rot", (14, 0, 0))})
    # pencil from the ear: head tips slightly to his left
    pose(142.15, {"spine_02": ("rot", (6, -4, 0)), "spine_03": ("rot", (4, -4, 0)), "head": ("rot", (6, -6, 6))})
    # writing on the left knee: hunched, looking down to his left
    pose(142.55, {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", (14, -8, 0)), "spine_03": ("rot", (10, -6, 0)),
                  "neck_01": ("rot", (12, 0, 0)), "head": ("rot", (22, -10, 0))})
    pose(143.10, {"spine_01": ("rot", (4, 0, 0)), "spine_02": ("rot", (15, -8, 0)), "spine_03": ("rot", (11, -6, 0)),
                  "neck_01": ("rot", (13, 0, 0)), "head": ("rot", (24, -11, 0))})

    # breathing heave after the stop (spine_03 small oscillation layer)
    # (kept small; part of the pose keys above)

    # ---------------- fingers on the buttons (deterministic flutter) ----------------------------
    import random
    rnd = random.Random(35)
    for f in range(F(139.0), F(141.57), 3):
        for s in ("l", "r"):
            U.fingers(hai, s, {k: 0.25 + 0.35 * rnd.random() for k in ("index", "middle", "ring", "pinky")}, thumb=0.35)
            A.key_pose(hai, f, bones=U.finger_bones(s))

    # ---------------- face ----------------------------------------------------------------------
    A.key_expression(hai, F(137.60), "neutral")
    A.key_expression(hai, F(138.60), {"browInnerUp": 0.25, "mouthPressLeft": 0.3, "mouthPressRight": 0.3})
    A.key_expression(hai, F(139.05), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.35})
    A.key_expression(hai, F(140.40), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.7, "browDownLeft": 0.2,
                                      "browDownRight": 0.2, "mouthStretchLeft": 0.2, "mouthStretchRight": 0.2},
                     extra={"jawOpen": 0.12})
    A.key_expression(hai, F(141.10), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.9, "browDownLeft": 0.25,
                                      "browDownRight": 0.25, "mouthStretchLeft": 0.3, "mouthStretchRight": 0.3,
                                      "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3}, extra={"jawOpen": 0.18})
    A.key_expression(hai, F(141.57), {"eyeBlinkLeft": 0.6, "eyeBlinkRight": 0.6, "browInnerUp": 0.5}, extra={"jawOpen": 0.2})
    A.key_expression(hai, F(141.85), {"eyeBlinkLeft": 0.25, "eyeBlinkRight": 0.25, "browInnerUp": 0.3}, extra={"jawOpen": 0.1})
    A.key_expression(hai, F(142.40), {"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5, "eyeBlinkLeft": 0.2,
                                      "eyeBlinkRight": 0.2, "mouthPressLeft": 0.3, "mouthPressRight": 0.3},
                     extra={"jawOpen": 0.0})
    A.key_expression(hai, F(143.10), {"eyeLookDownLeft": 0.55, "eyeLookDownRight": 0.55, "eyeBlinkLeft": 0.2,
                                      "eyeBlinkRight": 0.2, "mouthPressLeft": 0.35, "mouthPressRight": 0.35},
                     extra={"jawOpen": 0.0})
    A.blinks(hai, F(137.6), F(138.95), seed=35)

    # ---------------- scarf loosened, scar revealed --------------------------------------------
    kb = H["scarf_key"]
    for t, v in ((137.60, 0.0), (138.58, 0.0), (138.88, 1.0), (143.10, 1.0)):
        kb.value = v; kb.keyframe_insert("value", frame=F(t))
    U.scar_visibility(H["scar"], F(138.70))

    # ---------------- hands: baked IK tracks ----------------------------------------------------
    tr, conr, crr, _ = U.free_target(hai, "r", pole_offset=(0.5, 0.35, -0.45))
    tl, conl, crl, _ = U.free_target(hai, "l", pole_offset=(0.5, 0.35, -0.45))
    knot = U.bone_point(hai, "neck_01", (-0.01, -0.085, -0.045), fingers_char=(0.3, 0.2, 1.0), palm_char=(0, 1, 0))
    knot_pull = U.bone_point(hai, "neck_01", (-0.04, -0.14, -0.13), fingers_char=(0.2, -0.1, 1.0), palm_char=(0.2, 1, 0))
    ear = U.bone_point(hai, "head", (-0.095, 0.01, 0.0), fingers_char=(0.2, 0.3, 1.0), palm_char=(1, 0, 0))
    pocket = U.bone_point(hai, "spine_03", (0.09, -0.12, 0.12), fingers_char=(0, 0, -1), palm_char=(-1, 0, 0))
    knee_hold = U.bone_point(hai, "thigh_l", (0.03, -0.075, -0.17), fingers_char=(-0.1, 0, -1), palm_char=(0, 1, 0))
    write = U.bone_point(hai, "thigh_l", (-0.07, -0.11, -0.2), fingers_char=(0.35, -0.2, -1), palm_char=(0.5, 1, 0))

    def scribble(f):
        t = (f - F(142.5)) / 24.0
        if t < 0:
            return (0, 0, 0)
        return (0.012 * math.sin(t * 19.0), 0.008 * math.sin(t * 9.0 + 1.0), 0.004 * abs(math.sin(t * 19.0)))

    U.bake_track(tr, [(F(137.6), F(138.40), B["r_anchor"]), (F(138.60), F(138.62), knot),
                      (F(138.86), F(138.86), knot_pull), (F(139.02), F(141.95), B["r_anchor"]),
                      (F(142.14), F(142.24), ear), (F(142.48), F(143.10), write)],
                 f_first, f_last, offset_fn=scribble)
    U.bake_track(tl, [(F(137.6), F(141.98), B["l_anchor"]), (F(142.14), F(142.22), pocket),
                      (F(142.42), F(143.10), knee_hold)], f_first, f_last)
    # hand shapes for the non-instrument beats
    for t, (cl, cr_) in ((138.50, (0.35, 0.55)), (138.62, (0.35, 0.75)), (138.90, (0.35, 0.7)), (139.00, (0.35, 0.35)),
                         (142.10, (0.5, 0.4)), (142.22, (0.6, 0.6)), (142.45, (0.3, 0.55))):
        U.fingers(hai, "l", {k: cl for k in ("index", "middle", "ring", "pinky")}, thumb=0.4)
        U.fingers(hai, "r", {k: cr_ for k in ("index", "middle", "ring", "pinky")}, thumb=0.5)
        A.key_pose(hai, F(t), bones=U.finger_bones("l") + U.finger_bones("r"))

    # ---------------- props: pencil (ear -> hand), notebook (vest -> hand -> knee) ---------------
    P = U.write_props(hai, F(142.30), F(142.30), F(142.50))
    U.swap_visible(H["pencil"], P["pen"], F(142.22))
    U.swap_visible(P["note_vest"], P["note_hand"], F(142.22))
    U.key_visible(P["note_hand"], [(F(142.22) - 1, False), (F(142.22), True), (F(142.44) - 1, True), (F(142.44), False)])
    U.key_visible(P["note_knee"], [(F(142.44) - 1, False), (F(142.44), True)])
    S.sc.frame_set(1)

    # ---------------- light: a face catchlight near the lens, dust breathed out of the bellows
    head = C.bone_world(hai, "head")
    cl = C.area_light("CATCH_hai", (U.HAI.x - 2.0, U.HAI.y + 0.25, 1.22), (head.x, head.y, head.z + 0.05), 3.0,
                      "#ffd7a8", 0.3)
    cl.data.volume_factor = 0.0
    K.dust("BELLOWS_dust", (U.HAI.x - 0.75, U.HAI.y - 0.8, 0.55), (U.HAI.x - 0.15, U.HAI.y + 0.2, 1.25), count=45,
           size=0.0011, color="#ffd9a8", strength=0.9, drift=0.03, seed=35)

    # ---------------- camera: medium, frontal, slightly low, static (tiny breathing drift)
    S.camera(lens=50, loc=(U.HAI.x - 2.75, U.HAI.y - 0.12, 0.86), target=(U.HAI.x - 0.15, U.HAI.y - 0.18, 0.88),
             fstop=4.0, focus=(head.x - 0.1, head.y, head.z - 0.05))
    S.cam_key(S.t0 - 0.5, loc=(U.HAI.x - 2.75, U.HAI.y - 0.12, 0.86))
    S.cam_key(S.t1 + 0.5, loc=(U.HAI.x - 2.72, U.HAI.y - 0.11, 0.865))
