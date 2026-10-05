"""S48 (198.83-202.60) The mentor's closure, relocated to the corner (revision 2). Morning after rain, 50 mm, medium,
frontal, slightly low, static: Uncle Hai plays on his stool under the dead streetlamp, eyes half closed, unchanged,
as passer-by silhouettes cross the plaza behind him; one slows and stops to listen. The open case at his feet: inside
the lid a pale rectangle where the postcard used to be; the cassette recorder in the case, its red light off. Steam
lifts off the wet paving; the lamp and the pink neon are off."""
import bpy, math, random
from mathutils import Vector
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK


def commuter(pool, name, variant, path, rot_deg, S, bob=0.012, col=None):
    """A crowd 'walk' silhouette gliding along path [(t, (x, y, z)), ...] with a small step bob (static mesh)."""
    import crowd
    o = crowd.place(pool[variant], name, path[0][1], rot_deg, col=col)
    (ta, pa), (tb, pb) = path[0], path[-1]
    f_a, f_b = int(math.floor(S.f(ta))), int(math.ceil(S.f(tb)))
    for f in range(f_a, f_b + 1, 2):
        u = (f - S.f(ta)) / max(1e-6, (S.f(tb) - S.f(ta)))
        u = min(1.0, max(0.0, u))
        p = Vector(pa).lerp(Vector(pb), u)
        p.z += bob * abs(math.sin(math.pi * (f / 24.0) * 1.9))
        o.location = p
        o.keyframe_insert("location", frame=f)
    A.set_interp(o, "LINEAR")
    return o


