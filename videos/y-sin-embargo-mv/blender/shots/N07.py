"""N07 138.18-140.11  EXTREME LOW HERO. 24 mm from the wet pavement, frontal, slow push in: Uncle Hai rises, pulls
the red scarf loose so the thin scar across his throat shows, and plays FLAT OUT with the swell: bellows to their
limit on 139.13, the whole body in it, head back, eyes shut; the streetlamp above him haloed in rain; his
reflection in the wet ground."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import hai_kit as HK


def build(S):
    env = HK.corner_env(S, "night")
    F = S.fi
    f0, f1 = S.first, S.last
    G = env["ground_z"]
    P = HK.corner_after_collision(env, card_offset=(0.16, 0.14))
    st = env.get("street")
    if st is not None:
        st.corner_listeners(None, n=6, seed=4)

    HK.darken_crowd()
    H = HK.hai_load(S, rot_deg=env["hai_rot"], loc=env["hai"], seated=False)
    hai = H["arm"]
    HK.wet_look(hai, 0.6)
    B = HK.build_bandoneon()
    HK.bando_strap(B, hai, down=0.3, fwd=0.26, L=0.09)
    legs = HK.plant_feet(hai, spread_knees=0.3)
    p0 = hai.location.copy()
    fwd = HK.char_dir(hai, (0, -1, 0))
    # rising out of the crouch (from N05/N06), then planted
    HK.key_loc(hai, F(137.5), p0 + Vector((0, 0, -0.5)) - fwd * 0.05)
    HK.key_loc(hai, F(137.75), p0 + Vector((0, 0, -0.45)) - fwd * 0.04)
    HK.key_loc(hai, F(138.2), p0 + Vector((0, 0, -0.02)))
    HK.key_loc(hai, F(139.13), p0 + Vector((0, 0, -0.05)))      # knees give a little into the full stretch
    HK.key_loc(hai, F(140.7), p0 + Vector((0, 0, -0.04)))
    A.set_interp(hai, "BEZIER", "EASE_IN_OUT")
    # torso: rise, chin up for the scarf, then flat out
    bones = [b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball", "clavicle"))]
    def hp(t, extra, base=HK.HAI_STAND):
        A.reset_pose(hai); p = dict(base); p.update(extra); A.apply_pose(hai, p); A.key_pose(hai, F(t), bones=bones)
    hp(137.5, {"spine_01": ("rot", (10, 0, 0)), "spine_02": ("rot", (5, 0, 0)), "neck_01": ("rot", (-6, 0, 0)), "head": ("rot", (-8, 0, 0))})
    hp(137.95, {"spine_01": ("rot", (8, 0, 0)), "spine_02": ("rot", (6, 0, 0)), "head": ("rot", (2, 0, 0))})
    hp(138.3, {"spine_02": ("rot", (2, 0, 0)), "neck_01": ("rot", (-8, 0, 0)), "head": ("rot", (-12, -6, 4))})   # chin up: the scarf
    hp(138.55, {"spine_02": ("rot", (6, 0, 0)), "neck_01": ("rot", (-2, 0, 0)), "head": ("rot", (-2, 0, 0))})
    HK.hai_play_body(hai, F, 138.75, 140.75, mode="flat_out", t_full=139.13, seed=7, step=0.36)

    # the instrument: lifted as he rises, closed until the hands are in, then flat out
    HK.bando_pose(B, F(137.5), L=0.09, lift=-0.16, push=0.05)
    HK.bando_pose(B, F(138.2), L=0.09, lift=-0.04, push=0.03)
    HK.bando_pose(B, F(138.6), L=0.1, lift=0.0, push=0.03)
    HK.play_flat_out(B, F, 138.62, 139.13, 140.75, L_start=0.1, L_full=0.63, tilt_full=12.0, lift_full=0.02)

    # the scarf pulled loose by his right hand: the scar shows
    HK.scarf_loosen(H, F(138.28), F(138.5))
    knot = HK.bone_point(hai, "neck_01", (-0.01, -0.085, -0.045), fingers_char=(0.3, 0.2, 1.0), palm_char=(0, 1, 0))
    pull = HK.bone_point(hai, "neck_01", (-0.06, -0.15, -0.15), fingers_char=(0.2, -0.1, 1.0), palm_char=(0.2, 1, 0))
    HK.bando_hand_tracks(hai, B, f0, f1,
                         r_segments=[(f0, F(137.95), B["r_anchor"]), (F(138.18), F(138.26), knot), (F(138.46), F(138.5), pull),
                                     (F(138.66), f1, B["r_anchor"])])
    HK.key_fingers(hai, f0, l="grip", r="grip")
    HK.key_fingers(hai, F(138.15), r="loose")
    HK.key_fingers(hai, F(138.28), r="grip")
    HK.key_fingers(hai, F(138.55), r="grip")
    HK.button_flutter(hai, F(138.7), f1, seed=77)
    # face: eyes shut, everything given
    A.key_expression(hai, f0, {"browInnerUp": 0.3})
    A.key_expression(hai, F(138.3), {"browInnerUp": 0.35, "mouthPressLeft": 0.3, "mouthPressRight": 0.3})
    A.key_expression(hai, F(138.65), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.45})
    A.key_expression(hai, F(139.13), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.9, "browDownLeft": 0.25,
                                      "browDownRight": 0.25, "mouthStretchLeft": 0.3, "mouthStretchRight": 0.3,
                                      "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3}, extra={"jawOpen": 0.18})
    A.key_expression(hai, F(140.7), {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.75, "mouthStretchLeft": 0.2,
                                     "mouthStretchRight": 0.2}, extra={"jawOpen": 0.12})

    # light: warm bounce off the wet pavement onto him from the front-low (the lamp's own pool), catch, buttons
    S.sc.frame_set(F(139.13))
    head = C.bone_world(hai, "head")
    bnc = C.area_light("BOUNCE_hai", (head.x - 0.9, head.y, G + 0.05), (head.x, head.y, head.z - 0.3), 110.0, "#ff9a50", 1.2)
    bnc.data.volume_factor = 0.0
    cl = C.area_light("CATCH_hai", (head.x - 1.3, head.y - 0.9, 0.5), (head.x, head.y, head.z), 14.0, "#ffd9b0", 0.3)
    k = C.area_light("AMBER_face_hai", (head.x - 0.7, head.y - 0.25, head.z + 1.1), (head.x, head.y, head.z), 70.0, "#ffa14a", 0.6)
    k.data.volume_factor = 0.0
    cl.data.volume_factor = 0.0

    # camera: extreme low on the pavement, 3/4 frontal from her side (his left), the lamp's halo at the top edge;
    # slow push in (<= 1.3x)
    H0 = Vector((head.x, head.y, 0.0))
    c0 = H0 + Vector((-2.05, -1.42, G + 0.07))
    c1 = H0 + Vector((-1.6, -1.05, G + 0.07))
    t0 = H0 + Vector((-0.05, 0.15, 1.75))
    t1 = H0 + Vector((-0.05, 0.15, 1.6))
    HK.trim_shadows(head)
    S.camera(lens=24, loc=c0, target=t0, fstop=5.6, focus=(head.x, head.y, head.z - 0.3))
    S.cam_key(S.t0 - 0.5, loc=c0, target=t0)
    S.cam_key(S.t1 + 0.5, loc=c1, target=t1)
