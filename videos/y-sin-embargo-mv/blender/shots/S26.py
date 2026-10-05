"""S26 99.43-104.05 livehouse: from the stage past her dark shoulder, 135 mm, static, to the back of the room:
the small permed silhouette at the door lifts a phone; its screen lights a stranger's bored face (not her
mother: younger, glasses, not looking at the stage); then she turns and goes out the door. ("No, and.")"""
import bpy, math
from mathutils import Vector
import common as C, anim as A, kit as K, props as P
import livehouse as SET


def stranger_anim(S, col):
    F = S.f
    st = SET.extra_human("Stranger", "stranger", SET.STRANGER_SPOT, 172.0)
    still = {"upperarm_l": ("dir", (0.12, 0.05, -1)), "lowerarm_l": ("dir", (0.04, -0.1, -1)),
             "upperarm_r": ("dir", (-0.1, -0.02, -1)), "lowerarm_r": ("dir", (-0.1, -0.35, -1)),
             "head": ("rot", (-2, 0, 0))}
    A.apply_pose(st, still); A.hand_shape(st, "r", 0.6, thumb=0.4); A.hand_shape(st, "l", 0.3)
    A.key_pose(st, F(S.t0 - 0.5)); A.key_pose(st, F(100.15))
    look = {"upperarm_l": ("dir", (0.25, -0.35, -1)), "lowerarm_l": ("dir", (-0.55, -0.8, 0.15)),
            "upperarm_r": ("dir", (-0.08, -0.75, -0.65)), "lowerarm_r": ("dir", (0.3, -0.45, 0.85)),
            "neck_01": ("rot", (10, 0, 0)), "head": ("rot", (14, -4, 3)), "spine_03": ("rot", (3, 0, 0))}
    A.reset_pose(st); A.apply_pose(st, look); A.hand_shape(st, "r", 0.6, thumb=0.5); A.hand_shape(st, "l", 0.3)
    A.key_pose(st, F(100.75)); A.key_pose(st, F(101.6))
    A.reset_pose(st); A.apply_pose(st, dict(look, head=("rot", (16, -8, 2)))); A.hand_shape(st, "r", 0.6, thumb=0.5)
    A.key_pose(st, F(102.15))
    # turn away to the door and step out (two steps), phone still lit in her hand
    stepA = dict(look, thigh_l=("dir", (0.08, -0.35, -1)), calf_l=("dir", (0.04, 0.1, -1)),
                 thigh_r=("dir", (-0.08, 0.25, -1)), calf_r=("dir", (-0.04, 0.45, -1)), head=("rot", (10, 0, 0)),
                 upperarm_l=("dir", (0.12, 0.2, -1)))
    stepB = dict(look, thigh_r=("dir", (-0.08, -0.35, -1)), calf_r=("dir", (-0.04, 0.1, -1)),
                 thigh_l=("dir", (0.08, 0.25, -1)), calf_l=("dir", (0.04, 0.45, -1)), head=("rot", (10, 0, 0)),
                 upperarm_l=("dir", (0.12, -0.2, -1)))
    A.reset_pose(st); A.apply_pose(st, stepA); A.hand_shape(st, "r", 0.6, thumb=0.5); A.key_pose(st, F(102.95))
    A.reset_pose(st); A.apply_pose(st, stepB); A.hand_shape(st, "r", 0.6, thumb=0.5); A.key_pose(st, F(103.5))
    A.reset_pose(st); A.apply_pose(st, stepA); A.hand_shape(st, "r", 0.6, thumb=0.5); A.key_pose(st, F(104.05))
    A.reset_pose(st); A.apply_pose(st, stepB); A.hand_shape(st, "r", 0.6, thumb=0.5); A.key_pose(st, F(S.t1 + 0.5))
    p0 = SET.STRANGER_SPOT
    for t, p, r in ((100.1, p0, 172.0), (100.8, p0, 128.0), (102.15, p0, 124.0), (102.85, p0 + Vector((0.02, -0.12, 0)), 20.0),
                    (103.6, p0 + Vector((-0.05, -0.62, 0)), 6.0), (S.t1 + 0.5, p0 + Vector((-0.08, -1.25, 0)), 0.0)):
        st.location = p; st.keyframe_insert("location", frame=F(t))
        st.rotation_euler = (0, 0, math.radians(r)); st.keyframe_insert("rotation_euler", frame=F(t))
    A.set_interp(st, "BEZIER", "EASE_IN_OUT")
    # IK: the phone hand held in front of her face, a little low (looking down at it)
    bpy.context.scene.frame_set(int(F(101.2)))
    hm = st.matrix_world @ st.pose.bones["head"].matrix
    phone_pt = hm @ Vector((0.0, -0.24, 0.26))          # head-bone space: Y up the head, Z toward the face
    tgt, con, crr, pole = A.ik_target(st, "r")
    tgt.location = phone_pt
    for t, v in ((100.15, 0.0), (100.75, 1.0), (102.2, 1.0), (102.8, 0.0)):
        A.key_value(con, "influence", F(t), v)
    # the phone in her right hand; screen wakes over 12 frames at 100.7
    ph = P.phone("StrangerPhone", screen_color="#b8d4ff", screen_strength=0.0, col=col)
    fref = int(F(101.2))
    bpy.context.scene.frame_set(fref)
    hb = st.pose.bones["hand_r"]
    hb2 = st.pose.bones["head"]
    n0 = ((st.matrix_world @ hb2.matrix) @ Vector((0, 0.06, 0.1)) - st.matrix_world @ hb.tail).normalized()
    h0 = st.matrix_world @ hb.head
    h1 = st.matrix_world @ hb.tail
    pos = h0 + (h1 - h0) * 1.1 + n0 * 0.035
    hb2 = st.pose.bones["head"]
    face = (st.matrix_world @ hb2.matrix) @ Vector((0, 0.06, 0.1))
    n = (face - pos).normalized()
    q = Vector((0, 0, 1)).rotation_difference(n)
    from mathutils import Matrix
    ph.matrix_world = Matrix.Translation(pos) @ q.to_matrix().to_4x4()
    SET.bake_follow(ph, st, "hand_r", S.first, S.last, ref_frame=fref)
    print("PHONE", tuple(round(v, 3) for v in pos), "FACE", tuple(round(v, 3) for v in face), "N", tuple(round(v, 2) for v in n))
    scr = bpy.data.objects["StrangerPhone_scr"].data.materials[0].node_tree.nodes["Principled BSDF"]
    for t, v in ((100.55, 0.0), (101.05, 9.0)):
        scr.inputs["Emission Strength"].default_value = v
        scr.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(t))
    # the phone's light on her face (a small spot from the screen toward the face)
    l = bpy.data.lights.new("StrangerPhoneL", "SPOT"); l.spot_size = math.radians(70); l.spot_blend = 0.6
    l.color = C.srgb("#9fc2ff")[:3]; l.volume_factor = 0.0; l.shadow_soft_size = 0.03; l.use_shadow = False
    lo = bpy.data.objects.new("StrangerPhoneL", l); col.objects.link(lo)
    lo.parent = ph
    lo.location = (0, 0, 0.03)
    lo.rotation_euler = (0, 0, 0)          # phone screen faces local +Z; light points -Z... flip below
    lo.rotation_euler = (math.radians(180), 0, 0)
    for t, v in ((100.55, 0.0), (101.05, 6.5)):
        l.energy = v; l.keyframe_insert("energy", frame=F(t))
    return st


def build(S):
    env = SET.build(S, state="show")
    stand = SET.mic(S, env["col"])
    hy = SET.her_at_mic(S, env, stand)
    SET.key_spot(S, env["spot"], fist=env.get("fist_pt"))
    stranger_anim(S, env["col"])
    # her left shoulder as the dark FG edge; long lens to the door
    cam = Vector((0.04, 1.36, 1.46))
    tgt = Vector((2.3, -9.5, 1.15))
    S.camera(lens=135, loc=cam, target=tgt, fstop=2.8, focus=(2.42, -9.45, 1.35))
