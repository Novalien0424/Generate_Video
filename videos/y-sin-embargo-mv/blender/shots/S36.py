"""S36 142.55-146.08  THE NOTE. Insert, 85 mm, top-down over her hands: the torn notebook page with 全力以赴 in pencil
held in her left hand; her right hand pressed on her sternum. His hand enters (from the top of frame, his side),
lifts her hand off her chest, opens it palm-up and turns it to point back toward the stairs: go back.
Frame: top = toward Hai (+X), bottom = her chest (-X), screen right = her right side (-Y)."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K, props as P
import underpass as U

HY_POS = (U.HAI.x - 0.86, U.HAI.y + 0.02, -0.43)


def build(S):
    env = U.corner_night_b(S)
    F = S.fi
    f0, f1 = S.first, S.last
    sc = S.sc

    # ---------------- Hai (scarf already loose, scar shown), leaning toward her
    H = U.hai_load(S, rot_deg=-90)
    hai = H["arm"]
    H["scarf_key"].value = 1.0
    H["pencil"].hide_render = True
    base = U.HAI_SEAT
    def hp(t, extra):
        A.reset_pose(hai); p = dict(base); p.update(extra); A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand"))])
    hp(142.0, {"spine_02": ("rot", (14, 0, 4)), "spine_03": ("rot", (10, 0, 3)), "head": ("rot", (18, 0, 0))})
    hp(143.2, {"spine_01": ("rot", (12, 0, 0)), "spine_02": ("rot", (24, 0, 8)), "spine_03": ("rot", (16, 0, 6)),
               "head": ("rot", (12, 0, 0))})
    hp(145.2, {"spine_01": ("rot", (10, 0, 0)), "spine_02": ("rot", (22, 0, 9)), "spine_03": ("rot", (15, 0, 7)),
               "head": ("rot", (10, 0, 0))})
    hp(146.6, {"spine_01": ("rot", (2, 0, 0)), "spine_02": ("rot", (12, 0, 4)), "spine_03": ("rot", (9, 0, 3)),
               "head": ("rot", (10, 0, 0))})

    # ---------------- Hsiao-yun crouched in front of him (cheated 0.26 m closer for the insert)
    hy = U.hy_load(S, (HY_POS[0], HY_POS[1], 0.0), rot_deg=90)
    legs = U.crouch_setup(hy)
    for s in ("l", "r"):
        t = legs[s][0]
        t.rotation_euler.rotate_axis("X", math.radians(-25))
        t.location.z += 0.05
    hy.location = Vector(HY_POS)
    cr_ = U.HY_CROUCH
    for t, hd in ((142.0, 8), (144.0, 10), (146.6, 9)):
        U.key_shape(hy, F(t), dict(cr_, spine_01=("rot", (2, 0, 0)), spine_02=("rot", (3, 0, 0)),
                                     spine_03=("rot", (5, 0, 0)), head=("rot", (hd, 0, -3)), neck_01=("rot", (8, 0, 0))),
                    hands={"l": 0.3, "r": 0.15})
    sc.frame_set(F(142.0))
    bpy.context.view_layer.update()
    pel = C.bone_world(hy, "pelvis")
    fw = U.char_dir(hy, (0, -1, 0)); lf = U.char_dir(hy, (1, 0, 0)); upv = Vector((0, 0, 1))
    P0 = pel + fw * 0.3 + upv * 0.16 + lf * 0.03          # the page centre, in her lap

    # ---------------- the note (全力以赴): text up toward him (+X), facing up
    note = P.note("Note")
    Rn = Matrix((-lf, fw, upv)).transposed()        # local X -> her right (-Y), local Y -> forward (+X)
    if Rn.determinant() < 0:
        Rn = Matrix((lf, fw, upv)).transposed()
    tilt = Matrix.Rotation(math.radians(-14), 3, -lf)  # tip the far edge up a little toward the camera
    M = (tilt @ Rn).to_4x4(); M.translation = P0
    note.matrix_world = M
    # tiny life: the page trembles with her breath (keyed, deterministic)
    for t in (142.0, 142.9, 143.8, 144.7, 145.6, 146.6):
        k = (t - 142.0)
        note.location = P0 + upv * (0.003 * math.sin(k * 3.1)) + fw * (0.002 * math.sin(k * 2.3))
        note.keyframe_insert("location", frame=F(t))

    # her left hand holds the page's left edge (thumb on top, palm up under it)
    tl, *_ = U.free_target(hy, "l", pole_offset=(0.3, 0.3, -0.5))
    def page_hold(frame):
        bpy.context.view_layer.update()
        Mn = note.matrix_world
        wrist = Mn @ Vector((-0.085, -0.035, -0.012))
        Mn3 = Mn.to_3x3().normalized()
        fingers = Mn3 @ Vector((0.45, 0.85, 0.0))
        palm = Mn3 @ Vector((0, 0, 1))
        return U.hand_matrix(fingers, palm, wrist)
    U.bake_track(tl, [(f0, f1, page_hold)], f0, f1, step=2)
    U.key_fingers(hy, f0, l="grip")

    # her right hand: sternum -> lifted -> opened palm-up -> turned to point back toward the stairs
    tr, *_ = U.free_target(hy, "r", pole_offset=(0.2, 0.5, -0.4))
    stern = U.bone_point(hy, "spine_03", (-0.045, -0.115, 0.1), fingers_char=(0.55, -0.1, 0.85), palm_char=(0, 1, 0))
    rt = -lf   # her right
    lifted = U.world_hand(P0 + rt * 0.15 - fw * 0.08 + upv * 0.07, fw * 0.6 + upv * 0.2 + lf * 0.3, -upv * 0.7 - fw * 0.6)
    opened = U.world_hand(P0 + rt * 0.15 - fw * 0.02 + upv * 0.02, fw * 0.8 + rt * 0.3, upv)
    pointed = U.world_hand(P0 + rt * 0.135 - fw * 0.035 + upv * 0.01, -fw * 0.5 + rt * 0.85, upv)
    U.bake_track(tr, [(f0, F(143.3), stern), (F(143.85), F(143.9), lifted), (F(144.35), F(144.5), opened),
                      (F(145.25), f1, pointed)], f0, f1)
    U.key_fingers(hy, f0, r="flat")
    U.key_fingers(hy, F(143.3), r="flat")
    U.key_fingers(hy, F(143.75), r="loose")
    U.key_fingers(hy, F(143.95), r="loose")
    U.key_fingers(hy, F(144.35), r="open")
    U.key_fingers(hy, f1, r="open")
    A.key_expression(hy, f0, A.EXPR["tearful"], weight=0.9)
    A.key_expression(hy, f1, A.EXPR["tearful"], weight=0.7)

    # his left hand: enters from the top, takes her wrist, lifts it, supports it open, sets the direction
    hl, *_ = U.free_target(hai, "l", pole_offset=(0.5, 0.4, -0.4))
    hr, *_ = U.free_target(hai, "r", pole_offset=(0.4, 0.4, -0.4))
    rest = U.hai_rest_targets(hai)
    U.bake_track(hr, [(f0, f1, rest["r"])], f0, f1, step=4)

    def on_her_wrist(above=True):
        def fn(frame):
            bpy.context.view_layer.update()
            Mh = tr.matrix_world
            R = Mh.to_3x3().normalized()
            hy_f, hy_p = R.col[1], R.col[2]      # her fingers, her palm normal
            if above:      # his palm down on the back of her wrist, fingers across it
                wrist = Mh.translation - hy_p * 0.035 - hy_f * 0.02 + fw * 0.07
                return U.hand_matrix((-fw * 0.8 + rt * 0.2 - upv * 0.2), hy_p, wrist)
            # supporting from below: his palm up under her hand, fingers along her forearm
            wrist = Mh.translation - hy_p * 0.04 + fw * 0.08 + hy_f * 0.03
            return U.hand_matrix(-fw * 0.9 + rt * 0.3, hy_p, wrist)
        return fn
    approach = U.world_hand(P0 - fw * 0.05 + rt * 0.1 + upv * 0.2, -fw * 0.8 - upv * 0.4, -upv)
    withdraw = U.world_hand(P0 + fw * 0.22 + rt * 0.12 + upv * 0.18, -fw * 0.7 - upv * 0.3, -upv)
    U.bake_track(hl, [(f0, F(142.55), rest["l"]), (F(142.95), F(143.0), approach),
                      (F(143.3), F(144.05), on_her_wrist(True)), (F(144.35), F(145.6), on_her_wrist(False)),
                      (F(146.25), f1, withdraw)], f0, f1)
    U.key_fingers(hai, f0, l="rest", r="rest")
    U.key_fingers(hai, F(143.0), l="open")
    U.key_fingers(hai, F(143.3), l="grip")
    U.key_fingers(hai, F(144.0), l="grip")
    U.key_fingers(hai, F(144.35), l="loose")
    U.key_fingers(hai, F(145.6), l="loose")
    U.key_fingers(hai, F(146.2), l="open")

    # ---------------- light: amber on the paper, a faint cold edge from the corridor
    lamp = env["lampobj"]["spot"]
    C.look_at(lamp, P0)
    edge = C.area_light("EDGE_cold", (P0.x - 1.6, P0.y + 0.4, P0.z + 1.3), P0, 9.0, "#bfe8e0", 1.0)
    edge.data.volume_factor = 0.0

    # ---------------- camera: 85 mm, top-down over her hands, screen-up = toward him
    ctr = P0 + rt * 0.07 - fw * 0.01
    cam = ctr + upv * 0.95
    S.camera(lens=85, loc=cam, target=ctr, fstop=4.5, focus=P0)
    # straight down, screen-up toward him (+X): explicit rotation instead of the track constraint
    for c in list(S.cam.constraints):
        S.cam.constraints.remove(c)
    yaw = math.atan2(fw.y, fw.x) - math.pi / 2
    S.cam.rotation_euler = (0.0, 0.0, yaw)
    S.cam_key(S.t0 - 0.5, loc=cam)
    S.cam_key(S.t1 + 0.5, loc=cam + upv * 0.004)
