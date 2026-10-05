"""Animation helpers for MPFB game_engine rigs: aim-based posing, pose keys with easing,
face expressions (ARKit face units), blinks, breathing and the singing mouth driven by the vocal stem.

Conventions: characters face -Y at rest. Directions are given in the character's own frame:
  "F" forward (-Y), "B" back (+Y), "L" character's left (+X), "R" character's right (-X), "U" up (+Z), "D" down.
Poses are dicts {bone: spec}; spec is either ("dir", (x,y,z) in character frame, twist_deg) for limbs,
or ("rot", (x_deg, y_deg, z_deg)) as a local XYZ euler offset from rest for spine/head/fingers.
"""
import bpy, math, json, os
from mathutils import Vector, Quaternion, Matrix, Euler
import numpy as np

PROJ = "/Users/novalien0424/Projects/Generate_Video/videos/y-sin-embargo-mv"
FPS = 24

LIMB_CHAINS = ["upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r",
               "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r"]
ORDER = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head",
         "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
         "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r",
         "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r"]
FINGERS = ["thumb", "index", "middle", "ring", "pinky"]


def char_to_world_dir(arm, d):
    """Character-frame direction -> armature space (armature is rotated about Z only)."""
    return Vector(d).normalized()


def _update():
    bpy.context.view_layer.update()


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    _update()


def aim_bone(arm, bone, direction, twist=0.0):
    """Rotate pose bone so its Y axis points along `direction` (armature space), minimal rotation from
    its current (parent-driven) orientation, plus a twist about the bone axis in degrees."""
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Quaternion()
    _update()
    M = pb.matrix.copy()
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    want = Vector(direction).normalized()
    q = cur.rotation_difference(want)
    if twist:
        q = Quaternion(want, math.radians(twist)) @ q
    R = (q.to_matrix() @ M.to_3x3()).to_4x4()
    R.translation = M.translation
    pb.matrix = R
    _update()


def rot_bone(arm, bone, xyz_deg):
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Euler([math.radians(a) for a in xyz_deg], "XYZ").to_quaternion()
    _update()


def apply_pose(arm, pose):
    """pose: {bone: ("dir", vec, twist) | ("rot", (x,y,z))}; applied parent-first."""
    keys = sorted(pose.keys(), key=lambda b: ORDER.index(b) if b in ORDER else 100)
    for b in keys:
        spec = pose[b]
        if b not in arm.pose.bones:
            continue
        if spec[0] == "dir":
            aim_bone(arm, b, spec[1], spec[2] if len(spec) > 2 else 0.0)
        else:
            rot_bone(arm, b, spec[1])


def hand_shape(arm, side, curl=0.0, spread=0.0, thumb=0.0):
    """curl 0 open .. 1 fist; applied as local X rotation of each finger joint."""
    s = side
    for f in FINGERS:
        for j in (1, 2, 3):
            b = f"{f}_0{j}_{s}"
            if b not in arm.pose.bones:
                continue
            if f == "thumb":
                ang = (thumb * 35 if j == 1 else thumb * 40)
                rot_bone(arm, b, (0, 0, ang if s == "l" else -ang))
            else:
                base = curl * (55 if j == 1 else 80 if j == 2 else 60)
                sp = spread * {"index": -8, "middle": -2, "ring": 4, "pinky": 10}[f] if j == 1 else 0
                rot_bone(arm, b, (base, 0, sp if s == "l" else -sp))


def key_pose(arm, frame, bones=None, interp="BEZIER", ease="EASE_IN_OUT"):
    bones = bones or [pb.name for pb in arm.pose.bones]
    for b in bones:
        pb = arm.pose.bones[b]
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if b == "pelvis":
            pb.keyframe_insert("location", frame=frame)
    set_interp(arm, interp, ease)


def snapshot(arm):
    return {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in arm.pose.bones}


def restore(arm, snap):
    for n, (q, l) in snap.items():
        pb = arm.pose.bones[n]
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = q
        pb.location = l
    _update()


