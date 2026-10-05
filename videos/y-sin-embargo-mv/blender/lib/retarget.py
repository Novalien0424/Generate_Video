"""Retarget CMU mocap (ASF/AMC joint names in BVH) onto an MPFB game_engine rig.

Method: world-space rotation transfer. For each mapped bone, the change of its
armature-space rotation from the source rest pose is applied to the target bone
in a "matched rest" (target rest re-aimed so its bone direction equals the
source rest direction, which fixes T-pose vs A-pose). Local pose rotations are
then solved parent-first and baked as keyframes.
"""
import bpy
from mathutils import Matrix, Quaternion, Vector

# CMU (ASF names) -> MPFB game_engine
CMU_TO_GE = {
    "lowerback": "spine_01", "upperback": "spine_02", "thorax": "spine_03",
    "lowerneck": "neck_01", "head": "head",
    "lclavicle": "clavicle_l", "lhumerus": "upperarm_l", "lradius": "lowerarm_l", "lwrist": "hand_l",
    "rclavicle": "clavicle_r", "rhumerus": "upperarm_r", "rradius": "lowerarm_r", "rwrist": "hand_r",
    "lfemur": "thigh_l", "ltibia": "calf_l", "lfoot": "foot_l", "ltoes": "ball_l",
    "rfemur": "thigh_r", "rtibia": "calf_r", "rfoot": "foot_r", "rtoes": "ball_r",
}
ROOT_SRC, ROOT_TGT = "root", "pelvis"


def _import_bvh(path):
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=path, global_scale=1.0, frame_start=1, use_fps_scale=True,
                            update_scene_fps=False, update_scene_duration=False,
                            rotate_mode="NATIVE", axis_forward="-Z", axis_up="Y")
    new = [o for o in bpy.data.objects if o not in before and o.type == "ARMATURE"]
    return new[0]


def _rot(m):
    return m.to_quaternion()


def _world_rest(arm, name):
    return arm.matrix_world.to_quaternion() @ arm.data.bones[name].matrix_local.to_quaternion()


def _bone_dir_world(arm, name):
    b = arm.data.bones[name]
    return (arm.matrix_world.to_3x3() @ (b.tail_local - b.head_local)).normalized()


