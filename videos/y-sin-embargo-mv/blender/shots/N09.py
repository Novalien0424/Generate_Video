"""N09 (142.06-143.55) The crowd grows. Wide from behind the crowd, 35 mm, static, slightly high (over the umbrellas):
umbrellas and silhouettes form a ring under the streetlamp, four more stepping in from the frame edges; Uncle Hai at
the centre playing flat out; Hsiao-yun at the inner edge of the ring, standing, soaked, the only face lit; the
postcard still in the puddle at her feet. Uncle Hai and his things come from hai_kit."""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK


def build(S):
    env = HK.corner_env(S, "night")
    sc = S.sc
    F = S.fi
    G = env["ground_z"]
    zf = G
    f0, f1 = S.first, S.last
    c = env["corner"]
    HK.corner_after_collision(env)                       # stool, case (pale rectangle), dead recorder, card in the puddle

    # ---------------- Uncle Hai at the centre, scarf loose, playing with everything (hai_kit)
    H = HK.hai_load(S, rot_deg=-20.0, loc=env["hai"], seated=False)
    hai = H["arm"]
    HK.wet_look(hai, 0.6)
    HK.scarf_state(H, loose=True)
    B = HK.build_bandoneon()
    HK.bando_strap(B, hai, down=0.16, fwd=0.26, L=0.4)
    HK.plant_feet(hai)
    HK.hai_play_body(hai, F, S.t0 - 0.5, S.t1 + 0.5, mode="flat_out", t_full=142.85, seed=9, step=0.36)
    HK.play_flat_out(B, F, S.t0 - 0.5, 142.85, S.t1 + 0.5, L_start=0.42, L_full=0.6, tilt_full=12.0, lift_full=0.07, seed=4)
    HK.bando_hand_tracks(hai, B, f0, f1)
    HK.key_fingers(hai, f0, l="grip", r="grip")
    HK.button_flutter(hai, f0, f1, seed=19)
    A.key_expression(hai, f0, {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.7, "mouthStretchLeft": 0.2, "mouthStretchRight": 0.2})
    A.key_expression(hai, f1, {"eyeBlinkLeft": 1, "eyeBlinkRight": 1, "browInnerUp": 0.8, "mouthStretchLeft": 0.25, "mouthStretchRight": 0.25})

    # ---------------- her: standing at the inner edge, watching him, soaked
    hs = c["her_stand"]
    hy = S.char("hy17club", loc=(hs.x, hs.y, zf), rot_deg=75)
    HK.wet_look(hy, 1.0)

    def her(t, sway=0.0, head=(0, 0, 0)):
        sc.frame_set(int(round(S.f(t))))
        bpy.context.view_layer.update()
        A.reset_pose(hy)
        A.apply_pose(hy, {"spine_02": ("rot", (2, sway, 0)), "spine_03": ("rot", (2, sway, 0)),
                          "neck_01": ("rot", (2 + head[0] * 0.4, head[1] * 0.4, head[2] * 0.4)),
                          "head": ("rot", (-2 + head[0] * 0.6, head[1] * 0.6, head[2] * 0.6)),
                          "upperarm_l": ("dir", (0.18, 0.02, -1)), "lowerarm_l": ("dir", (0.1, -0.12, -1)),
                          "upperarm_r": ("dir", (-0.18, 0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.12, -1)),
                          "thigh_l": ("dir", (0.06, 0.0, -1)), "thigh_r": ("dir", (-0.06, 0.02, -1))})
        A.hand_shape(hy, "l", 0.3, thumb=0.2); A.hand_shape(hy, "r", 0.3, thumb=0.2)
        A.key_pose(hy, S.f(t))

    her(S.t0 - 0.5, 0, (-4, 8, 0)); her(142.8, 1.5, (-6, 10, 2)); her(S.t1 + 0.5, -1, (-7, 11, 1))
    A.key_expression(hy, f0, "wonder", 0.5, extra={"eyeLookUpLeft": 0.2, "eyeLookUpRight": 0.2})
    A.key_expression(hy, f1, "wonder", 0.7, extra={"jawOpen": 0.06, "eyeLookUpLeft": 0.25, "eyeLookUpRight": 0.25})
    A.blinks(hy, f0, f1, seed=9)
    fl = C.area_light("N09_FaceLift", (33.0, 0.2, 2.4), (hs.x, hs.y, 1.5), 10.0, "#ffc27a", 0.5)
    fl.data.volume_factor = 0.0

    # ---------------- the ring: the six listeners of N05-N08, more around them, four stepping in from the edges
    SET.corner_listeners(S, n=6, seed=4)
    ring = env["ring"]
    pool = SET.crowd_pool()
    mid = Vector((33.15, 1.25, 0))
    for i, (ang, r) in enumerate(((-30, 2.25), (22, 2.2), (74, 2.15), (126, 2.2))):
        x, y = mid.x + r * math.cos(math.radians(ang)), mid.y + r * math.sin(math.radians(ang))
        SET.listener(pool, f"Ring_{i}", (x, y, zf), math.degrees(math.atan2(mid.y - y, mid.x - x)) + 90.0, "stand", i + 2, umb=i + 3)

    def face_c(x, y):
        return math.degrees(math.atan2(mid.y - y, mid.x - x)) + 90.0
    for i, (x, y) in enumerate(((32.2, -2.3), (36.9, -1.45))):
        SET.listener(pool, f"FG_{i}", (x, y, 0.0 if y < -1.6 else zf), face_c(x, y), "stand", i + 1, umb=i + 2)
    for i, (x0, y0, x1, y1, ta) in enumerate(((30.4, -0.5, 31.9, -0.55, 141.95), (37.6, 0.4, 35.6, 0.35, 142.15),
                                              (34.9, 5.8, 34.4, 3.7, 142.35), (32.2, 5.6, 32.3, 3.45, 142.55))):
        b, u = SET.listener(pool, f"Step_{i}", (x0, y0, zf), face_c(x1, y1), "walk", i, umb=4 + i)
        for t, (x, y) in ((ta, (x0, y0)), (ta + 0.8, (x1, y1))):
            b.location = (x, y, zf)
            b.keyframe_insert("location", frame=S.f(t))
        A.set_interp(b, "BEZIER", "EASE_OUT")

    # ---------------- camera: wide from behind the crowd, over the umbrellas, slightly high
    CAM, AIM = (35.35, -3.95, 3.1), (33.0, 1.45, 1.0)
    S.camera(lens=35, loc=CAM, target=AIM, fstop=5.6, focus=(33.0, 1.2, 1.3))
    S.cam_key(S.t0 - 0.5, loc=CAM, target=AIM)
    S.cam_key(S.t1 + 0.5, loc=(CAM[0], CAM[1] + 0.03, CAM[2] - 0.005), target=AIM)
