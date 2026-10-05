"""N04 (129.64-132.00) THE COLLISION at Uncle Hai's corner. Low wide, 35 mm, static, from the plaza: Uncle Hai plays
softly under the streetlamp over the cassette recorder in his open case on a stool (red light on); the six umbrella
listeners of N05-N10 stand around. He turns at the sound of running; she rounds the arcade's last pillar at speed and
slams into his right shoulder on 130.59; he staggers two steps and keeps the bandoneon; the stool and case go over;
the recorder tumbles onto the wet paving and its light dies (~130.95); the postcard slides face-up into the puddle;
she goes down on her knees. Everything lands exactly where hai_kit.corner_after_collision() puts it for N05-N10."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK

JOG = "104_10__jogstop__120fps"


def key_tr(o, t, S, loc, rot):
    o.location = loc
    o.rotation_euler = rot
    o.keyframe_insert("location", frame=S.f(t))
    o.keyframe_insert("rotation_euler", frame=S.f(t))


def build(S):
    env = HK.corner_env(S, "night")
    sc = S.sc
    F = S.fi
    G = env["ground_z"]
    f0, f1 = S.first, S.last
    T = 130.59                                   # the collision
    c = env["corner"]
    st0, rl, pu = c["stool"], c["recorder_land"], c["puddle"]

    # ------------------------------------------------------------------ props: upright before, kit layout after
    stool = HK.build_stool("STOOL", (st0.x, st0.y), 0.44)
    key_tr(stool, S.t0 - 0.5, S, (st0.x, st0.y, G), (0, 0, 0))
    key_tr(stool, T + 0.03, S, (st0.x, st0.y, G), (0, 0, 0))
    key_tr(stool, T + 0.28, S, (st0.x + 0.17, st0.y + 0.2, G + 0.1), (math.radians(50), 0, math.radians(18)))
    key_tr(stool, T + 0.46, S, (st0.x + 0.3, st0.y + 0.35, G + 0.17), (math.radians(92), 0, math.radians(30)))
    key_tr(stool, T + 0.56, S, (st0.x + 0.3, st0.y + 0.35, G + 0.17), (math.radians(88), 0, math.radians(30)))
    key_tr(stool, S.t1 + 0.5, S, (st0.x + 0.3, st0.y + 0.35, G + 0.17), (math.radians(88), 0, math.radians(30)))
    case = HK.build_case("CASE", (st0.x, st0.y), 0.0, lid_deg=100.0, postcard=False, pale=True, recorder=False)
    cr = case["root"]
    top = G + 0.44
    key_tr(cr, S.t0 - 0.5, S, (st0.x, st0.y, top), (0, 0, 0))
    key_tr(cr, T + 0.03, S, (st0.x, st0.y, top), (0, 0, 0))
    key_tr(cr, T + 0.22, S, (st0.x - 0.04, st0.y + 0.3, top + 0.08), (math.radians(-25), math.radians(15), math.radians(70)))
    key_tr(cr, T + 0.42, S, (st0.x - 0.13, st0.y + 0.58, G + 0.06), (math.radians(-12), math.radians(6), math.radians(150)))
    key_tr(cr, T + 0.55, S, (st0.x - 0.15, st0.y + 0.62, G + 0.02), (math.radians(-8), math.radians(4), math.radians(160)))
    key_tr(cr, S.t1 + 0.5, S, (st0.x - 0.15, st0.y + 0.62, G + 0.02), (math.radians(-8), math.radians(4), math.radians(160)))
    lid = case["lid"]
    for t, d in ((S.t0 - 0.5, 100.0), (T + 0.25, 100.0), (T + 0.5, 158.0), (T + 0.62, 150.0), (S.t1 + 0.5, 150.0)):
        lid.rotation_euler = (math.radians(-d), 0, 0)
        lid.keyframe_insert("rotation_euler", frame=S.f(t))
    # the recorder sits in the case's bay, playing her tape (reels turning, red light), then tumbles out
    rec = HK.build_recorder("REC")
    rr = rec["root"]
    r0 = Vector((st0.x + 0.2, st0.y, top + 0.25 - 0.072))
    key_tr(rr, S.t0 - 0.5, S, r0, (0, 0, 0))
    key_tr(rr, T + 0.05, S, r0, (0, 0, 0))
    key_tr(rr, T + 0.2, S, r0.lerp(Vector((rl.x, rl.y, G)), 0.5) + Vector((0, 0, 0.3)), (math.radians(-60), 0.5, math.radians(-10)))
    key_tr(rr, T + 0.36, S, (rl.x - 0.03, rl.y, G + 0.08), (math.radians(-100), 0.1, math.radians(-22)))
    key_tr(rr, T + 0.48, S, (rl.x, rl.y, G + 0.07), (math.radians(-90), 0, math.radians(-25)))
    key_tr(rr, S.t1 + 0.5, S, (rl.x, rl.y, G + 0.07), (math.radians(-90), 0, math.radians(-25)))
    HK.recorder_run(rec, f0, F(T + 0.37))
    # the postcard: taped in the lid, flies out at the hit and slides face-up into the puddle
    card = HK.build_postcard("POSTCARD", wet=True, beads=7)
    sc.frame_set(f0)
    bpy.context.view_layer.update()
    Ml = lid.matrix_world @ Matrix.Translation((0.05, -0.30 / 2 - 0.01, -0.0058)) @ Euler((math.pi, 0, math.pi)).to_matrix().to_4x4()
    p_lid = Ml.translation.copy()
    e_lid = Ml.to_euler()
    key_tr(card, S.t0 - 0.5, S, p_lid, e_lid)
    key_tr(card, T + 0.06, S, p_lid, e_lid)
    key_tr(card, T + 0.3, S, p_lid.lerp(Vector((pu.x, pu.y, G)), 0.55) + Vector((0, 0, 0.32)), (0.6, -0.4, 1.2))
    key_tr(card, T + 0.52, S, (pu.x - 0.1, pu.y + 0.08, G + 0.006), (0.04, 0.0, math.radians(-30)))
    key_tr(card, T + 0.8, S, (pu.x - 0.02, pu.y + 0.02, G + 0.004), (0, 0, math.radians(-12)))
    key_tr(card, S.t1 + 0.5, S, (pu.x - 0.02, pu.y + 0.02, G + 0.004), (0, 0, math.radians(-12)))
    for o in (stool, cr, lid, rr, card):
        A.set_interp(o, "BEZIER", "EASE_IN_OUT")

    # ------------------------------------------------------------------ Uncle Hai (hai_kit): playing softly, turns, staggers
    hp = c["hai"]
    H = HK.hai_load(S, rot_deg=c["hai_rot"], loc=(hp.x, hp.y, G), seated=False)
    hai = H["arm"]
    HK.wet_look(hai, 0.6)
    B = HK.build_bandoneon()
    HK.bando_strap(B, hai, down=0.16, fwd=0.26, L=0.12)
    legs = HK.plant_feet(hai)
    bones = [b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand", "thigh",
                                                                               "calf", "foot", "ball", "clavicle"))]
    HK.hai_play_body(hai, F, S.t0 - 0.5, 129.95, mode="soft", seed=12)

    def hp_(t, extra):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        A.reset_pose(hai); p = dict(HK.HAI_STAND); p.update(extra); A.apply_pose(hai, p); A.key_pose(hai, F(t), bones=bones)
    hp_(130.38, {"spine_02": ("rot", (4, -14, 0)), "spine_03": ("rot", (3, -12, 0)), "neck_01": ("rot", (2, -18, 0)), "head": ("rot", (0, -40, 0))})
    hp_(T, {"spine_02": ("rot", (3, -18, 0)), "spine_03": ("rot", (2, -14, 0)), "neck_01": ("rot", (0, -20, 0)), "head": ("rot", (-2, -46, 0))})
    hp_(T + 0.12, {"spine_01": ("rot", (-6, 0, 8)), "spine_02": ("rot", (-10, -6, 10)), "spine_03": ("rot", (-6, -4, 6)),
                   "neck_01": ("rot", (-8, -10, 6)), "head": ("rot", (-10, -24, 8))})                         # the jolt
    hp_(T + 0.5, {"spine_01": ("rot", (6, 0, 2)), "spine_02": ("rot", (8, -8, 2)), "spine_03": ("rot", (6, -6, 0)),
                  "neck_01": ("rot", (8, -10, 0)), "head": ("rot", (10, -24, 0))})
    hp_(131.3, {"spine_01": ("rot", (10, 0, 0)), "spine_02": ("rot", (12, -6, 0)), "spine_03": ("rot", (8, -4, 0)),
                "neck_01": ("rot", (14, -6, 0)), "head": ("rot", (24, -12, 0))})                             # looks down at her
    hp_(S.t1 + 0.5, {"spine_01": ("rot", (11, 0, 0)), "spine_02": ("rot", (13, -6, 0)), "spine_03": ("rot", (9, -4, 0)),
                     "neck_01": ("rot", (15, -6, 0)), "head": ("rot", (27, -12, 0))})
    # the stagger: body pushed back-left two steps and turned toward her (feet step with the leg IK targets)
    sc.frame_set(f0); bpy.context.view_layer.update()
    M0 = hai.matrix_world.copy()
    foot0 = {s: legs[s][0].matrix_world.copy() for s in ("l", "r")}
    body_keys = [(S.t0 - 0.5, (hp.x, hp.y), 45.0), (T + 0.03, (hp.x, hp.y), 45.0), (T + 0.35, (hp.x + 0.14, hp.y + 0.1), 18.0),
                 (131.2, (hp.x + 0.2, hp.y + 0.08), -25.0), (S.t1 + 0.5, (hp.x + 0.21, hp.y + 0.08), -30.0)]
    for t, (x, y), rz in body_keys:
        hai.location = (x, y, M0.translation.z); hai.rotation_euler = (0, 0, math.radians(rz))
        hai.keyframe_insert("location", frame=F(t)); hai.keyframe_insert("rotation_euler", frame=F(t))
    A.set_interp(hai, "BEZIER", "EASE_IN_OUT")

    def foot_at(s, xy, rz):
        Mn = Matrix.Translation((xy[0], xy[1], M0.translation.z)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
        return Mn @ M0.inverted() @ foot0[s]

    for s, steps in (("l", [(S.t0 - 0.5, 0, (hp.x, hp.y), 45.0), (T + 0.08, 0, (hp.x, hp.y), 45.0),
                            (T + 0.2, 0.07, (hp.x + 0.1, hp.y + 0.08), 28.0), (T + 0.32, 0, (hp.x + 0.16, hp.y + 0.11), 18.0),
                            (130.95, 0, (hp.x + 0.16, hp.y + 0.11), 18.0), (131.1, 0.05, (hp.x + 0.19, hp.y + 0.09), -10.0),
                            (131.25, 0, (hp.x + 0.2, hp.y + 0.08), -25.0)]),
                     ("r", [(S.t0 - 0.5, 0, (hp.x, hp.y), 45.0), (T + 0.25, 0, (hp.x, hp.y), 45.0),
                            (T + 0.38, 0.06, (hp.x + 0.09, hp.y + 0.07), 30.0), (T + 0.5, 0, (hp.x + 0.14, hp.y + 0.1), 18.0),
                            (131.12, 0, (hp.x + 0.14, hp.y + 0.1), 18.0), (131.28, 0.05, (hp.x + 0.18, hp.y + 0.09), -12.0),
                            (131.42, 0, (hp.x + 0.2, hp.y + 0.08), -25.0)])):
        tgt = legs[s][0]
        for t, lift, xy, rz in steps:
            Mf = foot_at(s, xy, rz)
            tgt.matrix_world = Matrix.Translation(Mf.translation + Vector((0, 0, lift))) @ Mf.to_quaternion().to_matrix().to_4x4()
            tgt.keyframe_insert("location", frame=F(t)); tgt.keyframe_insert("rotation_euler", frame=F(t))
        A.set_interp(tgt, "BEZIER", "EASE_IN_OUT")
    # the instrument: soft breathing, then jolted open and held
    HK.play_soft(B, F, S.t0 - 0.5, 130.4, L0=0.17, amp=0.06, seed=3)
    HK.bando_pose(B, F(T), L=0.2, tilt=2, lift=0.0)
    HK.bando_pose(B, F(T + 0.15), L=0.3, tilt=-10, lift=0.04, push=0.04, roll=6)
    HK.bando_pose(B, F(T + 0.5), L=0.27, tilt=-4, lift=0.0, push=0.02)
    HK.bando_pose(B, F(S.t1 + 0.5), L=0.26, tilt=-3, lift=-0.02, push=0.01)
    HK.bando_hand_tracks(hai, B, f0, f1)
    HK.key_fingers(hai, f0, l="grip", r="grip")
    HK.button_flutter(hai, f0, F(130.3), seed=21)
    HK.key_fingers(hai, F(T + 0.1), l="grip", r="grip")
    A.key_expression(hai, f0, {"browInnerUp": 0.25, "eyeBlinkLeft": 0.4, "eyeBlinkRight": 0.4})
    A.key_expression(hai, F(130.38), {"browInnerUp": 0.4})
    A.key_expression(hai, F(T + 0.1), {"browInnerUp": 0.5, "eyeSquintLeft": 0.4, "eyeSquintRight": 0.4, "mouthPressLeft": 0.3, "mouthPressRight": 0.3})
    A.key_expression(hai, F(131.3), {"browInnerUp": 0.45})
    A.blinks(hai, f0, f1, seed=41)

    # ------------------------------------------------------------------ her: jogs out of the arcade, collides, falls to her knees
    hy = S.char("hy17club", loc=(0, 0, G), rot_deg=90)
    HK.wet_look(hy, 1.0)
    ay = c["arcade_y"]
    sp_, src_dur = 1.3, 1.3
    n = int(round(src_dur * C.FPS))
    FA = int(round(S.f(T) - n / sp_)) + 1          # the jog ends on the impact frame
    A.mocap(hy, JOG, FA, src_from_s=0.0, src_dur_s=src_dur, place=(28.0, ay), heading_deg=90)
    hy.location.z = G
    SET.scale_keys(hy, FA, FA + n, FA, 1.0 / sp_)
    bpy.context.view_layer.update()
    sc.frame_set(F(T)); bpy.context.view_layer.update()
    p = hy.matrix_world @ hy.pose.bones["pelvis"].head
    sh = C.bone_world(hai, "upperarm_r")
    hy.location.x += (sh.x - 0.42) - p.x
    hy.location.y += (sh.y + 0.05) - p.y
    bpy.context.view_layer.update()
    sc.frame_set(F(T)); bpy.context.view_layer.update()
    p_hit = hy.matrix_world @ hy.pose.bones["pelvis"].head

    def her_pose(t, pel, yaw_deg, pose, curl=0.5):
        sc.frame_set(int(round(S.f(t)))); bpy.context.view_layer.update()
        A.reset_pose(hy)
        face = Vector((math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg)), 0))
        SET.pelvis_place(hy, pel, face)
        P = {k: (v[0], SET.world_dir_to_arm(hy, v[1])) if v[0] == "dir" else v for k, v in pose.items()}
        A.apply_pose(hy, P)
        A.hand_shape(hy, "l", curl, thumb=0.3); A.hand_shape(hy, "r", curl, thumb=0.3)
        A.key_pose(hy, S.f(t))

    D, fx, ly = Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 1, 0))
    imp = {"spine_01": ("rot", (10, 0, 0)), "spine_02": ("rot", (14, 8, 0)), "spine_03": ("rot", (8, 6, 0)),
           "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (-6, 10, 0)),
           "upperarm_l": ("dir", fx * 0.6 + ly * 0.3 + D * 0.5), "lowerarm_l": ("dir", fx * 0.8 + ly * -0.3 + D * -0.2),
           "upperarm_r": ("dir", fx * 0.5 - ly * 0.4 + D * 0.6), "lowerarm_r": ("dir", fx * 0.9 + ly * 0.2 + D * -0.1),
           "thigh_l": ("dir", fx * 0.45 + D), "calf_l": ("dir", fx * -0.1 + D), "foot_l": ("dir", fx + D * 0.3),
           "thigh_r": ("dir", fx * -0.35 + D), "calf_r": ("dir", fx * -0.6 + D), "foot_r": ("dir", fx * 0.5 + D * 0.8)}
    her_pose(T, p_hit, 0, imp)
    rec_ = dict(imp, **{"spine_01": ("rot", (18, 0, 0)), "spine_02": ("rot", (20, 0, 0)), "head": ("rot", (20, 0, 0)),
                        "thigh_l": ("dir", fx * 0.8 + D), "calf_l": ("dir", fx * -0.6 + D),
                        "thigh_r": ("dir", fx * 0.6 + D), "calf_r": ("dir", fx * -0.8 + D * 0.7)})
    her_pose(T + 0.22, p_hit + Vector((0.06, -0.02, -0.28)), 6, rec_, curl=0.4)
    kn = c["kneel"]
    kneel = {"spine_01": ("rot", (6, 0, 0)), "spine_02": ("rot", (10, 0, 0)), "spine_03": ("rot", (8, 0, 0)),
             "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (22, 0, 0)),
             "thigh_l": ("dir", fx * 0.35 + ly * 0.08 + D), "calf_l": ("dir", -fx + D * 0.12), "foot_l": ("dir", -fx * 0.4 + D),
             "thigh_r": ("dir", fx * 0.35 - ly * 0.08 + D), "calf_r": ("dir", -fx + D * 0.12), "foot_r": ("dir", -fx * 0.4 + D),
             "upperarm_l": ("dir", fx * 0.25 + ly * 0.12 + D), "lowerarm_l": ("dir", fx * 0.55 + D),
             "upperarm_r": ("dir", fx * 0.25 - ly * 0.12 + D), "lowerarm_r": ("dir", fx * 0.55 + D)}
    knee_h = G + 0.47
    her_pose(T + 0.48, Vector((kn.x - 0.02, kn.y, knee_h - 0.06)), 4, kneel, curl=0.3)
    her_pose(131.2, Vector((kn.x, kn.y, knee_h)), 2, kneel, curl=0.3)
    stare = dict(kneel, **{"spine_02": ("rot", (16, 0, 0)), "neck_01": ("rot", (14, -6, 0)), "head": ("rot", (30, -8, 0))})
    her_pose(131.7, Vector((kn.x, kn.y, knee_h - 0.01)), 2, stare, curl=0.25)
    her_pose(S.t1 + 0.5, Vector((kn.x, kn.y - 0.005, knee_h - 0.015)), 2, stare, curl=0.2)
    A.key_expression(hy, f0, "fear", 0.5, extra={"mouthPressLeft": 0.3, "mouthPressRight": 0.3})
    A.key_expression(hy, F(T), "fear", 1.0, extra={"eyeBlinkLeft": 0.7, "eyeBlinkRight": 0.7})
    A.key_expression(hy, F(131.2), "fear", 0.6, extra={"eyeLookDownLeft": 0.6, "eyeLookDownRight": 0.6, "jawOpen": 0.08})
    A.key_expression(hy, f1, "wonder", 0.5, extra={"eyeLookDownLeft": 0.55, "eyeLookDownRight": 0.55})
    A.blinks(hy, f0, f1, seed=44, every=(1.4, 2.2))

    # ------------------------------------------------------------------ the six listeners (the same as N05-N10); they do not move
    SET.corner_listeners(S, n=6, seed=4)
    fl = C.area_light("N04_Fill", (33.6, -1.4, 1.5), (32.9, 1.2, 1.0), 8.0, "#ffc58a", 1.2)
    fl.data.volume_factor = 0.0

    # ------------------------------------------------------------------ camera: low wide from the plaza, static
    CAM, AIM = (34.35, -2.65, 0.62), (32.75, 1.45, 1.08)
    S.camera(lens=35, loc=CAM, target=AIM, fstop=5.6, focus=(33.0, 1.15, 0.9))
    S.cam_key(S.t0 - 0.5, loc=CAM, target=AIM)
    S.cam_key(S.t1 + 0.5, loc=(CAM[0], CAM[1] + 0.003, CAM[2] + 0.002), target=AIM)
