"""N11 (146.08-148.10) THE DECISION, in the falter's framing: close, 85 mm, high (S28's camera copied into her own
frame: elevation 34 deg, 12 deg to her right; 2.6 m and aimed a little higher so her lifted face stays in frame). At the corner in the rain, facing
back down the arcade: head down, soaked hair, the fist around the postcard trembling at the bottom of frame as the
fist in the skirt did. On 147.07 she lifts her eyes to the lens; the fist opens, the card flat in her palm; she
breathes in on 147.6 and takes a step toward the lens. Amber from the streetlamp at frame left, cold neon at right."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK


def build(S):
    env = SET.build_corner(S, state="night")
    sc = S.sc
    F = S.fi
    G = SET.ARC_Z
    f0, f1 = S.first, S.last
    P = Vector((33.25, 1.08, G))
    rot = -90.0                                       # facing -X, back the way she came
    hy = S.char("hy17club", loc=P, rot_deg=rot)
    HK.wet_look(hy, 1.0)
    fwd = Vector((math.sin(math.radians(rot)), -math.cos(math.radians(rot)), 0))
    right = Vector((fwd.y, -fwd.x, 0))
    up = Vector((0, 0, 1))
    rnd = random.Random(11)

    def body(t, head_x, neck_x, spine_x, breath=0.0, sway=0.0, step=0.0):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        A.reset_pose(hy)
        if step:
            pb = hy.pose.bones["pelvis"]
            pb.location = hy.data.bones["pelvis"].matrix_local.to_3x3().inverted() @ (hy.matrix_world.to_3x3().inverted() @ (fwd * step))
        pose = {"spine_01": ("rot", (spine_x * 0.3, 0, sway)), "spine_02": ("rot", (spine_x * 0.4 - breath, 0, sway)),
                "spine_03": ("rot", (spine_x * 0.3 - breath * 1.5, 0, 0)),
                "neck_01": ("rot", (neck_x, 0, 0)), "head": ("rot", (head_x, 0, 0)),
                "clavicle_l": ("rot", (0, 0, breath * 0.8)), "clavicle_r": ("rot", (0, 0, -breath * 0.8)),
                "upperarm_l": ("dir", (0.16, 0.02, -1)), "lowerarm_l": ("dir", (0.1, -0.1, -1)),
                "upperarm_r": ("dir", (-0.12, -0.25, -1)), "lowerarm_r": ("dir", (0.25, -1.0, -0.15)),
                "hand_r": ("dir", (0.3, -1.0, 0.05), 80)}
        if step:
            pose.update({"thigh_l": ("dir", (0.06, -0.45, -1)), "calf_l": ("dir", (0.03, -0.05, -1)),
                         "thigh_r": ("dir", (-0.06, 0.25, -1)), "calf_r": ("dir", (-0.03, 0.4, -1))})
        A.apply_pose(hy, pose)
        A.hand_shape(hy, "l", 0.45, thumb=0.3)

    # fist trembling (small fast offsets), head down; eyes up 147.07; fist opens; breath in 147.6; the step
    keys = [(S.t0 - 0.5, 34, 14, 10), (146.4, 35, 15, 11), (146.75, 34, 14, 10), (147.07, 20, 8, 7),
            (147.3, 8, 4, 5), (147.6, 4, 2, 4), (147.85, 3, 2, 3), (S.t1 + 0.5, 2, 1, 2)]
    curl_r = {S.t0 - 0.5: 0.95, 146.4: 0.98, 146.75: 0.95, 147.07: 0.95, 147.3: 0.55, 147.6: 0.12, 147.85: 0.1, S.t1 + 0.5: 0.1}
    for t, hx, nx, sx in keys:
        br = 5.0 if abs(t - 147.6) < 0.01 else (2.0 if t > 147.6 else 0.0)
        stp = 0.0 if t < 147.8 else (0.18 if t < S.t1 else 0.32)
        body(t, hx, nx, sx, breath=br, sway=rnd.uniform(-1, 1), step=stp)
        A.hand_shape(hy, "r", curl_r[t], spread=0.1 if curl_r[t] < 0.3 else 0.0, thumb=0.4 if curl_r[t] > 0.5 else 0.1)
        A.key_pose(hy, F(t))
    # the tremor: tiny fast hand/forearm wobble while the fist is closed
    for f in range(F(S.t0 - 0.5), F(147.2), 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        for b, amp in (("hand_r", 2.2), ("lowerarm_r", 1.0)):
            pb = hy.pose.bones[b]
            pb.rotation_quaternion = pb.rotation_quaternion @ Euler((math.radians(rnd.uniform(-amp, amp)), 0,
                                                                     math.radians(rnd.uniform(-amp, amp)))).to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=f)
    # the postcard in her right hand (back with the words up when the fist opens)
    card = HK.build_postcard("POSTCARD", wet=True, beads=5)
    card.scale = (0.92, 0.92, 0.92)
    sc.frame_set(F(147.6)); bpy.context.view_layer.update()
    hb = hy.pose.bones["hand_r"]
    Mh = hy.matrix_world @ hb.matrix
    palm_up = Vector((0, 0, 1))
    pc = Mh @ Vector((0.0, 0.07, 0.03))
    card.matrix_world = Matrix.Translation(pc) @ (Matrix.Rotation(math.atan2(fwd.y, fwd.x), 4, "Z") @ Matrix.Rotation(math.pi, 4, "Y"))
    bpy.context.view_layer.update()
    A.attach(card, hy, "hand_r", name="Hold")
    # face: tearful and hidden, then the eyes up to the lens, then steady
    A.key_expression(hy, f0, "tearful", 0.8, extra={"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5, "mouthPressLeft": 0.4, "mouthPressRight": 0.4})
    A.key_expression(hy, F(146.9), "tearful", 0.8, extra={"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5, "mouthPressLeft": 0.45, "mouthPressRight": 0.45})
    A.key_expression(hy, F(147.07), "sad", 0.5, extra={"eyeLookUpLeft": 0.55, "eyeLookUpRight": 0.55, "browInnerUp": 0.5})
    A.key_expression(hy, F(147.6), "determined", 0.5, extra={"eyeLookUpLeft": 0.45, "eyeLookUpRight": 0.45, "jawOpen": 0.06})
    A.key_expression(hy, f1, "determined", 0.65, extra={"eyeLookUpLeft": 0.4, "eyeLookUpRight": 0.4})
    A.blinks(hy, F(147.2), f1, seed=12, every=(1.4, 2.0))

    # ---------------- camera: S28's high close-up, copied into her frame
    tgt = P + fwd * 0.12 + right * 0.06 + up * 1.21
    el, az = math.radians(34), math.radians(12)
    d = fwd * (math.cos(az) * math.cos(el)) + right * (math.sin(az) * math.cos(el)) + up * math.sin(el)
    cam = tgt + d * 2.6
    sc.frame_set(F(147.3)); bpy.context.view_layer.update()
    eyes = (C.bone_world(hy, "head") + C.bone_world(hy, "head", tail=True)) / 2 + fwd * 0.08
    S.camera(lens=85, loc=cam, target=tgt, fstop=2.8, focus=eyes)
    S.cam_key(S.t0 - 0.5, loc=cam, target=tgt)
    S.cam_key(S.t1 + 0.5, loc=cam + fwd * 0.03 + up * -0.01, target=tgt + fwd * 0.12)
    # light: amber key from the lamp side (frame left), teal from the arcade (frame right), catchlight
    lamp = env["lamp_head"]
    k = C.area_light("N11_Amber", (P.x - 0.9, P.y + 1.1, 2.4), eyes, 26.0, "#ffae5c", 0.8)
    k.data.volume_factor = 0.0
    t_ = C.area_light("N11_Teal", (P.x - 1.0, P.y - 1.4, 1.9), eyes, 10.0, "#5fe0d6", 0.7)
    t_.data.volume_factor = 0.0
    cl = C.point_light("N11_Catch", cam + (eyes - cam).normalized() * 0.4, 0.8, "#fff0dc", 0.03)
    cl.data.volume_factor = 0.0
