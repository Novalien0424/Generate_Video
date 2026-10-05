"""S06 (18.83-22.50) The Breath: near silence. Under the arcade at night, Hsiao-yun walks in left to right, stops at
a pillar where a stack of open-mic flyers sits under a stone, takes one quickly (like theft), turns it to the street
light to look, folds it in half (and again: swap to 'folded'), presses it small ('tiny') and pushes it into her pocket,
then walks on right, out behind the pillar. Medium, 50 mm, static, three-quarter, eye level.
Deviation: hy17 has no jacket in her model, so the pocket is the right side pocket of her skirt."""
import bpy, math, os
from mathutils import Vector, Matrix, Quaternion
import common as C, anim as A, kit as K, props as P, retarget
import street as SET

CLIP = "82_08"


def wd(arm, v):
    """World direction -> armature-space direction (for apply_pose 'dir')."""
    return tuple(arm.matrix_world.to_3x3().inverted() @ Vector(v))


def pelvis_set(arm, world_pos, facing_world):
    """Place the pelvis bone at world_pos, facing facing_world (yaw about Z only)."""
    pb = arm.pose.bones["pelvis"]
    bone = arm.data.bones["pelvis"]
    rest_face = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    yaw = math.atan2(facing_world[1], facing_world[0]) - math.atan2(rest_face.y, rest_face.x)
    R = bone.matrix_local.to_quaternion()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = R.inverted() @ Quaternion((0, 0, 1), yaw) @ R
    p_arm = arm.matrix_world.inverted() @ Vector(world_pos)
    pb.location = bone.matrix_local.to_3x3().inverted() @ (p_arm - bone.head_local)
    bpy.context.view_layer.update()


def shift_pelvis_keys(arm, f_from, delta_world):
    bone = arm.data.bones["pelvis"]
    d = bone.matrix_local.to_3x3().inverted() @ (arm.matrix_world.to_3x3().inverted() @ Vector(delta_world))
    for fc in A._fcurves(arm.animation_data.action):
        if fc.data_path == 'pose.bones["pelvis"].location':
            for kp in fc.keyframe_points:
                if kp.co.x >= f_from - 0.01:
                    kp.co.y += d[fc.array_index]
                    kp.handle_left.y += d[fc.array_index]
                    kp.handle_right.y += d[fc.array_index]
            fc.update()


def yaw_vec(deg):
    return Vector((math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))