def set_interp(obj_or_key, interp="BEZIER", ease="EASE_IN_OUT"):
    ad = obj_or_key.animation_data
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.easing = ease
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def _fcurves(action):
    """Blender 4.4+ layered actions keep fcurves in channelbags."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out


# ---------------------------------------------------------------- face
def shape_keys(body):
    return body.data.shape_keys.key_blocks


def face_meshes(arm):
    return [o for o in arm.children if o.type == "MESH" and o.data.shape_keys]


def set_face(arm, values, frame=None):
    """values {faceunit: weight}; set on every child mesh that has the key (body, brows, lashes, eyes, teeth)."""
    for o in face_meshes(arm):
        kb = o.data.shape_keys.key_blocks
        for k, v in values.items():
            if k in kb:
                kb[k].value = v
                if frame is not None:
                    kb[k].keyframe_insert("value", frame=frame)


EXPR = {
    "neutral": {},
    "soft": {"mouthSmileLeft": 0.12, "mouthSmileRight": 0.12, "browInnerUp": 0.1},
    "fear": {"browInnerUp": 0.75, "eyeWideLeft": 0.35, "eyeWideRight": 0.35, "mouthStretchLeft": 0.25,
             "mouthStretchRight": 0.25, "mouthPressLeft": 0.3, "mouthPressRight": 0.3},
    "sad": {"browInnerUp": 0.65, "browDownLeft": 0.15, "browDownRight": 0.15, "mouthFrownLeft": 0.45,
            "mouthFrownRight": 0.45, "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "tearful": {"browInnerUp": 0.85, "mouthFrownLeft": 0.55, "mouthFrownRight": 0.55, "eyeSquintLeft": 0.35,
                "eyeSquintRight": 0.35, "mouthRollLower": 0.25, "cheekSquintLeft": 0.2, "cheekSquintRight": 0.2},
    "determined": {"browDownLeft": 0.3, "browDownRight": 0.3, "mouthPressLeft": 0.35, "mouthPressRight": 0.35,
                   "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15},
    "joy": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.55, "cheekSquintLeft": 0.35, "cheekSquintRight": 0.35,
            "eyeSquintLeft": 0.25, "eyeSquintRight": 0.25, "browInnerUp": 0.2},
    "wonder": {"browInnerUp": 0.45, "eyeWideLeft": 0.2, "eyeWideRight": 0.2, "jawOpen": 0.08},
    "tired": {"eyeBlinkLeft": 0.35, "eyeBlinkRight": 0.35, "mouthFrownLeft": 0.15, "mouthFrownRight": 0.15},
    "eyes_closed": {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0},
    "lips_pressed": {"mouthPressLeft": 0.6, "mouthPressRight": 0.6, "mouthRollLower": 0.3, "mouthRollUpper": 0.2},
}
ALL_EXPR_KEYS = sorted({k for d in EXPR.values() for k in d} | {"jawOpen", "mouthFunnel", "mouthPucker", "mouthClose",
                                                                  "mouthLowerDownLeft", "mouthLowerDownRight",
                                                                  "mouthUpperUpLeft", "mouthUpperUpRight"})


def key_expression(arm, frame, name_or_dict, weight=1.0, extra=None, keys=None):
    d = EXPR[name_or_dict] if isinstance(name_or_dict, str) else dict(name_or_dict)
    vals = {k: 0.0 for k in (keys or ALL_EXPR_KEYS) if not k.startswith("jaw") and not k.startswith("mouthFunnel")}
    for k, v in d.items():
        vals[k] = v * weight
    if extra:
        vals.update(extra)
    set_face(arm, vals, frame)


def blinks(arm, f0, f1, every=(2.6, 4.8), seed=1, closed_ranges=()):
    """Natural blinks between frames, skipping frames inside closed_ranges [(a,b)]."""
    rng = np.random.default_rng(seed)
    f = f0 + int(rng.uniform(0.5, 1.5) * FPS)
    while f < f1 - 4:
        if not any(a - 4 <= f <= b + 4 for a, b in closed_ranges):
            for df, v in ((0, 0.0), (2, 1.0), (3, 1.0), (6, 0.0)):
                set_face(arm, {"eyeBlinkLeft": v, "eyeBlinkRight": v}, f + df)
        f += int(rng.uniform(*every) * FPS)


def breathe(arm, f0, f1, period=4.0, amp=1.2, bone="spine_03", phase=0.0):
    """Adds a slow breathing rotation layer on top of existing keys via an extra bone offset (spine_02 X)."""
    pb = arm.pose.bones[bone]
    pb.rotation_mode = "QUATERNION"
    # implemented as NLA-free additive: sample existing rotation and add small X rotation
    for f in range(int(f0), int(f1) + 1, 4):
        bpy.context.scene.frame_set(f)
        base = pb.rotation_quaternion.copy()
        a = math.radians(amp) * math.sin(2 * math.pi * ((f / FPS) / period) + phase)
        pb.rotation_quaternion = base @ Quaternion((1, 0, 0), a)
        pb.keyframe_insert("rotation_quaternion", frame=f)


# ---------------------------------------------------------------- singing
_ENV = None


def vocal_env():
    """10 ms vocal envelope + spectral centroid from work/vocals.wav, cached to work/vocal_env.npz."""
    global _ENV
    if _ENV is not None:
        return _ENV
    p = os.path.join(PROJ, "work", "vocal_env.npz")
    d = np.load(p)
    _ENV = (d["t"], d["rms"], d["cent"])
    return _ENV


def sing(arm, clock, t0, t1, mode="full", open_scale=1.0, eyes_closed=False, seed=3):
    """Key the mouth from the vocal stem between song times t0..t1.
    mode: hum (lips closed, slight jaw), soft, full, falter (shrinking), whisper."""
    t, rms, cent = vocal_env()
    db = 20 * np.log10(rms + 1e-6)
    lo, hi = -55.0, np.percentile(db[db > -60], 98) if np.any(db > -60) else -15
    step = 2  # key every 2 frames
    f_start, f_end = clock.f(t0), clock.f(t1)
    fr = np.arange(math.floor(f_start), math.ceil(f_end) + 1, step)
    for f in fr:
        ts = clock.t(f)
        i = np.searchsorted(t, ts)
        i0, i1 = max(0, i - 3), min(len(t), i + 3)
        lv = np.clip((db[i0:i1].mean() - lo) / (hi - lo), 0, 1) ** 1.3
        c = np.clip((cent[i0:i1].mean() - 400) / 1600, 0, 1)  # bright vowel ~ more open/wide
        if mode == "hum":
            vals = {"jawOpen": 0.03 + 0.04 * lv, "mouthClose": 0.05 * lv, "mouthPressLeft": 0.15, "mouthPressRight": 0.15,
                    "mouthFunnel": 0.0, "mouthPucker": 0.1 * lv}
        else:
            k = {"full": 1.0, "soft": 0.55, "falter": 0.6, "whisper": 0.3}[mode] * open_scale
            if mode == "falter":
                prog = (ts - t0) / max(1e-3, t1 - t0)
                k *= (1.0 - 0.6 * prog)
            jaw = k * (0.10 + 0.45 * lv)
            vals = {"jawOpen": jaw, "mouthFunnel": k * 0.18 * lv * (1 - c), "mouthPucker": 0.0,
                    "mouthLowerDownLeft": k * (0.05 + 0.12 * c) * lv, "mouthLowerDownRight": k * (0.05 + 0.12 * c) * lv,
                    "mouthUpperUpLeft": k * 0.28 * lv, "mouthUpperUpRight": k * 0.28 * lv,
                    "mouthStretchLeft": k * 0.1 * lv, "mouthStretchRight": k * 0.1 * lv,
                    "mouthClose": 0.0, "mouthPressLeft": 0.0, "mouthPressRight": 0.0}
        set_face(arm, vals, int(f))
        if mode != "hum" and lv > 0.35:
            set_face(arm, {"browInnerUp": 0.15 + 0.2 * lv, "browOuterUpLeft": 0.15 * lv, "browOuterUpRight": 0.15 * lv,
                           "cheekSquintLeft": 0.12 * lv, "cheekSquintRight": 0.12 * lv}, int(f))
    if eyes_closed:
        set_face(arm, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, int(f_start))
        set_face(arm, {"eyeBlinkLeft": 0.95, "eyeBlinkRight": 0.95}, int(f_end))


# ---------------------------------------------------------------- IK reach (contacts: hand on chest, on mic, on shoulder)
def ik_target(arm, side, name=None, chain=2, pole_offset=(0, 0.6, -0.3)):
    """Adds an IK constraint on lowerarm_<side> with an empty target (returned) and a pole empty.
    Animate the target empty's location/rotation (world space) and the constraint influence
    (key `con.influence`) to blend between FK keys and contact. Hand rotation follows the target
    when copy_rot=True via a Copy Rotation constraint on hand_<side> (influence keyable too)."""
    sc = bpy.context.scene
    tgt = bpy.data.objects.new(name or f"{arm.name}_IK_{side}", None)
    tgt.empty_display_size = 0.05
    sc.collection.objects.link(tgt)
    hand = arm.pose.bones[f"hand_{side}"]
    tgt.matrix_world = arm.matrix_world @ hand.matrix
    pole = bpy.data.objects.new((name or f"{arm.name}_IK_{side}") + "_pole", None)
    sc.collection.objects.link(pole)
    elbow = arm.matrix_world @ arm.pose.bones[f"lowerarm_{side}"].head
    sx = 1 if side == "l" else -1
    pole.location = elbow + arm.matrix_world.to_3x3() @ Vector((sx * 0.1 + pole_offset[0] * sx, pole_offset[1], pole_offset[2]))
    pole.parent = arm
    pole.matrix_parent_inverse = arm.matrix_world.inverted()
    con = arm.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    con.target = tgt
    con.pole_target = pole
    con.pole_angle = math.radians(-90 if side == "l" else -90)
    con.chain_count = chain
    con.use_tail = True
    cr = hand.constraints.new("COPY_ROTATION")
    cr.target = tgt
    cr.influence = 0.0
    return tgt, con, cr, pole


def key_value(owner, attr, frame, value):
    setattr(owner, attr, value)
    owner.keyframe_insert(attr, frame=frame)


# ---------------------------------------------------------------- mocap placement
MOCAP_DIR = "/Users/novalien0424/Projects/Generate_Video/assets/mocap/cmu"


def mocap(arm, clip, frame_at, src_from_s=0.0, src_dur_s=None, place=None, heading_deg=None, in_place=False):
    """Bake a CMU clip (file stem in assets/mocap/cmu, without .bvh) onto `arm` starting at local frame
    `frame_at`, using the clip's [src_from_s, src_from_s+src_dur_s] (seconds). Then rotate/translate the
    armature object so the clip's travel direction points along heading_deg (0 = character walks toward
    -Y, 90 = toward +X) and its first frame's pelvis lands at place=(x, y) in world space.
    Returns (first_frame, last_frame)."""
    import retarget
    path = os.path.join(MOCAP_DIR, clip + ".bvh")
    sc = bpy.context.scene
    # source range in frames at scene fps (import uses fps scaling)
    a = 1 + int(round(src_from_s * FPS))
    b = None if src_dur_s is None else a + int(round(src_dur_s * FPS))
    rng = (a, b) if b else None
    if rng is None:
        f0, f1 = retarget.retarget(arm, path, frame_offset=frame_at, in_place=in_place)
    else:
        f0, f1 = retarget.retarget(arm, path, frame_offset=frame_at, src_range=rng, in_place=in_place)
    set_interp(arm, "LINEAR")
    if heading_deg is not None or place is not None:
        sc.frame_set(f0)
        p0 = arm.matrix_world @ arm.pose.bones["pelvis"].head
        sc.frame_set(f1)
        p1 = arm.matrix_world @ arm.pose.bones["pelvis"].head
        if heading_deg is not None and (p1 - p0).xy.length > 0.2:
            travel = math.atan2(p1.y - p0.y, p1.x - p0.x)
            want = math.radians(heading_deg) - math.pi / 2  # heading 0 -> -Y direction (atan2 = -90 deg)
            arm.rotation_euler.z += want - travel
        elif heading_deg is not None:
            arm.rotation_euler.z = math.radians(heading_deg)
        bpy.context.view_layer.update()
        if place is not None:
            sc.frame_set(f0)
            p0 = arm.matrix_world @ arm.pose.bones["pelvis"].head
            arm.location.x += place[0] - p0.x
            arm.location.y += place[1] - p0.y
    return f0, f1


# ---------------------------------------------------------------- props in hands
def attach(prop, arm, bone, frame_on=None, frame_off=None, name="Hold"):
    """Child Of constraint from prop to arm/bone that keeps the prop's current world transform at the
    moment of attaching. With frame_on/frame_off, the influence is keyed (constant) so the prop is picked
    up at frame_on and released (stays where it is) at frame_off. Call with the scene at frame_on and the
    prop already placed in the hand."""
    con = prop.constraints.new("CHILD_OF")
    con.name = name
    con.target = arm
    con.subtarget = bone
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    con.inverse_matrix = (arm.matrix_world @ pb.matrix).inverted()
    if frame_on is not None:
        for f, v in ((frame_on - 1, 0.0), (frame_on, 1.0)):
            con.influence = v
            prop.keyframe_insert(f'constraints["{name}"].influence', frame=f)
    if frame_off is not None:
        for f, v in ((frame_off, 1.0), (frame_off + 1, 0.0)):
            con.influence = v
            prop.keyframe_insert(f'constraints["{name}"].influence', frame=f)
    if prop.animation_data and prop.animation_data.action:
        for fc in _fcurves(prop.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return con


def mouth_world(arm):
    """Approximate mouth position (for mic placement and eyelines)."""
    h = arm.pose.bones["head"]
    M = arm.matrix_world @ h.matrix
    return M @ Vector((0, -0.04, 0.10))  # head-bone space: +Y up the head, +Z toward the face (measured on hy17)


def fix_quat_continuity(arm):
    """Flip quaternion key signs so consecutive keys stay in one hemisphere. Blender interpolates quaternion
    channels component-wise, so a sign flip between e.g. a mocap key and a pose key swings the limb the long
    way. Same rotation, no visual change except removing those swings. Called by shotkit after every build."""
    ad = arm.animation_data
    if not ad or not ad.action:
        return 0
    groups = {}
    for fc in _fcurves(ad.action):
        if fc.data_path.endswith("rotation_quaternion"):
            groups.setdefault(fc.data_path, {})[fc.array_index] = fc
    flips = 0
    for path, fcs in groups.items():
        if len(fcs) != 4:
            continue
        maps = [{round(k.co[0], 3): k for k in fcs[i].keyframe_points} for i in range(4)]
        frames = sorted(set(maps[0]) & set(maps[1]) & set(maps[2]) & set(maps[3]))
        prev = None
        for f in frames:
            q = [maps[i][f].co[1] for i in range(4)]
            if prev is not None and sum(a * b for a, b in zip(prev, q)) < 0:
                for i in range(4):
                    k = maps[i][f]
                    k.co[1] = -k.co[1]
                    k.handle_left[1] = -k.handle_left[1]
                    k.handle_right[1] = -k.handle_right[1]
                q = [-v for v in q]
                flips += 1
            prev = q
        for fc in fcs.values():
            fc.update()
    return flips
