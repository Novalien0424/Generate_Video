"""S50 (206.10-214.76) Outro. Morning after rain. The answer to S01: start on her 4F window from outside, now
OPEN (W1, the dining window: the one the interior set opens in the morning, beside her desk window W2), the
mother (grey hair) at it, one hand on the sill by the grille, the other flat on her own sternum, looking
out at the morning. One long eased CRANE UP and back past the laundry and the sunlit water tanks until her window
is one warm open square among many. The fade to black (last 1.5 s) is done in the edit (see report)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import street as SET


def tint_hair(arm, color="#8e8a85", amount=0.78):
    for o in arm.children:
        if o.type != "MESH" or "hair" not in o.name.lower():
            continue
        for m in o.data.materials:
            nt = m.node_tree
            b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
            mx.inputs["Factor"].default_value = amount
            if src:
                nt.links.new(src, mx.inputs["A"])
            else:
                mx.inputs["A"].default_value = b.inputs["Base Color"].default_value
            mx.inputs["B"].default_value = C.srgb(color)
            nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])


def hand_frame(y_dir, palm_normal):
    """World rotation for a hand bone whose Y axis = y_dir and local Z = palm normal (MPFB right hand)."""
    Y = Vector(y_dir).normalized()
    Z = (Vector(palm_normal) - Vector(palm_normal).dot(Y) * Y).normalized()
    X = Y.cross(Z).normalized()
    M = Matrix((X, Y, Z)).transposed()
    return M.to_4x4()


def build(S):
    env = SET.build(S, state="morning")
    spot = env["mother_spot"]
    mom = S.char("mother", loc=(spot.x, spot.y + 0.04, spot.z), rot_deg=0)
    tint_hair(mom)
    sill = env["her_sill"]
    sc = S.sc
    f0, f1 = S.first, S.last

    # ---- body: leaning a little toward the open window, looking out and slightly toward the sun (screen left)
    def body(t, k):
        A.apply_pose(mom, {
            "spine_01": ("rot", (3, 0, 0)), "spine_02": ("rot", (5 + 0.6 * k, 0, -1)), "spine_03": ("rot", (3 + 0.8 * k, 0, 0)),
            "neck_01": ("rot", (-2, -6 - 2 * k, 0)), "head": ("rot", (-7 - 3 * k, -10 - 4 * k, 2)),
            "upperarm_l": ("dir", (0.2, -0.55, -0.8)), "lowerarm_l": ("dir", (-0.1, -1.0, -0.35)),
            "upperarm_r": ("dir", (-0.3, -0.42, -0.86)), "lowerarm_r": ("dir", (0.62, -0.32, 0.72)),
            "thigh_l": ("dir", (0.06, 0.02, -1)), "thigh_r": ("dir", (-0.06, -0.04, -1)),
        })
        A.hand_shape(mom, "l", 0.35, spread=0.1, thumb=0.3)
        A.hand_shape(mom, "r", 0.08, spread=0.15, thumb=0.1)
        A.key_pose(mom, S.fi(t))

    body(S.t0 - 0.5, 0.0)
    body(209.0, 0.5)
    body(212.0, 0.9)
    body(S.t1 + 0.5, 1.0)

    # ---- contacts: right hand flat on the sternum, left hand resting on the sill by the grille
    sc.frame_set(S.fi(S.t0))
    sp3 = C.bone_world(mom, "spine_03", tail=True)
    chest = Vector((sp3.x + 0.005, sp3.y - 0.155, sp3.z + 0.03))
    tgtR, conR, crR, poleR = A.ik_target(mom, "r", name="MomIK_r")
    poleR.parent = None
    poleR.location = (spot.x - 0.55, spot.y - 0.25, sp3.z - 0.55)
    Mh = hand_frame((0.55, -0.05, 0.84), (0.0, 1.0, 0.1))
    Yh = Mh.col[1].xyz; Zh = Mh.col[2].xyz
    wrist = chest - 0.075 * Yh - 0.03 * Zh
    tgtR.matrix_world = Matrix.Translation(wrist) @ Mh
    for f in (f0, f1):
        A.key_value(conR, "influence", f, 1.0)
        A.key_value(crR, "influence", f, 1.0)
    # tiny press of the hand with the breath
    for t, d in ((S.t0 - 0.5, 0.0), (208.0, 0.006), (210.6, 0.0), (213.0, 0.007), (S.t1 + 0.5, 0.002)):
        tgtR.location = wrist + Vector((0, d, 0))
        tgtR.keyframe_insert("location", frame=S.fi(t))

    tgtL, conL, crL, poleL = A.ik_target(mom, "l", name="MomIK_l")
    poleL.parent = None
    poleL.location = (spot.x + 0.6, spot.y + 0.1, sp3.z - 0.6)
    sillpt = Vector((spot.x + 0.2, 0.17, sill.z + 0.045))
    tgtL.location = sillpt
    for f in (f0, f1):
        A.key_value(conL, "influence", f, 1.0)

    # ---- face: soft, bittersweet, eyes on the morning; a slow blink-hold mid-shot
    A.key_expression(mom, f0, "soft", 1.0, extra={"browInnerUp": 0.35, "mouthSmileLeft": 0.18, "mouthSmileRight": 0.16,
                                                  "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2})
    A.key_expression(mom, S.fi(209.5), "soft", 1.0, extra={"browInnerUp": 0.45, "mouthSmileLeft": 0.26, "mouthSmileRight": 0.24,
                                                           "eyeSquintLeft": 0.28, "eyeSquintRight": 0.28, "mouthPressLeft": 0.15,
                                                           "mouthPressRight": 0.15})
    A.key_expression(mom, f1, "soft", 1.0, extra={"browInnerUp": 0.4, "mouthSmileLeft": 0.24, "mouthSmileRight": 0.22,
                                                  "eyeSquintLeft": 0.25, "eyeSquintRight": 0.25})
    A.blinks(mom, f0, f1, seed=21, every=(2.4, 3.6))

    # catchlight near the lens (low energy)
    cl = C.point_light("Catch", (spot.x - 0.1, -1.55, 11.1), 2.0, "#fff1dc", 0.05)
    cl.data.volume_factor = 0.0
    # soft warm fill on her face from inside the window opening (faces +Y, so it cannot touch the facade)
    fk = C.area_light("MomFill", (spot.x - 0.15, -0.02, 11.25), (spot.x, spot.y + 0.3, 10.95), 6.0, "#ffd29a", 0.4)
    fk.data.volume_factor = 0.0

    # ---- camera: crane up and back, 28 mm, eased; starts close on her, ends high and wide
    fx = spot.x
    S.camera(lens=28, loc=(fx - 0.28, -1.75, 11.06), target=(fx + 0.02, 0.45, 10.98), fstop=4.0)
    S.cam.data.dof.focus_object = S.cam_aim
    S.cam_key(S.t0 - 0.5, loc=(fx - 0.28, -1.75, 11.06), target=(fx + 0.02, 0.45, 10.98))
    S.cam_key(207.5, loc=(fx - 0.26, -2.02, 11.16), target=(fx + 0.03, 0.42, 11.02))
    S.cam_key(S.t1 + 0.5, loc=(fx - 0.6, -17.6, 23.0), target=(fx - 1.2, 3.0, 13.2))
