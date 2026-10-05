"""N10 143.55-146.08  THE INSERT (the one text in the film). 85 mm, top-down over her hands at waist height, screen-up
= toward him: he stops playing; his right hand lifts the postcard out of the puddle below (the theatre face up),
wipes it on his left sleeve, turns it over into her open palm: NEVER GIVE UP. His left hand closes her fingers over
the card (the breakdown at 146.08 arrives as they close) and his right hand points back down the arcade, the way she
came (screen-down, past her)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import hai_kit as HK


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def ry(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


def T(v):
    return Matrix.Translation(v)


def build(S):
    env = HK.corner_env(S, "night")
    F = S.fi
    f0, f1 = S.first, S.last
    G = env["ground_z"]
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))   # +X = toward him (screen up), -Y = screen right
    pud = env["puddle"]
    P0 = Vector((pud.x - 0.1, pud.y + 0.06, 1.0))          # her open palm, right above the puddle (insert cheat)
    her_loc = Vector((P0.x - 0.4, P0.y + 0.18, G))
    hai_loc = Vector((P0.x + 0.47, P0.y + 0.0, G))
    HK.corner_after_collision(env, postcard=False)
    card = HK.build_postcard("POSTCARD", wet=True, beads=6)

    # ---------------- the card's path: puddle (theatre up) -> lifted -> wiped on his sleeve -> turned -> her palm
    in_puddle = T(Vector((P0.x + 0.1, P0.y + 0.02, G + 0.004))) @ rz(-96)
    lifted = T(P0 + X * 0.07 + Y * 0.13 + Z * 0.2) @ rz(-90) @ ry(-12)
    wipe_a = T(P0 + X * 0.09 + Y * 0.12 + Z * 0.17) @ rz(-90) @ Matrix.Rotation(math.radians(-8), 4, "X")
    wipe_b = T(P0 + X * 0.09 - Y * 0.05 + Z * 0.17) @ rz(-90) @ Matrix.Rotation(math.radians(-8), 4, "X")
    turning = T(P0 + X * 0.05 + Z * 0.15) @ rz(-90) @ ry(100)
    on_palm = T(P0 + Z * 0.07 + X * 0.012) @ rz(-90) @ ry(180)
    keys = [(f0, in_puddle), (F(143.3), in_puddle), (F(143.95), lifted), (F(144.12), wipe_a), (F(144.4), wipe_b),
            (F(144.62), turning), (F(144.84), on_palm)]
    card.rotation_mode = "QUATERNION"
    prev = None
    for f, M in keys:
        l, r, _ = M.decompose()
        if prev is not None and prev.dot(r) < 0:
            r = -r
        prev = r
        card.location = l; card.rotation_quaternion = r
        card.keyframe_insert("location", frame=f); card.keyframe_insert("rotation_quaternion", frame=f)
    A.set_interp(card, "BEZIER", "EASE_IN_OUT")

    # ---------------- Hsiao-yun standing, right hand open palm-up at P0 (fingers toward him)
    hy = S.char("hy17club", loc=her_loc, rot_deg=90)
    HK.wet_look(hy, 1.0)
    for t, k in ((f0, 0), (f1, 1)):
        HK.key_shape(hy, t, {"spine_02": ("rot", (6 + k, 0, 0)), "spine_03": ("rot", (4 + k, 0, 0)),
                             "neck_01": ("rot", (14, 0, 0)), "head": ("rot", (16 + 2 * k, 0, 0))},
                     hands={"l": 0.4, "r": 0.3}, base=HK.HY_STAND)
    tr, *_ = HK.free_target(hy, "r", pole_offset=(0.0, 0.3, -0.6))
    wrist = P0 - X * 0.065 - Z * 0.012
    open_palm = HK.world_hand(wrist, X * 0.95 + Y * 0.06 + Z * 0.05, Z)
    rising = HK.world_hand(wrist - X * 0.06 - Z * 0.1, X * 0.8 + Z * 0.3, Z * 0.8 - X * 0.3)
    HK.bake_track(tr, [(f0, F(143.45), rising), (F(144.05), f1, open_palm)], f0, f1, step=2)
    HK.key_fingers(hy, f0, r="loose")
    HK.key_fingers(hy, F(143.5), r="loose")
    HK.key_fingers(hy, F(144.05), r="palm_flat")
    HK.key_fingers(hy, F(145.6), r="palm_flat")
    for t, c in ((145.95, 0.4), (146.15, 0.6), (146.6, 0.66)):
        HK.fingers(hy, "r", {k: c for k in ("index", "middle", "ring", "pinky")}, thumb=0.5)
        A.key_pose(hy, F(t), bones=HK.finger_bones("r"))
    S.sc.frame_set(F(144.86))
    bpy.context.view_layer.update()
    A.attach(card, hy, "hand_r", frame_on=F(144.9))

    # ---------------- Uncle Hai: in front of her, crouched for the card, then upright
    H = HK.hai_load(S, rot_deg=-90, loc=hai_loc, seated=False)
    hai = H["arm"]
    HK.wet_look(hai, 0.6)
    HK.scarf_state(H, loose=True)
    B = HK.build_bandoneon()
    HK.bando_strap(B, hai, down=0.3, fwd=0.24, L=0.09)
    HK.bando_pose(B, f0, L=0.09, lift=-0.05, side=0.14)
    HK.bando_pose(B, f1, L=0.09, lift=-0.05, side=0.14)
    legs = HK.plant_feet(hai, spread_knees=0.3)
    for t, dz, bend in ((143.0, -0.66, 26), (143.3, -0.66, 26), (143.95, -0.14, 14), (144.6, -0.02, 10), (146.6, 0.0, 9)):
        HK.key_loc(hai, F(t), hai_loc + Vector((0.06 if dz < -0.3 else 0.0, 0, dz)))
        A.reset_pose(hai)
        A.apply_pose(hai, dict(HK.HAI_STAND, spine_01=("rot", (bend * 0.45, 0, 0)), spine_02=("rot", (bend * 0.35, 0, 0)),
                               spine_03=("rot", (bend * 0.2, 0, 0)), neck_01=("rot", (10, 0, 0)), head=("rot", (16, 0, 0))))
        A.key_pose(hai, F(t), bones=["spine_01", "spine_02", "spine_03", "neck_01", "head"])
    A.set_interp(hai, "BEZIER", "EASE_IN_OUT")

    def grip(frame):
        """his right hand pinches the card's edge on his side (card local +Y points toward him)."""
        bpy.context.view_layer.update()
        l, r, _ = card.matrix_world.decompose()
        Mn = r.to_matrix().to_4x4(); Mn.translation = l
        return Mn @ HK.hand_matrix(Vector((0.1, -1, -0.3)), Vector((0, 0, -1)), Vector((0.025, 0.05 + 0.08, 0.028)))
    def on_her_fingers(lift):
        """his right hand palm-down over her fingers, folding them over the card."""
        def fn(frame):
            bpy.context.view_layer.update()
            Mh = hy.matrix_world @ hy.pose.bones["hand_r"].matrix
            R = Mh.to_3x3().normalized()
            p = Mh.translation + R.col[1] * 0.08 + Z * (0.065 + lift) + X * 0.13 - Y * 0.045
            return HK.world_hand(p, -X * 0.85 - Z * 0.4 - Y * 0.1, -Z)
        return fn
    hr, *_ = HK.free_target(hai, "r", pole_offset=(0.4, 0.4, -0.5))
    lift_off = HK.world_hand(P0 + X * 0.2 + Y * 0.06 + Z * 0.14, -X * 0.7 - Z * 0.4, -Z)
    HK.bake_track(hr, [(f0, F(144.84), grip), (F(145.08), F(145.25), lift_off), (F(145.68), F(145.72), on_her_fingers(0.035)),
                       (F(146.05), f1, on_her_fingers(0.0))], f0, f1)
    # left forearm across the top of the frame (the sleeve for the wipe), then it points back down the arcade
    hl, *_ = HK.free_target(hai, "l", pole_offset=(0.4, 0.4, -0.5))
    sleeve = HK.world_hand(P0 + X * 0.1 + Y * 0.21 + Z * 0.13, Y * 0.9 - X * 0.3, -Z)
    park = HK.world_hand(P0 + X * 0.32 - Y * 0.2 - Z * 0.05, -X * 0.5 - Z * 0.5, -Z)
    pointing = HK.world_hand(P0 + X * 0.05 - Y * 0.16 + Z * 0.06, -X, -Z * 0.85 - Y * 0.2)
    HK.bake_track(hl, [(f0, F(143.7), park), (F(143.98), F(144.45), sleeve), (F(144.85), F(145.35), park),
                       (F(145.9), f1, pointing)], f0, f1)
    HK.key_fingers(hai, f0, r="grip", l="loose")
    HK.key_fingers(hai, F(144.86), r="grip")
    HK.key_fingers(hai, F(145.1), r="loose")
    HK.key_fingers(hai, F(145.65), r="flat", l="loose")
    HK.key_fingers(hai, F(145.75), l="point")
    for t, c in ((146.05, 0.42), (146.6, 0.48)):
        HK.fingers(hai, "r", {k: c for k in ("index", "middle", "ring", "pinky")}, thumb=0.3)
        A.key_pose(hai, F(t), bones=HK.finger_bones("r"))

    # ---------------- light: the lamp is the key (amber on the wet card); a weak warm fill near the lens; cold edge
    fill = C.area_light("CARD_fill", P0 + Z * 1.0 + X * 0.25 - Y * 0.25, P0, 4.0, "#ffd2a0", 0.5)
    fill.data.volume_factor = 0.0
    edge = C.area_light("EDGE_cold", P0 - X * 1.2 + Y * 0.6 + Z * 0.8, P0, 8.0, "#9fdcd8", 0.8)
    edge.data.volume_factor = 0.0
    HK.trim_shadows(P0)
    S.sc.view_settings.exposure = -0.2

    # ---------------- camera: straight down, screen-up = +X (toward him)
    cam = P0 + Z * 1.18
    S.camera(lens=85, loc=cam, target=P0, fstop=5.6, focus=P0 + Z * 0.04)
    for c in list(S.cam.constraints):
        S.cam.constraints.remove(c)
    S.cam.rotation_euler = (0.0, 0.0, math.radians(-90))
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + Z * 0.004)