def build(S):
    env = SET.build(S, state="night", rain_box=((-5.6, -0.95, 0.0), (0.4, -0.12, 4.4)), rain_count=300,
                    scooter_skip=((-4.0, -1.6),), city=False, fill_scale=0.12, haze_density=0.005,
                    arcade_scooters=((-4.55, 2.95, -88, 0),))
    SET.make_rain("EaveDrips", (-5.6, -0.2, 0.15), (0.4, -0.08, 3.25), count=300, speed=7.5, length=0.2,
                  strength=0.03, alpha=0.2, radius=0.001, seed=5, wind=(0.0, 0.0))
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith("BoardSpill_-2"):
            o.data.energy *= 0.3
    rm = bpy.data.materials.get("Rain_mat")
    if rm:
        b = rm.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = 0.01
        b.inputs["Alpha"].default_value = 0.1
    sc = S.sc
    stack = env["flyer_stack"]
    zf = SET.ARC_Z

    # ------------------------------------------------------------------ the flyer stack + stone
    stack_yaw = math.radians(8)
    for k in range(5):
        o = P.flyer(f"Stack_{k}", "flat")
        o.modifiers["Curl"].angle = math.radians(2)
        o.location = (stack.x + 0.004 * ((k * 7) % 3 - 1), stack.y + 0.003 * ((k * 5) % 3 - 1), stack.z + 0.0012 + k * 0.0009)
        o.rotation_euler = (0, 0, stack_yaw + math.radians(((k * 13) % 7) - 3))
    stone = K.sphere("Stone", 0.045, (stack.x - 0.05, stack.y + 0.075, stack.z + 0.018), C.mat("stone", "#5d5b57", 0.8), None)
    stone.scale = (1.0, 0.8, 0.45)

    # ------------------------------------------------------------------ her: walk in (mocap), stop, take, look, fold, pocket, walk on
    hy = S.char("hy17", loc=(0, 0, zf), rot_deg=90)
    path_y = 0.98
    x_stop = -3.05
    t_walk_end = 19.54
    dur1 = t_walk_end - (S.t0 - 0.5) + 0.04
    A.mocap(hy, CLIP, S.first, src_from_s=9.55, src_dur_s=dur1, place=(x_stop - 0.74 * dur1 - 0.2, path_y), heading_deg=90)
    hy.location.z = zf
    bpy.context.view_layer.update()
    f_b = S.first + int(round(dur1 * C.FPS))
    SET.fix_mocap_hips(hy, S.first, f_b)        # local workaround: torso yaw from the retarget (see street.py)
    sc.frame_set(f_b)
    p_end = hy.matrix_world @ hy.pose.bones["pelvis"].head
    hip_h = (hy.matrix_world @ hy.data.bones["pelvis"].head_local).z - 0.012
    stop = Vector((p_end.x + 0.14, path_y, hip_h))

    def stand(t, yaw=0.0, turn=0.0, head=(0, 0, 0), spine_x=0.0, step=0.0):
        """Standing pose. yaw: whole body toward her right (deg, toward the street/camera); turn: extra spine twist."""
        sc.frame_set(int(round(S.f(t))))
        bpy.context.view_layer.update()       # flush the pending animation re-evaluation before posing
        A.reset_pose(hy)
        face = yaw_vec(-yaw)
        rgt = Vector((face.y, -face.x, 0))
        pelvis_set(hy, stop + face * step, face)
        down = Vector((0, 0, -1))
        pose = {
            "thigh_l": ("dir", wd(hy, down + face * 0.03 - rgt * 0.06)), "calf_l": ("dir", wd(hy, down + face * -0.03 - rgt * 0.03)),
            "foot_l": ("dir", wd(hy, face + down * 0.45 - rgt * 0.15)),
            "thigh_r": ("dir", wd(hy, down - face * 0.02 + rgt * 0.07)), "calf_r": ("dir", wd(hy, down - face * 0.05 + rgt * 0.03)),
            "foot_r": ("dir", wd(hy, face + down * 0.45 + rgt * 0.25)),
            "spine_01": ("rot", (spine_x * 0.3, -turn * 0.25, 0)), "spine_02": ("rot", (spine_x * 0.4, -turn * 0.35, 0)),
            "spine_03": ("rot", (spine_x * 0.3, -turn * 0.3, 0)),
            "neck_01": ("rot", (head[0] * 0.4, head[1] * 0.4, head[2] * 0.4)), "head": ("rot", (head[0] * 0.6, head[1] * 0.6, head[2] * 0.6)),
            "upperarm_l": ("dir", wd(hy, down - rgt * 0.2 - face * 0.03)), "lowerarm_l": ("dir", wd(hy, down - rgt * 0.15 + face * 0.15)),
            "upperarm_r": ("dir", wd(hy, down + rgt * 0.2 - face * 0.03)), "lowerarm_r": ("dir", wd(hy, down + rgt * 0.15 + face * 0.15)),
            "clavicle_l": ("rot", (0, 0, 0)), "clavicle_r": ("rot", (0, 0, 0)), "ball_l": ("rot", (0, 0, 0)), "ball_r": ("rot", (0, 0, 0)),
        }
        A.apply_pose(hy, pose)
        A.hand_shape(hy, "l", 0.35, thumb=0.3)
        A.hand_shape(hy, "r", 0.35, thumb=0.3)
        A.key_pose(hy, S.f(t))
        return face

    stand(19.78, yaw=8, head=(6, -10, 0))
    stand(20.06, yaw=34, turn=6, head=(22, -6, -2), spine_x=8)          # reach to the stack
    stand(20.42, yaw=58, head=(20, -2, -2), spine_x=5)                  # turned to the street light, looking at it
    stand(20.82, yaw=60, head=(24, -2, -3), spine_x=6)
    stand(21.12, yaw=58, head=(25, 0, -2), spine_x=7)
    stand(21.44, yaw=40, head=(18, 2, 0), spine_x=6)
    stand(21.8, yaw=6, head=(6, 2, 0), spine_x=2)

    # walk on: chain the stand-to-walk part of the clip
    f_out = int(round(S.f(21.94)))
    sc.frame_set(f_out - 1)
    p_hold = hy.matrix_world @ hy.pose.bones["pelvis"].head
    a = 1 + int(round(8.3 * C.FPS))
    retarget.retarget(hy, os.path.join(A.MOCAP_DIR, CLIP + ".bvh"), frame_offset=f_out, src_range=(a, a + int(round(1.8 * C.FPS))))
    sc.frame_set(f_out)
    p_clip = hy.matrix_world @ hy.pose.bones["pelvis"].head
    shift_pelvis_keys(hy, f_out, (p_hold.x - p_clip.x, p_hold.y - p_clip.y, 0.0))
    SET.fix_mocap_hips(hy, f_out, S.last + 1)
    A.set_interp(hy, "BEZIER", "EASE_IN_OUT")

    # ------------------------------------------------------------------ the flyer: designed path; hands follow it
    fly = P.flyer("Flyer", "flat")
    fly.modifiers["Curl"].angle = math.radians(3)
    org = bpy.data.objects.new("FoldOrigin", None); sc.collection.objects.link(org)
    org.parent = fly; org.rotation_euler = (math.radians(90), 0, 0)
    fold = fly.modifiers.new("Fold", "SIMPLE_DEFORM")
    fold.deform_method = "BEND"; fold.deform_axis = "X"; fold.limits = (0.5, 0.515); fold.origin = org
    folded = P.flyer("FlyerFolded", "folded")
    tiny = P.flyer("FlyerTiny", "tiny")

    sc.frame_set(S.fi(20.42))
    sp3 = C.bone_world(hy, "spine_03", tail=True)
    fwd = yaw_vec(-58)
    hold_c = sp3 + fwd * 0.3 + Vector((0, 0, -0.04))
    Nh = (-fwd + Vector((0, 0, 0.45))).normalized()         # image faces her, held up to the light
    Xh = Vector((0, 0, 1)).cross(Nh).normalized()          # her right (as she reads it)
    Yh = Nh.cross(Xh).normalized()
    R_hold = Matrix((Xh, Yh, Nh)).transposed().to_4x4()
    R_flat = Matrix.Rotation(stack_yaw, 4, "Z")
    top = stack + Vector((0, 0, 0.0012 + 5 * 0.0009 + 0.0008))

    def key_fly(obj, t, center, R):
        obj.matrix_world = Matrix.Translation(center) @ R
        obj.keyframe_insert("location", frame=S.f(t))
        obj.keyframe_insert("rotation_euler", frame=S.f(t))

    mid_R = R_flat.to_quaternion().slerp(R_hold.to_quaternion(), 0.5).to_matrix().to_4x4()
    key_fly(fly, S.t0 - 0.5, top, R_flat)
    key_fly(fly, 20.1, top, R_flat)
    key_fly(fly, 20.26, top.lerp(hold_c, 0.5) + Vector((0, 0, 0.07)), mid_R)
    key_fly(fly, 20.42, hold_c, R_hold)
    key_fly(fly, 20.8, hold_c + Vector((0, 0, -0.008)), R_hold)
    key_fly(fly, 21.06, hold_c + Vector((0, 0, -0.025)), R_hold)
    A.set_interp(fly, "BEZIER", "EASE_IN_OUT")
    for t, ang in ((S.t0 - 0.5, 0.0), (20.82, 0.0), (21.05, 178.0), (S.t1 + 0.5, 178.0)):
        fold.angle = math.radians(ang)
        fly.keyframe_insert('modifiers["Fold"].angle', frame=S.f(t))

    c_fold1 = hold_c + Vector((0, 0, -0.025)) + Yh * 0.052
    key_fly(folded, S.t0 - 0.5, c_fold1, R_hold)
    key_fly(folded, 21.1, c_fold1 - Xh * 0.02, R_hold)
    key_fly(folded, 21.28, c_fold1 - Xh * 0.02 + Vector((0, 0, -0.03)) - Nh * 0.04, R_hold)
    c_tiny = c_fold1 - Xh * 0.02 + Vector((0, 0, -0.035)) - Nh * 0.05
    sc.frame_set(S.fi(21.8))
    pel = C.bone_world(hy, "pelvis")
    pocket = Vector((pel.x + 0.03, pel.y - 0.17, pel.z - 0.05))
    R_pocket = Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-10), 4, "Z")
    key_fly(tiny, S.t0 - 0.5, c_tiny, R_hold)
    key_fly(tiny, 21.3, c_tiny, R_hold)
    key_fly(tiny, 21.5, c_tiny.lerp(pocket, 0.5) + Vector((0, 0, -0.02)), R_hold)
    key_fly(tiny, 21.74, pocket + Vector((0, 0, 0.04)), R_pocket)
    key_fly(tiny, 21.84, pocket, R_pocket)
    A.set_interp(folded, "BEZIER", "EASE_IN_OUT"); A.set_interp(tiny, "BEZIER", "EASE_IN_OUT")
    for ob, on, off in ((fly, None, 21.1), (folded, 21.1, 21.3), (tiny, 21.3, 21.86)):
        vis = [(S.f(S.t0 - 0.5), on is None)]
        if on is not None:
            vis.append((S.f(on), True))
        vis.append((S.f(off), False))
        for f, v in vis:
            ob.hide_render = not v; ob.hide_viewport = not v
            ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
        for fc in A._fcurves(ob.animation_data.action):
            if "hide" in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    # ------------------------------------------------------------------ hands: IK to the flyer edges
    def grip_world(obj_name, t, side):
        sc.frame_set(int(round(S.f(t))))
        M = bpy.data.objects[obj_name].matrix_world
        X, Y, Nn = M.col[0].xyz.normalized(), M.col[1].xyz.normalized(), M.col[2].xyz.normalized()
        s = 1 if side == "r" else -1
        w = {"Flyer": 0.085, "FlyerFolded": 0.05, "FlyerTiny": 0.035}[obj_name]
        return M.translation + X * (w * s) + Y * (-0.03) + Nn * 0.03 + Vector((0, 0, -0.02))

    tR, cR, crR, pR = A.ik_target(hy, "r", name="HyIK_r")
    tL, cL, crL, pL = A.ik_target(hy, "l", name="HyIK_l")
    for p in (pR, pL):
        p.parent = None
    rgt = Vector((fwd.y, -fwd.x, 0))
    pR.location = sp3 + rgt * 0.6 - fwd * 0.2 + Vector((0, 0, -0.6))
    pL.location = sp3 - rgt * 0.6 - fwd * 0.2 + Vector((0, 0, -0.6))
    reach = top + Vector((-0.08, 0.06, 0.05))
    keysR = [(19.96, reach + Vector((-0.06, 0.1, 0.1))), (20.1, reach)]
    for t in (20.26, 20.42, 20.82, 21.06):
        keysR.append((t, grip_world("Flyer", t, "r")))
    keysR.append((21.2, grip_world("FlyerFolded", 21.2, "r")))
    keysR.append((21.32, grip_world("FlyerTiny", 21.32, "r")))
    keysR.append((21.5, grip_world("FlyerTiny", 21.5, "r") + Vector((0, 0, 0.01))))
    keysR.append((21.76, pocket + Vector((-0.02, 0.0, 0.1))))
    keysR.append((21.86, pocket + Vector((-0.01, 0.0, 0.05))))
    for t, pos in keysR:
        tR.location = pos
        tR.keyframe_insert("location", frame=S.f(t))
    for t, v in ((19.82, 0.0), (20.0, 1.0), (21.86, 1.0), (22.04, 0.0)):
        A.key_value(cR, "influence", S.f(t), v)
    for t in (20.42, 20.82, 21.06):
        tL.location = grip_world("Flyer", t, "l"); tL.keyframe_insert("location", frame=S.f(t))
    tL.location = grip_world("FlyerFolded", 21.2, "l"); tL.keyframe_insert("location", frame=S.f(21.2))
    tL.location = grip_world("FlyerTiny", 21.32, "l"); tL.keyframe_insert("location", frame=S.f(21.32))
    for t, v in ((20.24, 0.0), (20.4, 1.0), (21.34, 1.0), (21.56, 0.0)):
        A.key_value(cL, "influence", S.f(t), v)
    for ob in (tR, tL):
        A.set_interp(ob, "BEZIER", "EASE_IN_OUT")

    # ------------------------------------------------------------------ face
    f0, f1 = S.first, S.last
    A.key_expression(hy, f0, "neutral", 1.0, extra={"browInnerUp": 0.1})
    A.key_expression(hy, S.fi(20.06), "neutral", 1.0, extra={"eyeWideLeft": 0.15, "eyeWideRight": 0.15, "browInnerUp": 0.2,
                                                             "eyeLookDownLeft": 0.4, "eyeLookDownRight": 0.4})
    A.key_expression(hy, S.fi(20.45), "wonder", 0.6, extra={"eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5})
    A.key_expression(hy, S.fi(20.85), "lips_pressed", 0.7, extra={"eyeLookDownLeft": 0.55, "eyeLookDownRight": 0.55, "browInnerUp": 0.25})
    A.key_expression(hy, S.fi(21.4), "lips_pressed", 0.9, extra={"eyeLookDownLeft": 0.3, "eyeLookDownRight": 0.3,
                                                                 "browDownLeft": 0.15, "browDownRight": 0.15})
    A.key_expression(hy, f1, "neutral", 1.0, extra={"mouthPressLeft": 0.3, "mouthPressRight": 0.3})
    A.blinks(hy, f0, f1, seed=6, every=(1.6, 2.4))

    # ------------------------------------------------------------------ light: cold neon key from the street, magenta edge, warm bulb rim
    key = C.area_light("S06_NeonKey", (-4.1, -2.3, 2.1), (-2.95, 0.95, 1.45), 12.0, "#3fe0d0", 1.6)
    key.data.volume_factor = 0.05
    mag = C.area_light("S06_Magenta", (-0.4, -2.6, 2.8), (-2.95, 0.95, 1.35), 9.0, "#ff3fae", 1.0)
    mag.data.volume_factor = 0.05
    catch = C.point_light("S06_Catch", (-3.15, -1.9, 1.62), 0.6, "#e6fbff", 0.03)
    catch.data.volume_factor = 0.0

    # ------------------------------------------------------------------ camera: medium, 50 mm, static, 3/4, eye level
    S.camera(lens=50, loc=(-3.22, -2.05, 1.6), target=(-2.82, 0.9, 1.24), fstop=2.2, focus=(stop.x + 0.2, stop.y - 0.2, 1.35))
    S.cam_key(S.t0 - 0.5, loc=(-3.22, -2.05, 1.6), target=(-2.82, 0.9, 1.24))
    S.cam_key(S.t1 + 0.5, loc=(-3.21, -2.04, 1.602), target=(-2.81, 0.9, 1.24))
