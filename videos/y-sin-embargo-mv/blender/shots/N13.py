"""N13 (150.12-152.14) TRANSFORMATION WALK 2, the turn. Same axis as N12, 35 mm, static, medium: she keeps coming in
morning grey (hy20: bob, cream sweater, long dark skirt, black folder); around 150.9 a passer-by with an umbrella
crosses close to the lens and wipes her; she emerges as hy23 (black fitted knee-length dress, long hair down) in warm
evening gold raking under the arcade, dust in the light; she walks up to medium, stops on 151.5 and turns her back to
the lens, facing the arcade's depth: the turn carries across the cut into N14. The camera IS rhyme A relative to
her final feet and heading (street.rhyme_a_camera), so N14's first frame matches; numbers printed as N13_RHYME."""
import bpy, math
from mathutils import Vector, Matrix
import common as C, anim as A, kit as K
import street as SET
import hai_kit as HK
import N12 as N12mod


def build(S):
    env = SET.build_corner(S, state="morning", scooter_skip=((24.6, 31.0),))
    sc = S.sc
    F = S.fi
    G = SET.ARC_Z
    f0, f1 = S.first, S.last
    # the morning build's own lights go off: this shot is lit by the grey / gold layers
    SET.kill_state(S, f0 - 2)
    a20 = S.char("hy20", loc=(0, 0, G), rot_deg=0)
    a23 = S.char("hy23", loc=(0, 0, G), rot_deg=0)
    info = None
    for arm in (a20, a23):
        r = SET.transform_walk(S, arm, with_stop=True)
        if arm is a23:
            info = r
    for arm, mood in ((a20, "determined"), (a23, "soft")):
        A.key_expression(arm, f0, mood, 0.4)
        A.key_expression(arm, F(151.5), mood, 0.5, extra={"browInnerUp": 0.2})
        A.key_expression(arm, f1, "determined", 0.4)
        A.blinks(arm, f0, f1, seed=13, every=(1.5, 2.3))

    # ---------------- camera: rhyme A relative to her final feet and heading
    feet, hd = info["stop_feet"], info["final_heading_deg"]
    CAM, AIM = SET.rhyme_a_camera(feet, hd)
    S.camera(lens=35, loc=CAM, target=AIM, fstop=4.0, focus=(feet.x, feet.y, G + 1.3))
    S.cam_key(S.t0 - 0.5, loc=CAM, target=AIM)
    S.cam_key(S.t1 + 0.5, loc=CAM + Vector((0, 0, 0.002)), target=AIM)
    fe = S.cam.data.dof.focus_object
    for t in (S.t0 - 0.5, 150.9, 151.5, S.t1 + 0.5):
        sc.frame_set(F(t)); bpy.context.view_layer.update()
        fe.location = C.bone_world(a23, "spine_03")
        fe.keyframe_insert("location", frame=F(t))
    sc.frame_set(F(152.14)); bpy.context.view_layer.update()
    pel = C.bone_world(a23, "pelvis")
    hip_l, hip_r = C.bone_world(a23, "thigh_l"), C.bone_world(a23, "thigh_r")
    lr = hip_l - hip_r
    head_at_cut = math.degrees(math.atan2(-lr.x, lr.y))          # facing = her left rotated -90 deg
    print("N13_RHYME", {"feet": tuple(round(c, 3) for c in feet), "final_heading_deg_from_+X": round(hd, 2),
                        "heading_at_152.14_deg_from_+X": round(head_at_cut, 1),
                        "cam": tuple(round(c, 3) for c in CAM), "aim": tuple(round(c, 3) for c in AIM),
                        "cam_rel_feet_in_her_frame(back,left,up)": (2.289, 0.022, 1.30),
                        "aim_rel_feet(ahead,left,up)": (1.521, 0.015, 1.05), "lens": 35})

    # ---------------- the passer-by with an umbrella crossing close to the lens (wipe), walking screen right
    sc.frame_set(F(150.9)); bpy.context.view_layer.update()
    her = C.bone_world(a23, "spine_02")
    los = (her - CAM); los.z = 0
    dist = 0.85
    cross = Vector((CAM.x, CAM.y, 0)) + los.normalized() * dist
    pool = SET.crowd_pool()
    sr = Vector((SET.F_AX.y, -SET.F_AX.x, 0.0))          # screen right for this camera
    rz = math.degrees(math.atan2(sr.y, sr.x)) + 90.0
    body, umb = SET.listener(pool, "Cross_umb", (cross.x, cross.y, G), rz, "walk", 3, umb=1)
    body.scale = (1.15, 1.15, 1.15)            # a tall man: his shoulders must clear her head from the lens height
    v = 0.95
    for t in (S.t0 - 0.5, 150.9, S.t1 + 0.5):
        p = cross + sr * (v * (t - 150.9))
        body.location = (p.x, p.y, G)
        body.keyframe_insert("location", frame=F(t))
    A.set_interp(body, "LINEAR")
    occ = SET.occlusion_frames(S, S.cam, a20, range(F(150.6), F(151.2) + 1), ["Cross_umb"])
    full = [f for f, o in occ.items() if o >= 0.999]
    print("N13_OCCL", {f: round(o, 2) for f, o in occ.items()})
    fsw = full[len(full) // 2] if full else F(150.9)
    print("N13_SWITCH_FRAME", fsw, "song", round(S.t(fsw), 3), "full_frames", len(full))
    HK.swap_visible(a20, a23, fsw)
    N12mod.music_folder(a20, S, F(150.3))
    fo = bpy.data.objects.get("MusicFolder")
    if fo:
        for f, vis in ((fsw - 1, False), (fsw, True)):
            fo.hide_render = vis
            fo.keyframe_insert("hide_render", frame=f)
    # ---------------- light: morning grey until the wipe, evening gold after
    SET.layer_morning_grey(S, -1e9, fsw)
    SET.layer_evening_gold(S, fsw)
    SET.world_mix(S, [(-1e9, fsw, "#8e9aa6", "#c3c9cc", "#6c6e6c", 1.0, None, None),
                      (fsw, None, "#6e7f99", "#f2b27a", "#4a3e36", 1.0, (0.66, -0.66, 0.36), "#ffcf8f")])
    cl = C.point_light("N13_Catch", CAM + (her - CAM).normalized() * 0.4, 0.8, "#fff0dc", 0.03)
    cl.data.volume_factor = 0.0