def retarget(target, bvh_path, frame_offset=0, src_range=None, in_place=False,
             heading=0.0, mapping=CMU_TO_GE, action_name=None, keep_source=False):
    """Bake a BVH clip onto `target` (armature object). Returns (first_frame, last_frame).

    src_range: (a, b) frames of the imported clip (at scene fps) to use.
    frame_offset: scene frame where src frame a lands.
    heading: extra world Z rotation (radians) applied to the motion.
    in_place: drop horizontal root travel.
    """
    sc = bpy.context.scene
    src = _import_bvh(bvh_path)
    act = src.animation_data.action
    fr = act.frame_range
    a, b = (int(fr[0]), int(fr[1])) if src_range is None else src_range

    pairs = [(s, t) for s, t in mapping.items() if s in src.data.bones and t in target.data.bones]
    pairs.insert(0, (ROOT_SRC, ROOT_TGT))
    tgt_names = [t for _, t in pairs]

    # global rest-facing alignment: rotate the whole target rest about Z so it faces like the source rest
    # (CMU rest faces a different world direction than MPFB's -Y). Without this, vertical bones (pelvis,
    # spine, neck) keep the target's rest yaw while direction-matched limbs follow the source: the torso
    # ends up ~85 degrees off the legs.
    def _left(arm, lname, rname, use_tail):
        bl, br = arm.data.bones[lname], arm.data.bones[rname]
        pl = bl.tail_local if use_tail else bl.head_local
        pr = br.tail_local if use_tail else br.head_local
        v = arm.matrix_world.to_3x3() @ (pl - pr)
        return Vector((v.x, v.y, 0.0)).normalized()
    Y = Quaternion()
    if "lhipjoint" in src.data.bones and "thigh_l" in target.data.bones:
        Ls = _left(src, "lhipjoint", "rhipjoint", True)
        Lt = _left(target, "thigh_l", "thigh_r", False)
        Y = Lt.rotation_difference(Ls)
    # matched rest for target: Y-rotated target rest, then aim each bone's direction at the source rest direction
    matched = {}
    for s, t in pairs:
        tr = Y @ _world_rest(target, t)
        if s == ROOT_SRC:
            matched[t] = tr
            continue
        ds, dt = _bone_dir_world(src, s), (Y @ _bone_dir_world(target, t))
        matched[t] = dt.rotation_difference(ds) @ tr
    src_rest = {s: _world_rest(src, s) for s, _ in pairs}

    # scale root motion by hip height
    sc.frame_set(a)
    hip_src = (src.matrix_world @ src.pose.bones[ROOT_SRC].head).z
    hip_tgt = (target.matrix_world @ target.data.bones[ROOT_TGT].head_local).z
    k = hip_tgt / max(hip_src, 1e-6)
    p0 = src.matrix_world @ src.pose.bones[ROOT_SRC].head
    H = Quaternion((0, 0, 1), heading)

    if not target.animation_data:
        target.animation_data_create()
    if target.animation_data.action is None:
        target.animation_data.action = bpy.data.actions.new(action_name or (target.name + "_mocap"))

    tw_inv = target.matrix_world.to_quaternion().inverted()
    for f in range(a, b + 1):
        sc.frame_set(f)
        world = {}
        for s, t in pairs:
            ps = src.pose.bones[s]
            sw = src.matrix_world.to_quaternion() @ ps.matrix.to_quaternion()
            delta = sw @ src_rest[s].inverted()
            world[t] = H @ delta @ matched[t]
        # solve local rotations parent-first (target armature space)
        arm_space = {t: tw_inv @ world[t] for t in tgt_names}
        for t in tgt_names:
            pb = target.pose.bones[t]
            bone = pb.bone
            rest = bone.matrix_local.to_quaternion()
            par = bone.parent
            if par is None:
                parent_pose, parent_rest = Quaternion(), Quaternion()
            else:
                parent_rest = par.matrix_local.to_quaternion()
                parent_pose = _pose_arm_rot(target, par.name, arm_space)
            local_rest = parent_rest.inverted() @ rest
            basis = local_rest.inverted() @ parent_pose.inverted() @ arm_space[t]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = basis
            pb.keyframe_insert("rotation_quaternion", frame=f - a + frame_offset)
        # root translation
        p = src.matrix_world @ src.pose.bones[ROOT_SRC].head
        d = H @ ((p - p0) * k)
        if in_place:
            d.x = d.y = 0.0
        pb = target.pose.bones[ROOT_TGT]
        rest_head = pb.bone.matrix_local.to_translation()
        new_head = target.matrix_world.inverted() @ (target.matrix_world @ rest_head + d)
        par = pb.bone.parent
        if par is None:
            loc = pb.bone.matrix_local.to_quaternion().inverted() @ (new_head - rest_head)
        else:
            # pelvis parent is Root (static): express offset in bone local axes
            loc = pb.bone.matrix_local.to_3x3().inverted() @ (new_head - rest_head)
        pb.location = loc
        pb.keyframe_insert("location", frame=f - a + frame_offset)

    if not keep_source:
        bpy.data.objects.remove(src, do_unlink=True)
        bpy.data.actions.remove(act)
    return frame_offset, frame_offset + (b - a)


def _pose_arm_rot(target, name, arm_space):
    """Armature-space rotation of bone `name` in the new pose (mapped or inherited)."""
    if name in arm_space:
        return arm_space[name]
    bone = target.data.bones[name]
    if bone.parent is None:
        return bone.matrix_local.to_quaternion()
    pr = _pose_arm_rot(target, bone.parent.name, arm_space)
    return pr @ (bone.parent.matrix_local.to_quaternion().inverted() @ bone.matrix_local.to_quaternion())