def build(S):
    env = SET.build_corner(S, state="morning")
    sc = S.sc
    F = S.fi
    G = SET.ARC_Z
    f0, f1 = S.first, S.last
    c = env["corner"]

    # ---------------- his stool under the dead lamp, the open case at his feet (pale rectangle, recorder off)
    hp = Vector((33.42, 1.62, G))
    rot = 18.0
    stool = HK.build_stool("STOOL", (hp.x, hp.y), 0.44)
    stool.location.z = G
    fwd = Vector((math.sin(math.radians(rot)), -math.cos(math.radians(rot)), 0))
    left = Vector((-fwd.y, fwd.x, 0))
    cpos = hp + fwd * 0.68 + left * 0.46
    case = HK.build_case("CASE", (cpos.x, cpos.y), rot - 12.0, lid_deg=118.0, postcard=False, pale=True, recorder=True)
    case["root"].location.z = G
    # ---------------- Uncle Hai seated, playing gently (hai_kit)
    H = HK.hai_load(S, rot_deg=rot, loc=(hp.x, hp.y, G), seated=True)
    hai = H["arm"]
    HK.lower_to_seat(hai, G + 0.44)
    HK.scarf_state(H, loose=False)
    B = HK.build_bandoneon()
    HK.place_bando_on_lap(B, hai, open_L=0.24)
    HK.orient_anchors(B)
    yaw = hai.rotation_euler.z
    lap_p = B["root"].location.copy()
    up = Vector((0, 0, 1))
    right = HK.char_dir(hai, (-1, 0, 0))
    for t, L, tilt in ((198.2, 0.22, 2), (198.83, 0.34, 5), (199.6, 0.26, 3), (200.3, 0.40, 6), (201.1, 0.30, 4),
                       (201.8, 0.44, 7), (202.6, 0.33, 4), (203.2, 0.38, 5)):
        HK.bando_set(B, L, F(t))
        B["root"].location = lap_p + up * (0.01 + 0.03 * L) + right * (-0.015 * L)
        B["root"].rotation_euler = (0, -math.radians(tilt), yaw)
        B["root"].keyframe_insert("location", frame=F(t)); B["root"].keyframe_insert("rotation_euler", frame=F(t))
    for ob in [B["root"], B["bellows"], B["L"]] + [o for o, _ in B["corners"]]:
        A.set_interp(ob, "BEZIER", "AUTO")
    HK.bando_hand_tracks(hai, B, f0, f1)
    for i, t in enumerate((198.2, 199.2, 200.3, 201.3, 202.3, 203.2)):
        k = 1 if i % 2 else -1
        A.reset_pose(hai); p = dict(HK.HAI_SEAT)
        p.update({"spine_02": ("rot", (8, 3 * k, 2 * k)), "spine_03": ("rot", (5, 2 * k, 0)),
                  "neck_01": ("rot", (6, 0, 0)), "head": ("rot", (8, 5 * k, -4 * k))})
        A.apply_pose(hai, p)
        A.key_pose(hai, F(t), bones=[b for b in A.ORDER if b in hai.pose.bones and not b.startswith(("upperarm", "lowerarm", "hand"))])
    HK.button_flutter(hai, f0, f1, seed=48, every=4)
    A.key_expression(hai, f0, {"eyeBlinkLeft": 0.55, "eyeBlinkRight": 0.55, "browInnerUp": 0.2,
                               "mouthSmileLeft": 0.08, "mouthSmileRight": 0.08})
    A.key_expression(hai, f1, {"eyeBlinkLeft": 0.6, "eyeBlinkRight": 0.6, "browInnerUp": 0.25,
                               "mouthSmileLeft": 0.1, "mouthSmileRight": 0.1})
    bpy.context.view_layer.update()

    # ---------------- passers-by crossing behind him; one slows and stops to listen
    pool = SET.crowd_pool()
    for i, (v, x_a, x_b, y, t_mid) in enumerate((("crowd_walk_0", 38.5, 29.5, 4.4, 199.3), ("crowd_walk_3", 29.8, 38.6, 5.2, 200.9),
                                                 ("crowd_walk_1", 38.4, 29.6, 3.9, 202.5))):
        dur = abs(x_b - x_a) / 1.35
        rz = 90.0 if x_b > x_a else -90.0
        commuter(pool, f"Cross_{i}", v, [(t_mid - dur / 2, (x_a, y, G)), (t_mid + dur / 2, (x_b, y, G))], rz, S)
    walker = commuter(pool, "Listener_w", "crowd_walk_2", [(197.9, (37.6, 2.9, G)), (200.15, (35.15, 2.55, G))], -100.0, S)
    stand = pool["crowd_stand_2"]
    import crowd
    stood = crowd.place(stand, "Listener_s", (35.15, 2.55, G), -125.0)
    HK.swap_visible(walker, stood, F(200.15))
    # the stopped listener holds a closed umbrella (it has stopped raining)
    cu = K.cyl("ClosedUmb", 0.035, 0.85, (35.15 - 0.2, 2.55 - 0.1, G + 0.45), C.mat("umb_closed", "#16181c", 0.4), None, verts=8)
    cu.rotation_euler = (0.12, -0.15, 0)
    for f, v in ((F(200.15) - 1, True), (F(200.15), False)):
        cu.hide_render = v; cu.keyframe_insert("hide_render", frame=f)

    # ---------------- steam lifting off the wet paving (thin, drifting up)
    stm = bpy.data.materials.get("steam")
    if stm:
        o = K.box("Steam_plaza", (7.0, 6.0, 1.4), (34.2, 2.0, G + 0.7), stm, None)
        o.visible_shadow = False

    # ---------------- light: soft daylight key from his front (the open street), catchlight
    head = C.bone_world(hai, "head")
    k = C.area_light("S48_DayKey", (hp.x + fwd.x * 3.0 - 1.2, hp.y + fwd.y * 3.0, 2.4), (head.x, head.y, head.z - 0.15),
                     140.0, "#ffe2bd", 2.5)
    k.data.volume_factor = 0.2
    cl = C.area_light("S48_Catch", (hp.x + fwd.x * 2.4, hp.y + fwd.y * 2.4, 1.15), (head.x, head.y, head.z), 4.0, "#fff0dc", 0.4)
    cl.data.volume_factor = 0.0

    # ---------------- camera: medium, frontal, slightly low (his seated eye level), static with a slight push
    cam0 = hp + fwd * 3.3 + left * 0.15 + Vector((0, 0, 1.12))
    cam1 = hp + fwd * 3.16 + left * 0.15 + Vector((0, 0, 1.12))
    aim = hp + fwd * 0.35 + left * 0.2 + Vector((0, 0, 0.66))
    S.camera(lens=50, loc=cam0, target=aim, fstop=4.0, focus=(head.x, head.y, head.z - 0.1))
    S.cam_key(S.t0 - 0.5, loc=cam0, target=aim)
    S.cam_key(S.t1 + 0.5, loc=cam1, target=aim)
